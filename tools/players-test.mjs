// Different players on /stats (Martin 2026-11-29: "to stats also info on distinct players"; worker/uniq.js).
// 1) Browsers' bundles over two days into a real Stats object over node:sqlite: each counted once a period and by
//    what it did, near the true number, rows written only when a sketch rises, old sketches dropped, nothing but the counts out.
// 2) /stats drawn from such an answer (public/ served here, the API answered by the test) on a desktop and a phone.
// 3) game=1 with the dev server (npx vite --port 5198): the game's first bundle carries [slot, rank] and keeps its number.
//   node tools/players-test.mjs [browser=0] [game=1] [base=http://localhost:5198] [out=folder]
import assert from 'node:assert/strict';
import { register } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { createServer } from 'node:http';
import { readFileSync, existsSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const root = new URL('..', import.meta.url);
const { Stats } = await import(new URL('worker/stats.js', root).href);
const { uniqCount, uniqFrom, SLOTS } = await import(new URL('worker/uniq.js', root).href);

// the clock of the test, for Date.now() and new Date() alike
let clock = Date.UTC(2026, 10, 28, 9, 0, 0);       // 28 Nov 11:00 Tallinn
const RealDate = Date;
globalThis.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [clock])); } static now() { return clock; } };

const db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
let uWrites = 0;
const sql = { exec: (q, ...a) => { const st = db.prepare(q); if (/^\s*INSERT INTO uniq/i.test(q)) uWrites++; return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const S = new Stats({ storage: { sql } }, {});
let ip = 0;
const post = async (b) => (await S.fetch(new Request('https://x/api/stats', { method: 'POST', body: JSON.stringify(b), headers: { 'cf-connecting-ip': `10.0.${ip++ % 250}.${ip % 7}` } }))).json();
const get = async (q) => { S.cache.clear(); return (await S.fetch(new Request('https://x/api/stats?' + q, { headers: { 'cf-connecting-ip': String(Math.random()) } }))).json(); };

// a browser as src/stats.js makes one: a random number and its [slot, rank]
// (from a seeded sequence, so the run is the same each time: two browsers can share a slot, as in life, and the estimate
// allows for it, but a test with a slightly unlucky draw should not fail now and then)
let seed = 20261129;
const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return (t ^ (t >>> 14)) >>> 0; };
const browser = () => [rnd() >>> 20, Math.min(32, Math.clz32(rnd()) + 1)];
const bundle = (u, o = {}) => ({ v: 1, dev: 'desktop', u, menu: 5, drive: 0, km: 0, ...o });
const near = (got, want, what) => assert.ok(Math.abs(got - want) <= Math.max(2, want * 0.04), `${what}: ${got}, want about ${want}`);   // (about three times the estimate's usual error)

// day 1: 300 browsers, of them 200 drive (60 with others online), 40 on the lap, 12 in a race, 25 on Majoraadi;
// three bundles each over the morning
const A = Array.from({ length: 300 }, browser);
const day1 = (i) => ({ ...(i < 200 ? { drive: 120, km: 2 } : {}), ...(i < 60 ? { mp: true } : {}), ...(i >= 100 && i < 140 ? { laps: { cp1: 1 } } : {}),
  ...(i >= 140 && i < 152 ? { runT: { race: 90 } } : {}), ...(i >= 160 && i < 185 ? { stage: { start: 1 } } : {}) });
for (let round = 0; round < 3; round++) {
  for (let i = 0; i < A.length; i++) assert.equal((await post(bundle(A[i], round ? day1(i) : { first: { dev: 'desktop' }, ...day1(i) }))).ok, true);
  clock += 300000;
}
const pairs1 = 300 + 200 + 60 + 40 + 12 + 25;
// (a row only when a slot rises: at most once per browser and kind for the day and for the hour, and again for its
// city's own sketch: 'tartu.drive' beside 'drive', from 1 Dec 2026)
assert.ok(uWrites <= pairs1 * 4, `rows written on day 1: ${uWrites} (no more than ${pairs1 * 4})`);
assert.ok(uWrites >= pairs1, `rows written on day 1: ${uWrites}`);
// a bundle with no slot or a made-up one still counts its totals and no player
const before = uWrites;
for (const u of [undefined, [SLOTS, 3], [-1, 3], [5, 0], [5, 33], [1.5, 2], 'x', [1, 2, 3]]) assert.equal((await post(bundle(u))).ok, true);
assert.equal(uWrites, before, 'no sketch for a bundle without a good slot');
// mp without driving is not online
await post(bundle(browser(), { mp: true }));

let r = await get('hours=24');
near(r.players.n.all, 301, '24 h opened');
near(r.players.n.drive, 200, '24 h drove');
near(r.players.n.online, 60, '24 h online');
near(r.players.n.lap, 40, '24 h lap');
near(r.players.n.race, 12, '24 h race');
near(r.players.n.stage, 25, '24 h stage');
assert.ok(r.visits.some((v) => v.u.all >= 290), 'the hour shows its players');

// day 2: 150 of yesterday's and 50 new, all of them drive
clock = Date.UTC(2026, 10, 29, 10, 0, 0);
const B = [...A.slice(0, 150), ...Array.from({ length: 50 }, browser)];
for (const u of B) await post(bundle(u, { first: { dev: 'phone' }, drive: 60, km: 1 }));
r = await get('days=7');
const d1 = r.daily.find((x) => x.day === '2026-11-28'), d2 = r.daily.find((x) => x.day === '2026-11-29');
near(d1.u.all, 301, 'day 1');
near(d2.u.all, 200, 'day 2');
near(d2.u.drive, 200, 'day 2 drove');
assert.equal(d2.u.lap || 0, 0);
near(r.players.n.all, 351, 'the week: each browser once');
near(r.players.n.drive, 250, 'the week drove');
near(r.players.sum, 501, 'player-days');
assert.equal(r.players.from, '2026-11-28');
// the all time tab
r = await get('days=all');
near(r.players.n.all, 351, 'all time');
// nothing of a browser is in the answer, only counts
const text = JSON.stringify(r);
assert.ok(!/"u":\[/.test(text) && !text.includes('PPPP'), 'no slots or sketches in the answer');

// the 24 h tab forgets day 1's hours; after 48 h their rows are gone, after 400 days the days
clock += 25 * 3600000;
await post(bundle(browser()));
r = await get('hours=24');
assert.equal(r.players.n.all, 1);
clock += 24 * 3600000;
await post(bundle(browser()));
const hoursLeft = db.prepare("SELECT COUNT(*) AS n FROM uniq WHERE k LIKE 'h|%'").get().n;
assert.ok(hoursLeft <= 2 * 6, `old hour sketches dropped (${hoursLeft} left)`);
clock += 401 * 86400000;
await post(bundle(browser()));
assert.equal(db.prepare("SELECT COUNT(*) AS n FROM uniq WHERE k LIKE 'd|2026-11-2%'").get().n, 0, 'old day sketches dropped');
// the estimate over a wider range of sizes
for (const n of [1, 7, 50, 999, 3000, 12000]) {
  const a = new Uint8Array(SLOTS);
  for (let i = 0; i < n; i++) { const [j, k] = browser(); if (a[j] < k) a[j] = k; }
  const got = uniqCount(uniqFrom(String.fromCharCode(...a.map((v) => v + 48))));
  assert.ok(Math.abs(got - n) <= Math.max(1, n * 0.04), `${n} browsers counted ${got}`);
}
console.log('server: ok');

if (arg('browser', '1') === '0') process.exit(0);
globalThis.Date = RealDate;
const { chromium, devices } = (await import('node:module')).createRequire(import.meta.url)('playwright');
const errors = [];
const pw = await chromium.launch();

if (arg('game', '0') === '1') {
  // the game itself: its bundle carries the browser's [slot, rank], the same on the next visit
  const base = arg('base', 'http://localhost:5198');
  const c = await pw.newContext({ viewport: { width: 1000, height: 600 } });
  const seen = [];
  await c.route('**/api/stats', (rt) => { if (rt.request().method() === 'POST') seen.push(JSON.parse(rt.request().postData())); rt.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true}' }); });
  await c.routeWebSocket('**/api/ws', (ws) => ws.close({ code: 1006 }));
  for (let visit = 0; visit < 2; visit++) {
    const p = await c.newPage();
    p.on('pageerror', (e) => errors.push(`game: ${e.message}`));
    const n0 = seen.length;
    await p.goto(`${base}/?q=low&stats=1`, { timeout: 180000 });
    const t0 = RealDate.now();
    while (seen.length === n0 && RealDate.now() - t0 < 90000) await new Promise((res) => setTimeout(res, 500));
    assert.ok(seen.length > n0, 'the game sent a bundle');
    const u = seen.at(-1).u;
    assert.ok(Array.isArray(u) && u.length === 2 && u[0] >= 0 && u[0] < SLOTS && u[1] >= 1 && u[1] <= 32, `bundle u ${JSON.stringify(u)}`);
    const kept = await p.evaluate(() => localStorage.getItem('kvissuroam.u'));
    assert.match(kept, /^[0-9a-f]{16}$/);
    assert.equal(JSON.stringify(u), JSON.stringify([parseInt(kept.slice(0, 8), 16) >>> 20, Math.min(32, Math.clz32(parseInt(kept.slice(8), 16)) + 1)]));
    if (visit) assert.deepEqual(u, seen[0].u, 'the same browser on its next visit');
    await p.close();
  }
  await c.close();
  console.log('game: ok');
}

// /stats from an answer with players in it, over the live site's totals where it answers
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml' };
const srv = createServer((q, s) => {
  const p = new URL(q.url, 'http://x').pathname;
  const f = new URL('public' + (p === '/stats' ? '/stats.html' : p), root);
  if (!existsSync(f)) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'content-type': types[f.pathname.slice(f.pathname.lastIndexOf('.'))] || 'application/octet-stream' });
  s.end(readFileSync(f));
}).listen(0);
const port = srv.address().port;
const live = await fetch('https://www.linnaring.com/api/stats?days=7').then((x) => x.json()).catch(() => null);
const days = Array.from({ length: 7 }, (_, i) => new RealDate(RealDate.now() - (6 - i) * 86400000).toISOString().slice(0, 10));
const daily = days.map((day, i) => ({ ...(live?.daily?.find((x) => x.day === day) || { day, sessions: 400 + i * 30, drove: 260 + i * 20, drive: 30000, km: 900 }), day,
  u: i < 5 ? {} : { all: 310 + i * 9, drive: 205 + i * 5, online: 70, lap: 40, race: 12, stage: 25 }, dn: i < 2 ? 0 : 18 + i * 3 }));
const body = { ...(live || { heat: 250, names: {}, total: { sessions: 3000, drove: 2000 } }), days: 7, from: days[0], to: days[6], daily,
  players: { n: { all: 612, drive: 401, online: 120, lap: 66, race: 20, stage: 41 }, sum: 683, from: days[5] }, drivers: { n: 47, top: [] } };
const shot = async (name, opts) => {
  const c = await pw.newContext(opts);
  const st = await c.newPage();
  await st.route('**/api/stats?**', (rt) => rt.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(body) }));
  await st.route('**/api/online**', (rt) => rt.fulfill({ status: 200, contentType: 'application/json', body: '{"n":0,"people":[]}' }));
  st.on('pageerror', (e) => errors.push(`stats ${name}: ${e.message}`));
  await st.goto(`http://localhost:${port}/stats#days=7`, { waitUntil: 'domcontentloaded' });
  await st.waitForSelector('.tiles', { timeout: 30000 });
  const txt = await st.evaluate(() => document.body.innerText.toUpperCase());
  for (const w of ['different players', '612', '401 of them drove', 'drove online', 'online race', 'Majoraadi run', 'Day by day', 'Driver names online',
    '1.1 different days', '47 driver names drove online', 'counted from 29 Nov 2026']) assert.ok(txt.includes(w.toUpperCase()), `${name}: /stats shows "${w}"`);
  const wide = await st.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  assert.ok(wide <= 0, `${name}: no sideways scroll (${wide} px)`);
  const out = arg('out', null);
  if (out) {
    await st.screenshot({ path: `${out}/players-${name}-top.png` });
    const box = await st.evaluate(() => { const h = [...document.querySelectorAll('.card h2')].find((e) => e.textContent === 'Different players'); const b = h.closest('.card').getBoundingClientRect(); return { x: 0, y: b.top + scrollY - 8, width: innerWidth, height: b.height + 16 }; });
    await st.screenshot({ path: `${out}/players-${name}.png`, clip: box, fullPage: true });
  }
  await c.close();
};
await shot('desktop', { viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
await shot('phone', { ...devices['iPhone 13'] });
await pw.close();
srv.close();
assert.deepEqual(errors, []);
console.log('page: ok');
