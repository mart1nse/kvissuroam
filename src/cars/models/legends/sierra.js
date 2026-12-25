// Ford Sierra RS Cosworth, the three door of 1986: 4.46 x 1.73 x 1.377 m, wheelbase 2.608, here 3 cm low at 1.35. The smooth hatch with a long rear quarter
// window and a rounded nose: broad lamps with a slot between them, three mouths in a deep bumper, two louvred panels in the bonnet, lips on the arches, black
// skirts, lattice wheels, and the whale tail on its one post half way up the rear window.
import { classic, shod, evenMiddle, flare, bulge, slab, blob, box, sweep, planLine, sideLine, stroke, rpoly, rect, words, fromGeo, quad, CELL, THREE } from './tuned.js';
import { skinPatch } from '../parts.js';

const ramp = (t) => Math.min(1, Math.max(0, t));
// the broad lamp (u 0 at the inner end): fluted glass, a brighter middle
const headLamp = (g, w, h) => {
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#e9eff2'); f.addColorStop(0.55, '#a8b4bc'); f.addColorStop(1, '#68737b'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w * 0.55, h * 0.5, 4, w * 0.55, h * 0.5, w * 0.36); r.addColorStop(0, '#ffffff'); r.addColorStop(0.5, 'rgba(226,234,239,0.8)'); r.addColorStop(1, 'rgba(120,132,140,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(40,50,60,0.3)'; g.lineWidth = 2; for (let x = 7; x < w; x += 12) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.strokeStyle = '#14171a'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
};
// the tail lamp (u 0 at the inner end): white, red, amber at the corner, ribbed along
const tailLamp = (g, w, h) => {
  g.fillStyle = '#8f0b0d'; g.fillRect(0, 0, w, h); g.fillStyle = '#d9d2cc'; g.fillRect(0, h * 0.5, w * 0.3, h * 0.5); g.fillStyle = '#c4650c'; g.fillRect(w * 0.62, 0, w * 0.38, h * 0.46);
  g.fillStyle = 'rgba(0,0,0,0.24)'; for (let y = 4; y < h; y += 10) g.fillRect(0, y, w, 4);
  g.fillStyle = '#1a0304'; g.fillRect(0, h * 0.47, w, 4); g.fillRect(w * 0.3, 0, 4, h); g.fillRect(w * 0.62, 0, 4, h); g.strokeStyle = '#120304'; g.lineWidth = 7; g.strokeRect(0, 0, w, h);
};
const mesh = (g, w, h) => {      // a black honeycomb
  g.fillStyle = '#050607'; g.fillRect(0, 0, w, h); g.strokeStyle = '#33383d'; g.lineWidth = 3;
  for (let x = -h; x < w; x += 15) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + h, h); g.moveTo(x + h, 0); g.lineTo(x, h); g.stroke(); }
};
const NAME = words('name', [['SIERRA', 'bold $px Arial, sans-serif', '#83888e'], ['RS', 'italic 900 $px Arial, sans-serif', '#b0161a']]);

