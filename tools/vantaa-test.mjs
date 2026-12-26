// Vantaa's kart track in the real game (?city=helsinki&fin=1; Martin, 24 Dec 2026: "Vantaa kart track. It is situated right beside the
// airport ... Also add drift to Vantaa kart with same approach as in rapla. Rapca steering angles and quickness for the whole kart
// track too"; tools/hel/vantaa/README.md, src/world/hel/vantaa.js, src/race/vantaarules.js, the course src/race/vantaa.json; Helsinki's
// room's track 'rx', as the rallycross is Pärnu's):
//  - with &vantaa=0 a Helsinki page has no button of it and asks for none of its files;
//  - the star on the big map puts the car before the line, its panel up; H comes back there;
//  - it is a practice track (src/race/vantaapractice.js; Martin, 26 Dec 2026): no button, no card in the garage, no tab on LAP TIMES, a
//    lap's result up for 5 s under PRACTICE and kept nowhere (a timed track again: its button, card, boards and the post to the room);
//  - the course: tarmac from line to line, grass a hand's breadth past it or past a kerb, nothing solid on it, no tyre over a line;
//  - a kerb lifts the car by what is drawn; its ground has the tilt the height model has;
//  - the tyre walls give when a car drives into them, hold it, and stand where they were after the garage;
//  - the whole track has Rapla's lock and Rapla's steering speed, the road to the city the town's own;
//  - its rules on the page: all four wheels past the line cost seconds, the wrong way is told and ends the lap, a cut ends it;
//  - a robot's laps are timed, its slides counted, nothing of them kept or sent, and Helsinki's room keeps none sent by an older page;
//  - every way out (THUNDER's button, H, the garage) ends a lap that is on.
// (the rules by themselves: node tools/tapa-cuts-test.mjs track=vantaa, the drift score's: node tools/drift-score-test.mjs)
// Ends with exit code 1 when one does not hold.
//   vite dev server on :5198 (PORT=...), then node tools/vantaa-test.mjs [part=course|ways|laps]        (about 5 minutes, a part 2)
import { createRequire, register } from 'node:module';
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
const { VANTAA_RX: R } = await import(root + '/src/race/vantaarules.js'), { VANTAA_PRACTICE: PRACTICE } = await import(root + '/src/race/vantaapractice.js');
const part = (process.argv.find((a) => a.startsWith('part=')) || '').slice(5), does = (n) => !part || part === n;
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

// Helsinki's room
const { Lobby } = await import(root + '/worker/index.js');
globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n }), db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const L = new Lobby({ id: idOf('helsinki'), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => null, waitUntil() {}, blockConcurrencyWhile: (f) => f() },
  { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
check(L.city === 'helsinki', 'Helsinki\'s room knows its city', L.city);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], errs = [];
async function open(q) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }), asked = [];
  await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Martin'); sessionStorage.setItem('seeded', '1'); } });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), at = u.pathname;
    if (r.request().method() === 'POST') posted.push({ at, body: r.request().postData() || '' });
    if (u.searchParams.get('city') === 'helsinki' && ['/api/board', '/api/top', '/api/drifts'].includes(at)) {
      const res = await L.fetch(new Request(`https://www.linnaring.com${at}${u.search}`, { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
      return r.fulfill({ status: res.status, contentType: 'application/json', body: await res.text() });
    }
    if (at === '/api/name') return r.fulfill({ json: { name: 'Martin' } });
    if (at === '/api/lap') return r.fulfill({ json: { ok: true, laps: [] } });
    return r.fulfill({ json: {} });
  });
  const p = await ctx.newPage();
  p.on('request', (r) => asked.push(r.url()));
  p.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message); });
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=helsinki&fin=1&linelog=0&q=low${q}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
  await p.waitForFunction(() => [...document.querySelectorAll('[data-act^="track-"]')].some((e) => e.getBoundingClientRect().width > 0), null, { timeout: 90000 }).catch(() => {});
  return { p, ctx, asked };
}
const buttons = (p) => p.evaluate(() => [...document.querySelectorAll('[data-act^="track-"]')].filter((e) => e.getBoundingClientRect().width > 0).map((e) => `${e.dataset.act}:${e.textContent.trim()}`).join());

