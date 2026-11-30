"""Serving benchmark with per-request latency: Aidos against pipelined always-retrieve, on vLLM's async engine.

    python examples/serve_bench.py --model Qwen/Qwen2.5-7B-Instruct --bundle bundles/qwen2.5-7b-instruct \
        --retriever /path/to/cache_or_index --questions qa.jsonl --out bench_out [--load 256] [--rate 0]

Unlike examples/goodput.py (offline LLM.generate on a fixed batch), every request here is an independent client
of vLLM's AsyncLLM engine, the engine behind `vllm serve`. A RAG request retrieves first and is submitted the moment
its own passages arrive, so retrieval for one request overlaps with generation for the others: the standard
retrieve-then-generate pipeline, run as well as it can be. Conditions (one engine per process):
  vanilla        plain vLLM, closed-book
  rag_pipelined  plain vLLM; each request retrieves (pool of --workers threads, --delay-ms added) and is then
                 submitted with the passages in its prompt
  aidos_always   Aidos scheduler forced to retrieve at prefill for every request (policy "retrieve", gap threshold
                 below any score): the same evidence and prompt layout as rag_pipelined, through the pause-and-insert
                 path, never abstaining
  aidos_observe  Aidos scoring every step, never acting (overhead)
  aidos          Aidos at --lam (answer, retrieve in the loop, or abstain)
Arrivals: all at once (--rate 0, the offline setting) or Poisson at --rate requests per second.
Per run: requests/s, correct answers/s, accuracy, abstention, hallucination, and latency percentiles from arrival:
time to first token (TTFT) and end-to-end, over all requests and split by whether the request retrieved.
Appends to <out>/runs.jsonl; writes <out>/summary.md and <out>/requests_<condition>_<load>[_lam].jsonl.
"""
import argparse
import asyncio
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

CONDITIONS = ("vanilla", "rag_pipelined", "aidos_always", "aidos_observe", "aidos")
PLAIN = ("vanilla", "rag_pipelined", "replay")


def pct(xs, q):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    return xs[min(len(xs) - 1, int(round(q / 100 * (len(xs) - 1))))]


def build_engine(a):
    from vllm.engine.arg_utils import AsyncEngineArgs
    from vllm.v1.engine.async_llm import AsyncLLM

    kw = dict(model=a.model, max_model_len=2048, max_num_seqs=a.load, gpu_memory_utilization=0.85, seed=0,
              disable_log_stats=True)
    if a.condition not in PLAIN:
        from aidos import runtime_config
        from aidos.engine.config import ENV_VAR
        from aidos.engine.factory import SCHEDULER_CLS
        from aidos.engine.plugin import register

        over = {"retrieval_delay_ms": a.delay_ms, "retrieval_workers": a.workers,
                "telemetry_path": str((Path(a.out) / f"telemetry_{tag(a)}.jsonl").resolve())}
        if a.condition == "aidos_observe":
            over["policy"] = "observe"
        elif a.condition == "aidos_always":
            over.update(policy="retrieve", tau_gap=-1.0)  # every gap score exceeds -1: retrieve at prefill
        rt = runtime_config(a.bundle, lam=a.lam, retriever=a.retriever, **over)
        path = Path(a.out) / f"runtime_{tag(a)}.json"
        rt.write(path)
        os.environ[ENV_VAR] = str(path.resolve())
        register()
        kw.update(scheduler_cls=SCHEDULER_CLS, async_scheduling=False)
    import dataclasses
    known = {f.name for f in dataclasses.fields(AsyncEngineArgs)}
    return AsyncLLM.from_engine_args(AsyncEngineArgs(**{k: v for k, v in kw.items() if k in known}))


def tag(a):
    return f"{a.condition}_{a.load}" + (f"_lam{a.lam:g}" if a.condition == "aidos" else "") + \
           (f"_d{a.delay_ms:g}" if a.delay_ms else "")


