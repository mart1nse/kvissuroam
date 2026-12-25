// VW Golf, the second one (1983 to 1992), three doors, as a GTI made up for the shows of the 1990s: 3.985 x 1.665 (1.70 over the arches) x 1.40 m, here 1.33,
// wheelbase 2.475, overhangs 0.79 and 0.72. An upright box with a thick rear pillar, four round lamps in a black grille with a red line, big round
// bumpers, black arches and sills, small square tail lamps. Lies on wide cross spoked wheels with a deep bright lip and tyres pulled over them.
import { classic, shod, skin, splitter, blob, box, cyl, flare, sweep, planLine, sideLine, stroke, rpoly, rect, coreArt, fromGeo, THREE, CELL } from './tuned.js';
import { foldFlanks } from '../parts.js';
import { opening, floor } from './evo6.js';
import { rearWiper } from '../kit.js';

const FO = 0.79, HZ0 = 1.2375, F0 = -HZ0 - FO;
// the grille: thin bars, the red line round it, its letters by the lamps on the car's left
const grille = (g, w, h) => {
  g.fillStyle = '#08090a'; g.fillRect(0, 0, w, h); g.fillStyle = '#26292c'; for (let i = 0; i < 9; i++) g.fillRect(0, h * (i + 0.3) / 9, w, h * 0.4 / 9);
  g.strokeStyle = '#d8161c'; g.lineWidth = 7; g.strokeRect(8, 9, w - 16, h - 18);
  g.fillStyle = '#e4e6e8'; g.font = `bold ${h * 0.24}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('GTI', w * 0.635, h * 0.68);
};
const tail = (g, w, h) => {      // from the inner end: red over clear, the outer half amber over red
  const part = (x, y, a, b, c, d) => {
    const r = g.createLinearGradient(0, y, 0, y + b); r.addColorStop(0, d); r.addColorStop(0.4, c); r.addColorStop(1, d); g.fillStyle = r; g.fillRect(x, y, a, b);
    g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 1.5; for (let q = y + 6; q < y + b; q += 8) { g.beginPath(); g.moveTo(x, q); g.lineTo(x + a, q); g.stroke(); }
  };
  g.fillStyle = '#0a0a0b'; g.fillRect(0, 0, w, h);
  part(5, 5, w * 0.46, h * 0.58, '#c8171a', '#7e080a'); part(5, h * 0.64, w * 0.46, h * 0.33, '#e9e8e4', '#a9a7a3');
  part(w * 0.52, 5, w * 0.45, h * 0.36, '#ee9219', '#ab5606'); part(w * 0.52, h * 0.42, w * 0.45, h * 0.55, '#c8171a', '#7e080a');
};
const badge = (g, w, h) => { for (const [t, x] of [['GOLF', 0.25], ['GTI', 0.75]]) { g.save(); g.translate(w * x, h * 0.54); g.scale(0.62, 1); g.font = `bold ${h * 0.86}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e3e6e8'; g.fillText(t, 0, 0, w * 0.36); g.restore(); } };
// a round lamp: a bright rim, the reflector behind its ribbed glass, the bulb's cap in the middle
const lens = (g, w, h) => {
  const r = g.createRadialGradient(w / 2, h * 0.47, w * 0.04, w / 2, h / 2, w * 0.5); for (const [q, c] of [[0, '#ffffff'], [0.15, '#dfe6ea'], [0.27, '#8a969e'], [0.55, '#dfe5e8'], [0.82, '#b4bec4'], [0.9, '#5c666d'], [0.93, '#e8ecee'], [1, '#aab2b8']]) r.addColorStop(q, c);
  g.fillStyle = r; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(40,50,60,0.22)'; g.lineWidth = 1.6; for (let x = 8; x < w; x += 9) { g.beginPath(); g.moveTo(x, h * 0.1); g.lineTo(x, h * 0.9); g.stroke(); }
};
const NAME = (a, b) => { const [u, v, p, q] = CELL.name.uv; return [u + (p - u) * a, v, u + (p - u) * b, q]; };

export const buildGolf2 = () => shod(classic({
  id: 'golf2',
  dims: { length: 3.985, width: 1.7, height: 1.33, wheelbase: 2.475, track: 1.462, wheelRadius: 0.288 }, fo: FO,
  body: (F, R, HZ) => ({
    dzMax: 0.15, ds: 0.08,
    top: [[F, 0.33], [F + 0.02, 0.46, 0.05], [F + 0.06, 0.502, 0.025], [F + 0.1, 0.51], [F + 0.112, 0.56], [F + 0.137, 0.742, 0.02], [F + 0.25, 0.782, 0.07], [-1.2, 0.858, 0.25], [-0.8, 0.892, 0.03], [-0.24, 1.262, 0.1],
      [0.1, 1.318, 0.25], [0.75, 1.325, 0.4], [1.29, 1.272, 0.07], [1.625, 0.885, 0.06], [R - 0.155, 0.53], [R - 0.13, 0.512], [R - 0.06, 0.502, 0.025], [R - 0.02, 0.46, 0.05], [R, 0.35]],
    bottom: [[F, 0.33], [F + 0.01, 0.2, 0.03], [F + 0.035, 0.158, 0.02], [-1.5, 0.16], [1.0, 0.17, 0.1], [R - 0.35, 0.21], [R - 0.035, 0.235, 0.02], [R - 0.01, 0.27, 0.02], [R, 0.35]],
    w: [[F, 0.765], [F + 0.25, 0.79], [-HZ, 0.805], [-0.4, 0.812], [0.6, 0.814], [HZ, 0.81], [R - 0.3, 0.8], [R, 0.775]],
    yWaist: 0.72, tuck: 0.045, ySill: 0.16, yBelt: [[F, 0.76], [-1.5, 0.8], [-0.8, 0.862], [0.6, 0.88], [1.5, 0.89], [R, 0.89]], sh: 0.022, ledge: 0.012, th: 0.33, thc: 0.12,
    rs: [[F, 0.01], [F + 0.08, 0.018], [F + 0.35, 0.05], [R - 0.35, 0.05], [R - 0.08, 0.018], [R, 0.01]],
    rr: [[F, 0.02], [-1.4, 0.04], [-0.8, 0.04], [-0.3, 0.06], [0.9, 0.065], [1.35, 0.06], [1.6, 0.05], [R, 0.035]], crown: [[F, 0.01], [-0.8, 0.026], [0.2, 0.035], [1.2, 0.03], [1.6, 0.02], [R, 0.012]],
    bow: [[F, 0.15], [F + 0.3, 0.1], [-0.8, 0.12], [-0.05, 0], [0.8, 0], [1.3, 0.06], [1.6, 0.07], [R, 0.14]], bowN: [[F, 2.7], [-0.8, 2.3], [1, 2.6], [R, 2.8]],
  }),
  shape: (raw, { F, R }) => foldFlanks(raw, () => 0.72, 0.007, 0.12, 0.16, F + 0.15, R - 0.15),
  arch: { f: 0.303, r: 0.303, y: 0.3 },
  side: [[[-0.61, 0.878], [0.42, 0.893], [0.42, 1.235], [-0.1, 1.235], [-0.19, 1.2]], [[0.485, 0.894], [1.1, 0.902], [1.08, 0.99], [0.95, 1.19], [0.89, 1.225], [0.485, 1.236]]], frame: 'plastic', frameW: 0.018, sideR: 0.022,
  posts: [[0.412, 0.885, 0.492, 1.24]],
  ws: [0.655, -0.755, 0.55, -0.25], hatch: [0.6, 0.905, 0.515, 1.228], paneR: 0.04, sealPal: 'plastic',
  lines: [[[-0.68, 0.2], [-0.71, 0.55], [-0.69, 0.865]], [[0.45, 0.88], [0.455, 0.55], [0.4, 0.2]]],
  linesTop: [[[0.655, F0 + 0.17], [0.7, -0.83]], [[0, -0.83], [0.7, -0.8]]],
  linesRear: [[[0.665, 1.22], [0.7, 0.9], [0.52, 0.8], [0.5, 0.56]], [[0, 0.545], [0.5, 0.545]]],
  grille: { poly: rpoly([[-0.715, 0.564], [0.715, 0.564], [0.715, 0.734], [-0.715, 0.734]], 0.02, 3), ring: 'plastic', art: true },
  tails: [['plastic', [[0.507, 0.578], [0.773, 0.578], [0.773, 0.752], [0.507, 0.752]], 0.015], ['art', [[0.517, 0.588], [0.763, 0.588], [0.763, 0.742], [0.517, 0.742]], 0.01]],
  handles: [[0.33, 0.812]], handlePal: 'plastic',
  plate: { f: 0.4, fo: 0.014, r: 0.665, ro: 0.016, tilt: 0.3, text: 'GTI-019', w: 0.46 },
  mirror: { z: -0.5, y: 0.905, w: 0.17, h: 0.11, out: 0.085, c: 'paint' },
  extra: (ctx) => {
    const { paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr } = ctx, front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr };
    floor(ctx, 0.168, 0.85);
    // the front bumper: the wide intake, a round lamp in a pocket a side, winkers in its shoulder
    opening(ctx, rpoly([[-0.4, 0.21], [0.4, 0.21], [0.4, 0.315], [-0.4, 0.315]], 0.02, 3), 0.045, { uv: CELL.lamp.uv });
    for (const m of [1, -1]) opening(ctx, rpoly([[0.45 * m, 0.21], [0.64 * m, 0.213], [0.64 * m, 0.315], [0.45 * m, 0.315]], 0.02, 2), 0.02);
    const fz = pr.frontZ(0.545, 0.262); pal.add(cyl(0.043, 0.045, 0.03, 18, { p: [0.545, 0.262, fz + 0.012], r: [Math.PI / 2, 0, 0] }, 'plastic').sym(), blob(0.074, 0.074, 0.03, { p: [0.545, 0.262, fz - 0.003] }, 'lens', 2, 7).sym());
    pal.add(dc.front(rpoly([[0.42, 0.395], [0.64, 0.395], [0.64, 0.44], [0.42, 0.44]], 0.01, 2), { offset: 0.006, ...front }).pal('amber').sym());
    pal.add(splitter(raw, { y: 0.15, HZ, z1: F + 0.45, out: 0.03, t: 0.016, pal: 'bumper' }));
    // the four lamps in their rings
    for (const [x, q] of [[0.603, 0.074], [0.42, 0.062]]) {
      const round = (k) => Array.from({ length: 24 }, (_, i) => [x + k * Math.cos(i * Math.PI / 12), 0.649 + k * Math.sin(i * Math.PI / 12)]);
      pal.add(dc.front(round(q + 0.009), { offset: 0.0085, ...front }).pal('gloss').sym()); const g = dc.front(round(q), { offset: 0.0105, ...front }).uvRect(CELL.round.uv); atlas.add(g, g.mirrored());
    }
    // the black arches and sills, the strip with its red line round the whole car
    for (const z of [-HZ, HZ]) pal.add(flare(pr, z, 0.3, 0.303, { r1: 0.36, out: 0.028, a0: -16, a1: 196, n: 24 }).pal('bumper'));
    pal.add(sweep(sideLine(raw, 0.22, -HZ + 0.3, HZ - 0.3, 20), 0.2, [[-0.03, -0.05], [0.026, -0.05], [0.032, -0.02], [0.026, 0.05], [-0.01, 0.062]], { n: 12 }).pal('bumper').sym());
    const strip = [[-0.01, -0.026], [0.01, -0.026], [0.016, -0.016], [0.016, 0.016], [0.01, 0.026], [-0.01, 0.026]], red = [[0.012, -0.004], [0.0185, -0.004], [0.0185, 0.004], [0.012, 0.004]], y = 0.47;
    const end = (u) => Math.min(1, 0.3 + Math.min(u, 1 - u) / 0.02);
    for (const [p, c, t] of [[strip, 'bumper', end], [red, 'reflector', null]]) {
      for (const [a, b] of [[-0.905, -0.72], [-0.697, 0.435], [0.46, 0.905]]) pal.add(sweep(sideLine(raw, y, a, b, 8), y, p, { n: 8, taper: t }).pal(c).sym());
      for (const d of [-1, 1]) { const l = planLine(raw, y, d * HZ, d, 0, 88, 90); pal.add(sweep(l, y, p, { s1: l.where((q) => HZ + 0.33 - d * q.z), n: 20 }).pal(c).sym()); }
    }
    pal.add(dc.side([[-0.625, 0.87], [-0.47, 0.874], [-0.39, 0.985]], { offset: 0.0062 }).pal('plastic').sym());
    // the hatch: badges, the wiper, the little spoiler, two pipes
    atlas.add(dc.rear(rect(-0.48, 0.79, -0.28, 0.83), { offset: 0.007, ...rear }).uvRect(NAME(0, 0.5)), dc.rear(rect(0.29, 0.79, 0.49, 0.83), { offset: 0.007, ...rear }).uvRect(NAME(0.5, 1)));
    pal.add(rearWiper(pr, 0, 0.9, 0.34, 0.965));
    const rows = [];
    for (let i = -10; i <= 10; i++) {
      const u = Math.abs(i) / 10, x = i / 10 * 0.545, e = u === 1 ? 0 : 1 - 0.3 * u ** 6, y = pr.topY(x, 1.27);
      rows.push([[x, pr.topY(x, 1.15) + 0.001, 1.15], [x, y + 0.012 * e, 1.27], [x, y + 0.002 * e, 1.29 + 0.09 * e], [x, y - 0.016 * e, 1.29 + 0.095 * e], [x, y - 0.035, pr.rearZ(x, y - 0.035) + 0.002]]);
    }
    paint.add(skin(rows));
    pal.add(dc.side(stroke([[1.4, 0.7], [1.4, 0.83], [1.53, 0.83], [1.53, 0.7], [1.4, 0.7]], 0.006), { offset: 0.0045 }).pal('line'));
    for (const x of [-0.46, -0.37]) pal.add(cyl(0.036, 0.034, 0.24, 14, { p: [x, 0.215, R - 0.06], r: [Math.PI / 2 - 0.08, 0, 0] }, 'polished', true), cyl(0.032, 0.032, 0.008, 12, { p: [x, 0.219, R + 0.04], r: [Math.PI / 2 - 0.08, 0, 0] }, 'well'));
  },
  art: { grille, lamp: coreArt(7, '#4a4f54'), tail, round: lens, name: badge },
  paint: 0x0f4d38, finish: { metalness: 0.5, roughness: 0.3 },
}), { R: 0.288, rimR: 0.218, width: 0.225, n: 14, kind: 'mesh', pal: 'silver', lip: 'polished', deep: 0.55, thin: 0.02, stretch: 0.2, camber: 0.06, bolts: 20 }, { width: 0.21, deep: 0.42, camber: 0.045 });
