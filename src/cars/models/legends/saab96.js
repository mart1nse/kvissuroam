// Saab 96 V4 (about 1970, built in Uusikaupunki too): 4.17 x 1.59 x 1.47, wheelbase 2.498, front wheel drive and a freewheel: a drop of water
// with a long nose, its back one curve from the driver's head to the bumper. It stands as the rally cars did, two round lamps before the grille.
// (dims.length is the body's own, the bumpers make the rest)
import { classic, barsArt, bulge, box, blob, cyl, tube, lathe, fromGeo, grow, rpoly, Soup, THREE } from './classic.js';

const bell = (d, w) => Math.exp(-(d * d) / (w * w));
// a pane seen from above, its edges bent as the body's bow bends them: b and t = [half width, z in the middle, how far back the body's edge lies, its half width]
const bent = (b, t, r, n = 12) => {
  const at = ([hw, z, B, X], u) => [u * hw, z + B * (1 - Math.sqrt(1 - Math.min(1, Math.abs(u * hw / X)) ** 2))], p = [];
  // (round corners: towards its ends the lower edge climbs by up to r of the pane's height, the upper one comes down as much)
  for (const e of [0, 1]) for (let i = 0; i <= n; i++) {
    const u = (e ? -1 : 1) * -Math.cos(Math.PI * i / n), a = Math.min(1, Math.max(0, (Math.abs(u) - 0.75) / 0.25)), k = r * (1 - Math.sqrt(1 - a * a)), q0 = at(b, u), q1 = at(t, u), m = e ? 1 - k : k;
    p.push([q0[0] + (q1[0] - q0[0]) * m, q0[1] + (q1[1] - q0[1]) * m]);
  }
  return p;
};
// the frame round a pane, between d0 and d1 outside its edge
const frame = (q, d0, d1) => { const a = grow(q, d0), b = grow(q, d1); return q.map((_, i) => { const k = (i + 1) % q.length; return [a[i], a[k], b[k], b[i]]; }); };

