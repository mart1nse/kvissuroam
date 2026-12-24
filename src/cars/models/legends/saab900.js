// Saab 900 Turbo 16S, the three door Aero (from 1987, built in Uusikaupunki too): 4.68 x 1.69 x 1.42, wheelbase 2.517: a long nose before the front
// wheels, a screen bent round like a helmet's, the long sloping hatch with its rubber lip, grey skirts all round and three spoke wheels.
// (dims.length is the body's own, the bumpers make the rest)
import { classic, CELL, grow, rpoly, rect, flare, sweep, sideLine, fromGeo, tube, THREE } from './classic.js';

// a pane seen from above, its edges bent as the body's bow bends them: b and t = [half width, z in the middle, how far back the body's edge lies, its half width]
const bent = (b, t, r, n = 12) => {
  const at = ([hw, z, B, X], u) => [u * hw, z + B * (1 - Math.sqrt(1 - Math.min(1, Math.abs(u * hw / X)) ** 2))], p = [];
  // (round corners: towards its ends the lower edge climbs by up to r of the pane's height, the upper one comes down as much)
  for (const e of [0, 1]) for (let i = 0; i <= n; i++) {
    const u = (e ? -1 : 1) * -Math.cos(Math.PI * i / n), a = Math.min(1, Math.max(0, (Math.abs(u) - 0.85) / 0.15)), k = r * (1 - Math.sqrt(1 - a * a)), q0 = at(b, u), q1 = at(t, u), m = e ? 1 - k : k;
    p.push([q0[0] + (q1[0] - q0[0]) * m, q0[1] + (q1[1] - q0[1]) * m]);
  }
  return p;
};
// the frame round a pane, between d0 and d1 outside its edge
const frame = (q, d0, d1) => { const a = grow(q, d0), b = grow(q, d1); return q.map((_, i) => { const k = (i + 1) % q.length; return [a[i], a[k], b[k], b[i]]; }); };

