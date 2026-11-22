import argparse, csv, html, json, math, pathlib, statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone

p = argparse.ArgumentParser()
p.add_argument('--scenario', required=True)
p.add_argument('--raw', required=True)
p.add_argument('--summary', required=True)
p.add_argument('--resources')
p.add_argument('--out', required=True)
a = p.parse_args()
with open(a.raw, newline='', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
with open(a.summary, encoding='utf-8-sig') as f:
    summary = json.load(f)
metrics = summary.get('metrics', {})
def metric_values(name):
    item = metrics.get(name, {})
    return item.get('values', item)
requests = [r for r in rows if r['metric_name'] == 'http_req_duration']
by_endpoint = defaultdict(list)
for r in requests:
    by_endpoint[r['name']].append(float(r['metric_value']))
status = Counter(r['status'] for r in rows if r['metric_name'] == 'http_reqs')
failed_requests = sum(float(r['metric_value']) != 0 for r in rows if r['metric_name'] == 'http_req_failed')
checks = Counter((r['check'], r['metric_value']) for r in rows if r['metric_name'] == 'checks')
def quantile(v, q):
    v = sorted(v)
    return v[max(0, math.ceil(q * len(v)) - 1)] if v else 0

def fmt(x): return f'{x:.3f}'
resource_rows = []
if a.resources and pathlib.Path(a.resources).exists():
    with open(a.resources, newline='', encoding='utf-8-sig') as f:
        resource_rows = list(csv.DictReader(f))
resource_summary = {}
if resource_rows:
    for key in ('cpu_seconds', 'working_set_mb', 'private_mb'):
        values = [float(r[key]) for r in resource_rows if r.get(key)]
        resource_summary[key] = {'min': min(values), 'max': max(values), 'last': values[-1]} if values else {}
start = min((int(float(r['timestamp'])) for r in requests), default=0)
end = max((int(float(r['timestamp'])) for r in requests), default=0)
start_text = datetime.fromtimestamp(start, timezone.utc).astimezone().isoformat(timespec='seconds') if start else 'n/a'
end_text = datetime.fromtimestamp(end, timezone.utc).astimezone().isoformat(timespec='seconds') if end else 'n/a'
summary_view = {
    'scenario': a.scenario, 'run_start_local': start_text, 'run_end_local': end_text,
    'requests': len(requests), 'http_status_counts': dict(status),
    'failed_requests_from_raw_samples': failed_requests,
    'http_req_failed_rate': metric_values('http_req_failed').get('rate', metric_values('http_req_failed').get('value')),
    'request_rate_per_second': metric_values('http_reqs').get('rate'),
    'iteration_count': metric_values('iterations').get('count'),
    'thresholds': {name: item.get('thresholds', {}) for name,item in metrics.items() if item.get('thresholds')},
    'http_req_duration_ms': {'avg': statistics.fmean(float(r['metric_value']) for r in requests) if requests else 0,
        'p50': quantile([float(r['metric_value']) for r in requests], .5),
        'p95': quantile([float(r['metric_value']) for r in requests], .95),
        'p99': quantile([float(r['metric_value']) for r in requests], .99),
        'max': max([float(r['metric_value']) for r in requests], default=0)},
    'endpoint_latency_ms': {name: {'requests': len(vals), 'avg': statistics.fmean(vals), 'p50': quantile(vals,.5), 'p95': quantile(vals,.95), 'p99': quantile(vals,.99), 'max': max(vals)} for name, vals in sorted(by_endpoint.items())},
    'checks_pass': sum(int(r['metric_value'] == '1.000000') for r in rows if r['metric_name'] == 'checks'),
    'checks_fail': sum(int(r['metric_value'] != '1.000000') for r in rows if r['metric_name'] == 'checks'),
    'resources': resource_summary,
}
out = pathlib.Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
out.with_suffix('.json').write_text(json.dumps(summary_view, indent=2), encoding='utf-8')
endpoint_rows = ''.join(f'<tr><td>{html.escape(name)}</td><td>{len(vals)}</td><td>{fmt(statistics.fmean(vals))}</td><td>{fmt(quantile(vals,.5))}</td><td>{fmt(quantile(vals,.95))}</td><td>{fmt(max(vals))}</td></tr>' for name, vals in sorted(by_endpoint.items()))
resource_html = '<p>No process samples were captured.</p>'
if resource_rows:
    resource_html = '<table><thead><tr><th>Backend Node process</th><th>Minimum</th><th>Peak</th><th>Last sample</th></tr></thead><tbody>' + ''.join(f'<tr><td>{key.replace("_", " ")}</td><td>{fmt(v["min"])}</td><td>{fmt(v["max"])}</td><td>{fmt(v["last"])}</td></tr>' for key,v in resource_summary.items()) + '</tbody></table>'
check_names = sorted(set(k for k, _ in checks))
check_html = ''.join(f'<tr><td>{html.escape(name)}</td><td>{checks[(name, "1.000000")]}</td><td>{sum(count for (check_name, val), count in checks.items() if check_name == name and val != "1.000000")}</td></tr>' for name in check_names)
html_doc = f'''<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(a.scenario)} performance report</title><style>body{{font:15px Segoe UI,Arial,sans-serif;max-width:1200px;margin:35px auto;color:#172033}}h1{{color:#123e66}}.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:#eef5fb;padding:15px 20px;border-radius:8px;min-width:150px}}table{{border-collapse:collapse;width:100%;margin:15px 0 28px}}th,td{{border:1px solid #ccd5df;padding:9px;text-align:left}}th{{background:#eaf0f6}}small{{color:#566}}.note{{background:#fff5d9;padding:12px;border-left:4px solid #e6a700}}</style></head><body><h1>{html.escape(a.scenario.title())} performance run</h1><p>Start {html.escape(start_text)} · End {html.escape(end_text)} · Generated from k6 raw CSV plus summary JSON.</p><div class="cards"><div class="card"><b>Requests</b><br>{len(requests):,}</div><div class="card"><b>Request rate</b><br>{fmt(float(summary_view['request_rate_per_second'] or 0))} req/s</div><div class="card"><b>p95 request latency</b><br>{fmt(summary_view['http_req_duration_ms']['p95'])} ms</div><div class="card"><b>HTTP failed rate</b><br>{fmt(float(summary_view['http_req_failed_rate'] or 0)*100)}%</div><div class="card"><b>Iterations</b><br>{summary_view['iteration_count']}</div></div><h2>Latency by endpoint (milliseconds)</h2><table><thead><tr><th>Endpoint</th><th>Requests</th><th>Mean</th><th>p50</th><th>p95</th><th>Max</th></tr></thead><tbody>{endpoint_rows}</tbody></table><h2>Backend process resource samples</h2>{resource_html}<h2>HTTP status counts</h2><table><tbody>{''.join(f'<tr><th>{html.escape(k or "missing")}</th><td>{v}</td></tr>' for k,v in sorted(status.items()))}</tbody></table><h2>Checks</h2><table><thead><tr><th>Check</th><th>Pass samples</th><th>Fail samples</th></tr></thead><tbody>{check_html}</tbody></table><p class="note">In legacy k6 summary JSON, a threshold value of false means the threshold was not exceeded (pass); true means it was exceeded (fail). This is easy to invert. The per-sample raw records remain the source of truth. This run is limited to this machine, one CSV account and the supplied demo backend. Latencies are in milliseconds.</p><small>Raw: {html.escape(a.raw)} · Summary: {html.escape(a.summary)} · Resources: {html.escape(a.resources or 'not supplied')}</small></body></html>'''
out.write_text(html_doc, encoding='utf-8')
print(json.dumps(summary_view, indent=2))