async def run(a):
    from transformers import AutoTokenizer
    from vllm import SamplingParams
    from vllm.sampling_params import RequestOutputKind

    from aidos.data.qa import build_prompt_ids, build_rag_prompt_ids, is_correct
    from aidos.engine.scheduler import QUERY_KEY

    rows = [json.loads(l) for l in open(a.questions, encoding="utf-8") if l.strip()][: a.n]
    if not rows:
        raise SystemExit(f"no questions in {a.questions}")
    tok = AutoTokenizer.from_pretrained(a.model)
    engine = build_engine(a)
    ret = None
    replay = []
    if a.condition == "replay":
        replay = [json.loads(line) for line in Path(a.routes).read_text().splitlines()]
        if len(replay) != len(rows) or any(r["i"] != i for i, r in enumerate(replay)):
            raise ValueError("Route trace and ordered question set must match")
    if a.condition in ("rag_pipelined", "replay"):
        from concurrent.futures import ThreadPoolExecutor

        from aidos.retrieval import load_retriever
        ret = load_retriever(a.retriever)
        pool = ThreadPoolExecutor(max_workers=a.workers)

    def sp(q):
        return SamplingParams(temperature=0, max_tokens=32, extra_args={QUERY_KEY: q},
                              output_kind=RequestOutputKind.DELTA)

    async def one(i, q, t_arrive, warm=False):
        rec = {"i": i}
        route = replay[i] if replay and not warm else None
        if not warm and (a.condition == "rag_pipelined" or (route and route["retrieved"])):
            def fetch():
                if a.delay_ms:
                    time.sleep(a.delay_ms / 1000)
                return ret.search(q, 3)
            hits = await asyncio.get_running_loop().run_in_executor(pool, fetch)
            prompt = {"prompt_token_ids": build_rag_prompt_ids(tok, q, hits)}
            rec["t_retrieved"] = time.perf_counter() - t_arrive
        else:
            prompt = {"prompt_token_ids": build_prompt_ids(tok, q)}
        if route and route["abstained"]:
            rec.update(ttft=None, e2e=time.perf_counter() - t_arrive, text="", tokens=0,
                       stop_reason="aidos_abstain", finish="stop")
            return rec
        text, ntok, ttft, stop, finish = [], 0, None, None, None
        rid = f"{'w' if warm else 'q'}{i}-"
        async for out in engine.generate(prompt, sp(q), rid):
            c = out.outputs[0]
            if c.token_ids:
                if ttft is None:
                    ttft = time.perf_counter() - t_arrive
                ntok += len(c.token_ids)
                text.append(c.text)
            if out.finished:
                stop, finish = c.stop_reason, c.finish_reason
        rec.update(ttft=ttft, e2e=time.perf_counter() - t_arrive, text="".join(text), tokens=ntok,
                   stop_reason=None if stop is None else str(stop), finish=finish)
        return rec

    qs = [r["question"] for r in rows]
    # warm-up (compilation, CUDA graphs), closed-book, not timed
    t = time.perf_counter()
    await asyncio.gather(*[one(i, q, t, warm=True) for i, q in enumerate(qs[: a.load])])

    rng = random.Random(0)
    t0 = time.perf_counter()

    async def arrive(i, q, delay):
        if delay:
            await asyncio.sleep(delay)
        return await one(i, q, time.perf_counter())

    offsets, s = [], 0.0
    for _ in qs:
        offsets.append(s)
        if a.rate > 0:
            s += rng.expovariate(a.rate)
    recs = await asyncio.gather(*[arrive(i, q, off) for i, (q, off) in enumerate(zip(qs, offsets))])
    wall = time.perf_counter() - t0
    try:
        engine.shutdown()
    except Exception:  # noqa: BLE001
        pass

    # which requests retrieved (Aidos telemetry; every rag_pipelined request did, no vanilla request did)
    retrieved = {}
    tele = Path(a.out) / f"telemetry_{tag(a)}.jsonl"
    if a.condition not in PLAIN:
        time.sleep(2)  # the engine process flushes telemetry at shutdown
        if tele.exists():
            for l in open(tele, encoding="utf-8"):
                t = json.loads(l)
                rid = str(t.get("request_id", ""))
                if rid.startswith("q"):
                    retrieved[int(rid[1:].split("-", 1)[0])] = int(t.get("retrievals") or 0) > 0
    for r, row in zip(recs, rows):
        r["abstained"] = r["stop_reason"] == "aidos_abstain"
        r["correct"] = (not r["abstained"]) and is_correct(r["text"], row["answers"])
        r["retrieved"] = replay[r["i"]]["retrieved"] if replay else (
            a.condition == "rag_pipelined" or retrieved.get(r["i"], False))

    n = len(recs)
    lat = lambda key, sel=None: {f"{key}_p{q}": pct([r[key] for r in recs if sel is None or r["retrieved"] == sel], q)  # noqa: E731
                                 for q in (50, 90, 99)}
    rec = {"condition": a.condition, "load": a.load, "n": n, "lam": a.lam if a.condition == "aidos" else None,
           "rate": a.rate, "retriever": a.retriever, "delay_ms": a.delay_ms, "workers": a.workers,
           "wall_s": wall, "req_per_s": n / wall, "accuracy": sum(r["correct"] for r in recs) / n,
           "abstain": sum(r["abstained"] for r in recs) / n,
           "hallucination": sum((not r["correct"]) and (not r["abstained"]) for r in recs) / n,
           "retrieval_rate": sum(r["retrieved"] for r in recs) / n,
           "goodput": sum(r["correct"] for r in recs) / wall,
           **lat("ttft"), **lat("e2e"),
           **{f"noretr_{k}": v for k, v in lat("e2e", False).items()},
           **{f"retr_{k}": v for k, v in lat("e2e", True).items()},
           "telemetry_joined": len(retrieved), "time": time.strftime("%F %T")}
    with open(Path(a.out) / "runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    with open(Path(a.out) / f"requests_{tag(a)}.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(rec), flush=True)


