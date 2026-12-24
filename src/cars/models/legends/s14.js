// Nissan 200SX, the S14 (1994 to 2000, here the later face with its narrow angry lamps): 4.52 x 1.73 x 1.295 m, wheelbase 2.525. The drifters' own car in
// Finland: rear drive, a turbo four, a long boot. s14 as it goes on the street, low on deep five-spokes; s14d as it goes sideways: bolted arches, a wing on
// feet, the cooler open in the nose, a cage, wheels turned and leaning, a livery of made-up colours.
import { classic, shod, gtWing, splitter, canards, diffuser, bolted, strap, bigPipe, cage, swatches, words, flanks, coreArt, wing, slab, blob, box, flare, sweep, planLine, sideLine, stroke, rpoly, rect, CELL } from './tuned.js';

const headLamp = (g, w, h) => {      // (u 0 at the inner end) two lenses in a dark box, an amber corner
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#d5dde2'); f.addColorStop(1, '#6d7880'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(16,19,23,0.72)'; g.fillRect(0, h * 0.1, w * 0.8, h * 0.8);
  for (const [x, k] of [[0.2, 0.34], [0.55, 0.42]]) {
    const r = g.createRadialGradient(w * x, h * 0.46, 2, w * x, h * 0.5, h * k); r.addColorStop(0, '#ffffff'); r.addColorStop(0.55, '#c3d0d8'); r.addColorStop(1, '#39434b');
    g.save(); g.translate(w * x, 0); g.scale(0.5, 1); g.translate(-w * x, 0); g.fillStyle = r; g.beginPath(); g.arc(w * x, h * 0.5, h * k, 0, 7); g.fill(); g.restore();
  }
  g.fillStyle = '#c86f14'; g.fillRect(w * 0.84, 0, w * 0.16, h);
};
const tailLamp = (g, w, h) => {      // (u 0 at the inner end) red with a smoked band and its two round lights
  g.fillStyle = '#7c0709'; g.fillRect(0, 0, w, h); g.fillStyle = '#a30d0f'; g.fillRect(0, h * 0.08, w, h * 0.36); g.fillStyle = '#3b0506'; g.fillRect(0, h * 0.47, w, h * 0.06);
  g.fillStyle = '#e6b9a5'; g.fillRect(w * 0.03, h * 0.58, w * 0.24, h * 0.32); g.fillStyle = '#c05a10'; g.fillRect(w * 0.3, h * 0.58, w * 0.22, h * 0.32);
  g.strokeStyle = '#1a0203'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
};
const LIV = swatches('round', ['#ff5fa8', '#5fe9ee', '#f3f1ec', '#23233a', '#d7202a', '#f2b632', '#8d6fd1', '#0d0e12']);
const TXT = words('name', [['SIVU', 'italic 900 $px Arial, sans-serif', '#f3f1ec'], ['14', 'italic 900 $px Arial, sans-serif', '#23233a', '#f3f1ec'], ['SX', 'italic bold $px Arial, sans-serif', '#d8dcdf']]);

