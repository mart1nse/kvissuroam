// Tapa's autocross lap in the real game (?city=tallinn&fin=1; Martin, 23 Dec 2026: "create a timed lap on the autocross
// tracks ... recreate the 2023 autokross tapa etapp track"; tools/tapa/cross/README.md, src/world/tln/tapacross.js,
// src/race/taparules.js, the course src/race/tapacross.json; Tallinn's room's track 'rx', as the rallycross is Pärnu's):
//  - a plain Tallinn page knows nothing of it: no button, no tab, none of its files asked for;
//  - its button puts the car on the start straight on gravel tyres, its panel up; H comes back there;
//  - the course: clay (gravel to a wheel) from border to border, nothing solid on it, no tyre lying over a border;
//  - the tyres along it give when a car drives into them, and stand where they were after the garage;
//  - a bot's laps through the lap's clock and rules go to Tallinn's room (a Lobby over node:sqlite) with their split times
//    and tyres, the record's drive passes the room's gates, car check and course rules, the board has its tab with them;
//  - a lap under the least believed is refused.
// Ends with exit code 1 when one does not hold.
//  - every way out (the other tracks' buttons, H) ends a lap that is on.
//   vite dev server on :5198 (PORT=...), then node tools/tapa-cross-test.mjs        (about 5 minutes; `laps`: the bot's laps alone, 3)
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { chromium } = createRequire(import.meta.url)('playwright');
const port = process.env.PORT || 5198, root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');
const { TAPA_RX: R, TAPA_LAP_MIN } = await import(root + '/src/race/taparules.js');
const LAPS_ONLY = process.argv.includes('laps');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

// Tallinn's room
globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n }), db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const L = new Lobby({ id: idOf('tallinn'), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => null, waitUntil() {}, blockConcurrencyWhile: (f) => f() },
  { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
check(L.city === 'tallinn', 'Tallinn\'s room knows its city', L.city);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], replays = [], answers = [], errs = [];
async function open(q) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), asked = [];
  await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Martin'); sessionStorage.setItem('seeded', '1'); } });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), at = u.pathname, post = r.request().method() === 'POST', here = u.searchParams.get('city') === 'tallinn';
    if (at === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
    if (at === '/api/replay' && post) replays.push(r.request().postDataJSON());
    // (a ticket from ten minutes back, signed by the room: the bot drives its laps in a few seconds of the clock)
    if (at === '/api/ticket' && here) { const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`; return r.fulfill({ json: { key: `${body}.${await L.sign(body)}` } }); }
    if (here && ['/api/board', '/api/top', '/api/lap', '/api/replay', '/api/mark'].includes(at)) {
      const res = await L.fetch(new Request(`https://www.linnaring.com${at}${u.search}`, { method: post ? 'POST' : 'GET', body: post ? r.request().postData() : undefined, headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.3' } }));
      const body = await res.text();
      if (post) answers.push(`${at} ${res.status} ${body.slice(0, 200)}`);
      return r.fulfill({ status: res.status, contentType: 'application/json', body });
    }
    if (at === '/api/name') return r.fulfill({ json: { name: 'Martin' } });
    return r.fulfill({ json: {} });
  });
  const p = await ctx.newPage();
  p.on('request', (r) => asked.push(r.url()));
  p.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message); });
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&linelog=0&q=low${q}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
  await p.waitForFunction(() => [...document.querySelectorAll('[data-act^="track-"]')].some((e) => e.getBoundingClientRect().width > 0), null, { timeout: 90000 }).catch(() => {});
  return { p, ctx, asked };
}
const buttons = (p) => p.evaluate(() => [...document.querySelectorAll('[data-act^="track-"]')].filter((e) => e.getBoundingClientRect().width > 0).map((e) => `${e.dataset.act}:${e.textContent.trim()}`).join());

// ---- a plain page
if (!LAPS_ONLY) {
  const { p, ctx, asked } = await open('');
  const o = await p.evaluate(() => ({ place: !!__game.tapaCross(), rx: !!__game.rx }));
  check(!o.place && !o.rx && !/track-rx/.test(await buttons(p)), 'a plain Tallinn page has no button, place or lap of it', await buttons(p));
  const mine = asked.filter((u) => /tapacross|tapapaddock|tapa-grass|cities\/tapa\.js/.test(u));
  check(!mine.length, 'and asks for none of its files', mine.slice(0, 3).join(' '));
  await ctx.close();
}

