// The Lükati rail that gives (src/world/tln/lukati.js softRail, Martin 30 Nov 2026: "usually i am just brushing against
// it, make it a lot more tender and bend a bit already by brushing"). A car drives along a straight rail on its right at
// a shallow angle into it, and for each case the check prints how far the rail bent (most, and what stays), how much
// speed the car lost coasting 3 s (against the same run with no rail) and the knock (how fast its speed across the
// rail changed at worst, g), and the same against a hard wall where the rail stands.
// Run: node tools/soft-rail-test.mjs   (exits 1 when a brush bends it less than 3 cm, or a hit within the rail's give
// costs more speed or knocks harder than the same hit on a hard wall)
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { softRail } from '../src/world/tln/lukati.js';

const FACE = 3, SEG = 2, dt = 1 / 120;
// the rail: lengths of SEG m along z, faces at x = FACE, boxes 1 m deep behind (as approachRail lays them)
function railWorld(soft) {
  const ledges = [];
  for (let i = 0; i < 200; i++) ledges.push({ x: FACE + 0.5, z: -i * SEG - SEG / 2, yaw: Math.PI / 2, hx: SEG / 2 + 0.05, hz: 0.5, at: i, top: 3, low: -Infinity, dent: 0, snug: soft ? 0.2 : 0 });
  for (const q of ledges) { q.reach = Math.hypot(q.hx, q.hz); q.keep = 0; q.flex = 0; }
  let clock = 0;
  const update = soft ? softRail(ledges, 0.45, () => {}, () => clock) : () => {};
  // (data.js ledgePush, as it is)
  const ledgePush = (x, z, y, r, out) => {
    for (let k = 0; k < ledges.length; k++) {
      const b = ledges[k];
      if (y > b.top + 0.1 || y < b.low || Math.abs(x - b.x) > b.reach + r || Math.abs(z - b.z) > b.reach + r) continue;
      const c = Math.cos(b.yaw), sn = Math.sin(b.yaw), dx = x - b.x, dz = z - b.z;
      const al = dx * c - dz * sn, ac = dx * sn + dz * c;
      if (Math.abs(al) > b.hx + r * 0.7 || ac > b.hz) continue;
      const pen = ac + b.hz - b.dent + r - b.snug;
      if (pen <= 0) continue;
      out[0] = -sn; out[1] = -c; out[2] = pen; out[3] = k;
      return true;
    }
    return false;
  };
  return {
    ledges, update, tick: (t) => { clock = t; },
    w: {
      meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o,
      ledgePush, ledgeGive: (k, v, pen, dtt) => (ledges[k].give ? ledges[k].give(ledges[k], v, pen, dtt) : null),
    },
  };
}

function run(spec, mode, kmh, deg, steer) {
  const R = railWorld(mode === 'soft');
  if (mode === 'none') R.w.ledgePush = () => false;
  const push = R.w.ledgePush;
  let touch = null;
  R.w.ledgePush = (...a) => { const r = push(...a); if (r && touch === null) touch = t; return r; };
  const car = createCar(spec, { x: FACE - 2.2, z: 0, yaw: (deg * Math.PI) / 180 });
  car.vx = kmh / 3.6;
  let t = 0, most = 0, jolt = 0, pv = null;
  for (; t < 3; t += dt) {
    R.tick(t);
    const v = [car.vx * Math.sin(car.yaw) + car.vy * Math.cos(car.yaw), -car.vx * Math.cos(car.yaw) + car.vy * Math.sin(car.yaw)];
    stepCar(car, { up: 0, steer }, R.w, dt);
    const w = [car.vx * Math.sin(car.yaw) + car.vy * Math.cos(car.yaw), -car.vx * Math.cos(car.yaw) + car.vy * Math.sin(car.yaw)];
    // (the knock: how fast the car's speed across the rail changed, m/s², at worst)
    if (touch !== null) jolt = Math.max(jolt, Math.abs(w[0] - v[0]) / dt);
    if (Math.round(t / dt) % 2 === 0) R.update();       // (the frame's update at 60 Hz)
    for (const q of R.ledges) most = Math.max(most, q.dent);
  }
  const keep = Math.max(...R.ledges.map((q) => q.keep || 0));
  return { kmh: Math.hypot(car.vx, car.vy) * 3.6, most, keep, hit: touch !== null, jolt: jolt / 9.81 };
}

let bad = 0;
const cases = [[120, 1, 0], [120, 2, 0], [100, 3, 0], [100, 2, 0.1], [80, 5, 0], [60, 15, 0], [80, 30, 0]];
console.log('car      km/h deg steer | soft: bent most / stays, speed lost, knock | hard wall: lost, knock  (coasting 3 s, lost against no rail)');
for (const id of ['w201', 'focus', 'cgt']) {
  const spec = CARS[id];
  for (const [kmh, deg, steer] of cases) {
    const n = run(spec, 'none', kmh, deg, steer), s = run(spec, 'soft', kmh, deg, steer), h = run(spec, 'hard', kmh, deg, steer);
    const sl = n.kmh - s.kmh, hl = n.kmh - h.kmh;
    const brush = deg <= 3 && kmh >= 100;
    // (a brush must bend it a few cm; within its give it must cost less and knock less than a wall. A hit that goes
    // through the whole give, 30 degrees at 80, is a crash either way)
    const within = s.most < 0.44;
    const flag = (brush && s.hit && s.most < 0.03) || (within && (sl > hl + 1 || s.jolt > h.jolt + 0.1)) ? '  <-- ' : '';
    if (flag) bad++;
    console.log(`${spec.id.padEnd(8)} ${String(kmh).padStart(4)} ${String(deg).padStart(3)} ${String(steer).padStart(5)} | ${(s.most * 100).toFixed(1).padStart(5)} cm / ${(s.keep * 100).toFixed(1).padStart(4)} cm, ${sl.toFixed(1).padStart(5)} km/h, ${s.jolt.toFixed(1).padStart(4)} g | ${hl.toFixed(1).padStart(5)} km/h, ${h.jolt.toFixed(1).padStart(4)} g${s.hit ? '' : ' (no touch)'}${flag}`);
  }
}
process.exit(bad ? 1 : 0);
