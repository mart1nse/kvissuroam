// Mercedes-Benz 240 D, the W123 saloon of 1976 to 1985: the everlasting taxi. A long level bonnet behind an upright chrome radiator, wide lamps with
// a big and a small round one behind one glass, chrome bumpers round the corners, chrome along the waist, ribbed tail lamps, hub covers in the paint.
// Real car: 4725 x 1786 x 1438 mm, wheelbase 2795, track 1488 / 1446, overhangs about 0.84 and 1.09; 175 R14.
import { classic, rpoly, stroke, grow, box, cyl, tube, sideLine, sweep, lathe, fromGeo, THREE, CELL } from './classic.js';
import { planLine, skinPatch, foldFlanks } from '../parts.js';

// a skin over rows of points (each row across, the rows along), its outside towards `out`: smooth, or a face each where `hard`
function loft(rows, pal, out, hard = false) {
  const P = rows.flat(2), n = rows[0].length, make = (turn) => {
    const g = new THREE.BufferGeometry(), I = [];
    for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < n - 1; k++) { const a = i * n + k, b = a + 1, c = a + n, d = c + 1;
      I.push(...(turn ? [a, b, c, b, d, c] : [a, c, b, b, c, d])); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    const q = hard ? g.toNonIndexed() : g; q.computeVertexNormals(); return q;
  };
  const g = make(false), N = g.attributes.normal; let s = 0;
  for (let i = 0; i < N.count; i++) s += N.getX(i) * out[0] + N.getY(i) * out[1] + N.getZ(i) * out[2];
  return fromGeo(s < 0 ? make(true) : g, null, pal);
}

const FO = 0.84, SQ = 0.43;      // (SQ: how much narrower the lamp's picture is drawn than it stands on the car)

