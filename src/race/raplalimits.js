// Track limits on Rapla's kart track (KART) that cost time, shared by the page (race.js) and the server (worker/index.js).
//
// Martin, 14 Dec 2026: "in rapla kart. is it possible to make the 2s penalty be that all four wheels of that specific
// part are over the white line? lets have like 20cm that you can beyond the white line. and then if more far than more
// seconds etc". The lap's edges lie on the painted white lines (tools/race/rapla-edges.py), so: a car with all four of
// its wheels more than FREE metres past a white line, the one of them nearest the track counting, has LIGHT seconds on
// its lap, and PEN when that wheel is more than FREE + STEP past it. Either side of the track; a kerb is past the line
// as the grass is. Once a lap for each part of the lap, the bigger of the two (a part first left a little and then far:
// the difference more).
//
// The parts: the lap cut at the middle of each straight piece between two bends, so a part is one bend with half of
// the straight before it and after it, and a car that runs wide out of a bend is charged for that bend once.
//
// Where Martin drew a blue line further out (19 Dec 2026, raplarelax.js) the limit is that line instead.
//
// Every white line counts, the right one along the start straight too (Martin, 18 Dec 2026, of a car in the pit lane on
// the far side of the grid's wrapped bundles: "make sure i cant go over the line on the other side of the tire barrier.
// make red line track limits"): the pit lane and the paddock's mouth beyond it are past the line as the grass is. (Until
// then the right side from lap point 475 over the line to 36, where the pit lane's and the paddock's tarmac joins, was
// free, as the tarmac's feel still has it in src/world/rpl/kart.js FEEL_KEEP.)
import { RELAX } from './raplarelax.js';
export const FREE = 0.2;               // m a car's innermost wheel may be past the white line
export const STEP = 1;                 // m further that cost LIGHT; past that, PEN
export const LIGHT = 2, PEN = 5;       // s
export const DEEP = 12;                // m past the line and no further (a car out there is beside another part of the lap)
const W = 5;                           // lap points either side for the chord (the points are 2 m apart)
const BOW = 0.25;                      // m the chord's middle lies to one side before that is a bend
const MIN_RUN = 3;                     // lap points: a shorter run is no bend
const JUMP = 40;                       // m: a step longer than this (a car put somewhere else) starts the search anew

// the lap points each part begins at, rising
export function partsOf(P) {
  const N = P.length, side = new Int8Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i - W + N) % N], b = P[(i + W) % N], q = P[(i + 1) % N], o = P[(i - 1 + N) % N];
    const tx = q[0] - o[0], tz = q[1] - o[1], l = Math.hypot(tx, tz) || 1;
    const bow = ((a[0] + b[0]) / 2 - P[i][0]) * (tz / l) + ((a[1] + b[1]) / 2 - P[i][1]) * (-tx / l);
    side[i] = Math.abs(bow) >= BOW ? Math.sign(bow) : 0;
  }
  let s0 = 0;
  while (s0 < N && side[s0] === side[(s0 - 1 + N) % N]) s0++;
  const bends = [];
  for (let k = 0; k < N;) {
    const i0 = (s0 + k) % N, sd = side[i0];
    let n = 1;
    while (n < N - k && side[(i0 + n) % N] === sd) n++;
    if (sd && n >= MIN_RUN) bends.push([i0, (i0 + n - 1) % N]);
    k += n;
  }
  // (between one bend's end and the next one's beginning: the middle)
  return bends.map(([, e], k) => { const b = bends[(k + 1) % bends.length][0]; return (e + Math.round(((b - e + N) % N) / 2)) % N; }).sort((p, q) => p - q);
}

// lap: { pts, hw } (src/race/rapla.json). A car is given as its middle, its heading (yaw: the way it points is sin(yaw),
// -cos(yaw)) and dims = [a, b, h]: metres from its middle to the front and to the rear axle and half its track.
export const raplaLimits = (lap) => trackLimits(lap, { relax: RELAX });

