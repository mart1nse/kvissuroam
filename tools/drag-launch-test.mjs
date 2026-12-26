// Drag strip launch check (src/race/drag.js): each car revved in neutral to a range of revs, the clutch dropped into
// first flat out (A at green), shifted up at its shift point, timed to 60 ft, 1/8 and 1/4 mile. A good launch must
// be worth something: some revs between idle and the limiter give a better 60 ft than both a bog off idle and a
// launch off the limiter (unless the car is four-wheel drive with grip to spare, where more revs only ever help a little).
// Run: node tools/drag-launch-test.mjs [car]   (band: the launch revs' green arc; limits: the board's limits per car)
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh, stickShift, dragWindow } from '../src/cars/physics.js';
const world = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const dt = 1 / 120;
const only = process.argv[2];
const KEEP = -1;
const RWD_GAIN = 0.08, LIT = process.argv.includes("lit");
const FT60 = 18.288, EIGHTH = 201.168, QUARTER = 402.336;

function run(spec, rpm) {
  const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
  car.stick = true; car.neutral = true;
  for (let t = 0; t < 1; t += dt) stepCar(car, {}, world, dt);          // settle
  // rev it in neutral to `rpm` (the test holds the free revs there; the throttle is down at the drop)
  for (let t = 0; t < 0.5; t += dt) { stepCar(car, { up: 1 }, world, dt); car.free = rpm; car.x = car.z = 0; car.vx = car.vy = car.yawRate = 0; }
  car.free = rpm; car.rpm = rpm;
  stickShift(car, 1);
  let t = 0, d = 0, t60 = 0, t8 = 0, tq = 0, v8 = 0, vq = 0, x0 = car.x, z0 = car.z;
  const ev = spec.engine.type === 'ev';
  while (t < 40 && !tq) {
    // (a driver keeping it in the lane: a touch of opposite lock as the tail steps out, as a player does)
    const steer = Math.max(-1, Math.min(1, KEEP * (car.yaw * 3 + car.yawRate)));
    stepCar(car, { up: 1, steer }, world, dt);
    t += dt;
    // shift up at the shift point (a driver watching the shift light)
    // (on the road's revs, not the spinning tyres': with the tyres lit the revs fly up long before the gear is used)
    const road = (Math.abs(car.vx) / spec.wheelRadius) * spec.gears[car.gear - 1] * spec.finalDrive * (60 / (2 * Math.PI));
    // (or, with the tyres lit and the needle on the limiter, once the road is most of the way there: as a player does at SHIFT UP!)
    const lit = car.rpm >= spec.engine.redline - 150 && road >= spec.engine.shiftRpm * 0.75;
    // (at the car's shift window on the needle, once the road is most of the way there: an upshift from under the window
    // takes longer, dragWindow in physics.js, 3 Dec 2026)
    if (!ev && car.shiftTimer <= 0 && ((car.rpm >= dragWindow(spec)[0] && road >= dragWindow(spec)[0] * 0.75) || (LIT && lit)) && car.gear < spec.gears.length) stickShift(car, 1);
    d = Math.hypot(car.x - x0, car.z - z0);
    if (!t60 && d >= FT60) t60 = t;
    if (!t8 && d >= EIGHTH) { t8 = t; v8 = speedKmh(car); }
    if (!tq && d >= QUARTER) { tq = t; vq = speedKmh(car); }
  }
  return { t60, t8, tq, v8, vq };
}

