// Kesklinna sild, Tallinna mnt over the Pärnu river (Martin, 8 Dec 2026, kaardista: "detail pärnu when going over the
// bridge (bridge details itself for instance sidewalk seems to be missing)"), from his Street View shots of Sept 2022
// and 2023 and the Land Board's 10 cm orthophoto (measured, never pasted):
//   - the deck at its real width, 12.1 m (the map's was 9.6 m, the road alone): a pavement on each side behind a steel
//     guard rail 4.2 m out from the middle, and the car is held at the guard rail as on the real bridge;
//   - the white railing along both edges, square posts with caps and close upright bars, and the dark blue square
//     panels with a white medallion in it by the pylons and along the land ends;
//   - the four grey pylons over the two middle piers (27.7 m apart, the map's lamps on them mark the places): a block
//     out past the edge of the deck with the blue and white nested diamonds on its faces along the bridge, a flared foot,
//     the tall shaft with its small pyramid, and two LED lamps on arms reaching out over the road; under each block the
//     pier comes out to it, rounded on the downstream side and pointed upstream;
//   - the tall white lamp posts with two arms in a Y at the guard rails, where the map's lamps stand (every 45 m or so);
//   - the piers spaced as on the photo (27.7 m) instead of the map's even guess.
// One plain-colour mesh for the big parts, one for the rails and posts held to 450 m, one small picture (the bars, the
// panel, the diamonds) shared by all, built through the work queue when the car comes within 650 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { shapes } from '../tln/piritasild.js';

const NAME = 'Tallinna mnt', NEAR = [2705, 1635];
const HW = 6.05, GUARD = 4.2, SHIFT = 0.45;            // half width, the guard rails' line, the photo's middle west of the map's
const PYLON_T = [131.8, 159.5], PIER = 27.7;            // the pylons' stations along the deck (from its north end)
const LAMP_T = [39.3, 85.9, 207.9, 253.0];               // the white lamp posts' stations
const RAIL_T = [22, 282];                                // the railing's run (the ramps of the cycle paths curl away past it)
const BANK_T = [41, 255];                                // the river's banks
const PED = { a: 1.0, l0: 5.95, l1: 8.25, h: 2.45 };    // the pylon's block: along, from and to (lateral), height over the deck
const GREY = 0x8d8c89, GREY2 = 0x9b9a96, WHITE = 0xefeeea, STEEL = 0xa4a8ad, DARK = 0x3b3e43;

let deck = null;
const find = (decks) => decks.find((d) => d.name === NAME && d.b === 'girder' && Math.hypot(d.pts[0][0] - 2684, d.pts[0][1] - 1492) < 30);

