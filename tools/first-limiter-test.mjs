// First gear's limiter (Martin 2026-11-29: with the tyres spinning in first the cars sat on the limiter a long time,
// since the road speed trails the revs and the automatic waited for it to reach the shift point). Floored from a
// standstill and from 12 km/h on each surface, a driver holding the car straight: how long the engine sat at the top
// in first, where it changed to second, and the time to 80 km/h. Fails if the automatic changes back down within 2 s
// of an upshift (a short shift that bogs, or hunting between first and second).
// Run: node tools/first-limiter-test.mjs [carId]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
const dt = 1 / 120;
const only = process.argv[2];
let ok = true, sum = 0, n = 0;
for (const [surf, sname] of [[1, 'tarmac'], [2, 'gravel'], [3, 'dirt'], [0, 'grass']]) {
  for (const spec of Object.values(CARS)) {
    if (only && spec.id !== only) continue;
    if (spec.engine.type === 'ev' || spec.gears.length < 2) continue;
    const e = spec.engine, row = [];
    for (const v0 of [0, 12]) {
      const w = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => surf, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
      const car = createCar(spec, { x: 0, z: 0, yaw: 0 });
      car.time = 3;
      if (v0) { car.vx = v0 / 3.6; for (let t = 0; t < 1; t += dt) stepCar(car, { up: 0.15, steer: 0 }, w, dt); }
      let lim = 0, v12 = null, up = -9, back = '', t80 = null;
      for (let t = 0; t < 14; t += dt) {
        const g = car.gear;
        const steer = Math.max(-1, Math.min(1, -car.yaw * 3 - car.yawRate * 0.3));
        stepCar(car, { up: 1, steer }, w, dt);
        if (g === 1 && car.gear === 1 && car.rpm >= e.redline - 350) lim += dt;
        if (g === 1 && car.gear === 2 && v12 === null) v12 = speedKmh(car);
        if (car.gear > g) up = t;
        if (car.gear < g && t - up < 2 && !back) back = ` BACK ${g}>${car.gear} ${(t - up).toFixed(2)} s after`;
        if (t80 === null && speedKmh(car) >= 80) t80 = t;
      }
      if (back) ok = false;
      sum += lim; n++;
      row.push(`${String(v0).padStart(2)} km/h: limiter ${lim.toFixed(2)} s, 1>2 at ${v12 === null ? ' -' : v12.toFixed(0).padStart(2)}, 80 in ${t80 === null ? '  -  ' : t80.toFixed(2)} s${back}`);
    }
    console.log(`${sname.padEnd(7)} ${spec.short.padEnd(16)} ${row.join(' | ')}`);
  }
}
console.log(`\nmean time on the limiter in first ${(sum / n).toFixed(2)} s`);
console.log(ok ? 'ok' : 'FAILED');
process.exit(ok ? 0 : 1);
