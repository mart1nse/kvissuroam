// Honda Civic, the EG6 (three door hatch, 1991 to 1995): 4.07 x 1.695 x 1.35 m, wheelbase 2.57. A very low bonnet and waist under a lot of glass, a smooth nose
// with no grille but a slim slot, slim lamps with amber corners, a tailgate in two halves. Here as the street car of the years round 2000: low on white
// eight-spokes, the bonnet dark as carbon, a little lip on the roof, a red strap in the nose and one big round pipe.
import { classic, shod, splitter, strap, bigPipe, swatches, words, blob, box, tube, flare, sweep, sideLine, stroke, rpoly, rect, grow, fromGeo, CELL, THREE } from './tuned.js';

const headLamp = (g, w, h) => {      // (u 0 at the inner end) one wide lens over its reflector, fine ribs in the glass
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#f2f5f7'); f.addColorStop(0.5, '#a9b4bb'); f.addColorStop(1, '#5d686f'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w * 0.55, h * 0.45, 3, w * 0.55, h * 0.5, h * 0.55); r.addColorStop(0, '#ffffff'); r.addColorStop(0.5, '#d3dce1'); r.addColorStop(1, 'rgba(80,92,100,0)');
  g.fillStyle = r; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(40,50,60,0.3)'; g.lineWidth = 2; for (let x = 10; x < w; x += 12) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
};
const tailLamp = (g, w, h) => {      // (u 0 at the inner end) amber along the top, red under it, the clear one inside
  g.fillStyle = '#8c0a0b'; g.fillRect(0, 0, w, h); g.fillStyle = '#b81412'; g.fillRect(0, h * 0.5, w, h * 0.42);
  g.fillStyle = '#cf6a12'; g.fillRect(w * 0.26, h * 0.06, w * 0.74, h * 0.3); g.fillStyle = '#e8e4dc'; g.fillRect(0, h * 0.06, w * 0.25, h * 0.3);
  g.fillStyle = '#260203'; g.fillRect(0, h * 0.37, w, h * 0.05); g.fillRect(w * 0.25, 0, w * 0.014, h * 0.4);
};
// the lip on the roof's rear edge: it lies on the roof wherever that is, a hand's breadth out over the glass
const lip = (pr, n = 12) => {
  const g = new THREE.BufferGeometry(), P = [], I = [], m = 5;
  for (let i = 0; i <= n; i++) {
    const x = 0.53 * (2 * i / n - 1), e = Math.min(1, 0.6 + (1 - Math.abs(2 * i / n - 1)) / 0.3), a = pr.topY(x, 1.17), b = pr.topY(x, 1.3), y = b + 0.004;
    for (const [z, h] of [[1.17, a - 0.002], [1.29, y + 0.014], [1.31 + 0.12 * e, y + 0.012], [1.305 + 0.12 * e, y - 0.004], [1.28, b - 0.01]]) P.push(x, h, z);
  }
  for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) { const a = i * m + k, b = i * m + (k + 1) % m; I.push(a, b, a + m, b, b + m, a + m); }
  for (const [o, d] of [[0, 0], [n * m, 1]]) for (let k = 1; k < m - 1; k++) I.push(o, d ? o + k : o + k + 1, d ? o + k + 1 : o + k);
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals();
  return fromGeo(f);
};
const COL = swatches('round', ['#d11f25', '#c21a20', '#e9e6df', '#1a1b1e']);
const TXT = words('name', [['CIVIC', 'italic bold $px Arial, sans-serif', '#26282c'], ['1.6', 'italic bold $px Arial, sans-serif', '#26282c']]);

