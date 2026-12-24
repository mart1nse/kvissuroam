// Mitsubishi Lancer Evolution VI (CP9A, 1999 to 2001) in the look of its last special edition: red with white and grey slanted flashes, white
// 17 inch wheels. 4.35 x 1.77 x 1.415 m, wheelbase 2.51, tyres 225/45 R17. Four doors, blistered arches, the open nose with the bright
// intercooler behind it, the vented bonnet and the tall wing of two planes on two posts.
import { classic, box, blob, bulge, cyl, flare, quad, slab, wing, lathe, sweep, planLine, sideLine, rpoly, fromGeo, Soup, THREE, CELL } from './classic.js';
import { clipSoup } from '../kit.js';

export const sm = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// points on a straight stretch of an outline, d apart: more stations where the flank swells
export const steps = (z0, z1, y0, y1, d = 0.046) => { const n = Math.round((z1 - z0) / d); return Array.from({ length: n + 1 },
  (_, i) => [z0 + (z1 - z0) * i / n, y0 + (y1 - y0) * i / n, 0]); };
// swells the flanks: h(z, y) metres outwards; the normals lean with it
export function swell(soup, h) {
  const P = soup.p, N = soup.n, e = 0.004;
  for (let i = 0; i < P.length; i += 3) {
    const x = Math.abs(P[i]), k = sm((x - 0.5) / 0.2), y = P[i + 1], z = P[i + 2], d = k && h(z, y) * k;
    if (!d) continue;
    const nx = Math.abs(N[i]), ny = N[i + 1] - nx * (h(z, y + e) - h(z, y - e)) / (2 * e), nz = N[i + 2] - nx * (h(z + e, y) - h(z - e, y)) / (2 * e), l = Math.hypot(nx, ny, nz) || 1;
    P[i] += Math.sign(P[i]) * d; N[i] = Math.sign(N[i]) * nx / l; N[i + 1] = ny / l; N[i + 2] = nz / l;
  }
}
// cuts a convex opening (x, y corners) into the nose or the tail: the skin goes, walls run in to a flat back `deep` metres behind it (follow: to one
// that goes round with the nose)
export function opening(ctx, poly, deep, { back = 'well', wall = 'rubber', tail = false, uv = null, lean = 0.9, follow = false } = {}) {
  const { paint, pal, atlas, pr } = ctx, dir = tail ? -1 : 1, zz = tail ? ctx.R - 0.5 : ctx.F + 0.5, n = poly.length, out = new Soup();
  const a = poly.reduce((s, p, i) => { const q = poly[(i + 1) % n]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0 ? 1 : -1;
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  let rest = new Soup(); const P = paint.p, N = paint.n;
  for (let i = 0; i < P.length; i += 9) {      // (only what lies at that end, faces it and may touch the opening is cut)
    const far = (k, lo, hi) => Math.max(P[i + k], P[i + 3 + k], P[i + 6 + k]) < lo || Math.min(P[i + k], P[i + 3 + k], P[i + 6 + k]) > hi;
    const t = dir * (P[i + 2] - zz) < 0 && dir * (N[i + 2] + N[i + 5] + N[i + 8]) < -0.2 && !far(0, x0, x1) && !far(1, y0, y1) ? rest : out;
    for (let k = 0; k < 9; k++) { t.p.push(P[i + k]); t.n.push(N[i + k]); }
  }
  for (let i = 0; i < n; i++) {
    const p = poly[i], q = poly[(i + 1) % n], f = (v) => a * ((q[0] - p[0]) * (v[1] - p[1]) - (q[1] - p[1]) * (v[0] - p[0]));
    out.add(clipSoup(rest, (v) => -f(v))); rest = clipSoup(rest, f);
  }
  paint.p = out.p; paint.n = out.n; paint.uv = [];
  const ring = [], cx = poly.reduce((s, p) => s + p[0], 0) / n, cy = poly.reduce((s, p) => s + p[1], 0) / n;
  for (let i = 0; i < n; i++) {
    const p = poly[i], q = poly[(i + 1) % n], m = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 0.06));
    for (let k = 0; k < m; k++) ring.push([p[0] + (q[0] - p[0]) * k / m, p[1] + (q[1] - p[1]) * k / m]);
  }
  const z0 = ring.map(([x, y]) => (tail ? pr.rearZ(x, y) : pr.frontZ(x, y))), zb = (tail ? Math.min(...z0) : Math.max(...z0)) + dir * deep, w = new Soup(), b = new Soup();
  const tri = (s, A, B, C, nn) => { const u = [0, 1, 2].map((k) => B[k] - A[k]), v = [0, 1, 2].map((k) => C[k] - A[k]),
    g = (u[1] * v[2] - u[2] * v[1]) * nn[0] + (u[2] * v[0] - u[0] * v[2]) * nn[1] + (u[0] * v[1] - u[1] * v[0]) * nn[2];
    for (const q of g > 0 ? [A, B, C] : [A, C, B]) { s.p.push(...q); s.n.push(...nn); s.uv.push((x1 - q[0]) / (x1 - x0), (q[1] - y0) / (y1 - y0)); } };
  const zc = (x) => (tail ? pr.rearZ(x, cy) : pr.frontZ(x, cy)) + dir * deep, inn = ring.map(([x, y]) => (follow ? [x, y, zc(x)] : [cx + (x - cx) * lean, cy + (y - cy) * lean, zb]));
  for (let i = 0; i < ring.length; i++) {
    const j = (i + 1) % ring.length, A = [...ring[i], z0[i]], B = [...ring[j], z0[j]], C = inn[j], E = inn[i], dx = ring[j][0] - ring[i][0], dy = ring[j][1] - ring[i][1],
      l = Math.hypot(dx, dy) || 1, nn = [-a * dy / l, a * dx / l, 0];
    tri(w, A, B, C, nn); tri(w, A, C, E, nn); if (!follow) tri(b, [cx, cy, zb], E, C, [0, 0, -dir]);
  }
  if (follow) for (let k = 0, m = 20; k < m; k++) {      // (upright strips from the opening's lower edge to its upper one)
    const at = (x) => { const v = []; for (let i = 0; i < n; i++) { const p = poly[i], q = poly[(i + 1) % n];
      if ((p[0] - x) * (q[0] - x) <= 0 && p[0] !== q[0]) v.push(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])); } return [Math.min(...v), Math.max(...v)]; };
    const e = 1e-5, xa = x0 + e + (x1 - x0 - 2 * e) * k / m, xb = x0 + e + (x1 - x0 - 2 * e) * (k + 1) / m, [a0, a1] = at(xa), [b0, b1] = at(xb), A = [xa, a0, zc(xa)],
      B = [xb, b0, zc(xb)], C = [xb, b1, zc(xb)], E = [xa, a1, zc(xa)];
    tri(b, A, B, C, [0, 0, -dir]); tri(b, A, C, E, [0, 0, -dir]);
  }
  pal.add(w.pal(wall)); if (uv) atlas.add(b.uvRect(uv)); else pal.add(b.pal(back));
}

