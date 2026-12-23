// Tapa's autocross lap in the real game (?city=tallinn; Martin, 23 Dec 2026: "create a timed lap on the autocross
// tracks ... recreate the 2023 autokross tapa etapp track"; tools/tapa/cross/README.md, src/world/tln/tapacross.js,
// src/race/taparules.js, the course src/race/tapacross.json; Tallinn's room's track 'rx', as the rallycross is Pärnu's):
//  - a Tallinn page without the town (?tapa=0) knows nothing of it: no button, no tab, none of its files asked for;
//  - its button puts the car on the start straight on gravel tyres, its panel up; H comes back there;
//  - the course: clay (gravel to a wheel) from border to border, nothing solid on it, no tyre lying over a border;
//  - the tyres along it give when a car drives into them, and stand where they were after the garage;
//  - it is for practice (Martin, 24 Dec 2026: "remove autocross from the garage menu as a separate track. keep the timing,
//    but show that it is practice mode and do not save lap times as of yet"; TAPA_PRACTICE in src/race/tapapractice.js):
//    no card in the garage, DRIVE there goes back to it, the panel says PRACTICE, a bot's laps are timed and neither
//    posted nor kept in the browser, no TAPA tab, and Tallinn's room (a Lobby over node:sqlite) keeps none posted by hand;
//  - its rules on the page: four wheels half a metre past the edge cost seconds, the wrong way is told and ends the lap,
//    a corner skipped ends it (all of them, without a page: node tools/tapa-cuts-test.mjs);
//  - the minimap has the ring on it;
//  - every way out (the other tracks' buttons, H) ends a lap that is on.
// Ends with exit code 1 when one does not hold.
//   vite dev server on :5198 (PORT=...), then node tools/tapa-cross-test.mjs [part=course|ways|laps]        (about 6 minutes, a part 2)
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
const { TAPA_RX: R } = await import(root + '/src/race/taparules.js');
const { TAPA_PRACTICE } = await import(root + '/src/race/tapapractice.js');
const part = (process.argv.find((a) => a.startsWith('part=')) || '').slice(5), does = (n) => !part || part === n;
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
const posted = [], errs = [];
async function open(q) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), asked = [];
  await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Martin'); sessionStorage.setItem('seeded', '1'); } });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), at = u.pathname, post = r.request().method() === 'POST', here = u.searchParams.get('city') === 'tallinn';
    if (['/api/lap', '/api/replay', '/api/mark', '/api/line'].includes(at) && post) posted.push(at);
    if (here && ['/api/board', '/api/top'].includes(at)) {
      const res = await L.fetch(new Request(`https://www.linnaring.com${at}${u.search}`, { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
      return r.fulfill({ status: res.status, contentType: 'application/json', body: await res.text() });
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

check(TAPA_PRACTICE === true, 'the track is for practice');

// ---- a page without the town
if (does('course')) {
  const { p, ctx, asked } = await open('&tapa=0');
  const o = await p.evaluate(() => ({ place: !!__game.tapaCross(), rx: !!__game.rx }));
  check(!o.place && !o.rx && !/track-rx/.test(await buttons(p)), 'a Tallinn page without the town (?tapa=0) has no button, place or lap of it', await buttons(p));
  const mine = asked.filter((u) => /tapacross|tapapaddock|tapa-grass|cities\/tapa\.js/.test(u));
  check(!mine.length, 'and asks for none of its files', mine.slice(0, 3).join(' '));
  await ctx.close();
}

// ---- its button, the spawn, H
const { p } = await open('');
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
if (does('course')) {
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
}

// ---- practice: no card of its own in the garage, and DRIVE there comes back to it
if (does('course')) {
  if (await p.evaluate(() => __game.mode === 'drive')) await p.keyboard.press('g');
  await p.waitForFunction(() => __game.mode !== 'drive', null, { timeout: 30000 }).catch(() => {});
  await p.waitForTimeout(1500);
  const g = await p.evaluate(() => ({ cards: [...document.querySelectorAll('#trackpick [data-track]')].map((e) => `${e.dataset.track}${e.classList.contains('on') ? '*' : ''}`).join(), all: document.querySelector('#trackpick')?.innerText || '', drive: document.querySelector('#drive')?.innerText || '' }));
  check(g.all && !/TAPA|AUTOCROSS/.test(g.all) && /PIRITA/.test(g.all), 'no card of it in the garage', g.all.replace(/\s+/g, ' ').slice(0, 90));
  check(!/\*/.test(g.cards) && /TAPA AUTOCROSS/.test(g.drive), 'from there no card is lit and DRIVE says where it goes', `${g.cards} | ${g.drive.replace(/\s+/g, ' ')}`);
  await p.keyboard.press('g'); await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 60000 }).catch(() => {});
  await p.waitForTimeout(1500);
  const at = await p.evaluate(() => ({ on: __game.rx.on, mode: __game.mode }));
  check(at.on && at.mode === 'drive', 'and DRIVE comes back to it', `${at.mode}, the lap's ground ${at.on ? 'under the car' : 'NOT under it'}`);
}

// ---- the rules on the page, a drive laid by hand through the lap's clock (metres along the lap, metres off its middle)
if (does('laps')) {
  const o = await p.evaluate(async () => {
    const { TAPA_RX: Q } = await import('/src/race/taparules.js'), g = __game, rx = g.rx, N = Q.N, was = g.car, car = Object.create(was);      // (a car of the test's own: the game's stands where it is)
    let t = was.time;
    const msg = () => document.querySelector('#rxlap .msg').textContent, out = {};
    const go = (i, m, s = 1) => { const k = ((i % N) + N) % N; Object.assign(car, { x: Q.P[k][0] + Q.NX[k] * m, z: Q.P[k][1] + Q.NZ[k] * m, yaw: Math.atan2(-Q.NZ[k] * s, -Q.NX[k] * s), time: t += 0.05 }); rx.update(car, car.spec.id, car.spec.short, 'kb'); };
    const from = () => { rx.teleported(); for (let i = Q.FINISH_I - 12; i < Q.FINISH_I + 230; i++) go(i, 0); return rx.running; };
    const F = Q.FINISH_I + 230, W = 0.8;                                       // (W: half a car and a little: the wheel nearest the track is this much nearer)
    out.ran = from();
    for (let i = F; i < F + 20; i++) go(i, Q.WL[i] + W + 0.3); out.free = msg();
    for (let i = F + 20; i < F + 30; i++) go(i, 0);
    for (let i = F + 30; i < F + 50; i++) go(i, Q.WL[i] + W + 0.9); out.two = msg();
    from();
    for (let i = F; i < F + 20; i++) go(i, Q.WL[i] + W + 1.9); out.five = msg();
    from();
    for (let i = F; i > F - 30; i--) go(i, 0, -1); out.back = msg(); out.still = rx.running;
    for (let i = F - 30; i > F - 60; i--) go(i, 0, -1); out.gone = !rx.running; out.cancel = msg();
    from();
    { const a = Q.P[F], b = Q.P[F + 200], n = 60; for (let k = 0; k <= n; k++) { Object.assign(car, { x: a[0] + (b[0] - a[0]) * k / n, z: a[1] + (b[1] - a[1]) * k / n, time: t += 0.05 }); rx.update(car, car.spec.id, car.spec.short, 'kb'); } for (let i = F + 200; i < F + 300; i++) go(i, 0); }
    out.cut = !rx.running; out.cutSay = msg();
    rx.teleported();
    return out;
  });
  check(o.ran && !/LIMITS/.test(o.free), 'a car 0.3 m past the border is still on the track', o.free);
  check(/TRACK LIMITS · \+2 S/.test(o.two), '0.9 m past it with all four wheels: 2 s', o.two);
  check(/TRACK LIMITS · \+5 S/.test(o.five), '1.9 m past it: 5 s', o.five);
  check(o.still && /WRONG WAY \d+ \/ 50 M/.test(o.back), '30 m back along the lap: told, the lap goes on', o.back);
  check(o.gone && /WRONG WAY/.test(o.cancel), 'and past 50 m the lap is over', o.cancel);
  check(o.cut, 'straight across to 200 m further on: the lap is over', o.cutSay);
  // the minimap: the ring's colour round the car's place
  const m = await p.evaluate(() => { const c = [...document.querySelectorAll('canvas')].find((e) => e.closest('#minimap') || e.id === 'minimap' || /mini/.test(e.className)); if (!c) return -1; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && d[i] > 190 && d[i + 1] < 90 && d[i + 2] > 130) n++; return n; });
  check(m > 150, 'the minimap has the ring on it', `${m} pixels of its colour`);
}

// ---- every way out ends a lap that is on, and TAPA brings the car back
if (does('ways')) {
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

// ---- a bot's laps: timed, shown, kept nowhere
if (does('laps')) {
await p.evaluate(async () => { const { TAPA_RX: Q } = await import('/src/race/taparules.js'); __game.place(Q.spawnPose()); });
await p.waitForTimeout(1500);
const lap = await p.evaluate(async () => {
  const { TAPA_RX: Q } = await import('/src/race/taparules.js'), g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = Q.P, N = Q.N, laps0 = rx.laps.length;
  const K = P.map((_, i) => { const a = P[(i - 6 + N) % N], m = P[i], d = P[(i + 6) % N]; let q = Math.atan2(d[1] - m[1], d[0] - m[0]) - Math.atan2(m[1] - a[1], m[0] - a[0]); while (q > Math.PI) q -= 2 * Math.PI; while (q < -Math.PI) q += 2 * Math.PI; return Math.abs(q) / 12; });
  let i = 0, on = false;
  for (let k = 0; k < 420 / dt && rx.laps.length < laps0 + 2; k++) {
    const w = Q.where(car.x, car.z, on ? i : undefined); i = w.i; if (Math.abs(w.off) < 5 && i < 130) on = true;
    let s = on ? 16 : 12; for (let j = 0; j < 100; j += 2) s = Math.min(s, Math.sqrt(1.9 / Math.max(K[(i + j) % N], 1e-3) + 2 * 2.2 * j));
    const t = on ? P[(i + 4 + Math.round(Math.abs(car.vx) * 0.4)) % N] : P[104], slide = Math.hypot(car.vx, car.vy) > 4 ? Math.atan2(car.vy, Math.max(1, car.vx)) : 0;
    let d = Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1 - Math.min(0.85, Math.abs(slide) * 1.6), (s - car.vx) * 0.35)), down: car.vx > s + 1 ? Math.min(0.75, (car.vx - s) * 0.25) : 0, steer: Math.max(-1, Math.min(1, d * 1.5 + slide * 1.2 - (car.r || 0) * 0.12)) });
    rx.update(car, car.spec.id, car.spec.short, 'kb');
  }
  return rx.laps.slice(laps0);
});
check(lap.length >= 2, 'a bot\'s laps are timed', lap.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''}`).join(', '));
const panel = await p.$eval('#rxlap', (e) => e.innerText.replace(/\s+/g, ' '));
check(/PRACTICE · TIMES ARE NOT SAVED/.test(panel) && /THIS VISIT/.test(panel), 'the panel says it is practice and shows the visit\'s best', panel.slice(0, 120));
await p.waitForTimeout(6000);
const store = await p.evaluate(() => Object.keys(localStorage).filter((k) => /rxLaps/.test(k) || /"rx"/.test(localStorage.getItem(k) || '')));
check(!posted.length && !store.length, 'nothing of them is posted or kept in the browser', [...posted, ...store].join(', '));
await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); });
await p.waitForSelector('#board .btabs [data-tab]', { timeout: 20000 }).catch(() => {});
const tabs = await p.$$eval('#board .btabs [data-tab]', (e) => e.map((x) => `${x.dataset.tab}:${x.querySelector('span').textContent.trim()}${x.classList.contains('on') ? '*' : ''}`));
check(tabs.length >= 2 && !/rx/.test(tabs.join()), 'LAP TIMES has no TAPA tab', tabs.join());
// the room: a lap posted by an older page is answered and not kept
const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`, k = `${body}.${await L.sign(body)}`, ms = 78123;
const res = await L.fetch(new Request('https://www.linnaring.com/api/lap?city=tallinn', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.6' }, body: JSON.stringify({ laps: [{ id: 'x1', track: 'rx', name: 'Martin', car: 'm3', ms, splits: [25000, 52000], cp: R.CPS.join(','), k, ty: 'gravel', at: new Date().toISOString() }] }) }));
const kept = db.prepare("SELECT COUNT(*) AS n FROM laps WHERE track = 'rx'").all()[0].n;
check(res.status === 200 && !kept, 'Tallinn\'s room answers a posted lap and keeps none', `${res.status} ${(await res.text()).slice(0, 90)}, ${kept} kept`);
}
check(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