export const s14 = (drift) => shod(classic({
  id: drift ? 's14d' : 's14',
  dims: { length: 4.52, width: drift ? 1.84 : 1.73, height: 1.26, wheelbase: 2.525, track: drift ? 1.58 : 1.5, wheelRadius: 0.312 }, fo: 0.945,
  body: (F, R, HZ) => ({
    dzMax: 0.15, ds: 0.075,
    top: [[F, 0.2], [F + 0.01, 0.5, 0.02], [F + 0.05, 0.6, 0.05], [F + 0.16, 0.665, 0.06], [F + 0.6, 0.765, 0.3], [-0.98, 0.862, 0.2], [-0.62, 0.9, 0.03], [0.12, 1.215, 0.16], [0.5, 1.262, 0.35], [0.95, 1.235, 0.2], [1.5, 0.975, 0.12],
      [1.62, 0.945, 0.06], [R - 0.12, 0.925, 0.03], [R - 0.055, 0.905, 0.02], [R - 0.012, 0.62, 0.03], [R, 0.33]],
    bottom: [[F, 0.2], [F + 0.02, 0.155], [F + 0.07, 0.14], [-1.6, 0.15], [1.1, 0.17, 0.1], [R - 0.45, 0.23], [R - 0.05, 0.28], [R, 0.33]],
    w: [[F, 0.76], [F + 0.25, 0.815], [-HZ, 0.84], [-0.4, 0.835], [0.6, 0.84], [HZ, 0.85], [R - 0.35, 0.83], [R, 0.785]],
    yWaist: 0.55, tuck: 0.04, ySill: 0.15, yBelt: [[F, 0.6], [-1.6, 0.76], [-0.62, 0.86], [0.6, 0.9], [1.5, 0.925], [R, 0.9]], sh: [[F, 0.03], [0, 0.045], [R, 0.035]], th: 0.42, thc: 0.35,
    rr: [[F, 0.04], [-1.8, 0.07], [-0.7, 0.06], [-0.1, 0.09], [0.9, 0.1], [1.6, 0.06], [R, 0.05]], crown: [[F, 0.01], [-1.7, 0.035], [-0.6, 0.035], [0.4, 0.04], [1.4, 0.035], [R, 0.015]],
    bow: [[F, 0.24], [F + 0.3, 0.16], [-1.1, 0.1], [-0.6, 0.15], [0.02, 0], [0.9, 0], [1.5, 0.1], [R - 0.2, 0.09], [R, 0.13]], bowN: [[F, 2.6], [-0.6, 2.2], [1, 2.3], [R, 2.8]],
  }),
  arch: { f: 0.34, r: 0.34, y: 0.325 },
  side: [[[-0.36, 0.905], [0.62, 0.93], [0.62, 1.195], [0.26, 1.195], [0.04, 1.14]], [[0.67, 0.932], [1.24, 0.945], [1.02, 1.12], [0.86, 1.178], [0.67, 1.193]]], frame: 'gloss', frameW: 0.014,
  posts: [[0.612, 0.93, 0.678, 1.195]],
  ws: [0.71, -0.57, 0.57, 0.1], rw: [0.6, 1.47, 0.53, 1.0],
  lines: [[[-0.5, 0.2], [-0.53, 0.55], [-0.5, 0.87]], [[0.73, 0.915], [0.75, 0.6], [0.69, 0.2]], [[-2.02, 0.545], [-1.58, 0.545]], [[1.6, 0.59], [2.2, 0.59]], [[1.36, 0.74], [1.5, 0.74], [1.5, 0.85], [1.36, 0.85], [1.36, 0.74]]],
  linesTop: [[[0.66, F0() + 0.32], [0.735, -0.7]], [[0, -0.7], [0.735, -0.66]], [[0.64, 1.63], [0.68, 2.2]], [[0, 1.6], [0.64, 1.63]]],
  handles: [[0.56, 0.79]], handlePal: 'gloss',
  heads: [{ poly: [[0.3, 0.555], [0.7, 0.575], [0.755, 0.67], [0.42, 0.625], [0.3, 0.59]], round: 0.012 }],
  plate: drift ? { f: null, r: null } : { f: 0.4, fo: 0.012, r: 0.505, ro: 0.012, text: 'SXS-014', w: 0.42 },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // the nose: a slim slot between the lamps, the wide mouth with the cooler in it, a duct a side
    pal.add(dc.front(rpoly([[-0.27, 0.565], [0.27, 0.565], [0.25, 0.6], [-0.25, 0.6]], 0.01, 3), { offset: 0.005, ...front }).pal('gloss'));
    pal.add(dc.front(rpoly([[-0.56, 0.185], [0.56, 0.185], [0.5, drift ? 0.44 : 0.36], [-0.5, drift ? 0.44 : 0.36]], 0.04, 3), { offset: 0.004, ...front }).pal('well'));
    atlas.add(dc.front(rpoly([[-0.42, 0.205], [0.42, 0.205], [0.42, drift ? 0.42 : 0.34], [-0.42, drift ? 0.42 : 0.34]], 0.015, 3), { offset: 0.007, ...front }).uvRect(CELL.grille.uv));
    pal.add(dc.front(rpoly([[0.6, 0.23], [0.735, 0.25], [0.745, 0.37], [0.61, 0.36]], 0.025, 3), { offset: 0.004, ...front }).pal('well').sym());
    if (!drift) pal.add(dc.front(rpoly([[0.55, 0.43], [0.74, 0.44], [0.75, 0.475], [0.56, 0.468]], 0.01, 3), { offset: 0.006, ...front }).pal('amber').sym());
    pal.add(splitter(raw, { y: 0.128, HZ, z1: F + 0.52, out: drift ? 0.085 : 0.035, t: drift ? 0.008 : 0.016, pal: drift ? 'satinblack' : 'gloss' }));
    // arches: bolted on for the drifter, rolled for the street
    for (const z of [-HZ, HZ]) {
      if (drift) { const b = bolted(pr, z, 0.325, 0.345, { r1: 0.43, out: z < 0 ? 0.06 : 0.07 }); paint.add(b.arch); pal.add(b.screws); } else paint.add(flare(pr, z, 0.325, 0.34, { r1: 0.385, out: 0.014, a0: -12, a1: 192, n: 22 }));
    }
    const skirt = sweep(sideLine(raw, 0.22, -HZ + 0.36, HZ - 0.36, 24), 0.18, [[-0.03, -0.05], [0.03, -0.05], [0.034, -0.02], [0.016, 0.05], [-0.012, 0.062]], { n: 14, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) });
    if (drift) pal.add(skirt.pal('satinblack').sym()); else paint.add(skirt.sym());
    // mirrors
    const mx = pr.sideX(-0.36, 0.95); paint.add(blob(0.19, 0.11, 0.1, { p: [mx + 0.13, 0.985, -0.36], r: [0, 0.18, 0] }, null, 4, 5).sym()); pal.add(box(0.12, 0.03, 0.06, { p: [mx + 0.02, 0.945, -0.355] }, 'gloss').sym());
    // the tail: the wide lamps with the panel between them
    pal.add(dc.rear(rpoly([[0, 0.665], [0.74, 0.665], [0.74, 0.83], [0, 0.83]], 0.02, 3), { offset: 0.004, ...rear }).pal('gloss').sym());
    both(dc.rear(rpoly([[0.33, 0.675], [0.735, 0.675], [0.735, 0.82], [0.33, 0.82]], 0.02, 3), { offset: 0.007, ...rear }).uvRect(CELL.tail.uv));
    pal.add(dc.rear(stroke([[0, 0.585], [0.76, 0.585]], 0.007), { offset: 0.0045, ...rear }).pal('line').sym());
    atlas.add(dc.rear(rect(-0.3, 0.72, -0.16, 0.775), { offset: 0.007, ...rear }).uvRect(TXT.uv(2)));
    pal.add(bigPipe(0.5, 0.235, R, { r: drift ? 0.055 : 0.045 }));
    const yb = pr.topY(0.4, R - 0.3);
    if (!drift) { paint.add(slab([[R - 0.26, yb - 0.02], [R - 0.06, yb - 0.03], [R - 0.03, yb + 0.06], [R - 0.06, yb + 0.065]], 0, 1.3, null, 0.008)); return; }
    pal.add(gtWing({ w: 1.56, z: R - 0.12, y: yb + 0.27, foot: yb, feet: 0.38, slat: true }), canards(pr, { z: F + 0.33, y: [0.33, 0.44] }), diffuser(R, { y: 0.205, w: 0.5 }));
    pal.add(cage(dc, { side: [[[-0.18, 0.92], [0.3, 1.17]], [[0.2, 0.93], [0.5, 1.18]], [[0.74, 0.94], [1.0, 1.1]]], top: [[[-0.5, 1.38], [0.42, 1.06]], [[0.5, 1.38], [-0.42, 1.06]]] }));
    atlas.add(strap(-0.46, 0.27, F + 0.02, -1, LIV.uv(4)), strap(0.4, 0.33, R + 0.0, 1, LIV.uv(4)));
    // the livery: slanting bands from the front wheel up over the door, a dark rear, a word along the sill, the number on the door, a band over the bonnet
    const band = (z0, z1, lean, uv, y0 = 0.17, y1 = 0.89) => { const g = dc.side([[z0, y0], [z1, y0], [z1 + lean, y1], [z0 + lean, y1]], { offset: 0.0028 }); atlas.add(g.clone().uvRect(uv)); atlas.add(g.mirrored().uvRect(uv)); };
    band(-0.86, -0.56, 0.42, LIV.uv(0)); band(-0.5, -0.38, 0.42, LIV.uv(1)); band(-0.32, -0.28, 0.42, LIV.uv(2)); band(0.62, 1.68, 0.42, LIV.uv(3)); band(0.5, 0.56, 0.42, LIV.uv(0));
    flanks(atlas, dc.side(rect(1.14, 0.755, 1.84, 0.875), { offset: 0.005 }), TXT.uv(0));
    flanks(atlas, dc.side(rect(0.14, 0.52, 0.5, 0.76), { offset: 0.005 }), TXT.uv(1));
    for (const [a, b, i] of [[0.2, 0.36, 0], [0.4, 0.46, 1]]) atlas.add(dc.top([[a, F + 0.24], [b, F + 0.24], [b + 0.1, -0.74], [a + 0.1, -0.74]], { offset: 0.003, minFacing: 0.3 }).uvRect(LIV.uv(i)));
    for (const x of [0.3, -0.3]) pal.add(dc.top(rpoly([[x - 0.16, -1.25], [x + 0.16, -1.25], [x + 0.13, -1.05], [x - 0.13, -1.05]], 0.02, 2), { offset: 0.0045, minFacing: 0.3 }).pal('well'));
  },
  art: { grille: coreArt(), lamp: headLamp, tail: tailLamp, round: LIV.art, name: TXT.art },
  paint: drift ? 0xf3f1ec : 0x5a3f86, finish: { metalness: drift ? 0.05 : 0.55, roughness: 0.32 },
}), drift ? { R: 0.312, rimR: 0.228, width: 0.265, n: 6, kind: 'spoke', pal: 'whitealloy', lip: 'whitealloy', deep: 0.4, thin: 0.027, camber: 0.03 } : { R: 0.312, rimR: 0.226, width: 0.235, n: 5, kind: 'split', pal: 'silver', deep: 0.42, thin: 0.03, camber: 0.05, stretch: 0.12 },
drift ? { width: 0.235, deep: 0.2, camber: 0.1, steer: -0.36, caliper: 'limegreen' } : { width: 0.215, deep: 0.3 });
function F0() { return -2.525 / 2 - 0.945; }
export const buildS14 = () => s14(false);
export const buildS14D = () => s14(true);
