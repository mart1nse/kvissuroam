// The Audru drift run's scoring (src/race/driftrules.js; Martin, 7 Dec 2026), without a page:
//  1. made-up drives along the course (a set angle and speed, a straight drive, a spin, a drive over the grass, a turn
//     back, a hop) through the count, each held against what the rules say it earns;
//  2. a robot drift on the game's own physics (src/cars/physics.js) down the course on flat tarmac, written down as a
//     replay is, counted, and held against the car as the server holds a run (src/race/plausible.js): an honest slide
//     must never be refused for the car.
//   node tools/drift-test.mjs [cars=m3,f40,w201] [log=1]
import { readFileSync } from 'node:fs';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { carLimits, judgeDrive } from '../src/race/plausible.js';
import { driftCourse, driftCount, driftJudge, STEP, RATE, COMBO_RATE, GRACE } from '../src/race/driftrules.js';

const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const COURSE = JSON.parse(readFileSync(new URL('../src/race/audrudrift.json', import.meta.url)));
const C = driftCourse(COURSE), P = COURSE.pts, n = P.length;
let fail = 0;
const ok = (name, cond, note = '') => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!cond) fail++; };

// a made-up drive: along the course's middle from point a to b at v m/s, the car pointed `ang(i)` degrees off its way,
// `side(i)` metres to the left of the middle; a sample each tenth of a second, rounded as a replay rounds
function drive(a, b, v, ang = () => 0, side = () => 0) {
  const xs = [], zs = [], ys = [];
  for (let s = a * 2; s <= b * 2; s += v * STEP) {
    const i = Math.min(n - 2, Math.floor(s / 2)), f = s / 2 - i, p = P[i], q = P[i + 1];
    const tx = q[0] - p[0], tz = q[1] - p[1], l = Math.hypot(tx, tz), off = side(i);
    xs.push(Math.round((p[0] + tx * f + (tz / l) * off) * 100) / 100); zs.push(Math.round((p[1] + tz * f - (tx / l) * off) * 100) / 100);
    ys.push(i);
  }
  const yaws = xs.map((x, k) => { const m = Math.min(xs.length - 1, k + 1), o = Math.max(0, k - 1); return Math.round((Math.atan2(xs[m] - xs[o], -(zs[m] - zs[o])) + ang(ys[k]) * Math.PI / 180) * 1000) / 1000; });
  return { xs, zs, yaws };
}
const S = COURSE.start, F = COURSE.finish;
// a drive through the count, and (as the page sends it) from the sample before the line to the first past the finish
const run = (d) => {
  const c = driftCount(COURSE);
  let k = 0, from = -1;
  for (; k < d.xs.length; k++) { const was = c.on; c.push(d.xs[k], d.zs[k], d.yaws[k]); if (c.on && !was) from = k - 1; if (c.done || c.dead) break; }
  const cut = (a) => a.slice(Math.max(0, from), k + 1);
  return { c, r: c.dead ? { why: c.dead } : driftJudge(COURSE, cut(d.xs), cut(d.zs), cut(d.yaws)), from, to: k };
};
{
  const d = drive(S - 3, F + 3, 16), { r, from, to } = run(d);
  ok('a straight drive down the course is a run of 0 points', r.why === '' && r.score === 0 && r.clips === 0, `why '${r.why}' score ${r.score}`);
  const j = driftJudge(COURSE, d.xs.slice(from, to + 3), d.zs.slice(from, to + 3), d.yaws.slice(from, to + 3));
  ok('... and one sent past its finish is refused', j.why === 'end', j.why);
  const e = driftJudge(COURSE, d.xs.slice(0, to + 1), d.zs.slice(0, to + 1), d.yaws.slice(0, to + 1));
  ok('... or with a run-up before its line', e.why === 'start', e.why);
}
{
  // 30 degrees at 20 m/s (72 km/h) all the way: RATE x 0.5 x 0.72 a second, the combo climbing all the way
  const { c, r } = run(drive(S - 3, F + 3, 20, () => 30));
  let want = 0; for (let k = 1; k <= c.n; k++) want += RATE * STEP * 0.5 * 0.72 * Math.min(5, 1 + k * STEP * COMBO_RATE);
  ok('30 degrees at 72 km/h: the points of the rule', r.why === '' && Math.abs(r.score - want) < want * 0.03, `score ${r.score}, slide alone ${Math.round(want)}, ${c.n / 10} s, best combo ${c.bestCombo.toFixed(2)}`);
  ok('... with no clip from the middle of the road', r.clips === 0, `clips ${r.clips.toString(2)}`);
}
{
  // the same slide with the car's rear near the outside edge in every zone
  const zone = (i) => COURSE.clips.find(([a, b]) => i >= a - 2 && i <= b + 2);
  const { r } = run(drive(S - 3, F + 3, 20, () => 30, (i) => { const z = zone(i); return z ? z[2] * ((z[2] > 0 ? COURSE.wl[i] : COURSE.wr[i]) - 1.2) : 0; }));
  ok(`the rear near the outer edge in all ${COURSE.clips.length} zones: every clip`, r.why === '' && r.clips === (1 << COURSE.clips.length) - 1, `clips ${r.clips?.toString(2)} score ${r.score}`);
}
{
  const { c } = run(drive(S - 3, F + 3, 20, (i) => (i > 150 && i < 150 + Math.ceil((GRACE + 0.6) * 20 / 2) ? 0 : 30)));
  const { c: c2 } = run(drive(S - 3, F + 3, 20, (i) => (i > 150 && i < 150 + Math.floor((GRACE - 0.4) * 20 / 2) ? 0 : 30)));
  ok('straight for longer than the grace: the combo starts again', c.bestCombo < c2.bestCombo - 0.3, `${c.bestCombo.toFixed(2)} against ${c2.bestCombo.toFixed(2)} with a short change of side`);
}
{
  const a = run(drive(S - 3, F + 3, 20, (i) => (i > 200 && i < 215 ? 150 : 30))), b = run(drive(S - 3, F + 3, 20, () => 30));
  ok('a spin puts the combo back', a.r.why === '' && a.r.score < b.r.score * 0.9, `${a.r.score} against ${b.r.score}`);
  const g = run(drive(S - 3, F + 3, 20, () => 30, (i) => (i > 140 && i < 160 ? 12 : 0)));
  ok('over the grass: no points there and the combo back', g.r.why === '' && g.r.score < b.r.score * 0.95, `${g.r.score}`);
  const slow = run(drive(S - 3, F + 3, 6, () => 40));
  ok('a slide under 30 km/h earns nothing', slow.r.score === 0, `${slow.r.score}`);
}
{
  const d = drive(S - 3, 200, 20, () => 30), e = drive(S + 10, 200, 20, () => 30);
  const back = { xs: [...d.xs, ...[...d.xs].reverse().slice(0, 40)], zs: [...d.zs, ...[...d.zs].reverse().slice(0, 40)], yaws: [...d.yaws, ...d.yaws.slice(0, 40)] };
  ok('turning back is no run', run(back).c.dead === 'back', run(back).c.dead);
  const hop = { xs: [...d.xs, ...drive(260, F + 3, 20).xs], zs: [...d.zs, ...drive(260, F + 3, 20).zs], yaws: [...d.yaws, ...drive(260, F + 3, 20).yaws] };
  ok('a hop along the course is no run', run(hop).c.dead === 'jump', run(hop).c.dead);
  ok('a drive that begins past the line is no run', driftJudge(COURSE, e.xs, e.zs, e.yaws).why === 'start');
}

