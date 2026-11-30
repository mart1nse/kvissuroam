// The car dealers on Läike tee in Peetri by the Tallinn-Tartu road (Martin, 30 Nov 2026: "detail the mercedes centre
// and next to it the tesla center. thats new and not available on any street view maps", with Google Street View
// shots of October 2025 from the Tartu road and his own photo of the Tesla showroom; read against the Land Board's
// 2025 air photo (measured only, never pasted), OpenStreetMap's outlines and the LOD2 model):
//   - the Veho Mercedes-Benz centre (Läike tee 40/44, finished December 2025), which the map's LOD2 model predates (its
//     site had the old trees on it): built whole here on OSM's outline, 9.5 m high. The front to the road as
//     photographed: the bronze end with the star high up, its dark door and grey roller door, the glass front whose
//     edge sweeps up in a curve out of the bronze, the dark band over it with the name; the other sides in dark grey
//     panels with the workshop doors; the white roof with its rooflights (drivable). Its car park in front (two rows of
//     bays, mulch islands, the lamps), the fence along the road and the yards round it.
//   - Inchcape's building next door (Läike tee 38) keeps its LOD2 shell (and so its roofs to land on), in its own grey,
//     with its road front painted as photographed: the grey service end with its windows, roller door and ladder, the
//     dark Jaguar Land Rover showroom with the beige surrounds and the pier at its door, and the Tesla showroom at the
//     south end (Martin's photo: the glass in two storeys, the TESLA band between, the grey end with the louvres); its
//     car park in front with the chargers along the glass, the green mesh fence and the young trees along it, the Land
//     Rover sign.
//   - Parked Mercedes (E-Class, GLC) at the Veho centre and Teslas (Model Y, Model 3) at the Tesla showroom
//     (LAIKE_CARS, src/world/parked.js).
// Built in small steps through the work queue when the car comes within 450 m; the walls, the roof and the clearing
// of the old trees are known from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { setHouseColours, streetKit } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { mercStar } from '../../cars/models/dealers.js';

const SEC = '-1_13', SX0 = -1440, SZ0 = 7520;

// ---- the Veho building: a frame on its road front, s along it from its west corner, t into the building (NE)
const VW = [-1086.5, 7789.5], VU = [0.6186, 0.7858], VN = [0.7858, -0.6186];
const VL = (s, t) => [VW[0] + VU[0] * s + VN[0] * t, VW[1] + VU[1] * s + VN[1] * t];
const VS = (x, z) => { const dx = x - VW[0], dz = z - VW[1]; return [dx * VU[0] + dz * VU[1], dx * VN[0] + dz * VN[1]]; };
const VYAW = Math.atan2(-VU[1], VU[0]);
// the stepped outline (OSM): rectangles in the frame [s0, s1, t0, t1]
const VRECTS = [[0, 45.7, 0, 129.2], [45.7, 58.3, 0, 60.7], [58.3, 64.5, 0, 30.75]];
const VH = 9.5, VBAND = 1.4;
// its outline round, for the walls: [s, t] corners in order
const VOUT = [[0, 0], [64.5, 0], [64.5, 30.75], [58.3, 30.75], [58.3, 60.7], [45.7, 60.7], [45.7, 129.2], [0, 129.2]];
const inVeho = (s, t) => VRECTS.some(([s0, s1, t0, t1]) => s > s0 && s < s1 && t > t0 && t < t1);

// ---- Inchcape: its road front, s from its north-west corner, t into the building
const IA = [-1141.7, 7705.2], IU = [0.5528, 0.8333], IN = [0.8333, -0.5528];
const IL = (s, t) => [IA[0] + IU[0] * s + IN[0] * t, IA[1] + IU[1] * s + IN[1] * t];
const IYAW = Math.atan2(-IU[1], IU[0]);
const ILEN = 84.48, ITOP = 50.42;                       // the front's length; the LOD2 roof's edge over it
const SE0 = [-1095.0, 7775.6], SE1 = [-1087.8, 7770.8]; // the full-height piece of its south-east end
const CENTRE = [-1060, 7775];

const COL = {
  bronze: '#97785a', grey: '#b8bbbe', dark: '#4b4744', beige: '#d6cfbf', band: '#2a2c2f', anth: 0x30333a,
  roof: 0xdcdcd8, coping: 0x2a2c30, mulch: 0x5e3b2b, kerb: 0xc9c7cc, pole: 0x5a5e66, white: 0xf2f2f0,
};

