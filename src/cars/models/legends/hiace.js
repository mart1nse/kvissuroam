// Toyota Hiace, the short van of 1982 to 1989 (H50): what Finland's dance bands and builders drove, 4.43 x 1.69 x 1.93 m, wheelbase 2.295. One box:
// the seats over the front wheels, the windscreen standing right on the nose, windows all along, a sliding door on the right with its rail, white
// over a coloured flank.
import { clipSoup } from '../kit.js';
import { classic, rect, rpoly, grow, stroke, tube, box, blob, cyl } from './classic.js';

const SPLIT = 0.955;      // where the flank's colour ends and the white begins
export const buildHiace = () => classic({
  id: 'hiace',
  dims: { length: 4.43, width: 1.69, height: 1.93, wheelbase: 2.295, track: 1.45, wheelRadius: 0.322 }, fo: 0.97,
  body: (F, R) => ({
    ds: 0.085, dzMax: 0.2,
    top: [[F, 0.5], [F + 0.01, 0.6, 0.02], [F + 0.035, 0.94, 0.06], [F + 0.085, 1.045, 0.03], [F + 0.5, 1.775, 0.12], [-1.2, 1.9, 0.25], [-0.4, 1.93, 0.5], [1.3, 1.925, 0.5], [R - 0.13, 1.9, 0.07], [R - 0.065, 1.72, 0.06],
      [R - 0.012, 1.0, 0.05], [R - 0.003, 0.6], [R, 0.5]],
    bottom: [[F, 0.5], [F + 0.008, 0.38, 0.03], [F + 0.08, 0.29, 0.05], [-1.0, 0.27, 0.1], [1.2, 0.27, 0.1], [R - 0.12, 0.32, 0.05], [R - 0.005, 0.4, 0.03], [R, 0.5]],
    w: [[F, 0.76], [F + 0.15, 0.8], [F + 0.5, 0.835], [0, 0.845], [1.4, 0.842], [R - 0.2, 0.825], [R, 0.79]],
    yWaist: 0.68, tuck: 0.045, ySill: 0.27, yBelt: [[F, 1.0], [R, 1.0]], sh: 0.012, ledge: 0.012, th: 0.13, thc: 0.05,
    rr: [[F, 0.05], [F + 0.4, 0.07], [-1.0, 0.085], [R - 0.3, 0.085], [R, 0.05]], crown: [[F, 0.01], [F + 0.4, 0.03], [-0.5, 0.034], [R - 0.3, 0.034], [R, 0.015]],
    bow: [[F, 0.1], [F + 0.5, 0.12], [-1.0, 0.02], [-0.8, 0], [R - 0.5, 0], [R - 0.2, 0.035], [R, 0.05]], bowN: [[F, 2.8], [F + 0.5, 2.4], [R - 0.3, 3.4], [R, 3.6]],
  }),
  arch: { f: 0.365, r: 0.36, y: 0.335 },
  side: [[[-1.73, 1.1], [-0.83, 1.1], [-0.83, 1.655], [-1.455, 1.655]], [[-0.66, 1.1], [0.4, 1.1], [0.4, 1.655], [-0.66, 1.655]], [[0.52, 1.1], [2.07, 1.1], [2.03, 1.655], [0.52, 1.655]]],
  frame: 'gloss', frameW: 0.018, sideR: 0.05, hatch: [0.65, 1.1, 0.59, 1.65],
  lines: [[[-1.86, 0.36], [-1.86, 0.9], [-1.8, 1.08], [-1.5, 1.7]], [[-0.75, 0.34], [-0.75, 1.7]]],
  linesRear: [[[0.69, 0.6], [0.7, 1.0], [0.645, 1.69], [0.625, 1.73], [0.58, 1.748], [0, 1.755]], [[0, 0.6], [0.69, 0.6]]],
  strips: [[[[-2.0, SPLIT], [2.28, SPLIT]], 0.016, 'gloss'], [[[-2.11, 0.915], [2.31, 0.915]], 0.012, 'whitealloy'], [[[-1.98, 0.6], [2.2, 0.6]], 0.034, 'plastic']],
  handles: [[-0.87, 0.9]], handlePal: 'plastic', gutter: [-1.3, 2.1, [[-1.5, 1.735], [-1.2, 1.775], [2.12, 1.77]]], gutterPal: 'whitealloy',
  bumperF: { y: 0.46, h: 0.115, out: 0.05, wrap: 0.3, flat: true, pal: 'whitealloy' }, bumperR: { y: 0.47, h: 0.11, out: 0.05, wrap: 0.28, flat: true, pal: 'whitealloy' },
  grille: { poly: rpoly([[-0.72, 0.655], [0.72, 0.655], [0.72, 0.835], [-0.72, 0.835]], 0.015), ring: 'chrome', ringW: 0.008, art: true },
  heads: [{ poly: [[-0.695, 0.668], [-0.48, 0.668], [-0.48, 0.822], [-0.695, 0.822]], ring: 'chrome' }],
  tails: [['gloss', [[0.705, 0.62], [0.785, 0.62], [0.785, 0.93], [0.705, 0.93]]],
    ['amber', [[0.712, 0.825], [0.778, 0.825], [0.778, 0.922], [0.712, 0.922]]], ['reflector', [[0.712, 0.715], [0.778, 0.715], [0.778, 0.818], [0.712, 0.818]]],
    ['lens', [[0.712, 0.628], [0.778, 0.628], [0.778, 0.708], [0.712, 0.708]]]],
  plate: { f: 0.46, fo: 0.062, r: 0.74, text: 'HIA-084', black: false, w: 0.44 }, mirror: { y: 1.2, z: -1.7, w: 0.13, h: 0.2, out: 0.14, c: 'plastic' },
  name: { at: [0.28, 0.86, 0.58, 0.92] },
  art: { grille, name: (g, w, h) => { g.fillStyle = '#f2f4f5'; g.font = `bold ${h * 0.86}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('HIACE', w / 2, h / 2, w * 0.98); } },
  wheel: { style: 'steel', rimR: 0.2, width: 0.175, pal: 'silver', holes: 8 },
  extra: ({ dc, pr, paint, glass, pal, F, R }) => {
    // the white over the coloured flank: the shell cut in two along the belt
    const up = clipSoup(paint, (v) => v[1] - SPLIT), low = clipSoup(paint, (v) => SPLIT - v[1]);
    paint.p = low.p; paint.n = low.n; paint.uv = low.uv; pal.add(up.pal('whitealloy'));
    // the windscreen, seen from the front: its corners in (x, y)
    const near = { minFacing: 0.05, filter: (v) => v[2] < F + 0.9 }, q = rpoly([[-0.71, 1.085], [0, 1.07], [0.71, 1.085], [0.625, 1.72], [0, 1.735], [-0.625, 1.72]], 0.05, 3);
    pal.add(dc.front(grow(q, 0.02), { offset: 0.003, ...near }).pal('gloss')); glass.add(dc.front(q, { offset: 0.005, ...near }));
    pal.add(dc.front(rect(-0.52, 1.0, 0.52, 1.035), { offset: 0.004, ...near }).pal('line'));
    for (const [y, h, c] of [[SPLIT, 0.016, 'gloss'], [0.915, 0.012, 'whitealloy']]) {      // (the flank's lines go on round the nose, the upper one over the back too)
      const band = rect(-0.83, y - h / 2, 0.83, y + h / 2);
      pal.add(dc.front(band, { offset: 0.0065, ...near }).pal(c));
      if (c === 'gloss') pal.add(dc.rear(band, { offset: 0.0062, minFacing: 0.05, filter: (v) => v[2] > R - 0.3 }).pal(c));
    }
    for (const x of [-0.5, 0.02]) { const p = []; for (let k = 0; k <= 3; k++) { const xx = x + 0.4 * k / 3, y = 1.085 + 0.06 * k / 3; p.push([xx, y, pr.frontZ(xx, y) - 0.014]); } pal.add(tube(p, 0.008, null, 'plastic', 4)); }
    // window bars, the winkers round the corners, the sliding door on the right with its rail, the fuel lid on the left
    pal.add(dc.side([rect(-1.36, 1.1, -1.342, 1.655), rect(1.27, 1.1, 1.295, 1.655)], { offset: 0.0095 }).pal('gloss').sym());
    pal.add(dc.side(rect(F + 0.1, 0.68, F + 0.2, 0.81), { offset: 0.006 }).pal('amber').sym());
    const L = (l, w = 0.007) => dc.side(stroke(l, w), { offset: 0.0045 }).pal('line');
    pal.add(L([[0.46, 0.34], [0.46, 1.7]]), L([[-0.75, 0.34], [0.46, 0.34]]), L([[-0.75, 1.7], [0.46, 1.7]]), L([[0.46, 1.03], [2.2, 1.03]], 0.028));
    pal.add(blob(0.022, 0.02, 0.14, { p: [pr.sideX(-0.62, 0.9) + 0.012, 0.9, -0.62] }, 'plastic', 4, 5), box(0.16, 0.022, 0.02, { p: [0, 0.865, pr.rearZ(0, 0.865) + 0.008] }, 'plastic'));
    pal.add(dc.side(stroke([[0.62, 0.68], [0.8, 0.68], [0.8, 0.85], [0.62, 0.85], [0.62, 0.68]], 0.006), { offset: 0.0045 }).pal('line').mirrored());
    pal.add(cyl(0.02, 0.02, 0.5, 10, { p: [-0.5, 0.28, R - 0.4], r: [Math.PI / 2, 0, 0] }, 'steel', true),
      cyl(0.018, 0.018, 0.01, 10, { p: [-0.5, 0.28, R - 0.16], r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  paint: 0x9a6a3c,
});
// black bars with the maker's name in plain letters between the lamps
function grille(g, w, h) {
  g.fillStyle = '#0b0c0d'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#4a4e52'; for (let i = 0; i < 6; i++) g.fillRect(0, h * (i + 0.5) / 6 - 3, w, 5);
  g.fillStyle = '#0b0c0d'; g.fillRect(w * 0.36, h * 0.28, w * 0.28, h * 0.44);
  g.fillStyle = '#e6e8ea'; g.font = `bold ${h * 0.34}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TOYOTA', w / 2, h / 2, w * 0.26);
}
