// Ahvenisto's tyre walls under cloth, which give (src/world/hml/softcovers.js, `soft` in src/cars/tyrewall.js; Martin, 26 Dec 2026: "make
// bumping into these kinds of walls soft and make them transform"). No page, some 20 seconds; the walls are the game's own, at their places.
//  - a hit: cars driven into the wall outside the corner at 1,270 m at five speeds and four angles. The faster the deeper, never through what
//    stands behind it, never stopped at once, and the wall keeps a dent until the garage;
//  - each of the six walls, met square at every other place, their ends too: no car comes out behind one;
//  - leaning on it: that corner by the quickest way found on the road, the quickest found with the walls as hard boxes, and with these (`search`
//    looks for all three anew, some minutes). No way that touches the soft wall may beat the road (Martin, the same day, of Helsinki's street
//    circuit: "review scenarios of riding the walls fro quicker corner speed").
// Run: node tools/soft-wall-test.mjs [search]
import { createServer } from 'vite';
import { readFileSync } from 'node:fs';

globalThis.location = { search: '?fin=1&city=hameenlinna', href: 'http://localhost/?fin=1&city=hameenlinna', hostname: 'localhost' };
const vite = await createServer({ configFile: false, root: new URL('..', import.meta.url).pathname, server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, logLevel: 'error' });
const load = (f) => vite.ssrLoadModule(f);
const { softCovers, backSolids } = await load('/src/world/hml/softcovers.js');
const { sheets, seenSolids } = await load('/src/world/hml/seen.js');
const RAILS = (await load('/src/world/hml/rails.js')).default;
const { createCar, stepCar } = await load('/src/cars/physics.js');
const { tickTyreWalls, mendTyreWalls } = await load('/src/cars/tyrewall.js');
const { CARS } = await load('/src/cars/specs.js');
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url))), P = LAP.pts, N = P.length, HW = LAP.hw, DT = 1 / 60;
let fails = 0;
const ok = (c, what) => { if (!c) { fails++; console.log('  FAIL', what); } return c; };
const at = (i) => ((i % N) + N) % N;

// a flat world with the rails, and the covered walls soft, as the hard boxes they were, or not there; the tarmac between the lap's edges
const railBoxes = RAILS.runs.flatMap(({ pts, kind }) => pts.slice(1).map((b, k) => { const a = pts[k]; return { x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.05, hz: kind === 'wall' ? 0.14 : 0.1 }; }));
function worldOf(kind) {
  const C = 8, grid = new Map(), cells = (b, r, f) => { for (let q = Math.floor((b.x - r) / C); q <= Math.floor((b.x + r) / C); q++) for (let e = Math.floor((b.z - r) / C); e <= Math.floor((b.z + r) / C); e++) f(q * 65536 + e); };
  const W = { meta: { riverLevel: -10 }, wheelGround: true, waterLevelAt: () => -100, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt: () => 0, floorAt: () => 0, kerbAt: () => 0,
    surfaceAt: (x, z) => { let bd = 1e9, bi = 0; for (const i of near.get(Math.round(x / 20) * 4096 + Math.round(z / 20)) || []) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bd < (HW[bi] + 0.6) ** 2 ? 1 : 2; },
    solidsNear(x, z, reach, out) { out.length = 0; const seen = new Set(); cells({ x, z }, reach, (k) => { for (const b of grid.get(k) || []) if (!seen.has(b)) { seen.add(b); if (Math.abs(b.x - x) <= reach + b.hx + b.hz && Math.abs(b.z - z) <= reach + b.hx + b.hz) out.push(b); } }); return out; } };
  const covers = kind === 'soft' ? softCovers(W) : null, list = railBoxes.concat(kind === 'soft' ? backSolids() : kind === 'hard' ? seenSolids().filter((b) => b.cover) : []).map((b) => ({ ...b }));
  for (const b of list) cells(b, Math.hypot(b.hx, b.hz), (k) => { if (!grid.has(k)) grid.set(k, []); grid.get(k).push(b); });
  return Object.assign(W, { covers, kind });
}
const near = new Map(); P.forEach((p, i) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const k = (Math.round(p[0] / 20) + a) * 4096 + Math.round(p[1] / 20) + b; if (!near.has(k)) near.set(k, []); near.get(k).push(i); } });
const soft = worldOf('soft'), hard = worldOf('hard'), walls = soft.covers.walls;
const dent = (W) => { let m = 0; for (let i = 0; i < W.n; i++) m = Math.max(m, Math.hypot(W.dx[i], W.dz[i])); return m; };

