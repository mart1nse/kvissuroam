// Ahvenisto's three tracks on their one start line, and its rallycross (Martin, 25 Dec 2026: "start whichever trac you want going
// over the start line and thien yiyu have options where turn by your won. without separate modes per se", "if you ar noticably on the
// gravel part before the drift part, then the rallycross portion of the overlapping parts is shown to you as gravel and when you are
// drifting you see drift", "drift score can essentially always start even on a timed regular circuit lap"). On a dev server, a robot in the 190E:
//  circuit  from the spawn over the line and round the circuit: a lap timed, nothing of the rallycross said, shown or sent;
//  rx       over the same line and off onto the first gravel: the circuit's lap ends without a word, the rallycross's clock takes its place with
//           the time since the line, the stretch shared with the drift course is gravel, its lap is timed at the line and the next one runs; the server's
//           own check (worker/rxcheck.js, src/race/plausible.js) takes that drive and refuses a lap of the circuit in its place;
//  second   off the circuit by the second gravel alone: the gravel shows, no rallycross lap runs;
//  drift    a whole drift run (tools/fixtures/ahvenisto-run.json) with a lap on: both clocks on the screen on the straight, the lap gone in the loop,
//           the shared stretch tarmac all the while; and one that goes on along the circuit instead: the box goes, the lap goes on;
//  cases    what the line opens and what each way on from it leaves: one clock on the screen all the way, the circuit's or the rallycross's, the rallycross left half way, the
//           line backwards, wide of the road, an online race; and the tyre rows that stand on the circuit's tarmac for the rallycross alone;
//  ways     the RALLYCROSS button, H on it, AHVENISTO from it, R, and the three buttons on the page;
//  free     on the ground Martin drew beside the course (src/race/ahvrxrelax.js), the circuit's road in it too: no seconds, still its lap;
//  things   nothing solid on the rallycross's course or within 3 m of the circuit's road where it leaves and joins it.
//   node --import ./tools/draw-nothing.mjs tools/ahvenisto-rx-test.mjs [port=5198] [only=circuit,rx,...] [log=1]
//   (a minute and a half in all; Playwright. Without draw-nothing the pages are drawn too: some 5 minutes)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { carLimits, judgeDrive } from '../src/race/plausible.js';
import { dimsOf } from '../src/race/raplalimits.js';
import { CARS } from '../src/cars/specs.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const J = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url)));
const LAP = J('../src/race/ahvenisto.json'), RX = J('../src/race/ahvrx.json'), DRIFT = J('../src/world/hml/ahvenisto-drift.json'), FIX = J('./fixtures/ahvenisto-run.json');
const does = (k) => !arg.only || arg.only.split(',').includes(k);
let bad = 0;
const check = (ok, name, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note !== '' ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errs = [], posted = [];
const p = await b.newPage({ viewport: { width: 844, height: 390 } });
p.on('pageerror', (e) => errs.push(e.message));
await p.route('**/api/**', async (r) => { if (r.request().method() === 'POST') { posted.push({ at: new URL(r.request().url()).pathname, body: r.request().postData() || '' }); return r.fulfill({ json: { ok: true, laps: [] } }); } return r.continue(); });
const T0 = Date.now(), at = (w) => arg.log && console.log(`      ${w} ${((Date.now() - T0) / 1000).toFixed(0)} s`);
await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&linelog=0&q=low&fin=1&city=hameenlinna`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && __game.car && __game.ways?.(), null, { timeout: 300000 });
at('up');
await p.waitForFunction(() => { const g = __game, w = g.world; return w.ready(g.car.x, g.car.z) && w.ready(-135, 120) && w.ready(100, 100) && g.ahv()?.info().done; }, null, { timeout: 180000 });
// (and the driving screen itself: behind DRIVE's bar nothing on it can be read)
await p.waitForFunction(() => document.querySelector('#hud').getBoundingClientRect().width > 0 && !document.body.classList.contains('drivego'), null, { timeout: 60000 });
at('built');

// the robot and the page's own clocks, a step of the game each (the frame's own order: the ways, the circuit's lap, the drift runs)
await p.evaluate(({ P, RP }) => {
  const g = __game, car = g.car, dt = 1 / 60, text = (q) => { const e = document.querySelector(q); return e && e.getBoundingClientRect().width > 0 ? e.innerText.replace(/\s+/g, ' ').trim() : ''; };
  const yawAt = (L, i) => { const a = L[Math.max(0, i - 1)], c = L[Math.min(L.length - 1, i + 1)]; return Math.atan2(c[0] - a[0], -(c[1] - a[1])); };
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  window.T = {
    text, yawAt,
    // a line of points a metre or two apart as one of `step` m
    even(L, step = 4) { const o = [L[0]]; for (const q of L) if (Math.hypot(q[0] - o[o.length - 1][0], q[1] - o[o.length - 1][1]) >= step) o.push(q); return o; },
    ring(L, from, to) { const o = []; for (let i = from; i <= to; i++) o.push(L[((i % L.length) + L.length) % L.length]); return o; },
    clocks() { const c = car, id = c.spec.id, s = c.spec.short; g.ways().frame(c, id, s, 'kb', dt, null); document.body.classList.toggle('onrx', g.ways().on); g.race().update(c, id, s, 'kb'); g.driftRuns().update(c, id, s, 'kb'); g.ahv().tick(false, dt, null, c); },
    // along a line at some `lat` m/s2 across, `top` m/s at most; see(i, L): looked at every 15 steps
    drive(L, { lat = 5, top = 24, see = null, secs = 150, each = null } = {}) {
      L = T.even(L); const n = L.length; let i = 0, t = 0, was = car.vx; const hits = [];
      for (; t < secs && i < n - 2; t += dt) {
        let d = 1e9, j = i; for (let k = i; k <= Math.min(n - 1, i + 5); k++) { const e = Math.hypot(car.x - L[k][0], car.z - L[k][1]); if (e < d) { d = e; j = k; } } i = j;
        let sp = top; for (let a = 1; a < 9; a++) { const u = Math.min(n - 1, i + a); sp = Math.min(sp, Math.sqrt(lat / Math.max(Math.abs(wrap(yawAt(L, Math.min(n - 1, u + 1)) - yawAt(L, u - 1))) / 8, 1e-3) + 2 * 3 * Math.max(0, a - 1) * 4)); }
        const q = L[Math.min(n - 1, i + 2 + Math.round(car.vx / 12))], e = wrap(Math.atan2(q[0] - car.x, -(q[1] - car.z)) - car.yaw);
        g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.8 : 0, steer: Math.max(-1, Math.min(1, e * 2)) });
        T.clocks(); each?.();
        if (was - car.vx > 1.5) hits.push([Math.round(car.x), Math.round(car.z), +(was - car.vx).toFixed(1)]);
        was = car.vx;
        if (see && Math.round(t / dt) % 15 === 0) see(i, L);
      }
      return { round: i >= n - 2, secs: +t.toFixed(1), hits };
    },
    // (what the last part left running goes without a word first)
    at(L, i, vx = 0) { g.race().cancel('', false, 'off', true); g.place({ x: L[i][0], z: L[i][1], yaw: yawAt(L, i + 1) }); car.vx = vx; },
    now() { return { x: Math.round(car.x), z: Math.round(car.z), on: g.ways().on, lap: g.race().running, rx: g.rx.counting, rxOn: g.rx.running, surface: g.world.surfaceAt(car.x, car.z, car.y), front: 0 }; },
  };
  // what is told and logged meanwhile
  window.TOLD = [];
  const seen = new Set(), look = () => { for (const q of ['#lapmsg', '#rxlap .msg', '#toast', '.toast', '#rxsplit']) { const t = text(q); if (t && !seen.has(q + t)) { seen.add(q + t); TOLD.push(`${q} ${t}`); } } };
  T.look = look; T.fresh = () => { seen.clear(); TOLD.length = 0; };
  T.P = P; T.RP = RP;
}, { P: LAP.pts, RP: RX.L.map((l, i) => [(l[0] + RX.R[i][0]) / 2, (l[1] + RX.R[i][1]) / 2]) });          // (the middle of the way there is: at the hairpin's rows that is not the course's own middle)

const C0 = LAP.spawn, N = LAP.pts.length;
if (does('circuit')) {
  const r = await p.evaluate(({ C0, N }) => {
    const g = __game, race = g.race(), L = T.ring(T.P, C0, N + N + 6), o = { on: 0, rxPanel: 0, halo: {} }; T.fresh();
    const l0 = race.laps.length, x0 = g.rx.laps.length;
    T.at(L, 0);
    o.d = T.drive(L, { top: 30, lat: 6, secs: 260, see: (i) => { T.look(); if (g.ways().on) o.on++; if (T.text('#rxlap')) o.rxPanel++; } });
    return { ...o, laps: race.laps.length - l0, ms: race.laps[race.laps.length - 1]?.ms, rx: g.rx.laps.length - x0, running: race.running, told: TOLD.slice() };
  }, { C0, N });
  check(r.d.round && r.laps === 1 && r.running, 'a lap of the circuit from the new spawn is timed, and the next one runs', `${(r.ms / 1000).toFixed(1)} s, ${JSON.stringify(r.d.hits)}`);
  check(!r.on && !r.rxPanel && !r.rx && !r.told.some((t) => /RALLYCROSS|OFF THE/.test(t)), 'nothing of the rallycross on it', JSON.stringify(r.told));
}
if (does('rx')) {
  const r = await p.evaluate(({ F, C0, N, sh }) => {
    const g = __game, race = g.race(), n = T.RP.length, L = [...T.ring(T.P, C0, N - 2), ...T.ring(T.RP, F, F + n + 260)], o = { both: 0, last: '', rows: [] }; T.fresh();
    const l0 = race.laps.length, x0 = g.rx.laps.length, w = g.world;
    T.at(L, 0); g.car.tyres = 'gravel';
    let was = null, k6 = 0;
    // (the lap's places ten a second from the line to the line, as its replay has them)
    const rec = { x: [], y: [], z: [], yaw: [], roll: [] }, put = () => { const c = g.car; rec.x.push(c.x); rec.y.push(c.y); rec.z.push(c.z); rec.yaw.push(c.yaw); rec.roll.push(c.roll || 0); };
    const each = () => { if (rec.done || !g.rx.counting) return; const done = g.rx.laps.length > x0; if (done || k6++ % 6 === 0) put(); rec.done = done; };
    o.d = T.drive(L, { top: 22, lat: 4.2, secs: 200, each, see: () => { T.look(); const q = T.now(), rl = T.text('#rxlap'), cl = T.text('#lap');
      if (rl && cl) o.both++;
      const k = `${q.on}${q.lap}${q.rx}${q.rxOn}`; if (k !== was) { was = k; o.rows.push({ ...q, rl: rl.slice(0, 40), cl: cl.slice(0, 40) }); }
      const [mx, mz] = sh; if (Math.hypot(g.car.x - mx, g.car.z - mz) < 12) { o.shared = { s: w.surfaceAt(g.car.x, g.car.z), t: w.surfaceAt(mx, mz) }; } } });
    g.car.tyres = 'road';
    return { ...o, laps: race.laps.length - l0, rx: g.rx.laps.slice(x0), told: TOLD.slice(), running: g.rx.running, rec };
  }, { F: RX.finish, C0, N, sh: RX.pts[700] });
  for (const q of r.rows) console.log('     ', JSON.stringify(q));
  check(r.d.round && !r.d.hits.length, 'the robot drives the whole rallycross, hitting nothing', `${r.d.secs} s ${JSON.stringify(r.d.hits)}`);
  check(r.rx.length === 1 && r.running && !r.laps, 'its lap is timed over the one line, and the next one runs', `${r.rx.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''} ${l.ty} cps ${l.splits}`).join(' ')}`);
  check([1, 2].every((k) => r.told.some((t) => t.startsWith('#rxsplit CHECKPOINT ' + k)) && r.told.some((t) => t.startsWith(`#rxlap .msg CHECKPOINT ${k} ·`))), 'both its splits are shown, and each stays in the clock\'s line after its pill');
  check(!r.told.some((t) => /CANCELLED|NO LAP|OFF TRACK|CIRCUIT/.test(t)), 'the circuit\'s lap went without a word', JSON.stringify(r.told));
  check(r.shared?.s === 2 && r.shared?.t === 2, 'the stretch it shares with the drift course is gravel to its wheels', JSON.stringify(r.shared));
  check(!r.both, 'one clock on the screen at a time', `${r.both} looks with two`);
  const { build } = createRequire(import.meta.url)('esbuild');
  const out = await build({ entryPoints: [new URL('../worker/rxcheck.js', import.meta.url).pathname], bundle: true, format: 'esm', write: false, logLevel: 'silent' });
  const { AHVRX_CHECK: S } = await import(`data:text/javascript;base64,${Buffer.from(out.outputFiles[0].text).toString('base64')}`);
  const c = r.rec, dims = dimsOf(CARS.w201), v = c.done ? S.rxCheck(c.x, c.z, 0, c.yaw, dims) : 'no drive recorded', loose = S.rxLoose(c.x, c.z);
  check(v === '', 'the server\'s check takes the lap', v || `${c.x.length} places, ${Math.round(100 * loose.reduce((a, q) => a + q, 0) / loose.length)} % of them loose ground`);
  const j = judgeDrive(c.x, c.z, c.y, carLimits(CARS.w201), { roll: c.roll, loose, noGas: true });
  check(!j.why, 'and the car can drive so', JSON.stringify({ pull: j.pull, grip: j.grip, stop: j.stop, top: j.top }));
  check(S.rxCheck(LAP.pts.map((q) => q[0]), LAP.pts.map((q) => q[1]), 0) !== '', 'a lap of the circuit in its place is refused');
}
if (does('free')) {
  // (off: looks before it has driven the 18 m that say which track it is on) (0.6 of the way out to each line: the first gravel's outside, then over the circuit's own road beside the second gravel's end)
  const r = await p.evaluate(async ({ A, SM }) => {
    const g = __game, w = g.world, N = T.RP.length, { AHVRX_RX: R } = await import('/src/race/ahvrxrules.js'), wide = R.WHEELS.wide, o = {};
    const far = (i, s) => { let d = 0; for (let e = 1; e < 30; e += 0.5) { const x = R.P[i][0] + R.NX[i] * s * e, z = R.P[i][1] + R.NZ[i] * s * e; if (wide(R.where(x, z, i), x, z) > 0) break; d = e; } return d; };
    const line = (from, to, a, b, s) => T.ring(T.RP, from, to).map((q, k) => { const i = (from + k + N) % N, u = Math.min(1, Math.max(0, Math.min((from + k - a) / SM, (b - from - k) / SM))), m = u > 0 ? s * u * 0.6 * far(i, s) : 0; return [q[0] + R.NX[i] * m, q[1] + R.NZ[i] * m]; });
    for (const [k, from, to, a, b, s] of A) {
      const L = line(from, to, a, b, s); T.fresh(); T.at(L, 0); g.car.tyres = 'gravel';
      const q = o[k] = { on: 0, off: 0, out: 0, road: 0 };
      q.d = T.drive(L, { top: 15, lat: 4, secs: 60, see: () => { T.look(); const u = R.where(g.car.x, g.car.z, -1); if (u.out > 2) { q.out++; if (g.ways().on) q.on++; else q.off++; } if (u.out > 2 && w.surfaceAt(g.car.x, g.car.z) !== 2) q.road++; } });
      q.told = TOLD.slice(); q.end = T.now(); g.car.tyres = 'road';
    }
    return o;
  }, { SM: 12, A: [['first', RX.finish - 60, RX.finish + 190, RX.finish + 25, RX.finish + 140, 1], ['road', RX.gravel[1][0] + 60, RX.finish + 690, RX.finish + 580, RX.finish + 660, -1], ['wide', RX.finish + 440, RX.finish + 500, RX.finish + 400, RX.finish + 540, 1]] });
  const { wide } = r; delete r.wide;
  for (const [k, q] of Object.entries(r)) check(q.d.round && q.out > 5 && q.off < 4 && q.end.on && !q.told.some((s) => /\+\d+ S|SHORT|OFF THE|CANCELLED|NO LAP/.test(s)), k === 'first' ? 'out on the free ground beside the first gravel: no seconds, the lap goes on' : 'and over the circuit\'s road beside the second one\'s end: still the rallycross', JSON.stringify(q));
  check(wide.out > 5 && !wide.on, 'a circuit lap run wide onto the ground beside the long gravel is no rallycross lap', JSON.stringify(wide));
}
if (does('second')) {
  const r = await p.evaluate(({ B }) => {
    const g = __game, L = T.ring(T.RP, B[0] - 90, B[1] - 20), o = {}; T.fresh();
    T.at(L, 0);
    o.d = T.drive(L, { top: 20, lat: 4, secs: 60, see: () => T.look() });
    return { ...o, ...T.now(), told: TOLD.slice(), laps: g.rx.running };
  }, { B: RX.gravel[1] });
  check(r.d.round && r.on && !r.laps && r.surface === 2, 'off by the second gravel alone: gravel to the end, no lap of it runs', JSON.stringify(r));
}
if (does('drift')) {
  const T0 = LAP.pts[0];
  const r = await p.evaluate(async ({ F, C0, N }) => {
    const { resetCar } = await import('/src/cars/physics.js');
    const g = __game, car = g.car, race = g.race(), w = g.world, R = F.drives[0], out = {};
    // (kept from its gate to its finish: half a second more at either end, straight on, so both lines are driven over)
    const on = (a, b, k) => [a[0] + (a[0] - b[0]) * k, a[1] + (a[1] - b[1]) * k, a[2]], end = R[R.length - 1], pre = R[R.length - 2];
    const D = [...[5, 4, 3, 2, 1].map((k) => on(R[0], R[1], k)), ...R, ...[1, 2, 3, 4, 5].map((k) => on(end, pre, k))];
    // a drive laid down as it was driven, ten places a second, to place `end`, then on by the robot along `then`
    const lay = (end, then) => {
      const o = { rows: [], both: 0, on: 0, soft: 0 }; T.fresh();
      const x0 = D[0][0] / 100, z0 = D[0][1] / 100; let to = 0, near = 1e9;
      for (let k = 0; k < 280; k++) { const q = Math.hypot(T.P[k][0] - x0, T.P[k][1] - z0); if (q < near) { near = q; to = k; } }
      const L = T.ring(T.P, N - 30, N + to + 4); T.at(L, 0, 12); o.lead = T.drive(L, { top: 24 }); T.fresh();
      let was = '', n = 0;
      for (let i = 0; i < end; i++) for (let k = 0; k < 6; k++) {
        const a = D[i], b = D[i + 1], f = k / 6, x = (a[0] + (b[0] - a[0]) * f) / 100, z = (a[1] + (b[1] - a[1]) * f) / 100, dw = Math.atan2(Math.sin((b[2] - a[2]) / 1000), Math.cos((b[2] - a[2]) / 1000));
        const vx = (b[0] - a[0]) / 10, vz = (b[1] - a[1]) / 10, yaw = a[2] / 1000 + dw * f;
        car.x = x; car.z = z; car.y = w.floorAt(x, z, car.y + 0.5); car.yaw = yaw; car.vx = Math.sin(yaw) * vx - Math.cos(yaw) * vz; car.vy = 0; car.time += 1 / 60;
        T.clocks();
        if (g.ways().on) o.on++;
        if (n++ % 10 === 0) { const q = { lap: race.running, rx: g.rx.counting, box: g.driftRuns().shown }, s = `${q.lap}${q.rx}${q.box}`; const t = T.text('#lap .lt b'), z2 = T.text('.lrun'); if (q.lap && t && z2) o.both++; if (s !== was) { was = s; o.rows.push({ i, x: Math.round(x), z: Math.round(z), ...q }); } T.look(); }
        if (Math.hypot(x - 32, z - 157) < 999 && !o.shared && Math.hypot(x - T.RP[700][0], z - T.RP[700][1]) < 8) o.shared = w.surfaceAt(x, z);
      }
      if (then) { resetCar(car, { x: car.x, y: car.y, z: car.z, yaw: T.yawAt(then, 1) }); car.vx = 18;       // (the car of the drive laid down knew nothing of its height or its slide)
        o.then = T.drive(then, { top: 18, secs: 40, see: () => T.look() }); o.after = { lap: race.running, box: g.driftRuns().shown }; }
      return { ...o, told: TOLD.slice(), runs: g.driftRuns().runs.length };
    };
    const n0 = g.driftRuns().runs.length;
    out.whole = lay(D.length - 1, null); out.whole.runs -= n0;
    g.driftRuns().off(); const n1 = g.driftRuns().runs.length;
    // (and one that leaves off at the end of the straight and goes on along the circuit)
    let e = 0; for (let i = 0; i < D.length / 2; i++) { let d = 1e9, at = 0; for (let k = 0; k < 280; k++) { const q = Math.hypot(T.P[k][0] - D[i][0] / 100, T.P[k][1] - D[i][1] / 100); if (q < d) { d = q; at = k; } } if (at <= 170 && d < 6) e = i; }
    out.end = e;
    let at = 0, d = 1e9; for (let k = 0; k < 280; k++) { const q = Math.hypot(T.P[k][0] - D[e][0] / 100, T.P[k][1] - D[e][1] / 100); if (q < d) { d = q; at = k; } }
    out.part = lay(e, T.ring(T.P, at + 1, at + 190)); out.part.runs -= n1;
    return out;
  }, { F: FIX, C0, N });
  console.log('     ', JSON.stringify(r.whole.rows)); console.log('     ', JSON.stringify(r.part.rows), JSON.stringify(r.part.then), JSON.stringify(r.part.after));
  check(r.whole.runs === 1 && r.whole.both > 3, 'a drift run begun on a timed lap: its box beside the lap\'s clock, and the run counts', `${r.whole.runs} run, ${r.whole.both} looks with both`);
  const last = r.whole.rows[r.whole.rows.length - 1], loop = r.whole.rows[r.whole.rows.length - 2];
  check(r.whole.rows[0].lap && !loop.lap && !loop.rx && loop.box, 'round the loop the lap has ended, the run goes on alone', JSON.stringify(r.whole.told));
  check(r.whole.shared === 1 && !r.whole.on, 'and the loop is tarmac', `surface ${r.whole.shared}, rallycross ${r.whole.on}`);
  // (its finish is the start and finish line, where both laps' clocks begin: Martin, 26 Dec 2026)
  check(last.lap && last.rx && last.box && Math.hypot(last.x - T0[0], last.z - T0[1]) < 8, 'at the line its score stands beside the clocks that begin there', JSON.stringify(last));
  check(r.part.runs === 0, 'none of a run left for the circuit is kept', `${r.part.runs}`);
  check(r.part.after.lap && !r.part.after.box && !r.part.told.some((t) => /RUN OVER|NO LAP/.test(t)), 'on along the circuit instead: the box goes, the lap goes on', JSON.stringify(r.part.told));
  // whose edges glow (Martin, 26 Dec 2026: "when drift is ongoin, perhaps do not show the rallycross edge halos? show drift course ones instead")
  const e = await p.evaluate(async ({ M, N }) => {
    const g = __game, car = g.car, out = {};
    // (a fade goes a tenth at most in a frame and takes a second: 14 frames where one takes that long, 1.5 s where nothing is drawn and they are quick)
    const rest = () => new Promise((ok) => { let n = 14; const t0 = performance.now(), f = () => (n-- > 0 || performance.now() - t0 < 1500 ? requestAnimationFrame(f) : ok()); f(); });
    const glow = () => { const on = (n) => !!g.scene.getObjectByName(n)?.visible; return { rx: on('ahvenisto rallycross halo'), loop: on('ahvenisto drift halo'), all: on('ahvenisto drift halo on the circuit') }; };
    const clean = () => { g.race().cancel('', false, 'off', true); g.driftRuns().off(); }, L = T.ring(T.P, 0, N);
    // the course's middle, 2 m apart, from the first bend's end round the loop and over its finish; no lap on and no slide
    const S = [0]; for (let i = 1; i < M.length; i++) S.push(S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]));
    const mid = []; for (let m = 540, i = 0; m < 800; m += 2) { while (S[i + 1] < m) i++; const f = (m - S[i]) / (S[i + 1] - S[i]); mid.push([M[i][0] + (M[i + 1][0] - M[i][0]) * f, M[i][1] + (M[i + 1][1] - M[i][1]) * f]); }
    clean(); T.at(mid, 0); await rest(); out.before = { ...glow(), drifting: g.driftRuns().drifting };
    let first = -1; const how = () => { let d = 1e9, m = 0; mid.forEach((q, i) => { const e = Math.hypot(q[0] - car.x, q[1] - car.z); if (e < d) { d = e; m = 540 + i * 2; } }); return m; };
    T.drive(mid, { top: 14, lat: 5, see: () => { if (first < 0 && g.driftRuns().drifting) first = how(); } }); car.vx = 0; await rest(); out.loop = { ...glow(), drifting: g.driftRuns().drifting, first };
    // past the fork along the circuit, no lap on either
    let i0 = 0, d = 1e9; L.forEach((q, i) => { const e = Math.hypot(q[0] - mid[0][0], q[1] - mid[0][1]); if (e < d) { d = e; i0 = i; } });
    const by = T.ring(T.P, i0, i0 + 150); let ever = false; clean(); T.at(by, 0); T.drive(by, { top: 18, lat: 5, see: () => { ever ||= g.driftRuns().drifting; } }); car.vx = 0; await rest(); out.by = { ...glow(), ever };
    return out;
  }, { M: DRIFT.mid, N });
  check(e.before.rx && e.before.loop && !e.before.all && !e.before.drifting, 'with nothing on, the rallycross\'s own edges and the loop\'s glow', JSON.stringify(e.before));
  check(!e.loop.rx && e.loop.loop && e.loop.all && e.loop.first > 625 && e.loop.first < 660, 'turned into the loop, the drift course\'s all round and none of the rallycross\'s', JSON.stringify(e.loop));
  check(!e.by.ever && e.by.rx && !e.by.all, 'and on along the circuit nothing changes', JSON.stringify(e.by));
}
if (does('cases')) {
  // what the start line opens and what each way on from it leaves (Martin, 26 Dec 2026: "if i go over the ahvenisto start finish line, all the options should be
  // available to me: circuit, rallycross and drift. timers for both tracks start ..."), and the tyre rows that stand for the rallycross alone
  await p.evaluate(() => {
    const g = __game;
    T.see = () => ({ lap: g.race().running, rx: g.rx.counting, box: g.driftRuns().shown, two: !!(T.text('#lap .lt b') && T.text('#rxlap .lt b')), one: !!(T.text('#lap .lt b') || T.text('#rxlap .lt b')), on: g.ways().on, up: g.world.tyreWalls.filter((W) => W.name === 'rallycross').some((W) => !W.off && T.rowed(W)) });
    // (the rows' walls: the ones that are off while nobody is on the rallycross)
    const all = g.world.tyreWalls.filter((W) => W.name === 'rallycross' && W.off); T.rows = all; T.rowed = (W) => all.includes(W);
    T.steps = (L, o) => { const seen = []; let was = ''; const d = T.drive(L, { ...o, see: (i, l) => { T.look(); const q = T.see(), k = JSON.stringify(q); if (k !== was) { was = k; seen.push({ i, ...q }); } o?.see?.(i, l); } }); return { d, seen, end: T.see(), told: TOLD.slice() }; };
  });
  const r = await p.evaluate(({ C0, N, F, H }) => {
    const g = __game, race = g.race(), out = { rows: T.rows.length }, near = (L, [x, z]) => { let d = 1e9, i = 0; L.forEach((q, k) => { const e = Math.hypot(q[0] - x, q[1] - z); if (e < d) { d = e; i = k; } }); return i; };
    const clean = () => { T.fresh(); race.cancel('', false, 'off', true); g.driftRuns().off(); g.car.tyres = 'road'; };
    const toLine = T.ring(T.P, N - 50, N + 6);
    // over the line and straight on, up to the loop's far side
    clean(); T.at(toLine, 0, 10); out.line = T.steps(toLine, { top: 20 });
    out.straight = T.steps(T.ring(T.P, 4, 400), { top: 26, lat: 6 });
    // over the line and onto the gravel; at the hairpin's exit straight on along the circuit instead of the second gravel
    clean(); T.at(toLine, 0, 10); T.drive(toLine, { top: 18 });
    out.gravel = T.steps(T.ring(T.RP, F + 8, F + 380), { top: 20, lat: 4.2 });
    const from = near(T.P, T.RP[F + 380]);
    out.half = T.steps(T.ring(T.P, from + 1, from + 130), { top: 22, lat: 5 });
    // the line backwards
    clean(); const back = T.ring(T.P, N - 40, N + 30).reverse(); T.at(back, 0, 8); out.back = T.steps(back, { top: 14 });
    // wide of the road by the whole car on a lap of the circuit: seconds, and the lap goes on
    clean(); T.at(toLine, 0, 10); T.drive(toLine, { top: 20 });
    const wide = T.ring(T.P, 4, 330).map((q, k) => { const a = T.P[(k + 3) % N], b = T.P[(k + 5) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]), f = Math.max(0, 1 - Math.abs(k - 245) / 30), w = (H[k + 4] + 2.6) * Math.min(1, f * 1.6); return [q[0] + (b[1] - a[1]) / l * w, q[1] - (b[0] - a[0]) / l * w]; });
    out.wide = T.steps(wide, { top: 22, lat: 5 }); out.wide.pen = race.pen;
    // in an online race the circuit alone counts
    clean(); const m = g.raceMode(); Object.defineProperty(m, 'ghost', { get: () => true, configurable: true });
    T.at(toLine, 0, 10); T.drive(toLine, { top: 18 }); out.race = T.steps(T.ring(T.RP, F + 8, F + 170), { top: 18, lat: 4 }); delete m.ghost;
    return out;
  }, { C0, N, F: RX.finish, H: LAP.hw });
  const s = (q) => JSON.stringify(q), brief = (q) => q.seen.map((v) => Object.entries(v).filter(([k, w]) => k !== 'i' && w).map(([k]) => k).join('+') || '-').join(' > ');
  if (arg.log) for (const k of ['line', 'straight', 'gravel', 'half', 'back', 'wide', 'race']) console.log('     ', k, brief(r[k]), s(r[k].d), s(r[k].told));
  check(r.rows === 5, 'the rows for the rallycross are there, and off', `${r.rows} of them`);
  check(r.line.end.lap && r.line.end.rx && r.line.end.one && !r.line.seen.some((q) => q.two) && !r.line.end.up, 'over the line both clocks run, one of them on the screen', brief(r.line));
  check(r.straight.end.lap && !r.straight.end.rx && r.straight.end.one && !r.straight.seen.some((q) => q.two || q.on || q.up) && !r.straight.d.hits.length, 'straight on: the circuit\'s alone, no row of tyres in its way', `${brief(r.straight)} ${s(r.straight.d.hits)}`);
  check(!r.gravel.end.lap && r.gravel.end.rx && r.gravel.end.one && !r.gravel.seen.some((q) => q.two) && r.gravel.end.up && !r.gravel.end.box && !r.gravel.d.hits.length, 'onto the gravel: the rallycross\'s alone, and the rows stand', `${brief(r.gravel)} ${s(r.gravel.d.hits)}`);
  check(!r.half.end.lap && !r.half.end.rx && !r.half.end.on && !r.half.end.up && r.half.d.hits.every((h) => h[2] < 3), 'off it half way, through its row of loose tyres: its clock stops, none comes in its place, the rows go', `${brief(r.half)} ${s(r.half.told)}`);
  check(!r.back.seen.some((q) => q.lap || q.rx || q.box), 'the line backwards starts nothing', brief(r.back));
  check(r.wide.end.lap && r.wide.pen > 0, 'wide of the road: seconds on the lap, which goes on', `+${r.wide.pen} s ${s(r.wide.told)}`);
  check(!r.race.seen.some((q) => q.rx || q.box || q.on || q.up || q.two), 'in an online race nothing of the rallycross or the drift', brief(r.race));
}
if (does('ways')) {
  const S = { x: 0, z: 0 };
  const tap = async (act, ty) => { await p.evaluate((a) => document.querySelector(`[data-act="${a}"]`).click(), act); await p.waitForTimeout(1500); if (ty) await p.waitForFunction((k) => __game.car.tyres === k, ty, { timeout: 30000 }).catch(() => 0); return p.evaluate(() => ({ ...T.now(), ty: __game.car.tyres, bar: [...document.querySelectorAll('[data-act^="track-"]')].filter((e) => e.getBoundingClientRect().width > 0).map((e) => e.innerText.trim()) })); };
  let r = await tap('track-rx', 'gravel');
  const near = (q, [x, z], d = 4) => Math.hypot(q.x - x, q.z - z) < d;
  check(near(r, RX.pts[823], 5) && r.on && !r.lap && r.ty === 'gravel', 'RALLYCROSS puts the car before the line, on gravel tyres', JSON.stringify(r));
  await p.evaluate((F) => { T.drive(T.ring(T.RP, 823, 823 + 325), { top: 20, lat: 4, secs: 40 }); }, 0);
  const mid = await p.evaluate(() => T.now());
  await p.keyboard.press('h'); await p.waitForTimeout(2500);
  r = await p.evaluate(() => T.now());
  check(mid.on && mid.rxOn && near(r, RX.pts[823], 5) && !r.rx, 'H in the middle of its lap: back there, the lap over', JSON.stringify([mid, r]));
  r = await tap('track-toome', 'road');
  check(near(r, LAP.pts[LAP.spawn]) && !r.on && r.ty === 'road', 'AHVENISTO from there: the hairpin\'s exit, road tyres, the circuit', JSON.stringify(r));
  r = await tap('track-drift');
  check(!r.on && near(r, [LAP.pts[0][0] - 20 * 0.55586, LAP.pts[0][1] - 20 * 0.83128], 1.3), 'and DRIFT its own place on the grid, 20 m before the line', JSON.stringify(r));
}
if (does('things')) {
  const r = await p.evaluate(({ RXC, HW }) => {
    const w = __game.world, P = T.P, bad = [];
    // the car's own body carried along the middle and 2 m to each side: what would stop it there
    for (const f of [-0.6, 0, 0.6]) for (let i = 0, was = null; i < RXC.pts.length; i += 2) {
      const e = f < 0 ? RXC.L[i] : RXC.R[i], a = Math.abs(f), x = RXC.pts[i][0] + (e[0] - RXC.pts[i][0]) * a, z = RXC.pts[i][1] + (e[1] - RXC.pts[i][1]) * a, y = w.floorAt(x, z, (was ?? w.heightAt(x, z)) + 0.5);
      if (was !== null && Math.abs(y - was) > 0.45) bad.push(['step', i, f, +(y - was).toFixed(2)]);
      was = y;
    }
    return bad.slice(0, 8);
  }, { RXC: RX, HW: LAP.hw });
  check(!r.length, 'nothing to climb or to be lifted onto on the course', JSON.stringify(r));
}
check(errs.length === 0, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
