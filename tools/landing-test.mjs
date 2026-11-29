// Landing check: a car coming down from a jump nose first, tail first or on one side lands on the end or the
// side that meets the ground first, and the body swings down onto the rest of its wheels from there, instead
// of falling on through the ground until its middle is down (Martin, 29 Nov 2026: "the bounce point comes from
// the middle of the car, it goes half way under ground first").
// For each car it drops the car onto flat ground with its body leaning, and drives it off a ramp and a crest,
// and reports how deep a wheel's bottom and the body's ends went below the ground at worst.
// Run: node tools/landing-test.mjs   (--all prints every case, not only the failed ones)
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';

const world = (h) => ({
  meta: { riverLevel: -100 },
  heightAt: (x, z) => h(-z),          // the car drives north, towards -z
  surfaceAt: () => 1,
  sdfAt: () => 100,
  sdfGrad: (x, z, o) => o,
});
const dt = 1 / 120;
const CLR = 0.22;                      // m from a wheel's bottom up to the body's lowest edge at its ends, roughly
const all = process.argv.includes('--all');

// worst depths over a run: a wheel's bottom and the body's ends below the ground under them
function depths(car, h, d) {
  const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
  const L = car.spec.wheelbase, hw = car.spec.track / 2, off = car.a - L / 2;
  const mx = car.x + fx * off, mz = car.z + fz * off;      // (the body is drawn about the wheelbase's middle)
  const sp = Math.sin(car.pitch), sr = Math.sin(car.roll);
  for (const [lx, ly] of [[L / 2, -hw], [L / 2, hw], [-L / 2, -hw], [-L / 2, hw]]) {
    const y = car.y + lx * sp - ly * sr, g = h(-(mz + fz * lx));
    d.wheel = Math.max(d.wheel, g - y);
  }
  for (const lx of [car.halfLen, -car.halfLen]) {
    const y = car.y + CLR * Math.cos(car.pitch) + lx * sp - car.halfWid * Math.abs(sr), g = h(-(mz + fz * lx));
    d.end = Math.max(d.end, g - y);
  }
}

function drop(spec, { pitch = 0, roll = 0, high = 1.6, kmh = 60, rate = 0 }) {
  if (spec.id === 'bus') kmh = Math.min(kmh, 70);        // (the bus never goes faster: at 160 it is still slowing down at the end)
  const h = () => 0, w = world(h);
  const car = createCar(spec, { x: 0, z: 0, yaw: 0, y: high });
  car.vx = kmh / 3.6; car.pitch = pitch; car.roll = roll; car.pitchRate = rate;
  car.airborne = true; car.airTime = 0.5; car.hy = car.y = high;
  const d = { wheel: -9, end: -9, maxUp: 0, t: 0, rock: 0 };
  let down = false, peakY = -9, after = 0;
  for (let t = 0; t < 3; t += dt) {
    stepCar(car, { up: 0.2 }, w, dt);
    depths(car, h, d);
    if (!car.airborne && !car.landOn) down = true;     // (down on all four, the landing done)
    // (turned past level the other way once down, rocking: rad)
    if (car.landOn || down) d.rock = Math.max(d.rock, pitch ? -Math.sign(pitch) * car.pitch : 0, roll ? -Math.sign(roll) * car.roll : 0);
    if (down) { after += dt; if (after > 0.05) peakY = Math.max(peakY, car.y); }
  }
  d.settled = Math.abs(car.y) < 0.03 && Math.abs(car.pitch) < 0.03 && Math.abs(car.roll) < 0.03;
  d.bounce = peakY - 0;               // how high the body went after it was down (m above its ride height)
  return d;
}

