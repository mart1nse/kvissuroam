// Handbrake turn on the four-wheel-drive cars (Martin 2026-11-26: as on a WRC car, the handbrake opens the centre
// coupling, the rear wheels lock and the engine or front motor keeps driving the fronts, so the throttle sets how
// fast they turn through the turn). From a steady speed the wheel goes to full lock and the handbrake is held for
// HOLD s at a fixed throttle, then let go with the wheel straightened and the throttle floored.
// Per car, surface, speed and throttle: the front tread's speed over the road while the handbrake is held (mean and
// most, m/s), the revs as it is let go, how far the car turned and how much speed it kept, and the rear wheels' spin
// just after (m/s). The front spin must grow with the throttle on every combustion car: that is the gas pedal
// setting the front wheel speed. Then the hairpin pivot from a standstill or a crawl (see the end). Run: node tools/handbrake-test.mjs [carId]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
const world = (surf) => ({ meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => surf, sdfAt: () => 100, sdfGrad: (x, z, o) => o });
const dt = 1 / 120, deg = (r) => (r * 180) / Math.PI, HOLD = 0.8;
const only = process.argv[2];
let bad = 0;
for (const [surf, name] of [[1, 'tarmac'], [2, 'gravel']]) {
  for (const kmh of [40, 70]) {
    console.log(`\n${name}, ${kmh} km/h, ${HOLD} s on the handbrake at full lock`);
    for (const spec of Object.values(CARS)) {
      if (spec.drive !== 'awd' || (only && spec.id !== only)) continue;
      const rows = [];
      for (const thr of [0, 0.5, 1]) {
        const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
        const w = world(surf);
        car.vx = kmh / 3.6;
        // (settle at that speed first: the gear, the revs and the tyres' creep)
        for (let t = 0; t < 1.5; t += dt) { stepCar(car, { up: 0.3 }, w, dt); car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0; car.yaw = 0; }
        const v0 = speedKmh(car);
        let sumF = 0, maxF = 0, n = 0;
        for (let t = 0; t < HOLD; t += dt) {
          stepCar(car, { up: thr, steer: 1, handbrake: 1 }, w, dt);
          sumF += car.slipVF; maxF = Math.max(maxF, car.slipVF); n++;
        }
        const rpm = car.rpm, turned = deg(car.yaw), vHb = speedKmh(car);
        let rearMax = 0;
        for (let t = 0; t < 0.3; t += dt) { stepCar(car, { up: 1, steer: 0 }, w, dt); rearMax = Math.max(rearMax, car.slipVR); }
        rows.push({ thr, mean: sumF / n, maxF, rpm, turned, kept: vHb / v0, rearMax });
      }
      const ice = spec.engine.type === 'ice';
      // (the throttle must turn the fronts faster: more spin at full throttle than at none)
      const grows = rows[2].mean > rows[0].mean + 0.5;
      if (ice && !grows) bad++;
      console.log(`  ${spec.short.padEnd(13)}${spec.engine.type.padEnd(4)}` + rows.map((r) =>
        ` | thr ${r.thr.toFixed(1)}: front ${r.mean.toFixed(1)}/${r.maxF.toFixed(1)} m/s, ${String(Math.round(r.rpm)).padStart(4)} rpm, turned ${r.turned.toFixed(0).padStart(3)} deg, kept ${(r.kept * 100).toFixed(0)} %, rear after ${r.rearMax.toFixed(1)}`).join('')
        + (ice && !grows ? '  FRONTS NOT DRIVEN' : ''));
    }
  }
}
if (bad) { console.log(`\n${bad} rows where the throttle did not turn the fronts faster`); process.exitCode = 1; }

// The hairpin pivot (Martin 2026-11-27: "at very low speeds and also standing still, when I have the handbrake on,
// turn full lock, give it the beans, it should start dragging the front around quicker"). From a standstill or a crawl,
// handbrake, full lock and full throttle all at once for 2 s (the push eases in as the revs rise, Martin 27 Nov): how far round the car has come after 1 and 2 s and how
// far its middle has gone. Judged on the rally cars with an engine (22B, Focus WRC, 200 Avant): at least PIVOT_MIN
// degrees in the 2 s from a standstill on tarmac and on gravel, no car past PIVOT_MAX (a spin on the spot, not a turn).
// And held on, no car may turn faster than PIVOT_RATE deg/s over the sixth second, on any ground and from any of these
// speeds (Martin 2026-12-26, of the Murciélago spinning on the spot at 190: "make the handrbake on and flooring it with full
// lock turning effect slower. geenrsal thing"; the 2 s were 140 to 270 degrees until then). And the start is the slow part of
// it (the same evening: "you can actuall increase the turning speed up bit up, but slow down the initial part of the turn, when
// it is starting"): no car more than PIVOT_FIRST degrees round in the first second, and the rally cars then turn at PIVOT_HELD
// deg/s at least.
// From a standstill it turns about the inside rear wheel (Martin 2026-12-07: "the pivot point when doing this to the left
// should be the left rear tire. the right rear will then be dragged around"): that wheel may wander at most PIVOT_INSIDE m
// in the 2 s (it went 2 to 2.7 m before, the car swinging about the middle of its rear axle).
const PIVOT_MIN = 60, PIVOT_MAX = 110, PIVOT_FIRST = 30, PIVOT_RATE = 125, PIVOT_HELD = 98, PIVOT_INSIDE = 0.8, RALLY = ['impreza', 'focus', 'audi200'];
// (where a rear wheel's tread is, side 1 = right, the inside one at full right lock)
const rearWheel = (car, side) => { const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw), y = side * car.spec.track / 2;
  return [car.x - fx * car.b + rx * y, car.z - fz * car.b + rz * y]; };
