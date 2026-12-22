// Pärnu beach (Martin, 5 Dec 2026: "high definition replicas of the top10"): Rannahotell, the Mud Baths with the
// Hedon spa wing, and the beach café (Rannakohvik) with its mushroom balcony, from the Land Board's oblique air
// photos of 2023 and 2024 (four sides each; measured, never pasted). The map's own blocks keep their shape and get
// their real colours with no generated windows; on them go painted bays (one small atlas a place: a bay is painted
// once and repeated along the wall) and the parts the blocks lack:
//   - Rannahotell: ribbon windows floor by floor, the glazed restaurant wing with its pergola and roof rail, the
//     round sea end as a half drum with its rings of balconies, the balconies over the sea, the terrace steps of
//     the east wing, the glass stair drum at the entrance, flagpoles;
//   - Mud Baths: the Hedon wing dark-roofed, glass and white balcony frames on every side (the old house, its garden
//     and Suve Steffani: src/world/prn/mudbaths.js);
//   - the Rannahoone (Club Sunset to the land, the Lounge at its east end; redone from Martin's shots, 8 Dec 2026): the
//     round citrus murals between the columns to the sea, the gallery of portholes in pale brick, the clock on the east
//     corner, the mushroom platform with its thick rim, spiral stair and the railed round terrace at its foot; to the
//     land the porch of four columns with round windows, square windows along the low wing, the summer's banner and
//     the name on the roof, the curved purple lamps and the little stone elephants on the square; the long white
//     changing-cabin row and the lifeguards' flag.
// Each place builds itself in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { cellKit } from '../handbuilt.js';
import { PRN_PREVIEW } from '../../city.js';

const SMOOTH = { kind: 'smooth', belts: false };                 // (these places' windows: thin even frames, no old casings)

const WHITE = 0xf3f1eb, WHITE2 = 0xe4e2db, RAIL = 0x4a4f57, GLASS = 0x56697f, WOOD = 0xc9b596, ROOFW = 0xdfe3e6;
const HR = '6_6', HRX = 3040, HRZ = 3040;       // Rannahotell's map square
const MB = '5_6', MBX = 2400, MBZ = 3040;       // the Mud Baths' and the café's

export function beachWalls(walls) {
  addHouseColours(walls, HR, HRX, HRZ, [
    { base: 146, x: 3125, z: 3352, wall: WHITE, roof: ROOFW, reach: 62, plain: true },
    { base: 616, x: 3134, z: 3346, wall: WHITE, roof: ROOFW, reach: 14, plain: true },
  ]);
  const hed = { wall: 0xe6e9eb, roof: 0x3b3e44, reach: 30, plain: true };
  addHouseColours(walls, MB, MBX, MBZ, [
    ...[[2664, 3142], [2684, 3150], [2700, 3158], [2716, 3166], [2724, 3164]].map(([x, z]) => ({ base: -862, x, z, ...hed })),
    { base: 182, x: 2866, z: 3290, wall: WHITE, roof: 0xb7c4d0, reach: 48, plain: true },
    { base: 182, x: 2894, z: 3276, wall: WHITE, roof: 0xb7c4d0, reach: 16, plain: true },
    { base: 470, x: 2840, z: 3296, wall: WHITE, roof: 0xd9d6cd, reach: 12, plain: true },
    { base: 198, x: 2932, z: 3323, wall: WHITE, roof: 0x8fa3b8, reach: 50, plain: true },
  ]);
}