// how far (x, z) is behind wall n's middle line (its cloth stands 0.42 before it); past its ends not at all
function behind(n, x, z) {
  const { W: T, count } = walls[n]; let bd = 1e9, k = 0;
  for (let i = 0; i < count; i++) { const d = (T.rx[i] - x) ** 2 + (T.rz[i] - z) ** 2; if (d < bd) { bd = d; k = i; } }
  const u = (x - T.rx[k]) * -T.bz[k] + (z - T.rz[k]) * T.bx[k];
  return Math.abs(u) > 0.4 ? -9 : (x - T.rx[k]) * T.bx[k] + (z - T.rz[k]) * T.bz[k];
}

// a car into wall n at point k, `angle` off the wall's line, its nose 0.3 m from the cloth; on: metres past the point along the line
function hit(W, spec, n, k, kmh, angle, on = 0) {
  const { W: T } = walls[n], bx = T.bx[k], bz = T.bz[k], tx = -bz, tz = bx, a = angle * Math.PI / 180, dx = bx * Math.sin(a) + tx * Math.cos(a), dz = bz * Math.sin(a) + tz * Math.cos(a);
  const car = createCar(spec, { x: 0, z: 0, yaw: Math.atan2(dx, -dz), y: 0 }), far = 0.42 + 0.3 + Math.sin(a) * car.halfLen + Math.cos(a) * car.halfWid;
  car.crashDice = 0.3;
  car.x = T.rx[k] + tx * on - bx * far - tx * Math.cos(a) * car.halfLen; car.z = T.rz[k] + tz * on - bz * far - tz * Math.cos(a) * car.halfLen; car.vx = kmh / 3.6;
  let deep = -9, jolt = 0, most = 0, lean = 0, up = 0, v = car.vx, turn = 0; const yaw = car.yaw;
  for (let t = 0; t < 3; t += DT) {
    stepCar(car, { up: 0, down: angle >= 30 && t > 0.25 && car.vx > 0.5 ? 0.5 : 0 }, W, DT); tickTyreWalls(W, car, DT);
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
    for (const [p, q] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) deep = Math.max(deep, behind(n, car.x + fx * p * car.halfLen - fz * q * car.halfWid, car.z + fz * p * car.halfLen + fx * q * car.halfWid) + 0.42);
    const w = Math.hypot(car.vx, car.vy); jolt = Math.max(jolt, (v - w) / DT); v = w;
    if (W.covers) most = Math.max(most, dent(T)); lean = Math.max(lean, Math.abs(car.pitch), Math.abs(car.roll)); up = Math.max(up, car.y); turn = Math.max(turn, Math.abs(car.yaw - yaw));
    if (!Number.isFinite(car.x + car.yaw + car.pitch)) { ok(false, 'not a number'); break; }
  }
  // (the car gone, the wall comes back by a quarter and stays)
  const gone = behind(n, car.x, car.z), end = v * 3.6; car.x += 500;
  for (let t = 0; t < 4 && W.covers; t += DT) tickTyreWalls(W, car, DT);
  const left = dent(T), awake = T.wake.length;
  mendTyreWalls(soft);
  return { deep, jolt, most, left, end, lean: lean * 57.3, up, turn: turn * 57.3, awake, mended: dent(T) === 0, back: gone };
}
if (process.argv[2] === 'trace') {
  const [kmh, angle, id = 'm3'] = process.argv.slice(3), spec = CARS[id], T = walls[1].W, k = 20;
  for (const W of [soft, hard]) {
    const k0 = k, bx = T.bx[k0], bz = T.bz[k0], tx = -bz, tz = bx, a = angle * Math.PI / 180, dx = bx * Math.sin(a) + tx * Math.cos(a), dz = bz * Math.sin(a) + tz * Math.cos(a);
    const car = createCar(spec, { x: 0, z: 0, yaw: Math.atan2(dx, -dz), y: 0 }), far = 0.72 + Math.sin(a) * car.halfLen + Math.cos(a) * car.halfWid; car.crashDice = 0.3;
    car.x = T.rx[k0] - bx * far - tx * Math.cos(a) * car.halfLen; car.z = T.rz[k0] - bz * far - tz * Math.cos(a) * car.halfLen; car.vx = kmh / 3.6;
    const y0 = Math.atan2(tx, -tz);
    for (let t = 0; t < 1.6; t += DT) { stepCar(car, { up: 0.3 }, W, DT); tickTyreWalls(W, car, DT); if (Math.round(t / DT) % 4 === 0) { let n = 0; for (let i = 0; i < T.n; i++) if (T.held[i]) n++; console.log(t.toFixed(2), 'v', (Math.hypot(car.vx, car.vy) * 3.6).toFixed(0), 'into the wall by', ((car.yaw - y0) * 57.3).toFixed(1), 'deg, slides', (Math.atan2(car.vy, car.vx) * 57.3).toFixed(1), 'yaw', (car.yawRate * 57.3).toFixed(0), 'dent', dent(T).toFixed(2), 'points', n); } }
    mendTyreWalls(soft); console.log();
  }
  process.exit(0);
}
const show = (h) => `ends ${h.end.toFixed(0).padStart(3)} km/h | ${(h.deep * 100).toFixed(0).padStart(3)} cm in, pushed ${(h.most * 100).toFixed(0).padStart(2)}, stays ${(h.left * 100).toFixed(0).padStart(2)} | ${(h.jolt / 9.81).toFixed(1).padStart(5)} g at most | leans ${h.lean.toFixed(1).padStart(4)}, turned ${h.turn.toFixed(0).padStart(3)} deg`;

