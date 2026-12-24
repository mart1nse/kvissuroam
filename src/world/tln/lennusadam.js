// Lennusadam, the seaplane hangars of 1916-17 (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (from the four sides) and the LOD2 model, whose three shell domes (base 282 in '-9_3') stay as they
// are, in their own colours and with no generated windows. Detailed further on 30 Nov 2026 from Martin's street photos
// (2012, 2019, 2021, 2024), his air photos and the Land Board's 10 cm air photo (measured only, never pasted):
//   - the long sides: bare board-marked concrete between pilasters, a ledge half way up, grey steel doors, the beam
//     and over it the arched glazing in dark glass with a fine grid, concrete mullions and the arch's rim;
//   - the harbour (north) end: the corner towers' windows and battlements, the dark slanted entrance block between
//     them with its pattern of triangles and the glass doors, the concrete band and the glazed lunette over it;
//   - the town end: the café's glass along the ground under the low front;
//   - the lanterns on the three domes: dark glazed drums, silver caps and the little aeroplane vanes;
//   - the square: grey and beige paving laid in rings 12.1 m wide round one middle, out across the ships' yard and
//     along both sides of the hangar; the ten flag poles in two rows, the two tall lamp masts, the round pen by the
//     quay;
//   - the playground: the blue soft ground, the wooden play boat, the rope tower, spring riders, the black vent;
//   - the buoys standing on the strip west of the kiosk; on the east quay the yellow buoy, the leading light on its
//     tripod, the red and white lantern house and two mines;
//   - the five museum ships on land that Martin circled, west to east: a grey warship, a grey patrol ship, the border
//     guard's patrol boat 105 (grey, the blue stripes, the rusty pontoon beside it), a white cutter and the blue
//     fishing trawler;
//   - the icebreaker Suur Tõll (1914) at the quay: black hull on a red boot-top, red-brown deck, white deck houses and
//     bridge, two yellow funnels with black tops, three masts, lifeboats.
// Built in steps through the work queue when the car comes within 450 m; the three small pictures go to the graphics
// card a step each.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { LS_BLEND, createLennusadamBlend } from './lennusadamblend.js';

const XW = -6141.23, XE = -6088.22, ZN = 1268.47, ZS = 1393.6, ZARCH = 1387.0;   // the hangar's sides, its ends, the town end's arch wall
const XM = -6114.7, HALF = 26.5;                                                  // the ends' arch: middle and half width
const PIERS = [1272.0, 1310.5, 1351.2, 1388.0];                                   // along the sides, between the bays
const LANTERNS = [[-6114.4, 1295.2], [-6114.3, 1331.5], [-6114.7, 1367.5]];
const TOWERS = [[-6138.7, -6130.5, 13.75], [-6096.9, -6088.4, 13.9]];             // the corner towers at the harbour end: x from, to, top (LOD2)
const BEAM = 8.9, SUB = 8;                                                        // the beam under the glazing; pilasters a bay
const KEY = '-9_3', BASE = 282, X0 = -6560, Z0 = 1120;
const COL = {
  wall: 0xa9a79f, roof: 0x4a4d53, beam: 0xa3a19a, pier: 0xb3b1a9, pil: 0xaba9a1, rim: 0xb0aea6, mull: 0x9c9b95,
  door: 0x8e9893, doorf: 0x6c7470, cafe: 0x2f4f6a, lantern: 0x34383d, cap: 0xb8bdc2, lglass: 0x9fc4d4,
  block: 0x2e3337, blockTop: 0x3a3f44, glassDoor: 0x24313a, frame: 0x5d6a72,
  tower: 0xb7b4ab, twin: 0x2d3a42, twinf: 0x7b8a83,
  hull: 0x1d1e22, boot: 0x9e3326, deck: 0x7e3f30, white: 0xe6e1d6, white2: 0xd2ccbf, funnel: 0xe3b12f, black: 0x16171a, mast: 0x6b4a2e, win: 0x23303a,
  pole: 0xe9eaea, flag: 0xf2f3f1, steel: 0x8b9196, lamp: 0x5f666c,
};
// Suur Tõll's hull outline (OpenStreetMap), stern to the west
const SHIP = [[-6088.3, 1174.0], [-6075.6, 1176.8], [-6069.9, 1179.8], [-6066.4, 1183.2], [-6070.1, 1185.7], [-6075.4, 1188.2], [-6085.4, 1189.7], [-6089.7, 1189.9], [-6109.2, 1189.1], [-6126.3, 1187.7], [-6133.9, 1185.7], [-6138.6, 1183.1], [-6140.2, 1180.9], [-6140.2, 1178.9], [-6139.1, 1177.4], [-6134.4, 1174.9], [-6128.2, 1173.7], [-6120.7, 1173.0], [-6101.8, 1173.1]];
const SC = [-6103.3, 1181.6], SU = [0.9996, 0.0299], SV = [-0.0299, 0.9996];      // the ship's middle, along it (to the bow), across
const arch = (x) => 13.0 + 6.1 * Math.sqrt(Math.max(0, 1 - ((x - XM) / HALF) ** 2));

// ---------------------------------------------------------------- the square
// The paving's rings (the air photo of 2025: beige and grey bands 12.1 m wide round this middle, the middle disc grey)
const RING_C = [-6113.2, 1240.0], RING_W = 12.1;
// where the rings are laid: the ships' yard, the square, the strip west of the hangar, the lane east of it
const PAVE = [[-6300, -6170, 1208.5, 1233], [-6170, -6062, 1210, ZN], [-6166, XW, ZN, 1395], [XE, -6077, ZN, 1395]];
const FLAGS = [-6138.6, -6087.9].flatMap((x) => [1238.6, 1243.7, 1248.75, 1253.8, 1258.9].map((z) => [x, z]));
const MASTS = [[-6149.3, 1228.0], [-6083.1, 1230.8]];
const PEN = [-6074.7, 1206.0, 5.4];                                               // the round pen by Suur Tõll's bow
// the playground's soft ground, the play boat (stern, bow), the rope tower, the black vent
const PLAY = [[-6171.6, 1265.6], [-6165, 1264.6], [-6160.5, 1265.2], [-6157.2, 1267.8], [-6156.4, 1272.2], [-6159.4, 1276.5], [-6157.5, 1281], [-6157.2, 1286.4], [-6160.5, 1289.4], [-6167.5, 1289.6], [-6172.4, 1286.5], [-6172.6, 1272]];
const PLAYBOAT = [[-6162.0, 1287.2], [-6170.0, 1279.4]];
const ROPES = [-6163.9, 1272.0];
const VENT = [-6154.6, 1284.4, 1.15, 5.5];
// buoys on the strip west of the kiosk: x, z, bands from the foot up as [colour, part of the height], top mark
const Y = 0xe6b821, R = 0xc8322b, K = 0x1c1d20, W = 0xeeeeea, G = 0x2f8a4a;
const BUOYS = [
  [-6176.5, 1236.5, [[R, 0.3], [Y, 0.25], [K, 0.2], [Y, 0.25]], 'cones'], [-6181.5, 1239.5, [[R, 1]], 'can'], [-6177.5, 1243.5, [[K, 0.35], [Y, 0.3], [K, 0.35]], 'cones'],
  [-6184.0, 1246.5, [[R, 0.5], [W, 0.5]], 'ball'], [-6178.5, 1250.0, [[Y, 0.5], [K, 0.5]], 'cones'], [-6182.5, 1253.5, [[G, 1]], 'can'],
  [-6176.0, 1256.5, [[R, 0.3], [K, 0.4], [R, 0.3]], 'ball'], [-6181.0, 1259.5, [[Y, 1]], 'x'], [-6185.0, 1240.0, [[K, 0.5], [R, 0.5]], 'cones'],
];
// the museum ships on land (Martin's yellow ring): stern and bow on the map, then the kind
const YARD = [
  { s: [-6296.0, 1222.5], b: [-6260.5, 1203.0], kind: 'warship' },
  { s: [-6257.5, 1223.5], b: [-6223.5, 1205.5], kind: 'patrol' },
  { s: [-6222.5, 1225.0], b: [-6193.5, 1212.0], kind: 'pv105' },
  { s: [-6189.5, 1225.5], b: [-6169.5, 1216.0], kind: 'cutter' },
  { s: [-6169.6, 1230.2], b: [-6152.8, 1224.0], kind: 'trawler' },
];
const LIFT = 1.0;                                                                 // the keels stand this high on blocks

