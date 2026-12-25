// Mazda RX-7, the FD (1992 to 2002): 4.285 x 1.76 x 1.23 m, wheelbase 2.425. Low and flowing: wings that stand over a low bonnet, lamps folded away
// under lids, a waist drawn in between the wheels, a roof of two bubbles, a glass tail ending in a smoked band with three round lamps a side.
// rx7 as it goes on the street, low on deep bronze five-spokes; rx7d as it goes sideways: bolted arches, a wing on feet, the cooler open in its mouth,
// wheels turned and leaning, and a livery of dots that wind out of the rear wheel (KIERTO: rotation).
import { classic, shod, slice, gtWing, splitter, canards, diffuser, bolted, strap, bigPipe, cage, flanks, coreArt, Soup, blob, box, flare, sweep, sideLine, planLine, stroke, rpoly, rect, CELL } from './tuned.js';
import { opening } from './evo6.js';
import { smooth, fillet } from '../kit.js';
import { pushTri } from '../parts.js';

const HZ = 2.425 / 2, FO = 0.975, F0 = -HZ - FO;
const hump = (d, a) => Math.exp(-d * d / (a * a)), band = (z, a, b, e) => smooth((z - a) / e) * smooth((b - z) / e);
const oval = (x, y, a, b, n = 28, p = 2) => Array.from({ length: n }, (_, i) => { const t = i * 2 * Math.PI / n, c = Math.cos(t), s = Math.sin(t); return [x + a * Math.sign(c) * Math.abs(c) ** (2 / p), y + b * Math.sign(s) * Math.abs(s) ** (2 / p)]; });

// the mouth: flat over the top, round below (w its half width, from y0 to y1)
const smile = (w, y0, y1) => rpoly([[-w, y1 - 0.02], [-w * 0.86, y0 + 0.045], [-w * 0.6, y0], [w * 0.6, y0], [w * 0.86, y0 + 0.045], [w, y1 - 0.02], [w * 0.9, y1], [-w * 0.9, y1]], 0.05, 3);

// the low wing over the tail, one piece from foot to foot: w its half width, y its top, foot where it leaves the body
const hoop = ({ w, z, y, foot, chord = 0.19, t = 0.03 }) => {
  const line = fillet([[-w, foot], [-w * 0.985, y, 0.06], [w * 0.985, y, 0.06], [w, foot]], { seg: 6 }), s = new Soup();
  const sec = [[-0.5, 0], [-0.44, 0.42], [-0.2, 0.55], [0.5, 0.12], [0.5, -0.1], [-0.2, -0.45], [-0.44, -0.34]];
  const ring = line.map(([x, yy], i) => {
    const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, d = Math.min(1, Math.max(0, (y - yy) / (y - foot)));
    return sec.map(([c, h]) => { const zz = z - d * 0.07 + c * chord * (1 + d * 0.25), k = h * t + (c + 0.5) * 0.02 * (1 - d); return { p: [x + nx * k, yy + ny * k, zz], n: [nx * Math.sign(h || 1e-9), ny * Math.sign(h || 1e-9), c * 1.2], uv: [0, 0] }; });
  });
  for (let i = 0; i < ring.length - 1; i++) for (let k = 0; k < sec.length; k++) { const q = (k + 1) % sec.length, [a, b, c, d] = [ring[i][k], ring[i + 1][k], ring[i + 1][q], ring[i][q]]; pushTri(s, a, b, c); pushTri(s, a, c, d); }
  return s;
};

