// k6 load test for reference-app.
// Run: k6 run --vus 10 --duration 30s tests/performance/reference-app.k6.js
// Env: K6_BASE_URL (default http://localhost:8080)

import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.K6_BASE_URL || 'http://localhost:8080';

export const options = {
  scenarios: {
    smoke: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '10s', target: 10 },
        { duration: '20s', target: 10 },
        { duration: '10s', target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(99)<500'],
  },
};

export default function () {
  // Health check
  const health = http.get(`${BASE_URL}/healthz`);
  check(health, {
    'healthz 200': (r) => r.status === 200,
    'healthz fast': (r) => r.timings.duration < 100,
  });

  // Readiness
  const ready = http.get(`${BASE_URL}/readyz`);
  check(ready, { 'readyz 200': (r) => r.status === 200 });

  // Echo endpoint
  const echo = http.post(`${BASE_URL}/echo`, JSON.stringify({ test: true }), {
    headers: { 'Content-Type': 'application/json' },
  });
  check(echo, {
    'echo 200': (r) => r.status === 200,
    'echo body': (r) => JSON.parse(r.body).test === true,
  });

  // Metrics endpoint (lightweight)
  const metrics = http.get(`${BASE_URL}/metrics`);
  check(metrics, { 'metrics 200': (r) => r.status === 200 });

  sleep(0.5);
}