// ---- the page without it
if (does('ways')) {
  const { p, ctx, asked } = await open('&vantaa=0');
  const o = await p.evaluate(() => ({ place: !!__game.vantaa(), rx: !!__game.rx }));
  check(!o.place && !o.rx && !/track-rx/.test(await buttons(p)), 'with &vantaa=0 no button, place or lap of it', await buttons(p));
  const mine = asked.filter((u) => /bake\/vantaa|vantaa-(grass|kerbs)/.test(u));
  check(!mine.length, 'and none of its files asked for', mine.slice(0, 3).join(' '));
  await ctx.close();
}

// ---- its button, the spawn, H
const { p } = await open('');
check(/track-toome:HELSINKI THUNDER/.test(await buttons(p)) && /track-rx:VANTAA KART/.test(await buttons(p)) === !PRACTICE, `${PRACTICE ? 'no' : 'a'} VANTAA KART button beside HELSINKI THUNDER`, await buttons(p));
// (the way there: its star on the big map, as a tap on it goes)
const toStar = () => p.evaluate(() => { const s = __game.spots.find((q) => q.id === 'vantaa'); if (s) __game.dropAt(s.x, s.z, s); return s?.name || ''; });
const star = await toStar();
check(star === 'Vantaa kart track', 'its star on the big map', star);
await p.waitForFunction(() => __game.rx.on, null, { timeout: 60000 }).catch(() => {});
await p.waitForFunction(() => __game.vantaa().info().done, null, { timeout: 90000 }).catch(() => {});
const start = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, on: __game.rx.on, panel: document.querySelector('#rxlap')?.innerText || '', ...__game.vantaa().info() }));
check(Math.hypot(start.x - R.spawnPose().x, start.z - R.spawnPose().z) < 1.5 && start.on && start.done, 'it puts the car before the line, the lap\'s panel up, the place built', `${start.x.toFixed(1)}, ${start.z.toFixed(1)} ${start.panel.replace(/\s+/g, ' ').slice(0, 60)}`);
await p.evaluate(async () => { const g = __game, { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'); g.car.x = Q.P[600][0]; g.car.z = Q.P[600][1]; g.car.y = g.world.heightAt(g.car.x, g.car.z); });
await p.waitForTimeout(1200);
await p.keyboard.press('h');
await p.waitForTimeout(2000);
const h = await p.evaluate(() => [__game.car.x, __game.car.z]);
check(Math.hypot(h[0] - R.spawnPose().x, h[1] - R.spawnPose().z) < 1.5, 'H from the far side of the lap comes back there', h.map((v) => v.toFixed(1)).join(', '));

// ---- the course: its ground, its edge, what stands on it, the kerbs, the tyres beside it
if (does('course')) {
  const c = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), { KERBS, kerbHeight } = await import('/src/world/hel/vantaakerbs.js'), T = await import('/src/world/hel/vantaatrack.js');
    const w = __game.world, P = Q.P, N = Q.N, o = { off: [], over: [], on: [], tyres: [], lift: [], n: 0, kerbs: KERBS.length };
    for (let q = 0; q < N; q += 300) await w.loadAround(P[q][0], P[q][1], 400);
    const S = (x, z) => w.surfaceAt(x, z, w.heightAt(x, z));
    let grass = 0, tar = 0;
    for (let j = 0; j < N; j++) {
      const t = [], s = [];
      for (let m = -1; m <= 1.001; m += 0.25) {
        const half = m > 0 ? Q.WL[j] : Q.WR[j], k = m * (half - 0.05), x = P[j][0] + Q.NX[j] * k, z = P[j][1] + Q.NZ[j] * k;
        if (S(x, z) !== 1) o.off.push(`${j}:${k.toFixed(1)}`);
        if (w.sdfAt(x, z) < 0.5) o.on.push(`wall ${j} ${k.toFixed(0)}`);
      }
      // (how far out the tarmac, or a kerb's back, really ends: what a wheel meets 15 cm past it)
      for (const side of [1, -1]) {
        const e = T.tarmacEdge(j, side); let back = 0;
        for (const K of KERBS) if (K.side === side && ((j >= K.from - 1 && j <= K.to + 1) || (j + N >= K.from - 1 && j + N <= K.to + 1))) back = Math.max(back, K.ends);
        const b0 = T.border(j, side), d0 = Math.hypot(e[0] - b0[0], e[1] - b0[1]), d = Math.max(d0, back) + 0.15, [x, z] = T.border(j, side, d), near = Math.abs(T.find(x, z).out - d) < 0.3;
        if (near) { if (S(x, z) === 1) { tar++; o.over.push(`${j}${side > 0 ? 'L' : 'R'}`); } else grass++; }
      }
      w.trunksNear(P[j][0], P[j][1], 12, t); w.solidsNear(P[j][0], P[j][1], 12, s);
      for (let k = 0; k < t.length; k += 3) if (Q.inCorridor(t[k], t[k + 1])) o.on.push(`trunk ${j}`);
      for (const q of s) { const c = Math.cos(q.yaw), n = Math.sin(q.yaw); for (const [a, d] of [[1, 1], [1, -1], [-1, 1], [-1, -1], [0, 1], [0, -1]]) { const x = q.x + a * q.hx * c + d * q.hz * n, z = q.z - a * q.hx * n + d * q.hz * c; if (Q.inCorridor(x, z)) o.on.push(`solid ${j}`); } }
    }
    o.grass = grass; o.tar = tar;
    for (const t of __game.vantaa().tyres.list) { o.n++; const f = T.find(t.x, t.z); if (f.i >= 0 && f.out < (t.kind > 1 ? 0.5 : 0.31) - 0.02) o.tyres.push(`${f.i}:${f.out.toFixed(2)}`); }
    // the kerbs: how high the ground is across each one's middle over what it is without
    for (const K of KERBS) { const m = Math.round((K.from + K.to) / 2); let top = 0, x = 0, z = 0; for (let d = -0.6; d < 1.7; d += 0.05) { const q = T.border(((m % N) + N) % N, K.side, d), v = kerbHeight(q[0], q[1]); if (v > top) { top = v; x = q[0]; z = q[1]; } } o.lift.push([top, w.heightAt(x, z), S(x, z)]); }
    // the tilt across the track at each bend's middle, from line to line, % down to the left
    o.tilt = [[188, 'R'], [718, 'R'], [1132, 'L'], [952, 'R'], [543, 'L']].map(([j, way]) => { const l = T.border(j, 1, -0.4), r = T.border(j, -1, -0.4); return `${j} ${way} ${((w.heightAt(r[0], r[1]) - w.heightAt(l[0], l[1])) / Math.hypot(l[0] - r[0], l[1] - r[1]) * 100).toFixed(1)} %`; });
    return o;
  });
  check(c.off.length < 4, 'tarmac from line to line', c.off.length ? `${c.off.length} points are not: ${c.off.slice(0, 6).join(' ')}` : '');
  check(c.grass > 1500, 'grass or gravel 15 cm past the tarmac or a kerb\'s back', `${c.grass} places, ${c.tar} where other tarmac joins: ${c.over.slice(0, 1)}..${c.over.slice(-1)}`);
  check(!c.on.length, 'no wall, trunk or solid thing on it', [...new Set(c.on)].slice(0, 8).join(', '));
  check(c.n > 1500 && !c.tyres.length, `${c.n} stacks of tyres beside it, none over a line`, c.tyres.slice(0, 8).join(' '));
  check(c.lift.every(([t, , s]) => t > 0.02 && t < 0.12 && s === 1), `each of its ${c.kerbs} kerbs is raised, tarmac to a wheel`, c.lift.map(([t]) => (t * 100).toFixed(1)).join(' '));
  console.log(`     the tilt from line to line, down to the left: ${c.tilt.join(', ')}`);

  // a car over the biggest kerb at walking pace: its wheels go up by the kerb's height
  const up = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), { KERBS, kerbHeight } = await import('/src/world/hel/vantaakerbs.js'), T = await import('/src/world/hel/vantaatrack.js'), g = __game, car = g.car;
    const K = KERBS.reduce((a, k) => (k.to - k.from > a.to - a.from ? k : a)), m = Math.round((K.from + K.to) / 2) % Q.N, q = T.border(m, K.side, 0.45), f = [Q.NZ[m] * -1, Q.NX[m]];
    let top = 0; for (let d = -0.6; d < 1.7; d += 0.05) { const e = T.border(m, K.side, d); top = Math.max(top, kerbHeight(e[0], e[1])); }
    // (across it, square: the car's place moved by hand over the middle of the kerb, the physics settling it)
    const set = (d) => { const e = T.border(m, K.side, d); Object.assign(car, { x: e[0], z: e[1], y: g.world.heightAt(e[0], e[1]), yaw: Math.atan2(f[0], -f[1]), vx: 0, vy: 0, yawRate: 0 }); for (let k = 0; k < 60; k++) g.sim(1 / 60, { up: 0, down: 0, steer: 0 }); return car.y; };
    const y0 = set(-3), at = g.world.heightAt(car.x, car.z), a = y0 - at;
    const y1 = set(0.45), bare = (() => { const e = T.border(m, K.side, 0.45); return g.world.heightAt(e[0], e[1]) - kerbHeight(e[0], e[1]); })();
    return { over: y1 - bare - a, top, m };
  });
  check(up.over > up.top * 0.25 && up.over < up.top * 1.3, 'a car standing on a kerb stands higher by it', `${(up.over * 100).toFixed(1)} cm at the car's middle, the kerb ${(up.top * 100).toFixed(1)} cm`);

  // into a tyre wall
  const push = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), g = __game, car = g.car, { list } = g.vantaa().tyres;
    const ok = (t) => { if (t.kind > 1) return false; const q = Q.where(t.x, t.z); return q.i >= 0 && Math.abs(q.off) < 14 && t.run.ids?.length !== 0; }, C = list.filter(ok), t = C[Math.floor(C.length / 3)], q = Q.where(t.x, t.z), P = Q.P[q.i], l = Math.hypot(t.x - P[0], t.z - P[1]), ux = (t.x - P[0]) / l, uz = (t.z - P[1]) / l;
    const runs = g.vantaa().tyres.runs, moved = () => runs.reduce((n, r) => { for (let k = 0; k < r.W.n; k++) if (Math.hypot(r.W.dx[k], r.W.dz[k]) > 0.03) n++; return n; }, 0);
    Object.assign(car, { x: P[0], z: P[1], y: g.world.heightAt(P[0], P[1]), yaw: Math.atan2(ux, -uz), vx: 15, vy: 0, yawRate: 0 });
    let far = 0;
    for (let k = 0; k < 150; k++) { g.sim(1 / 60, { up: 0, down: 0, steer: 0 }); far = Math.max(far, (car.x - P[0]) * ux + (car.z - P[1]) * uz); }
    window.__moved = moved;
    await new Promise((r) => setTimeout(r, 1200));
    return { n: moved(), most: runs.reduce((m, r) => { for (let k = 0; k < r.W.n; k++) m = Math.max(m, Math.hypot(r.W.dx[k], r.W.dz[k])); return m; }, 0), v: car.vx, far: far + car.halfLen - l };
  });
  await p.keyboard.press('g');
  await p.waitForFunction(() => __game.mode !== 'drive', null, { timeout: 30000 }).catch(() => {});
  await p.waitForTimeout(1500);
  const left = await p.evaluate(() => __moved());
  check(push.n >= 1 && push.most > 0.05 && push.far < 1.4, 'a car at 54 km/h moves the wall\'s stacks and is held by it', `${push.n} moved, ${push.most.toFixed(2)} m at most, its nose ${push.far.toFixed(2)} m past the stack's middle, ${(push.v * 3.6).toFixed(0)} km/h after`);
  check(left === 0, 'the garage stands them where they were', `${left} still moved`);
  // the garage: its card, picked while the car is there
  const g = await p.evaluate(() => ({ cards: [...document.querySelectorAll('#trackpick [data-track]')].map((e) => `${e.dataset.track}${e.classList.contains('on') ? '*' : ''}`).join(), all: document.querySelector('#trackpick')?.innerText || '', drive: document.querySelector('#drive')?.innerText || '' }));
  if (PRACTICE) check(!/rx|\*/.test(g.cards) && /THUNDER/.test(g.all) && !/VANTAA/.test(g.all) && /VANTAA KART/.test(g.drive), 'no card of it in the garage, none lit, and DRIVE says where it goes back to', `${g.cards} | ${g.drive.replace(/\s+/g, ' ')}`);
  else check(/rx\*/.test(g.cards) && /VANTAA/.test(g.all), 'its card in the garage, lit', `${g.cards} | ${g.all.replace(/\s+/g, ' ').slice(0, 80)} | ${g.drive.replace(/\s+/g, ' ')}`);
  await p.click('#drive'); await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 60000 }).catch(() => {});
  await p.waitForTimeout(2500);

  // Rapla's lock and quickness over the whole track, the town's own out on the road
  const lock = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), w = __game.world, deg = (v) => Math.round((v || 0) * 180 / Math.PI);
    const at = (x, z) => { w.lockZone(x, z); return [w.oppLock, w.oppLockRwd, w.oppLockHot, w.oppRate].map(deg).join('/'); };
    const s = new Set(); for (let j = 0; j < Q.N; j += 5) for (const m of [-9, 0, 9]) s.add(at(Q.P[j][0] + Q.NX[j] * m, Q.P[j][1] + Q.NZ[j] * m));
    return { track: [...s].join(' '), far: at(-900, -8700), from: deg(w.oppFrom) };
  });
  check(lock.track === '60/70/85/70' && lock.from === 20, 'Rapla\'s lock and steering speed on every metre of it and beside it', `${lock.track} from ${lock.from} degrees of slide`);
  check(/^50\/50\/50\/0$/.test(lock.far), 'the town\'s own away from it', lock.far);
}

