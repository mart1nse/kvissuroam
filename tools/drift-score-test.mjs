// The drift score of a timed lap of Rapla's kart track (src/race/driftscore.js; Martin 14 Dec 2026) and Rapla's extra
// lock against a slide (world.oppLock, src/cars/physics.js), no page needed (a few seconds):
//  1. the score: made-up drives round the lap's own line. A lap that grips scores nothing, a lap sideways scores by its
//     angle and its speed, and none of these adds anything: circles on the spot, the same corner twice after R, the
//     way back, the grass beside the track, a spin, crawling, going backwards. The combo (as the Audru drift run's:
//     more for each second a slide goes on, kept through a change of side, gone with a spin, the grass or a straight
//     stretch) and no lap can pass the lap's length at full marks and the top combo;
//  2. the page and the server count the same number: the samples as the page keeps them, and the same drive packed,
//     unpacked and summed up again as the server does it (worker/index.js takeDrift);
//  4. a drive whose headings were edited after the lap (19 Dec 2026): every other heading swung, on a lap that gripped
//     and on a real drift lap (tools/fixtures/drift-impreza.gz, the board's best of that day), scores nothing more and
//     is refused by the headings the server saw live (worker/driftcheck.js), and the real lap as driven is not;
//  3. the lock against a slide: with world.oppLock the wheels pass 34 degrees only against a slide, a car that grips
//     drives to the last figure as without it, and a key held into a turn stops where it did.
// Ends with exit code 1 when one of these does not hold.
//   node tools/drift-score-test.mjs
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { driftSeen, seenOk } from '../worker/driftcheck.js';
import { dimsOf, raplaLimits, FREE } from '../src/race/raplalimits.js';
import { driftScorer, driftTrail, driftOf, DRIFT_K, DRIFT_MIN, DRIFT_FULL, COMBO_RATE, COMBO_MAX, GRACE, GRACE_RWD, holdOf, DRIFT_REACH, SPIN_KEEP, SPIN_HOLD, DRIFT_SPIN } from '../src/race/driftscore.js';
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
// (ten points a metre times the combo, which a slide held all the lap takes from 1 to its top)
let want45 = 0;
for (let k = 1; k < L15.length; k++) want45 += 1.5 * DRIFT_K * Math.min(COMBO_MAX, 1 + k * 0.1 * COMBO_RATE);
hold(Math.abs(s45 - want45) < want45 * 0.03, 'a whole lap at full angle and 54 km/h is ten points a metre times the combo as it grows', `${s45} of ${Math.round(want45)}`);
const m1 = score(line(1.5, 0, 15), (p) => p.h + 45 * RAD);
hold(m1 > 15 * DRIFT_K * 0.9 && m1 < 15 * DRIFT_K * (1 + COMBO_RATE), 'a slide\'s first second is ten points a metre', `${m1} for 15 m`);
hold(Math.abs(s30 / s45 - (30 - DRIFT_MIN) / (DRIFT_FULL - DRIFT_MIN)) < 0.04, 'and at 30 degrees its share between the least angle and full marks', (s30 / s45).toFixed(3));
hold(Math.abs(s60 - s45) < s45 * 0.03, 'past full marks the angle adds nothing, either way round', `${s60}`);
const fast = score(L30, (p) => p.h + 45 * RAD), slow = score(line(0.75), (p) => p.h + 45 * RAD), crawl = score(line(0.5), (p) => p.h + 45 * RAD);
// (five seconds of each, so the combo is the same: twice the metres at twice the share, half at half)
const five = (step) => score(line(step, 0, step * 50), (p) => p.h + 45 * RAD), f5 = five(3), b5 = five(1.5), s5 = five(0.75);
hold(fast > s45 && Math.abs(f5 / b5 - 4) < 0.2, 'a faster slide scores more, a metre of it at most twice', `108 km/h: the lap ${fast}, 5 s ${f5} against ${b5}`);
hold(slow < s45 && Math.abs(s5 / b5 - 0.25) < 0.02, 'a slower one less, a metre of it at least half', `27 km/h: the lap ${slow}, 5 s ${s5}`);
hold(crawl === 0, 'crawling sideways under 21 km/h scores nothing', `${crawl}`);
hold(score(L15, (p) => p.h + 140 * RAD) === 0 && score(L15, (p) => p.h + Math.PI) === 0, 'a spin held or the car going backwards scores nothing');
hold(score(L15, (p, i) => p.h + (i % 2 ? 40 : -40) * RAD) === 0, 'the car flicked from side to side inside a tenth of a second scores nothing');
// (off the track: the same lap 12 m to one side, along lap points 330 to 400, where no blue line of Martin's lies on
// either side: src/race/raplarelax.js, where the ground inside them is the track's)
const off = L15.slice(Math.round(L15.length * 330 / 512), Math.round(L15.length * 400 / 512)).map((p) => ({ x: p.x + Math.cos(p.h) * 12, z: p.z + Math.sin(p.h) * 12, h: p.h }));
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
hold(Math.max(fast, s45, slow) <= LAP.length * DRIFT_K * 2 * COMBO_MAX, 'no lap passes its length at full marks, the most speed and the top combo', `${Math.max(fast, s45, slow)} of ${Math.round(LAP.length * DRIFT_K * 2 * COMBO_MAX)}`);
// the combo: a drive given as stretches of [seconds, degrees, metres to the side]
const combo = (parts, spec) => {
  const sc = driftScorer(LAP), out = { at: [], lost: 0 };
  let i = 0;
  for (const [sec, deg, side = 0] of parts) {
    for (let k = 0; k < sec * 10; k++, i++) {
      const p = L15[i];
      sc.step(p.x + Math.cos(p.h) * side, p.z + Math.sin(p.h) * side, p.h + deg * RAD, undefined, spec && holdOf(spec));
      if (sc.lost) out.lost++;
    }
    out.at.push(+sc.combo.toFixed(2));
  }
  out.best = +sc.bestCombo.toFixed(2); out.pts = sc.points;
  return out;
};
const c10 = combo([[10, 45]]);
hold(Math.abs(c10.at[0] - (1 + 10 * COMBO_RATE)) < 0.03, 'the combo grows with each second of a slide', `x${c10.at[0]} after 10 s`);
const cs = combo([[10, 45], [GRACE - 0.2, 0], [5, -45]]);
hold(cs.at[1] === cs.at[0] && cs.at[2] > cs.at[0] + 0.5 && !cs.lost, 'a change of side keeps it: under GRACE (1.5 s) without a slide loses nothing', `x${cs.at.join(', x')}`);
const cl = combo([[10, 45], [GRACE + 0.5, 0], [5, 45]]);
hold(cl.at[1] === 1 && cl.lost === 1 && cl.at[2] < 1.7 && cl.best === cs.at[0], 'straight for longer puts it back to 1', `x${cl.at.join(', x')}`);
// (by the car, Martin 22 Dec 2026: "i asked indeed 2 sec only for rwd")
{
  const by = Object.entries(CARS).map(([id, s]) => [id, s.drive, holdOf(s)]);
  hold(by.every(([, d, h]) => h === (d === 'rwd' ? 2 : 1.5)) && by.some(([, d]) => d === 'rwd') && by.some(([, d]) => d === 'awd') && by.some(([, d]) => d === 'fwd'), 'a rear-wheel drive car has 2 s for it, every other 1.5', by.filter(([, d]) => d === 'rwd').map(([id]) => id).join(' '));
  const gap = [[10, 45], [(GRACE + GRACE_RWD) / 2, 0], [5, -45]];
  const m3 = combo(gap, CARS.m3), fo = combo(gap, CARS.focus), pa = combo(gap, CARS.passat);
  hold(!m3.lost && m3.at[2] > m3.at[0] + 0.5 && fo.lost === 1 && pa.lost === 1 && fo.at[2] < 1.7, 'so 1.75 s without a slide keep the M3\'s combo and end the Focus\'s and the Passat\'s', `x${m3.at[2]}, x${fo.at[2]}, x${pa.at[2]}`);
}
const cp = combo([[10, 45], [0.6, 140], [5, 45]]), cg = combo([[10, 45], [0.3, 45, 12], [5, 45]]);
hold(cp.at[1] === 1 && cg.at[1] === 1, 'and so does a spin (held past the line), or the grass', `x${cp.at.join(', x')} and x${cg.at.join(', x')}`);
// (a slide that ends in a spin keeps SPIN_KEEP of its points, none: Martin 19 Dec 2026, "throw away"; what was banked
// before the slide stays whole)
{
  const a = combo([[10, 45]]).pts, sp = combo([[10, 45], [0.6, 140]]).pts;
  hold(Math.abs(sp - a * SPIN_KEEP) <= 1, `a slide that ends in a spin keeps ${SPIN_KEEP} of its points`, `${sp} of ${a}`);
  const g = combo([[10, 45], [GRACE - 0.2, 0], [0.6, 140]]).pts;
  hold(Math.abs(g - a * SPIN_KEEP) <= 1, 'and so does one that spins inside its grace, after it straightened', `${g} of ${a}`);
  const late = combo([[10, 45], [GRACE + 0.5, 0], [0.6, 140]]).pts;
  hold(late === a, 'a spin after the slide\'s combo has gone takes nothing', `${late} of ${a}`);
  const b2 = combo([[10, 45], [GRACE + 0.5, 0], [5, 45]]), b2s = combo([[10, 45], [GRACE + 0.5, 0], [5, 45], [0.6, 140]]);
  const second = b2.pts - a;
  hold(Math.abs(b2s.pts - (a + second * SPIN_KEEP)) <= 1, 'the slides banked before it stay whole', `${b2s.pts} = ${a} + ${SPIN_KEEP} of ${second}`);
  // (past the line for less than SPIN_HOLD and caught: no spin, the slide and its combo go on)
  const caught = combo([[10, 45], [0.4, 120], [5, 45]]), straight = combo([[10, 45], [0.4, 0], [5, 45]]);
  hold(caught.lost === 0 && Math.abs(caught.pts - straight.pts) <= 1, `a moment past ${DRIFT_SPIN} degrees under ${SPIN_HOLD} s that is caught is no spin`, `${caught.pts} against ${straight.pts}, x${caught.at.join(', x')}`);
  const held = combo([[10, 45], [0.5, 120]]);
  hold(held.pts === Math.floor(a * SPIN_KEEP) || Math.abs(held.pts - a * SPIN_KEEP) <= 1, `${SPIN_HOLD} s past ${DRIFT_SPIN} degrees is a spin`, `${held.pts}`);
  const under = combo([[10, 45], [0.6, 105], [5, 45]]);
  hold(under.lost === 0 && under.pts > a, `and ${DRIFT_SPIN - 5} degrees held is none`, `${under.pts}`);
  const gr = combo([[10, 45], [0.3, 45, 12]]).pts;
  hold(gr === a, 'leaving the track ends a slide without taking any of it', `${gr} of ${a}`);
}
hold(combo([[60, 45]]).at[0] === COMBO_MAX, 'it stops at its top', `x${COMBO_MAX}`);
// (circles on the spot: the slide gets no further along the lap, so the combo is not kept alive by them)
{
  const sc = driftScorer(LAP);
  for (const p of first) sc.step(p.x, p.z, p.h + 45 * RAD);
  const had = sc.combo;
  for (const p of circ) sc.step(p.x, p.z, p.h + 45 * RAD);
  hold(had > 2 && sc.combo === 1, 'circles on the spot do not keep it', `x${had.toFixed(2)} to x${sc.combo}`);
}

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
  const slide = (id, opp, tin, rwd = 0, hot = 0) => {
    const world = flat({ ...(opp ? { oppLock: opp } : {}), ...(rwd ? { oppLockRwd: rwd } : {}), ...(hot ? { oppLockHot: hot, hotKw: 150 } : {}) }), car = createCar(CARS[id], { x: 0, z: 0, y: 0, yaw: 0 });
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
  const a0 = slide('m3', 0, 1.2), a1 = slide('m3', 50 * RAD, 1.2);
  hold(a0.against <= 34.5, 'without it the wheels stop at 34 degrees against a slide', a0.against.toFixed(1));
  hold(a1.against > 40 && a1.against <= 50.2, 'with it they reach up to 50', a1.against.toFixed(1));
  hold(Math.abs(a1.into - a0.into) < 1e-9 && a1.into <= 34.5, 'a key held into the turn stops where it did', `${a0.into.toFixed(2)} and ${a1.into.toFixed(2)}`);
  // (a rear-drive car's own, Martin 19 Dec 2026: "more steering lock for rwd cars for drift")
  const r1 = slide('m3', 60 * RAD, 1.2, 70 * RAD), q1 = slide('impreza', 60 * RAD, 1.2, 70 * RAD), q0 = slide('impreza', 60 * RAD, 1.2);
  hold(r1.against > 60.2 && r1.against <= 70.2 && Math.abs(r1.into - a0.into) < 1e-9, 'in Rapla (60 for all) a rear-drive car reaches up to 70, and into the turn as before', `${r1.against.toFixed(1)}, into ${r1.into.toFixed(2)}`);
  hold(Math.abs(q1.against - q0.against) < 1e-9, 'a four-wheel-drive car keeps the 60', `${q1.against.toFixed(1)} and ${q0.against.toFixed(1)}`);
  // (a powerful rear-drive car's own, Martin 20 Dec 2026: "15 more degrees of oppostie lock for higher power rwd cars")
  const h1 = slide('m3', 60 * RAD, 1.2, 70 * RAD, 85 * RAD), w1 = slide('w201', 60 * RAD, 1.2, 70 * RAD, 85 * RAD), w0 = slide('w201', 60 * RAD, 1.2, 70 * RAD);
  const f1 = slide('impreza', 60 * RAD, 1.2, 70 * RAD, 85 * RAD);
  hold(h1.against > 70.2 && h1.against <= 85.2 && Math.abs(h1.into - a0.into) < 1e-9, 'a powerful rear-drive car (the M3) reaches past 70, up to 85, and into the turn as before', `${h1.against.toFixed(1)}, into ${h1.into.toFixed(2)}`);
  hold(Math.abs(w1.against - w0.against) < 1e-9, 'the 190E keeps the 70', `${w1.against.toFixed(1)} and ${w0.against.toFixed(1)}`);
  hold(Math.abs(f1.against - q0.against) < 1e-9, 'a powerful four-wheel-drive car keeps the 60', `${f1.against.toFixed(1)}`);
  // (Rapla's wheels quicker against a wide slide, world.oppRate from world.oppFrom on: WIDE and WIDE_FROM in src/main.js. Martin, 23 Dec 2026:
  // "perhaps yes for bigger slides only? ... not add that quick of a steering as ahvenisto": the same drive with and without)
  const wide = (rate, from) => {
    const world = flat({ oppLock: 60 * RAD, oppLockRwd: 70 * RAD, oppLockHot: 85 * RAD, hotKw: 150, oppRate: rate * RAD, oppFrom: from * RAD }), car = createCar(CARS.m3, { x: 0, z: 0, y: 0, yaw: 0 });
    const way = [];
    let ph = 0, t1 = 0, over = -1, t15 = 0, t45 = 0;
    car.tyres = 'road';
    for (let i = 0; i < 60 * 14; i++) {
      const v = Math.hypot(car.vx, car.vy), al = Math.atan2(car.vy + car.a * car.yawRate, car.vx);
      if (ph === 0 && v >= 80 / 3.6) { ph = 1; t1 = i; } else if (ph === 1 && i - t1 > 72) { ph = 2; t1 = i; }
      stepCar(car, ph === 1 ? { right: 1, up: 1 } : ph === 2 ? { right: al > 0.05 ? 1 : 0, left: al < -0.05 ? 1 : 0, up: 1 } : { up: 1 }, world, 1 / 60);
      if (over < 0 && Math.abs(car.slipR || 0) > 20 * RAD) over = i;
      if (ph === 2 && car.steer * al > 0) { const s = Math.abs(car.steer); if (!t15 && s > 15 * RAD) t15 = i; if (!t45 && s > 45 * RAD) t45 = i; }
      way.push([car.x, car.z, car.yaw, car.steer]);
    }
    return { way, over, took: t15 && t45 ? (t45 - t15) / 60 : 0 };
  };
  const k0 = wide(0, 0), k1 = wide(70, 20);
  hold(k0.over > 60 && k0.way.slice(0, k0.over).every((q, i) => q.every((x, k) => x === k1.way[i][k])), 'with the quicker wheels a slide of under 20 degrees is driven the same to the last figure', `${(k0.over / 60).toFixed(1)} s of driving`);
  hold(k1.took > 0.4 && k0.took > k1.took * 1.3, 'and against a wide one they come round quicker, never over 70 degrees a second', `from 15 to 45 degrees in ${k0.took.toFixed(2)} and ${k1.took.toFixed(2)} s`);
  // a car that grips: a slalom on the wheel at 60 km/h, the same to the last figure with and without
  const grips = (opp) => {
    const world = flat(opp ? { oppLock: opp, oppLockRwd: 70 * RAD } : {}), car = createCar(CARS.w201, { x: 0, z: 0, y: 0, yaw: 0 });
    car.tyres = 'road';
    let slip = 0;
    for (let i = 0; i < 60 * 25; i++) {
      const v = Math.hypot(car.vx, car.vy);
      stepCar(car, { steer: 0.06 * Math.sin(i / 60), steerDirect: true, up: v < 60 / 3.6 ? 0.6 : 0.2 }, world, 1 / 60);
      slip = Math.max(slip, Math.abs(car.slipR || 0));
    }
    return { x: car.x, z: car.z, yaw: car.yaw, slip };
  };
  const g0 = grips(0), g1 = grips(50 * RAD);
  hold(g0.slip < 5 * RAD && Math.abs(g0.x) + Math.abs(g0.z) > 100 && g0.x === g1.x && g0.z === g1.z && g0.yaw === g1.yaw, 'a car that grips ends a slalom in the same place to the last figure', `rear slip at most ${(g0.slip / RAD).toFixed(1)} deg`);
}

