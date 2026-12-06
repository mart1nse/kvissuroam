// Porsche 911 GT3 (992.1) vs GT3 RS (992) round Audru, on the game's own physics (Martin 6 Dec 2026: "model them both
// in the audru ring. whats the difference? also compare with the current fastest car"). Test specs only: not in the
// garage. Laps by tools/car-pace.mjs's lap simulation along a racing line found inside Audru's lap corridor.
//   node tools/gt3-audru.mjs [cars=gt3,gt3rs,rocket,...] [all=1]
import { readFileSync } from 'node:fs';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
import { measure, lapTime } from './car-pace.mjs';

const here = (p) => new URL(p, import.meta.url);
const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const G = 9.81;
const kgAt = (kg, kmh) => (kg * G) / (kmh / 3.6) ** 2;      // downforce kg at a speed -> N per (m/s)^2

const base = {
  tyreWidth: [0.255, 0.315], bodyLean: 0.6, year: 2021, wheelbase: 2.457, track: 1.58, cgFront: 0.61, cgHeight: 0.45,
  drive: 'rwd', tc: 1, tcSlip: 2, reverse: 3.42, efficiency: 0.88, shiftTime: 0.1, limiter: null, abs: 0.2,
  gears: [3.75, 2.38, 1.72, 1.34, 1.11, 0.96, 0.84],
};
const eng = { type: 'ice', idle: 900, redline: 9000, shiftRpm: 8900, brakeDown: 0.86, pulses: 3, revDrop: 6000, revCut: 0.04, revCutDrop: 400, stallRpm: 4200, rollStallRpm: 5600, converterGain: 1.6 };
export const TEST = {
  // Porsche press data (911 GT3 992 PDK, 2021): 375 kW @ 8400, 470 Nm @ 6100, 9000 rpm, gears above on 4.19, DIN 1435 kg,
  // cd 0.34, cd x A 0.71, 255/35 ZR20 + 315/30 ZR21, 0-100 3.4 s, top 318
  gt3: {
    ...base, id: 'gt3', name: 'Porsche 911 GT3 (992.1, PDK)', short: 'GT3', tag: 'GT3',
    mass: 1435 + 75, wheelRadius: 0.361, cdA: 0.71, grip: 1.24, finalDrive: 4.19,
    aeroDown: kgAt(230, 200),       // ESTIMATE: Porsche gives only "+50 % on the 991.2" in the factory wing setting
    engine: { ...eng, torque: [[900, 300], [2000, 340], [3000, 380], [4000, 412], [5000, 442], [6100, 470], [7000, 462], [8000, 441], [8400, 426], [9000, 396], [9400, 300]] },
    ref: { zeroTo100: 3.4, top: 318, powerKw: 375 },
  },
  // Porsche technical data (911 GT3 RS 992, MY 2023): 386 kW @ 8500, 465 Nm @ 6300, 9000 rpm, same gears on 4.27,
  // DIN 1450 kg, cd 0.39, cd x A 0.862, 275/35 ZR20 + 335/30 ZR21, 409 kg downforce at 200 km/h, 860 at 285, top 296
  gt3rs: {
    ...base, id: 'gt3rs', name: 'Porsche 911 GT3 RS (992, PDK)', short: 'GT3 RS', tag: 'GT3 RS', year: 2023,
    tyreWidth: [0.275, 0.335], track: 1.606, cgFront: 0.60,
    mass: 1450 + 75, wheelRadius: 0.367, cdA: 0.862, grip: 1.26, finalDrive: 4.27,
    aeroDown: kgAt(860, 285),
    engine: { ...eng, torque: [[900, 300], [2000, 335], [3000, 375], [4000, 405], [5000, 436], [6300, 465], [7000, 461], [8000, 446], [8500, 434], [9000, 405], [9400, 300]] },
    ref: { zeroTo100: 3.2, top: 296, powerKw: 386 },
  },
};
const variants = {
  'gt3rs-noaero': { ...TEST.gt3rs, id: 'gt3rs-noaero', aeroDown: 0 },
  'gt3-noaero': { ...TEST.gt3, id: 'gt3-noaero', aeroDown: 0 },
  'gt3rs-gt3grip': { ...TEST.gt3rs, id: 'gt3rs-gt3grip', grip: TEST.gt3.grip },
};
const ALL = { ...CARS, ...TEST, ...variants };