def fmt(x, nd=2):
    return "-" if x is None else f"{x:.{nd}f}"


def summarize(out):
    recs = [json.loads(l) for l in open(out / "runs.jsonl", encoding="utf-8")]
    lines = ["| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | "
             "TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    key = lambda r: (str(r["retriever"]), r["delay_ms"], r["rate"], r["load"], CONDITIONS.index(r["condition"]),  # noqa: E731
                     r["lam"] or 0)
    for r in sorted(recs, key=key):
        lam_s = "" if r["lam"] is None else format(r["lam"], "g")
        lines.append(f"| {Path(str(r['retriever'])).name} | {r['delay_ms']:g} | {r['rate']:g} | {r['condition']} | "
                     f"{lam_s} | {r['load']} | {r['req_per_s']:.1f} | "
                     f"{r['goodput']:.1f} | {r['accuracy']:.3f} | {r['abstain']:.3f} | {r['hallucination']:.3f} | "
                     f"{r['retrieval_rate']:.2f} | {fmt(r['ttft_p50'])} / {fmt(r['ttft_p99'])} | "
                     f"{fmt(r['e2e_p50'])} / {fmt(r['e2e_p99'])} | {fmt(r['noretr_e2e_p50'])} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--retriever", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--routes", help="Recorded decisions for the same ordered questions")
    ap.add_argument("--out", default="bench_out")
    ap.add_argument("--lam", type=float, default=1.0)
    ap.add_argument("--lams", type=float, nargs="+", help="run the aidos condition at each of these λ")
    ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--load", type=int, default=256, help="max concurrent sequences in the engine")
    ap.add_argument("--rate", type=float, default=0.0, help="Poisson arrival rate (req/s); 0 = all at once")
    ap.add_argument("--delay-ms", type=float, default=0.0, help="latency added to every retrieval (all RAG conditions)")
    ap.add_argument("--workers", type=int, default=8, help="concurrent retrievals (all RAG conditions)")
    ap.add_argument("--conditions", nargs="+", default=["vanilla", "rag_pipelined", "aidos_always", "aidos"])
    ap.add_argument("--condition", help=argparse.SUPPRESS)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.condition:
        return asyncio.run(run(a))
    for c in a.conditions:
        for lam in (a.lams or [a.lam]) if c == "aidos" else [a.lam]:
            env = dict(os.environ)
            if c in PLAIN:
                env["VLLM_PLUGINS"] = ""
            cmd = [sys.executable, __file__, "--model", a.model, "--bundle", a.bundle, "--retriever", a.retriever,
                   "--questions", a.questions, "--out", a.out, "--lam", str(lam), "--n", str(a.n),
                   "--load", str(a.load), "--rate", str(a.rate), "--delay-ms", str(a.delay_ms),
                   "--workers", str(a.workers), "--condition", c]
            print(f"== {c} λ={lam:g} load {a.load} rate {a.rate:g} delay {a.delay_ms:g} {time.strftime('%F %T')}", flush=True)
            if subprocess.run(cmd, env=env).returncode != 0:
                print(f"!! {c} FAILED", flush=True)
    summarize(out)


if __name__ == "__main__":
    main()