if (process.argv[2] !== 'search') for (const id of ['w201', 'murcielago', 'enyaq']) {
  const spec = CARS[id], k = walls[4].count >> 1; let last = 0;
  console.log(`\n${id} into the wall at 1,280 m (and the hard one)`);
  for (const kmh of [10, 25, 50, 90, 150]) for (const angle of [90, 45, 20, 6]) {
    const h = hit(soft, spec, 4, k, kmh, angle), o = hit(hard, spec, 4, k, kmh, angle), into = kmh / 3.6 * Math.sin(angle * Math.PI / 180);
    console.log(`${String(kmh).padStart(4)} km/h at ${String(angle).padStart(2)} deg: ${show(h)}   (${o.end.toFixed(0)} km/h, ${(o.jolt / 9.81).toFixed(1)} g, turned ${o.turn.toFixed(0)})`);
    ok(h.deep < 1.05, 'too far in'); ok(h.mended, 'the garage puts it back'); ok(h.awake === 0, 'comes to rest');
    if (into > 1.5) ok(h.left > 0.6 * h.most && h.left < 0.95 * h.most, 'keeps a dent');
    if (into > 1.5) ok(h.jolt < o.jolt * (kmh > 100 ? 1 : 0.55), 'half as hard as the hard one');
    if (angle === 90) { ok(h.most >= last - 0.02, 'the faster the deeper'); last = h.most; }
  }
}
if (process.argv[2] !== 'search') {
  console.log('\nevery wall, square on at 120 km/h, every other point; its ends');
  for (const { n, W: T, count } of walls) {
    let deep = 0, worst = -9, ends = [], along = [];
    for (let k = 0; k < count; k += 2) { const h = hit(soft, CARS.m3, n, k, 120, 90); deep = Math.max(deep, h.deep); worst = Math.max(worst, h.back); }
    ok(worst < 0, `wall ${n}: a car came out behind it`); ok(deep < 1.12, `wall ${n}: ${deep.toFixed(2)} m in`);
    for (const [k, on] of [[0, 0.4], [0, 1.1], [count - 1, -0.4], [count - 1, -1.1]]) { const h = hit(soft, CARS.m3, n, k, 70, 90, on); ends.push(`${h.back.toFixed(1)} m, ${h.end.toFixed(0)} km/h, ${(h.jolt / 9.81).toFixed(1)} g`); ok(h.mended && h.awake === 0, `wall ${n}: its end`); }
    // (and along the line into its end, from 4 m before it)
    for (const [k, dir] of [[0, 1], [count - 1, -1]]) for (const off of [-0.6, 0, 0.6]) {
      const bx = T.bx[k], bz = T.bz[k], tx = -bz * dir, tz = bx * dir, car = createCar(CARS.m3, { x: T.rx[k] - tx * 6 + bx * off, z: T.rz[k] - tz * 6 + bz * off, yaw: Math.atan2(tx, -tz), y: 0 }); car.vx = 50 / 3.6; car.crashDice = 0.3;
      let jolt = 0, v = car.vx, most = 0; for (let t = 0; t < 3; t += DT) { stepCar(car, { up: 0 }, soft, DT); tickTyreWalls(soft, car, DT); const w = Math.hypot(car.vx, car.vy); jolt = Math.max(jolt, (v - w) / DT); v = w; most = Math.max(most, dent(T)); }
      along.push(`${((car.x - T.rx[k]) * tx + (car.z - T.rz[k]) * tz + car.halfLen).toFixed(1)} m, ${(v * 3.6).toFixed(0)} km/h, ${(jolt / 9.81).toFixed(0)} g`); mendTyreWalls(soft);
    }
    console.log(`wall ${n}: ${T.n} points, ${(deep * 100).toFixed(0)} cm in at most, room ${Math.min(...T.room).toFixed(2)} to ${Math.max(...T.room).toFixed(2)} m | at its ends: ${ends.join(' / ')} | along into them: ${along.join(' / ')}`);
  }
}