// ---- its button, the spawn, H
const { p } = await open('&fin=1');
check(/track-rx:TAPA/.test(await buttons(p)), 'a TAPA button beside Tallinn\'s two', await buttons(p));
await p.click('[data-act="track-rx"]');
await p.waitForFunction(() => __game.tapaCross().info().built, null, { timeout: 60000 }).catch(() => {});
await p.waitForFunction(() => __game.tyres === 'gravel', null, { timeout: 30000 }).catch(() => {});           // (put on once GETTING READY has gone)
const start = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, tyres: __game.tyres, on: __game.rx.on, panel: document.querySelector('#rxlap')?.innerText || '' }));
check(Math.hypot(start.x - R.spawnPose().x, start.z - R.spawnPose().z) < 1.5 && start.tyres === 'gravel' && start.on, 'it puts the car on the start straight, on gravel tyres, the lap\'s panel up', `${start.x.toFixed(1)}, ${start.z.toFixed(1)} ${start.tyres} ${start.panel.replace(/\s+/g, ' ').slice(0, 60)}`);
const back = await p.evaluate(async () => { const g = __game, { TAPA_RX: Q } = await import('/src/race/taparules.js'); g.car.x = Q.P[600][0]; g.car.z = Q.P[600][1]; g.car.y = g.world.heightAt(g.car.x, g.car.z); return 1; });
await p.waitForTimeout(1200);
await p.keyboard.press('h');
await p.waitForTimeout(1500);
const h = await p.evaluate(() => [__game.car.x, __game.car.z]);
check(back && Math.hypot(h[0] - R.spawnPose().x, h[1] - R.spawnPose().z) < 1.5, 'H from the far side of the lap comes back there', h.map((v) => v.toFixed(1)).join(', '));

// ---- the course: its ground, what stands on it, the tyres beside it
const c = await p.evaluate(async () => {
  const { TAPA_RX: Q } = await import('/src/race/taparules.js'), w = __game.world, P = Q.P, N = Q.N, o = { off: [], on: [], tyres: 0 };
  for (let q = 0; q < N; q += 300) await w.loadAround(P[q][0], P[q][1], 500);
  const inside = (x, z, r) => { const q = Q.where(x, z), i = q.i; return q.off > 0 ? Q.WL[i] - q.off - r : Q.WR[i] + q.off - r; };       // (m from the nearer border, in)
  for (let j = 0; j < N; j += 2) {
    const a = P[(j + N - 1) % N], d = P[(j + 1) % N], l = Math.hypot(d[0] - a[0], d[1] - a[1]), nx = -(d[1] - a[1]) / l, nz = (d[0] - a[0]) / l, t = [], s = [];
    for (let m = -0.8; m <= 0.81; m += 0.4) {
      const half = m > 0 ? Q.WR[j] : Q.WL[j], x = P[j][0] + nx * m * half, z = P[j][1] + nz * m * half;
      if (w.surfaceAt(x, z, w.heightAt(x, z)) !== 2) o.off.push(`${j}:${(m * half).toFixed(1)}`);
      if (w.sdfAt(x, z) < 1) o.on.push(`wall ${j}`);
    }
    w.trunksNear(P[j][0], P[j][1], 14, t); w.solidsNear(P[j][0], P[j][1], 14, s);
    for (let k = 0; k < t.length; k += 3) if (inside(t[k], t[k + 1], -t[k + 2]) > 0.2) o.on.push(`trunk ${j}`);
    for (const q of s) if (inside(q.x, q.z, 0) > 0) o.on.push(`solid ${j}`);
  }
  for (const T of __game.tapaCross().tyres().list) if (inside(T.x, T.z, -T.r) > 0.02) o.tyres++;
  o.n = __game.tapaCross().tyres().list.length;
  return o;
});
check(c.off.length < 6, 'clay from border to border', c.off.length ? `${c.off.length} points are not: ${c.off.slice(0, 6).join(' ')}` : '');
check(!c.on.length, 'no wall, trunk or solid thing on it', [...new Set(c.on)].slice(0, 6).join(', '));
check(c.n > 900 && !c.tyres, `${c.n} tyres beside it, none over a border`, c.tyres ? `${c.tyres} over` : '');

