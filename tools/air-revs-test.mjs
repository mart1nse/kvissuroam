// Driven wheels off the ground, throttle down: the revs and the wheels' speed climb to the limiter (Martin, 27 Dec 2026).
//   node tools/air-revs-test.mjs        no page, a few seconds; exit code 1 when a car's do not, or a car hangs on an edge for good
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';

const DT = 1 / 120, base = { meta: { riverLevel: -100 }, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const AIR = { ...base, heightAt: () => -500 }, EDGE = { ...base, heightAt: (x, z) => (-z < 100 ? 8 : 0) };
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'OK  ' : 'FAIL'} ${what}`); };
const wheels = (c) => [Math.abs(c.vx + c.slipVF * Math.sign(c.vx || 1)), Math.abs(c.vx + c.slipVR * Math.sign(c.vx || 1))];

for (const s of Object.values(CARS)) {
  const red = s.engine.redline ?? (s.thrusters ? 30500 : s.engine.maxRpm);   // (the Rocket's motors: as far as its wheels ever turn)
  // in the air at a standstill, 60 and 130 km/h
  for (const kmh of [0, 60, 130]) {
    const c = createCar(s, { x: 0, z: 0, yaw: 0, y: 0 });
    c.airborne = true; c.vx = kmh / 3.6;
    for (let t = 0; t < 0.3; t += DT) stepCar(c, {}, AIR, DT);
    const rpm0 = c.rpm, w0 = wheels(c);
    let top = 0, over = 0;
    for (let t = 0; t < 2; t += DT) { stepCar(c, { up: 1 }, AIR, DT); top = Math.max(top, c.rpm); over = Math.max(over, c.rpm - red * 1.02); }
    const full = rpm0 > 0.98 * red;                    // (geared so low that it is on its limiter already: the bus at 130)
    const w1 = wheels(c), up = [w1[0] - w0[0], w1[1] - w0[1]];
    const f = s.drive !== 'rwd', r = s.drive !== 'fwd';
    const ok = top > rpm0 + 0.1 * red || top > 0.95 * red;
    say(ok && over <= 0 && (full || ((!f || up[0] > 2) && (!r || up[1] > 2))),
      `${s.id.padEnd(10)} ${String(kmh).padStart(3)} km/h in the air: ${rpm0 | 0} to ${top | 0} rpm, front wheels +${(up[0] * 3.6) | 0}, rear +${(up[1] * 3.6) | 0} km/h`);
  }
  // its driven axle out over an edge, then the throttle back the way it came: it spins, and the car still gets off
  const front = s.drive !== 'rwd', c = createCar(s, { x: 0, z: -90, yaw: front ? 0 : Math.PI, y: 8 });
  let part = 0, t = 0, t0 = 0, slip = 0;
  for (; t < 25 && part < 3; t += DT) {
    const v = Math.hypot(c.vx, c.vy);
    let i = {};
    if (part === 0) { if (v < 2.2) i = front ? { up: 0.4 } : { down: 0.6 }; if (c.tip && c.tip.d > 0.02) part = 1; }
    if (part === 1) { if (v > 0.1) i = front ? { down: 1 } : { up: 1 }; c.vx *= 0.8; if (v < 0.15) { part = 2; t0 = t; } }
    if (part === 2) { i = front ? { down: 1 } : { up: 1 }; if (c.tip) slip = Math.max(slip, front ? c.slipVF : c.slipVR); else part = 3; }
    stepCar(c, i, EDGE, DT);
  }
  say(part === 3 && slip > 4 && t - t0 < 2, `${s.id.padEnd(10)} ${front ? 'nose' : 'tail'} over an edge: wheels spin ${(slip * 3.6) | 0} km/h, off it after ${(t - t0).toFixed(1)} s`);
}

// THRUST pushes the car, not its wheels
{
  const c = createCar(CARS.rocket, { x: 0, z: 0, yaw: 0, y: 0 }); c.airborne = true; c.vx = 20; c.thrustN = 20000;
  for (let t = 0; t < 1; t += DT) stepCar(c, {}, AIR, DT);
  say(c.slipVR < 2, `rocket     THRUST alone in the air: rear wheels +${(c.slipVR * 3.6) | 0} km/h`);
}
process.exit(bad ? 1 : 0);