// The ground drawn lines give a track. lines: each [x, z] points from one place on an edge round to another on the same edge; EX, EZ: the two
// edges, x and z of every lap point (the lines' sides are found by them); beside: see trackLimits. Each line is kept with its side, its lap points,
// and as one closed shape with the edge between its ends. What comes back is asked with the metres d (over 0) a place beside lap point i is past
// edge k: under 0 on such ground, else d or, where that is less, the metres past the line.
export function drawnGround(lines, EX, EZ, beside = 3) {
  const N = EX[0].length;
  const relax = lines.map((c) => {
    let k = 0, ia = 0, ib = 0, da = Infinity, db = Infinity;
    for (let s = 0; s < 2; s++) for (let i = 0; i < N; i++) {
      const a = (EX[s][i] - c[0][0]) ** 2 + (EZ[s][i] - c[0][1]) ** 2, b = (EX[s][i] - c[c.length - 1][0]) ** 2 + (EZ[s][i] - c[c.length - 1][1]) ** 2;
      if (a < da) { da = a; k = s; ia = i; }
      if (b < db) { db = b; ib = i; }
    }
    // (the shorter way round the lap between its ends, over the start line too)
    const ahead = (ib - ia + N) % N, on = ahead <= N / 2, from = on ? ia : ib, span = on ? ahead : N - ahead, poly = c.slice();
    for (let i = ib; i !== ia; i = (i + (on ? -1 : 1) + N) % N) poly.push([EX[k][i], EZ[k][i]]);
    poly.push([EX[k][ia], EZ[k][ia]]);
    // (its box: a point outside it is outside the shape, and is not asked corner by corner)
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const q of poly) { x0 = Math.min(x0, q[0]); z0 = Math.min(z0, q[1]); x1 = Math.max(x1, q[0]); z1 = Math.max(z1, q[1]); }
    return { k, from, span, poly, c, x0, z0, x1, z1 };
  });
  const inside = (poly, x, z) => {
    let o = false;
    for (let a = 0, b = poly.length - 1; a < poly.length; b = a++) {
      // (read by index: taken apart as `[xa, za]` each corner made garbage, 18 KB a frame of a lap, 19 Dec 2026)
      const pa = poly[a], pb = poly[b], xa = pa[0], za = pa[1], xb = pb[0], zb = pb[1];
      if ((za > z) !== (zb > z) && x < xa + (xb - xa) * (z - za) / (zb - za)) o = !o;
    }
    return o;
  };
  const toLine = (c, x, z) => {
    let best = Infinity;
    for (let j = 0; j + 1 < c.length; j++) {
      const ax = c[j][0], az = c[j][1], bx = c[j + 1][0] - ax, bz = c[j + 1][1] - az, px = x - ax, pz = z - az;
      const t = Math.max(0, Math.min(1, (px * bx + pz * bz) / (bx * bx + bz * bz || 1))), qx = px - bx * t, qz = pz - bz * t;
      best = Math.min(best, qx * qx + qz * qz);
    }
    return Math.sqrt(best);
  };
  return (k, i, x, z, d) => {
    for (const r of relax) {
      if (r.k !== k) continue;
      if (x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1 && inside(r.poly, x, z)) return -0.01;
      if ((i - r.from + beside + N) % N <= r.span + 2 * beside) d = Math.min(d, toLine(r.c, x, z));
    }
    return d;
  };
}

