// The jump off the TV tower's terrace (src/world/tln/teletornjump.js): the board's kicker throws a car up and out, the
// parachute opens by itself and brings it down slowly and level, steering turns it, BRAKE under it hangs over the target, it touches down softly and is
// measured from the target; BRAKE held keeps the parachute shut; the board's sides hold a car on it.
// Needs vite on :5173.   node tools/tower-jump-test.mjs [--verbose]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn&q=low', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(2300, -900, 300); __game.place({ x: 2350, z: -990, yaw: 0 }); });
await p.waitForFunction(() => __game.teletorn()?.jump.info().ready && __game.teletorn()?.lift.info().ready, null, { timeout: 300000 });
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const g = __game, car = g.car, w = g.world, L = g.teletorn().lift, Jm = g.teletorn().jump, I = Jm.info(), dt = 1 / 60;
  const T = [2307.2, -940.2], A = Math.PI / 2, JX = Math.cos(A), JZ = Math.sin(A);
  const out = [];
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp) => { const on = L.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); L.after(car, dt); Jm.after(car, dt, inp, false); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6;
  const r = () => Math.hypot(car.x - T[0], car.z - T[1]);
  const notes = [];
  const yawOut = Math.atan2(JX, -JZ);
  const off = (v, hold = {}) => {
    g.place({ x: T[0] + JX * 15, z: T[1] + JZ * 15, y: I.top, yaw: yawOut });
    for (let k = 0; k < 20; k++) step({});
    let lipY = null, lipVy = null, t = 0;
    for (; t < 8 && !(car.airborne && r() > I.lip); t += dt) { step({ up: kmh() < v ? 1 : 0 }); if (r() > I.lip - 0.5 && r() < I.lip && !car.airborne) lipY = car.y - I.top; }
    lipVy = car.vyUp;
    return { lipY, lipVy, t };
  };
  // 1: off the board at 80 km/h
  const a = off(80);
  check(a.lipVy > 3 && a.lipY > 0.9, 'the kicker throws the car up and out', `${(a.lipY ?? -1).toFixed(2)} m up at the lip, ${a.lipVy.toFixed(1)} m/s up`);
  // 2: the parachute opens, the car comes down slowly and level
  let opened = null, vmin = 0, tilt = 0, t = 0, full = 0;
  for (; t < 60 && car.airborne; t += dt) {
    step({});
    if (opened === null && Jm.info().st === 'open') opened = I.top - car.y;
    if (Jm.info().st === 'open' && Jm.info().k >= 1 && (full += dt) > 2) { vmin = Math.min(vmin, car.vyUp); tilt = Math.max(tilt, Math.abs(car.pitch), Math.abs(car.roll)); }
  }
  check(opened !== null && opened > 10 && opened < 20, 'the parachute opens by itself after a fall of about 12 m', `${opened?.toFixed(1)} m down`);
  check(vmin > -9.5 && tilt < 0.15, 'under it: down at about 8 m/s, level', `fastest ${(-vmin).toFixed(1)} m/s down, tilt ${tilt.toFixed(2)} rad`);
  const landedV = car.landed ?? 0, dTarget = Math.hypot(car.x - I.target[0], car.z - I.target[1]);
  check(!car.airborne && t > 12 && t < 40 && landedV < 10, 'a soft touchdown, slowly', `${t.toFixed(1)} s down, touched at ${landedV.toFixed(1)} m/s, ${dTarget.toFixed(1)} m from the target`);
  for (let k = 0; k < 120; k++) step({});
  check(Jm.info().st === 'none', 'the canopy is gone after', Jm.info().st);
  // 3: steering under it turns the car
  off(80);
  for (let k = 0; k < 360 && Jm.info().st !== 'open'; k++) step({});
  const y0 = car.yaw;
  for (let k = 0; k < 180; k++) step({ right: 1 });
  const turned = car.yaw - y0;
  check(turned > 1.0, 'steering turns it under the parachute', `${turned.toFixed(2)} rad in 3 s`);
  // aim it at the target: steer toward it all the way down, from the opening on, BRAKE (slow) once over it
  off(80);
  for (let k = 0; k < 360 && Jm.info().st !== 'open'; k++) step({});
  for (let k = 0; k < 60 * 40 && car.airborne; k++) {
    const want = Math.atan2(I.target[0] - car.x, -(I.target[1] - car.z));
    let d = want - car.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
    const near = Math.hypot(I.target[0] - car.x, I.target[1] - car.z) < 5;
    step({ ...(d > 0.05 ? { right: 1 } : d < -0.05 ? { left: 1 } : {}), ...(near ? { down: 1 } : {}) });
  }
  const dAim = Math.hypot(car.x - I.target[0], car.z - I.target[1]);
  check(!car.airborne && dAim < 15, 'steered for the target, it lands on it', `${dAim.toFixed(1)} m from the middle, best ${Jm.info().best?.toFixed(1)}`);
  // 4: BRAKE held: no parachute, the whole way down
  off(80);
  let shut = true, t2 = 0;
  for (; t2 < 20 && car.airborne; t2 += dt) { step({ down: 1 }); if (Jm.info().st === 'open') shut = false; }
  check(shut && !car.airborne && t2 < 8, 'brake held: free fall, no parachute', `${t2.toFixed(1)} s down`);
  // 5: the board's sides hold a car steered into them
  for (const s of [-1, 1]) {
    g.place({ x: T[0] + JX * 17, z: T[1] + JZ * 17, y: I.top, yaw: yawOut + s * 0.45 });
    let lo = 0, maxB = 0;
    for (let k = 0; k < 300 && r() < I.lip - 1; k++) {
      step({ up: kmh() < 40 ? 1 : 0 });
      const dx = car.x - T[0], dz = car.z - T[1];
      maxB = Math.max(maxB, Math.abs(-JZ * dx + JX * dz)); lo = Math.min(lo, car.y - I.top);
    }
    check(maxB < 2.9 && lo > -0.3, `the board's ${s > 0 ? 'right' : 'left'} side holds`, `out to ${maxB.toFixed(2)} m from its middle, lowest ${lo.toFixed(2)}`);
  }
  return out;
});
let pass = 0;
for (const [ok, what, detail] of res) { if (ok) pass++; if (verbose || !ok) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}  (${detail})`); }
console.log(`${pass}/${res.length} checks passed`);
await b.close();
process.exit(pass === res.length ? 0 : 1);
