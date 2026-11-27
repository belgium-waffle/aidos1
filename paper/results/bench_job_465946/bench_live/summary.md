| retriever | delay ms | rate | condition | λ | load | req/s | correct/s | acc. | abst. | hall. | retr. | TTFT p50 / p99 (s) | e2e p50 / p99 (s) | e2e p50 no retrieval (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dpr_bm25 | 0 | 0 | rag_pipelined |  | 256 | 7.1 | 3.4 | 0.482 | 0.000 | 0.518 | 1.00 | 253.55 / 441.34 | 253.56 / 441.34 | - |
| dpr_bm25 | 0 | 0 | aidos | 1 | 256 | 9.9 | 4.0 | 0.405 | 0.535 | 0.060 | 0.69 | 197.04 / 317.90 | 197.04 / 317.90 | 215.60 |
