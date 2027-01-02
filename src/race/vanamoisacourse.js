// The Vanamõisa ringrada's course at a metre a point, the shape the rallycross kind of lap takes (src/race/rxrules.js): points in driving
// order, both borders, the line, two checkpoints. The file (src/race/vanamoisa.json, tools/tartu/vanamoisa/course.py) has a point every
// two metres and the tarmac's half width there; the page and the server both make the rest here, so both judge by the same figures.
import C from './vanamoisa.json';

const M = C.pts.length, cm = (v) => Math.round(v * 100) / 100;
const pts = [], hw = [];
for (let i = 0; i < M; i++) {
  const [a, b, c, d] = [C.pts[(i + M - 1) % M], C.pts[i], C.pts[(i + 1) % M], C.pts[(i + 2) % M]], e = C.hw[i], f = C.hw[(i + 1) % M];
  pts.push(b, [cm((9 * (b[0] + c[0]) - a[0] - d[0]) / 16), cm((9 * (b[1] + c[1]) - a[1] - d[1]) / 16)]);
  hw.push(e, cm((e + f) / 2));
}
const N = pts.length, L = [], R = [];
// each point's way to the right of the way driven
const NORM = pts.map((_, i) => { const a = pts[(i + N - 1) % N], b = pts[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz) || 1; return [-dz / l, dx / l]; });
for (let i = 0; i < N; i++) {
  const [x, z] = pts[i], [nx, nz] = NORM[i], w = hw[i];
  L.push([cm(x - nx * w), cm(z - nz * w)]); R.push([cm(x + nx * w), cm(z + nz * w)]);
}
export const COURSE = { name: C.name, pts, L, R, finish: 0, checkpoints: [1700, 3080] };
export { hw as HW, NORM };
