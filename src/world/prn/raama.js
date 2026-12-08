// The Tallinna mnt / Rääma / J. V. Jannseni junction north of Kesklinna sild and the houses round it (Martin, 8 Dec 2026,
// kaardista: "the main big junction and its buildings that follow"), from his Street View shots of May and Sept 2023 and
// the Land Board's 10 cm orthophoto (measured, never pasted):
//   - Tallinna mnt 4 on the south-west corner: white, a dark-framed window and an orange panel beside it, the stair's glass
//     strip in the gable over the door;
//   - Tallinna mnt 3 on the south-east corner: beige, dark brown frames, the stairs' tall windows in maroon strips;
//   - Jannseni 2a, the ZOO pet and fishing shop: a black glass front two storeys high with LEMMIKLOOMAD, the green ZOO
//     disc and KALASTUS in green, a brick pier at its end, brick walls with white doors and windows round the rest;
//   - Jannseni 3/1, Rimi mini: red, the upper storey behind red slats, its sign with the hours, shop windows under a red
//     canopy, pale brick behind; the tall red Rimi pylon by the crossing and the five parcel lockers along its front;
//   - Tallinna mnt 11 on the north-east corner: the two-storey green board house with the posters on its end and a shop
//     in its side;
//   - Tallinna mnt 1 and 2 by the bridge: pale yellow and white with pale green bands;
//   - Jannseni 7a west of Rimi: white, three grey bands up its front with ERAKOOL over them, Ülejõe Apteek under a canopy;
//   - Jannseni 9 on the Uus-Sauga corner: green boards, brown frames with white sashes, red diamonds under the first
//     floor's windows, the red metal roof's skirt and the mansard storey above it;
//   - the four signal masts with their arms over the approaches, the lane signs on them; the concrete flower bowls on
//     the medians of Tallinna mnt north and of Jannseni; the Neste pylon moved to where it stands (public/data/prn/fuel.json).
// Fronts through skinHouses (a wall at a time in the work queue), parts in one plain-colour mesh, the pylon's face one
// small picture; all built when the car comes within 450 m. Window counts are fitted to each wall (guessed).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

const AT = [2650, 1350], NEAR = 450;
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const BROWN = '#4b3b33', GLASS = '#56677a', DGLASS = '#2b3138';

