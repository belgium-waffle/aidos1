| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 40 | rag_pipelined |  | 256 | 39.5 | 22.4 | 0.568 | 0.000 | 0.432 | 1.00 | 0.03 / 0.07 | 0.06 / 0.15 | - |
| retrieval.jsonl | 0 | 40 | aidos_always |  | 256 | 39.5 | 22.4 | 0.567 | 0.000 | 0.433 | 1.00 | 0.09 / 0.22 | 0.09 / 0.24 | - |
| retrieval.jsonl | 0 | 40 | aidos | 0.1 | 256 | 39.5 | 22.5 | 0.571 | 0.191 | 0.238 | 0.84 | 0.07 / 0.18 | 0.07 / 0.19 | 0.04 |
| retrieval.jsonl | 0 | 40 | aidos | 1 | 256 | 39.5 | 18.7 | 0.474 | 0.458 | 0.067 | 0.69 | 0.05 / 0.15 | 0.05 / 0.16 | 0.02 |
