// The rev limiter in top gear (Martin, 25 Dec 2026: "when going full speed, then for instance the lambo starts dropping
// its revs when it hits the limiter at the highest speed"). On tyres that grip the engine turns with the road, so a cut
// that waited for the revs to fall kept it off until the whole car had slowed: 7 s and 47 km/h for the Murciélago at its
// top speed. Every car with an engine flat out in its top gear, on the level and down a slope, automatic and with the
// MANUAL lever: while the ignition is cut on gripping tyres the revs may sink only as far as the tyres' creep lets them.
// Run: node tools/top-limiter-test.mjs [carId]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
const dt = 1 / 120, only = process.argv[2];
const SINK = 0.03;              // the share of the redline the revs may sink under it through a cut
const START = 0.97, SECS = 40;  // from this share of the redline's speed, for so long
const SETTLE = 5;               // s before anything counts: set down on a slope at speed a car hops and spins its tyres
let bad = 0, met = 0;

function flatOut(spec, hand, down) {
  const e = spec.engine, n = spec.gears.length;
  const w = { meta: { riverLevel: -1e6 }, heightAt: (x, z) => z * down, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
  const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
  car.vx = START * e.redline / (spec.gears[n - 1] * spec.finalDrive) * (2 * Math.PI / 60) * spec.wheelRadius;
  car.gear = n; car.rpm = e.redline * START; car.hand = hand;
  let cuts = 0, was = false, low = e.redline, v0 = 0, v1 = 1e9;
  for (let t = 0; t < SECS; t += dt) {
    stepCar(car, { up: 1 }, w, dt);
    if (t < SETTLE) continue;
    const cut = car.revCut > 0;
    if (cut && !was) cuts++;
    if (cut && !(car.spin > 0)) low = Math.min(low, car.rpm);
    if (cuts) { v0 = Math.max(v0, speedKmh(car)); v1 = Math.min(v1, speedKmh(car)); }
    was = cut;
  }
  if (!cuts) return 'under the limiter';
  met++;
  const ok = low >= e.redline * (1 - SINK);
  if (!ok) bad++;
  return `${v1.toFixed(0)}-${v0.toFixed(0)} km/h, ${cuts} cuts, revs ${low.toFixed(0)} of ${e.redline} at the least${ok ? '' : '  FAIL'}`;
}

for (const spec of Object.values(CARS)) {
  if (spec.engine.type === 'ev' || (only && spec.id !== only)) continue;
  console.log(`${spec.short.padEnd(13)} level: ${flatOut(spec, false, 0)} | by hand: ${flatOut(spec, true, 0)} | downhill: ${flatOut(spec, false, 0.06)}`);
}
if (!met) { bad++; console.log('no car met its limiter: the test tests nothing'); }
console.log(bad ? `${bad} FAILED` : 'ok');
process.exit(bad ? 1 : 0);