export const buildSaab96 = () => classic({
  id: 'saab96',
  dims: { length: 4.08, width: 1.59, height: 1.47, wheelbase: 2.498, track: 1.25, wheelRadius: 0.318 }, fo: 0.8,
  body: (F, R) => ({ ds: 0.07, dzMax: 0.15,
    top: [[F, 0.52], [F + 0.01, 0.68, 0.03], [F + 0.05, 0.8, 0.06], [F + 0.3, 0.875, 0.15], [-1.15, 0.935, 0.3], [-0.66, 0.975, 0.03], [-0.18, 1.41, 0.16], [0.16, 1.47, 0.3], [0.55, 1.445, 0.3], [0.95, 1.33, 0.35],
      [1.35, 1.12, 0.3], [1.7, 0.9, 0.3], [R - 0.08, 0.72, 0.15], [R - 0.01, 0.55, 0.05], [R, 0.5]],
    bottom: [[F, 0.52], [F + 0.01, 0.4, 0.04], [F + 0.12, 0.27, 0.08], [-1.0, 0.22, 0.1], [1.2, 0.22, 0.1], [R - 0.15, 0.3, 0.1], [R - 0.01, 0.42, 0.04], [R, 0.5]],
    w: [[F, 0.7], [F + 0.2, 0.745], [-1.2, 0.785], [-0.3, 0.795], [0.6, 0.785], [1.2, 0.76], [1.7, 0.71], [R - 0.1, 0.66], [R, 0.63]],
    yWaist: 0.6, tuck: 0.07, ySill: 0.22, yBelt: [[F, 0.7], [-1.2, 0.82], [-0.5, 0.9], [0.4, 0.92], [1.1, 0.89], [1.55, 0.8], [R, 0.68]], sh: [[F, 0.02], [0, 0.05], [1.2, 0.05], [R, 0.03]],
    ledge: [[F, 0.005], [-0.8, 0.02], [-0.2, 0.035], [1.0, 0.03], [R, 0.01]], th: [[F, 0.3], [-0.5, 0.34], [0.8, 0.36], [1.3, 0.45], [R, 0.35]], thc: [[F, 0], [0, 0.25], [1, 0.4], [R, 0.2]],
    rr: [[F, 0.07], [-0.8, 0.09], [-0.2, 0.1], [0.8, 0.12], [1.4, 0.14], [R, 0.08]], crown: [[F, 0.03], [-0.7, 0.05], [0, 0.05], [1.3, 0.05], [R, 0.03]],
    bow: [[F, 0.09], [F + 0.4, 0.12], [-0.66, 0.2], [-0.15, 0.06], [0, 0], [0.4, 0], [0.9, 0.12], [1.4, 0.25], [R, 0.2]], bowN: [[F, 4], [-1.2, 2.6], [-0.6, 2], [1, 2], [1.5, 2.2], [R, 3]],
  }),
  shape: (raw) => bulge(raw, 0.6, (x, z) => (z > -0.72 ? 0 : Math.min(1, (-0.72 - z) / 0.2) * Math.min(1, Math.max(0, z + 2.02) / 0.15)
    * (0.018 * bell(x, 0.24) * Math.min(1, Math.max(0, -0.9 - z) / 0.5) - 0.026 * bell(Math.abs(x) - 0.52, 0.07)))),
  arch: { f: 0.348, y: 0.315, r: 0.345, yr: 0.245 },
  side: [[[-0.42, 0.955], [0.44, 0.97], [0.44, 1.325], [-0.03, 1.325, 0.05]], [[0.51, 0.97], [1.03, 0.965, 0.06], [0.97, 1.15, 0.1], [0.76, 1.3, 0.12], [0.51, 1.325]]],
  posts: [[-0.16, 0.96, -0.146, 1.21]], frameW: 0.012,
  lines: [[[-0.6, 0.28], [-0.63, 0.62], [-0.55, 0.92]], [[0.475, 0.28], [0.475, 0.95]], [[-0.6, 0.28], [0.475, 0.28]]],
  linesTop: [[[0.5, -1.97], [0.52, -1.5], [0.575, -0.74]]], linesRear: [[[0.42, 1.03], [0.45, 0.9], [0.455, 0.78], [0.44, 0.65], [0.42, 0.53]]], tailD: 0.8,
  handles: [[0.37, 0.84]], strips: [[[[-0.8, 0.345], [0.84, 0.345]], 0.014]], sideBits: [['steel', [[1.1, 1.0], [1.125, 1.02], [1.04, 1.145], [1.015, 1.13]]]],
  bumperF: { y: 0.47, h: 0.075, out: 0.03, wrap: 0.42, over: [0.36] }, bumperR: { y: 0.47, h: 0.075, out: 0.03, wrap: 0.42, over: [0.36] },
  grille: { poly: [[-0.4, 0.6], [0.4, 0.6], [0.4, 0.73], [0.29, 0.735], [0.24, 0.79], [-0.24, 0.79], [-0.29, 0.735], [-0.4, 0.73]], ring: 'chrome', ringW: 0.016, art: true },
  heads: [{ poly: [[0.43, 0.6], [0.63, 0.6], [0.63, 0.735], [0.43, 0.735]], round: 0.03, ring: 'chrome' }, { x: 0.25, y: 0.665, r: 0.085, in: -0.1, deep: 0.03, ring: 'silver' }],
  frontBits: [['amber', [[0.45, 0.53], [0.62, 0.53], [0.62, 0.572], [0.45, 0.572]], 0.015]],
  plate: { f: 0.36, fo: 0.02, r: 0.62, text: 'SAA-096', black: true, w: 0.42 }, mirror: { y: 0.98, z: -0.42, w: 0.1, h: 0.08, out: 0.06 },
  name: { at: [0.16, 0.735, 0.4, 0.78] },
  extra({ dc, pal, glass, pr, R, HZ, ff }) {
    // the screens, bent round
    const ws = bent([0.625, -0.635, 0.2, 0.7], [0.515, -0.2, 0.08, 0.6], 0.2), rw = bent([0.52, 1.4, -0.24, 0.62], [0.45, 1.04, -0.14, 0.56], 0.42);
    for (const q of [ws, rw]) {
      const o = { minFacing: 0.1 };
      pal.add(dc.top(frame(q, -0.004, 0.026), { offset: 0.0058, ...o }).pal('gloss'), dc.top(frame(q, 0.007, 0.018), { offset: 0.0068, ...o }).pal('chrome'));
      glass.add(dc.top(q, { offset: 0.005, ...o }));
    }
    for (const x of [-0.36, 0.06]) pal.add(tube([0, 0.14, 0.28, 0.42].map((d, k) => { const X = x + d, z = -0.62 + 0.03 * k + 0.1 * X * X; return [X, pr.topY(X, z) + 0.012, z]; }), 0.006, null, 'plastic', 4));
    // the tail's lamps stand on the wings' ends: red under amber in one bright frame
    const lamp = new THREE.Matrix4().makeRotationY(0.4).setPosition(0.555, 0.655, pr.rearZ(0.54, 0.62) - 0.012);
    pal.add(new Soup().add(blob(0.1, 0.2, 0.09, {}, 'chrome', 6, 7), blob(0.08, 0.108, 0.05, { p: [0, -0.034, 0.03] }, 'reflector', 4, 6),
      blob(0.08, 0.058, 0.05, { p: [0, 0.055, 0.03] }, 'amber', 4, 6)).xform(lamp).sym());
    // the round lamps' bowls and feet, the square lamps' broad bezels, flaps behind the wheels, the pipe
    const z = pr.frontZ(0.25, 0.665) - 0.1, at = new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(0.25, 0.665, z - 0.012);
    const ring = lathe([[0.1, -0.03], [0.1, 0.004], [0.094, 0.014], [0.084, 0.002]], 'chrome', 24).xform(at).sym();
    pal.add(ring, cyl(0.012, 0.012, 0.12, 6, { p: [0.25, 0.54, z + 0.02] }, 'plastic').sym());
    pal.add(fromGeo(new THREE.SphereGeometry(0.1, 18, 6, 0, Math.PI * 2, 0, Math.PI / 2), { p: [0.25, 0.665, z + 0.005], r: [Math.PI / 2, 0, 0], s: [1, 0.7, 1] }, 'silver').sym());
    pal.add(dc.front(grow(rpoly([[0.43, 0.6], [0.63, 0.6], [0.63, 0.735], [0.43, 0.735]], 0.03, 3), 0.022), { offset: 0.0035, minFacing: -0.1, ...ff }).pal('chrome').sym());
    for (const zz of [-HZ + 0.36, HZ + 0.35]) pal.add(box(0.15, 0.18, 0.008, { p: [0.62, 0.23, zz] }, 'rubber').sym());
    pal.add(cyl(0.018, 0.018, 0.4, 10, { p: [-0.4, 0.29, R - 0.2], r: [Math.PI / 2, 0, 0] }, 'steel'), cyl(0.014, 0.014, 0.01, 8, { p: [-0.4, 0.29, R], r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  art: {
    grille: (g, w, h) => { barsArt(9, 0, '#c4c9cd')(g, w, h); g.fillStyle = '#e4e7ea'; g.fillRect(w * 0.485, 0, w * 0.03, h); },
    name: (g, w, h) => { g.fillStyle = '#e6e8ea'; g.font = `bold italic ${h * 0.7}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SAAB 96 V4', w / 2, h / 2, w * 0.96); },
  },
  wheel: { style: 'steel', rimR: 0.195, width: 0.155, pal: 'silver' },
  paint: 0xb52d0c,
});
