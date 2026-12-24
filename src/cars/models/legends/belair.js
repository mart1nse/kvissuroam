// Chevrolet Bel Air 1957, the two door hardtop: the summer evenings' big cruiser. 5.08 x 1.88 x 1.50 m, wheelbase 2.92. Fins with chrome
// edges, no post between the side windows, a screen that goes round the corners, a gold grille over a bumper with two bullets, white roof.
import { classic, Soup, box, blob, cyl, tube, stroke, rpoly, rect, grow, sweep, lathe, fromGeo, THREE, CELL } from './classic.js';
import { keyed, smooth, probe, clipSoup } from '../kit.js';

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

const FB = -2.25, RB = 2.6;                     // the body's own ends, inside the bumpers
const CREST = keyed([[0.85, 0.965], [1.3, 0.99], [2.0, 1.035], [RB, 1.075]]);      // the line the fins' tops run along
const BELT = [[FB, 0.9], [-0.9, 0.985], [0.4, 0.99], [0.75, 0.965], [1.1, 0.96], [1.7, 0.945], [RB, 0.8]], BOW = [[FB, 0.05], [-1.2, 0.08], [-0.88, 0.14], [-0.6, 0.1], [-0.3, 0.04], [0, 0], [0.6, 0], [1.1, 0.06], [1.62, 0.16], [2.1, 0.05], [2.4, 0], [RB, 0]];
const belt = keyed(BELT), bow = keyed(BOW);
const round = (zc, b, w) => { const o = []; for (let i = -7; i <= 7; i++) { const x = Math.sign(i) * (Math.abs(i) / 7) ** 0.8; o.push([x * w, zc + b * Math.abs(x) ** 2.6]); } return o; };
// over nought where the shell is roof (white): over the belt, between the screen's foot and the rear window's
const isRoof = (v) => { const x = Math.abs(v[0]), y = v[1], z = v[2], b = (x / 0.82) ** 2.6; return y < 0.9 ? -1 : Math.min(y - belt(z) - 0.004 - 0.016 * smooth((z - 0.85) / 0.3), z > 0.9 ? 0.862 - x : 1, 1.6 - 0.155 * b - z, z + 0.82 - 0.15 * b); };
const inside = (q, a, b) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > b) !== (q[j][1] > b) && a < (q[j][0] - q[i][0]) * (b - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]) c = !c; return c; };
const GOLD = '#c9a452', LX = 0.735, LY = 0.83;      // (a lamp's middle)

