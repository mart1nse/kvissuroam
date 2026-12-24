// Ford Mustang 1967, the fastback: 4.66 x 1.80 x 1.31 m, wheelbase 2.74. A long bonnet and a short tail, the roof falling in one line to the boot's
// edge, slats where a rear side window would be, a deep square mouth, scoops behind the doors, a hollow tail with three upright lamps a side.
import { classic, Soup, box, blob, cyl, stroke, rpoly, rect, grow, fromGeo, THREE, CELL } from './classic.js';
import { keyed, smooth, clipSoup } from '../kit.js';

// moves the shell's corners and works its light out anew, sharp where two faces meet at more than `deg`
function reform(s, f, deg = 38) {
  const P = s.p, N = s.n, m = new Map(), lim = Math.cos(deg * Math.PI / 180), F = new Float32Array(P.length), L = [];
  for (let i = 0; i < P.length; i += 3) { const q = f(Math.abs(P[i]), P[i + 1], P[i + 2]); P[i] = Math.sign(P[i]) * q[0]; P[i + 1] = q[1]; P[i + 2] = q[2]; }
  for (let i = 0; i < P.length; i += 9) {
    const a = P[i + 3] - P[i], b = P[i + 4] - P[i + 1], c = P[i + 5] - P[i + 2], d = P[i + 6] - P[i], e = P[i + 7] - P[i + 1], g = P[i + 8] - P[i + 2], x = b * g - c * e, y = c * d - a * g, z = a * e - b * d;
    F[i] = x; F[i + 1] = y; F[i + 2] = z; const l = Math.sqrt(x * x + y * y + z * z) || 1; L.push(l);
    for (let k = 0; k < 9; k += 3) { const w = `${Math.round(P[i + k] * 2e4)},${Math.round(P[i + k + 1] * 2e4)},${Math.round(P[i + k + 2] * 2e4)}`; (m.get(w) || m.set(w, []).get(w)).push(i, i + k); }
  }
  for (const q of m.values()) for (let a = 0; a < q.length; a += 2) {
    const i = q[a], v = q[a + 1]; let x = 0, y = 0, z = 0;
    for (let b = 0; b < q.length; b += 2) { const j = q[b]; if (F[i] * F[j] + F[i + 1] * F[j + 1] + F[i + 2] * F[j + 2] >= lim * L[i / 9] * L[j / 9]) { x += F[j]; y += F[j + 1]; z += F[j + 2]; } }
    const l = Math.sqrt(x * x + y * y + z * z); if (l > 1e-12) { N[v] = x / l; N[v + 1] = y / l; N[v + 2] = z / l; }
  }
}
// a smooth sheet through rows of points; `flip` turns it over
function skin(rows, pal = null, flip = false) {
  const n = rows[0].length, g = new THREE.BufferGeometry(), I = [];
  g.setAttribute('position', new THREE.Float32BufferAttribute(rows.flat(2), 3));
  for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < n - 1; k++) { const a = i * n + k, b = a + 1, c = a + n, d = c + 1; I.push(...(flip ? [a, b, c, b, d, c] : [a, c, b, b, c, d])); }
  g.setIndex(I); g.computeVertexNormals();
  return fromGeo(g, null, pal);
}

// a frame `w` wide round a polygon, as pieces
const ring = (q, w) => { const o = grow(q, w); return q.map((p, i) => { const k = (i + 1) % q.length; return [p, q[k], o[k], o[i]]; }); };

