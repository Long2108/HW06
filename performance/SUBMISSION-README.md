# HW05 submission summary (draft)

**Student:** Vũ Hoàng Long  
**Student ID:** 23120058  
**Repository:** Chưa phát hành repo public  
**Demo video:** Chưa ghi hình/upload (cần giọng thuyết minh của sinh viên)

## Self-assessment (provisional)

| Criterion | Maximum | Provisional | Evidence |
|---|---:|---:|---|
| Load testing | 30 | 27 | 9-minute, 5 VU; 2,170 requests; raw CSV, HTML endpoint report, resource samples, genuine Task Manager screenshot. |
| Stress testing | 20 | 18 | 13-minute stages up to 30 VU; 10,490 requests; raw CSV, JSON summary, telemetry and screenshot. |
| Spike testing | 20 | 18 | 4-minute surge to 30 VU; 4,155 requests; raw CSV, console output, telemetry and screenshot. |
| AI analysis and misinterpretation hunt | 10 | 9 | Raw-verified HTTP failure and legacy threshold interpretation; analysis and critique included. |
| Continuous performance-testing proposal | 10 | 9 | CI workflow, baseline strategy and trade-offs in HW05 report. |
| Agent Skill | 10 | 9 | Skill file validated locally; see `agent-skill/eshop-performance/SKILL.md`. |
| **Total** | **100** | **90** | Self-assessment only; instructor grading may differ. Video, public repository links and student review remain outstanding. |

## Measured runs

| Profile | Duration | Peak VUs | Requests | Throughput | p95 | Errors | Node working set peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| Load | 9 min | 5 | 2,170 | 4.012 req/s | 4.513 ms | 0% | 62.94 MB |
| Stress | 13 min | 30 | 10,490 | 13.426 req/s | 4.083 ms | 0% | 65.77 MB |
| Spike | 4 min | 30 | 4,155 | 17.281 req/s | 4.121 ms | 0% | 74.34 MB |
| Soak | 10 min | 30 | 18,000 | 29.935 req/s | 6.135 ms | 0% | 69.80 MB |

All completed requests returned HTTP 200 and all recorded functional checks passed. The Soak memory grew from 47.91 MB to 69.80 MB; plausible cart accumulation is discussed as a hypothesis in `../docs/AI-ANALYSIS.md`. The shared single-account workload is a limitation. Results describe this host and test data only.

## Package contents

- Plans and shared workflow: `plans/`
- CSV input: `data/users.csv`
- Raw CSV, generated reports, summaries and resource telemetry: `results/`
- Genuine Task Manager captures and hardware report: `evidence/`
- Main report: `../docs/HW05-REPORT.md`
- AI analysis, audit, critique and findings: `../docs/`
- Vietnamese recording script: `evidence/DEMO-SCRIPT-VI.md`

Before final submission, review the critique, compare hostname with HW04, record and upload the narrated demo, add any assigned repository/video links, and generate final PDFs/ZIP. No public issue was posted because no repository destination was supplied. Do not claim a Moodle upload from this local package.