// ---- 2. a robot on the game's physics: flat tarmac, the course's middle followed, the tail held out
const cars = arg('cars', 'm3,f40,w201').split(',').filter((c) => CARS[c]);
// the speed each point of the course allows (its bend, GRIP g sideways), slowed for in time
const GRIP = Number(arg('grip', 0.8)), VT = new Float64Array(n);
for (let i = 0; i < n; i++) {
  const a = P[Math.max(0, i - 3)], b = P[i], c = P[Math.min(n - 1, i + 3)];
  const k = Math.abs(Math.atan2(Math.sin(Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1])), Math.cos(Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1])))) / 6;
  VT[i] = Math.min(Number(arg('vmax', 24)), Math.sqrt(GRIP * 9.81 / Math.max(k, 1e-3)));
}
for (let i = n - 2; i >= 0; i--) VT[i] = Math.min(VT[i], Math.sqrt(VT[i + 1] ** 2 + 2 * 6 * 2));
const world = { meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
for (const id of cars) {
  const spec = CARS[id], p0 = P[S - 55], p1 = P[S - 53];
  const car = createCar(spec, { x: p0[0], z: p0[1], y: 0, yaw: Math.atan2(p1[0] - p0[0], -(p1[1] - p0[1])) });
  const xs = [], zs = [], ys = [], yaws = [], c = driftCount(COURSE);
  let hint = S - 55, t = 0, next = 0, from = -1, done = false;
  const TARGET = Number(arg('angle', 28)) * Math.PI / 180;
  for (let step = 0; step < 60 * 120 && !done; step++) {
    const w = C.where(car.x, car.z, hint); hint = w[0];
    const sp = Math.hypot(car.vx, car.vy), beta = sp > 3 ? Math.atan2(car.vy, Math.max(car.vx, 1)) : 0;
    // the way to a spot ahead on the middle of the road; the front wheels are pointed there, whatever the body does
    const look = Math.min(n - 1, hint + 4 + Math.round(sp * 0.35)), q = P[look];
    const want = Math.atan2(q[0] - car.x, -(q[1] - car.z)), err = Math.atan2(Math.sin(want - car.yaw), Math.cos(want - car.yaw));
    const steer = Math.max(-1, Math.min(1, err / 0.55));
    // the pedal: floored until the tail is out as far as wanted, eased past it; slowed for the bends by lifting
    const vmax = VT[Math.min(n - 1, hint + 2)], out = Math.abs(beta);
    // (gently from walking pace: floored in first gear the tail goes right round)
    const up = (sp > vmax + 1 ? 0 : out < TARGET ? 1 : Math.max(0.25, 1 - (out - TARGET) * 3)) * (sp < 8 ? 0.55 : 1);
    const down = sp > vmax + 2 ? Math.min(1, (sp - vmax) * 0.3) : 0;
    stepCar(car, { steer, steerDirect: true, up: down ? 0 : up, down }, world, 1 / 60);
    t += 1 / 60;
    if (t >= next) {
      next += STEP;
      const x = Math.round(car.x * 100) / 100, z = Math.round(car.z * 100) / 100, yaw = Math.round(car.yaw * 1000) / 1000;
      xs.push(x); zs.push(z); ys.push(Math.round(car.y * 100) / 100); yaws.push(yaw);
      const was = c.on;
      c.push(x, z, yaw);
      if (c.on && !was) from = xs.length - 2;
      if (arg('log') && c.on && xs.length % 5 === 0) console.log(`  t ${c.t.toFixed(1)} i ${c.i} ${c.kmh.toFixed(0)} km/h ${c.angle.toFixed(0)} deg x${c.combo.toFixed(2)} ${c.score} ${c.sliding ? 'slide' : c.off ? 'off' : ''} ${c.lost}`);
      if (c.done || c.dead) done = true;
    }
  }
  if (!c.done) { ok(`${id}: the robot reached the finish`, false, c.dead || 'stuck'); continue; }
  const a = xs.slice(from), b = zs.slice(from), h = ys.slice(from), w = yaws.slice(from);
  const r = driftJudge(COURSE, a, b, w);
  const j = judgeDrive(Float64Array.from(a), Float64Array.from(b), Float64Array.from(h), carLimits(spec), { noGas: true });
  ok(`${id}: the robot's run counts the same from its replay`, r.why === '' && r.score === c.score, `${r.score} points in ${r.t.toFixed(1)} s, ${r.clips.toString(2).replace(/0/g, '').length} clips, best x${r.combo.toFixed(2)}, ${Math.round(r.angle)} deg`);
  ok(`${id}: ... and holds against the car`, !j.why, j.why || `s over: pull ${j.pull}, grip ${j.grip}, stop ${j.stop}, top ${j.top}`);
}
// ---- 3. the drift run's steering help for keys (physics.js DRIFT_AID): the tail flicked out at 70 km/h and the key held
// into the turn for 2 s. With the help the wheels are wound in less far and less fast; without the flag nothing changes.
{
  const held = (aid) => {
    const car = createCar(CARS.m3, { x: 0, z: 0, y: 0, yaw: 0 });
    let t = 0, on = -1, most = 0, at03 = 0;
    for (let k = 0; k < 60 * 30; k++) {
      const sp = Math.hypot(car.vx, car.vy);
      if (on < 0 && sp * 3.6 >= 70) on = t;
      const go = on >= 0, since = t - on;
      stepCar(car, { left: go, right: false, up: 1, down: 0, handbrake: go && since < 0.3, driftAid: aid }, world, 1 / 60);
      t += 1 / 60;
      if (go && Math.abs(car.slipR || 0) > 0.2) { most = Math.max(most, -car.steer); }
      if (go && since > 2) break;
    }
    return most * 180 / Math.PI;
  };
  const plain = held(false), aid = held(true);
  ok('keys, the key held into a slide: the help winds the wheels in less far', aid < plain - 2, `${aid.toFixed(1)} against ${plain.toFixed(1)} deg`);
}
console.log(fail ? `${fail} FAILED` : 'all passed');
process.exit(fail ? 1 : 0);
