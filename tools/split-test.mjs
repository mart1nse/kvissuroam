// The bZ4X's turning control (spec.split, src/cars/physics.js splitShare; Martin 7 Dec 2026): floored in a bend, the
// rear motor takes more of the drive so the car keeps turning instead of being pulled wide by its front tyres. Judged:
// on a 0.9 g bend at 60 km/h, floored, it still turns at 18 deg/s or more after half a second (fixed 50:50 read 9.5) and
// holds 70 % or more of the sideways g its wheel asks for over 1.5 s (55); floored after a lift into the bend it neither
// stops turning (6 on 50:50) nor spins; and on a straight it pulls exactly as before (0-100 4.67 s, 400 m 12.97 s).
// Each case is shown for the Enyaq beside it (35:65 fixed). Run: node tools/split-test.mjs [surface=1]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
const surf = +(process.argv.slice(2).find((a) => a.startsWith('surface='))?.slice(8) ?? 1);
const world = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => surf, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const dt = 1 / 120, G = 9.81, deg = (r) => (r * 180) / Math.PI, f1 = (x) => x.toFixed(1);
const slide = (c) => deg(Math.atan2(c.vy, Math.max(Math.abs(c.vx), 1)));

function run(spec) {
  const upTo = (c, kmh) => { for (let t = 0; t < 40 && speedKmh(c) < kmh; t += dt) stepCar(c, { up: 1 }, world, dt); };
  // (a steady bend: the wheel at `steer`, the throttle holding the speed)
  const hold = (kmh, steer) => {
    const c = createCar(spec, { x: 0, z: 0, yaw: 0 });
    upTo(c, kmh);
    let i = 0;
    for (let t = 0; t < 5; t += dt) { const e = kmh - speedKmh(c); i += e * dt; stepCar(c, { up: Math.max(0, Math.min(1, e * 0.3 + i * 0.3 + 0.2)), steer }, world, dt); }
    return c;
  };
  let lo = 0, hi = 1;
  for (let k = 0; k < 14; k++) { const m = (lo + hi) / 2, c = hold(60, m); if (Math.abs(c.vx * c.yawRate) / G < 0.9 && speedKmh(c) > 57) lo = m; else hi = m; }
  const st = lo, r = {};
  { const c = hold(60, st); let held = 0, asked = 0;
    for (let k = 1; k <= 180; k++) {
      stepCar(c, { up: 1, steer: st }, world, dt);
      held += Math.abs(c.ay); asked += (c.vx * c.vx * Math.tan(Math.abs(c.steer))) / spec.wheelbase;
      if (k === 60) r.yaw05 = Math.abs(deg(c.yawRate));
    }
    r.held = (held / asked) * 100; r.v = speedKmh(c); }
  { const c = hold(60, st);
    for (let t = 0; t < 0.6; t += dt) stepCar(c, { steer: st }, world, dt);
    let mx = 0, mn = 1e9;
    for (let k = 1; k <= 300; k++) { stepCar(c, { up: 1, steer: st }, world, dt); mx = Math.max(mx, Math.abs(slide(c))); if (k >= 30 && k <= 90) mn = Math.min(mn, Math.abs(deg(c.yawRate))); }
    r.liftMin = mn; r.liftSlide = mx; }
  { const c = createCar(spec, { x: 0, z: 0, yaw: 0 });
    let t = 0;
    for (; t < 30 && !r.t400; t += dt) { stepCar(c, { up: 1 }, world, dt); if (!r.t100 && speedKmh(c) >= 100) r.t100 = t; if (Math.hypot(c.x, c.z) >= 400) r.t400 = t; } }
  return r;
}
const show = (name, r) => `${name.padEnd(8)} floored in a 0.9 g bend at 60: ${f1(r.yaw05)} deg/s after 0.5 s, line held ${r.held.toFixed(0)} %, ${f1(r.v)} km/h after 1.5 s | lift then floor: turns ${f1(r.liftMin)} deg/s or more, slide ${f1(r.liftSlide)} deg at most | 0-100 ${r.t100.toFixed(2)} s, 400 m ${r.t400.toFixed(2)} s`;
const b = run(CARS.bz4x), e = run(CARS.enyaq), flat = run({ ...CARS.bz4x, split: undefined });
console.log(show('bZ4X', b)); console.log(show('50:50', flat)); console.log(show('Enyaq', e));
const ok = surf !== 1 || (b.yaw05 >= 18 && b.held >= 70 && b.liftMin >= 15 && b.liftSlide < 20 && Math.abs(b.t100 - flat.t100) < 0.02 && Math.abs(b.t400 - flat.t400) < 0.02);
console.log(surf !== 1 ? 'shown only off paving' : ok ? 'ok: the bZ4X keeps turning on the power, and pulls as before on a straight' : 'split check FAILED');
process.exit(ok ? 0 : 1);
