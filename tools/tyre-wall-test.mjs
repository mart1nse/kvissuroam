// Tyre walls that give (src/cars/tyrewall.js, the Pirita lap's walls, Martin 1 Dec 2026): a car on flat tarmac drives
// into a straight wall of tyre stacks, `rows` deep, with the wall's hard back behind the last row, in several ways,
// and what happens is printed: the car's speed after, how far its outline got into the wall, how high it was thrown,
// its roll and pitch, its turn, how many stacks moved and how far, how many tyres flew.
// Expected: a hit shoves the front stacks back into the ones behind; nothing goes through the back; a hard hit
// throws tyres and the car up (pitch or roll) and turns a car met off its middle; a brush along the face at a shallow
// angle moves a few stacks a little and costs a little speed. The garage puts every stack back (checked at the end).
// Run: node tools/tyre-wall-test.mjs [car id]
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { addTyreWall, tickTyreWalls, mendTyreWalls, tyreWallInfo, flying, STACK_R } from '../src/cars/tyrewall.js';

const dt = 1 / 60;
const pick = process.argv[2];
let fails = 0;
const ok = (c, what) => { if (!c) { fails++; console.log('FAIL', what); } };
// the wall runs north-south (along z); the road is west of it (x < 0); the first row's middles at x = R
function world(rows) {
  const W = { meta: { riverLevel: -100 }, heightAt: () => 0, kerbAt: () => 0, surfaceAt: () => 1, waterLevelAt: () => -100, addBump() {} };
  const back = STACK_R + (rows - 1) * 0.6 + STACK_R + 0.05;     // the hard back: behind the last row
  W.sdfAt = (x) => back - x;
  W.sdfGrad = (x, z, o) => { o[0] = -1; o[1] = 0; return o; };
  const st = [];
  const n0 = rows;
  if (!rows) rows = 1;
  for (let r = 0; r < n0; r++) for (let z = 30 + (r % 2) * 0.33; z > -60; z -= 0.66) {
    const x = STACK_R + r * 0.6;
    st.push({ x, z, bx: 1, bz: 0, room: back - 0.05 - x - STACK_R, tyres: 5 });
  }
  W.back = back;
  W.wall = addTyreWall(W, st.length ? st : [{ x: 99, z: 99, bx: 1, bz: 0, room: 0, tyres: 5 }], { name: 'test' });
  if (!n0) W.back = 0.1;
  return W;
}
function run(spec, name, kmh, { rows = 4, angle = 90, off = 0, secs = 3 } = {}) {
  const w = world(rows);
  flying.length = 0;
  // the car heads `angle` degrees off the wall's line (90 square into it), its nose 4 m short of the face (z off: along)
  const a = (angle * Math.PI) / 180, yaw = a;                    // yaw 0 = north (-z), pi/2 = east (+x, into the wall)
  const car = createCar(spec, { x: 0, z: 0, yaw, y: 0 });
  const fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = Math.sin(yaw);
  const reach = Math.abs(fx) * car.halfLen + Math.abs(rx) * car.halfWid;
  car.x = -reach - (angle >= 60 ? 3 : 0.4); car.z = off;
  const v = kmh / 3.6;
  car.vx = v;
  let deep = -9, top = 0, rol = [0, 0], pit = [0, 0], yawMax = 0, vmin = v;
  for (let t = 0; t < secs; t += dt) {
    stepCar(car, { up: 0, down: angle >= 30 && t > 0.4 && car.vx > 0.5 ? 0.6 : 0 }, w, dt);
    tickTyreWalls(w, car, dt);
    const f2x = Math.sin(car.yaw), f2z = -Math.cos(car.yaw), r2x = Math.cos(car.yaw), r2z = Math.sin(car.yaw);
    for (const [p, q] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) deep = Math.max(deep, car.x + f2x * p * car.halfLen + r2x * q * car.halfWid);
    top = Math.max(top, car.y); rol = [Math.min(rol[0], car.roll), Math.max(rol[1], car.roll)]; pit = [Math.min(pit[0], car.pitch), Math.max(pit[1], car.pitch)];
    yawMax = Math.max(yawMax, Math.abs(car.yaw - yaw)); vmin = Math.min(vmin, Math.hypot(car.vx, car.vy));
    if (!Number.isFinite(car.x + car.y + car.pitch + car.roll)) { console.log(name, 'NOT A NUMBER'); fails++; return; }
  }
  const I = tyreWallInfo(w)[0], deg = (r) => (r * 57.3).toFixed(1);
  const beyond = w.wall.dx.some((d, i) => w.wall.rx[i] + d > w.back + 0.01);
  console.log(`${name.padEnd(30)} ${rows}x ${String(kmh).padStart(3)} km/h -> end ${(Math.hypot(car.vx, car.vy) * 3.6).toFixed(0).padStart(3)} | into the wall ${(deep * 100).toFixed(0).padStart(4)} cm (back at ${(w.back * 100).toFixed(0)}) | up ${(top * 100).toFixed(0).padStart(3)} cm roll ${deg(rol[0])}..${deg(rol[1])} pitch ${deg(pit[0])}..${deg(pit[1])} turned ${deg(yawMax)} | stacks moved ${I.moved} most ${I.most} m, tyres off ${I.lost}`);
  ok(deep < w.back + 0.05, `${name} ${kmh}: not through the back`);
  ok(!beyond || name.includes('hard'), `${name} ${kmh}: no stack past the back`);
  mendTyreWalls(w);
  const after = tyreWallInfo(w)[0];
  ok(after.moved === 0 && after.lost === 0 && flying.length === 0, `${name} ${kmh}: the garage puts it all back`);
  return { deep, I, top, rol, pit, yawMax, end: Math.hypot(car.vx, car.vy) };
}
for (const spec of Object.values(CARS).filter((c) => (pick ? c.id === pick : ['focus', 'w201'].includes(c.id)))) {
  console.log(`\n${spec.id}`);
  for (const kmh of [20, 50, 90, 140]) {
    const sq = run(spec, 'square into it', kmh);
    if (kmh >= 50) ok(sq.I.lost > 0, `square ${kmh}: tyres fly`);
    ok(sq.I.moved > 0, `square ${kmh}: stacks move`);
    run(spec, 'at 30 deg', kmh, { angle: 30 });
    if (kmh >= 50) { const r = run(spec, 'at 30 deg, 1 deep (Rummu)', kmh, { angle: 30, rows: 1 }); }
    const b = run(spec, 'brushing it at 5 deg', kmh, { angle: 5, secs: 1.5 });
    const h = run(spec, 'a hard wall, 5 deg', kmh, { angle: 5, secs: 1.5, rows: 0 });
    ok(b.end > h.end * 0.8, `brush ${kmh}: keeps most of the speed a hard wall leaves`);
  }
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