export const buildBelAir = () => classic({
  id: 'belair',
  dims: { length: 5.08, width: 1.88, height: 1.5, wheelbase: 2.92, track: 1.49, wheelRadius: 0.342 }, fo: 0.86, noseD: 0.55, tailD: 0.7,
  body: () => ({
    ds: 0.1, dzMax: 0.22,
    top: [[FB, 0.56], [FB + 0.004, 0.83, 0.02], [FB + 0.04, 0.9, 0.04], [FB + 0.3, 0.955, 0.12], [-1.5, 0.99], [-0.88, 1.02, 0.02], [-0.66, 1.235, 0.1], [-0.4, 1.405, 0.14], [-0.1, 1.475, 0.2], [0.35, 1.5, 0.35],
      [0.85, 1.485, 0.25], [1.18, 1.41, 0.14], [1.62, 1.015, 0.05], [2.0, 0.98, 0.1], [2.36, 0.9, 0.12], [RB - 0.1, 0.8, 0.05], [RB - 0.004, 0.64, 0.03], [RB, 0.56]],
    bottom: [[FB, 0.56], [FB + 0.004, 0.42, 0.03], [FB + 0.1, 0.31, 0.05], [-1.3, 0.27, 0.1], [1.3, 0.27, 0.1], [2.3, 0.34, 0.1], [RB - 0.02, 0.4, 0.04], [RB, 0.56]],
    w: [[FB, 0.87], [FB + 0.25, 0.905], [-1.4, 0.925], [0, 0.93], [1.4, 0.94], [2.2, 0.935], [RB, 0.92]],
    yWaist: 0.64, tuck: 0.075, ySill: 0.27, yBelt: BELT, sh: 0.045, ledge: 0.045, ledgeH: 0.035, th: 0.3, thc: 0.25,
    rr: [[FB, 0.06], [-0.95, 0.06], [-0.4, 0.1], [0.9, 0.1], [1.6, 0.06], [1.8, 0.04], [RB, 0.035]], crown: [[FB, 0.02], [-0.95, 0.03], [0, 0.045], [1.2, 0.04], [1.8, 0.02], [RB, 0.015]], bow: BOW, bowN: 3,
  }),
  shape: (raw) => {
    const pr = probe(raw), top = keyed([[1.6, belt(1.6)], ...[1.75, 1.9, 2.05, 2.2, 2.35, 2.45, 2.52, 2.56, 2.585].map((z) => [z, pr.topY(0.8, z)]), [RB, 0.6]]);
    reform(raw, (x, y, z) => {
      // the fins: the flanks' upper edges go on up to one straight line, and lean back over the lamps
      if (z > 0.8) {
        const k = smooth((z - 1.62) / 0.3), a = smooth((x - (0.845 - 0.13 * k)) / (0.03 + 0.11 * k)), e = z < 1.6 ? belt(z) : top(z), f = (y - 0.3) / (e - 0.3);
        const d = Math.max(0, CREST(z) - e) * a * smooth((f - 0.45) / 0.55) * smooth((RB - 0.0005 - z) / 0.003);
        return [x, y + d, z - 0.045 * (x / 0.9) ** 3 * smooth((z - 2.3) / 0.3) + 0.13 * a * k * smooth((y + d - 0.72) / 0.36) * smooth((z - 2.1) / 0.4)];
      }
      // the front wings stand over the bonnet, two soft ridges on it
      if (z < -0.9 && y > 0.8) {
        const k = smooth((-0.9 - z) / 0.4), v = smooth((y - 0.82) / 0.08);
        return [x, y + k * v * (0.045 * smooth((x - 0.56) / 0.14) + 0.016 * Math.exp(-(((x - 0.34) / 0.06) ** 2))), z];
      }
      return [x, y, z];
    });
  },
  arch: { f: 0.385, y: 0.365, r: 0.365, yr: 0.335 }, side: [], ws: null, rw: null, wipers: false,
  lines: [[[-0.74, 0.3], [-0.76, 0.7], [-0.72, 0.97]], [[0.52, 0.3], [0.52, 1.0]], [[-0.74, 0.3], [0.52, 0.3]]],
  linesTop: [[[0.6, FB + 0.1], [0.64, -0.92]], [[0.62, 1.75], [0.61, 2.45]]],
  handles: [[0.36, 0.87]],
  bumperF: { y: 0.4, h: 0.15, out: 0.07, wrap: 0.44, n: 16 }, bumperR: { y: 0.42, h: 0.14, out: 0.08, wrap: 0.6, n: 16, over: [0.46] },
  heads: [{ x: LX, y: LY, r: 0.086, in: -0.03, deep: 0.05 }],
  tailsRound: [[0.845, 0.7, 0.052], [0.845, 0.575, 0.036, 'lens']],
  plate: { f: 0.385, fo: 0.095, r: 0.555, ro: 0.03, text: 'BEL-057', black: true, w: 0.36 },
  mirror: { z: -0.6, y: 0.97, w: 0.11, h: 0.075, out: 0.07 },
  extra: (c) => {
    const { pal, paint, glass, atlas, dc, pr } = c, own = { filter: (v) => v[0] > 0 }, bright = (s) => pal.add(s.pal('chrome'));
    // the windows in their bright frames; the screen and the rear window go round their corners
    const door = rpoly([[-0.45, 1.03], [1.2, 1.02], [1.21, 1.1], [1.05, 1.33], [0.92, 1.38], [-0.2, 1.38], [-0.35, 1.32], [-0.44, 1.18]], 0.05, 3), wrap = [[-0.73, 1.035], [-0.47, 1.03], [-0.46, 1.18], [-0.37, 1.33], [-0.3, 1.38], [-0.6, 1.38]];
    const panes = [[...round(-0.875, 0.15, 0.84), ...round(-0.33, 0.05, 0.72).reverse()], [...round(1.17, -0.06, 0.66), ...round(1.6, -0.15, 0.775).reverse()]];
    glass.add(dc.side(door, { offset: 0.004 }).sym(), dc.side(wrap, { offset: 0.004, minFacing: 0.05 }).sym());
    bright(dc.side([...ring(door, 0.02), ...stroke([[-0.24, 1.03], [-0.22, 1.375]], 0.014), ...stroke([[0.51, 1.02], [0.51, 1.375]], 0.018), ...stroke([[-0.745, 1.023], [-0.46, 1.02]], 0.026)], { offset: 0.009 }).sym());
    for (const q of panes) { glass.add(dc.top(q, { offset: 0.004, minFacing: 0.05 })); bright(dc.top(ring(q, 0.018).filter((_, i) => q !== panes[0] || ![14, 15, 28, 29].includes(i)), { offset: 0.006, minFacing: q === panes[0] ? 0.42 : 0.02, filter: (v) => v[1] > 0.96 })); }
    bright(tube([[-0.47, 1.0], [-0.462, 1.1], [-0.445, 1.2], [-0.385, 1.3], [-0.3, 1.365], [-0.18, 1.395]].map(([z, y]) => [pr.sideX(z, y) - (z > -0.2 ? 0.024 : 0.004), y, z]), 0.019, null, 'chrome', 5).sym());      // (the pillar)
    // the white roof is the shell's own skin in another colour, and what lies under the glass goes, the floor too
    const open = new Soup(), P = paint.p, N = paint.n, under = (i) => {
      const nx = Math.abs(N[i] + N[i + 3] + N[i + 6]) / 3, ny = (N[i + 1] + N[i + 4] + N[i + 7]) / 3, all = (f) => f(i) && f(i + 3) && f(i + 6);
      return (nx > 0.3 && (all((k) => inside(door, P[k + 2], P[k + 1])) || all((k) => inside(wrap, P[k + 2], P[k + 1])))) || (ny > 0.2 && panes.some((q) => all((k) => P[k + 1] > 1 && inside(q, P[k], P[k + 2]))));
    };
    for (let i = 0; i < P.length; i += 9) if (P[i + 1] <= 1 ? N[i + 1] > -0.98 || Math.abs(P[i]) > 0.7 : !under(i)) for (let k = i; k < i + 9; k++) { open.p.push(P[k]); open.n.push(N[k]); }
    const rest = clipSoup(open, (v) => -isRoof(v)); paint.p = rest.p; paint.n = rest.n; paint.uv = []; pal.add(clipSoup(open, isRoof).pal('whitealloy'));
    paint.add(skin([[-2.17, 0.8, 0.315], [-1.87, 0.8], [-1.86, 0.6], [-1.06, 0.6], [-1.05, 0.8], [1.07, 0.8], [1.08, 0.6], [1.84, 0.6], [1.85, 0.8, 0.315], [2.4, 0.8, 0.36]].map(([z, x, y = 0.285]) => [[-x, y, z], [x, y, z]]), null, true));      // (a plain floor, for the shadow)
    // one bright line along the belt and up the fins' crests, the fins' rear edges bright too
    const crest = [];
    for (let i = 0; i <= 11; i++) { const z = -0.7 + (RB + 0.782) * i / 11, y = z < 0.9 ? belt(z) : Math.max(belt(z), CREST(z - 0.085 * smooth((z - 2.1) / 0.4)) - 0.009); crest.push([(pr.sideX(z, y - 0.02) || 0.9) - (i ? 0.006 : 0.03), y, z]); }
    bright(tube(crest, 0.014, null, 'chrome', 5).sym());
    bright(dc.rear([[0.8, 0.63], [0.96, 0.63], [0.96, 1.1], [0.84, 1.1]], { offset: 0.004, minFacing: 0.35, filter: (v) => v[2] > RB - 0.12 }).sym());
    // the spear along the flank, and the ribbed bright panel it opens into
    const low = [[-2.1, 0.8], [-1.0, 0.775], [0.1, 0.735], [1.2, 0.69], [2.55, 0.625]], up = [[0.02, 0.738], [0.5, 0.78], [0.95, 0.865], [1.2, 0.885], [2.62, 0.9]];
    const q = dc.side([...low.slice(2), ...up.slice().reverse()], { offset: 0.004, minFacing: 0.4, ...own }).uvRect(CELL.tail.uv); atlas.add(q, q.mirrored());
    for (const l of [low, up]) pal.add(dc.side(stroke(l, 0.028), { offset: 0.008, minFacing: 0.3, ...own }).pal('polished').sym());
    // the bumpers' ends go up round the corners; two slim rockets on the bonnet
    for (const [ln, y, h, zz, dir] of [[c.lineF, 0.5, 0.05, FB + 0.34, -1], [c.lineR, 0.525, 0.045, RB - 0.3, 1]]) {
      const s0 = ln.where((p) => p.x - 0.7), s1 = ln.where((p) => dir * (zz - p.z));
      bright(sweep(ln, y, [[-0.03, -h], [0.045, -h], [0.06, 0], [0.05, h * 0.7], [0.02, h * 1.1], [-0.03, h * 1.1]], { s0, s1, n: 12, taper: (u) => 0.35 + 0.65 * Math.min(1, u / 0.12, (1 - u) / 0.12) }).sym());
    }
    pal.add(blob(0.05, 0.045, 0.34, { p: [0.34, pr.topY(0.34, -1.98) + 0.008, -1.98], r: [-0.05, 0, 0] }, 'chrome', 2, 5).sym());
    const word = dc.side(rect(2.1, 0.78, 2.42, 0.845), { offset: 0.0055, ...own }), left = word.clone().mirrored(); word._fillUV(); for (let i = 0; i < word.uv.length; i += 2) word.uv[i] = 1 - word.uv[i];
    atlas.add(word.uvRect(CELL.name.uv), left.uvRect(CELL.name.uv));
    // the wings' ends as hoods over the lamps
    const hood = [[0.12, 0.12, 0], [0.122, 0.03, 0.3], [0.119, -0.016, 0.9], [0.112, -0.022, 1], [0.105, -0.016, 0.9], [0.101, 0.03, 0]].map(([r, z, k]) => {
      const o = []; for (let i = 0; i <= 18; i++) { const a = i / 18 * Math.PI * 2, s = Math.sin(a); o.push([LX + Math.cos(a) * r, LY + s * r, FB + z - 0.048 * k * smooth((s + 0.4) / 1.4)]); } return o;
    });
    paint.add(skin(hood).sym());
    // the mouth: gold mesh in a bright frame, a bar with two small lamps, two bullets with rubber tips
    const mouth = rpoly([[-0.8, 0.47], [0.8, 0.47], [0.815, 0.64], [0.6, 0.735], [-0.6, 0.735], [-0.815, 0.64]], 0.05, 4), ff = { filter: (v) => v[2] < FB + 0.4 };
    atlas.add(dc.front(mouth, { offset: 0.006, minFacing: -0.1, ...ff }).uvRect(CELL.grille.uv)); bright(dc.front(ring(mouth, 0.03), { offset: 0.01, minFacing: -0.1, ...ff }));
    pal.add(cyl(0.019, 0.019, 1.3, 8, { p: [0, 0.615, FB - 0.02], r: [0, 0, Math.PI / 2] }, 'chrome'));
    pal.add(cyl(0.05, 0.056, 0.05, 18, { p: [0.655, 0.6, FB - 0.02], r: [-Math.PI / 2, 0, 0] }, 'chrome').sym(), blob(0.082, 0.082, 0.04, { p: [0.655, 0.6, FB - 0.045] }, 'lens', 2, 7).sym());
    const turn = new THREE.Matrix4().makeRotationY(Math.PI / 2), put = (s) => s.xform(turn).xform(new THREE.Matrix4().makeTranslation(0.44, 0.53, FB)).sym();
    pal.add(put(lathe([[0.082, -0.03], [0.085, 0.02], [0.076, 0.075], [0.052, 0.118]], 'chrome', 16)), put(lathe([[0.052, 0.118], [0.036, 0.138], [0.016, 0.148], [0.001, 0.15]], 'clad', 16)));
  },
  art: {
    grille: (g, w, h) => {
      g.fillStyle = '#17120a'; g.fillRect(0, 0, w, h); g.strokeStyle = GOLD; g.lineWidth = 2;
      for (let x = 4; x < w; x += 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
      g.lineWidth = 2.6; for (let y = 5; y < h; y += 10) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    },
    name: (g, w, h) => { g.fillStyle = '#8a6a1e'; g.font = `italic bold ${h * 0.86}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Bel Air', w / 2, h / 2, w * 0.94); },
    tail: (g, w, h) => { g.fillStyle = '#cfd3d6'; g.fillRect(0, 0, w, h); g.fillStyle = '#9a9fa4'; for (let y = 1; y < h; y += 7) g.fillRect(0, y, w, 2); },
  },
  wheel: { style: 'cap', rimR: 0.195, width: 0.18, white: 0.95, n: 10 },
  paint: 0x2f9c9a,
});
