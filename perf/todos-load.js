/**
 * k6 load profile for TaskBoard.
 *
 * The point of including this is not the numbers — it is showing that the
 * thresholds are decided up front and encoded, so "is this fast enough?" is a
 * pass/fail question rather than a conversation about a graph.
 *
 * Run: k6 run perf/todos-load.js
 */
import http from 'k6/http';
import { check, group, sleep } from 'k6';
import { Trend, Rate } from 'k6/metrics';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';

const loginDuration = new Trend('login_duration', true);
const listDuration = new Trend('list_todos_duration', true);
const businessErrors = new Rate('business_errors');

export const options = {
  scenarios: {
    steady_browsing: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '20s', target: 10 }, // ramp
        { duration: '40s', target: 10 }, // hold — this is where the data is
        { duration: '10s', target: 0 },  // ramp down
      ],
      gracefulRampDown: '10s',
    },
  },
  thresholds: {
    // Fail the run, not just colour a chart.
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<400', 'p(99)<800'],
    login_duration: ['p(95)<500'],
    list_todos_duration: ['p(95)<300'],
    business_errors: ['rate<0.01'],
  },
};

export default function () {
  let token;

  group('login', () => {
    const res = http.post(
      `${BASE}/api/login`,
      JSON.stringify({ username: 'terry', password: 'Passw0rd!' }),
      { headers: { 'Content-Type': 'application/json' }, tags: { name: 'POST /api/login' } },
    );
    loginDuration.add(res.timings.duration);
    const ok = check(res, {
      'login returns 200': (r) => r.status === 200,
      'login returns a token': (r) => Boolean(r.json('token')),
    });
    businessErrors.add(!ok);
    token = res.json('token');
  });

  if (!token) return;
  const headers = { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` };

  group('list todos', () => {
    const res = http.get(`${BASE}/api/todos`, { headers, tags: { name: 'GET /api/todos' } });
    listDuration.add(res.timings.duration);
    businessErrors.add(
      !check(res, {
        'list returns 200': (r) => r.status === 200,
        'list returns an array': (r) => Array.isArray(r.json()),
      }),
    );
  });

  group('create and clean up', () => {
    const created = http.post(
      `${BASE}/api/todos`,
      JSON.stringify({ title: `load-test-${__VU}-${__ITER}` }),
      { headers, tags: { name: 'POST /api/todos' } },
    );
    businessErrors.add(!check(created, { 'create returns 201': (r) => r.status === 201 }));

    const id = created.json('id');
    if (id) {
      // Load tests that leave data behind stop being repeatable.
      http.del(`${BASE}/api/todos/${id}`, null, {
        headers,
        tags: { name: 'DELETE /api/todos/:id' },
      });
    }
  });

  sleep(1);
}

export function handleSummary(data) {
  return {
    stdout: JSON.stringify(
      {
        requests: data.metrics.http_reqs?.values.count,
        failed_rate: data.metrics.http_req_failed?.values.rate,
        p95_ms: data.metrics.http_req_duration?.values['p(95)'],
        p99_ms: data.metrics.http_req_duration?.values['p(99)'],
      },
      null,
      2,
    ),
    'perf/summary.json': JSON.stringify(data, null, 2),
  };
}
