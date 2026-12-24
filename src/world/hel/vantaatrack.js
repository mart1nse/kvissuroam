// Vantaa's kart track as its modules here ask for it: a place by the lap (metres along it, metres off), its borders, and where
// any point is by the course. The course itself: src/race/vantaa.json (tools/hel/vantaa/course.py), a point a metre, anticlockwise.
import VK from '../../race/vantaa.json';
import { VANTAA_LAP } from '../../race/vantaalap.js';

export const P = VANTAA_LAP.pts, N = P.length, HW = VANTAA_LAP.hw;
export const NX = new Float32Array(N), NZ = new Float32Array(N);         // (the way to the left, square to the lap)
for (let i = 0; i < N; i++) { const l = 2 * HW[i] || 1; NX[i] = (VK.L[i][0] - VK.R[i][0]) / l; NZ[i] = (VK.L[i][1] - VK.R[i][1]) / l; }
export const CENTRE = [P.reduce((s, p) => s + p[0], 0) / N, P.reduce((s, p) => s + p[1], 0) / N];

const wrap = (i) => ((i % N) + N) % N;
export const half = (m) => HW[wrap(Math.round(m))];
// m metres along the lap, off to the left of its middle (- right): [x, z, the way along (x, z)]
export function at(m, off) {
  const k = Math.floor(m), f = m - k, i = wrap(k), j = (i + 1) % N, nx = NX[i] + (NX[j] - NX[i]) * f, nz = NZ[i] + (NZ[j] - NZ[i]) * f, l = Math.sqrt(nx * nx + nz * nz) || 1;
  return [P[i][0] + (P[j][0] - P[i][0]) * f + (nx / l) * off, P[i][1] + (P[j][1] - P[i][1]) * f + (nz / l) * off, -nz / l, nx / l];
}
// its left (side 1) or right (-1) border there, d metres further out: [x, z, the way out (x, z)]
export function border(m, side, d = 0) {
  const k = Math.floor(m), f = m - k, i = wrap(k), j = (i + 1) % N, B = side > 0 ? VK.L : VK.R, nx = (NX[i] + (NX[j] - NX[i]) * f) * side, nz = (NZ[i] + (NZ[j] - NZ[i]) * f) * side, l = Math.sqrt(nx * nx + nz * nz) || 1;
  return [B[i][0] + (B[j][0] - B[i][0]) * f + (nx / l) * d, B[i][1] + (B[j][1] - B[i][1]) * f + (nz / l) * d, nx / l, nz / l];
}

// how far the tarmac goes on past the border there (m): a hand's breadth or two mostly, a stride along the start straight, whose
// painted lines are the border, and in the run-offs. [side, from, to, m], eased in over 5 m (the air photo of 2026 laid out straight)
const PAST = 0.35, WIDER = [[1, 1236, 1346, 0.85], [-1, 1170, 1330, 0.6], [1, 60, 130, 0.45], [1, 693, 712, 0.8], [1, 725, 746, 0.7], [1, 868, 890, 1.75], [1, 937, 953, 1.5]];
const PAVED_OUT = { 1: new Float32Array(N).fill(PAST), '-1': new Float32Array(N).fill(PAST) };
for (const [side, from, to, m] of WIDER) for (let i = from - 5; i <= to + 5; i++) {
  const t = Math.min(1, (i - from + 5) / 5, (to + 5 - i) / 5), k = wrap(i), v = PAST + (m - PAST) * t * t * (3 - 2 * t);
  PAVED_OUT[side][k] = Math.max(PAVED_OUT[side][k], v);
}
export function tarmacEdge(m, side) { const k = Math.floor(m), f = m - k, a = PAVED_OUT[side]; return border(m, side, a[wrap(k)] * (1 - f) + a[wrap(k + 1)] * f); }

// where (x, z) is by the course: the nearest middle point, metres to the left of it, metres past the nearer border (<= 0 on the
// tarmac); i -1 where the course is over 16 m off. The one answer object is used again by the next call
const CELL = 8, grid = new Map(), key = (c, r) => c * 100003 + r;
for (let i = 0; i < N; i++) {
  const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
  for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
}
const near = { i: -1, off: 0, out: 0 };
export function find(x, z) {
  near.i = -1;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  let best = Infinity, bi = -1;
  for (let j = 0; j < a.length; j++) { const i = a[j], dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
  near.i = bi; near.off = off; near.out = Math.abs(off) - HW[bi];
  return near;
}

// is (x, z) inside the ring?
export function inRing(ring, x, z) {
  let c = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i], b = ring[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}