let ok = true;
for (const spec of Object.values(CARS)) {
  if (only && spec.id !== only) continue;
  if (spec.thrusters) continue;
  const e = spec.engine, ev = e.type === 'ev';
  const revs = ev ? [0] : [];
  if (!ev) for (let r = e.idle; r <= e.redline; r += (e.redline - e.idle) / 8) revs.push(Math.round(r));
  const res = revs.map((r) => ({ r, ...run(spec, r) }));
  const best = res.reduce((a, b) => (b.tq && b.tq < a.tq ? b : a), res[0]);
  const lo = res[0], hi = res[res.length - 1];
  const line = res.map((x) => `${ev ? 'EV' : x.r}:${x.t60.toFixed(2)}/${x.tq.toFixed(2)}`).join(' ');
  const sweet = !ev && best.r > lo.r && best.r < hi.r;
  // (a rear-driven car, Martin 2026-12-03: the launch revs must matter: a sweet spot, and off the limiter at least
  // RWD_GAIN s slower to 60 ft than at the best revs, and every launch must finish)
  let bad = '';
  if (res.some((x) => !x.tq)) bad = 'a launch never finished';
  else if (!ev && spec.drive === 'rwd' && spec.engine.redline > 3000) {
    const b60 = Math.min(...res.map((x) => x.t60));
    if (!sweet) bad = 'no sweet spot';
    else if (hi.t60 < b60 + RWD_GAIN) bad = `off the limiter only ${(hi.t60 - b60).toFixed(2)} s slower to 60 ft`;
  }
  if (bad) { ok = false; console.log(`FAIL ${spec.id}: ${bad}`); }
  console.log(`${spec.short.padEnd(14)} ${spec.drive} best ${ev ? '' : `${best.r} rpm `}60ft ${best.t60.toFixed(2)} 1/8 ${best.t8.toFixed(2)} @${best.v8.toFixed(0)} 1/4 ${best.tq.toFixed(2)} @${best.vq.toFixed(0)} km/h ${ev ? '' : sweet ? 'sweet spot' : 'edge'}\n   ${line}`);
}

// with `sweep=from:to:step` (and a car): its 60 ft / 1/4 mile at those revs
const sw = process.argv.find((a) => a.startsWith('sweep='));
if (sw && only) {
  const [a, b, st] = sw.slice(6).split(':').map(Number);
  for (let r = a; r <= b; r += st) { const x = run(CARS[only], r); console.log(`${r}: 60ft ${x.t60.toFixed(3)} 1/4 ${x.tq.toFixed(3)}`); }
}
if (!ok) process.exitCode = 1;
console.log(ok ? 'drag launch: ok' : 'drag launch: FAIL');

// with `band`: the revs whose quarter mile is within 0.05 s of the best, for the dial's green arc (LAUNCH in src/race/drag.js)
if (process.argv.includes('band')) {
  const out = {};
  for (const spec of Object.values(CARS)) {
    const e = spec.engine;
    if (spec.thrusters || e.type === 'ev') continue;
    const res = [];
    for (let r = e.idle; r <= e.redline; r += 100) res.push({ r, ...run(spec, r) });
    const best = Math.min(...res.map((x) => x.tq));
    const good = res.filter((x) => x.tq <= best + 0.05).map((x) => x.r);
    out[spec.id] = [Math.min(...good), Math.max(...good)];
  }
  console.log(JSON.stringify(out));
}

// with `limits`: each car's quickest quarter mile here less 5 % and its trap speed there and 8 % more: what the server
// believes of a drag time on the board (DRAG_LIMITS in src/race/dragrules.js); with `eighth` too, of an eighth of a mile
// (Malmi's strip in Helsinki, 26 Dec 2026)
if (process.argv.includes('limits')) {
  const out = {};
  for (const spec of Object.values(CARS)) {
    const e = spec.engine;
    if (spec.thrusters) continue;
    const revs = [];
    if (e.type === 'ev') revs.push(0); else for (let r = e.idle; r <= e.redline; r += 250) revs.push(r);
    const res = revs.map((r) => run(spec, r));
    const [end, trap] = process.argv.includes('eighth') ? ['t8', 'v8'] : ['tq', 'vq'];
    const tq = Math.min(...res.map((x) => x[end])), vq = Math.max(...res.map((x) => x[trap]));
    out[spec.id] = [Math.floor(tq * 0.95 * 100) / 100, Math.ceil(vq * 1.08)];
  }
  console.log(JSON.stringify(out));
}
