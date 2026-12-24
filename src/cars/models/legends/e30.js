// BMW 3 series, the E30 two door of the late 1980s (1987 on): a small upright saloon with a nose that leans forward, four round lamps in a black
// band and the bent rear pillar, here as a young man's first car: lowered, on deep dished cross spoke 16 inch wheels, a chip spoiler and a black boot lip.
// Real car: 4325 x 1645 x 1380 mm (1360 lowered), wheelbase 2570, track 1407 / 1415, overhangs about 0.77 and 0.99; 205/45 R16.
import { classic, barsArt, Soup, rpoly, stroke, grow, box, blob, cyl, tube, sweep, lathe, fromGeo, THREE, CELL } from './classic.js';
import { foldFlanks, planLine, skinPatch } from '../parts.js';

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
// a frame round a shape: prof [[outwards from the shape, forward], ...], put(x, y, forward) -> a point
const bezel = (poly, prof, put, pal, out) => { const L = prof.map(([d, o]) => grow(poly, d).map(([x, y]) => put(x, y, o)));
  return loft([...poly.keys(), 0].map((i) => L.map((q) => q[i])), pal, out); };

// the wheel: a polished lip 7 cm deep with its bolts, and at its foot fourteen pairs of thin spokes that cross on their way out
function crossWheel(R, width, rimR) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, x0 = hw * 0.3, f = rimR - 0.03, N = 14, st = Math.PI * 2 / N;
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.4, -hw], [R - 0.01, -hw * 0.93], [R, -hw * 0.75], [R, hw * 0.75], [R - 0.01, hw * 0.93], [rimR + sh * 0.4, hw],
    [rimR - 0.004, hw * 0.86]], 'rubber', 34));
  s.add(lathe([[rimR + 0.006, hw * 0.86], [rimR + 0.003, hw * 0.97], [rimR - 0.009, hw * 0.93], [rimR - 0.016, hw * 0.7], [rimR - 0.021, x0 + 0.01], [f - 0.006, x0 + 0.004],
    [f - 0.01, x0 - 0.03]], 'mirroralloy', 34));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.012, 20), { p: [-hw * 0.2, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  s.add(fromGeo(new THREE.RingGeometry(rimR * 0.36, rimR * 0.7, 20, 1), { p: [-hw * 0.1, 0, 0], r: [0, Math.PI / 2, 0] }, 'disc'));
  const bar = (a, b, r1, r2, w, x1, x2) => {      // a roof shaped spoke from (r1, a) to (r2, b)
    const A = [x1, Math.sin(a) * r1, Math.cos(a) * r1], B = [x2, Math.sin(b) * r2, Math.cos(b) * r2], dy = B[1] - A[1], dz = B[2] - A[2], l = Math.hypot(dy, dz),
      ny = -dz / l * w, nz = dy / l * w, q = (p, k, d) => [p[0] - d, p[1] + ny * k, p[2] + nz * k];
    return loft([[q(A, 1, 0.014), q(A, 0.6, 0), q(A, -0.6, 0), q(A, -1, 0.014)], [q(B, 1, 0.014), q(B, 0.6, 0), q(B, -0.6, 0), q(B, -1, 0.014)]], 'silver', [1, 0, 0], true);
  };
  for (let i = 0; i < N; i++) for (const d of [-1, 1]) s.add(bar(i * st, i * st + d * st, f * 0.32, f, 0.0085, x0 + 0.004, x0 + 0.01 + d * 0.0008));
  for (let i = 0; i < N * 2; i++) { const a = (i + 0.5) * st / 2; s.add(fromGeo(new THREE.CircleGeometry(0.0042, 5),
    { p: [x0 + 0.0105, Math.sin(a) * (f + 0.004), Math.cos(a) * (f + 0.004)], r: [0, Math.PI / 2, 0] }, 'darkalloy')); }
  s.add(lathe([[f * 0.38, x0 - 0.01], [f * 0.35, x0 + 0.008], [f * 0.24, x0 + 0.014], [f * 0.22, x0 + 0.034], [f * 0.17, x0 + 0.04], [0.001, x0 + 0.04]], 'silver', 22));
  return s;
}

// two part lamps: the outer half on the wing (amber over red), the inner one on the lid (red over white); drawn from the middle outwards
function tailArt(g, w, h) {
  const part = (x, y, a, b, c, d) => {
    const r = g.createLinearGradient(0, y, 0, y + b); r.addColorStop(0, d); r.addColorStop(0.35, c); r.addColorStop(1, d); g.fillStyle = r; g.fillRect(x, y, a, b);
    g.strokeStyle = 'rgba(0,0,0,0.22)'; g.lineWidth = 1; for (let q = y + 5; q < y + b; q += 6) { g.beginPath(); g.moveTo(x, q); g.lineTo(x + a, q); g.stroke(); }
  };
  g.fillStyle = '#0a0a0b'; g.fillRect(0, 0, w, h);
  const m = w * 0.47, k = 4, t = h * 0.5;
  part(k, k, m - k * 1.5, t - k * 1.5, '#d21a1c', '#8a0a0c'); part(k, t + k / 2, m * 0.62 - k, h - t - k * 1.5, '#f0f0ec', '#aeb0b0');
  part(k + m * 0.62, t + k / 2, m * 0.38 - k * 1.5, h - t - k * 1.5, '#c21618', '#7c080a');
  part(m + k, k, w - m - k * 2, t - k * 1.5, '#f59a1c', '#b45c06'); part(m + k, t + k / 2, w - m - k * 2, h - t - k * 1.5, '#d21a1c', '#8a0a0c');
}

// a round lamp's glass: a dark rim, the reflector, a clear bulb in the middle
function headArt(g, w, h) {
  g.fillStyle = '#16181a'; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w / 2, h * 0.46, w * 0.05, w / 2, h / 2, w * 0.49);
  for (const [q, c] of [[0, '#ffffff'], [0.16, '#c9d2d8'], [0.3, '#8f9aa2'], [0.62, '#d7dee2'], [0.86, '#aeb8bf'], [0.95, '#4a5258'], [1, '#1c1f22']]) r.addColorStop(q, c);
  g.fillStyle = r; g.beginPath(); g.arc(w / 2, h / 2, w * 0.49, 0, 7); g.fill();
  g.strokeStyle = 'rgba(40,50,60,0.3)'; g.lineWidth = 1.6; for (let x = 8; x < w; x += 9) { g.beginPath(); g.moveTo(x, h * 0.08); g.lineTo(x, h * 0.92); g.stroke(); }
}