let badPivot = 0;
for (const [surf, name] of [[1, 'tarmac'], [2, 'gravel'], [0, 'grass']]) {
  for (const kmh of [0, 5, 10, 30]) {
    console.log(`\npivot, ${name}, from ${kmh} km/h: handbrake, full lock, floored for 2 s, then held on to 6 s`);
    for (const spec of Object.values(CARS)) {
      if (spec.drive !== 'awd' || (only && spec.id !== only)) continue;
      const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
      const w = world(surf);
      for (let t = 0; t < 1; t += dt) { stepCar(car, kmh ? { up: 0.3 } : {}, w, dt); car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0; car.yaw = 0; car.x = car.z = 0; }
      let at1 = 0, inMax = 0;
      const in0 = rearWheel(car, 1);
      for (let i = 1; i <= 240; i++) {
        stepCar(car, { up: 1, steer: 1, handbrake: 1 }, w, dt); if (i === 120) at1 = deg(car.yaw);
        const p = rearWheel(car, 1); inMax = Math.max(inMax, Math.hypot(p[0] - in0[0], p[1] - in0[1]));
      }
      const at2 = deg(car.yaw), gone = Math.hypot(car.x, car.z), v2 = speedKmh(car);
      let yaw5 = 0;
      for (let i = 1; i <= 480; i++) { stepCar(car, { up: 1, steer: 1, handbrake: 1 }, w, dt); if (i === 360) yaw5 = car.yaw; }
      const rate = deg(car.yaw - yaw5);
      // (rolling in at 30 it is a handbrake turn on the move first: only what it settles to is judged)
      const low = RALLY.includes(spec.id) && ((kmh === 0 && at2 < PIVOT_MIN) || rate < PIVOT_HELD), high = (kmh <= 10 && (at2 > PIVOT_MAX || at1 > PIVOT_FIRST)) || rate > PIVOT_RATE;
      const walks = kmh === 0 && at2 > 45 && inMax > PIVOT_INSIDE;
      if (low || high || walks) badPivot++;
      console.log(`  ${spec.short.padEnd(13)}${spec.engine.type.padEnd(4)} | 1 s: ${at1.toFixed(0).padStart(3)} deg | 2 s: ${at2.toFixed(0).padStart(3)} deg, ${v2.toFixed(0).padStart(2)} km/h, middle moved ${gone.toFixed(1)} m, inside rear wheel ${inMax.toFixed(2)} m | 6th s: ${rate.toFixed(0).padStart(3)} deg/s${low ? '  TOO SLOW' : high ? '  TOO FAR' : walks ? '  NOT ROUND THE INSIDE REAR' : ''}`);
    }
  }
}
if (badPivot) { console.log(`\n${badPivot} pivots too slow or too far`); process.exitCode = 1; }

// From a donut (Martin 2026-12-08: "if i start donuts before, then pull the handbrake and the car is essentially doing
// stationary burnouts/donuts, then the back kicks out again, as the handbrake is engaged and there is no momentum it
// should not be the case"): 8 s of full lock and full throttle on gravel and grass, then the handbrake too for 2 s. The
// middle all but stands while the tail swings, so the car must come to pivot about its inside rear wheel: on the rally
// cars that wheel's tread must go slower than DONUT_PLANT km/h on average over the last half second (it swung round at
// 12 km/h and more before).
const DONUT_PLANT = 5;
let badDonut = 0;
for (const [surf, name] of [[2, 'gravel'], [0, 'grass']]) {
  console.log(`\nfrom a donut, ${name}: 8 s full lock floored, then the handbrake on for 2 s`);
  for (const spec of Object.values(CARS)) {
    if (spec.drive !== 'awd' || (only && spec.id !== only)) continue;
    const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
    const w = world(surf);
    for (let t = 0; t < 8; t += dt) stepCar(car, { up: 1, steer: 1 }, w, dt);
    const v0 = speedKmh(car), y = car.spec.track / 2;
    const inSpeed = () => Math.hypot(car.vx - y * car.yawRate, car.vy - car.b * car.yawRate) * 3.6;
    const in0 = inSpeed();
    let late = 0, n = 0;
    for (let i = 1; i <= 240; i++) {
      stepCar(car, { up: 1, steer: 1, handbrake: 1 }, w, dt);
      if (i > 180) { late += inSpeed(); n++; }
    }
    late /= n;
    const bad = RALLY.includes(spec.id) && late > DONUT_PLANT;
    if (bad) badDonut++;
    console.log(`  ${spec.short.padEnd(13)}${spec.engine.type.padEnd(4)} | donut ${v0.toFixed(0).padStart(2)} km/h, inside rear ${in0.toFixed(0).padStart(2)} km/h | handbrake, last 0.5 s: inside rear ${late.toFixed(1)} km/h, turning ${deg(car.yawRate).toFixed(0)} deg/s${bad ? '  TAIL STILL SWINGS' : ''}`);
  }
}
if (badDonut) { console.log(`\n${badDonut} cars whose tail still swings with the handbrake pulled in a donut`); process.exitCode = 1; }
