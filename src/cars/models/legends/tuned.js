// What a tuned car has over the one that left the works (Martin, 24 Dec 2026: "what about tuner and performance and drift scene"): deep wheels that lean
// in, bolted arches, wings on feet, blades under the nose, the big cooler behind it, bars of a cage behind the glass, colours of a livery. Pieces for a
// parked car's own `extra` (./classic.js); every graphic is made up, no firm's, club's or driver's name on any of them.
import { CELL, slab, wing, flare, Soup, box, cyl, tube, fromGeo, stroke, rpoly, rect, planLine, sweep, lathe, THREE } from './classic.js';
import { rewheel } from './escort2.js';

const turn = (x, y, z) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(x, y, z, 'YXZ'));

// ---- wheels
// A deep wheel of two or three pieces: a bright lip going down to a small face. R the tyre, rimR the rim, width the rim's; stretch: how much narrower the
// tread is than the rim (a tyre pulled wide); deep 0..1: how far in the face stands; camber (rad): the top leans in; steer (rad): turned, both front ones alike.
//  kind: 'spoke' n plain spokes | 'split' n spokes slit down the middle | 'mesh' n crossed bars | 'star' n fat short spokes with round windows | 'plate' a turbine plate
// Some 1,300 to 1,900 triangles.
export function deepWheel({ R, rimR, width, n = 5, kind = 'spoke', pal = 'silver', lip = 'polished', hub = pal, deep = 0.45, thin = 0.024, stretch = 0.08, camber = 0, steer = 0, bolts = 0, nuts = 5, disc = true, caliper = null }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, tw = hw * (1 - stretch), seg = 32, f = rimR - 0.012, xF = hw * (1 - 1.15 * deep);
  s.add(lathe([[rimR - 0.004, -hw * 0.9], [rimR + sh * 0.35, -hw * 0.98], [R - 0.014, -tw * 0.96], [R, -tw * 0.8], [R, tw * 0.8], [R - 0.014, tw * 0.96], [rimR + sh * 0.35, hw * 0.98], [rimR + 0.002, hw * 0.93]], 'rubber', 34));
  s.add(lathe([[rimR + 0.008, hw * 0.9], [rimR + 0.007, hw], [rimR - 0.004, hw * 1.01], [f, hw * 0.94], [f - 0.002, xF + 0.03], [f * 0.93, xF + 0.004]], lip, seg));
  s.add(lathe([[f, xF], [f, -hw * 0.8]], 'darkalloy', 20));
  s.add(fromGeo(new THREE.CircleGeometry(f, 20), { p: [-hw * 0.55, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  if (disc) s.add(cyl(f * 0.74, f * 0.74, 0.018, 20, { p: [Math.min(0, xF - 0.05), 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
  // the face: a round plate with its windows cut out
  const g0 = f * 0.95, sp = new THREE.Shape(); sp.absarc(0, 0, g0, 0, Math.PI * 2, false);
  const hole = (p) => sp.holes.push(new THREE.Path(p.map(([r, a]) => new THREE.Vector2(r * g0 * Math.cos(a), r * g0 * Math.sin(a))))), at = (r, w) => Math.asin(Math.min(0.95, w / (r * g0)));
  const P = Math.PI * 2 / n;
  for (let i = 0; i < n; i++) {
    const m = (i + 0.5) * P + Math.PI / 2, c = i * P + Math.PI / 2, h = (r, w) => P / 2 - at(r, w);
    if (kind === 'mesh') {
      hole([[0.34, m], [0.52, m + h(0.52, thin * 0.62)], [0.68, m], [0.52, m - h(0.52, thin * 0.62)]]);
      hole([[0.6, c], [0.9, c + h(0.9, thin * 0.62)], [0.92, c], [0.9, c - h(0.9, thin * 0.62)]]);
    } else if (kind === 'star') {
      hole(Array.from({ length: 10 }, (_, k) => { const a = k * Math.PI / 5, x = 0.66 + 0.2 * Math.cos(a), y = 0.2 * Math.sin(a) * Math.min(1.6, 4.6 / n * 1.2); return [Math.hypot(x, y), m + Math.atan2(y, x)]; }));
    } else if (kind === 'plate') {
      hole([[0.5, m - P * 0.2], [0.5, m + P * 0.12], [0.88, m + P * 0.36], [0.88, m - P * 0.02]]);
    } else {
      const a = h(0.32, thin), b = h(0.9, thin * 0.85), q = h(0.6, thin * 0.9);
      hole([[0.34, m - a * 0.55], [0.34, m + a * 0.55], [0.42, m + h(0.42, thin)], [0.6, m + q], [0.86, m + h(0.86, thin * 0.85)], [0.91, m + b * 0.75], [0.92, m], [0.91, m - b * 0.75], [0.86, m - h(0.86, thin * 0.85)], [0.6, m - q], [0.42, m - h(0.42, thin)]]);
      if (kind === 'split') hole([[0.36, c], [0.5, c + at(0.5, thin * 0.34)], [0.88, c + at(0.88, thin * 0.42)], [0.88, c - at(0.88, thin * 0.42)], [0.5, c - at(0.5, thin * 0.34)]]);
    }
  }
  const g = new THREE.ExtrudeGeometry(sp, { depth: 0.022, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 1, curveSegments: 14 }); g.rotateY(Math.PI / 2);
  const face = fromGeo(g, null, pal), q = new Soup(), sink = Math.min(0.03, hw * 0.2);
  for (let i = 0; i < face.p.length; i += 9) {      // (its back is never seen)
    if (face.n[i] < -0.9 && face.n[i + 3] < -0.9) continue;
    for (let j = i; j < i + 9; j += 3) { const y = face.p[j + 1], z = face.p[j + 2], t = Math.min(1, Math.hypot(y, z) / g0); q.p.push(face.p[j] - 0.011 + xF - sink * (1 - t ** 1.5), y, z); q.n.push(face.n[j], face.n[j + 1], face.n[j + 2]); }
  }
  s.add(q.pal(pal));
  const x0 = xF - sink; s.add(lathe([[f * 0.2, x0], [f * 0.18, x0 + 0.03], [f * 0.13, x0 + 0.038], [0.001, x0 + 0.04]], hub, 12));
  for (let i = 0; i < nuts; i++) { const a = (i + 0.5) * Math.PI * 2 / nuts; s.add(cyl(0.01, 0.01, 0.03, 6, { p: [x0 + 0.02, Math.sin(a) * f * 0.28, Math.cos(a) * f * 0.28], r: [0, 0, -Math.PI / 2] }, 'steel')); }
  for (let i = 0; i < bolts; i++) { const a = i * Math.PI * 2 / bolts; s.add(box(0.008, 0.009, 0.009, { p: [xF + 0.013, Math.sin(a) * f * 0.92, Math.cos(a) * f * 0.92] }, 'gold')); }
  if (caliper) s.add(box(0.05, f * 0.62, f * 0.3, { p: [Math.min(0.01, xF - 0.045), f * 0.1, f * 0.52], r: [0.3, 0, 0] }, caliper));
  if (camber || steer) s.xform(turn(0, 0, camber)).xform(turn(0, steer, 0));
  return s;
}
// the wheels put on: front and rear lists as deepWheel takes them (f: what differs in front)
export const shod = (car, rear, f = {}) => rewheel(car, deepWheel(rear), deepWheel({ ...rear, ...f }));

// ---- aero
// A wing on two feet, its ends in plates: w across, at z and y (its underside), feet: their x, foot: how high the boot is under them, lean: how far forward the feet stand
export function gtWing({ w = 1.5, z, y, chord = 0.24, tilt = 0.13, t = 0.026, feet = 0.4, foot, lean = 0.08, end = 0.17, pal = 'satinblack', metal = 'darkalloy', slat = false }) {
  const s = new Soup(); s.add(wing({ w, z, y, chord, t, tilt, pal }));
  if (slat) s.add(wing({ w: w * 0.99, z: z + chord * 0.58, y: y + 0.045, chord: chord * 0.34, t: 0.012, tilt: tilt + 0.3, pal }));
  s.add(slab([[z - chord * 0.62, y - end * 0.55], [z + chord * 0.7, y - end * 0.4], [z + chord * 0.72, y + end * 0.55], [z - chord * 0.5, y + end * 0.28]], w / 2 + 0.004, 0.008, pal, 0.001).sym());
  s.add(slab([[z - lean - 0.09, foot - 0.02], [z - lean + 0.05, foot - 0.02], [z + 0.04, y + 0.01], [z - 0.05, y + 0.006]], feet, 0.012, metal, 0.001).sym());
  return s;
}
// A flat blade under the nose: line = planLine(...) at its height, out metres before it, back to z1
export function splitter(raw, { y = 0.13, at = y + 0.06, HZ, z1, out = 0.07, t = 0.012, pal = 'satinblack', n = 18 }) {
  const ln = planLine(raw, at, -HZ, -1, 0, 88, 70), e = ln.where((p) => p.z - z1);
  return sweep(ln, y, [[-0.12, -t], [out, -t], [out + 0.006, 0], [out, t], [-0.12, t]], { s1: e, n, taper: (u) => Math.min(1, (1 - u) / 0.12 + 0.25) }).pal(pal).sym();
}
// Two little fins on each corner of the nose
export function canards(pr, { z, y = [0.34, 0.46], l = 0.26, w = 0.07, tilt = 0.28, pal = 'satinblack' }) {
  const s = new Soup();
  for (const q of y) { const x = pr.sideX(z, q); if (x) s.add(box(w, 0.006, l, { p: [x + w * 0.3, q, z], r: [tilt, 0.12, -0.12] }, pal)); }
  return s.sym();
}
// The floor's fins under the tail
export const diffuser = (R, { y = 0.2, w = 0.55, n = 5, l = 0.3, pal = 'satinblack' }) => {
  const s = box(w * 2, 0.012, l, { p: [0, y, R - l / 2 + 0.03], r: [-0.22, 0, 0] }, pal);
  for (let i = 0; i < n; i++) s.add(slab([[R - l + 0.03, y - 0.07], [R + 0.04, y - 0.06], [R + 0.05, y + 0.05], [R - l + 0.03, y - 0.02]], w * (2 * i / (n - 1) - 1), 0.008, pal, 0));
  return s;
};
// An arch bolted on over the old one: the flare and its screws (paint or a palette name)
export function bolted(pr, z, y, r, { r1 = r + 0.085, out = 0.055, a0 = -8, a1 = 188, n = 22, screws = 9, pal = 'steel' } = {}) {
  const arch = flare(pr, z, y, r, { r1, out, a0, a1, hard: true, n }), s = new Soup();
  for (let i = 0; i < screws; i++) {
    const a = (a0 + 12 + (a1 - a0 - 24) * i / (screws - 1)) * Math.PI / 180, q = r1 - 0.018, yy = y + q * Math.sin(a), zz = z + q * Math.cos(a), x = pr.sideX(zz, Math.max(0.22, yy));
    if (x) s.add(cyl(0.007, 0.009, 0.01, 6, { p: [x + out * 0.45, yy, zz], r: [0, 0, -Math.PI / 2] }, pal));
  }
  return { arch, screws: s.sym() };
}
// A tow strap hanging from the nose or the tail, a red loop
export const strap = (x, y, z, dir, uv) => tube([[x, y, z], [x, y - 0.01, z + dir * 0.05], [x + 0.012, y - 0.07, z + dir * 0.07], [x + 0.02, y - 0.1, z + dir * 0.03], [x + 0.012, y - 0.05, z + dir * 0.012]], 0.011, null, null, 4).uvRect(uv);
// One big pipe cut at a slant, from under the tail
export const bigPipe = (x, y, R, { r = 0.048, l = 0.24, up = 0.1, pal = 'polished' } = {}) => { const s = cyl(r, r * 0.96, l, 16, { p: [x, y, R - l / 2 + 0.07], r: [Math.PI / 2 - up, 0, 0] }, pal, true); return s.add(cyl(r * 0.9, r * 0.9, 0.006, 14, { p: [x, y + 0.004, R + 0.045], r: [Math.PI / 2 - up, 0, 0] }, 'well')); };
// Bars of a cage seen through the glass: lines [[z, y], ...] of the side windows laid on their glass, [[x, z], ...] of the rear or front screen
export const cage = (dc, { side = [], top = [], w = 0.03, pal = 'gunmetal' }) => {
  const s = new Soup();
  for (const l of side) s.add(dc.side(stroke(l, w), { offset: 0.013 }).pal(pal).sym());
  for (const l of top) s.add(dc.top(stroke(l, w), { offset: 0.013, minFacing: 0.12 }).pal(pal));
  return s;
};

// ---- the shell
// (the shell is made in halves: its middle line takes the light as the skin beside it does, or an edge across the car shows a notch there)
export const evenMiddle = (raw) => {
  const P = raw.p, N = raw.n, by = new Map(), mid = (i) => Math.abs(P[i]) < 1e-5, key = (i) => `${P[i + 1].toFixed(4)}|${P[i + 2].toFixed(4)}`;
  for (let t = 0; t < P.length; t += 9) for (const a of [t, t + 3, t + 6]) if (mid(a)) for (const b of [t, t + 3, t + 6]) {
    const d = Math.hypot(P[a + 1] - P[b + 1], P[a + 2] - P[b + 2]); if (!mid(b) && d < 0.02 && !(by.get(key(a))?.[0] <= d)) by.set(key(a), [d, N[b + 1], N[b + 2]]);
  }
  for (let i = 0; i < P.length; i += 3) { const q = mid(i) && by.get(key(i)), l = q && Math.hypot(q[1], q[2]); if (l) { N[i] = 0; N[i + 1] = q[1] / l; N[i + 2] = q[2] / l; } }
};
// a smooth skin over rows of points, its outside up and back (a lip or a tail on the boot)
export const skin = (rows) => {
  const n = rows[0].length, g = new THREE.BufferGeometry(), I = [];
  for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < n - 1; k++) { const a = i * n + k, b = a + 1, c = a + n, d = c + 1; I.push(a, b, c, b, d, c); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(rows.flat(2), 3)); g.setIndex(I); g.computeVertexNormals(); return fromGeo(g);
};

// ---- colours and graphics out of the car's one picture (a cell of it that the car needs for nothing else)
// (u and v from 0 to 1 inside a cell -> the picture's own)
export const slice = (c, u0, v0, u1, v1) => { const [a, b, d, e] = CELL[c].uv; return [a + (d - a) * u0, b + (e - b) * v0, a + (d - a) * u1, b + (e - b) * v1]; };
// flat colours in one cell: { art, uv(i) }
export function swatches(cellName, cols) {
  const k = Math.ceil(Math.sqrt(cols.length)), rows = Math.ceil(cols.length / k);
  return {
    art: (g, w, h) => cols.forEach((c, i) => { g.fillStyle = c; g.fillRect((i % k) * w / k, Math.floor(i / k) * h / rows, w / k + 1, h / rows + 1); }),
    uv: (i) => { const x = i % k, y = rows - 1 - Math.floor(i / k); return slice(cellName, (x + 0.35) / k, (y + 0.35) / rows, (x + 0.65) / k, (y + 0.65) / rows); },
  };
}
// words side by side in one cell: list of [text, font, colour, background or null]; { art, uv(i) }
export const words = (cellName, list) => ({
  art: (g, w, h) => list.forEach(([t, font, c, bg], i) => {
    const x = w * i / list.length, q = w / list.length; if (bg) { g.fillStyle = bg; g.fillRect(x, 0, q, h); }
    g.fillStyle = c; g.font = font.replace('$', String(Math.round(h * 0.86))); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x + q / 2, h * 0.54, q * 0.94);
  }),
  uv: (i) => slice(cellName, i / list.length + 0.004, 0.02, (i + 1) / list.length - 0.004, 0.98),
});
// A graphic on both flanks: a patch dc.side(...) in the colours at uv. A word reads from left to right on both sides
export const flanks = (atlas, soup, uv) => { atlas.add(soup.clone().uvRect([uv[2], uv[1], uv[0], uv[3]])); atlas.add(soup.mirrored().uvRect(uv)); };
// The cooler behind the nose: thin rows of a bright core between two end tanks (for the grille's cell)
export const coreArt = (n = 13, c = '#aeb4ba') => (g, w, h) => {
  g.fillStyle = '#15171a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) { g.fillStyle = c; g.fillRect(w * 0.06, h * (i + 0.2) / n, w * 0.88, h * 0.42 / n); }
  g.fillStyle = 'rgba(20,22,26,0.45)'; for (let x = w * 0.06; x < w * 0.94; x += 5) g.fillRect(x, 0, 2, h);
  g.fillStyle = '#c9ced3'; g.fillRect(0, 0, w * 0.06, h); g.fillRect(w * 0.94, 0, w * 0.06, h);
};
export * from './classic.js';
