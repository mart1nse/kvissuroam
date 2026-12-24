// Volvo 940 estate (1990 to 1998), the "turbo brick" every Nordic country drives sideways: 4.81 x 1.755 x 1.435 m, wheelbase 2.77, here 5 cm low at 1.38.
// A long square box: flat bonnet, wide lamps with the winkers round the corner, an egg-crate grille with a bar across, tall lamps up the tail's corners,
// black rails. v940 is the sleeper, low on polished five-spokes with a cooler behind the mouth and one big pipe; v940d the drift wagon: bolted arches, an
// open nose, a cage, a spare wheel strapped to the rails, wheels turned and leaning, and a knitted pullover along its flanks.
import { classic, shod, evenMiddle, splitter, bolted, canards, strap, bigPipe, words, flanks, coreArt, wing, quad, fromGeo, blob, box, cyl, flare, sweep, planLine, sideLine, tube, bulge, stroke, rpoly, rect, lathe, Soup, CELL, THREE } from './tuned.js';
import { skinPatch } from '../parts.js';
import { roofRail, rearWiper } from '../kit.js';

const ramp = (t) => Math.min(1, Math.max(0, t));
// places along a plan line up to s1, closer together where it turns: a strip swept round a square corner stays on it
const turning = (ln, s1, n = 26, m = 90) => {
  const c = [0]; let w = ln.at(0);
  for (let i = 1; i <= m; i++) { const p = ln.at(s1 * i / m); c.push(c[i - 1] + s1 / m + 0.35 * Math.hypot(p.nx - w.nx, p.nz - w.nz)); w = p; }
  const out = []; for (let k = 0, i = 0; k <= n; k++) { const q = c[m] * k / n; while (i < m - 1 && c[i + 1] < q) i++; out.push(s1 * (i + (q - c[i]) / (c[i + 1] - c[i])) / m); } return out;
};
// the floor's fine skin is never seen: three plain plates close the shadow instead
const plainFloor = (paint, pal, F, R, y) => {
  const P = paint.p, N = paint.n, q = new Soup();
  for (let i = 0; i < P.length; i += 9) if (N[i + 1] > -0.96 || N[i + 4] > -0.96 || N[i + 7] > -0.96) for (let k = 0; k < 9; k++) { q.p.push(P[i + k]); q.n.push(N[i + k]); }
  paint.p = q.p; paint.n = q.n; paint.uv = [];
  for (const [w, a, b] of [[0.52, F + 0.12, R - 0.14], [0.8, -0.98, 0.98], [0.74, F + 0.14, F + 0.42], [0.74, R - 0.76, R - 0.14]]) pal.add(quad([-w, y, a], [w, y, a], [w, y + (b > 1.5 ? 0.05 : 0), b], [-w, y + (b > 1.5 ? 0.05 : 0), b]).pal('well'));
};
// the wide lamp (u 0 at the inner end): a deep reflector behind fluted glass
const headLamp = (g, w, h) => {
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#eef3f6'); f.addColorStop(0.5, '#aab6be'); f.addColorStop(1, '#6d7880'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w * 0.6, h * 0.5, 4, w * 0.6, h * 0.5, w * 0.4); r.addColorStop(0, '#ffffff'); r.addColorStop(0.5, 'rgba(226,234,239,0.8)'); r.addColorStop(1, 'rgba(120,132,140,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(40,50,60,0.3)'; g.lineWidth = 2; for (let x = 7; x < w; x += 11) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.fillStyle = 'rgba(30,38,44,0.45)'; g.fillRect(w * 0.29, 0, 3, h); g.strokeStyle = '#14171a'; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
};
// the tall tail lamp (u 0 at the inner end), from the top: amber, red, white, red
const tailLamp = (g, w, h) => {
  g.fillStyle = '#9c0b0d'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#cf6f0c'; g.fillRect(0, 0, w, h * 0.24); g.fillStyle = '#ded8d2'; g.fillRect(0, h * 0.55, w, h * 0.2); g.fillStyle = '#7d0709'; g.fillRect(0, h * 0.75, w, h * 0.25);
  g.fillStyle = 'rgba(0,0,0,0.2)'; for (let y = 3; y < h; y += 7) g.fillRect(0, y, w, 2.5);
  g.fillStyle = '#1b0304'; for (const y of [0.24, 0.55, 0.75]) g.fillRect(0, h * y - 2, w, 4); g.strokeStyle = '#120304'; g.lineWidth = 7; g.strokeRect(0, 0, w, h);
};
// the egg crate: small squares, a bright frame and the bar from corner to corner
const crate = (g, w, h) => {
  g.fillStyle = '#07080a'; g.fillRect(0, 0, w, h); g.fillStyle = '#7e858b';
  for (let i = 1; i < 16; i++) g.fillRect(w * i / 16 - 1.5, 0, 3, h); for (let i = 1; i < 6; i++) g.fillRect(0, h * i / 6 - 1.5, w, 3);
  g.strokeStyle = '#e1e4e6'; g.lineWidth = 15; g.beginPath(); g.moveTo(w * 0.13, -8); g.lineTo(w * 0.87, h + 8); g.stroke();
  g.strokeStyle = '#d3d7da'; g.lineWidth = 16; g.strokeRect(0, 0, w, h);
};
const RED = '#b5121f', WOOL = '#f3f0e8', BADGE = words('name', [['940', 'bold $px Arial, sans-serif', '#d8dcdf'], ['TURBO', 'italic bold $px Arial, sans-serif', '#d8dcdf']]);
// the drift car's: the word, the number, plain red
const TXT = { art: (g, w, h) => {
  g.fillStyle = WOOL; g.fillRect(w * 0.56, 0, w * 0.28, h); g.fillStyle = RED; g.fillRect(w * 0.86, 0, w * 0.14, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${h * 1.12}px Arial, sans-serif`;
  g.fillText('94', w * 0.7, h * 0.54, w * 0.25); g.fillStyle = WOOL; g.fillText('TIILI', w * 0.27, h * 0.55, w * 0.52);
}, uv: (i) => { const [a, b, c, d] = CELL.name.uv, [p, q] = [[0.002, 0.54], [0.562, 0.838], [0.9, 0.96]][i], e = (d - b) * 0.02; return [a + (c - a) * p, b + e, a + (c - a) * q, d - e]; } };
// The pullover (in the place of the number plates, which the drift car has none of): 102 stitches by 21 rows of 5 x 5 pixels, six eight-pointed stars, their
// left upper quarter drawn here, a small ring between two of them, dots and a line over and under. Both its ends fit each other
const STAR = ['....#..', '....##.', '....##.', '....##.', '####.#.', '.####..', '.......'], RING = ['.#', '..', '..', '..', '.#', '#.', '#.'];
// the spare: a tyre lying on its side, a white dished face with eight dark holes, some 700 triangles
const spare = (R, w) => {
  const s = new Soup(), h = w / 2, f = R * 0.7; s.add(lathe([[f, -h], [R - 0.02, -h * 0.97], [R, -h * 0.75], [R, h * 0.75], [R - 0.02, h * 0.97], [f, h]], 'rubber', 28));
  s.add(lathe([[f, h * 0.98], [f - 0.012, h * 0.95], [f - 0.02, h * 0.4], [f * 0.55, h * 0.2], [f * 0.45, h * 0.45], [0.001, h * 0.5]], 'whitealloy', 28));
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; s.add(fromGeo(new THREE.CircleGeometry(0.026, 9), { p: [h * 0.34, Math.sin(a) * f * 0.7, Math.cos(a) * f * 0.7], r: [0, Math.PI / 2, 0] }, 'well')); }
  return s.xform(new THREE.Matrix4().makeRotationZ(Math.PI / 2));
};
const KUV = (() => { const [a, , c, d] = CELL.plate.uv; return [a, d - 105 / 512, a + (c - a) * 510 / 512, d]; })();
const knit = (g) => {
  g.fillStyle = RED; g.fillRect(0, 0, 512, 112);
  const on = (x, y) => {
    if (y === 0 || y === 20) return true; if (y === 2 || y === 18) return x % 2 === 0; if (y < 4 || y > 16) return false;
    const X = x % 17, b = 6 - Math.abs(y - 10); return X > 1 && X < 15 ? STAR[b][6 - Math.abs(X - 8)] === '#' : RING[b][X > 14 ? X - 15 : 1 - X] === '#';
  };
  for (let y = 0; y < 21; y++) for (let x = 0; x < 102; x++) { if (on(x, y)) { g.fillStyle = WOOL; g.fillRect(x * 5, y * 5, 5, 5); } g.fillStyle = 'rgba(40,0,6,0.14)'; g.fillRect(x * 5, y * 5 + 4, 5, 1); }
};

const v940 = (drift) => shod(classic({
  id: drift ? 'v940d' : 'v940',
  dims: { length: 4.81, width: drift ? 1.9 : 1.755, height: 1.38, wheelbase: 2.77, track: drift ? 1.6 : 1.5, wheelRadius: 0.32 }, fo: 0.85, noseD: 0.5,
  body: (F, R, HZ) => ({
    dzMax: 0.19, ds: 0.085,
    // (nose and tail begin as a slit behind the bumpers' rubber, so their corners stay round)
    top: [[F, 0.445], [F + 0.006, 0.475, 0.02], [F + 0.025, 0.505, 0.015], [F + 0.075, 0.515], [F + 0.085, 0.535], [F + 0.125, 0.715, 0.02], [F + 0.175, 0.742, 0.03], [-1.5, 0.822, 0.3], [-0.78, 0.892, 0.05], [-0.72, 0.905, 0.02],
      [-0.2, 1.298, 0.09], [0.2, 1.345, 0.3], [1.2, 1.356, 0.4], [2.12, 1.328, 0.1], [2.2, 1.305, 0.02], [2.415, 0.9, 0.03], [2.47, 0.55], [2.475, 0.53], [R - 0.03, 0.52, 0.015], [R - 0.008, 0.49, 0.02], [R, 0.46]],
    bottom: [[F, 0.415], [F + 0.01, 0.21, 0.02], [F + 0.06, 0.155], [-1.6, 0.155], [1.2, 0.17, 0.1], [R - 0.45, 0.22], [R - 0.05, 0.25, 0.02], [R - 0.01, 0.3, 0.02], [R, 0.43]],
    w: [[F, 0.815], [F + 0.25, 0.835], [-HZ, 0.85], [0, 0.862], [HZ, 0.858], [R - 0.3, 0.845], [R, 0.83]],
    yWaist: 0.55, tuck: [[F, 0.01], [F + 0.35, 0.045], [R - 0.4, 0.045], [R, 0.01]], rs: [[F, 0.014], [F + 0.4, 0.05], [R - 0.4, 0.05], [R, 0.014]], ySill: 0.16, yBelt: [[F, 0.7], [-0.78, 0.86], [0, 0.875], [2.3, 0.885], [R, 0.86]], sh: 0.028, th: 0.32, thc: 0.1,
    rr: [[F, 0.025], [-0.8, 0.045], [-0.2, 0.05], [2.0, 0.05], [R - 0.06, 0.03], [R, 0.006]], crown: [[F, 0.008], [-0.8, 0.02], [0, 0.026], [2.0, 0.022], [R - 0.06, 0.01], [R, 0.005]],
    bow: [[F, 0.14], [F + 0.3, 0.07], [-0.8, 0.11], [-0.2, 0.03], [-0.02, 0], [1.8, 0], [2.2, 0.06], [R, 0.09]], bowN: [[F, 4], [-0.8, 2.3], [0, 2.4], [2.2, 4], [R, 5]],
  }),
  // (the bonnet's raised middle)
  shape: (raw) => { evenMiddle(raw); bulge(raw, 0.72, (x, z) => 0.012 * ramp((0.36 - Math.abs(x)) / 0.05) * ramp((-0.86 - z) / 0.12)); },
  arch: { f: 0.342, r: 0.342, y: 0.33 },
  side: [[[-0.6, 0.905], [0.235, 0.905], [0.235, 1.268], [-0.14, 1.262]], [[0.305, 0.905], [0.9, 0.905], [0.9, 1.274], [0.305, 1.27]], [[0.93, 0.905], [1.165, 0.905], [1.145, 1.274], [0.93, 1.274]], [[1.235, 0.905], [2.29, 0.915], [2.11, 1.262], [1.235, 1.274]]],
  sideR: 0.014, frame: 'gloss', frameW: 0.014, posts: [[0.232, 0.898, 0.308, 1.276], [0.895, 0.898, 0.935, 1.28]],
  ws: [0.7, -0.69, 0.585, -0.215], hatch: [0.6, 0.93, 0.555, 1.262], paneR: 0.03,
  lines: [[[-0.66, 0.2], [-0.67, 0.55], [-0.645, 0.89]], [[0.27, 0.2], [0.27, 0.9]], [[0.27, 0.2], [0.95, 0.2]], [[-0.66, 0.2], [0.27, 0.2]], [[1.06, 0.66], [1.18, 0.78], [1.2, 0.9]]],
  linesTop: [[[0, 2.15], [0.6, 2.13]], [[0.72, -2.02], [0.74, -0.76]], [[0, -0.76], [0.74, -0.73]]],
  linesRear: [[[-0.59, 0.545], [-0.59, 0.92]], [[0.59, 0.545], [0.59, 0.92]]],
  gutter: null,
  plate: drift ? { f: null, r: null } : { f: 0.455, fo: 0.02, r: 0.7, ro: 0.012, text: 'TRB-094', w: 0.44 },
  extra: ({ paint, pal, atlas, dc, pr, raw, F, R, HZ, ff, fr }) => {
    const front = { minFacing: -0.2, ...ff }, rear = { minFacing: -0.1, ...fr }, both = (g) => { atlas.add(g); atlas.add(g.mirrored()); };
    plainFloor(paint, pal, F, R, 0.17);
    // the face: grille, lamps, winkers round the corners
    pal.add(dc.front(rect(-0.262, 0.532, 0.262, 0.708), { offset: 0.004, ...front }).pal('chrome'));
    atlas.add(dc.front(rect(-0.255, 0.538, 0.255, 0.702), { offset: 0.007, ...front }).uvRect(CELL.grille.uv));
    pal.add(dc.front(rpoly([[0.27, 0.54], [0.68, 0.54], [0.68, 0.7], [0.27, 0.7]], 0.01, 2), { offset: 0.004, ...front }).pal('gloss').sym());
    both(dc.front(rpoly([[0.282, 0.55], [0.655, 0.55], [0.655, 0.692], [0.282, 0.692]], 0.012, 3), { offset: 0.007, ...front }).uvRect(CELL.lamp.uv));
    const lf = planLine(raw, 0.62, -HZ, -1, 0, 88, 120), a = lf.where((p) => p.x - 0.665), b = lf.where((p) => p.z - F - 0.33);
    const P = (ln, s0, s1, y0, y1, offset, n = 10, nv = 2) => skinPatch(raw, ln, { s0, s1, y0: () => y0, y1: () => y1, nu: n, nv, offset });
    pal.add(P(lf, a - 0.02, b + 0.01, 0.54, 0.7, 0.0045).pal('gloss').sym(), P(lf, a, b, 0.55, 0.692, 0.008).pal('amber').sym());
    // the bumpers' broad rubber, the mouth and the cooler in it
    for (const [y, dir, z] of [[0.43, -1, -1.76], [0.445, 1, 1.76]]) {
      const ln = planLine(raw, y - 0.06, dir * HZ, dir, 0, 88, 90), s1 = ln.where((p) => dir * (z - p.z));
      pal.add(sweep(ln, y, [[-0.01, -0.034], [0.012, -0.03], [0.016, 0], [0.012, 0.03], [-0.01, 0.034]], { s1, steps: turning(ln, s1) }).pal('bumper').sym());
    }
    for (const z of [0.13, 0.83]) pal.add(box(0.022, 0.034, 0.17, { p: [pr.sideX(z, 0.79) + 0.004, 0.79, z] }, 'plastic').sym());
    const top = drift ? 0.38 : 0.33;
    pal.add(dc.front(rpoly([[-0.5, 0.185], [0.5, 0.185], [0.5, top], [-0.5, top]], 0.02, 3), { offset: 0.004, ...front }).pal('well'));
    atlas.add(dc.front(rpoly([[-0.44, 0.2], [0.44, 0.2], [0.44, top - 0.015], [-0.44, top - 0.015]], 0.012, 3), { offset: 0.007, ...front }).uvRect(CELL.round.uv));
    if (!drift) pal.add(dc.front(rpoly([[0.55, 0.22], [0.72, 0.22], [0.72, 0.31], [0.55, 0.31]], 0.015, 3), { offset: 0.004, ...front }).pal('gloss').sym(), dc.front(rpoly([[0.56, 0.23], [0.71, 0.23], [0.71, 0.3], [0.56, 0.3]], 0.012, 3), { offset: 0.007, ...front }).pal('lens').sym());
    pal.add(splitter(raw, { y: 0.145, HZ, z1: F + 0.5, out: drift ? 0.08 : 0.02, t: drift ? 0.008 : 0.016, pal: 'satinblack' }));
    for (const z of [-HZ, HZ]) {
      if (drift) { const q = bolted(pr, z, 0.33, 0.35, { r1: 0.435, out: z < 0 ? 0.062 : 0.07, n: 20, screws: 7 }); paint.add(q.arch); pal.add(q.screws); } else paint.add(flare(pr, z, 0.33, 0.342, { r1: 0.384, out: 0.012, a0: -12, a1: 192, n: 22 }));
    }
    // the rubber along the doors
    if (!drift) pal.add(sweep(sideLine(raw, 0.46, -HZ + 0.36, HZ - 0.36, 24), 0.46, [[-0.004, -0.035], [0.012, -0.03], [0.015, 0], [0.012, 0.03], [-0.004, 0.035]], { n: 12 }).pal('bumper').sym());
    // mirrors, rails
    const mx = pr.sideX(-0.5, 0.92); pal.add(blob(0.2, 0.13, 0.1, { p: [mx + 0.12, 0.965, -0.5], r: [0, 0.16, 0] }, 'plastic', 5, 5).sym());
    pal.add(roofRail(pr, 0.6, 0.1, 2.08, 0.045, 'plastic', 0.014).sym());
    // the tail: the tall lamps round the corners, the wiper, the badge
    const lr = planLine(raw, 0.75, HZ, 1, 0, 88, 120), c = lr.where((p) => p.x - 0.625), d = lr.where((p) => R - 0.3 - p.z);
    pal.add(P(lr, c - 0.012, d + 0.01, 0.555, 0.94, 0.004, 9, 12).pal('gloss').sym()); atlas.add(P(lr, c, d, 0.565, 0.93, 0.009, 9, 12).uvRect(CELL.tail.uv).sym());
    pal.add(box(0.5, 0.028, 0.03, { p: [0, 0.79, pr.rearZ(0, 0.79)] }, 'plastic'), rearWiper(pr, 0.0, 0.915, 0.44, 0.955));
    if (!drift) atlas.add(dc.rear(rect(-0.56, 0.835, -0.42, 0.885), { offset: 0.007, ...rear }).uvRect(BADGE.uv(0)), dc.rear(rect(0.38, 0.835, 0.56, 0.885), { offset: 0.007, ...rear }).uvRect(BADGE.uv(1)));
    pal.add(bigPipe(0.45, 0.225, R, { r: drift ? 0.055 : 0.045 }));
    if (!drift) return;
    // the drift wagon: fins on the nose, sills, a lip over the tailgate, straps, a cage
    pal.add(canards(pr, { z: F + 0.3, y: [0.27, 0.36] }), wing({ w: 1.16, z: 2.2, y: 1.318, chord: 0.2, t: 0.016, tilt: 0.02, pal: 'satinblack' }));
    pal.add(sweep(sideLine(raw, 0.22, -HZ + 0.36, HZ - 0.36, 24), 0.18, [[-0.03, -0.05], [0.04, -0.05], [0.044, -0.02], [0.016, 0.05], [-0.012, 0.062]], { n: 12, taper: (u) => Math.min(1, 0.1 + Math.min(u, 1 - u) / 0.06) }).pal('satinblack').sym());
    atlas.add(strap(-0.4, 0.27, F + 0.02, -1, TXT.uv(2)), strap(0.62, 0.33, R, 1, TXT.uv(2)));
    const bar = { offset: 0.013, minFacing: 0.05 };      // (well off the panes, which are drawn a little nearer than they are)
    for (const l of [[[-0.28, 0.925], [0.19, 1.24]], [[0.42, 0.925], [0.42, 1.25]], [[0.46, 1.24], [0.87, 0.94]]]) pal.add(dc.side(stroke(l, 0.03), bar).pal('gunmetal').sym());
    pal.add(dc.rear([...stroke([[-0.5, 0.96], [0.48, 1.24]], 0.03), ...stroke([[0.5, 0.96], [-0.48, 1.24]], 0.03)], { ...bar, filter: (v) => v[2] > R - 0.9 }).pal('gunmetal'));
    // the spare wheel and a tyre on two bars over the rails, held by red straps
    const rail = (z) => pr.topY(0.6, z) + 0.06, yr = rail(0.72);
    for (const z of [0.5, 0.95, 1.4, 1.85]) pal.add(cyl(0.013, 0.013, 1.26, 6, { p: [0, rail(z), z], r: [0, 0, Math.PI / 2] }, 'plastic', true));
    pal.add(spare(0.31, 0.2).xform(new THREE.Matrix4().makeTranslation(0, yr + 0.112, 0.725)));
    for (const x of [-0.14, 0.14]) {
      const s = box(0.032, 0.005, 0.56, { p: [x, yr + 0.213, 0.725] }); for (const k of [-1, 1]) s.add(box(0.032, 0.215, 0.005, { p: [x, yr + 0.105, 0.725 + k * 0.287], r: [k * 0.05, 0, 0] }));
      atlas.add(s.uvRect(TXT.uv(2)));
    }
    // the pullover along both flanks, its stars cut by nothing but the wheels; the number on the front door, the word over the long rear window
    const y0 = 0.435, y1 = 0.86, L = 2.03, z0 = -1.85, clip = (a, b) => (a < -1.5 ? [[a, y0], [b, y0], [b, y1], [-0.7, y1], [a, 0.72]] : rect(a, y0, b, y1));
    for (const k of [0, 1]) { const a = z0 + k * L; atlas.add(dc.side(clip(a, a + L), { offset: 0.0028, box: [a, y0, a + L, y1] }).uvRect(KUV).sym()); }
    flanks(atlas, dc.side(rect(-0.4, 0.5, 0.02, 0.8), { offset: 0.0052 }), TXT.uv(1));
    flanks(atlas, dc.side(rect(1.3, 0.96, 2.08, 1.2), { offset: 0.0075 }), TXT.uv(0));
    atlas.add(dc.rear(rect(-0.57, 0.572, 0.57, 0.872), { offset: 0.0028, ...rear, box: [-0.85, 0.572, 0.607, 0.872] }).uvRect(KUV));
    const lane = dc.top(rect(-0.21, F + 0.24, 0.21, -0.86), { offset: 0.003, minFacing: 0.3, box: [-0.21, F + 0.24, 0.21, F + 0.24 + L] });
    for (let i = 0; i < lane.uv.length; i += 2) [lane.uv[i], lane.uv[i + 1]] = [lane.uv[i + 1], lane.uv[i]];
    atlas.add(lane.uvRect(KUV));
  },
  art: { grille: crate, round: coreArt(), lamp: headLamp, tail: tailLamp, name: BADGE.art, ...(drift ? { plate: knit, name: TXT.art } : {}) },
  paint: drift ? 0xf3f1ec : 0x16382c, finish: { metalness: drift ? 0.05 : 0.4, roughness: 0.32 },
}), drift ? { R: 0.32, rimR: 0.23, width: 0.255, n: 8, kind: 'star', pal: 'whitealloy', lip: 'whitealloy', deep: 0.4, camber: 0.03 } : { R: 0.32, rimR: 0.23, width: 0.225, n: 5, kind: 'spoke', pal: 'silver', deep: 0.3, thin: 0.042, camber: 0.04 }, drift ? { width: 0.235, deep: 0.22, camber: 0.1, steer: -0.36, caliper: 'limegreen' } : { deep: 0.2 });
export const buildV940 = () => v940(false);
export const buildV940D = () => v940(true);