// ---- painted bays
export const BAYS = {
  // an upper floor of ribbon windows
  rib: [3.2, 3.25, '#f3f1eb', (P) => { P.win(0.2, 1.0, 3.0, 2.45, { frame: '#fbfaf6', glass: '#56697f', bars: 3, fw: 0.06, sill: 0.06, sc: '#d9d6cd' }); P.r(0, 3.17, 3.2, 3.25, '#e6e3db'); }],
  // the hotel's tall ground floor
  gnd: [3.2, 4.6, '#f3f1eb', (P) => { P.r(0, 0, 3.2, 0.55, '#d6d3ca'); P.win(0.35, 1.05, 2.85, 3.7, { frame: '#fbfaf6', glass: '#4f6276', bars: 2, rails: 1, fw: 0.07, sill: 0.08, sc: '#d9d6cd' }); P.r(0, 4.5, 3.2, 4.6, '#e6e3db'); }],
  // the restaurant wing: glass from the floor up between slim white piers
  rest: [3.5, 4.3, '#f3f1eb', (P) => { P.r(0, 0, 3.5, 0.45, '#d6d3ca'); P.win(0.16, 0.5, 3.34, 3.75, { frame: '#fbfaf6', glass: '#5f7890', bars: 2, rails: 1, fw: 0.08, sill: 0 }); P.r(0, 4.12, 3.5, 4.3, '#e6e3db'); }],
  // the café's ground floor
  cafe: [3.4, 3.7, '#f3f1eb', (P) => { P.r(0, 0, 3.4, 0.4, '#d6d3ca'); P.win(0.2, 0.75, 3.2, 3.05, { frame: '#fbfaf6', glass: '#5f7890', bars: 3, fw: 0.07, sill: 0.06, sc: '#d9d6cd' }); }],
  // the Hedon wing: a room's glass behind a glass balcony front, white slab and fin
  hb: [3.2, 2.9, '#e9ecee', (P) => {
    P.win(0.1, 0.14, 3.2, 2.9, { frame: '#f7f8f8', glass: '#6c8a9e', bars: 1, fw: 0.07, sill: 0 });
    P.r(0.1, 0.14, 3.2, 1.1, 'rgba(232,240,244,0.5)'); P.r(0.1, 1.08, 3.2, 1.14, '#fbfbfb');
    P.r(0, 0, 3.2, 0.16, '#fbfbfb'); P.r(0, 0, 0.13, 2.9, '#fbfbfb');
  }],
  // and its dark glazed ground floor, set back under the rooms
  hg: [3.2, 3.2, '#2e3238', (P) => { P.win(0.1, 0.1, 3.1, 3.05, { frame: '#22262b', glass: '#3d4c59', bars: 1, fw: 0.08, sill: 0 }); }],
  // Hedon's name over its door
  hsn: [3.8, 0.9, '#2b2f35', (P) => { P.text('HEDON', 1.9, 0.5, 0.5, '#eef0f2', '600 %px Georgia, serif'); P.text('SPA & HOTEL', 1.9, 0.16, 0.13, '#c9ced4'); }],
  // Rannahotell's round window high on its stair tower
  rwo: [1.5, 1.5, '#f3f1eb', (P) => { P.arc(0.75, 0.75, 0.62, '#e2dfd7'); P.arc(0.75, 0.75, 0.52, '#56697f'); P.arc(0.85, 0.85, 0.14, 'rgba(225,235,242,0.4)'); }],
  // the Rannahoone to the sea: the ground floor's white bays with the big round citrus murals between slim columns
  rhm: [4.4, 5.6, '#f4f2ec', (P) => {
    P.r(0, 0, 4.4, 0.35, '#d9d5cb'); P.r(0, 0, 0.32, 5.6, '#fbfbf8'); P.r(0, 5.2, 4.4, 5.6, '#fbfbf8');
    for (const [x, y, r] of [[1.55, 2.5, 1.15], [3.1, 3.1, 0.95], [2.6, 1.3, 0.6]]) {
      P.arc(x, y, r, '#e59c89'); P.arc(x, y, r * 0.86, '#f2c4ad');
      for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; P.poly([[x, y], [x + Math.cos(a + 0.06) * r * 0.8, y + Math.sin(a + 0.06) * r * 0.8], [x + Math.cos(a + 0.7) * r * 0.8, y + Math.sin(a + 0.7) * r * 0.8]], '#e8907c'); }
      P.arc(x, y, r * 0.1, '#f6dccb');
    }
  }],
  // and its plain east bays: glass doors, the posters
  rhd: [4.4, 5.6, '#f4f2ec', (P) => {
    P.r(0, 0, 4.4, 0.35, '#d9d5cb'); P.r(0, 0, 0.32, 5.6, '#fbfbf8'); P.r(0, 5.2, 4.4, 5.6, '#fbfbf8');
    P.win(0.7, 0.35, 2.1, 2.7, { frame: '#fbfbf8', glass: '#5f7890', bars: 1, fw: 0.06, sill: 0 });
    P.r(2.5, 1.5, 4.0, 2.5, '#8ea7cf'); P.r(2.58, 1.58, 3.92, 2.42, '#a9bde0'); P.text('SMILES', 3.25, 2.0, 0.26, '#f6f4f0');
  }],
  // the gallery above: pale brick, a porthole a bay, the white piers
  rhp: [3.0, 3.9, '#e4d8c4', (P) => {
    P.brick(0, 0, 3.0, 3.9, [226, 214, 194], 182); P.r(0, 0, 0.3, 3.9, '#fbfbf8'); P.r(0, 3.4, 3.0, 3.9, '#fbfbf8');
    P.arc(1.6, 1.85, 0.66, '#fbfbf8'); P.arc(1.6, 1.85, 0.52, '#3d4a58'); P.arc(1.75, 2.0, 0.16, 'rgba(220,232,240,0.35)');
  }],
  // and its east end: the LOUNGE sign
  rhl: [3.0, 3.9, '#e4d8c4', (P) => {
    P.brick(0, 0, 3.0, 3.9, [226, 214, 194], 183); P.r(0, 0, 0.3, 3.9, '#fbfbf8'); P.r(0, 3.4, 3.0, 3.9, '#fbfbf8');
    P.r(0.5, 1.2, 2.8, 2.9, '#2f3440'); P.r(0.6, 1.3, 2.7, 2.8, '#3a404d');
    P.text('LOUNGE', 1.65, 2.25, 0.42, '#f3f1ec'); P.text('COCKTAIL BAR', 1.65, 1.7, 0.17, '#e9b8c4');
  }],
  // the west block to the sea: the upstairs glass, the round window over it
  rhw: [9.1, 5.35, '#f4f2ec', (P) => {
    P.win(0.35, 0.4, 8.75, 2.9, { frame: '#fbfbf8', glass: '#5f7890', bars: 5, rails: 1, fw: 0.08, sill: 0 });
    P.arc(4.55, 4.15, 0.55, '#e9e6de'); P.arc(4.55, 4.15, 0.44, '#4d5c6b');
  }],
  // to the land (Club Sunset): the low wing's white bays with square windows
  snr: [3.2, 6.4, '#f4f2ec', (P) => {
    P.r(0, 0, 3.2, 0.7, '#d9d5cb');
    for (const x of [0.25, 1.75]) P.win(x, 2.2, x + 1.2, 3.55, { frame: '#fbfbf8', glass: '#6d8590', bars: 1, fw: 0.07, sill: 0.06, sc: '#e4e1d9' });
    P.r(0, 5.9, 3.2, 6.4, '#fbfbf8');
  }],
  // its porch: deep, round windows either side of the glass doors
  snp: [8.8, 4.2, '#d9d7d1', (P) => {
    P.r(0, 0, 8.8, 0.3, '#bdb9b0'); P.r(0, 3.6, 8.8, 4.2, '#fbfbf8');
    for (const x of [1.4, 7.4]) { P.arc(x, 2.2, 0.62, '#fbfbf8'); P.arc(x, 2.2, 0.5, '#3d4a58'); }
    P.win(3.2, 0.3, 5.6, 2.8, { frame: '#e9e6de', glass: '#45586a', bars: 1, rails: 1, fw: 0.08, sill: 0 });
    P.r(2.2, 1.4, 2.8, 2.4, '#8ea7cf');
  }],
  // the tall west block to the land: its tall stair window, the summer's banner
  snt: [6.2, 11.0, '#f4f2ec', (P) => {
    P.win(2.5, 4.6, 3.9, 9.7, { frame: '#fbfbf8', glass: '#5f7890', bars: 1, rails: 4, fw: 0.07, sill: 0.06, sc: '#e4e1d9' });
    P.grad(0.4, 1.0, 5.8, 2.4, '#c8b6e6', '#f0bfd0'); P.r(0.4, 1.0, 1.6, 2.4, 'rgba(160,210,220,0.55)'); P.r(4.6, 1.0, 5.8, 2.4, 'rgba(244,222,150,0.6)');
    P.text('CLUB SUNSET', 3.1, 1.95, 0.4, '#f8f6f2'); P.text('SUVEHOOAEG', 3.1, 1.4, 0.24, '#f8f6f2');
  }],
  // Club Sunset's name on the roof
  sns: [3.0, 1.3, '#f6f4ef', (P) => { P.text('Sunset', 1.5, 0.66, 0.85, '#3e4a86', 'italic 700 %px Georgia, serif'); P.r(0, 0, 3.0, 0.08, '#c9c5bb'); }],
  // the curved kiosk on the square at the promenade's east end (Street View 2014): yellow and pale blue stripes, its
  // round lamps, the serving hatches with striped awnings, the BOAT TRIP board at its north end
  kis: [3.4, 3.0, '#f1e7b6', (P) => {
    const cs = ['#f0dc8a', '#93b6e2', '#f0dc8a', '#bcd0ec', '#e9d273', '#93b6e2'];
    for (let k = 0; k < 6; k++) P.r(k * 0.57, 0, k * 0.57 + 0.57, 3.0, cs[k]);
    P.arc(0.9, 2.45, 0.1, '#8c8f94'); P.arc(2.6, 2.45, 0.1, '#8c8f94');
  }],
  kiw: [3.4, 3.0, '#93b6e2', (P) => {
    P.r(0, 0, 0.5, 3.0, '#f0dc8a'); P.r(2.9, 0, 3.4, 3.0, '#e9d273');
    P.r(0.7, 0.95, 2.7, 2.1, '#e8e5de'); P.r(0.8, 1.05, 2.6, 2.05, '#3d4652'); P.r(0.85, 1.15, 1.6, 1.95, '#e3b56b'); P.r(1.8, 1.2, 2.5, 1.9, '#d9e2ea');
    for (let k = 0; k < 8; k++) P.r(0.7 + k * 0.25, 2.12, 0.95 + k * 0.25, 2.4, k % 2 ? '#3b4048' : '#f4f2ec');
  }],
  kib: [3.4, 3.0, '#f0dc8a', (P) => {
    P.r(0.25, 1.75, 3.15, 2.75, '#f7f5ef'); P.text('BOAT TRIP', 1.7, 2.45, 0.34, '#3f62a8', '800 %px sans-serif'); P.text('PAADISÕIT', 1.7, 2.02, 0.34, '#3f62a8', '800 %px sans-serif');
    P.r(0.9, 0.35, 2.4, 1.6, '#e7a35a'); for (let k = 0; k < 6; k++) P.r(1.0 + (k % 3) * 0.47, 0.5 + Math.floor(k / 3) * 0.55, 1.37 + (k % 3) * 0.47, 0.95 + Math.floor(k / 3) * 0.55, '#f4f2ec');
  }],
};

