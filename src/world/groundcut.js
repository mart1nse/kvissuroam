// The ground set anew inside outlines (a tunnel's mouth in a hillside, src/world/hel/tunnels.js): clean edges along each outline, whatever squares the
// ground is drawn in (2 m, a phone's 4), so a hill can end at a wall and not in a ramp from one row of heights to the next.
// `world.groundCuts(step)`: for ground drawn in squares of `step` m, a list of { q: four corners [x, z] in order round a rectangle, y(x, z): the ground's
// height in it }. terrain.js asks when it makes a tile: the triangles that reach into an outline are taken out of the tile's list and come back cut along it,
// with corners of their own at the end of the tile's lists. Nothing of it runs for a tile that no outline touches.

// is an outline over a square of ground
const over = (q, x0, z0, x1, z1) => Math.min(q[0][0], q[1][0], q[2][0], q[3][0]) < x1 && Math.max(q[0][0], q[1][0], q[2][0], q[3][0]) > x0
  && Math.min(q[0][1], q[1][1], q[2][1], q[3][1]) < z1 && Math.max(q[0][1], q[1][1], q[2][1], q[3][1]) > z0;
// (inside a rectangle, or no more than `by` m past one of its sides)
const within = (q, x, z, by) => {
  const way = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0 ? 1 : -1;
  for (let e = 0; e < 4; e++) {
    const a = q[e], b = q[(e + 1) % 4], dx = b[0] - a[0], dz = b[1] - a[1];
    if (way * (dx * (z - a[1]) - dz * (x - a[0])) < -by * Math.sqrt(dx * dx + dz * dz)) return false;
  }
  return true;
};

// Points are [x, y, z, nx, ny, nz]; a line from a to b, inside to its left or right as `way` says. The part of a polygon on one side.
function half(P, a, b, way, inside) {
  const nx = -(b[1] - a[1]) * way, nz = (b[0] - a[0]) * way, out = [], d = P.map((p) => ((p[0] - a[0]) * nx + (p[2] - a[1]) * nz) * (inside ? 1 : -1));
  for (let i = 0; i < P.length; i++) {
    const j = (i + 1) % P.length;
    if (d[i] >= 0) out.push(P[i]);
    if ((d[i] > 0 && d[j] < 0) || (d[i] < 0 && d[j] > 0)) { const t = d[i] / (d[i] - d[j]); out.push(P[i].map((v, k) => v + (P[j][k] - v) * t)); }
  }
  return out;
}

// what of a polygon lies outside a rectangle, as polygons; the part inside goes on `rest`
function outside(P, q, rest) {
  const way = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0 ? 1 : -1, out = [];
  for (let e = 0; e < 4 && P.length > 2; e++) {
    const a = q[e], b = q[(e + 1) % 4], o = half(P, a, b, way, false);
    if (o.length > 2) out.push(o);
    P = half(P, a, b, way, true);
  }
  if (P.length > 2) rest.push(P);
  return out;
}

// a corner on an outline's own ground, with its normal
function laid(x, z, y) {
  const e = 0.3, dx = (y(x + e, z) - y(x - e, z)) / (2 * e), dz = (y(x, z + e) - y(x, z - e)) / (2 * e), l = Math.sqrt(dx * dx + 1 + dz * dz) / 32767;
  return [x, y(x, z), z, -dx / l, 1 / l, -dz / l];
}