// ---- a row of tyres gives, and stands again after the garage
const push = await p.evaluate(async () => {
  const g = __game, car = g.car, { list } = g.tapaCross().tyres(), T = list.find((t) => t.kind !== 'b' && t.run.ids.length > 40 && !t.up), W = T.run.W, moved = () => { let n = 0; for (let k = 0; k < W.n; k++) if (Math.hypot(W.dx[k], W.dz[k]) > 0.05) n++; return n; };
  const { TAPA_RX: Q } = await import('/src/race/taparules.js'), q = Q.where(T.x, T.z), P = Q.P[q.i], yaw = Math.atan2(T.x - P[0], -(T.z - P[1]));
  Object.assign(car, { x: P[0], z: P[1], y: g.world.heightAt(P[0], P[1]), yaw, vx: 14, vy: 0, yawRate: 0 });
  for (let k = 0; k < 90; k++) g.sim(1 / 60, { up: 0, down: 0, steer: 0 });
  const v = car.vx;
  await new Promise((r) => setTimeout(r, 1500));
  const n = moved();
  g.mode === 'drive' && document.dispatchEvent(new KeyboardEvent('keydown', { key: 'g', code: 'KeyG', bubbles: true }));
  await new Promise((r) => setTimeout(r, 1500));
  return { n, v, left: moved(), mode: g.mode };
});
check(push.n >= 1, 'a car at 50 km/h shoves the tyres it hits', `${push.n} moved, the car at ${(push.v * 3.6).toFixed(0)} km/h after`);
check(push.left === 0, 'the garage stands them where they were', `${push.left} still moved, ${push.mode}`);
if (push.mode !== 'drive') { await p.keyboard.press('g'); await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 30000 }).catch(() => {}); }

// ---- every way out ends a lap that is on, and TAPA brings the car back
if (!LAPS_ONLY) {
  // (over the line at 50 km/h: the lap starts)
  const begin = async () => {
    await p.evaluate(async () => { const g = __game, { TAPA_RX: Q } = await import('/src/race/taparules.js'), i = Q.FINISH_I - 9, a = Q.P[i], b = Q.P[i + 4]; await g.world.loadAround(a[0], a[1], 300); g.place({ x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }); g.car.vx = 14; });
    await p.waitForFunction(() => __game.rx.running, null, { timeout: 25000 }).catch(() => {});
    return p.evaluate(() => __game.rx.running);
  };
  const say = (o) => `${o.on ? 'still on it' : 'off it'}, lap ${o.lap ? 'STILL ON' : 'ended'}, ${o.far} m away, panel ${o.panel ? 'up' : 'down'}`;
  const seen = (w) => p.evaluate(([x, z]) => ({ lap: __game.rx.running, on: __game.rx.on, far: Math.round(Math.hypot(__game.car.x - x, __game.car.z - z)), panel: (document.querySelector('#rxlap')?.getBoundingClientRect().width || 0) > 0 }), w);
  const s0 = [R.spawnPose().x, R.spawnPose().z];
  for (const [name, act] of [['PIRITA-KOSE', 'track-toome'], ['VELODROME', 'track-velo']]) {
    const ran = await begin();
    await p.evaluate((q) => document.querySelector(`[data-act="${q}"]`).click(), act);
    await p.waitForFunction(() => !__game.rx.on && !__game.rx.running, null, { timeout: 40000 }).catch(() => {});
    await p.waitForTimeout(1500);
    const o = await seen(s0);
    check(ran && !o.lap && !o.on && !o.panel && o.far > 3000, `${name} in the middle of a lap`, say(o));
    await p.evaluate(() => document.querySelector('[data-act="track-rx"]').click());
    await p.waitForFunction(() => __game.rx.on, null, { timeout: 40000 }).catch(() => {});
    await p.waitForTimeout(1500);
    const b = await seen(s0);
    check(b.on && b.far < 3 && !b.lap && b.panel, `and TAPA from there`, say(b));
  }
  const ran = await begin();
  await p.keyboard.press('h'); await p.waitForTimeout(2000);
  const o = await seen(s0);
  check(ran && !o.lap && o.on && o.far < 3, 'H in the middle of a lap: the lap ends, the car on the start straight', say(o));
}