export const buildCivic = () => shod(classic({
  id: 'civic',
  dims: { length: 4.07, width: 1.695, height: 1.3, wheelbase: 2.57, track: 1.47, wheelRadius: 0.292 }, fo: 0.79,
  body: (F, R, HZ) => ({
    dzMax: 0.14, ds: 0.07,
    top: [[F, 0.185], [F + 0.012, 0.47, 0.04], [F + 0.05, 0.575, 0.05], [F + 0.13, 0.64, 0.07], [F + 0.55, 0.755, 0.25], [-1.1, 0.822, 0.2], [-0.8, 0.862, 0.04], [-0.02, 1.215, 0.18], [0.35, 1.292, 0.3], [0.85, 1.29, 0.3], [1.3, 1.235, 0.07],
      [1.74, 0.89, 0.06], [R - 0.13, 0.858, 0.03], [R - 0.1, 0.585, 0.02], [R - 0.03, 0.56, 0.03], [R, 0.48, 0.04], [R + 0.0005, 0.3]],
    bottom: [[F, 0.185], [F + 0.02, 0.158], [F + 0.07, 0.145], [-1.6, 0.15], [1.1, 0.17, 0.1], [R - 0.4, 0.22], [R - 0.05, 0.26], [R + 0.0005, 0.3]],
    w: [[F, 0.72], [F + 0.2, 0.785], [-HZ, 0.828], [-0.4, 0.835], [0.6, 0.838], [HZ, 0.835], [R - 0.3, 0.815], [R, 0.765]],
    yWaist: 0.55, tuck: 0.045, ySill: 0.15, yBelt: [[F, 0.58], [-1.7, 0.7], [-0.8, 0.805], [0.5, 0.832], [1.6, 0.85], [R, 0.83]], sh: [[F, 0.03], [-0.8, 0.045], [1, 0.045], [R, 0.035]], th: 0.36, thc: 0.28,
    rr: [[F, 0.05], [-1.7, 0.07], [-0.8, 0.05], [-0.1, 0.07], [0.9, 0.08], [1.4, 0.06], [R, 0.04]], crown: [[F, 0.01], [-1.6, 0.03], [-0.7, 0.03], [0.3, 0.035], [1.3, 0.03], [R, 0.015]],
    bow: [[F, 0.27], [F + 0.3, 0.18], [-1.2, 0.11], [-0.8, 0.16], [-0.1, 0], [0.9, 0], [1.35, 0.06], [1.75, 0.08], [R, 0.13]], bowN: [[F, 2.4], [-0.6, 2.2], [1, 2.4], [R, 3]],
  }),
  noseD: 0.8, tailD: 0.6,
  arch: { f: 0.312, r: 0.31, y: 0.305 },
  over: [['satinblack', 'top', [[-0.69, -0.795], [0.69, -0.795], [0.6, F0() + 0.36], [0.42, F0() + 0.185], [0.2, F0() + 0.105], [0, F0() + 0.085], [-0.2, F0() + 0.105], [-0.42, F0() + 0.185], [-0.6, F0() + 0.36]], { minFacing: 0.3 }]],
  side: [[[-0.62, 0.845], [0.5, 0.868], [0.5, 1.196], [0.18, 1.192], [-0.13, 1.108]], [[0.555, 0.869], [1.42, 0.888], [1.2, 1.15], [0.96, 1.19], [0.555, 1.196]]], frame: 'gloss', frameW: 0.014,
  posts: [[0.492, 0.868, 0.563, 1.183]],
  ws: [0.71, -0.75, 0.57, -0.05], rw: [0.62, 1.7, 0.54, 1.345],
  lines: [[[-0.68, 0.2], [-0.705, 0.36], [-0.71, 0.55], [-0.69, 0.83]], [[0.6, 0.86], [0.61, 0.6], [0.6, 0.38], [0.575, 0.2]], [[-1.9, 0.5], [-1.6, 0.5]], [[1.6, 0.575], [1.95, 0.575]], [[1.5, 0.7], [1.62, 0.7], [1.62, 0.8], [1.5, 0.8], [1.5, 0.7]]],
  linesTop: [[[0.6, F0() + 0.36], [0.68, -0.79]]],
  handles: [[0.43, 0.745]], handlePal: 'gloss',
  plate: { f: 0.42, fo: 0.012, r: 0.71, ro: 0.012, text: 'CVC-096', w: 0.42 },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // a patch laid on a corner of the nose or the tail, seen from a degrees outwards, in metres round (x, y)
    const corner = (x, y, a, dir) => { const c = Math.cos(a * Math.PI / 180), n = Math.sin(a * Math.PI / 180); return dc.any({ u: [c, 0, -dir * n], v: [0, 1, 0], out: [n, 0, dir * c], origin: [x, y, dir < 0 ? pr.frontZ(x, y) : pr.rearZ(x, y)] }); };
    // the face: slim lamps, their amber corners, the slot and the red plate between them, the low mouth, a round lamp a side
    const eye = corner(0.52, 0.6, 24, -1), glass = rpoly([[-0.215, -0.028], [-0.17, -0.043], [0.165, -0.043], [0.165, 0.042], [-0.08, 0.036], [-0.205, 0.012]], 0.02, 3), side = rpoly([[0.178, -0.043], [0.3, -0.03], [0.355, 0.03], [0.178, 0.042]], 0.012, 3);
    for (const p of [glass, side]) pal.add(eye(grow(p, 0.006), { offset: 0.004, ...ff }).pal('gloss').sym());
    both(eye(glass, { offset: 0.007, ...ff }).uvRect(CELL.lamp.uv)); pal.add(eye(side, { offset: 0.007, ...ff }).pal('amber').sym());
    pal.add(dc.front(rpoly([[-0.29, 0.555], [0.29, 0.555], [0.29, 0.58], [-0.29, 0.58]], 0.01, 3), { offset: 0.005, ...front }).pal('gloss'));
    atlas.add(dc.front(rpoly([[-0.045, 0.592], [0.045, 0.592], [0.05, 0.638], [-0.05, 0.638]], 0.008, 2), { offset: 0.006, ...front }).uvRect(COL.uv(1)));
    pal.add(dc.front(rpoly([[-0.028, 0.609], [0.028, 0.609], [0.028, 0.62], [-0.028, 0.62]], 0.004, 2), { offset: 0.008, ...front }).pal('silver'));
    pal.add(dc.front(rpoly([[-0.4, 0.205], [0.4, 0.205], [0.37, 0.335], [-0.37, 0.335]], 0.03, 3), { offset: 0.004, ...front }).pal('well'));
    atlas.add(dc.front(rpoly([[-0.36, 0.215], [0.36, 0.215], [0.345, 0.32], [-0.345, 0.32]], 0.015, 3), { offset: 0.006, ...front }).uvRect(CELL.grille.uv));
    const duct = corner(0.58, 0.27, 26, -1); pal.add(duct(rpoly([[-0.1, -0.06], [0.1, -0.055], [0.12, 0.055], [-0.1, 0.055]], 0.025, 3), { offset: 0.004, ...ff }).pal('well').sym());
    pal.add(splitter(raw, { y: 0.145, at: 0.26, HZ, z1: F + 0.47, out: 0.03, t: 0.014, pal: 'satinblack' }));
    atlas.add(strap(-0.3, 0.27, F + 0.03, -1, COL.uv(0)));
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.305, 0.31, { r1: 0.348, out: 0.012, a0: -12, a1: 192, n: 22 }));
    paint.add(sweep(sideLine(raw, 0.21, -HZ + 0.34, HZ - 0.34, 24), 0.18, [[-0.03, -0.04], [0.018, -0.04], [0.022, -0.015], [0.012, 0.045], [-0.012, 0.055]], { n: 16, taper: (u) => Math.min(1, Math.min(u, 1 - u) / 0.08) }).sym());
    const mx = pr.sideX(-0.52, 0.87);
    paint.add(blob(0.19, 0.115, 0.11, { p: [mx + 0.12, 0.93, -0.52], r: [0, 0.16, 0] }, null, 4, 6).sym());
    pal.add(box(0.12, 0.03, 0.07, { p: [mx + 0.02, 0.88, -0.515] }, 'gloss').sym());
    // the tail: the slim wide lamps, the split between the two halves, the bumper's edge, names, the lip on the roof, the pipe
    const back = corner(0.58, 0.745, 14, 1), lens = rpoly([[-0.2, -0.06], [0.235, -0.06], [0.235, 0.06], [-0.2, 0.06]], 0.016, 3);
    pal.add(back(grow(lens, 0.006), { offset: 0.004, ...fr }).pal('gloss').sym()); both(back(lens, { offset: 0.007, ...fr }).uvRect(CELL.tail.uv));
    pal.add(dc.rear(stroke([[0, 0.858], [0.72, 0.858]], 0.008), { offset: 0.0045, ...rear }).pal('line').sym());
    pal.add(dc.rear(stroke([[0, 0.585], [0.79, 0.578]], 0.008), { offset: 0.0045, ...rear }).pal('line').sym());
    atlas.add(dc.rear(rect(-0.335, 0.79, -0.215, 0.825), { offset: 0.006, ...rear }).uvRect(TXT.uv(0)));
    atlas.add(dc.rear(rect(0.27, 0.79, 0.33, 0.825), { offset: 0.006, ...rear }).uvRect(TXT.uv(1)));
    pal.add(dc.rear(rpoly([[-0.5, 0.235], [0.56, 0.235], [0.5, 0.3], [-0.44, 0.3]], 0.02, 3), { offset: 0.004, ...rear }).pal('satinblack'));
    pal.add(dc.rear(rpoly([[0.5, 0.345], [0.68, 0.345], [0.68, 0.375], [0.5, 0.375]], 0.008, 2), { offset: 0.006, ...rear }).pal('reflector').sym());
    paint.add(lip(pr));
    pal.add(bigPipe(0.42, 0.225, R, { r: 0.052, l: 0.3 }));
    pal.add(tube([[0.02, 0.905, 1.745], [0.2, 0.94, 1.7], [0.4, 0.955, 1.672]], 0.007, null, 'plastic', 4));
  },
  art: { grille: (g, w, h) => { g.fillStyle = '#0c0d0e'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2d31'; for (let i = 0; i < 6; i++) g.fillRect(0, h * (i + 0.3) / 6, w, h * 0.06); for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 3, h); },
    lamp: headLamp, tail: tailLamp, round: COL.art, name: TXT.art },
  paint: 0xf2b90f, finish: { metalness: 0.02, roughness: 0.34 },
}), { R: 0.292, rimR: 0.206, width: 0.205, n: 8, kind: 'spoke', pal: 'whitealloy', lip: 'whitealloy', deep: 0.3, thin: 0.017, camber: 0.04, nuts: 4, stretch: 0.02 }, { deep: 0.24 });
function F0() { return -2.57 / 2 - 0.79; }
