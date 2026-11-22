# HW05 — Performance Testing Report

> Student: Vũ Hoàng Long (23120058)
> Status: four profiles executed on an isolated backend copy. Review the evidence and complete student-only video, link and HW04 cross-check items before submission.

## 1. SUT and scope

SUT is the supplied EShop backend, Node.js/Express with SQLite, default API base `http://localhost:3000`. The assignment asks for one identical end-to-end workflow across Load, Stress and Spike, covering authentication, read-heavy product access and transactional cart/checkout traffic.

| Group | Requests in workflow | Source observation |
|---|---|---|
| Auth-heavy | `POST /api/login` | Valid seeded test user; no failed logins in workload. |
| Read-heavy | `GET /api/products?search=Pro`, `GET /api/products/{id}` | Search and detail requests exercise listing and product lookup. |
| Transactional | `POST /api/cart`, `POST /api/checkout` | Cart write and order creation. Checkout body uses a fixed demo total as the API accepts client total directly. |

The workflow is intentionally the same in each profile. One CSV row supplies the credentials, product ID, quantity and shipping address. Add distinct seeded accounts only if a safe, reproducible setup is available; sharing one account is a design limitation.

## 2. Plans and design rationale

The runnable files are under `performance/plans/`. All call `workflow.js` and use the same assertions on status, token/order presence and response shape.

| Scenario | VUs and duration | Purpose | Report view |
|---|---|---|---|
| Load | Ramp 1→5 over 2 min, hold 5 for 5 min, ramp down 2 min. Think time 1 s between API steps. | Conservative nominal load to establish baseline on unknown hardware. | Endpoint HTML view (`load-view.html`) plus raw CSV. |
| Stress | Step 1→5→10→20→30 VUs, ramp stages 2/3/3/3 min, then 2 min down. | Find degradation point gradually; stop at instability and record the last safe stage. | Aggregate summary JSON (`stress-summary.json`). |
| Spike | 1→2 VUs in 30 s, jump to 30 in 10 s, hold 2 min, fall to 2 in 10 s, recover 1 min, ramp down. | Observe rapid surge and recovery using the same business path. | Console summary (`spike-console.txt`). |

These are starting parameters, not claims about production traffic. Start with the Load run and lower the peak if the local service or machine shows errors, resource saturation or runaway database growth. Current assertions and thresholds (`p95 < 1s` load, `<2s` stress/spike, error rate below 1%/5%) are provisional guardrails and must be revised against measured baseline and course guidance.

### Human review of AI-generated design

The common workflow was reviewed against actual routes in `backend/server.js`. Earlier plausible but unsafe design choices would include repeated bad passwords (the implementation adds two attempts per failure and sets a 3-minute lock), a generic “add to cart” assumption (the route only appends arbitrary JSON to in-memory state), or claiming checkout verifies the cart (it does not). The plan therefore uses correct credentials and calls the exact routes. A one-row CSV is simple but causes all VUs to share one user; that can serialize/contend on SQLite and does not model independent customers. The checkout endpoint stores a client-supplied total and the script cannot prove transactional correctness. This is a measurement of the code as provided, not a validated checkout business flow.

## 3. Execution protocol and evidence to capture

1. Record hostname, CPU, RAM, OS, Node and k6 versions. Capture Windows Task Manager (backend `node` process CPU/memory) and `dxdiag`/system specs in the same period as each run. Store original screenshots in `performance/evidence/`.
2. Use a disposable copy of `backend/database.sqlite`; do not run `node database.js` against the working database unless you deliberately want its destructive drop-and-reseed behavior. Start backend and verify it is healthy.
3. Run Load, inspect logs and resource trend. Only then run Stress and Spike with recovery between runs. Preserve raw output and exact commands. Keep the backend monitor visible alongside k6 in a genuine screenshot for each scenario.
4. If a test intentionally triggers lockout, stop traffic and document recovery. In this SUT, a successful login resets `login_attempts`/`locked_until`; alternatively restart against a reset disposable database. The prepared plans avoid wrong passwords.
5. Soak test: after selecting the last stable load from actual Stress results, sustain it for 10 minutes. This run used 30 VUs (the highest tested stage) and recorded 29.935 RPS, zero failed requests, p95 6.135 ms and 69.80 MB peak Node working set. Working set grew from 47.91 MB to 69.80 MB during the run, so 30 VUs/29.935 RPS is the observed stable test ceiling for this 10-minute window, not a hardware maximum; the cart grows in process memory and was not cleared.
6. Record the required >=6-minute unlisted YouTube demo with k6 and the resource monitor simultaneously visible and the student's own Vietnamese narration. Add its URL after upload.

### Actual run results (computed from preserved artifacts)

| Scenario | Start/end time | VUs | Requests | RPS | p50 | p95 | p99 | Error rate | Backend peak memory | Artifact path |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Load | 2026-11-23 01:03–01:12 +07 | 5 | 2,170 | 4.012 | 0.874 ms | 4.513 ms | 5.691 ms | 0% | 62.94 MB | `performance/results/load-raw.csv` |
| Stress | 2026-11-23 00:40–00:53 +07 | 30 | 10,490 | 13.426 | 0.543 ms | 4.083 ms | 4.678 ms | 0% | 65.77 MB | `performance/results/stress-raw.csv` |
| Spike | 2026-11-23 01:13–01:17 +07 | 30 | 4,155 | 17.281 | 0.539 ms | 4.121 ms | 4.857 ms | 0% | 74.34 MB | `performance/results/spike-raw.csv` |
| Soak (10 min) | 2026-11-23 01:18–01:28 +07 | 30 | 18,000 | 29.935 | 0.533 ms | 6.135 ms | 13.588 ms | 0% | 69.80 MB | `performance/results/soak-raw.csv` |

