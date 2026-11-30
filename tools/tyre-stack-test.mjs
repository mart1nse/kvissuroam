// Tyre stacks check (src/cars/tyrestacks.js): a car on flat tarmac meets a row of tyre piles (0.31 m round, 0.6 m
// apart, as along the FK kart track) in several ways, and what it does is printed: speed, how far it rolled and
// pitched, how high the body went, whether it got through, how far its side went into the row.
// Expected: running along the row with a side up to 20 cm into it, the wheels on that side ride the piles' edge like a
// kerbstone (a small lean, a knock, little speed lost); any deeper, or at an angle into it, the row is a barrier that
// stops the car going in and throws the side that met it up into a big lean, more the harder the hit.
// Run: node tools/tyre-stack-test.mjs [car id]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { addTyreStacks, TYRE_CUT } from '../src/cars/tyrestacks.js';

const dt = 1 / 60;
const pick = process.argv[2];
function world() {
  const bumps = [];
  const bumpAt = (x, z) => { let h = 0; for (const b of bumps) if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) h += b.at(x, z); return h; };
  return {
    meta: { riverLevel: -100 }, heightAt: bumpAt, kerbAt: bumpAt, surfaceAt: () => 1, waterLevelAt: () => -100,
    sdfAt: () => 12, sdfGrad(x, z, o) { o[0] = o[1] = 0; return o; },
    addBump(b) { bumps.push(b); },
  };
}
// a row of piles along x = edge + r (its near side at x = edge), from z = 5 to z = -80 (the car goes north, -z)
function row(w, edge) {
  const list = [];
  for (let z = 5; z > -80; z -= 0.6) list.push([edge + 0.31, z, 0.31]);
  addTyreStacks(w, list);
}
function run(spec, name, v, { into = 0, angle = 0, secs = 3 } = {}) {
  const w = world();
  const car = createCar(spec, { x: 0, z: 0, yaw: 0, y: 0 });
  // the row's near side `into` m inside the car's right side (at an angle: `into` m from its nearest corner at the start)
  const half = car.halfWid, a = angle * Math.PI / 180;
  const reachX = car.halfLen * Math.sin(a) + half * Math.cos(a);
  row(w, reachX - into);
  car.yaw = a;
  car.vx = v;
  let top = 0, rol = [0, 0], pit = [0, 0], air = 0, vmin = v, knock = 0, deep = 0;
  for (let t = 0; t < secs; t += dt) {
    stepCar(car, { up: car.vx < v ? 0.7 : 0, down: 0, left: 0, right: 0 }, w, dt);
    top = Math.max(top, car.y); rol = [Math.min(rol[0], car.roll), Math.max(rol[1], car.roll)]; pit = [Math.min(pit[0], car.pitch), Math.max(pit[1], car.pitch)];
    if (car.airborne) air += dt;
    vmin = Math.min(vmin, Math.hypot(car.vx, car.vy)); knock = Math.max(knock, car.hit || 0, car.kerbHit || 0);
    // how far the body's outline is in past the row's near side (its corners)
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    for (const [p, q] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) deep = Math.max(deep, car.x + fx * p * car.halfLen + rx * q * half - (reachX - into));
    if (!Number.isFinite(car.x + car.y + car.pitch + car.roll)) { console.log(name, 'NOT A NUMBER at', t.toFixed(2)); return; }
  }
  const deg = (r) => (r * 57.3).toFixed(1);
  console.log(`${name.padEnd(40)} ${(v * 3.6).toFixed(0).padStart(3)} km/h -> low ${(vmin * 3.6).toFixed(0).padStart(3)}, end ${(Math.hypot(car.vx, car.vy) * 3.6).toFixed(0).padStart(3)} | went ${(-car.z).toFixed(0).padStart(3)} m, into the row ${(deep * 100).toFixed(0).padStart(3)} cm | body up ${(top * 100).toFixed(0).padStart(2)} cm, roll ${deg(rol[0])}..${deg(rol[1])}, pitch ${deg(pit[0])}..${deg(pit[1])}, air ${air.toFixed(2)} s, knock ${knock.toFixed(2)}`);
  return { deep, rol, vmin, end: Math.hypot(car.vx, car.vy) };
}
console.log(`barrier ${TYRE_CUT * 100} cm into the stacks`);
for (const spec of Object.values(CARS).filter((c) => (pick ? c.id === pick : ['focus', 'w201', 'rav4'].includes(c.id)))) {
  console.log(`\n${spec.id}`);
  for (const v of [10, 20, 30]) {
    run(spec, 'along it, clear of it', v, { into: -0.1 });
    run(spec, 'along it, 10 cm in', v, { into: 0.1 });
    run(spec, 'along it, 18 cm in', v, { into: 0.18 });
    run(spec, 'drifting 3 deg into it', v, { into: -0.3, angle: 3 });
    run(spec, 'into it at 10 deg', v, { into: -0.4, angle: 10 });
    run(spec, 'into it at 25 deg', v, { into: -0.4, angle: 25 });
    run(spec, 'into it at 60 deg', v, { into: -0.4, angle: 60 });
  }
}
