| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 8 | rag_pipelined |  | 256 | 7.9 | 5.1 | 0.650 | 0.000 | 0.350 | 1.00 | 0.10 / 0.32 | 0.21 / 0.67 | - |
| retrieval.jsonl | 0 | 8 | aidos_always |  | 256 | 7.9 | 5.1 | 0.650 | 0.000 | 0.350 | 1.00 | 0.24 / 0.63 | 0.24 / 0.67 | - |
| retrieval.jsonl | 0 | 8 | aidos | 0.1 | 256 | 7.9 | 5.1 | 0.649 | 0.174 | 0.176 | 0.77 | 0.18 / 0.53 | 0.18 / 0.56 | 0.10 |
| retrieval.jsonl | 0 | 8 | aidos | 1 | 256 | 7.9 | 4.6 | 0.584 | 0.349 | 0.067 | 0.72 | 0.15 / 0.46 | 0.15 / 0.47 | 0.07 |
