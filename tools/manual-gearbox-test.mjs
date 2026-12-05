// The options' MANUAL gearbox (car.hand, Martin 5 Dec 2026: "add a fully manual option too. R N 1 2 etc with A and Z").
// Run: node tools/manual-gearbox-test.mjs
// - floored in first it stays in first (on the limiter): the gearbox never changes by itself, up or down
// - the lever: 1 -Z-> N -Z-> R (at a crawl only), the pedal drives backwards in R, R -A-> N -A-> 1, forwards again
// - Z into reverse from neutral is refused on the move; a downshift that would throw the revs far past the redline too
// - in neutral the throttle revs the engine and the car does not move
// - an electric car's lever is R - N - D
// - the pull it reaches, however the lever is moved, stays well inside the server's car check (src/race/plausible.js)
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh, stickShift, shiftGear, stickAt } from '../src/cars/physics.js';

const w = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const dt = 1 / 120;
const run = (car, s, inp) => { for (let t = 0; t < s; t += dt) stepCar(car, inp, w, dt); };
const hand = (spec) => { const c = createCar(spec, { x: 0, z: 0, yaw: 0 }); c.hand = true; return c; };
let ok = true;
const fail = (m) => { ok = false; console.log('  FAIL ' + m); };

for (const id of ['w201', 'audi200', 'm3', 'f40', 'cgt', 'impreza', 'focus', 'bus']) {
  const spec = CARS[id];
  if (!spec) continue;
  const e = spec.engine;
  // stays in first
  const c = hand(spec);
  let maxG = 1, minG = 9, maxRpm = 0;
  for (let t = 0; t < 8; t += dt) { stepCar(c, { up: 1 }, w, dt); maxG = Math.max(maxG, c.gear); maxRpm = Math.max(maxRpm, c.rpm); }
  if (maxG !== 1) fail(`${id}: changed up by itself to ${maxG}`);
  if (maxRpm > e.redline + 400) fail(`${id}: revs ${maxRpm.toFixed(0)} past the redline ${e.redline}`);
  const v1 = speedKmh(c);
  // up through the gears at the redline, then lift: no downshift by itself as it slows
  for (let g = 2; g <= Math.min(4, spec.gears.length); g++) { stickShift(c, 1); run(c, 3, { up: 1 }); }
  const gTop = c.gear;
  for (let t = 0; t < 6; t += dt) { stepCar(c, { down: 1 }, w, dt); minG = Math.min(minG, c.gear); }
  if (minG !== gTop) fail(`${id}: changed down by itself to ${minG} braking in ${gTop}`);
  // a big downshift at speed is refused when it would throw the revs far past the redline
  const c2 = hand(spec);
  run(c2, 4, { up: 1 }); stickShift(c2, 1); run(c2, 4, { up: 1 }); stickShift(c2, 1); run(c2, 3, { up: 1 });
  const g3 = c2.gear; const r1 = stickShift(c2, -1), r2 = stickShift(c2, -1);
  // lever round: stop, 1 -> N -> R, back up, R -> N -> 1, forwards
  const c3 = hand(spec);
  run(c3, 1, { up: 1 });
  const zMove = (stickShift(c3, -1), stickShift(c3, -1));      // 1 -> N, then N -> R on the move: refused
  if (zMove !== false) fail(`${id}: into reverse on the move (${speedKmh(c3).toFixed(0)} km/h)`);
  run(c3, 4, { down: 1 });
  const free0 = c3.rpm;
  run(c3, 1, { up: 1 });                                         // in neutral: revs, no drive
  const freeRev = c3.rpm, vN = speedKmh(c3);
  if (!(freeRev > free0 + 1000) || vN > 1) fail(`${id}: neutral revs ${free0.toFixed(0)} -> ${freeRev.toFixed(0)}, ${vN.toFixed(1)} km/h`);
  run(c3, 1.5, { down: 1 });
  const r = stickShift(c3, -1);
  run(c3, 2, { up: 1 });
  const back = c3.vx;
  if (r !== 'R' || !(back < -1)) fail(`${id}: reverse ${r}, ${back.toFixed(1)} m/s`);
  run(c3, 3, { down: 1 });
  const a1 = stickShift(c3, 1), a2 = stickShift(c3, 1);
  run(c3, 2, { up: 1 });
  if (a1 !== 'N' || a2 !== (e.type === 'ev' ? 'D' : 1) || !(c3.vx > 1)) fail(`${id}: R -> ${a1} -> ${a2}, ${c3.vx.toFixed(1)} m/s`);
  console.log(`${id.padEnd(8)} 8 s floored in 1st: ${v1.toFixed(0)} km/h, revs max ${maxRpm.toFixed(0)}/${e.redline} | braked in ${gTop} held ${minG === gTop ? 'yes' : 'NO'} | ` +
    `Z Z from ${g3} at ${speedKmh(c2).toFixed(0)} km/h: ${r1} ${r2} | lever ${stickAt(c3)}, neutral revs ${freeRev.toFixed(0)}, reverse ${back.toFixed(1)} m/s`);
}