export function raamaWalls(walls) {
  addHouseColours(walls, '5_3', 2400, 1120, [
    ...[1362, 1386].map((z) => ({ base: 444, x: 2639, z, wall: 0xf0efea, roof: 0x7b6a62, reach: 16, plain: true })),
    ...[1356, 1376].map((z) => ({ base: 464, x: 2691, z, wall: 0xd8c8a4, roof: 0x7b6a62, reach: 16, plain: true })),
    { base: 547, x: 2609, z: 1372, wall: 0xb87562, roof: 0x8d9095, reach: 16, plain: true },
    ...[1304, 1325].map((z) => ({ base: 569, x: 2580, z, wall: 0xc8443f, roof: 0x8d9095, reach: 16, plain: true })),
    ...[1298, 1316].map((z) => ({ base: 522, x: 2678, z, wall: 0x8cba7a, roof: 0x9aa6ad, reach: 14, plain: true })),
    ...[1415, 1445].map((z) => ({ base: 357, x: 2702, z, wall: 0xe8deb0, roof: 0x8a8d92, reach: 18, plain: true })),
    ...[1420, 1452].map((z) => ({ base: 307, x: 2648, z, wall: 0xeeeee8, roof: 0x8a8d92, reach: 18, plain: true })),
    ...[1315, 1338].map((z) => ({ base: 510, x: 2499, z, wall: 0xefefea, roof: 0x8d9095, reach: 16, plain: true })),
    { base: 562, x: 2432, z: 1361, wall: 0x92aa62, roof: 0xb0554c, reach: 16, plain: true },
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const edges = (P, W, top, trim, plinth = '#8f8d88') => { P.r(0, top - 0.3, W.len, top, trim); P.r(0, P.y0, W.len, 0.5, plinth); };
const gable = (W) => W.len < 15;

// window rows fitted to the storeys between from and the eaves
function rows(W, from, st = 2.85) {
  const top = W.eaves, nf = Math.max(1, Math.min(6, Math.round((top - from - 0.4) / st)));
  const sh = (top - from - 0.4) / nf;
  return Array.from({ length: nf }, (_, k) => from + k * sh + 0.85);
}

function tallinna4(P, W) {                       // white, dark frames, an orange panel beside every other window
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#f0efea');
  P.weather(0, P.y0, len, P.y1, 0.12, 444);
  const ys = rows(W, 0.6), m = n(len, 3.1), stair = gable(W) ? Math.floor(m / 2) : -1;
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (k === stair) {                           // the stair's glass strip over the door
      P.r(x - 0.75, 1.0, x + 0.75, top - 0.6, '#8b9096');
      for (let y = 3.0; y < top - 0.8; y += 1.45) P.win(x - 0.6, y, x + 0.6, y + 1.3, { frame: '#8b9096', glass: GLASS, bars: 1, sill: 0 });
      P.door(x - 0.65, x + 0.65, 2.2, '#5a4a40', { frame: '#8b9096', panels: 1, light: 0.4 });
      P.r(x - 1.1, 2.35, x + 1.1, 2.55, '#b9b7b1');
      continue;
    }
    for (const y of ys) {
      const left = (k + (gable(W) ? 0 : 1)) % 2 === 0;
      if (left) P.r(x - 1.35, y - 0.1, x - 0.3, y + 1.45, '#e7ad66');
      else P.r(x + 0.3, y - 0.1, x + 1.35, y + 1.45, '#e7ad66');
      P.win(left ? x - 0.25 : x - 0.95, y, left ? x + 0.95 : x + 0.25, y + 1.35, { frame: '#5b4f47', glass: GLASS, bars: 1, fw: 0.08, sill: 0.06, sc: '#d9d8d2' });
    }
  }
  edges(P, W, top, '#e6e5df');
}
function tallinna3(P, W) {                       // beige, brown frames, the stairs in maroon strips
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#d8c8a4');
  P.weather(0, P.y0, len, P.y1, 0.14, 464);
  const ys = rows(W, 0.6), m = n(len, 3.0), stairs = gable(W) ? [] : [Math.round(m * 0.28), Math.round(m * 0.72)];
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (stairs.includes(k)) {
      P.r(x - 0.9, 0.5, x + 0.9, top - 0.4, '#8c6868');
      for (let y = 2.9; y < top - 0.8; y += 2.8) P.win(x - 0.45, y, x + 0.45, y + 2.1, { frame: '#3f3430', glass: DGLASS, bars: 0, rails: 2, sill: 0 });
      P.door(x - 0.6, x + 0.6, 2.2, '#4b3b33', { frame: '#3f3430', panels: 1, light: 0.4 });
      P.r(x - 1.2, 2.4, x + 1.2, 2.6, '#6f6a66');
      continue;
    }
    for (const y of ys) P.win(x - 0.7, y, x + 0.7, y + 1.4, { frame: BROWN, glass: GLASS, bars: 1, fw: 0.09, sill: 0.06, sc: '#efe6cf' });
  }
  edges(P, W, top, '#e6dcc0');
}
function zoo(P, W) {                             // the pet shop: a black glass front to Jannseni, brick round the rest
  const len = W.len, top = Math.min(P.y1, W.eaves), brick = [184, 104, 80];
  if (W.nz < -0.6 && len > 12) {
    P.brick(0, P.y0, 2.6, P.y1, brick, 547);
    P.r(2.6, P.y0, len, P.y1, '#2a3036');
    P.grad(2.7, 0.2, len - 0.1, top - 0.4, '#5d6d7c', '#262c33');
    for (let x = 2.6; x < len; x += 1.9) P.r(x, 0, x + 0.07, top, '#16191c');
    for (const y of [0.15, 3.0, 3.55, top - 0.35]) P.r(2.6, y, len, y + 0.09, '#16191c');
    const mid = 2.6 + (len - 2.6) * 0.5;
    P.text('LEMMIKLOOMAD', 2.6 + (mid - 2.6) * 0.5 - 0.6, 3.3, 0.62, '#8fcf5e', '800 %px Arial, sans-serif');
    P.arc(mid, 3.3, 0.62, '#8fcf5e'); P.arc(mid, 3.3, 0.5, '#6ea64a');
    P.text('ZOO', mid, 3.32, 0.42, '#eef5e6', '900 %px Arial, sans-serif');
    P.text('KALASTUS', mid + (len - mid) * 0.5 + 0.3, 3.3, 0.62, '#8fcf5e', '800 %px Arial, sans-serif');
    for (const x of [mid - 4.4, mid + 3.6]) P.door(x, x + 1.6, 2.4, '#3a4047', { frame: '#16191c', panels: 0, light: 0, glass: '#4a5866' });
    return;
  }
  P.brick(0, P.y0, len, P.y1, brick, 548);
  P.weather(0, P.y0, len, P.y1, 0.2, 547);
  if (top > 6) for (let k = 0, m = n(len, 2.6); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.55, top - 3.0, x + 0.55, top - 1.5, { frame: '#f3f1ec', glass: GLASS, bars: 1, sill: 0.05, sc: '#e4ded6' }); }
  if (len > 6) { P.door(1.2, 2.2, 2.1, '#f1efea', { frame: '#e2ded8', panels: 2, light: 0 }); P.door(len * 0.45, len * 0.45 + 1.0, 2.1, '#f1efea', { frame: '#e2ded8', panels: 2, light: 0 }); }
  P.r(0, top - 0.25, len, top, '#9c6a5c');
}
function rimi(P, W) {                            // Rimi mini: red, the slatted upper storey, the sign, shop windows
  const len = W.len, top = Math.min(P.y1, W.eaves), red = '#c63d3c', front = W.nz > 0.5 || W.nx > 0.6;
  if (!front) {                                  // the back and the west end: pale sand-lime brick
    P.brick(0, P.y0, len, P.y1, [214, 210, 200], 569);
    P.r(0, top - 0.3, len, top, '#b9b4aa');
    return;
  }
  P.r(0, P.y0, len, P.y1, red);
  for (let y = 3.9; y < top - 0.3; y += 0.3) P.r(0, y, len, y + 0.13, '#9e2b2d');      // the slats
  P.r(0, 3.25, len, 3.7, '#d24a45');                       // the canopy's edge
  for (let k = 0, m = n(len, 3.2); k < m; k++) {
    const a = (k * len) / m + 0.25, b = ((k + 1) * len) / m - 0.25;
    if (b - a < 1) continue;
    if (k === m - 2 && W.nz > 0.5) { P.door(a + 0.3, b - 0.3, 2.4, '#3f4a55', { frame: '#7a2a2a', panels: 0, light: 0, glass: '#4b5a68' }); continue; }
    P.r(a, 0.35, b, 3.05, '#3d3a3c');
    P.grad(a + 0.08, 0.45, b - 0.08, 2.95, '#8e98a2', '#4a525a');
    if ((k + 1) % 3 === 0) { P.arc((a + b) / 2, 1.6, 0.6, '#d86a4f'); P.arc((a + b) / 2 + 0.5, 1.2, 0.35, '#e8a05a'); }   // the fruit pictures on the glass
  }
  if (top > 5.5) {                               // the sign with the hours
    const sx = W.nz > 0.5 ? len - 4.5 : 2.5;
    P.r(sx - 2.1, 4.2, sx + 2.1, Math.min(top - 0.3, 7.4), '#c63d3c');
    P.r(sx - 2.1, 4.2, sx + 2.1, 4.3, '#f2d6d2');
    P.text('Rimi', sx - 0.2, 6.3, 0.95, '#ffffff', 'italic 900 %px Arial, sans-serif');
    P.arc(sx + 1.45, 6.5, 0.3, '#3f63b0', -Math.PI / 2, Math.PI / 2);
    P.text('MINI', sx, 5.45, 0.32, '#ffffff', '800 %px Arial, sans-serif');
    P.text('7.30-22', sx, 4.75, 0.55, '#ffffff', '800 %px Arial, sans-serif');
  }
  P.r(0, P.y0, len, 0.3, '#7a2a2a');
}
function greenHouse(P, W) {                      // Tallinna mnt 11: green boards, white frames, posters on its end
  const len = W.len, top = Math.min(P.y1, W.eaves), green = [140, 186, 122];
  P.boards(0, P.y0, len, P.y1, green, 0.16, false);
  P.r(0, P.y0, len, 0.45, '#8a8a84');
  P.r(0, 0, 0.16, top, '#f4f3ee'); P.r(len - 0.16, 0, len, top, '#f4f3ee');
  P.r(0, top - 0.3, len, top, '#f4f3ee');
  const ends = W.nz > 0.5 && len < 20;           // the end facing the junction: the posters
  if (ends) {
    const ads = [['#2c2a2e', 'MYMOON', '#e8e2d8'], ['#f0d36a', 'SUSHI', '#8a3b2a'], ['#d6493f', 'PIZZA', '#fff4e4'], ['#f4f2ec', 'JANNSENI 36B', '#3c5a8c']];
    for (let k = 0; k < ads.length; k++) {
      const a = 1.0 + k * ((len - 2) / ads.length), b = a + (len - 2) / ads.length - 0.4, [bg, t, fg] = ads[k];
      P.r(a, 0.8, b, 3.0, '#3f3b38'); P.r(a + 0.08, 0.88, b - 0.08, 2.92, bg); P.text(t, (a + b) / 2, 1.9, Math.min(0.5, (b - a) / t.length * 1.5), fg, '800 %px Arial, sans-serif');
    }
    P.r(len * 0.35, 3.6, len * 0.95, 5.3, '#2c2a2e'); P.text('SÕIDUKITE ROOSTETÕRJE', len * 0.65, 4.7, 0.32, '#f2efe6', '800 %px Arial, sans-serif'); P.r(len * 0.36, 3.7, len * 0.94, 4.05, '#f0c430');
  }
  for (let k = 0, m = n(len, 2.6); k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (!ends) P.win(x - 0.6, 0.9, x + 0.6, 2.5, { frame: '#f4f3ee', glass: GLASS, T: true, surround: 0.1, sc: '#f4f3ee', sill: 0.06 });
    if (top > 4.5) P.win(x - 0.55, top - 2.4, x + 0.55, top - 0.9, { frame: '#f4f3ee', glass: GLASS, T: true, surround: 0.1, sc: '#f4f3ee', sill: 0.06 });
  }
  if (!ends && len > 10 && W.nx < -0.5) P.door(len * 0.5 - 0.6, len * 0.5 + 0.6, 2.3, '#5a4a3c', { frame: '#f4f3ee', panels: 1, light: 0.5 });
}
function flats(wall, band) {                     // Tallinna mnt 1 and 2: four storeys, white frames, bands
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves);
    P.r(0, P.y0, len, P.y1, wall);
    P.weather(0, P.y0, len, P.y1, 0.12, Math.round(W.mid[1]));
    const ys = rows(W, 0.6), m = n(len, 2.9), stairs = gable(W) ? [] : [Math.round(m * 0.3), Math.round(m * 0.7)];
    for (const y of ys) if (band) P.r(0, y - 0.5, len, y - 0.1, band);
    for (let k = 0; k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      if (stairs.includes(k) && W.nx < 0) { for (let y = 2.8; y < top - 0.8; y += 2.8) P.win(x - 0.45, y, x + 0.45, y + 1.0, { frame: '#f6f5f0', glass: GLASS, bars: 0, sill: 0 }); P.door(x - 0.6, x + 0.6, 2.2, '#6a5848', { frame: '#f6f5f0', panels: 2, light: 0.35 }); continue; }
      for (const y of ys) P.win(x - 0.75, y, x + 0.75, y + 1.4, { frame: '#f6f5f0', glass: GLASS, bars: 1, fw: 0.08, sill: 0.06, sc: '#e9e7e0' });
    }
    edges(P, W, top, '#f1efe8');
  };
}

