// Volkswagen Beetle of the middle 1960s ("Kupla", the bubble, to the Finns): 4.07 x 1.54 x 1.5 m, wheelbase 2.4. A narrow domed hull with four
// round wings of their own bolted to it, running boards between them, lamps lying back in the front wings' ends.
import { classic, Soup, blob, box, cyl, tube, sweep, stroke, rpoly, fromGeo, CELL, THREE } from './classic.js';
import { keyed, fillet, smooth } from '../kit.js';
import { polyline, pushTri } from '../parts.js';

const HZ0 = 1.2, RW = 0.325, DEG = Math.PI / 180;
// A wing: half a tube bent round the wheel. a: degrees round the axle, 0 towards the car's own end (dir), 90 up; t: 0 the arch's edge, 1 the crest,
// past it down the inner side to the hull. R(a) how far the crest stands from the axle, X(a) how far out the flank, C(a) where the crest runs
const WINGS = {
  f: { zc: -HZ0, dir: -1, ra: 0.352, a0: -6, a1: 184, xi: 0.1, R: [[-6, 0.615], [15, 0.665], [34, 0.69], [55, 0.625], [90, 0.545], [120, 0.505], [150, 0.53], [184, 0.63]],
    X: [[-6, 0.735], [40, 0.762], [90, 0.77], [184, 0.765]], C: [[-6, 0.55], [90, 0.545], [184, 0.62]] },
  r: { zc: HZ0, dir: 1, ra: 0.345, a0: -4, a1: 184, xi: 0.2, R: [[-4, 0.725], [20, 0.725], [40, 0.695], [65, 0.64], [90, 0.605], [120, 0.595], [150, 0.6], [184, 0.61]],
    X: [[-4, 0.735], [40, 0.762], [90, 0.77], [184, 0.765]], C: [[-4, 0.54], [90, 0.56], [184, 0.62]] },
};
for (const w of Object.values(WINGS)) {
  const R = keyed(w.R), X = keyed(w.X), C = keyed(w.C),
    K = keyed([[-6, 0.85], [40, 1], [125, 1], [165, 0.62], [184, 0.45]]);      // (K: under 1 a squarer section, where it meets the running board)
  w.rim = (a) => Math.asin(Math.pow(0.06, 1 / K(a))) / (Math.PI / 2);      // (the t just inside the arch's edge)
  const bare = (a, t, d) => {
    const th = t * Math.PI / 2, s = Math.sin(th), c = Math.cos(th), k = K(a), up = Math.pow(s, k), r = w.ra + (R(a) - w.ra) * up - d * up, x = C(a) + (c > 0 ? (X(a) - C(a) - d) * Math.pow(c, k) : (C(a) - w.xi) * c);
    return [x, RW + r * Math.sin(a * DEG), w.zc + w.dir * r * Math.cos(a * DEG)];
  };
  // (the front wing swells out to a flat seat for its lamp, which lies back in it: q the seat's middle, n the way the lamp looks)
  if (w.dir < 0) { const n = [0, Math.sin(34 * DEG), -Math.cos(34 * DEG)], p = bare(36, 1, 0); w.lamp = { n, q: p.map((e, i) => e - n[i] * 0.008) }; }
  w.at = (a, t, d = 0) => {
    const p = bare(a, t, d), L = w.lamp; if (!L) return p;
    const v = p.map((e, i) => e - L.q[i]), h = v[0] * L.n[0] + v[1] * L.n[1] + v[2] * L.n[2],
      out = Math.sqrt(Math.max(0, v[0] * v[0] + v[1] * v[1] + v[2] * v[2] - h * h)), k = smooth((0.21 - out) / 0.115);
    return h < -d && h > -0.25 ? p.map((e, i) => e + L.n[i] * (-d - h) * k) : p;
  };
  w.n = (a, t) => {
    const p = w.at(a - 0.5, t), q = w.at(a + 0.5, t), u = w.at(a, Math.max(0, t - 0.01)), v = w.at(a, t + 0.01), A = q.map((e, i) => e - p[i]), B = v.map((e, i) => e - u[i]);
    const n = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]], l = Math.hypot(...n) * w.dir || 1;
    return n.map((e) => e / l);
  };
}
// something stood on a surface: its own y along n, its x as near the car's as it can be
const stand = (soup, p, n) => {
  const y = new THREE.Vector3(...n).normalize(), z = new THREE.Vector3(1, 0, 0).cross(y).normalize(), x = y.clone().cross(z);
  return soup.xform(new THREE.Matrix4().makeBasis(x, y, z).setPosition(...p));
};
const turned = (prof, pal, seg = 26) => fromGeo(new THREE.LatheGeometry(prof.map((q) => new THREE.Vector2(q[0], q[1])), seg), null, pal);

