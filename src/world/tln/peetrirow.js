// The dealer row along Tartu maantee at Peetri, the side facing the road from the Selver junction to Läike tee (Martin,
// 1 Dec 2026, with his Street View shot of October 2025 at Tartu mnt 169: "try to add facades to the houses that are
// facing tartu mnt"). Read on the Land Board's oblique air photos of 2 May 2024 (looking east over the row, its fronts
// to the road in full) and street photos of 2025 (Mapillary). The houses keep the map's blocks (their roofs are there
// to land on); their walls are painted through skinHouses when the car comes near (queued, a wall a step):
//  - Møller Auto Ülemiste (Tartu mnt 165): the glass showroom front with the white portal and the round badge over
//    its door, the advertising panels behind the glass, the name on the white band; glass round the front corners,
//    the workshop doors down the car park side;
//  - Intrac (Tartu mnt 167): the white hall with its loading door, the red brick office at its south end with the
//    blue-framed window bands, the white pier and the INTRAC box on the corner;
//  - MotorCenter Peetri (Tähnase tee 1): the gable to the road glazed under a black band of shop boards (Ferati,
//    Gas Gas, Carpox, Motor Center), the yellow canopy over the door, the long side's glass end and workshop doors;
//  - the white block at Läike tee 2 with the three big coral letters Z Y X along its front, the shops' glass doors
//    and canopies, the boards, and the RAM poster on its north end.
// What the photos do not show is plain: the backs as grey or white cladding without windows. Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';

const S11 = { sec: '-2_11', x0: -2080, z0: 6240 }, S12 = { sec: '-2_12', x0: -2080, z0: 6880 };
const CENTRE = [-1610, 6890];

const lift = (hex, f) => '#' + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(hex.slice(i, i + 2), 16) * f))).toString(16).padStart(2, '0')).join('');

// ---------------------------------------------------------------- painting helpers (x along the wall from the end on
// the viewer's left, y up from the wall's ground)
const glassRun = (P, x0, x1, y0, y1, { glass = '#435263', mull = '#d6d8db', pitch = 2.4, transom = null, fw = 0.12 } = {}) => {
  P.grad(x0, y0, x1, y1, lift(glass, 1.18), lift(glass, 0.86));   // (the sky in the top of the glass, darker low down)
  const n = Math.max(1, Math.round((x1 - x0) / pitch));
  for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n; P.r(x - fw / 2, y0, x + fw / 2, y1, mull); }
  P.r(x0, y0, x1, y0 + fw, mull); P.r(x0, y1 - fw, x1, y1, mull);
  if (transom !== null) P.r(x0, transom - fw / 2, x1, transom + fw / 2, mull);
};
const sectional = (P, x0, x1, h, col = '#c9ccd0', line = 'rgba(0,0,0,0.16)') => {
  P.r(x0 - 0.12, 0, x1 + 0.12, h + 0.12, '#8d9096');
  P.r(x0, 0, x1, h, col);
  for (let y = h / 5; y < h - 0.05; y += h / 5) P.r(x0, y - 0.02, x1, y + 0.02, line);
  P.r(x0 + 0.3, h * 0.62, x1 - 0.3, h * 0.74, '#56616e');
};
const board = (P, x0, x1, y0, y1, bg, ink, word, size = null) => {
  P.r(x0, y0, x1, y1, bg);
  if (word) P.text(word, (x0 + x1) / 2, (y0 + y1) / 2, size || (y1 - y0) * 0.62, ink);
};
const cladding = (P, W, col, rib = 'rgba(0,0,0,0.05)', pitch = 1.2) => {
  P.r(0, P.y0, W.len, P.y1, col);
  for (let x = pitch; x < W.len; x += pitch) P.r(x - 0.02, 0, x + 0.02, P.y1, rib);
  P.r(0, P.y0, W.len, 0.3, '#8f9196');
};

