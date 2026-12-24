// Nissan Skyline GT-R, the R32 (BNR32, 1989 to 1994): 4.545 x 1.755 x 1.34 m, wheelbase 2.615, a two door coupe on swollen arches, four round
// lamps behind and a wing in the body's own colour on two feet. Stands a little lower than it left the works, on six bronze spokes.
import { classic, flare, slab, wing, blob, box, sweep, planLine, sideLine, stroke, rpoly, rect, CELL } from './classic.js';
import { smooth } from '../kit.js';

// the swollen arches: the flank goes out by A round each wheel and comes back over some 20 cm
const swell = (raw, HZ) => {
  const P = raw.p, N = raw.n, e = 0.004, one = (z, y, zc, A, r0, r1) => A * smooth((r1 - Math.hypot((z - zc) * 0.84, y - 0.32)) / (r1 - r0));
  const d = (z, y) => one(z, y, -HZ, 0.03, 0.36, 0.62) + one(z, y, HZ, 0.038, 0.36, 0.67);
  for (let i = 0; i < P.length; i += 3) {
    const x = P[i], y = P[i + 1], z = P[i + 2], q = d(z, y) * smooth((Math.abs(x) - 0.6) / 0.12);
    if (q <= 0) continue;
    const s = Math.sign(x), dy = (d(z, y + e) - d(z, y - e)) / (2 * e), dz = (d(z + e, y) - d(z - e, y)) / (2 * e), k = Math.abs(N[i]);
    P[i] = x + s * q; N[i + 1] -= dy * k; N[i + 2] -= dz * k;
    const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l;
  }
};
// the shell's middle line takes the light as the corners beside it do (it is made in halves, and a sharp edge showed a notch there)
const evenMiddle = (raw) => {
  const P = raw.p, N = raw.n, key = (i) => `${P[i + 1].toFixed(4)}|${P[i + 2].toFixed(4)}`, near = new Map();
  const mid = (i) => Math.abs(P[i]) < 1e-5;
  for (let t = 0; t < P.length; t += 9) for (let k = 0; k < 9; k += 3) if (mid(t + k)) for (let m = 0; m < 9; m += 3) {
    const a = t + k, b = t + m, d = Math.hypot(P[a + 1] - P[b + 1], P[a + 2] - P[b + 2]), was = near.get(key(a));
    if (!mid(b) && d < 0.02 && (!was || d < was.d)) near.set(key(a), { d, y: N[b + 1], z: N[b + 2] });
  }
  for (let i = 0; i < P.length; i += 3) { const q = mid(i) && near.get(key(i)), l = q && Math.hypot(q.y, q.z); if (l) { N[i] = 0; N[i + 1] = q.y / l; N[i + 2] = q.z / l; } }
};
// a round red lamp: rings in the glass round a middle of its own
const ringLamp = (mid) => (g, w, h) => {
  const c = (r, f) => { g.fillStyle = f; g.beginPath(); g.arc(w / 2, h / 2, w / 2 * r, 0, 7); g.fill(); };
  g.fillStyle = '#0c0506'; g.fillRect(0, 0, w, h);
  c(1, '#1c0204'); c(0.93, '#7d0709'); c(0.8, '#9c0c0d'); c(0.6, '#3d0304'); c(0.54, mid); c(0.18, '#ffffff33');
};
// the slim head lamp: a round lens in a dark box, clear glass at its outer end (u 0 is the inner end)
const headLamp = (g, w, h) => {
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#dfe6ea'); f.addColorStop(0.5, '#9fabb3'); f.addColorStop(1, '#6d7880'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(20,24,28,0.55)'; g.fillRect(w * 0.06, h * 0.12, w * 0.42, h * 0.76);
  const r = g.createRadialGradient(w * 0.26, h * 0.42, 2, w * 0.27, h * 0.5, h * 0.36); r.addColorStop(0, '#ffffff'); r.addColorStop(0.5, '#c3d0d8'); r.addColorStop(1, '#4a565f');
  g.save(); g.translate(w * 0.27, 0); g.scale(0.42, 1); g.translate(-w * 0.27, 0); g.fillStyle = r; g.beginPath(); g.arc(w * 0.27, h * 0.5, h * 0.36, 0, 7); g.fill(); g.restore();
  g.strokeStyle = 'rgba(40,50,60,0.3)'; g.lineWidth = 2; for (let x = w * 0.54; x < w; x += 9) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.strokeStyle = 'rgba(10,12,14,0.85)'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
};
// two badges side by side in the name's place: SKYLINE | GT-R
const badges = (g, w, h) => {
  g.fillStyle = '#d8dcdf'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `bold ${h * 0.5}px Arial, sans-serif`; g.fillText('SKYLINE', w * 0.27, h / 2, w * 0.5);
  g.font = `italic bold ${h * 0.86}px Arial, sans-serif`; g.fillText('GT-R', w * 0.78, h * 0.53, w * 0.42);
};
const NAME = (u0, u1) => { const [a, b, c, d] = CELL.name.uv; return [a + (c - a) * u0, b, a + (c - a) * u1, d]; };

