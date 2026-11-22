import { workflow } from './workflow.js';
export const options = {
  scenarios: { stress: { executor: 'ramping-vus', startVUs: 1, stages: [ { duration: '2m', target: 5 }, { duration: '3m', target: 10 }, { duration: '3m', target: 20 }, { duration: '3m', target: 30 }, { duration: '2m', target: 0 } ], gracefulRampDown: '30s' } },
  thresholds: { http_req_failed: ['rate<0.05'], http_req_duration: ['p(95)<2000'] },
};
export default function () { workflow(); }
export function handleSummary(data) { return { '../results/stress-summary.json': JSON.stringify(data, null, 2) }; }


