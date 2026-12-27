// Parked legends: the shared way an old car is drawn from a list of figures (Martin, 24 Dec 2026: "Add some performance and local legend cars
// parking here and there"). Each car is a file beside this one with its measures; none is drivable, they only stand (src/world/parked.js).
// Built on the cars' own kit (../kit.js, ../parts.js), light: paint, glass, plain colours and one small picture, four drawings a car.
//
// Metres, the front towards -z, z 0 half way between the axles, x > 0 the car's right side, y up from the road.
import * as THREE from 'three';
import { Soup, buildBody, cutArches, decals, probe, rpoly, rect, stroke, grow, box, blob, cyl, tube, quad, fromGeo, canvasTex, plate, assembleCar, tintPaint, tintGlass, raycast } from '../kit.js';
import { drawPlate, drawOldPlate, plateCountry } from '../../drawplate.js';
import { planLine, sideLine, sweep, lathe, spokeFace, ySpokeFace, bulge } from '../parts.js';

// the one picture: each part's place in it (512 x 512)
const S = 512, cell = (x, y, w, h) => ({ x, y, w, h, uv: [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S] });
export const CELL = { plate: cell(0, 0, 512, 112), grille: cell(0, 116, 512, 150), round: cell(2, 270, 140, 140), lamp: cell(146, 270, 200, 140), tail: cell(350, 270, 160, 140), name: cell(0, 414, 512, 96) };

