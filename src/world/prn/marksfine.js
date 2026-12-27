// Pärnu's landmarks in the preview (PRN_PREVIEW), after Endla: the units of tools/prn/blender/marks.py laid round the map's
// own blocks, which keep their roofs and what stops a car.
//   - The Concert Hall: folded steel between tall strips of window, the foyer's glass round the west end, the white rim of
//     its slanting roof with the name on it; the walk that goes round its north and east side on columns and out along the
//     car park; the canopy over the doors; the low seats on the square.
//   - Tallinn Gate: its front to the moat under the round gable, its front to the town, the arch with its iron gate.
import { createLay, cropped } from './blend.js';
import { DRIVE_IN } from '../../city.js';

const yawOf = (n) => Math.atan2(n[0], n[1]);
// a line of points taken by its length: at(s) gives [x, z, the third figure], n(s) which way it looks (its left hand as one goes along it)
function line(pts, soft = 1.6) {
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const len = L[L.length - 1];
  const at = (s) => {
    s = Math.max(0, Math.min(len, s));
    let i = 1; while (i < pts.length - 1 && L[i] < s) i++;
    const k = (s - L[i - 1]) / (L[i] - L[i - 1] || 1), a = pts[i - 1], b = pts[i];
    return a.map((v, j) => v + (b[j] - v) * k);
  };
  const n = (s) => { const a = at(s - soft), b = at(s + soft), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; };
  return { len, at, n, of: (i) => L[i] };
}

// ------------------------------------------------------------------------------------------------ the Concert Hall
// the block's own outline, from its north side round the west end, along the south and back round the east: x, z, the roof's edge there
const HALL = [[2924.95, 1798.65, 24.76], [2917.9, 1799.7, 24.2], [2912.85, 1800.8, 23.38], [2910.65, 1802.05, 23.0], [2908.15, 1804.05, 22.59], [2906.65, 1806.2, 22.34], [2905.45, 1809.0, 22.13], [2905.15, 1812.8, 22.08],
  [2905.35, 1816.35, 22.1], [2905.9, 1820.85, 22.2], [2907.15, 1825.15, 22.25], [2908.45, 1828.25, 22.2], [2910.9, 1830.85, 22.15], [2913.1, 1833.0, 22.18], [2915.4, 1834.2, 22.31], [2918.95, 1835.15, 22.6],
  [2948.65, 1834.15, 25.81], [2954.4, 1833.95, 26.17], [2958.65, 1832.3, 26.35], [2960.35, 1831.35, 26.42], [2961.9, 1829.8, 26.48], [2963.95, 1826.2, 26.56], [2964.65, 1822.8, 26.58], [2965.35, 1818.1, 26.58], [2965.05, 1813.75, 26.56],
  [2964.7, 1809.85, 26.53], [2964.25, 1806.75, 26.5], [2963.3, 1803.0, 26.44], [2962.1, 1801.25, 26.39], [2960.3, 1799.65, 26.3], [2957.9, 1798.3, 26.19], [2954.75, 1797.75, 26.05], [2945.75, 1797.4, 25.66], [2924.95, 1798.65, 24.76]];
const Y = 2.0, OUT = 0.32, DECK = 4.6;                       // the units' ground, how far they stand before the block, the walk's floor over that ground
const W = { S: ['ksteel', 2.4], s: ['kmull', 1.2], w: ['kstrip0', 1.3], v: ['kstrip1', 1.3], G: ['kglass0', 3.6], H: ['kglass1', 3.6], D: ['kglass2', 3.6] };
// the bays as they come round the hall (the oblique photos of 2024): what stands on the ground, and what stands over the walk
const LOW = 'wsHsGsHsGHsDDsGsHsGsHSwsHSwSvswSSwSvSswSS', HIGH = 'wsvSwSHSwSvSSwswSSSwSvSwSSvswSSwSvSsw';
// the walk's lip from the car park's side round the east and along the north, and the arm it sends out to the west
const WALK = [[2963.6, 1829.9], [2966.9, 1826.4], [2969.2, 1820.4], [2970.0, 1812.5], [2969.6, 1804.4], [2967.4, 1798.7], [2963.0, 1795.3], [2957.0, 1794.3], [2945.8, 1794.4], [2925.0, 1795.7], [2915.0, 1797.2], [2908.2, 1798.2]];
const ARM = [[2908.2, 1798.2], [2870.3, 1801.2]];
const SEATS = [[[2885.7, 1827.9], [2887.0, 1829.8], [2888.1, 1831.8], [2888.0, 1833.4], [2886.9, 1835.0]], [[2889.0, 1818.5], [2890.5, 1817.4], [2892.3, 1817.8], [2893.0, 1819.6]], [[2885.0, 1811.3], [2887.0, 1810.8], [2889.4, 1811.4], [2891.0, 1812.2]]];

