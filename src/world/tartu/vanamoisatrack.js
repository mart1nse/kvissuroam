// The Vanamõisa ringrada as its modules ask for it: a place by the lap (metres along it from the line, metres off its middle, + left) and where any point
// is by the course. The course itself: src/race/vanamoisa.json (tools/tartu/vanamoisa/course.py), here at a point a metre, anticlockwise.
import { COURSE, HW, NORM } from '../../race/vanamoisacourse.js';

export const P = COURSE.pts, N = P.length;
export { COURSE, HW, NORM };
const wrap = (i) => ((i % N) + N) % N;
// m metres along the lap, off to the left of its middle (- right): [x, z, the way along (x, z)]
export function at(m, off = 0) {
  const k = Math.floor(m), f = m - k, i = wrap(k), j = (i + 1) % N, nx = NORM[i][0] + (NORM[j][0] - NORM[i][0]) * f, nz = NORM[i][1] + (NORM[j][1] - NORM[i][1]) * f, l = Math.sqrt(nx * nx + nz * nz) || 1;
  return [P[i][0] + (P[j][0] - P[i][0]) * f - (nx / l) * off, P[i][1] + (P[j][1] - P[i][1]) * f - (nz / l) * off, nz / l, -nx / l];
}
// its left (side 1) or right (-1) edge there, d metres further out
export function border(m, side, d = 0) {
  const k = Math.floor(m), f = m - k, i = wrap(k), w = HW[i] + (HW[(i + 1) % N] - HW[i]) * f;
  return at(m, side * (w + d));
}

// where (x, z) is by the course: the nearest middle point and metres past the nearer edge (<= 0 on the tarmac); i -1 where the course is over
// some 16 m off. The one answer object is used again by the next call
const CELL = 8, grid = new Map(), key = (c, r) => c * 100003 + r;
for (let i = 0; i < N; i++) {
  const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
  for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr), a = grid.get(k); if (a) a.push(i); else grid.set(k, [i]); }
}
const near = { i: -1, off: 0, out: Infinity };
export function find(x, z) {
  near.i = -1; near.out = Infinity;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  let best = Infinity, bi = -1;
  for (let j = 0; j < a.length; j++) { const i = a[j], dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const along = (x - P[bi][0]) * NORM[bi][0] + (z - P[bi][1]) * NORM[bi][1];
  near.i = bi; near.off = -along; near.out = Math.abs(along) - HW[bi];
  return near;
}
