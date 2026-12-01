// The TV tower terrace's lap board (src/world/tln/towerlap.js, towerrules.js, towerboard.js; Martin 1 Dec 2026): laps
// driven round the terrace with the game's own physics, both ways and one after another, each made into its replay as
// the page does and held to the server's rules (towerLapRefused) here; then the ways a made-up lap is refused (cut
// through the middle, a short time, a gap, the clock), and the panel up on the terrace folding and opening.
//   node tools/towerlap-test.mjs [--verbose]        (vite dev server on :5173)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn&q=low', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(2300, -940, 300); __game.place({ x: 2350, z: -990, yaw: 0 }); });
await p.waitForFunction(() => __game.teletorn()?.lift.info().ready, null, { timeout: 300000 });
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const { createTowerLap } = await import('/src/world/tln/towerlap.js');
  const R = await import('/src/world/tln/towerrules.js');
  const { CARS } = await import('/src/cars/specs.js');
  const g = __game, w = g.world, L = g.teletorn().lift, I = L.info(), mp = g.mp();
  const U = I.u, T = R.TOWER_AT, dt = 1 / 60;
  const out = [];
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  check(Math.abs(I.top - R.TER_Y) < 0.05, 'the rules have the terrace at its height', `${I.top.toFixed(2)} against ${R.TER_Y}`);
  // the replays the page would send, made as main.js makes them
  const sent = [];
  const tl = createTowerLap({ pose: (c, o) => mp.pose(c, o), send: (l, tr, spec) => sent.push({ l, tr, spec }) });
  // (the lift's lap calls main.js's sampler: this one stands in for it meanwhile)
  const main = g.towerLap, was = { lap: main.lap, started: main.started };
  Object.assign(main, { lap: (t, c) => tl.lap(t, c), started: () => tl.started() });
  const decode = (tr) => { const xs = [], zs = [], ys = []; for (let i = 0; i < tr.n; i++) { xs.push(tr.data[i * 21] / 100); zs.push(tr.data[i * 21 + 1] / 100); ys.push(tr.data[i * 21 + 2] / 100); } return [xs, zs, ys]; };
  const judge = (s, mod = (a) => a, ms = s.l.ms) => { const [xs, zs, ys] = mod(decode(s.tr)); return R.towerLapRefused({ ms, top: CARS[s.spec.id].ref?.top }, xs, zs, ys); };
  const drive = (R0, vt, dir, secs) => {
    const car = g.car, a = Math.atan2(U[1], U[0]) + 0.3 * dir;       // (a little before the bridge's mouth: dir 1 goes clockwise seen from above)
    g.place({ x: T[0] + Math.cos(a) * 19.5, z: T[1] + Math.sin(a) * 19.5, y: I.top, yaw: dir > 0 ? a : a + Math.PI });
    tl.reset();
    const step = (inp) => { const on = L.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); tl.update(car, dt); L.after(car, dt); };
    for (let k = 0; k < 30; k++) step({});
    const kmh = () => Math.hypot(car.vx, car.vy) * 3.6;
    let laps = 0, lt = 0, rmax = 0;
    for (let k = 0; k < secs * 60; k++) {
      const li = L.info().lapT;
      if (li !== null && li < lt) laps++;
      lt = li ?? 0;
      rmax = Math.max(rmax, Math.hypot(car.x - T[0], car.z - T[1]));
      const dx = car.x - T[0], dz = car.z - T[1], rr = Math.hypot(dx, dz);
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      const px = dz / rr * dir - (dx / rr) * (rr - R0) * 0.4, pz = -dx / rr * dir - (dz / rr) * (rr - R0) * 0.4;
      step({ up: kmh() < vt ? 1 : 0, steer: Math.max(-1, Math.min(1, Math.atan2(px * rx + pz * rz, px * fx + pz * fz) * 2.5)) });
    }
    return `${laps} laps, out to r ${rmax.toFixed(1)}, ended at r ${Math.hypot(car.x - T[0], car.z - T[1]).toFixed(1)} angle ${Math.atan2(car.z - T[1], car.x - T[0]).toFixed(2)} ${(car.y - I.top).toFixed(1)} m up ${kmh().toFixed(0)} km/h`;
  };
  for (const [id, R0, vt, dir] of [['f40', 19, 50, 1], ['f40', 18, 42, -1], ['rocket', 19, 60, 1], ['w201', 19, 40, 1]]) {
    g.setCar(id, true);
    await new Promise((r) => setTimeout(r, 800));
    sent.length = 0;
    const how = drive(R0, vt, dir, 40);
    const why = sent.map((s) => judge(s) || 'ok');
    check(sent.length >= 1 && why.every((x) => x === 'ok'), `${id} ${dir > 0 ? 'one way' : 'the other way'}: laps one after another all taken`, `${how}: ${sent.map((s) => (s.l.ms / 1000).toFixed(2)).join(' ')} s · ${why.join(' ')}`);
    if (id === 'f40' && dir > 0 && sent.length) {
      const s = sent[0];
      check(judge(s, ([xs, zs, ys]) => [xs.map((x, i) => (i === 20 ? T[0] : x)), zs.map((z, i) => (i === 20 ? T[1] : z)), ys]) === 'terrace', 'a sample through the storey is refused');
      check(judge(s, (a) => a, 2000) === 'time', 'a time under the floor is refused');
      check(judge(s, (a) => a, s.l.ms - 900) === 'clock', 'a time shorter than its samples is refused');
      check(judge(s, ([xs, zs, ys]) => [xs.slice(0, -12), zs.slice(0, -12), ys.slice(0, -12)], s.l.ms - 1200) === 'lap', 'a lap short of a whole turn is refused');
      check(judge(s, ([xs, zs, ys]) => [xs, zs, ys.map((y, i) => (i === 30 ? y + 4 : y))]) === 'height', 'a sample over the terrace is refused');
      check(judge(s, ([xs, zs, ys]) => { const k = 15; return [[...xs.slice(k), ...xs.slice(0, k)], [...zs.slice(k), ...zs.slice(0, k)], ys]; }) !== '', 'a lap starting elsewhere is refused', judge(s, ([xs, zs, ys]) => { const k = 15; return [[...xs.slice(k), ...xs.slice(0, k)], [...zs.slice(k), ...zs.slice(0, k)], ys]; }));
      check(s.tr.n <= R.TLAP_SAMPLES, 'within the samples a lap may have', `${s.tr.n}`);
    }
  }
  // put somewhere mid-lap: nothing sent
  sent.length = 0;
  g.setCar('f40', true);
  drive(19, 70, 1, 4);
  g.place({ x: 2350, z: -990, yaw: 0 }); tl.update(g.car, dt); L.after(g.car, dt);
  check(sent.length === 0, 'a lap left half way sends nothing');
  Object.assign(main, was);
  return out;
});
for (const [ok, what, d] of res) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`);
// the panel on the terrace: up, ten lines (a board given here), folds to its title and opens again
const ui = await p.evaluate(async () => {
  const g = __game, mp = g.mp(), I = g.teletorn().lift.info(), T = [2307.2, -940.2], out = [];
  const a = Math.atan2(I.u[1], I.u[0]) + 1;
  g.place({ x: T[0] + Math.cos(a) * 17, z: T[1] + Math.sin(a) * 17, y: I.top, yaw: 0 });
  await new Promise((r) => setTimeout(r, 1500));
  const box = document.querySelector('#towerbox');
  out.push([!!box && !box.classList.contains('hidden'), 'the board is up on the terrace']);
  try { localStorage.setItem('kvissuroam.towerBoardMin', '0'); } catch {}
  return out;
});
for (const [ok, what] of ui) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`);
await p.screenshot({ path: '/tmp/claude-0/tw/board.png' });
const fold = await p.evaluate(async () => {
  const box = document.querySelector('#towerbox');
  box.querySelector('[data-fold]')?.click();
  const folded = box.classList.contains('min') && !box.querySelector('ol, p');
  box.querySelector('[data-fold]')?.click();
  return [folded, !box.classList.contains('min')];
});
console.log(`${fold[0] ? 'ok  ' : 'FAIL'} its title folds it to one line`);
console.log(`${fold[1] ? 'ok  ' : 'FAIL'} and opens it again`);
const away = await p.evaluate(async () => { __game.place({ x: 2350, z: -990, yaw: 0 }); await new Promise((r) => setTimeout(r, 800)); return document.querySelector('#towerbox').classList.contains('hidden'); });
console.log(`${away ? 'ok  ' : 'FAIL'} down on the ground it is gone`);
const fails = res.filter((r) => !r[0]).length + ui.filter((r) => !r[0]).length + (fold[0] ? 0 : 1) + (fold[1] ? 0 : 1) + (away ? 0 : 1);
console.log(fails ? `${fails} FAILED` : 'all ok');
await b.close();
process.exit(fails ? 1 : 0);