// ---- the rules on the page, a drive laid by hand through the lap's clock (metres along the lap, metres to the left of its middle)
if (does('laps')) {
  const o = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), g = __game, rx = g.rx, N = Q.N, was = g.car, car = Object.create(was);      // (a car of the test's own: the game's stands where it is)
    let t = was.time;
    const msg = () => document.querySelector('#rxlap .msg').textContent, out = {};
    const go = (i, m, s = 1) => { const k = ((i % N) + N) % N; Object.assign(car, { x: Q.P[k][0] + Q.NX[k] * m, z: Q.P[k][1] + Q.NZ[k] * m, yaw: Math.atan2(-Q.NZ[k] * s, -Q.NX[k] * s), time: t += 0.05 }); rx.update(car, car.spec.id, car.spec.short, 'kb'); };
    const F = Q.FINISH_I + 230, W = 0.85, from = () => { rx.teleported(); for (let i = Q.FINISH_I - 12; i < F; i++) go(i, 0); return rx.running; };
    out.ran = from();
    for (let i = F; i < F + 8; i++) go(i, Q.WL[i] + W); out.free = msg();
    for (let i = F + 8; i < F + 12; i++) go(i, 0);
    for (let i = F + 12; i < F + 20; i++) go(i, Q.WL[i] + W + 0.7); out.two = msg();
    from();
    for (let i = F; i < F + 8; i++) go(i, Q.WL[i] + W + 1.8); out.five = msg();
    from();
    for (let i = F; i > F - 30; i--) go(i, 0, -1); out.back = msg(); out.still = rx.running;
    for (let i = F - 30; i > F - 60; i--) go(i, 0, -1); out.gone = !rx.running; out.cancel = msg();
    from();
    { const a = Q.P[F], b = Q.P[F + 300], n = 60; for (let k = 0; k <= n; k++) { Object.assign(car, { x: a[0] + (b[0] - a[0]) * k / n, z: a[1] + (b[1] - a[1]) * k / n, time: t += 0.05 }); rx.update(car, car.spec.id, car.spec.short, 'kb'); } for (let i = F + 300; i < F + 380; i++) go(i, 0); }
    out.cut = !rx.running; out.cutSay = msg();
    rx.teleported();
    return out;
  });
  check(o.ran && !/LIMITS/.test(o.free), 'a car a wheel\'s width past the line is still on the track', o.free);
  check(/\+2 S/.test(o.two), 'all four wheels over it by more than 0.2 m: 2 s', o.two);
  check(/\+5 S/.test(o.five), 'by more than 1.2 m: 5 s', o.five);
  check(o.still && /WRONG WAY \d+ \/ 50 M/.test(o.back), '30 m back along the lap: told, the lap goes on', o.back);
  check(o.gone && /WRONG WAY/.test(o.cancel), 'and past 50 m the lap is over', o.cancel);
  check(o.cut, 'straight across to 300 m further on: the lap is over', o.cutSay);
  const m = await p.evaluate(() => { const c = [...document.querySelectorAll('canvas')].find((e) => e.closest('#minimap') || e.id === 'minimap' || /mini/.test(e.className)); if (!c) return -1; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && d[i] > 190 && d[i + 1] < 90 && d[i + 2] > 130) n++; return n; });
  check(m > 150, 'the minimap has the track on it', `${m} pixels of its colour`);
}

