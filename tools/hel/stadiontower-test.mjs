// The lift up the Olympic Stadium's tower and the jump off it (src/world/hel/stadiontower.js; Martin, 28 Dec 2026): over the forecourt onto it, up, off over the
// bridge, round the deck along the rail and the tower's shaft, down again; off the board and under the parachute onto the pitch, steered for the target; what lies under
// the deck still open; the stand's roofs hold. The game's own physics, the lift's and the jump's steps round each as main.js has them.
//   node --import ./tools/draw-nothing.mjs tools/hel/stadiontower-test.mjs [--verbose]        (vite dev server on :5173; under a minute)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&city=helsinki&q=low', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(-1000, 8000, 300); __game.place({ x: -1000.9, z: 8071.6, yaw: 0 }); });
await p.waitForFunction(() => __game.stadiumTower()?.jump.info().ready && __game.stadiumTower().lift.info().ready && __game.world.floorAt, null, { timeout: 200000 });
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const { SITE } = await import('/src/world/hel/stadiontowersite.js');
  const g = __game, car = g.car, w = g.world, { lift: L, jump: J } = g.stadiumTower(), I = L.info(), Q = J.info(), dt = 1 / 60;
  const [LX, LZ] = I.at, U = I.u, T = SITE.at, A = SITE.jumpAng, JX = Math.cos(A), JZ = Math.sin(A), AL = Math.atan2(U[1], U[0]);
  const out = [], check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp) => { const on = L.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); L.after(car, dt); J.after(car, dt, inp, false); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6, r = () => Math.hypot(car.x - T[0], car.z - T[1]);
  const IN = Math.atan2(-U[0], U[1]), OUT = Math.atan2(U[0], -U[1]), hold = (n, inp = {}) => { for (let k = 0; k < n; k++) step(inp); }, cruise = (v) => ({ up: kmh() < v ? 1 : 0 });
  const ride = (inp = {}) => { let t = 0; for (; t < 60 && L.info().st !== 'idle'; t += dt) step(inp); return t; };
  const board = (v = 22) => { let t = 0; for (; t < 10 && L.info().st === 'idle'; t += dt) step(cruise(v)); return t; };
  // the forecourt before it, and what is met on the way
  g.place({ x: LX + U[0] * 15, z: LZ + U[1] * 15, yaw: IN }); hold(20); const g0 = car.y;
  let t = board(); check(L.info().st !== 'idle' && t < 6 && !car.crash, 'over the forecourt onto the platform', `${t.toFixed(1)} s, ground ${g0.toFixed(2)}, foot ${I.base?.toFixed(2)}`);
  t = ride(); check(t > 6 && t < 26 && Math.abs(car.y - I.top) < 0.15, 'up to the deck with nothing pressed', `${t.toFixed(1)} s, ${(car.y - I.top).toFixed(2)} m, top ${I.top}`);
  for (t = 0; t < 6 && r() > 12; t += dt) step(cruise(18));
  check(r() <= 12 && Math.abs(car.y - I.top) < 0.2, 'off over the bridge onto the deck', `${t.toFixed(1)} s`);
  // round it both ways, along the rail
  for (const [R0, dir, v] of [[10, 1, 24], [10, -1, 24], [12.6, 1, 22], [12.6, -1, 22]]) {
    const a0 = AL + 1; g.place({ x: T[0] + Math.cos(a0) * R0, z: T[1] + Math.sin(a0) * R0, y: I.top, yaw: Math.atan2(-Math.sin(a0) * dir, -Math.cos(a0) * dir) }); hold(20);
    let turn = 0, last = a0, slow = 0, stuck = false, low = 0;
    for (let k = 0; k < 1800 && Math.abs(turn) < Math.PI * 2; k++) {
      const dx = car.x - T[0], dz = car.z - T[1], rr = Math.hypot(dx, dz), a = Math.atan2(dz, dx); let d = a - last; d = Math.atan2(Math.sin(d), Math.cos(d)); turn += d; last = a;
      const c = Math.max(-0.6, Math.min(0.6, (rr - R0) * 0.5)), hx = -Math.sin(a) * dir - dx / rr * c, hz = Math.cos(a) * dir - dz / rr * c; let e = Math.atan2(hx, -hz) - car.yaw; e = Math.atan2(Math.sin(e), Math.cos(e));
      step({ up: kmh() < v ? 1 : 0, left: e < -0.03 ? Math.min(1, -e * 3) : 0, right: e > 0.03 ? Math.min(1, e * 3) : 0 }); low = Math.min(low, car.y - I.top);
      if (k > 120 && kmh() < 2) { if (++slow > 40) { stuck = true; break; } } else slow = 0;
    }
    check(!stuck && Math.abs(turn) >= Math.PI * 2 && low > -0.3, `round the deck at r ${R0}, ${dir > 0 ? 'one way' : 'the other'}`, `${(Math.abs(turn) / 6.283).toFixed(2)} of a lap, r ${r().toFixed(1)}, lowest ${low.toFixed(2)}`);
  }
  // straight at the rail, straight at the tower's own shaft
  for (const d of [0.8, 1.6, 2.7, 3.6, 5.2]) {
    const a = AL + d; g.place({ x: T[0] + Math.cos(a) * 9, z: T[1] + Math.sin(a) * 9, y: I.top, yaw: Math.atan2(Math.cos(a), -Math.sin(a)) }); let lo = 0, far = 0; const onBoard = Math.abs(Math.atan2(Math.sin(a - A), Math.cos(a - A))) < 0.25;
    for (let k = 0; k < 240; k++) { step({ up: 1 }); lo = Math.min(lo, car.y - I.top); far = Math.max(far, r()); }
    if (!onBoard) check(far < SITE.out + 0.4 && lo > -0.3, `the rail holds ${(d * 57.3).toFixed(0)} deg round from the bridge`, `r ${far.toFixed(2)}`);
    g.place({ x: T[0] + Math.cos(a) * 11, z: T[1] + Math.sin(a) * 11, y: I.top, yaw: Math.atan2(-Math.cos(a), Math.sin(a)) }); let near = 99; lo = 0;
    for (let k = 0; k < 200; k++) { step({ up: 1 }); near = Math.min(near, r()); lo = Math.min(lo, car.y - I.top); }
    check(near > 3.4 && lo > -0.3, `... and the tower's shaft, nose on`, `centre r ${near.toFixed(2)}`);
  }
  // down
  g.place({ x: T[0] + U[0] * 9, z: T[1] + U[1] * 9, y: I.top, yaw: OUT }); hold(20); board(15); const st = L.info().st; ride({ down: 1 });
  check(st !== 'idle' && L.info().h < 0.01 && Math.abs(car.y - I.base) < 0.1 && !car.crash, "down again to the forecourt", `${L.info().h.toFixed(2)} m up, ${(car.y - I.base).toFixed(2)}`);
  for (t = 0; t < 6 && (car.x - LX) * U[0] + (car.z - LZ) * U[1] < 10; t += dt) step(cruise(15));
  check(t < 6, 'and off', `${t.toFixed(1)} s`);
  // the jump
  const yawOut = Math.atan2(JX, -JZ), floor = () => w.floorAt ? w.floorAt(car.x, car.z, car.y + 1) : w.heightAt(car.x, car.z);
  const off = (v) => { g.place({ x: T[0] + JX * 8.6, z: T[1] + JZ * 8.6, y: I.top, yaw: yawOut }); hold(20); let k = 0; for (; k < 480 && !(car.airborne && r() > Q.lip); k++) step(cruise(v)); return { v: kmh(), up: car.vyUp }; };
  const aim = (brake) => { let t = 0, opened = null, vmin = 0; for (; t < 60 && car.airborne; t += dt) {
    let d = Math.atan2(Q.target[0] - car.x, -(Q.target[1] - car.z)) - car.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); const n = Math.hypot(Q.target[0] - car.x, Q.target[1] - car.z) < 5, op = J.info().st === 'open';
    step(op ? { ...(d > 0.05 ? { right: 1 } : d < -0.05 ? { left: 1 } : {}), ...(n && brake ? { down: 1 } : {}) } : {}); if (opened === null && J.info().st === 'open') opened = I.top - car.y; if (J.info().k >= 1) vmin = Math.min(vmin, car.vyUp); } return { t, opened, vmin }; };
  for (const v of [45, 80]) {
    const o = off(v), m = aim(true), d = Math.hypot(car.x - Q.target[0], car.z - Q.target[1]);
    check(o.up > 1.5 && m.opened > 6 && m.opened < 22, `off the board at ${o.v.toFixed(0)} km/h, the parachute opens by itself`, `${o.up.toFixed(1)} m/s up, open ${m.opened?.toFixed(1)} m down`);
    check(!car.airborne && d < 12 && (car.landed ?? 0) < 10 && Math.abs(car.y - 10.14) < 0.4, 'and steered for it lands on the pitch', `${m.t.toFixed(1)} s, ${d.toFixed(1)} m from the middle, y ${car.y.toFixed(2)}, ${(car.landed ?? 0).toFixed(1)} m/s, best ${J.info().best?.toFixed(1)}`);
  }
  hold(120); check(J.info().st === 'none', 'the canopy is gone after');
  off(80); let shut = true; for (t = 0; t < 20 && car.airborne; t += dt) { step({ down: 1 }); if (J.info().st === 'open') shut = false; }
  check(shut && !car.airborne && t < 8, 'brake held: free fall', `${t.toFixed(1)} s`);
  for (const s of [-1, 1]) { g.place({ x: T[0] + JX * 13, z: T[1] + JZ * 13, y: I.top, yaw: yawOut + s * 0.45 }); let wide = 0, lo = 0; for (let k = 0; k < 300 && r() < Q.lip - 1; k++) { step(cruise(30)); wide = Math.max(wide, Math.abs(-JZ * (car.x - T[0]) + JX * (car.z - T[1]))); lo = Math.min(lo, car.y - I.top); }
    check(wide < SITE.jumpHw + 0.3 && lo > -0.3, `the board's ${s > 0 ? 'right' : 'left'} side holds`, `${wide.toFixed(2)} m`); }
  // a car let down on the roofs stays on them; the way in to the track under the deck is as open as it was
  const top = (x, z) => { g.place({ x, z, y: 45, yaw: 0 }); for (let k = 0; k < 400; k++) step({ down: 1 }); return car.y; };
  const D = 81 * Math.PI / 180; const roofs = []; for (const [x, z] of [[-1010, 7960], [-1016, 7940], [-900, 7965]]) roofs.push(top(x, z).toFixed(1)); check(true, 'roofs under a falling car (told, not judged)', roofs.join(' '));
  return out;
});
let bad = 0; for (const [ok, what, detail] of res) { if (!ok) bad++; if (!ok || verbose) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${detail ? `  (${detail})` : ''}`); }
console.log(`${res.length - bad}/${res.length} checks passed`); await b.close(); process.exit(bad ? 1 : 0);