const F0 = -2.2, R0 = 2.36, TAIL = keyed([[0.5, 0], [0.6, 0.6], [0.7, 1], [0.79, 0.9], [0.9, 0]]);      // the body's ends inside the bumpers; how hollow the tail is
const MOUTH = [[-0.575, 0.525], [0.575, 0.525], [0.54, 0.795], [-0.54, 0.795]], LX = 0.713, LY = 0.665;      // the mouth's corners, a lamp's middle
const BELT = [[F0, 0.83], [-1.2, 0.875], [-0.4, 0.9], [0.55, 0.9], [1.1, 0.95], [1.6, 0.95], [R0, 0.9]], belt = keyed(BELT);
// a hole through a skin, seen from the front: the convex polygon `q`, run round anticlockwise, cut out edge by edge
function hole(s, q) {
  const out = new Soup(), P = s.p, [ax, ay, bx, by] = [q.map((c) => c[0]), q.map((c) => c[1])].map((l) => [Math.min(...l), Math.max(...l)]).reduce((a, b) => [a[0], b[0], a[1], b[1]]); let near = new Soup();
  for (let i = 0; i < P.length; i += 9) {
    const far = Math.max(P[i], P[i + 3], P[i + 6]) < ax || Math.min(P[i], P[i + 3], P[i + 6]) > bx || Math.max(P[i + 1], P[i + 4], P[i + 7]) < ay || Math.min(P[i + 1], P[i + 4], P[i + 7]) > by, to = far ? out : near;
    for (let k = i; k < i + 9; k++) { to.p.push(P[k]); to.n.push(s.n[k]); }
  }
  q.forEach(([x, y], i) => { const [u, v] = q[(i + 1) % q.length], f = (p) => (p[0] - x) * (v - y) - (p[1] - y) * (u - x); out.add(clipSoup(near, f)); near = clipSoup(near, (p) => -f(p)); });
  return out;
}
const inside = (q, a, b) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > b) !== (q[j][1] > b) && a < (q[j][0] - q[i][0]) * (b - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]) c = !c; return c; };