export function laikeWalls(walls) {
  // Inchcape's LOD2 blocks in its own light grey, without the generated windows (its road front is painted here)
  setHouseColours(walls, SEC, SX0, SZ0, [
    { base: 3909, x: -1100, z: 7725, wall: 0xb8bbbe, roof: 0x9c9fa3, reach: 70, plain: true },
    { base: 4465, x: -1056, z: 7730, wall: 0xb8bbbe, roof: 0x9c9fa3, reach: 30, plain: true },
  ]);
}

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw)
const nose = (U) => Math.atan2(U[0], -U[1]);
function cars() {
  const out = [];
  const toV = nose(VN), fromV = nose([-VN[0], -VN[1]]), toI = nose(IN), fromI = nose([-IN[0], -IN[1]]);
  // Veho: the row along the glass, noses in, and a few in the row by the fence
  const V1 = [['merce', 'black'], ['mercglc', 'silver'], null, ['mercglc', 'white'], ['merce', 'grey'], ['mercglc', 'black'], null, ['merce', 'silver'],
    ['mercglc', 'grey'], ['merce', 'white'], null, ['mercglc', 'blue'], ['merce', 'black'], ['mercglc', 'white']];
  V1.forEach((c, i) => { if (c) out.push([...VL(23.3 + i * 2.7, -5.1), toV, ...c]); });
  // ...and (Martin 30 Nov: "a few real-life looking 190E to the parking lot") old 190Es in their factory colours,
  // astral silver, blue-black, nautical blue, signal red, among the new cars across the aisle
  const V2 = [['mercglc', 'black'], ['w201', 'silver'], ['merce', 'white'], ['w201', 'black'], ['w201', 'blue'], ['mercglc', 'grey'], ['merce', 'black'], ['w201', 'bmwred'], ['mercglc', 'silver']];
  V2.forEach((c, i) => { if (c) out.push([...VL(24.5 + i * 2.7 + (i > 4 ? 2.6 : 0), -16.1), fromV, ...c]); });
  // the Tesla showroom: at the chargers along the glass, and across the aisle
  // (with a few Roadsters among them, Martin 30 Nov: the game's own, its scanned body on a desktop)
  const T1 = [['modely', 'black'], ['modely', 'bmwred'], ['model3', 'black'], ['modely', 'white'], ['modely', 'black'], null, ['model3', 'bmwred'], ['modely', 'grey']];
  T1.forEach((c, i) => { if (c) out.push([...IL(61.6 + i * 2.65, -5.1), toI, ...c]); });
  const T2 = [['modely', 'black'], ['rocket', 'black'], ['model3', 'white'], ['rocket', 'silver'], ['modely', 'bmwred']];
  T2.forEach((c, i) => { if (c) out.push([...IL(63.5 + i * 2.65, -16.1), fromI, ...c]); });
  // two Roadsters at the ends of the outer row, turned out toward the road like cars on show, to be seen from far
  // (Martin 30 Nov: "move 2 of them to the edge of the parking cars so they stand out")
  const show = (side) => { const a = 0.6; return nose([-IN[0] * Math.cos(a) + IU[0] * Math.sin(a) * side, -IN[1] * Math.cos(a) + IU[1] * Math.sin(a) * side]); };
  out.push([...IL(59.0, -16.3), show(-1), 'rocket', 'white'], [...IL(79.2, -16.3), show(1), 'rocket', 'bmwred']);
  // the Land Rover side: a few cars at its windows
  for (const [s, id, paint] of [[22.4, 'rav4', 'white'], [27.7, 'bz4x', 'black'], [33.0, 'rav4', 'grey'], [43.6, 'passat', 'silver']]) out.push([...IL(s, -5.1), toI, id, paint]);
  return out;
}
export const LAIKE_CARS = cars();

// ---------------------------------------------------------------- the painted fronts (one picture)
// Inchcape's road front at the top, Veho's road front under it, Inchcape's south-east end and the sign beside
const PPM = 24, AW = 2048, AH = 672;
const R_INCH = { x: 0, y: 0, w: ILEN, h: ITOP - 37.1 };      // (h is set from the ground when built)
const R_VEHO = { x: 0, y: 330 / PPM, w: 64.5, h: VH };
const R_SE = { x: 1560 / PPM, y: 330 / PPM, w: 8.7, h: ITOP - 37.1 };
const R_SIGN = { x: 1790 / PPM, y: 330 / PPM, w: 1.6, h: 5.0 };

