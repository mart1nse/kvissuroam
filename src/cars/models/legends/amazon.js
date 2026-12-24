// Volvo Amazon 122 S (1956 to 1970): 4.45 x 1.62 x 1.505 m, wheelbase 2.6. A high round bonnet between shoulders that run from the lamps to small
// fins, a grille in two halves, upright lamps on the fins' ends, chrome bumpers with overriders, hub caps; here with its white roof.
import { classic, rpoly, stroke, grow, blob, cyl, lathe, CELL, THREE } from './classic.js';
import { keyed } from '../kit.js';

const ramp = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// raises the skin by h(|x|, y, z), its light with it
function lift({ p, n }, h) {
  const e = 0.004;
  for (let i = 0; i < p.length; i += 3) {
    const x = Math.abs(p[i]), y = p[i + 1], z = p[i + 2], d = h(x, y, z);
    const g = (a, b, c) => (h(x + a, y + b, z + c) - h(x - a, y - b, z - c)) / 2 / e, hx = g(e, 0, 0), hz = g(0, 0, e), k = n[i + 1] / (1 + g(0, e, 0));
    if (!d && !hx && !hz) continue;
    const a = n[i] - Math.sign(p[i]) * hx * k, c = n[i + 2] - hz * k, l = Math.hypot(a, k, c) || 1;
    p[i + 1] = y + d; n[i] = a / l; n[i + 1] = k / l; n[i + 2] = c / l;
  }
}
// a fold along the flanks at height yc(z): out 12 mm there, gone 5 cm above it and 12 below
function crease({ p, n }, yc, zf, zr) {
  for (let t = 0; t < p.length; t += 9) {
    let up = 0; for (let i = t; i < t + 9; i += 3) up += p[i + 1] - yc(p[i + 2]);
    for (let i = t; i < t + 9; i += 3) {
      const z = p[i + 2], d = p[i + 1] - yc(z), w = ramp((z - zf) / 0.3) * ramp((zr - z) / 0.3) * ramp((Math.abs(p[i]) - 0.6) / 0.12);
      const k = up > 0 ? 0.05 : 0.12, s = Math.max(0, 1 - Math.abs(d) / (d > 0 ? 0.05 : 0.12));
      if (w <= 0 || s <= 0) continue;
      const ny = n[i + 1] + (up > 0 ? 1 : -1) * 0.024 * s / k * w * Math.abs(n[i]), l = Math.hypot(n[i], ny, n[i + 2]) || 1;
      p[i] += Math.sign(p[i]) * 0.012 * s * s * w; n[i] /= l; n[i + 1] = ny / l; n[i + 2] /= l;
    }
  }
}
// a pane in the roof's front or back, its edges bowed as the shell is, in six strips: corners as in classic's `ws`, b0 and b1 how far the middle
// runs ahead of the corners
const screen = ([xb, zb, xt, zt], b0, b1, r) => Array.from({ length: 6 }, (_, i) => {
  const at = (k, x, z, b, q) => { const u = k / 3 - 1; return [x * u, z - b * (1 - Math.abs(u) ** 2.2), q]; }, l = i ? 0 : r, m = i < 5 ? 0 : r;
  return rpoly([at(i, xb, zb, b0, l), at(i + 1, xb, zb, b0, m), at(i + 1, xt, zt, b1, m), at(i, xt, zt, b1, l)], 0, 3);
});
const belt = (F, R) => [[F, 0.735], [F + 0.4, 0.782], [-1.2, 0.83], [-0.7, 0.868], [0.6, 0.885], [1.3, 0.872], [2.0, 0.825], [R, 0.785]];      // the crease along the flank
const bow = (F, R) => [[F, 0.14], [F + 0.45, 0.07], [-0.68, 0.13], [-0.2, 0.06], [0.2, 0], [0.8, 0.05], [1.27, 0.07], [R - 0.37, 0.05], [R - 0.07, 0.09]];
// the frame round such a pane, a thin band of it from d0 to d1 outside the glass
const around = (q, b0, b1, r, d0, d1) => {
  const s = q[1] < 0 ? -1 : 1, line = (d) => {
    const [xb, zb, xt, zt] = [q[0] + d, q[1] + s * d, q[2] + d, q[3] - s * d], p = [], at = (u, x, z, b) => p.push([x * u, z - b * (1 - Math.abs(u) ** 2.2), Math.abs(u) === 1 ? r : 0]);
    for (let i = 0; i <= 6; i++) at(i / 3 - 1, xb, zb, b0); for (let i = 6; i >= 0; i--) at(i / 3 - 1, xt, zt, b1);
    return rpoly(p, 0, 3);
  }, A = line(d0), B = line(d1);
  return A.map((a, i) => { const j = (i + 1) % A.length; return [a, A[j], B[j], B[i]]; });
};
const WS = [0.6, -0.57, 0.5, -0.22], RW = [0.58, 1.24, 0.5, 0.86];

