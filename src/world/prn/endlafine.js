// Endla theatre in the Pärnu preview (PRN_PREVIEW): the units of tools/prn/blender/endla.py laid round the map's block. The
// block keeps its roofs, its stage tower and what stops a car; its walls are the page's (`endlaCut` takes the block's own
// out): the front to Keskväljak with its frame, glass, canopy and name, the round windows and the tall bays along both
// sides, the café's dark glass box along Akadeemia with the concrete walls by its pavement, the glass pavilion to the east,
// the stage house's piers to the park. Places are the block's own frame: x to the right as one stands before the theatre,
// z out towards the square, from the middle of the front; heights from the floor (5.0 on the map).
import { createLay, cropped, cutOut } from './blend.js';
import { wallLine } from './dress.js';
import { raise } from './plates.js';
import { bed, hedge } from '../plantings.js';
import { PRN_PREVIEW, DRIVE_IN } from '../../city.js';

const G = 5.0, O = [2747.4, 2017.45], N = [-0.0872, -0.9962], X = [N[1], -N[0]];
const at = (x, z) => [O[0] + X[0] * x + N[0] * z, O[1] + X[1] * x + N[1] * z];
const FRONT = N, BACK = [-N[0], -N[1]], WEST = X, EAST = [-X[0], -X[1]];      // (west: to the right, along Akadeemia)
const yawOf = (n) => Math.atan2(n[0], n[1]);

// the walls the page stands for, in the block's frame: [x, z, x, z, how high they reach on the map]
const GONE = [
  [-14.7, 0.9, 13.8, 0.95, 21.2], [-12.05, 0, 12.05, 0, 21.2], [13.77, 0.95, 13.6, -41.4, 20.3], [-14.63, 0.9, -14.85, -41.6, 20.4],
  [-31.25, 3.74, -11.96, 3.62, 11], [-11.96, 3.62, -12.05, 0, 11], [-31.25, 3.74, -31.4, -38.25, 11], [-31.4, -38.25, -18.7, -38.33, 11], [-18.67, -18.35, -18.73, -38.33, 11], [-18.67, -18.35, -14.76, -18.31, 11],
  [12.03, 2.51, 28.09, 2.51, 10], [12.03, 2.51, 12.05, 0, 10], [28.09, 2.51, 28.0, -37.86, 18.1], [15.1, -3.27, 28.0, -3.32, 12.8], [15.14, -3.2, 15.02, -6.5, 12.8], [13.6, -11.8, 28.05, -11.95, 18.1], [13.65, -37.8, 28.0, -37.86, 18.1],
  [15.5, -23.7, 22.15, -23.7, 21], [15.52, -23.7, 15.46, -37.86, 21], [22.15, -23.7, 22.09, -37.87, 21], [15.46, -37.85, 22.09, -37.87, 21],
  [13.65, -41.33, 21.3, -41.35, 20.6], [21.29, -41.35, 21.33, -56.65, 22.3], [12.59, -56.67, 21.32, -56.61, 20.6], [12.59, -56.67, 12.53, -65.21, 20.8],
  [-23.07, -41.52, -14.84, -41.5, 20.8], [-23.07, -41.52, -23.2, -56.2, 22.4], [-23.2, -56.2, -14.75, -56.25, 20.6], [-14.75, -56.25, -14.78, -65.1, 20.6], [-14.78, -65.1, 12.53, -65.21, 22.9],
];
export function endlaCut(px, pz, top, foot) {
  if (foot > 20.4 || top - foot < 0.25) return false;
  const dx = px - O[0], dz = pz - O[1], x = dx * X[0] + dz * X[1], z = dx * N[0] + dz * N[1];
  return GONE.some(([ax, az, bx, bz, y]) => {
    const ux = bx - ax, uz = bz - az, l = Math.hypot(ux, uz), s = ((x - ax) * ux + (z - az) * uz) / l;
    return top <= y && s > -0.1 && s < l + 0.1 && Math.abs((x - ax) * uz - (z - az) * ux) / l < 0.16;
  });
}

// the broad step before the doors, raised for the wheels too (before the map's squares load)
export function endlaGround(world) { raise(world, [{ ring: [at(-9.4, -0.2), at(8.7, -0.2), at(8.7, 2.3), at(-9.4, 2.3)], lift: 0.14 }]); }