// The same rule for another track (Ahvenisto, ahvlimits.js): relax its blue lines (none), free the metres a wheel may be
// past the line on a bend's inside (FREE as Rapla's), outMore the metres more it may be past the white line on the outside
// of the part's bend (a drawn line has none: it says itself how far out the track goes). The metres given out are taken
// less those, so FREE, STEP and DEEP read the same for every track. beside: lap points before and after a drawn line's own at which
// the metres past it are still counted from it (ground that bulges back past the line's beginning, round a bend, is nearest them).
export function trackLimits(lap, { relax: RELAXED = [], free = FREE, outMore = 0, beside = 3, two = false } = {}) {
  const P = lap.pts, N = P.length, HW = Array.isArray(lap.hw) ? lap.hw : P.map(() => lap.hw);
  // (the right of the lap's way, as kart.js NORM: z grows south)
  const NX = new Float64Array(N), NZ = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    NX[i] = -dz / l; NZ[i] = dx / l;
  }
  // each side's white line: [right, left] as x, z of every lap point
  const EX = [new Float64Array(N), new Float64Array(N)], EZ = [new Float64Array(N), new Float64Array(N)];
  for (let i = 0; i < N; i++) for (let k = 0; k < 2; k++) { const s = k ? -1 : 1; EX[k][i] = P[i][0] + NX[i] * s * HW[i]; EZ[k][i] = P[i][1] + NZ[i] * s * HW[i]; }
  // the ground Martin's blue lines give the track (raplarelax.js)
  const drawn = drawnGround(RELAXED, EX, EZ, beside);
  const starts = partsOf(P), K = new Int8Array(N);
  for (let i = 0, k = starts.length - 1; i < N; i++) { while (starts[(k + 1) % starts.length] === i) k = (k + 1) % starts.length; K[i] = k; }
  // each part's inside: the side its points' chords bow to most (0 right, 1 left, as EX / EZ)
  const IN = new Int8Array(starts.length);
  if (outMore) {
    const bowSum = new Float64Array(starts.length);
    for (let i = 0; i < N; i++) {
      const a = P[(i - W + N) % N], b = P[(i + W) % N];
      bowSum[K[i]] += ((a[0] + b[0]) / 2 - P[i][0]) * NX[i] + ((a[1] + b[1]) / 2 - P[i][1]) * NZ[i];
    }
    for (let k = 0; k < starts.length; k++) IN[k] = bowSum[k] >= 0 ? 0 : 1;
  }
  const SHIFT = free - FREE;
  let last = -1, metres = -1;
  function nearest(x, z, hint) {
    let best = -1, bd = Infinity;
    const from = hint >= 0 ? hint - 40 : 0, to = hint >= 0 ? hint + 40 : N - 1;
    for (let j = from; j <= to; j++) {
      const i = (j + N) % N, d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }
  // m the point is past side k's line (under 0: on the track's side of it), along the pieces three lap points either way
  // (reach: on that ground, metres past the white line that still count as the track; the drift score's DRIFT_REACH;
  // more: metres the white line itself is moved out by, a bend's outside)
  function past(k, i, x, z, reach = Infinity, more = 0) {
    const X = EX[k], Z = EZ[k], s = k ? -1 : 1;
    let best = Infinity, sign = 1;
    for (let j = i - 3; j < i + 3; j++) {
      const a = (j + N) % N, b = (a + 1) % N, bx = X[b] - X[a], bz = Z[b] - Z[a], px = x - X[a], pz = z - Z[a];
      const t = Math.max(0, Math.min(1, (px * bx + pz * bz) / (bx * bx + bz * bz || 1))), qx = px - bx * t, qz = pz - bz * t, d = qx * qx + qz * qz;
      if (d < best) { best = d; sign = (bx * pz - bz * px) * s >= 0 ? 1 : -1; }
    }
    const d = Math.sqrt(best) * sign - more;
    // (Martin's blue lines: on the ground between one and the white line the car is on the track; past one, the metres
    // are counted from it)
    if (d + more > reach) return d;
    return d > 0 ? drawn(k, i, x, z, d) : d;
  }
  // m the car's innermost wheel is past a white line: under 0 while any wheel is on the track's side of it
  // (two: m the second of its wheels is, as two past the line are enough there: Biķernieki, biklimits.js. `metres` stays the innermost wheel's:
  // whether the car is still on the track at all)
  function least(x, z, yaw, dims, hint = -1, reach = Infinity) {
    let i = nearest(x, z, hint);
    if (hint >= 0 && Math.abs(((i - hint + N + N / 2) % N) - N / 2) >= 38) i = nearest(x, z, -1);
    last = i;
    const lat = (x - P[i][0]) * NX[i] + (z - P[i][1]) * NZ[i];
    // (its middle is between the lines, as nearly always)
    if (Math.abs(lat) < HW[i] - (two ? 3 : 0)) return metres = -1;
    const k = lat >= 0 ? 0 : 1, more = outMore && k !== IN[K[i]] ? outMore : 0;
    const fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = -fz, rz = fx, [a, b, h] = dims;
    let m = Infinity, m1 = -Infinity, m2 = -Infinity;
    for (let w = 0; w < 4; w++) {
      const u = w < 2 ? a : -b, v = w & 1 ? h : -h, d = past(k, i, x + fx * u + rx * v, z + fz * u + rz * v, reach, more);
      if (d < m) m = d;
      if (d > m1) { m2 = m1; m1 = d; } else if (d > m2) m2 = d;
    }
    metres = m - SHIFT;
    return two ? m2 - SHIFT : metres;
  }
  // how far the car is over a line with all four wheels (two: with two): null, or [part, m the innermost of them is past the line]
  function over(x, z, yaw, dims, hint = -1) {
    const m = least(x, z, yaw, dims, hint);
    return m > 0 && m < DEEP ? [K[last], m] : null;
  }
  // the seconds of a drive (xs, zs, yaws: its samples), margin metres more before anything counts
  function penIn(xs, zs, yaws, dims, margin = 0) {
    const worst = new Float64Array(starts.length);
    let h = -1;
    for (let i = 0; i < xs.length; i++) {
      if (i && Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > JUMP) h = -1;
      const o = over(xs[i], zs[i], yaws[i], dims, h);
      h = last;
      if (o && o[1] > worst[o[0]]) worst[o[0]] = o[1];
    }
    let s = 0;
    for (const d of worst) s += d > FREE + STEP + margin ? PEN : d > FREE + margin ? LIGHT : 0;
    return s;
  }
  return { over, least, penIn, starts, part: (i) => K[i], get last() { return last; }, get metres() { return metres; } };
}
// a car's dims from its figures (src/cars/specs.js; as physics.js has its wheels)
// (a car nobody knows the figures of is taken as the 190E)
export const DIMS = [1.25, 1.41, 0.714];
export const dimsOf = (spec) => !spec?.wheelbase ? DIMS : [spec.wheelbase * spec.cgFront, spec.wheelbase * (1 - spec.cgFront), spec.track / 2];