// ---- every way out ends a lap that is on, and its star brings the car back
if (does('ways')) {
  const begin = async () => {
    await p.evaluate(async () => { const g = __game, { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), i = Q.FINISH_I + Q.N - 9, a = Q.P[i % Q.N], b = Q.P[(i + 4) % Q.N]; await g.world.loadAround(a[0], a[1], 300); g.place({ x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }); g.car.vx = 14; });
    await p.waitForFunction(() => __game.rx.running, null, { timeout: 25000 }).catch(() => {});
    return p.evaluate(() => __game.rx.running);
  };
  const say = (o) => `${o.on ? 'still on it' : 'off it'}, lap ${o.lap ? 'STILL ON' : 'ended'}, ${o.far} m away, panel ${o.panel ? 'up' : 'down'}`;
  const s0 = [R.spawnPose().x, R.spawnPose().z];
  const seen = () => p.evaluate(([x, z]) => ({ lap: __game.rx.running, on: __game.rx.on, far: Math.round(Math.hypot(__game.car.x - x, __game.car.z - z)), panel: (document.querySelector('#rxlap')?.getBoundingClientRect().width || 0) > 0 }), s0);
  let ran = await begin();
  await p.evaluate(() => document.querySelector('[data-act="track-toome"]').click());
  await p.waitForFunction(() => !__game.rx.on && !__game.rx.running, null, { timeout: 40000 }).catch(() => {});
  await p.waitForTimeout(1500);
  let o = await seen();
  check(ran && !o.lap && !o.on && !o.panel && o.far > 3000, 'HELSINKI THUNDER in the middle of a lap', say(o));
  await toStar();
  await p.waitForFunction(() => __game.rx.on, null, { timeout: 40000 }).catch(() => {});
  await p.waitForTimeout(1500);
  o = await seen();
  check(o.on && o.far < 3 && !o.lap && o.panel, 'and its star from there', say(o));
  ran = await begin();
  await p.keyboard.press('h'); await p.waitForTimeout(2000);
  o = await seen();
  check(ran && !o.lap && o.on && o.far < 3, 'H in the middle of a lap: the lap ends, the car before the line', say(o));
  ran = await begin();
  await p.keyboard.press('g');
  await p.waitForFunction(() => __game.mode !== 'drive', null, { timeout: 30000 }).catch(() => {});
  await p.waitForTimeout(500);
  o = await seen();
  check(ran && !o.lap, 'the garage in the middle of a lap ends it', say(o));
  await p.click('#drive'); await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 60000 }).catch(() => {});
}