export function* layEndla(page, group, mat, { shadows, phone }) {
  const lay = createLay(page, { cell: 48, near: phone ? 45 : 130, name: 'endla' });
  let k = 0;
  // units end to end along a wall from (x0, z0) to (x1, z1), their front to n, stretched a little to fit; y: only this much of their height
  const row = (names, w, x0, z0, x1, z1, n, { y = null, up = 0, t = 1, sy = 1 } = {}) => {
    const q = wallLine(at(x0, z0), at(x1, z1), n), m = Math.max(1, Math.round(q.len / w)), p = (i) => [q.a[0] + (q.b[0] - q.a[0]) * i / m, q.a[1] + (q.b[1] - q.a[1]) * i / m];
    for (let i = 0; i < m; i++) { const u = names[k++ % names.length]; lay.stretch(y ? cropped(page, u, 0, w, ...y) : u, p(i), p(i + 1), G + up, G + up, q.n, q.n, t, { len: w, sy }); }
  };
  // plain render from one end of a wall to the other, 6 m at a time, the last as long as is left (begun at another place each time)
  const plain = (x0, z0, x1, z1, n, { y = [-3, 15.6], up = 0, t = 1 } = {}) => {
    const q = wallLine(at(x0, z0), at(x1, z1), n), p = (s) => [q.a[0] + q.u[0] * s, q.a[1] + q.u[1] * s];
    for (let s = 0, o = (k++ * 2.3) % 4; s < q.len - 0.02;) { const l = Math.min(6 - o, q.len - s); lay.stretch(cropped(page, 'eplain', o, o + l, ...y), p(s), p(s + l), G + up, G + up, q.n, q.n, t, { len: l }); s += l; o = 0; }
  };
  const put = (u, x, y, z, n = FRONT, t = 1) => { const [a, b] = at(x, z); lay.put(u, a, G + y, b, yawOf(n), t); };
  // the front, and the two sides behind it: nine round windows, then the bays; plain wall under them in the east's yard
  if (DRIVE_IN) cutOut(page, 'efront', [[-1.85, 1.15, 0.12, 3.36, -0.9, -0.1]]);      // (its middle door, open: halls/teater.json)
  put('efront', 0, 0, 0);
  const SX = -14.74, WX = 13.80;
  row(['eround'], 7, SX, 0.3, SX, -6.7, EAST); row(['eround'], 7, WX, 0.3, WX, -6.7, WEST);
  row(['ebay0', 'ebay1'], 2.55, SX, -6.7, SX, -41.5, EAST); plain(SX, -18.3, SX, -41.5, EAST, { y: [-3, 4.02] });
  row(['ebay0', 'ebay1'], 2.55, WX, -6.7, WX, -11.8, WEST); row(['ebay0', 'ebay1'], 2.55, WX, -11.8, WX, -41.3, WEST, { y: [12.7, 15.05] });
  for (const [x, n] of [[SX, EAST], [WX, WEST]]) row(['eedge'], 2, x, 0.9, x, -41.3, n, { up: 15.05 });
  yield;
  // the café: its low front with the tilted canopy, the glass boxes behind, their copings; the letters on the terrace
  row(['ecafe0', 'ecafe1'], 2, 13.86, 2.55, 28.12, 2.55, FRONT); row(['eglass1'], 2.6, 12.03, 0.3, 12.03, 2.5, EAST, { y: [-3, 4.6] }); row(['eglass1'], 2, 12.03, 2.51, 13.86, 2.51, FRONT, { y: [-3, 4.6] });
  row(['ecafe1', 'ecafe0'], 2, 28.13, 2.55, 28.05, -3.3, WEST);
  row(['ecap'], 2, 28.1, -3.4, 28.1, -11.9, WEST, { up: 7.68 }); row(['ecap'], 2, 15.1, -3.27, 28.05, -3.27, FRONT, { up: 7.68 });
  row(['eglass0', 'eglass1', 'eglass2'], 2.6, 28.06, -3.3, 28.09, -11.95, WEST, { y: [-3, 7.65] });
  row(['eglass1', 'eglass2', 'eglass0'], 2.6, 15.08, -3.27, 28.05, -3.27, FRONT, { y: [4.55, 7.65] }); plain(15.08, -3.3, 15.08, -6.5, EAST, { y: [4.5, 7.65] });
  row(['eglass0', 'eglass1', 'eglass2'], 2.6, 28.09, -11.95, 28.05, -37.9, WEST); row(['eglass0', 'eglass1', 'eglass2'], 2.6, 13.8, -11.9, 28.09, -11.9, FRONT, { y: [7.45, 12.75] });
  row(['eglass2', 'eglass0', 'eglass1'], 2.6, 13.72, -37.9, 28.05, -37.9, BACK);
  row(['ecap'], 2, 28.12, -11.9, 28.08, -37.9, WEST, { up: 12.8 }); row(['ecap'], 2, 13.8, -11.88, 28.1, -11.88, FRONT, { up: 12.8 }); row(['ecap'], 2, 13.72, -37.92, 28.08, -37.92, BACK, { up: 12.8 });
  put('eword', 18.6, 4.17, 2.66); put('erodu', 15.2, 5.10, 4.42);
  // the box on its roof
  for (const [a, b, c, d, n] of [[15.44, -23.66, 22.2, -23.66, FRONT], [15.45, -23.66, 15.45, -37.9, EAST], [22.2, -23.66, 22.14, -37.9, WEST], [15.45, -37.92, 22.14, -37.92, BACK]]) { plain(a, b, c, d, n, { y: [12.8, 15.5], up: 0.3, t: 0.82 }); row(['ecap'], 2, a, b, c, d, n, { up: 15.78 }); }
  yield;
  // the low concrete walls by Akadeemia's pavement
  row(['emural'], 4.6, 30.3, 1.4, 30.3, -3.2, WEST); row(['ewh'], 2.4, 30.3, -9.4, 30.3, -11.8, WEST); row(['ewl'], 2.6, 29.7, -12.6, 29.7, -36, WEST);
  // the pavilion
  row(['epav'], 3.2, -31.32, 3.72, -11.98, 3.72, FRONT); row(['epavs'], 3.2, -31.36, 3.72, -31.42, -38.3, EAST); row(['epavs'], 3.2, -31.42, -38.36, -18.7, -38.36, BACK); row(['epavs'], 3.2, -11.92, 3.7, -11.92, 0.35, WEST);
  plain(-18.66, -18.3, -18.7, -38.3, WEST, { y: [-3, 5.6] }); plain(-18.66, -18.38, -14.74, -18.38, BACK, { y: [-3, 5.6] });
  yield;
  // the stage house: two side blocks under low gables, the piers to the park
  const side = (x0, x1, n, z0, z1, door) => {
    row(['ewin0', 'ewin1'], 3, x1, z0, x1, z1, n, { y: [-3, 15.32] });
    { const q = wallLine(at(x1, z0), at(x1, z1), n); lay.stretch('egab', q.a, q.b, G + 15.3, G + 15.3, n, n, 1, { len: 15, sy: 1.12 }); }
    plain(x0, z0 + 0.05, x1, z0 + 0.05, FRONT, { y: [-3, 15.32] }); 
    if (door) { const [a, b, top] = door; plain(x0, z1 - 0.05, a, z1 - 0.05, BACK, { y: [-3, 15.5] }); plain(b, z1 - 0.05, x1, z1 - 0.05, BACK, { y: [-3, 15.5] }); plain(a, z1 - 0.05, b, z1 - 0.05, BACK, { y: [top, 15.5] }); }
    else plain(x0, z1 - 0.05, x1, z1 - 0.05, BACK, { y: [-3, 15.5] });
    row(['etin'], 2, x0, z0 + 0.05, x1, z0 + 0.05, FRONT, { up: 15.34 }); row(['etin'], 2, x0, z1 - 0.05, x1, z1 - 0.05, BACK, { up: 15.5 });
  };
  side(13.65, 21.36, WEST, -41.32, -56.67); side(-14.8, -23.24, EAST, -41.5, -56.23, DRIVE_IN && [-17.2, -21.2, 4.06]);      // (the scenery's door, open)
  plain(12.6, -56.6, 12.58, -65.2, WEST); plain(-14.82, -56.2, -14.84, -65.15, EAST); row(['etin'], 2, 12.6, -56.6, 12.58, -65.2, WEST, { up: 15.55 }); row(['etin'], 2, -14.82, -56.2, -14.84, -65.15, EAST, { up: 15.55 });
  row(['estage0', 'estage1'], 2.48, 12.56, -65.24, -14.82, -65.14, BACK);
  { const q = wallLine(at(12.56, -65.24), at(-14.82, -65.14), BACK); lay.stretch('egab', q.a, q.b, G + 15.6, G + 15.6, BACK, BACK, 1, { len: 15, sy: 1.33 }); }
  // the tower over the stage: over the block's own walls, a column of round windows at each end to the park
  const T = { y: [5.6, 14.4], up: 9.82 };
  plain(-10.12, -40.92, -10.2, -58.5, EAST, T); plain(8.68, -41.1, 8.6, -58.6, WEST, T); plain(-10.1, -40.94, 8.66, -40.94, FRONT, T);
  plain(-7.5, -58.56, 5.96, -58.62, BACK, T);
  for (const [a, b] of [[8.6, 5.96], [-7.5, -10.14]]) { const q = wallLine(at(a, -58.6), at(b, -58.6), BACK); lay.stretch(cropped(page, 'eround', 0, 2.6, ...T.y), q.a, q.b, G + T.up, G + T.up, BACK, BACK, 1, { len: 2.6 }); }
  for (const [z, n] of [[-40.94, FRONT], [-58.62, BACK]]) { const q = wallLine(at(-10.14, z), at(8.66, z), n); lay.stretch('egab', q.a, q.b, G + 24.22, G + 24.22, n, n, 1, { len: 15, sy: 0.42 }); }
  row(['eedge'], 2, -10.16, -40.9, -10.2, -58.6, EAST, { up: 24.2 }); row(['eedge'], 2, 8.7, -40.9, 8.62, -58.6, WEST, { up: 24.2 });
  // on the roofs
  for (const [x, z, y] of [[4.9, -4.6, 15.65], [10.8, -12.8, 15.3], [11, -23, 15.3], [11, -35.5, 15.3], [-11.6, -25, 15.3], [-11.4, -13.8, 15.3], [-11.6, -15.2, 15.3], [16.6, -14.4, 12.8], [18.6, -25.5, 15.8], [20.8, -33, 15.8]]) put('event', x, y, z);
  for (const z of [-20.4, -23.6, -26.8]) put('eskyl', 24.8, 12.82, z, WEST);
  for (const [x, z, y] of [[-20, 0, 5.62], [-22, -6.5, 5.62], [-26.5, -5.2, 5.62], [-24, -24, 5.62]]) put('ebox', x, y, z);
  yield;
  for (const m of yield* lay.meshes(mat, { shadows })) group.add(m);
}

// what a car meets of it past the block's own walls: the frame's two piers, the concrete walls by the pavement
export function endlaSolids() {
  const yaw = Math.atan2(-X[1], X[0]), box = (x, z, hx, hz, tall) => { const [a, b] = at(x, z); return { x: a, z: b, yaw, hx, hz, tall }; };
  return [box(-9.45, 0.65, 0.55, 0.65, 13), box(8.75, 0.65, 0.55, 0.65, 13), box(30.3, -0.9, 0.16, 2.3, 1.75), box(30.3, -10.6, 0.15, 1.2, 1.75), box(29.7, -24.3, 0.15, 11.7, 0.75)];
}

// the two long beds before it: leafy clumps low along the street, darker shrubs behind them (air photo of 2024, street photos)
if (PRN_PREVIEW) for (const [a, b] of [[[2718.6, 2001.2], [2742.2, 1999.0]], [[2749.4, 1998.0], [2774.8, 1995.7]]]) {
  const d = (p, t) => [p[0] + 0.0872 * t, p[1] + 0.9962 * t];
  hedge([d(a, 0.7), d(b, 0.7)], 0.55, 0.9); bed([d(a, 1.5), d(b, 1.5), d(b, 5.0), d(a, 5.0)], 1.0, 0.9);
}