// ---- Møller Auto: the front to the road (48 m, from its north-west corner)
function mollerFront(P, W) {
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, '#eceef0');
  glassRun(P, 0.6, L - 0.6, 0.15, top - 2.0, { pitch: 2.4, transom: 3.7 });
  // the advertising panels hung behind the glass
  P.r(19.5, 4.3, 28.5, 7.9, '#7a68ad'); P.text('KLIENDIPÄEV', 24, 5.2, 0.55, '#f3eefc');
  P.r(21, 6.2, 27, 7.5, '#c8b6e6');
  P.r(36.5, 4.3, 45.5, 7.9, '#8aa4cf'); P.r(38, 4.9, 44, 6.3, '#e9eef6');
  // the white band over the glass, the name on it
  P.r(0, top - 2.0, L, top, '#f4f5f6'); P.r(0, top - 2.0, L, top - 1.86, '#c9ccd0');
  P.text('Møller Auto', 33.5, top - 1.05, 0.75, '#3a3e45', '600 %px Arial, sans-serif');
  // the portal: a white box round the doors, the round badge over them
  P.r(10.2, 0, 16.4, top + 0.0, '#f7f8f9'); P.r(10.2, 0, 10.4, top, '#dfe1e4'); P.r(16.2, 0, 16.4, top, '#dfe1e4');
  glassRun(P, 11.5, 15.1, 0.1, 3.2, { pitch: 1.2, mull: '#bfc3c8' });
  P.arc(13.3, 6.4, 1.25, '#1e3a73'); P.arc(13.3, 6.4, 1.08, '#f7f8f9'); P.arc(13.3, 6.4, 0.96, '#1e3a73');
  P.text('VW', 13.3, 6.4, 1.0, '#f7f8f9');
}
// its long sides: glass round the front corner, then grey cladding (the car park side with the workshop doors)
function mollerSide(frontAtLeft, doors) {
  return (P, W) => {
    const L = W.len, top = P.y1;
    cladding(P, W, '#c9ccd1');
    const g0 = frontAtLeft ? 0.4 : L - 13, g1 = frontAtLeft ? 13 : L - 0.4;
    glassRun(P, g0, g1, 0.15, top - 2.0, { pitch: 2.4, transom: 3.7 });
    P.r(frontAtLeft ? 0 : L - 14, top - 2.0, frontAtLeft ? 14 : L, top, '#f4f5f6');
    if (doors) for (let x = 22; x < L - 20; x += 9.5) sectional(P, x, x + 4.2, 4.2);
    else for (let x = 20; x < L - 16; x += 12) P.win(x, 2.2, x + 1.6, 3.4, { frame: '#9ea2a8', glass: '#4b5867', bars: 0, sill: 0 });
  };
}

// ---- Intrac: the front to the road (38 m from its north-west end): the hall, then the brick office
function intracFront(P, W) {
  const L = W.len, top = P.y1, B = 21.2;
  cladding(P, W, '#ecebe8', 'rgba(0,0,0,0.04)', 1.0);
  sectional(P, 4.5, 8.5, 4.6, '#d3d5d8');
  P.r(4.2, 4.75, 8.8, 5.0, '#7f8389');                                     // the canopy over the loading door
  for (let x = 11; x < B - 1.5; x += 2.6) P.r(x, 7.6, x + 1.6, 8.3, '#4c5868');   // the hall's high strip of windows
  // the brick office
  P.brick(B, 0, L, top - 0.3, [158, 78, 62], 7);
  P.r(B - 0.9, 0, B + 0.2, top, '#f1f1ef');                                // the white pier at its corner
  glassRun(P, B + 1.2, L - 0.8, 0.1, 3.0, { pitch: 1.8, mull: '#2d4f8c', glass: '#3e4c5c' });
  P.r(B + 1.0, 3.0, L - 0.6, 3.25, '#e8e6e2');                              // the entrance canopy's edge
  P.r(B + 1.2, 4.7, L - 0.8, 6.1, '#2d4f8c');                               // the upstairs window band
  glassRun(P, B + 1.4, L - 1.0, 4.85, 5.95, { pitch: 1.4, mull: '#2d4f8c', glass: '#4d5f74', fw: 0.08 });
  P.r(B, top - 0.3, L, top, '#d9d6d0');                                     // the coping
  // the INTRAC box on the corner, over the parapet
  board(P, L - 9.0, L - 0.4, top - 2.1, top - 0.45, '#f6f7f8', '#1e55a8', 'INTRAC');
}

// ---- MotorCenter: the gable to the road (30 m from its north-west corner)
function motorFront(P, W) {
  const L = W.len, top = P.y1, band = 4.3;
  P.r(0, P.y0, L, top, '#26282c');
  glassRun(P, 0.4, L - 0.4, 0.1, band - 0.25, { pitch: 1.6, mull: '#3d4046', glass: '#3c4b5b' });
  // the yellow canopy over the door, its posts
  P.r(17.0, band - 0.75, 21.4, band - 0.45, '#e4c04a'); P.r(17.2, 0, 17.35, band - 0.75, '#5a5d63'); P.r(21.05, 0, 21.2, band - 0.75, '#5a5d63');
  // the shop boards on the black band
  P.text('FERATI', 7.8, 6.0, 1.45, '#f2f2f0', '800 %px Arial, sans-serif');
  board(P, 2.0, 5.6, 7.7, 8.5, '#eceae4', '#cc3b2e', 'SMART SERVICE', 0.36);
  board(P, 9.2, 12.4, 7.7, 8.5, '#e87a2d', '#ffffff', 'CARPOX', 0.5);
  P.text('XPEL', 14.4, 8.1, 0.6, '#e9e9e7', '800 %px Arial, sans-serif');
  board(P, 15.6, 19.6, 5.3, 6.3, '#c9302c', '#ffffff', 'GAS GAS', 0.6);
  P.text('AUTO TALLINN · TEHNOÜLEVAATUS', 20.1, 7.0, 0.42, '#dcdad6', '700 %px Arial, sans-serif');
  board(P, 21.2, 29.6, 7.6, 9.2, '#f2c230', '#1d1d1f', 'Motor Center', 0.95);
}
function motorSide(P, W) {
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, '#2c2e33');
  for (let x = 1.2; x < L; x += 1.2) P.r(x - 0.02, 0, x + 0.02, top, 'rgba(255,255,255,0.04)');
  glassRun(P, 0.4, 22, 0.1, 4.05, { pitch: 1.6, mull: '#3d4046', glass: '#3c4b5b' });
  board(P, 1.0, 8.4, 6.6, 8.2, '#f2c230', '#1d1d1f', 'Motor Center', 0.9);
  for (let x = 28; x < L - 6; x += 10) sectional(P, x, x + 4.0, 4.0, '#8b8f96', 'rgba(0,0,0,0.2)');
  for (let x = 25; x < L - 4; x += 10) P.r(x, 5.2, x + 2.0, 6.0, '#495564');
}