export const buildAmazon = () => classic({
  id: 'amazon',
  dims: { length: 4.45, width: 1.62, height: 1.505, wheelbase: 2.6, track: 1.345, wheelRadius: 0.322 }, fo: 0.76,
  body: (F, R) => { const f = F + 0.07, r = R - 0.07; return {
    ds: 0.08, dzMax: 0.18,
    top: [[f, 0.52], [f + 0.012, 0.81, 0.07], [f + 0.1, 0.905, 0.1], [-1.3, 0.985, 0.4], [-0.68, 1.025, 0.04], [-0.3, 1.43, 0.14], [0.15, 1.505, 0.6], [0.85, 1.45, 0.22],
      [1.27, 1.03, 0.09], [1.65, 1.0, 0.3], [2.1, 0.925, 0.2], [r - 0.03, 0.83, 0.08], [r, 0.55]],
    bottom: [[f, 0.52], [f + 0.02, 0.38, 0.04], [f + 0.13, 0.28, 0.06], [-0.9, 0.215, 0.1], [1.0, 0.225, 0.1], [r - 0.45, 0.29, 0.2], [r - 0.04, 0.39, 0.05], [r, 0.55]],
    w: [[f, 0.735], [f + 0.3, 0.785], [-0.7, 0.803], [0.3, 0.81], [1.3, 0.803], [r - 0.35, 0.765], [r, 0.71]],
    yWaist: 0.6, tuck: 0.06, ySill: 0.22, yBelt: belt(F, R), sh: 0.03, ledge: [[f, 0], [f + 0.45, 0.03], [r - 0.5, 0.03], [r, 0]], ledgeH: 0.035, th: 0.29, thc: 0.1,
    rr: [[f, 0.1], [f + 0.4, 0.055], [-0.8, 0.055], [-0.2, 0.09], [0.85, 0.1], [1.3, 0.05], [r, 0.045]],
    crown: [[f, 0.035], [-1.2, 0.075], [-0.7, 0.05], [0, 0.04], [1.1, 0.03], [1.7, 0.02], [r, 0.02]],
    bow: bow(F, R), bowN: [[f, 2.8], [-0.68, 2.2], [1.2, 2.4], [r, 4]],
  }; },
  shape: (raw, { bulge, F, R }) => {
    // the bonnet's raised middle, wide at the windscreen and narrow at the nose; the fold along the flank from the lamp to the fin
    bulge(raw, 0.84, (x, z) => { const e = 0.17 + 0.33 * ramp((z - F) / 1.4); return 0.016 * ramp((e + 0.05 - Math.abs(x)) / 0.17) * ramp((-0.74 - z) / 0.12) * ramp((z - F - 0.12) / 0.25); });
    lift(raw, (x, y, z) => 0.03 * ramp((x - 0.55) / 0.1) * ramp((y - 0.78) / 0.09) * ramp((z - 1.3) / 0.75));      // (the fins)
    const y = keyed(belt(F, R)), b = keyed(bow(F, R));
    crease(raw, (z) => y(z + Math.sign(z) * b(z)), F + 0.3, R - 0.25);
  },
  arch: { f: 0.365, y: 0.33, r: 0.35, yr: 0.31 },
  over: [['whitealloy', 'side', [[-0.66, 0.99], [1.25, 0.99], [1.25, 1.6], [-0.66, 1.6]], { minFacing: 0.36 }],
    ['whitealloy', 'top', [...screen([0.712, -0.6, 0.712, 0.2], 0.11, 0, 0), ...screen([0.712, 1.25, 0.712, 0.2], -0.06, 0, 0)], { minFacing: 0.42 }]],
  side: [[[-0.52, 1.005], [0.15, 1.005], [0.15, 1.405], [-0.19, 1.385]], [[0.22, 1.005], [0.93, 1.005], [0.985, 1.07], [0.86, 1.32], [0.72, 1.395], [0.22, 1.41]]], sideR: 0.03, frameW: 0.012,
  posts: [[-0.29, 1.005, -0.275, 1.27], [0.75, 1.005, 0.764, 1.36]],
  lines: [[[-0.62, 0.3], [-0.64, 0.7], [-0.59, 0.98]], [[0.185, 0.3], [0.185, 0.995]], [[-0.62, 0.3], [0.185, 0.3]], [[0.185, 0.3], [0.82, 0.3], [0.9, 0.45], [1.0, 0.64], [1.03, 0.99]]],
  linesTop: [[[0.5, -1.9], [0.62, -0.72]], [[0.55, 1.36], [0.53, 2.22]]], linesRear: [[[-0.53, 0.9], [-0.51, 0.55]]],
  strips: [[[[-0.6, 0.984], [1.2, 0.984]], 0.012]], handles: [[0.08, 0.8], [0.84, 0.8]], gutter: null,
  bumperF: { y: 0.44, h: 0.1, out: 0.05, wrap: 0.4, over: [0.27] }, bumperR: { y: 0.47, h: 0.1, out: 0.05, wrap: 0.45, over: [0.3] },
  heads: [{ x: 0.575, y: 0.735, r: 0.088, in: -0.012, deep: 0.1, ring: 'silver' }],
  plate: { f: 0.33, fo: 0.03, r: 0.68, text: 'AMZ-012', black: true, w: 0.42 }, mirror: { z: -0.5, y: 0.93, w: 0.11, h: 0.09, out: 0.1 },
  name: { at: [0.27, 0.752, 0.45, 0.797] },
  art: { grille: (g, w, h) => {
    g.fillStyle = '#08090a'; g.fillRect(0, 0, w, h); g.fillStyle = '#6d7276'; for (let i = 0; i < 13; i++) g.fillRect(w * (i + 0.5) / 13 - 3, 0, 6, h);
    g.fillStyle = '#d3d7da'; for (let i = 0; i < 8; i++) g.fillRect(0, h * (i + 0.5) / 8 - 3.6, w, 7.2);
  }, name: (g, w, h) => { g.fillStyle = '#e4e6e8'; g.font = `bold italic ${h * 0.86}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('122 S', w / 2, h / 2, w * 0.96); } },
  wheel: { style: 'steel', rimR: 0.205, width: 0.155, pal: 'silver', holes: 8 },
  paint: 0x650f13,
  extra: ({ paint, glass, pal, atlas, dc, pr, ff, R }) => {
    for (const [q, b0, b1] of [[WS, 0.11, 0.05], [RW, -0.06, -0.04]]) {
      const m = { minFacing: 0.12 };
      pal.add(dc.top(around(q, b0, b1, 0.06, 0.01, 0.022), { offset: 0.004, ...m }).pal('gloss'));
      pal.add(dc.top(around(q, b0, b1, 0.06, -0.003, 0.012), { offset: 0.007, ...m }).pal('chrome'));
      glass.add(dc.top(screen(q, b0, b1, 0.06), { offset: 0.0055, ...m }));
    }
    pal.add(cyl(0.02, 0.02, 0.26, 10, { p: [-0.42, 0.345, R - 0.19], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.018, 0.018, 0.01, 10, { p: [-0.42, 0.345, R - 0.08], r: [Math.PI / 2, 0, 0] }, 'well'));      // the exhaust
    // the grille's two halves in chrome frames, a small V over them, the side lamps under the headlamps
    const half = rpoly([[0.052, 0.548], [0.36, 0.548], [0.415, 0.6], [0.405, 0.735], [0.052, 0.735]], 0.024, 3), o = { minFacing: -0.1, ...ff };
    pal.add(dc.front(grow(half, 0.013), { offset: 0.006, ...o }).pal('chrome').sym()); const g = dc.front(half, { offset: 0.009, ...o }).uvRect(CELL.grille.uv); atlas.add(g, g.mirrored());
    pal.add(dc.front(stroke([[-0.036, 0.825], [0, 0.773], [0.036, 0.825]], 0.012), { offset: 0.006, ...o }).pal('chrome'));
    pal.add(dc.front(stroke([0, 0.1, 0.2, 0.3, 0.4, 0.45, 0.5].map((x) => [x, pr.topY(x, -1.9)]), 0.006), { offset: 0.0045, ...o }).pal('line').sym());
    // the wings' round ends about the lamps
    paint.add(lathe([[0.104, -0.004], [0.111, -0.008], [0.12, -0.025], [0.13, -0.065], [0.138, -0.13], [0.142, -0.2]].reverse(), null, 24)
      .xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(0.575, 0.735, pr.frontZ(0.575, 0.735) - 0.023)).sym());
    const z = pr.frontZ(0.575, 0.58);
    pal.add(cyl(0.036, 0.04, 0.02, 16, { p: [0.575, 0.58, z - 0.002], r: [-Math.PI / 2, 0, 0] }, 'chrome').sym(), blob(0.062, 0.062, 0.04, { p: [0.575, 0.58, z - 0.008] }, 'amber', 2, 6).sym());
    // the tail lamps upright on the fins' ends, the lid's handle with the plate's light
    const x = 0.63, zr = pr.rearZ(x, 0.75);
    pal.add(blob(0.082, 0.26, 0.07, { p: [x, 0.745, zr - 0.012] }, 'chrome', 3, 7).sym(), blob(0.062, 0.235, 0.07, { p: [x, 0.745, zr + 0.001] }, 'reflector', 3, 7).sym());
    pal.add(blob(0.2, 0.03, 0.05, { p: [0, 0.76, pr.rearZ(0, 0.76) + 0.012] }, 'chrome', 4, 5));
  },
});
