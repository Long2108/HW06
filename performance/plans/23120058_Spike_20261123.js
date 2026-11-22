import { workflow } from './workflow.js';
export const options = {
  scenarios: { spike: { executor: 'ramping-vus', startVUs: 1, stages: [ { duration: '30s', target: 2 }, { duration: '10s', target: 30 }, { duration: '2m', target: 30 }, { duration: '10s', target: 2 }, { duration: '1m', target: 2 }, { duration: '10s', target: 0 } ], gracefulRampDown: '30s' } },
  thresholds: { http_req_failed: ['rate<0.05'], http_req_duration: ['p(95)<2000'] },
};
export default function () { workflow(); }
export function handleSummary(data) { return { '../results/spike-summary.json': JSON.stringify(data, null, 2) }; }