function painterFor(g, R, k) {
  // metres in the region, y up from the region's foot
  const X = (s) => (R.x + s) * PPM * k, Y = (y) => (R.y + R.h - y) * PPM * k;
  return {
    r(s0, y0, s1, y1, col) { g.fillStyle = col; g.fillRect(X(s0), Y(y1), X(s1) - X(s0), Y(y0) - Y(y1)); },
    grad(s0, y0, s1, y1, stops) {
      const gr = g.createLinearGradient(0, Y(y1), 0, Y(y0));
      for (const [t, c] of stops) gr.addColorStop(t, c);
      g.fillStyle = gr; g.fillRect(X(s0), Y(y1), X(s1) - X(s0), Y(y0) - Y(y1));
    },
    text(t, s, y, size, col, font = '600', spacing = 0) {
      g.fillStyle = col; g.font = `${font} ${size * PPM * k}px "Helvetica Neue", Arial, sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'center';
      if (!spacing) { g.fillText(t, X(s), Y(y)); return; }
      const n = t.length;
      for (let i = 0; i < n; i++) g.fillText(t[i], X(s + (i - (n - 1) / 2) * spacing), Y(y));
    },
    X, Y, k,
  };
}

// glass: the sky in the upper panes, the inside darker below; mullions every `bay` metres, transoms at ys
function glass(P, s0, y0, s1, y1, { bay = 2.4, ys = [], sky = true, frame = '#555a60', lit = false } = {}) {
  P.grad(s0, y0, s1, y1, sky ? [[0, '#a9bfcc'], [0.45, '#6f8796'], [1, '#2d3a44']] : [[0, '#46525c'], [1, '#232a31']]);
  if (lit) for (let s = s0 + 0.8; s < s1 - 0.5; s += 3.1) P.r(s, y1 - 0.5, s + 1.2, y1 - 0.38, 'rgba(255,255,240,0.55)');
  const n = Math.max(1, Math.round((s1 - s0) / bay));
  for (let i = 0; i <= n; i++) { const s = s0 + ((s1 - s0) * i) / n; P.r(s - 0.05, y0, s + 0.05, y1, frame); }
  for (const y of ys) P.r(s0, y - 0.04, s1, y + 0.04, frame);
  P.r(s0, y0, s1, y0 + 0.08, frame); P.r(s0, y1 - 0.08, s1, y1, frame);
  // a soft reflection across
  for (let s = s0; s < s1; s += 9) P.r(s + 1, y0 + 0.2, s + 2.2, y1 - 0.2, 'rgba(255,255,255,0.05)');
}
function panels(P, s0, y0, s1, y1, base, line, dx = 1.6, dy = 1.0) {
  P.r(s0, y0, s1, y1, base);
  for (let y = y0 + dy; y < y1; y += dy) P.r(s0, y - 0.015, s1, y + 0.015, line);
  for (let s = s0 + dx; s < s1; s += dx) P.r(s - 0.012, y0, s + 0.012, y1, line);
}
function roller(P, s0, s1, h, col = '#9a9da1') {
  P.r(s0 - 0.12, 0, s1 + 0.12, h + 0.15, '#6d7075');
  P.r(s0, 0, s1, h, col);
  for (let y = 0.12; y < h; y += 0.12) P.r(s0, y - 0.012, s1, y + 0.012, 'rgba(0,0,0,0.12)');
}

function paintInchcape(g, k, H) {
  const P = painterFor(g, { ...R_INCH, h: H }, k);
  P.r(0, 0, ILEN, H, COL.grey);
  for (let y = 0.6; y < H; y += 0.6) P.r(0, y - 0.01, ILEN, y + 0.01, '#abaeb1');
  // the service end: two shop windows, a roller door, a band of windows high up, the roof ladder
  glass(P, 1.4, 0.45, 5.6, 3.0, { bay: 1.4, sky: false }); glass(P, 6.4, 0.45, 10.6, 3.0, { bay: 1.4, sky: false });
  roller(P, 12.0, 16.0, 4.2);
  glass(P, 1.0, 6.3, 17.0, 7.4, { bay: 1.6, sky: true });
  for (const s of [17.35, 17.85]) P.r(s - 0.03, 0.4, s + 0.03, H, '#55595e');
  for (let y = 0.7; y < H; y += 0.3) P.r(17.35, y - 0.02, 17.85, y + 0.02, '#55595e');
  // Jaguar Land Rover: dark panels, two big windows in beige surrounds, the beige pier at the door, one more window
  panels(P, 18.0, 0, 57.0, H, COL.dark, '#3d3a38');
  for (const [a, b] of [[20.0, 27.0], [30.0, 37.0], [50.5, 55.5]]) {
    P.r(a - 0.45, 0, b + 0.45, 5.85, COL.beige);
    glass(P, a, 0.05, b, 5.4, { bay: 2.35, ys: [2.7], sky: true, frame: '#3f3f40' });
  }
  P.r(46.0, 0, 49.0, H, COL.beige);
  glass(P, 46.7, 0.02, 48.3, 2.6, { bay: 0.8, sky: false, frame: '#2e2e30' });
  P.r(46.3, 8.6, 48.7, 9.4, '#2b2a29'); P.text('JAGUAR', 47.5, 9.1, 0.32, '#e9e6df', '600', 0.3); P.text('LAND ROVER', 47.5, 8.8, 0.24, '#e9e6df', '600', 0.2);
  P.text('LAND ROVER', 52.9, 11.9, 0.55, '#f1efe8', '600', 0.48);
  // the Land Rover oval
  g.save(); g.fillStyle = '#1e4a2c'; g.beginPath(); g.ellipse(P.X(41.5), P.Y(10.6), 1.15 * PPM * k, 0.58 * PPM * k, 0, 0, 7); g.fill();
  g.strokeStyle = '#c9c9c4'; g.lineWidth = 0.06 * PPM * k; g.stroke(); g.restore();
  P.text('LAND ROVER', 41.5, 10.6, 0.34, '#f4f2ec', '700', 0.2);
  // the recess and its glass door between Land Rover and Tesla
  P.r(57.0, 0, 60.5, H, '#c4c7ca');
  P.r(57.0, 0, 57.4, H, '#8d9094');
  glass(P, 57.9, 0.02, 59.7, 2.7, { bay: 0.9, sky: false, frame: '#9a9ea3' });
  // Tesla: the ground floor's glass, the TESLA band, the upper glass in two rows, the grey cap
  glass(P, 60.5, 0.02, 82.0, 4.0, { bay: 2.39, sky: false, frame: '#6a6f75', lit: true });
  P.r(60.5, 4.0, 82.0, 6.3, '#9ca5ae');
  for (let s = 60.5 + 4.3; s < 82; s += 4.3) P.r(s - 0.015, 4.0, s + 0.015, 6.3, '#87909a');
  P.r(60.5, 4.0, 82.0, 4.06, '#7f8891'); P.r(60.5, 6.24, 82.0, 6.3, '#7f8891');
  P.text('TESLA', 71.25, 5.15, 1.05, '#f7f8f8', '500', 3.55);
  glass(P, 60.5, 6.3, 82.0, H - 1.75, { bay: 2.39, ys: [8.95], sky: true, frame: '#a1a8af' });
  panels(P, 60.5, H - 1.75, 82.0, H, '#b2b8bd', '#9ea4aa', 2.39, 0.9);
  // the grey end: glass low down, the louvres high up
  glass(P, 82.4, 0.4, 84.4, 3.6, { bay: 1.0, sky: false });
  for (let y = 9.0; y < 11.0; y += 0.22) P.r(82.2, y, 84.48, y + 0.1, '#e1e3e5');
  // the foot: a dark plinth line
  P.r(0, 0, ILEN, 0.12, '#55585c');
}
function paintSE(g, k, H) {
  const P = painterFor(g, { ...R_SE, h: H }, k);
  P.r(0, 0, R_SE.w, H, COL.grey);
  for (let y = 0.6; y < H; y += 0.6) P.r(0, y - 0.01, R_SE.w, y + 0.01, '#abaeb1');
  for (let y = 9.0; y < 11.0; y += 0.22) P.r(0, y, 6.2, y + 0.1, '#e1e3e5');
  glass(P, 0.3, 0.4, 8.3, 3.6, { bay: 2.0, sky: false });
  P.r(0, 0, R_SE.w, 0.12, '#55585c');
}
function paintVeho(g, k) {
  const P = painterFor(g, R_VEHO, k), W = R_VEHO.w, GT = VH - VBAND;
  // the bronze, its vertical joints and a sheen
  const gr = g.createLinearGradient(P.X(0), 0, P.X(20), 0);
  gr.addColorStop(0, '#8a6c50'); gr.addColorStop(0.5, COL.bronze); gr.addColorStop(1, '#836549');
  g.fillStyle = gr; g.fillRect(P.X(0), P.Y(VH), P.X(W) - P.X(0), P.Y(0) - P.Y(VH));
  for (let s = 1.2; s < 22; s += 1.2) P.r(s - 0.012, 0, s + 0.012, VH, 'rgba(40,25,15,0.25)');
  // the dark band along the top, over the glass
  P.r(17.0, GT, W, VH, COL.band);
  // the glass, its edge sweeping up out of the bronze in a curve (the bronze wraps round its top corner)
  const curve = () => {
    g.beginPath();
    g.moveTo(P.X(14.6), P.Y(0));
    g.bezierCurveTo(P.X(14.6), P.Y(5.2), P.X(15.6), P.Y(GT), P.X(19.6), P.Y(GT));
    g.lineTo(P.X(W), P.Y(GT)); g.lineTo(P.X(W), P.Y(0)); g.closePath();
  };
  g.save(); curve(); g.clip();
  glass(P, 14.0, 0, W, GT, { bay: 2.45, ys: [3.3, 5.9], sky: true, frame: '#3d4146' });
  glass(P, 34.0, 0.02, 41.4, 3.3, { bay: 1.85, sky: false, frame: '#2c2f33' });       // the entrance doors
  for (let s = 22; s < W - 2; s += 7.3) {                 // the cars inside, dark shapes behind the lower panes
    P.r(s, 0.25, s + 4.2, 1.15, 'rgba(15,18,22,0.55)'); P.r(s + 1.0, 1.15, s + 3.2, 1.6, 'rgba(15,18,22,0.45)');
  }
  g.restore();
  g.save(); curve(); g.strokeStyle = '#2b2d30'; g.lineWidth = 0.12 * PPM * k; g.stroke(); g.restore();
  // the name on the glass under the band, the star high on the bronze
  P.text('Veho', 45.5, GT - 0.55, 0.62, '#ffffff', '700');
  g.save();
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.arc(P.X(2.95), P.Y(6.95), 1.45 * PPM * k, 0, 7); g.fill();
  mercStar(g, P.X(2.9), P.Y(7.0), 1.4 * PPM * k, '#dde1e6', true);
  g.restore();
  // its doors: a dark one and the grey roller door
  P.r(6.5, 0, 7.6, 2.35, '#2e2a26'); P.r(7.45, 1.0, 7.5, 1.3, '#9a9a9a');
  roller(P, 8.6, 12.6, 4.3, '#8f9295');
  P.r(0, 0, W, 0.1, '#2b2d30');
}
function paintSign(g, k) {
  const P = painterFor(g, R_SIGN, k);
  P.r(0, 0, R_SIGN.w, R_SIGN.h, '#4f5357');
  g.save(); g.fillStyle = '#1e4a2c'; g.beginPath(); g.ellipse(P.X(0.8), P.Y(4.3), 0.62 * PPM * k, 0.31 * PPM * k, 0, 0, 7); g.fill();
  g.strokeStyle = '#d0d0cc'; g.lineWidth = 0.04 * PPM * k; g.stroke(); g.restore();
  P.text('LAND ROVER', 0.8, 4.3, 0.17, '#f4f2ec', '700', 0.1);
  P.text('JAGUAR', 0.8, 3.2, 0.2, '#e6e6e6', '600', 0.16);
  P.text('SERVICE', 0.8, 2.9, 0.15, '#c9c9c9', '600', 0.12);
}

// a wall quad standing on the segment a..b from y0 to y1, its picture from the atlas region (u over its length)
// (seen from the front, a is on the left)
function quad(pos, uv, nor, a, b, y0, y1, u0, u1, v0, v1) {
  const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l;      // (it faces to the right of a..b seen from above: a on the viewer's left)
  const base = pos.length / 3;
  pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]);
  uv.push(u0, v0, u1, v0, u1, v1, u0, v1);
  for (let k = 0; k < 4; k++) nor.push(nx, 0, nz);
  return base;
}
function geoOf(pos, uv, nor, quads) {
  const idx = [];
  for (const b of quads) idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx);
  g.computeBoundingSphere();
  return g;
}

// dark grey cladding, 4 x 4 m: tall panels with their joints
function paintAnth(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#34373d'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 4; i++) { g.fillStyle = `rgba(255,255,255,${0.015 + 0.012 * (i % 2)})`; g.fillRect((i * W) / 4, 0, W / 4, H); }
  g.fillStyle = '#26292e';
  for (let i = 0; i < 4; i++) g.fillRect((i * W) / 4, 0, Math.max(1, W / 128), H);
  g.fillRect(0, 0, W, Math.max(1, H / 128));
}

export function createLaike(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the Veho site's old trees go (the map's trees were measured before it was built), and the car parks'
  const inFront = (s, t) => s > -16 && s < 76 && t > -21 && t < 0;
  world.addClearing({ test: (x, z) => {
    if (Math.abs(x - CENTRE[0]) > 160 || Math.abs(z - CENTRE[1]) > 160) return false;
    const [s, t] = VS(x, z);
    return (s > -16 && s < 72 && t > -21 && t < 140) || (s > 72 && s < 78 && t > -21 && t < 36) || (s > -40 && s < 80 && t > -62 && t <= -21);   // (and the grass to the road: open in his photos)
  } });
  // the walls and the roof: solid from the start (the roof is driven on from its top)
  let roofY = -Infinity;
  const solids = VRECTS.map(([s0, s1, t0, t1]) => { const [x, z] = VL((s0 + s1) / 2, (t0 + t1) / 2); return { x, z, yaw: VYAW, hx: (s1 - s0) / 2, hz: (t1 - t0) / 2, tall: VH }; });
  world.addSolids(solids);
  const corners = VOUT.map(([s, t]) => VL(s, t));
  world.addSlab({
    x0: Math.min(...corners.map((c) => c[0])), x1: Math.max(...corners.map((c) => c[0])), z0: Math.min(...corners.map((c) => c[1])), z1: Math.max(...corners.map((c) => c[1])),
    at(x, z) { const [s, t] = VS(x, z); return inVeho(s, t) ? roofY : -Infinity; },
  });
  // the young trees along Inchcape's fence (Martin's photo of its front)
  world.addTrees([[...IL(9, -21.6), 5.2, 2.0, 0], [...IL(24, -21.6), 4.6, 1.8, 0], [...IL(39, -21.6), 5.0, 2.0, 0], [...IL(54, -21.6), 4.4, 1.7, 0], [...IL(69, -21.6), 4.8, 1.9, 0]]);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    // the ground along each front
    let gi = 0, gv = 0;
    for (let s = 2; s < ILEN; s += 4) gi += h(...IL(s, -1.5));
    gi /= Math.ceil((ILEN - 2) / 4);
    for (let s = 2; s < 64.5; s += 4) gv += h(...VL(s, -1.5));
    gv /= Math.ceil((64.5 - 2) / 4);
    let low = Infinity;
    for (const [s, t] of VOUT) low = Math.min(low, h(...VL(s, t)));
    const base = gv, top = base + VH;
    const IH = Math.min(ITOP - gi, 13.7);           // (the picture's row has room for 13.75 m)
    yield;

    // ---- the picture
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    paintInchcape(g, k, IH);
    yield;
    paintVeho(g, k);
    yield;
    paintSE(g, k, IH); paintSign(g, k);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    const ac = document.createElement('canvas');
    ac.width = ac.height = Math.round(128 * Math.max(0.5, k));
    paintAnth(ac);
    const anth = new THREE.CanvasTexture(ac);
    anth.colorSpace = THREE.SRGBColorSpace; anth.wrapS = anth.wrapT = THREE.RepeatWrapping;
    const anthMat = new THREE.MeshLambertMaterial({ map: anth });
    yield 'frame';

    // ---- the painted walls: uv of a region in the atlas
    const U = (m) => m / (AW / PPM), V = (m) => 1 - m / (AH / PPM);
    {
      const pos = [], uv = [], nor = [], qs = [];
      // Inchcape's front, 6 cm out from the model's wall (its foot to the measured ground, its top to the roof edge)
      const a = IL(0, -0.06), b = IL(ILEN, -0.06);
      qs.push(quad(pos, uv, nor, a, b, gi, ITOP + 0.02, U(R_INCH.x), U(R_INCH.x + ILEN), V(R_INCH.y + IH), V(R_INCH.y)));
      const sa = [SE0[0] + 0.05 * 0.5528, SE0[1] + 0.05 * 0.8333], sb = [SE1[0] + 0.05 * 0.5528, SE1[1] + 0.05 * 0.8333];
      qs.push(quad(pos, uv, nor, sa, sb, gi, ITOP + 0.02, U(R_SE.x), U(R_SE.x + 8.7), V(R_SE.y + IH), V(R_SE.y)));
      // Veho's road front
      qs.push(quad(pos, uv, nor, VL(0, 0), VL(64.5, 0), base, top, U(R_VEHO.x), U(R_VEHO.x + 64.5), V(R_VEHO.y + VH), V(R_VEHO.y)));
      const m = new THREE.Mesh(geoOf(pos, uv, nor, qs), mat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    // Veho's other walls in the dark cladding (u, v in 4 m), down to below the lowest ground round it
    {
      const pos = [], uv = [], nor = [], qs = [];
      let u = 0;
      for (let i = 1; i < VOUT.length; i++) {
        const A = VL(...VOUT[i]), B = VL(...VOUT[(i + 1) % VOUT.length]), l = Math.hypot(B[0] - A[0], B[1] - A[1]);
        qs.push(quad(pos, uv, nor, A, B, low - 0.8, top, u / 4, (u + l) / 4, (low - 0.8 - base) / 4, VH / 4));
        u += l;
      }
      const m = new THREE.Mesh(geoOf(pos, uv, nor, qs), anthMat);
      m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    jobs.upload(tex);
    yield 'frame';
    jobs.upload(anth);
    yield;

    // ---- the boxes: the roof, the plinths, doors, lamps, the sign, kerbs and islands
    const K = streetKit(world, group, { shadows, fenceColour: 0x6f8a6c });
    const p = K.p;
    // Veho's roof: the white membrane, the dark coping round its edge, rooflights and a few units
    for (const [s0, s1, t0, t1] of VRECTS) { const [x, z] = VL((s0 + s1) / 2, (t0 + t1) / 2); p.box(s1 - s0 - 0.3, 0.3, t1 - t0 - 0.3, COL.roof, x, top - 0.15, z, VYAW); }
    for (let i = 0; i < VOUT.length; i++) {
      const [s0, t0] = VOUT[i], [s1, t1] = VOUT[(i + 1) % VOUT.length];
      const A = VL(s0, t0), B = VL(s1, t1), l = Math.hypot(B[0] - A[0], B[1] - A[1]);
      p.box(l + 0.3, 0.45, 0.32, COL.coping, (A[0] + B[0]) / 2, top + 0.1, (A[1] + B[1]) / 2, Math.atan2(-(B[1] - A[1]), B[0] - A[0]));
    }
    for (let s = 6; s < 44; s += 9) for (let t = 8; t < 126; t += 11) { const [x, z] = VL(s, t); p.box(1.6, 0.35, 2.4, 0x9fb2be, x, top + 0.17, z, VYAW); }
    for (const [s, t, w, d, hh] of [[20, 70, 3.2, 2.2, 1.6], [28, 70, 3.2, 2.2, 1.6], [36, 100, 2.2, 2.2, 1.2], [52, 40, 2.6, 4.0, 1.4]]) { const [x, z] = VL(s, t); p.box(w, hh, d, 0xa3a6ab, x, top + hh / 2, z, VYAW); }
    // the workshop doors at its back and the windows along its side to Inchcape
    for (let s = 6; s < 42; s += 7.5) { const [x, z] = VL(s + 2.4, 129.25); p.box(4.6, 4.6, 0.12, 0xb9bcc0, x, base + 2.3, z, VYAW); p.box(4.9, 0.25, 0.14, 0x55585e, x, base + 4.7, z, VYAW); }
    for (let t = 8; t < 122; t += 7) { const [x, z] = VL(-0.06, t + 2); p.box(0.12, 1.1, 4.5, 0x3e4a55, x, base + 5.2, z, VYAW); }
    for (const t of [6, 18]) { const [x, z] = VL(64.56, t); p.box(0.12, 4.2, 5.0, 0xb9bcc0, x, base + 2.1, z, VYAW); }
    yield;
    // a plinth under the painted fronts where the ground falls away
    { const [x, z] = VL(32.25, -0.1); p.box(64.5, base - low + 0.2, 0.25, 0x2b2d30, x, (base + low) / 2 - 0.1, z, VYAW); }
    { const [x, z] = IL(ILEN / 2, -0.12); p.box(ILEN, 0.8, 0.18, 0x55585c, x, gi - 0.38, z, IYAW); }
    // the Tesla band stands out from the glass a little
    { const [x, z] = IL(71.25, -0.18); p.box(21.5, 0.08, 0.24, 0x7f8891, x, gi + 6.3, z, IYAW); p.box(21.5, 0.08, 0.24, 0x7f8891, x, gi + 4.0, z, IYAW); }
    // the chargers at the Tesla bays
    for (let i = 0; i < 4; i++) { const [x, z] = IL(62.9 + i * 5.3, -0.6), y = h(x, z); p.box(0.22, 1.3, 0.16, COL.white, x, y + 0.65, z, IYAW); p.box(0.16, 0.2, 0.06, 0x2a2c30, x, y + 1.1, IL(62.9 + i * 5.3, -0.7)[1], IYAW); }
    // the Land Rover sign by the fence: a slab with its picture on both faces
    {
      const [sx, sz] = IL(50.5, -19.4), sy = h(sx, sz);
      p.box(1.5, 5.0, 0.32, 0x4f5357, sx, sy + 2.5, sz, IYAW);
      const pos = [], uv = [], nor = [], qs = [];
      for (const side of [-1, 1]) {
        const a = IL(50.5 - 0.8 * side, -19.4 - 0.17 * side), b = IL(50.5 + 0.8 * side, -19.4 - 0.17 * side);
        qs.push(quad(pos, uv, nor, a, b, sy, sy + 5.0, U(R_SIGN.x), U(R_SIGN.x + 1.6), V(R_SIGN.y + 5), V(R_SIGN.y)));
      }
      const m = new THREE.Mesh(geoOf(pos, uv, nor, qs), mat);
      m.matrixAutoUpdate = false; group.add(m);
      world.addSolids([{ x: sx, z: sz, yaw: IYAW, hx: 0.75, hz: 0.16 }]);
    }
    // the car parks' lamps: tall grey poles, one or two heads
    const lamps = [[VL(17.5, -10.8), VYAW, 1], [VL(37.0, -10.8), VYAW, 2], [VL(58.5, -10.8), VYAW, 1], [IL(59.6, -9.0), IYAW, 2], [IL(30, -10.8), IYAW, 2]];
    for (const [[x, z], yaw, n] of lamps) {
      const y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.07, 0.11, 8.4, 8), COL.pole, x, y + 4.2, z);
      for (let k2 = 0; k2 < n; k2++) {
        const sgn = n === 1 ? 1 : k2 ? 1 : -1, c = Math.cos(yaw), sn = -Math.sin(yaw);
        p.box(1.1, 0.07, 0.07, COL.pole, x + c * 0.55 * sgn, y + 8.3, z + sn * 0.55 * sgn, yaw);
        p.box(0.7, 0.12, 0.32, 0x3c3f45, x + c * 1.15 * sgn, y + 8.26, z + sn * 1.15 * sgn, yaw);
      }
      world.addSolids([{ x, z, yaw: 0, hx: 0.12, hz: 0.12 }]);
    }
    yield;
    // mulch islands at the ends of the bays in front of Veho and between its rows
    for (const s of [17.5, 37.0, 58.5]) {
      for (const t of [-10.8]) {
        const [x, z] = VL(s, t), y = h(x, z);
        p.box(2.4, 0.16, 4.4, COL.kerb, x, y + 0.06, z, VYAW);
        p.box(2.15, 0.17, 4.15, COL.mulch, x, y + 0.07, z, VYAW);
      }
    }
    for (const s of [21.2, 49.2]) {
      const [x, z] = VL(s, -16.1), y = h(x, z);
      p.box(2.4, 0.16, 5.0, COL.kerb, x, y + 0.06, z, VYAW);
      p.box(2.15, 0.17, 4.75, COL.mulch, x, y + 0.07, z, VYAW);
    }
    yield;

    // ---- the ground: tarmac over the car parks and yards, pavements along the fronts, the bay lines
    const VF = { at: (s, t) => VL(s, t) }, IF = { at: (s, t) => IL(s, t) };
    K.ribbon(VF, -14, 74, -19.6, -2.5, 'asphalt');
    yield;
    K.ribbon(VF, 0, 64.5, -2.5, 0, 'concrete');
    K.ribbon(VF, -14, 0, 0, 132, 'asphalt');
    yield;
    K.ribbon(VF, 0, 46, 129.2, 140, 'asphalt');
    K.ribbon(VF, 64.5, 74, -2.5, 36, 'asphalt');
    K.ribbon(VF, 45.7, 58.3, 60.7, 66, 'asphalt');
    yield;
    K.ribbon(IF, -3, ILEN + 3, -19.6, -2.5, 'asphalt');
    K.ribbon(IF, -3, ILEN + 3, -2.5, 0, 'concrete');
    yield;
    // the bays: lines across the rows every 2.7 m (2.65 at the Tesla chargers), their ends along the aisle
    const bays = (F, s0, s1, step, t0, t1) => {
      for (let s = s0; s <= s1 + 0.01; s += step) K.ribbon(F, s - 0.06, s + 0.06, t0, t1, 'white', true);
    };
    bays(VF, 22.0, 59.8, 2.7, -7.6, -2.6); bays(VF, -11.0, 14.6, 2.7, -7.6, -2.6);
    bays(VF, 23.2, 47.5, 2.7, -18.6, -13.6); bays(VF, 51.0, 72.6, 2.7, -18.6, -13.6); bays(VF, -11.0, 16.0, 2.7, -18.6, -13.6);
    yield;
    bays(IF, 19.0, 57.0, 2.7, -7.6, -2.6); bays(IF, 60.3, 81.5, 2.65, -7.6, -2.6); bays(IF, 1.0, 15.8, 2.7, -7.6, -2.6);
    bays(IF, 3.0, 84.0, 2.7, -18.6, -13.6);
    yield;
    // the fences along the road: Veho's and Inchcape's
    K.fence(VF, -12, 74, -20.0, 1.15, 0x2c2f33);
    K.fence(IF, -4, ILEN + 3, -20.0, 1.25, 0x6f8a6c);
    yield;
    yield* K.finishSteps();
    roofY = top;
    built2 = true;
  }

  let built = false, built2 = false;
  return {
    info: () => ({ built, done: built2 }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![VL(0, 0), VL(64.5, 0), VL(0, 129), VL(45, 129), IL(0, -20), IL(ILEN, -20)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'laike');
    },
  };
}