export function* layHall(page, group, mat, { shadows, phone }, solids) {
  const lay = createLay(page, { cell: 48, near: phone ? 45 : 140, name: 'kontserdimaja' }), R = line(HALL), foot = R.of(15) + 33, cut = 0.25;
  const p = (s, out = OUT) => { const a = R.at(s), n = R.n(s); return [a[0] + n[0] * out, a[1] + n[1] * out]; };
  // the bays end to end, a little stretched so that they fill their part of the round; y0: where they begin (over the walk or on the ground)
  const bays = (seq, s0, s1, y0) => {
    let sum = 0;
    for (const c of seq) sum += W[c][1];
    let s = s0, d = 0; const f = (s1 - s0) / sum;
    for (const c of seq) {
      const [u, w] = W[c], e = s + w * f, top = Math.floor((Math.min(R.at(s)[2], R.at(e)[2]) - Y) / cut) * cut;
      const door = c === 'D' && d++ && DRIVE_IN;                       // (the second of its two bays of doors is open: halls/kontsert.json)
      lay.stretch(cropped(page, u, 0, w, door ? 4.6 : y0, top), p(s), p(e), Y, Y, R.n(s), R.n(e), 1, { len: w }); s = e;
    }
  };
  bays(LOW, R.of(2) - 1.5, foot, -1); yield;
  bays(HIGH, foot, R.len, DECK - 0.1); bays('wS', 0, R.of(2) - 1.5, DECK - 0.1); yield;
  for (let i = 0, m = Math.round(R.len / 2.4); i < m; i++) { const a = R.len * i / m, b = R.len * (i + 1) / m; lay.stretch('krim', p(a), p(b), R.at(a)[2], R.at(b)[2], R.n(a), R.n(b), 1, { len: 2.4 }); }
  // the ground storey under the walk
  const under = (s0, s1, seq) => { const m = Math.round((s1 - s0) / 3); for (let i = 0; i < m; i++) { const a = s0 + (s1 - s0) * i / m, b = s0 + (s1 - s0) * (i + 1) / m; lay.stretch(`kunder${seq[i % seq.length]}`, p(a), p(b), Y, Y, R.n(a), R.n(b), 1, { len: 3 }); } };
  under(foot, R.len, '0221000220110110120'); under(0, R.of(2) - 1.5, '10');
  yield;
  // the walk, its columns, the arm along the car park with the steps at its end
  const post = (x, z, r = 0.2) => solids.push({ x, z, yaw: 0, hx: r, hz: r, tall: 4 });
  const K = line(WALK, 2.2), m = Math.round(K.len / 3);
  for (let i = 0; i < m; i++) {
    const a = K.len * i / m, b = K.len * (i + 1) / m, na = K.n(a), nb = K.n(b), A = K.at(a), B = K.at(b), n = K.n((a + b) / 2);
    lay.stretch(i ? 'kwalk' : 'kwalkn', A, B, Y, Y, na, nb, 1, { len: 3 });
    if (i) post((A[0] + B[0]) / 2 - n[0] * 0.62, (A[1] + B[1]) / 2 - n[1] * 0.62);
  }
  const M = line(ARM), n = M.n(1), k = Math.round(M.len / 3), arm = (s, d) => { const a = M.at(s); return [a[0] - n[0] * d, a[1] - n[1] * d]; };
  for (let i = 0; i < k; i++) {
    lay.stretch('kramp', arm(M.len * i / k, 0), arm(M.len * (i + 1) / k, 0), Y, Y, n, n, 1, { len: 3 });
    for (const d of [0.62, 3.18]) post(...arm(M.len * (i + 0.5) / k, d));
  }
  { const a = arm(M.len, 0), q = [n[1], -n[0]]; lay.put('krend', a[0], Y, a[1], yawOf(q)); const t = arm(M.len - 7.2, 3.82), e = arm(M.len - 4.4, 4.62); lay.put('kstair', t[0], Y + 0.02, t[1], yawOf(n)); solids.push({ x: e[0], z: e[1], yaw: Math.atan2(-q[1], q[0]), hx: 2.9, hz: 0.82, tall: 3 }); }
  for (const s of [12, 24]) { const a = arm(s, 3.62); lay.put('kfinw', a[0], Y, a[1], yawOf([-n[0], -n[1]]), 1, { sy: 0.86 }); }
  yield;
  // the canopy over the doors and its leaning posts
  { const a0 = R.of(9) + (DRIVE_IN ? -1 : 0.6), a1 = R.of(14) + 0.4, c = 5;
    for (let i = 0; i < c; i++) { const a = a0 + (a1 - a0) * i / c, b = a0 + (a1 - a0) * (i + 1) / c; lay.stretch('kcanopy', p(a), p(b), Y + 0.9, Y + 0.9, R.n(a), R.n(b), 1, { len: 3 }); }
    for (const s of [0.2, 1.9, 3.4, 4.8]) { const q = a0 + (a1 - a0) * s / c, a = p(q); lay.put('kpost', a[0], Y + 0.9, a[1], yawOf(R.n(q))); post(...p(q, OUT + 2.45), 0.16); } }
  // the name over the north side, on the roof as it slants; what else stands up there
  { const N = [-0.06, -0.998], a = [2947.6, 1798.35], b = [a[0] - 0.998 * 23.87, a[1] + 0.06 * 23.87]; lay.stretch('kname', a, b, 25.85, 24.85, N, N, 1, { len: 23.87 }); }
  for (const [x, y, z] of ROOF) lay.put(y > 0 ? 'kvent' : 'kbox', x, Math.abs(y), z, 0.3);
  // the low seats on the square
  for (const pts of SEATS) {
    const S = line(pts, 0.8), c = Math.round(S.len / 1.5);
    for (let i = 0; i < c; i++) { const a = S.at(S.len * i / c), b = S.at(S.len * (i + 1) / c), t = S.n(S.len * (i + 0.5) / c); lay.stretch('kseat', a, b, SQUARE, SQUARE, S.n(S.len * i / c), S.n(S.len * (i + 1) / c), 1, { len: 1.5 }); solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(t[0], t[1]), hx: 0.76, hz: 0.26, tall: 0.5 }); }
  }
  yield;
  for (const o of yield* lay.meshes(mat, { shadows })) group.add(o);
}
const ROOF = [[2936.5, 25.35, 1815.8], [2936.3, 25.35, 1817.8], [2962.2, -26.5, 1819.4], [2960.6, -26.45, 1821.3]], SQUARE = 3.05;

