// Several pairs on the drag strip at once (Martin 3 Dec 2026: "try to not show the other pairing on the line at the
// same time, fade them in from 5m after the start. Do not show the other pairings lights too", and "do not show bricks
// as opponents, always try to show actual car"):
//  1) Ann (desktop) on the line in lane 0, Cid (desktop) on the line in lane 0 too, a pair of his own: neither page draws
//     the other's car, nor its name.
//  1b) Cid's practice run while Ann waits on the line: faded in on Ann's page once his car is 5 m down the strip.
//  2) Pia (a phone) into lane 1: Ann's opponent. Each page draws the other as its whole car (not the block), Pia's phone too.
//  3) Ann's run: Cid still not drawn until Ann's car is 5 m down the strip, then faded in.
//  4) After Ann's run, a bot joins Cid's pair and their race starts: Ann's tree shows none of its lights.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-pairs-test.mjs [url]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const ws0 = base.replace(/^http/, 'ws').replace(/\/[^/]*$/, '');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ok = (s) => console.log(`  ok ${s}`);

async function page(name, car, phone = false) {
  const ctx = await browser.newContext(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 960, height: 540 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); localStorage.setItem('kvissuroam.dragclean', '1'); } catch {} }, name);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  await p.goto(`${base}?drag=1&q=low&trees=old`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 300000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 300000, polling: 500 });
  p.id = await p.evaluate(() => __game.mp().id);
  p.nm = name;
  return p;
}
async function onLine(p, lane) {
  await p.evaluate((l) => __game.drag().goLine(__game.car, true, false, l), lane);
  await p.waitForFunction((l) => __game.drag().phase === 'line' && __game.drag().lane === l && __game.drag().strip.built && !document.querySelector('#getready.show'), lane, { timeout: 300000, polling: 500 });
  await p.waitForFunction(() => __game.drag().lanes.some((l) => l?.id === __game.mp().id), null, { timeout: 30000, polling: 250 });
}
// how page p draws the car of id: not at all, its block, or whole
const seen = (p, id) => p.evaluate((i) => { const o = __game.mp().remote(i); if (!o) return { none: 1 }; return { pose: !!o.pose, near: !!o.near, model: !!o.model, fa: o.fa ?? 1, tag: !!o.tagOn, faded: __game.drag().faded(i) }; }, id);
async function until(fn, ms, what) {
  const t0 = Date.now();
  let v;
  while (Date.now() - t0 < ms) { v = await fn(); if (v) return v; await sleep(500); }
  throw new Error(`${what} (last ${JSON.stringify(v)})`);
}

const A = await page('Ann', 'm3');
let C = await page('Cid', 'f40');
await onLine(A, 0);
await onLine(C, 0);
const pairsA = await A.evaluate(() => __game.drag().pairs.length);
assert.ok(pairsA >= 2, 'two pairs on the strip');
// 1) each other's cars not drawn on the line
await until(async () => { const s = await seen(A, C.id); return s.pose && s.faded === 0 && !s.near && !s.tag && s.fa === 0; }, 60000, 'Ann does not draw Cid');
await until(async () => { const s = await seen(C, A.id); return s.pose && s.faded === 0 && !s.near && !s.tag && s.fa === 0; }, 60000, 'Cid does not draw Ann');
ok('on the line: the other pair\'s car and name not drawn, both ways');

// 1b) Cid's practice run while Ann still stands on the line: Cid faded in on Ann's page once his car is 5 m down the strip
await C.keyboard.press('p');
await C.waitForFunction(() => __game.drag().go > 0 && __game.drag().phase === 'tree', null, { timeout: 30000, polling: 250 });
await C.keyboard.down('ArrowUp');
await C.waitForFunction(() => performance.now() >= __game.drag().go - 50, null, { timeout: 30000, polling: 'raf' });
await C.keyboard.press('a');
const clog = [];
const c0 = Date.now();
while (Date.now() - c0 < 240000) {
  const s = await A.evaluate((i) => { const g = __game.drag(), o = __game.mp().remote(i); return { phase: g.phase, d: o?.pose ? g.strip.frame.sv(o.pose[0], o.pose[1])[0] : null, f: g.faded(i), fa: o?.fa ?? 1 }; }, C.id);
  clog.push(s);
  if (s.d > 40) break;
  const up = await C.evaluate(() => { const c = __game.car; return !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0; });
  if (up) await C.keyboard.press('a');
  await sleep(60);
}
await C.keyboard.up('ArrowUp');
const cb = clog.filter((s) => s.d != null && s.d < 2), ca = clog.filter((s) => s.d > 12);
console.log('  Cid\'s run seen from the line', clog.length, 'before', cb.length, 'past 12 m', ca.length, 'last', JSON.stringify(clog.at(-1)));
assert.ok(clog.every((s) => s.phase === 'line'), 'Ann stayed on the line');
assert.ok(cb.length > 0 && cb.every((s) => s.f === 0), 'Cid not drawn before 5 m');
assert.ok(ca.length > 0 && ca.every((s) => s.f > 0) && ca.some((s) => s.fa > 0.2), 'Cid faded in past 5 m while Ann waits');
ok('Ann on the line: Cid hidden until his car is 5 m down the strip, faded in after');
// (Cid again on lane 0 in a pair of his own: a fresh page, as R after a practice takes the other lane, opposite Ann)
await C.context().close();
C = await page('Cid', 'f40');
await onLine(C, 0);
await until(async () => { const s = await seen(A, C.id); return s.faded === 0 && !s.near && s.fa === 0; }, 60000, 'Cid back on the line not drawn');

