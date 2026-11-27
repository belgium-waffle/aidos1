| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| retrieval.jsonl | 0 | 0 | vanilla |  | 256 | 495.6 | 263.3 | 0.531 | 0.000 | 0.469 | 0.00 | 0.08 / 0.09 | 0.09 / 0.12 | 0.09 |
| retrieval.jsonl | 0 | 0 | rag_pipelined |  | 256 | 87.1 | 73.5 | 0.844 | 0.000 | 0.156 | 1.00 | 0.36 / 0.71 | 0.55 / 0.72 | - |
| retrieval.jsonl | 0 | 0 | aidos_always |  | 256 | 73.2 | 61.8 | 0.844 | 0.000 | 0.156 | 1.00 | 0.62 / 0.85 | 0.62 / 0.85 | - |
| retrieval.jsonl | 0 | 0 | aidos_observe |  | 256 | 692.0 | 367.6 | 0.531 | 0.000 | 0.469 | 0.00 | 0.05 / 0.09 | 0.05 / 0.09 | 0.05 |
| retrieval.jsonl | 0 | 0 | aidos | 1 | 256 | 81.7 | 62.5 | 0.766 | 0.188 | 0.047 | 0.88 | 0.57 / 0.76 | 0.57 / 0.76 | 0.24 |
