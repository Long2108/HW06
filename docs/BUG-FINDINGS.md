# HW05 Findings Log

**Execution scope:** isolated copy at `performance/runtime`; Load, Stress and Spike used valid seeded credentials and ended with HTTP 200 responses for all recorded requests. No HTTP or functional-check failures were observed in those runs. The 10-minute Soak also completed with 18,000 HTTP 200 requests and no failed checks.

The following are source-review defects/risks in the supplied `backend/server.js`, not failures observed during the performance profiles:

| ID | Finding | Source evidence | Relation to this test | Status |
|---|---|---|---|---|
| SRC-01 | Failed login increments `login_attempts` by 2 and locks for 180 seconds; the supplied requirements specify +1 and 30 seconds. | `/api/login`, `newAttempts` and `Date.now()+180000`. | Kept all credentials valid, so this behavior was not triggered. | Documented locally; no GitHub issue opened. |
| SRC-02 | Checkout inserts the client-provided `total_amount` and does not recalculate from cart contents; after checkout it does not clear the in-memory cart. | `/api/checkout`; `userCarts` is process memory. | Workflow measures the implemented transaction route, not correct checkout accounting. Cart memory grows during a run. | Documented locally; no GitHub issue opened. |

No public issue was filed because this work only authorizes local implementation and does not specify a public repository/issue destination. Create issues with the attached local evidence after selecting the correct student repository.