console.log('4. headings edited after the lap');
{
  // the places the server keeps a heading at (worker/index.js lapPlace): every 0.28 s, between the drive's samples, the
  // heading as the car had it there (the honest drive's own, taken between the two samples either side)
  const turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  const seenOf = (xs, zs, ys) => {
    const out = [];
    for (let t = 0.05; t < (xs.length - 1) * 0.1; t += 0.28) {
      const j = Math.floor(t / 0.1), u = t / 0.1 - j;
      out.push(Math.round(t * 10), Math.round((xs[j] + (xs[j + 1] - xs[j]) * u) * 10), Math.round((zs[j] + (zs[j + 1] - zs[j]) * u) * 10), Math.round((ys[j] + turn(ys[j + 1] - ys[j]) * u) * 1000));
    }
    return out;
  };
  const judge = (name, xs, zs, ys, edited, dims) => {
    const seen = seenOf(xs, zs, ys);
    const run = (h) => { const sc = driftScorer(LAP); for (let i = 0; i < xs.length; i++) sc.step(xs[i], zs[i], h[i], dims); return { pts: sc.points, ok: seenOk(driftSeen(seen, xs, zs, h)), c: driftSeen(seen, xs, zs, h) }; };
    const a = run(ys), b = run(edited);
    hold(a.ok, `${name}: the drive as driven holds against the headings seen live`, `${a.c.miss} of ${a.c.n} off, ${a.pts} points`);
    hold(!b.ok, `${name}: with every other heading swung 0.45 rad it does not`, `${b.c.miss} of ${b.c.n} off`);
    hold(b.pts <= a.pts + 10, `${name}: and it scores no more (a sample's points at most)`, `${b.pts} against ${a.pts}`);
  };
  const g = line(1.5);
  const gx = g.map((p) => p.x), gz = g.map((p) => p.z), gy = g.map((p) => p.h);
  judge('a lap that grips', gx, gz, gy, gy.map((y, i) => y + (i % 2 ? 0.45 : 0)));
  const a = gunzipSync(readFileSync(new URL('./fixtures/drift-impreza.gz', import.meta.url))).toString().split(',').map(Number), f = a[1], n = a[3];
  const d = new Int32Array(n * f);
  for (let i = 0; i < n; i++) for (let k = 0; k < f; k++) d[i * f + k] = a[4 + i * f + k] + (i ? d[(i - 1) * f + k] : 0);
  const rx = [], rz = [], ry = [];
  for (let i = 0; i < n; i++) { rx.push(d[i * f] / 100); rz.push(d[i * f + 1] / 100); ry.push(d[i * f + 3] / 1000); }
  judge('a real drift lap', rx, rz, ry, ry.map((y, i) => y + (i % 2 ? 0.45 : 0)), dimsOf(CARS.impreza));
  const asIs = driftScorer(LAP);
  for (let i = 0; i < n; i++) asIs.step(rx[i], rz[i], ry[i], dimsOf(CARS.impreza));
  const real = asIs.points;
  const small = driftScorer(LAP);
  for (let i = 0; i < n; i++) small.step(rx[i], rz[i], ry[i] + (i % 2 ? 0.05 : 0), dimsOf(CARS.impreza));
  hold(small.points <= real * 1.02, 'a swing small enough to pass the live headings (0.05 rad) gains next to nothing', `${small.points} against ${real}`);
  // held to the drive's own line (26 Dec 2026): the real lap passes, the same moved a metre to the side or turned 7 degrees further does not,
  // nor with an eighth of it alone redrawn; and a poor line's few odd places are let be
  const live = seenOf(rx, rz, ry), near = (x, z, h, l = live) => { const c = driftSeen(l, x, z, h); return { ok: seenOk(c), said: `${c.miss} of ${c.n} off its line` }; };
  const asDriven = near(rx, rz, ry), aside = near(rx.map((x, i) => x + Math.cos(ry[i])), rz.map((z, i) => z + Math.sin(ry[i])), ry), more = near(rx, rz, ry.map((y) => y + 0.12));
  const part = near(rx, rz, ry.map((y, i) => y + (i > n * 0.4 && i < n * 0.525 ? 0.12 : 0))), odd = near(rx, rz, ry, live.map((v, i) => (i % 4 === 1 && (i >> 2) % 20 === 7 ? v + 100 : v)));
  hold(asDriven.ok, 'a real drift lap passes through the places it was seen at', asDriven.said);
  hold(!aside.ok, 'moved a metre to the side it does not', aside.said);
  hold(!more.ok, 'nor turned 7 degrees further', more.said);
  hold(!part.ok, 'nor with an eighth of the lap turned so', part.said);
  hold(odd.ok, 'one place in twenty gone astray on a poor line is let be', odd.said);
  // (a drift replay's score as it plays, spectate.js: counted from the replay's frames, it ends on the lap's own number)
  const tr = driftTrail(LAP, rx.map((x, i) => [x, rz[i], 0, ry[i]]), dimsOf(CARS.impreza));
  let up = true;
  for (let i = 1; i < tr.n; i++) if (tr.pts[i] < tr.pts[i - 1]) up = false;
  hold(tr.pts[tr.n - 1] === real && up, 'a drift replay counts its score up as it plays and ends on the lap\'s own', `${tr.pts[tr.n - 1]} against ${real}`);
  // (and the slide's own points as they build up, the live pill's +n: they grow while a slide goes on, and each slide's
  // last chain is what it added to the score since it began, spun or banked)
  let grow = true, slides = 0, match = true, from = 0;
  for (let i = 1; i < tr.n; i++) {
    if (tr.chain[i] > 0 && tr.chain[i - 1] > 0 && tr.chain[i] < tr.chain[i - 1]) grow = false;
    if (tr.chain[i - 1] === 0 && tr.chain[i] > 0) from = tr.pts[i - 1];
    if (tr.chain[i] === 0 && tr.chain[i - 1] > 0) {
      slides++;
      if (!tr.spun[i] && Math.abs(tr.pts[i - 1] - from - tr.chain[i - 1]) > 2) match = false;
    }
  }
  hold(slides > 0 && grow && match, 'a drift replay\'s slide points build up and bank what the slide scored', `${slides} slides`);
}