const ramp = (s) => (s < 100 ? 0 : s < 112 ? (s - 100) * 0.18 : 0);        // 10 degree kicker, 2.2 m drop behind it
const ledge = (s) => (s < 100 ? 3 : 0);                                    // a 3 m drop straight down
const crestDrop = (s) => (s < 100 ? 0 : s < 106 ? -(s - 100) * (s - 100) * 0.0125 : -0.45 - (s - 106) * 0.15);   // over a brow onto a 15 % slope
function drive(spec, h, kmh) {
  const w = world(h);
  const car = createCar(spec, { x: 0, z: 0, yaw: 0, y: h(0) });
  car.vx = kmh / 3.6;
  const d = { wheel: -9, end: -9 };
  let t = 0, minP = 0, maxP = 0, flown = false;
  while (-car.z < 200 && t < 20) {
    stepCar(car, { up: Math.max(0, Math.min(0.4, (kmh / 3.6 + 1 - car.vx) * 0.4)) }, w, dt);
    t += dt;
    // (from the first flight on: what a wheel does at the ramp's lip on its way up is not a landing)
    if (car.airTime > 0.1) flown = true;
    if (flown) depths(car, h, d);
    if (car.airborne) { minP = Math.min(minP, car.pitch - car.groundPitch); maxP = Math.max(maxP, car.pitch - car.groundPitch); }
  }
  d.lean = minP < -maxP ? minP : maxP;
  return d;
}

let ok = true, fails = 0;
const line = (spec, name, d, wantWheel, wantEnd) => {
  const bad = d.wheel > wantWheel || d.end > wantEnd || d.settled === false || d.bounce > BOUNCE || d.rock > ROCK;
  if (bad) { ok = false; fails++; }
  if (bad || all) {
    console.log(`  ${bad ? 'FAIL' : 'ok  '} ${spec.short.padEnd(16)} ${name.padEnd(26)} wheel ${d.wheel.toFixed(2)} m under (limit ${wantWheel}), end ${d.end.toFixed(2)} m under (limit ${wantEnd})` +
      (d.bounce !== undefined ? `, up ${d.bounce.toFixed(2)} m after, rocks ${d.rock.toFixed(3)} rad` : '') + (d.lean !== undefined ? `, lean in the air ${d.lean.toFixed(2)} rad` : '') + (d.settled === false ? ', NOT SETTLED' : ''));
  }
};
// (a wheel's bottom may go under by its spring's travel and the body's floor, as on any landing; the ends a
// little more, the bumper's lip)
const WHEEL = 0.2, END = 0.25, BOUNCE = 0.1, ROCK = 0.05;   // (and the body thrown up off it by no more than this, m)
for (const spec of Object.values(CARS)) {
  for (const [name, o] of [
    ['level drop', {}],
    ['nose first 0.2 rad', { pitch: -0.2 }], ['nose first 0.35 rad', { pitch: -0.35 }], ['nose first 0.5 rad', { pitch: -0.5, high: 2.5 }],
    ['tail first 0.2 rad', { pitch: 0.2 }], ['tail first 0.35 rad', { pitch: 0.35 }],
    ['on a side 0.25 rad', { roll: 0.25 }], ['nose and side', { pitch: -0.3, roll: -0.2 }],
    ['nose first, slow', { pitch: -0.35, kmh: 10 }],
    ['8 m down, nose 0.04 rad', { pitch: -0.04, high: 8, kmh: 160 }], ['8 m down, nose 0.1 rad', { pitch: -0.1, high: 8, kmh: 160 }],
    ['8 m down, nose 0.25 rad', { pitch: -0.25, high: 8, kmh: 100 }], ['8 m down, tail 0.15 rad', { pitch: 0.15, high: 8, kmh: 100 }],
  ]) line(spec, name, drop(spec, o), WHEEL, END);
  for (const [name, h, kmh] of [['ramp 90 km/h', ramp, 90], ['ledge 3 m 50 km/h', ledge, 50], ['brow onto slope 80 km/h', crestDrop, 80], ['brow onto slope 130 km/h', crestDrop, 130]]) {
    if (spec.limiter && kmh > spec.limiter + 15) continue;
    line(spec, name, drive(spec, h, kmh), WHEEL, END + 0.15);
  }
}
console.log(ok ? '\nlandings OK' : `\nlandings FAILED (${fails})`);
process.exit(ok ? 0 : 1);
