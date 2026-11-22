import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';

const rows = new SharedArray('users', () => open('../data/users.csv').trim().split('\n').slice(1).map((line) => {
  const [email, password, product_id, quantity, shipping_address] = line.trim().split(',');
  return { email, password, product_id, quantity: Number(quantity), shipping_address };
}));
const base = __ENV.BASE_URL || 'http://127.0.0.1:3000';
const p = rows[(__VU - 1) % rows.length];
const headers = { 'Content-Type': 'application/json' };

export function workflow() {
  const auth = http.post(`${base}/api/login`, JSON.stringify({ email: p.email, password: p.password }), { headers });
  const loginOk = check(auth, { 'login status 200': (r) => r.status === 200, 'login token present': (r) => !!r.json('token') });
  if (!loginOk) return;
  const token = auth.json('token');
  const authHeaders = { ...headers, Authorization: `Bearer ${token}` };
  sleep(Number(__ENV.THINK_TIME || 1));

  const listing = http.get(`${base}/api/products?search=Pro`);
  check(listing, { 'product search status 200': (r) => r.status === 200, 'product search returns array': (r) => Array.isArray(r.json()) });
  sleep(Number(__ENV.THINK_TIME || 1));

  const detail = http.get(`${base}/api/products/${p.product_id}`);
  check(detail, { 'product detail status 200': (r) => r.status === 200, 'product detail exists': (r) => !!r.json('id') });
  sleep(Number(__ENV.THINK_TIME || 1));

  const cart = http.post(`${base}/api/cart`, JSON.stringify({ product_id: Number(p.product_id), quantity: p.quantity }), { headers: authHeaders });
  check(cart, { 'add to cart status 200': (r) => r.status === 200 });
  sleep(Number(__ENV.THINK_TIME || 1));

  const checkout = http.post(`${base}/api/checkout`, JSON.stringify({ total_amount: 30000000, shipping_address: p.shipping_address }), { headers: authHeaders });
  check(checkout, { 'checkout status 200': (r) => r.status === 200, 'checkout returns order id': (r) => !!r.json('orderId') });
  sleep(Number(__ENV.THINK_TIME || 1));
}

