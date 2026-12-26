// Where the spectators' blue pipe railing runs on the bank outside the wide bend (Martin's photos of the circuit; 22 Dec
// 2026): 3.4 m behind the outermost rail or covered wall of the lap's points 112 to 198, or 8 m off the tarmac where no rail stands, in
// steps of the railing's 2 m. What stands along it (life.js) and what keeps off the trodden ground there (plants.js) ask here.
import AHVENISTO from '../../race/ahvenisto.json';
import SHAPE from './ahvenisto-shape.json';
import RAILS from './rails.js';
import { COVER_RUNS } from './seen.js';

const P = AHVENISTO.pts, HW = AHVENISTO.hw, { L, R } = SHAPE;
const NORM = P.map((_, i) => { const dx = R[i][0] - L[i][0], dz = R[i][1] - L[i][1], d = Math.hypot(dx, dz) || 1; return [dx / d, dz / d]; });
let line = null;
export function bankRail() {
  if (line) return line;
  const at = [], C = [95, 215];                          // (the paddock's middle: the bank lies away from it)
  for (let i = 112; i <= 198; i++) {
    const [nx, nz] = NORM[i], o = (P[i][0] - C[0]) * nx + (P[i][1] - C[1]) * nz > 0 ? 1 : -1;
    let far = HW[i] + 4.6;
    for (const run of [...RAILS.runs, ...COVER_RUNS]) for (const q of run.pts) {
      const x = q[0] - P[i][0], z = q[1] - P[i][1], d = o * (x * nx + z * nz);
      if (Math.abs(x * nz - z * nx) < 3 && d > far && d < 24) far = d;
    }
    at.push([P[i][0] + o * nx * (far + 3.4), P[i][1] + o * nz * (far + 3.4)]);
  }
  const even = at.map((_, k) => { let x = 0, z = 0, n = 0; for (let q = Math.max(0, k - 5); q <= Math.min(at.length - 1, k + 5); q++) { x += at[q][0]; z += at[q][1]; n++; } return [x / n, z / n]; });
  line = [[...even[0]]];
  for (let k = 1; k < even.length; k++) for (;;) {
    const p = line[line.length - 1], x = even[k][0] - p[0], z = even[k][1] - p[1], l = Math.hypot(x, z);
    if (l < 2) break;
    line.push([p[0] + x / l * 2, p[1] + z / l * 2]);
  }
  return line;
}
// is (x, z) on the ground trodden bare along it: 0.5 m before it, 1.7 m behind, ragged
let cells = null;
export function trodden(x, z) {
  if (!cells) {
    cells = new Set();
    const w = bankRail();
    for (let k = 0; k + 1 < w.length; k++) {
      const dx = (w[k + 1][0] - w[k][0]) / 2, dz = (w[k + 1][1] - w[k][1]) / 2;
      let nx = -dz, nz = dx; if ((w[k][0] - 95) * nx + (w[k][1] - 215) * nz < 0) { nx = -nx; nz = -nz; }
      for (let u = 0; u < 2; u += 0.25) for (let o = -0.5; o <= 1.7 + 0.5 * Math.sin(k * 1.7); o += 0.25) cells.add(Math.floor((w[k][0] + dx * u + nx * o) * 2) * 65536 + Math.floor((w[k][1] + dz * u + nz * o) * 2));
    }
  }
  return cells.has(Math.floor(x * 2) * 65536 + Math.floor(z * 2));
}

// The white boards west of the paddock's loop (paddock.js), at the face of the wall that holds the bank up (FACE in
// tools/fin/ahvenisto-drift-ground.py), and the flat terrace 7 m deep before them where the bleachers stand: trodden too, and
// so are 3.5 m of the bank's top behind them: the plants' own heights are 4 m apart, so by a wall of 2.7 m they would hang in
// the air or stick out through the boards.
export const BOARDS = [[-41.9, 101.9], [-85.7, 24.4]];
export function onTerrace(x, z) {
  const [a, b] = BOARDS, l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
  const u = (x - a[0]) * ux + (z - a[1]) * uz, v = (z - a[1]) * ux - (x - a[0]) * uz;
  return u > -1 && u < l + 1 && v > -3.5 && v < 7;
}