export const buildSaab900 = () => classic({
  id: 'saab900',
  dims: { length: 4.6, width: 1.69, height: 1.42, wheelbase: 2.517, track: 1.42, wheelRadius: 0.307 }, fo: 0.95,
  body: (F, R) => ({ ds: 0.085, dzMax: 0.19,
    top: [[F, 0.42], [F + 0.01, 0.56, 0.02], [F + 0.1, 0.765, 0.04], [F + 0.5, 0.85, 0.3], [-0.96, 0.94, 0.03], [-0.46, 1.36, 0.14], [0.05, 1.42, 0.4], [0.84, 1.365, 0.45], [1.3, 1.19, 0.4],
      [1.84, 0.98, 0.1], [2.15, 0.935, 0.15], [R - 0.05, 0.87, 0.07], [R - 0.01, 0.6, 0.03], [R, 0.45]],
    bottom: [[F, 0.42], [F + 0.01, 0.32, 0.03], [F + 0.1, 0.22, 0.06], [-1.0, 0.19, 0.1], [1.2, 0.19, 0.1], [R - 0.12, 0.27, 0.06], [R - 0.01, 0.36, 0.03], [R, 0.45]],
    w: [[F, 0.74], [F + 0.3, 0.79], [-1.3, 0.82], [0, 0.825], [1.2, 0.82], [1.9, 0.79], [R, 0.74]],
    yWaist: 0.62, tuck: 0.05, ySill: 0.19, yBelt: [[F, 0.7], [-1.0, 0.9], [0, 0.935], [0.8, 0.955], [1.6, 0.98], [R, 0.8]], sh: 0.03, ledge: [[F, 0.004], [-1, 0.01], [0, 0.015], [1.2, 0.01], [R, 0.004]],
    th: [[F, 0.35], [-1, 0.3], [0.8, 0.32], [1.4, 0.4], [R, 0.4]], thc: [[F, 0], [0, 0.3], [1, 0.3], [R, 0]],
    rr: [[F, 0.05], [-1, 0.05], [-0.4, 0.08], [0.8, 0.08], [1.6, 0.06], [R, 0.05]], crown: [[F, 0.02], [-1, 0.03], [0, 0.04], [1.3, 0.04], [R, 0.02]],
    bow: [[F, 0.15], [-1.5, 0.22], [-0.96, 0.4], [-0.46, 0.21], [-0.1, 0.02], [0, 0], [0.6, 0.02], [1.0, 0.1], [1.8, 0.18], [R, 0.16]], bowN: [[F, 3], [-1.4, 2.2], [-1.0, 2], [1, 2.2], [R, 3.2]],
  }),
  arch: { f: 0.335, y: 0.31 }, frame: 'bumper', frameW: 0.018,
  side: [[[-0.46, 0.965], [0.49, 0.975], [0.49, 1.325], [-0.14, 1.325, 0.05]], [[0.57, 0.975], [1.27, 0.995, 0.07], [1.17, 1.13, 0.1], [0.9, 1.27, 0.12], [0.57, 1.325]]],
  lines: [[[-0.66, 0.42], [-0.68, 0.7], [-0.63, 0.9]], [[0.53, 0.42], [0.53, 0.96]], [[-2.0, 0.71], [-1.5, 0.775], [-0.9, 0.845], [-0.63, 0.905]]],
  linesTop: [[[0, -0.16], [0.36, -0.16], [0.38, 0.0], [0.38, 0.32], [0, 0.32]]], linesRear: [[[0.62, 1.04], [0.65, 0.93], [0.665, 0.86], [0.665, 0.81]], [[0.665, 0.6], [0.665, 0.56]]], tailD: 0.9,
  strips: [[[[-0.97, 0.585], [0.97, 0.585]], 0.038, 'bumper']], posts: [[0.505, 0.972, 0.555, 1.33]], postPal: 'bumper', handles: [[0.36, 0.86]], handlePal: 'plastic',
  bumperF: { y: 0.45, h: 0.2, out: 0.035, wrap: 0.6, flat: true, pal: 'clad', taper: false, rub: 0.16, rubY: 0.03 },
  bumperR: { y: 0.45, h: 0.2, out: 0.035, wrap: 0.76, flat: true, pal: 'clad', taper: false, rub: 0.16, rubY: 0.03 },
  over: [['clad', 'front', rect(-0.8, 0.1, 0.8, 0.4)], ['clad', 'rear', rect(-0.8, 0.1, 0.8, 0.4)], ['clad', 'side', [rect(-3, 0.1, -1.55, 0.4), rect(-0.98, 0.1, -0.86, 0.4), rect(0.86, 0.1, 0.98, 0.4), rect(1.55, 0.1, 3, 0.4)]]],
  grille: { poly: [[-0.33, 0.585], [0.33, 0.585], [0.35, 0.745], [-0.35, 0.745]], ring: 'gloss', art: true },
  heads: [{ poly: [[0.375, 0.585], [0.645, 0.585], [0.65, 0.745], [0.385, 0.745]], round: 0.015 }],
  tails: [['gloss', [[-0.01, 0.61], [0.72, 0.61], [0.72, 0.8], [-0.01, 0.8]], 0.01], ['art', [[0.34, 0.62], [0.715, 0.62], [0.715, 0.79], [0.34, 0.79]], 0.012]],
  plate: { f: 0.45, fo: 0.066, r: 0.705, text: 'SAB-090', w: 0.5 }, mirror: { y: 0.965, z: -0.4, w: 0.17, h: 0.11, out: 0.08, c: 'paint' }, pipes: [[-0.52, 0.28, 0.022], [-0.46, 0.28, 0.022]],
  extra({ dc, pal, glass, atlas, pr, F, HZ, ff, fr, shell }) {
    const ws = bent([0.735, -0.945, 0.4, 0.79], [0.58, -0.45, 0.21, 0.66], 0.12), o = { minFacing: 0.08 };
    const rw = bent([0.57, 1.75, -0.17, 0.74], [0.5, 0.94, -0.08, 0.64], 0.08);
    for (const q of [ws, rw]) { pal.add(dc.top(frame(q, -0.004, 0.026), { offset: 0.006, ...o }).pal('gloss')); glass.add(dc.top(q, { offset: 0.005, ...o })); }
    for (const z of [-HZ, HZ]) pal.add(flare(pr, z, 0.31, 0.336, { r1: 0.39, out: 0.016, a0: 4, a1: 176, hard: true, n: 18 }).pal('clad'));
    // the skirt between the wheels, and the amber winkers round the corners
    pal.add(sweep(sideLine(shell, 0.34, -0.9, 0.9, 10), 0, [[-0.05, 0.185], [0.004, 0.175], [0.022, 0.2], [0.024, 0.37], [-0.002, 0.405]],
      { steps: [0, 0.03, 0.45, 0.9, 1.35, 1.77, 1.8], taper: (u) => Math.min(1, u * 60, (1 - u) * 60) }).pal('clad').sym());
    pal.add(dc.front([[0.663, 0.588], [0.72, 0.588], [0.72, 0.706], [0.668, 0.73]], { offset: 0.007, minFacing: 0.02, ...ff }).pal('amber').sym());
    pal.add(dc.side(rpoly([[F + 0.05, 0.588], [F + 0.3, 0.588], [F + 0.28, 0.705], [F + 0.1, 0.728]], 0.012, 2), { offset: 0.007, minFacing: 0.45 }).pal('amber').sym());
    // its names either side of the lid, the wipers
    const [a, b, c, d] = CELL.name.uv, m = (a + c) / 2;
    for (const [x0, x1, k] of [[-0.62, -0.38, 0], [0.38, 0.62, 1]]) atlas.add(dc.rear(rect(x0, 0.812, x1, 0.856), { offset: 0.0075, minFacing: 0.02, ...fr }).uvRect(k ? [m, b, c, d] : [a, b, m, d]));
    for (const x of [-0.5, 0.02]) pal.add(tube([0, 0.16, 0.32, 0.48].map((q, k) => { const X = x + q, z = -0.94 + 0.025 * k + 0.32 * X * X; return [X, pr.topY(X, z) + 0.013, z]; }), 0.007, null, 'plastic', 4));
    // the rubber lip under the hatch's window: a ramp bent as the window is, running out at its ends
    const P = [], K = 18, row = (i) => {
      const u = -Math.cos(Math.PI * i / K), x = u * 0.66, z = 1.83 - 0.17 * (1 - Math.sqrt(1 - (x / 0.74) ** 2)), t = Math.min(1, (1 - Math.abs(u)) / 0.3);
      const h = 0.004 + 0.052 * t * (2 - t), e = 0.3 + 0.7 * Math.sqrt(t), y = (q) => pr.topY(x, q);
      return [[-0.05, 0.003, 0], [0.02, 0.004, 0.5], [0.07, 0, 1], [0.085, -0.004, 0.8], [0.075, -0.01, 0]].map(([d, up, k]) => [x, y(z + d * e) + up + h * k, z + d * e]);
    };
    for (let i = 0, a = row(0); i < K; i++) { const b = row(i + 1); for (let k = 0; k < 4; k++) P.push(...a[k], ...a[k + 1], ...b[k], ...b[k], ...a[k + 1], ...b[k + 1]); a = b; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); pal.add(fromGeo(g, null, 'plastic'));
  },
  art: {
    name: (g, w, h) => { g.fillStyle = '#d5d8db'; g.font = `bold ${h * 0.62}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SAAB 900', w * 0.25, h / 2, w * 0.46); g.fillText('TURBO 16S', w * 0.75, h / 2, w * 0.46); },
    grille: (g, w, h) => {
      g.fillStyle = '#08090a'; g.fillRect(0, 0, w, h); g.fillStyle = '#3b3f43'; for (let i = 0; i < 6; i++) g.fillRect(0, h * (i + 0.42) / 6, w, h * 0.045);
      const f = () => { g.beginPath(); g.moveTo(w * 0.26, h * 0.06); g.lineTo(w * 0.74, h * 0.06); g.lineTo(w * 0.68, h * 0.92); g.lineTo(w * 0.32, h * 0.92); g.closePath(); };
      f(); g.fillStyle = '#0b0c0d'; g.fill(); g.strokeStyle = '#d8dcdf'; g.lineWidth = 11; g.stroke(); g.fillStyle = '#c9cdd1'; g.fillRect(w * 0.3, h * 0.45, w * 0.4, h * 0.09);
    },
    tail: (g, w, h) => {
      g.fillStyle = '#8c0a0a'; g.fillRect(0, 0, w, h); g.fillStyle = '#d07408'; g.fillRect(w * 0.72, 0, w * 0.28, h); g.fillStyle = '#e2ddd6'; g.fillRect(0, h * 0.5, w * 0.3, h * 0.5);
      g.fillStyle = 'rgba(0,0,0,0.18)'; for (let y = 0; y < h; y += 7) g.fillRect(0, y, w, 2);
      g.fillStyle = '#0a0a0b'; g.fillRect(w * 0.7, 0, 4, h); g.fillRect(w * 0.3, 0, 4, h); g.fillRect(0, h * 0.48, w * 0.3, 4);
    },
  },
  wheel: { style: 'spoke', n: 3, rimR: 0.204, width: 0.185, pal: 'silver', big: 0.57, dish: 0.45 },
  paint: 0x5a0a10, finish: { metalness: 0.25, roughness: 0.32 },
});
