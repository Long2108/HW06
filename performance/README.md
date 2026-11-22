# HW05 Performance Testing — EShop

This is an executable starting package built from the supplied EShop source. Student: Vũ Hoàng Long (23120058). The date suffix `20261123` is the plan preparation date; refresh it if you rename/rebuild the plans on another date.

## What is included

- `plans/`: Load, Stress and Spike k6 plans, all using the same end-to-end workflow in `workflow.js`.
- `data/users.csv`: CSV-backed login, product, quantity and shipping-address input. The supplied seed account is used; do not add failed logins to this workload.
- `results/`: destination for raw metric output and generated summaries. Empty until you run the plans.
- `evidence/`: destination for genuine screenshots, host specs, and notes from local execution.

Read `../docs/HW05-REPORT.md` for the source-based endpoint mapping, human review, known SUT limitations, run protocol, evidence checklist, analysis template and CI proposal. `../docs/AI-AUDIT.md` is the audit appendix for this session.

## Prerequisites and safety

Install k6 separately and confirm `k6 version`. Start the backend per `setup_guide.md`; its `node database.js` command DROPS and recreates tables, so it destroys the current local test data. Do not run it unless you intend to reset that database. These scripts create orders in SQLite and add cart items in backend memory on every iteration. Use a disposable copy of the database and stop runs when the machine or service becomes unstable. Do not expose this demo server to the public internet.

The default test email/password are the seeded demo credentials from the repository. The CSV has one row, so all virtual users share one account. Valid logins reset the login-failure counter; no intentional invalid credential traffic is generated. Use a local isolated test instance only.

## Run from `performance/plans`

 PowerShell examples:

```powershell
cd performance/plans
k6 run --out csv=../results/load-raw.csv 23120058_Load_20261123.js
k6 run --out csv=../results/stress-raw.csv --summary-export ../results/stress-aggregate.json 23120058_Stress_20261123.js
k6 run --out csv=../results/spike-raw.csv 23120058_Spike_20261123.js *> ../results/spike-console.txt
```

These yield three distinct report views: Load's endpoint HTML view (build it with `python ../scripts/build-report.py --scenario Load --raw ../results/load-raw.csv --summary ../results/load-summary.json --resources ../results/load-resource.csv --out ../results/load-view.html`), Stress's aggregate JSON view, and Spike's console output. Every run also retains raw per-sample CSV. k6 has no JMeter `.jtl` or HTML dashboard output; submit these raw/equivalent artifacts and explain the tool substitution. The scripts' `handleSummary` outputs also write scenario JSON files. Keep the Stress `--summary-export` path distinct from `stress-summary.json`, or one export can overwrite the other.

Set `BASE_URL` to target a local clone if needed. `THINK_TIME` is seconds between endpoint calls. The first staged workload is intentionally conservative; execute Load, inspect actual response/error and resource evidence, then decide whether Stress/Spike are safe. Do not treat the initial thresholds as measured SLOs.

## No fabricated execution evidence

Plans and templates are prepared, but no performance run, raw log, HTML report, hardware capture, video, GitHub issue, or measured endurance result is included yet. Only add those after you generate them on your machine. Keep the original raw output files intact.