export const buildR32 = () => classic({
  id: 'r32',
  dims: { length: 4.545, width: 1.755, height: 1.33, wheelbase: 2.615, track: 1.5, wheelRadius: 0.32 }, fo: 0.9,
  body: (F, R, HZ) => ({
    dzMax: 0.145, ds: 0.11,
    top: [[F, 0.2], [F + 0.012, 0.57, 0.02], [F + 0.04, 0.61], [F + 0.058, 0.712, 0.012], [F + 0.12, 0.748, 0.05], [F + 0.55, 0.835, 0.2], [-1.05, 0.903, 0.2], [-0.6, 0.94, 0.03], [0.08, 1.275, 0.16],
      [0.42, 1.328, 0.3], [0.96, 1.285, 0.2], [1.52, 0.995, 0.1], [R - 0.3, 0.978, 0.1], [R - 0.07, 0.968, 0.025], [R - 0.05, 0.635], [R - 0.01, 0.61, 0.02], [R, 0.33]],
    bottom: [[F, 0.2], [F + 0.02, 0.16], [F + 0.06, 0.15], [-1.7, 0.16], [1.0, 0.18, 0.1], [R - 0.5, 0.24], [R - 0.05, 0.285], [R, 0.33]],
    w: [[F, 0.79], [F + 0.25, 0.825], [-HZ, 0.842], [-0.5, 0.838], [0.6, 0.838], [HZ, 0.842], [R - 0.3, 0.825], [R, 0.795]],
    yWaist: 0.56, tuck: 0.035, ySill: 0.16, yBelt: [[F, 0.68], [-1.9, 0.745], [-1.2, 0.85], [-0.6, 0.91], [0.6, 0.945], [1.5, 0.96], [R, 0.94]], sh: [[F, 0.02], [-1.3, 0.04], [0, 0.045], [R, 0.03]], th: 0.38, thc: 0.3,
    rr: [[F, 0.03], [-1.8, 0.05], [-0.7, 0.05], [-0.2, 0.07], [0.9, 0.08], [1.5, 0.05], [R, 0.04]], crown: [[F, 0.01], [-1.7, 0.03], [-0.7, 0.03], [0.3, 0.035], [1.3, 0.03], [R, 0.015]],
    bow: [[F, 0.2], [F + 0.3, 0.12], [-1.2, 0.08], [-0.6, 0.13], [-0.04, 0], [0.9, 0], [1.5, 0.08], [R - 0.2, 0.06], [R, 0.1]], bowN: [[F, 2.8], [-0.6, 2.2], [1, 2.4], [R, 3]],
  }),
  shape: (raw, { HZ }) => { evenMiddle(raw); swell(raw, HZ); },
  arch: { f: 0.345, r: 0.345, y: 0.335 },
  side: [[[-0.36, 0.935], [0.6, 0.962], [0.6, 1.245], [0.24, 1.25], [0.0, 1.195]], [[0.65, 0.963], [1.2, 0.978], [0.96, 1.19], [0.84, 1.23], [0.65, 1.245]]], frame: 'gloss', frameW: 0.016,
  posts: [[0.592, 0.962, 0.658, 1.245]],
  ws: [0.7, -0.585, 0.58, 0.05], rw: [0.61, 1.47, 0.54, 1.01],
  lines: [[[-0.56, 0.24], [-0.585, 0.55], [-0.56, 0.9]], [[0.7, 0.945], [0.72, 0.6], [0.66, 0.24]],
    [[-2.05, 0.605], [-1.53, 0.605]], [[1.53, 0.615], [2.2, 0.615]],
    [[1.28, 0.79], [1.42, 0.79], [1.42, 0.9], [1.28, 0.9], [1.28, 0.79]]],
  linesTop: [[[0.7, -2.0], [0.72, -0.72]], [[0, -0.73], [0.72, -0.69]], [[0.64, 1.56], [0.68, 2.25]], [[0, 1.54], [0.64, 1.56]]],
  sideBits: [['amber', [[-0.84, 0.66], [-0.76, 0.66], [-0.76, 0.69], [-0.84, 0.69]]]],
  handles: [[0.54, 0.81]], handlePal: 'gloss',
  grille: { poly: [[-0.335, 0.632], [0.335, 0.632], [0.335, 0.69], [-0.335, 0.69]] },
  heads: [{ poly: [[0.365, 0.63], [0.735, 0.625], [0.775, 0.712], [0.365, 0.698]], round: 0.01 }],
  plate: { f: 0.475, fo: 0.01, r: 0.5, ro: 0.012, text: 'GTR-032', w: 0.42 }, pipes: [[0.52, 0.245, 0.042]], pipePal: 'chrome',
  wheel: { style: 'spoke', n: 6, rimR: 0.222, width: 0.235, pal: 'bronze', cap: 'darkalloy', dish: 0.42, big: 0.32, lip: 'bronze' },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // the front bumper: the wide opening with the cooler behind it, a duct a side, winkers, the lip
    pal.add(dc.front(rpoly([[-0.44, 0.2], [0.44, 0.2], [0.48, 0.42], [-0.48, 0.42]], 0.03, 3), { offset: 0.004, ...front }).pal('well'));
    atlas.add(dc.front(rpoly([[-0.4, 0.215], [0.4, 0.215], [0.42, 0.37], [-0.42, 0.37]], 0.02, 3), { offset: 0.006, ...front }).uvRect(CELL.grille.uv));
    pal.add(dc.front(rpoly([[0.53, 0.21], [0.69, 0.225], [0.71, 0.385], [0.55, 0.385]], 0.025, 3), { offset: 0.004, ...front }).pal('well').sym());
    pal.add(dc.front(rpoly([[0.56, 0.455], [0.765, 0.455], [0.775, 0.525], [0.565, 0.525]], 0.012, 3), { offset: 0.006, ...front }).pal('amber').sym());
    pal.add(dc.front(stroke([[0, 0.608], [0.78, 0.608]], 0.007), { offset: 0.0045, ...front }).pal('line').sym());
    atlas.add(dc.front(rect(-0.3, 0.641, -0.19, 0.682), { offset: 0.009, ...front }).uvRect(NAME(0.56, 1)));
    const lip = planLine(raw, 0.19, -HZ, -1, 0, 88, 90), le = lip.where((p) => p.z + 1.7);
    paint.add(sweep(lip, 0.165, [[-0.03, -0.03], [0.035, -0.03], [0.04, -0.012], [0.012, 0.03], [-0.02, 0.035]], { s1: le, n: 20, taper: (u) => Math.min(1, (1 - u) / 0.1 + 0.2) }).sym());
    // a rolled edge round each arch, skirts between the wheels
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.335, 0.345, { r1: 0.385, out: 0.009, a0: -14, a1: 194, n: 22 }));
    paint.add(sweep(sideLine(raw, 0.24, -HZ + 0.36, HZ - 0.36, 24), 0.2, [[-0.03, -0.05], [0.018, -0.05], [0.022, -0.02], [0.014, 0.05], [-0.012, 0.062]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) }).sym());
    // the mirrors on their black corners
    pal.add(dc.side([[-0.52, 0.93], [-0.36, 0.935], [-0.1, 1.15], [-0.17, 1.15]], { offset: 0.0045 }).pal('gloss').sym());
    const mx = pr.sideX(-0.38, 0.97);
    paint.add(blob(0.2, 0.115, 0.1, { p: [mx + 0.13, 1.0, -0.38], r: [0, 0.18, 0] }, null, 4, 5).sym()); pal.add(box(0.12, 0.035, 0.07, { p: [mx + 0.02, 0.965, -0.375] }, 'gloss').sym());
    pal.add(box(0.16, 0.08, 0.004, { p: [mx + 0.128, 1.0, -0.33], r: [0, 0.18, 0] }, 'chrome').sym());
    // the tail: four round lamps, the badges, the wing on its two feet
    for (const [x, c] of [[0.655, CELL.round], [0.475, CELL.tail]]) {
      const circle = (q) => Array.from({ length: 22 }, (_, i) => [x + q * Math.cos(i * Math.PI / 11), 0.79 + q * Math.sin(i * Math.PI / 11)]);
      pal.add(dc.rear(circle(0.086), { offset: 0.004, minFacing: 0.02, ...fr }).pal('gloss').sym()); both(dc.rear(circle(0.076), { offset: 0.007, minFacing: 0.02, ...fr }).uvRect(c.uv));
    }
    atlas.add(dc.rear(rect(-0.33, 0.7, -0.13, 0.735), { offset: 0.007, ...fr }).uvRect(NAME(0, 0.54))); atlas.add(dc.rear(rect(0.16, 0.7, 0.33, 0.75), { offset: 0.007, ...fr }).uvRect(NAME(0.56, 1)));
    pal.add(dc.rear(stroke([[0, 0.622], [0.8, 0.622]], 0.007), { offset: 0.0045, minFacing: -0.2, ...fr }).pal('line').sym());
    const yb = pr.topY(0.6, R - 0.2);
    paint.add(slab([[R - 0.4, yb - 0.03], [R - 0.1, yb - 0.03], [R - 0.065, yb + 0.142], [R - 0.25, yb + 0.127]], 0.64, 0.05, null, 0.01).sym());
    paint.add(wing({ w: 1.36, z: R - 0.155, y: yb + 0.137, chord: 0.22, t: 0.036, tilt: 0.09 }));
    pal.add(box(0.34, 0.02, 0.012, { p: [0, yb + 0.153, R - 0.047] }, 'reflector'));
  },
  art: { grille: (g, w, h) => { g.fillStyle = '#15171a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 12; i++) { g.fillStyle = i % 2 ? '#6b7076' : '#2b2e32'; g.fillRect(0, h * i / 12, w, h / 14); } },
    lamp: headLamp, round: ringLamp('#b01512'), tail: ringLamp('#b98a62'), name: badges },
  paint: 0x3a3e44, finish: { metalness: 0.6, roughness: 0.34 },
});
