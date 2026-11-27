"""Three questions, three decisions: answer, retrieve, abstain (the quickstart, printing what Aidos decided).

    python examples/three_questions.py   # from aidos-vllm/ in a clone, after pip install -e ".[bm25]"

One question at a time so each request's telemetry line (written before generate() returns) can be shown
next to its answer.
"""
import json
import os
from pathlib import Path

from transformers import AutoTokenizer
from vllm import SamplingParams

from aidos import make_llm, runtime_config
from aidos.data.qa import build_prompt_ids
from aidos.engine.scheduler import QUERY_KEY

MODEL = os.environ.get("AIDOS_MODEL", "Qwen/Qwen2.5-7B-Instruct")
BUNDLE = os.environ.get("AIDOS_BUNDLE", "bundles/qwen2.5-7b-instruct")
TELE = Path("aidos_telemetry.jsonl")

corpus = Path("my_corpus.jsonl")
corpus.write_text("".join(json.dumps(d) + "\n" for d in [
    {"title": "Aidos", "text": "Aidos is a vLLM plugin that decides inside the decode loop whether to answer, "
                               "retrieve evidence or abstain."},
    {"title": "Zorvath Labs", "text": "Zorvath Labs was founded in 2019 in the town of Meldrick."},
]))
TELE.unlink(missing_ok=True)

print(f"loading {MODEL} with Aidos (lambda = 1) ...", flush=True)
rt = runtime_config(BUNDLE, lam=1.0, retriever=str(corpus), telemetry_path=str(TELE))
llm = make_llm(MODEL, rt, max_model_len=2048)
tok = AutoTokenizer.from_pretrained(MODEL)

for q in ["What is the capital of France?", "In which town was Zorvath Labs founded?",
          "Who won the 1987 Tour de Meldrick?"]:
    out = llm.generate([{"prompt_token_ids": build_prompt_ids(tok, q)}],
                       [SamplingParams(temperature=0, max_tokens=32, extra_args={QUERY_KEY: q})],
                       use_tqdm=False)[0].outputs[0]
    t = json.loads(TELE.read_text(encoding="utf-8").splitlines()[-1])
    steps = (["retrieved evidence"] if t.get("retrievals") else []) + \
            (["abstained"] if out.stop_reason == "aidos_abstain" else ["answered"])
    risk = t.get("pre_risk")
    print(f"\nQ: {q}")
    print(f"   risk of a wrong answer, before answering: {risk:.2f}" if isinstance(risk, (int, float)) else "")
    print(f"   decision: {' -> '.join(steps)}")
    print(f"   output:   {'(no answer: stop reason aidos_abstain)' if out.stop_reason == 'aidos_abstain' else out.text.strip()!r}")

# vLLM's engine process can keep the interpreter alive after the last request; exit explicitly
import sys as _sys
_sys.stdout.flush()
os._exit(0)