// The whale tail: a broad blade whose trailing edge turns up and whose ends hang down; rows from side to side of one section, upper and lower skin apart
function whaleTail(z, y, hw) {
  const up = [[-0.2, 0.004], [-0.19, 0.022], [-0.1, 0.032], [0.04, 0.03], [0.14, 0.05], [0.205, 0.098]], dn = [[0.215, 0.092], [0.15, 0.026], [0.04, 0], [-0.1, -0.006], [-0.19, -0.004], [-0.2, 0.004]], P = [], I = [], n = 28;
  for (const row of [up, dn, [up[5], dn[0]]]) {
    const k = row.length, b = P.length / 3;
    for (let i = 0; i <= n; i++) {
      const u = i / n * 2 - 1, a = Math.abs(u), e = ramp((a - 0.62) / 0.38), drop = 0.15 * e * e, c = 1 - 0.28 * e * e;
      for (const [dz, dy] of row) P.push(u * hw, y + dy * (1 - 0.6 * e) - drop, z + 0.02 * e + dz * c - 0.05 * (1 - a * a));
    }
    for (let i = 0; i < n; i++) for (let j = 0; j < k - 1; j++) { const p = b + i * k + j, q = p + k; I.push(p, p + 1, q, p + 1, q + 1, q); }
  }
  // (the two ends: corners of their own, or the light runs round the edge)
  for (const s of [0, n]) { const m = up.length, b = s * m, d = (n + 1) * m + s * m, c = P.length / 3; for (let j = 0; j < 2 * m; j++) { const k = (j < m ? b + j : d + j - m) * 3; P.push(P[k], P[k + 1], P[k + 2]); }
    for (let j = 0; j < m - 1; j++) for (const t of [[c + j, c + j + 1, c + 2 * m - 2 - j], [c + j, c + 2 * m - 2 - j, c + 2 * m - 1 - j]]) I.push(...(s ? t : t.reverse())); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return fromGeo(g);
}

export const buildSierra = () => shod(classic({
  id: 'sierra',
  dims: { length: 4.46, width: 1.73, height: 1.35, wheelbase: 2.608, track: 1.49, wheelRadius: 0.305 }, fo: 0.835, noseD: 0.5,
  body: (F, R, HZ) => ({
    dzMax: 0.15, ds: 0.08,
    // (nose and tail begin as a slit behind the black line round the bumpers, so their corners stay round)
    top: [[F, 0.516], [F + 0.02, 0.524, 0.01], [F + 0.055, 0.54, 0.01], [F + 0.13, 0.665, 0.03], [F + 0.21, 0.712, 0.06], [-1.45, 0.812, 0.25], [-0.8, 0.9, 0.05], [-0.73, 0.918, 0.03],
      [0.0, 1.283, 0.18], [0.44, 1.345, 0.35], [1.0, 1.32, 0.2], [1.85, 0.974, 0.08], [2.12, 0.945, 0.05], [2.185, 0.925, 0.02], [2.225, 0.6, 0.01], [2.235, 0.545], [R - 0.03, 0.53, 0.02], [R, 0.516]],
    bottom: [[F, 0.494], [F + 0.012, 0.23, 0.02], [F + 0.05, 0.17, 0.02], [-1.55, 0.16], [1.1, 0.18, 0.1], [R - 0.45, 0.23], [R - 0.04, 0.26, 0.02], [R - 0.012, 0.29, 0.02], [R, 0.494]],
    w: [[F, 0.775], [F + 0.25, 0.81], [-HZ, 0.832], [-0.3, 0.838], [0.7, 0.838], [HZ, 0.835], [R - 0.3, 0.815], [R, 0.78]],
    yWaist: 0.56, tuck: [[F, 0.01], [F + 0.35, 0.045], [R - 0.4, 0.045], [R, 0.01]], rs: [[F, 0.012], [F + 0.4, 0.05], [R - 0.4, 0.05], [R, 0.012]], ySill: 0.16, yBelt: [[F, 0.62], [-1.5, 0.76], [-0.73, 0.865], [0.6, 0.905], [1.7, 0.94], [R, 0.9]], sh: [[F, 0.03], [0, 0.045], [R, 0.035]], th: 0.4, thc: 0.3,
    rr: [[F, 0.004], [F + 0.055, 0.007], [F + 0.13, 0.045], [-1.8, 0.07], [-0.7, 0.06], [-0.1, 0.065], [0.9, 0.07], [2.18, 0.05], [2.226, 0.007], [R, 0.004]], crown: [[F, 0.005], [F + 0.055, 0.006], [-1.6, 0.03], [-0.6, 0.03], [0.4, 0.035], [1.5, 0.03], [2.18, 0.015], [2.23, 0.006], [R, 0.005]],
    bow: [[F, 0.24], [F + 0.3, 0.17], [-1.1, 0.1], [-0.7, 0.13], [-0.03, 0], [0.9, 0], [1.6, 0.07], [R - 0.2, 0.08], [R, 0.13]], bowN: [[F, 2.5], [-0.7, 2.2], [1, 2.4], [R, 3]],
  }),
  // (the bonnet's middle stands up a little between two lines that run together towards the slot)
  shape: (raw) => { evenMiddle(raw); bulge(raw, 0.68, (x, z) => 0.01 * ramp((0.36 + 0.22 * ramp((z + 1.95) / 1.15) - Math.abs(x)) / 0.06) * ramp((-0.84 - z) / 0.12)); },
  arch: { f: 0.328, r: 0.328, y: 0.315 },
  side: [[[-0.5, 0.905], [0.62, 0.935], [0.62, 1.272], [0.25, 1.265], [0.05, 1.226]], [[0.69, 0.938], [1.5, 0.962], [1.49, 0.99], [1.14, 1.21], [1.04, 1.25], [0.69, 1.272]]], sideR: 0.02, frame: 'gloss', frameW: 0.014,
  posts: [[0.612, 0.93, 0.698, 1.276]],
  ws: [0.7, -0.67, 0.575, 0.0], rw: [0.6, 1.78, 0.53, 1.13], paneR: 0.05,
  lines: [[[-0.62, 0.2], [-0.645, 0.55], [-0.62, 0.88]], [[0.72, 0.925], [0.75, 0.6], [0.7, 0.2]], [[-0.62, 0.2], [0.7, 0.2]], [[1.32, 0.76], [1.46, 0.76], [1.46, 0.87], [1.32, 0.87], [1.32, 0.76]]],
  linesTop: [[[0.68, -1.9], [0.735, -0.78]], [[0, -0.8], [0.735, -0.75]], [[0, 1.1], [0.57, 1.09]], [[0.57, 1.09], [0.67, 1.78], [0.7, 2.16]]],
  linesRear: [[[0.74, 0.8], [0.445, 0.8]], [[0.445, 0.8], [0.445, 0.56]]],
  sideBits: [['amber', [[-0.88, 0.63], [-0.8, 0.63], [-0.8, 0.662], [-0.88, 0.662]]]],
  plate: { f: 0.47, fo: 0.016, r: 0.7, ro: 0.012, text: 'RSC-086', w: 0.42 },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // the face: the slot, the lamps, their amber corners
    pal.add(dc.front(rpoly([[-0.31, 0.575], [0.31, 0.575], [0.31, 0.64], [-0.31, 0.64]], 0.012, 3), { offset: 0.004, ...front }).pal('gloss'));
    atlas.add(dc.front(rpoly([[-0.3, 0.584], [0.3, 0.584], [0.3, 0.631], [-0.3, 0.631]], 0.008, 2), { offset: 0.007, ...front, box: [-0.3, 0.5, 0.3, 0.68] }).uvRect(CELL.grille.uv));
    pal.add(dc.front(rpoly([[0.345, 0.55], [0.72, 0.55], [0.72, 0.672], [0.345, 0.66]], 0.012, 3), { offset: 0.004, ...front }).pal('gloss').sym());
    both(dc.front(rpoly([[0.355, 0.559], [0.69, 0.559], [0.69, 0.662], [0.355, 0.651]], 0.01, 3), { offset: 0.007, ...front }).uvRect(CELL.lamp.uv));
    const lf = planLine(raw, 0.6, -HZ, -1, 0, 88, 120), a = lf.where((p) => p.x - 0.7), b = lf.where((p) => p.z - F - 0.36);
    const P = (ln, s0, s1, y0, y1, offset, n = 9, nv = 3) => skinPatch(raw, ln, { s0, s1, y0: () => y0, y1: () => y1, nu: n, nv, offset });
    pal.add(P(lf, a - 0.02, b + 0.01, 0.55, 0.672, 0.0045).pal('gloss').sym(), P(lf, a, b, 0.559, 0.663, 0.008).pal('amber').sym());
    // the three mouths, the lip, the black line round the bumpers and along the doors
    const mouth = (p, m) => { const q = dc.front(rpoly(p, 0.022, 3), { offset: 0.004, ...front }).pal('well'); pal.add(m ? q.sym() : q); };
    mouth([[-0.36, 0.2], [0.36, 0.2], [0.34, 0.405], [-0.34, 0.405]]); mouth([[0.45, 0.21], [0.7, 0.225], [0.72, 0.37], [0.44, 0.37]], true);
    atlas.add(dc.front(rpoly([[-0.34, 0.215], [0.34, 0.215], [0.325, 0.39], [-0.325, 0.39]], 0.015, 3), { offset: 0.007, ...front }).uvRect(CELL.grille.uv));
    const lip = planLine(raw, 0.24, -HZ, -1, 0, 88, 80);
    pal.add(sweep(lip, 0.15, [[-0.08, -0.022], [0.022, -0.022], [0.028, -0.008], [0.008, 0.026], [-0.02, 0.03]], { s1: lip.where((p) => p.z - (F + 0.47)), n: 18, taper: (u) => Math.min(1, (1 - u) / 0.1 + 0.25) }).pal('bumper').sym());
    for (const [y, dir, z] of [[0.505, -1, -1.72], [0.505, 1, 1.72]]) {
      const ln = planLine(raw, y - 0.04, dir * HZ, dir, 0, 88, 90), s1 = ln.where((p) => dir * (z - p.z));
      pal.add(sweep(ln, y, [[-0.01, -0.016], [0.01, -0.013], [0.012, 0], [0.01, 0.013], [-0.01, 0.016]], { s1, n: 24 }).pal('bumper').sym());
    }
    pal.add(sweep(sideLine(raw, 0.5, -HZ + 0.39, HZ - 0.39, 20), 0.505, [[-0.004, -0.018], [0.009, -0.015], [0.011, 0], [0.009, 0.015], [-0.004, 0.018]], { n: 12 }).pal('bumper').sym());
    const low = planLine(raw, 0.33, HZ, 1, 0, 88, 60);
    pal.add(sweep(low, 0.275, [[-0.08, -0.03], [0.006, -0.028], [0.01, 0], [0.006, 0.026], [-0.02, 0.03]], { s1: low.where((p) => 1.74 - p.z), n: 16 }).pal('bumper').sym());
    // arches, skirts
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.315, 0.328, { r1: 0.405, out: 0.03, a0: -12, a1: 192, n: 24 }));
    pal.add(sweep(sideLine(raw, 0.23, -HZ + 0.35, HZ - 0.35, 24), 0.19, [[-0.03, -0.05], [0.032, -0.05], [0.036, -0.02], [0.018, 0.05], [-0.012, 0.064]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) }).pal('bumper').sym());
    // the bonnet's louvres: dark panels with slats of paint
    for (const m of [1, -1]) {
      const x0 = 0.12, x1 = 0.4, z0 = -1.66, z1 = -1.3, n = 6; pal.add(dc.top(rpoly([[x0 * m, z0], [x1 * m, z0], [x1 * m, z1], [x0 * m, z1]], 0.015, 2), { offset: 0.004, minFacing: 0.2 }).pal('well'));
      for (let k = 0; k < n; k++) { const z = z0 + (z1 - z0) * (k + 0.6) / n, x = (x0 + x1) / 2 * m; paint.add(box((x1 - x0) * 0.93, 0.006, (z1 - z0) / n * 0.62, { p: [x, pr.topY(x, z) + 0.004, z], r: [-0.18, 0, 0] })); }
    }
    // mirrors, door handles
    const mx = pr.sideX(-0.4, 0.93); paint.add(blob(0.18, 0.115, 0.11, { p: [mx + 0.115, 0.97, -0.4], r: [0, 0.18, 0] }, null, 4, 5).sym()); pal.add(box(0.1, 0.035, 0.07, { p: [mx + 0.02, 0.94, -0.395] }, 'plastic').sym());
    pal.add(box(0.02, 0.034, 0.15, { p: [pr.sideX(0.58, 0.825) + 0.004, 0.825, 0.58] }, 'plastic').sym());
    // the tail: lamps round the corners, badges
    const lr = planLine(raw, 0.7, HZ, 1, 0, 88, 120), c = lr.where((p) => p.x - 0.47), d = lr.where((p) => R - 0.36 - p.z);
    pal.add(P(lr, c - 0.012, d + 0.01, 0.622, 0.782, 0.0045, 11).pal('gloss').sym()); atlas.add(P(lr, c, d, 0.632, 0.772, 0.009, 11).uvRect(CELL.tail.uv).sym());
    atlas.add(dc.rear(rect(-0.63, 0.83, -0.43, 0.885), { offset: 0.007, ...rear }).uvRect(NAME.uv(0)), dc.rear(rect(0.47, 0.825, 0.6, 0.89), { offset: 0.007, ...rear }).uvRect(NAME.uv(1)));
    // the whale tail and its post
    const g = (z) => pr.topY(0, z), z = 2.0, y = 1.205;
    paint.add(whaleTail(z, y, 0.665), slab([[1.44, g(1.44) - 0.03], [1.74, g(1.74) - 0.03], [2.02, y - 0.004], [1.86, y - 0.006]], 0, 0.1, null, 0.014));
  },
  pipes: [[-0.5, 0.235, 0.034]],
  art: { grille: mesh, lamp: headLamp, tail: tailLamp, name: NAME.art },
  paint: 0xf1f1ec, finish: { roughness: 0.32 },
}), { R: 0.305, rimR: 0.216, width: 0.215, n: 14, kind: 'mesh', pal: 'silver', lip: 'silver', deep: 0.22, thin: 0.013, stretch: 0.02, camber: 0.02 });