// ---- the line: Audru's centre line (src/race/audru.json, 2 m points, half widths) bent into a racing line inside the
// corridor (each side 1.2 m in from the edge: half the car and a little), by smoothing its curvature (minimum-curvature)
const LAP = JSON.parse(readFileSync(here('../src/race/audru.json')));
function racingLine() {
  const C = LAP.pts, n = C.length, W = LAP.hw.map((h) => Math.max(0, h - 1.2));
  const N = C.map((_, i) => { const a = C[(i - 1 + n) % n], b = C[(i + 1) % n]; const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [-dz / l, dx / l]; });
  const e = new Float64Array(n), P = C.map((c) => [c[0], c[1]]);
  const put = (i) => { P[i][0] = C[i][0] + e[i] * N[i][0]; P[i][1] = C[i][1] + e[i] * N[i][1]; };
  for (let it = 0; it < 6000; it++) {
    for (let i = 0; i < n; i++) {
      const m2 = P[(i - 2 + n) % n], m1 = P[(i - 1 + n) % n], p1 = P[(i + 1) % n], p2 = P[(i + 2) % n];
      // (the point that zeroes the second difference's squares here: (4 (p-1 + p+1) - (p-2 + p+2)) / 6)
      const tx = (4 * (m1[0] + p1[0]) - (m2[0] + p2[0])) / 6, tz = (4 * (m1[1] + p1[1]) - (m2[1] + p2[1])) / 6;
      e[i] = Math.max(-W[i], Math.min(W[i], (tx - C[i][0]) * N[i][0] + (tz - C[i][1]) * N[i][1]));
      put(i);
    }
  }
  return P;
}
// heights from the map's coarse grid (32 m): Audru is nearly flat, this only gives the grades their sign
function heights(P) {
  const meta = JSON.parse(readFileSync(here('../public/data/prn/meta.json')));
  const buf = readFileSync(here('../public/data/prn/coarse.bin'));
  const Cw = new Uint16Array(buf.buffer, buf.byteOffset, buf.byteLength / 2), co = meta.coarse, hs = meta.height.scale, ho = meta.height.offset;
  return P.map(([x, z]) => {
    let fx = (x - co.x0) / co.res, fz = (z - co.z0) / co.res; const c = Math.floor(fx), r = Math.floor(fz); fx -= c; fz -= r;
    const i = r * co.nx + c, a = Cw[i], b = Cw[i + 1], d = Cw[i + co.nx], f = Cw[i + co.nx + 1];
    return [x, z, ((a * (1 - fx) + b * fx) * (1 - fz) + (d * (1 - fx) + f * fx) * fz) * hs + ho];
  });
}
// every metre
function resample(P) {
  const out = [], n = P.length; let carry = 0;
  for (let i = 0; i < n; i++) {
    const a = P[i], b = P[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    let s = carry;
    while (s < L) { const f = s / L; out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]); s += 1; }
    carry = s - L;
  }
  return out;
}

// ---- straight-line figures: floored from a standstill (perf-test.mjs's way), and the drag strip's way (revs, clutch
// dropped, shifted at the limiter), best of a sweep of launch revs
const flat = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
function straight(spec) {
  const car = createCar(spec, { x: 0, z: 0, yaw: 0 }), dt = 1 / 120;
  let t = 0, t100 = null, t200 = null, d400 = null, v400 = 0, top = 0, dist = 0;
  while (t < 150) {
    stepCar(car, { up: 1 }, flat, dt); t += dt; dist += car.vx * dt;
    const v = speedKmh(car);
    if (t100 === null && v >= 100) t100 = t;
    if (t200 === null && v >= 200) t200 = t;
    if (d400 === null && dist >= 402.336) { d400 = t; v400 = v; }
    top = Math.max(top, v);
  }
  return { t100, t200, d400, v400, top };
}

