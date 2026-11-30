"""Validate paired 32B runs and summarize measurements separately by arrival rate."""
import json
import statistics
import sys
from pathlib import Path


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]


def validate(folder, condition):
    results = rows(folder / "runs.jsonl")
    if len(results) != 1:
        raise ValueError(f"Expected one measurement in {folder}")
    run = results[0]
    data = rows(next(folder.glob("requests_*.jsonl")))
    assert run["condition"] == condition and len(data) == run["n"] == 3176
    assert [r["i"] for r in data] == list(range(3176))
    assert all(r["e2e"] >= 0 and not (r["correct"] and r["abstained"]) for r in data)
    assert abs(run["goodput"] * run["wall_s"] - sum(r["correct"] for r in data)) < 1e-5
    if condition == "aidos":
        assert run["telemetry_joined"] == len(data)
    answered = sorted(r["e2e"] for r in data if not r["abstained"])
    return data, [run["goodput"], answered[round(.95 * (len(answered)-1))]]


out, ref = map(Path, sys.argv[1:])
baseline = rows(ref / "bench_d0" / "requests_rag_pipelined_256.jsonl")
original = rows(ref / "bench_d0" / "requests_aidos_256_lam0.1.jsonl")
assert len(baseline) == len(original) == 3176
assert all(a["i"] == b["i"] == i for i,(a,b) in enumerate(zip(baseline, original)))
for correct in (True, False):
    group = [a for a,b in zip(original, baseline) if b["correct"] == correct]
    print("Original baseline correct:", correct, "Aidos correct/wrong/abstained:",
          sum(a["correct"] for a in group), sum(not (a["correct"] or a["abstained"]) for a in group),
          sum(a["abstained"] for a in group))
for rate, previous in [(0, "bench_d0"), (14, "bench_rate14")]:
    frozen = rows(ref / previous / "requests_aidos_256_lam0.1.jsonl")
    measurements = {"aidos": [], "replay": []}
    for rep in (1, 2, 3):
        pair = {}
        for cond in measurements:
            data, values = validate(out / f"rep{rep}_rate{rate}_{cond}", cond)
            mismatch = sum((a["retrieved"], a["abstained"]) != (b["retrieved"], b["abstained"])
                           for a, b in zip(data, frozen))
            if cond == "replay":
                assert mismatch == 0
            print(rate, rep, cond, "goodput, answered p95", values, "routes differing", mismatch)
            measurements[cond].append(values)
            pair[cond] = data
        print("different text", sum(a["text"] != b["text"] for a,b in zip(*pair.values())))
    for cond, values in measurements.items():
        print(rate, cond, "median (range)", [(statistics.median(v), min(v), max(v)) for v in zip(*values)])