// ---- the Z Y X block: its front (two blocks of the map, 20 m and 34 m from the north-west)
const LETTER = '#d98a80', ZYX_W = '#f1f1ef';
function zyxLetter(P, ch, x, y0, y1, w = 4.6, t = 0.95) {
  const L = x - w / 2, R = x + w / 2;
  if (ch === 'Z') {
    P.poly([[L, y1], [R, y1], [R, y1 - t * 0.8], [L + t * 1.2, y0 + t * 0.8], [R, y0 + t * 0.8], [R, y0], [L, y0], [L, y0 + t * 0.8], [R - t * 1.2, y1 - t * 0.8], [L, y1 - t * 0.8]], LETTER);
  } else if (ch === 'Y') {
    const m = y0 + (y1 - y0) * 0.45;
    P.poly([[L, y1], [L + t * 1.1, y1], [x, m + t * 0.6], [R - t * 1.1, y1], [R, y1], [x + t / 2, m], [x + t / 2, y0], [x - t / 2, y0], [x - t / 2, m]], LETTER);
  } else {
    P.poly([[L, y1], [L + t * 1.1, y1], [R, y0], [R - t * 1.1, y0]], LETTER);
    P.poly([[R, y1], [R - t * 1.1, y1], [L, y0], [L + t * 1.1, y0]], LETTER);
  }
}
const shop = (P, x0, x1, h = 2.9) => {
  glassRun(P, x0, x1, 0.1, h, { pitch: 1.3, mull: '#b5b9be', glass: '#4a5868', fw: 0.08 });
  P.poly([[x0 - 0.5, h + 0.15], [x1 + 0.5, h + 0.15], [x1 + 0.3, h + 0.5], [x0 - 0.3, h + 0.5]], '#7d8389');
};
function zyxA(P, W) {           // the north-west 20 m: the office end
  const top = P.y1;
  P.r(0, P.y0, W.len, top, ZYX_W);
  P.r(0, 0, W.len, 0.35, '#a9abaf');
  for (let x = 1.5; x < W.len - 1; x += 3.2) P.win(x, 5.2, x + 1.6, 6.5, { frame: '#9da1a6', glass: '#4b5867', bars: 0, sill: 0 });
  shop(P, 1.2, 5.6); shop(P, 15.4, 19.0);
  zyxLetter(P, 'Z', 11.2, 0.5, top - 0.7, 4.4);
  board(P, 1.0, 9.2, top - 1.6, top - 0.6, '#f6f6f4', '#c23a33', 'STOCKOFFICE', 0.62);
  P.r(1.1, top - 1.5, 1.9, top - 0.7, '#5fae6a');
}
function zyxB(P, W) {           // the south-east 34 m: the shops
  const top = P.y1;
  P.r(0, P.y0, W.len, top, ZYX_W);
  P.r(0, 0, W.len, 0.35, '#a9abaf');
  for (let x = 1.2; x < W.len - 1; x += 3.4) if (Math.abs(x - 6.8) > 3.2 && Math.abs(x - 22.4) > 3.2) P.win(x, 5.2, x + 1.6, 6.5, { frame: '#9da1a6', glass: '#4b5867', bars: 0, sill: 0 });
  shop(P, 1.0, 4.6); shop(P, 10.2, 15.2); shop(P, 26.2, 30.4);
  zyxLetter(P, 'Y', 6.8, 0.5, top - 0.7, 4.6);
  zyxLetter(P, 'X', 22.4, 0.5, top - 0.7, 4.8);
  board(P, 10.0, 15.6, 3.6, 4.4, '#f4f4f2', '#2f4f9a', 'BALTIKON', 0.55);
  board(P, 26.0, 31.0, 3.6, 4.4, '#2f58a6', '#ffffff', 'HÜDRAULIKA', 0.42);
  board(P, 15.8, 19.6, top - 1.5, top - 0.7, '#f4f4f2', '#d4452f', 'AUTOOSAD', 0.5);
}
function zyxNorth(P, W) {       // its north end, to the car park and the road: the RAM poster
  P.r(0, P.y0, W.len, P.y1, ZYX_W);
  P.r(0, 0, W.len, 0.35, '#a9abaf');
  const x0 = 1.0, x1 = W.len - 1.0;
  P.r(x0, 2.6, x1, 7.4, '#2c2f35');
  P.r(x0 + 0.2, 2.8, x1 - 0.2, 7.2, '#565b63');
  P.poly([[x0 + 1.6, 3.6], [x0 + 5.5, 3.6], [x0 + 5.9, 4.6], [x0 + 4.4, 5.4], [x0 + 2.4, 5.4], [x0 + 1.3, 4.6]], '#b8463e');
  P.text('UUS 2025 RAM ON KOHAL', (x0 + x1) / 2, 3.2, 0.42, '#f4f4f2');
  P.text('RAM', x1 - 1.6, 6.6, 0.6, '#e9e9e7', '800 %px Arial, sans-serif');
}

