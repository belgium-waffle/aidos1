| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 70 | rag_pipelined |  | 256 | 69.0 | 39.2 | 0.568 | 0.000 | 0.432 | 1.00 | 0.05 / 0.15 | 0.11 / 0.35 | - |
| retrieval.jsonl | 0 | 70 | aidos_always |  | 256 | 68.7 | 39.0 | 0.567 | 0.000 | 0.433 | 1.00 | 0.30 / 0.76 | 0.30 / 0.77 | - |
| retrieval.jsonl | 0 | 70 | aidos | 0.1 | 256 | 68.9 | 39.3 | 0.570 | 0.191 | 0.239 | 0.84 | 0.13 / 0.42 | 0.13 / 0.42 | 0.07 |
| retrieval.jsonl | 0 | 70 | aidos | 1 | 256 | 69.0 | 32.6 | 0.472 | 0.459 | 0.068 | 0.69 | 0.08 / 0.29 | 0.08 / 0.29 | 0.03 |
