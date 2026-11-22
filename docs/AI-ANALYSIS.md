# HW05 Task 2 — AI analysis and human review

## Prompt used

> Analyze the complete k6 raw CSV and summary output for the Load, Stress and Spike runs. Report request count, iteration count, request rate, HTTP status/error rate, p50/p95/p99/max request latency in milliseconds, check pass/fail counts, and sampled backend working-set/private-memory maximum. Distinguish request and iteration units. Inspect any legacy summary threshold fields against the raw samples; do not infer failures from a field name alone. Then suggest thresholds for a follow-up run and assess the proposed SQLite/index/connection-pool optimizations based on the supplied source.

## AI analysis output

| Scenario | Iterations | Requests | Rate | HTTP failures | p50 / p95 / p99 / max (ms) | Checks | Node working-set peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| Load (5 max VUs, 9 min) | 434 | 2,170 | 4.012 req/s | 0/2,170 | 0.874 / 4.513 / 5.691 / 33.958 | 3,906 pass, 0 fail | 62.94 MB |
| Stress (30 max VUs, 13 min) | 2,098 | 10,490 | 13.426 req/s | 0/10,490 | 0.543 / 4.083 / 4.678 / 63.765 | 18,882 pass, 0 fail | 65.77 MB |
| Spike (30 VU surge, 4 min) | 831 | 4,155 | 17.281 req/s | 0/4,155 | 0.539 / 4.121 / 4.857 / 28.447 | 7,479 pass, 0 fail | 74.34 MB |
| Soak (30 VUs, 10 min) | 3,600 | 18,000 | 29.935 req/s | 0/18,000 | 0.533 / 6.135 / 13.588 / 83.126 | 32,400 pass, 0 fail | 69.80 MB |

The raw CSVs show only HTTP 200 rows and `http_req_failed=0` for all four profiles. The Stress legacy `--summary-export` contains `http_req_failed: {passes: 0, fails: 10490, value: 0}` and threshold booleans `false`; these labels are easy to read incorrectly. Recalculation from the 10,490 raw samples gives a failed rate of 0, and `false` means the legacy threshold was not exceeded. The HTTP check and order-id check rows also pass. Grafana describes the threshold as failed only when its condition is violated; the legacy JSON boolean has inverted wording semantics, so raw samples are the confirmation source.

During the 10-minute Soak at 30 VUs, raw metrics show 18,000 requests at 29.935 req/s, 0% errors, p95 6.135 ms and p99 13.588 ms. The Node working set increased from 47.91 MB at startup to 69.80 MB peak and finished at 69.77 MB; private bytes peaked at 77.25 MB. This is stable in terms of response success and latency for the observed window, but memory did not return to baseline. The code appends each cart item to a process-level array and checkout does not clear it, so cart growth is a plausible cause; this is a source-informed interpretation, not proof that all memory growth came from that array. The measured endurance threshold is therefore an observed 30 VUs / 29.935 RPS for 10 minutes, with 69.80 MB peak working set on this host, not a universal capacity limit.

### Provisional thresholds for repeat runs

Use the baseline to propose load p95 < 100 ms and failed-request rate < 1% for this local demo, with checks > 99%. These are exploratory local thresholds, not production SLOs; stress/spike may use p95 < 250 ms and error rate < 5% to detect saturation without expecting a crash. The initial script had looser 1–2 second thresholds; after observed p95 values below 5 ms, those limits are too weak to flag meaningful regressions. Repeat on the same host/database seed before calling a small change a regression.

### Optimization feasibility

- **Indexes:** feasible only after a larger representative catalog and `EXPLAIN QUERY PLAN`; current seed has five products and search is a scan, but this run did not reveal a latency bottleneck.
- **SQLite WAL:** feasible to benchmark for reader/writer concurrency, but does not guarantee improvement and changes journal/durability behavior.
- **Connection pool:** generic network-database pool advice does not map directly to this `sqlite3` file-backed demo. Confirm the driver's connection/write-lock behavior and measure contention first.
- **Recalculate checkout total and clear cart:** warranted functional fixes visible in the code, not performance optimizations; test correctness separately.

## Human review notes

Values above were calculated from the raw CSV and scenario exports, not copied from labels alone. k6 values are milliseconds. Every completed iteration contains five HTTP requests and nine checks; therefore request count is five times iteration count, while check count is nine times iterations. The Stress run returned exit code 0. The one-row CSV shares a single account among all VUs and the cart is process-memory state; performance findings cannot be generalized to independent customer sessions. The 10-minute Soak is included above: 30 VUs, 29.935 req/s, 18,000 requests, 0 failed, p95 6.135 ms, Node working set 47.91 MB at start and 69.80 MB peak.

## References

- [Grafana k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
- [Grafana k6 legacy JSON threshold flag semantics discussion](https://community.grafana.com/t/summary-export-command/98472)