// the map's own props (lamps, benches) where the masts, the ships, the buoys and the playground stand now
export function lennusadamClear(data) {
  const out = new Set();
  const inShip = (x, z) => YARD.some(({ s, b }) => {
    const dx = b[0] - s[0], dz = b[1] - s[1], l = Math.hypot(dx, dz), u = ((x - s[0]) * dx + (z - s[1]) * dz) / l, v = (-(x - s[0]) * dz + (z - s[1]) * dx) / l;
    return u > -1.5 && u < l + 1.5 && Math.abs(v) < 6.5;
  });
  const hit = (x, z) => MASTS.some(([mx, mz]) => Math.hypot(x - mx, z - mz) < 5) || FLAGS.some(([fx, fz]) => Math.hypot(x - fx, z - fz) < 1.5)
    || inShip(x, z) || BUOYS.some(([bx, bz]) => Math.hypot(x - bx, z - bz) < 2.5) || (x > -6174 && x < -6154 && z > 1263 && z < 1292);
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) if (hit(a[k + 1], a[k + 2])) out.add(`${key}:${k / data.stride}`);
  }
  return out;
}

export function lennusadamWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -6115, z: 1331, wall: COL.wall, roof: COL.roof, reach: 80, plain: true, ...(LS_BLEND ? { hide: true } : {}) }]);          // (hidden: lennusadamblend.js draws it)
}