// The deck as it is: wider, nudged to the photo's middle, railings and lamps drawn here (the piers stay the deck's, at
// the photo's places), the car held at the guard rail. Before the map's squares load (main.js, the Pärnu branch).
export function sildDeck(decks) {
  const d = find(decks);
  if (!d) return null;
  const P = d.pts, a = P[0], b = P[P.length - 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / L, nz = (b[0] - a[0]) / L;
  d.pts = P.map((q) => [q[0] + nx * SHIFT, q[1] + nz * SHIFT, ...q.slice(2)]);
  d.hw = HW;
  if (d.ws) d.ws = d.ws.map(() => HW);
  d.ri = HW - GUARD + 0.1;
  d.nr = 1;
  // the piers where the photo has them: the pylons' two and every 27.7 m from them, the first and last on the banks
  const cum = [0];
  for (let i = 1; i < d.pts.length; i++) cum.push(cum[i - 1] + Math.hypot(d.pts[i][0] - d.pts[i - 1][0], d.pts[i][1] - d.pts[i - 1][1]));
  d.cum = cum; d.len = cum[cum.length - 1]; d.main = [0, d.len];
  d.piers = [];
  for (let k = -4; k <= 5; k++) { const t = PYLON_T[0] + k * PIER; if (t > 4 && t < d.len - 4) d.piers.push(t); }
  d.x0 -= 1; d.x1 += 1; d.z0 -= 1; d.z1 += 1;
  deck = d;
  return d;
}

// the map's lamp posts and the pole on the bridge (the white posts and the pylons' lamps are drawn here)
export function sildClear(data) {
  const out = new Set(), a = [2683.8 - 0.445, 1492.5 + 0.069], b = [2728.1 - 0.445, 1779.2 + 0.069];
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
  for (const [key, arr] of Object.entries(data.sectors)) {
    if (key !== '5_3' && key !== '5_4') continue;
    for (let k = 0; k < arr.length; k += data.stride) {
      const kind = arr[k], x = arr[k + 1], z = arr[k + 2], t = (x - a[0]) * ux + (z - a[1]) * uz, lat = -(x - a[0]) * uz + (z - a[1]) * ux;
      if ((kind === 0 || kind === 1) && t > 30 && t < 262 && Math.abs(lat) < 9) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------------------------
// The picture: a bay of railing bars (2.4 m by 0.89 m), the same with the blue panel in its middle, the pylon's diamonds
const BAY = 2.4, BAR0 = 0.16, BAR1 = 1.05;
let tex = null;
function picture() {
  if (tex) return tex;
  const k = paintScale(), W = Math.round(512 * k), c = document.createElement('canvas');
  c.width = W; c.height = W;
  const g = c.getContext('2d'), s = W / 512, px = (512 / BAY) * s, bandH = 160 * s;
  g.clearRect(0, 0, W, W);
  const bars = (y0) => {
    g.fillStyle = '#f2f1ec';
    const n = Math.round(BAY / 0.15);
    for (let i = 0; i < n; i++) { const x = ((i + 0.5) * W) / n; g.fillRect(x - 0.022 * px, y0, Math.max(1, 0.044 * px), bandH); }
    g.fillRect(0, y0 + bandH - 0.05 * px, W, 0.05 * px);              // a lower rail just over the foot
  };
  bars(0); bars(bandH);
  // the panel: 1.0 m by 0.8 m of dark blue, a thin white frame, a lattice and the white medallion with its rosette
  const pw = 1.0 * px, ph = 0.8 * px, x0 = (W - pw) / 2, y0 = bandH + (bandH - ph) / 2;
  g.clearRect(x0 - 0.06 * px, bandH, pw + 0.12 * px, bandH - 0.05 * px);
  g.fillStyle = '#3f5596'; g.fillRect(x0, y0, pw, ph);
  g.strokeStyle = '#e9ecf2'; g.lineWidth = Math.max(1, 0.03 * px); g.strokeRect(x0 + 0.04 * px, y0 + 0.04 * px, pw - 0.08 * px, ph - 0.08 * px);
  g.strokeStyle = '#6a7fbd'; g.lineWidth = Math.max(1, 0.025 * px);
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + pw, y0 + ph); g.moveTo(x0 + pw, y0); g.lineTo(x0, y0 + ph); g.stroke();
  const cx = x0 + pw / 2, cy = y0 + ph / 2, r = 0.2 * px;
  g.fillStyle = '#eef0f4'; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#8796c4'; g.lineWidth = Math.max(1, 0.018 * px);
  for (let i = 0; i < 8; i++) { const a = (i * Math.PI) / 4; g.beginPath(); g.ellipse(cx + Math.cos(a) * r * 0.45, cy + Math.sin(a) * r * 0.45, r * 0.42, r * 0.16, a, 0, Math.PI * 2); g.stroke(); }
  g.fillStyle = '#8796c4'; g.beginPath(); g.arc(cx, cy, r * 0.18, 0, Math.PI * 2); g.fill();
  // the pylon's diamonds: 0.8 m by 1.6 m, white with nested blue diamonds round a small white one with a blue dot
  const dx0 = 0, dy0 = 2 * bandH, dw = 96 * s, dh = 192 * s;
  g.save(); g.beginPath(); g.rect(dx0, dy0, dw, dh); g.clip();
  g.fillStyle = '#f3f3ef'; g.fillRect(dx0, dy0, dw, dh);
  const mx = dx0 + dw / 2, my = dy0 + dh / 2;
  for (let i = 7; i >= 1; i--) {
    const hx = (i * dw) / 4.6, hy = (i * dh) / 4.6;
    g.fillStyle = i % 2 ? '#3f5aa6' : '#f3f3ef';
    g.beginPath(); g.moveTo(mx, my - hy); g.lineTo(mx + hx, my); g.lineTo(mx, my + hy); g.lineTo(mx - hx, my); g.closePath(); g.fill();
  }
  g.fillStyle = '#4d66ad'; g.beginPath(); g.arc(mx, my, dw * 0.05, 0, Math.PI * 2); g.fill();
  g.restore();
  g.strokeStyle = '#d9d9d4'; g.lineWidth = Math.max(1, 3 * s); g.strokeRect(dx0 + 1, dy0 + 1, dw - 2, dh - 2);
  tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}
const UV = { bars: [0, 0, 1, 160 / 512], panel: [0, 160 / 512, 1, 320 / 512], diamond: [0, 320 / 512, 96 / 512, 512 / 512] };

// a textured upright quad from p to q (map points), y0 to y1 at each end, uv region r (canvas rows run down)
function texWall(T, p, q, y0p, y0q, y1p, y1q, r) {
  const n = T.pos.length / 3;
  T.pos.push(p[0], y0p, p[1], q[0], y0q, q[1], q[0], y1q, q[1], p[0], y1p, p[1]);
  T.uv.push(r[0], 1 - r[3], r[2], 1 - r[3], r[2], 1 - r[1], r[0], 1 - r[1]);
  T.idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
}

// ---------------------------------------------------------------------------------------------------------------------
function* build(world, group, shadows) {
  const d = deck, P = d.pts, cum = d.cum, len = d.len;
  // a point at station t, lat metres to the west (the left going south, as decks.js counts it): [x, y, z]
  const at = (t, lat) => {
    let i = 0;
    while (i < P.length - 2 && cum[i + 1] < t) i++;
    const a = P[i], b = P[i + 1], l = cum[i + 1] - cum[i] || 1, u = Math.max(0, Math.min(1, (t - cum[i]) / l));
    const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, x = a[0] + (b[0] - a[0]) * u, z = a[1] + (b[1] - a[1]) * u;
    const ya = (a[2] + a[a.length - 1]) / 2, yb = (b[2] + b[b.length - 1]) / 2;
    return [x - uz * lat, ya + (yb - ya) * u + 0.03, z + ux * lat];
  };
  const ux = (P[P.length - 1][0] - P[0][0]) / Math.hypot(P[P.length - 1][0] - P[0][0], P[P.length - 1][1] - P[0][1]);
  const uz = (P[P.length - 1][1] - P[0][1]) / Math.hypot(P[P.length - 1][0] - P[0][0], P[P.length - 1][1] - P[0][1]);
  const yaw = Math.atan2(-uz, ux), water = world.meta.riverLevel;
  const big = shapes(), small = shapes(), T = { pos: [], uv: [], idx: [] };
  const along = (p, s) => [p[0] + ux * s, p[1], p[2] + uz * s];

  // ---- the pylons: the block, its diamonds, the flared foot, the shaft and its lamps; the pier's end under the block
  for (const t of PYLON_T) for (const sd of [1, -1]) {
    const lm = sd * (PED.l0 + PED.l1) / 2, c = at(t, lm), y = c[1], half = (PED.l1 - PED.l0) / 2;
    big.box(c[0], c[2], y - 1.1, y + PED.h, PED.a * 2, half * 2, yaw, GREY, GREY2);
    big.box(c[0], c[2], y + PED.h, y + PED.h + 0.22, PED.a * 2 + 0.2, half * 2 + 0.2, yaw, GREY2);
    // the lower wing on the outer side, and the pier's end under all of it down into the river
    const wc = at(t, sd * (PED.l1 + 0.5));
    big.box(wc[0], wc[2], y - 1.1, y + 1.2, PED.a * 1.6, 1.0, yaw, GREY);
    const pc = at(t, sd * 6.6);
    big.box(pc[0], pc[2], water - 1.5, y - 1.0, 2.2, 4.6, yaw, 0x8a8781);
    const nose = at(t, sd * 8.9);
    if (sd > 0) big.post(nose[0], nose[2], water - 1.5, y - 1.0, 1.1, 0x8a8781, 12);               // downstream: rounded
    else big.box(nose[0], nose[2], water - 1.5, y - 1.0, 1.55, 1.55, yaw + Math.PI / 4, 0x8a8781);  // upstream: a cutwater
    // the diamonds on the faces along the bridge, a little out from them
    for (const e of [-1, 1]) {
      const m = at(t + e * (PED.a + 0.012), lm), dw = 0.8;
      const p = [m[0] + uz * (dw / 2), m[2] - ux * (dw / 2)], q = [m[0] - uz * (dw / 2), m[2] + ux * (dw / 2)];
      texWall(T, p, q, y + 0.45, y + 0.45, y + 2.05, y + 2.05, UV.diamond);
    }
    // the obelisk: a flared foot, the shaft (chamfered, so eight sides), the pyramid
    const o = at(t, sd * 7.1), y0 = y + PED.h + 0.22;
    big.post(o[0], o[2], y0, y0 + 0.75, 0.95, GREY2, 8, 0.66);
    big.post(o[0], o[2], y0 + 0.75, y0 + 11.6, 0.62, GREY, 8, 0.44);
    big.post(o[0], o[2], y0 + 11.6, y0 + 12.4, 0.47, GREY2, 4, 0.02);
    // two LED lamps on arms reaching over the road, splayed a little along the bridge
    const ya = y0 + 9.6;
    for (const e of [-1, 1]) {
      const toward = -sd, reach = 2.3, spl = e * 0.55;
      const p = [o[0] - uz * toward * 0.45 + ux * spl * 0.2, ya, o[2] + ux * toward * 0.45 + uz * spl * 0.2];
      const q = [o[0] - uz * toward * reach + ux * spl, ya + 0.45, o[2] + ux * toward * reach + uz * spl];
      big.bar(p, q, 0.09, DARK);
      big.bar([p[0], ya - 0.55, p[2]], [p[0] + (q[0] - p[0]) * 0.45, ya + 0.05, p[2] + (q[2] - p[2]) * 0.45], 0.06, DARK);
      big.box(q[0] - uz * toward * 0.25, q[2] + ux * toward * 0.25, ya + 0.36, ya + 0.5, 0.32, 0.7, yaw, 0x4a4d52, 0x55585d);
    }
    yield;
  }

  // ---- the white lamp posts at the guard rails, two arms in a Y across the bridge
  for (const t of LAMP_T) for (const sd of [1, -1]) {
    const b = at(t, sd * (GUARD + 0.1)), y = b[1];
    big.post(b[0], b[2], y, y + 1.0, 0.17, WHITE, 8, 0.15);
    big.post(b[0], b[2], y + 1.0, y + 10.4, 0.14, WHITE, 8, 0.085);
    for (const e of [-1, 1]) {
      const p = [b[0], y + 10.3, b[2]], q = [b[0] - uz * e * 1.35, y + 11.1, b[2] + ux * e * 1.35];
      big.bar(p, q, 0.08, WHITE);
      big.box(q[0] - uz * e * 0.28, q[2] + ux * e * 0.28, y + 11.0, y + 11.14, 0.3, 0.68, yaw, 0xd8d8d4, 0xe8e8e4);
    }
  }
  yield;

  // ---- the guard rails: a steel beam on posts each side, the whole length
  for (const sd of [1, -1]) {
    const lat = sd * GUARD;
    for (let t = 2; t < len - 2; t += 8) {
      const t1 = Math.min(len - 2, t + 8), p = at(t, lat), q = at(t1, lat);
      small.bar([p[0], p[1] + 0.62, p[2]], [q[0], q[1] + 0.62, q[2]], 0.3, STEEL);
      small.bar([p[0], p[1] + 0.82, p[2]], [q[0], q[1] + 0.82, q[2]], 0.06, 0xb6babe);
    }
    for (let t = 2; t <= len - 2; t += 2) { const p = at(t, sd * (GUARD + 0.12)); small.box(p[0], p[2], p[1], p[1] + 0.8, 0.11, 0.11, yaw, 0x8e9297); }
    if (jobs.late()) yield;
  }
  yield;

  // ---- the railing along both edges, a bay between posts, the blue panels by the pylons and along the land ends
  const lat = HW - 0.1;
  for (const sd of [1, -1]) {
    // runs between the pylons' blocks
    const cuts = [RAIL_T[0], ...PYLON_T.flatMap((t) => [t - PED.a, t + PED.a]), RAIL_T[1]];
    for (let r = 0; r < cuts.length; r += 2) {
      const r0 = cuts[r], r1 = cuts[r + 1], n = Math.max(1, Math.round((r1 - r0) / BAY));
      for (let k = 0; k <= n; k++) {
        const t = r0 + ((r1 - r0) * k) / n, p = at(t, sd * lat);
        small.box(p[0], p[2], p[1], p[1] + 1.15, 0.15, 0.15, yaw, WHITE);
        small.box(p[0], p[2], p[1] + 1.15, p[1] + 1.22, 0.21, 0.21, yaw, WHITE);
        if (k === n) continue;
        const t1 = r0 + ((r1 - r0) * (k + 1)) / n, q = at(t1, sd * lat);
        small.bar([p[0], p[1] + 1.08, p[2]], [q[0], q[1] + 1.08, q[2]], 0.08, WHITE);
        small.bar([p[0], p[1] + 0.1, p[2]], [q[0], q[1] + 0.1, q[2]], 0.07, WHITE);
        const mid = (t + t1) / 2, panel = (r > 0 && k === 0) || (r < cuts.length - 2 && k === n - 1) || ((mid < BANK_T[0] || mid > BANK_T[1]) && k % 2 === 1);
        texWall(T, [p[0], p[2]], [q[0], q[2]], p[1] + BAR0, q[1] + BAR0, p[1] + BAR1, q[1] + BAR1, panel ? UV.panel : UV.bars);
      }
      if (jobs.late()) yield;
    }
  }
  yield;

  const add = (m, within) => { if (m) { if (within) m.userData.within = within; group.add(m); } };
  add(big.mesh(shadows), 0);
  add(small.mesh(shadows), 450);
  yield 'frame';
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(T.pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(T.uv, 2));
  g.setIndex(T.idx);
  g.computeVertexNormals();
  g.computeBoundingSphere();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: picture(), alphaTest: 0.5, side: THREE.DoubleSide }));
  m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = 450;
  group.add(m);
}

export function createSild(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || !deck || Math.hypot(car.x - NEAR[0], car.z - NEAR[1]) > 650) return;
      if (!world.ready(...NEAR) || !world.ready(deck.pts[0][0], deck.pts[0][1]) || !world.ready(...deck.pts[deck.pts.length - 1].slice(0, 2))) return;
      built = true;
      const group = still(new THREE.Group());
      scene.add(group);
      jobs.add(function* () { yield* build(world, group, shadows); }, 'prn kesklinna sild');
    },
  };
}