const gapTo = (n, car) => { const { W: T, count } = walls[n]; let b = 1e9; for (let i = 0; i < count; i += 2) b = Math.min(b, (T.rx[i] - car.x) ** 2 + (T.rz[i] - car.z) ** 2); return Math.sqrt(b); };
// ---- the corner driven by a plan (as tools/thunder-limits-test.mjs): 12 places across the road (a share of its half, right +), 12 speeds (x 40 m/s), how far it
// looks ahead, how hard it steers. Seconds from point I0 to I1, and 80 m more at the speed it comes out with
const M = LAP.length / N, wrap = (d) => Math.atan2(Math.sin(d), Math.cos(d));
const right = (i) => { const a = P[at(i - 2)], b = P[at(i + 2)], dx = b[0] - a[0], dz = b[1] - a[1], m = Math.hypot(dx, dz); return [-dz / m, dx / m]; };
// [from m, to m, the speed there m/s, its wall, the wall's side (right +)]
const CORNERS = [[640, 810, 33, 1, 1], [900, 1070, 36, 2, -1], [1120, 1345, 33, 4, 1]];
function corner(W, [m0, m1, v0, wall, side], x) {
  const I0 = Math.round(m0 / M), I1 = Math.round(m1 / M);
  const K = 12, la = Math.max(0.12, Math.min(1.2, 0.4 + x[24] * 0.3)), ks = Math.max(0.6, 2 + x[25]), n = P[at(I0 + 2)], p = P[I0], yaw = Math.atan2(n[0] - p[0], -(n[1] - p[1])), r = right(I0), X = p[0] + r[0] * x[0] * (HW[I0] - 1), Z = p[1] + r[1] * x[0] * (HW[I0] - 1);
  const car = createCar(CARS.m3, { x: X, z: Z, yaw, y: 0.02 }); car.crashDice = 0.3;
  const hold = () => { car.x = X; car.z = Z; car.yaw = yaw; car.vx = v0; car.vy = car.yawRate = 0; }; hold(); car.gear = Math.max(1, Math.min(4, Math.round(v0 / 11)));
  for (let k = 0; k < 40; k++) { stepCar(car, { up: 0.6 }, W, DT); hold(); }
  const knot = (o, s) => { const u = Math.max(0, Math.min(K - 1.001, ((s - I0) / (I1 - I0)) * (K - 1))), i = Math.floor(u), f = u - i, e = f * f * (3 - 2 * f); return x[o + i] + (x[o + i + 1] - x[o + i]) * e; };
  let i = I0, t = 0, hits = 0, out = 9;
  // (hits: steps in which it touched anything; out: how near its middle came to the wall's line)
  const done = (s) => { if (W.covers) mendTyreWalls(W); return { t: s, hits, out, end: car.vx * 3.6 }; };
  while (t < 30) {
    const v = Math.max(3, car.vx), a = i + 1.5 + (v * la) / M, j = Math.floor(a), f = a - j, [nx, nz] = right(j), y = knot(0, a) * (HW[at(j)] - car.halfWid - 0.05), A = P[at(j)], B = P[at(j + 1)];
    const e = wrap(Math.atan2(A[0] + (B[0] - A[0]) * f + nx * y - car.x, -(A[1] + (B[1] - A[1]) * f + nz * y - car.z)) - car.yaw), want = Math.max(4, knot(K, i) * 40), down = Math.max(0, Math.min(1, (car.vx - want - 0.3) * 0.5));
    car.hit = 0; car.softAt = -9; stepCar(car, { steer: Math.max(-1, Math.min(1, e * ks)), down, up: down > 0 ? 0 : Math.max(0, Math.min(1, (want - car.vx) * 0.6 + 0.2)) }, W, DT); t += DT;
    if (W.covers) tickTyreWalls(W, car, DT);
    if (car.hit > 0.02) hits++;
    if (W.kind !== 'open') out = Math.min(out, gapTo(wall, car));
    let b = Infinity, q = i; for (let m = Math.floor(i) - 3; m <= i + 8; m++) { const d = Math.hypot(car.x - P[at(m)][0], car.z - P[at(m)][1]); if (d < b) { b = d; q = m; } }
    { const c = P[at(q)], d = P[at(q + 1)], dx = d[0] - c[0], dz = d[1] - c[1]; i = q + Math.max(-0.5, Math.min(0.5, ((car.x - c[0]) * dx + (car.z - c[1]) * dz) / (dx * dx + dz * dz))); }
    if (i >= I1) return done(t + 80 / Math.max(1, car.vx));
    if (car.crash || (t > 3 && car.vx < 1.5)) break;
  }
  return done(99);
}
// each corner's quickest ways as `search` found them: on the road, along the wall as a hard box, along the soft one
const PLANS = [
  [[0.568, -0.159, 0.169, -0.43, -0.73, -1.245, -0.643, 0.506, -0.618, -0.751, -0.422, -0.755, 1.291, 0.489, 0.656, 0.615, 0.679, 0.607, 0.958, 0.954, 0.794, 0.933, 0.912, 1.091, 0.101, 0.375],
    [0.467, 1.277, -0.256, -1.533, 0.796, -0.531, 0.879, 1.74, 1.6, 2.304, 1.755, 1.794, 0.957, 0.814, 1.052, 0.981, 1.024, 0.99, 0.978, 0.879, 0.797, 0.801, 0.984, 1.095, 1.022, 0.116],
    [0.734, -1.299, -0.879, 1.026, 0.821, -0.47, 0.975, 0.665, 1.015, 0.752, 1.278, -0.71, 0.798, 0.99, 1.004, 1.127, 0.903, 0.791, 0.714, 0.747, 0.876, 0.743, 1.023, 0.85, -0.003, 0.576]],
  [[-1.202, 0.718, -0.943, -0.91, 0.438, 0.575, 0.297, 1.161, -0.572, 0.439, -0.941, 0.666, 0.962, 1.203, 1.033, 1.249, 1.12, 1.144, 1.341, 1.07, 0.973, 0.978, 0.796, 1.079, 0.151, 0.718],
    [-1.232, -1.337, -0.234, -0.683, 0.542, -0.779, 1.595, -1.769, -1.582, -0.879, 0.533, 0.625, 1.113, 1.247, 1.142, 1.179, 1.322, 1.123, 1.208, 0.921, 0.852, 1.017, 1.498, 0.785, 0.352, -0.368],
    [-1.044, 0.055, -0.792, -0.802, -1.008, 1.021, -0.367, -1.043, -0.775, -0.031, 0.114, -0.653, 0.931, 1.02, 1.073, 1.117, 1.095, 1.156, 1.129, 0.745, 0.93, 1.089, 1.001, 0.808, 0.649, 0.166]],
];
if (process.argv[2] !== 'search') {
  console.log('\nleaning on the wall round a bend, the M3');
  const open = worldOf('open');
  for (const [i, [road, box, cloth]] of PLANS.entries()) {
    const Q = CORNERS[i], a = corner(open, Q, road), b = corner(hard, Q, box), c = corner(soft, Q, box), d = corner(soft, Q, cloth);
    console.log(`${Q[0]} to ${Q[1]} m: the road ${a.t.toFixed(2)} s, along the hard wall ${b.t.toFixed(2)}, the same way along the soft one ${c.t > 90 ? 'stopped' : c.t.toFixed(2)}, the best way along it ${d.t.toFixed(2)}`);
    ok(a.t < 90 && d.t < 90 && c.t > a.t + 0.1 && d.t > a.t + 0.1, `${Q[0]} m: leaning on the soft wall is slower than the road`);
  }
}
if (process.argv[2] === 'search') {
  // (a plain search: many starts, the better ones changed a little at a time; `lean`: only ways that touch the wall count)
  let seed = +(process.argv[3] || 7); const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
  const open = worldOf('open'), Q = CORNERS[+(process.argv[4] || 2)], side = Q[4];
  const look = (W, lean) => {
    const cost = (x) => { const r = corner(W, Q, x); return lean && r.out > 1.6 ? 60 + r.out : r.t; };
    let pool = [];
    for (let k = 0; k < 400; k++) { const wide = lean ? 0.8 + rnd() * 1.2 : 1, x = Array.from({ length: 26 }, (_, i) => (i < 12 ? rnd() * 2 - 1 : i < 24 ? 0.45 + rnd() * 0.6 : gauss() * 0.4)); if (lean) { const a = 3 + Math.floor(rnd() * 5); for (let i = a; i < a + 2 + rnd() * 4 && i < 12; i++) x[i] = side * wide; } pool.push([cost(x), x]); }
    pool.sort((a, b) => a[0] - b[0]); pool = pool.slice(0, 12);
    for (let g = 0, w = 0.25; g < 220; g++, w *= 0.985) { const next = pool.slice(); for (const [, x] of pool) { const y = x.slice(), many = rnd() < 0.5; for (let i = 0; i < 26; i++) if (many || rnd() < 0.2) y[i] += gauss() * w * (i < 12 ? 0.6 : 0.3); next.push([cost(y), y]); } const a = pool[Math.floor(rnd() * 12)][1], b = pool[Math.floor(rnd() * 12)][1], z = a.map((q, i) => (rnd() < 0.5 ? q : b[i])); next.push([cost(z), z]); next.sort((p, q) => p[0] - q[0]); pool = next.slice(0, 12); }
    return pool[0];
  };
  for (const [name, W, lean] of [['road', open, false], ['hard', hard, true], ['soft', soft, true]]) { const [t, x] = look(W, lean), r = corner(W, Q, x); console.log(`${name} ${Q[0]} to ${Q[1]} m: ${t.toFixed(3)} s, ${r.hits} touches, ${r.out.toFixed(2)} m from the wall's middle, ends ${r.end.toFixed(0)} km/h\n  [${x.map((q) => +q.toFixed(6)).join(', ')}],`); }
}
console.log(fails ? `\n${fails} FAILED` : '\nall passed');
await vite.close();
process.exit(fails ? 1 : 0);