// ------------------------------------------------------------------------------------------------ parts
// the Rimi pylon's face: 1.3 m by 6.4 m
let pyl = null;
function pylonTex() {
  if (pyl) return pyl;
  const k = paintScale(), W = Math.round(64 * k * 2), H = W * 5, c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d');
  g.fillStyle = '#c63d3c'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#d65a55'; g.fillRect(0, 0, W * 0.08, H); g.fillRect(W * 0.92, 0, W * 0.08, H);
  g.save(); g.translate(W * 0.56, H * 0.62); g.rotate(-Math.PI / 2);
  g.fillStyle = '#ffffff'; g.font = `italic 900 ${Math.round(W * 0.62)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('Rimi', 0, 0); g.restore();
  g.fillStyle = '#3f63b0'; g.beginPath(); g.ellipse(W * 0.5, H * 0.17, W * 0.3, W * 0.17, -0.25, Math.PI, Math.PI * 2); g.fill();
  g.fillStyle = '#f3f3f3'; g.beginPath(); g.ellipse(W * 0.5, H * 0.2, W * 0.26, W * 0.1, -0.25, Math.PI, Math.PI * 2); g.fill();
  pyl = new THREE.CanvasTexture(c);
  pyl.colorSpace = THREE.SRGBColorSpace;
  return pyl;
}

// the signal masts: foot of the pole, the arm's bearing (unit x, z) and length, its signals' places along it (m)
const MASTS = [
  { at: [2682.0, 1361.0], dir: [-0.99, -0.15], L: 11.5, heads: [4.5, 8.0, 11.0], signs: [6.2, 9.6] },      // Tallinna mnt from the bridge
  { at: [2645.5, 1320.0], dir: [0.99, 0.15], L: 10.5, heads: [5.0, 8.0, 10.2], signs: [6.5, 9.1] },       // Tallinna mnt from the north
  { at: [2632.5, 1352.5], dir: [-0.17, -0.985], L: 10.0, heads: [4.2, 7.2, 9.7], signs: [5.7] },          // Jannseni from the west
  { at: [2686.5, 1327.0], dir: [0.15, 0.99], L: 10.0, heads: [4.2, 7.0, 9.7], signs: [5.6, 8.4] },       // Rääma from the east
];
// the concrete flower bowls on the medians
const BOWLS = [
  ...Array.from({ length: 7 }, (_, k) => [2656.7 + k * 0.35, 1298.2 + k * 3.0]),
  ...[[2624.5, 1344.8], [2627.4, 1344.5], [2630.3, 1344.2], [2633.2, 1343.9]],
];
// the parcel lockers along Rimi's front: Omniva, DPD, Unisend, DHL, UPS (OSM), a little out from the wall
const LOCKERS = [[2588.2, 1332.1, 0xe7935a], [2583.6, 1332.7, 0xcf6d6a], [2580.6, 1333.2, 0xe2cf6a], [2576.9, 1334.1, 0x9b8576], [2573.8, 1334.8, 0xd7625a]];
const RIMI_PYLON = [2600.6, 1337.2], RIMI_YAW = -0.38;

function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z), GALV = 0xa9adb5, HEAD = 0x2f3236;
  for (const s of MASTS) {
    const [x, z] = s.at, g = h(x, z), [dx, dz] = s.dir, top = g + 6.3;
    K.post(x, z, g - 0.2, g + 6.9, 0.17, GALV, 8, 0.12);
    K.bar([x, top, z], [x + dx * s.L, top, z + dz * s.L], 0.14, GALV);
    K.bar([x, top + 0.6, z], [x + dx * s.L * 0.4, top, z + dz * s.L * 0.4], 0.07, GALV);
    const yaw = Math.atan2(-dz, dx);
    for (const t of s.heads) {
      const hx = x + dx * t, hz = z + dz * t;
      K.box(hx, hz, top - 1.05, top - 0.05, 0.36, 0.28, yaw, HEAD);
      K.box(hx, hz, top - 1.15, top + 0.05, 0.62, 0.06, yaw, 0x1d1f22);                    // the backboard
    }
    for (const t of s.signs) K.box(x + dx * t, z + dz * t, top + 0.12, top + 0.62, 1.3, 0.05, yaw, 0x5a7cbc, 0xe9ecf2);
    // the walkers' signal on the pole
    K.box(x, z, g + 2.1, g + 2.75, 0.24, 0.24, yaw + Math.PI / 2, HEAD);
  }
  yield;
  for (const [x, z] of BOWLS) {
    const g = h(x, z) + 0.12;
    K.post(x, z, g, g + 0.18, 0.42, 0xa9a7a2, 12, 0.52);
    K.post(x, z, g + 0.18, g + 0.62, 0.52, 0xbdbbb6, 12, 0.6);
    K.flat(Array.from({ length: 12 }, (_, i) => [x + Math.cos((i / 12) * Math.PI * 2) * 0.5, z + Math.sin((i / 12) * Math.PI * 2) * 0.5]), g + 0.57, 0x6a5a4c);
  }
  world.addSolids(BOWLS.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.55, hz: 0.55 })));
  yield;
  // the parcel lockers: 1.9 m high, 0.6 deep, along the wall (its outward side is south)
  const ux = 0.987, uz = -0.16, nx = 0.16, nz = 0.987, ly = Math.atan2(-uz, ux);
  for (const [x0, z0, c] of LOCKERS) {
    const x = x0 + nx * 0.55, z = z0 + nz * 0.55, g = h(x, z);
    K.box(x, z, g, g + 1.95, 2.6, 0.6, ly, c, 0x8c8a86);
    for (let k = 1; k < 5; k++) K.box(x + nx * 0.31, z + nz * 0.31, g + 0.2, g + 1.8, 0.02 + 0, 0.01, ly, 0x5a5652);
  }
  // the Rimi pylon: a red slab on a grey foot, its face a picture on both sides
  const [px, pz] = RIMI_PYLON, pg = h(px, pz);
  K.box(px, pz, pg - 0.2, pg + 0.5, 1.6, 0.75, RIMI_YAW, 0x9c9a96);
  K.box(px, pz, pg + 0.5, pg + 7.0, 1.3, 0.5, RIMI_YAW, 0xb8383a, 0xc84a48);
  const m = K.mesh(shadows);
  if (m) { m.userData.within = 600; group.add(m); }
  world.addSolids([{ x: px, z: pz, yaw: RIMI_YAW, hx: 0.8, hz: 0.38 }]);
  yield 'frame';
  const fx = Math.cos(RIMI_YAW), fz = -Math.sin(RIMI_YAW), ox = -fz * 0.26, oz = fx * 0.26;
  const pos = [], uv = [];
  for (const s of [1, -1]) {
    const cx = px + ox * s, cz = pz + oz * s, a = [cx - fx * 0.65, cz - fz * 0.65], b = [cx + fx * 0.65, cz + fz * 0.65];
    pos.push(a[0], pg + 0.55, a[1], b[0], pg + 0.55, b[1], b[0], pg + 6.95, b[1], a[0], pg + 0.55, a[1], b[0], pg + 6.95, b[1], a[0], pg + 6.95, a[1]);
    const [u0, u1] = s > 0 ? [0, 1] : [1, 0];
    uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  const face = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: pylonTex(), side: THREE.DoubleSide }));
  face.matrixAutoUpdate = false; face.userData.within = 600;
  group.add(face);
}

const wallsAll = (only) => [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only }];
function office(P, W) {                          // Jannseni 7a: white, the three grey bands up the front, the pharmacy under a canopy
  const len = W.len, top = P.y1, white = '#f1f1ec', grey = '#7d7f7b', glass = '#6f8783';
  P.r(0, P.y0, len, P.y1, white);
  P.r(0, P.y0, len, 0.35, '#9a9a94');
  P.r(0, top - 0.25, len, top, '#dcdcd6');
  const front = W.nz > 0.6 && len > 9;
  if (front) {
    for (let k = 0; k < 3; k++) {
      const x = len * (0.2 + k * 0.29), a = x - 0.8, b = x + 0.8;
      P.r(a, 3.6, b, top - 3.2, grey);
      P.win(a, top - 3.2, b, top - 1.5, { frame: '#d9dcdc', glass: GLASS, bars: 1, rails: 1, fw: 0.06 });
      P.r(a, top - 1.45, b, top - 1.15, '#3b5f9a'); P.text('ERAKOOL', x, top - 1.3, 0.18, '#f2f2ee', '800 %px Arial, sans-serif');
      P.win(a, 0.55, b, 3.0, { frame: '#3e6a66', glass, bars: 1, fw: 0.06 });
    }
    P.r(len * 0.12, 3.1, len * 0.92, 3.3, '#5f6466');                 // the canopy's edge
    P.text('ÜLEJÕE APTEEK', len * 0.27, 0.72, 0.16, '#2f6a62', '800 %px Arial, sans-serif');
    P.text('ÜLEJÕE APTEEK', len * 0.56, 0.72, 0.16, '#2f6a62', '800 %px Arial, sans-serif');
    P.arc(len * 0.29, 1.95, 0.3, '#d85c58'); P.r(len * 0.29 - 0.17, 1.9, len * 0.29 + 0.17, 2.0, '#fff'); P.r(len * 0.29 - 0.05, 1.78, len * 0.29 + 0.05, 2.12, '#fff');
    P.door(len * 0.86 - 0.7, len * 0.86 + 0.7, 2.6, '#3e6a66', { frame: '#3e6a66', panels: 0, light: 0, glass });
    return;
  }
  const storeys = Math.max(1, Math.round((top - 0.6) / 3.6)), sh = (top - 0.6) / storeys;
  const pitch = len > 20 ? 2.3 : 2.8;
  for (let f = 0; f < storeys; f++) {
    const ya = 0.6 + f * sh + 0.5, yb = ya + sh - 1.1;
    for (let k = 0, m = n(len, pitch); k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      P.win(x - 0.35, ya, x + 0.35, yb, { frame: '#e3e5e2', glass: GLASS, bars: 0, rails: 1, fw: 0.05, surround: 0.06, sc: '#c9cbc6' });
    }
  }
}

function woodHouse(P, W) {                       // Jannseni 9: green boards, brown frames with white sashes, red diamonds, the mansard
  const len = W.len, green = [146, 170, 98], frame = { frame: '#f4f1ea', glass: '#55606a', bars: 1, rails: 1, surround: 0.12, sc: '#6b4636', sill: 0.07, fw: 0.06 };
  P.boards(0, P.y0, len, P.y1, green, 0.15, false);
  P.weather(0, P.y0, len, P.y1, 0.1, 562);
  if (P.y0 > 6) {                                // a dormer or the mansard's upper walls: one or two windows
    for (let k = 0, m = Math.max(1, Math.floor(len / 2.6)); k < m && len > 1.8; k++) {
      const x = ((k + 0.5) * len) / m;
      P.win(x - 0.5, P.y0 + 0.5, x + 0.5, Math.min(P.y1 - 0.3, P.y0 + 1.9), frame);
    }
    return;
  }
  const top = P.y1, end = len < 14;
  P.r(0, P.y0, len, 0.55, '#6f6a5e');            // the plinth
  P.r(0, 0, 0.14, top, '#6b4636'); P.r(len - 0.14, 0, len, top, '#6b4636');      // corner boards, the gutters' brown
  const m = end ? n(len, 3.4) : n(len, 3.9);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m, wd = end ? 0.5 : 0.62;
    P.win(x - wd, 1.05, x + wd, 2.6, frame);                    // ground floor
    P.win(x - wd + 0.08, 4.0, x + wd - 0.08, 5.55, frame);      // first floor
    P.r(x - 0.55, 3.35, x + 0.55, 3.85, '#7a5a3e');             // the carved board under it with its two red diamonds
    for (const dx of [-0.22, 0.22]) P.poly([[x + dx, 3.4], [x + dx + 0.16, 3.6], [x + dx, 3.8], [x + dx - 0.16, 3.6]], '#a8463c');
  }
  if (top > 7.5) {                               // the red roof's skirt round the house, then the mansard storey
    P.grad(0, 6.2, len, 7.0, '#b9574c', '#9a4740');
    P.r(0, 6.15, len, 6.3, '#7c3a34');
    for (let k = 0, mm = n(len, 2.9); k < mm; k++) {
      const x = ((k + 0.5) * len) / mm;
      P.win(x - 0.48, 7.35, x + 0.48, Math.min(top - 0.35, 8.9), frame);
    }
    P.r(0, top - 0.25, len, top, '#9a4740');
  } else P.r(0, top - 0.25, len, top, '#6b4636');
  if (W.nx > 0.8) {                              // the porch roof over the side door and the house plate
    P.door(len * 0.7 - 0.5, len * 0.7 + 0.5, 2.2, '#6b4636', { frame: '#6b4636', panels: 2, light: 0.3 });
    P.r(len * 0.62, 2.5, len * 0.78 + 0.3, 2.75, '#8f9497');
    P.r(len * 0.08, 2.9, len * 0.08 + 1.0, 3.1, '#f4f2ec'); P.text('J.V. JANNSENI', len * 0.08 + 0.5, 3.0, 0.1, '#2c3a52', '700 %px Arial, sans-serif');
  }
}
const FRONTS = [
  { name: 'tallinna 4', sec: '5_3', base: 444, at: [2639, 1374], r: 26, spec: {}, walls: wallsAll(tallinna4) },
  { name: 'tallinna 3', sec: '5_3', base: 464, at: [2691, 1366], r: 26, spec: {}, walls: wallsAll(tallinna3) },
  { name: 'zoo', sec: '5_3', base: 547, at: [2609, 1372], r: 18, spec: {}, walls: wallsAll(zoo) },
  { name: 'rimi', sec: '5_3', base: 569, at: [2580, 1315], r: 24, spec: {}, walls: wallsAll(rimi) },
  { name: 'tallinna 11', sec: '5_3', base: 522, at: [2678, 1307], r: 22, spec: {}, walls: wallsAll(greenHouse) },
  { name: 'tallinna 1', sec: '5_3', base: 357, at: [2702, 1430], r: 36, spec: {}, walls: wallsAll(flats('#ebe2b8', null)) },
  { name: 'tallinna 2', sec: '5_3', base: 307, at: [2648, 1437], r: 36, spec: {}, walls: wallsAll(flats('#f1f0ea', '#c9d8b4')) },
  { name: 'jannseni 7a', sec: '5_3', base: 510, at: [2499, 1326], r: 24, spec: {}, walls: wallsAll(office) },
  { name: 'jannseni 9', sec: '5_3', base: 562, at: [2432, 1361], r: 16, spec: {}, walls: wallsAll(woodHouse) },
];

export function createRaama(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - AT[0], car.z - AT[1]) > NEAR || !world.ready(...AT) || !world.ready(2580, 1315) || !world.ready(2700, 1435) || !world.ready(2432, 1361)) return;
      built = true;
      const group = still(new THREE.Group());
      scene.add(group);
      skinHouses(world, group, FRONTS, { label: 'prn raama', shadows, ppm: 12, far: 12 });
      jobs.add(function* () { yield* parts(world, group, shadows); }, 'prn raama parts');
    },
  };
}