// a shell made even: its squares cut the better way, its corners (where(x, y, z): 0 not at all, 1 most) drawn between their neighbours, its normals worked out again
export const evened = (raw, where) => {
  const P = raw.p, N = raw.n, m = new Map(), D = (i, j) => (P[i] - P[j]) ** 2 + (P[i + 1] - P[j + 1]) ** 2 + (P[i + 2] - P[j + 2]) ** 2;
  // (each square of the shell is cut along its shorter way across, or the round corners of the nose come out creased)
  const put = (t, l) => { const v = l.map((i) => [P[i], P[i + 1], P[i + 2]]); return () => v.forEach((q, k) => { for (let c = 0; c < 3; c++) P[t + k * 3 + c] = q[c]; }); };
  const twin = new Map(); for (let t = 0; t + 18 <= P.length; t += 9) {
    const [a, b, c, d, e, f] = [0, 3, 6, 9, 12, 15].map((k) => t + k), right = D(b, d) < 1e-12 && D(c, f) < 1e-12, left = D(b, e) < 1e-12 && D(c, d) < 1e-12, o = right ? e : f;
    if (!right && !left) continue;
    twin.set(t / 3, t / 3 + 3); twin.set(t / 3 + 3, t / 3);
    if (D(a, o) < D(b, c) * 0.9) { const u = put(t, [a, b, o]), v = put(t + 9, [a, o, c]); u(); v(); }
    t += 9;
  }
  // the corners each kept once, those of the nose and the tail drawn even with their neighbours, then the light's ways
  const at = new Int32Array(P.length / 3), V = [], U = [];
  for (let i = 0; i < at.length; i++) { const p = [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], k = p.map((q) => Math.round(q * 2e4)).join(); let v = m.get(k); if (v === undefined) { m.set(k, v = V.length); V.push(p); U.push([]); } at[i] = v; }
  for (let i = 0; i < at.length; i++) { const a = at[i], b = at[i % 3 === 2 ? i - 2 : i + 1]; if (a !== b) { if (!U[a].includes(b)) U[a].push(b); if (!U[b].includes(a)) U[b].push(a); } }
  const soft = V.map((p) => 0.6 * where(...p));
  for (let n = 0; n < 7; n++) {
    const W = V.map((p, i) => { if (!soft[i]) return p; const q = [0, 0, 0]; for (const u of U[i]) for (let c = 0; c < 3; c++) q[c] += V[u][c] / U[i].length; return p.map((c, k) => c + (q[k] - c) * soft[i]); });
    W.forEach((p, i) => { V[i] = p; });
  }
  // (a face counts by its corner's angle and its whole square's size: by the triangle's own, the middle line, where the cuts of both sides meet, shone apart)
  const G = V.map(() => [0, 0, 0]), face = (t) => { const [o, a, b] = [0, 1, 2].map((k) => V[at[t + k]]), u = a.map((q, k) => q - o[k]), v = b.map((q, k) => q - o[k]); return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; };
  for (let t = 0; t < at.length; t += 3) {
    const n = face(t), l = Math.hypot(...n); if (l < 1e-12) continue;
    const size = l + (twin.has(t) ? Math.hypot(...face(twin.get(t))) : 0);
    for (let k = 0; k < 3; k++) {
      const [o, a, b] = [0, 1, 2].map((j) => V[at[t + (k + j) % 3]]), d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), oa = d(o, a), ob = d(o, b), turn = Math.acos(Math.max(-1, Math.min(1, (oa * oa + ob * ob - d(a, b) ** 2) / (2 * oa * ob || 1))));
      for (let c = 0; c < 3; c++) G[at[t + k]][c] += n[c] / l * size * turn;
    }
  }
  for (let i = 0; i < at.length; i++) { const g = G[at[i]], l = Math.hypot(...g) || 1; for (let c = 0; c < 3; c++) { P[i * 3 + c] = V[at[i]][c]; N[i * 3 + c] = g[c] / l; } }
};

// the shell pushed into the FD's own curves, then evened
const form = (raw) => {
  const P = raw.p;
  for (let i = 0; i < P.length; i += 3) {
    const x = P[i], y = P[i + 1], z = P[i + 2], a = Math.abs(x), s = Math.sign(x);
    const up = smooth((y - 0.42) / 0.2) * (1 - smooth((y - 0.95) / 0.1));
    P[i + 1] += up * (0.05 * hump(a - 0.64, 0.2) * band(z, -2.0, -0.55, 0.62) + 0.022 * hump(a - 0.7, 0.2) * band(z, 0.65, 1.95, 0.5))      // wing tops, haunches
      + 0.014 * smooth((y - 1.0) / 0.12) * (hump(a - 0.25, 0.15) - 0.5 * hump(a, 0.13)) * band(z, -0.1, 0.78, 0.3);      // the roof's two bubbles
    const q = smooth((a - 0.5) / 0.2), r = (c) => Math.hypot((z - c) * 0.86, y - 0.33);
    P[i] += s * q * (0.008 * smooth((0.62 - r(-HZ)) / 0.24) + 0.018 * smooth((0.7 - r(HZ)) / 0.32));
  }
  evened(raw, (x, y, z) => smooth((Math.abs(x) - 0.42) / 0.16) * smooth((y - (z < 0 ? 0.2 : 0.25)) / 0.12) * Math.max(smooth((-1.28 - z) / 0.4), smooth((z - 1.5) / 0.15)));
};