// the shell's middle line takes the light as the corners beside it do (it is made in halves, and a sharp bend showed a notch there)
const evenMiddle = (raw) => {
  const P = raw.p, N = raw.n, key = (i) => `${P[i + 1].toFixed(4)}|${P[i + 2].toFixed(4)}`, near = new Map(), mid = (i) => Math.abs(P[i]) < 1e-5;
  for (let t = 0; t < P.length; t += 9) for (let a = t; a < t + 9; a += 3) if (mid(a)) for (let b = t; b < t + 9; b += 3) {
    const d = Math.hypot(P[a + 1] - P[b + 1], P[a + 2] - P[b + 2]), was = near.get(key(a));
    if (!mid(b) && d < 0.02 && (!was || d < was.d)) near.set(key(a), { d, y: N[b + 1], z: N[b + 2] });
  }
  for (let i = 0; i < P.length; i += 3) { const q = mid(i) && near.get(key(i)), l = q && Math.hypot(q.y, q.z); if (l) { N[i] = 0; N[i + 1] = q.y / l; N[i + 2] = q.z / l; } }
};

export const buildKupla = () => classic({
  id: 'kupla',
  dims: { length: 4.07, width: 1.54, height: 1.5, wheelbase: 2.4, track: 1.305, wheelRadius: RW }, fo: 0.76,
  body: (F, R) => ({
    ds: 0.095, dzMax: 0.135, ledge: 0.003,
    top: [[F + 0.15, 0.44], [F + 0.155, 0.56, 0.04], [F + 0.21, 0.74, 0.08], [-1.5, 0.9, 0.16], [-1.1, 1.005, 0.2], [-0.72, 1.065, 0.05], [-0.65, 1.08, 0.02], [-0.37, 1.405, 0.1], [0, 1.5, 0.25],
      [0.42, 1.478, 0.25],
      [0.82, 1.345, 0.25], [1.12, 1.115, 0.2], [1.42, 0.86, 0.2], [1.68, 0.655, 0.16], [1.86, 0.48, 0.08], [1.92, 0.4, 0.02], [1.925, 0.36]],
    bottom: [[F + 0.15, 0.44], [F + 0.16, 0.37, 0.02], [-1.6, 0.3, 0.08], [-1.2, 0.26, 0.1], [1.0, 0.27, 0.1], [1.6, 0.29, 0.1], [1.9, 0.33, 0.02], [1.925, 0.36]],
    w: [[F + 0.15, 0.3], [-1.6, 0.38], [-1.2, 0.48], [-0.75, 0.605], [-0.35, 0.65], [0.3, 0.66], [0.8, 0.635], [1.2, 0.565], [1.6, 0.48], [1.925, 0.42]],
    yWaist: [[F, 0.5], [-0.8, 0.68], [0.8, 0.68], [1.9, 0.42]], tuck: 0.04, ySill: 0.27, yBelt: [[F, 0.55], [-1.2, 0.86], [-0.7, 0.95], [0.8, 0.96], [1.3, 0.8], [1.9, 0.44]],
    sh: 0.03, th: [[-1.2, 0.3], [0, 0.3], [0.8, 0.34], [1.4, 0.4]], thc: 0.12,
    rr: [[F, 0.08], [-1.5, 0.2], [-0.8, 0.2], [-0.55, 0.13], [0, 0.17], [0.8, 0.2], [1.4, 0.2], [1.9, 0.1]],
    crown: [[F, 0.03], [-1.4, 0.07], [-0.75, 0.05], [-0.4, 0.035], [0.1, 0.05], [1.0, 0.05], [1.9, 0.03]],
    bow: [[F + 0.15, 0.13], [-1.4, 0.08], [-0.68, 0.07], [-0.04, 0], [0.7, 0.02], [1.2, 0.06], [1.92, 0.14]], bowN: 2.2,
  }),
  shape: evenMiddle, tailD: 1.1, noseD: 0.7,
  arch: { f: 0.345, y: 0.325 },
  side: [[[-0.5, 0.995], [0.355, 0.99], [0.355, 1.345], [0.02, 1.355], [-0.285, 1.315]], [[0.425, 0.99], [0.93, 1.0], [0.9, 1.13], [0.74, 1.305], [0.425, 1.345]]], sideR: 0.05, frameW: 0.012,
  posts: [[-0.268, 0.995, -0.25, 1.325]],
  ws: [0.535, -0.632, 0.47, -0.4], rw: null, paneR: 0.07, sealPal: 'rubber', frameWs: 'chrome',
  lines: [fillet([[-0.51, 0.94], [-0.545, 0.68], [-0.5, 0.365], [0.39, 0.365], [0.39, 0.94]], { r: 0.14, seg: 3 })],
  linesTop: [[[0, -0.735], [0.43, -0.77]], [[0.43, -0.77], [0.385, -1.05], [0.32, -1.35], [0.245, -1.6]]],
  strips: [[[[-0.84, 0.915], [-0.7, 0.935], [-0.4, 0.945], [0.6, 0.945], [1.0, 0.925], [1.3, 0.85]], 0.014]],
  handles: [[0.27, 0.87]], gutter: null,
  mirror: { z: -0.46, y: 0.965, w: 0.115, h: 0.1, out: 0.11 },
  plate: { f: 0.318, fo: 0.15, r: 0.64, ro: 0.035, tilt: 0.62, text: 'VWK-065', black: true, w: 0.42 },
  wheel: { style: 'steel', rimR: 0.195, width: 0.145, pal: 'whitealloy', holes: 12 },
  extra: ({ paint, pal, atlas, glass, dc, pr, F, R, fr }) => {
    for (const w of Object.values(WINGS)) {
      const nt = w.lamp ? 12 : 9, A = w.lamp ? [-6, 5, 13, 19, 25, 31, 37, 43, 49, 55, 62, 70, 79, 88, 97, 106, 115, 124, 133, 142, 151, 160, 169, 177, 184] : null;
      const s = new Soup(), inner = new Soup(), welt = new Soup(), joint = [], rows = [], dark = [], na = 24;
      for (let i = 0; i <= na; i++) {
        const a = A ? A[i] : w.a0 + (w.a1 - w.a0) * i / na, V = (t) => ({ p: w.at(a, t), n: w.n(a, t), uv: [0, 0] });
        let te = 1.04;      // (down the inner side until the hull is met)
        for (; te < 1.72; te += 0.03) { const q = w.at(a, te); if (q[0] < pr.sideX(q[2], q[1])) break; }
        const jp = w.at(a, te), nw = w.n(a, te), nh = pr.side(jp[2], jp[1])?.n || nw; joint.push([jp, new THREE.Vector3(nw[0] + nh[0], nw[1] + nh[1], nw[2] + nh[2]).normalize()]); te += 0.05;
        const wall = [0.3, 0.06].map((q) => { const y = RW + q * Math.sin(a * DEG), z = w.zc + w.dir * q * Math.cos(a * DEG); return { p: [pr.sideX(z, Math.max(0.3, y)) + 0.006, y, z], n: [1, 0, 0], uv: [0, 0] }; });
        const e = V(0), lip = { p: [e.p[0] - 0.026, e.p[1], e.p[2]], n: [0, -Math.sin(a * DEG), -w.dir * Math.cos(a * DEG)], uv: [0, 0] };
        rows.push([lip, { ...e, n: lip.n }, ...Array.from({ length: nt + 1 }, (_, k) => V(te * k / nt))]);
        dark.push([...Array.from({ length: 5 }, (_, k) => { const t = w.rim(a) + (te - 0.04) * k / 4; return { p: w.at(a, t, 0.02), n: w.n(a, t).map((q) => -q), uv: [0, 0] }; }), ...wall]);
      }
      for (let i = 0; i < na; i++) for (let k = 0; k <= nt + 1; k++) {
        if (k === 1) continue;
        pushTri(s, rows[i][k], rows[i + 1][k], rows[i + 1][k + 1]); pushTri(s, rows[i][k], rows[i + 1][k + 1], rows[i][k + 1]);
      }
      for (let i = 0; i < na; i += 2) for (let k = 0; k < 6; k++) { pushTri(inner, dark[i][k], dark[i + 2][k], dark[i + 2][k + 1]); pushTri(inner, dark[i][k], dark[i + 2][k + 1], dark[i][k + 1]); }
      paint.add(s.sym()); pal.add(inner.pal('well').sym());
      const edge = joint.map(([p, m], i) => {      // the dark welt in the joint
        const a = joint[Math.max(0, i - 1)][0], b = joint[Math.min(na, i + 1)][0], v = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).cross(m).setLength(0.005), n = m.toArray();
        return [1, -1].map((k) => ({ p: [p[0] + m.x * 0.005 + v.x * k, p[1] + m.y * 0.005 + v.y * k, p[2] + m.z * 0.005 + v.z * k], n, uv: [0, 0] }));
      });
      for (let i = 0; i < na; i++) { pushTri(welt, edge[i][0], edge[i + 1][0], edge[i + 1][1]); pushTri(welt, edge[i][0], edge[i + 1][1], edge[i][1]); }
      pal.add(welt.pal('rubber').sym());

    }
    const f = WINGS.f, r = WINGS.r;

    // the head lamps, lying back in the wings' ends, and the winkers on top
    const { q, n: ln } = f.lamp, rr = 0.088;
    pal.add(stand(turned([[0.108, -0.03], [0.107, 0.006], [0.103, 0.014], [0.095, 0.018], [0.086, 0.008]], 'chrome'), q, ln).sym());
    const g = fromGeo(new THREE.SphereGeometry(rr * 1.9, 22, 5, 0, Math.PI * 2, 0, Math.asin(1 / 1.9))), low = rr * 1.9 * Math.cos(Math.asin(1 / 1.9)) - 0.008; g.uv = [];
    for (let i = 0; i < g.p.length; i += 3) { g.uv.push(0.5 - g.p[i] / rr / 2, 0.5 + g.p[i + 2] / rr / 2); g.p[i + 1] -= low; }
    stand(g, q, ln).uvRect(CELL.round.uv); atlas.add(g); atlas.add(g.mirrored());
    const wk = f.at(70, 1), wn = f.n(70, 1);
    pal.add(stand(blob(0.062, 0.05, 0.16, null, 'chrome', 2.4, 6), wk, wn).sym());
    pal.add(stand(blob(0.052, 0.05, 0.07, null, 'amber', 2.4, 6), f.at(63, 1).map((e, i) => e + wn[i] * 0.008), f.n(63, 1)).sym());
    const horn = f.at(17, 1), hn = f.n(17, 1);
    pal.add(stand(blob(0.05, 0.014, 0.1, null, 'chrome', 2, 6), horn, hn).sym());

    // the tail lamps on the rear wings: red under amber in a bright frame
    const tp = r.at(33, 1), tn = [0.05, 0.42, 0.9];
    pal.add(stand(blob(0.125, 0.07, 0.2, null, 'chrome', 2.6, 8), tp, tn).sym());
    pal.add(stand(blob(0.1, 0.09, 0.17, null, 'reflector', 2.6, 8), tp, tn).sym()); pal.add(stand(blob(0.095, 0.094, 0.055, { p: [0, 0, -0.056] }, 'amber', 2.6, 5), tp, tn).sym());

    // running boards: ribbed rubber with a bright edge
    pal.add(box(0.2, 0.035, 1.24, { p: [0.652, 0.315, 0] }, 'clad').sym()); pal.add(box(0.012, 0.04, 1.24, { p: [0.754, 0.316, 0] }, 'chrome').sym());
    for (let i = 0; i < 4; i++) pal.add(box(0.012, 0.005, 1.2, { p: [0.655 + i * 0.026, 0.334, 0] }, 'line').sym());

    // bumpers: a curved blade with two overriders, front and rear
    const bar = (z0, dir, y) => {
      const pts = [], W = 0.77, D = 0.24, z = (x) => z0 - dir * D * (1 - Math.pow(Math.max(0, 1 - Math.pow(x / W, 2.7)), 1 / 2.7));
      for (let i = 0; i <= 26; i++) { const x = W * Math.sin(Math.PI / 2 * i / 26 * 0.97), d = (z(x + 0.001) - z(x)) / 0.001, l = Math.hypot(d, 1); pts.push({ x, z: z(x), nx: -dir * d / l, nz: dir / l }); }
      const h = 0.052;
      pal.add(sweep(polyline(pts), y, [[-0.05, h * 0.9], [-0.05, -h * 0.9], [-0.03, -h], [-0.008, -h * 0.8], [-0.001, -h * 0.4], [0, 0], [-0.001, h * 0.4], [-0.008, h * 0.8], [-0.03, h], [-0.05, h * 0.9]], {
        n: 20, taper: (u) => Math.min(1, (1 - u) / 0.04 + 0.1) }).pal('chrome').sym());
      pal.add(blob(0.05, 0.2, 0.075, { p: [0.31, y + 0.012, z(0.31) - dir * 0.015] }, 'chrome', 3, 7).sym());
      pal.add(box(0.04, 0.05, 0.3, { p: [0.31, y, z(0.31) - dir * 0.18] }, 'plastic').sym());
    };
    bar(F + 0.022, -1, 0.425); bar(R - 0.022, 1, 0.42);

    const lipY = pr.topY(0.245, -1.6); pal.add(dc.front(stroke(fillet([[0.245, lipY], [0.215, 0.62], [0.15, 0.525], [0, 0.51]], { r: 0.08 }), 0.007), { offset: 0.0045, minFacing: 0.02, filter: (v) => v[2] < -1.58 }).pal('line').sym());
    // the bonnet: a bright strip down its middle, a handle at its lip, a plain round badge
    const strip = []; for (let z = -1.6; z <= -0.78; z += 0.1) strip.push([0, pr.topY(0, z) + 0.002, z]);
    pal.add(tube(strip, 0.008, null, 'chrome', 5));
    const bz = pr.top(0, -1.66); pal.add(stand(cyl(0.036, 0.04, 0.016, 20, null, 'chrome'), bz.p, bz.n));
    const hy = 0.6, hz = pr.frontZ(0, hy); pal.add(tube([[-0.06, hy, hz + 0.01], [-0.05, hy, hz - 0.028], [0.05, hy, hz - 0.028], [0.06, hy, hz + 0.01]], 0.009, null, 'chrome', 5));

    // the back: a small rounded window, louvres under it, the engine lid with its ribs and the plate's lamp
    const pane = (d) => rpoly([[-0.4 - d, 1.09 - d], [0.4 + d, 1.09 - d], [0.33 + d, 0.86 + d - 2 * d], [-0.33 - d, 0.86 - d]], 0.1, 5), o = { minFacing: 0.12 };
    pal.add(dc.top(pane(0.02), { offset: 0.003, ...o }).pal('rubber'));
    pal.add(dc.top(pane(0.01), { offset: 0.004, ...o }).pal('chrome')); glass.add(dc.top(pane(0), { offset: 0.0055, ...o }));
    const back = { minFacing: 0.05, ...fr };
    for (let i = 0; i < 9; i++) pal.add(dc.rear(stroke([[0.055 + i * 0.03, 1.02], [0.055 + i * 0.03, 1.075]], 0.012), { offset: 0.004, ...back }).pal('line').sym());
    pal.add(dc.rear(stroke(fillet([[0, 0.985], [0.27, 0.975], [0.325, 0.8], [0.3, 0.55], [0.25, 0.46], [0, 0.45]], { r: 0.12, seg: 4 }), 0.007), { offset: 0.0045, ...back }).pal('line').sym());
    for (const x of [0.13, 0.24]) {
      const p = []; for (let i = 0; i <= 4; i++) { const y = 0.92 - 0.36 * i / 4, xx = x - 0.02 * i / 4; p.push([xx, y - 0.004, pr.rearZ(xx, y) - 0.004]); }
      paint.add(tube(p, 0.014, null, null, 6).sym());
    }
    paint.add(blob(0.17, 0.075, 0.12, { p: [0, 0.8, pr.rearZ(0, 0.8) + 0.012], r: [-0.5, 0, 0] }, null, 2.6, 7));
    const ez = pr.rearZ(0, 0.545); pal.add(tube([[-0.045, 0.545, ez + 0.005], [-0.035, 0.545, ez + 0.03], [0.035, 0.545, ez + 0.03], [0.045, 0.545, ez + 0.005]], 0.008, null, 'chrome', 5));
    for (const x of [-0.25, 0.25]) {
      pal.add(cyl(0.016, 0.016, 0.34, 12, { p: [x, 0.275, 1.86], r: [Math.PI / 2, 0, 0] }, 'chrome', true));
      pal.add(cyl(0.0145, 0.0145, 0.01, 10, { p: [x, 0.275, 2.02], r: [Math.PI / 2, 0, 0] }, 'well'));
    }
  },
  paint: 0x86b596,
});
