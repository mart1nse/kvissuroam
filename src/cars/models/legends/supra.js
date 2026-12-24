// Toyota Supra, the A80 (1993 to 2002): 4.515 x 1.81 x 1.275 m, wheelbase 2.55. A long low round nose with a teardrop lamp a side, swelling haunches, a short
// cabin far back under one long glass, a duct behind the door, four round lamps a side in a dark oval and the tall hoop of a wing standing on the rear
// corners. Here as one goes on the street: a little lower, the big cooler in the mouth, deep six-spokes, one fat pipe.
import { classic, shod, splitter, bigPipe, coreArt, blob, box, flare, sweep, sideLine, stroke, rpoly, rect, grow, fromGeo, CELL, THREE } from './tuned.js';
import { smooth } from '../kit.js';

// the haunches: the flank goes out by A round each wheel, much more behind, and comes back over half a metre
const swell = (raw, HZ) => {
  const P = raw.p, N = raw.n, e = 0.004, one = (z, y, zc, A, r0, r1, k) => A * smooth((r1 - Math.hypot((z - zc) * k, y - 0.4)) / (r1 - r0));
  const d = (z, y) => one(z, y, -HZ, 0.026, 0.3, 0.62, 0.85) + one(z, y, HZ + 0.02, 0.05, 0.3, 0.7, 0.8);
  for (let i = 0; i < P.length; i += 3) {
    const x = P[i], y = P[i + 1], z = P[i + 2], q = d(z, y) * smooth((Math.abs(x) - 0.55) / 0.2);
    if (q <= 0) continue;
    const s = Math.sign(x), dy = (d(z, y + e) - d(z, y - e)) / (2 * e), dz = (d(z + e, y) - d(z - e, y)) / (2 * e), k = Math.abs(N[i]);
    P[i] = x + s * q; N[i + 1] -= dy * k; N[i + 2] -= dz * k;
    const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l;
  }
};
// the hoop: a flat section along a path over the boot, its feet on the rear corners. pts: [x, y, z of its middle, chord, thickness] from the middle outwards
const hoop = (pts, n = 14, m = 10) => {
  const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal'), rows = [], P = [], I = [], v = new THREE.Vector3(), g = new THREE.BufferGeometry();
  const key = (t, k) => { const q = t * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(q)); return pts[i][k] + (pts[i + 1][k] - pts[i][k]) * (q - i); };
  for (let i = -n; i <= n; i++) {
    const t = Math.abs(i) / n, s = i < 0 ? -1 : 1, d = c.getTangent(t), l = Math.hypot(d.x, d.y) || 1; c.getPoint(t, v);
    for (let k = 0; k < m; k++) {
      const a = k * Math.PI * 2 / m, u = Math.cos(a), w = Math.sin(a) * (1 + 0.35 * u), h = key(t, 4) / 2 * w, z = v.z - u * key(t, 3) / 2, rise = -u * key(t, 3) * 0.05 * (1 - t);
      P.push(s * (v.x - d.y / l * h), v.y + d.x / l * h + rise, z);
    }
    rows.push(i);
  }
  for (let i = 0; i < 2 * n; i++) for (let k = 0; k < m; k++) { const a = i * m + k, b = i * m + (k + 1) % m; I.push(a, a + m, b, b, a + m, b + m); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  return fromGeo(g);
};
const lens = (g, x, y, r, mid = '#c3d0d8') => {
  const c = g.createRadialGradient(x - r * 0.15, y - r * 0.2, r * 0.05, x, y, r); c.addColorStop(0, '#ffffff'); c.addColorStop(0.5, mid); c.addColorStop(0.86, '#4a565f'); c.addColorStop(1, '#0e1114');
  g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
};
const headLamp = (g, w, h) => {      // (u 0 at the inner end) three round lenses in one glass, the outer the biggest
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#aeb9c0'); f.addColorStop(1, '#59636b'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(14,17,21,0.6)'; g.fillRect(0, 0, w, h);
  const at = (u, v, r, c) => { g.save(); g.translate((u + 0.215) / 0.505 * w, (0.165 - v) / 0.26 * h); g.scale(w / 0.505, h / 0.26); g.scale(0.001, 0.001); lens(g, 0, 0, r * 1000, c); g.restore(); };      // (metres on the glass)
  at(-0.125, -0.022, 0.054); at(0.005, 0.0, 0.062); at(0.142, 0.075, 0.048, '#d9a35c');
};
const tailLamp = (g, w, h) => {      // (u 0 at the inner end) four round lamps in a dark oval: the inner one clear
  g.fillStyle = '#0c0809'; g.fillRect(0, 0, w, h);
  const ring = (x, r, a, b) => { const c = (q, k) => { g.fillStyle = k; g.beginPath(); g.arc(x, h / 2, q, 0, 7); g.fill(); }; c(r, '#2b0304'); c(r * 0.93, a); c(r * 0.62, '#3d0405'); c(r * 0.55, b); };
  ring(w * 0.12, h * 0.33, '#c9ccd0', '#f1f2f2'); ring(w * 0.345, h * 0.42, '#a90d0f', '#d2201b'); ring(w * 0.6, h * 0.42, '#a90d0f', '#d2201b'); ring(w * 0.855, h * 0.42, '#a90d0f', '#d2201b');
};
const badge = (g, w, h) => { g.fillStyle = '#26282c'; g.font = `italic bold ${h * 0.9}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SUPRA', w / 2, h * 0.54, w * 0.96); };

export const buildSupra = () => shod(classic({
  id: 'supra',
  dims: { length: 4.515, width: 1.81, height: 1.24, wheelbase: 2.55, track: 1.55, wheelRadius: 0.32 }, fo: 0.94,
  body: (F, R, HZ) => ({
    dzMax: 0.14, ds: 0.07,
    top: [[F, 0.195], [F + 0.012, 0.44, 0.06], [F + 0.075, 0.565, 0.09], [F + 0.27, 0.65, 0.16], [F + 0.7, 0.75, 0.3], [-0.95, 0.838, 0.2], [-0.52, 0.878, 0.04], [0.18, 1.185, 0.2], [0.52, 1.24, 0.3], [0.98, 1.195, 0.3], [1.7, 0.945, 0.25],
      [R - 0.3, 0.868, 0.12], [R - 0.1, 0.862, 0.03], [R - 0.065, 0.83, 0.02], [R - 0.035, 0.63, 0.03], [R, 0.58, 0.03], [R + 0.0005, 0.33]],
    bottom: [[F, 0.195], [F + 0.02, 0.16], [F + 0.08, 0.15], [-1.6, 0.15], [1.1, 0.165, 0.1], [R - 0.45, 0.22], [R - 0.06, 0.27], [R + 0.0005, 0.33]],
    w: [[F, 0.74], [F + 0.22, 0.81], [F + 0.55, 0.85], [-HZ, 0.868], [-0.4, 0.862], [0.5, 0.85], [HZ, 0.855], [R - 0.35, 0.845], [R, 0.76]],
    yWaist: 0.52, tuck: 0.05, ySill: 0.15, yBelt: [[F, 0.56], [-1.7, 0.7], [-1.0, 0.8], [-0.5, 0.85], [0.6, 0.888], [1.3, 0.918], [1.6, 0.9], [R, 0.83]], sh: [[F, 0.05], [-1, 0.07], [0.3, 0.055], [1.3, 0.08], [R, 0.06]], th: 0.46, thc: 0.45,
    rr: [[F, 0.06], [-1.8, 0.1], [-0.7, 0.07], [-0.1, 0.075], [0.9, 0.08], [1.6, 0.09], [R, 0.06]], crown: [[F, 0.015], [-1.7, 0.04], [-0.6, 0.045], [0.4, 0.055], [1.4, 0.055], [R, 0.02]],
    bow: [[F, 0.4], [F + 0.3, 0.3], [-1.3, 0.14], [-0.6, 0.2], [0.05, 0], [1.0, 0], [1.6, 0.13], [R - 0.2, 0.14], [R, 0.21]], bowN: [[F, 2.3], [-0.6, 2.1], [1, 2.2], [R, 2.7]],
  }),
  shape: (raw, { bulge, HZ, F }) => {
    // the wings stand over the bonnet in two long crests, the bonnet has a low dome
    bulge(raw, 0.5, (x, z) => { const a = Math.abs(x), k = smooth((z - F - 0.25) / 0.5) * smooth((-0.45 - z) / 0.4); return k * (0.022 * Math.exp(-(((a - 0.66) / 0.1) ** 2)) + 0.008 * Math.exp(-((a / 0.3) ** 4))); });
    swell(raw, HZ);
  },
  noseD: 0.8, tailD: 0.6,
  arch: { f: 0.345, r: 0.35, y: 0.33 },
  side: [[[-0.3, 0.885], [0.62, 0.915], [0.62, 1.15], [0.38, 1.148], [0.12, 1.07]], [[0.67, 0.917], [1.3, 0.945], [1.13, 1.035], [0.92, 1.105], [0.67, 1.148]]], frame: 'gloss', frameW: 0.014,
  posts: [[0.612, 0.915, 0.678, 1.136]],
  ws: [0.69, -0.47, 0.52, 0.17], rw: [0.6, 1.72, 0.5, 0.98],
  lines: [[[-0.44, 0.2], [-0.47, 0.55], [-0.42, 0.87]], [[0.77, 0.9], [0.775, 0.66], [0.72, 0.2]], [[-1.86, 0.575], [-1.62, 0.5]], [[1.63, 0.6], [2.2, 0.605]]],
  linesTop: [[[0.56, F0() + 0.42], [0.7, -0.62]], [[0, -0.6], [0.7, -0.54]]],
  handles: [[0.64, 0.79]], handlePal: 'gloss',
  plate: { f: 0.45, fo: 0.012, r: 0.46, ro: 0.012, text: 'SUP-080', w: 0.4 },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    // a patch seen from the way (a: degrees outwards from straight ahead, up: how far down it looks) of the corner it lies on, in metres round (x, y) of the nose
    const from = (x, y, a, up) => {
      const c = Math.cos(a * Math.PI / 180), n = Math.sin(a * Math.PI / 180), p = Math.cos(up * Math.PI / 180), q = Math.sin(up * Math.PI / 180);
      return dc.any({ u: [c, 0, n], v: [-n * q, p, c * q], out: [n * p, q, -c * p], origin: [x, y, pr.frontZ(x, y)] });
    };
    const lamp = from(0.57, 0.61, 32, 34), leaf = rpoly([[-0.215, -0.03], [-0.12, -0.095], [0.03, -0.08], [0.17, 0], [0.29, 0.12], [0.28, 0.165], [0.18, 0.145], [0.03, 0.085], [-0.14, 0.05], [-0.205, 0.02]], 0.035, 4);
    pal.add(lamp(grow(leaf, 0.01), { offset: 0.004, ...ff }).pal('gloss').sym()); both(lamp(leaf, { offset: 0.007, ...ff }).uvRect(CELL.lamp.uv));
    // the mouth, wide and oval, with the cooler in it; an intake a side with its lamp
    pal.add(dc.front(rpoly([[-0.4, 0.2], [0.4, 0.2], [0.44, 0.3], [0.36, 0.395], [-0.36, 0.395], [-0.44, 0.3]], 0.07, 4), { offset: 0.004, ...front }).pal('well'));
    atlas.add(dc.front(rpoly([[-0.36, 0.215], [0.36, 0.215], [0.36, 0.375], [-0.36, 0.375]], 0.02, 3), { offset: 0.007, ...front }).uvRect(CELL.tail.uv));
    const duct = from(0.63, 0.32, 36, 0);
    pal.add(duct(rpoly([[-0.13, -0.09], [0.13, -0.085], [0.19, 0.01], [0.17, 0.085], [-0.02, 0.085], [-0.13, 0.05]], 0.045, 4), { offset: 0.004, ...ff }).pal('well').sym());
    pal.add(duct(rpoly([[0.03, 0.012], [0.165, 0.018], [0.155, 0.068], [0.0, 0.066]], 0.018, 3), { offset: 0.007, ...ff }).pal('amber').sym());
    pal.add(splitter(raw, { y: 0.15, at: 0.26, HZ, z1: F + 0.58, out: 0.03, t: 0.014, pal: 'gloss' }));
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.33, z < 0 ? 0.345 : 0.35, { r1: 0.385, out: 0.008, a0: -12, a1: 192, n: 22 }));
    paint.add(sweep(sideLine(raw, 0.22, -HZ + 0.37, HZ - 0.37, 24), 0.185, [[-0.03, -0.05], [0.018, -0.05], [0.022, -0.02], [0.012, 0.05], [-0.012, 0.062]], { n: 16, taper: (u) => Math.min(1, Math.min(u, 1 - u) / 0.08) }).sym());
    // the duct behind the door
    pal.add(dc.side(rpoly([[0.765, 0.3], [0.87, 0.33], [0.862, 0.5], [0.81, 0.66], [0.79, 0.655]], 0.02, 3), { offset: 0.004 }).pal('well').sym());
    const mx = pr.sideX(-0.24, 0.9);
    paint.add(blob(0.2, 0.115, 0.12, { p: [mx + 0.13, 0.965, -0.24], r: [0, 0.2, 0] }, null, 3.4, 6).sym());
    pal.add(box(0.12, 0.03, 0.07, { p: [mx + 0.02, 0.92, -0.235] }, 'gloss').sym());
    // the tail: the dark ovals with their four lamps, the badge between them, the shut line of the hatch, the bumper's edge
    const c = Math.cos(0.42), n = Math.sin(0.42), tail = dc.any({ u: [c, 0, -n], v: [0, 1, 0], out: [n, 0, c], origin: [0.5, 0.7275, pr.rearZ(0.5, 0.7275)] }), oval = (x, y) => rpoly([[-x, -y], [x, -y], [x, y], [-x, y]], 0.07, 6);
    pal.add(tail(oval(0.283, 0.08), { offset: 0.004, ...rear }).pal('gloss').sym()); both(tail(oval(0.272, 0.0725), { offset: 0.007, ...rear }).uvRect(CELL.grille.uv));
    atlas.add(dc.rear(rect(-0.13, 0.7, 0.13, 0.75), { offset: 0.006, ...rear }).uvRect(CELL.name.uv));
    pal.add(dc.rear(stroke([[0, 0.605], [0.8, 0.605]], 0.007), { offset: 0.0045, ...rear }).pal('line').sym());
    pal.add(dc.rear(rpoly([[-0.4, 0.255], [0.4, 0.255], [0.36, 0.32], [-0.36, 0.32]], 0.02, 3), { offset: 0.004, ...rear }).pal('satinblack'));
    pal.add(bigPipe(0.5, 0.24, R, { r: 0.055 }));
    // the hoop
    const z = R - 0.27, yf = pr.topY(0.7, z) - 0.05;
    paint.add(hoop([[0, 1.165, z + 0.07, 0.2, 0.03], [0.35, 1.158, z + 0.07, 0.2, 0.03], [0.6, 1.14, z + 0.07, 0.2, 0.032], [0.685, 1.11, z + 0.065, 0.205, 0.034], [0.715, 1.03, z + 0.045, 0.22, 0.036], [0.72, 0.94, z + 0.015, 0.25, 0.04], [0.715, yf, z - 0.015, 0.3, 0.05]]));
  },
  art: { grille: tailLamp, lamp: headLamp, tail: coreArt(9), name: badge },
  paint: 0xd4500f, finish: { metalness: 0.35, roughness: 0.32 },
}), { R: 0.32, rimR: 0.236, width: 0.25, n: 6, kind: 'spoke', pal: 'bronze', lip: 'polished', deep: 0.4, thin: 0.028, camber: 0.04, stretch: 0.06, disc: true }, { width: 0.225, deep: 0.28 });
function F0() { return -2.55 / 2 - 0.94; }
