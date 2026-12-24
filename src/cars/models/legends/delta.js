// Lancia Delta HF integrale evoluzione (1991 to 1994): the last and widest shape of the car that won six world rally titles in a row.
// 3.9 x 1.77 x 1.365 m, wheelbase 2.48, tyres 205/45 R16. A five door box with swollen arches, four round lamps in a dark grille with a red
// line round it, the raised and vented bonnet, the little wing over the rear window, one big exhaust.
import { classic, box, blob, bulge, cyl, flare, lathe, slab, wing, sweep, planLine, sideLine, rpoly, CELL, THREE } from './classic.js';
import { sm, steps, swell, opening, slimWheel, floor, fit } from './evo6.js';

// a swollen arch as a rounded square round the wheel at z0: a / b its reach forwards and backwards, up to c over the axle
const arch = (z, y, z0, a, b, c) => { const p = Math.abs(z - z0) / (z < z0 ? a : b), q = Math.max(0, y - 0.3) / c; return 1 - sm((Math.cbrt(p * p * p + q * q * q) - 1) / 0.46); };

const LAMPS = [[0.4, 0.695], [0.578, 0.695]];

export const buildDelta = () => fit(classic({
  id: 'delta',
  dims: { length: 3.9, width: 1.77, height: 1.365, wheelbase: 2.48, track: 1.53, wheelRadius: 0.296 }, fo: 0.8,
  body: (F, R) => ({
    dzMax: 0.075, ds: 0.08,
    top: [[F, 0.42], [F + 0.008, 0.565, 0.03], [F + 0.05, 0.602, 0], [F + 0.085, 0.61, 0], [F + 0.105, 0.79, 0.025], [-1.24, 0.875, 0.2], [-0.83, 0.915, 0.03], [-0.3, 1.31, 0.08],
      [0.05, 1.352, 0.25], [0.5, 1.362, 0.3], ...steps(0.62, 1.0, 1.36, 1.348), [1.22, 1.328, 0.05],
      [1.6, 0.93, 0.04], [1.69, 0.885, 0.03], [R - 0.085, 0.63, 0], [R - 0.045, 0.61, 0], [R - 0.008, 0.575, 0.02], [R, 0.42]],
    bottom: [[F, 0.42], [F + 0.008, 0.25, 0.03], [F + 0.05, 0.17, 0.03], [-1.6, 0.165, 0], [1.5, 0.18, 0.1], [R - 0.1, 0.23, 0.05], [R - 0.008, 0.3, 0.03], [R, 0.42]],
    w: [[F, 0.79], [F + 0.25, 0.805], [-1.2, 0.805], [0, 0.808], [1.2, 0.805], [R - 0.3, 0.8], [R, 0.785]],
    yWaist: 0.62, tuck: 0.03, ySill: 0.18, yBelt: [[F, 0.7], [-1.24, 0.8], [-0.8, 0.875], [0.4, 0.89], [1.3, 0.9], [R, 0.88]], sh: 0.018, th: 0.4,
    rr: [[F, 0.035], [-0.8, 0.04], [-0.2, 0.055], [1.1, 0.055], [1.6, 0.04], [R, 0.035]], crown: [[F, 0.012], [-0.8, 0.02], [0, 0.03], [1.1, 0.03], [R, 0.015]],
    bow: [[F, 0.09], [F + 0.3, 0.06], [-0.8, 0.09], [0, 0.03], [0.5, 0], [1.1, 0.04], [1.6, 0.06], [R, 0.09]], bowN: [[F, 3.4], [-0.6, 2.4], [1, 2.6], [R, 3.6]],
  }),
  shape: (raw) => {
    swell(raw, (z, y) => 0.078 * (z < 0 ? arch(z, y, -1.24, 0.56, 0.4, 0.385) : arch(z, y, 1.24, 0.4, 0.46, 0.395)));
    bulge(raw, 0.7, (x, z) => 0.034 * sm((0.52 - Math.abs(x)) / 0.08) * sm((z + 1.86) / 0.14) * sm((-0.8 - z) / 0.12));
  },
  arch: { f: 0.326, y: 0.305 },
  frame: 'rubber', frameW: 0.016, gutter: null, sideR: 0.02,
  side: [[[-0.66, 0.9], [0.2, 0.91], [0.2, 1.268], [-0.19, 1.262], [-0.27, 1.232]], [[0.28, 0.911], [1.03, 0.922], [1.04, 0.95], [0.9, 1.24], [0.85, 1.268], [0.28, 1.27]]],
  posts: [[0.2, 0.905, 0.28, 1.276], [0.83, 0.915, 0.846, 1.265]],
  sideBits: [['plastic', [[-0.68, 0.893], [-0.52, 0.895], [-0.52, 1.0]]]],
  ws: [0.67, -0.78, 0.55, -0.325], hatch: [0.61, 0.955, 0.535, 1.28], paneR: 0.035,
  lines: [[[-0.74, 0.22], [-0.77, 0.6], [-0.75, 0.88]], [[0.24, 0.22], [0.24, 0.9]], [[-0.74, 0.22], [0.24, 0.22]], [[0.24, 0.22], [0.8, 0.22], [0.87, 0.42], [1.0, 0.64],
    [1.07, 0.92]]],
  linesTop: [[[0.68, -1.92], [0.72, -0.82]], [[0, -0.84], [0.72, -0.82]]],
  linesRear: [[[0.66, 1.0], [0.68, 0.94], [0.435, 0.845], [0.435, 0.635]], [[0, 0.635], [0.435, 0.635]]],
  strips: [[[[-0.72, 0.5], [0.24, 0.5], [0.76, 0.5]], 0.032, 'bumper']],
  heads: LAMPS.map(([x, y]) => ({ x, y, r: 0.06, ring: 'plastic', in: 0.02 })),
  frontBits: [['amber', [[0.52, 0.49], [0.7, 0.49], [0.7, 0.54], [0.52, 0.54]]]],
  tails: [['gloss', [[0.45, 0.655], [0.768, 0.655], [0.768, 0.825], [0.45, 0.825]], 0.015], ['art', [[0.459, 0.664], [0.76, 0.664], [0.76, 0.816], [0.459, 0.816]], 0.01]],
  plate: { f: 0.42, fo: 0.02, r: 0.74, ro: 0.02, tilt: 0.25, text: 'HFE-016', w: 0.44, black: false },
  mirror: { z: -0.58, y: 0.93, w: 0.19, h: 0.125, out: 0.1, c: 'paint' },
  name: { at: [0.1, 0.845, 0.42, 0.888] },
  art: {
    grille: (g, w, h) => {      // a fine dark mesh, the red line round it
      g.fillStyle = '#0a0b0c'; g.fillRect(0, 0, w, h); g.fillStyle = '#26292c';
      for (let y = 4; y < h; y += 9) g.fillRect(0, y, w, 3); for (let x = 3; x < w; x += 9) g.fillRect(x, 0, 2, h);
      g.strokeStyle = '#d3141a'; g.lineWidth = 8; g.strokeRect(9, 13, w - 18, h - 26);
      g.fillStyle = '#e6e6e4'; g.font = `italic bold ${h * 0.34}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HF', w * 0.38, h * 0.55);
      g.strokeStyle = '#c9cdd1'; g.lineWidth = 6; g.beginPath(); g.moveTo(w * 0.46, h * 0.14); g.lineTo(w * 0.54, h * 0.14); g.lineTo(w * 0.53, h * 0.62);
        g.lineTo(w * 0.5, h * 0.86); g.lineTo(w * 0.47, h * 0.62); g.closePath(); g.fillStyle = '#15181c'; g.fill(); g.stroke();
    },
    tail: (g, w, h) => {      // inner end at the left
      g.fillStyle = '#a5090f'; g.fillRect(0, 0, w, h); g.fillStyle = '#e4e4e2'; g.fillRect(0, h * 0.5, w * 0.34, h * 0.5); g.fillStyle = '#d57a10';
        g.fillRect(w * 0.68, 0, w * 0.32, h);
      g.strokeStyle = 'rgba(20,4,4,0.3)'; g.lineWidth = 2; for (let y = 6; y < h; y += 8) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
      g.strokeStyle = '#1c0506'; g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.34, 0); g.lineTo(w * 0.34, h); g.moveTo(w * 0.68, 0); g.lineTo(w * 0.68, h); g.moveTo(0, h * 0.5);
        g.lineTo(w * 0.34, h * 0.5); g.stroke();
    },
    name: (g, w, h) => { g.fillStyle = '#e6e8ea'; g.font = `italic bold ${h * 0.8}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('HF integrale', w / 2, h / 2, w * 0.98); },
  },
  extra: (ctx) => {
    const { paint, pal, dc, pr, raw, F, R, HZ } = ctx;
    floor(ctx, 0.19, 0.89);
    // the face: the grille the four lamps stand in, the bumper's intakes
    opening(ctx, [[-0.69, 0.625], [0.69, 0.625], [0.69, 0.777], [-0.69, 0.777]], 0.03, { uv: CELL.grille.uv, follow: true });
    opening(ctx, rpoly([[-0.38, 0.215], [0.38, 0.215], [0.38, 0.34], [-0.38, 0.34]], 0.02, 2), 0.05);
    for (const m of [1, -1]) {
      opening(ctx, rpoly([[0.45 * m, 0.225], [0.7 * m, 0.235], [0.7 * m, 0.37], [0.45 * m, 0.37]], 0.02, 2), 0.02);
      for (const x of [0.27, 0.38]) opening(ctx, rpoly([[x * m, 0.49], [(x + 0.09) * m, 0.49], [(x + 0.09) * m, 0.54], [x * m, 0.54]], 0.01, 2), 0.03);
    }
    for (const [x, y] of LAMPS) {      // (the lamps' dark surrounds)
      const q = lathe([[0.075, -0.04], [0.074, 0.006], [0.069, 0.016], [0.059, 0.001]],
        'plastic', 26).xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(x, y, pr.frontZ(x, y) + 0.008)); pal.add(q.sym());
    }
    // the bonnet's vents, black with slats of paint
    const vent = (x0, x1, z0, z1, n) => { for (const m of [1, -1]) {
      pal.add(dc.top(rpoly([[x0 * m, z0], [x1 * m, z0], [x1 * m, z1], [x0 * m, z1]], 0.012, 2), { offset: 0.004, minFacing: 0.2 }).pal('well'));
      for (let k = 0; k < n; k++) { const z = z0 + (z1 - z0) * (k + 0.75) / n, x = (x0 + x1) / 2 * m;
        paint.add(box((x1 - x0) * 0.94, 0.005, (z1 - z0) / n * 0.46, { p: [x, pr.topY(x, z) + 0.004, z], r: [-0.22, 0, 0] })); }
    } };
    vent(0.06, 0.4, -1.74, -1.6, 3); vent(0.26, 0.46, -1.28, -0.98, 6);
    // chin, sills, arch lips
    const chin = planLine(raw, 0.2, -HZ, -1, 0, 80, 60);
    pal.add(sweep(chin, 0.175, [[-0.03, -0.012], [0.02, -0.012], [0.022, 0.002], [-0.03, 0.012]], { s1: chin.where((p) => p.z - (F + 0.42)),
      n: 14, taper: (u) => 1 - 0.7 * u * u }).pal('bumper').sym());
    paint.add(sweep(sideLine(raw, 0.26, -0.9, 0.88, 16), 0.21, [[-0.03, -0.03], [0.025, -0.026], [0.03, 0.0], [0.004, 0.04], [-0.02, 0.045]],
      { n: 14, taper: (u) => Math.min(1, u * 9, (1 - u) * 9) }).sym());
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.305, 0.326, { r1: 0.36, out: 0.008, a0: -14, a1: 194, n: 20 }));
    // the wing over the rear window on its three feet
    const wz = 1.27, wy = 1.372;
    paint.add(wing({ w: 1.06, z: wz, y: wy, chord: 0.18, t: 0.022, tilt: 0.12 }));
    for (const x of [-0.49, 0, 0.49]) paint.add(slab([[1.15, 1.31], [1.25, 1.28], [1.3, 1.376], [1.2, 1.366]], x, 0.018, null, 0.003));
    for (const [z, y] of [[0.12, 0.8], [0.93, 0.81]]) pal.add(blob(0.022, 0.03, 0.15, { p: [pr.sideX(z, y) + 0.006, y, z] }, 'bumper', 4, 5).sym());
    pal.add(cyl(0.048, 0.048, 0.26, 20, { p: [0.44, 0.235, R - 0.11], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.043, 0.043, 0.01, 18, { p: [0.44, 0.235, R - 0.01],
      r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  wheel: { style: 'steel', holes: 0, cap: null },
  paint: 0xb80f14,
}), slimWheel({ R: 0.296, width: 0.21, rimR: 0.212, n: 5, pal: 'silver', w0: 0.05, w1: 0.036 }));