// ---------------------------------------------------------------- the houses
const HALL = { kind: 'smooth', wall: [236, 236, 233], trim: '#c9ccd1', corners: false, eaves: 0.15, floors: [], attic: null, plinth: { h: 0.3, type: 'plaster', col: '#8f9196' } };
const GREY = { ...HALL, wall: [201, 204, 209] };
const DARK = { ...HALL, wall: [44, 46, 51], plinth: { h: 0.3, type: 'plaster', col: '#3a3c40' } };
// at: a point inside, r: how far its walls reach from it; walls: near (the wall's middle) and its painter
const HOUSES = [
  { name: 'Møller Auto', ...S11, base: 3825, at: [-1637, 6772], r: 62, wall: 0xc9ccd1, roof: 0xb9bcc0, spec: GREY, walls: [
    { near: [-1677.2, 6792.2], ppm: 22, only: mollerFront },
    { near: [-1646.8, 6751.9], ppm: 13, only: mollerSide(false, true) },
    { near: [-1626.8, 6795.7], ppm: 13, only: mollerSide(true, false) },
  ] },
  { name: 'Intrac', ...S11, base: 3861, at: [-1605, 6835], r: 48, wall: 0xecebe8, roof: 0x3b3d42, spec: HALL, walls: [
    { near: [-1637.0, 6842.2], ppm: 22, only: intracFront },
  ] },
  { name: 'MotorCenter', ...S11, base: 3851, at: [-1557, 6878], r: 64, wall: 0x2c2e33, roof: 0x6b6e74, spec: DARK, walls: [
    { near: [-1607.0, 6901.1], ppm: 22, only: motorFront },
    { near: [-1551.4, 6892.2], ppm: 12, only: motorSide },
  ] },
  { name: 'Läike tee 2 (Z Y X)', ...S12, base: 3881, at: [-1592, 6984], r: 22, wall: 0xf1f1ef, roof: 0x8e9196, spec: HALL, walls: [
    { near: [-1602.0, 6991.6], ppm: 22, only: zyxA },
    { near: [-1603.2, 6980.1], ppm: 16, only: zyxNorth },
  ] },
  { name: 'Läike tee 2, its shops', ...S12, base: 3864, at: [-1577, 7007], r: 25, wall: 0xf1f1ef, roof: 0x8e9196, spec: HALL, walls: [
    { near: [-1586.7, 7014.0], ppm: 22, only: zyxB },
  ] },
];

export function peetriRowWalls(walls) {
  for (const S of [S11, S12]) {
    const list = HOUSES.filter((H) => H.sec === S.sec).map((H) => ({ base: H.base, x: H.at[0], z: H.at[1], wall: H.wall, roof: H.roof, reach: H.r, plain: true }));
    addHouseColours(walls, S.sec, S.x0, S.z0, list);
  }
}

export function createPeetriRow(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  let built = false;
  const houses = HOUSES.map((H) => ({ name: H.name, sec: H.sec, base: H.base, at: H.at, r: H.r, spec: H.spec, walls: H.walls }));
  return {
    info: () => ({ built, houses: HOUSES.length }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 520) return;
      if (!HOUSES.every((H) => world.ready(H.at[0], H.at[1]))) return;
      built = true;
      jobs.add(function* () {
        skinHouses(world, group, houses, { ppm: 20, far: 10, shadows, label: 'peetri dealer row', faces: (W) => W.nx < -0.6 });
        yield;
      }, 'peetri dealer row');
    },
  };
}
