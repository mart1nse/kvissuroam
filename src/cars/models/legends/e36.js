// BMW 3 series, the E36 coupe (1992 to 1999): 4.433 x 1.71 x 1.366 m (lowered 1.33), wheelbase 2.7, overhangs 0.735 and 1.0; 235/40 R17. A flat wedge with one
// sharp line along the flank, two round lamps a side behind one glass with an amber corner, two wide low kidneys, a long frameless door, the bent rear pillar.
// e36: the street one, the M nose with its square mouth, deep split five spokes, slim mirrors on two feet. e36d: the one that goes sideways, the commonest in
// Finland: bolted arches, a wing, the cooler open in the nose, a cage, odd wheels, a livery of squares that fall apart towards the tail and a made-up word.
import { classic, shod, skin, splitter, canards, diffuser, bolted, strap, bigPipe, cage, swatches, words, flanks, coreArt, blob, box, flare, sweep, planLine, sideLine, stroke, rpoly, rect, cyl, fromGeo, THREE, CELL } from './tuned.js';
import { keyed } from '../kit.js';
import { foldFlanks, skinPatch } from '../parts.js';
import { opening, floor } from './evo6.js';

const FO = 0.735, HZ0 = 1.35, F0 = -HZ0 - FO, crease = (z) => 0.7 + (z - F0) * 0.022;      // (the line along the flank)
const BOW = keyed([[F0, 0.17], [F0 + 0.3, 0.12], [-1.2, 0.09], [-0.8, 0.17], [-0.05, 0], [0.9, 0], [1.5, 0.1], [F0 + 4.233, 0.06], [F0 + 4.433, 0.1]]);
// the head lamp, from the inner end outwards round the corner: two round lenses in a dark box, then the amber winker (in the grille's wide cell)
const headLamp = (g, w, h) => {
  g.fillStyle = '#1d2226'; g.fillRect(0, 0, w, h);
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, 'rgba(225,234,240,0.6)'); f.addColorStop(0.25, 'rgba(120,132,140,0.3)'); f.addColorStop(1, 'rgba(70,80,88,0.45)'); g.fillStyle = f; g.fillRect(0, 0, w * 0.66, h);
  for (const x of [0.165, 0.475]) {
    const r = g.createRadialGradient(0, -h * 0.05, 3, 0, 0, h * 0.47); for (const [q, c] of [[0, '#ffffff'], [0.28, '#f2f6f8'], [0.4, '#8d9aa3'], [0.7, '#d3dce1'], [0.88, '#a7b3ba'], [1, '#14181b']]) r.addColorStop(q, c);
    g.save(); g.translate(w * x, h * 0.5); g.scale(0.74, 1); g.fillStyle = '#0b0d0f'; g.beginPath(); g.arc(0, 0, h * 0.5, 0, 7); g.fill(); g.fillStyle = r; g.beginPath(); g.arc(0, 0, h * 0.45, 0, 7); g.fill(); g.restore();
  }
  g.fillStyle = '#0b0c0d'; g.fillRect(w * 0.645, 0, w * 0.014, h);
  const a = g.createLinearGradient(0, 0, 0, h); a.addColorStop(0, '#f39a25'); a.addColorStop(1, '#b45a08'); g.fillStyle = a; g.fillRect(w * 0.659, 0, w * 0.341, h);
};
// the tail lamp, from the inner end outwards: the lid's half red over clear, the wing's half amber over red
const tailLamp = (g, w, h) => {
  const part = (x, y, a, b, c, d) => {
    const r = g.createLinearGradient(0, y, 0, y + b); r.addColorStop(0, d); r.addColorStop(0.4, c); r.addColorStop(1, d); g.fillStyle = r; g.fillRect(x, y, a, b);
    g.strokeStyle = 'rgba(0,0,0,0.16)'; g.lineWidth = 1; for (let q = y + 5; q < y + b; q += 6) { g.beginPath(); g.moveTo(x, q); g.lineTo(x + a, q); g.stroke(); }
  };
  g.fillStyle = '#0a0a0b'; g.fillRect(0, 0, w, h);
  const m = w * 0.43, k = 4, t = h * 0.4;
  part(k, k, m - k * 1.5, t - k, '#d21a1c', '#8a0a0c'); part(k, t + k, m - k * 1.5, h - t - k * 2, '#efeeea', '#b3b1ad');
  part(m + k * 0.8, k, w - m - k * 1.8, t - k, '#f59a1c', '#b85f08'); part(m + k * 0.8, t + k, w - m - k * 1.8, h - t - k * 2, '#d21a1c', '#8a0a0c');
};
const badge = (g, w, h) => { g.translate(w * 0.5, 0); g.scale(1.75, 1); g.translate(-w * 0.5, 0); g.font = `bold ${h * 0.9}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = '#33383c'; g.strokeText('328i', w / 2, h * 0.54); g.fillStyle = '#eceff1'; g.fillText('328i', w / 2, h * 0.54); };
const TXT = words('plate', [['LUISU', 'italic 900 $px Arial, sans-serif', '#f3f1ec'], ['36', '900 $px Arial, sans-serif', '#f3f1ec']]);
const LIV = swatches('round', ['#1a1c28', '#f3f1ec', '#36c5d6', '#d7202a']);
// the drifter's squares, 11 cm each, from the front arch to the tail (rows from the top): # dark, o pale, b blue
const FLANK = [
  '##############.##.#.b.o.#..',
  '#############b#.##.#..#.b..',
  '############.##.#..o.#..#..',
  '#############.#o.b..#..o.#.',
  '###########.##.##...#..#...',
  '############b#.#....o..b...',
];
const BONNET = ['####.###', '###b##.#', '#####.#.', '##.##o..', '###.#...', '#.#..b..', '##..#...', 'o#.#....', '#..b....'], TAIL = ['####b#.##.o.#...b', '######.#.#..b....', '###.##b.#...#.o..'];
const squares = (rows, z0, y1, q) => { const by = {}; rows.forEach((l, j) => { for (let i = 0; i < l.length;) { let k = i; while (l[k] === l[i]) k++; if (l[i] !== '.') (by[l[i]] ||= []).push(rect(z0 + i * q, y1 - (j + 1) * q, z0 + k * q, y1 - j * q)); i = k; } }); return by; };

export const e36 = (drift) => shod(classic({
  id: drift ? 'e36d' : 'e36',
  dims: { length: 4.433, width: drift ? 1.83 : 1.71, height: 1.33, wheelbase: 2.7, track: drift ? 1.56 : 1.472, wheelRadius: 0.31 }, fo: FO,
  body: (F, R, HZ) => ({
    dzMax: 0.155, ds: 0.085,
    top: [[F, 0.3], [F + 0.012, 0.485, 0.02], [F + 0.055, 0.505, 0.01], [F + 0.075, 0.512], [F + 0.125, 0.645, 0.02], [F + 0.19, 0.683, 0.05], [F + 0.7, 0.785, 0.4], [-0.95, 0.865, 0.2], [-0.8, 0.885, 0.03], [-0.12, 1.258, 0.14],
      [0.3, 1.327, 0.4], [0.9, 1.268, 0.22], [1.53, 0.963, 0.1], [1.7, 0.952, 0.1], [R - 0.12, 0.938, 0.05], [R - 0.07, 0.925, 0.012], [R - 0.05, 0.625, 0], [R - 0.012, 0.605, 0.02], [R, 0.36]],
    bottom: [[F, 0.3], [F + 0.008, 0.18, 0.02], [F + 0.03, 0.143, 0.02], [-1.7, 0.15], [1.1, 0.165, 0.1], [R - 0.45, 0.215], [R - 0.05, 0.26, 0.03], [R, 0.36]],
    w: [[F, 0.79], [F + 0.25, 0.82], [-HZ, 0.838], [-0.4, 0.845], [0.7, 0.847], [HZ, 0.842], [R - 0.3, 0.825], [R, 0.795]],
    yWaist: (z) => crease(z + (z < 0 ? BOW(z) : -BOW(z))), tuck: 0.05, ySill: 0.15, yBelt: [[F, 0.74], [-1.6, 0.79], [-0.8, 0.86], [0.6, 0.905], [1.5, 0.935], [R, 0.95]], sh: [[F, 0.02], [0, 0.03], [R, 0.025]],
    ledge: 0.014, th: 0.42, thc: 0.4,
    rs: [[F, 0.01], [F + 0.08, 0.018], [F + 0.35, 0.05], [R - 0.35, 0.05], [R - 0.08, 0.018], [R, 0.01]],
    rr: [[F, 0.02], [-1.8, 0.04], [-0.8, 0.035], [-0.45, 0.05], [-0.1, 0.08], [0.9, 0.09], [1.5, 0.05], [R, 0.03]], crown: [[F, 0.01], [-1.7, 0.024], [-0.8, 0.026], [0.4, 0.04], [1.4, 0.03], [R, 0.012]],
    bow: BOW, bowN: [[F, 3], [-0.8, 2.2], [1, 2.4], [R, 3.4]],
  }),
  shape: (raw, { bulge, F, R }) => {
    foldFlanks(raw, crease, 0.012, 0.1, 0.2, F + 0.12, R + 0.1);
    // (the bonnet's raised middle, from the kidneys out towards the screen's corners)
    bulge(raw, 0.6, (x, z) => { if (z > -0.84 || z < F + 0.14) return 0; const w = 0.25 + (z - F) * 0.2, u = (w - Math.abs(x)) / 0.2 + 0.5, e = Math.min(1, (z - F - 0.14) / 0.2, (-0.84 - z) / 0.1);
      return 0.013 * e * (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)); });
  },
  arch: { f: 0.335, r: 0.335, y: 0.322 },
  side: [[[-0.6, 0.882], [0.6, 0.92], [0.6, 1.234], [0.2, 1.242], [-0.04, 1.212]], [[0.645, 0.921], [1.08, 0.935], [1.17, 0.975], [1.02, 1.112], [0.9, 1.19], [0.8, 1.222], [0.645, 1.232]]], frame: 'gloss', frameW: 0.013, sideR: 0.03,
  posts: [[0.592, 0.918, 0.653, 1.236]],
  ws: [0.7, -0.755, 0.57, -0.13], rw: [0.6, 1.5, 0.535, 0.95],
  lines: [[[-0.7, 0.2], [-0.735, 0.55], [-0.7, 0.86]], [[0.665, 0.905], [0.69, 0.6], [0.62, 0.2]]],
  linesTop: [[[0.67, F0 + 0.28], [0.735, -0.83]], [[0, -0.83], [0.735, -0.79]], [[0.6, 1.585], [0.6, 2.275]], [[0, 1.57], [0.6, 1.585]]],
  linesRear: [[[0.6, 0.66], [0.6, 0.93]], [[0, 0.642], [0.6, 0.642]]],
  handles: [[0.5, 0.795]], handlePal: 'gloss',
  plate: drift ? { f: null, r: null } : { f: 0.452, fo: 0.016, r: 0.722, ro: 0.014, text: 'EMC-036', w: 0.46 },
  extra: (ctx) => {
    const { paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr } = ctx, front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    floor(ctx, 0.165, 0.95);
    // the nose: the mouth with the cooler in it, a duct a side, the shut line under the lamps
    const top = drift ? 0.44 : 0.385;
    opening(ctx, rpoly([[-0.42, 0.18], [0.42, 0.18], [0.37, top], [-0.37, top]], 0.025, 3), 0.05, { uv: CELL.lamp.uv });
    for (const m of [1, -1]) opening(ctx, rpoly([[0.5 * m, 0.19], [0.668 * m, 0.202], [0.668 * m, 0.365], [0.455 * m, 0.365]], 0.02, 2), 0.03);
    // the lamps, one skin from beside the kidneys round the corner
    const ln = planLine(raw, 0.575, -HZ, -1, 0, 88, 100), a0 = ln.where((p) => p.x - 0.235), a1 = ln.where((p) => p.z - F - 0.37);
    const lamp = (o, d, nu) => skinPatch(raw, ln, { s0: a0 - d, s1: a1 + d, y0: (u) => 0.518 + 0.012 * u - d, y1: (u) => 0.642 + 0.012 * u - 0.02 * Math.max(0, u - 0.7) + d, nu, nv: 3, offset: o });
    pal.add(lamp(0.003, 0.008, 22).pal('gloss').sym()); both(lamp(0.007, 0, 22).uvRect(CELL.grille.uv));
    // the kidneys
    for (const [o, d, c] of [[0.004, 0.012, 'chrome'], [0.007, 0, 'well']]) pal.add(dc.front(rpoly([[0.016 - d * 0.6, 0.535 - d], [0.185 + d, 0.535 - d], [0.195 + d, 0.632 + d], [0.016 - d * 0.6, 0.632 + d]], 0.022, 3), { offset: o, ...front }).pal(c).sym());
    for (let i = 0; i < 9; i++) pal.add(dc.front(rect(0.03 + i * 0.0185, 0.54, 0.036 + i * 0.0185, 0.626), { offset: 0.01, ...front }).pal('steel').sym());
    pal.add(splitter(raw, { y: 0.135, HZ, z1: F + 0.5, out: drift ? 0.08 : 0.03, t: drift ? 0.008 : 0.014, pal: drift ? 'satinblack' : 'gloss' }));
    // arches: bolted on for the drifter, rolled for the street
    for (const z of [-HZ, HZ]) {
      if (drift) { const b = bolted(pr, z, 0.322, 0.34, { r1: 0.425, out: z < 0 ? 0.055 : 0.065, n: 20, screws: 8 }); paint.add(b.arch); pal.add(b.screws); } else paint.add(flare(pr, z, 0.322, 0.335, { r1: 0.375, out: 0.01, a0: -12, a1: 192, n: 22 }));
    }
    const skirt = sweep(sideLine(raw, 0.22, -HZ + 0.33, HZ - 0.33, 24), 0.185, [[-0.03, -0.05], [0.022, -0.05], [0.028, -0.02], [0.012, 0.05], [-0.012, 0.062]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) });
    if (drift) pal.add(skirt.pal('satinblack').sym()); else paint.add(skirt.sym());
    // the mirrors on their black corners: slim, two feet each
    pal.add(dc.side([[-0.62, 0.875], [-0.46, 0.88], [-0.36, 0.98]], { offset: 0.0062 }).pal('gloss').sym());
    const mx = pr.sideX(-0.5, 0.9); paint.add(blob(0.2, 0.1, 0.11, { p: [mx + 0.145, 0.972, -0.5], r: [0, 0.2, 0.06] }, null, 3.4, 6).sym());
    for (const y of [0.945, 0.975]) pal.add(box(0.13, 0.012, 0.045, { p: [mx + 0.04, y, -0.495], r: [0, 0, 0.06] }, 'gloss').sym());
    // the tail lamps round the corners, the strip over the plate, the bumper
    const lr = planLine(raw, 0.75, HZ, 1, 0, 88, 100), b0 = lr.where((p) => p.x - 0.37), b1 = lr.where((p) => R - 0.07 - 0.19 - p.z);
    const tl = (o, d) => skinPatch(raw, lr, { s0: b0 - d, s1: b1 + d, y0: () => 0.655 - d, y1: () => 0.808 + d, nu: 20, nv: 3, offset: o });
    pal.add(tl(0.003, 0.007).pal('gloss').sym()); both(tl(0.007, 0).uvRect(CELL.tail.uv));
    // the cut under the tail, the badge, the pipe
    pal.add(dc.rear(rpoly([[-0.46, 0.2], [0.46, 0.2], [0.4, 0.32], [-0.4, 0.32]], 0.02, 3), { offset: 0.004, ...rear }).pal('well'));
    atlas.add(dc.rear(rect(0.38, 0.842, 0.55, 0.888), { offset: 0.007, ...rear }).uvRect(CELL.name.uv));
    pal.add(bigPipe(-0.5, 0.225, R, { r: drift ? 0.055 : 0.046 }));
    // the boot's edge: a thin lip, or a tail of a hand's height
    const rows = [], [up, back, fore] = drift ? [0.15, 0.06, 0.26] : [0.03, 0.006, 0.09];
    for (let i = -14; i <= 14; i++) {
      const u = Math.abs(i) / 14, x = i / 14 * (drift ? 0.735 : 0.7), e = u === 1 ? 0 : 1 - 0.55 * u ** 5, z = pr.rearZ(x, 0.9), y = pr.topY(x, z - 0.05), h = up * e, b = back * e;
      rows.push([[x, pr.topY(x, z - fore) + 0.001, z - fore], [x, y + h * 0.3, z - fore * 0.45], [x, y + h * 0.72, z - fore * 0.08], [x, y + h, z + b], [x, y + h - 0.012 * e, z + b + 0.008 * e], [x, y - 0.03, z + 0.002]]);
    }
    paint.add(skin(rows));
    if (!drift) {      // the dark strip along bumpers and doors
      const strip = [[-0.01, -0.02], [0.008, -0.02], [0.013, -0.012], [0.013, 0.012], [0.008, 0.02], [-0.01, 0.02]], y = 0.452;
      const sf = planLine(raw, y, -HZ, -1, 0, 88, 90), sr = planLine(raw, y, HZ, 1, 0, 88, 90), end = (u) => Math.min(1, 0.3 + Math.min(u, 1 - u) / 0.02);
      pal.add(sweep(sf, y, strip, { s0: sf.where((p) => p.x - 0.27), s1: sf.where((p) => p.z + HZ + 0.335), n: 18 }).pal('plastic').sym());
      pal.add(sweep(sr, y, strip, { s1: sr.where((p) => HZ + 0.335 - p.z), n: 24 }).pal('plastic').sym());
      for (const [a, b] of [[-0.985, -0.735], [-0.712, 0.652], [0.675, 0.985]]) pal.add(sweep(sideLine(raw, y, a, b, 8), y, strip, { n: 8, taper: end }).pal('plastic').sym());
      return;
    }
    pal.add(canards(pr, { z: F + 0.32, y: [0.3, 0.4], w: 0.06 }), diffuser(R, { y: 0.2, w: 0.5 }));
    pal.add(cage(dc, { side: [[[-0.3, 0.9], [0.24, 1.2]], [[0.18, 0.91], [0.5, 1.21]], [[0.7, 0.93], [0.98, 1.1]]], top: [[[-0.5, 1.42], [0.42, 1.02]], [[0.5, 1.42], [-0.42, 1.02]]] }));
    atlas.add(strap(-0.5, 0.29, F + 0.02, -1, LIV.uv(3)), strap(0.42, 0.33, R, 1, LIV.uv(3)));
    // the livery: squares that hold together over the door and fall apart towards the tail, the same up the bonnet; the word on the door, the number on the glass
    const KEY = { '#': 0, o: 1, b: 2 }, side = squares(FLANK, -0.92, 0.862, 0.11), lid = squares(BONNET, -0.4, -0.885, 0.1), tail = squares(TAIL, -0.72, 0.575, 0.085);
    for (const k in side) { const g = dc.side(side[k], { offset: 0.0028, filter: (v) => v[0] > 0.72 }); atlas.add(g.clone().uvRect(LIV.uv(KEY[k])), g.mirrored().uvRect(LIV.uv(KEY[k]))); }
    for (const k in lid) atlas.add(dc.top(lid[k], { offset: 0.003, minFacing: 0.3 }).uvRect(LIV.uv(KEY[k])));
    for (const k in tail) atlas.add(dc.rear(tail[k], { offset: 0.003, ...rear }).uvRect(LIV.uv(KEY[k])));
    flanks(atlas, dc.side(rect(-0.74, 0.47, 0.36, 0.705), { offset: 0.005 }), TXT.uv(0));
    flanks(atlas, dc.side(rect(0.7, 0.955, 0.98, 1.11), { offset: 0.008 }), TXT.uv(1));
    const band = (z0, z1, x0, x1, o) => dc.top([[-x0, z0], [x0, z0], [x1, z1], [-x1, z1]], { offset: o, minFacing: 0.12 }), [u0, v0, u1, v1] = TXT.uv(0);
    atlas.add(band(-0.335, -0.135, 0.605, 0.568, 0.007).uvRect(LIV.uv(0)), dc.top(rect(-0.26, -0.31, 0.26, -0.165), { offset: 0.0085, minFacing: 0.12 }).uvRect([u1, v0, u0, v1]));
    for (const m of [1, -1]) pal.add(cyl(0.022, 0.022, 0.008, 12, { p: [0.5 * m, pr.topY(0.5, F + 0.36) + 0.004, F + 0.36] }, 'steel'));
  },
  art: { grille: headLamp, lamp: coreArt(11), tail: tailLamp, name: badge, round: drift ? LIV.art : null, plate: drift ? TXT.art : null },
  paint: drift ? 0xef5a1e : 0xe3ab12, finish: { metalness: drift ? 0.05 : 0.1, roughness: 0.32 },
}), drift ? { R: 0.31, rimR: 0.23, width: 0.265, n: 8, kind: 'star', pal: 'caliperyellow', lip: 'polished', deep: 0.42, thin: 0.03, camber: 0.03 }
  : { R: 0.31, rimR: 0.226, width: 0.235, n: 5, kind: 'split', pal: 'silver', deep: 0.42, thin: 0.03, camber: 0.05, stretch: 0.12 },
drift ? { width: 0.235, n: 6, kind: 'spoke', pal: 'whitealloy', lip: 'whitealloy', deep: 0.2, camber: 0.11, steer: -0.38, caliper: 'limegreen' } : { width: 0.215, deep: 0.3 });
export const buildE36 = () => e36(false);
export const buildE36D = () => e36(true);
