// Downshifts past the redline (Martin 2026-12-10, after KrisL's Audru LFA record: Z on the automatic dragged the revs to
// 121 % of the redline through every braking zone). The engine's drag adds no braking over the pedal's: a full stop with
// Z pressed all the way down, or the MANUAL lever's downshifts, is no shorter than on the brakes alone (before: the Focus
// 0.36 s, the CGT 0.18 s, the F40 0.1 s shorter from 200 to 80 km/h). And the drag, past the driven tyres' grip with the
// brakes, lets them slide as locked: braking into a bend with Z, a rear-driven car's tail comes round further.
// Run: node tools/overrev-test.mjs
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, shiftGear, stickShift } from '../src/cars/physics.js';

const flat = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const dt = 1 / 60;
const TOL = 0.025;              // s: a stop with the downshifts may be this much shorter (a step's grain, and the
                                // ordinary engine braking of a lower gear within the redline, which stays)

function upTo(id, kmh, stick) {
  const s = CARS[id], car = createCar(s, { x: 0, z: 0, yaw: 0 });
  if (stick) car.hand = true;
  for (let i = 0; i < 60 * 60 && car.vx < kmh / 3.6; i++) {
    if (stick && car.shiftTimer <= 0 && car.gear < s.gears.length && car.rpm > s.engine.redline - 300) stickShift(car, 1);
    stepCar(car, { up: 1 }, flat, dt);
  }
  // (settled on a light throttle for half a second: flat out in a low gear the tyres may still be spinning there)
  for (let i = 0; i < 30; i++) stepCar(car, { up: 0.3 }, flat, dt);
  return car;
}
// seconds from v0 to v1 on the brakes, with mode 'brake' (alone), 'z' (Z on the automatic each step), 'stick' (the lever
// down each step), 'lever' (the MANUAL gearbox, brakes alone)
function stop(id, v0, v1, mode) {
  const car = upTo(id, v0, mode === 'stick' || mode === 'lever');
  let t = 0, over = 0, slip = 0;
  while (Math.hypot(car.vx, car.vy) > v1 / 3.6 && t < 20) {
    if (mode === 'z') shiftGear(car, -1);
    if (mode === 'stick') stickShift(car, -1);
    stepCar(car, { down: 1 }, flat, dt); t += dt;
    if (car.overRev > 0) over += dt;
    slip = Math.max(slip, Math.atan2(Math.abs(car.vy), Math.abs(car.vx)) * 180 / Math.PI);
  }
  return { t, over, slip };
}
// body slip (deg) after 1.5 s braking into a bend at v0 with the wheel at steer, Z every 0.1 s or not
function entry(id, v0, steer, z) {
  const car = upTo(id, v0, false);
  for (let i = 1; i <= 90; i++) {
    if (z && i % 6 === 1) shiftGear(car, -1);
    stepCar(car, { down: 1, steer }, flat, dt);
  }
  return Math.atan2(Math.abs(car.vy), Math.max(Math.abs(car.vx), 0.1)) * 180 / Math.PI;
}

let bad = 0;
const ice = Object.keys(CARS).filter((id) => CARS[id].engine.type !== 'ev' && !CARS[id].thrusters);
console.log('Full stops, seconds: brakes alone | Z all the way down (s past the redline) | MANUAL gearbox: brakes alone, lever down (s past)');
for (const id of ice) {
  const row = [];
  for (const [v0, v1] of [[200, 80], [160, 60], [120, 50]]) {
    if (id === 'bus' && v0 > 90) continue;
    const b = stop(id, v0, v1, 'brake'), z = stop(id, v0, v1, 'z'), l = stop(id, v0, v1, 'lever'), m = stop(id, v0, v1, 'stick');
    const short = z.t < b.t - TOL || m.t < Math.min(b.t, l.t) - TOL;   // (the lever down: against either, an automatic changes down too)
    if (short) bad++;
    row.push(`${v0}->${v1}: ${b.t.toFixed(2)} | ${z.t.toFixed(2)} (${z.over.toFixed(1)}${z.slip > 10 ? `, slid ${z.slip.toFixed(0)} deg` : ''}) | ${l.t.toFixed(2)} ${m.t.toFixed(2)} (${m.over.toFixed(1)}${m.slip > 10 ? `, slid ${m.slip.toFixed(0)} deg` : ''})${short ? '  SHORTER' : ''}`);
  }
  if (id === 'bus') { const b = stop(id, 80, 30, 'brake'), z = stop(id, 80, 30, 'z'); if (z.t < b.t - TOL) bad++; row.push(`80->30: ${b.t.toFixed(2)} | ${z.t.toFixed(2)}`); }
  console.log(`  ${id.padEnd(11)} ${row.join('   ')}`);
}
console.log('Braking into a bend at 150 km/h, wheel at 0.25: body slip after 1.5 s, brakes alone -> with Z');
for (const id of ['lfa', 'cgt', 'f40', 'm3', 'w201', 'gt3rs']) {
  const b = entry(id, 150, 0.25, false), z = entry(id, 150, 0.25, true);
  const ok = z >= b + 4;
  if (!ok) bad++;
  console.log(`  ${id.padEnd(11)} ${b.toFixed(1)} -> ${z.toFixed(1)} deg${ok ? '' : '  TAIL DID NOT COME ROUND'}`);
}
console.log(bad ? `FAIL: ${bad}` : 'OK');
process.exit(bad ? 1 : 0);
