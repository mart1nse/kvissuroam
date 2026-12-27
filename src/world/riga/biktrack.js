// The Biķernieki circuit as its modules here ask for it: a place by the lap (m, metres from the start line the way it is driven; q,
// metres to the right of the middle between its borders), the borders, and where any point is by the course. The course itself:
// src/race/bikernieki.json (tools/riga/bikernieki/lap.py), a station every 2 m; its borders and heights bikernieki-shape.json beside this.
import SHAPE from './bikernieki-shape.json';
import RX_SHAPE from './bikrx-shape.json';

// (whether bik-kerbs and bik-graffiti have a packed copy beside them, .ktx2 by tools/bake/ortho-ktx2.mjs's way: not made yet, so nothing asks for one)
export const PACKED = false;
function trackFrame(SHAPE) {
  const { L, R, y: HEIGHTS } = SHAPE, N = L.length, STEP = 2, LEN = N * STEP;
  const P = L.map((a, i) => [(a[0] + R[i][0]) / 2, (a[1] + R[i][1]) / 2]);
  const HW = new Float32Array(N), RX = new Float32Array(N), RZ = new Float32Array(N);        // (half its width; the way to the right)
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < N; i++) {
    const dx = R[i][0] - L[i][0], dz = R[i][1] - L[i][1], l = Math.sqrt(dx * dx + dz * dz);
    HW[i] = l / 2; RX[i] = dx / l; RZ[i] = dz / l;
    x0 = Math.min(x0, P[i][0]); x1 = Math.max(x1, P[i][0]); z0 = Math.min(z0, P[i][1]); z1 = Math.max(z1, P[i][1]);
  }
  const BOX = [x0 - 60, z0 - 60, x1 + 60, z1 + 60];
  const inBox = (x, z, r = 0) => x > BOX[0] - r && x < BOX[2] + r && z > BOX[1] - r && z < BOX[3] + r;

  const wrap = (i) => ((i % N) + N) % N;
  function half(m) { const s = m / STEP, k = Math.floor(s), f = s - k; return HW[wrap(k)] * (1 - f) + HW[wrap(k + 1)] * f; }
  // m metres along the lap, q to the right of its middle: [x, z, the way along (x, z)]
  function at(m, q) {
    const s = m / STEP, k = Math.floor(s), f = s - k, i = wrap(k), j = wrap(k + 1), ux = RX[i] + (RX[j] - RX[i]) * f, uz = RZ[i] + (RZ[j] - RZ[i]) * f, l = Math.sqrt(ux * ux + uz * uz) || 1;
    return [P[i][0] + (P[j][0] - P[i][0]) * f + (ux / l) * q, P[i][1] + (P[j][1] - P[i][1]) * f + (uz / l) * q, uz / l, -ux / l];
  }
  // its right (side 1) or left (-1) border there, d metres further out: [x, z, the way out (x, z)]
  function border(m, side, d = 0) {
    const s = m / STEP, k = Math.floor(s), f = s - k, i = wrap(k), j = wrap(k + 1), B = side > 0 ? R : L, ux = (RX[i] + (RX[j] - RX[i]) * f) * side, uz = (RZ[i] + (RZ[j] - RZ[i]) * f) * side, l = Math.sqrt(ux * ux + uz * uz) || 1;
    return [B[i][0] + (B[j][0] - B[i][0]) * f + (ux / l) * d, B[i][1] + (B[j][1] - B[i][1]) * f + (uz / l) * d, ux / l, uz / l];
  }

  // where (x, z) is by the course: its nearest station, metres along (m), metres to the right of the middle (q), metres past the nearer
  // border (out, <= 0 on the tarmac); i -1 where the course is over 24 m off. The one answer object is used again by the next call
  const CELL = 12, grid = new Map(), key = (c, r) => c * 100003 + r;
  for (let i = 0; i < N; i++) {
    const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
    for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
  }
  const near = { i: -1, m: 0, q: 0, out: Infinity };
  function find(x, z) {
    near.i = -1; near.out = Infinity;
    const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
    if (!a) return near;
    let best = Infinity, b = -1;
    for (let j = 0; j < a.length; j++) { const i = a[j], dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; b = i; } }
    const dx = x - P[b][0], dz = z - P[b][1];
    near.i = b; near.m = b * STEP + dx * RZ[b] - dz * RX[b]; near.q = dx * RX[b] + dz * RZ[b]; near.out = Math.abs(near.q) - HW[b];
    return near;
  }
  return { L, R, HEIGHTS, N, STEP, LEN, P, HW, RX, RZ, BOX, inBox, half, at, border, find };
}
export const CIRCUIT = trackFrame(SHAPE);
export const { L, R, HEIGHTS, N, STEP, LEN, P, HW, RX, RZ, BOX, inBox, half, at, border, find } = CIRCUIT;
// the rallycross track inside it (tools/riga/bikernieki/rx/course.py), the same questions asked of its own course
export const RXT = trackFrame(RX_SHAPE);

// is (x, z) inside the ring?
export function inRing(ring, x, z) {
  let c = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i], b = ring[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}