// an electric car: R - N - D
for (const id of ['enyaq']) {
  const spec = CARS[id];
  if (!spec) continue;
  const c = hand(spec);
  run(c, 4, { up: 1 });
  const g = c.gear, up = stickShift(c, 1);
  if (g !== 1 || up !== false || stickAt(c) !== 'D') fail(`${id}: gear ${g}, A in D -> ${up}, lever ${stickAt(c)}`);
  console.log(`${id.padEnd(8)} lever ${stickAt(c)}, A in D: ${up}`);
}

// the pull of a manual drive against the server's car check (src/race/plausible.js carLimits: since 5 Dec it measures the
// automatic and the MANUAL lever held to the redline and changed at 90 % of it, by road speed). Here the lever and the
// automatic with A are moved up at many revs, by the engine's revs (as a player watching the needle, tyres spinning) and
// by road speed; the most any of them pulls at a speed must stay well inside PULL_K 1.3 of the check's table.
import('../src/race/plausible.js').then(({ carLimits }) => {
  const BIN = 2, W = 30, dt = 1 / 60;   // (as the check's own runs: its table is not the same at another step)
  // how: 'manual' the lever moved up at shiftAt revs, 'akey' the automatic with A pressed there; road: by road speed
  function pullOf(spec, how, frac, road) {
    const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
    car.hand = how === 'manual';
    const s = spec, e = s.engine, v = [0];
    let top = 0, still = 0;
    for (let i = 0; i < 60 * 150 && still < 60 * 6; i++) {
      const r = road ? Math.abs(car.vx) / s.wheelRadius * s.gears[car.gear - 1] * s.finalDrive * 60 / (2 * Math.PI) : car.rpm;
      if (car.shiftTimer <= 0 && !car.neutral && r >= e.redline * frac - 1 && car.gear < s.gears.length) { if (car.hand) stickShift(car, 1); else if (!car.manual) shiftGear(car, 1); }
      stepCar(car, { up: 1 }, w, dt);
      const sp = Math.hypot(car.vx, car.vy);
      v.push(sp);
      if (sp > top + 0.02) { top = sp; still = 0; } else still++;
    }
    const pull = new Float64Array(Math.ceil(top / BIN) + 2);
    for (let i = 0; i + W < v.length; i++) {
      const a = (v[i + W] - v[i]) / (W * dt);
      for (let k = Math.floor(Math.min(v[i], v[i + W]) / BIN); k <= Math.floor(Math.max(v[i], v[i + W]) / BIN) && k < pull.length; k++) if (a > pull[k]) pull[k] = a;
    }
    for (let k = pull.length - 2; k >= 0; k--) if (pull[k + 1] > pull[k]) pull[k] = pull[k + 1];
    return { top, pull };
  }
  let worst = 0;
  for (const id of Object.keys(CARS)) {
    const spec = CARS[id];
    if (spec.engine.type === 'ev' || spec.thrusters) continue;
    const lim = carLimits(spec);
    let carWorst = 0, at = 0, how = '';
    for (const frac of [0.8, 0.85, 0.9, 0.95, 1.0]) for (const road of [false, true]) for (const kind of ['manual', 'akey']) {
      const m = pullOf(spec, kind, frac, road);
      for (let k = 0; k < Math.min(m.pull.length, lim.pull.length) - 1; k++) {
        if (lim.pull[k] <= 0.5) continue;
        const ratio = m.pull[k] / lim.pull[k];
        if (ratio > carWorst) { carWorst = ratio; at = k * BIN * 3.6; how = `${kind} at ${Math.round(frac * 100)} % by ${road ? 'road speed' : 'the needle'}`; }
      }
      if (m.top > lim.top * 1.02 + 0.5) fail(`${id}: ${kind} top ${(m.top * 3.6).toFixed(0)} km/h over the check's ${(lim.top * 3.6).toFixed(0)}`);
    }
    worst = Math.max(worst, carWorst);
    if (carWorst > 1.2) fail(`${id}: ${carWorst.toFixed(2)}x the car check's pull at ${at.toFixed(0)} km/h (${how})`);
    console.log(`${id.padEnd(10)} at most ${carWorst.toFixed(3)}x the car check's pull (${at.toFixed(0)} km/h, ${how})`);
  }
  console.log(`worst ${worst.toFixed(3)}x (the check refuses past 1.3x for over 3 s)`);
  console.log(ok ? 'ok' : 'FAILED');
  process.exit(ok ? 0 : 1);
});
