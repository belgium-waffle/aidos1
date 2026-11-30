| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 0 | vanilla |  | 256 | 292.7 | 210.4 | 0.719 | 0.000 | 0.281 | 0.00 | 0.07 / 0.07 | 0.13 / 0.21 | 0.13 |
| retrieval.jsonl | 0 | 0 | rag_pipelined |  | 256 | 16.9 | 15.0 | 0.891 | 0.000 | 0.109 | 1.00 | 1.77 / 3.39 | 2.66 / 3.47 | - |
| retrieval.jsonl | 0 | 0 | aidos_always |  | 256 | 17.7 | 15.8 | 0.891 | 0.000 | 0.109 | 1.00 | 2.60 / 3.54 | 2.60 / 3.54 | - |
| retrieval.jsonl | 0 | 0 | aidos_observe |  | 256 | 276.8 | 199.0 | 0.719 | 0.000 | 0.281 | 0.00 | 0.14 / 0.22 | 0.14 / 0.22 | 0.14 |
| retrieval.jsonl | 0 | 0 | aidos | 1 | 256 | 24.6 | 20.8 | 0.844 | 0.109 | 0.047 | 0.69 | 1.42 / 2.55 | 1.42 / 2.55 | 0.54 |