function extra({ pr, dc, pal, atlas, raw, HZ, F, R, ff, lineF }) {
  const zf = (x, y) => pr.frontZ(x, Math.min(0.703, Math.max(0.53, y)));
  // two upright kidneys with their bars, a finger's breadth before the band
  const k = rpoly([[0.013, 0.553], [0.104, 0.553], [0.104, 0.7], [0.013, 0.7]], 0.018, 3), put = (x, y, o) => [x, y, zf(0.06, y) - o];
  pal.add(bezel(k, [[0.005, -0.01], [0.005, 0.014], [0, 0.021], [-0.01, 0.019], [-0.012, 0.004]], put, 'chrome', [0, 0, -1]).sym());
  pal.add(loft([[0.012, 0.55], [0.104, 0.55]].map(([x]) => [put(x, 0.555, 0.003), put(x, 0.698, 0.003)]), 'well', [0, 0, -1]).sym());
  for (let i = 0; i < 6; i++) {
    const x = 0.0295 + i * 0.0118;
    pal.add(loft([-1, 0, 1].map((d) => [put(x + d * 0.0032, 0.56, d ? 0.003 : 0.013), put(x + d * 0.0032, 0.693, d ? 0.003 : 0.013)]), 'chrome', [0, 0, -1], true).sym());
  }
  // a plain round badge at the bonnet's edge
  const ty = pr.topY(0, F + 0.115);
  pal.add(cyl(0.041, 0.043, 0.008, 18, { p: [0, ty + 0.002, F + 0.115], r: [-0.42, 0, 0] }, 'chrome'));
  pal.add(cyl(0.035, 0.035, 0.002, 16, { p: [0, ty + 0.006, F + 0.1135], r: [-0.42, 0, 0] }, 'gloss'));
  // winkers low in the bumper, the intake, round fog lamps, and the chip spoiler under it all
  const at = (x) => lineF.where((p) => p.x - x);
  pal.add(sweep(lineF, 0.408, [[0.05, -0.021], [0.0685, -0.021], [0.0685, 0.021], [0.05, 0.021]], { s0: at(0.5), s1: at(0.685), n: 6, hard: true }).pal('amber').sym());
  pal.add(dc.front(rpoly([[-0.4, 0.27], [0.4, 0.27], [0.38, 0.352], [-0.38, 0.352]], 0.012, 2), { offset: 0.003, minFacing: -0.2, ...ff }).pal('well'));
  for (const y of [0.297, 0.325]) pal.add(box(0.78, 0.007, 0.012, { p: [0, y, pr.frontZ(0, y) - 0.004] }, 'plastic'));
  const fz = pr.frontZ(0.53, 0.31); pal.add(cyl(0.052, 0.054, 0.03, 18, { p: [0.53, 0.31, fz], r: [Math.PI / 2, 0, 0] }, 'plastic').sym());
  pal.add(blob(0.084, 0.084, 0.04, { p: [0.53, 0.31, fz - 0.008] }, 'lens', 2, 7).sym());
  // the tail lamps, one skin from the plate round the corner of the wing
  const ln = planLine(raw, 0.685, HZ, 1, 0, 88, 90), s0 = ln.where((p) => p.x - 0.33), s1 = ln.where((p) => R - 0.055 - 0.135 - p.z),
    lamp = (o, d, nu, nv) => skinPatch(raw, ln, { s0: s0 - d, s1: s1 + d, y0: () => 0.592 - d, y1: () => 0.782 + d, nu, nv, offset: o });
  pal.add(lamp(0.004, 0.008, 22, 2).pal('gloss').sym());
  const g = lamp(0.0095, 0, 22, 2).uvRect(CELL.tail.uv); atlas.add(g); atlas.add(g.mirrored());
  // the flap over the filler, on the right alone
  pal.add(dc.side(stroke([[1.45, 0.68], [1.45, 0.83], [1.61, 0.83], [1.61, 0.68], [1.45, 0.68]], 0.006), { offset: 0.0045 }).pal('line'));
  const low = planLine(raw, 0.25, -HZ, -1, 0, 88, 90);
  pal.add(sweep(low, 0.215, [[-0.03, -0.035], [0.035, -0.042], [0.042, -0.032], [0.012, 0.03], [-0.02, 0.034]],
    { s1: low.where((p) => p.z - F - 0.38), n: 16, taper: (u) => Math.min(1, (1 - u) / 0.25 + 0.1) }).pal('satinblack').sym());
  // two short pipes on the left
  for (const x of [-0.5, -0.444]) {
    pal.add(cyl(0.025, 0.025, 0.4, 12, { p: [x, 0.272, R - 0.23], r: [Math.PI / 2, 0, 0] }, 'steel', true),
      cyl(0.022, 0.022, 0.01, 12, { p: [x, 0.272, R - 0.05], r: [Math.PI / 2, 0, 0] }, 'well'));
  }
  // the drip rail from the windscreen's foot over the windows to the rear pillar
  const rail = [[-0.6, 0.885], [-0.4, 1.06], [-0.2, 1.235], [-0.1, 1.282], [0.15, 1.292], [0.55, 1.294], [0.88, 1.283], [1.0, 1.245],
    [1.06, 1.18]].map(([z, y]) => [pr.sideX(z, y) + 0.002, y, z]);
  pal.add(tube(rail, 0.007, null, 'plastic', 4).sym());
  // the lip along the boot lid's edge
  const rows = [];
  for (let i = -12; i <= 12; i++) {
    const x = i / 12 * 0.665, u = Math.abs(i) / 12, e = 1 - 0.8 * u ** 6, z = pr.rearZ(x, 0.85), y = pr.topY(x, z - 0.05), d = 0.1 * (1 - 0.5 * u ** 6);
    rows.push([[x, pr.topY(x, z - d) + 0.001, z - d], [x, y + 0.012 * e, z - 0.045], [x, y + 0.026 * e, z + 0.002], [x, y + 0.02 * e, z + 0.01], [x, y - 0.018, z + 0.001]]);
  }
  pal.add(loft(rows, 'satinblack', [0, 1, 0.4]));
}

