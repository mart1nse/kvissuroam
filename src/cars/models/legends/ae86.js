// Toyota Sprinter Trueno AE86, the hatch coupe of 1983 to 1985 in its white over black ("panda") paint: 4.2 m long, 1.63 wide, 1.32 high as it sits
// here (a little lowered), wheelbase 2.40, pop-up lamps closed, a long glass hatch, wide low tail lamps, eight-spoke wheels.
import { classic, sweep, planLine, slab, rect, stroke } from './classic.js';
import { clipSoup, rearWiper } from '../kit.js';
import { eightSpoke, rewheel } from './escort2.js';

const R0 = 0.288, SPLIT = 0.545;      // (white over black: the line between them)

export const buildAE86 = () => rewheel(classic({
  id: 'ae86',
  dims: { length: 4.14, width: 1.63, height: 1.32, wheelbase: 2.4, track: 1.375, wheelRadius: R0 }, fo: 0.76,
  body: (F, R) => ({
    ds: 0.075, dzMax: 0.17,
    top: [[F, 0.42], [F + 0.01, 0.56], [F + 0.025, 0.635, 0.02], [F + 0.085, 0.685, 0.05], [F + 0.45, 0.755, 0.2], [-0.66, 0.885, 0.1], [-0.6, 0.9, 0.02],
      [0.0, 1.282, 0.08], [0.36, 1.32, 0.3], [0.94, 1.297, 0.13], [1.8, 0.96, 0.08], [2.0, 0.938, 0.03], [R - 0.035, 0.918, 0.02], [R - 0.01, 0.7], [R, 0.45]],
    bottom: [[F, 0.42], [F + 0.02, 0.27, 0.03], [F + 0.1, 0.2, 0.04], [-1.2, 0.18, 0.1], [1.2, 0.18, 0.1], [R - 0.14, 0.27, 0.05], [R - 0.012, 0.36, 0.03], [R, 0.45]],
    w: [[F, 0.71], [F + 0.25, 0.77], [-1.1, 0.795], [0, 0.8], [1.2, 0.8], [R - 0.25, 0.785], [R, 0.755]],
    yWaist: 0.62, tuck: 0.05, ySill: 0.18, yBelt: [[F, 0.72], [-0.6, 0.875], [0.4, 0.885], [1.2, 0.905], [R, 0.9]], sh: 0.035, th: 0.4, thc: 0.12, rs: 0.04,
    rr: [[F, 0.03], [-0.7, 0.035], [-0.1, 0.06], [0.9, 0.065], [1.8, 0.04], [R, 0.03]], crown: [[F, 0.015], [-0.6, 0.03], [0.1, 0.03], [1.7, 0.03], [R, 0.015]],
    bow: [[F, 0.09], [F + 0.3, 0.07], [-0.6, 0.12], [-0.1, 0.045], [0, 0], [0.6, 0], [1.4, 0.03], [R - 0.3, 0.04], [R, 0.055]],
    bowN: [[F, 3.4], [-0.6, 2.3], [1, 2.4], [R, 3.6]],
  }),
  arch: { f: 0.325, y: 0.3 },
  side: [[[-0.385, 0.915], [0.42, 0.925], [0.42, 1.235], [0.115, 1.222]], [[0.49, 0.925], [1.2, 0.942], [1.13, 1.09], [0.9, 1.198], [0.49, 1.238]]],
  posts: [[0.41, 0.916, 0.5, 1.243]], postPal: 'gloss',
  ws: [0.645, -0.565, 0.53, 0.0], rw: [0.52, 0.96, 0.605, 1.75], frame: 'gloss',
  lines: [[[-0.62, 0.24], [-0.62, 0.7], [-0.53, 0.88]], [[0.455, 0.24], [0.455, 0.9]], [[-0.62, 0.24], [0.455, 0.24]]],
  handles: [[0.32, 0.8]], handlePal: 'plastic', gutter: null,
  strips: [[[[-1.95, 0.5], [2.15, 0.5]], 0.045, 'bumper'], [[[-1.95, SPLIT], [2.15, SPLIT]], 0.011, 'silver']],
  bumperF: { y: 0.43, h: 0.19, out: 0.032, gap: 0.004, wrap: 0.42, flat: true, pal: 'bumper', at: 0.45 },
  bumperR: { y: 0.45, h: 0.19, out: 0.028, gap: 0.004, wrap: 0.55, flat: true, pal: 'bumper', at: 0.47 },
  grille: { poly: [[-0.34, 0.575], [0.34, 0.575], [0.34, 0.622], [-0.34, 0.622]], pal: 'gloss' },
  tails: [['gloss', [[-0.02, 0.54], [0.745, 0.54], [0.745, 0.79], [-0.02, 0.79]]], ['art', [[0.27, 0.62], [0.72, 0.62], [0.72, 0.775], [0.27, 0.775]]]],
  plate: { f: 0.42, fo: 0.045, r: 0.697, text: 'TRU-086', black: true, w: 0.42 }, mirror: { y: 0.91, z: -0.4, w: 0.15, h: 0.09, out: 0.09, c: 'plastic' }, pipes: [[0.45, 0.25, 0.024]],
  name: { at: [0.36, 0.822, 0.68, 0.869] },
  art: {
    tail: (g, w, h) => {      // inner end: amber over white; the rest red in two rows
      g.fillStyle = '#050506'; g.fillRect(0, 0, w, h);
      const put = (c, x0, y0, x1, y1) => { g.fillStyle = c; g.fillRect(w * x0, h * y0, w * (x1 - x0), h * (y1 - y0)); };
      put('#c4630a', 0.02, 0.05, 0.27, 0.49); put('#d9dcdc', 0.02, 0.54, 0.27, 0.95); put('#960909', 0.3, 0.05, 0.98, 0.49); put('#780606', 0.3, 0.54, 0.98, 0.95);
      g.fillStyle = 'rgba(0,0,0,0.18)'; for (let i = 0; i < 12; i++) g.fillRect(0, h * (0.05 + i * 0.08), w, h * 0.02);
    },
    name: (g, w, h) => {
      g.fillStyle = '#101114'; g.font = `bold ${h * 0.74}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TRUENO', w / 2, h / 2, w * 0.96);
    },
  },
  wheel: { style: 'steel', holes: 0, cap: null },
  paint: 0xf0f0ec, finish: { roughness: 0.3 },
  extra({ paint, pal, dc, pr, raw, shell, F, R, HZ, lineF }) {
    // the body cut in two at the line: white over, black under (a black layer laid over white left a white hair along the arches)
    paint.p = []; paint.n = []; paint.uv = [];
    paint.add(clipSoup(shell, (v) => v[1] - SPLIT)); pal.add(clipSoup(shell, (v) => SPLIT - v[1]).pal('gloss'));
    // the lids of the pop-up lamps, the bonnet between and behind them, the hatch round its glass
    const lid = [[0.345, F + 0.085], [0.345, F + 0.4], [0.655, F + 0.42], [0.665, F + 0.15], [0.345, F + 0.085]];
    for (const l of [lid,
      [[0, F + 0.085], [0.345, F + 0.085]], [[0.67, F + 0.44], [0.7, -0.62]], [[0, -0.64], [0.7, -0.62]], [[0.585, 0.94], [0.68, 2.0]]]) {
      pal.add(dc.top(stroke(l, 0.008), { offset: 0.0045, minFacing: 0.2 }).pal('line').sym());
    }
    // winkers let into the front bumper, their white halves outside
    const s = (x) => lineF.where((p) => p.x - x);
    const lens = (a, b, c) => pal.add(sweep(lineF, 0.445, [[0.036, -0.036], [0.0435, -0.034], [0.0435, 0.034], [0.036, 0.036]], { s0: s(a), s1: s(b), n: 5 }).pal(c).sym());
    lens(0.4, 0.55, 'amber'); lens(0.555, 0.66, 'lens');
    const chin = planLine(raw, 0.27, -HZ, -1, 0, 88, 70);
    pal.add(sweep(chin, 0.235, [[-0.02, -0.035], [0.03, -0.035], [0.034, -0.02], [0.014, 0.02], [-0.02, 0.05]], { s1: chin.where((p) => p.z - F - 0.4), n: 18 }).pal('bumper').sym());
    // the slatted trim behind the side window
    pal.add(dc.side([[1.222, 0.944], [1.33, 0.947], [1.2, 1.06], [1.15, 1.088]], { offset: 0.004 }).pal('plastic').sym());
    for (const d of [0.034, 0.066]) pal.add(dc.side(stroke([[1.222 + d, 0.95], [1.15 + d * 0.72, 1.078 - d * 0.42]], 0.007), { offset: 0.0055 }).pal('gunmetal').sym());
    // the hatch's lip and wiper
    pal.add(rearWiper(pr, 0, 0.985, 0.3, 1.035));
    pal.add(slab([[R - 0.17, 0.925], [R - 0.03, 0.955], [R - 0.012, 0.951], [R - 0.03, 0.9]], 0, 1.26, 'bumper', 0.007));
  },
}), eightSpoke({ R: R0, width: 0.19, rimR: 0.19, pal: 'gunmetal', lip: 'alloy', dish: 0.2 }));
