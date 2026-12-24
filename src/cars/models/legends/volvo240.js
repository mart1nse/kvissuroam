// Volvo 240 Turbo saloon (1981 to 1985), the brick: 4.79 m over its beam bumpers, 1.71 wide, wheelbase 2.65; this one stands 4 cm low on slim
// 17" cross spoked wheels. Flat grille with the diagonal bar, square lamps with the winkers round the corner, broad ribbed tail lamps.
import { classic, lathe, cyl, fromGeo, rpoly, tube, sweep, planLine, sideLine, flare, Soup, CELL, THREE } from './classic.js';
import { skinPatch } from '../parts.js';

// the wheel: a deep bright rim and two rings of thin straight spokes that cross each other
function crossWheel({ R, width, rimR, n = 15, pal = 'silver' }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, f = rimR - 0.03;
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.35, -hw], [R - 0.012, -hw * 0.95], [R, -hw * 0.7], [R, hw * 0.7], [R - 0.012, hw * 0.95], [rimR + sh * 0.35, hw], [rimR - 0.004, hw * 0.84]], 'rubber', 40));
  s.add(lathe([[rimR - 0.004, hw * 0.78], [rimR + 0.006, hw * 0.9], [rimR, hw * 0.96], [rimR - 0.012, hw * 0.9], [rimR - 0.018, hw * 0.45], [f - 0.004, hw * 0.4]], 'chrome', 40));
  s.add(lathe([[rimR - 0.018, hw * 0.4], [rimR - 0.018, -hw * 0.7]], 'darkalloy', 24));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.01, 24), { p: [-hw * 0.4, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  s.add(cyl(rimR * 0.66, rimR * 0.66, 0.02, 24, { p: [-0.01, 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
  const bar = (a0, r0, x0, a1, r1, x1, w0, w1) => {
    const A = [x0, r0 * Math.sin(a0), r0 * Math.cos(a0)], B = [x1, r1 * Math.sin(a1), r1 * Math.cos(a1)], dy = B[1] - A[1], dz = B[2] - A[2], l = Math.hypot(dy, dz), ny = -dz / l, nz = dy / l;
    const pt = (P, w, x) => [P[0] + x, P[1] + ny * w, P[2] + nz * w], g = new THREE.BufferGeometry(), v = [];
    const e = [[A, w0], [B, w1]].map(([P, w]) => [pt(P, -w * 1.5, -0.016), pt(P, -w * 0.6, 0.006), pt(P, w * 0.6, 0.006), pt(P, w * 1.5, -0.016)]);
    for (let k = 0; k < 3; k++) v.push(...e[0][k], ...e[1][k + 1], ...e[0][k + 1], ...e[0][k], ...e[1][k], ...e[1][k + 1]);
    g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals();
    return fromGeo(g, null, pal);
  };
  const d = Math.PI / n * 1.5;
  for (let i = 0; i < n; i++) for (const k of [-1, 1]) { const a = i * Math.PI * 2 / n; s.add(bar(a - k * d * 0.35, f * 0.27, hw * 0.5, a + k * d * 0.65, f, hw * 0.52, 0.0052, 0.0044)); }
  s.add(lathe([[f * 0.33, hw * 0.38], [f * 0.31, hw * 0.58], [f * 0.24, hw * 0.64], [f * 0.17, hw * 0.62], [f * 0.15, hw * 0.74], [0.001, hw * 0.77]], pal, 20));
  return s;
}
// a pane in the roof's front or back, its edges bowed as the shell is, in six strips: corners as in classic's `ws`, b0 and b1 how far the middle
// runs ahead of the corners
const screen = ([xb, zb, xt, zt], b0, b1, r) => Array.from({ length: 6 }, (_, i) => {
  const at = (k, x, z, b, q) => { const u = k / 3 - 1; return [x * u, z - b * (1 - Math.abs(u) ** 2.2), q]; }, l = i ? 0 : r, m = i < 5 ? 0 : r;
  return rpoly([at(i, xb, zb, b0, l), at(i + 1, xb, zb, b0, m), at(i + 1, xt, zt, b1, m), at(i, xt, zt, b1, l)], 0, 3);
});
const ramp = (t) => Math.min(1, Math.max(0, t));
// a tail lamp from the inside out: white, red, amber over red, all ribbed across
const tailArt = (g, w, h) => {
  g.fillStyle = '#7d0a0a'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#c9ccce'; g.fillRect(0, h * 0.5, w * 0.3, h * 0.5); g.fillStyle = '#8f0f0d'; g.fillRect(w * 0.3, 0, w * 0.32, h); g.fillStyle = '#c96a08'; g.fillRect(w * 0.62, 0, w * 0.38, h * 0.5);
  g.fillStyle = 'rgba(0,0,0,0.3)'; for (let i = 0; i < 9; i++) g.fillRect(0, h * (i + 0.62) / 9, w, h * 0.38 / 9);
  g.fillStyle = 'rgba(255,255,255,0.16)'; for (let i = 0; i < 9; i++) g.fillRect(0, h * (i + 0.2) / 9, w, h * 0.16 / 9);
  g.fillStyle = '#120404'; g.fillRect(w * 0.29, 0, w * 0.02, h); g.fillRect(w * 0.61, 0, w * 0.02, h); g.fillRect(0, h * 0.485, w, h * 0.03);
};

export const buildVolvo240 = () => {
  const car = classic({
    id: 'volvo240',
    dims: { length: 4.79, width: 1.71, height: 1.4, wheelbase: 2.65, track: 1.45, trackFront: 1.47, wheelRadius: 0.318 }, fo: 0.92,
    body: (F, R) => { const f = F + 0.1, r = R - 0.1; return {
      ds: 0.08, dzMax: 0.17,
      top: [[f, 0.5], [f + 0.004, 0.76, 0.02], [f + 0.02, 0.828, 0.022], [-1.5, 0.89, 0.3], [-0.8, 0.925, 0.03], [-0.25, 1.345, 0.12], [0.35, 1.398, 0.5], [1.02, 1.36, 0.14],
        [1.49, 0.965, 0.04], [r - 0.3, 0.95, 0.1], [r - 0.03, 0.925, 0.03], [r - 0.004, 0.7, 0.02], [r, 0.5]],
      bottom: [[f, 0.5], [f + 0.01, 0.33, 0.03], [f + 0.16, 0.24, 0.06], [-0.9, 0.19, 0.1], [1.0, 0.195, 0.1], [r - 0.5, 0.24, 0.1], [r - 0.05, 0.31, 0.05], [r, 0.5]],
      w: [[f, 0.805], [f + 0.4, 0.835], [-0.7, 0.853], [0.2, 0.855], [1.2, 0.852], [r - 0.3, 0.83], [r, 0.8]],
      yWaist: 0.6, tuck: 0.05, ySill: 0.2, yBelt: [[f, 0.79], [-0.8, 0.875], [0, 0.89], [1.3, 0.9], [r, 0.88]], sh: 0.022, th: 0.3, thc: 0.1,
      rr: [[f, 0.035], [-0.8, 0.045], [-0.2, 0.05], [1.0, 0.052], [1.5, 0.045], [r, 0.035]], crown: [[f, 0.012], [-0.8, 0.028], [0, 0.03], [1.2, 0.03], [r, 0.015]],
      bow: [[f, 0.085], [f + 0.35, 0.04], [-0.8, 0.12], [-0.2, 0.06], [0.35, 0], [0.9, 0.05], [1.5, 0.06], [r - 0.3, 0.04], [r, 0.07]], bowN: [[f, 5], [f + 0.4, 3], [-0.8, 2.2], [1.4, 2.4], [r - 0.3, 3], [r, 5]],
    }; },
    // (the bonnet's raised middle, as wide as the grille)
    shape: (raw, { bulge }) => bulge(raw, 0.8, (x, z) => 0.011 * ramp((0.44 - Math.abs(x)) / 0.03) * ramp((-0.86 - z) / 0.1)),
    arch: { f: 0.35, y: 0.32, r: 0.345, yr: 0.31 },
    side: [[[-0.6, 0.915], [0.13, 0.915], [0.13, 1.305], [-0.16, 1.285]], [[0.2, 0.915], [0.84, 0.915], [0.84, 1.3], [0.2, 1.305]], [[0.875, 0.915], [1.17, 0.925], [1.03, 1.25], [0.875, 1.295]]], sideR: 0.015,
    frame: 'gloss', frameW: 0.013,
    lines: [[[-0.7, 0.27], [-0.72, 0.62], [-0.68, 0.9]], [[0.165, 0.27], [0.165, 0.905]], [[-0.7, 0.27], [0.165, 0.27]], [[0.165, 0.27], [0.84, 0.27], [0.94, 0.42], [1.0, 0.62], [1.2, 0.76], [1.215, 0.91]]],
    linesTop: [[[0.7, -2.1], [0.74, -0.9]], [[0.66, 1.63], [0.69, 2.38]]], linesRear: [[[-0.7, 0.9], [-0.7, 0.815]]],
    handles: [[0.06, 0.8], [0.76, 0.8]], handlePal: 'plastic', gutter: null,
    grille: { poly: [[-0.33, 0.585], [0.33, 0.585], [0.33, 0.795], [-0.33, 0.795]], ring: 'chrome', ringW: 0.013, art: true },
    heads: [{ poly: [[0.352, 0.605], [0.635, 0.605], [0.635, 0.785], [0.352, 0.785]], ring: 'chrome' }],
    plate: { f: 0.475, fo: 0.1, r: 0.7, text: 'TUR-024', w: 0.44 },
    mirror: { z: -0.56, y: 0.9, w: 0.16, h: 0.1, out: 0.09, c: 'plastic' }, name: { at: [0.34, 0.84, 0.6, 0.885] },
    art: {
      grille: (g, w, h) => {
        g.fillStyle = '#060708'; g.fillRect(0, 0, w, h); g.fillStyle = '#33373b';
        for (let i = 0; i < 36; i++) g.fillRect(w * (i + 0.5) / 36 - 1.5, 0, 3, h); for (let i = 0; i < 4; i++) g.fillRect(0, h * (i + 0.5) / 4 - 1, w, 2);
        g.strokeStyle = '#d5d8da'; g.lineWidth = 13; g.beginPath(); g.moveTo(w * 0.12, -8); g.lineTo(w * 0.88, h + 8); g.stroke();
        g.fillStyle = '#0c1a33'; g.beginPath(); g.arc(w / 2, h / 2, 27, 0, 7); g.fill(); g.strokeStyle = '#e6e8ea'; g.lineWidth = 8; g.stroke();
        g.fillStyle = '#c42a20'; g.font = 'bold italic 26px Arial, sans-serif'; g.fillText('turbo', w * 0.79, h * 0.34);
      },
      tail: tailArt,
      name: (g, w, h) => { g.fillStyle = '#d8dbde'; g.font = `bold ${h * 0.8}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('240 TURBO', w / 2, h / 2, w * 0.96); },
    },
    wheel: { style: 'steel', holes: 0, cap: null }, paint: 0x14233f, finish: { metalness: 0.45, roughness: 0.34 },
    extra: ({ paint, glass, pal, atlas, dc, pr, raw, HZ, F, R }) => {
      for (const [q, b0, b1] of [[[0.66, -0.64, 0.545, -0.2], 0.1, 0.05], [[0.64, 1.44, 0.55, 1.0], -0.05, -0.04]]) {
        const w = (d) => screen([q[0] + d, q[1] + (q[1] < 0 ? -d : d), q[2] + d, q[3] + (q[1] < 0 ? d : -d)], b0, b1, 0.03);
        pal.add(dc.top(w(0.02), { offset: 0.003, minFacing: 0.12 }).pal('gloss')); glass.add(dc.top(w(0), { offset: 0.005, minFacing: 0.12 }));
      }
      pal.add(cyl(0.024, 0.024, 0.26, 10, { p: [-0.45, 0.3, R - 0.19], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.022, 0.022, 0.01, 10, { p: [-0.45, 0.3, R - 0.08], r: [Math.PI / 2, 0, 0] }, 'well'));      // the exhaust
      // the drip rail: up the windscreen's post, along the roof, down behind the doors
      const rail = [[-0.6, 0.98], [-0.42, 1.12], [-0.24, 1.265], [-0.08, 1.325], [0.35, 1.342], [0.86, 1.335], [0.98, 1.31], [1.08, 1.225], [1.15, 1.11], [1.22, 0.97]], fine = [];
      rail.forEach((p, i) => { for (let k = 0; k < (i < rail.length - 1 ? 2 : 1); k++) { const q = rail[i + 1] || p, z = p[0] + (q[0] - p[0]) * k / 2, y = p[1] + (q[1] - p[1]) * k / 2; fine.push([pr.sideX(z, y) + 0.006, y, z]); } });
      pal.add(tube(fine, 0.007, null, 'gloss', 4).sym());
      // the rubber along the doors with its bright line
      const sl = sideLine(raw, 0.515, -0.95, 0.955, 12);
      for (const [c, q] of [
        ['bumper', [[-0.004, -0.03], [0.012, -0.026], [0.015, 0.0], [0.012, 0.026], [-0.004, 0.03]]],
        ['chrome', [[0.013, 0.004], [0.019, 0.006], [0.018, 0.017], [0.012, 0.019]]]]) pal.add(sweep(sl, 0.515, q, { n: 10 }).pal(c).sym());
      for (const [z, y, r] of [[-HZ, 0.32, 0.35], [HZ, 0.31, 0.345]]) paint.add(flare(pr, z, y, r, { r1: r + 0.04, out: 0.012, n: 18 }));
      // the beam bumpers, black, a bright line along the top: round the corners to the arches, closer to the flanks there
      const beam = (y, dir, zz) => {
        const ln = planLine(raw, y, dir * HZ, dir, 0, 88, 90), s1 = ln.where((p) => dir * (zz - p.z)), c = ln.where((p) => p.x - 0.7) / s1;
        const taper = (u) => (u < c ? 1 : 1 - 0.6 * ramp((u - c) / 0.2)) * Math.min(1, (1 - u) / 0.02 + 0.3), o = { s1, n: 24, taper };
        pal.add(sweep(ln, y, [[-0.03, -0.075], [0.075, -0.075], [0.09, -0.06], [0.094, 0.0], [0.09, 0.06], [0.075, 0.075], [-0.03, 0.075]], o).pal('bumper').sym());
        pal.add(sweep(ln, y, [[0.0905, 0.026], [0.099, 0.032], [0.097, 0.05], [0.088, 0.056]], o).pal('chrome').sym());
      };
      beam(0.475, -1, -1.72); beam(0.48, 1, 1.72);
      const dam = planLine(raw, 0.33, -HZ, -1, 0, 80, 60);
      pal.add(sweep(dam, 0.24, [[-0.09, 0.045], [0.002, 0.04], [0.012, 0.0], [0.02, -0.04], [0.008, -0.05], [-0.09, -0.05]].reverse(), { s1: dam.where((p) => p.z + 1.76), n: 14 }).pal('bumper').sym());
      // winkers and tail lamps go round their corners
      const lf = planLine(raw, 0.7, -HZ, -1, 0, 88, 120), a = lf.where((p) => p.x - 0.65), b = lf.where((p) => p.z - F - 0.31);
      const P = (o, y0, y1, n = 12) => skinPatch(raw, o.ln, { s0: o.a, s1: o.b, y0: () => y0, y1: () => y1, nu: n, nv: 2, offset: o.o });
      pal.add(P({ ln: lf, a: a - 0.012, b: b + 0.01, o: 0.004 }, 0.595, 0.795).pal('chrome').sym(), P({ ln: lf, a, b, o: 0.008 }, 0.605, 0.785).pal('amber').sym());
      const lr = planLine(raw, 0.7, HZ, 1, 0, 88, 120), c = lr.where((p) => p.x - 0.36), d = lr.where((p) => R - 0.31 - p.z);
      pal.add(P({ ln: lr, a: c - 0.01, b: d + 0.01, o: 0.004 }, 0.587, 0.813).pal('gloss').sym());
      atlas.add(P({ ln: lr, a: c, b: d, o: 0.009 }, 0.597, 0.803, 14).uvRect(CELL.tail.uv).sym());
    },
  });
  // (the cross spoked wheels take the places of the plain ones classic.js set)
  const g = crossWheel({ R: 0.318, width: 0.205, rimR: 0.224 }), geo = g.toGeometry();
  for (const w of Object.values(car.wheels)) { const m = w.spin.children[0]; car.triangles += g.tris - m.geometry.attributes.position.count / 3; m.geometry = geo; }
  return car;
};