// three round lamps behind smoked glass (u 0 at the inner end)
const tailLamp = (g, w, h) => {
  g.fillStyle = '#0d0709'; g.fillRect(0, 0, w, h);
  for (const [x, c, d] of [[0.17, '#c9b3a8', '#5c4c48'], [0.5, '#d2191b', '#5b0608'], [0.83, '#d2191b', '#5b0608']]) {
    g.save(); g.translate(w * x, h * 0.5); g.scale(w * 0.15 / (h * 0.42), 1);
    const r = g.createRadialGradient(0, -h * 0.06, 1, 0, 0, h * 0.42); r.addColorStop(0, c); r.addColorStop(0.62, c); r.addColorStop(0.7, d); r.addColorStop(0.95, d); r.addColorStop(1, '#1a0b0c');
    g.fillStyle = r; g.beginPath(); g.arc(0, 0, h * 0.42, 0, 7); g.fill(); g.restore();
  }
};
// the oval lamp in the bumper: a clear round light, an amber end (u 0 at the inner end)
const sideLamp = (g, w, h) => {
  g.fillStyle = '#c2701a'; g.fillRect(0, 0, w, h); g.fillStyle = '#5d676f'; g.fillRect(0, 0, w * 0.62, h);
  g.save(); g.translate(w * 0.33, h * 0.5); g.scale(0.62, 1); const r = g.createRadialGradient(0, -h * 0.05, 2, 0, 0, h * 0.46); r.addColorStop(0, '#ffffff'); r.addColorStop(0.6, '#cfd9df'); r.addColorStop(1, '#59646c');
  g.fillStyle = r; g.beginPath(); g.arc(0, 0, h * 0.46, 0, 7); g.fill(); g.restore();
};
const PLUM = '#33204f', PINK = '#ff5f9e';
// KIERTO twice over each other, on nothing and on its own band, and the car's badge beside them
const names = (g, w, h) => {
  const say = (t, x, y, ww, hh, c) => { g.save(); g.translate(x, y); g.fillStyle = c; g.font = `italic 900 ${Math.round(hh)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.scale(ww / g.measureText(t).width, 1); g.fillText(t, 0, 0); g.restore(); };
  say('KIERTO', w * 0.35, h * 0.265, w * 0.66, h * 0.56, PLUM); g.fillStyle = PLUM; g.fillRect(0, h * 0.5, w * 0.7, h * 0.5); say('KIERTO', w * 0.35, h * 0.765, w * 0.36, h * 0.44, '#fbf7f2');
  say('RX-7', w * 0.86, h * 0.54, w * 0.25, h * 0.7, '#c9cdd1');
};
// the livery's dots: a sunflower's order round the rear wheel, larger towards the tail, every third arm of it pink. z and y as they lie on the flank
const DOT = { z0: -0.72, z1: 1.88, y0: 0.17, y1: 0.87 }, belt = (z) => (z < 0.95 ? 0.79 + 0.04 * (z + 0.45) : 0.86);
const dots = (g, w, h) => {
  const { z0, z1, y0, y1 } = DOT, kx = w / (z1 - z0), ky = h / (y1 - y0);
  for (let n = 12; n < 2400; n++) {
    const q = 0.052 * Math.sqrt(n), a = n * 2.39996, z = HZ + q * Math.cos(a), y = 0.33 + q * Math.sin(a), e = 0.008 + 0.038 * smooth((z + 0.75) / 2.3);
    if (z - e < z0 || z + e > 1.86 || y - e < y0 || y + e > belt(z) || (z < 0.62 && y < 0.4) || Math.hypot(z - 0.06, y - 0.6) < 0.2 + e) continue;
    g.fillStyle = n % 8 < 3 ? PINK : PLUM; g.beginPath(); g.ellipse((z - z0) * kx, h - (y - y0) * ky, e * kx, e * ky, 0, 0, 7); g.fill();
  }
};
// the number in a three-cornered rotor
const rotor = (g, w, h) => {
  const tri = (k, c) => { g.fillStyle = c; g.beginPath(); const r = 0.5 * k, p = [0, 1, 2].map((i) => [w * (0.5 + r * Math.sin(i * 2.0944)), h * (0.57 - r * Math.cos(i * 2.0944))]);
    g.moveTo(...p[0]); for (const i of [1, 2, 0]) { const a = (i * 2 - 1) * 1.0472, m = r * 1.13; g.quadraticCurveTo(w * (0.5 + m * Math.sin(a)), h * (0.57 - m * Math.cos(a)), ...p[i]); } g.fill(); };
  tri(1.1, PLUM); tri(0.98, PINK); tri(0.9, PLUM);
  g.fillStyle = '#fbf7f2'; g.font = `italic 900 ${Math.round(h * 0.46)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('13', w * 0.49, h * 0.6);
};

export const rx7 = (drift) => shod(classic({
  id: drift ? 'rx7d' : 'rx7',
  dims: { length: 4.285, width: drift ? 1.88 : 1.76, height: 1.2, wheelbase: 2.425, track: drift ? 1.6 : 1.475, wheelRadius: 0.314 }, fo: FO,
  body: (F, R) => ({
    dzMax: 0.15, ds: 0.085,
    top: [[F, 0.15], [F + 0.004, 0.36, 0.05], [F + 0.022, 0.46, 0.05], [F + 0.1, 0.555, 0.08], [F + 0.32, 0.625, 0.2], [-1.2, 0.72, 0.3], [-0.7, 0.785, 0.05], [0.0, 1.11, 0.2], [0.3, 1.18, 0.35], [0.72, 1.15, 0.3], [1.62, 0.89, 0.12],
      [R - 0.115, 0.868, 0.02], [R - 0.075, 0.83, 0.02], [R - 0.045, 0.625, 0.02], [R - 0.012, 0.58, 0.03], [R - 0.002, 0.42, 0.05], [R, 0.34, 0.03], [R + 0.001, 0.262]],
    bottom: [[F, 0.15], [F + 0.03, 0.141], [F + 0.1, 0.138, 0.05], [-1.6, 0.145], [1.1, 0.16, 0.1], [R - 0.4, 0.195, 0.1], [R - 0.05, 0.243, 0.05], [R + 0.001, 0.262]],
    w: (z) => 0.862 - 0.15 * smooth((F + 0.8 - z) / 0.8) - 0.12 * smooth((z - R + 0.75) / 0.75) - 0.056 * hump(z + 0.02, 0.6),
    ledge: 0, yWaist: 0.48, tuck: 0.06, ySill: 0.15, yBelt: [[F, 0.5], [-1.6, 0.6], [-1.2, 0.67], [-0.6, 0.765], [0.6, 0.82], [1.5, 0.845], [R, 0.81]], sh: [[F, 0.03], [-1.2, 0.05], [0, 0.07], [1.2, 0.07], [R, 0.05]], th: 0.52, thc: 0.55,
    rr: [[F, 0.09], [-1.6, 0.13], [-0.7, 0.07], [0, 0.1], [0.9, 0.12], [1.6, 0.07], [R, 0.07]], crown: [[F, 0.03], [F + 0.1, 0.05], [-1.6, 0.045], [-0.7, 0.03], [0.3, 0.05], [1.3, 0.05], [R, 0.02]],
    bow: [[F, 0.48], [F + 0.35, 0.3], [-1.2, 0.1], [-0.7, 0.22], [-0.1, 0.05], [0, 0], [0.75, 0], [1.6, 0.2], [R - 0.15, 0.24], [R, 0.3]], bowN: [[F, 2.3], [-0.6, 2.2], [1, 2.3], [R, 2.5]],
  }),
  shape: form,
  noseD: 0.75, tailD: 0.56,
  arch: { f: 0.338, r: 0.338, y: 0.325 },
  side: [[[-0.45, 0.8], [0.5, 0.845], [0.56, 1.07], [0.3, 1.09], [0.08, 1.07], [-0.12, 1.0]], [[0.55, 0.848], [0.98, 0.875], [0.84, 0.99], [0.62, 1.065]]], frame: 'gloss', frameW: 0.013,
  sideBits: [['gloss', [[0.485, 0.832], [0.57, 0.836], [0.632, 1.074], [0.548, 1.08]]]],
  ws: [0.68, -0.68, 0.5, -0.03], rw: [0.65, 1.7, 0.49, 0.72], paneR: 0.1,
  lines: [[[-0.45, 0.2], [-0.5, 0.35], [-0.52, 0.5], [-0.505, 0.65], [-0.46, 0.79]], [[0.53, 0.84], [0.6, 0.74], [0.62, 0.6], [0.6, 0.45], [0.52, 0.28], [0.45, 0.2]], [[-1.78, 0.42], [-1.54, 0.42]]],
  linesTop: [[[0.4, F0 + 0.3], [0.45, F0 + 0.65], [0.53, -1.1], [0.66, -0.66]], [[0, -0.76], [0.4, -0.73], [0.66, -0.66]], [[0, F0 + 0.2], [0.25, F0 + 0.225], [0.4, F0 + 0.3]], [[0.6, 0.85], [0.71, 1.4], [0.71, 1.72]]],
  plate: drift ? { f: null, r: null } : { f: 0.44, fo: 0.015, r: 0.48, ro: 0.014, text: 'RXD-013', w: 0.4 },
  extra: (ctx) => {
    const { paint, pal, atlas, dc, pr, raw, F, R, ff, fr } = ctx;
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: 0, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // the mouth, an oval that smiles, and the oval lamps on its corners
    opening(ctx, smile(0.46, 0.2, drift ? 0.4 : 0.365), 0.05, { uv: CELL.grille.uv, wall: 'well', lean: 1 });
    pal.add(dc.front(oval(0.61, 0.41, 0.135, 0.058, 22, 2.4), { offset: 0.004, ...front }).pal('gloss').sym());
    both(dc.front(oval(0.61, 0.41, 0.125, 0.049, 22, 2.4), { offset: 0.007, ...front }).uvRect(CELL.round.uv));
    pal.add(dc.front(oval(0.585, 0.25, 0.075, 0.045, 18, 2.6), { offset: 0.004, ...front }).pal('well').sym());
    // the lids of the folded lamps
    const lid = rpoly([[0.45, F + 0.31], [0.64, F + 0.4], [0.7, F + 0.65], [0.5, F + 0.62]], 0.05, 4); lid.push(lid[0]);
    pal.add(dc.top(stroke(lid, 0.008), { offset: 0.0045, minFacing: 0.15 }).pal('line').sym());
    const chin = planLine(raw, 0.2, -HZ, -1, 0, 88, 70), chinE = chin.where((p) => p.z - F - 0.62);
    paint.add(sweep(chin, 0.15, [[-0.03, -0.01], [0.006, -0.01], [0.009, 0.008], [0.005, 0.03], [-0.02, 0.04]], { s1: chinE, n: 20 }).sym());
    pal.add(splitter(raw, { y: 0.137, at: 0.2, HZ, z1: F + 0.6, out: drift ? 0.07 : 0.025, t: drift ? 0.008 : 0.014, pal: 'satinblack' }));
    for (const z of [-HZ, HZ]) {
      if (drift) { const b = bolted(pr, z, 0.325, 0.343, { r1: z < 0 ? 0.378 : 0.41, out: z < 0 ? 0.042 : 0.05 }); paint.add(b.arch); pal.add(b.screws); } else paint.add(flare(pr, z, 0.325, 0.338, { r1: 0.37, out: 0.006, a0: -12, a1: 192, n: 22 }));
    }
    const skirt = sweep(sideLine(raw, 0.22, -HZ + 0.32, HZ - 0.32, 24), 0.17, [[-0.03, -0.045], [0.025, -0.045], [0.03, -0.02], [0.012, 0.045], [-0.012, 0.055]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) });
    if (drift) pal.add(skirt.pal('satinblack').sym()); else paint.add(skirt.sym());
    const mx = pr.sideX(-0.32, 0.84); paint.add(blob(0.19, 0.1, 0.11, { p: [mx + 0.12, 0.895, -0.33], r: [0, 0.22, 0] }, null, 3, 6).sym()); pal.add(box(0.1, 0.03, 0.06, { p: [mx + 0.02, 0.855, -0.325] }, 'gloss').sym());
    // the tail: the smoked band, its lamps, the badge
    pal.add(dc.rear(oval(0, 0.72, 0.715, 0.088, 44, 5), { offset: 0.004, ...rear }).pal('gloss'));
    both(dc.rear(rpoly([[0.23, 0.652], [0.69, 0.652], [0.69, 0.79], [0.23, 0.79]], 0.04, 4), { offset: 0.007, ...rear }).uvRect(CELL.lamp.uv));
    atlas.add(dc.rear(rect(-0.075, 0.69, 0.075, 0.75), { offset: 0.0075, ...rear }).uvRect(slice('name', 0.72, 0, 1, 1)));
    pal.add(bigPipe(0.46, 0.222, R - 0.07, { r: drift ? 0.055 : 0.05 }));
    pal.add(dc.rear(stroke([[0, 0.605], [0.4, 0.605], [0.88, 0.59]], 0.007), { offset: 0.0045, ...rear }).pal('line').sym());
    if (!drift) { const y = pr.topY(0.6, R - 0.2); paint.add(hoop({ w: 0.64, z: R - 0.13, y: y + 0.085, foot: y - 0.02 })); return; }
    // the drifter: the wing, fins, floor, bars, straps
    const yb = pr.topY(0.4, R - 0.25), red = slice('lamp', 0.49, 0.45, 0.51, 0.55);
    pal.add(gtWing({ w: 1.56, z: R - 0.08, y: yb + 0.29, foot: yb, feet: 0.38, slat: true }), canards(pr, { z: -1.63, y: [0.22, 0.31], l: 0.24 }), diffuser(R, { y: 0.215, w: 0.5 }));
    pal.add(cage(dc, { side: [[[0.4, 0.86], [0.33, 1.07]], [[-0.2, 0.9], [0.33, 1.07]], [[0.66, 0.87], [0.8, 0.98]]], top: [[[-0.5, 1.5], [0.4, 0.86]], [[0.5, 1.5], [-0.4, 0.86]]] }));
    atlas.add(strap(-0.5, 0.33, pr.frontZ(-0.5, 0.33), -1, red), strap(-0.42, 0.33, R - 0.03, 1, red));
    for (const x of [0.24, -0.24]) pal.add(dc.top(rpoly([[x - 0.13, -1.12], [x + 0.13, -1.12], [x + 0.11, -0.94], [x - 0.11, -0.94]], 0.02, 2), { offset: 0.0045, minFacing: 0.3 }).pal('well'));
    // the livery: dots winding out of the rear wheel, the word along the sill and over the windscreen, the rotor on door and bonnet
    const { z0, z1, y0, y1 } = DOT, d = dc.side([[z0, y0], [z1, y0], [z1, y1], [0.95, y1], [0.85, 0.845], [z0, 0.782]], { offset: 0.0028 }); atlas.add(d.clone().uvRect(CELL.plate.uv)); atlas.add(d.mirrored().uvRect(CELL.plate.uv));
    flanks(atlas, dc.side(rect(-0.66, 0.225, 0.52, 0.385), { offset: 0.005 }), slice('name', 0, 0.5, 0.7, 1));
    flanks(atlas, dc.side(rect(-0.14, 0.42, 0.26, 0.77), { offset: 0.005 }), CELL.tail.uv);
    const [a, b, c, e] = CELL.tail.uv; atlas.add(dc.top(rect(-0.22, F + 0.34, 0.22, F + 0.88), { offset: 0.0035, minFacing: 0.3 }).uvRect([c, b, a, e]));
    const [k, l, m, n] = slice('name', 0.02, 0.02, 0.68, 0.48); atlas.add(dc.top([[-0.5, -0.16], [0.5, -0.16], [0.47, -0.045], [-0.47, -0.045]], { offset: 0.0062, minFacing: 0.12 }).uvRect([m, l, k, n]));
  },
  art: { grille: (g, w, h) => { g.fillStyle = '#060708'; g.fillRect(0, 0, w, h); g.translate(w * 0.1, h * 0.1); coreArt(11)(g, w * 0.8, h * 0.72); }, round: sideLamp, lamp: tailLamp, name: names, ...(drift ? { plate: dots, tail: rotor } : {}) },
  paint: drift ? 0x7fd6c6 : 0x5c0815, finish: { metalness: drift ? 0.05 : 0.45, roughness: 0.3 },
}), { R: 0.314, rimR: 0.23, width: 0.245, n: 5, kind: 'spoke', pal: 'bronze', deep: 0.4, thin: 0.036, camber: 0.04, stretch: 0.1 }, drift ? { width: 0.235, deep: 0.2, camber: 0.1, steer: -0.36, caliper: 'gold' } : { width: 0.225, deep: 0.28 });
export const buildRX7 = () => rx7(false);
export const buildRX7D = () => rx7(true);
