// The drift score of a timed lap of Rapla's kart track (src/race/driftscore.js; Martin 14 Dec 2026) and Rapla's extra
// lock against a slide (world.oppLock, src/cars/physics.js), no page needed (a few seconds):
//  1. the score: made-up drives round the lap's own line. A lap that grips scores nothing, a lap sideways scores by its
//     angle and its speed, and none of these adds anything: circles on the spot, the same corner twice after R, the
//     way back, the grass beside the track, a spin, crawling, going backwards. No lap can pass the lap's length at
//     full marks;
//  2. the page and the server count the same number: the samples as the page keeps them, and the same drive packed,
//     unpacked and summed up again as the server does it (worker/index.js takeDrift);
//  3. the lock against a slide: with world.oppLock the wheels pass 34 degrees only against a slide, a car that grips
//     drives to the last figure as without it, and a key held into a turn stops where it did.
// Ends with exit code 1 when one of these does not hold.
//   node tools/drift-score-test.mjs
import { readFileSync } from 'node:fs';
import { driftScorer, driftOf, DRIFT_K, DRIFT_MIN, DRIFT_FULL } from '../src/race/driftscore.js';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';

const LAP = JSON.parse(readFileSync(new URL('../src/race/rapla.json', import.meta.url)));
const P = LAP.pts, N = P.length, RAD = Math.PI / 180;
let failed = 0;
const hold = (ok, what, detail = '') => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${what}${detail ? `  (${detail})` : ''}`); if (!ok) failed++; };

// the lap's line every `step` metres from its start to its start again (a sample is 0.1 s: step 1.5 m is 54 km/h)
function line(step, from = 0, to = LAP.length) {
  const out = [];
  let i = 0, acc = 0, want = from;
  for (;;) {
    const a = P[i % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    while (want <= acc + l) {
      if (want > to) return out;
      const f = (want - acc) / l;
      out.push({ x: a[0] + (b[0] - a[0]) * f, z: a[1] + (b[1] - a[1]) * f, h: Math.atan2(b[0] - a[0], -(b[1] - a[1])) });
      want += step;
    }
    acc += l; i++;
    if (i > 3 * N) return out;
  }
}
// samples as replay.js keeps them: 21 whole numbers each, the place in cm, the heading in thousandths of a radian
function samples(pts, yawOf) {
  const d = new Int32Array(pts.length * 21);
  pts.forEach((p, i) => { d[i * 21] = Math.round(p.x * 100); d[i * 21 + 1] = Math.round(p.z * 100); d[i * 21 + 3] = Math.round(yawOf(p, i) * 1000); });
  return d;
}
const score = (pts, yawOf) => driftOf(LAP, samples(pts, yawOf), pts.length);

console.log('1. the score');
const L15 = line(1.5), L30 = line(3);
const grip = score(L15, (p) => p.h), s30 = score(L15, (p) => p.h + 30 * RAD), s45 = score(L15, (p) => p.h + 45 * RAD), s60 = score(L15, (p) => p.h - 60 * RAD);
hold(grip === 0, 'a lap that grips scores nothing', `${grip}`);
hold(s30 > 0 && s45 > s30, 'a lap sideways scores, more for more angle', `30 deg ${s30}, 45 deg ${s45}`);
hold(Math.abs(s45 - LAP.length * DRIFT_K) < LAP.length * DRIFT_K * 0.03, 'a whole lap at full angle and 54 km/h is the lap\'s length, ten points a metre', `${s45} of ${Math.round(LAP.length * DRIFT_K)}`);
hold(Math.abs(s30 / s45 - (30 - DRIFT_MIN) / (DRIFT_FULL - DRIFT_MIN)) < 0.04, 'and at 30 degrees its share between the least angle and full marks', (s30 / s45).toFixed(3));
hold(Math.abs(s60 - s45) < s45 * 0.03, 'past full marks the angle adds nothing, either way round', `${s60}`);
const fast = score(L30, (p) => p.h + 45 * RAD), slow = score(line(0.75), (p) => p.h + 45 * RAD), crawl = score(line(0.5), (p) => p.h + 45 * RAD);
hold(fast > s45 * 1.9 && fast <= LAP.length * DRIFT_K * 2 + 1, 'a faster slide scores more, at most twice', `108 km/h ${fast}`);
hold(slow < s45 * 0.55 && slow > s45 * 0.45, 'a slower one less, at least half', `27 km/h ${slow}`);
hold(crawl === 0, 'crawling sideways under 21 km/h scores nothing', `${crawl}`);
hold(score(L15, (p) => p.h + 140 * RAD) === 0 && score(L15, (p) => p.h + Math.PI) === 0, 'a spin held or the car going backwards scores nothing');
hold(score(L15, (p, i) => p.h + (i % 2 ? 40 : -40) * RAD) === 0, 'the car flicked from side to side inside a tenth of a second scores nothing');
// (off the track: the same lap 12 m to one side)
const off = L15.map((p) => ({ x: p.x + Math.cos(p.h) * 12, z: p.z + Math.sin(p.h) * 12, h: p.h }));
hold(score(off, (p) => p.h + 45 * RAD) === 0, 'sideways on the grass beside the track scores nothing');
// circles on the spot: 300 m of the lap, then ten circles of 5 m radius there, then on
const first = line(1.5, 0, 300), rest = line(1.5, 300), at = first[first.length - 1], circ = [];
for (let k = 0; k < 10 * 21; k++) { const a = (k / 21) * 2 * Math.PI; circ.push({ x: at.x + 3 * Math.cos(a) - 3, z: at.z + 3 * Math.sin(a), h: a + Math.PI / 2 }); }
const donuts = score([...first, ...circ, ...rest], (p) => p.h + 45 * RAD);
hold(donuts <= s45 * 1.01, 'circles on the spot in the middle of a lap add nothing', `${donuts} against ${s45}`);
// the same stretch twice (R back to an earlier spot) and a stretch driven back and forth
const twice = score([...line(1.5, 0, 400), ...line(1.5, 200)], (p) => p.h + 45 * RAD);
hold(twice <= s45 * 1.005, 'a stretch driven twice after R counts once', `${twice}`);
const back = line(1.5, 200, 400).reverse().map((p) => ({ ...p, h: p.h + Math.PI }));
const fro = score([...line(1.5, 0, 400), ...back, ...line(1.5, 200)], (p) => p.h + 45 * RAD);
hold(fro <= s45 * 1.005, 'and one driven back and forth counts once', `${fro}`);
hold(fast <= LAP.length * DRIFT_K * 2 + 1, 'no lap passes its length at full marks and the most speed', `${fast} of ${Math.round(LAP.length * DRIFT_K * 2)}`);

console.log('2. the page and the server');
{
  // a drive with every kind of sample in it; the page counts it step by step, the server from the packed text
  const pts = [...first, ...circ, ...rest], yaw = (p, i) => p.h + (20 + 35 * Math.sin(i / 17)) * RAD;
  const data = samples(pts, yaw), n = pts.length;
  const sc = driftScorer(LAP);
  for (let i = 0; i < n; i++) sc.step(data[i * 21] / 100, data[i * 21 + 1] / 100, data[i * 21 + 3] / 1000);
  // (replay.js textOf: each sample as its change from the one before; takeDrift sums them up again)
  const rows = [`1,21,${(n - 1) * 100},${n}`];
  for (let i = 0; i < n; i++) { const row = []; for (let k = 0; k < 21; k++) row.push(i ? data[i * 21 + k] - data[(i - 1) * 21 + k] : data[k]); rows.push(row.join(',')); }
  const a = rows.join(',').split(',').map(Number), f = a[1], m = a[3], back2 = new Int32Array(m * f);
  for (let i = 0; i < m; i++) for (let k = 0; k < f; k++) back2[i * f + k] = a[4 + i * f + k] + (i ? back2[(i - 1) * f + k] : 0);
  const srv = driftOf(LAP, back2, m, f);
  hold(sc.points === srv && srv > 0, 'the same number from the samples as they are written and from the packed drive', `${sc.points} and ${srv}`);
}

console.log('3. the lock against a slide');
{
  const flat = (more = {}) => ({ meta: { riverLevel: -100 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o, wheelGround: true, ...more });
  // floored into a right hander for `tin` s at 60 km/h, then the key against the slide: the most lock either way
  const slide = (id, opp, tin) => {
    const world = flat(opp ? { oppLock: opp } : {}), car = createCar(CARS[id], { x: 0, z: 0, y: 0, yaw: 0 });
    car.tyres = 'road';
    let t = 0, ph = 0, t1 = 0, against = 0, into = 0;
    for (let i = 0; i < 60 * 30; i++) {
      const v = Math.hypot(car.vx, car.vy), al = Math.atan2(car.vy + car.a * car.yawRate, car.vx);
      let inp = { up: 1 };
      if (ph === 0 && v >= 60 / 3.6) { ph = 1; t1 = t; }
      if (ph === 1) { inp = { right: 1, up: 1 }; into = Math.max(into, Math.abs(car.steer)); if (t - t1 > tin) { ph = 2; t1 = t; } }
      if (ph === 2) { inp = { right: al > 0.05 ? 1 : 0, left: al < -0.05 ? 1 : 0, up: 1 }; if (car.steer * al > 0) against = Math.max(against, Math.abs(car.steer)); if (t - t1 > 4) break; }
      stepCar(car, inp, world, 1 / 60); t += 1 / 60;
    }
    return { against: against / RAD, into: into / RAD };
  };
  const a0 = slide('m3', 0, 1.2), a1 = slide('m3', 0.7, 1.2);
  hold(a0.against <= 34.5, 'without it the wheels stop at 34 degrees against a slide', a0.against.toFixed(1));
  hold(a1.against > 36 && a1.against <= 40.2, 'with it they reach up to 40', a1.against.toFixed(1));
  hold(Math.abs(a1.into - a0.into) < 1e-9 && a1.into <= 34.5, 'a key held into the turn stops where it did', `${a0.into.toFixed(2)} and ${a1.into.toFixed(2)}`);
  // a car that grips: a slalom on the wheel at 60 km/h, the same to the last figure with and without
  const grips = (opp) => {
    const world = flat(opp ? { oppLock: opp } : {}), car = createCar(CARS.w201, { x: 0, z: 0, y: 0, yaw: 0 });
    car.tyres = 'road';
    let slip = 0;
    for (let i = 0; i < 60 * 25; i++) {
      const v = Math.hypot(car.vx, car.vy);
      stepCar(car, { steer: 0.06 * Math.sin(i / 60), steerDirect: true, up: v < 60 / 3.6 ? 0.6 : 0.2 }, world, 1 / 60);
      slip = Math.max(slip, Math.abs(car.slipR || 0));
    }
    return { x: car.x, z: car.z, yaw: car.yaw, slip };
  };
  const g0 = grips(0), g1 = grips(0.7);
  hold(g0.slip < 5 * RAD && Math.abs(g0.x) + Math.abs(g0.z) > 100 && g0.x === g1.x && g0.z === g1.z && g0.yaw === g1.yaw, 'a car that grips ends a slalom in the same place to the last figure', `rear slip at most ${(g0.slip / RAD).toFixed(1)} deg`);
}

console.log(failed ? `\n${failed} FAILED` : '\nall hold');
process.exit(failed ? 1 : 0);
