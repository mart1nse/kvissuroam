// Ahvenisto's tyre walls under cloth, which give (src/world/hml/softcovers.js, `soft` in src/cars/tyrewall.js; Martin, 26 Dec 2026: "make
// bumping into these kinds of walls soft and make them transform"). No page, some 10 seconds; the walls are the game's own, at their places.
//  - a hit: cars driven into the wall outside the corner at 1,270 m at five speeds and four angles. The faster the deeper, never through what
//    stands behind it, never stopped at once, and the wall keeps a dent until the garage;
//  - each of the walls, met square at every other place, their ends too: no car comes out behind one;
//  - leaning on it: the four corners that have them, each by the quickest way found on the road, the quickest along the walls as hard boxes, and along
//    these (`search <seed> <corner 0 to 3> [car]` looks for all three ways anew, some 5 minutes; its lists go into PLANS). No way that touches the soft wall may
//    beat the road; at the first corner the ground out to the wall is free, so there the road's way is any that touches nothing (Martin, the same day, of Helsinki's street circuit: "review scenarios of riding the walls fro quicker corner speed").
// Run: node tools/soft-wall-test.mjs [search]
import { createServer } from 'vite';
import { readFileSync } from 'node:fs';

globalThis.location = { search: '?fin=1&city=hameenlinna', href: 'http://localhost/?fin=1&city=hameenlinna', hostname: 'localhost' };
const vite = await createServer({ configFile: false, root: new URL('..', import.meta.url).pathname, server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, logLevel: 'error' });
const load = (f) => vite.ssrLoadModule(f);
const { softCovers, backSolids } = await load('/src/world/hml/softcovers.js');
const { sheets, seenSolids, SCRUB, SCRUB_LIGHT, scrubAt, tailAt, railSnags } = await load('/src/world/hml/seen.js');
const RAILS = (await load('/src/world/hml/rails.js')).default;
const { createCar, stepCar } = await load('/src/cars/physics.js');
const { tickTyreWalls, mendTyreWalls } = await load('/src/cars/tyrewall.js');
const { CARS } = await load('/src/cars/specs.js');
const { addSnags, snagsAlong } = await load('/src/cars/snag.js');
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url))), P = LAP.pts, N = P.length, HW = LAP.hw, DT = 1 / 60;
let fails = 0;
const ok = (c, what) => { if (!c) { fails++; console.log('  FAIL', what); } return c; };
const at = (i) => ((i % N) + N) % N;