// A plate no car can have: a number never begins with a nought. A white one is today's, with the blue band, a black one an old car's; in Riga both are
// Latvia's, the old one with the flag (cars/drawplate.js). Elsewhere (nowhere today) a plain Finnish one.
export function finPlate(g, w, h, text, { black = false } = {}) {
  if (plateCountry() !== 'EST') { if (black) drawOldPlate(g, 0, 0, w, h, text, true); else drawPlate(g, 0, 0, w, h, text); return; }
  g.fillStyle = black ? '#e8e8e4' : '#111'; g.beginPath(); g.roundRect(0, 0, w, h, h * 0.1); g.fill();
  g.fillStyle = black ? '#0b0b0c' : '#f1f1ec'; g.beginPath(); g.roundRect(h * 0.035, h * 0.035, w - h * 0.07, h * 0.93, h * 0.08); g.fill();
  g.fillStyle = black ? '#eeeeea' : '#0d0d0d'; g.font = `bold ${h * 0.76}px "DIN Alternate", "Arial Narrow", Arial, Helvetica, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.save(); g.translate(w / 2, h * 0.55); g.scale(0.9, 1); g.fillText(text, 0, 0); g.restore();
}
const headArt = (g, w, h) => {      // a round lamp's glass over its reflector
  g.fillStyle = '#3a4046'; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w * 0.44, h * 0.4, 2, w / 2, h / 2, w * 0.52);
  r.addColorStop(0, '#ffffff'); r.addColorStop(0.35, '#dfe6ea'); r.addColorStop(0.8, '#9aa5ad'); r.addColorStop(1, '#59636b');
  g.fillStyle = r; g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, 7); g.fill();
  g.strokeStyle = 'rgba(50,60,70,0.28)'; g.lineWidth = 1.5;
  for (let x = 6; x < w; x += 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
};
const lampArt = (g, w, h) => {      // a square one's
  const r = g.createLinearGradient(0, 0, 0, h);
  r.addColorStop(0, '#eef2f4'); r.addColorStop(0.55, '#b9c3c9'); r.addColorStop(1, '#7f8a92'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(40,50,60,0.28)'; g.lineWidth = 1.5;
  for (let x = 6; x < w; x += 9) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  g.strokeStyle = 'rgba(20,24,28,0.6)'; g.lineWidth = 5; g.strokeRect(0, 0, w, h);
};
// thin bars over black: a grille. n rows, k columns
export const barsArt = (n, k = 0, c = '#c9cdd1', bg = '#0a0b0c') => (g, w, h) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.fillStyle = c;
  for (let i = 0; i < n; i++) g.fillRect(0, h * (i + 0.5) / n - h * 0.18 / n, w, h * 0.36 / n);
  for (let i = 0; i < k; i++) g.fillRect(w * (i + 0.5) / k - w * 0.12 / k, 0, w * 0.24 / k, h);
};

// ---- wheels: the tyre with a face of its day
//  steel (pressed, dark holes, a hub cap) | cap (a whole bright cover) | spoke (n spokes) | y (n slim forked ones)
export function oldWheel({ R, width, rimR, style = 'steel', pal = 'silver', cap = 'chrome', white = 0, n = 8, holes = 10, dish = 0.35, big, lip = null }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, seg = 36;
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.35, -hw], [R - 0.02, -hw * 0.95], [R - 0.004, -hw * 0.78], [R, -hw * 0.45], [R, hw * 0.45], [R - 0.004, hw * 0.78], [R - 0.02, hw * 0.95],
    [rimR + sh * 0.35, hw], [rimR - 0.004, hw * 0.82]], 'rubber', seg));
  if (white) s.add(lathe([[R - sh * 0.24, hw * 0.985], [R - sh * (0.24 + white * 0.62), hw * 1.022], [rimR + sh * 0.1, hw * 0.93]], 'whitealloy', seg));
  s.add(lathe([[rimR - 0.012, hw * 0.7], [rimR - 0.012, -hw * 0.7]], 'darkalloy', 24));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.01, 24), { p: [-hw * 0.4, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  s.add(lathe([[rimR - 0.004, hw * 0.74], [rimR + 0.006, hw * 0.86], [rimR, hw * 0.93], [rimR - 0.012, hw * 0.88], [rimR - 0.018, hw * 0.55]], lip || (style === 'cap' ? 'chrome' : pal), seg));
  const f = rimR - 0.016;
  if (style === 'steel') {
    s.add(lathe([[f, hw * 0.62], [f * 0.9, hw * 0.34], [f * 0.66, hw * 0.4], [f * 0.54, hw * 0.62], [f * 0.2, hw * 0.62]], pal, seg));
    for (let i = 0; i < holes; i++) { const a = i * Math.PI * 2 / holes; s.add(cyl(f * 0.085, f * 0.085, 0.006, 10, { p: [hw * 0.37 + 0.003, Math.sin(a) * f * 0.79, Math.cos(a) * f * 0.79], r: [0, 0, -Math.PI / 2] }, 'well')); }
    if (cap) s.add(lathe([[f * 0.5, hw * 0.6], [f * 0.5, hw * 0.78], [f * 0.42, hw * 0.92], [f * 0.2, hw * 1.0], [0.001, hw * 1.02]], cap, 28));
  } else if (style === 'cap') {
    s.add(lathe([[f * 1.02, hw * 0.8], [f * 0.95, hw * 0.96], [f * 0.8, hw * 0.82], [f * 0.55, hw * 0.7], [f * 0.42, hw * 0.8], [f * 0.34, hw * 1.02], [f * 0.15, hw * 1.12], [0.001, hw * 1.14]], cap || 'chrome', seg));
    for (let i = 0; i < n; i++) { const a = i * Math.PI * 2 / n; s.add(box(0.004, f * 0.3, f * 0.05, { p: [hw * 0.79, Math.sin(a) * f * 0.7, Math.cos(a) * f * 0.7], r: [Math.PI / 2 - a, 0, 0] }, 'line')); }
  } else if (style === 'spoke') {
    s.add(cyl(rimR * 0.7, rimR * 0.7, 0.02, 24, { p: [0, 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
    s.add(spokeFace({ n, rf: f, r1: f * 0.4, r2: f * 0.9, big: big ?? Math.PI / n * 0.62, round: 0.01, depth: 0.022, x0: hw * dish, x1: hw * 0.62, pal }));
    s.add(cyl(f * 0.2, f * 0.24, 0.03, 16, { p: [hw * dish + 0.02, 0, 0], r: [0, 0, -Math.PI / 2] }, cap || pal));
  } else {
    s.add(cyl(rimR * 0.7, rimR * 0.7, 0.02, 24, { p: [0, 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
    s.add(ySpokeFace({ n, rf: f, rh: f * 0.24, rfk: f * 0.55, r2: f * 0.93, spread: Math.PI / n * 0.62, ws: [0.012, 0.009], wp: 0.006, depth: 0.02, x0: hw * dish, x1: hw * 0.6, pal }));
    s.add(cyl(f * 0.2, f * 0.24, 0.026, 16, { p: [hw * dish + 0.02, 0, 0], r: [0, 0, -Math.PI / 2] }, cap || pal));
  }
  return { soup: s };
}

// ---- pieces a car may add in its own `extra`
// a flared arch: out metres past the flank, from the arch's edge to r1; a0..a1 degrees (0 rearwards, 90 up)
export function flare(pr, z, y, r, { r1 = r + 0.07, out = 0.04, a0 = -8, a1 = 188, hard = false, n = 26 } = {}) {
  const rows = [], g = new THREE.BufferGeometry(), P = [];
  for (let i = 0; i <= n; i++) {
    const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), at = (q, o) => { const yy = y + q * s, zz = z + q * c; return [(pr.sideX(zz, Math.max(0.22, yy)) || 0) + o, yy, zz]; };
    const base = at(r1, 0.001), e = at(r, 0), X = Math.max(base[0], e[0]) + out;
    const o1 = hard ? at(r1 - 0.012, 0) : at(r + (r1 - r) * 0.5, 0);
    rows.push([base, [hard ? X : base[0] + (X - base[0]) * 0.72, o1[1], o1[2]], [X, e[1], e[2]], [X - 0.05, e[1], e[2]]]);
  }
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const a = rows[i][k], b = rows[i + 1][k], c = rows[i + 1][k + 1], d = rows[i][k + 1]; P.push(...a, ...c, ...b, ...a, ...d, ...c); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals();
  // (smooth along the arch: each corner's way is the mean of the faces that meet there, on its own side of the profile)
  const N = g.attributes.normal.array, m = new Map();
  for (let i = 0; i < P.length; i += 3) { const band = Math.floor(i / 18) % 3, k = `${band}|${P[i].toFixed(4)},${P[i + 1].toFixed(4)},${P[i + 2].toFixed(4)}`, v = m.get(k) || m.set(k, [0, 0, 0]).get(k); v[0] += N[i]; v[1] += N[i + 1]; v[2] += N[i + 2]; }
  for (let i = 0; i < P.length; i += 3) { const band = Math.floor(i / 18) % 3, v = m.get(`${band}|${P[i].toFixed(4)},${P[i + 1].toFixed(4)},${P[i + 2].toFixed(4)}`), l = Math.hypot(...v) || 1; for (let q = 0; q < 3; q++) N[i + q] = v[q] / l; }
  return fromGeo(g).sym();
}
// a plain solid between a list of (z, y) corners, t thick, its middle at x (a fin, a spoiler's end plate)
export function slab(pts, x, t, pal = null, bevel = 0.004) {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(-z, y))), { depth: t, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1 });
  g.translate(0, 0, -t / 2); g.rotateY(Math.PI / 2);
  return fromGeo(g, { p: [x, 0, 0] }, pal);
}
// a wing across the car: chord section swept between -w/2 and w/2
export function wing({ w, z, y, chord = 0.2, t = 0.02, tilt = 0.12, pal = null }) {
  const sh = new THREE.Shape(); sh.moveTo(-chord / 2, 0); sh.quadraticCurveTo(-chord / 2, t, -chord * 0.2, t * 1.1); sh.lineTo(chord / 2, t * 0.35); sh.lineTo(chord / 2, 0); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: w, bevelEnabled: false, curveSegments: 4 }); g.translate(0, 0, -w / 2); g.rotateY(-Math.PI / 2);
  return fromGeo(g, { p: [0, y, z], r: [-tilt, 0, 0] }, pal);
}
// a round lamp standing in the nose: bright ring and glass. ctx.nose(x, y) is where the front is
function roundLamp({ x, y, r, z, ring = 'chrome', out = 0.012, deep = 0.05 }) {
  const s = new Soup(), m = { p: [x, y, z - out], r: [0, Math.PI / 2, 0] };
  s.add(lathe([[r * 1.0, 0.0], [r * 1.1, 0.012], [r * 1.18, 0.004], [r * 1.2, -deep]], ring, 26).xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(m.p[0], m.p[1], m.p[2])));
  const glass = fromGeo(new THREE.SphereGeometry(r * 2.2, 20, 5, 0, Math.PI * 2, 0, Math.asin(1 / 2.2))), P = glass.p, c = r * 2.2 * Math.cos(Math.asin(1 / 2.2)), U = [];
  for (let i = 0; i < P.length; i += 3) U.push(0.5 - P[i] / r / 2, 0.5 - P[i + 2] / r / 2);
  glass.uv = U;
  glass.xform(new THREE.Matrix4().makeTranslation(0, -c, 0)).xform(new THREE.Matrix4().makeRotationX(-Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(m.p[0], m.p[1], m.p[2] - 0.001));
  return { ring: s, glass: glass.uvRect(CELL.round.uv) };
}

const lw = 0.007;
// ---- a car out of its list
export function classic(s) {
  const D = s.dims, HZ = D.wheelbase / 2, F = -HZ - s.fo, R = F + D.length, hw = D.width / 2;
  const raw = buildBody({ ds: 0.06, dzMax: 0.13, ledge: 0.008, th: 0.36, rs: 0.05, ...s.body(F, R, HZ) }).soup;
  if (s.shape) s.shape(raw, { bulge, HZ, F, R });
  const pr = probe(raw), aF = s.arch.f, aR = s.arch.r ?? aF, aY = s.arch.y ?? D.wheelRadius;
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: aY, r: aF }, { z: HZ, y: s.arch.yr ?? aY, r: aR }], { halfWidth: hw });
  const dc = decals(shell), paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner), atlas = new Soup();
  const ff = { filter: (v) => v[2] < F + (s.noseD ?? 0.4) }, fr = { filter: (v) => v[2] > R - (s.tailD ?? 0.4) };
  const ctx = { s, D, HZ, F, R, hw, pr, dc, raw, shell, paint, glass, pal, atlas, ff, fr, Soup, THREE };

  // the second colour first, under everything else: over: [[pal, 'top' | 'side' | 'rear' | 'front', poly or polys, options]]
  for (const [c, way, poly, o = {}] of s.over || []) { const q = dc[way](poly, { offset: 0.0022, minFacing: 0.05, ...(way === 'front' ? ff : way === 'rear' ? fr : {}), ...o }).pal(c); pal.add(way === 'side' ? q.sym() : q); }

  // --- glass: the side windows, the windscreen and the rear window in their frames
  const fr1 = s.frame || 'chrome', fw = s.frameW ?? 0.014;
  for (const p of s.side) { const q = rpoly(p, s.sideR ?? 0.025, 3); pal.add(dc.side(grow(q, fw), { offset: 0.003 }).pal(fr1).sym()); glass.add(dc.side(q, { offset: 0.005 }).sym()); }
  if (s.posts) pal.add(dc.side(s.posts.map((p) => rect(...p)), { offset: 0.0062 }).pal(s.postPal || fr1).sym());
  const pane = ([xb, zb, xt, zt], r) => rpoly([[-xb, zb], [xb, zb], [xt, zt], [-xt, zt]], r);
  for (const p of [s.ws, s.rw]) if (p) {
    const q = pane(p, s.paneR ?? 0.05);
    pal.add(dc.top(grow(q, 0.018), { offset: 0.003, minFacing: 0.12 }).pal(s.sealPal || 'gloss')); if (s.frameWs) pal.add(dc.top(grow(q, 0.009), { offset: 0.0038, minFacing: 0.12 }).pal(s.frameWs));
    glass.add(dc.top(q, { offset: 0.005, minFacing: 0.12 }));
  }
  if (s.hatch) {      // a rear window that stands (a hatch, an estate): corners in (x, y) from behind
    const [xb, yb, xt, yt] = s.hatch, q = rpoly([[-xb, yb], [xb, yb], [xt, yt], [-xt, yt]], s.paneR ?? 0.05), o = { minFacing: 0.05, filter: (v) => v[2] > R - (s.hatchD ?? 0.9) };
    pal.add(dc.rear(grow(q, 0.018), { offset: 0.003, ...o }).pal(s.sealPal || 'gloss')); glass.add(dc.rear(q, { offset: 0.005, ...o }));
  }

  // --- shut lines, strips along the flank, handles
  for (const l of s.lines || []) pal.add(dc.side(stroke(l, lw), { offset: 0.0045 }).pal('line').sym());
  for (const l of s.linesTop || []) pal.add(dc.top(stroke(l, lw), { offset: 0.0045, minFacing: 0.3 }).pal('line').sym());
  for (const l of s.linesRear || []) pal.add(dc.rear(stroke(l, lw), { offset: 0.0045, minFacing: 0.05, ...fr }).pal('line').sym());
  for (const [p, h, c] of s.strips || []) pal.add(dc.side(stroke(p, h), { offset: 0.0065 }).pal(c || 'chrome').sym());
  for (const [z, y] of s.handles || []) pal.add(blob(0.02, 0.018, 0.13, { p: [pr.sideX(z, y) + 0.012, y, z] }, s.handlePal || 'chrome', 4, 5).sym());
  if (s.gutter !== null) { const [z0, z1, y] = s.gutter || []; if (y) pal.add(dc.side(stroke(Array.isArray(y) ? y : [[z0, y], [z1, y]], 0.01), { offset: 0.012, minFacing: 0 }).pal(s.gutterPal || fr1).sym()); }

  // --- bumpers: a bar along the nose and the tail, round the corners to z `wrap` from the end
  const bumper = (b, dir) => {
    if (!b) return;
    const end = dir < 0 ? F : R, ln = planLine(raw, b.at ?? b.y, dir < 0 ? -HZ : HZ, dir, 0, 88, 90), zz = end - dir * (b.wrap ?? 0.35), h = b.h / 2, o = b.out ?? 0.05, i0 = b.gap ?? 0.012;
    const s1 = ln.where((p) => dir * (zz - p.z)), round = b.round ?? 0.4;
    const prof = b.flat ? [[i0 - 0.02, -h], [i0 + o, -h], [i0 + o + 0.004, -h * 0.6], [i0 + o + 0.004, h * 0.6], [i0 + o, h], [i0 - 0.02, h]]
      : [[i0 - 0.02, -h], [i0 + o * (1 - round), -h * 0.92], [i0 + o * 0.94, -h * 0.5], [i0 + o, 0], [i0 + o * 0.94, h * 0.5], [i0 + o * (1 - round), h * 0.92], [i0 - 0.02, h]];
    const t = b.paint ? paint : pal, q = sweep(ln, b.y, prof, { s1, n: b.n ?? 22, taper: b.taper === false ? null : (u) => Math.min(1, (1 - u) / 0.08 + 0.25) });
    t.add((b.paint ? q : q.pal(b.pal || 'chrome')).sym());
    if (b.rub) pal.add(sweep(ln, b.y + (b.rubY ?? 0), [[i0 + o - 0.002, -h * b.rub], [i0 + o + 0.012, -h * b.rub * 0.8], [i0 + o + 0.012, h * b.rub * 0.8], [i0 + o - 0.002, h * b.rub]], { s1: s1 * 0.985, n: 20 }).pal(b.rubPal || 'rubber').sym());
    for (const x of b.over || []) { const z = dir < 0 ? pr.frontZ(x, b.y) - i0 - o : pr.rearZ(x, b.y) + i0 + o; pal.add(blob(0.05, b.h * 1.7, 0.05, { p: [x, b.y, z] }, b.pal || 'chrome', 3, 6).sym()); }
    ctx[dir < 0 ? 'lineF' : 'lineR'] = ln;
  };
  bumper(s.bumperF, -1); bumper(s.bumperR, 1);

  // --- the face: grille, lamps, winkers
  const G = s.grille;
  if (G) {
    if (G.ring) pal.add(dc.front(grow(G.poly, G.ringW ?? 0.012), { offset: 0.0035, minFacing: -0.1, ...ff }).pal(G.ring));
    if (G.art) atlas.add(dc.front(G.poly, { offset: 0.006, minFacing: -0.1, ...ff }).uvRect(CELL.grille.uv)); else pal.add(dc.front(G.poly, { offset: 0.006, minFacing: -0.1, ...ff }).pal(G.pal || 'gloss'));
  }
  for (const l of s.heads || []) {
    if (l.r) { const q = roundLamp({ z: pr.frontZ(l.x, l.y) + (l.in ?? 0), ...l }); pal.add(q.ring.sym()); atlas.add(q.glass); atlas.add(q.glass.mirrored()); } else {
      const p = rpoly(l.poly, l.round ?? 0.012, 3);
      pal.add(dc.front(grow(p, 0.01), { offset: 0.004, minFacing: 0, ...ff }).pal(l.ring || 'gloss').sym()); const g = dc.front(p, { offset: 0.007, minFacing: 0, ...ff }).uvRect(CELL.lamp.uv); atlas.add(g); atlas.add(g.mirrored());
    }
  }
  for (const [c, p, r = 0.008] of s.frontBits || []) pal.add(dc.front(rpoly(p, r, 2), { offset: 0.0075, minFacing: -0.2, ...ff }).pal(c).sym());

  // --- the back: lamps as plain coloured glass (reflector: red, amber, lens: white), or a picture
  for (const [c, p, r = 0.01] of s.tails || []) {
    if (c === 'art') { const g = dc.rear(rpoly(p, r, 3), { offset: 0.007, minFacing: 0.02, ...fr }).uvRect(CELL.tail.uv); atlas.add(g); atlas.add(g.mirrored()); } else pal.add(dc.rear(rpoly(p, r, 3), { offset: c === 'chrome' || c === 'gloss' ? 0.004 : 0.007, minFacing: 0.02, ...fr }).pal(c).sym());
  }
  for (const [x, y, r, c = 'reflector', ring = 'chrome'] of s.tailsRound || []) {
    const z = pr.rearZ(x, y);
    pal.add(cyl(r * 1.16, r * 1.22, 0.03, 20, { p: [x, y, z + 0.004], r: [Math.PI / 2, 0, 0] }, ring).sym()); pal.add(blob(r * 2, r * 2, 0.05, { p: [x, y, z + 0.014] }, c, 2, 8).sym());
  }
  for (const [c, p, r = 0.008] of s.rearBits || []) pal.add(dc.rear(rpoly(p, r, 2), { offset: 0.0075, minFacing: -0.2, ...fr }).pal(c).sym());
  for (const [c, p] of s.sideBits || []) pal.add(dc.side(rpoly(p, 0.006, 2), { offset: 0.007 }).pal(c).sym());
  if (s.name) { const [x0, y0, x1, y1] = s.name.at; atlas.add(dc.rear(rect(x0, y0, x1, y1), { offset: 0.0085, minFacing: 0.05, ...fr }).uvRect(CELL.name.uv)); }

  // --- plates, mirrors, pipes
  const pw = s.plate?.w ?? 0.44, ph = pw * CELL.plate.h / CELL.plate.w * 1.05;
  if (s.plate?.f != null) { const y = s.plate.f, p = plate([s.plate.fx ?? 0, y, pr.frontZ(0, y) - (s.plate.fo ?? 0.075)], CELL.plate.uv, { front: true, tilt: 0, w: pw, h: ph }); atlas.add(p.face); pal.add(p.back); }
  if (s.plate?.r != null) { const y = s.plate.r, p = plate([0, y, pr.rearZ(0, y) + (s.plate.ro ?? 0.012)], CELL.plate.uv, { tilt: s.plate.tilt ?? 0, w: pw, h: ph }); atlas.add(p.face); pal.add(p.back); }
  if (s.mirror) {
    const { z, y, w = 0.12, h = 0.08, out = 0.09, c = 'chrome', wingZ = null } = s.mirror, x = wingZ != null ? pr.sideX(wingZ, y) - 0.06 : pr.sideX(z, y), zz = wingZ ?? z, yy = wingZ != null ? pr.topY(x, wingZ) + 0.13 : y + 0.05;
    (c === 'paint' ? paint : pal).add((c === 'paint' ? blob(w, h, 0.06, { p: [x + out, yy, zz] }, null, 3, 6) : blob(w, h, 0.05, { p: [x + out, yy, zz] }, c, 3, 6)).sym());
    pal.add(tube([[x - 0.01, yy - (wingZ != null ? 0.14 : 0.05), zz - 0.02], [x + out * 0.6, yy - 0.02, zz - 0.01], [x + out, yy, zz]], 0.007, null, c === 'paint' ? 'plastic' : c, 5).sym());
  }
  for (const [x, y, r = 0.022] of s.pipes || []) { pal.add(cyl(r, r, 0.6, 10, { p: [x, y, R - 0.29], r: [Math.PI / 2, 0, 0] }, s.pipePal || 'steel', true)); pal.add(cyl(r * 0.9, r * 0.9, 0.01, 10, { p: [x, y, R - 0.02], r: [Math.PI / 2, 0, 0] }, 'well')); }
  if (s.wipers !== false && s.ws) {
    const [xb, zb, , zt] = s.ws, zp = zb + 0.015;
    for (const x of [-xb * 0.62, xb * 0.08]) { const p = []; for (let k = 0; k <= 3; k++) { const xx = x + 0.42 * k / 3, z = zp + (zt - zb) * 0.1 * k / 3; p.push([xx, pr.topY(xx, z) + 0.012, z]); } pal.add(tube(p, 0.006, null, 'plastic', 4)); }
  }
  if (s.extra) s.extra(ctx);

  const art = s.art || {}, tex = canvasTex(S, S, (g) => {
    g.clearRect(0, 0, S, S);
    const at = (c, f) => { if (!f) return; g.save(); g.translate(c.x, c.y); g.beginPath(); g.rect(0, 0, c.w, c.h); g.clip(); f(g, c.w, c.h); g.restore(); };
    at(CELL.plate, art.plate || ((q, w, h) => finPlate(q, w, h, s.plate?.text || 'LNR-010', { black: s.plate?.black })));
    at(CELL.grille, art.grille); at(CELL.round, art.round || headArt); at(CELL.lamp, art.lamp || lampArt); at(CELL.tail, art.tail); at(CELL.name, art.name);
  });
  const W = s.wheel, wheel = oldWheel({ R: D.wheelRadius, width: 0.16, rimR: D.wheelRadius * 0.62, ...W });
  const car = assembleCar({ id: s.id, dims: D, parts: { paint, glass, pal, atlas }, tex: { atlas: tex }, wheel, wheelFront: s.wheelFront ? oldWheel({ R: D.wheelRadiusFront ?? D.wheelRadius, width: 0.16, rimR: D.wheelRadius * 0.62, ...W, ...s.wheelFront }) : null });
  tintGlass(car, s.id, { color: 0x1a2226, metalness: 0.8, roughness: 0.05, ...s.glassLook });
  return tintPaint(car, s.id, s.paint, { metalness: 0.05, roughness: 0.38, ...s.finish });
}
export { Soup, rpoly, rect, stroke, grow, box, blob, cyl, tube, quad, fromGeo, raycast, sideLine, planLine, sweep, lathe, bulge, THREE };