export const buildMustang = () => classic({
  id: 'mustang',
  dims: { length: 4.66, width: 1.8, height: 1.31, wheelbase: 2.74, track: 1.47, wheelRadius: 0.32 }, fo: 0.88,
  body: () => ({
    ds: 0.09, dzMax: 0.19,
    top: [[F0, 0.58], [F0 + 0.004, 0.82, 0.02], [F0 + 0.03, 0.865, 0.02], [F0 + 0.4, 0.915, 0.2], [-1.2, 0.955, 0.3], [-0.5, 0.98, 0.02], [0.04, 1.255, 0.14], [0.36, 1.31, 0.3], [0.78, 1.29, 0.35], [1.3, 1.16, 0.4],
      [1.82, 1.0, 0.25], [2.1, 0.965, 0.1], [R0 - 0.03, 0.97, 0.02], [R0 - 0.004, 0.9, 0.02], [R0, 0.56]],
    bottom: [[F0, 0.58], [F0 + 0.004, 0.42, 0.03], [F0 + 0.12, 0.27, 0.06], [-1.2, 0.22, 0.1], [1.2, 0.22, 0.1], [2.0, 0.27, 0.1], [R0 - 0.06, 0.36, 0.05], [R0 - 0.004, 0.46, 0.03], [R0, 0.56]],
    w: [[F0, 0.83], [F0 + 0.3, 0.87], [-1.37, 0.885], [-0.4, 0.875], [0.5, 0.87], [1.3, 0.9], [1.9, 0.89], [R0, 0.85]],
    yWaist: 0.6, tuck: 0.085, ySill: 0.22, yBelt: BELT, sh: [[F0, 0.03], [0.5, 0.04], [1.4, 0.04], [R0, 0.03]], ledge: 0.03, ledgeH: 0.035,
    th: 0.42, thc: 0.3, rr: [[F0, 0.035], [-0.6, 0.045], [0, 0.08], [0.8, 0.09], [1.5, 0.07], [2.0, 0.04], [R0, 0.03]], crown: [[F0, 0.012], [-0.6, 0.025], [0, 0.035], [1.2, 0.035], [2.0, 0.015], [R0, 0.01]],
    bow: [[F0, 0.05], [-1.3, 0.08], [-0.5, 0.13], [-0.2, 0.06], [0, 0], [0.6, 0], [1.2, 0.02], [1.8, 0.05], [2.1, 0.02], [2.3, 0], [R0, 0]], bowN: 3,
  }),
  shape: (raw) => reform(raw, (x, y, z) => {
    // the nose leans forward over the mouth
    if (z < F0 + 0.3) return [x, y, z + 0.085 * smooth((0.8 - y) / 0.36) * smooth((F0 + 0.3 - z) / 0.25)];
    // the flanks are pressed in between two lines that run from the front wheel to the scoops
    if (z > -1.0 && z < 1.0 && x > 0.6 && y < 0.88) {
      const k = smooth((z + 1.0) / 1.3) * smooth((1.0 - z) / 0.12), u = (y - 0.6) / (belt(z) - 0.6), v = Math.min(1, Math.max(0, (y - 0.43) / 0.11)) * Math.min(1, Math.max(0, (0.62 - u) / 0.24));
      return [x - 0.04 * k * v, y, z];
    }
    // the tail is hollow between the wings
    if (z > R0 - 0.12) return [x, y, z - (0.055 * TAIL(y) * smooth((0.78 - x) / 0.06) + 0.05 * (x / 0.85) ** 4) * smooth((z - R0 + 0.12) / 0.08)];
    return [x, y, z];
  }, 40),
  arch: { f: 0.365, y: 0.345, r: 0.36 }, side: [], ws: null, rw: null, wipers: false,
  over: [['whitealloy', 'top', [0, 1].flatMap((i) => [[F0 - 0.02, -0.4], [-0.1, 2.35]].map(([a, b]) => rect(i ? 0.035 : -0.255, a, i ? 0.255 : -0.035, b))), { minFacing: 0.1, filter: (v) => v[1] > 0.84 }]],
  lines: [[[-0.44, 0.25], [-0.46, 0.6], [-0.42, 0.92]], [[0.74, 0.25], [0.76, 0.6], [0.74, 0.93]], [[-0.44, 0.25], [0.74, 0.25]]],
  linesTop: [[[0.72, F0 + 0.1], [0.72, -0.56]], [[0.66, 1.86], [0.66, 2.3]], [[0, 1.86], [0.66, 1.86]]],
  strips: [[[[-0.98, 0.235], [0.98, 0.235]], 0.028]], handles: [[0.6, 0.86]],
  bumperF: { y: 0.45, h: 0.075, out: 0.05, wrap: 0.42, n: 16 }, bumperR: { y: 0.49, h: 0.075, out: 0.05, wrap: 0.45, n: 16, over: [0.42] },
  heads: [{ x: LX, y: LY, r: 0.081, in: 0.03, deep: 0.03 }],
  frontBits: [['lens', [[0.42, 0.33], [0.56, 0.33], [0.56, 0.375], [0.42, 0.375]]]],
  plate: { f: 0.35, fo: 0.02, r: 0.38, ro: 0.01, text: 'MUS-067', black: true, w: 0.36 }, mirror: { z: -0.3, y: 0.93, w: 0.12, h: 0.08, out: 0.08 },
  extra: (c) => {
    const { pal, paint, glass, atlas, dc, pr } = c, bright = (s) => pal.add(s.pal('chrome'));
    // the windows: the door's, the screen, the long rear one lying in the roof's fall
    const arc = (zc, b, w) => { const o = []; for (let i = -6; i <= 6; i++) { const x = i / 6; o.push([x * w, zc + b * Math.abs(x) ** 2.6]); } return o; };
    const door = rpoly([[-0.35, 0.95], [0.8, 0.965], [0.74, 1.12], [0.62, 1.225], [0.2, 1.235], [0.1, 1.21], [-0.2, 1.05]], 0.03, 3);
    glass.add(dc.side(door, { offset: 0.004 }).sym()); bright(dc.side([...ring(door, 0.015), ...stroke([[-0.04, 0.955], [-0.03, 1.13]], 0.014)], { offset: 0.008 }).sym());
    const panes = [[...arc(-0.49, 0.12, 0.72), ...arc(0.06, 0.015, 0.56).reverse()], [...arc(1.02, 0.02, 0.5), ...arc(1.74, -0.04, 0.56).reverse()]];
    for (const q of panes) {
      glass.add(dc.top(q, { offset: 0.004, minFacing: 0.05 })); bright(dc.top(ring(q, 0.016), { offset: 0.007, minFacing: 0.02 }));
    }
    // what lies under the glass goes, and the floor is a plain one
    const open = new Soup(), P = paint.p, N = paint.n, all = (i, f) => f(i) && f(i + 3) && f(i + 6);
    const under = (i) => (N[i] ** 2 > 0.1 && all(i, (k) => inside(door, P[k + 2], P[k + 1]))) || (N[i + 1] > 0.3 && panes.some((q) => all(i, (k) => inside(q, P[k], P[k + 2]))));
    for (let i = 0; i < P.length; i += 9) if (P[i + 1] <= 0.94 ? N[i + 1] > -0.98 || Math.abs(P[i]) > 0.66 : !under(i)) for (let k = i; k < i + 9; k++) { open.p.push(P[k]); open.n.push(N[k]); }
    // the mouth: cut out of the nose, dark walls and the grille at its end
    const disc = (sx) => Array.from({ length: 16 }, (_, i) => [sx * LX + Math.cos(i * Math.PI / 8) * 0.1, LY + Math.sin(i * Math.PI / 8) * 0.1]);
    let nose = new Soup(); const body = new Soup(), Q = open.p;
    for (let i = 0; i < Q.length; i += 9) { const to = Q[i + 2] < F0 + 0.25 && open.n[i + 2] < -0.2 ? nose : body; for (let k = i; k < i + 9; k++) { to.p.push(Q[k]); to.n.push(open.n[k]); } }
    nose = hole(hole(hole(nose, MOUTH), disc(1)), disc(-1)); body.add(nose); paint.p = body.p; paint.n = body.n; paint.uv = [];
    paint.add(skin([[-2.07, 0.76, 0.28], [-1.75, 0.76], [-1.74, 0.56], [-1, 0.56], [-0.99, 0.76], [1, 0.76], [1.01, 0.56], [1.73, 0.56], [1.74, 0.76, 0.27], [2.08, 0.76, 0.3]].map(([z, x, y = 0.235]) => [[-x, y, z], [x, y, z]]), null, true));
    const edge = []; for (let i = 0; i < 4; i++) { const a = MOUTH[i], b = MOUTH[(i + 1) % 4]; for (let k = 0; k < 8; k++) edge.push([a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8]); } edge.push(edge[0]);
    pal.add(skin([edge.map(([x, y]) => [x, y, pr.frontZ(x, y) - 0.001]), edge.map(([x, y]) => [x * 0.985, y, F0 + 0.13])], 'plastic'));
    const back = pr.frontZ(LX, LY) + 0.036;
    paint.add(skin([0, 1].map((k) => Array.from({ length: 17 }, (_, i) => { const x = LX + Math.cos(i * Math.PI / 8) * 0.1, y = LY + Math.sin(i * Math.PI / 8) * 0.1; return [x, y, k ? back : pr.frontZ(x, y) - 0.001]; }))).sym());
    const g = fromGeo(new THREE.ShapeGeometry(new THREE.Shape(MOUTH.map(([x, y]) => new THREE.Vector2(x, y)))), { p: [0, 0, F0 + 0.125], r: [0, Math.PI, 0] }); g.uv = []; for (let i = 0; i < g.p.length; i += 3) g.uv.push(0.5 - g.p[i] / 1.18, (g.p[i + 1] - 0.525) / 0.27); atlas.add(g.uvRect(CELL.grille.uv));
    bright(dc.front(ring(MOUTH, 0.014), { offset: 0.004, minFacing: -0.1, filter: (v) => v[2] < F0 + 0.3 }));
    pal.add(box(1.12, 0.014, 0.014, { p: [0, 0.655, F0 + 0.11] }, 'chrome'), box(0.19, 0.012, 0.016, { p: [0, 0.705, F0 + 0.108] }, 'chrome'), box(0.19, 0.012, 0.016, { p: [0, 0.605, F0 + 0.108] }, 'chrome'), box(0.012, 0.112, 0.016, { p: [0.095, 0.655, F0 + 0.108] }, 'chrome').sym());
    // the scoops behind the doors, two over one another, open to the front
    for (const [y0, y1] of [[0.52, 0.64], [0.655, 0.775]]) {
      const rows = [[0.8, 0.052], [0.83, 0.058], [0.89, 0.052], [0.95, 0.032], [1.0, 0.004]].map(([z, o]) => { const q = []; for (let i = 0; i <= 8; i++) { const v = i / 8, y = y0 + (y1 - y0) * v; q.push([pr.sideX(z, y) + o * Math.min(1, smooth(Math.min(v, 1 - v) * 7)) - 0.002, y, z]); } return q; });
      paint.add(skin(rows, null, true).sym());
      const m = rows[0].map(([x, y, z]) => [x - 0.003, y, z + 0.006]), w = rows[0].map(([, y, z]) => [pr.sideX(z, y) - 0.004, y, z + 0.006]); pal.add(skin([w, m], 'well').sym(), skin([w, m], 'well', true).sym());
    }
    // slats in the roof's sides
    const slats = []; for (let i = 0; i < 11; i++) { const z = 0.93 + i * 0.038, t = Math.min(1.2, 1.235 - (z - 0.93) * 0.34); slats.push(...stroke([[z, 0.99], [z - 0.05, t]], 0.013)); }
    pal.add(dc.side(slats, { offset: 0.004 }).pal('line').sym());
    // the tail: three upright lamps a side in bright frames, a round cap between them
    const up = (w, h, d, x, z, c) => fromGeo(new THREE.ExtrudeGeometry(new THREE.Shape(rpoly([[-w, -h], [w, -h], [w, h], [-w, h]], 0.014, 2).map((q) => new THREE.Vector2(...q))), { depth: d, bevelEnabled: true, bevelThickness: 0.005, bevelSize: 0.004, bevelSegments: 1 }), { p: [x, 0.695, z] }, c).sym();
    for (let i = 0; i < 3; i++) { const x = 0.42 + i * 0.1, z = pr.rearZ(x, 0.695); pal.add(up(0.036, 0.104, 0.045, x, z - 0.03, 'chrome'), up(0.024, 0.09, 0.012, x, z + 0.014, 'reflector')); }
    for (const x of [0.47, -0.47]) pal.add(cyl(0.026, 0.026, 0.3, 10, { p: [x, 0.3, R0 - 0.2], r: [Math.PI / 2, 0, 0] }, 'chrome', true), cyl(0.023, 0.023, 0.01, 10, { p: [x, 0.3, R0 - 0.06], r: [Math.PI / 2, 0, 0] }, 'well'));
    const z = pr.rearZ(0, 0.7); pal.add(cyl(0.062, 0.068, 0.03, 22, { p: [0, 0.7, z + 0.012], r: [Math.PI / 2, 0, 0] }, 'chrome'), cyl(0.045, 0.045, 0.006, 20, { p: [0, 0.7, z + 0.029], r: [Math.PI / 2, 0, 0] }, 'gloss'));
  },
  art: {
    grille: (g, w, h) => { g.fillStyle = '#050506'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3c4146'; g.lineWidth = 1.6; for (let y = 0, r = 0; y < h + 8; y += 8, r++) for (let x = (r % 2) * 7; x < w + 14; x += 14) { g.beginPath(); g.ellipse(x, y, 5.5, 4, 0, 0, 7); g.stroke(); } },
  },
  wheel: { style: 'spoke', n: 5, rimR: 0.203, width: 0.19, pal: 'darkalloy', lip: 'chrome', cap: 'chrome', dish: 0.3 },
  paint: 0x17402a, finish: { roughness: 0.3 },
});
