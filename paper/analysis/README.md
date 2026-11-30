# Paper 2 — 32B serving analysis

To reproduce the paired answer counts, route agreement, correct answers per second and answered-request p95 from the recorded measurements, run from this directory:

    python check32.py ../results/matched32_478577 ../results/bench32_job_474781

Python 3.8 or later suffices for this analysis. The reference directory contains the original serving runs. The matched directory contains three fresh runs per condition and rate, output records, Aidos telemetry, the runner, job script and ordered-question-file checksum. The GPU runner expects the original model, bundle, question file and cached retrieval inputs on Sharanga. Timing includes per-request work from client dispatch and excludes engine startup and warmup. Results use normalized gold-alias matching. Replay is an oracle for the routing decisions only. It pays for every prescribed retrieval, skips generation for prescribed abstentions and never evaluates a routing probe.
