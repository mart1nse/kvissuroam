// The TV tower's car lift (src/world/tln/teletornlift.js, Martin 29 Nov 2026): onto it, up with nothing pressed,
// off at the top onto the terrace, a timed lap round it, the rail and the lift's outer side holding a car at full
// throttle, back down with brake held, gas and brake on the way, put elsewhere mid-ride, a car run in fast, and
// another player's car in the shaft getting a platform. Drives with the game's own physics in the page, the lift's
// before/after round each step as main.js has them.
//   node tools/tower-lift-test.mjs [--verbose]        (vite dev server on :5173)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn&q=low', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(2300, -940, 300); __game.place({ x: 2350, z: -990, yaw: 0 }); });
await p.waitForFunction(() => __game.teletorn()?.lift.info().ready, null, { timeout: 300000 });
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const g = __game, car = g.car, w = g.world, L = g.teletorn().lift, I = L.info();
  const [LX, LZ] = I.at, U = I.u, T = [2307.2, -940.2], dt = 1 / 60;
  const out = [];
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp) => { const on = L.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); L.after(car, dt); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6;
  const along = () => (car.x - LX) * U[0] + (car.z - LZ) * U[1];
  const r = () => Math.hypot(car.x - T[0], car.z - T[1]);
  const IN = Math.atan2(-U[0], U[1]), OUT = Math.atan2(U[0], -U[1]);
  const hold = (n, inp) => { for (let k = 0; k < n; k++) step(inp); };
  const cruise = (v) => ({ up: kmh() < v ? 1 : 0 });
  const ride = (inp = {}) => { let t = 0, gap = 0; for (; t < 60 && L.info().st !== 'idle'; t += dt) { step(inp); const i = L.info(); gap = Math.max(gap, Math.abs(car.y - (i.base + i.h))); } return { t, gap }; };
  const board = (v = 22) => { let t = 0; for (; t < 10 && L.info().st === 'idle'; t += dt) step(cruise(v)); return t; };

  // 1-2: onto it from 13 m out, up with nothing pressed
  g.place({ x: LX + U[0] * 13, z: LZ + U[1] * 13, yaw: IN }); hold(20, {});
  let t = board();
  check(L.info().st !== 'idle' && t < 5, 'driven onto the platform it takes the car', `${t.toFixed(1)} s`);
  let up = ride();
  check(L.info().h > L.info().H - 0.01 && up.t > 10 && up.t < 26, 'up to the terrace with nothing pressed', `${up.t.toFixed(1)} s`);
  check(up.gap < 0.35, 'the car stays on the platform the whole way', `most ${up.gap.toFixed(2)} m off it`);
  check(Math.abs(car.y - I.top) < 0.15, 'stopped level with the terrace', `${(car.y - I.top).toFixed(2)} m`);
  // (nothing holds the platform up now: its sides up there are walls too. Full lock and gas, both ways, from its middle)
  for (const sv of [1, -1]) {
    g.place({ x: LX, z: LZ, y: I.top, yaw: IN + sv * 1.2 }); hold(5, {});
    let lo1 = Infinity;
    for (let k = 0; k < 200; k++) { step(L.info().st === 'idle' ? { up: 1, steer: sv } : {}); lo1 = Math.min(lo1, car.y - I.top); }
    check(lo1 > -0.3, `the platform's ${sv > 0 ? 'right' : 'left'} side holds up there`, `lowest ${lo1.toFixed(2)}`);
  }
  g.place({ x: LX + U[0] * 13, z: LZ + U[1] * 13, yaw: IN }); hold(400, {});
  board(); ride();
  // 3: reverse hard against the lift's outer side up there
  let lo = Infinity, far = -9;
  for (let k = 0; k < 240; k++) { step({ down: 1 }); lo = Math.min(lo, car.y - I.top); far = Math.max(far, along()); }
  check(lo > -0.3 && far < 4, 'the outer side holds a car reversing at full throttle', `furthest ${far.toFixed(2)} m out, lowest ${lo.toFixed(2)}`);
  // 4: off over the bridge onto the terrace
  for (t = 0; t < 6 && r() > 20; t += dt) step(cruise(20));
  check(r() <= 20 && Math.abs(car.y - I.top) < 0.2, 'driven off over the bridge onto the terrace', `${t.toFixed(1)} s, r ${r().toFixed(1)}`);
  // 5: a lap round the ring (clockwise as seen from above), from the bridge's mouth
  { const a = Math.atan2(U[1], U[0]) + 0.05; g.place({ x: T[0] + Math.cos(a) * 19.5, z: T[1] + Math.sin(a) * 19.5, y: I.top, yaw: a }); hold(30, {}); }
  const best0 = L.info().lapBest;
  lo = Infinity;
  for (let k = 0; k < 60 * 30 && L.info().lapBest === best0; k++) {
    const dx = car.x - T[0], dz = car.z - T[1], rr = Math.hypot(dx, dz);
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    const px = dz / rr - (dx / rr) * (rr - 17) * 0.15, pz = -dx / rr - (dz / rr) * (rr - 17) * 0.15;
    step({ up: kmh() < 40 ? 0.7 : 0, steer: Math.max(-1, Math.min(1, Math.atan2(px * rx + pz * rz, px * fx + pz * fz) * 2.5)) });
    lo = Math.min(lo, car.y - I.top);
  }
  check(L.info().lapBest !== best0 && L.info().lapBest < 20, 'a lap of the terrace is timed', `${L.info().lapBest?.toFixed(2)} s`);
  check(lo > -0.3, 'never below the terrace on the way round', `${lo.toFixed(2)}`);
  // 6: the rail at full throttle, straight at it from the middle of the ring
  for (const a of [0.7, Math.PI / 2, Math.PI, -Math.PI / 2].map((d) => Math.atan2(U[1], U[0]) + d)) {
    g.place({ x: T[0] + Math.cos(a) * 15, z: T[1] + Math.sin(a) * 15, y: I.top, yaw: Math.atan2(Math.cos(a), -Math.sin(a)) });
    let lo2 = Infinity, rmax = 0;
    for (let k = 0; k < 240; k++) { step({ up: 1 }); lo2 = Math.min(lo2, car.y - I.top); rmax = Math.max(rmax, r()); }
    check(rmax < 21.4 && lo2 > -0.3, `the rail holds ${((a - Math.atan2(U[1], U[0])) * 180 / Math.PI).toFixed(0)} deg round from the bridge`, `r ${rmax.toFixed(2)}`);
  }
  // 6b: the storey's wall stands at its glass (Martin 30 Nov: "allow to drive more inside to the wall"): straight at
  // it from the rail, and along it steering in; the car comes up to the glass and never through it
  for (const d of [0.9, 2.2, -2.0]) {
    const a = Math.atan2(U[1], U[0]) + d;
    g.place({ x: T[0] + Math.cos(a) * 19, z: T[1] + Math.sin(a) * 19, y: I.top, yaw: Math.atan2(-Math.cos(a), Math.sin(a)) });
    let rmin = Infinity;
    for (let k = 0; k < 240; k++) { step({ up: 1 }); rmin = Math.min(rmin, r()); }
    check(rmin > 13.05 + 1.0 && rmin < 13.05 + 2.6, `nose up to the glass ${(d * 180 / Math.PI).toFixed(0)} deg round`, `centre r ${rmin.toFixed(2)}`);
  }
  {
    const a = Math.atan2(U[1], U[0]) + Math.PI;
    g.place({ x: T[0] + Math.cos(a) * 15, z: T[1] + Math.sin(a) * 15, y: I.top, yaw: Math.atan2(Math.cos(a), -Math.sin(a)) + Math.PI / 2 });
    let rmin = Infinity;
    for (let k = 0; k < 300; k++) { step({ ...cruise(30), left: 1 }); step({ ...cruise(30), right: 1 }); rmin = Math.min(rmin, r()); }
    check(rmin > 13.05 + 0.6 && rmin < 13.05 + 1.5 && Math.abs(car.y - I.top) < 0.3, 'side along the glass', `centre r ${rmin.toFixed(2)}`);
  }
  // 6c: never drawn in through the storey's wall (Martin 1 Dec: "got stuck when driving too close to the inner side"):
  // put beside the glass both ways round, along it steering in, then away again
  for (const [d, side] of [[0.5, 1], [2.0, 1], [-1.5, -1], [3.0, -1]]) {
    const a = Math.atan2(U[1], U[0]) + d, tx = -Math.sin(a) * side, tz = Math.cos(a) * side;
    g.place({ x: T[0] + Math.cos(a) * 14.1, z: T[1] + Math.sin(a) * 14.1, y: I.top, yaw: Math.atan2(tx, -tz) });
    let rmin = Infinity;
    for (let k = 0; k < 240; k++) { step({ up: kmh() < 30 ? 1 : 0, [side > 0 ? 'right' : 'left']: 1 }); rmin = Math.min(rmin, r()); }
    const r0 = r();
    for (let k = 0; k < 180; k++) { step({ up: 1, [side > 0 ? 'left' : 'right']: 1 }); rmin = Math.min(rmin, r()); }
    check(rmin > 13.05 + 0.5 && r() > r0 + 1.5 && Math.abs(car.y - I.top) < 0.3, `along the glass steering in and away again, ${(d * 180 / Math.PI).toFixed(0)} deg round`, `closest r ${rmin.toFixed(2)}, out from ${r0.toFixed(1)} to ${r().toFixed(1)}`);
  }
  // 6d: laps round the terrace's outer part past the bridge's and the board's mouths (1 Dec: cars on the outer line
  // stopped dead at their far sides, one went out through the rail beside the board): never stopped, never off it
  for (const [R0, dir, v] of [[19.8, 1, 45], [19.8, -1, 45], [20.4, 1, 35], [20.4, -1, 35]]) {
    const a0 = 0.3;
    g.place({ x: T[0] + Math.cos(a0) * R0, z: T[1] + Math.sin(a0) * R0, y: I.top, yaw: Math.atan2(-Math.sin(a0) * dir, -Math.cos(a0) * dir) });
    hold(20, {});
    let turn = 0, aPrev = a0, slow = 0, stuck = false, low = 0;
    for (let k = 0; k < 60 * 30 && Math.abs(turn) < Math.PI * 2; k++) {
      const dx = car.x - T[0], dz = car.z - T[1], rr = Math.hypot(dx, dz), a = Math.atan2(dz, dx);
      let d = a - aPrev; d = Math.atan2(Math.sin(d), Math.cos(d)); turn += d; aPrev = a;
      const corr = Math.max(-0.6, Math.min(0.6, (rr - R0) * 0.5)), hx = -Math.sin(a) * dir - (dx / rr) * corr, hz = Math.cos(a) * dir - (dz / rr) * corr;
      let e = Math.atan2(hx, -hz) - car.yaw; e = Math.atan2(Math.sin(e), Math.cos(e));
      step({ up: kmh() < v ? 1 : 0, left: e < -0.03 ? Math.min(1, -e * 3) : 0, right: e > 0.03 ? Math.min(1, e * 3) : 0 });
      low = Math.min(low, car.y - I.top);
      if (k > 120 && kmh() < 3) { if (++slow > 30) { stuck = true; break; } } else slow = 0;
    }
    check(!stuck && Math.abs(turn) >= Math.PI * 2 && low > -0.3, `a lap ${R0 > 20 ? 'on the outer line' : 'just inside it'} at ${v} km/h, ${dir > 0 ? 'one way' : 'the other way'}`, `${(Math.abs(turn) / (Math.PI * 2)).toFixed(2)} of a lap${stuck ? `, stopped at r ${r().toFixed(1)}` : ''}, lowest ${low.toFixed(2)}`);
  }
  // 7: back down: from the terrace out over the bridge onto the platform, brake held all the way
  g.place({ x: T[0] + U[0] * 17, z: T[1] + U[1] * 17, y: I.top, yaw: OUT }); hold(30, {});
  t = board(18);
  check(L.info().st !== 'idle', 'driven onto it from the bridge it takes the car down', `${t.toFixed(1)} s`);
  let vmin = 0; up = { t: 0, gap: 0 };
  for (; up.t < 60 && L.info().st !== 'idle'; up.t += dt) { step({ down: 1 }); vmin = Math.min(vmin, L.info().v); up.gap = Math.max(up.gap, Math.abs(car.y - (L.info().base + L.info().h))); }
  check(L.info().h < 0.01 && -vmin * 3.6 > 100, 'brake held: a drop to the foot', `${up.t.toFixed(1)} s, fastest ${(-vmin * 3.6).toFixed(0)} km/h`);
  check(up.gap < 0.35 && car.y - w.heightAt(car.x, car.z) < 0.4 && !car.crash, 'the car is on the platform and on its wheels at the foot', `${up.gap.toFixed(2)}`);
  // 8: off at the foot, out the way it faces
  for (t = 0; t < 6 && along() < 9; t += dt) step(cruise(15));
  check(along() >= 9, 'driven off at the foot', `${t.toFixed(1)} s`);
  // 9: gas speeds it up, brake slows it to a stop and then takes it down
  g.place({ x: LX + U[0] * 13, z: LZ + U[1] * 13, yaw: IN }); hold(20, {});
  board();
  hold(60, {});
  const v1 = L.info().v; hold(120, { up: 1 }); const v2 = L.info().v;
  hold(240, { down: 1 }); const v3 = L.info().v, h3 = L.info().h;
  hold(30, {}); const h4 = L.info().h;
  check(v2 > v1 + 5, 'gas: faster', `${v1.toFixed(1)} -> ${v2.toFixed(1)} m/s`);
  check(v3 < 0 && h4 < h3, 'brake: slower to a stop, then down', `${v3.toFixed(1)} m/s`);
  // 10: put elsewhere mid-ride: off the lift, which goes back to the foot
  g.place({ x: 2350, z: -1000, yaw: 0 }); hold(2, {});
  check(L.info().st === 'idle', 'put elsewhere mid-ride: off the lift');
  hold(400, {});
  check(L.info().h < 0.01, 'the platform waits at the foot again', `${L.info().h.toFixed(1)}`);
  // 11: run in fast: taken and held, no crash
  g.place({ x: LX + U[0] * 28, z: LZ + U[1] * 28, yaw: IN }); hold(20, {});
  let vin = 0;
  for (t = 0; t < 12 && L.info().st === 'idle'; t += dt) { vin = kmh(); step({ up: 1 }); }
  hold(60, {});
  check(L.info().st === 'ride' && vin > 35 && !car.crash && Math.hypot(car.x - LX, car.z - LZ) < 0.1, 'a car run in fast is taken too', `${vin.toFixed(0)} km/h, ${L.info().st}, ${along().toFixed(1)} m, ${t.toFixed(1)} s`);
  g.place({ x: 2350, z: -1000, yaw: 0 }); hold(400, {});
  // 12: another player's car in the shaft gets a platform of its own
  const i = L.info();
  L.show([{ x: LX + 0.4, z: LZ - 0.3, y: i.base + 60 }], car);
  check(L.info().others === 1, "another player's car in the shaft gets a platform", `${L.info().others}`);
  L.show([], car);
  check(L.info().others === 0, '... gone again once it is out');
  return out;
});
let fails = 0;
for (const [ok, what, detail] of res) { if (!ok) fails++; if (!ok || verbose) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${detail ? `  (${detail})` : ''}`); }
console.log(`${res.length - fails}/${res.length} checks passed`);
await b.close();
process.exit(fails ? 1 : 0);
