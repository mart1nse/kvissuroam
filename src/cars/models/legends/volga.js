// Volga GAZ-24 (1970 to 1985), the big saloon that was taxi, chief's car and wedding car from Riga to the other end of the land: 4.76 x 1.82 x 1.49 m,
// wheelbase 2.8. A square upright face with a row of bright upright teeth between round lamps, chrome bumpers with overriders, one crease from lamp to
// lamp that lifts over the back door, slim upright tail lamps and a bright vent in the roof's rear pillar.
import { classic, rpoly, stroke, grow, rect, cyl, tube, blob, box, sideLine, sweep, lathe, THREE } from './classic.js';
import { foldFlanks } from '../parts.js';

const ramp = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// the crease: level from the lamp, a hip over the back wheel, level to the tail lamp's top
const crease = (z) => 0.815 + 0.005 * ramp((z + 1.6) / 1.4) + 0.055 * ramp((z - 0.75) / 0.6);

export const buildVolga = () => classic({
  id: 'volga',
  dims: { length: 4.76, width: 1.82, height: 1.49, wheelbase: 2.8, track: 1.46, wheelRadius: 0.333 }, fo: 0.855,
  body: (F, R) => { const f = F + 0.07, r = R - 0.07; return {
    ds: 0.075, dzMax: 0.16,
    top: [[f, 0.5], [f + 0.006, 0.83, 0.02], [f + 0.02, 0.874, 0.022], [f + 0.25, 0.907, 0.15], [-1.4, 0.95, 0.3], [-0.9, 0.968, 0.1], [-0.82, 0.978, 0.03], [-0.3, 1.415, 0.13], [0.35, 1.49, 0.5], [1.0, 1.452, 0.16],
      [1.46, 1.035, 0.06], [1.75, 1.015, 0.2], [r - 0.06, 0.975, 0.04], [r - 0.025, 0.945, 0.02], [r - 0.004, 0.62, 0.02], [r, 0.5]],
    bottom: [[f, 0.5], [f + 0.008, 0.4, 0.03], [f + 0.09, 0.29, 0.05], [-1.0, 0.225, 0.1], [1.4, 0.23, 0.1], [r - 0.3, 0.29, 0.1], [r - 0.03, 0.39, 0.05], [r, 0.5]],
    w: [[f, 0.845], [f + 0.25, 0.875], [-1.2, 0.895], [0, 0.9], [1.2, 0.898], [r - 0.3, 0.875], [r, 0.84]],
    yWaist: 0.7, tuck: 0.065, ySill: 0.225, yBelt: [[f, 0.835], [-0.85, 0.915], [0.6, 0.94], [1.3, 0.96], [r, 0.93]], sh: 0.028, ledge: [[-1.0, 0.012], [-0.6, 0.03], [1.3, 0.03], [1.7, 0.012]], th: 0.3, thc: 0.1,
    rs: 0.05, rr: [[f, 0.03], [-0.85, 0.04], [-0.25, 0.06], [1.0, 0.065], [1.5, 0.035], [r, 0.028]], crown: [[f, 0.016], [-0.85, 0.035], [0.2, 0.04], [1.3, 0.03], [1.8, 0.015], [r, 0.012]],
    bow: [[f, 0.045], [f + 0.4, 0.04], [-0.85, 0.13], [-0.25, 0.08], [0.3, 0], [1.0, 0.05], [1.46, 0.08], [r - 0.3, 0.04], [r, 0.045]], bowN: [[f, 5], [-0.8, 2.3], [1.2, 2.5], [r - 0.3, 4], [r, 5]],
  }; },
  shape: (raw, { bulge, F, R }) => {
    foldFlanks(raw, crease, 0.011, 0.07, 0.15, F + 0.06, R - 0.06);
    // the bonnet's broad raised middle; the rear wings' edges stand a little over the boot lid
    bulge(raw, 0.75, (x, z) => 0.016 * ramp((0.5 - Math.abs(x)) / 0.12) * ramp((-0.88 - z) / 0.2) * ramp((z - F - 0.1) / 0.25));
    bulge(raw, 0.85, (x, z) => 0.022 * ramp((Math.abs(x) - 0.68) / 0.08) * ramp((z - 1.55) / 0.5));
  },
  arch: { f: 0.372, y: 0.345, r: 0.365, yr: 0.335 },
  side: [[[-0.64, 0.98], [0.175, 0.985], [0.175, 1.385], [-0.2, 1.37]], [[0.265, 0.986], [1.02, 0.992], [1.095, 1.04], [0.955, 1.345], [0.86, 1.383], [0.265, 1.388]]], sideR: 0.022, frameW: 0.014,
  posts: [[-0.335, 0.98, -0.318, 1.37], [0.82, 0.99, 0.836, 1.382]],
  ws: [0.7, -0.75, 0.6, -0.315], rw: [0.66, 1.42, 0.59, 1.06], frameWs: 'chrome', paneR: 0.05,
  lines: [[[-0.8, 0.28], [-0.825, 0.6], [-0.76, 0.96]], [[0.22, 0.28], [0.22, 0.975]], [[-0.8, 0.28], [0.95, 0.28]], [[0.95, 0.28], [0.985, 0.55], [1.09, 0.72], [1.125, 0.985]]],
  linesTop: [[[0.72, -2.08], [0.77, -0.92]], [[0, -0.92], [0.77, -0.92]], [[0.66, 1.56], [0.66, 2.41]], [[0, 1.56], [0.66, 1.56]]], linesRear: [[[0.66, 0.955], [0.66, 0.6]], [[0, 0.6], [0.66, 0.6]]],
  handles: [[0.07, 0.87], [0.92, 0.89]],
  bumperF: { y: 0.45, h: 0.105, out: 0.055, wrap: 0.42, over: [0.4], round: 0.3, n: 18 }, bumperR: { y: 0.47, h: 0.105, out: 0.055, wrap: 0.42, over: [0.42], round: 0.3, n: 18 },
  grille: { poly: [[-0.795, 0.575], [0.795, 0.575], [0.795, 0.805], [-0.795, 0.805]], ring: 'chrome', ringW: 0.016, art: true },
  heads: [{ x: 0.685, y: 0.69, r: 0.09 }],
  frontBits: [['amber', [[-0.775, 0.515], [-0.655, 0.515], [-0.655, 0.545], [-0.775, 0.545]]], ['lens', [[-0.65, 0.515], [-0.555, 0.515], [-0.555, 0.545], [-0.65, 0.545]]]],
  tails: [['chrome', [[0.693, 0.585], [0.803, 0.585], [0.803, 0.93], [0.693, 0.93]]], ['amber', [[0.704, 0.82], [0.792, 0.82], [0.792, 0.919], [0.704, 0.919]]],
    ['reflector', [[0.704, 0.68], [0.792, 0.68], [0.792, 0.814], [0.704, 0.814]]], ['lens', [[0.704, 0.596], [0.792, 0.596], [0.792, 0.674], [0.704, 0.674]]]],
  rearBits: [['chrome', [[-0.01, 0.618], [0.64, 0.618], [0.64, 0.64], [-0.01, 0.64]]], ['chrome', [[-0.01, 0.925], [0.64, 0.925], [0.64, 0.94], [-0.01, 0.94]]]],
  plate: { f: 0.345, fo: 0.02, r: 0.74, text: '00-24 LV', black: true, w: 0.44 }, mirror: { z: -0.6, y: 0.975, w: 0.11, h: 0.1, out: 0.1 },
  art: { grille: (g, w, h) => {      // the teeth: bright, rounded, forty over the whole width, and black round the lamps
    g.fillStyle = '#060708'; g.fillRect(0, 0, w, h);
    const e = w * 0.115, n = 37, p = (w - e * 2) / n;
    for (let i = 0; i < n; i++) { const x = e + p * (i + 0.5); g.fillStyle = '#7d8388'; g.fillRect(x - p * 0.3, 0, p * 0.6, h); g.fillStyle = '#eef1f3'; g.fillRect(x - p * 0.22, 0, p * 0.26, h); }
    g.fillStyle = '#aeb4b9'; for (const x of [0, w - e]) g.fillRect(x, 0, e, h);
  } },
  wheel: { style: 'steel', rimR: 0.196, width: 0.17, pal: 'silver', holes: 12 },
  extra: ({ D, dc, pr, raw, pal, atlas, HZ, F, R }) => {
    // the hub caps: broad bright domes with a ring round them
    const f = 0.18, hw = 0.085, on = (s) => { for (const z of [-HZ, HZ]) pal.add(s.clone().xform(new THREE.Matrix4().makeTranslation(D.track / 2, D.wheelRadius, z)).sym()); };
    on(lathe([[f * 0.8, hw * 0.4], [f * 0.79, hw * 0.74], [f * 0.72, hw * 0.88], [f * 0.6, hw * 0.94], [f * 0.52, hw * 1.02], [f * 0.25, hw * 1.12], [0.001, hw * 1.14]], 'chrome', 30));
    // the drip rail from the windscreen's foot to the rear pillar, the bright line under the panes, the one along the sill
    const rail = [[-0.71, 0.985], [-0.6, 1.078], [-0.5, 1.158], [-0.4, 1.238], [-0.3, 1.315], [-0.2, 1.37], [-0.05, 1.399], [0.2, 1.411], [0.6, 1.414], [0.88, 1.405], [1.0, 1.37], [1.1, 1.3], [1.2, 1.2], [1.29, 1.095]].map(([z, y]) => [pr.sideX(z, y) + 0.003, y, z]);
    pal.add(tube(rail, 0.0075, null, 'chrome', 4).sym());
    pal.add(dc.side(stroke([[-0.8, 0.952], [0.4, 0.964], [1.35, 0.975]], 0.013), { offset: 0.006, filter: (v) => v[0] > 0.6 }).pal('chrome').sym());
    const s = sideLine(raw, 0.3, -0.98, 0.99, 10); pal.add(sweep(s, 0.3, [[-0.004, -0.022], [0.007, -0.02], [0.009, 0.02], [-0.004, 0.022]], { n: 10 }).pal('chrome').sym());
    // the bright vent in the rear pillar with its slots, the winkers on the front wings, the flap over the filler on the left
    const v = [[1.175, 1.06], [1.275, 1.06], [1.175, 1.235], [1.105, 1.235]];
    pal.add(dc.side(rpoly(v, 0.014, 3), { offset: 0.005 }).pal('chrome').sym(), dc.side([0, 1, 2, 3].map((i) => { const y = 1.085 + i * 0.034, z = 1.172 - i * 0.0125; return rect(z, y, z + 0.075 - i * 0.004, y + 0.013); }), { offset: 0.0075 }).pal('line').sym());
    pal.add(blob(0.022, 0.03, 0.055, { p: [pr.sideX(F + 0.33, 0.74), 0.74, F + 0.33] }, 'amber', 3, 4).sym());
    pal.add(dc.side(stroke([[1.78, 0.68], [1.78, 0.83], [1.94, 0.83], [1.94, 0.68], [1.78, 0.68]], 0.006), { offset: 0.0045 }).pal('line').mirrored());
    // the air slots before the windscreen, a bright strip down the bonnet's edge, the plate's lamp, the pipe
    pal.add(dc.top(rect(-0.42, -0.905, 0.42, -0.88), { offset: 0.005, minFacing: 0.3 }).pal('line'));
    pal.add(box(0.05, 0.016, 0.05, { p: [0, pr.topY(0, F + 0.12) + 0.004, F + 0.12] }, 'chrome'), box(0.2, 0.026, 0.05, { p: [0, 0.815, pr.rearZ(0, 0.815) + 0.018] }, 'chrome'));
    pal.add(cyl(0.02, 0.02, 0.4, 10, { p: [-0.5, 0.29, R - 0.26], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.018, 0.018, 0.01, 10, { p: [-0.5, 0.29, R - 0.08], r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  paint: 0xb9d3c4,
});