// fine: what the preview's Blender windows and doors on the painted bays should be like (cellKit's `fine`), none without it
export function kit(world, group, shadows, fine = null) {
  const CK = cellKit(group, { shadows, size: 512 }), p = new Parts(), geos = [], solids = [];
  const keep = (g) => (geos.push(g), g);
  const use = (key) => { const [w, h, base, draw, ppm = 40] = BAYS[key]; return CK.cell(key, w, 0, h, base, draw, ppm); };
  // bays of `key` along the wall a..b whose outside is on n's side, their foot at gy (with an outline: one piece, cut to it)
  function face(a, b, n, gy, key, outline = null) {
    const C = use(key);
    let ux = b[0] - a[0], uz = b[1] - a[1];
    if (-uz * n[0] + ux * n[1] < 0) { [a, b] = [b, a]; ux = -ux; uz = -uz; }
    const len = Math.hypot(ux, uz), k = outline ? 1 : Math.max(1, Math.round(len / C.w));
    const ox = (-uz / len) * 0.07, oz = (ux / len) * 0.07;         // (clear of the block's wall, whose corners sit on a 5 cm grid)
    a = [a[0] + ox, a[1] + oz];
    for (let i = 0; i < k; i++) CK.put([a[0] + (ux * i) / k, a[1] + (uz * i) / k], [a[0] + (ux * (i + 1)) / k, a[1] + (uz * (i + 1)) / k], gy, key, outline);
  }
  // a box lying along a..b, moved `out` metres to n's side
  function bar(a, b, n, out, y0, y1, depth, hex) {
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
    p.box(len, y1 - y0, depth, hex, (a[0] + b[0]) / 2 + n[0] * out, (y0 + y1) / 2, (a[1] + b[1]) / 2 + n[1] * out, Math.atan2(-uz, ux));
  }
  // a rail: a top bar, a mid bar and posts
  function rail(a, b, n, out, y, hex = RAIL, h = 1.05) {
    bar(a, b, n, out, y + h - 0.05, y + h, 0.05, hex); bar(a, b, n, out, y + h * 0.5, y + h * 0.5 + 0.03, 0.03, hex);
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(len / 2.4));
    for (let i = 0; i <= k; i++) p.box(0.05, h, 0.05, hex, a[0] + ((b[0] - a[0]) * i) / k + n[0] * out, y + h / 2, a[1] + ((b[1] - a[1]) * i) / k + n[1] * out);
  }
  // part of a drum standing at c, its middle looking along d: a wall (open) or a slab (closed)
  function drum(c, d, r, y0, y1, hex, { open = false, arc = Math.PI, seg = 14 } = {}) {
    const th = Math.atan2(d[0], d[1]);
    p.add(keep(new THREE.CylinderGeometry(r, r, y1 - y0, seg, 1, open, th - arc / 2, arc)), hex, c[0], (y0 + y1) / 2, c[1]);
  }
  function* finish() {
    yield 'frame';
    CK.finish();
    yield 'frame';
    if (fine && PRN_PREVIEW) yield* CK.fine(fine, () => jobs.late());
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 30) { world.addSolids(solids.slice(i, i + 30)); yield; }
  }
  const ground = (a, b, n) => world.heightAt((a[0] + b[0]) / 2 + n[0] * 1.5, (a[1] + b[1]) / 2 + n[1] * 1.5);
  return { CK, p, face, bar, rail, drum, finish, solids, ground, keep };
}