// pos (three figures a corner), nor (four, 16 bits), uv: a tile's lists, seg cells to a side; C: the cells of one of its squares (groundlod.js draws those an
// outline touches by the lists given here, the others by its own). Null where no outline touches it, else its lists with the new corners at their end and
// `squares`: the triangles of each square touched, by its number. In steps (late(): the step has had its time), a square in each.
export function* cutGround(cuts, pos, nor, uv, x0, z0, size, seg, C, late) {
  const Q = cuts.filter((c) => over(c.q, x0, z0, x0 + size, z0 + size));
  if (!Q.length) return null;
  const P = [], N = [], squares = new Map(), n0 = pos.length / 3, n = seg / C, side = size / n;
  const to = (v, o) => Math.max(0, Math.min(n - 1, Math.floor((v - o) / side)));
  for (const { q } of Q) {
    const i1 = to(Math.max(q[0][0], q[1][0], q[2][0], q[3][0]), x0), j1 = to(Math.max(q[0][1], q[1][1], q[2][1], q[3][1]), z0);
    for (let j = to(Math.min(q[0][1], q[1][1], q[2][1], q[3][1]), z0); j <= j1; j++) for (let i = to(Math.min(q[0][0], q[1][0], q[2][0], q[3][0]), x0); i <= i1; i++) squares.set(j * n + i, null);
  }
  for (const k of squares.keys()) {
    if (late()) yield;
    squares.set(k, cutSquare(Q, pos, nor, seg + 1, (k % n) * C, Math.floor(k / n) * C, C, n0, P, N, x0, z0, side));
  }
  if (late()) yield;
  return joined(P, N, pos, nor, uv, x0, z0, size, squares);
}
// one square of a tile: its triangles, asked only of the outlines that reach into it
function cutSquare(Q, pos, nor, nv, i0, j0, C, n0, P, N, x0, z0, side) {
  const I = [], x = x0 + (i0 / C) * side, z = z0 + (j0 / C) * side, near = Q.filter((c) => over(c.q, x - 0.01, z - 0.01, x + side + 0.01, z + side + 0.01));
  for (let j = j0; j < j0 + C; j++) for (let i = i0; i < i0 + C; i++) {
    const p = j * nv + i;
    cutOne(near, pos, nor, p, p + nv, p + 1, n0, P, N, I);
    cutOne(near, pos, nor, p + 1, p + nv, p + nv + 1, n0, P, N, I);
  }
  return Uint32Array.from(I);
}
function joined(P, N, pos, nor, uv, x0, z0, size, squares) {
  const n0 = pos.length / 3, m = P.length / 3, pos2 = new Float32Array((n0 + m) * 3), nor2 = new Int16Array((n0 + m) * 4), uv2 = new Float32Array((n0 + m) * 2);
  pos2.set(pos); pos2.set(P, pos.length);
  nor2.set(nor);
  for (let i = 0; i < N.length; i++) nor2[4 * n0 + i] = Math.round(N[i]);
  uv2.set(uv);
  for (let i = 0; i < m; i++) { uv2[2 * (n0 + i)] = (P[3 * i] - x0) / size; uv2[2 * (n0 + i) + 1] = 1 - (P[3 * i + 2] - z0) / size; }
  return { pos: pos2, nor: nor2, uv: uv2, squares };
}
// one triangle (a, b, c) of a tile: whole on the list I, or cut, its new corners on P and N
function cutOne(Q, pos, nor, a, b, c, n0, P, N, I) {
  const xa = pos[3 * a], xb = pos[3 * b], xc = pos[3 * c], za = pos[3 * a + 2], zb = pos[3 * b + 2], zc = pos[3 * c + 2];
  const lx = Math.min(xa, xb, xc), hx = Math.max(xa, xb, xc), lz = Math.min(za, zb, zc), hz = Math.max(za, zb, zc);
  const at = (k) => [pos[3 * k], pos[3 * k + 1], pos[3 * k + 2], nor[4 * k], nor[4 * k + 1], nor[4 * k + 2]];
  let left = null;
  const done = [];
  for (const { q, y } of Q) {
    if (!over(q, lx, lz, hx, hz)) continue;
    const next = [], rest = [];
    for (const p of left || [[at(a), at(b), at(c)]]) next.push(...outside(p, q, rest));
    for (const p of rest) done.push(p.map((v) => laid(v[0], v[2], y)));
    left = next;
  }
  if (left === null) { I.push(a, b, c); return; }
  for (const p of [...left, ...done]) {
    const k = n0 + P.length / 3;
    for (const v of p) { P.push(v[0], v[1], v[2]); N.push(v[3], v[4], v[5], 0); }
    for (let i = 2; i < p.length; i++) I.push(k, k + i - 1, k + i);
  }
}

// what lies on the ground by the map's own heights (a pavement, src/world/tln/pave.js; its places from ox, oz) climbs such a step: its triangles without those
// that do. In steps, as above
export function* offSteps(cuts, pos, index, ox, oz, size, late) {
  const Q = cuts.filter((c) => over(c.q, ox, oz, ox + size, oz + size));
  if (!Q.length) return index;
  if (late()) yield;
  const out = new index.constructor(index.length);
  let n = 0;
  for (let t = 0; t < index.length; t += 6144) { n = kept(Q, pos, index, t, Math.min(index.length, t + 6144), ox, oz, out, n); if (late()) yield; }
  return n === index.length ? index : out.slice(0, n);
}
function kept(Q, pos, index, t, end, ox, oz, out, n) {
  for (; t < end; t += 3) {
    const a = 3 * index[t], b = 3 * index[t + 1], c = 3 * index[t + 2], ya = pos[a + 1], yb = pos[b + 1], yc = pos[c + 1];
    if ((ya - yb > 0.5 || yb - ya > 0.5 || yb - yc > 0.5 || yc - yb > 0.5 || ya - yc > 0.5 || yc - ya > 0.5) && byStep(Q, pos, a, b, c, ox, oz)) continue;
    out[n++] = index[t]; out[n++] = index[t + 1]; out[n++] = index[t + 2];
  }
  return n;
}
const byStep = (Q, pos, a, b, c, ox, oz) => Q.some(({ q }) => within(q, ox + (pos[a] + pos[b] + pos[c]) / 3, oz + (pos[a + 2] + pos[b + 2] + pos[c + 2]) / 3, 0.5)
  || within(q, ox + pos[a], oz + pos[a + 2], 0.5) || within(q, ox + pos[b], oz + pos[b + 2], 0.5) || within(q, ox + pos[c], oz + pos[c + 2], 0.5));
