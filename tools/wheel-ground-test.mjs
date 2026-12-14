// Each wheel on its own ground (world.wheelGround, src/cars/physics.js and src/main.js; Martin 14 Dec 2026, of Rapla's
// kart track: "yes it should be like audru, make this a default for future tracks too"), no page needed. The game's own
// physics on a flat ground of two kinds:
//  1. the skidpad of tools/audru-verge-test.mjs, the inside wheels on grass and each axle's middle on tarmac: the sideways
//     g held with the axle's middle speaking for both wheels (Tartu, Tallinn: nothing lost), with each wheel on its own
//     ground (the switch), and with Audru's verge that has nothing behind its kerbs. The last two must be one figure:
//     the switch is Audru's way, no more and no less. (The inside pair costs little: a bend takes the load off it, and
//     only wide tyres lose much on grass. The robot cannot hold a circle with its outside pair on grass, so that is
//     not driven here; the brakes of part 2 show what a loaded pair on grass costs.);
//  2. full brakes from 100 km/h down a straight: all four on tarmac, the left pair on grass, all four on grass. With the
//     switch the middle one stops between the other two; without it, where the tarmac did;
//  3. all four wheels on one ground: the switch changes nothing, to the last figure.
// Ends with exit code 1 when one of these does not hold.
//   node tools/wheel-ground-test.mjs [cars=lfa,w201,crv] [R=20]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { drive } from './bot-lap.mjs';

const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const flat = (surfaceAt, more = {}) => ({ meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt, sdfAt: () => 100, sdfGrad: (x, z, o) => o, ...more });
const NOTHING = { at(x, z, o, k = 0) { o[k] = 1; o[k + 1] = 0; o[k + 2] = 0; return false; } };     // a verge with nothing behind its kerbs
let failed = 0;
const hold = (ok, what) => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) failed++; };

// ---- 1. the skidpad
function pad(spec, R, grass, more) {
  const L = [], n = Math.round(2 * Math.PI * R);
  for (let i = 0; i < n * 2.5; i++) { const a = i / R; L.push([-R * Math.cos(a), -R * Math.sin(a), 0]); }
  // (the inside wheels, 0.8 m in, on grass; the middle on tarmac)
  const world = flat((x, z) => (grass && Math.hypot(x, z) < R - 0.25 ? 0 : 1), more);
  const T = { P: L, closed: false, start: 0, finish: L.length - 5, surf: () => 1, tyres: 'road' };
  let lo = 0.3, hi = 1.8;
  for (let it = 0; it < 12; it++) { const g = (lo + hi) / 2, r = drive(T, spec, g, g, { world }); if (r.worst <= 1.0 && r.time < Infinity) lo = g; else hi = g; }
  return lo;
}
// ---- 2. the straight: up to 100 km/h, then the brakes; m from there to standing
function stop(spec, grass, more) {
  const world = flat((x) => (grass === 'all' ? 0 : grass && x < -0.3 ? 0 : 1), more);      // (the left wheels of a car heading north along x = 0; its middle on tarmac)
  const car = createCar(spec, { x: 0, z: 0, y: 0, yaw: 0 });
  car.tyres = 'road';
  let z0 = null;
  for (let i = 0; i < 60 * 90; i++) {
    const v = Math.hypot(car.vx, car.vy);
    if (z0 === null && v >= 100 / 3.6) z0 = car.z;
    // (held straight along x = 0 by the wheel, as a driver would: the grass side brakes less and pulls the car round)
    const steer = Math.max(-1, Math.min(1, -car.x * 0.4 - Math.sin(car.yaw) * 2.5));
    stepCar(car, z0 === null ? { steer, steerDirect: true, up: 1, down: 0 } : { steer, steerDirect: true, up: 0, down: 1 }, world, 1 / 60);
    if (z0 !== null && v < 0.3) return { m: Math.abs(car.z - z0), off: Math.abs(car.x) };
  }
  return { m: Infinity, off: Infinity };
}

const R = +arg('R', '20');
for (const id of arg('cars', 'lfa,w201,crv').split(',')) {
  const spec = CARS[id];
  console.log(`${id}`);
  const tarmac = pad(spec, R, false), tarmacOn = pad(spec, R, false, { wheelGround: true });
  const axle = pad(spec, R, true), each = pad(spec, R, true, { wheelGround: true }), audru = pad(spec, R, true, { verge: NOTHING });
  console.log(`  skidpad R ${R} m, sideways g: tarmac ${tarmac.toFixed(3)}  inside pair on grass: by the axle ${axle.toFixed(3)}, each wheel ${each.toFixed(3)} (${(100 * (each / tarmac - 1)).toFixed(0)} %), Audru's way ${audru.toFixed(3)}`);
  hold(tarmacOn === tarmac, 'all four on tarmac: the switch changes nothing');
  hold(axle === tarmac, 'by the axle, the inside pair on the grass costs nothing (Tartu, Tallinn, as before)');
  hold(each < tarmac * 1.01, 'each wheel on its own ground: no more than on tarmac');
  hold(each === audru, 'the switch gives what Audru has, to the last figure');

  const b0 = stop(spec, false), b0on = stop(spec, false, { wheelGround: true });
  const bAxle = stop(spec, true), bEach = stop(spec, true, { wheelGround: true }), bAudru = stop(spec, true, { verge: NOTHING });
  const bGrass = stop(spec, 'all'), bGrassOn = stop(spec, 'all', { wheelGround: true });
  console.log(`  brakes from 100 km/h, m: tarmac ${b0.m.toFixed(1)}  left pair on grass: by the axle ${bAxle.m.toFixed(1)}, each wheel ${bEach.m.toFixed(1)} (off the line ${bEach.off.toFixed(2)} m), Audru's way ${bAudru.m.toFixed(1)}  all on grass ${bGrass.m.toFixed(1)}`);
  hold(Math.abs(bAxle.m - b0.m) < 0.05, 'by the axle, the left pair on the grass stops as on tarmac');
  hold(bEach.m > b0.m * 1.03 && bEach.m < bGrass.m, 'each wheel on its own ground: longer than on tarmac, shorter than all on grass');
  hold(bEach.m === bAudru.m, 'the switch gives what Audru has, to the last figure');
  hold(b0on.m === b0.m && bGrassOn.m === bGrass.m, 'all four on one ground: the switch changes nothing');
  hold(bEach.off < 0.6, 'held on its line while braking on two kinds of ground');
}
if (failed) { console.error(`\n${failed} not as it should be`); process.exit(1); }
console.log('\nall as it should be');