function main() {
  const line = resample(heights(racingLine()));
  const T = { name: 'audru', P: line, closed: true, start: 0, finish: line.length, surf: () => 1, tyres: 'road', record: 0 };
  T.surfAt = () => 0;
  // where the time goes: the lap cut into stretches by the speed the line allows there (bends vs straights)
  const ids = arg('all') ? Object.keys(ALL).filter((k) => !['bus'].includes(k)) : arg('cars', 'gt3,gt3rs,gt3-noaero,gt3rs-noaero,gt3rs-gt3grip,rocket,cgt,lfa,focus,f40').split(',');
  console.log(`Audru racing line ${line.length} m (centre line ${LAP.length} m)`);
  const rows = [];
  for (const id of ids) {
    const spec = { ...ALL[id] };
    const m = measure({ ...spec }, 1, 'road');
    if (arg('steady')) m.grip = steadyGrip(spec);
    const r = lapTime(T, [m]);
    const s = straight(spec);
    const g = m.grip.map((o) => `${(o.v * 3.6).toFixed(0)}:${o.g.toFixed(2)}`).join(' ');
    rows.push({ id, ...r, ...s, m });
    console.log(`${id.padEnd(14)} lap ${r.time.toFixed(2)} s  avg ${r.avg.toFixed(0)}  vmax ${r.top.toFixed(0)} | 0-100 ${s.t100?.toFixed(2)} 0-200 ${s.t200?.toFixed(2)} 400m ${s.d400?.toFixed(2)} @ ${s.v400.toFixed(0)} top ${s.top.toFixed(0)} | grip ${g} | brake@100 ${(m.brake[27] / G).toFixed(2)} g @200 ${((m.brake[55] || 0) / G).toFixed(2)} g`);
  }
  return { T, rows };
}
if (process.argv[1]?.endsWith("gt3-audru.mjs") && !arg("split")) main();
export { main, ALL };
export const track = () => { const line = resample(heights(racingLine())); return { name: 'audru', P: line, closed: true, start: 0, finish: line.length, surf: () => 1, tyres: 'road', record: 0, surfAt: () => 0 }; };
// the sideways g a car holds in a steady bend at each speed, the wheel held still (0.7, 0.85 or full) and the speed held
// by the throttle: what the physics gives a driver who does not wobble (car-pace's robot loses the line at speed and reads less)
export function steadyGrip(spec, speeds = [40, 60, 80, 100, 130, 160, 190, 220]) {
  const out = [];
  for (const kmh of speeds) {
    let best = 0; const vt = kmh / 3.6;
    for (const steer of [0.7, 0.85, 1]) {
      const car = createCar({ ...spec }, { x: 0, z: 0, yaw: 0 }), dt = 1 / 120;
      let n = 0; while (car.vx < vt && n++ < 20000) stepCar(car, { up: 1 }, flat, dt);
      if (car.vx < vt) break;
      let acc = 0, k = 0;
      for (let t = 0; t < 5; t += dt) { stepCar(car, { up: Math.max(0, Math.min(1, (vt - car.vx) * 1.5 + 0.2)), steer }, flat, dt); if (t > 3.5) { acc += car.vx * car.yawRate; k++; } }
      if (Math.abs(car.vx - vt) < 2) best = Math.max(best, Math.abs(acc / k) / G);
    }
    if (best) out.push({ R: 0, v: vt, g: best });
  }
  return out;
}

// with `split=a,b`: where b gains or loses on a, metre by metre round the flying lap, by what a is doing there
export function split(T, a, b) {
  const run = (id) => { const m = measure({ ...ALL[id] }, 1, 'road'); if (arg('steady')) m.grip = steadyGrip(ALL[id]); return lapTime(T, [m]); };
  const A = run(a), B = run(b), n = A.n, out = { brake: [0, 0, 0], corner: [0, 0, 0], throttle: [0, 0, 0] };
  const sum = { corner: 0, brake: 0, throttle: 0 };
  for (let j = n; j < 2 * n; j++) {
    const ta = A.ds[j] / ((A.v[j] + A.v[j + 1]) / 2), tb = B.ds[j] / ((B.v[j] + B.v[j + 1]) / 2);
    // (a's phase: at its bend limit, braking, or on the power)
    const ph = A.v[j] >= A.vc[j] - 0.3 ? 'corner' : A.v[j + 1] < A.v[j] ? 'brake' : 'throttle';
    out[ph][0] += A.ds[j]; out[ph][1] += ta; out[ph][2] += tb - ta;
  }
  return { A: A.time, B: B.time, out };
}
if (process.argv[1]?.endsWith('gt3-audru.mjs') && arg('split')) {
  const line = resample(heights(racingLine()));
  const T = { name: 'audru', P: line, closed: true, start: 0, finish: line.length, surf: () => 1, tyres: 'road', record: 0, surfAt: () => 0 };
  const [a, b] = arg('split').split(',');
  const r = split(T, a, b);
  console.log(`${a} ${r.A.toFixed(2)} vs ${b} ${r.B.toFixed(2)}`);
  for (const [k, [m, t, d]] of Object.entries(r.out)) console.log(`  ${k.padEnd(9)} ${m.toFixed(0)} m, ${t.toFixed(2)} s of ${a}'s lap, ${b} ${d >= 0 ? '+' : ''}${d.toFixed(2)} s`);
}