// ---------------------------------------------------------------- pictures (each small, repeated)
const rand = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
// a pane grid of dark glass: 2.4 m square, bars every 0.6 m across and 0.48 m up
function paintGlass(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  const grad = g.createLinearGradient(0, 0, W * 0.3, H);
  grad.addColorStop(0, '#5f707b'); grad.addColorStop(0.5, '#3f4d57'); grad.addColorStop(1, '#2c363e');
  g.fillStyle = grad; g.fillRect(0, 0, W, H);
  const r = rand(7);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) {
    const a = r();
    g.fillStyle = a < 0.25 ? 'rgba(190,205,214,0.16)' : a < 0.4 ? 'rgba(10,14,18,0.2)' : 'rgba(0,0,0,0)';
    g.fillRect((i * W) / 4, (j * H) / 5, W / 4, H / 5);
  }
  g.fillStyle = '#8f9696';
  const t = Math.max(1, Math.round(W / 64));
  for (let k = 0; k < 4; k++) g.fillRect(Math.round((k * W) / 4), 0, t, H);
  for (let k = 0; k < 5; k++) g.fillRect(0, Math.round((k * H) / 5), W, t);
}
// board-marked concrete, one pilaster bay wide and the wall's height: boards, a ledge half way, dirt from the top and
// a darker foot
function paintConcrete(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#aeaca4'; g.fillRect(0, 0, W, H);
  const r = rand(11);
  for (let i = 0; i < 140; i++) {
    const x = r() * W, y = r() * H, w = 4 + r() * W * 0.3, h = 2 + r() * H * 0.06;
    g.fillStyle = r() < 0.5 ? 'rgba(255,255,250,0.05)' : 'rgba(40,40,35,0.05)'; g.fillRect(x, y, w, h);
  }
  const bh = H / 22;
  for (let k = 1; k < 22; k++) { g.fillStyle = `rgba(30,30,25,${0.05 + 0.04 * r()})`; g.fillRect(0, Math.round(k * bh), W, Math.max(1, H / 256)); }
  for (let k = 0; k < 3; k++) { g.fillStyle = 'rgba(30,30,25,0.05)'; g.fillRect(Math.round(((k + 0.3 + r() * 0.4) * W) / 3), 0, 1, H); }
  // the ledge: a lit top and its shadow under it
  const ly = Math.round(H * 0.46);
  g.fillStyle = 'rgba(255,255,248,0.22)'; g.fillRect(0, ly - H / 64, W, H / 64);
  g.fillStyle = 'rgba(20,20,18,0.28)'; g.fillRect(0, ly, W, H / 48);
  for (let i = 0; i < 10; i++) {                                                   // streaks down from the beam
    const x = r() * W, w = 2 + r() * W * 0.08, l = H * (0.15 + r() * 0.35), gr = g.createLinearGradient(0, 0, 0, l);
    gr.addColorStop(0, 'rgba(55,55,48,0.22)'); gr.addColorStop(1, 'rgba(55,55,48,0)');
    g.fillStyle = gr; g.fillRect(x, 0, w, l);
  }
  const fg = g.createLinearGradient(0, H * 0.88, 0, H);
  fg.addColorStop(0, 'rgba(60,58,52,0)'); fg.addColorStop(1, 'rgba(60,58,52,0.4)');
  g.fillStyle = fg; g.fillRect(0, H * 0.88, W, H * 0.12);
}
// the entrance block's skin: dark panels cut into triangles, 3.2 m a tile
function paintTriangles(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height, r = rand(5);
  g.fillStyle = '#353a3f'; g.fillRect(0, 0, W, H);
  const n = 2, cw = W / n, ch = H / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const x = i * cw, y = j * ch;
    const tri = (a, b, c) => { const v = r() * 24 | 0; g.fillStyle = `rgb(${46 + v},${51 + v},${56 + v})`; g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.lineTo(...c); g.closePath(); g.fill(); };
    tri([x, y], [x + cw, y], [x + cw / 2, y + ch]); tri([x, y], [x + cw / 2, y + ch], [x, y + ch]); tri([x + cw, y], [x + cw, y + ch], [x + cw / 2, y + ch]);
  }
  g.strokeStyle = '#1c2024'; g.lineWidth = Math.max(1, W / 90);
  g.beginPath();
  for (let i = 0; i <= n; i++) for (let j = 0; j < n; j++) {
    const x = i * cw, y = j * ch;
    g.moveTo(x, y); g.lineTo(x + cw / 2, y + ch); g.moveTo(x, y); g.lineTo(x - cw / 2, y + ch);
  }
  for (let j = 0; j <= n; j++) { g.moveTo(0, j * ch); g.lineTo(W, j * ch); }
  g.stroke();
}
// patrol boat 105's side: the blue stripes and the number, on a clear ground (cut out by alphaTest)
function paint105(cv, flip) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.clearRect(0, 0, W, H);
  g.save();
  if (flip) { g.translate(W, 0); g.scale(-1, 1); }
  const sk = H * 0.55, band = (x0, w, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x0, H); g.lineTo(x0 + w, H); g.lineTo(x0 + w + sk, 0); g.lineTo(x0 + sk, 0); g.closePath(); g.fill(); };
  band(W * 0.14, W * 0.13, '#1f55b8'); band(W * 0.3, W * 0.035, '#1f55b8');
  g.restore();
  g.fillStyle = '#e9ecec'; g.font = `700 ${Math.round(H * 0.5)}px Arial, sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'center';
  g.fillText('105', flip ? W * 0.17 : W * 0.83, H * 0.42);
}

// a lunette in a plane: the shape from y0 up to top(s) for s in [-hw, hw], turned and put in place
function lunette(hw, y0, top, cx, cz, yaw) {
  const sh = new THREE.Shape(), n = 20;
  sh.moveTo(-hw, y0);
  for (let i = 0; i <= n; i++) { const s = -hw + (2 * hw * i) / n; sh.lineTo(s, Math.max(y0 + 0.3, top(s))); }
  sh.lineTo(hw, y0);
  const g = new THREE.ShapeGeometry(sh, 1);
  // (the picture in metres along the wall: UVs from the shape's own x, y)
  g.rotateY(yaw); g.translate(cx, 0, cz);
  return g;
}

// an upright textured quad from map point a to b between heights, its picture in metres (u along it, v up)
function quad(list, a, b, y0, y1, u0, u1, ya, yb, out) {
  const [x0, z0] = a, [x1, z1] = b, dx = x1 - x0, dz = z1 - z0, l = Math.hypot(dx, dz) || 1;
  const nx = (out * -dz) / l, nz = (out * dx) / l;
  list.push({ p: [x0, y0[0], z0, x1, y0[1], z1, x1, y1, z1, x0, y1, z0], uv: [u0, ya[0], u1, ya[1], u1, yb, u0, yb], n: [nx, 0, nz] });
}
function quadsGeo(list) {
  const pos = [], uv = [], nor = [], idx = [];
  for (const q of list) {
    const o = pos.length / 3;
    pos.push(...q.p); uv.push(...q.uv);
    for (let k = 0; k < 4; k++) nor.push(...q.n);
    // (wound so that the face looks the way of its normal)
    const [ax, , az, bx, , bz] = q.p, cx = (bz - az) * q.n[0] - (bx - ax) * q.n[2];
    if (cx < 0) idx.push(o, o + 1, o + 2, o, o + 2, o + 3); else idx.push(o, o + 2, o + 1, o, o + 3, o + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx); g.computeBoundingSphere();
  return g;
}

// ---------------------------------------------------------------- the ships
// A hull in its own frame (x to the bow, y up from the keel, z across), in two colours split at the boot-top line,
// with its deck: { L, B, D, boot, top, bottom, deck, stern (beam at the transom), rake (bow's rise of the keel) }
function hullGeo(o) {
  const { L, B, D, boot } = o, stern = o.stern ?? 0.8, rake = o.rake ?? 0.32, sheer = o.sheer ?? 0.14, N = 18;
  const hb = (u) => (B / 2) * (u <= 0.5 ? stern + (1 - stern) * Math.sin(Math.min(1, u / 0.35) * Math.PI / 2) : Math.pow(Math.max(0, 1 - ((u - 0.5) / 0.5) ** 2), 0.62));
  const yk = (u) => (u > 0.68 ? D * rake * ((u - 0.68) / 0.32) ** 1.6 : 0);
  const yd = (u) => D + (u > 0.5 ? D * sheer * ((u - 0.5) / 0.5) ** 2 : D * sheer * 0.15 * (0.5 - u) / 0.5);
  const wAt = (u, y) => { const k = yk(u), t = Math.max(0, Math.min(1, (y - k) / (yd(u) - k))); return hb(u) * Math.sqrt(1 - (1 - t) ** 3); };
  const LOW = [0, boot * 0.35, boot * 0.75, boot], HIGH = [boot, boot + (D - boot) * 0.5, null];       // (null: the deck's own height)
  const parts = [];
  for (const [levels, hex] of [[LOW, o.bottom], [HIGH, o.top]]) {
    const pos = [], idx = [], c = new THREE.Color(hex), col = [];
    const cols = levels.length;
    for (const side of [1, -1]) {
      const o0 = pos.length / 3;
      for (let i = 0; i <= N; i++) {
        const u = i / N, x = -L / 2 + u * L;
        for (let j = 0; j < cols; j++) {
          let y = levels[j] === null ? yd(u) : levels[j];
          y = Math.max(y, yk(u));
          pos.push(x, y, side * wAt(u, y)); col.push(c.r, c.g, c.b);
        }
      }
      for (let i = 0; i < N; i++) for (let j = 0; j < cols - 1; j++) {
        const a = o0 + i * cols + j, b = a + cols;
        if (side > 0) idx.push(a, b, b + 1, a, b + 1, a + 1); else idx.push(a, b + 1, b, a, a + 1, b + 1);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals();
    parts.push(g.toNonIndexed()); g.dispose();
  }
  // the deck and the transom, flat
  {
    const pos = [], col = [], c = new THREE.Color(o.deck), t = new THREE.Color(o.top);
    for (let i = 0; i < N; i++) {
      const u0 = i / N, u1 = (i + 1) / N, x0 = -L / 2 + u0 * L, x1 = -L / 2 + u1 * L, w0 = hb(u0), w1 = hb(u1), y0 = yd(u0) + 0.02, y1 = yd(u1) + 0.02;
      pos.push(x0, y0, -w0, x0, y0, w0, x1, y1, w1, x0, y0, -w0, x1, y1, w1, x1, y1, -w1);
      for (let k = 0; k < 6; k++) col.push(c.r, c.g, c.b);
    }
    // transom: a fan from the deck's middle over the stern section
    const xs = -L / 2, ys = [0, boot * 0.35, boot * 0.75, boot, boot + (D - boot) * 0.5, yd(0)];
    const ring = [...ys.map((y) => [y, wAt(0, y)]), ...ys.slice().reverse().map((y) => [y, -wAt(0, y)])];
    const ct = [D * 0.5, 0];
    for (let k = 0; k < ring.length - 1; k++) {
      const p = ring[k], q = ring[k + 1], cc = p[0] < boot - 0.01 || q[0] < boot - 0.01 ? new THREE.Color(o.bottom) : t;
      pos.push(xs, ct[0], ct[1], xs, q[0], q[1], xs, p[0], p[1]);
      for (let m = 0; m < 3; m++) col.push(cc.r, cc.g, cc.b);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    parts.push(g);
  }
  const out = mergeGeometries(parts);
  for (const g of parts) g.dispose();
  return { geo: out, hb, yd, wAt };
}

const SHIPS = {
  // a grey warship, busy on top: guns fore and aft, the bridge, a lattice mast and radar, the exhausts, a deck house
  warship: { L: 38, B: 7.4, D: 4.0, boot: 1.5, top: 0x8a9298, bottom: 0x8e3a2e, deck: 0x6c7378, sup: 0xb2b8bb, dress(S) {
    S.gun(12.5, 2.4, 0.9); S.gun(-15.5, 2.0, 0.7, true);
    S.box(-1, 9, 5.6, 0, 2.6, S.sup); S.box(1.5, 7.5, 4.8, 2.6, 2.3, S.sup); S.win(1.5, 7.5, 4.8, 3.6, 0.8);
    S.box(-12, -3, 5.0, 0, 2.3, S.sup); S.box(-4.5, -1.5, 2.6, 2.3, 2.6, 0x6c7378); S.box(-4.3, -1.7, 2.4, 4.9, 0.4, COL.black);
    S.mast(5, 4.9, 9.5, true); S.boat(-8, 2.3); S.rails();
  } },
  // a grey patrol ship with a long clear foredeck
  patrol: { L: 36, B: 6.8, D: 3.8, boot: 1.4, top: 0x939ba0, bottom: 0x7f3b31, deck: 0x737a7e, sup: 0xa9b0b3, dress(S) {
    S.gun(9, 2.0, 0.8);
    S.box(-6, 5, 5.0, 0, 2.5, S.sup); S.box(0.5, 4.8, 4.4, 2.5, 2.1, S.sup); S.win(0.5, 4.8, 4.4, 3.4, 0.7);
    S.box(-4, -1, 1.8, 2.5, 1.6, 0x666d72); S.mast(2, 4.6, 8); S.boat(-3.5, 2.5); S.rails();
  } },
  // the border guard's patrol boat 105: the round-fronted bridge, a gun forward of it, the mast with radar, life raft drums
  pv105: { L: 30, B: 6.2, D: 3.6, boot: 1.2, top: 0x8f989d, bottom: 0xa6402f, deck: 0x6f777b, sup: 0x9aa3a8, dress(S) {
    S.gun(8.2, 1.7, 0.75);
    S.box(-1, 6.5, 4.8, 0, 2.6, S.sup); S.box(1.2, 6.0, 4.4, 2.6, 2.1, S.sup); S.win(1.2, 6.0, 4.4, 3.5, 0.75);
    S.cyl(6.0, 2.2, 0, 2.6, S.sup, 4.7);                                         // (the round front)
    S.box(-9, -1, 3.8, 0, 1.0, S.sup); S.mast(3.5, 4.7, 8.5, true);
    for (const v of [-1, 1]) for (const x of [-2.5, -4]) S.drum(x, v * 1.6, 2.6);
    S.rails();
  } },
  // a white cutter
  cutter: { L: 21, B: 5.0, D: 3.0, boot: 1.0, top: 0xdadddb, bottom: 0xa5392e, deck: 0x9aa0a2, sup: 0xeeeeea, dress(S) {
    S.box(-3, 4, 3.8, 0, 2.2, S.sup); S.box(0.5, 3.8, 3.4, 2.2, 1.8, S.sup); S.win(0.5, 3.8, 3.4, 2.9, 0.7);
    S.mast(2, 4.0, 6); S.rails();
  } },
  // the blue fishing trawler: white wheelhouse forward, the mast, the gantry over the stern
  trawler: { L: 17.5, B: 5.2, D: 3.1, boot: 1.1, top: 0x2c5f93, bottom: 0xc4685d, deck: 0x56636b, sup: 0xefefea, stern: 0.88, dress(S) {
    S.box(0.5, 4.6, 3.8, 0, 2.3, S.sup); S.box(1.5, 4.4, 3.4, 2.3, 1.6, S.sup); S.win(1.5, 4.4, 3.4, 2.7, 0.7);
    S.box(-5, 0.5, 4.6, 0, 1.0, 0x2c5f93);                                       // (bulwark round the work deck)
    S.mast(5.6, 0, 7.5); S.mast(3, 3.9, 3.2);
    S.gantry(-7.6, 4.6, 4.2, 0x2c5f93);
    S.boom(5.6, 1.4, -4, 2.2);
  } },
};

// ---------------------------------------------------------------- the square's ring paving: a shader on a flat mesh
function ringMaterial() {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRingW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRingW = position.xz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRingW;').replace('#include <color_fragment>', `#include <color_fragment>
      {
        float t = length(vRingW - vec2(${RING_C[0].toFixed(2)}, ${RING_C[1].toFixed(2)})) / ${RING_W.toFixed(2)};
        float aa = fwidth(t) * 1.5 + 0.004, q = fract(t * 0.5);
        float light = smoothstep(0.5 - aa, 0.5 + aa, q) * (1.0 - smoothstep(1.0 - 2.0 * aa, 1.0, q));
        vec3 base = mix(vec3(0.255, 0.258, 0.25), vec3(0.43, 0.405, 0.345), light);
        // the stones: a running bond of 24 x 12 cm, each its own shade, their joints fading out with distance
        vec2 sp = vRingW * vec2(4.1667, 8.3333);
        sp.x += 0.5 * mod(floor(sp.y), 2.0);
        vec2 si = floor(sp), sf = fract(sp);
        float fw = max(fwidth(sp.x), fwidth(sp.y)), near = 1.0 - smoothstep(0.2, 0.55, fw);
        float h = fract(sin(dot(si, vec2(12.9898, 78.233))) * 43758.5453);
        float e = min(min(sf.x, 1.0 - sf.x), min(sf.y, 1.0 - sf.y));
        float joint = 1.0 - smoothstep(0.03, 0.09 + fw, e);
        float blot = 0.5 + 0.25 * (sin(vRingW.x * 0.37 + sin(vRingW.y * 0.21) * 2.0) + sin(vRingW.y * 0.29 - vRingW.x * 0.13));
        base *= (0.95 + 0.1 * blot) * (1.0 + near * ((h - 0.5) * 0.12 - joint * 0.28));
        diffuseColor.rgb = base;
      }`);
  };
  m.customProgramCacheKey = () => 'lennusadam-rings';
  return m;
}

// where a stretch from a to b is cut: every 2 m or so, or (with LS_BLEND) on the ground's own 2 m lines, so that no hump of it
// stands through the stones between two cuts
const evenly = (a, b) => { const n = Math.max(1, Math.round((b - a) / 2)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
const onGrid = (a, b) => { const l = [a]; for (let v = Math.floor(a / 2) * 2 + 2; v < b - 0.01; v += 2) l.push(v); l.push(b); return l; };

// the square's paving in rings and the playground's soft ground
function* paving(world, group) {
  const gy = (x, z) => world.heightAt(x, z);
  // ---- the paving: flat pieces 2 m a side over each stretch, lying on the ground
  {
    const pos = [], idx = [];
    for (const [x0, x1, z0, z1] of PAVE) {
      const xs = LS_BLEND ? onGrid(x0, x1) : evenly(x0, x1), zs = LS_BLEND ? onGrid(z0, z1) : evenly(z0, z1), nx = xs.length - 1, nz = zs.length - 1, o = pos.length / 3;
      for (const z of zs) for (const x of xs) pos.push(x, gy(x, z) + 0.04, z);
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = o + j * (nx + 1) + i, b = a + nx + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
      if (jobs.late()) yield;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx); geo.computeVertexNormals(); geo.computeBoundingSphere();
    const pm = new THREE.Mesh(geo, ringMaterial());
    pm.receiveShadow = true; pm.matrixAutoUpdate = false; group.add(pm);
  }
  // the playground's blue ground, a little over the paving (Blender's own with LS_BLEND)
  if (!LS_BLEND) {
    const sh = new THREE.Shape(PLAY.map(([x, z]) => new THREE.Vector2(x, -z)));
    const geo = new THREE.ShapeGeometry(sh, 1).rotateX(-Math.PI / 2);
    const a = geo.attributes.position;
    for (let i = 0; i < a.count; i++) a.setY(i, gy(a.getX(i), a.getZ(i)) + 0.08);
    geo.computeVertexNormals();
    const bm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x4f93c6, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
    bm.receiveShadow = true; bm.matrixAutoUpdate = false; group.add(bm);
  }
}

export function createLennusadam(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const MID = [-6150, 1290], UNDER = [MID, [-6115, 1395], [-6105, 1180], [-6280, 1215]];          // (the map squares it all stands on)
  if (LS_BLEND) return createLennusadamBlend(world, group, { shadows, clear: UNDER, play: PLAY, ground: (g) => paving(world, g) });

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    const s = paintScale(), tex = [];
    const canvasTex = (w, h, paint, rx, ry) => {
      const cv = document.createElement('canvas');
      cv.width = Math.round(w * s); cv.height = Math.round(h * s);
      paint(cv);
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.wrapS = rx ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = ry ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = 4;
      tex.push(t);
      return t;
    };
    // ---- the glazing: one painted pane grid, in metres along each lunette (2.4 m a tile)
    const gtex = canvasTex(128, 128, paintGlass, true, true);
    gtex.repeat.set(1 / 2.4, 1 / 2.4);
    const lun = [];
    for (let b = 0; b < 3; b++) {
      const z0 = PIERS[b], z1 = PIERS[b + 1], zc = (z0 + z1) / 2, hw = (z1 - z0) / 2 - 1.0, half = (z1 - z0) / 2 + 0.6;
      const top = (sd) => 12.9 + 6.0 * Math.sqrt(Math.max(0, 1 - (sd / half) ** 2)) - 0.6;
      lun.push(lunette(hw, 9.2, top, XW - 0.07, zc, -Math.PI / 2));       // (the west side, facing west)
      lun.push(lunette(hw, 9.2, top, XE + 0.07, zc, Math.PI / 2));
    }
    lun.push(lunette(17.5, 12.4, (sd) => arch(XM + sd) - 0.55, XM, ZN - 0.07, Math.PI));          // the harbour end
    lun.push(lunette(17.8, 9.4, (sd) => arch(XM + sd) - 0.5, XM, ZARCH + 0.07, 0));              // the town end
    const lg = mergeGeometries(lun);
    for (const g of lun) g.dispose();
    const lm = new THREE.Mesh(lg, new THREE.MeshLambertMaterial({ map: gtex, side: THREE.DoubleSide }));
    lm.receiveShadow = true; lm.matrixAutoUpdate = false; group.add(lm);
    yield 'frame';
    jobs.upload(gtex);
    yield;

    // ---- the long sides' concrete, one picture a pilaster bay
    const ctex = canvasTex(96, 192, paintConcrete, true, false);
    const cq = [];
    for (const [x, out] of [[XW, -1], [XE, 1]]) {
      for (let b = 0; b < 3; b++) {
        const z0 = PIERS[b] + 0.8, z1 = PIERS[b + 1] - 0.8, sw = (z1 - z0) / SUB;
        for (let k = 0; k < SUB; k++) {
          const za = z0 + k * sw, zb = za + sw, ga = gy(x + out * 2, za) - 0.3, gb = gy(x + out * 2, zb) - 0.3;
          const H = BEAM - 0.4 - Math.min(ga, gb);
          quad(cq, [x + out * 0.08, za], [x + out * 0.08, zb], [ga, gb], BEAM - 0.4, 0, 1, [1 - (BEAM - 0.4 - ga) / H, 1 - (BEAM - 0.4 - gb) / H], 1, out > 0 ? 1 : -1);
        }
      }
    }
    // (the far side of each quad's normal: the wall faces out of the hangar, +x on the east side)
    for (const q of cq) q.n = [Math.sign(q.p[0] - XM), 0, 0];
    const cm = new THREE.Mesh(quadsGeo(cq), new THREE.MeshLambertMaterial({ map: ctex }));
    cm.receiveShadow = true; cm.matrixAutoUpdate = false; group.add(cm);
    yield 'frame';
    jobs.upload(ctex);
    yield;

    // ---- the entrance block's skin
    const ttex = canvasTex(128, 128, paintTriangles, true, true);
    {
      const xa = TOWERS[0][1], xb = TOWERS[1][0], g0 = gy(XM, ZN - 6) - 0.3, top = 9.7, zb = ZN - 1.3, zt = ZN - 3.8;
      const pos = [xa, g0, zb, xb, g0, zb, xb, top, zt, xa, top, zt], T = 3.2;
      const sl = Math.hypot(top - g0, zb - zt);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, (xb - xa) / T, 0, (xb - xa) / T, sl / T, 0, sl / T], 2));
      geo.setIndex([0, 2, 1, 0, 3, 2]); geo.computeVertexNormals(); geo.computeBoundingSphere();
      const bm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: ttex }));
      bm.receiveShadow = true; bm.matrixAutoUpdate = false; group.add(bm);
    }
    yield 'frame';
    jobs.upload(ttex);
    yield;

    const p = new Parts(), glow = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // ---- the long sides: piers, pilasters, the beam, steel doors; mullions and the rim over the glazing
    for (const [x, out] of [[XW, -1], [XE, 1]]) {
      const yaw = Math.PI / 2;                                              // (local x along z)
      for (const z of PIERS) {
        const g = gy(x + out * 2, z);
        p.box(1.6, 13.6 - g + 0.5, 0.36, COL.pier, x + out * 0.18, (13.6 + g - 0.5) / 2, z, yaw);
      }
      for (let b = 0; b < 3; b++) {
        const z0 = PIERS[b] + 0.8, z1 = PIERS[b + 1] - 0.8, zc = (z0 + z1) / 2, sw = (z1 - z0) / SUB, half = (PIERS[b + 1] - PIERS[b]) / 2 + 0.6;
        const top = (z) => 12.9 + 6.0 * Math.sqrt(Math.max(0, 1 - ((z - (PIERS[b] + PIERS[b + 1]) / 2) / half) ** 2)) - 0.6;
        p.box(z1 - z0, 0.8, 0.36, COL.beam, x + out * 0.18, BEAM, zc, yaw);
        for (let k = 1; k < SUB; k++) {
          const z = z0 + k * sw, g = gy(x + out * 2, z);
          p.box(0.42, BEAM - g + 0.3, 0.26, COL.pil, x + out * 0.13, (BEAM + g - 0.3) / 2, z, yaw);          // pilaster
          const t = top(z);
          p.box(0.3, t - 9.2, 0.22, COL.mull, x + out * 0.11, (t + 9.2) / 2, z, yaw);                          // mullion
        }
        p.box(z1 - z0, 0.18, 0.3, COL.mull, x + out * 0.14, 9.3, zc, yaw);                                     // the glazing's sill
        // the arch's rim: short pieces along the curve
        const n = 14;
        for (let k = 0; k < n; k++) {
          const za = PIERS[b] + 0.5 + ((PIERS[b + 1] - PIERS[b] - 1) * k) / n, zb = PIERS[b] + 0.5 + ((PIERS[b + 1] - PIERS[b] - 1) * (k + 1)) / n;
          const ya = top(za) + 0.35, yb = top(zb) + 0.35, l = Math.hypot(zb - za, yb - ya);
          const piece = keep(new THREE.BoxGeometry(l + 0.05, 0.55, 0.42).rotateZ(Math.atan2(yb - ya, -(zb - za))));
          p.add(piece, COL.rim, x + out * 0.2, (ya + yb) / 2, (za + zb) / 2, yaw);
        }
        // two steel doors a bay, in the second and the sixth pilaster bay
        for (const k of [1, 5]) {
          const z = z0 + (k + 0.5) * sw, g = gy(x + out * 2, z);
          p.box(2.6, 3.1, 0.1, COL.doorf, x + out * 0.13, g + 1.5, z, yaw);
          p.box(2.4, 2.95, 0.12, COL.door, x + out * 0.15, g + 1.48, z, yaw);
          p.box(0.04, 2.9, 0.14, COL.doorf, x + out * 0.16, g + 1.48, z, yaw);
        }
      }
    }
    yield;
    // ---- the harbour end: the towers' windows and battlements, the band under the lunette, the entrance's doors and
    // the block's top and ends; mullions in the lunette
    {
      const z = ZN - 0.05, g = gy(XM, ZN - 3);
      for (const [xa, xb, top] of TOWERS) {
        const xc = (xa + xb) / 2;
        for (const y of [g + 2.2, g + 6.4]) {
          p.box(3.4, 2.5, 0.14, COL.twinf, xc, y, z - 0.02, 0);
          p.box(3.1, 2.25, 0.16, COL.twin, xc, y, z - 0.03, 0);
          for (let k = 1; k < 5; k++) p.box(0.06, 2.25, 0.2, COL.twinf, xc - 1.55 + (3.1 * k) / 5, y, z - 0.05, 0);
          for (let k = 1; k < 3; k++) p.box(3.1, 0.06, 0.2, COL.twinf, xc, y - 1.125 + (2.25 * k) / 3, z - 0.05, 0);
        }
        // battlements along the north edge and the outer side
        const out = xc < XM ? xa : xb;
        for (let x = xa + 0.3; x < xb - 0.2; x += 1.25) p.box(0.6, 0.6, 0.5, COL.tower, x + 0.3, top + 0.3, ZN + 0.25, 0);
        for (let zz = ZN + 1.0; zz < ZN + 8.2; zz += 1.25) p.box(0.5, 0.6, 0.6, COL.tower, out + (xc < XM ? 0.25 : -0.25), top + 0.3, zz, 0);
      }
      // the concrete band over the block, the lunette's mullions
      const xa = TOWERS[0][1], xb = TOWERS[1][0];
      p.box(xb - xa, 2.7, 0.3, COL.tower, XM, 11.05, z + 0.1, 0);
      p.box(xb - xa + 0.4, 0.4, 0.5, COL.beam, XM, 12.4, z - 0.05, 0);
      for (let k = -5; k <= 5; k++) {
        const x = XM + k * 3.0, t = arch(x) - 0.55;
        if (t > 12.6) p.box(0.32, t - 12.4, 0.24, COL.mull, x, (t + 12.4) / 2, z - 0.1, 0);
      }
      // the entrance block: its flat top, its ends, the glass doors in the middle of its foot
      const g0 = g - 0.3, top = 9.7, zb = ZN - 1.3, zt = ZN - 3.8;
      p.box(xb - xa, 0.25, ZN - zt, COL.blockTop, XM, top + 0.12, (ZN + zt) / 2, 0);
      for (const x of [xa + 0.15, xb - 0.15]) {
        const sh = new THREE.Shape([new THREE.Vector2(0, g0), new THREE.Vector2(ZN - zb, g0), new THREE.Vector2(ZN - zt, top), new THREE.Vector2(0, top)]);
        p.add(keep(new THREE.ExtrudeGeometry(sh, { depth: 0.3, bevelEnabled: false }).translate(0, 0, -0.15).rotateY(Math.PI / 2)), COL.block, x, 0, ZN);
      }
      p.box(11, 3.0, 0.9, COL.frame, XM, g + 1.5, zb - 0.1, 0);
      p.box(10.6, 2.8, 0.95, COL.glassDoor, XM, g + 1.45, zb - 0.12, 0);
      for (let k = 1; k < 6; k++) p.box(0.07, 2.8, 1.0, COL.frame, XM - 5.3 + (10.6 * k) / 6, g + 1.45, zb - 0.14, 0);
      p.box(11.4, 0.25, 1.4, COL.frame, XM, g + 3.1, zb - 0.3, 0);
    }
    // ---- the town end: the café's glass along the ground under the low front
    {
      const z = ZS + 0.08, g = gy(XM, ZS + 3);
      p.box(34, 3.0, 0.12, COL.cafe, XM, g + 1.9, z, 0);
      for (let k = 0; k <= 12; k++) p.box(0.12, 3.0, 0.16, COL.white2, XM - 17 + (34 * k) / 12, g + 1.9, z + 0.02, 0);
      p.box(34.6, 0.35, 0.5, COL.white2, XM, g + 3.55, z + 0.15, 0);
      for (let k = -5; k <= 5; k++) {
        const x = XM + k * 3.0, t = arch(x) - 0.5;
        if (t > 9.6) p.box(0.32, t - 9.4, 0.24, COL.mull, x, (t + 9.4) / 2, ZARCH + 0.2, 0);
      }
    }
    yield;
    // ---- the lanterns: a dark glazed drum on each dome, a silver cap, a finial with an aeroplane vane
    for (const [x, z] of LANTERNS) {
      p.add(keep(new THREE.CylinderGeometry(4.4, 4.5, 1.6, 8, 1)), COL.lantern, x, 25.6, z);
      glow.add(keep(new THREE.CylinderGeometry(4.25, 4.25, 1.1, 8, 1, true)), COL.lglass, x, 26.95, z);
      for (let k = 0; k < 8; k++) { const a = (k + 0.5) * (Math.PI / 4); p.box(0.22, 1.1, 0.22, COL.lantern, x + Math.sin(a) * 4.3, 26.95, z + Math.cos(a) * 4.3); }
      p.add(keep(new THREE.ConeGeometry(4.75, 1.5, 8, 1)), COL.cap, x, 28.25, z);
      p.add(keep(new THREE.CylinderGeometry(0.05, 0.08, 2.0, 6)), COL.black, x, 29.9, z);
      p.box(1.5, 0.12, 0.18, COL.black, x, 30.9, z, 0.4);                         // (the vane's body and wing)
      p.box(0.2, 0.08, 1.3, COL.black, x + 0.3 * Math.cos(0.4), 30.92, z - 0.3 * Math.sin(0.4), 0.4);
    }
    yield;

    // ---- the square: flag poles and flags, the lamp masts, the round pen
    const solids = [];
    for (const [x, z] of FLAGS) {
      const g = gy(x, z);
      p.add(keep(new THREE.CylinderGeometry(0.06, 0.1, 11, 6)), COL.pole, x, g + 5.5, z);
      p.box(0.03, 2.0, 1.4, COL.flag, x, g + 9.9, z + (x < XM ? 0.75 : 0.75), 0.15);
      solids.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 });
    }
    for (const [x, z] of MASTS) {
      const g = gy(x, z);
      p.add(keep(new THREE.CylinderGeometry(0.16, 0.34, 18, 8)), COL.lamp, x, g + 9, z);
      p.box(1.6, 0.25, 0.25, COL.lamp, x, g + 17.6, z, 0.6);
      for (const k of [-1, 1]) p.box(0.5, 0.35, 0.7, COL.steel, x + k * 0.7 * Math.cos(0.6), g + 17.35, z - k * 0.7 * Math.sin(0.6), 0.6);
      solids.push({ x, z, yaw: 0, hx: 0.35, hz: 0.35 });
    }
    {
      const [x, z, r] = PEN, g = gy(x, z);
      p.add(keep(new THREE.CylinderGeometry(r, r, 1.1, 28, 1, true)), 0x3b4a47, x, g + 0.55, z);
      p.add(keep(new THREE.CylinderGeometry(r - 0.25, r - 0.25, 1.1, 28, 1, true)), 0x3b4a47, x, g + 0.55, z);
      p.add(keep(new THREE.TorusGeometry(r - 0.12, 0.09, 4, 28).rotateX(Math.PI / 2)), COL.flag, x, g + 1.15, z);
      p.box(3.6, 2.3, 2.6, 0x8c9396, x, g + 1.15, z, 0.1); p.box(3.8, 0.15, 2.8, 0x5d6468, x, g + 2.35, z, 0.1);
      solids.push(...[0, 1, 2, 3].map((k) => ({ x: x + Math.cos((k * Math.PI) / 2) * (r - 0.6), z: z + Math.sin((k * Math.PI) / 2) * (r - 0.6), yaw: (k * Math.PI) / 2 + Math.PI / 2, hx: r * 0.75, hz: 0.6 })));
    }
    // ---- the east quay: the yellow buoy lying down, the leading light on its tripod, the lantern house, two mines
    {
      let g = gy(-6052.5, 1210);
      p.add(keep(new THREE.CapsuleGeometry(0.5, 2.2, 3, 8).rotateZ(Math.PI / 2)), Y, -6052.5, g + 0.55, 1210, 1.45);
      g = gy(-6057, 1247);
      for (let k = 0; k < 3; k++) {
        const a = (k * 2 * Math.PI) / 3, lx = Math.cos(a) * 1.6, lz = Math.sin(a) * 1.6;
        const leg = keep(new THREE.CylinderGeometry(0.1, 0.12, 4.4, 5).rotateZ(Math.atan2(1.6, 4.0)));
        p.add(leg, 0x6b5a45, -6057 + lx * 0.5, g + 2.0, 1247 + lz * 0.5, -a + Math.PI);
      }
      p.add(keep(new THREE.CylinderGeometry(0.12, 0.16, 9.5, 6)), 0x6b5a45, -6057, g + 4.75, 1247);
      p.add(keep(new THREE.CylinderGeometry(0.35, 0.35, 0.7, 8)), R, -6057, g + 9.8, 1247);
      p.add(keep(new THREE.ConeGeometry(0.45, 0.4, 8)), K, -6057, g + 10.35, 1247);
      g = gy(-6053, 1254);
      p.add(keep(new THREE.CylinderGeometry(1.7, 1.75, 1.6, 10)), R, -6053, g + 0.8, 1254);
      p.add(keep(new THREE.CylinderGeometry(1.6, 1.6, 1.5, 10, 1, true)), 0x9cb4bd, -6053, g + 2.35, 1254);
      for (let k = 0; k < 10; k++) { const a = (k / 10) * Math.PI * 2; p.box(0.12, 1.5, 0.12, W, -6053 + Math.cos(a) * 1.6, g + 2.35, 1254 + Math.sin(a) * 1.6); }
      p.add(keep(new THREE.SphereGeometry(1.75, 10, 4, 0, Math.PI * 2, 0, Math.PI / 2)), R, -6053, g + 3.1, 1254);
      p.add(keep(new THREE.CylinderGeometry(0.06, 0.06, 1.0, 5)), K, -6053, g + 5.2, 1254);
      for (const [x, z] of [[-6051, 1261], [-6051, 1267]]) {
        const h = gy(x, z);
        p.add(keep(new THREE.SphereGeometry(0.6, 10, 7)), 0x26292c, x, h + 0.95, z);
        p.add(keep(new THREE.CylinderGeometry(0.25, 0.35, 0.4, 6)), 0x26292c, x, h + 0.2, z);
        for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; p.box(0.08, 0.3, 0.08, 0x26292c, x + Math.cos(a) * 0.6, h + 1.25, z + Math.sin(a) * 0.6); }
        solids.push({ x, z, yaw: 0, hx: 0.6, hz: 0.6 });
      }
      solids.push({ x: -6052.5, z: 1210, yaw: -1.45, hx: 1.6, hz: 0.5 }, { x: -6057, z: 1247, yaw: 0, hx: 1.2, hz: 1.2 }, { x: -6053, z: 1254, yaw: 0, hx: 1.6, hz: 1.6 });
    }
    yield;
    // ---- the buoys
    for (const [x, z, bands, mark] of BUOYS) {
      const g = gy(x, z), H = 4.6;
      p.add(keep(new THREE.CylinderGeometry(0.85, 0.7, 1.1, 10)), bands[0][0], x, g + 0.55, z);
      let y = g + 1.1;
      for (const [hex, f] of bands) {
        const h = (H - 1.1) * f, r0 = 0.62 - ((y - g - 1.1) / (H - 1.1)) * 0.3, r1 = 0.62 - ((y + h - g - 1.1) / (H - 1.1)) * 0.3;
        p.add(keep(new THREE.CylinderGeometry(r1, r0, h, 10)), hex, x, y + h / 2, z);
        y += h;
      }
      const top = g + H, tc = bands[bands.length - 1][0];
      p.add(keep(new THREE.CylinderGeometry(0.05, 0.05, 1.0, 5)), K, x, top + 0.5, z);
      if (mark === 'cones') { p.add(keep(new THREE.ConeGeometry(0.35, 0.45, 8)), K, x, top + 0.75, z); p.add(keep(new THREE.ConeGeometry(0.35, 0.45, 8)), K, x, top + 1.25, z); }
      else if (mark === 'can') p.box(0.55, 0.55, 0.55, tc, x, top + 0.9, z, 0.3);
      else if (mark === 'ball') p.add(keep(new THREE.SphereGeometry(0.3, 8, 6)), tc, x, top + 1.0, z);
      else { p.box(0.7, 0.12, 0.12, tc, x, top + 0.9, z, 0.8); p.box(0.7, 0.12, 0.12, tc, x, top + 0.9, z, -0.8); }
      solids.push({ x, z, yaw: 0, hx: 0.8, hz: 0.8 });
    }
    yield;
    // ---- the playground: the play boat, the rope tower, the spring riders, the vent
    {
      const [[sx, sz], [bx, bz]] = PLAYBOAT, dx = bx - sx, dz = bz - sz, l = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx);
      const at = (u, v) => [sx + (dx / l) * u - (dz / l) * v, sz + (dz / l) * u + (dx / l) * v];
      const g = gy(...at(l / 2, 0));
      const hull = hullGeo({ L: l, B: 3.4, D: 1.7, boot: 0.5, top: 0xf2f1ec, bottom: 0xb8402f, deck: 0xa8834f, stern: 0.85, rake: 0.25 });
      const [cx, cz] = at(l / 2, 0);
      hull.geo.rotateY(yaw).translate(cx, g + 0.15, cz); geos.push(hull.geo);
      const pb = (u0, u1, w, y0, h, hex) => { const [x, z] = at((u0 + u1) / 2, 0); p.box(u1 - u0, h, w, hex, x, g + 0.15 + y0, z, yaw); };
      pb(2.0, 4.6, 2.2, 1.7, 1.7, 0xc9b08a); pb(2.3, 4.3, 2.3, 3.4, 0.15, 0x8f6d43);
      const [wx, wz] = at(4.0, 0); p.box(0.05, 0.6, 1.6, COL.win, wx + 0.0, g + 2.9, wz, yaw);
      for (const [u, hgt, col] of [[6.2, 2.6, Y], [5.6, 1.9, R], [1.2, 2.2, R]]) { const [x, z] = at(u, 0); p.add(keep(new THREE.ConeGeometry(0.35, hgt, 8)), col, x, g + 1.85 + hgt / 2, z); }
      for (let k = 0; k < 6; k++) { const [x, z] = at(0.6 + k * 0.28, -2.0 - k * 0.0); p.box(0.25, 0.08, 0.9, 0x8f6d43, x, g + 0.2 + k * 0.28, z, yaw); }
      solids.push({ x: cx, z: cz, yaw, hx: l / 2 - 0.4, hz: 1.6 });
      const [rx, rz] = ROPES, rg = gy(rx, rz);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.box(0.2, 3.3, 0.2, 0x6b3f22, rx + a * 1.45, rg + 1.65, rz + b * 1.45, 0);
      for (const [a, b, rot] of [[0, -1, 0], [0, 1, 0], [-1, 0, Math.PI / 2], [1, 0, Math.PI / 2]]) p.box(3.1, 0.16, 0.16, 0xe3e6e8, rx + a * 1.45, rg + 3.3, rz + b * 1.45, rot);
      for (let k = 0; k < 5; k++) p.add(keep(new THREE.TorusGeometry(0.42, 0.05, 4, 12).rotateX(Math.PI / 2)), 0x46c23f, rx + (k % 2 ? 0.5 : -0.5), rg + 0.6 + k * 0.55, rz + (k % 2 ? -0.3 : 0.3));
      for (const [x, z] of [[-6169.5, 1268.8], [-6167.6, 1268.2]]) { const h = gy(x, z); p.add(keep(new THREE.SphereGeometry(0.42, 10, 7)), 0x1f3f8f, x, h + 0.55, z); p.add(keep(new THREE.CylinderGeometry(0.1, 0.1, 0.25, 6)), 0x777777, x, h + 0.12, z); }
      const [vx, vz, vr, vh] = VENT, vg = gy(vx, vz);
      p.add(keep(new THREE.CylinderGeometry(vr, vr, vh, 14)), 0x25292d, vx, vg + vh / 2, vz);
      for (let k = 0; k < 14; k++) { const a = (k / 14) * Math.PI * 2; p.box(0.08, vh, 0.08, 0x3a3f44, vx + Math.cos(a) * (vr + 0.02), vg + vh / 2, vz + Math.sin(a) * (vr + 0.02)); }
      solids.push({ x: vx, z: vz, yaw: 0, hx: vr, hz: vr });
    }
    yield;

    // ---- the museum ships on land
    const decals = [];
    for (const sh of YARD) {
      const o = SHIPS[sh.kind], dx = sh.b[0] - sh.s[0], dz = sh.b[1] - sh.s[1], l = Math.hypot(dx, dz), fx = dx / l, fz = dz / l;
      const yaw = Math.atan2(-fz, fx), cx = (sh.s[0] + sh.b[0]) / 2, cz = (sh.s[1] + sh.b[1]) / 2;
      const g = Math.min(gy(sh.s[0], sh.s[1]), gy(sh.b[0], sh.b[1]), gy(cx, cz)), y0 = g + LIFT;
      const H = hullGeo(o);
      H.geo.rotateY(yaw).translate(cx, y0, cz); geos.push(H.geo);
      const at = (u, v) => [cx + fx * u - fz * v, cz + fz * u + fx * v];            // u along to the bow, v across (to the right of the bow)
      const DK = (u) => y0 + H.yd(u / o.L + 0.5);
      // the dressing helpers, in the ship's frame
      const S = {
        sup: o.sup,
        box(u0, u1, w, ya, h, hex) { const u = (u0 + u1) / 2, [x, z] = at(u, 0); p.box(u1 - u0, h, w, hex, x, DK(u) + ya + h / 2, z, yaw); },
        win(u0, u1, w, ya, h) { const u = (u0 + u1) / 2, [x, z] = at(u, 0); p.box(u1 - u0 - 0.6, h, w + 0.06, COL.win, x, DK(u) + ya, z, yaw); const [fx2, fz2] = at(u1 + 0.04, 0); p.box(0.06, h, w - 0.6, COL.win, fx2, DK(u) + ya, fz2, yaw); },
        cyl(u, r, ya, h, hex, w) { const [x, z] = at(u, 0); p.add(keep(new THREE.CylinderGeometry(r, r, h, 12).scale(1, 1, (w / 2) / r)), hex, x, DK(u) + ya + h / 2, z, yaw); },
        gun(u, size, h, aft) {
          const [x, z] = at(u, 0), d = DK(u);
          p.add(keep(new THREE.CylinderGeometry(size * 0.5, size * 0.55, 0.5, 10)), 0x7a8186, x, d + 0.25, z);
          p.box(size, h, size * 0.8, o.sup, x, d + 0.5 + h / 2, z, yaw);
          const [bx, bz] = at(u + (aft ? -1 : 1) * (size * 0.5 + 1.1), 0);
          p.add(keep(new THREE.CylinderGeometry(0.09, 0.11, 2.4, 6).rotateZ(Math.PI / 2 + (aft ? -0.12 : 0.12))), 0x5d6468, bx, d + 0.5 + h * 0.55, bz, yaw);
        },
        mast(u, ya, h, radar) {
          const [x, z] = at(u, 0), d = DK(u) + ya;
          p.add(keep(new THREE.CylinderGeometry(0.08, 0.16, h, 6)), 0xd5d8d8, x, d + h / 2, z);
          p.box(0.12, 0.12, Math.min(o.B * 0.7, 4.2), 0xd5d8d8, x, d + h * 0.72, z, yaw);
          if (radar) { p.box(0.35, 0.18, 2.4, 0x2c3034, x, d + h * 0.55, z, yaw); p.add(keep(new THREE.CylinderGeometry(0.35, 0.35, 0.5, 8)), 0xeeeeea, x, d + h + 0.1, z); }
        },
        boat(u, ya) { for (const v of [-1, 1]) { const [x, z] = at(u, v * (o.B / 2 - 1.1)); p.box(4.2, 0.8, 1.4, 0xe9e6dd, x, DK(u) + ya + 0.4, z, yaw); p.box(4.3, 0.1, 1.5, 0xd36b2a, x, DK(u) + ya + 0.85, z, yaw); } },
        drum(u, v, ya) { const [x, z] = at(u, v); p.add(keep(new THREE.CapsuleGeometry(0.32, 0.9, 2, 8).rotateZ(Math.PI / 2)), 0xf0f0ea, x, DK(u) + ya + 0.35, z, yaw); },
        rails() {
          for (const v of [-1, 1]) for (let k = 0; k < 6; k++) {
            const ua = -o.L / 2 + 0.6 + (k * (o.L - 1.6)) / 6, ub = ua + (o.L - 1.6) / 6, wa = H.hb(ua / o.L + 0.5) - 0.12, wb = H.hb(ub / o.L + 0.5) - 0.12;
            const [x0, z0] = at(ua, v * wa), [x1, z1] = at(ub, v * wb), y = (DK(ua) + DK(ub)) / 2 + 0.95;
            const len = Math.hypot(x1 - x0, z1 - z0);
            p.box(len, 0.05, 0.05, 0xd9dcdc, (x0 + x1) / 2, y, (z0 + z1) / 2, Math.atan2(-(z1 - z0), x1 - x0));
            p.box(0.04, 0.95, 0.04, 0xd9dcdc, x0, y - 0.47, z0, 0);
          }
        },
        gantry(u, w, h, hex) { for (const v of [-1, 1]) { const [x, z] = at(u, v * w / 2); p.box(0.3, h, 0.3, hex, x, DK(u) + h / 2, z, yaw); } const [x, z] = at(u, 0); p.box(0.35, 0.35, w + 0.3, hex, x, DK(u) + h, z, yaw); },
        boom(u, ya, du, dy) { const [x0, z0] = at(u, 0), [x1, z1] = at(u + du, 0), y0b = DK(u) + ya, y1b = DK(u) + ya + dy, len = Math.hypot(du, dy); p.add(keep(new THREE.CylinderGeometry(0.07, 0.09, len, 5).rotateZ(Math.atan2(du, dy) * -1)), 0xeeeeea, (x0 + x1) / 2, (y0b + y1b) / 2, (z0 + z1) / 2, yaw); },
      };
      o.dress(S);
      // the cradle: blocks under the keel and props at the bilges
      for (const u of [-o.L * 0.32, -o.L * 0.05, o.L * 0.22]) {
        const [x, z] = at(u, 0), gg = gy(x, z);
        p.box(1.3, y0 - gg + 0.05, 1.0, 0x3b3530, x, (y0 + gg) / 2, z, yaw);
        for (const v of [-1, 1]) { const [px, pz] = at(u, v * o.B * 0.36); p.box(0.25, y0 - gg + 0.6, 0.25, 0x4d4640, px, gg + (y0 - gg + 0.6) / 2, pz, yaw); }
      }
      // what stops a car: the hull in two pieces, the narrow bow apart
      const D = H.yd(0.5) + LIFT;
      { const [x, z] = at(-o.L * 0.12, 0); solids.push({ x, z, yaw, hx: o.L * 0.38, hz: o.B / 2 - 0.2, tall: D }); }
      { const [x, z] = at(o.L * 0.36, 0); solids.push({ x, z, yaw, hx: o.L * 0.13, hz: o.B * 0.3, tall: D }); }
      if (sh.kind === 'pv105') {
        // the blue stripes and the number on each side, laid on the hull in four strips
        for (const side of [1, -1]) {
          const ua = o.L * 0.08, ub = o.L * 0.45, ya = o.boot + 0.35, yb = o.D - 0.1, n = 6, m = 4, pos = [], uv = [];
          for (let k = 0; k <= n; k++) {
            const u = ua + ((ub - ua) * k) / n, uu = u / o.L + 0.5;
            for (let j = 0; j <= m; j++) {
              const yy = ya + ((yb - ya) * j) / m, [x, z] = at(u, side * (H.wAt(uu, yy) + 0.05));
              pos.push(x, y0 + yy, z); uv.push(side > 0 ? k / n : 1 - k / n, j / m);
            }
          }
          const idx = [];
          for (let k = 0; k < n; k++) for (let j = 0; j < m; j++) { const a = k * (m + 1) + j, b = a + m + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
          const geo = new THREE.BufferGeometry();
          geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
          geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
          geo.setIndex(idx); geo.computeVertexNormals();
          decals.push({ geo, flip: side < 0 });
        }
        // the rusty pontoon beside it (on its port side, as in Martin's photo of 2024)
        const [tx, tz] = at(-2, -(o.B / 2 + 1.7)), tg = gy(tx, tz);
        p.add(keep(new THREE.CapsuleGeometry(0.95, 14.5, 3, 12).rotateZ(Math.PI / 2)), 0x9a4b3c, tx, tg + 1.25, tz, yaw);
        for (const du of [-5, -1, 3, 6]) { const [x, z] = at(-2 + du, -(o.B / 2 + 1.7)); p.box(0.12, 1.0, 0.12, 0xd9a64a, x, tg + 2.6, z, yaw); }
        { const [x, z] = at(-2, -(o.B / 2 + 1.7)); p.box(9, 0.08, 0.08, 0xd9a64a, x, tg + 3.05, z, yaw); }
        for (const du of [-7, 0, 6]) { const [x, z] = at(-2 + du, -(o.B / 2 + 1.7)); p.box(0.6, 0.4, 1.4, 0x3b3530, x, tg + 0.2, z, yaw); }
        solids.push({ x: tx, z: tz, yaw, hx: 8.4, hz: 0.95, tall: 2.2 });
      }
      yield;
    }
    let dm = null;
    if (decals.length) {
      const dtex = [false, true].map((flip) => canvasTex(256, 64, (cv) => paint105(cv, flip), false, false));
      const mats = dtex.map((t) => new THREE.MeshLambertMaterial({ map: t, alphaTest: 0.5, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      dm = decals.map((d) => { const m = new THREE.Mesh(d.geo, mats[d.flip ? 1 : 0]); m.matrixAutoUpdate = false; return m; });
      yield 'frame';
      jobs.upload(dtex[0]);
      yield 'frame';
      jobs.upload(dtex[1]);
      yield;
    }

    // ---- Suur Tõll
    const wl = world.waterLevelAt ? world.waterLevelAt(SC[0], SC[1]) : 0;
    const at = (u, v) => [SC[0] + SU[0] * u + SV[0] * v, SC[1] + SU[1] * u + SV[1] * v];
    const YAW = Math.atan2(-SU[1], SU[0]);
    const FREE = 5.0, DECK = wl + FREE;
    {
      const shape = (k) => { const sh = new THREE.Shape(); SHIP.forEach(([x, z], i) => { const u = (x - SC[0]) * k, w = (z - SC[1]) * k; sh[i ? 'lineTo' : 'moveTo'](u, -w); }); return sh; };
      const hull = (k, y0, h) => keep(new THREE.ExtrudeGeometry(shape(k), { depth: h, bevelEnabled: false, curveSegments: 1 }).rotateX(-Math.PI / 2).translate(0, y0, 0));
      p.add(hull(1.0, wl - 1.0, FREE + 1.0), COL.hull, SC[0], 0, SC[1]);
      p.add(hull(1.012, wl - 1.0, 1.5), COL.boot, SC[0], 0, SC[1]);
      p.add(hull(0.97, DECK, 0.06), COL.deck, SC[0], 0, SC[1]);
      p.add(hull(1.004, DECK - 0.25, 0.25), COL.white2, SC[0], 0, SC[1]);           // (the sheer strake, pale)
    }
    const box = (u0, u1, w, y0, h, hex) => { const [x, z] = at((u0 + u1) / 2, 0); p.box(u1 - u0, h, w, hex, x, y0 + h / 2, z, YAW); };
    box(-19, 15, 12, DECK, 2.6, COL.white);                                  // the deck house
    box(-13, 8, 9.5, DECK + 2.6, 2.4, COL.white);                            // the boat deck's house
    box(6, 12, 14, DECK + 5.0, 2.6, COL.white);                              // the bridge, across the ship
    { const [x, z] = at(12.03, 0); p.box(0.06, 0.9, 13.4, COL.win, x, DECK + 6.5, z, YAW); }
    for (const [u0, u1] of [[-19, 15], [-13, 8]]) for (const v of [-1, 1]) {   // windows along the houses
      const w = u0 === -19 ? 6.02 : 4.77, [x, z] = at((u0 + u1) / 2, v * w);
      p.box(u1 - u0 - 2, 0.7, 0.05, COL.win, x, DECK + (u0 === -19 ? 1.5 : 3.9), z, YAW);
    }
    for (const u of [-7, 1.5]) {                                             // the funnels
      const [x, z] = at(u, 0), base = DECK + 5.0;
      const f = keep(new THREE.CylinderGeometry(1.6, 1.7, 6.2, 14).scale(1.35, 1, 1));
      p.add(f, COL.funnel, x, base + 3.1, z, YAW);
      p.add(keep(new THREE.CylinderGeometry(1.62, 1.62, 1.2, 14).scale(1.35, 1, 1)), COL.black, x, base + 6.8, z, YAW);
    }
    for (const [u, h] of [[-27, 17], [18, 21], [-17.5, 12]]) {               // the masts
      const [x, z] = at(u, 0);
      p.add(keep(new THREE.CylinderGeometry(0.16, 0.28, h, 6)), COL.mast, x, DECK + h / 2, z);
    }
    for (const u of [-15, -3]) for (const v of [-1, 1]) {                    // lifeboats on the boat deck's edge
      const [x, z] = at(u, v * 5.3);
      p.box(6.5, 1.0, 1.9, COL.white, x, DECK + 3.4, z, YAW);
      p.box(6.6, 0.12, 2.0, COL.boot, x, DECK + 3.95, z, YAW);
    }
    yield 'frame';

    const mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    const m = p.mesh(mat);
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    yield;
    // the hulls (each its own two colours) as one more mesh of the same kind
    const hulls = geos.filter((g) => g.attributes.color);
    if (hulls.length) {
      const hg = mergeGeometries(hulls);
      const hm = new THREE.Mesh(hg, mat);
      hm.castShadow = shadows; hm.receiveShadow = true; hm.matrixAutoUpdate = false; group.add(hm);
    }
    if (dm) for (const d of dm) group.add(d);
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: THREE.DoubleSide }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); }
    for (const g of geos) g.dispose();
    yield;

    yield* paving(world, group);
    yield;
    // the ship is solid: its hull in three parts along it, the deck as its top
    for (const u of [-24, 0, 24]) { const [x, z] = at(u, 0); solids.push({ x, z, yaw: YAW, hx: u ? 11 : 13, hz: u ? 6.5 : 8.2, tall: DECK - world.heightAt(x, z) }); }
    // the entrance block's foot
    solids.push({ x: XM, z: ZN - 0.65, yaw: 0, hx: (TOWERS[1][0] - TOWERS[0][1]) / 2, hz: 0.65 });
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !UNDER.every(([x, z]) => world.ready(x, z))) return;
      built = true;
      jobs.add(build, 'lennusadam');
    },
  };
}