// ------------------------------------------------------------------------------------------------ Rannahotell
const SEA = [-0.44, 0.9], LAND = [0.44, -0.9], EAST = [0.9, 0.44], WEST = [-0.9, -0.44];
function* rannahotell(world, group, shadows) {
  const K = kit(world, group, shadows, SMOOTH), { p, face, bar, rail, drum } = K;
  const F1 = 6.75, F2 = 10.0;
  const up = (a, b, n) => { face(a, b, n, F1, 'rib'); face(a, b, n, F2, 'rib'); };
  const all = (a, b, n) => { face(a, b, n, K.ground(a, b, n) - 0.05, 'gnd'); up(a, b, n); };
  // the restaurant wing along the sea, glass between piers; a white pergola before it and a rail round its roof
  {
    const a = [3077.8, 3350.0], b = [3116.0, 3368.6], gy = K.ground(a, b, SEA);
    face(a, b, SEA, gy - 0.05, 'rest');
    face([3082.3, 3340.8], a, WEST, gy - 0.05, 'rest');
    rail(a, b, SEA, -0.25, 6.3); rail([3082.3, 3340.8], a, WEST, -0.25, 6.3);
    const n = 12;
    for (let i = 0; i <= n; i++) {
      const x = a[0] + ((b[0] - a[0]) * i) / n, z = a[1] + ((b[1] - a[1]) * i) / n;
      p.box(0.28, 3.5, 0.28, WHITE, x + SEA[0] * 3.4, gy + 1.75, z + SEA[1] * 3.4);
      p.box(0.2, 0.3, 3.5, WHITE, x + SEA[0] * 1.7, gy + 3.6, z + SEA[1] * 1.7, Math.atan2(-EAST[1], EAST[0]));
    }
    bar(a, b, SEA, 3.4, gy + 3.45, gy + 3.75, 0.24, WHITE);
    bar(a, b, SEA, 1.7, gy + 0.02, gy + 0.14, 3.6, 0xd9d4c8);          // its paved floor
  }
  yield;
  // the main wing over it: two floors of ribbon windows, a balcony along each
  {
    const a = [3095.2, 3348.0], b = [3122.3, 3361.0];
    up(a, b, SEA); up([3087.5, 3344.4], [3095.1, 3348.1], SEA);
    for (const y of [F1, F2]) { bar(a, b, SEA, 0.6, y - 0.14, y, 1.2, WHITE); rail(a, b, SEA, 1.15, y, RAIL, 1.0); }
  }
  // the east wing: three floors to the sea, the broad terrace steps before it; its far side and the north block
  {
    const a = [3138.6, 3360.5], b = [3159.4, 3370.6], gy = K.ground(a, b, SEA);
    all(a, b, SEA);
    for (let k = 0; k < 4; k++) bar(a, b, SEA, 1.2 + k * 0.45, gy - 0.3, gy + 0.9 - k * 0.3, 0.9 + (k ? 0 : 1.5), 0xdcd8ce);
    all([3159.3, 3365.4], [3169.6, 3344.2], EAST);
    all([3170.3, 3344.6], [3173.2, 3338.4], EAST);
    all([3173.2, 3338.4], [3160.8, 3332.4], LAND);
    all([3152.3, 3357.0], [3139.8, 3351.0], LAND);
    all([3152.3, 3357.0], [3159.6, 3342.1], WEST);
  }
  yield;
  // the land side: the main wing, the west wing, the tower with the glass stair drum over the entrance
  {
    all([3124.0, 3349.2], [3109.4, 3342.2], LAND);
    all([3103.8, 3335.6], [3110.9, 3339.0], LAND);
    all([3104.6, 3333.9], [3095.1, 3329.2], LAND);
    all([3095.1, 3329.2], [3088.1, 3343.6], WEST);
    all([3096.6, 3330.0], [3104.6, 3333.9], LAND);
    const a = [3139.8, 3351.0], b = [3126.3, 3344.4], gy = K.ground(a, b, LAND), c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    face(a, [c[0] + EAST[0] * 2.6, c[1] + EAST[1] * 2.6], LAND, F1 + 0.5, 'rib'); face([c[0] - EAST[0] * 2.6, c[1] - EAST[1] * 2.6], b, LAND, F1 + 0.5, 'rib');
    face(a, [c[0] + EAST[0] * 2.6, c[1] + EAST[1] * 2.6], LAND, F2 + 0.5, 'rib'); face([c[0] - EAST[0] * 2.6, c[1] - EAST[1] * 2.6], b, LAND, F2 + 0.5, 'rib');
    drum(c, LAND, 2.3, 7.1, 18.6, GLASS, { open: true, seg: 12 });
    for (let y = 7.1; y <= 18.7; y += 2.3) drum(c, LAND, 2.38, y - 0.09, y + 0.09, WHITE, { seg: 12 });
    for (let k = -2; k <= 2; k++) { const t = Math.atan2(LAND[0], LAND[1]) + k * 0.62; p.box(0.1, 11.5, 0.1, WHITE, c[0] + Math.sin(t) * 2.36, 12.85, c[1] + Math.cos(t) * 2.36); }
    // doors under the canopy, four flagpoles on the forecourt
    bar([c[0] - EAST[0] * 3, c[1] - EAST[1] * 3], [c[0] + EAST[0] * 3, c[1] + EAST[1] * 3], LAND, 0.06, gy, gy + 2.6, 0.08, 0x3e4d5c);
    for (let k = 0; k < 4; k++) {
      const x = c[0] + LAND[0] * 17 + EAST[0] * (k * 2.6 - 3.9), z = c[1] + LAND[1] * 17 + EAST[1] * (k * 2.6 - 3.9), y = world.heightAt(x, z);
      p.box(0.09, 9, 0.09, 0xd5d7da, x, y + 4.5, z); p.box(1.5, 0.9, 0.03, [0x8fb4d9, 0xf1efe8, 0x8fb4d9, 0xe9d28f][k], x + 0.78, y + 8.4, z);
    }
    face([c[0] + EAST[0] * 4.0, c[1] + EAST[1] * 4.0], [c[0] + EAST[0] * 5.5, c[1] + EAST[1] * 5.5], LAND, 16.9, 'rwo');
  }
  yield;
  // the round sea end: a wide ground drum under a terrace, two floors of windows above, a roof deck with a rail
  {
    const c = [3120.6, 3376.8], cg = [c[0] - SEA[0] * 1.5, c[1] - SEA[1] * 1.5], gy = world.heightAt(c[0] + SEA[0] * 10, c[1] + SEA[1] * 10);
    const RG = 7.4, R = 5.1;
    drum(cg, SEA, RG, gy - 0.4, 6.2, WHITE, { open: true, seg: 18 });
    drum(cg, SEA, RG + 0.04, gy + 0.9, 5.2, GLASS, { open: true, seg: 18, arc: 2.75 });
    drum(cg, SEA, RG + 0.3, 6.1, 6.32, WHITE, { seg: 18 });
    drum(cg, SEA, RG + 0.2, 7.3, 7.36, RAIL, { open: true, seg: 18 });
    drum(cg, SEA, RG + 0.2, 6.85, 6.89, RAIL, { open: true, seg: 18 });
    drum(c, SEA, R, 6.2, 14.5, WHITE, { open: true });
    for (const y of [F1, F2]) {
      drum(c, SEA, R + 0.04, y + 1.0, y + 2.45, GLASS, { open: true, arc: 2.85 });
      if (y > F1) { drum(c, SEA, R + 1.1, y - 0.14, y, WHITE); drum(c, SEA, R + 1.05, y + 1.0, y + 1.05, RAIL, { open: true }); drum(c, SEA, R + 1.05, y + 0.5, y + 0.53, RAIL, { open: true }); }
    }
    const t0 = Math.atan2(SEA[0], SEA[1]);
    for (let k = -5; k <= 5; k++) {                                   // the uprights between the panes, ground and above
      const t = t0 + k * 0.26;
      p.box(0.14, 4.3, 0.14, WHITE, cg[0] + Math.sin(t) * (RG + 0.05), gy + 3.05, cg[1] + Math.cos(t) * (RG + 0.05), t);
      for (const y of [F1, F2]) p.box(0.1, 1.45, 0.1, WHITE, c[0] + Math.sin(t) * (R + 0.05), y + 1.72, c[1] + Math.cos(t) * (R + 0.05), t);
    }
    drum(c, SEA, R + 0.25, 14.45, 14.6, WHITE);
    drum(c, SEA, R + 0.15, 15.55, 15.6, RAIL, { open: true }); drum(c, SEA, R + 0.15, 15.05, 15.08, RAIL, { open: true });
    // the upper box of the wing behind the drum: windows on both flanks
    up([3116.0, 3374.6], [3122.5, 3361.0], WEST); up([3127.5, 3374.2], [3131.6, 3365.4], EAST);
    face([3131.0, 3375.8], [3138.6, 3360.5], EAST, gy - 0.05, 'gnd');
    K.solids.push({ x: cg[0] + SEA[0] * 3, z: cg[1] + SEA[1] * 3, yaw: Math.atan2(-EAST[1], EAST[0]), hx: 6.6, hz: 3.4, tall: 5 });
  }
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ the Mud Baths
function* mudaravila(world, group, shadows) {
  const K = kit(world, group, shadows, SMOOTH), { p, face, bar, drum } = K;
  const G = 1.9, STONE = 0xf7f3ea;
  // the Hedon wing: a dark glazed ground floor, three floors of glass rooms with balconies on every side
  const S1 = [-0.53, 0.85], S2 = [-0.21, 0.98], W = [-0.85, -0.53], E = [0.86, 0.52], N = [0.53, -0.85], N2 = [0.25, -0.97];
  const wing = [
    [[2654.4, 3152.2], [2672.5, 3163.5], S1], [[2672.5, 3163.5], [2701.8, 3170.0], S2], [[2701.8, 3170.0], [2719.4, 3181.0], S1],
    [[2719.4, 3181.0], [2733.6, 3157.5], E], [[2654.4, 3152.2], [2671.4, 3125.1], W],
    [[2680.4, 3131.2], [2696.7, 3141.4], N], [[2707.5, 3147.7], [2724.8, 3152.2], N2], [[2724.8, 3152.2], [2733.6, 3157.5], N], [[2671.4, 3125.1], [2680.4, 3131.2], N],
  ];
  // (the rooms' white fins lean one way and the other, so that the glass front looks folded as it does)
  const fins = [K.keep(new THREE.BoxGeometry(0.1, 10.5, 0.55).rotateZ(0.2)), K.keep(new THREE.BoxGeometry(0.1, 10.5, 0.55).rotateZ(-0.2))];
  for (const [a, b, n] of wing) {
    face(a, b, n, G, 'hg');
    for (let f = 0; f < 3; f++) face(a, b, n, G + 3.2 + f * 2.8, 'hb');
    bar(a, b, n, 0.5, G + 3.1, G + 3.22, 1.2, STONE);                   // the rooms stand out over the ground floor
    bar(a, b, n, 0.25, 13.5, 13.75, 0.7, 0x3b3e44);                     // the roof's dark edge
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(len / 3.2)), yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
    for (let i = 0; i <= m; i++) p.add(fins[i % 2], 0xf3f5f6, a[0] + ((b[0] - a[0]) * i) / m + n[0] * 0.45, G + 3.15 + 5.25, a[1] + ((b[1] - a[1]) * i) / m + n[1] * 0.45, yaw);
    for (let f = 1; f < 3; f++) bar(a, b, n, 0.45, G + 3.2 + f * 2.8 - 0.06, G + 3.2 + f * 2.8 + 0.06, 0.5, 0xf3f5f6);
    if (jobs.late()) yield;
  }
  // its name over the door to the car park
  { const a = [2719.4, 3181.0], b = [2733.6, 3157.5], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], u = [(b[0] - a[0]) / 27.45, (b[1] - a[1]) / 27.45];
    face([m[0] - u[0] * 1.9, m[1] - u[1] * 1.9], [m[0] + u[0] * 1.9, m[1] + u[1] * 1.9], E, G + 2.15, 'hsn'); }
  yield;
  // the terrace before it on the sea side: a wooden deck with dark sun shades
  {
    const a = [2676, 3166.5], b = [2712, 3178.5], n = [-0.32, 0.95], gy = world.heightAt(2692, 3180);
    bar(a, b, n, 5, gy + 0.05, gy + 0.3, 9, WOOD);
    for (let k = 0; k < 5; k++) { const x = a[0] + (b[0] - a[0]) * (0.12 + k * 0.19) + n[0] * 6, z = a[1] + (b[1] - a[1]) * (0.12 + k * 0.19) + n[1] * 6; p.box(4.6, 0.1, 3.6, 0x4b4f55, x, gy + 2.9, z, Math.atan2(-0.32, 0.95)); for (const [dx, dz] of [[-2, -1.5], [2, -1.5], [-2, 1.5], [2, 1.5]]) p.box(0.1, 2.6, 0.1, 0x4b4f55, x + dx * 0.95 + dz * 0.32, gy + 1.6, z + dz * 0.95 - dx * 0.32); }
  }
  yield;
  // (the old house in front of it, its garden and Suve Steffani: src/world/prn/mudbaths.js)
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ the Rannahoone
// (the white 1930s beach house; Club Sunset to the land, the Lounge at its east end: Martin's shots of 8 Dec 2026)
function* rannahoone(world, group, shadows) {
  const K = kit(world, group, shadows, SMOOTH), { p, face, bar, rail, drum } = K;
  const S = [-0.46, 0.89], N = [0.46, -0.89], W = [-0.89, -0.46], E = [0.89, 0.46], yawE = Math.atan2(-E[1], E[0]);
  const a = [2840.7, 3289.3], b = [2887.8, 3313.6], gy = K.ground(a, b, S), F = 5.75;
  const on = (q, k) => [q[0] + E[0] * k, q[1] + E[1] * k];
  // the sea side: the murals' bays below, the plain bays at the east end; the gallery of portholes over them
  face(a, on(a, 35.2), S, gy - 0.05, 'rhm'); face(on(a, 35.2), b, S, gy - 0.05, 'rhd');
  face(a, on(a, 48), S, F, 'rhp'); face(on(a, 48), on(a, 51), S, F, 'rhl'); face(on(a, 51), b, S, F, 'rhp');
  bar(a, b, S, 1.0, F - 0.16, F, 2.0, WHITE); rail(a, b, S, 1.95, F, 0xe9e7e0, 1.0);
  for (let k = 0; k <= 8; k++) p.box(0.22, F - gy, 0.22, WHITE, a[0] + ((b[0] - a[0]) * k) / 8 + S[0] * 1.9, (F + gy) / 2, a[1] + ((b[1] - a[1]) * k) / 8 + S[1] * 1.9);
  bar(a, b, S, 0.9, 9.45, 9.7, 1.9, WHITE);                              // the roof's deep white edge over the gallery
  for (let k = 0; k <= 12; k++) p.box(0.18, 9.45 - F, 0.18, WHITE, a[0] + ((b[0] - a[0]) * k) / 12 + S[0] * 1.75, (F + 9.45) / 2, a[1] + ((b[1] - a[1]) * k) / 12 + S[1] * 1.75);
  // the clock on the east corner, looking along the beach
  {
    const c = [b[0] + S[0] * 1.6 + E[0] * 0.6, b[1] + S[1] * 1.6 + E[1] * 0.6], g = K.keep(new THREE.CylinderGeometry(0.48, 0.48, 0.1, 16).rotateZ(Math.PI / 2));
    p.add(g, 0xf7f6f2, c[0], 8.6, c[1], yawE); p.box(0.06, 0.6, 0.06, RAIL, c[0], 9.15, c[1]);
    p.box(0.03, 0.3, 0.03, 0x22262b, c[0] + E[0] * 0.06, 8.67, c[1] + E[1] * 0.06); p.box(0.03, 0.03, 0.38, 0x22262b, c[0] + E[0] * 0.06 + S[0] * 0.1, 8.6, c[1] + E[1] * 0.06 + S[1] * 0.1, yawE);
  }
  // the tall west end: glass upstairs and its round window to the sea, ribbon windows to the west
  face([2832.6, 3285.1], a, S, gy - 0.05, 'cafe'); face([2832.6, 3285.1], a, S, F - 0.2, 'rhw');
  face([2832.6, 3285.1], [2840.7, 3269.5], W, gy - 0.05, 'cafe'); face([2832.6, 3285.1], [2840.7, 3269.5], W, F - 0.6, 'rib'); face([2832.6, 3285.1], [2840.7, 3269.5], W, F + 2.4, 'rib');
  yield;
  // the land side: Club Sunset's porch by the tall block, the low wing's square windows, the kitchen wing
  {
    const l0 = [2848.3, 3268.4], l1 = [2883.7, 3286.8], g = K.ground(l0, l1, N), pe = on(l0, 8.8);
    face([2840.7, 3269.5], [2846.2, 3272.4], N, g - 0.05, 'snt');
    face(l0, pe, N, g - 0.05, 'snp');
    face(pe, l1, N, g - 0.05, 'snr');
    face([2883.7, 3286.8], [2895.6, 3263.8], W, g + 0.9, 'rib'); face([2896.3, 3283.2], [2904.1, 3268.2], E, g + 0.9, 'rib');
    // the porch: four white columns, its slab, the steps; the name on the roof; a flagpole
    for (let k = 0; k < 4; k++) { const q = on(l0, 1.0 + k * 2.27); p.box(0.3, 3.9, 0.3, WHITE, q[0] + N[0] * 2.3, g + 1.95, q[1] + N[1] * 2.3); }
    { const q = on(l0, 4.4); p.box(9.4, 0.32, 2.9, WHITE, q[0] + N[0] * 1.3, g + 4.06, q[1] + N[1] * 1.3, yawE); for (let k = 0; k < 3; k++) p.box(9.0, 0.17 * (3 - k), 0.45, 0xdedbd3, q[0] + N[0] * (2.8 + k * 0.4), g + 0.085 * (3 - k), q[1] + N[1] * (2.8 + k * 0.4), yawE); }
    { const q = on(l0, 4.4); for (const t of [0, Math.PI]) face([q[0] - E[0] * 1.5 + N[0] * (t ? 0.04 : -0.04), q[1] - E[1] * 1.5 + N[1] * (t ? 0.04 : -0.04)], [q[0] + E[0] * 1.5, q[1] + E[1] * 1.5], t ? N : S, 6.45, 'sns'); }
    { const q = on(l0, -1.2), fx = q[0] + N[0] * 4.5, fz = q[1] + N[1] * 4.5, fy = world.heightAt(fx, fz); p.box(0.1, 12, 0.1, 0xd5d7da, fx, fy + 6, fz); p.box(1.6, 1.0, 0.03, 0x6f86c9, fx + 0.82, fy + 11.3, fz); }
  }
  yield;
  // a round rod from point q to point r
  const up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3(), qq = new THREE.Quaternion();
  const rod = (q, r, t, hex) => {
    dir.set(r[0] - q[0], r[1] - q[1], r[2] - q[2]); const l = dir.length(); dir.normalize(); qq.setFromUnitVectors(up, dir);
    p.add(K.keep(new THREE.CylinderGeometry(t, t, l, 5).applyQuaternion(qq)), hex, (q[0] + r[0]) / 2, (q[1] + r[1]) / 2, (q[2] + r[2]) / 2);
  };
  // the square before it: three curved purple lamps over a wooden bench on its deck, two little stone elephants
  {
    const c = [2857.0, 3256.0], g = world.heightAt(...c);
    for (const [dx, dz, h, lean] of [[-2.4, 0.4, 7.2, 0.9], [-0.9, 1.2, 6.2, -0.7], [1.2, 0.2, 7.6, 1.2]]) {
      let q = [c[0] + dx, g, c[1] + dz];
      for (let k = 1; k <= 6; k++) { const t = k / 6, r = [c[0] + dx + lean * t * t * E[0], g + h * t, c[1] + dz + lean * t * t * E[1]]; rod(q, r, 0.07, 0x5b4a78); q = r; }
      p.add(K.keep(new THREE.CylinderGeometry(0.45, 0.25, 0.14, 10)), 0x5b4a78, q[0] + E[0] * 0.3, q[1], q[2] + E[1] * 0.3);
    }
    p.box(3.8, 0.12, 2.6, WOOD, c[0], g + 0.06, c[1] + 3.2, yawE); p.box(2.4, 0.45, 0.6, 0x7a5a46, c[0], g + 0.35, c[1] + 3.2, yawE); p.box(2.4, 0.5, 0.1, 0x7a5a46, c[0] - S[0] * 0.3, g + 0.75, c[1] + 3.2 - S[1] * 0.3, yawE);
    for (const [dx, dz, s] of [[4.6, 6.2, 1], [5.4, 7.0, 0.8]]) {
      const x = c[0] + dx, z = c[1] + dz, y = world.heightAt(x, z);
      p.box(0.9 * s, 0.6 * s, 0.6 * s, 0x9a9690, x, y + 0.45 * s, z, yawE); p.box(0.45 * s, 0.45 * s, 0.4 * s, 0x9a9690, x + E[0] * 0.55 * s, y + 0.75 * s, z + E[1] * 0.55 * s, yawE);
      p.box(0.12 * s, 0.5 * s, 0.12 * s, 0x9a9690, x + E[0] * 0.82 * s, y + 0.5 * s, z + E[1] * 0.82 * s); p.box(0.06 * s, 0.42 * s, 0.4 * s, 0x8c8882, x + E[0] * 0.5 * s, y + 0.8 * s, z + E[1] * 0.5 * s, yawE);
      for (const [u, v] of [[-0.3, -0.2], [-0.3, 0.2], [0.3, -0.2], [0.3, 0.2]]) p.box(0.16 * s, 0.3 * s, 0.16 * s, 0x9a9690, x + (E[0] * u + S[0] * v) * s, y + 0.15 * s, z + (E[1] * u + S[1] * v) * s);
    }
  }
  yield;
  // the wooden deck on the sand before the café, its rail to the sea
  {
    const d0 = [2852, 3295.2], d1 = [2887.8, 3313.6];
    bar(d0, d1, S, 6.2, gy - 0.5, gy + 0.22, 8.4, WOOD);
    rail(d0, d1, S, 10.3, gy + 0.22, 0xe9e7e0, 1.0);
    K.solids.push({ x: (d0[0] + d1[0]) / 2 + S[0] * 6.2, z: (d0[1] + d1[1]) / 2 + S[1] * 6.2, yaw: Math.atan2(-0.46, 0.89), hx: 20.1, hz: 4.2, tall: 0.25, low: true });
  }
  // the mushroom: its stem under the round platform, a thick rim, a ring rail on top, the spiral stair up to it, the
  // round terrace at its foot with its own rail
  {
    const c = [2840.1, 3296.3], g0 = world.heightAt(c[0], c[1] + 9), top = 5.26;
    p.add(K.keep(new THREE.CylinderGeometry(1.9, 0.75, top - 0.3 - g0, 14)), WHITE, c[0], (top - 0.3 + g0) / 2, c[1]);
    p.add(K.keep(new THREE.CylinderGeometry(0.9, 0.9, 0.5, 14)), 0x5d636b, c[0], g0 + 0.85, c[1]);
    drum(c, S, 7.45, top - 0.45, top, WHITE2, { arc: Math.PI * 2, seg: 24 });          // the platform, thick at its edge
    drum(c, S, 7.3, top + 1.0, top + 1.06, 0xe9e7e0, { open: true, arc: Math.PI * 2, seg: 24 });
    drum(c, S, 7.3, top + 0.5, top + 0.53, 0xe9e7e0, { open: true, arc: Math.PI * 2, seg: 24 });
    for (let k = 0; k < 18; k++) p.box(0.05, 1.05, 0.05, 0xe9e7e0, c[0] + Math.sin(k * 0.349) * 7.3, top + 0.52, c[1] + Math.cos(k * 0.349) * 7.3);
    // the spiral stair between the platform and the tall block
    const st = [c[0] + N[0] * 4 + W[0] * 7, c[1] + N[1] * 4 + W[1] * 7], gs = world.heightAt(...st), steps = 18;
    p.box(0.22, top + 1.2 - gs, 0.22, WHITE, st[0], (top + 1.2 + gs) / 2, st[1]);
    for (let k = 0; k < steps; k++) {
      const t = (k / steps) * Math.PI * 1.7 + 0.4, y = gs + ((k + 1) * (top - gs)) / steps;
      p.box(1.25, 0.08, 0.38, 0xf1efe9, st[0] + Math.cos(t) * 0.68, y, st[1] + Math.sin(t) * 0.68, -t);
      if (k % 2 === 0) p.box(0.04, 1.0, 0.04, 0xe9e7e0, st[0] + Math.cos(t) * 1.3, y + 0.5, st[1] + Math.sin(t) * 1.3);
    }
    drum(st, S, 1.32, top + 0.95, top + 1.0, 0xe9e7e0, { open: true, arc: Math.PI * 2, seg: 10 });
    drum(c, S, 11.5, g0 - 0.5, g0 + 0.6, 0xdcd8ce, { arc: Math.PI * 1.25, seg: 20 });
    drum(c, S, 11.35, g0 + 1.5, g0 + 1.55, 0xe9e7e0, { open: true, arc: Math.PI * 1.25, seg: 20 });
    drum(c, S, 11.35, g0 + 1.05, g0 + 1.08, 0xe9e7e0, { open: true, arc: Math.PI * 1.25, seg: 20 });
    for (let k = -9; k <= 9; k++) { const t = Math.atan2(S[0], S[1]) + k * 0.218; p.box(0.05, 0.95, 0.05, 0xe9e7e0, c[0] + Math.sin(t) * 11.35, g0 + 1.08, c[1] + Math.cos(t) * 11.35); }
    K.solids.push({ x: c[0], z: c[1], yaw: 0, hx: 0.8, hz: 0.8, tall: 4 });
    K.solids.push({ x: st[0], z: st[1], yaw: 0, hx: 0.25, hz: 0.25, tall: 4 });
  }
  yield;
  // the long white row of changing cabins east of it: doors along the beach side, the lifeguards' block at its end
  {
    const q0 = [2908.5, 3313.3], q1 = [2956.2, 3338.0], g1 = K.ground(q0, q1, S);
    for (let k = 0; k < 20; k++) {
      const f = (k + 0.5) / 20, x = q0[0] + (q1[0] - q0[0]) * f + S[0] * 0.05, z = q0[1] + (q1[1] - q0[1]) * f + S[1] * 0.05;
      p.box(0.95, 2.1, 0.06, k % 2 ? 0x9fb6cc : 0xc9d6e2, x, g1 + 1.1, z, Math.atan2(-0.46, 0.89));
    }
    face([2961.1, 3349.2], [2968.0, 3335.9], E, g1 + 0.6, 'rib'); face([2952.6, 3344.9], [2961.1, 3349.2], S, g1 + 0.6, 'rib');
    const fx = 2964.5, fz = 3349.5, fy = world.heightAt(fx, fz);
    p.box(0.1, 13, 0.1, 0xd5d7da, fx, fy + 6.5, fz); p.box(1.5, 0.9, 0.03, 0x9fc7a0, fx + 0.78, fy + 12.4, fz);
  }
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ the sand
// Beach details (Martin's photos, 8 Dec 2026): the lifeguards' red towers (white cabin, red side board, red stair, a
// slatted roof, the day's flag), white changing booths with blue doors, the yellow and red picnic sets ("ladybug"
// benches), volleyball nets on yellow posts before the Rannahoone, and at the east end the striped boat-trip kiosk
// on its paved square with the compass disc, the round flower planters and the beach bar's umbrellas.
// All in one Parts mesh a site (a few hundred boxes), the kiosk's sign the only painted cell.
const RED = 0xc9615a, YEL = 0xe6c95c, BLUE = 0x6f93c8;
function* sands(world, group, shadows, spec) {
  const K = kit(world, group, shadows), { p } = K;
  const E = [0.89, 0.46], S = [-0.46, 0.89], yawE = Math.atan2(-E[1], E[0]);
  // a frame at (x, z) whose a runs along the beach and s to the sea
  const fr = (x, z, turn = 0) => {
    const c = Math.cos(turn), sn = Math.sin(turn), u = [E[0] * c - S[0] * sn, E[1] * c - S[1] * sn], n = [S[0] * c + E[0] * sn, S[1] * c + E[1] * sn];
    const g = world.heightAt(x, z), yaw = Math.atan2(-u[1], u[0]);
    const at = (a, s) => [x + u[0] * a + n[0] * s, z + u[1] * a + n[1] * s];
    const box = (w, h, d, hex, a, y, s) => { const q = at(a, s); p.box(w, h, d, hex, q[0], g + y, q[1], yaw); };
    return { g, at, box, yaw, u, n };
  };
  for (const [x, z] of spec.towers || []) {
    const { g, box, at } = fr(x, z), F = 3.1, C = 0xf2f0ea;
    for (const a of [-1.15, 1.15]) for (const s of [-1.15, 1.15]) {
      box(0.12, F, 0.12, RED, a, F / 2, s); const q = at(a, s); K.solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.12, hz: 0.12, tall: 3 });
    }
    for (const y of [0.9, 2.0]) { box(2.42, 0.08, 0.08, RED, 0, y, -1.15); box(2.42, 0.08, 0.08, RED, 0, y, 1.15); box(0.08, 0.08, 2.42, RED, -1.15, y, 0); }
    box(2.7, 0.14, 3.3, RED, 0, F, 0.3);                                  // the floor, reaching out to the sea as a balcony
    box(2.3, 2.25, 2.0, C, 0, F + 1.2, -0.25);                            // the white cabin
    box(0.95, 1.05, 0.04, GLASS, -0.55, F + 1.55, 0.77); box(0.95, 1.05, 0.04, GLASS, 0.55, F + 1.55, 0.77);
    box(0.04, 0.9, 1.3, GLASS, -1.17, F + 1.6, -0.25);
    box(0.08, F + 2.3, 2.3, RED, 1.2, (F + 2.3) / 2 + 0.15, -0.2);       // the tall red board on its east side
    box(1.4, 0.45, 0.05, 0xf4f2ec, -0.4, F + 0.45, 1.97);                 // the day's board on the rail
    for (const a of [-1.3, 1.3]) box(0.05, 1.0, 0.05, RED, a, F + 0.55, 1.95);
    box(2.65, 0.05, 0.05, RED, 0, F + 1.05, 1.95); box(0.05, 0.05, 1.0, RED, -1.3, F + 1.05, 1.45);
    for (const a of [-1.2, 1.2]) for (const s of [-1.25, 0.75]) box(0.07, 0.75, 0.07, RED, a, F + 2.7, s);
    box(3.2, 0.1, 3.4, RED, 0, F + 3.12, -0.25);                          // the slatted roof
    for (let k = 0; k < 6; k++) box(3.2, 0.12, 0.07, 0xb75751, 0, F + 3.02, -1.8 + k * 0.62);
    for (let k = 0; k < 13; k++) box(0.8, 0.05, 0.26, RED, -1.95, F - 0.24 * (k + 1) + 0.05, -1.3 - k * 0.24); // the stair down to the land
    for (const a of [-2.35, -1.55]) { box(0.05, 1.0, 0.05, RED, a, F + 0.5, -1.2); box(0.05, 1.0, 0.05, RED, a, 1.0, -4.3); }
    { const q = at(1.25, -1.35); p.box(0.07, 6.5, 0.07, 0xd5d7da, q[0], g + F + 3.25, q[1]); p.box(1.1, 0.7, 0.03, 0xe8d36a, q[0] + 0.57, g + F + 6.0, q[1]); }
    yield;
  }
  // changing booths: white, a blue door on the land side and a blue band under the roof
  for (const [x, z, t] of spec.booths || []) {
    const { box } = fr(x, z, t || 0);
    box(1.2, 2.0, 1.2, 0xf3f1eb, 0, 1.0, 0); box(0.8, 1.75, 0.04, BLUE, 0, 0.95, -0.62); box(1.26, 0.18, 1.26, BLUE, 0, 2.0, 0);
  }
  // the yellow picnic sets on red frames
  for (const [x, z, t] of spec.benches || []) {
    const { box } = fr(x, z, t || 0);
    box(1.8, 0.05, 0.75, YEL, 0, 0.76, 0); for (const s of [-0.62, 0.62]) box(1.8, 0.05, 0.3, YEL, 0, 0.45, s);
    for (const a of [-0.75, 0.75]) { box(0.06, 0.74, 0.06, RED, a, 0.37, 0); box(0.06, 0.06, 1.55, RED, a, 0.42, 0); box(0.06, 0.06, 1.4, RED, a, 0.04, 0); }
  }
  yield;
  // volleyball nets on yellow posts, the court's rope on the sand
  for (const [x, z, t] of spec.nets || []) {
    const { box, at, g } = fr(x, z, t || 0);
    for (const a of [-5, 5]) { box(0.11, 2.6, 0.11, YEL, a, 1.3, 0); const q = at(a, 0); K.solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.08, hz: 0.08, tall: 2.6 }); }
    box(9.5, 0.07, 0.025, 0xf6f5f1, 0, 2.4, 0); box(9.5, 0.04, 0.02, 0xf6f5f1, 0, 1.45, 0);
    for (let k = 1; k < 4; k++) box(9.5, 0.012, 0.012, 0x4a4f57, 0, 1.45 + k * 0.24, 0);
    for (let k = -18; k <= 18; k++) box(0.012, 0.95, 0.012, 0x4a4f57, k * 0.25, 1.92, 0);
    for (const s of [-8, 8]) box(8.2, 0.025, 0.05, 0x2f6f9a, 0, 0.01, s); for (const a of [-4.1, 4.1]) box(0.05, 0.025, 16, 0x2f6f9a, a, 0.01, 0);
    void g;
  }
  yield;
  // the square at the promenade's east end: the curved kiosk round its east side (concave to the square, its north end
  // the boat-trip board), the flat round pavings with their flower towers, white umbrellas and a table set
  if (spec.square) {
    const q = spec.square, [cx, cz] = q.c, r0 = q.r, r1 = q.r + 3.4, n = 8, gy = world.heightAt(cx + r0, cz);
    const pt = (r, t) => [cx + Math.cos(t) * r, cz + Math.sin(t) * r];
    for (let k = 0; k < n; k++) {
      const t0 = q.t0 + ((q.t1 - q.t0) * k) / n, t1 = q.t0 + ((q.t1 - q.t0) * (k + 1)) / n, tm = (t0 + t1) / 2;
      const a = pt(r0, t0), b = pt(r0, t1), o0 = pt(r1, t0), o1 = pt(r1, t1), m = pt((r0 + r1) / 2, tm), inw = [-Math.cos(tm), -Math.sin(tm)];
      const w = Math.hypot(o1[0] - o0[0], o1[1] - o0[1]) + 0.1, yaw = Math.atan2(-Math.cos(tm), -Math.sin(tm));
      p.box(w, 2.9, r1 - r0, 0xf1efe9, m[0], gy + 1.45, m[1], yaw);
      p.box(w + 0.3, 0.16, r1 - r0 + 0.9, 0xe9e7e0, m[0] + inw[0] * 0.3, gy + 2.98, m[1] + inw[1] * 0.3, yaw);
      K.face(a, b, inw, gy - 0.02, k === 0 ? 'kib' : k === 2 || k === 3 || k === 5 ? 'kiw' : 'kis');
      K.face(o0, o1, [-inw[0], -inw[1]], gy - 0.02, 'kis');
      if (k % 2 === 0) K.solids.push({ x: m[0], z: m[1], yaw: 0, hx: 1.7, hz: 1.7, tall: 3 });
    }
    const blob = K.keep(new THREE.IcosahedronGeometry(0.17, 0));
    for (const [x, z, flowers] of q.discs) {
      const g = world.heightAt(x, z);
      p.add(K.keep(new THREE.CylinderGeometry(3.3, 3.3, 0.1, 28)), 0xd9d5cd, x, g + 0.05, z);
      if (flowers) {
        // the petunia tower: a dark stand, clusters of white and red flowers round it, narrower to the top
        p.add(K.keep(new THREE.CylinderGeometry(0.3, 0.45, 1.3, 8)), 0x4f4a44, x, g + 0.7, z);
        for (let k = 0; k < 70; k++) {
          const h = (k % 10) / 10, t = k * 2.39996, rr = 0.62 - h * 0.32, red = Math.sin(t * 0.5 + h * 3) > 0.15;
          p.add(blob, red ? 0xd8545a : 0xf6f3ee, x + Math.cos(t) * rr, g + 0.25 + h * 1.35, z + Math.sin(t) * rr);
        }
        K.solids.push({ x, z, yaw: 0, hx: 0.6, hz: 0.6, tall: 1.6 });
      } else if (!flowers) {
        p.add(K.keep(new THREE.CylinderGeometry(0.4, 0.4, 0.04, 12)), 0x5d4535, x, g + 0.78, z); p.box(0.06, 0.7, 0.06, 0x5d4535, x, g + 0.43, z);
        for (let k = 0; k < 4; k++) { const t = k * Math.PI / 2 + 0.4, sx = x + Math.cos(t) * 0.85, sz = z + Math.sin(t) * 0.85; p.box(0.45, 0.04, 0.45, 0x5d4535, sx, g + 0.48, sz, t); p.box(0.45, 0.5, 0.04, 0x5d4535, sx + Math.cos(t) * 0.22, g + 0.75, sz + Math.sin(t) * 0.22, t + Math.PI / 2); }
      }
    }
    for (const [x, z] of q.umbrellas) {
      const g = world.heightAt(x, z);
      p.box(0.06, 2.4, 0.06, 0xeeeeea, x, g + 1.2, z);
      p.add(K.keep(new THREE.CylinderGeometry(0.05, 1.5, 0.5, 8, 1, true)), 0xf3f1ec, x, g + 2.3, z);
    }
  }
  yield* K.finish();
}