// ---- a robot's laps: timed, its slides counted, kept nowhere (or, a timed track, sent to the room)
if (does('laps')) {
  await p.evaluate(async () => { const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'); __game.place(Q.spawnPose()); });
  await p.waitForTimeout(1500);
  const lap = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = Q.P, N = Q.N, laps = [];
    const K = P.map((_, i) => { const a = P[(i - 5 + N) % N], m = P[i], d = P[(i + 5) % N]; let q = Math.atan2(d[1] - m[1], d[0] - m[0]) - Math.atan2(m[1] - a[1], m[0] - a[0]); while (q > Math.PI) q -= 2 * Math.PI; while (q < -Math.PI) q += 2 * Math.PI; return Math.abs(q) / 10; });
    let i = Q.SPAWN_I, worst = 0, top = 0;
    for (let k = 0; k < 300 / dt && laps.length < 2; k++) {
      const w = Q.where(car.x, car.z, i); i = w.i; worst = Math.max(worst, Math.abs(w.off)); top = Math.max(top, car.vx);
      let s = 22; for (let j = 0; j < 80; j += 2) s = Math.min(s, Math.sqrt(3.4 / Math.max(K[(i + j) % N], 1e-3) + 2 * 3.2 * j));
      const t = P[(i + Math.round(3 + Math.abs(car.vx) * 0.32)) % N], slide = Math.hypot(car.vx, car.vy) > 4 ? Math.atan2(car.vy, Math.max(1, car.vx)) : 0;
      let d = Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      g.sim(dt, { up: Math.max(0, Math.min(1 - Math.min(0.8, Math.abs(slide) * 1.4), (s - car.vx) * 0.4)), down: car.vx > s + 0.6 ? Math.min(0.9, (car.vx - s) * 0.6) : 0, steer: Math.max(-1, Math.min(1, d * 3 + slide)) });
      rx.update(car, car.spec.id, car.spec.short, 'kb');
      if (rx.last && rx.last !== laps[laps.length - 1]) laps.push(rx.last);
    }
    // (stood still over the line: the last lap's result is up now, and how long is counted below)
    car.vx = car.vy = car.yawRate = 0;
    // (timed against a clock of 5 s started with it: software drawing holds every timer of the page up alike)
    window.__up = [performance.now(), 0, 0];
    setTimeout(() => { window.__up[2] = performance.now(); }, 5000);
    const pill = document.querySelector('#rxsplit'), text = pill.innerText.replace(/\s+/g, ' ');
    const look = () => { if (pill.classList.contains('hidden')) window.__up[1] = performance.now(); else requestAnimationFrame(look); };
    look();
    return { laps, worst, top, text, kept: rx.laps.length };
  });
  check(lap.laps.length >= 2 && lap.laps.every((l) => !l.pen), 'a robot\'s laps are timed, no seconds added', `${lap.laps.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''}`).join(', ')}, ${(lap.top * 3.6).toFixed(0)} km/h at most, ${lap.worst.toFixed(1)} m off the middle at most`);
  await p.waitForTimeout(1500);
  const panel = await p.$eval('#rxlap', (e) => e.innerText.replace(/\s+/g, ' '));
  await p.waitForFunction(() => window.__up[1] && window.__up[2], null, { timeout: 20000 }).catch(() => {});
  const stood = await p.evaluate(() => (window.__up[1] - window.__up[0]) / 1000), late = await p.evaluate(() => (window.__up[2] - window.__up[0]) / 1000);
  if (PRACTICE) {
    check(/^PRACTICE LAP \d:\d\d\.\d\d DRIFT [\d\s]+$/.test(lap.text) && stood > 4.5 && stood < late + 1.5, 'the lap\'s time and drift score stand for some 5 s', `${lap.text}, ${stood.toFixed(1)} s, a clock of 5 s here ${late.toFixed(1)}`);
    check(/VANTAA KART ?\d:\d\d\.\d\d PRACTICE · TIMES ARE NOT SAVED/.test(panel) && !/BEST|THIS VISIT|RECORD/.test(panel), 'the panel says PRACTICE under the clock and has no best', panel.slice(0, 120));
  }
  await p.waitForTimeout(6000);
  const mine = posted.filter((q) => q.at === '/api/lap').flatMap((q) => { try { return JSON.parse(q.body).laps || []; } catch { return []; } });
  if (!PRACTICE) check(mine.some((l) => l.track === 'rx'), 'and posted to Helsinki\'s room as its track rx', mine.map((l) => `${l.track} ${l.ms}`).join(', '));
  else {
    const sent = posted.filter((q) => /lap|replay|mark|line|drift/.test(q.at)).map((q) => q.at);
    const store = await p.evaluate(() => Object.keys(localStorage).filter((k) => /rxLaps/.test(k) || /"rx"/.test(localStorage.getItem(k) || '')));
    check(!sent.length && !store.length && !lap.kept, 'nothing of them is posted, or kept in the browser or on the page', [...sent, ...store, lap.kept].join(', '));
    await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); });
    await p.waitForSelector('#board h2', { timeout: 20000 }).catch(() => {});
    const bd = await p.evaluate(() => ({ tabs: [...document.querySelectorAll('#board .btabs [data-tab]')].map((x) => `${x.dataset.tab}:${x.textContent.trim()}`).join(), all: document.querySelector('#board')?.innerText || '' }));
    check(bd.all && !/rx|drift/.test(bd.tabs) && !/VANTAA|DRIFT/.test(bd.all) && /THUNDER/.test(bd.all), 'LAP TIMES has no VANTAA KART and no DRIFT tab', `${bd.tabs || 'no tabs'} | ${bd.all.replace(/\s+/g, ' ').slice(0, 90)}`);
    await p.evaluate(() => __game.board().hide?.());
    // the room: a lap posted by an older page is answered and not kept, and it has no drift board
    const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`, k = `${body}.${await L.sign(body)}`, ask = (path, o) => L.fetch(new Request(`https://www.linnaring.com${path}?city=helsinki`, { ...o, headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.6' } }));
    const res = await ask('/api/lap', { method: 'POST', body: JSON.stringify({ laps: [{ id: 'x1', track: 'rx', name: 'Martin', car: 'm3', ms: 78123, splits: [25000, 52000], cp: R.CPS.join(','), k, ty: 'road', at: new Date().toISOString() }] }) });
    const kept = db.prepare("SELECT COUNT(*) AS n FROM laps WHERE track = 'rx'").all()[0].n, top = (await (await ask('/api/drifts', {})).json()).top;
    check(res.status === 200 && !kept && Array.isArray(top) && !top.length, 'Helsinki\'s room answers a posted lap and keeps none, and has no drift board', `${res.status} ${(await res.text()).slice(0, 90)}, ${kept} kept`);
  }
  // a slide round the wide left hander: counted on the drift score
  const slid = await p.evaluate(async () => {
    const { VANTAA_RX: Q } = await import('/src/race/vantaarules.js'), g = __game, rx = g.rx, was = g.car, car = Object.create(was); let t = was.time + 100, top = 0;
    rx.teleported();
    for (let i = Q.FINISH_I - 12; i < Q.FINISH_I + 160; i++) { const k = ((i % Q.N) + Q.N) % Q.N, tail = i > 60 && i < 140 ? 0.6 : 0, v = 14; Object.assign(car, { x: Q.P[k][0], z: Q.P[k][1], yaw: Math.atan2(-Q.NZ[k], -Q.NX[k]) - tail, vx: v * Math.cos(tail), vy: v * Math.sin(tail), time: t += 1 / v }); rx.update(car, car.spec.id, car.spec.short, 'kb'); top = Math.max(top, rx.drift?.pts || 0); }
    const say = document.querySelector('#rxlap')?.innerText.replace(/\s+/g, ' ') || '';
    rx.teleported();
    return { top, say };
  });
  check(/DRIFT .*\+[1-9]\d{2}/.test(slid.say), 'a slide of 80 m is counted on the drift score', slid.say.slice(0, 140));
}
check(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
