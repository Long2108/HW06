import { workflow } from './workflow.js';
export const options = {
  scenarios: { soak: { executor: 'constant-vus', vus: 30, duration: '10m', gracefulStop: '30s' } },
  thresholds: { http_req_failed: ['rate<0.05'], http_req_duration: ['p(95)<2000'] },
};
export default function () { workflow(); }
export function handleSummary(data) { return { '../results/soak-summary.json': JSON.stringify(data, null, 2) }; }
