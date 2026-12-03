// Drag strip stats for /stats (Martin 3 Dec 2026, "add drag race stats"): worker/drag.js tells worker/stats.js how each
// race of two and practice went. Runs the drag desk's own test (tools/drag-desk-test.mjs), adds what the desk told into a
// day's totals, checks them, and draws the /stats page from them (public/stats.html over a small static server).
//   node tools/drag-stats-test.mjs [shot=file.png]
import assert from 'node:assert/strict';
import { register, createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject {}', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url);
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
await import(new URL('tools/drag-desk-test.mjs', root).href);
const { addDrag, sumDays, dragView, splitOf, colOf } = await import(new URL('worker/stats.js', root).href);
const ev = globalThis.__dragStats || [];
const kinds = ev.reduce((o, e) => ((o[e.k] = (o[e.k] || 0) + 1), o), {});
console.log('desk told:', JSON.stringify(kinds));
assert.ok(kinds.race > 0 && kinds.prac > 0, 'races and practices told');
assert.ok(kinds.board > 0, 'board takes told');
assert.ok(kinds.ref > 0, 'refusals told');
assert.ok(ev.every((e) => e.v === 1), 'every one versioned');

// into a day, twice over two days, added up as the page asks
const day1 = {}, day2 = {};
for (const e of ev) assert.ok(addDrag(day1, e), JSON.stringify(e));
for (const e of ev) addDrag(day2, e);
assert.equal(addDrag(day1, { v: 1, k: 'nope' }), false);
assert.equal(addDrag(day1, { v: 1, k: 'ask', a: 'x' }), false);
assert.equal(addDrag(day1, { k: 'off' }), false, 'no version, no count');
const D = day1.drag;
assert.equal(D.races, kinds.race); assert.equal(D.prac, kinds.prac);
assert.equal(D.runs, ev.filter((e) => e.k === 'race' || e.k === 'prac').reduce((a, e) => a + e.l.length, 0));
assert.equal(Object.values(D.end).reduce((a, b) => a + b, 0), D.runs, 'each run ended one way');
assert.equal(D.board, kinds.board);
assert.ok(Object.keys(day1.dragWho).length >= 2, 'names kept in the row');
const tot = sumDays([day1, day2]);
assert.equal(tot.drag.runs, D.runs * 2);
const v = dragView(tot);
assert.equal(v.dragWho, undefined, 'no names in the answer');
assert.equal(v.dragDrivers, Object.keys(day1.dragWho).length, 'the same names over two days counted once');
assert.ok(!('dragWho' in splitOf(tot)) && splitOf(tot).dragDrivers === v.dragDrivers, 'split answer without names');
assert.equal(colOf(tot).drag, tot.drag.runs);
if (D.fin) assert.ok(Object.keys(tot.dragBest).length && Object.values(tot.dragBest).every((ms) => ms > 4000 && ms < 120000));
// Tallinn's lobby has no strip, but what it would tell goes into its own part
const tl = {}; addDrag(tl, { v: 1, k: 'off', city: 'tallinn' });
assert.equal(tl.tln.drag.off, 1); assert.equal(tl.drag, undefined);
console.log('totals:', JSON.stringify(v.drag));

// the page, drawn from those totals
const { chromium } = createRequire(import.meta.url)('playwright');
const pub = new URL('public/', root);
const srv = http.createServer((q, r) => {
  const f = new URL('.' + q.url.split('?')[0].replace(/^\/stats$/, '/stats.html'), pub);
  if (!fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.pathname.endsWith('.html') ? 'text/html' : 'application/json' }); r.end(fs.readFileSync(f));
}).listen(0);
const base = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = [];
page.on('pageerror', (e) => errs.push(e.message));
const board = { drag: { laps: 3, drivers: 2, first: '2026-12-03T18:00:00Z', inp: { kb: 3 }, pen: 0, cars: { f40: { laps: 3, drivers: 2, pen: 0, ms: 10432, name: 'Ann' } } } };
const body = { days: 1, hours: 24, city: 'all', from: '', to: '', heat: 250, total: v, daily: [], names: { f40: 'F40' }, load: null, hourly: [],
  visits: [{ at: Math.floor(Date.now() / 36e5) * 36e5, ...colOf(tot) }], drivers: { n: 0, top: [] }, board, split: { tartu: splitOf(tot), tallinn: {} } };
await page.route('**/api/stats?**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(body) }));
await page.route('**/api/online**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: '{"n":0,"people":[]}' }));
await page.goto(`${base}/stats`);
await page.waitForSelector('text=Drag strip board, all time', { timeout: 20000 });
const text = await page.evaluate(() => document.body.textContent);
for (const s of ['Drag runs hour by hour', 'Drag strip', 'drag strip runs', 'How drag runs ended', 'Drag runs per car', 'Challenges, rematches and the board', 'When people drag race', '10.432 s']) assert.ok(text.includes(s), 'page shows ' + s);
assert.deepEqual(errs, [], 'no script errors');
if (arg.shot) {
  // (the drag strip's cards only)
  const box = await page.evaluate(() => {
    const hs = [...document.querySelectorAll('section.card h2')];
    const a = hs.find((h) => h.textContent === 'Drag strip').parentElement.getBoundingClientRect();
    const b = hs.find((h) => h.textContent === 'Drag strip board, all time').parentElement.getBoundingClientRect();
    return { x: 0, y: a.top + scrollY - 10, width: innerWidth, height: b.bottom - a.top + 20 };
  });
  await page.screenshot({ path: arg.shot, fullPage: true, clip: box });
}
await browser.close(); srv.close();
console.log('OK: the drag desk tells /stats each race, practice, refusal, challenge and rematch; the page draws them');
