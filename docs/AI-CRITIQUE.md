# AI Critique (draft for Vũ Hoàng Long to review)

AI helped convert HW05 into repeatable k6 plans and a shared API workflow, but its first design had a weak workload model: the CSV contained only one seeded account, so every virtual user shared the same identity and mutable cart. It also started with broad 1–2 second latency thresholds. The local Load run measured p95 at 4.513 ms, making those limits too loose to detect meaningful changes. AI could not choose a useful baseline before real measurements existed.

Source review and execution exposed behavior endpoint names alone would not show. Login failures add two attempts and lock for three minutes. Checkout trusts the client total and does not clear the in-memory cart. In the 10-minute Soak, 30 VUs sustained 29.935 requests per second with 0% failed requests and p95 6.135 ms, but Node working set rose from 47.91 MB to 69.80 MB. That growth is consistent with the cart array accumulating items, although the run alone cannot prove causation. The report therefore treats 30 VUs as an observed 10-minute ceiling, not a theoretical hardware limit.

The Stress summary also carried a reading trap: `http_req_failed` showed `fails: 10490` and legacy threshold booleans were `false`. A quick reading could call these failures. Raw CSV instead showed 10,490 HTTP 200 responses, every failure-rate sample equal to zero, and p95 4.083 ms; k6 exited successfully. I checked those samples before interpreting the summary. I learned that AI can draft useful plans and spot patterns, but I must verify units, aggregation, application state and summary semantics against source code and raw evidence. Next time I would provide multiple isolated accounts and ask AI to report its assumptions explicitly.

*Word count: 282. Review and personalize before submission.*