// the wheel, light: a tyre, a deep rim and n slim spokes, each a plain wedge (the shared spoke face costs three times as much)
export function slimWheel({ R, width, rimR, n, pal, w0 = 0.013, w1 = 0.0095 }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, f = rimR - 0.01, seg = 32;
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.4, -hw], [R - 0.016, -hw * 0.94], [R, -hw * 0.72], [R, hw * 0.72], [R - 0.016, hw * 0.94], [rimR + sh * 0.4, hw],
    [rimR - 0.004, hw * 0.84]], 'rubber', seg));
  s.add(lathe([[rimR + 0.004, hw * 0.86], [rimR - 0.006, hw * 0.92], [rimR - 0.014, hw * 0.84], [rimR - 0.022, hw * 0.5], [rimR - 0.024, -hw * 0.5]], pal, seg));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.01, 20), { p: [-hw * 0.45, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'),
    cyl(rimR * 0.72, rimR * 0.72, 0.02, 24, { p: [-hw * 0.05, 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
  const x0 = hw * 0.5, x1 = hw * 0.76, r0 = f * 0.2, g = [];
  const q = (a, b, c, d) => g.push(...a, ...b, ...c, ...a, ...c, ...d);
  for (let i = 0; i < n; i++) {
    const a = Math.PI / 2 + i * Math.PI * 2 / n, c = Math.cos(a), t = Math.sin(a), at = (r, w, x) => [x, t * r + c * w, c * r - t * w], rr = [r0, f * 0.62, f + 0.002],
      xx = [x0 + 0.012, x0 + 0.022, x1], ww = [w0, (w0 + w1) / 2, w1 * 1.5];
    for (let k = 0; k < 2; k++) for (const m of [1, -1]) {      // (a ridge along each spoke's middle, so both its sides take light)
      const A = at(rr[k], 0, xx[k]), B = at(rr[k + 1], 0, xx[k + 1]), C = at(rr[k + 1], m * ww[k + 1], xx[k + 1] - 0.004), D = at(rr[k], m * ww[k], xx[k] - 0.004), E = at(rr[k + 1],
        m * ww[k + 1], xx[k + 1] - 0.03), G = at(rr[k], m * ww[k], xx[k] - 0.03);
      if (m > 0) { q(A, D, C, B); q(D, G, E, C); } else { q(A, B, C, D); q(D, C, E, G); }
    }
  }
  const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(g, 3)); b.computeVertexNormals(); s.add(fromGeo(b, null, pal));
  s.add(lathe([[f * 0.27, x0 - 0.02], [f * 0.27, x0 + 0.012], [f * 0.2, x0 + 0.018], [f * 0.12, x0 + 0.02], [f * 0.1, x0 + 0.028], [0.001, x0 + 0.03]], pal, 20));
  return s;
}
// the floor's fine skin is never seen: a few plain plates stand for it at height y (they close the shadow), wide between the wheels to z +-zs
export function floor(ctx, y, zs) {
  const { paint, pal, F, R } = ctx, seen = new Soup(), P = paint.p, N = paint.n;
  for (let i = 0; i < P.length; i += 9) if (N[i + 1] > -0.97 || N[i + 4] > -0.97 || N[i + 7] > -0.97) for (let k = 0; k < 9; k++) { seen.p.push(P[i + k]); seen.n.push(N[i + k]); }
  paint.p = seen.p; paint.n = seen.n; paint.uv = [];
  for (const [x0, x1, z0, z1] of [[-0.6, 0.6, F + 0.1, R - 0.1], [0.6, 0.8, -zs, zs], [0.6, 0.72, F + 0.22, -zs - 0.7],
    [0.6, 0.76, zs + 0.7, R - 0.16]]) for (const m of x0 < 0 ? [1] : [1, -1]) {
    const a = m > 0 ? x0 : -x1, b = m > 0 ? x1 : -x0; pal.add(quad([a, y, z0], [b, y, z0], [b, y + 0.015, z1], [a, y + 0.015, z1]).pal('well'));
  }
}
// puts a wheel of the car's own in the shared one's place
export function fit(car, soup) {
  const g = soup.toGeometry();
  for (const k in car.wheels) { const m = car.wheels[k].spin.children[0]; car.triangles += soup.tris - m.geometry.attributes.position.count / 3; m.geometry = g; }
  return car;
}

export const buildEvo6 = () => fit(classic({
  id: 'evo6',
  dims: { length: 4.35, width: 1.77, height: 1.415, wheelbase: 2.51, track: 1.53, wheelRadius: 0.317 }, fo: 0.895,
  body: (F, R) => ({
    dzMax: 0.09, ds: 0.08,
    top: [[F, 0.42], [F + 0.012, 0.535, 0.03], [F + 0.05, 0.587, 0], [F + 0.1, 0.602, 0], [F + 0.15, 0.735, 0.035], [F + 0.34, 0.795, 0.12], [-1.25, 0.878, 0.2], [-0.78, 0.94, 0.03],
      [-0.13, 1.345, 0.14], [0.18, 1.404, 0.25], [0.55, 1.411, 0.3], [0.87, 1.376, 0.2], [1.41, 1.052, 0.05], [1.6, 1.045, 0.05], [R - 0.12, 1.056, 0.04], [R - 0.075, 0.93, 0],
        [R - 0.06, 0.66, 0], [R - 0.012, 0.61, 0.02], [R, 0.45]],
    bottom: [[F, 0.42], [F + 0.012, 0.26, 0.03], [F + 0.05, 0.165, 0.03], [-1.6, 0.16, 0.05], ...steps(0.62, 0.98, 0.17, 0.172), [1.5, 0.175, 0.1], [R - 0.12, 0.24, 0.05],
      [R - 0.012, 0.32, 0.03], [R, 0.45]],
    w: [[F, 0.78], [F + 0.25, 0.825], [-1.2, 0.835], [0, 0.838], [1.2, 0.835], [R - 0.3, 0.825], [R, 0.785]],
    yWaist: 0.6, tuck: 0.035, ySill: 0.17, yBelt: [[F, 0.62], [-1.8, 0.75], [-0.75, 0.905], [0.4, 0.93], [1.3, 0.97], [R, 0.97]], sh: 0.035, th: 0.4,
    rr: [[F, 0.05], [-0.8, 0.05], [-0.1, 0.075], [0.8, 0.075], [1.4, 0.05], [R, 0.04]], crown: [[F, 0.02], [-0.8, 0.03], [0, 0.04], [0.9, 0.035], [1.5, 0.02], [R, 0.015]],
    bow: [[F, 0.2], [F + 0.3, 0.12], [-0.75, 0.13], [0, 0.05], [0.5, 0], [1.0, 0.05], [1.5, 0.08], [R - 0.2, 0.1], [R, 0.15]], bowN: [[F, 2.6], [-0.6, 2.2], [1, 2.4], [R, 3]],
  }),
  shape: (raw) => {
    swell(raw, (z, y) => 0.052 * (Math.min(sm((z + 2.04) / 0.46), sm((-0.72 - z) / 0.17)) * sm((0.86 - y) / 0.17) + Math.min(sm((z - 0.64) / 0.28),
      sm((2.04 - z) / 0.42)) * sm((0.88 - y) / 0.17)));
    bulge(raw, 0.7, (x, z) => 0.016 * sm((0.47 - Math.abs(x)) / 0.09) * sm((z + 1.95) / 0.15) * sm((-0.8 - z) / 0.2));
  },
  arch: { f: 0.345, y: 0.33 },
  frame: 'rubber', frameW: 0.016, gutter: null, sideR: 0.03,
  side: [[[-0.61, 0.937], [0.27, 0.955], [0.27, 1.31], [0.05, 1.305], [-0.06, 1.272]], [[0.35, 0.957], [0.98, 0.985], [1.0, 1.02], [0.8, 1.25], [0.68, 1.3], [0.35, 1.312]]],
  posts: [[0.8, 0.96, 0.818, 1.26], [0.262, 0.95, 0.358, 1.322]],
  ws: [0.67, -0.72, 0.53, -0.12], rw: [0.53, 0.9, 0.62, 1.37],
  lines: [[[-0.7, 0.24], [-0.74, 0.55], [-0.69, 0.92]], [[0.31, 0.24], [0.31, 0.95]], [[-0.7, 0.24], [0.31, 0.24]], [[0.31, 0.24], [0.84, 0.24], [0.88, 0.45], [1.0, 0.68],
    [1.05, 0.98]],
    [[-1.98, 0.6], [-1.78, 0.6], [-1.61, 0.36]]],
  linesTop: [[[0.68, -1.84], [0.74, -1.2], [0.72, -0.76]], [[0, -0.76], [0.72, -0.76]], [[0.64, 1.46], [0.66, 2.06]]],
  linesRear: [[[0.66, 1.03], [0.53, 0.95], [0.4, 0.695], [0, 0.695]]],
  over: [['whitealloy', 'side', [[-0.86, 0.17], [-0.3, 0.17], [0.0, 0.66], [-0.8, 0.5], [-0.9, 0.4]]], ['gunmetal', 'side', [[-0.26, 0.17], [-0.16, 0.17], [0.16, 0.69], [0.05, 0.67]]],
    ['whitealloy', 'side', [[-0.12, 0.17], [0.06, 0.17], [0.4, 0.73], [0.2, 0.695]]], ['gunmetal', 'side', [[0.1, 0.17], [0.16, 0.17], [0.52, 0.75], [0.44, 0.737]]]],
  heads: [{ poly: [[0.36, 0.614], [0.765, 0.632], [0.79, 0.735], [0.65, 0.752], [0.36, 0.705]] }],
  tails: [['gloss', [[0.405, 0.697], [0.762, 0.697], [0.762, 0.948], [0.543, 0.948]], 0.02], ['art', [[0.42, 0.705], [0.766, 0.705], [0.766, 0.94], [0.55, 0.94]], 0.02]],
  sideBits: [['plastic', [[-0.62, 0.93], [-0.49, 0.933], [-0.49, 1.03]]]],
  plate: { f: 0.42, fo: 0.012, fx: 0.27, r: 0.5, text: 'EVO-060', w: 0.44 },
  mirror: { z: -0.55, y: 0.95, w: 0.21, h: 0.135, out: 0.11, c: 'paint' },
  name: { at: [0.14, 0.86, 0.46, 0.9] },
  art: {
    grille: (g, w, h) => {      // the intercooler: bright rows of fins between flat tubes
      g.fillStyle = '#8d9499'; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 19) { g.fillStyle = '#e6eaec'; g.fillRect(0, y, w, 7); g.fillStyle = '#4c5156'; for (let x = 0; x < w; x += 8) g.fillRect(x, y + 8, 4, 10); }
      const v = g.createLinearGradient(0, 0, 0, h); v.addColorStop(0, 'rgba(0,0,0,0.75)'); v.addColorStop(0.35, 'rgba(0,0,0,0.12)'); v.addColorStop(1, 'rgba(0,0,0,0.3)');
        g.fillStyle = v; g.fillRect(0, 0, w, h);
    },
    lamp: (g, w, h) => {      // clear glass, inner end at the left: the high beam, the dipped beam, the winker
      g.fillStyle = '#9aa3aa'; g.fillRect(0, 0, w, h); const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#d9e0e4'); l.addColorStop(1, '#737c84'); g.fillStyle = l;
        g.fillRect(0, 0, w, h);
      for (const [x, y, r] of [[w * 0.24, h * 0.64, h * 0.27], [w * 0.55, h * 0.56, h * 0.33]]) {
        g.fillStyle = '#2b3036'; g.beginPath(); g.arc(x, y, r * 1.12, 0, 7); g.fill(); const q = g.createRadialGradient(x - r * 0.2, y - r * 0.3, 1, x, y, r);
          q.addColorStop(0, '#ffffff'); q.addColorStop(0.4, '#e3eaee'); q.addColorStop(1, '#7c868e');
        g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
      }
      g.fillStyle = '#e6d9c6'; g.fillRect(w * 0.82, 0, w * 0.18, h); g.strokeStyle = '#3a4046'; g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.8, 0); g.lineTo(w * 0.82, h); g.stroke();
    },
    tail: (g, w, h) => {      // inner end at the left
      g.fillStyle = '#7d060b'; g.fillRect(0, 0, w, h); g.fillStyle = '#e4e4e2'; g.fillRect(0, h * 0.66, w * 0.68, h * 0.34); g.strokeStyle = 'rgba(60,64,70,0.35)'; g.lineWidth = 2;
      for (let x = 4; x < w * 0.68; x += 7) { g.beginPath(); g.moveTo(x, h * 0.66); g.lineTo(x, h); g.stroke(); }
      g.strokeStyle = '#3a0306'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, h * 0.65); g.lineTo(w * 0.68, h * 0.65); g.lineTo(w * 0.68, h); g.stroke();
      for (const [x, y, q] of [[0.79, 0.36, 0.25], [0.45, 0.38, 0.19]]) { g.fillStyle = '#5e0408'; g.beginPath(); g.arc(w * x, h * y, h * q * 1.15, 0, 7); g.fill();
        g.fillStyle = '#e4262a'; g.beginPath(); g.arc(w * x, h * y, h * q, 0, 7); g.fill(); }
    },
    name: (g, w, h) => { g.fillStyle = '#e6e8ea'; g.font = `italic bold ${h * 0.72}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('EVOLUTION VI', w / 2, h / 2, w * 0.98); },
  },
  extra: (ctx) => {
    const { paint, pal, dc, pr, raw, F, R, HZ } = ctx;
    floor(ctx, 0.185, 0.89);
    // the nose: the big mouth with the intercooler, a duct at each corner, the slim grille in two halves
    opening(ctx, rpoly([[-0.5, 0.19], [0.5, 0.19], [0.56, 0.3], [0.5, 0.475], [-0.5, 0.475], [-0.56, 0.3]], 0.04, 3), 0.08, { uv: CELL.grille.uv, lean: 0.96 });
    for (const m of [1, -1]) {
      opening(ctx, rpoly([[0.63 * m, 0.24], [0.74 * m, 0.27], [0.76 * m, 0.42], [0.62 * m, 0.4]], 0.02, 3), 0.02);
      opening(ctx, rpoly([[0.035 * m, 0.62], [0.335 * m, 0.62], [0.335 * m, 0.698], [0.05 * m, 0.69]], 0.012, 2), 0.03);
    }
    const chin = planLine(raw, 0.2, -HZ, -1, 0, 80, 60);
    pal.add(sweep(chin, 0.168, [[-0.03, -0.012], [0.026, -0.012], [0.028, 0.002], [-0.03, 0.012]], { s1: chin.where((p) => p.z - (F + 0.42)),
      n: 14, taper: (u) => 1 - 0.7 * u * u }).pal('bumper').sym());
    // the bonnet: the big vent with its slats, two small ones behind it
    const top = (p, r, c, o = 0.004) => pal.add(dc.top(rpoly(p, r, 2), { offset: o, minFacing: 0.2 }).pal(c));
    top([[-0.31, -1.63], [0.31, -1.63], [0.26, -1.36], [-0.26, -1.36]], 0.03, 'well');
    for (let k = 0; k < 4; k++) { const z = -1.585 + 0.06 * k, x = 0.285 - 0.01 * k; paint.add(box(x * 2, 0.005, 0.03, { p: [0, pr.topY(0, z) + 0.004, z], r: [-0.22, 0, 0] })); }
    top([[0.24, -1.14], [0.42, -1.14], [0.42, -1.04], [0.27, -1.04]], 0.012, 'well'); top([[-0.42, -1.14], [-0.24, -1.14], [-0.27, -1.04], [-0.42, -1.04]], 0.012, 'well');
    // the sills
    const sill = sideLine(raw, 0.25, -0.88, 0.86, 16);
    paint.add(sweep(sill, 0.2, [[-0.03, -0.034], [0.02, -0.03], [0.025, 0.0], [0.002, 0.045], [-0.02, 0.05]], { n: 14, taper: (u) => Math.min(1, u * 9, (1 - u) * 9) }).sym());
    // the tail: the dark underside of the bumper, reflectors, the wing on its two posts
    const back = (p, r, c) => pal.add(dc.rear(rpoly(p, r, 2), { offset: 0.004, minFacing: -0.2, filter: (v) => v[2] > R - 0.4 }).pal(c));
    back([[-0.56, 0.2], [0.56, 0.2], [0.5, 0.36], [-0.5, 0.36]], 0.03, 'bumper'); back([[0.6, 0.36], [0.72, 0.36], [0.72, 0.395], [0.6, 0.395]], 0.006, 'reflector');
      back([[-0.72, 0.36], [-0.6, 0.36], [-0.6, 0.395], [-0.72, 0.395]], 0.006, 'reflector');
    for (const m of [1, -1]) paint.add(slab([[1.72, 1.03], [1.95, 1.035], [2.07, 1.24], [2.105, 1.33], [2.1, 1.352], [1.9, 1.35], [1.86, 1.31], [1.83, 1.22]],
      0.655 * m, 0.036, null, 0.008));
    paint.add(wing({ w: 1.31, z: 1.995, y: 1.325, chord: 0.235, t: 0.034, tilt: 0.1 }), wing({ w: 1.29, z: 1.955, y: 1.15, chord: 0.15, t: 0.022, tilt: 0.14 }));
    for (const z of [-HZ, HZ]) paint.add(flare(pr, z, 0.33, 0.345, { r1: 0.372, out: 0.009, a0: -14, a1: 194, n: 20 }));
    for (const [z, y] of [[0.2, 0.83], [0.94, 0.86]]) paint.add(blob(0.022, 0.03, 0.15, { p: [pr.sideX(z, y) + 0.008, y, z] }, null, 4, 5).sym());
    pal.add(cyl(0.05, 0.05, 0.26, 20, { p: [0.42, 0.262, R - 0.12], r: [Math.PI / 2, 0, 0] }, 'steel', true), cyl(0.045, 0.045, 0.01, 18, { p: [0.42, 0.262, R - 0.02],
      r: [Math.PI / 2, 0, 0] }, 'well'));
  },
  wheel: { style: 'steel', holes: 0, cap: null },
  paint: 0xc80d14,
}), slimWheel({ R: 0.317, width: 0.22, rimR: 0.222, n: 12, pal: 'whitealloy' }));