// ---- a bot's laps
await p.evaluate(async () => { const { TAPA_RX: Q } = await import('/src/race/taparules.js'); __game.place(Q.spawnPose()); });
await p.waitForTimeout(1500);
const lap = await p.evaluate(async () => {
  const { TAPA_RX: Q } = await import('/src/race/taparules.js'), g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = Q.P, N = Q.N, laps0 = rx.laps.length;
  const K = P.map((_, i) => { const a = P[(i - 6 + N) % N], m = P[i], d = P[(i + 6) % N]; let q = Math.atan2(d[1] - m[1], d[0] - m[0]) - Math.atan2(m[1] - a[1], m[0] - a[0]); while (q > Math.PI) q -= 2 * Math.PI; while (q < -Math.PI) q += 2 * Math.PI; return Math.abs(q) / 12; });
  let i = 0, on = false;
  for (let k = 0; k < 330 / dt && rx.laps.length < laps0 + 2; k++) {
    const w = Q.where(car.x, car.z, on ? i : undefined); i = w.i; if (Math.abs(w.off) < 5 && i < 130) on = true;
    let s = on ? 24 : 12; for (let j = 0; j < 100; j += 2) s = Math.min(s, Math.sqrt(2.6 / Math.max(K[(i + j) % N], 1e-3) + 2 * 2.6 * j));
    const t = on ? P[(i + 4 + Math.round(Math.abs(car.vx) * 0.32)) % N] : P[104], slide = Math.hypot(car.vx, car.vy) > 4 ? Math.atan2(car.vy, Math.max(1, car.vx)) : 0;
    let d = Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1 - Math.min(0.85, Math.abs(slide) * 1.6), (s - car.vx) * 0.35)), down: car.vx > s + 1 ? Math.min(0.75, (car.vx - s) * 0.25) : 0, steer: Math.max(-1, Math.min(1, d * 1.5 + slide * 1.2 - (car.r || 0) * 0.12)) });
    rx.update(car, car.spec.id, car.spec.short, 'kb');
  }
  return rx.laps.slice(laps0);
});
check(lap.length >= 2, 'a bot\'s laps are timed', lap.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''}`).join(', '));
await p.waitForTimeout(6000);
const mine = posted.filter((l) => l.track === 'rx');
check(mine.length >= 1 && mine.every((l) => l.cp === R.CPS.join(',') && l.splits?.length === 2 && l.k && l.ty === 'gravel'), 'sent to the server as track rx with split times, ticket and tyres', mine.map((l) => `${l.car} ${l.ms} cp ${l.cp} ${l.ty}`).join(' | '));
const kept = () => db.prepare("SELECT name, car, ms, splits, cp, ty, hold FROM laps WHERE track = 'rx'").all();
for (let t = 0; t < 60 && !replays.length; t++) await new Promise((r) => setTimeout(r, 250));
await p.waitForTimeout(2500);
const rep = answers.filter((a) => a.startsWith('/api/replay'));
// (the room judges a drive in this order: its gates, crashes, the car, the course's own rules (worker/rxcheck.js), and last the lap's time by
// the server's own clock, which the bot outruns: refused for that alone, all before it passed)
check(replays.length >= 1 && rep.length >= 1 && rep.every((a) => /replay refused: clock/.test(a)), 'the record\'s drive passes the room\'s gates, car check and course rules (refused only for the clock, which the bot outruns)', rep.join(' | ') || 'none sent');
if (mine.length) {
  // (a refused lap is gone: the same lap put in the room's table by hand, for the board)
  const l = mine[0], now = new Date().toISOString();
  sql.exec("DELETE FROM laps WHERE track = 'rx'");
  sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', 901, 'rx', 'Martin', l.car, l.ms, now, now.slice(0, 10), JSON.stringify(l.splits), l.cp, 'kb', l.ty);
  L.cache = L.rebuildBoard(); L.saveBoard();
  const bd = await (await L.fetch(new Request('https://www.linnaring.com/api/board?city=tallinn', { headers: { 'cf-connecting-ip': '10.1.2.3' } }))).json();
  check(bd.rx?.laps >= 1 && bd.rx.allTime?.length === 1, 'Tallinn\'s board has an rx part with it', JSON.stringify({ laps: bd.rx?.laps, best: bd.rx?.allTime?.[0]?.ms }));
  const n0 = kept().length;
  await L.fetch(new Request('https://www.linnaring.com/api/lap?city=tallinn', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.6' }, body: JSON.stringify({ laps: [{ ...l, ms: TAPA_LAP_MIN - 500, splits: [9000, 25000] }] }) }));
  check(kept().length === n0, `a lap under ${TAPA_LAP_MIN / 1000} s is not kept`);
  await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); });
  await p.waitForSelector('#board [data-tab="rx"]', { timeout: 20000 }).catch(() => {});
  const tabs = await p.$$eval('#board .btabs [data-tab]', (e) => e.map((x) => `${x.dataset.tab}:${x.querySelector('span').textContent.trim()}${x.classList.contains('on') ? '*' : ''}`));
  check(/rx:TAPA\*/.test(tabs.join()), 'the board opens on the TAPA tab', tabs.join());
  await p.waitForFunction(() => /LAP RECORD/.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  const head = await p.$eval('#board h2', (e) => e.textContent).catch(() => ''), txt = await p.$eval('#board', (e) => e.innerText).catch(() => '');
  check(/TAPA/.test(head) && /Martin/.test(txt) && /LAP RECORD/.test(txt), 'its table has the lap under the player\'s name', head);
}
check(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
