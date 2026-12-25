// RAF-977, Riga's own minibus of 1959 to 1976, here as the tourists' one with little panes along the roof's shoulders: 4.9 x 1.815 x 2.11 m, wheelbase
// 2.7, on the big saloon's parts of its day. A round loaf with a bulging face: two round lamps with a slotted grille between, a curved windscreen,
// upright windows, and a bright line round the waist that dips to a V in front, cream over it and the car's own colour under it.
import { clipSoup } from '../kit.js';
import { classic, rpoly, stroke, grow, blob, cyl, tube, box, lathe, planLine, sweep, CELL, THREE } from './classic.js';

const HALF = Math.SQRT1_2, BELT = 1.02, DIP = 0.2;
const ramp = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// how high the waist's line runs: level along the flanks and the back, down to the middle of the face
const waist = (x, z) => BELT - (z < -1.9 ? DIP * ramp((0.66 - Math.abs(x)) / 0.62) : 0);

export const buildRaf977 = () => classic({
  id: 'raf977',
  dims: { length: 4.9, width: 1.815, height: 2.11, wheelbase: 2.7, track: 1.42, wheelRadius: 0.348 }, fo: 1.0,
  body: (F, R) => { const f = F + 0.05, r = R - 0.05; return {
    ds: 0.1, dzMax: 0.24,
    top: [[f, 0.58], [f + 0.01, 0.8, 0.1], [f + 0.07, 1.06, 0.12], [f + 0.13, 1.17, 0.05], [f + 0.41, 1.8, 0.1], [f + 0.56, 1.955, 0.12], [f + 1.0, 2.065, 0.3], [0, 2.11, 0.8], [1.5, 2.09, 0.5],
      [r - 0.36, 2.0, 0.2], [r - 0.17, 1.8, 0.16], [r - 0.05, 1.3, 0.3], [r - 0.008, 0.85, 0.1], [r, 0.58]],
    bottom: [[f, 0.58], [f + 0.012, 0.46, 0.05], [f + 0.12, 0.34, 0.08], [-1.0, 0.3, 0.1], [1.2, 0.31, 0.1], [r - 0.2, 0.36, 0.1], [r - 0.02, 0.46, 0.05], [r, 0.58]],
    w: [[f, 0.78], [f + 0.3, 0.86], [-1.2, 0.895], [0, 0.9], [1.5, 0.895], [r - 0.3, 0.87], [r, 0.8]],
    yWaist: 0.82, tuck: 0.07, ySill: 0.3, yBelt: BELT, sh: 0.012, ledge: 0.006, th: 0.1, thc: 0.06,
    rs: 0.05, rr: [[f, 0.1], [f + 0.4, 0.2], [f + 0.9, 0.24], [1.5, 0.24], [r - 0.3, 0.2], [r, 0.1]], crown: [[f, 0.02], [f + 0.4, 0.05], [-1, 0.085], [1.5, 0.085], [r, 0.03]],
    bow: [[f, 0.3], [f + 0.45, 0.24], [-1.1, 0.03], [-0.9, 0], [r - 0.6, 0], [r - 0.3, 0.1], [r, 0.2]], bowN: [[f, 2.5], [f + 0.5, 2.3], [r - 0.3, 2.6], [r, 2.8]],
  }; },
  arch: { f: 0.395, r: 0.39, y: 0.36 },
  side: [[[-1.76, 1.14], [-0.98, 1.14], [-0.98, 1.68], [-1.575, 1.68]], [[-0.83, 1.14], [0.05, 1.14], [0.05, 1.68], [-0.83, 1.68]], [[0.2, 1.14], [1.08, 1.14], [1.08, 1.68], [0.2, 1.68]],
    [[1.23, 1.14], [2.08, 1.14], [2.04, 1.68], [1.23, 1.68]]],
  sideR: 0.085, frame: 'rubber', frameW: 0.016, hatch: [0.5, 1.17, 0.46, 1.66], hatchD: 0.6, sealPal: 'rubber', tailD: 0.7,
  posts: [[-1.462, 1.14, -1.444, 1.68]], postPal: 'chrome',
  lines: [[[-1.8, 0.66], [-1.855, 0.9], [-1.84, 1.1], [-1.605, 1.75], [-0.91, 1.75], [-0.905, 0.4]]],
  linesRear: [[[0.58, 0.5], [0.585, 1.1], [0.54, 1.7], [0.48, 1.755], [0, 1.77]], [[0, 0.5], [0.58, 0.5]]],
  handles: [[-1.02, 0.93]], gutter: [-1.6, 2.2, [[-1.79, 1.73], [-1.45, 1.815], [-0.6, 1.83], [1.7, 1.825], [2.12, 1.79]]], gutterPal: 'cream',
  bumperF: { y: 0.47, h: 0.12, out: 0.055, wrap: 0.42, over: [0.36], round: 0.3 }, bumperR: { y: 0.49, h: 0.12, out: 0.055, wrap: 0.34, over: [0.4], round: 0.3 },
  grille: { poly: rpoly([[-0.34, 0.6], [0.34, 0.6], [0.4, 0.665], [0.34, 0.73], [-0.34, 0.73], [-0.4, 0.665]], 0.05, 4), ring: 'chrome', ringW: 0.014, art: true },
  heads: [{ x: 0.565, y: 0.78, r: 0.09, deep: 0.08, in: -0.012 }],
  tailsRound: [[0.745, 0.95, 0.032, 'amber'], [0.745, 0.85, 0.04, 'reflector']],
  plate: { f: 0.36, fo: 0.03, r: 0.62, ro: 0.02, text: '09-77 LV', black: true, w: 0.42 }, mirror: { y: 1.24, z: -1.86, w: 0.12, h: 0.12, out: 0.12 },
  art: { grille: (g, w, h) => {      // bright slats, their upper edges lit
    g.fillStyle = '#08090a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) { const y = h * (i + 0.5) / 5; g.fillStyle = '#8b9196'; g.fillRect(0, y - 9, w, 18); g.fillStyle = '#e9ecee'; g.fillRect(0, y - 9, w, 8); }
  } },
  wheel: { style: 'steel', rimR: 0.215, width: 0.165, pal: 'cream', holes: 10 },
  extra: ({ dc, pr, raw, paint, glass, pal, F, R, HZ }) => {
    // cream over the waist's line, the car's colour under it
    const at = (v) => v[1] - waist(v[0], v[2]), up = clipSoup(paint, at), low = clipSoup(paint, (v) => -at(v));
    paint.p = low.p; paint.n = low.n; paint.uv = low.uv; pal.add(up.pal('cream'));
    // the bright line: a rounded strip along the flanks and the back, and across the face in its V
    const near = { minFacing: 0.02, filter: (v) => v[2] < F + 0.75 };
    const V = []; for (let i = -14; i <= 14; i++) { const x = i / 14 * 0.9; V.push([x, waist(x, -2.2)]); }
    pal.add(dc.front(stroke(V, 0.024), { offset: 0.0075, ...near }).pal('chrome'));
    pal.add(dc.side(stroke([[F + 0.3, BELT], [R - 0.12, BELT]], 0.024), { offset: 0.0075, minFacing: 0.45 }).pal('chrome').sym());
    pal.add(dc.rear(stroke([[-0.9, BELT], [0.9, BELT]], 0.024), { offset: 0.0072, minFacing: 0.05, filter: (v) => v[2] > R - 0.45 }).pal('chrome'));
    // a plain bright boss where the V ends
    const by = BELT - DIP + 0.012, bz = pr.frontZ(0, by);
    pal.add(cyl(0.056, 0.06, 0.022, 24, { p: [0, by, bz - 0.006], r: [-Math.PI / 2, 0, 0] }, 'chrome'));
    // the windscreen, bent round the corners, with its bright bead
    const q = rpoly([[-0.765, 1.215], [-0.4, 1.19], [0, 1.185], [0.4, 1.19], [0.765, 1.215], [0.69, 1.735], [0.35, 1.76], [0, 1.765], [-0.35, 1.76], [-0.69, 1.735]], 0.075, 3), o = { minFacing: 0.05, filter: (v) => v[2] < F + 0.95 };
    pal.add(dc.front(grow(q, 0.022), { offset: 0.003, ...o }).pal('rubber'), dc.front(grow(q, 0.01), { offset: 0.004, ...o }).pal('chrome')); glass.add(dc.front(q, { offset: 0.0055, ...o }));
    for (const x of [-0.42, 0.14]) { const p = []; for (let k = 0; k <= 4; k++) { const xx = x + 0.34 * k / 4, y = 1.2 + 0.07 * k / 4; p.push([xx, y, pr.frontZ(xx, y) - 0.016]); } pal.add(tube(p, 0.007, null, 'steel', 4)); }
    // the little panes along the roof's shoulders
    const roof = dc.any({ u: [0, 0, 1], v: [-HALF, HALF, 0], out: [HALF, HALF, 0] }), c = (x, y) => (y - x) * HALF;
    const y0 = c(0.79, 1.885), y1 = c(0.655, 1.985);
    for (let i = 0; i < 4; i++) {
      const z0 = -0.93 + i * 0.77, w = rpoly([[z0, y0], [z0 + 0.62, y0], [z0 + 0.62, y1], [z0, y1]], 0.045, 3);
      pal.add(roof(grow(w, 0.012), { offset: 0.003 }).pal('rubber').sym()); glass.add(roof(w, { offset: 0.005 }).sym());
    }
    // the lamps' round ends standing out of the bulging face
    paint.add(lathe([[0.103, -0.004], [0.11, -0.008], [0.119, -0.022], [0.128, -0.06], [0.135, -0.12], [0.139, -0.18]].reverse(), null, 18)
      .xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(0.565, 0.78, pr.frontZ(0.565, 0.78) - 0.006)).sym());
    // the winkers under the lamps, the passengers' door on the right, the filler's flap on the left, two steps
    const wz = pr.frontZ(0.565, 0.6);
    pal.add(cyl(0.036, 0.04, 0.03, 18, { p: [0.565, 0.6, wz + 0.004], r: [-Math.PI / 2, 0, 0] }, 'chrome').sym(), blob(0.062, 0.062, 0.05, { p: [0.565, 0.6, wz - 0.004] }, 'amber', 2, 7).sym());
    const L = (l) => dc.side(stroke(l, 0.007), { offset: 0.0045 }).pal('line');
    pal.add(L([[-0.87, 0.4], [-0.87, 1.75], [0.125, 1.75], [0.125, 0.4], [-0.87, 0.4]]), L([[1.72, 0.76], [1.72, 0.92], [1.88, 0.92], [1.88, 0.76], [1.72, 0.76]]).mirrored());
    pal.add(blob(0.022, 0.02, 0.13, { p: [pr.sideX(0.03, 0.93) + 0.012, 0.93, 0.03] }, 'chrome', 4, 5));
    // the ribs pressed into the flank low down, the back door's handle and its hinges, the pipe
    for (const y of [0.55, 0.61]) pal.add(dc.side(stroke([[-0.86, y], [0.9, y]], 0.008), { offset: 0.004 }).pal('line').mirrored());
    pal.add(box(0.13, 0.022, 0.025, { p: [-0.46, 0.94, pr.rearZ(-0.46, 0.94) + 0.012] }, 'chrome'), box(0.2, 0.03, 0.05, { p: [0, 0.705, pr.rearZ(0, 0.705) + 0.018] }, 'chrome'));
    for (const y of [0.72, 1.4]) pal.add(cyl(0.012, 0.012, 0.07, 8, { p: [0.59, y, pr.rearZ(0.59, y) + 0.008] }, 'chrome'));
    pal.add(cyl(0.02, 0.02, 0.4, 10, { p: [-0.55, 0.33, R - 0.27], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.018, 0.018, 0.01, 10, { p: [-0.55, 0.33, R - 0.09], r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  paint: 0xa8322a,
});