console.log('5. the wider ground of the blue lines');
{
  // (Martin 19 Dec 2026: a slide counts out there "a little bit ... perhaps 12 meters or so", not to the blue lines;
  // then "sorry meant 1-2m. perhaps 2m?")
  const L = raplaLimits(LAP), P = LAP.pts, N = P.length, D = [0.5, 0.5, 0.5];
  let near = 0, far = 0, nearOk = 0, farOff = 0;
  const NXs = [], NZs = [], HWs = [];
  for (let j = 0; j < N; j++) { const a = P[(j + N - 1) % N], b = P[(j + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; NXs.push(-(b[1] - a[1]) / l); NZs.push((b[0] - a[0]) / l); HWs.push(Array.isArray(LAP.hw) ? LAP.hw[j] : LAP.hw); }
  for (let i = 0; i < N; i += 2) {
    const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    const hw = Array.isArray(LAP.hw) ? LAP.hw[i] : LAP.hw;
    for (const s of [1, -1]) for (let m = 0.25; m < 30; m += 0.5) {
      const x = P[i][0] + nx * s * (hw + m), z = P[i][1] + nz * s * (hw + m);
      const base = L.least(x, z, 0, D);
      if (base >= 0 || base === -1) continue;              // (only inside the blue lines' ground, off any stretch's tarmac)
      const r = L.least(x, z, 0, D, -1, DRIFT_REACH), ni = L.last;
      let w = Infinity;                                        // (metres to the white line of the lap points it is beside; a wheel is up to 0.71 m nearer)
      for (let q = ni - 4; q <= ni + 4; q++) for (const t of [1, -1]) { const j = (q + N) % N; w = Math.min(w, Math.hypot(x - (P[j][0] + NXs[j] * t * HWs[j]), z - (P[j][1] + NZs[j] * t * HWs[j]))); }
      if (w < DRIFT_REACH - 1) { near++; if (r <= FREE) nearOk++; } else if (w > DRIFT_REACH + 1) { far++; if (r > FREE) farOff++; }
    }
  }
  hold(near > 50 && nearOk === near, `inside ${DRIFT_REACH} m of the white line it is the track for a slide`, `${nearOk} of ${near} points`);
  hold(far > 20 && farOff === far, `further out, still inside the blue lines, a slide scores nothing`, `${farOff} of ${far} points`);
}

console.log(failed ? `\n${failed} FAILED` : '\nall hold');
process.exit(failed ? 1 : 0);
