| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 14 | rag_pipelined |  | 256 | 13.8 | 9.0 | 0.650 | 0.000 | 0.350 | 1.00 | 0.22 / 0.65 | 0.45 / 1.50 | - |
| retrieval.jsonl | 0 | 14 | aidos_always |  | 256 | 13.8 | 9.0 | 0.650 | 0.000 | 0.350 | 1.00 | 0.49 / 1.39 | 0.50 / 1.48 | - |
| retrieval.jsonl | 0 | 14 | aidos | 0.1 | 256 | 13.8 | 9.0 | 0.649 | 0.173 | 0.178 | 0.77 | 0.27 / 1.06 | 0.27 / 1.07 | 0.15 |
| retrieval.jsonl | 0 | 14 | aidos | 1 | 256 | 13.8 | 8.1 | 0.585 | 0.349 | 0.067 | 0.72 | 0.22 / 0.89 | 0.22 / 0.89 | 0.11 |