// ------------------------------------------------------------------------------------------------ Tallinn Gate
const MOAT = [[2634.8, 2235.4], [2645.4, 2243.8], [-0.621, 0.784]], TOWN = [[2655.13, 2227.81], [2648.22, 2222.33], [0.621, -0.784]], GY = 2.6;
// the block's own two fronts: their walls are Blender's
export function gateCut(px, pz) {
  return [MOAT, TOWN].some(([a, b, n]) => { const d = (px - a[0]) * n[0] + (pz - a[1]) * n[1], s = ((px - a[0]) * (b[0] - a[0]) + (pz - a[1]) * (b[1] - a[1])) / Math.hypot(b[0] - a[0], b[1] - a[1]) ** 2; return Math.abs(d) < 0.12 && s > 0.02 && s < 0.98; });
}
export function* layGate(page, group, mat, { shadows, phone }) {
  const lay = createLay(page, { cell: 64, near: phone ? 45 : 130, name: 'tallinn gate' });
  for (const [u, w, [a, b, n]] of [['ggate', 13.5, MOAT], ['gtown', 8.75, TOWN]]) { const o = 0.06, q = (p) => [p[0] + n[0] * o, p[1] + n[1] * o]; lay.stretch(u, q(a), q(b), GY, GY, n, n, 1, { len: w }); }
  for (const m of yield* lay.meshes(mat, { shadows })) group.add(m);
}