// outside the first corner it is tarmac to the walls' foot (metres left of the lap's middle), and all of it free ground (src/race/ahvrelax.js)
const RUN_OFF = [[190, 6.5], [200, 8], [214, 15], [234, 16], [250, 12.5], [350, 12.5]], STEP = LAP.length / N;
function runOff(x, z, i) {
  const m = i * STEP, k = RUN_OFF.findIndex((q) => q[0] > m); if (k < 1) return false;
  const [m0, a] = RUN_OFF[k - 1], [m1, b] = RUN_OFF[k], p = P[at(i - 2)], q = P[at(i + 2)], dx = q[0] - p[0], dz = q[1] - p[1];
  const u = ((x - P[i][0]) * dz - (z - P[i][1]) * dx) / Math.hypot(dx, dz);
  return u > 0 && u < a + (b - a) * (m - m0) / (m1 - m0);
}
// a flat world with the rails, and the covered walls soft, as the hard boxes they were, or not there; the tarmac between the lap's edges
const railBoxes = RAILS.runs.flatMap(({ pts, kind }) => pts.slice(1).map((b, k) => { const a = pts[k]; return { x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.05, hz: kind === 'wall' ? 0.14 : 0.1 }; }));
function worldOf(kind) {
  const C = 8, grid = new Map(), cells = (b, r, f) => { for (let q = Math.floor((b.x - r) / C); q <= Math.floor((b.x + r) / C); q++) for (let e = Math.floor((b.z - r) / C); e <= Math.floor((b.z + r) / C); e++) f(q * 65536 + e); };
  const W = { meta: { riverLevel: -10 }, wheelGround: true, waterLevelAt: () => -100, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt: () => 0, floorAt: () => 0, kerbAt: () => 0,
    surfaceAt: (x, z) => { let bd = 1e9, bi = 0; for (const i of near.get(Math.round(x / 20) * 4096 + Math.round(z / 20)) || []) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bd < (HW[bi] + 0.6) ** 2 || (bd < 22 ** 2 && runOff(x, z, bi)) ? 1 : 2; },
    solidsNear(x, z, reach, out) { out.length = 0; const seen = new Set(); cells({ x, z }, reach, (k) => { for (const b of grid.get(k) || []) if (!seen.has(b)) { seen.add(b); if (Math.abs(b.x - x) <= reach + b.hx + b.hz && Math.abs(b.z - z) <= reach + b.hx + b.hz) out.push(b); } }); return out; } };
  const covers = kind === 'soft' ? softCovers(W) : null, list = railBoxes.concat(kind === 'soft' ? backSolids().map((b) => ({ ...b, back: true })) : kind === 'hard' ? seenSolids().filter((b) => b.cover) : []).map((b) => ({ ...b, scrub: kind === 'soft' && !b.back ? scrubAt(b.x, b.z) : 0 }));   // (the game's own; the other two as nothing took any speed)
  W.wallSwing = kind === 'soft';
  if (kind === 'soft') addSnags(W, railSnags(railBoxes));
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
// [from m, to m, the speed there m/s, its wall, the wall's side (right +), whether the ground out to the wall is free: then the road's way may use it all]
const CORNERS = [[640, 810, 33, 1, 1], [900, 1070, 36, 2, -1], [1120, 1345, 33, 4, 1], [150, 330, 36, 6, -1, true]];
function corner(W, [m0, m1, v0, wall, side], x) {
  const I0 = Math.round(m0 / M), I1 = Math.round(m1 / M);
  const K = 12, la = Math.max(0.12, Math.min(1.2, 0.4 + x[24] * 0.3)), ks = Math.max(0.6, 2 + x[25]), n = P[at(I0 + 2)], p = P[I0], yaw = Math.atan2(n[0] - p[0], -(n[1] - p[1])), r = right(I0), X = p[0] + r[0] * x[0] * (HW[I0] - 1), Z = p[1] + r[1] * x[0] * (HW[I0] - 1);
  const car = createCar(CARS[process.argv[5] || 'm3'], { x: X, z: Z, yaw, y: 0.02 }); car.crashDice = 0.3;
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
  [[0.903209, -0.88099, 0.193852, 0.75283, -0.073305, -0.820658, -0.019354, -0.959, 0.702775, 0.123865, -0.262988, 0.501026, 0.649903,
      0.468674, 0.764362, 0.792333, 0.783919, 0.855989, 1.178565, 1.410913, 0.826227, 0.822856, 1.0201, 1.027185, 0.708435, 0.480235],
    [0.456957, -0.967974, -1.492903, 0.319194, -0.605975, 0.986396, -0.552862, 1.197082, 1.58272, 1.675767, 1.638801, 1.859193, 1.196624,
      1.099356, 1.090865, 1.129142, 1.169324, 1.017896, 1.080566, 1.012821, 0.850227, 1.186875, 0.848635, 1.369479, -0.473904, 0.316588],
    [-0.304521, -0.114539, 0.008886, -0.32369, -0.318026, 0.656971, -0.452358, 1.22116, 0.79964, 1.553035, 1.306436, 1.106627, 0.630038,
      0.759573, 0.610525, 0.70034, 0.596492, 0.826429, 0.741117, 0.72102, 0.940043, 0.864155, 0.767021, 1.014807, 0.695911, 0.532288]],
  [[-1.109794, -1.681039, -1.057285, 1.011219, 1.030171, -0.397158, 0.485601, -0.868641, -0.15395, -0.848279, -1.105746, 0.407214, 1.091528,
      0.958847, 1.396163, 1.105144, 1.276197, 1.133518, 1.266156, 1.010191, 1.031193, 1.15639, 0.919348, 0.822235, -0.901341, 0.054738],
    [-1.1898, 0.684794, -1.912181, -0.779276, 0.94849, 1.03955, -0.943216, -1.692318, 0.320629, -0.473724, -0.720733, 1.184642, 0.957047,
      1.225603, 1.110535, 1.159437, 1.10861, 1.216072, 1.145647, 1.140632, 0.855103, 1.073831, 0.912569, 1.208664, -0.037046, 0.140302],
    [0.417007, 0.60598, -0.923373, -0.04042, -0.016675, 0.825384, -0.360466, -0.75384, -1.001487, -0.716844, 0.421828, 0.460373, 1.211976,
      1.143084, 1.005204, 1.148707, 1.045934, 1.063983, 1.055252, 1.022614, 0.767245, 0.776669, 0.770974, 0.992059, 0.73023, 0.554573]],
  [[0.54038, -0.651792, -0.416973, -0.320925, -0.909366, -0.450743, -1.218545, 0.517457, 0.62813, 0.930123, 0.821481, 0.049332, 0.681944,
      0.790454, 0.443321, 1.067242, 1.14201, 0.716291, 0.599518, 0.995252, 0.790856, 0.670218, 1.016853, 0.717058, -0.366341, -0.018281],
    [-0.69675, 0.849111, 0.021754, 0.92679, 0.545803, -0.608446, -0.173673, 1.545745, 1.933286, 1.927561, 1.731027, 1.899486, 0.736738,
      0.927329, 0.433884, 0.778602, 0.60929, 0.481405, 0.70139, 0.790355, 0.542468, 0.683124, 0.838471, 1.090308, -0.004938, 0.065697],
    [0.098549, 0.243804, 0.423771, -0.350263, -0.933161, 1.450041, 1.386878, 1.403071, 1.437384, 1.549789, 0.683254, 0.896754, 0.880292,
      0.843725, 0.516276, 0.930329, 0.543919, 0.748833, 0.370254, 1.012508, 0.69017, 0.947023, 0.694068, 1.061068, -0.065333, 0.115087]],
  [[-0.601574, 0.880431, 0.604121, 0.602678, 0.507891, -0.64098, -0.892718, -0.468231, 0.053212, 0.665034, -0.153438, -0.341691, 0.801865,
      0.599342, 0.596629, 0.498253, 0.402337, 0.804295, 0.756147, 0.683951, 0.996737, 0.894882, 0.84311, 1.038122, -0.007966, 0.197308],
    [-1.197641, -0.148666, 0.649856, -0.087498, -1.374483, -0.849462, -0.762261, -1.457856, 0.034657, 0.089639, 0.100538, -1.02169, 1.224013,
      1.27296, 1.163574, 1.102608, 1.029755, 1.022816, 0.774037, 1.111387, 0.968644, 0.909663, 1.363192, 1.294912, -0.020361, 0.234692],
    [0.070408, 0.455898, 0.717798, -0.430035, -1.009613, -1.373802, -1.898909, -1.825043, -1.952303, -1.418638, -0.681669, 0.48021, 0.807851,
      0.676099, 0.468154, 1.143275, 0.81418, 1.11224, 0.856443, 1.128191, 1.044605, 0.854954, 0.941955, 0.837123, -0.650232, 0.394188]],
];
const RAIL = { at: [1400, 1600, 32.477723, 4, 1],
  road: [-0.801155, 0.841812, 0.70216, 0.412352, 0.367813, -0.172271, -0.887388, -0.630361, 0.1527, 0.640898, -0.582524, -0.418059, 0.900902, 0.505427,
    0.515138, 0.5802, 0.744547, 0.602447, 0.66863, 0.679347, 0.955519, 1.094828, 0.991202, 0.918217, 0.12758, 0.456378],
  free: [1.011005, -0.186081, 0.489504, 0.22089, 0.545327, 0.572897, 0.04374, 2.0513, 2.013866, 2.577921, 2.737486, 0.905462, 0.95648, 0.991883,
    1.204966, 0.963627, 1.01908, 0.99965, 0.891622, 1.101679, 1.119346, 1.008527, 0.853076, 0.877787, -0.597175, 0.160917],
  lean: [-0.071, 0.851134, -0.800997, -0.969433, 1.133443, 1.111735, 0.954816, 1.011952, 1.031329, 0.874058, -0.373298, 0.492398, 0.565484, 1.27315,
    0.736623, 0.889463, 1.218672, 0.234778, 0.952114, 0.837989, 0.9218, 0.818427, 0.827778, 0.811985, 0.091978, 0.148421] };
if (process.argv[2] !== 'search') {
  console.log('\nleaning on the wall round a bend, the M3');
  const open = worldOf('open');
  for (const [i, [road, box, cloth]] of PLANS.entries()) {
    const Q = CORNERS[i], a = corner(Q[5] ? hard : open, Q, road), b = corner(hard, Q, box), c = corner(soft, Q, box), d = corner(soft, Q, cloth);
    console.log(`${Q[0]} to ${Q[1]} m: the road ${a.t.toFixed(2)} s, along the hard wall ${b.t.toFixed(2)}, the same way along the soft one ${c.t > 90 ? 'stopped' : c.t.toFixed(2)}, the best way along it ${d.t > 90 ? 'stopped' : d.t.toFixed(2)}`);
    ok(a.t < 90 && c.t > a.t + 0.1 && d.t > a.t + 0.1, `${Q[0]} m: leaning on the soft wall is slower than the road`);
  }
  // the steel rail and the wall of blocks outside the bend at 1,400 to 1,600 m, where leaning paid most: 1.3 s under the road until they took speed (SCRUB in seen.js)
  const a = corner(open, RAIL.at, RAIL.road), b = corner(hard, RAIL.at, RAIL.free), c = corner(soft, RAIL.at, RAIL.free), d = corner(soft, RAIL.at, RAIL.lean);
  console.log(`rail, 1400 to 1600 m: the road ${a.t.toFixed(2)} s, along rails that take nothing ${b.t.toFixed(2)}, the same way along the game's ${c.t > 90 ? 'stopped' : c.t.toFixed(2)}, the best way along them ${d.t.toFixed(2)}`);
  ok(a.t < 90 && b.t < a.t - 0.5 && c.t > a.t + 0.1 && d.t > a.t + 0.1, 'leaning on the rail is slower than the road');

  // the hard walls take that much only where riding them could win time, and there too a hard hit throws the car off and round (Martin, 27 Dec 2026: "leave
  // stickyness only to the places where potential time win and even there use some spin animation")
  console.log('\nhow much the hard walls take, and a hard hit on one');
  const own = railBoxes.map((b) => [scrubAt(b.x, b.z), b.hx * 2]), sum = (f) => own.reduce((q, [k, l]) => q + (f(k) ? l : 0), 0), share = sum((k) => k === SCRUB) / sum(() => true);
  // (the walls outside the bends where a ride came near the road's, [side, m]; and some where none did)
  const beside = ([side, m]) => { const i = Math.round(m / M), r = right(i); let best = 1e9, k = null; for (const b of railBoxes) { const dx = b.x - P[at(i)][0], dz = b.z - P[at(i)][1], u = (dx * r[0] + dz * r[1]) * side, d = Math.hypot(dx, dz); if (u > 0 && d < best && d < 20) { best = d; k = scrubAt(b.x, b.z); } } return k; };
  // (the right-hand barrier down to the fork, 480 to 588 m, was at a paying bend until Martin had its bumps off, 2 Jan 2027: "a small rear slide into it should not impact")
  const must = [[-1, 170], [-1, 300], [1, 760], [-1, 1030], [1, 1340], [1, 1460], [1, 1540], [-1, 2400], [1, 20]], free = [[1, 540], [1, 930], [1, 1700], [-1, 1880], [-1, 2150], [-1, 2560], [1, 2570]];
  console.log(`${Math.round(share * 100)} % of the rails and walls take much; at the paying bends ${must.map(beside).join(' ')}; elsewhere ${free.map(beside).join(' ')}`);
  ok(share > 0.3 && share < 0.65 && must.every((q) => beside(q) === SCRUB) && free.every((q) => beside(q) === SCRUB_LIGHT), 'much where it pays, little elsewhere');
  const right540 = railBoxes.filter((b) => tailAt(b.x, b.z)), bumps = railSnags(right540);
  ok(right540.length > 5 && bumps.length === 0, `no bump on the right-hand barrier before the fork (${right540.length} pieces, ${bumps.length} bumps)`);
  const flat = (scrub, swing) => { const row = Array.from({ length: 40 }, (_, k) => ({ x: k * 11, z: 5, yaw: 0, hx: 5.53, hz: 0.1, scrub }));
    return { meta: { riverLevel: -10 }, wheelGround: true, wallSwing: swing, waterLevelAt: () => -100, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt: () => 0, floorAt: () => 0, kerbAt: () => 0, surfaceAt: () => 1,
      solidsNear(x, z, reach, out) { out.length = 0; for (const b of row) if (Math.abs(b.x - x) <= reach + 6 && Math.abs(b.z - z) <= reach + 6) out.push(b); return out; } }; };
  // (steered straight again after a touch, `back`; the speed a quarter of a second and a second after it, how far it is swung round, how far it leans)
  const slam = (w, id, kmh, deg, back) => {
    const a = deg * Math.PI / 180, car = createCar(CARS[id], { x: 5, z: 1, yaw: Math.PI / 2 + a, y: 0.02 }), o = { soon: 0, later: 0, swung: 0, lean: 0 }; car.crashDice = 0.3;
    for (let k = 0; k < 20; k++) stepCar(car, {}, w, DT); car.vx = kmh / 3.6; car.gear = 3;
    for (let k = 0, hit = null, yaw = 0; k < 400 && (hit === null || k <= hit + 60); k++) {
      car.hit = 0; stepCar(car, { up: 0.6, steer: back && hit !== null ? Math.max(-1, Math.min(1, (Math.PI / 2 - car.yaw - 0.01) * 3)) : 0 }, w, DT);
      if (hit === null) { if (car.hit > 0.02) { hit = k; yaw = car.yaw; } continue; }
      const v = Math.hypot(car.vx, car.vy) * 3.6; if (k === hit + 15) o.soon = v; if (k === hit + 60) o.later = v;
      o.swung = Math.max(o.swung, Math.abs(car.yaw - yaw) * 57.3); o.lean = Math.max(o.lean, Math.abs(car.roll) * 57.3);
    }
    return o; };
  // a drift's tail put into that barrier: it goes on as fast as with no wall, no lap ends for it (gaveAt), and a nose meets it as any other wall
  const tailed = (id, v, into, tail) => {
    const row = Array.from({ length: 40 }, (_, k) => ({ x: k * 11, z: 5, yaw: 0, hx: 5.53, hz: 0.3, scrub: SCRUB_LIGHT, ox: 0, oz: -1, tail })), w = { ...flat(0, true), solidsNear(x, z, reach, out) { out.length = 0; if (tail !== null) for (const b of row) if (Math.abs(b.x - x) <= reach + 6) out.push(b); return out; } };
    const car = createCar(CARS[id], { x: 5, z: 0, yaw: Math.PI / 2, y: 0.02 }), a = Math.PI / 6; car.crashDice = 0.3; for (let k = 0; k < 20; k++) stepCar(car, {}, w, DT);
    car.gear = 2; car.yaw = Math.PI / 2 - a; car.z = 4.55 - Math.sin(a) * car.halfLen - Math.cos(a) * car.halfWid;
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw); car.vx = v / 3.6 * fx + into * fz; car.vy = -v / 3.6 * fz + into * fx;
    for (let k = 0; k < 60; k++) stepCar(car, { up: 0.75, steer: Math.max(-1, Math.min(1, Math.atan2(car.vy, Math.max(1, car.vx)) / 0.6 - car.yawRate * 0.25)) }, w, DT);
    return { v: Math.hypot(car.vx, car.vy) * 3.6, gave: car.gaveAt }; };
  for (const id of ['m3', 'cgt', 'w201']) for (const into of [1, 2, 4]) {
    const [none, now, hard] = [null, true, undefined].map((t) => tailed(id, 70, into, t));
    console.log(`${id} sliding at 70 km/h, its tail into the wall at ${into} m/s: a second later ${now.v.toFixed(0)} km/h, ${none.v.toFixed(0)} with no wall, ${hard.v.toFixed(0)} against a hard one`);
    ok(now.v > none.v - 1 && !now.gave, 'a small rear slide into it costs nothing');
  }
  const says = (o) => `${Math.round(o.soon)} km/h a quarter of a second later, ${Math.round(o.later)} after one, swung ${Math.round(o.swung)} deg, leaning ${o.lean.toFixed(0)}`;
  for (const id of ['m3', 'w201', 'gt3rs']) {
    const dead = slam(flat(0.7, false), id, 120, 20), much = slam(flat(SCRUB, true), id, 120, 20), little = slam(flat(SCRUB_LIGHT, true), id, 120, 20);
    console.log(`${id}, 120 km/h at 20 deg: ${says(much)}; where walls take little ${says(little)}; before, everywhere: ${says(dead)}`);
    ok(much.soon > dead.soon + 20 && much.soon > 40 && much.swung > 15 && much.lean > 3 && much.lean < 30 && little.swung > 15, `${id}: a hard hit swings the car and does not stop it dead`);
    const plain = slam(flat(0, false), id, 120, 3, true), touch = slam(flat(SCRUB_LIGHT, true), id, 120, 3, true), rub = slam(flat(SCRUB, true), id, 120, 3, true);
    console.log(`   a touch at 3 deg, a second later: ${Math.round(plain.later)} km/h at a wall that takes nothing, ${Math.round(touch.later)} where they take little, ${Math.round(rub.later)} where much`);
    ok(touch.later > plain.later - 4 && rub.later < touch.later, `${id}: a light touch costs hardly anything where riding wins nothing`);
  }
}
if (process.argv[2] === 'search') {
  // (a plain search: many starts, the better ones changed a little at a time; `lean`: only ways that touch the wall count)
  let seed = +(process.argv[3] || 7); const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
  const open = worldOf('open'), Q = CORNERS[+(process.argv[4] || 2)], side = Q[4];
  const look = (W, lean) => {
    const cost = (x) => { const r = corner(W, Q, x); return lean ? (r.out > 1.6 ? 60 + r.out : r.t) : Q[5] && r.hits ? 60 + r.hits : r.t; };
    let pool = [];
    for (let k = 0; k < 400; k++) { const wide = lean ? 0.8 + rnd() * 1.2 : 1, x = Array.from({ length: 26 }, (_, i) => (i < 12 ? rnd() * 2 - 1 + (Q[5] && !lean ? side * rnd() : 0) : i < 24 ? 0.45 + rnd() * 0.6 : gauss() * 0.4)); if (lean) { const a = 3 + Math.floor(rnd() * 5); for (let i = a; i < a + 2 + rnd() * 4 && i < 12; i++) x[i] = side * wide; } pool.push([cost(x), x]); }
    pool.sort((a, b) => a[0] - b[0]); pool = pool.slice(0, 12);
    for (let g = 0, w = 0.25; g < 220; g++, w *= 0.985) { const next = pool.slice(); for (const [, x] of pool) { const y = x.slice(), many = rnd() < 0.5; for (let i = 0; i < 26; i++) if (many || rnd() < 0.2) y[i] += gauss() * w * (i < 12 ? 0.6 : 0.3); next.push([cost(y), y]); } const a = pool[Math.floor(rnd() * 12)][1], b = pool[Math.floor(rnd() * 12)][1], z = a.map((q, i) => (rnd() < 0.5 ? q : b[i])); next.push([cost(z), z]); next.sort((p, q) => p[0] - q[0]); pool = next.slice(0, 12); }
    return pool[0];
  };
  for (const [name, W, lean] of [['road', Q[5] ? hard : open, false], ['hard', hard, true], ['soft', soft, true]]) { const [t, x] = look(W, lean), r = corner(W, Q, x); console.log(`${name} ${Q[0]} to ${Q[1]} m: ${t.toFixed(3)} s, ${r.hits} touches, ${r.out.toFixed(2)} m from the wall's middle, ends ${r.end.toFixed(0)} km/h\n  [${x.map((q) => +q.toFixed(6)).join(', ')}],`); }
}
console.log(fails ? `\n${fails} FAILED` : '\nall passed');
await vite.close();
process.exit(fails ? 1 : 0);