export function buildE30() {
  const car = classic({
    id: 'e30',
    dims: { length: 4.33, width: 1.65, height: 1.36, wheelbase: 2.57, track: 1.42, wheelRadius: 0.297 }, fo: 0.765,
    body: (F, R) => { const f = F + 0.055, r = R - 0.055; return {
      ds: 0.07, dzMax: 0.15,
      top: [[f, 0.48], [f + 0.004, 0.7, 0.01], [f + 0.016, 0.722, 0.012], [f + 0.07, 0.744, 0.03], [-1.3, 0.832, 0.3], [-0.86, 0.865, 0.1], [-0.77, 0.878, 0.02],
        [-0.27, 1.312, 0.12], [0.3, 1.37, 0.45], [1.0, 1.33, 0.13],
        [1.41, 0.937, 0.06], [1.85, 0.922, 0.2], [r - 0.04, 0.902, 0.025], [r - 0.008, 0.884, 0.015], [r, 0.48]],
      bottom: [[f, 0.48], [f + 0.006, 0.38, 0.03], [f + 0.05, 0.24, 0.04], [f + 0.4, 0.19, 0.1], [1.4, 0.2, 0.1], [r - 0.2, 0.235, 0.08], [r - 0.05, 0.3, 0.04],
        [r - 0.01, 0.4, 0.03], [r, 0.48]],
      w: [[f, 0.725], [f + 0.25, 0.775], [-1.25, 0.8], [-0.5, 0.81], [0.4, 0.815], [1.3, 0.81], [r - 0.25, 0.785], [r, 0.76]],
      yWaist: 0.735, tuck: 0.055, ySill: 0.2, yBelt: [[f, 0.76], [-0.8, 0.84], [0.4, 0.856], [1.35, 0.87], [1.75, 0.93], [r, 0.94]], sh: 0.03,
      ledge: [[-0.9, 0.012], [-0.5, 0.03], [1.2, 0.03], [1.6, 0.012]], th: 0.31, thc: 0.1,
      rs: [[f, 0.012], [f + 0.1, 0.02], [f + 0.4, 0.05], [r - 0.4, 0.05], [r - 0.1, 0.02], [r, 0.012]],
      rr: [[f, 0.025], [-0.8, 0.04], [-0.2, 0.05], [0.9, 0.05], [1.45, 0.04], [r, 0.025]], crown: [[f, 0.012], [-0.8, 0.03], [0.2, 0.035], [1.3, 0.025], [r, 0.012]],
      bow: [[f, 0.075], [f + 0.4, 0.05], [-0.75, 0.12], [-0.2, 0.08], [0.2, 0], [0.9, 0.05], [1.4, 0.08], [r - 0.3, 0.05], [r, 0.075]], bowN: [[f, 4], [-0.7, 2.3], [1.2, 2.5], [r, 4]],
    }; },
    shape: (raw, { bulge, F, R }) => {
      // (nose and tail lean out over their bumpers: what is lower stands further in)
      const P = raw.p, N = raw.n;
      for (let i = 0; i < P.length; i += 3) {
        const front = P[i + 2] < 0, w = Math.min(1, Math.max(0, front ? (F + 0.32 - P[i + 2]) / 0.2 : (P[i + 2] - R + 0.32) / 0.2)); if (!w) continue;
        const k = (front ? 0.16 : 0.09) * w, y0 = front ? 0.7 : 0.87, y = P[i + 1];
        P[i + 2] += (front ? k : -k) * Math.max(0, y0 - Math.max(0.5, y));
        if (y > 0.5 && y < y0) { N[i + 1] -= k * Math.abs(N[i + 2]); const l = Math.hypot(N[i], N[i + 1], N[i + 2]); N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
      }
      foldFlanks(raw, () => 0.752, 0.006, 0.06, 0.12, F + 0.1, R - 0.1);
      // (the bonnet's raised middle, wider towards the screen)
      bulge(raw, 0.7, (x, z) => { if (z > -0.8 || z < F + 0.09) return 0; const w = 0.26 + (z + 2) * 0.15, u = (w - Math.abs(x)) / 0.16 + 0.5,
        e = Math.min(1, (z - F - 0.09) / 0.3, (-0.8 - z) / 0.1); return 0.014 * e * (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)); });
    },
    arch: { f: 0.327, y: 0.31 },
    side: [[[-0.56, 0.869], [0.41, 0.884], [0.41, 1.265], [-0.14, 1.26]], [[0.485, 0.885], [1.03, 0.893], [1.035, 0.93], [1.145, 0.99], [0.985, 1.235], [0.92, 1.26],
      [0.485, 1.265]]], sideR: 0.018,
    frame: 'plastic', frameW: 0.017, sealPal: 'plastic',
    ws: [0.64, -0.7, 0.555, -0.305], rw: [0.575, 1.365, 0.54, 1.055], paneR: 0.035,
    lines: [[[-0.72, 0.24], [-0.74, 0.6], [-0.67, 0.86]], [[0.448, 0.24], [0.448, 0.88]], [[-0.72, 0.24], [0.448, 0.24]]],
    linesTop: [[[0.66, -1.92], [0.72, -0.8]], [[0.6, 1.5], [0.6, 2.19]], [[0, 1.5], [0.6, 1.5]], [[0, -0.02], [0.37, 0], [0.4, 0.04], [0.4, 0.4], [0.37, 0.43], [0, 0.43]]],
    linesRear: [[[0.555, 0.57], [0.555, 0.88]], [[0, 0.57], [0.555, 0.57]]],
    strips: [[[[-0.93, 0.5], [0.93, 0.5]], 0.045, 'plastic'], [[[1.63, 0.5], [1.8, 0.5]], 0.045, 'plastic']],
    sideBits: [['amber', [[-0.86, 0.565], [-0.815, 0.565], [-0.815, 0.59], [-0.86, 0.59]]], ['plastic', [[-0.555, 0.872], [-0.43, 0.875], [-0.43, 0.985]]]],
    handles: [[0.32, 0.79]], handlePal: 'plastic',
    bumperF: { y: 0.445, h: 0.15, out: 0.05, wrap: 0.38, flat: true, paint: true, rub: 0.3, rubY: 0.025, rubPal: 'plastic', taper: false, n: 20 },
    bumperR: { y: 0.45, h: 0.16, out: 0.05, wrap: 0.5, flat: true, paint: true, rub: 0.3, rubY: 0.025, rubPal: 'plastic', taper: false, n: 20 },
    grille: { poly: [[-0.7, 0.54], [0.7, 0.54], [0.7, 0.7], [-0.7, 0.7]], art: true },
    heads: [{ x: 0.6, y: 0.623, r: 0.065, ring: 'plastic', in: -0.014, out: 0.004 }, { x: 0.437, y: 0.623, r: 0.065, ring: 'plastic', in: -0.01, out: 0.004 }],
    rearBits: [['plastic', [[-0.01, 0.59], [0.3, 0.59], [0.3, 0.745], [-0.01, 0.745]]], ['gloss', [[-0.01, 0.762], [0.27, 0.762], [0.27, 0.785], [-0.01, 0.785]]]],
    plate: { f: 0.43, fo: 0.075, r: 0.665, ro: 0.012, text: 'EBM-030', black: true, w: 0.46 }, mirror: { z: -0.42, y: 0.9, w: 0.15, h: 0.1, out: 0.08, c: 'paint' },
    name: { at: [0.38, 0.815, 0.52, 0.845] },
    art: { grille: barsArt(9, 0, '#26282b', '#060607'), tail: tailArt, round: headArt,
      name: (g, w, h) => { g.fillStyle = '#e4e6e8'; g.font = `bold ${h * 0.95}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('325i', w / 2, h * 0.54, w * 0.96); } },
    wheel: { style: 'cap' },
    extra,
    paint: 0xb01217,
  });
  const g = crossWheel(0.297, 0.21, 0.211).toGeometry(), old = new Set();
  car.group.traverse((o) => { if (o.isMesh && /_wheel_/.test(o.name)) { old.add(o.geometry); o.geometry = g; } });
  for (const q of old) { car.triangles += 4 * (g.attributes.position.count - q.attributes.position.count) / 3; q.dispose(); }
  return car;
}
