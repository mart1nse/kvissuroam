// RAF-2203, the wedge that followed it out of Riga from 1976 to 1997 and drove as minibus, route taxi and ambulance all over: 4.98 x 2.035 x 1.97 m,
// wheelbase 2.62. The windscreen and the face under it lean back in nearly one line; square lamps at the ends of a black slatted band, big panes with
// thin pillars, four doors: the driver's, the passenger's, one behind it on the right and the back one hinged at the roof.
import { classic, rpoly, rect, stroke, grow, blob, cyl, tube, box, sideLine, sweep } from './classic.js';

const BELT = 1.055;
// (band: the ambulance, a red band round the waist and a blue lamp on the roof, no cross on it: a kind of its own, as a parked car's paint is one colour)
const van = (band) => classic({
  id: band ? 'raf2203a' : 'raf2203',
  dims: { length: 4.98, width: 2.035, height: 1.97, wheelbase: 2.62, track: 1.5, wheelRadius: 0.336 }, fo: 1.17,
  body: (F, R) => { const f = F + 0.055, r = R - 0.055; return {
    ds: 0.09, dzMax: 0.2,
    top: [[f, 0.55], [f + 0.006, 0.66, 0.03], [f + 0.045, 0.9, 0.03], [f + 0.15, 1.105, 0.05], [f + 0.72, 1.81, 0.1], [f + 0.92, 1.895, 0.16], [-0.8, 1.945, 0.4], [0.2, 1.97, 0.8], [1.6, 1.955, 0.4],
      [r - 0.24, 1.925, 0.1], [r - 0.15, 1.84, 0.09], [r - 0.035, 1.1, 0.08], [r - 0.006, 0.75, 0.04], [r, 0.55]],
    bottom: [[f, 0.55], [f + 0.01, 0.45, 0.04], [f + 0.14, 0.32, 0.07], [-1.0, 0.28, 0.1], [1.2, 0.285, 0.1], [r - 0.3, 0.33, 0.1], [r - 0.02, 0.43, 0.05], [r, 0.55]],
    w: [[f, 0.93], [f + 0.25, 0.975], [-1.2, 1.0], [0, 1.0], [1.5, 0.998], [r - 0.25, 0.975], [r, 0.93]],
    yWaist: 0.8, tuck: 0.09, ySill: 0.28, yBelt: [[f, 1.0], [-1.6, 1.03], [-1.0, BELT], [r, BELT]], sh: 0.02, ledge: 0.014, th: 0.15, thc: 0.07,
    rs: 0.05, rr: [[f, 0.05], [f + 0.7, 0.07], [-0.9, 0.1], [r - 0.3, 0.1], [r, 0.05]], crown: [[f, 0.015], [f + 0.8, 0.04], [0, 0.05], [r - 0.3, 0.04], [r, 0.015]],
    bow: [[f, 0.13], [f + 0.6, 0.15], [-1.2, 0.03], [-0.9, 0], [r - 0.5, 0], [r - 0.2, 0.05], [r, 0.07]], bowN: [[f, 2.9], [f + 0.6, 2.5], [r - 0.3, 3.4], [r, 3.6]],
  }; },
  shape: (raw, { HZ }) => {      // (the arches' lips stand a finger out of the flank)
    const P = raw.p; for (let i = 0; i < P.length; i += 3) for (const z of [-HZ, HZ]) { const q = Math.hypot(P[i + 2] - z, P[i + 1] - 0.35), k = Math.max(0, 1 - Math.max(0, q - 0.42) / 0.09); if (k > 0 && Math.abs(P[i]) > 0.8) P[i] += Math.sign(P[i]) * 0.012 * k * k * (3 - 2 * k); }
  },
  arch: { f: 0.395, r: 0.385, y: 0.35 }, noseD: 0.35,
  side: [[[-1.905, 1.085], [-0.92, 1.115], [-0.92, 1.7], [-1.42, 1.7]], [[-0.76, 1.12], [0.02, 1.12], [0.02, 1.7], [-0.76, 1.7]], [[0.14, 1.12], [1.1, 1.12], [1.1, 1.7], [0.14, 1.7]],
    [[1.22, 1.12], [2.17, 1.12], [2.09, 1.7], [1.22, 1.7]]],
  sideR: 0.06, frame: 'rubber', frameW: 0.02, hatch: [0.76, 1.13, 0.67, 1.7], hatchD: 0.5, paneR: 0.07, sealPal: 'rubber', tailD: 0.45,
  posts: [[-1.5, 1.09, -1.48, 1.62], [-0.38, 1.12, -0.362, 1.7], [0.61, 1.12, 0.628, 1.7], [1.66, 1.12, 1.678, 1.7]], postPal: 'plastic',
  lines: [[[-1.99, 0.52], [-2.02, 0.85], [-1.97, 1.05], [-1.45, 1.77], [-0.85, 1.77]]],
  linesRear: [[[0.8, 0.56], [0.81, 1.08], [0.72, 1.74], [0.66, 1.785], [0, 1.795]], [[0, 0.56], [0.8, 0.56]]],
  strips: [[[[-2.05, 0.945], [2.26, 0.975]], 0.012, 'line']],
  handles: [[-0.95, 0.9]], handlePal: 'chrome', gutter: [-1.3, 2.1, [[-1.62, 1.745], [-1.38, 1.812], [-0.6, 1.835], [2.0, 1.83], [2.16, 1.79]]], gutterPal: 'silver',
  bumperF: { y: 0.5, h: 0.125, out: 0.05, wrap: 0.42, flat: true, pal: 'silver', rub: 0.24, n: 16 }, bumperR: { y: 0.5, h: 0.125, out: 0.05, wrap: 0.36, flat: true, pal: 'silver', rub: 0.24, n: 16 },
  grille: { poly: rpoly([[-0.83, 0.7], [0.83, 0.7], [0.83, 0.905], [-0.83, 0.905]], 0.03), ring: 'gloss', ringW: 0.008, art: true },
  heads: [{ poly: [[-0.795, 0.722], [-0.555, 0.722], [-0.555, 0.885], [-0.795, 0.885]], ring: 'chrome', round: 0.045 }],
  frontBits: [['amber', [[-0.79, 0.62], [-0.64, 0.62], [-0.64, 0.668], [-0.79, 0.668]]], ['lens', [[-0.635, 0.62], [-0.57, 0.62], [-0.57, 0.668], [-0.635, 0.668]]]],
  tails: [['chrome', [[0.805, 0.66], [0.895, 0.66], [0.895, 1.02], [0.805, 1.02]]], ['amber', [[0.813, 0.905], [0.887, 0.905], [0.887, 1.012], [0.813, 1.012]]],
    ['reflector', [[0.813, 0.775], [0.887, 0.775], [0.887, 0.9], [0.813, 0.9]]], ['lens', [[0.813, 0.668], [0.887, 0.668], [0.887, 0.77], [0.813, 0.77]]]],
  plate: { f: 0.355, fo: 0.02, r: 0.72, ro: 0.014, text: '02-20 LV', w: 0.44 }, mirror: { y: 1.2, z: -1.72, w: 0.12, h: 0.18, out: 0.14, c: 'plastic' },
  art: { grille: (g, w, h) => {      // seven grey slats in black
    g.fillStyle = '#08090a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 7; i++) { const y = h * (i + 0.5) / 7; g.fillStyle = '#45494d'; g.fillRect(0, y - 6, w, 12); g.fillStyle = '#7b8085'; g.fillRect(0, y - 6, w, 4); }
  } },
  wheel: { style: 'steel', rimR: 0.2, width: 0.18, pal: 'silver', holes: 10 },
  extra: ({ dc, pr, raw, glass, pal, F, R }) => {
    // the windscreen, wide and leaning, in its rubber; the slot of the heater's air under it
    const o = { minFacing: 0.05, filter: (v) => v[2] < F + 1.1 }, q = rpoly([[-0.87, 1.165], [-0.45, 1.14], [0, 1.135], [0.45, 1.14], [0.87, 1.165], [0.735, 1.73], [0.35, 1.757], [0, 1.762], [-0.35, 1.757], [-0.735, 1.73]], 0.07, 3);
    pal.add(dc.front(grow(q, 0.026), { offset: 0.003, ...o }).pal('rubber')); glass.add(dc.front(q, { offset: 0.005, ...o }));
    pal.add(dc.front([rect(-0.42, 1.045, -0.06, 1.068), rect(0.06, 1.045, 0.42, 1.068)], { offset: 0.004, ...o }).pal('line'));
    pal.add(dc.front(stroke([[-0.9, 0.955], [0.9, 0.955]], 0.007), { offset: 0.004, ...o }).pal('line'));
    for (const x of [-0.6, 0.06]) { const p = []; for (let k = 0; k <= 4; k++) { const xx = x + 0.5 * k / 4, y = 1.15 + 0.07 * k / 4; p.push([xx, y, pr.frontZ(xx, y) - 0.016]); } pal.add(tube(p, 0.008, null, 'plastic', 4)); }
    // the passengers' door on the right and the seams of the left, the filler's flap
    const L = (l) => dc.side(stroke(l, 0.007), { offset: 0.0045 }).pal('line');
    pal.add(L([[-0.85, 0.36], [-0.85, 1.77]]).sym(), L([[-0.82, 0.36], [-0.82, 1.77], [0.08, 1.77], [0.08, 0.36], [-0.82, 0.36]]), L([[1.86, 0.7], [1.86, 0.86], [2.02, 0.86], [2.02, 0.7], [1.86, 0.7]]).mirrored());
    pal.add(blob(0.022, 0.02, 0.13, { p: [pr.sideX(-0.02, 0.9) + 0.012, 0.9, -0.02] }, 'chrome', 4, 5));
    // a rubber strip low along the flank between the wheels, small side winkers, the slots for air behind the last pane
    const s = sideLine(raw, 0.62, -0.88, 0.89, 8); pal.add(sweep(s, 0.62, [[-0.004, -0.022], [0.012, -0.019], [0.014, 0.019], [-0.004, 0.022]], { n: 8 }).pal('plastic').sym());
    pal.add(blob(0.022, 0.034, 0.06, { p: [pr.sideX(-1.83, 0.86), 0.86, -1.83] }, 'amber', 3, 4).sym());
    pal.add(dc.side([0, 1, 2, 3].map((i) => rect(2.2 - i * 0.004, 1.22 + i * 0.07, 2.27 - i * 0.004, 1.245 + i * 0.07)), { offset: 0.004, minFacing: 0.4 }).pal('line').sym());
    // the back door's handle and the lamp over the plate, its two hinges at the roof, the roof's air hatch, the pipe
    pal.add(box(0.16, 0.026, 0.03, { p: [0, 0.98, pr.rearZ(0, 0.98) + 0.012] }, 'chrome'), box(0.26, 0.028, 0.045, { p: [0, 0.8, pr.rearZ(0, 0.8) + 0.016] }, 'plastic'));
    pal.add(box(0.07, 0.03, 0.05, { p: [0.4, pr.topY(0.4, R - 0.36) + 0.004, R - 0.36] }, 'plastic').sym());
    pal.add(dc.top(stroke([[-0.27, -0.95], [0.27, -0.95], [0.27, -0.45], [-0.27, -0.45], [-0.27, -0.95]], 0.012), { offset: 0.004, minFacing: 0.5 }).pal('line'));
    if (band) {
      pal.add(dc.side([[-1.94, 0.965], [2.27, 0.992], [2.27, 1.082], [-0.95, 1.077], [-1.86, 1.05]], { offset: 0.0038, minFacing: 0.4 }).pal('bandred').sym());
      pal.add(dc.rear(rect(-0.78, 0.99, 0.78, 1.08), { offset: 0.0038, minFacing: 0.1, filter: (v) => v[2] > R - 0.4 }).pal('bandred'));
      const y = pr.topY(0, -1.0); pal.add(cyl(0.09, 0.1, 0.03, 20, { p: [0, y + 0.008, -1.0] }, 'plastic'), cyl(0.062, 0.076, 0.13, 18, { p: [0, y + 0.085, -1.0] }, 'lampblue'));
    }
    pal.add(cyl(0.02, 0.02, 0.4, 10, { p: [-0.62, 0.31, R - 0.28], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.018, 0.018, 0.01, 10, { p: [-0.62, 0.31, R - 0.1], r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  paint: band ? 0xf2f1ec : 0xe9e3d0, finish: { metalness: 0.05, roughness: 0.38 },
});
export const buildRaf2203 = () => van(false), buildRaf2203A = () => van(true);
