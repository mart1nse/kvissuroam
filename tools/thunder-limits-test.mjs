// The Helsinki Thunder circuit's track limits, hidden gates and walls (src/race/thunderlimits.js, thunderrelax.js, src/world/hel/thunderplan.js SCRUB), no
// page: half a minute. As tools/ahvenisto-limits-test.mjs.
//   node tools/thunder-limits-test.mjs
// Martin, 26 Dec 2026: "i think looks good! added one run off allowance", then "review scenarios of riding the walls fro quicker corner speed.
// review any other cheating or exploit options".
import { registerHooks } from 'node:module';
import { readFileSync } from 'node:fs';
registerHooks({ load(u, c, n) { return u.endsWith('.json') ? { format: 'module', shortCircuit: true, source: `export default ${readFileSync(new URL(u), 'utf8')}` } : n(u, c); } });
const { thunderLimits, THUNDER_FREE, THUNDER_OUT_MORE } = await import('../src/race/thunderlimits.js');
const { THUNDER_RELAX } = await import('../src/race/thunderrelax.js');
const { DIMS, LIGHT, PEN } = await import('../src/race/raplalimits.js');
const { lapGates, throughGate } = await import('../src/race/lapgates.js');
const { GAPS, ROW_IN, SCRUB, SCRUB_LIGHT, STACK, scrubAt, tyreStacks, wallBoxes, wallSnags } = await import('../src/world/hel/thunderplan.js');
const { addSnags, snagsAlong } = await import('../src/cars/snag.js');
const { createCar, stepCar } = await import('../src/cars/physics.js');
const { addTyreWall, mendTyreWalls, tickTyreWalls } = await import('../src/cars/tyrewall.js');
const { CARS } = await import('../src/cars/specs.js');
const { courseOf } = await import('../worker/follow.js');
const read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url)));
const LAP = read('../src/race/thunder.json'), SHAPE = read('../src/world/hel/thunder-shape.json'), P = LAP.pts, N = P.length, HW = LAP.hw, lim = thunderLimits(LAP), h = DIMS[2];
let bad = 0;
const ok = (c, what, more = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}${more ? '  (' + more + ')' : ''}`); if (!c) bad++; };
const at = (i) => ((i % N) + N) % N;
const nrm = (i) => { const a = P[at(i - 1)], b = P[at(i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [-dz / l, dx / l]; };       // (the lap's right)
const yawAt = (i) => { const a = P[at(i - 1)], b = P[at(i + 1)]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); };
const yaws = (pts) => pts.map((_, k) => { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); });
const secs = (pts, ws = yaws(pts)) => lim.penIn(pts.map((p) => p[0]), pts.map((p) => p[1]), ws, DIMS);

// ---- the limits: only the openings can cost anything
{
  const drive = (o) => secs(P.map((p, i) => { const [nx, nz] = nrm(i); return [p[0] + nx * o(i), p[1] + nz * o(i)]; }), P.map((_, i) => yawAt(i)));
  ok(drive(() => 0) === 0, 'a lap along the middle costs nothing');
  ok(drive((i) => HW[i] - h) === 0 && drive((i) => h - HW[i]) === 0, 'nor one with the wheels along either wall');
  let two = 0, five = 0, n = 0; const free = [];
  for (const [side, a, b] of GAPS) {
    const i = Math.round((a + b) / 2), s = -side, [nx, nz] = nrm(i), over = (d) => secs([[P[i][0] + nx * s * (HW[i] + h + d), P[i][1] + nz * s * (HW[i] + h + d)]], [yawAt(i)]);
    // (thunderplan.js: side 1 is the lap's left)
    if (over(THUNDER_FREE + THUNDER_OUT_MORE + 1.3) === 0) { free.push(i * 2); continue; }
    n++; if (over(THUNDER_FREE + 0.2) === LIGHT || over(THUNDER_FREE + THUNDER_OUT_MORE + 0.2) === LIGHT) two++;
    if (over(THUNDER_FREE + THUNDER_OUT_MORE + 1.3) === PEN) five++;
  }
  ok(n === GAPS.length - 1 && two === n && five === n, 'out through any opening but one: +2 s, and +5 s a metre further', `${two} and ${five} of ${n}`);
  ok(free.length === 1 && Math.abs(free[0] - 1580) < 6, 'the free one is the one Martin drew on', `${free} m`);
}

// ---- the run-off he drew
const g = lapGates(LAP);
const pass = (k, a, b) => { for (;;) { if (g[k] && throughGate(g[k], a[0], a[1], b[0], b[1])) k++; else if (g[k + 1] && throughGate(g[k + 1], a[0], a[1], b[0], b[1])) k += 2; else return k; } };
const mid = Array.from({ length: N + 1 }, (_, i) => P[i % N]), by = [0]; for (let i = 1; i <= N; i++) by.push(pass(by[i - 1], mid[i - 1], mid[i]));
{
  const c = THUNDER_RELAX[0], ends = [c[0], c[c.length - 1]].map((q) => Math.min(...P.map((p, i) => { const [nx, nz] = nrm(i); return Math.hypot(p[0] - nx * HW[i] - q[0], p[1] - nz * HW[i] - q[1]); })));
  ok(THUNDER_RELAX.length === 1 && Math.max(...ends) < 0.05, 'one line, from the left edge to the left edge', ends.map((d) => d.toFixed(3)).join(', '));
  const inside = (x, z) => { let k = false; for (let a = 0, b = c.length - 1; a < c.length; b = a++) if (c[a][1] > z !== c[b][1] > z && x < ((c[b][0] - c[a][0]) * (z - c[a][1])) / (c[b][1] - c[a][1]) + c[a][0]) k = !k; return k; };
  let n = 0, cost = 0; for (let x = 1440; x < 1530; x += 1.5) for (let z = 7770; z < 7850; z += 1.5) if (inside(x, z)) for (const w of [0, 1, 2]) { n++; if (secs([[x, z]], [w])) cost++; }
  ok(n > 1000 && !cost, 'a car anywhere on it, facing any way, costs nothing', `${n / 3} places`);
  // in to its far end and back out where it left, among the lap's own way
  const i0 = 789, leg = (a, b) => Array.from({ length: 40 }, (_, k) => [a[0] + ((b[0] - a[0]) * k) / 39, a[1] + ((b[1] - a[1]) * k) / 39]), q = c.reduce((s, p) => [s[0] + p[0] / c.length, s[1] + p[1] / c.length], [0, 0]);
  const way = [...mid.slice(0, i0 + 1), ...leg(mid[i0], q), ...leg(q, mid[i0]), ...mid.slice(i0)]; let k = 0; for (let j = 1; j < way.length; j++) k = pass(k, way[j - 1], way[j]);
  ok(k === g.length && secs(way) === 0, 'a lap that runs off onto it and comes back counts, at no cost', `${k} of ${g.length} gates`);
  let a2 = 0, a5 = 0, all = 0; for (let j = 3; j + 4 < c.length; j++) { const [ax, az] = c[j], [bx, bz] = c[j + 1], l = Math.hypot(bx - ax, bz - az), nx = (bz - az) / l, nz = -(bx - ax) / l, s = inside(ax + nx, az + nz) ? -1 : 1, y = Math.atan2(bx - ax, -(bz - az)), e = (d) => secs([[(ax + bx) / 2 + nx * s * (h + d), (az + bz) / 2 + nz * s * (h + d)]], [y]); all++; if (e(0.15) === 0 && e(0.9) === LIGHT) a2++; if (e(1.9) === PEN) a5++; }
  ok(a2 > all * 0.8 && a5 > all * 0.8, 'past his line it costs again: 0.9 m +2 s, 1.9 m +5 s', `${a2} and ${a5} of ${all} `);
}

// ---- the gates, and no way round
{
  const hid = g.filter((q) => q.cp < 0); let gap = 0; for (let k = 1; k < g.length; k++) gap = Math.max(gap, g[k].i - g[k - 1].i);
  ok(hid.length > 250 && gap * 2 <= 60, 'a hidden gate every 10 m, the longest gap under 60 m', `${hid.length} gates, longest ${gap * 2} m`);
  // any straight way from one place on the lap to another up to 840 m on, walls and houses or not: does it count, and is it worth its seconds?
  const S = [0]; for (let i = 0; i < N; i++) S.push(S[i] + Math.hypot(P[at(i + 1)][0] - P[i][0], P[at(i + 1)][1] - P[i][1]));
  const SLOW = 14, WIN = 30; let tried = 0, counts = 0, pays = 0, most = 0;       // (14 m/s: as if every metre saved were one of the slowest bend's)
  for (let a = 2; a < N - 8; a += 5) for (let n = 6; n <= 420 && a + n <= N - 2; n += 5) for (const sa of [-1, 0, 1]) for (const sb of [-1, 0, 1]) {
    const b = a + n, na = nrm(a), nb = nrm(b), A = [P[a][0] + na[0] * sa * (HW[a] - 1), P[a][1] + na[1] * sa * (HW[a] - 1)], B = [P[b][0] + nb[0] * sb * (HW[b] - 1), P[b][1] + nb[1] * sb * (HW[b] - 1)], l = Math.hypot(B[0] - A[0], B[1] - A[1]), saved = S[b] - S[a] - l;
    if (saved < 4) continue;
    tried++;
    const cut = [], m = Math.ceil(l); for (let k = 0; k <= m; k++) cut.push([A[0] + ((B[0] - A[0]) * k) / m, A[1] + ((B[1] - A[1]) * k) / m]);
    const end = Math.min(N, b + WIN); let k = by[a], q = P[a]; for (const p of cut) { k = pass(k, q, p); q = p; } for (let j = b; j <= end; j++) { k = pass(k, q, mid[j]); q = mid[j]; }
    if (k !== by[end]) continue;
    counts++; most = Math.max(most, saved);
    const pen = secs(cut); if (pen && saved / SLOW > pen) pays++;
  }
  ok(!pays && counts > 100 && most < 35, 'no short cut that counts is worth its seconds, over walls and houses too', `${tried} tried, ${counts} count, ${most.toFixed(0)} m saved at most`);
}

// ---- the server's course: the same limits
{
  const C = courseOf('helsinki'), at1 = (i, d) => { const [nx, nz] = nrm(i), w = yawAt(i); return C.cutPen({ xs: [P[i][0], P[i][0] - nx * d], zs: [P[i][1], P[i][1] - nz * d], ws: [w, w] }, CARS.w201); };
  ok(C?.LAP?.name === LAP.name && C.LAP.pts.length === N, "Helsinki's room judges this lap", C?.LAP?.name);
  ok(at1(1101, 0) === 0 && at1(1101, HW[1101] + 6) > 0 && at1(790, HW[790] + 20) === 0, 'and charges a way out through an opening, none out onto the run-off', [at1(1101, 0), at1(1101, HW[1101] + 6), at1(790, HW[790] + 20)].join(', '));
}

// ---- the walls. A world of the course's own walls and heights, each taking `scrub` of what leans on it ('own': what the game gives that wall)
const worldOf = (scrub, list = wallBoxes().map((b) => ({ x: b.x, z: b.z, yaw: b.yaw, hx: b.hx, hz: b.hz, own: b.scrub })), flat = false) => {
  const C = 8, grid = new Map(), key = (c, r) => c * 65536 + r, cells = (b, r, f) => { for (let q = Math.floor((b.x - r) / C); q <= Math.floor((b.x + r) / C); q++) for (let e = Math.floor((b.z - r) / C); e <= Math.floor((b.z + r) / C); e++) f(key(q, e)); };
  for (const b of list) { if (scrub) b.scrub = scrub === 'own' ? b.own : scrub; cells(b, Math.hypot(b.hx, b.hz), (k) => { if (!grid.has(k)) grid.set(k, []); grid.get(k).push(b); }); }
  // (the ground: the lap's own heights, each place by the stations round it)
  const X0 = 760, Z0 = 7760, G = 4, NX = 280, NZ = 250, H = new Float32Array(NX * NZ), near = new Map(); let last = null;
  if (!flat) {
    P.forEach((p, i) => { const k = key(Math.floor(p[0] / 40), Math.floor(p[1] / 40)); if (!near.has(k)) near.set(k, []); near.get(k).push(i); });
    for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = X0 + i * G, z = Z0 + j * G; let s = 0, w = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const q of near.get(key(Math.floor(x / 40) + a, Math.floor(z / 40) + b)) || []) { const u = 1 / ((P[q][0] - x) ** 2 + (P[q][1] - z) ** 2 + 4) ** 2; s += u * SHAPE.y[q]; w += u; } H[j * NX + i] = w ? s / w : 3; }
  }
  const heightAt = flat ? () => 0 : (x, z) => { const u = Math.max(0, Math.min(NX - 1.01, (x - X0) / G)), v = Math.max(0, Math.min(NZ - 1.01, (z - Z0) / G)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * NX + i; return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + NX] * (1 - a) + H[k + NX + 1] * a) * b; };
  return { meta: { riverLevel: -10 }, wheelGround: true, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt, floorAt: heightAt,
    solidsNear(x, z, reach, out) { out.length = 0; last = new Set(); cells({ x, z }, reach, (k) => { for (const b of grid.get(k) || []) if (!last.has(b)) { last.add(b); if (Math.abs(b.x - x) <= reach + b.hx + b.hz && Math.abs(b.z - z) <= reach + b.hx + b.hz) out.push(b); } }); return out; } };
};
const DT = 1 / 60, wrapA = (d) => Math.atan2(Math.sin(d), Math.cos(d));
// a car round one bend, stations s0 to s1, by a plan: 12 places across the road (a share of its half, right +), 12 speeds (40 m/s), how far it looks ahead and how hard it steers. Seconds, and 80 m
// at the speed it comes out with, which is worth something on the way after
function bend(world, [s0, s1, v0, lat], x) {
  const K = 12, la = Math.max(0.12, Math.min(1.2, 0.4 + x[24] * 0.3)), ks = Math.max(0.6, 2 + x[25]), n = P[at(s0 + 2)], p = P[s0], yaw = Math.atan2(n[0] - p[0], -(n[1] - p[1])), l = Math.hypot(P[s0 + 2][0] - P[s0 - 2][0], P[s0 + 2][1] - P[s0 - 2][1]);
  const right = (i) => { const a = P[at(i - 2)], b = P[at(i + 2)], dx = b[0] - a[0], dz = b[1] - a[1], m = Math.hypot(dx, dz); return [-dz / m, dx / m]; }, [rx, rz] = right(s0), X = p[0] + rx * lat, Z = p[1] + rz * lat;
  const car = createCar(CARS.m3, { x: X, z: Z, yaw, y: world.heightAt(X, Z) + 0.02 }); car.crashDice = 0.3;
  for (let k = 0; k < 30; k++) stepCar(car, {}, world, DT);
  const hold = () => { car.x = X; car.z = Z; car.yaw = yaw; car.vx = v0; }; hold(); car.gear = Math.max(1, Math.min(4, Math.round(v0 / 11)));
  for (let k = 0; k < 40; k++) { stepCar(car, { up: 0.6 }, world, DT); hold(); car.vy = car.yawRate = 0; }
  const knot = (o, s) => { const u = Math.max(0, Math.min(K - 1.001, ((s - s0) / (s1 - s0)) * (K - 1))), i = Math.floor(u), f = u - i, e = f * f * (3 - 2 * f); return x[o + i] + (x[o + i + 1] - x[o + i]) * e; };
  if (world.tyreWalls) mendTyreWalls(world);
  let i = s0, t = 0, hits = 0;
  while (t < 30 && l) {
    const v = Math.max(3, car.vx), a = i + 1.5 + (v * la) / 2, j = Math.floor(a), f = a - j, [nx, nz] = right(j), y = knot(0, a) * (HW[at(j)] - car.halfWid - 0.05), A = P[at(j)], B = P[at(j + 1)];
    const e = wrapA(Math.atan2(A[0] + (B[0] - A[0]) * f + nx * y - car.x, -(A[1] + (B[1] - A[1]) * f + nz * y - car.z)) - car.yaw), want = Math.max(4, knot(K, i) * 40), down = Math.max(0, Math.min(1, (car.vx - want - 0.3) * 0.5));
    car.hit = 0; stepCar(car, { steer: Math.max(-1, Math.min(1, e * ks)), down, up: down > 0 ? 0 : Math.max(0, Math.min(1, (want - car.vx) * 0.6 + 0.2)) }, world, DT); if (world.tyreWalls) tickTyreWalls(world, null, DT); t += DT; if (car.hit > 0.02) hits++;
    let b = Infinity, q = i; for (let m = Math.floor(i) - 3; m <= i + 8; m++) { const d = Math.hypot(car.x - P[at(m)][0], car.z - P[at(m)][1]); if (d < b) { b = d; q = m; } }
    { const c = P[at(q)], d = P[at(q + 1)], dx = d[0] - c[0], dz = d[1] - c[1]; i = q + Math.max(-0.5, Math.min(0.5, ((car.x - c[0]) * dx + (car.z - c[1]) * dz) / (dx * dx + dz * dz))); }
    if (i >= s1) return { t: t + 80 / Math.max(1, car.vx), hits };
    if (car.crash || (t > 3 && car.vx < 1.5)) break;
  }
  return { t: 99, hits };
}
// three bends, the M3: [station in, out, speed there, place across], the quickest way found on the road and the quickest found along walls that took nothing (a search of some thousand drives each, 26 Dec 2026)
const RIDES = [
  [165, 265, 32.29, 0.04,
    [-0.116, 0.014, 0.0, 0.012, 0.154, 0.35, 0.348, 0.255, -0.245, 0.164, 0.05, -0.071, 0.796, 0.802, 0.592, 0.507, 0.328, 0.217, 0.309, 0.473, 0.606, 0.918, 0.872, 0.803, 0.798, 0.227],
    [0.49, 0.266, -0.87, -1.083, -0.45, -0.961, -0.704, -0.535, -0.353, -0.182, -0.482, -0.278, 0.922, 1.291, 1.19, 1.057, 1.158, 1.084, 0.892, 0.922, 0.831, 1.014, 1.008, 1.031, 1.797, -0.25]],
  [820, 905, 26.42, 0.12,
    [0.044, 0.333, 0.04, -0.619, -0.347, 0.046, -0.0, 0.121, -0.142, 0.34, 0.146, -0.477, 0.489, 0.675, 0.354, 0.388, 0.357, 0.578, 0.704, 0.73, 0.439, 0.34, 0.418, 0.545, 0.839, 0.107],
    [0.071, 0.303, 1.153, 1.122, 0.986, 1.012, 0.163, -0.328, -0.04, -0.373, -0.587, -0.799, 1.058, 1.055, 1.042, 1.191, 1.247, 1.034, 1.164, 1.017, 1.376, 0.931, 1.014, 1.24, -0.126, 0.234]],
  [1145, 1255, 30.79, -0.12,
    [0.109, -0.124, -0.112, -0.312, 0.013, -0.146, 0.366, 0.449, 0.629, 0.036, -0.173, 0.337, 0.574, 0.801, 0.387, 0.484, 0.499, 0.671, 0.541, 0.487, 0.588, 0.645, 0.767, 0.845, 0.554, 0.643],
    [-0.028, 0.109, 1.114, 0.59, 0.865, -0.185, -0.234, -0.965, -0.478, -0.467, -0.323, 0.118, 1.018, 0.862, 1.097, 1.076, 0.92, 0.823, 0.924, 1.053, 0.674, 0.892, 0.973, 0.883, 0.883, 0.7]],
];
{
  const bare = worldOf(0), now = worldOf('own');
  addSnags(now, wallSnags()); now.wallSwing = true; for (const q of tyreStacks()) addTyreWall(now, q, STACK);
  for (const [s0, s1, v0, lat, road, wall] of RIDES) {
    const st = [s0, s1, v0, lat], a = bend(bare, st, road), b = bend(bare, st, wall), c = bend(now, st, wall);
    ok(a.t < 90 && b.t < a.t - 0.8 && c.t > a.t, `${s0 * 2} to ${s1 * 2} m: riding the wall is slower than the road, as it was quicker with walls that took nothing`, `road ${a.t.toFixed(2)} s with ${a.hits} touches, walls ${b.t.toFixed(2)} before (${b.hits} touches), ${c.t > 90 ? 'stopped' : c.t.toFixed(2)} now`);
  }
  // a straight wall met at an angle, steered straight again: the speed a second later
  const row = () => Array.from({ length: 40 }, (_, k) => ({ x: k * 11, z: 5, yaw: 0, hx: 5.53, hz: 0.3 })), W0 = worldOf(0, row(), true), W1 = worldOf(SCRUB, row(), true);
  const brush = (w, id, v, deg) => { const r = (deg * Math.PI) / 180, car = createCar(CARS[id], { x: 5, z: 2, yaw: Math.PI / 2 + r, y: 0.02 }); car.crashDice = 0.3; for (let k = 0; k < 20; k++) stepCar(car, {}, w, DT); car.vx = v; car.gear = Math.min(4, Math.max(1, Math.round(v / 11))); let hit = null; for (let k = 0; k < 150 && (hit === null || k < hit + 60); k++) { car.hit = 0; stepCar(car, { up: 0.6, steer: hit === null ? 0 : Math.max(-1, Math.min(1, (Math.PI / 2 - car.yaw - 0.01) * 3)) }, w, DT); if (car.hit > 0.02) hit ??= k; } return Math.hypot(car.vx, car.vy) * 3.6; };
  const light = [brush(W0, 'm3', 140 / 3.6, 3), brush(W1, 'm3', 140 / 3.6, 3)], hard = [brush(W0, 'm3', 140 / 3.6, 12), brush(W1, 'm3', 140 / 3.6, 12)];
  ok(light[1] < light[0] - 1.5 && light[1] > 125, 'a light touch at 140 km/h, 3 degrees, costs a little', `${light.map(Math.round).join(' to ')} km/h a second later`);
  ok(hard[1] < hard[0] - 30, 'and leaning on it at 12 degrees a lot', `${hard.map(Math.round).join(' to ')} km/h`);
  // and where leaning on a wall gains nothing it hardly costs anything (he, that evening: "reduce the stickyness of the walls ... leave the stickyness to to the outer edges of turns")
  const W2 = worldOf(SCRUB_LIGHT, row(), true), soft = [brush(W0, 'm3', 140 / 3.6, 3), brush(W2, 'm3', 140 / 3.6, 3), brush(W0, 'm3', 140 / 3.6, 12), brush(W2, 'm3', 140 / 3.6, 12)];
  ok(soft[1] > soft[0] - 3 && soft[3] > soft[2] - 14, 'on a straight or inside a bend the same two touches cost hardly more than at any wall', `${Math.round(soft[0])} to ${Math.round(soft[1])}, ${Math.round(soft[2])} to ${Math.round(soft[3])} km/h`);
  const boxes = wallBoxes(), len = (f) => boxes.filter(f).reduce((q, b) => q + b.hx * 2, 0), share = len((b) => b.scrub === SCRUB) / len(() => true);
  // (every bend that turns 15 degrees and more within some 60 m, looked at from the lap itself: its outside is sticky)
  let open = []; for (let i = 0; i < N; i++) { const turn = wrapA(yawAt(i + 8) - yawAt(i - 8)); if (Math.abs(turn) > 0.35 && scrubAt(turn > 0 ? 1 : -1, i) !== SCRUB) open.push(i); }
  ok(share > 0.2 && share < 0.45 && !open.length, "the outsides of all bends are sticky, the rest of the walls not", `${Math.round(share * 100)} % of the walls${open.length ? ', not at ' + open.join() : ''}`);
  // a hard hit does not stop a car dead: it bounces off, is swung round and rocks, and pays for it on the way (he, 26 Dec 2026: "make it bounce or spin so the speed drop is not so severe")
  const slam = (w, id, v, deg) => { const r = (deg * Math.PI) / 180, car = createCar(CARS[id], { x: 5, z: 1, yaw: Math.PI / 2 + r, y: 0.02 }), o = { swung: 0, lean: 0, most: 0 }; car.crashDice = 0.3; for (let k = 0; k < 20; k++) stepCar(car, {}, w, DT); car.vx = v / 3.6; car.gear = 3; let hit = null, yaw = 0;
    for (let k = 0; k < 400 && (hit === null || k <= hit + 150); k++) { car.hit = 0; car.tyreWallHit = 0; stepCar(car, { up: 0.6 }, w, DT); if (w.tyreWalls) tickTyreWalls(w, car, DT); if (hit === null) { if (car.hit > 0.02 || car.tyreWallHit > 0.1) { hit = k; yaw = car.yaw; } else continue; }
      const kmh = Math.hypot(car.vx, car.vy) * 3.6; if (k === hit + 15) o.soon = kmh; if (k === hit + 60) o.later = kmh; if (k < hit + 90) { o.swung = Math.max(o.swung, Math.abs(car.yaw - yaw) * 57.3); o.lean = Math.max(o.lean, Math.abs(car.roll) * 57.3); } }
    return o; };
  const says = (o) => `${Math.round(o.soon)} km/h after a quarter of a second, ${Math.round(o.later)} after one, swung ${Math.round(o.swung)} degrees, leaning ${o.lean.toFixed(0)}`;
  const S1 = worldOf(SCRUB, row(), true); S1.wallSwing = true;
  const dead = slam(W1, 'm3', 140, 20), alive = slam(S1, 'm3', 140, 20);
  ok(alive.soon > dead.soon + 25 && alive.soon > 50 && alive.later < 70 && alive.swung > 15 && alive.lean > 4, 'a hard hit, 20 degrees at 140 km/h, bounces and swings the car and does not stop it dead', `${says(alive)}; without the swing ${Math.round(dead.soon)}`);
  ok(['w201', 'lfa', 'bus'].every((id) => { const o = slam(S1, id, 120, 20); return o.soon > 40 && o.lean < 30 && Number.isFinite(o.swung); }), 'the 190E, the LFA and the bus the same, none tipped over');
  // tyres before the wall: they give, throw the car off again and come back to their places
  const T1 = worldOf(SCRUB, row(), true); T1.wallSwing = true;
  const stacks = Array.from({ length: 200 }, (_, k) => ({ x: k * 0.6, z: 5 - 0.3 - ROW_IN, bx: 0, bz: 1, yaw: 0, k: 1, room: 0.1, tyres: 5 })), TW = addTyreWall(T1, stacks, STACK), give = slam(T1, 'm3', 140, 20);
  const went = TW.dx.reduce((q, v, i) => q + (Math.hypot(v, TW.dz[i]) > 0.02), 0), lost = TW.tyres.reduce((q, v) => q + 5 - v, 0);
  for (let k = 0; k < 400; k++) tickTyreWalls(T1, null, DT);
  const left = Math.max(...TW.dx.map((v, i) => Math.hypot(v, TW.dz[i])));
  ok(give.soon > 50 && give.later > 40 && give.swung > 45 && went >= 6 && lost >= 1 && left < 0.9, 'tyres give, lose a few off their tops and throw the car round without stopping it dead', `${says(give)}; ${went} stacks moved, ${lost} tyres off, at most ${left.toFixed(2)} m out of place in the end`);
  mendTyreWalls(T1); ok(TW.tyres.every((v) => v === 5) && TW.dx.every((v) => v === 0), 'and the garage puts them all back');
  // every car that stands against a wall drives off along it, and away from it
  const off = (w, id, steer) => { const car = createCar(CARS[id], { x: 5, z: 0, yaw: Math.PI / 2 + 0.02, y: 0.02 }); car.z = 4.69 - car.halfWid; for (let k = 0; k < 20; k++) stepCar(car, {}, w, DT); const x = car.x, z = car.z; for (let k = 0; k < 300; k++) stepCar(car, { up: 1, steer: k < 90 ? steer : 0 }, w, DT); return [car.x - x, z - car.z]; };
  const along = Object.keys(CARS).map((id) => [id, off(W1, id, 0)[0], off(W1, id, -0.3), off(W0, id, -0.3)]);
  for (const [id, x, a, b] of along) if (process.argv.includes('log')) console.log(id, x.toFixed(1), a.map((v) => v.toFixed(1)).join(), b.map((v) => v.toFixed(1)).join());
  ok(along.every(([, x, a, b]) => x > 4 && a[1] > 1 && Math.hypot(a[0] - b[0], a[1] - b[1]) < 2), 'every car set against the wall drives along it, and steered away it is gone nearly as quickly as ever', `${along.length} cars`);
  // the blocks that stand 10 cm out of a wall (src/cars/snag.js; he, 30 Dec 2026: "it is like hitting a wall with 10cm of your car which should spin you"): whoever
  // slides along the wall is turned round by the first, one who rolls along it slowly or drives a hand off it never knows of them
  const S2 = worldOf(SCRUB, row(), true); S2.wallSwing = true; addSnags(S2, snagsAlong(row().map((b) => ({ ...b, ox: 0, oz: -1 })), 12, 40));
  const ride = (id, kmh, off, steer) => { const car = createCar(CARS[id], { x: 5, z: 0, yaw: Math.PI / 2, y: 0.02 }), o = { swung: 0, lean: 0, soon: 0 }; car.crashDice = 0.3; car.z = 4.7 - car.halfWid - off; for (let k = 0; k < 20; k++) stepCar(car, {}, S2, DT); car.vx = kmh / 3.6; car.gear = Math.max(1, Math.min(4, Math.round(kmh / 40))); let met = null;
    for (let k = 0; k < 420; k++) { stepCar(car, { up: kmh > 40 ? 0.5 : 0.2, steer: met === null ? steer : 0 }, S2, DT); if (car.snag && met === null) { met = k; o.at = Math.hypot(car.vx, car.vy) * 3.6; } if (met !== null) { o.swung = Math.max(o.swung, Math.abs(car.yaw - Math.PI / 2) * 57.3); o.lean = Math.max(o.lean, Math.abs(car.roll) * 57.3, Math.abs(car.pitch) * 57.3); if (k === met + 15) o.soon = Math.hypot(car.vx, car.vy) * 3.6; } if (car.crash) o.over = true; }
    o.met = met !== null; o.end = Math.hypot(car.vx, car.vy) * 3.6; o.far = car.x; return o; };
  for (const id of ['m3', 'w201', 'lfa', 'gt3rs']) { const o = ride(id, 120, 0, 0.12), k = ride(id, 18, 0, 0.02), a = ride(id, 120, 0.2, 0);
    ok(o.met && o.swung > 60 && o.soon > 55 && o.lean < 30 && !o.over && k.swung < 30 && k.far > 25 && !a.met, `${id}: a block in the wall spins whoever rides it, and nobody else`, `at 120 km/h swung ${Math.round(o.swung)} degrees, ${Math.round(o.at)} to ${Math.round(o.soon)} km/h in a quarter of a second, ${Math.round(o.end)} in the end, leaning ${o.lean.toFixed(0)}; at 18 km/h turned ${Math.round(k.swung)}, ${Math.round(k.far)} m on; a hand off the wall it ${a.met ? 'meets' : 'misses'} them`); }
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
