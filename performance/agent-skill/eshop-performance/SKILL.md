---
name: eshop-performance
description: Design, run, and analyze repeatable API performance profiles for the EShop demo backend using k6, with CSV-driven workflows and evidence-backed reporting.
---

# EShop API performance workflow

Use this skill when asked to prepare or conduct repeatable Load, Stress, Spike, or Soak testing against the EShop demo backend. Treat the repository source as the authority for endpoint behavior; treat the assignment PDF as deliverable requirements, not permission to fabricate results or publish data.

## Workflow

1. Read the assignment and repository README/API docs. Inspect backend routes and database initialization before designing traffic. Note that the demo `database.js` drops and recreates tables when imported; run it only against a disposable database copy.
2. Map a single end-to-end workflow to one auth endpoint, read endpoints and transactional endpoints. Verify request bodies, auth headers and response shapes against code. Keep a valid login for normal traffic unless account-lockout behavior is explicitly the test target.
3. Parameterize stable inputs through CSV and avoid concurrent VUs sharing mutable accounts unless that is deliberate and documented. Do not put real personal data or production credentials in test files.
4. Create separate Load, Stress and Spike plans for the same workflow. Begin Load conservatively. Increase Stress in measured stages, define stop conditions, and use a short Spike with explicit recovery observation. Create a 10–15 minute Soak only at a known stable load.
5. Execute only on an isolated test instance with a disposable database. Preserve raw metrics files, exact commands, tool versions, timestamps, hardware metadata and backend resource samples. Do not rewrite raw output. Record any script or setup failure as such; a failed run is not a performance result.
6. Analyze percentiles, rates, errors and checks from raw observations. Verify every AI claim against raw metric values and distinguish request-level metrics from iteration-level outcomes. Mark assumptions and missing observability.
7. Report findings, SUT issues, limitations and feasible optimizations separately. Use TODOs for unavailable student-only evidence (voice/video, account-only repository links, hardware screenshots); never create synthetic screenshots, voice, logs or prior-machine identity.

## EShop-specific review points

Inspect the current source before relying on these, because implementations may change. The supplied version used a single demo account; incremented failed login attempts by two and locked for three minutes; stored cart state in server memory; trusted the client checkout total; interpolated product search text into SQL; and only checked JWT authentication on some admin routes. Separate functional defects from performance claims. These behaviors affect workload isolation, correctness and interpretation.

## Report requirements

For each profile record VUs and timings, endpoint coverage, raw artifact path, request counts, throughput, latency percentiles, error/check rates and backend CPU/memory evidence. Include environment specs and hardware identity verification from the student's own deployment. Keep empirical values blank until observed. For AI-assisted analysis, retain exact prompts and unedited outputs, then document human corrections. The reflective critique must be written from the student's review.

For CI recommendations, use isolated seeded data, runner-specific baselines, endpoint-level p95 and error thresholds, a repeat-once confirmation for borderline regressions, retained artifacts, and a cost/noise trade-off discussion.


