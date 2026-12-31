// The loose sand and pebbles beside the Biķernieki circuit under a car (src/world/riga/biksand.js; Martin, 30 Dec 2026: "Make sand a bit more draggy
// and perhaps also a touch wavy with the car reacting to it"). No page: the game's own physics on a wide flat bed, with the feel and without it.
// Held: a car is slowed hard but not at once, at full throttle it gathers no speed there ("make bier sand trap more draggier, currently i am able to accelerate nicely", 31 Dec),
// yet it gets out by itself on road tyres, its body nods and leans a little, it does not leave the ground nor roll off by itself,
// a bed's border is no step, and nothing outside a bed changes.   node tools/bik-sand-test.mjs [cars=w201,...]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { createSand, DEEP, DRAG, PULL, wave } from '../src/world/riga/biksand.js';

const cars = (process.argv.find((a) => a.startsWith('cars=')) || '').slice(5).split(',').filter(Boolean);
let bad = 0;
const hold = (ok, what) => { if (!ok) { bad++; console.log(`  FAIL ${what}`); } };
const X = 7600, Z = -1700, BED = [[X - 400, Z - 3000], [X + 400, Z - 3000], [X + 400, Z], [X - 400, Z]];
const world = (verge) => ({ meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt: () => 2, sdfAt: () => 100, sdfGrad: (x, z, o) => o, wheelGround: true, verge });
const sand = createSand([BED], () => true);
function run(spec, verge, keys, secs, v0 = 0, x = X) {
  const w = world(verge), car = createCar(spec, { x, z: Z - 20, y: 0, yaw: 0 });
  car.vx = v0;
  let pitch = 0, roll = 0, air = 0, top = 0, half = null, n = 0, m = 0, yaw = 0;
  for (let i = 0; i < secs * 60; i++) {
    stepCar(car, { steer: 0, up: 0, down: 0, ...keys }, w, 1 / 60);
    const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
    top = Math.max(top, v); if (half === null && v0 && v < v0 / 2) half = i / 60;
    if (i > 60) { pitch += car.pitch ** 2; roll += car.roll ** 2; n++; m += car.pitch; yaw = Math.max(yaw, Math.abs(car.yaw)); }
    if (i > 30 && car.airborne) air++;
  }
  const d = 180 / Math.PI;
  return { v: Math.sqrt(car.vx * car.vx + car.vy * car.vy) * 3.6, went: Z - 20 - car.z, half, pitch: Math.sqrt(Math.max(0, pitch / n - (m / n) ** 2)) * d, roll: Math.sqrt(roll / n) * d, air: air / 60, yaw: yaw * d };
}
const s1 = (x) => (x === null ? '-' : x.toFixed(1));
for (const id of cars.length ? cars : Object.keys(CARS)) {
  const S = CARS[id], a0 = run(S, undefined, {}, 6, 22), a1 = run(S, sand, {}, 6, 22), b0 = run(S, undefined, { up: 1 }, 6), b1 = run(S, sand, { up: 1 }, 10), e1 = run(S, sand, { up: 1 }, 6, 25), c1 = run(S, sand, {}, 3, 45), d1 = run(S, sand, {}, 5, 8);
  console.log(`${id.padEnd(10)} rolling from 80 km/h for 6 s: ${s1(a0.v)} -> ${s1(a1.v)} km/h | full throttle 6 s: ${s1(b0.v)} km/h, in the sand 10 s: ${s1(b1.v)} (${b1.went.toFixed(0)} m), 6 s from 90: ${s1(e1.v)} | down to 40 in ${s1(a1.half)} s | body at 80: nods ${a1.pitch.toFixed(2)}, leans ${a1.roll.toFixed(2)} (before ${a0.pitch.toFixed(2)}, ${a0.roll.toFixed(2)}); at 160: ${c1.pitch.toFixed(2)}, ${c1.roll.toFixed(2)}; at 30: ${d1.pitch.toFixed(2)}, ${d1.roll.toFixed(2)} | turned ${a1.yaw.toFixed(1)} deg | off the ground ${a1.air.toFixed(2)}, ${c1.air.toFixed(2)} s (before ${a0.air.toFixed(2)})`);
  hold(a1.half > 1 && a1.half < 3 && a1.v < 10, `${id}: held back hard, not at once`);
  hold(b1.went > 10, `${id}: gets out by itself`);
  hold(b1.v < Math.max(35, b0.v * 0.55) && e1.v < 65, `${id}: gathers no speed at full throttle`);
  hold(a1.roll > a0.roll + 0.05 && a1.pitch > a0.pitch + 0.1 && a1.roll < 2.5 && a1.pitch < 2.5, `${id}: rocks a little`);
  hold(Math.abs(run(S, sand, {}, 6, 0, X + 1.3).went) < 0.3, `${id}: stands where it is left`);
  hold(a1.air < 0.1 && c1.air < 0.15, `${id}: stays on the ground`);
}
// ---- its shape
const o = [0, 0, 0];
let lo = 1, hi = 0, step = 0, last = null;
for (let i = 0; i < 40000; i++) { const w = wave(X + i * 0.37, Z - i * 0.21); lo = Math.min(lo, w); hi = Math.max(hi, w); }
for (let i = 0; i < 3000; i++) { sand.at(X + 3, Z + 1 - i * 0.002, o); if (last !== null) step = Math.max(step, Math.abs(o[1] - last)); last = o[1]; }
hold(lo >= 0 && hi <= 1, 'waves between 0 and 1'); hold(step < 0.0006, `no step at the border (${step})`);
hold(sand.at(X, Z + 0.1, o) === false && o[0] === 1 && o[1] === 0 && o[2] === 0, 'nothing outside a bed');
hold(createSand([BED], () => false).at(X, Z - 5, o) === false && o[2] === 0, 'nothing where the ground is not gravel');
const t = performance.now(); for (let i = 0; i < 1e6; i++) sand.at(X + i % 90, Z - i % 700, o);
console.log(`waves ${lo.toFixed(2)} to ${hi.toFixed(2)} of ${DEEP * 100} cm, drag ${PULL} to ${DRAG} more, a question ${(performance.now() - t).toFixed(0)} ns`);
console.log(bad ? `${bad} wrong` : 'all right');
process.exit(bad ? 1 : 0);