const SITES = [
  { name: 'rannahotell', at: [3125, 3352], build: rannahotell },
  { name: 'mudaravila', at: [2700, 3130], build: mudaravila },
  { name: 'rannahoone', at: [2880, 3295], build: rannahoone },
  // the sand: [x, z] or [x, z, turn]; spots read off the Land Board's air photo of May 2023 (booths and picnic sets
  // stand where it shows small things on the sand, volleyball nets where Martin's photo has them, before the Rannahoone)
  { name: 'sand west', at: [2700, 3280], build: (w, g, sh) => sands(w, g, sh, {
    towers: [[2688, 3274]], booths: [[2702.5, 3286], [2739, 3304]], benches: [[2716, 3294], [2719, 3255, 0.3], [2710, 3264]],
  }) },
  { name: 'sand mid', at: [2890, 3360], build: (w, g, sh) => sands(w, g, sh, {
    nets: [[2824.2, 3316.9], [2838.5, 3324.2]],
    booths: [[2820.9, 3341.9], [2853.8, 3355.9], [2888.1, 3372.2], [2931.3, 3391.3], [2975.6, 3410.6]],
    benches: [[2835, 3348.1], [2870.9, 3363.8], [2906.9, 3380.9], [2952.2, 3399.7]],
  }) },
  { name: 'sand east', at: [3300, 3530], build: (w, g, sh) => sands(w, g, sh, {
    towers: [[3191, 3496]],
    booths: [[3161.6, 3489.7], [3225, 3517], [3267, 3536], [3319, 3561], [3369, 3579]],
    benches: [[3204.7, 3507.5], [3250, 3528], [3294, 3546], [3350, 3571.5], [3387.5, 3587]],
    square: { c: [3414, 3566], r: 15.6, t0: -0.98, t1: 0.8, discs: [[3413.5, 3561, true], [3412, 3568.5, false], [3416, 3576, true]], umbrellas: [[3420.5, 3555.2], [3407.5, 3570.5]] },
  }) },
];

// the map's own things that stood where the beach details now are (Mapillary read the lifeguard tower as a lamp and a
// booth as a cabinet)
const SAND_CLEAR = [[3193.6, 3495.8], [3226.4, 3515.5]];
export function sandClear(data) {
  const out = new Set();
  for (const [key, arr] of Object.entries(data.sectors)) {
    if (key !== '6_6') continue;
    for (let k = 0; k < arr.length; k += data.stride) if (SAND_CLEAR.some(([x, z]) => Math.hypot(arr[k + 1] - x, arr[k + 2] - z) < 2)) out.add(`${key}:${k / data.stride}`);
  }
  return out;
}

export function createBeach(scene, world, { shadows = true } = {}) {
  const sites = SITES.map((s) => ({ ...s, built: false, group: null }));
  return {
    info: () => sites.map((s) => [s.name, s.built]),
    update(car) {
      if (!car) return;
      for (const s of sites) {
        if (s.built || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 450 || !world.ready(...s.at)) continue;
        s.built = true;
        s.group = still(new THREE.Group());
        scene.add(s.group);
        jobs.add(function* () { yield* s.build(world, s.group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
