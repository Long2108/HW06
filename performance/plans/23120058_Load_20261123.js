import { workflow } from './workflow.js';
export const options = {
  scenarios: { load: { executor: 'ramping-vus', startVUs: 1, stages: [ { duration: '2m', target: 5 }, { duration: '5m', target: 5 }, { duration: '2m', target: 0 } ], gracefulRampDown: '30s' } },
  thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<1000'] },
};
export default function () { workflow(); }
export function handleSummary(data) { return { '../results/load-summary.json': JSON.stringify(data, null, 2) }; }