No HTTP or functional-check failures occurred in these profiles. Source-review defects and their scope are recorded separately in `BUG-FINDINGS.md`; no public issue was filed because the target repository/issue destination was not specified.

## 4. AI log analysis and critique

See `AI-ANALYSIS.md` for the prompt, computed metrics and optimization review. For every AI claim, verify the exact metric and aggregation from raw samples; distinguish request count, iteration count, checks, HTTP failures and threshold flags.

| AI/reader risk | Raw evidence/value | Correct reading | Why it was misleading |
|---|---|---|---|
| Interpret `http_req_failed.fails=10490` as failed HTTP requests | Stress raw CSV has 10,490 request rows with status 200 and 10,490 `http_req_failed` samples equal to 0. | Actual failed-request rate is 0; the Rate summary's `fails` count corresponds to false samples. | Field names in legacy summary JSON invite inversion; compare the rate and raw records. |
| Interpret Stress threshold boolean `false` as failure | Stress p95=4.083 ms against `<2000 ms`; failed rate=0 against `<0.05`; run exit code 0. | `false` means the threshold was not exceeded, so it passed. | Legacy JSON boolean semantics are easy to invert. |

### AI critique (mandatory 200–300 words)

See `AI-CRITIQUE.md` (student review and personalization still required).

### Optimization recommendations to assess

| Idea | Initial source-based assessment | Evidence needed |
|---|---|---|
| Add indexes | Plausible only after examining query plan and measured bottleneck. Current tables have few seeded rows; scale data before attributing latency to missing indexes. | `EXPLAIN QUERY PLAN`, representative larger dataset and before/after run. |
| SQLite WAL | Feasible SQLite configuration to improve reader/writer coexistence, but not automatically a fix; it changes durability/concurrency trade-offs. | Confirm SQLite driver behavior, disk and lock metrics; benchmark before/after under same load. |
| Connection pool | Generic recommendation is not directly applicable as stated: `sqlite3` here is file-based and connection/pool behavior differs from a network DB pool. Assess serialized write contention and driver configuration first. | Driver-specific documentation and measured queue/lock evidence. |
| Correct checkout totals and persist cart | Necessary functional remediation visible in code, but not a performance optimization claim. Fix separately and rerun correctness/performance tests. | Regression tests and checkout API design. |

## 5. Continuous performance-testing proposal (G9.6)

On every commit, run unit/integration checks and a short low-VU smoke performance profile against an isolated seeded database. Run the full Load/Stress profiles on main/nightly or when changes touch API, database/schema, auth, cart, checkout or dependencies. Store raw metrics and environment metadata as CI artifacts. Compare p95 by endpoint against a rolling baseline for the same runner and data volume; flag when p95 worsens by both a practical margin (e.g. 20%) and an absolute minimum (to suppress noise), or when error rate crosses a fixed limit. Repeat a flagged run before failing the pipeline; retain the first result as evidence. Use pinned runners and controlled data to reduce variance.

```mermaid
flowchart LR
  A[Commit / PR] --> B[Detect API, DB, dependency changes]
  B --> C{Performance relevant?}
  C -- No --> D[Unit + integration checks]
  C -- Yes --> E[Create isolated seeded DB]
  E --> F[Warm-up + short k6 smoke]
  F --> G[Collect raw metrics + CPU/RAM]
  G --> H[Compare endpoint p95 and errors to baseline]
  H --> I{Regression over tolerance?}
  I -- No --> J[Publish artifacts; pass]
  I -- Yes --> K[Repeat once on same runner]
  K --> L{Repeat confirms?}
  L -- No --> M[Mark noisy; retain evidence]
  L -- Yes --> N[Fail/check required; attach diff and artifacts]
```

Trade-offs: full stress tests on every commit consume CI time and shared runner capacity, so the proposal uses a fast gated smoke and scheduled/dependency-triggered deeper runs. Thresholds that are too tight create false alarms from noisy hosts; thresholds that are too loose miss gradual regressions. Repeating confirmed failures reduces false positives but adds latency and cost. A baseline must be versioned with the runner, database size, seed and k6 version, otherwise apparent p95 changes may be environment changes.

## 6. Submission checklist

- [ ] Confirm the date suffix matches the final plan preparation date.
- [x] Run Load, Stress, Spike and 10-minute Soak; preserve raw outputs and report views.
- [x] Add genuine screenshots for each scenario, hardware report/spec table and 10-minute Soak measurements.
- [ ] Record/upload >=6 min narrated Vietnamese demo and insert unlisted URL.
- [x] Prepare AI analysis, 282-word critique, and audit from preserved prompts/outputs; student review remains.
- [ ] Add GitHub repository link, genuine issue links if any, and requested per-step commit log. Do not manufacture test evidence or claim unperformed steps.
- [ ] Export the final report to PDF and create the ZIP with the required filename only after all required evidence exists.
- [x] Include provisional evidence-based self-assessment and summary README.




