// Audi S2, the coupe (1990 to 1995): 4.4 x 1.716 x 1.375 m, wheelbase 2.55. The five in line with a turbo that Finland's tuners build on: a smooth coupe with
// an upright nose, flat bonnet, a long glass hatch with a black strip of a wing along its foot, lamps the whole way across the tail. Lowered, on deep
// six-arm wheels, a cooler in its mouth and one great oval pipe.
import { classic, shod, slice, splitter, coreArt, Soup, blob, box, tube, fromGeo, lathe, flare, sweep, sideLine, planLine, stroke, rpoly, rect, CELL, THREE } from './tuned.js';
import { opening, swell } from './evo6.js';
import { evened } from './rx7.js';
import { smooth } from '../kit.js';
import { pushTri } from '../parts.js';

const HZ = 2.55 / 2, FO = 0.925, F0 = -HZ - FO, R0 = F0 + 4.4;
// the arches stand out as squares with round corners
const arch = (z, y) => { const p = Math.abs(Math.abs(z) - HZ) / 0.43, q = Math.max(0, y - 0.3) / 0.4; return 0.028 * (1 - smooth((Math.cbrt(p * p * p + q * q * q) - 0.95) / 0.3)); };

// the wide lamp: a projector and a bowl behind ribbed glass (u 0 at the inner end)
const headLamp = (g, w, h) => {
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#dfe6ea'); f.addColorStop(0.55, '#a4b0b8'); f.addColorStop(1, '#6d7880'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(18,22,26,0.5)'; g.fillRect(0, 0, w * 0.5, h);
  for (const [x, k, c] of [[0.25, 0.4, '#b9c8d2'], [0.74, 0.46, '#d7e0e5']]) {
    g.save(); g.translate(w * x, h * 0.5); g.scale(0.44, 1); const r = g.createRadialGradient(0, -h * 0.08, 2, 0, 0, h * k); r.addColorStop(0, '#ffffff'); r.addColorStop(0.55, c); r.addColorStop(1, '#46525b'); g.fillStyle = r; g.beginPath(); g.arc(0, 0, h * k, 0, 7); g.fill(); g.restore();
  }
  g.strokeStyle = 'rgba(40,50,60,0.25)'; g.lineWidth = 1.5; for (let x = w * 0.52; x < w; x += 7) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.strokeStyle = '#14181c'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
};
// the tail lamp (u 0 at the inner end): red above, amber and white below, fine ribs
const tailLamp = (g, w, h) => {
  g.fillStyle = '#5e0709'; g.fillRect(0, 0, w, h); g.fillStyle = '#9a0f12'; g.fillRect(w * 0.12, h * 0.06, w * 0.88, h * 0.4); g.fillStyle = '#c9620f'; g.fillRect(w * 0.56, h * 0.54, w * 0.44, h * 0.38); g.fillStyle = '#e3d6d0'; g.fillRect(w * 0.16, h * 0.54, w * 0.36, h * 0.38);
  g.fillStyle = '#2a0506'; g.fillRect(w * 0.1, h * 0.47, w * 0.9, h * 0.05); g.fillRect(w * 0.1, 0, w * 0.025, h);
  g.strokeStyle = 'rgba(30,4,4,0.3)'; g.lineWidth = 1.5; for (let y = 5; y < h; y += 7) { g.beginPath(); g.moveTo(w * 0.13, y); g.lineTo(w, y); g.stroke(); }
};
// thin bars in a bright frame, a plain dark bar across the middle, the badge beside it; under it the mouth's cooler
const grille = (g, w, h) => {
  const H = h * 0.5; g.fillStyle = '#0a0b0c'; g.fillRect(0, 0, w, h); g.fillStyle = '#5b6066'; for (let i = 0; i < 6; i++) g.fillRect(0, H * (i + 0.42) / 6, w, H * 0.045);
  g.fillStyle = '#16181b'; g.fillRect(w * 0.3, H * 0.4, w * 0.4, H * 0.2); g.strokeStyle = '#cfd4d8'; g.lineWidth = 5; g.strokeRect(3, 3, w - 6, H - 6);
  g.fillStyle = '#e8e8e6'; g.font = `italic 900 ${Math.round(H * 0.42)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('S', w * 0.8, H * 0.52); g.fillStyle = '#d3141a'; g.fillText('2', w * 0.845, H * 0.52);
  g.save(); g.translate(w * 0.04, H + 4); coreArt(9)(g, w * 0.92, H - 8); g.restore();
};
const badge = (g, w, h) => { g.font = `italic 900 ${Math.round(h * 0.86)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e4e6e8'; g.fillText('S', w * 0.46, h * 0.54); g.fillStyle = '#d3141a'; g.fillText('2', w * 0.56, h * 0.54); };

// a strip of a wing lying along the foot of the rear glass: w its half width, from z on over l, h how far its edge stands up
const lip = (pr, { w, z, l, h, n = 22 }) => {
  const s = new Soup(), rows = [];
  for (let i = 0; i <= n; i++) {
    const t = 2 * i / n - 1, x = w * t, k = Math.min(1, (1 - Math.abs(t)) / 0.07), q = z - 0.1 * Math.abs(t) ** 2.6, y0 = pr.topY(x, q), y1 = pr.topY(x, q + l * 0.8), H = 0.006 + h * k;
    rows.push([[q, y0 - 0.004, -0.4, 1], [q + l * 0.35, y0 + (y1 - y0) * 0.44 + H * 0.42, -0.35, 1], [q + l * 0.98, y1 + H, -0.2, 1], [q + l, y1 + H - 0.006, 1, 0], [q + l, y1 + H * 0.72, 1, -0.2], [q + l * 0.8, y1 - 0.006, 0.8, -0.6]].map(([zz, y, nz, ny]) => { const m = Math.hypot(nz, ny); return { p: [x, y, zz], n: [0, ny / m, nz / m], uv: [0, 0] }; }));
  }
  for (let i = 0; i < n; i++) for (let k = 0; k < 5; k++) { const [a, b, c, d] = [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]]; pushTri(s, a, b, c); pushTri(s, a, c, d); }
  return s;
};

export const buildS2 = () => shod(classic({
  id: 's2',
  dims: { length: 4.4, width: 1.74, height: 1.34, wheelbase: 2.55, track: 1.49, wheelRadius: 0.314 }, fo: FO,
  body: (F, R) => ({
    dzMax: 0.14, ds: 0.08,
    top: [[F, 0.16], [F + 0.004, 0.5, 0.05], [F + 0.035, 0.555, 0.015], [F + 0.075, 0.7, 0.03], [F + 0.14, 0.748, 0.06], [F + 0.6, 0.822, 0.3], [-0.95, 0.885, 0.2], [-0.64, 0.915, 0.03], [0.1, 1.255, 0.16], [0.42, 1.334, 0.4], [0.98, 1.285, 0.25], [1.9, 0.972, 0.1],
      [R - 0.16, 0.948, 0.05], [R - 0.07, 0.925, 0.02], [R - 0.05, 0.66], [R - 0.012, 0.625, 0.025], [R, 0.4, 0.05], [R + 0.001, 0.26]],
    bottom: [[F, 0.16], [F + 0.03, 0.152], [F + 0.1, 0.15], [-1.6, 0.155], [1.1, 0.17, 0.1], [R - 0.45, 0.21], [R - 0.05, 0.25], [R + 0.001, 0.26]],
    w: [[F, 0.79], [F + 0.3, 0.825], [-HZ, 0.84], [0, 0.846], [HZ, 0.842], [R - 0.35, 0.828], [R, 0.795]],
    ledge: 0.004, yWaist: 0.56, tuck: 0.045, ySill: 0.16, yBelt: [[F, 0.66], [-1.4, 0.79], [-0.64, 0.88], [0.6, 0.912], [1.5, 0.925], [R, 0.9]], sh: [[F, 0.02], [0, 0.036], [R, 0.03]], th: 0.4, thc: 0.3,
    rr: [[F, 0.04], [-1.6, 0.07], [-0.7, 0.05], [0, 0.08], [1.0, 0.09], [1.7, 0.05], [R, 0.04]], crown: [[F, 0.01], [-1.6, 0.03], [-0.6, 0.03], [0.4, 0.04], [1.4, 0.035], [R, 0.015]],
    bow: [[F, 0.21], [F + 0.35, 0.14], [-1.2, 0.08], [-0.64, 0.15], [-0.1, 0.04], [0, 0], [1.0, 0], [1.6, 0.08], [R - 0.2, 0.08], [R, 0.13]], bowN: [[F, 2.7], [-0.6, 2.2], [1, 2.4], [R, 3]],
  }),
  shape: (raw) => {      // the raised middle of the bonnet, the arches
    const P = raw.p; for (let i = 0; i < P.length; i += 3) { const z = P[i + 2], t = (z - F0 - 0.1) / (-0.7 - F0 - 0.1); P[i + 1] += 0.016 * smooth((P[i + 1] - 0.62) / 0.1) * smooth((0.33 + 0.2 * t - Math.abs(P[i])) / 0.05) * smooth((z - F0 - 0.06) / 0.2) * smooth((-0.66 - z) / 0.2); }
    swell(raw, arch); evened(raw, (x, y, z) => 0.6 * smooth((Math.abs(x) - 0.62) / 0.1) * smooth((y - 0.22) / 0.1) * smooth((-1.5 - z) / 0.2));
  },
  noseD: 0.55, tailD: 0.5,
  arch: { f: 0.338, r: 0.338, y: 0.325 },
  side: [[[-0.44, 0.908], [0.44, 0.935], [0.44, 1.238], [0.2, 1.225], [0.0, 1.16]], [[0.5, 0.937], [1.33, 0.955], [1.3, 1.0], [1.02, 1.19], [0.88, 1.228], [0.5, 1.24]]], frame: 'gloss', frameW: 0.014,
  posts: [[0.43, 0.93, 0.51, 1.243]],
  ws: [0.72, -0.605, 0.56, 0.08], rw: [0.645, 1.83, 0.545, 1.03], paneR: 0.06,
  lines: [[[-0.55, 0.2], [-0.58, 0.55], [-0.55, 0.88]], [[0.5, 0.925], [0.53, 0.6], [0.47, 0.2]], [[1.36, 0.76], [1.5, 0.76], [1.5, 0.88], [1.36, 0.88], [1.36, 0.76]]],
  linesTop: [[[0.68, F0 + 0.2], [0.735, -0.72]], [[0, -0.74], [0.735, -0.68]], [[0.6, 1.0], [0.7, 1.75], [0.7, 2.08]]],
  strips: [[[[-0.9, 0.545], [0.9, 0.545]], 0.022, 'plastic'], [[[1.66, 0.548], [R0 - 0.02, 0.548]], 0.022, 'plastic']],
  handles: [[0.32, 0.82]], handlePal: 'gloss',
  heads: [{ poly: [[0.315, 0.572], [0.745, 0.572], [0.775, 0.69], [0.315, 0.695]], round: 0.012 }],
  plate: { f: 0.44, fo: 0.012, r: 0.44, ro: 0.014, text: 'KVT-025', w: 0.42 },
  extra: (ctx) => {
    const { paint, pal, atlas, dc, pr, raw, F, R, ff, fr } = ctx, front = { minFacing: -0.2, ...ff }, rear = { minFacing: 0, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // the nose: the grille between the lamps, the mouth with its cooler, the fog lamps in their hollows, winkers
    atlas.add(dc.front(rpoly([[-0.29, 0.575], [0.29, 0.575], [0.29, 0.692], [-0.29, 0.692]], 0.012, 3), { offset: 0.007, ...front }).uvRect(slice('grille', 0, 0.5, 1, 1)));
    opening(ctx, rpoly([[-0.4, 0.19], [0.4, 0.19], [0.43, 0.36], [-0.43, 0.36]], 0.03, 3), 0.06, { uv: slice('grille', 0, 0, 1, 0.5), wall: 'well', lean: 1 });
    pal.add(dc.front(rpoly([[0.5, 0.2], [0.72, 0.21], [0.735, 0.36], [0.5, 0.36]], 0.03, 3), { offset: 0.004, ...front }).pal('well').sym());
    const ring = (x, y, r) => {      // a round lamp, turned out as the nose is round there
      const turn = Math.atan((pr.frontZ(x + 0.05, y) - pr.frontZ(x - 0.05, y)) / 0.1), out = 0.012, cx = x + Math.sin(turn) * out, cz = pr.frontZ(x, y) - Math.cos(turn) * out;
      pal.add(lathe([[r * 1.2, -0.05], [r * 1.18, 0.002], [r * 1.06, 0.006], [r, -0.004]], 'plastic', 22).xform(new THREE.Matrix4().makeRotationY(Math.PI / 2 - turn)).xform(new THREE.Matrix4().makeTranslation(cx, y, cz)).sym());
      both(fromGeo(new THREE.CircleGeometry(r * 1.03, 22), { p: [cx, y, cz], r: [0, Math.PI - turn, 0] }).uvRect(CELL.round.uv));
    };
    ring(0.605, 0.285, 0.056);
    pal.add(dc.front(rpoly([[0.5, 0.45], [0.765, 0.45], [0.77, 0.505], [0.5, 0.505]], 0.01, 3), { offset: 0.006, ...front }).pal('amber').sym());
    pal.add(dc.front(stroke([[0, 0.548], [0.84, 0.548]], 0.007), { offset: 0.0045, ...front }).pal('line').sym());
    const chin = planLine(raw, 0.2, -HZ, -1, 0, 88, 70), e = chin.where((p) => p.z - F - 0.578);
    paint.add(sweep(chin, 0.165, [[-0.03, -0.012], [0.012, -0.012], [0.016, 0.006], [0.006, 0.03], [-0.02, 0.036]], { s1: e, n: 20 }).sym()); pal.add(splitter(raw, { y: 0.148, at: 0.2, HZ, z1: F + 0.578, out: 0.028, t: 0.01 }));
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.325, 0.338, { r1: 0.375, out: 0.009, a0: -12, a1: 192, n: 22 }));
    paint.add(sweep(sideLine(raw, 0.23, -HZ + 0.32, HZ - 0.32, 24), 0.185, [[-0.03, -0.05], [0.02, -0.05], [0.026, -0.02], [0.012, 0.045], [-0.012, 0.055]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) }).sym());
    pal.add(dc.side([[-0.6, 0.9], [-0.45, 0.905], [-0.02, 1.16], [-0.09, 1.16]], { offset: 0.0045 }).pal('gloss').sym());
    const mx = pr.sideX(-0.42, 0.95); paint.add(blob(0.2, 0.12, 0.1, { p: [mx + 0.13, 0.985, -0.42], r: [0, 0.18, 0] }, null, 4, 6).sym()); pal.add(box(0.12, 0.035, 0.07, { p: [mx + 0.02, 0.945, -0.415] }, 'gloss').sym());
    // the tail: lamps and the red band between them, the badge, the black strip along the glass's foot, its wiper, the pipe
    pal.add(dc.rear(rpoly([[-0.78, 0.683], [0.78, 0.683], [0.78, 0.862], [-0.78, 0.862]], 0.012, 3), { offset: 0.004, ...rear }).pal('gloss'));
    both(dc.rear(rpoly([[0.36, 0.692], [0.772, 0.692], [0.772, 0.853], [0.36, 0.853]], 0.012, 3), { offset: 0.007, ...rear }).uvRect(CELL.tail.uv));
    both(dc.rear(rect(0, 0.71, 0.36, 0.836), { offset: 0.007, ...rear }).uvRect(slice('tail', 0.02, 0.1, 0.08, 0.9)));
    atlas.add(dc.rear(rect(-0.34, 0.735, -0.2, 0.805), { offset: 0.009, ...rear }).uvRect(slice('name', 0.4, 0, 0.62, 1)));
    pal.add(dc.rear(stroke([[0, 0.642], [0.85, 0.642]], 0.007), { offset: 0.0045, ...rear }).pal('line').sym());
    pal.add(dc.rear(stroke([[0, 0.548], [0.84, 0.548]], 0.022), { offset: 0.0045, ...rear }).pal('plastic').sym(), dc.rear(rpoly([[-0.62, 0.262], [0.62, 0.262], [0.56, 0.345], [-0.56, 0.345]], 0.015, 3), { offset: 0.0045, ...rear }).pal('plastic'));
    pal.add(lip(pr, { w: 0.7, z: 1.89, l: 0.15, h: 0.055 }).pal('satinblack'));
    pal.add(tube([[-0.02, pr.topY(-0.02, 1.83) + 0.014, 1.83], [0.18, pr.topY(0.18, 1.79) + 0.014, 1.79], [0.4, pr.topY(0.4, 1.76) + 0.014, 1.76]], 0.007, null, 'plastic', 5));
    const oval = (prof, c) => lathe(prof, c, 26).xform(new THREE.Matrix4().makeRotationY(-Math.PI / 2)).xform(new THREE.Matrix4().makeScale(1.6, 1, 1)).xform(new THREE.Matrix4().makeRotationX(-0.05)).xform(new THREE.Matrix4().makeTranslation(0.47, 0.216, R - 0.22));
    pal.add(oval([[0.052, 0], [0.053, 0.256], [0.05, 0.262], [0.046, 0.256], [0.045, 0.2]], 'polished'), oval([[0.045, 0.2], [0.001, 0.19]], 'well'));
  },
  art: { grille, lamp: headLamp, tail: tailLamp, name: badge },
  paint: 0x0b4a36, finish: { metalness: 0.6, roughness: 0.32 },
}), { R: 0.314, rimR: 0.23, width: 0.235, n: 6, kind: 'spoke', pal: 'darkalloy', deep: 0.4, thin: 0.03, camber: 0.035, stretch: 0.08 }, { width: 0.225, deep: 0.3 });
