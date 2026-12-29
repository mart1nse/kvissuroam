// Biķernieki's free stacks of tyres (Martin, 27 Dec 2026: "make tyre stacks bounce around, but make them fairly heavy"; src/world/riga/bikstack.js,
// `free` in src/cars/tyrewall.js) on flat ground without a page: a row 0.5 m before a fence and a row in the open, hit square, at an angle and along.
//  - heavy: a hit takes at least as much speed as it should, and leaning along the row is never quicker than along a hard wall;
//  - loose: they move, hop and lose tyres in a hard hit, by a touch nearly nothing;
//  - tame: none goes through the fence or past `most`, all of it lies still soon after, the garage puts everything back.
//   node tools/bik-tyres-test.mjs [log]        (about a second)
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { addTyreWall, flying, mendTyreWalls, roomTo, sweepTyres, tickTyreWalls } from '../src/cars/tyrewall.js';
import { BOUNCE, STACK } from '../src/world/riga/bikstack.js';

const dt = 1 / 60, log = process.argv.includes('log');
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

// the row stands at x 0 to 0.62, the fence `gap` behind it; hard: a wall at x 0 and no tyres
function ground(gap, hard) {
  const face = hard ? 0 : 0.62 + gap, w = { meta: { riverLevel: -100 }, heightAt: () => 0, kerbAt: () => 0, surfaceAt: () => 1, waterLevelAt: () => -100, addBump() {} };
  w.sdfAt = (x) => face - x;
  w.sdfGrad = (x, z, o) => { o[0] = -1; o[1] = 0; return o; };
  if (hard) return w;
  const boxes = gap < 50 ? [[face + 0.05, 0, Math.PI / 2, 200, 0.05, 1.7]] : [], row = [];
  for (let z = 60; z > -120; z -= 0.64) row.push({ x: 0.31, z, bx: 1, bz: 0, room: roomTo(boxes, 0.31, z, 1, 0, STACK.r, STACK.most), tyres: 5 });
  w.wall = addTyreWall(w, row, { ...STACK, free: { ...BOUNCE, boxes, most: 36 } });
  return w;
}
function hit(id, gap, kmh, angle, hard = false) {
  const w = ground(gap, hard), a = angle * Math.PI / 180, car = createCar(Object.values(CARS).find((c) => c.id === id), { x: 0, z: 0, yaw: a, y: 0 });
  car.x = -(Math.abs(Math.sin(a)) * car.halfLen + Math.abs(Math.cos(a)) * car.halfWid) - 1;
  car.vx = kmh / 3.6;
  flying.length = 0;
  const r = { id, gap, kmh, angle, hard, hop: 0, v: 0, rest: 0, ok: true };
  for (let k = 0; k < 180; k++) {
    stepCar(car, { up: angle < 30 ? 1 : 0, down: 0 }, w, dt); tickTyreWalls(w, car, dt);
    if (w.wall) r.hop = Math.max(r.hop, ...w.wall.hy);
    if (k === 60) r.v = Math.hypot(car.vx, car.vy) * 3.6;
  }
  r.end = Math.hypot(car.vx, car.vy) * 3.6;
  if (w.wall) {
    const W = w.wall, n = W.dx.length;
    for (car.x = -500; W.wake.length && r.rest < 20; r.rest += dt) tickTyreWalls(w, car, dt);
    r.moved = 0; r.far = 0; r.past = 0; r.lost = 0;
    for (let i = 0; i < n; i++) {
      const d = Math.hypot(W.dx[i], W.dz[i]);
      if (d > 0.05) r.moved++;
      r.far = Math.max(r.far, d); r.lost += W.tyres0[i] - W.tyres[i];
      if (0.31 + W.dx[i] + STACK.r > 0.62 + gap + 0.03) r.past++;
      if (!Number.isFinite(d + W.hy[i] + W.lx[i] + W.lz[i])) r.ok = false;
    }
    mendTyreWalls(w);
    r.mended = !flying.length && W.dx.every((d, i) => d === 0 && W.dz[i] === 0 && W.hy[i] === 0 && W.lx[i] === 0 && W.tyres[i] === W.tyres0[i]);
  }
  if (log) console.log(JSON.stringify(r, (k, v) => (typeof v === 'number' ? +v.toFixed(2) : v)));
  return r;
}

for (const id of ['w201', 'gt3rs']) {
  const all = [];
  for (const gap of [0.5, 99]) for (const [kmh, angle] of [[8, 90], [25, 90], [50, 90], [100, 90], [160, 90], [60, 20], [120, 10], [120, 4], [160, 20]]) all.push(hit(id, gap, kmh, angle));
  const of = (gap, kmh, angle) => all.find((r) => r.gap === gap && r.kmh === kmh && r.angle === angle);
  const open = of(99, 50, 90), hard = of(0.5, 100, 90), touch = of(0.5, 8, 90);
  check(`${id}: a row in the open at 50 km/h takes over half of the speed in a second`, open.v < 25, `${open.v.toFixed(0)} km/h left, ${open.moved} moved`);
  check(`${id}: a touch at 8 km/h throws nothing`, touch.lost === 0 && touch.hop < 0.05, `${touch.hop.toFixed(2)} m up`);
  check(`${id}: at 100 km/h they hop and lose tyres`, hard.hop > 0.3 && hard.hop < 0.9 && hard.lost > 4, `${hard.hop.toFixed(2)} m up, ${hard.lost} tyres off, ${hard.moved} moved`);
  for (const [kmh, angle] of [[60, 20], [120, 10], [120, 4], [160, 20]]) {
    const wall = hit(id, 0.5, kmh, angle, true), free = of(0.5, kmh, angle);
    check(`${id}: along them at ${kmh} km/h, ${angle} degrees: slower than along a hard wall`, free.end < wall.end, `${free.end.toFixed(0)} against ${wall.end.toFixed(0)} km/h after 3 s`);
  }
  check(`${id}: none through the fence, none past ${STACK.most} m`, all.every((r) => r.ok && !r.past && r.far <= STACK.most + 0.05), `${Math.max(...all.map((r) => r.far)).toFixed(1)} m at most`);
  check(`${id}: all lie still within 3 s of the car's going`, all.every((r) => r.rest < 3), `${Math.max(...all.map((r) => r.rest)).toFixed(1)} s`);
  check(`${id}: the garage puts them back`, all.every((r) => r.mended));
}
// a circuit's lap begins on a clean road (Martin, 29 Dec 2026): what lies past x 1.5 is on it, what lies before is not
{
  const w = ground(99), W = w.wall, road = (x) => x > 1.5, tyre = (x) => flying.push({ x, y: 0.1, z: 0, lying: true, wall: W, stack: 0, t: 0 });
  flying.length = 0; tyre(3); tyre(1); tyre(5);
  W.dx[4] = 4; W.tyres[4] = 2; W.lx[4] = 0.1; W.dx[9] = 0.8; W.off = false;
  const n = sweepTyres(w, road);
  check('a lap starts: the tyres and stacks on the road go, those beside it stay', n === 3 && flying.length === 1 && flying[0].x === 1 && W.dx[4] === 0 && W.tyres[4] === W.tyres0[4] && W.lx[4] === 0 && W.dx[9] === 0.8 && W.dirty[4] === 1);
  flying.length = 0;
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