// the wide lamp from the grille outwards: a small round one, the big one, and the winker's amber round the corner
function lampArt(g, w, h) {
  const r = g.createLinearGradient(0, 0, 0, h); r.addColorStop(0, '#eef1f3'); r.addColorStop(0.6, '#b4bec5'); r.addColorStop(1, '#808b93'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  const ring = (x, y, q) => {
    const c = g.createRadialGradient(0, -q * 0.1, q * 0.08, 0, 0, q);
    for (const [k, v] of [[0, '#ffffff'], [0.2, '#c3cdd3'], [0.36, '#929da5'], [0.68, '#e2e8eb'], [0.9, '#a7b2b9'], [1, '#4e575d']]) c.addColorStop(k, v);
    g.fillStyle = c; g.save(); g.translate(x, y); g.scale(SQ, 1); g.beginPath(); g.arc(0, 0, q, 0, 7); g.fill(); g.strokeStyle = 'rgba(30,36,42,0.8)'; g.lineWidth = 4;
    g.stroke(); g.restore();
  };
  const m = w * 0.68;
  g.strokeStyle = 'rgba(40,50,60,0.25)'; g.lineWidth = 1.4; for (let x = 5; x < m; x += 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  ring(w * 0.15, h * 0.54, h * 0.31); ring(w * 0.46, h * 0.5, h * 0.45);
  g.strokeStyle = 'rgba(40,50,60,0.22)'; for (let x = 5; x < m; x += 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  const a = g.createLinearGradient(0, 0, 0, h); a.addColorStop(0, '#f2951c'); a.addColorStop(0.5, '#d97a0c'); a.addColorStop(1, '#a85804'); g.fillStyle = a; g.fillRect(m, 0, w - m, h);
  g.strokeStyle = 'rgba(90,40,0,0.45)'; for (let x = m + 6; x < w; x += 7) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.fillStyle = '#15171a'; g.fillRect(m - 2, 0, 4, h);
}
// the tail lamp from the plate outwards: white, red, amber; ribs along it that keep clean where the mud flies
function tailArt(g, w, h) {
  const s = h / 5, part = (x0, x1, a, b) => {
    for (let i = 0; i < 5; i++) {
      const r = g.createLinearGradient(0, i * s, 0, (i + 1) * s); for (const [k, c] of [[0, b], [0.3, a], [0.62, a], [1, b]]) r.addColorStop(k, c);
      g.fillStyle = r; g.fillRect(x0, i * s, x1 - x0, s);
    }
  };
  part(0, w * 0.2, '#f1f1ee', '#8d8f90'); part(w * 0.2, w * 0.62, '#d3191b', '#5e0608'); part(w * 0.62, w, '#f0901a', '#8a4604');
  g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(w * 0.2 - 1, 0, 2, h); g.fillRect(w * 0.62 - 1, 0, 2, h);
}

function extra({ D, pr, dc, pal, atlas, paint, raw, HZ, F, R }) {
  // the radiator: a chrome shell that stands proud of the nose, slanting back a little, its bars and the bright middle one
  const yb = 0.475, yt = 0.8, zb = F + 0.03, slope = 0.06, w = (y) => 0.215 + (y - yb) * 0.1, Z = (y) => zb + (y - yb) * slope;
  const shell = rpoly([[-w(yb), yb], [w(yb), yb], [w(yt), yt], [-w(yt), yt]], 0.022, 3),
    prof = [[0.012, -0.12], [0.012, -0.006], [0.004, 0.002], [-0.026, 0.002], [-0.032, -0.004], [-0.034, -0.04]];
  const rows = [], L = prof.map(([d, o]) => grow(shell, d).map(([x, y]) => [x, y, Z(y) - o])); for (const i of [...shell.keys(), 0]) rows.push(L.map((q) => q[i]));
  pal.add(loft(rows, 'chrome', [0, 0, -1]));
  pal.add(loft([yb + 0.02, yt - 0.02].map((y) => [-w(y) + 0.025, w(y) - 0.025].map((x) => [x, y, Z(y) + 0.022])), 'well', [0, 0, -1]));
  for (let i = 0; i < 9; i++) { const y = yb + 0.05 + i * (yt - yb - 0.1) / 8; pal.add(box((w(y) - 0.03) * 2, 0.006, 0.02, { p: [0, y, Z(y) + 0.014] }, 'steel')); }
  for (const x of [-0.105, 0, 0.105]) pal.add(box(x ? 0.006 : 0.012, yt - yb - 0.06, 0.02,
    { p: [x, (yt + yb) / 2, Z((yt + yb) / 2) + (x ? 0.012 : 0.004)], r: [Math.atan(slope), 0, 0] }, x ? 'steel' : 'chrome'));
  // a plain ring on a stalk over it
  pal.add(cyl(0.004, 0.009, 0.05, 8, { p: [0, yt + 0.034, Z(yt) + 0.055] }, 'chrome'));
  pal.add(fromGeo(new THREE.TorusGeometry(0.034, 0.0034, 5, 22), { p: [0, yt + 0.09, Z(yt) + 0.055] }, 'chrome'));
  // the lamps, one skin each from the radiator round the corner
  const skin = (line, a, b, y0, y1, o, d, nu) => skinPatch(raw, line, { s0: a - d, s1: b + d, y0: () => y0 - d, y1: () => y1 + d, nu, nv: 2, offset: o });
  const lf = planLine(raw, 0.66, -HZ, -1, 0, 88, 100), a0 = lf.where((p) => p.x - 0.285), a1 = lf.where((p) => p.z - F - 0.2);
  pal.add(skin(lf, a0, a1, 0.575, 0.762, 0.006, 0.012, 24).pal('chrome').sym()); const h = skin(lf, a0, a1, 0.575, 0.762, 0.0145, 0, 24).uvRect(CELL.lamp.uv);
  atlas.add(h); atlas.add(h.mirrored());
  const lr = planLine(raw, 0.7, HZ, 1, 0, 88, 100), b0 = lr.where((p) => p.x - 0.36), b1 = lr.where((p) => R - 0.24 - p.z);
  pal.add(skin(lr, b0, b1, 0.615, 0.78, 0.005, 0.009, 22).pal('chrome').sym()); const t = skin(lr, b0, b1, 0.615, 0.78, 0.011, 0, 22).uvRect(CELL.tail.uv);
  atlas.add(t); atlas.add(t.mirrored());
  // hub covers in the paint, a bright ring round each and a plain bright middle (the car only stands: they need not turn)
  const f = D.wheelRadius * 0.62 - 0.016, hw = 0.0875;
  for (const z of [-HZ, HZ]) {
    const at = (s) => s.xform(new THREE.Matrix4().makeTranslation(D.track / 2, D.wheelRadius, z)).sym();
    pal.add(at(lathe([[f * 0.74, hw * 0.4], [f * 0.74, hw * 0.72], [f * 0.7, hw * 0.78], [f * 0.66, hw * 0.74]], 'chrome', 30)));
    paint.add(at(lathe([[f * 0.67, hw * 0.72], [f * 0.62, hw * 0.84], [f * 0.48, hw * 0.9], [f * 0.34, hw * 0.88]], null, 30)));
    pal.add(at(lathe([[f * 0.36, hw * 0.84], [f * 0.33, hw * 0.98], [f * 0.18, hw * 1.05], [0.001, hw * 1.07]], 'chrome', 24)));
  }
  // rubber with a bright line along the flank, and the bright line along the waist under the windows
  for (const [z0, z1] of [[-1.03, 1.03], [-2.0, -1.78], [1.76, 1.98]]) {
    const l = sideLine(raw, 0.545, z0, z1, 12), n = z0 === -1.03 ? 12 : 3;
    pal.add(sweep(l, 0.545, [[-0.004, -0.022], [0.01, -0.02], [0.013, 0], [0.01, 0.02], [-0.004, 0.022]], { n }).pal('plastic').sym(),
      sweep(l, 0.56, [[0.008, -0.006], [0.015, -0.005], [0.015, 0.005], [0.008, 0.006]], { n }).pal('chrome').sym());
  }
  // the pipe, on the left
  pal.add(cyl(0.02, 0.02, 0.4, 10, { p: [-0.45, 0.3, R - 0.265], r: [Math.PI / 2, 0, 0] }, 'steel', true),
    cyl(0.018, 0.018, 0.01, 10, { p: [-0.45, 0.3, R - 0.085], r: [Math.PI / 2, 0, 0] }, 'well'));
  // the drip rail from the foot of the windscreen's pillar over the doors to the rear one
  const rail = [[-0.655, 0.965], [-0.42, 1.15], [-0.2, 1.322], [-0.1, 1.357], [0.15, 1.368], [0.6, 1.368], [0.98, 1.352], [1.08, 1.312],
    [1.14, 1.255]].map(([z, y]) => [pr.sideX(z, y) + 0.003, y, z]);
  pal.add(tube(rail, 0.0075, null, 'chrome', 4).sym());
  pal.add(dc.side(stroke([[-0.72, 0.917], [0.4, 0.935], [1.3, 0.945]], 0.013), { offset: 0.006, filter: (v) => v[0] > 0.6 }).pal('chrome').sym());
}

export const buildW123 = () => classic({
  id: 'w123',
  dims: { length: 4.725, width: 1.786, height: 1.438, wheelbase: 2.795, track: 1.49, wheelRadius: 0.314 }, fo: FO,
  body: (F, R) => { const f = F + 0.075, r = R - 0.075; return {
    ds: 0.07, dzMax: 0.15,
    top: [[f, 0.46], [f + 0.005, 0.74, 0.02], [f + 0.03, 0.8, 0.03], [f + 0.2, 0.843, 0.12], [-1.4, 0.897, 0.3], [-0.85, 0.937, 0.1], [-0.77, 0.95, 0.03], [-0.21, 1.388, 0.13],
      [0.35, 1.445, 0.5], [1.08, 1.408, 0.17],
      [1.56, 0.99, 0.08], [2.0, 0.965, 0.25], [r - 0.06, 0.915, 0.05], [r - 0.012, 0.86, 0.02], [r, 0.48]],
    bottom: [[f, 0.46], [f + 0.006, 0.4, 0.02], [f + 0.04, 0.3, 0.04], [f + 0.4, 0.215, 0.1], [1.45, 0.22, 0.1], [r - 0.25, 0.25, 0.1], [r - 0.06, 0.32, 0.05],
      [r - 0.012, 0.42, 0.03], [r, 0.48]],
    w: [[f, 0.78], [f + 0.3, 0.845], [-1.3, 0.87], [-0.5, 0.885], [0.5, 0.888], [1.4, 0.88], [r - 0.3, 0.845], [r, 0.79]],
    yWaist: 0.74, tuck: 0.06, ySill: 0.22, yBelt: [[f, 0.82], [-0.8, 0.905], [0.4, 0.925], [1.4, 0.935], [1.9, 0.98], [r, 0.98]], sh: 0.035,
    ledge: [[-0.9, 0.012], [-0.5, 0.03], [1.3, 0.03], [1.7, 0.012]], th: 0.32, thc: 0.12,
    rs: [[f, 0.012], [f + 0.1, 0.02], [f + 0.4, 0.05], [r - 0.4, 0.05], [r - 0.1, 0.02], [r, 0.012]],
    rr: [[f, 0.04], [-0.8, 0.06], [-0.2, 0.07], [1.0, 0.07], [1.6, 0.06], [r, 0.04]], crown: [[f, 0.018], [-0.8, 0.035], [0.2, 0.04], [1.4, 0.03], [r, 0.02]],
    bow: [[f, 0.06], [f + 0.4, 0.05], [-0.8, 0.13], [-0.2, 0.09], [0.2, 0], [1.0, 0.06], [1.5, 0.09], [r - 0.3, 0.05], [r, 0.09]], bowN: [[f, 4.5], [-0.7, 2.3], [1.2, 2.5], [r, 3.6]],
  }; },
  shape: (raw, { bulge, F, R }) => {
    foldFlanks(raw, () => 0.77, 0.006, 0.07, 0.13, F + 0.1, R - 0.12);
    // (the bonnet rises to the radiator's width along its middle)
    bulge(raw, 0.7, (x, z) => { if (z > -0.85 || z < F + 0.08) return 0; const u = (0.33 + (z - F) * 0.1 - Math.abs(x)) / 0.2 + 0.5,
      e = Math.min(1, (z - F - 0.06) / 0.05, (-0.85 - z) / 0.3); return 0.018 * e * (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)); });
  },
  arch: { f: 0.348, y: 0.328 },
  side: [[[-0.6, 0.945], [0.215, 0.955], [0.215, 1.335], [-0.12, 1.33]], [[0.3, 0.956], [0.93, 0.965], [0.93, 1.33], [0.3, 1.337]],
    [[0.965, 0.966], [1.175, 0.972], [1.03, 1.3], [0.965, 1.322]]], sideR: 0.018, frameW: 0.013,
  ws: [0.655, -0.69, 0.57, -0.25], rw: [0.61, 1.5, 0.565, 1.14], frameWs: 'chrome', paneR: 0.045,
  lines: [[[-0.76, 0.25], [-0.78, 0.6], [-0.7, 0.93]], [[0.256, 0.25], [0.256, 0.94]], [[0.965, 0.575], [1.05, 0.7], [1.1, 0.95]], [[-0.76, 0.25], [0.95, 0.25]]],
  linesTop: [[[0.66, -2.1], [0.74, -0.86]], [[0.66, 1.62], [0.66, 2.36]], [[0, 1.62], [0.66, 1.62]], [[0, -0.86], [0.74, -0.86]]], linesRear: [[[0, 0.585], [0.7, 0.585]]],
  sideBits: [['plastic', [[1.205, 0.978], [1.23, 0.979], [1.085, 1.29], [1.06, 1.295]]]],
  handles: [[0.13, 0.86], [0.98, 0.875]],
  bumperF: { y: 0.45, h: 0.115, out: 0.054, wrap: 0.42, rub: 0.28, round: 0.25, n: 20 }, bumperR: { y: 0.47, h: 0.115, out: 0.054, wrap: 0.55, rub: 0.28, round: 0.25, n: 20 },
  frontBits: [['well', [[0.27, 0.332], [0.6, 0.332], [0.6, 0.374], [0.27, 0.374]]]],
  rearBits: [['gloss', [[-0.01, 0.62], [0.3, 0.62], [0.3, 0.775], [-0.01, 0.775]]], ['chrome', [[-0.01, 0.785], [0.33, 0.785], [0.33, 0.805], [-0.01, 0.805]]]],
  plate: { f: 0.35, fo: 0.02, r: 0.7, ro: 0.012, text: 'TAX-010', black: true, w: 0.46 }, mirror: { z: -0.56, y: 0.93, w: 0.14, h: 0.1, out: 0.09 },
  name: { at: [-0.62, 0.845, -0.42, 0.882] },
  art: { lamp: lampArt, tail: tailArt, name: (g, w, h) => { g.fillStyle = '#3c3f42'; g.font = `bold ${h * 0.95}px Arial, sans-serif`; g.textAlign = 'center';
    g.textBaseline = 'middle'; g.fillText('240 D', w / 2, h * 0.54, w * 0.96); } },
  wheel: { style: 'steel', width: 0.175, pal: 'silver', cap: null, holes: 14 },
  extra,
  paint: 0xd8c59c,
});