// 2) the opponent: a phone into lane 1, Ann's pair
const P = await page('Pia', 'impreza', true);
// (opposite Ann, who waits: the race of two begins at once, on a quick machine before the line is ever seen)
await P.evaluate(() => __game.drag().goLine(__game.car, true, false, 1));
await P.waitForFunction(() => ['line', 'tree'].includes(__game.drag().phase) && __game.drag().lane === 1 && __game.drag().strip.built, null, { timeout: 300000, polling: 100 });
await until(async () => { const s = await seen(P, C.id); return s.pose && s.faded === 0 && !s.near && !s.tag; }, 30000, 'Pia does not draw Cid');
await until(() => A.evaluate((id) => __game.drag().foe === id, P.id), 30000, 'Pia is Ann\'s foe');
await until(async () => { const s = await seen(A, P.id); return s.near && s.model; }, 120000, 'Ann draws Pia whole');
await until(async () => { const s = await seen(P, A.id); return s.near && s.model; }, 180000, 'Pia\'s phone draws Ann whole');
ok('opponent drawn as its whole car on the desktop and on the phone; the other pair not');

// 3) Ann's run: the race with Pia has long been called no start by now (the cars took their time on this machine), so
// Pia leaves and Ann goes again on a practice run of her own
await A.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 120000, polling: 500 });
console.log('  after the no start:', JSON.stringify(await A.evaluate((i) => ({ pairs: __game.drag().pairs, f: __game.drag().faded(i) }), C.id)));
await P.context().close();
await sleep(3000);
await onLine(A, 0);
await until(async () => { const s = await seen(A, C.id); return s.faded === 0 && !s.near && s.fa === 0; }, 30000, 'Ann back on the line does not draw Cid');
await A.keyboard.press('p');
await A.waitForFunction(() => __game.drag().go > 0 && __game.drag().phase === 'tree', null, { timeout: 30000, polling: 250 });
await A.keyboard.down('ArrowUp');
await A.waitForFunction(() => performance.now() >= __game.drag().go - 50, null, { timeout: 30000, polling: 'raf' });
await A.keyboard.press('a');
const log = [];
const t0 = Date.now();
while (Date.now() - t0 < 240000) {
  const s = await A.evaluate((i) => { const c = __game.car, g = __game.drag(), o = __game.mp().remote(i); return { d: g.strip.frame.sv(c.x, c.z)[0], phase: g.phase, f: g.faded(i), near: !!o?.near, fa: o?.fa ?? 1, up: !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0 }; }, C.id);
  log.push(s);
  if (s.d > 60 || s.phase === 'done') break;
  if (s.up) await A.keyboard.press('a');
  await sleep(60);
}
await A.keyboard.up('ArrowUp');
const before = log.filter((s) => s.d < 2.5), after = log.filter((s) => s.d > 15);
console.log('  run samples', log.length, 'before 2.5 m (middle)', before.length, 'past 15 m', after.length, 'last', JSON.stringify(log.at(-1)));
assert.ok(before.length > 0 && before.every((s) => s.f === 0 && s.fa === 0), 'Cid not drawn before 5 m');
assert.ok(after.length > 0 && after.every((s) => s.f > 0) && after.some((s) => s.fa > 0.2), 'Cid faded in past 5 m');
ok('Cid hidden until Ann is 5 m down the strip, faded in after');

// 4) after the run, Cid's pair races: none of its lights on Ann's tree
await A.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 240000, polling: 500 });
await A.evaluate(() => {
  const s = __game.drag().strip, t = s.tree.bind(s);
  window.__lit = 0;
  s.tree = (l, o) => { if (o.amber.some(Boolean) || o.green || o.red) window.__lit++; return t(l, o); };
});
await sleep(9500);       // (past the 8 s that used to show another pair's tree after one's own run)
await A.evaluate(() => { window.__lit = 0; });
const ws = new WebSocket(`${ws0}/api/ws?w=bot${Date.now() % 1e6}&i=1&r=1`);
let bid = '', go = 0;
ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'welcome') bid = m.id; if (m.t === 'drag' && m.op === 'go' && m.l.includes(bid)) go = m.go; };
await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
ws.send(JSON.stringify({ t: 'hello', b: 1, name: 'Bob', car: 'm3', dg: 1 }));
for (let i = 0; i < 100 && !bid; i++) await sleep(50);
ws.send(JSON.stringify({ t: 'at', w: 'map' }));
ws.send(JSON.stringify({ t: 'drag', op: 'in', l: 1 }));
for (let i = 0; i < 200 && !go; i++) await sleep(50);
assert.ok(go, 'Cid\'s race with the bot started');
await C.waitForFunction(() => __game.drag().duel && __game.drag().go > 0, null, { timeout: 20000, polling: 250 });
// through its ambers and green
await sleep(Math.max(0, go - Date.now()) + 3000);
const lit = await A.evaluate(() => window.__lit);
const cLit = await C.evaluate(() => { const g = __game.drag(); return g.phase; });
console.log('  Cid phase', cLit, 'lamps lit on Ann\'s tree meanwhile', lit);
assert.equal(lit, 0, 'no other pair\'s lights on Ann\'s tree');
ok('another pair\'s race: none of its lights on our tree');
ws.close();
await browser.close();
console.log('drag pairs: all ok');
