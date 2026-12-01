// Kopli liinid and its seaside promenade, Tallinn (Martin, 30 Nov 2026: "high quality interpretation of the kopli
// liinide rannapromenaad. also the houses that lead to it (sepa tn)", with his Street View shots of May 2021 (the
// promenade) and July 2024 (Sepa tn 20, 29, 35) and a slanted air photo of the whole block). Tallinn only.
//
// Read from those, the Land Board's 2025 air photo (measured only, never pasted) and OpenStreetMap's outlines:
//  - the eighteen houses of the old Russo-Balt workers' lines, in four rows between the lanes, each 21 by 15 m:
//    the dark timber blocks of three storeys built in their old shape (upright black boards, white windows, the
//    glazed box in the front of the roof, balconies on the garden side, a terrace below), and the restored wooden
//    ones of two storeys: yellow and green weatherboards with white trim and the red brick stair bay at the door,
//    white ones, and the red brick one at the north end; blue-grey metal hip roofs, the yellow and white ones with a
//    flat top, white chimneys. The four at the south end turn their long front to Liinivahe. The map's LOD2 blocks
//    of them are hidden (their footprints stay solid).
//  - the three lanes: Sepa (bays of red brick in a row along the houses and on an island, white lines, the grass
//    verge with young staked trees and lamps, red brick crossings to the doors and through the gaps, the zebra), the
//    middle lane (3. liin: two rows of bays round oval grass islands either side of its pale stone middle) and the
//    west one (4. liin: red brick from edge to edge, little green islands); the pale pavements along the houses and
//    the black fences closing the gardens between them.
//  - the promenade (Kopli liinide rannapromenaad): the shore path laid where it really runs (the map had it
//    straight), red brick at its crossings, the wooden steps down to the beach, the pink granite boulders on the
//    slope and along the waterline (the car feels them as stones), the playground (sand, the long rusty edge along
//    the path, the slide off its mound, the red swings and rope pyramid), black lamp masts with flat heads,
//    benches and bins, the red brick square at the end of Sepa with its grey slabs, the white pump house.
//  - across Sepa (Martin, 30 Nov: "the left hand side buildings"), Sepa 18, 20 and 24: three six-storey blocks of
//    flats, dark red brick to the street (windows in pairs, loggias at the corners and up the middle over the
//    door), rusty orange steel panels behind, the top floor set back behind glass rails with brown-framed glass boxes
//    out to the edge, balconies stacked on the ends; the pavement, the verge with its trees and bays, the low hedges
//    and the steps to the doors; the old brick chimney behind them. From his shots, the 2024 slanted air photos and
//    the LOD2 blocks' own steps (those blocks hidden).
// Parked cars in the bays: KL_CARS (src/world/parked.js).
// Built in small steps through the work queue when the car comes within 450 m; the trees and what stops a car are
// known from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { setHouseColours, streetKit } from '../streetkit.js';
import { areaKit, frame, cellKit } from '../handbuilt.js';
import { flatPaint } from './culture.js';
import { rockGeometry } from '../raadipark.js';

// ---------------------------------------------------------------- the frame: s along the lanes (north, to the sea), v across (east)
const O = [-9640, 150], F = frame(O, [0.2656, -0.96408]);
const L = F.at, YAW = F.YAW;
const SEC = '-14_1', SX0 = -9760, SZ0 = -160;
const CENTRE = L(40, -10);

// ---------------------------------------------------------------- the houses
// [s0, s1, v0, v1, kind, front (the long side to the lane or street), LOD2 base]
const HOUSES = [
  [-60.8, -45.0, -73.5, -51.8, 'white', 's0', 319], [-35.7, -14.5, -74.2, -59.0, 'dark', 'v0', 343], [-2.8, 18.4, -74.1, -59.0, 'dark', 'v0', 310], [25.5, 46.7, -73.7, -58.5, 'dark', 'v0', 282],
  [-61.0, -45.1, -36.6, -15.0, 'white', 's0', 371], [-34.3, -13.0, -30.5, -15.3, 'dark', 'v1', 334], [-3.5, 17.7, -30.2, -15.0, 'yellow', 'v1', 326], [27.9, 49.6, -29.9, -14.6, 'green', 'v1', 288],
  [-61.0, -45.1, 5.4, 27.0, 'white', 's0', 469], [-36.0, -13.1, 5.1, 20.2, 'white', 'v0', 423], [-3.0, 18.2, 5.5, 20.7, 'dark', 'v0', 338], [27.8, 49.0, 5.6, 20.8, 'dark', 'v0', 321], [59.4, 81.0, 4.7, 20.9, 'brick', 'v0', 273],
  [-60.8, -45.6, 42.0, 63.5, 'yellow', 's0', 516], [-35.2, -13.5, 49.1, 64.1, 'green', 'v1', 464], [-4.2, 17.4, 48.6, 63.5, 'dark', 'v1', 431], [27.6, 49.2, 48.9, 63.8, 'dark', 'v1', 408], [59.5, 81.1, 48.4, 63.4, 'dark', 'v1', 349],
];
const LOOK = {
  dark: { eave: 9.3, rise: 4.4, deck: 1, roof: 0x5f6974, trim: 0x2c2c2e, chim: 0x3a3c40, floors: 3 },
  yellow: { eave: 7.1, rise: 4.0, deck: 0.72, roof: 0x7488a0, trim: 0xf1efe8, chim: 0xeeece6, floors: 2, boards: [214, 176, 62] },
  green: { eave: 7.1, rise: 4.2, deck: 1, roof: 0x7488a0, trim: 0xf1efe8, chim: 0xeeece6, floors: 2, boards: [108, 128, 80] },
  white: { eave: 7.1, rise: 3.8, deck: 0.7, roof: 0xb9c0c8, trim: 0xf6f5f1, chim: 0xeeece6, floors: 2, boards: [232, 231, 226] },
  brick: { eave: 7.1, rise: 4.0, deck: 1, roof: 0x6f8196, trim: 0xe8e2d6, chim: 0x8c4a38, floors: 2 },
};
// the gaps between houses along a lane: [s0, s1, v of the house fronts] (a fence with a gate in each)
const GAPS = [];
for (const [col, v] of [[0, -74.1], [1, -15.0], [2, 5.4], [3, 63.9]]) {
  const row = HOUSES.filter((h) => h[5][0] === 'v' && Math.abs((h[5] === 'v0' ? h[2] : h[3]) - v) < 1.5);
  row.sort((a, b) => a[0] - b[0]);
  for (let i = 0; i + 1 < row.length; i++) GAPS.push([row[i][1], row[i + 1][0], v, col]);
}

// ---------------------------------------------------------------- the lanes
// Sepa: pavement 63.9..66.3, verge ..69.8, bays ..74.6 (a row along the houses), the aisle, the island's bays
// 81.6..86.4, the street
const SEPA = { s0: -44, s1: 83 };
const SEPA_WIDE = [[-10.1, -7.6], [21.3, 23.8], [53.2, 55.7]];           // red brick through the verge and the bays
const SEPA_DOOR = [-24.35, 6.6, 38.4, 70.3];                             // to the doors: narrow, the verge only
const SEPA_ISLE = [[-48, 21.3], [23.8, 48.5], [59.5, 68]];               // the island's bays (grass between and at its ends)
const SEPA_TREES = [-40.5, -28, -17, -2, 14, 29.5, 45, 61, 77];
const SEPA_LAMPS = [-35, -4.5, 27, 58.5];
// 3. liin: islands every 10.4 m either side of the stone middle
const MID = { s0: -44, s1: 80, isles: [], vw: -10.05, ve: 0.65 };
for (let s = -40.5; s < 78; s += 10.4) MID.isles.push(s);
// 4. liin: red brick from -86.3 to -76.4, pavement to the houses
const WEST = { s0: -58, s1: 47, isles: [-45, -36, -15, -2.5, 15, 34] };

// ---------------------------------------------------------------- the promenade
// the shore path as it runs (2025 air photo), [s, v]
const PATH = [[44.6, -120], [50.4, -100], [55, -90], [61, -80], [68.5, -70], [78, -60], [84, -50], [87.3, -40], [90.4, -30], [94.6, -20],
  [98, -9], [105.6, 1.25], [111.9, 11.7], [119, 22], [126.5, 32.5], [133.75, 43], [142, 53], [147, 61.7], [151.5, 70], [155.5, 82], [159, 95]];
const PATH_W = 3.2;
const CROSSINGS = [[54.2, -95.5, 3.2], [86.6, -44, 3.0], [105.2, 2.5, 3.0], [127, 37, 4.0], [148.5, 66, 4.0]];       // red brick squares [s, v, size]
// a point d metres along the path, the path's direction there, and its land side (south of it)
const PATH_LEN = [0];
for (let i = 1; i < PATH.length; i++) PATH_LEN.push(PATH_LEN[i - 1] + Math.hypot(PATH[i][0] - PATH[i - 1][0], PATH[i][1] - PATH[i - 1][1]));
function onPath(d, off = 0) {
  let i = 1;
  while (i < PATH.length - 1 && PATH_LEN[i] < d) i++;
  const a = PATH[i - 1], b = PATH[i], l = PATH_LEN[i] - PATH_LEN[i - 1], t = (d - PATH_LEN[i - 1]) / l, ds = (b[0] - a[0]) / l, dv = (b[1] - a[1]) / l;
  return { s: a[0] + (b[0] - a[0]) * t - dv * off, v: a[1] + (b[1] - a[1]) * t + ds * off, ds, dv };
}
// lamp masts on its land side every 27 m
const MASTS = [];
for (let d = 12; d < PATH_LEN[PATH_LEN.length - 1] - 5; d += 27) { const q = onPath(d, 2.3); MASTS.push([q.s, q.v]); }
// the wooden steps down to the beach: [s, v] of the top, [ds, dv] down the slope, count
const STEPS = [[[131.2, 33.4], [0.69, -0.72], 8], [[150.4, 66.2], [1, 0], 7]];
// boulders [s, v, r]: on the slope by the steps, along the waterline, a few on the grass
const ROCKS = [
  [134.5, 24.6, 1.1], [136.2, 26.6, 0.85], [133.6, 27.9, 0.7], [135.2, 21.8, 0.9], [138.7, 28.6, 0.75],
  [128.5, 77.5, 1.05], [121.5, 58.6, 0.55], [117.2, 79.2, 0.5], [99.5, -14.5, 0.75], [76.2, -66.8, 0.6],
];
// along the waterline: [s, v] every few metres, sizes from the seed
const SHORE = [[66, -122], [72, -105], [78, -90], [84, -76], [90, -62], [96, -48], [101, -36], [106, -24], [111, -12], [117, 0], [123, 10], [129, 19], [137, 28], [144, 37], [151, 46], [158, 55], [163, 66], [167, 78]];
// the playground: sand, its grass triangles, the long edge along the path, the mound with the slide, swings, pyramid
const SAND = [[130, 38.4], [144.5, 58.6], [112, 61], [108.5, 38]];
const SAND_GRASS = [[[123.5, 39.2], [111.5, 39.2], [111.5, 47.5]], [[141, 61], [122.5, 61], [124.5, 53]]];
const EDGE = [[130.6, 38.6], [140.6, 52]];
const MOUND = [133, 47, 3.0, 0.95];   // s, v, radius, height: a smooth dome a car rides over (1 Dec)
const SWING = [118.5, 52.6];
const PYRAMID = [114.8, 43.6];
// the square at the end of Sepa
const SQUARE = { s0: 121, s1: 133, v0: 66.5, v1: 88 };

// ---------------------------------------------------------------- across Sepa: the three blocks of flats
// the LOD2 block's outline, its top floor's front in pieces [s0, s1, v of its face] (where the top floor stands
// back from the street the rest is a terrace behind a glass rail)
const BLOCKS = [
  { base: 484, s0: -60.19, s1: -24.35, v0: 101.17, v1: 115.35,
    top: [[-60.19, -57.1, 105.0], [-57.1, -46.0, 103.0], [-46.0, -39.1, 101.17], [-39.1, -27.8, 103.0], [-27.8, -24.35, 105.0]] },
  { base: 455, s0: -7.04, s1: 28.79, v0: 101.19, v1: 115.36,
    top: [[-7.04, -3.4, 104.7], [-3.4, -0.4, 102.5], [-0.4, 7.6, 103.4], [7.6, 14.5, 101.19], [14.5, 25.8, 103.2], [25.8, 28.79, 105.1]] },
  { base: 252, s0: 43.78, s1: 79.74, v0: 101.65, v1: 115.72,
    top: [[43.78, 47.3, 104.8], [47.3, 50.5, 102.8], [50.5, 58.8, 103.6], [58.8, 65.3, 101.65], [65.3, 73.6, 103.6], [73.6, 76.7, 102.8], [76.7, 79.74, 105.1]] },
];
const BLK = { E: 17.2, T: 3.1, LEN: 35.9, END: 14.15, floors: [0.55, 3.6, 6.9, 10.2, 13.5] };
// the brick chimney of the old works behind Sepa 18: foot [s, v], radius at the foot and the top, height
const CHIMNEY = { s: -35.6, v: 158.7, r0: 2.2, r1: 1.5, hh: 35 };

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw)
const nose = (dv) => { const d = [F.V[0] * dv, F.V[1] * dv]; return Math.atan2(d[0], -d[1]); };
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['white', 'black', 'grey', 'silver', 'blue', 'black', 'white', 'grey', 'bmwred'];
  let seed = 77, k = 0;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  const put = (s, v, dv) => { const [x, z] = L(s, v); out.push([x, z, nose(dv) + (rnd() - 0.5) * 0.06, IDS[Math.floor(rnd() * IDS.length)], PAINTS[(k++ * 5) % PAINTS.length]]); };
  const free = (s) => !SEPA_WIDE.some(([a, b]) => s > a - 1.3 && s < b + 1.3);
  // Sepa, the row along the houses: nose to the houses mostly
  for (let s = SEPA.s0 + 1.25; s < SEPA.s1; s += 2.5) if (free(s) && rnd() < 0.42) put(s, 72.0, rnd() < 0.8 ? -1 : 1);
  // the island's bays, nose to the aisle
  for (const [a, b] of SEPA_ISLE) for (let s = a + 1.25; s < b - 1; s += 2.5) if (rnd() < 0.4) put(s, 84.2, -1);
  // 3. liin, both rows, nose to the houses
  for (const s0 of MID.isles) for (const j of [0, 1, 2]) {
    const s = s0 + 1.6 + 1.2 + j * 2.4;
    if (s > MID.s1 - 2) continue;
    if (rnd() < 0.36) put(s, -10.4, -1);
    if (rnd() < 0.36) put(s, 0.9, 1);
  }
  // 4. liin, along its edges
  for (let s = WEST.s0 + 4; s < WEST.s1 - 3; s += 5.6) {
    if (rnd() < 0.3) { const [x, z] = L(s, -85.0); out.push([x, z, Math.atan2(F.U[0], -F.U[1]), IDS[Math.floor(rnd() * IDS.length)], PAINTS[(k++ * 5) % PAINTS.length]]); }
    if (rnd() < 0.18 && !WEST.isles.some((q) => Math.abs(q - s) < 3)) { const [x, z] = L(s, -77.8); out.push([x, z, Math.atan2(-F.U[0], F.U[1]), IDS[Math.floor(rnd() * IDS.length)], PAINTS[(k++ * 5) % PAINTS.length]]); }
  }
  // the bays in the verge across Sepa, along the street
  for (let s = -6.5; s < 9; s += 5.6) if (rnd() < 0.6) { const [x, z] = L(s, 92.75); out.push([x, z, Math.atan2(F.U[0], -F.U[1]) + (rnd() - 0.5) * 0.04, IDS[Math.floor(rnd() * IDS.length)], PAINTS[(k++ * 5) % PAINTS.length]]); }
  // the car park at the end of Sepa
  for (let s = 89.25; s < 119; s += 2.5) { if (rnd() < 0.3) put(s, 72.6, -1); if (rnd() < 0.3) put(s, 83.6, 1); }
  return out;
}
export const KL_CARS = TALLINN ? cars() : [];

// ---------------------------------------------------------------- the map's own data
export function klVectors(vectors) {
  // the shore path: the map had it as a straight line, 9 m off at its west end; here it runs where it is
  const real = PATH.map(([s, v]) => L(s, v));
  const near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  const a = L(104.4, 2.2), b = L(71.9, -78.2);
  for (const r of vectors.roads) {
    if (r.type !== 'Rada' || r.pts.length < 4) continue;
    if (!r.pts.some((p) => near(p, a) < 3) || !r.pts.some((p) => near(p, b) < 3)) continue;
    r.pts = real; r.w = PATH_W;
    break;
  }
}

export function klWalls(walls) {
  if (!walls || !walls.sectors) return;
  // the houses are built here: the map's blocks of them go (their footprints stay solid)
  const list = HOUSES.map(([s0, s1, v0, v1, , , base]) => { const [x, z] = L((s0 + s1) / 2, (v0 + v1) / 2); return { base, x, z, hide: true, reach: 15 }; });
  for (const B of BLOCKS) { const [x, z] = L((B.s0 + B.s1) / 2, (B.v0 + B.v1) / 2); list.push({ base: B.base, x, z, hide: true, reach: 22 }); }
  // the pump house by the square: white, a grey roof
  list.push({ base: 300, x: -9495.5, z: 52.8, wall: 0xe9e8e3, roof: 0x8e959c, reach: 12, plain: true });
  setHouseColours(walls, SEC, SX0, SZ0, list);
}

// ---------------------------------------------------------------- facades
// cells for the wall pieces: painted once a kind, stretched along each wall of that kind
const LONG = 21.4, SHORT = 15.2, RIS = 3.4;
function paintWood(P, w, kind, side) {
  const Lk = LOOK[kind], E = Lk.eave, trim = '#f2f0e9';
  P.r(0, 0, w, 0.75, '#8d8984');
  P.r(0, 0.72, w, 0.8, '#6f6c68');
  if (kind === 'brick') { P.brick(0, 0.8, w, E, [146, 70, 52], 7); }
  else if (kind === 'white') { P.r(0, 0.8, w, E, '#ecebe6'); P.boards(0, 0.8, w, E, [236, 235, 230], 0.17); }
  else P.boards(0, 0.8, w, E, Lk.boards, 0.16);
  const T = kind === 'brick' ? '#e4ddd0' : trim;
  // corner boards, the band between the floors, the frieze under the eaves
  P.r(0, 0.8, 0.22, E, T); P.r(w - 0.22, 0.8, w, E, T);
  if (kind !== 'brick') P.r(0, 3.78, w, 3.94, T);
  P.r(0, E - 0.42, w, E, T);
  if (kind !== 'white') P.weather(0, 0.8, w, E, 0.35, kind.length + side.length);
  // the windows: six on a long wall (none in the middle of the front, where the brick stair bay stands), four on an end
  const n = side === 'side' ? 4 : 6, ww = 1.12, wh = 1.62;
  const xs = [];
  if (side === 'front') { const half = w / 2 - RIS / 2 - 0.4; for (let i = 0; i < 3; i++) { const x = 1.1 + (half - 1.6) * (i + 0.5) / 3 + 0.25; xs.push(x, w - x); } }
  else for (let i = 0; i < n; i++) xs.push(w * (i + 0.5) / n);
  for (const x of xs) for (const y of [1.55, 4.75]) {
    if (side === 'back' && y < 2 && Math.abs(x - w / 2) < 2) continue;
    P.win(x - ww / 2, y, x + ww / 2, y + wh, { frame: '#f6f4ee', glass: '#4b5a6b', fw: 0.07, T: true, surround: 0.13, sc: T, hood: 0.12, sill: 0.08 });
  }
  if (side === 'back') P.door(w / 2 - 0.6, w / 2 + 0.6, 2.3, kind === 'green' ? '#5b3f2c' : '#6b4b33', { frame: T, light: 0.4 });
  if (side === 'front' && (kind === 'white' || kind === 'brick')) {
    // (no brick bay: the door in the middle with its own windows over it)
    P.door(w / 2 - 0.75, w / 2 + 0.75, 2.55, kind === 'brick' ? '#5a3d2a' : '#53606b', { frame: T, light: 0.45 });
    P.win(w / 2 - 0.5, 4.75, w / 2 + 0.5, 4.75 + wh, { frame: '#f6f4ee', glass: '#4b5a6b', fw: 0.07, bars: 1, surround: 0.13, sc: T, hood: 0.12 });
  }
}
function paintRisalit(P, w, E) {
  P.r(0, 0, w, 0.75, '#8d8984');
  P.brick(0, 0.75, w, E + 1.6, [158, 76, 54], 3);
  // pale stone bands and the corners' quoins
  for (const y of [0.75, 3.8, E - 0.3]) P.r(0, y, w, y + 0.14, '#d8cdb8');
  for (let y = 0.9; y < E; y += 0.7) { P.r(0, y, 0.32, y + 0.34, '#c9bba3'); P.r(w - 0.32, y, w, y + 0.34, '#c9bba3'); }
  P.door(w / 2 - 0.72, w / 2 + 0.72, 2.6, '#5d3e28', { frame: '#e9e3d6', light: 0.5 });
  P.r(w / 2 - 1.0, 2.62, w / 2 + 1.0, 2.75, '#d8cdb8');
  P.win(w / 2 - 0.48, 4.3, w / 2 + 0.48, 6.0, { frame: '#f6f4ee', glass: '#4b5a6b', fw: 0.07, bars: 1, rails: 1, surround: 0.1, sc: '#d8cdb8', sill: 0.08 });
  P.win(w / 2 - 0.32, E + 0.15, w / 2 + 0.32, E + 0.95, { frame: '#f6f4ee', glass: '#4b5a6b', fw: 0.06, bars: 1, surround: 0.08, sc: '#d8cdb8', sill: 0.05 });
}
function paintDark(P, w, side) {
  const E = LOOK.dark.eave;
  P.r(0, 0, w, 0.55, '#3d3e40');
  P.boards(0, 0.55, w, E, [44, 43, 42], 0.15, true);
  P.r(0, E - 0.3, w, E, '#232324');
  const ww = 1.18, wh = 1.65, fl = [1.05, 4.05, 6.95];
  const winAt = (x, y, tall = false) => P.win(x - ww / 2, y, x + ww / 2, y + (tall ? 2.25 : wh), { frame: '#efeee9', glass: '#3c4855', fw: 0.08, bars: tall ? 0 : 1, sill: 0.05 });
  if (side === 'front') {
    // the door in the middle under the glazed column; two windows either side on each floor
    P.r(w / 2 - 0.95, 0, w / 2 + 0.95, 2.6, '#1f2022');
    P.grad(w / 2 - 0.8, 0.05, w / 2 + 0.8, 2.45, '#58687a', '#2b333c');
    P.r(w / 2 - 0.03, 0.05, w / 2 + 0.03, 2.45, '#1f2022');
    for (const y of fl.slice(1)) winAt(w / 2, y - 0.3, true);
    for (const x of [w * 0.12, w * 0.3, w * 0.7, w * 0.88]) for (const y of fl) winAt(x, y);
  } else if (side === 'back') {
    // balcony doors at the quarters, windows between
    for (const q of [0.22, 0.78]) for (const y of fl) { const x = w * q; P.r(x - 0.95, y - 0.5, x + 0.95, y + 1.85, '#1f2022'); P.grad(x - 0.85, y - 0.45, x + 0.85, y + 1.8, '#5f7084', '#2b333c'); P.r(x - 0.03, y - 0.45, x + 0.03, y + 1.8, '#efeee9'); }
    for (const x of [w * 0.06, w * 0.42, w * 0.58, w * 0.94]) for (const y of fl) winAt(x, y);
  } else for (const x of [w * 0.18, w * 0.5, w * 0.82]) for (const y of fl) winAt(x, y);
}

// the blocks across Sepa: the street side (x from its left end as seen from the street), the back, an end
const BRICK = [138, 98, 96];                 // (a pastel take on their dark red brick, 30 Nov: see src/world/pastel.js)
function blockFloors(P, w, band = true) {
  P.r(0, 0, w, BLK.floors[0], '#3d3e41');
  if (band) for (const y of BLK.floors.slice(1)) P.r(0, y - 0.09, w, y + 0.09, '#5a2c22');
  P.r(0, BLK.E - 0.32, w, BLK.E, '#37393c');
}
const bWin = (P, x0, y0, x1, y1, o = {}) => P.win(x0, y0, x1, y1, { frame: '#2a2b2d', glass: '#506576', fw: 0.07, bars: 1, sill: 0.06, sc: '#3a3b3e', ...o });
// a loggia: the dark room behind, its glass door and window, the glass rail in front; `fr` a wooden frame round it
function loggia(P, x0, x1, y, fr = null) {
  if (fr) P.r(x0 - 0.28, y - 0.12, x1 + 0.28, y + 3.05, fr);
  P.r(x0, y + 0.05, x1, y + 2.9, '#2a2523');
  const m = (x0 + x1) / 2;
  P.grad(x0 + 0.25, y + 0.15, m - 0.1, y + 2.6, '#61788a', '#2d3944');
  P.grad(m + 0.1, y + 1.0, x1 - 0.25, y + 2.6, '#61788a', '#2d3944');
  P.r(x0, y + 0.05, x1, y + 1.12, 'rgba(176,204,214,0.42)');
  P.r(x0, y + 1.08, x1, y + 1.14, '#2a2b2d');
}
function paintBlockFront(P, w) {
  P.brick(0, 0, w, BLK.E, BRICK, 11);
  blockFloors(P, w);
  const mid = w / 2 - 0.15;                                     // (the door and the column over it)
  BLK.floors.forEach((y, k) => {
    const up = k > 0, wy = up ? y + 0.75 : y + 0.6, wh = up ? 2.0 : 2.2;
    // the corner loggias (none at the foot: windows there)
    for (const [a, b] of [[0.45, 3.25], [w - 3.25, w - 0.45]]) up ? loggia(P, a, b, y) : bWin(P, a + 0.6, wy, b - 0.6, wy + wh);
    // the column over the door: the entrance at the foot, loggias in brown frames above
    if (!up) {
      P.r(mid - 2.0, y, mid + 2.0, y + 3.0, '#232426');
      P.grad(mid - 1.8, y + 0.02, mid + 1.8, y + 2.8, '#6d8392', '#2b3640');
      for (const x of [mid - 0.6, mid + 0.6]) P.r(x - 0.04, y, x + 0.04, y + 2.8, '#232426');
      P.r(mid - 1.8, y + 2.25, mid + 1.8, y + 2.31, '#232426');
    } else loggia(P, mid - 2.4, mid + 2.4, y, '#7b4d32');
    // windows in pairs either side; a french window with a glass rail on the 2nd and 4th floor
    for (const x of [4.6, 6.75, 9.7, 11.85]) for (const xx of [x, w - x]) {
      if ((k === 2 || k === 4) && (x === 9.7 || x === 11.85)) continue;
      bWin(P, xx - 0.78, wy, xx + 0.78, wy + wh);
    }
    if (k === 2 || k === 4) for (const xx of [10.775, w - 10.775]) {
      P.r(xx - 1.35, y + 0.08, xx + 1.35, y + 2.85, '#2a2b2d');
      P.grad(xx - 1.25, y + 0.15, xx + 1.25, y + 2.75, '#61788a', '#2d3944');
      P.r(xx - 0.03, y + 0.15, xx + 0.03, y + 2.75, '#2a2b2d');
      P.r(xx - 1.35, y + 0.1, xx + 1.35, y + 1.1, 'rgba(176,204,214,0.45)');
      P.r(xx - 1.35, y + 1.06, xx + 1.35, y + 1.12, '#2a2b2d');
    }
  });
}
function paintBlockBack(P, w) {
  // rusty steel panels, a little different each, their joints; the grey top floor
  P.r(0, 0, w, BLK.E, '#c27136');
  let seed = 3;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let x = 0; x < w; x += 1.2) for (const y of BLK.floors) {
    const t = rnd(), y1 = Math.min(BLK.E - 0.32, y + (y === BLK.floors[0] ? 3.05 : 3.3));
    P.r(x, y, x + 1.2, y1, `rgba(${t < 0.5 ? '70,34,18' : '214,140,84'},${(0.05 + 0.13 * rnd()).toFixed(3)})`);
    P.r(x - 0.015, y, x + 0.015, y1, '#6a3720');
  }
  P.grad(0, 0.6, w, 4.0, 'rgba(60,30,16,0)', 'rgba(60,30,16,0.25)');
  blockFloors(P, w, false);
  for (const y of BLK.floors.slice(1)) P.r(0, y - 0.03, w, y + 0.03, '#6a3720');
  P.r(0, BLK.E, w, BLK.E + BLK.T, '#55575b');
  P.r(0, BLK.E + BLK.T - 0.28, w, BLK.E + BLK.T, '#3a3c3f');
  for (let i = 0; i < 9; i++) {
    const x = 2.0 + i * (w - 4.0) / 8;
    BLK.floors.forEach((y, k) => bWin(P, x - 0.95, y + (k ? 1.05 : 0.9), x + 0.95, y + (k ? 2.35 : 2.2), { bars: 1, sill: 0.05 }));
    bWin(P, x - 0.95, BLK.E + 0.55, x + 0.95, BLK.E + 2.45, { bars: 1, sill: 0 });
  }
}
function paintBlockEnd(P, w) {
  P.brick(0, 0, w, BLK.E, BRICK, 17);
  blockFloors(P, w);
  BLK.floors.forEach((y, k) => { for (const x of [w * 0.42, w * 0.7]) bWin(P, x - 0.7, y + (k ? 0.75 : 0.6), x + 0.7, y + (k ? 2.75 : 2.8)); });
}
// the top floor: dark grey with tall glazing (a 3 m piece), a glass box in its brown frame, a plain piece
function paintTopGlass(P, w) {
  P.r(0, 0, w, BLK.T, '#4a4c50');
  P.r(0.3, 0.05, w - 0.3, 2.75, '#2a2b2d');
  P.grad(0.38, 0.1, w - 0.38, 2.68, '#7a92a2', '#2f3c47');
  P.r(w / 2 - 0.04, 0.1, w / 2 + 0.04, 2.68, '#2a2b2d');
  P.r(0, BLK.T - 0.3, w, BLK.T, '#37393c');
}
function paintTopBox(P, w) {
  P.r(0, 0, w, BLK.T, '#7b4d32');
  P.r(0.35, 0.1, w - 0.35, BLK.T - 0.35, '#2a2b2d');
  P.grad(0.42, 0.15, w - 0.42, BLK.T - 0.42, '#7a92a2', '#2f3c47');
  for (let k = 1; k < 3; k++) { const x = 0.42 + (w - 0.84) * k / 3; P.r(x - 0.04, 0.15, x + 0.04, BLK.T - 0.42, '#2a2b2d'); }
  P.r(0.35, 0.1, w - 0.35, 1.15, 'rgba(176,204,214,0.4)');
}
function paintTopWall(P, w) {
  P.r(0, 0, w, BLK.T, '#4a4c50');
  bWin(P, w / 2 - 0.6, 0.9, w / 2 + 0.6, 2.4, { bars: 0, sill: 0 });
  P.r(0, BLK.T - 0.3, w, BLK.T, '#37393c');
}

// ---------------------------------------------------------------- shapes
// a hip roof over the rectangle C ± A a ± B b at height y0, rising `rise`; deck < 1 cuts it flat at that part
function hipRoof(C, a, b, A, B, y0, rise, deck = 1) {
  const pos = [], nor = [];
  const P = (ka, kb, y) => [C[0] + a[0] * ka + b[0] * kb, y, C[1] + a[1] * ka + b[1] * kb];
  const yt = y0 + rise * deck, ia = A - B * deck, ib = B - B * deck;
  const E = [P(A, B, y0), P(-A, B, y0), P(-A, -B, y0), P(A, -B, y0)], T = [P(ia, ib, yt), P(-ia, ib, yt), P(-ia, -ib, yt), P(ia, -ib, yt)];
  const tri = (p, q, r, out) => {
    const ux = q[0] - p[0], uy = q[1] - p[1], uz = q[2] - p[2], vx = r[0] - p[0], vy = r[1] - p[1], vz = r[2] - p[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz);
    if (l < 1e-6) return;
    nx /= l; ny /= l; nz /= l;
    if (nx * out[0] + ny * out[1] + nz * out[2] < 0) { [q, r] = [r, q]; nx = -nx; ny = -ny; nz = -nz; }
    pos.push(...p, ...q, ...r); for (let k = 0; k < 3; k++) nor.push(nx, ny, nz);
  };
  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4, mx = (E[i][0] + E[j][0]) / 2 - C[0], mz = (E[i][2] + E[j][2]) / 2 - C[1], out = [mx, Math.hypot(mx, mz) * 0.8, mz];
    tri(E[i], E[j], T[j], out); tri(E[i], T[j], T[i], out);
  }
  if (deck < 1) { tri(T[0], T[1], T[2], [0, 1, 0]); tri(T[0], T[2], T[3], [0, 1, 0]); }
  tri(E[0], E[1], E[2], [0, -1, 0]); tri(E[0], E[2], E[3], [0, -1, 0]);          // the soffit
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return g;
}
// a rod from point p to q (3D)
const UP = new THREE.Vector3(0, 1, 0);
function rod(p, q, r = 0.05, sides = 6) {
  const d = new THREE.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]), len = d.length();
  const g = new THREE.CylinderGeometry(r, r, len, sides, 1, true);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP, d.normalize()));
  g.translate((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2);
  return g;
}
const inPoly = (q, x, z) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > z) !== (q[j][1] > z) && x < ((q[j][0] - q[i][0]) * (z - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) c = !c; return c; };

// ---------------------------------------------------------------- the place
export function createKopliLiinid(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'kopli liinid';
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z);

  // ---- known at once: the young trees along Sepa, a row of them on the square; what stops a car
  const trees = [];
  for (const s of SEPA_TREES) trees.push([...L(s, 68.1), 4.6 + (Math.abs(s * 7) % 10) * 0.08, 1.7, 0]);
  for (const s of [92, 104, 116]) trees.push([...L(s, 89.5 + 3.2), 5.5, 1.6, 0]);
  world.addTrees(trees);
  // (no map tree on the lanes' bays or in the playground's sand)
  const sandRing = SAND.map(([s, v]) => L(s, v));
  world.addClearing({ test: (x, z) => {
    const [s, v] = F.sv(x, z);
    if (s > SEPA.s0 && s < SEPA.s1 && v > 69.5 && v < 87) return true;
    if (s > MID.s0 && s < MID.s1 && v > -13 && v < 3.3) return true;
    return inPoly(sandRing, x, z);
  } });
  const solids = [];
  const post = (x, z, r = 0.12) => solids.push({ x, z, yaw: 0, hx: r, hz: r });
  for (const s of SEPA_LAMPS) post(...L(s, 68.1));
  for (const [s, v] of MASTS) post(...L(s, v));
  for (const q of [[SWING[0], SWING[1] - 2.1], [SWING[0], SWING[1] + 2.1]]) { const [x, z] = L(...q); solids.push({ x, z, yaw: YAW, hx: 0.7, hz: 0.15 }); }
  { const [x, z] = L(...PYRAMID); solids.push({ x, z, yaw: YAW, hx: 1.6, hz: 1.6 }); }
  { const [x, z] = L(CHIMNEY.s, CHIMNEY.v); solids.push({ x, z, yaw: 0, hx: CHIMNEY.r0 * 0.92, hz: CHIMNEY.r0 * 0.92 }); }
  world.addSolids(solids);
  // (the playground's mound: ground the wheels follow, not a wall; the cosine dome's steepest slope is about 26 degrees)
  const [mx, mz] = L(MOUND[0], MOUND[1]), MR = MOUND[2], MH = MOUND[3];
  const dome = (x, z) => { const r = Math.hypot(x - mx, z - mz); return r < MR ? MH * 0.5 * (1 + Math.cos(Math.PI * r / MR)) : 0; };
  world.addBump({ x0: mx - MR, z0: mz - MR, x1: mx + MR, z1: mz + MR, at: dome, noKerb: true });   // (a slope, not a kerb face)
  const hb = (x, z) => h(x, z) - dome(x, z);

  function* build() {
    const A = areaKit(world, group, { shadows, fenceColour: 0x24272b });
    const { p, K } = A;
    const lay = (s0, s1, v0, v1, kind) => K.ribbon(F, s0, s1, v0, v1, kind, true);
    const line = (s0, s1, v0, v1) => K.ribbon(F, s0, s1, v0, v1, 'white', true);
    const kerb = (sa, va, sb, vb, hh = 0.12, c = 0xb9b7b3) => {             // in pieces of up to 6 m, along the slope
      const n = Math.max(1, Math.ceil(Math.hypot(sb - sa, vb - va) / 6));
      for (let i = 0; i < n; i++) A.bar(L(sa + (sb - sa) * i / n, va + (vb - va) * i / n), L(sa + (sb - sa) * (i + 1) / n, va + (vb - va) * (i + 1) / n), 0.16, -0.1, hh, c);
    };

    // ================================================ the houses' faces
    const CK = cellKit(group, { shadows, size: 1024 });
    for (const kind of ['yellow', 'green', 'white', 'brick']) {
      CK.cell(`${kind}-front`, LONG, 0, LOOK[kind].eave, '#ddd', (P, w) => paintWood(P, w, kind, 'front'), 16);
      CK.cell(`${kind}-back`, LONG, 0, LOOK[kind].eave, '#ddd', (P, w) => paintWood(P, w, kind, 'back'), 16);
      yield;
      CK.cell(`${kind}-side`, SHORT, 0, LOOK[kind].eave, '#ddd', (P, w) => paintWood(P, w, kind, 'side'), 16);
      yield;
    }
    for (const side of ['front', 'back', 'side']) { CK.cell(`dark-${side}`, side === 'side' ? SHORT : LONG, 0, LOOK.dark.eave, '#2c2b2a', (P, w) => paintDark(P, w, side), 16); yield; }
    CK.cell('risalit', RIS, 0, LOOK.yellow.eave + 1.6, '#9a4c36', (P, w) => paintRisalit(P, w, LOOK.yellow.eave), 24);
    yield;
    // the blocks across Sepa (one painting shared by the three)
    CK.cell('kb-front', BLK.LEN, 0, BLK.E, '#683629', paintBlockFront, 12);
    yield;
    CK.cell('kb-back', BLK.LEN, 0, BLK.E + BLK.T, '#c27136', paintBlockBack, 12);
    yield;
    CK.cell('kb-end', BLK.END, 0, BLK.E, '#683629', paintBlockEnd, 14);
    yield;
    CK.cell('kb-glass', 3.0, 0, BLK.T, '#4a4c50', paintTopGlass, 16);
    CK.cell('kb-box', 6.9, 0, BLK.T, '#7b4d32', paintTopBox, 16);
    CK.cell('kb-wall', 3.0, 0, BLK.T, '#4a4c50', paintTopWall, 16);
    yield;

    for (let hi = 0; hi < HOUSES.length; hi++) {
      const H = HOUSES[hi];
      const [s0, s1, v0, v1, kind, front] = H, Lk = LOOK[kind];
      const sc = (s0 + s1) / 2, vc = (v0 + v1) / 2, C = L(sc, vc);
      const corners = [L(s0, v0), L(s1, v0), L(s1, v1), L(s0, v1)];
      const gy = Math.min(...corners.map((q) => h(q[0], q[1]))) - 0.05;
      const E = Lk.eave;
      // the walls: a box in the walls' colour (for the corners), the painted faces on it
      const wallHex = kind === 'dark' ? 0x2c2b2a : kind === 'brick' ? 0x924634 : kind === 'yellow' ? 0xd6b03e : kind === 'green' ? 0x6c8050 : 0xecebe6;
      A.box(F, sc, vc, s1 - s0, v1 - v0, -0.6, E, wallHex, gy);
      const wall = {
        v1: [L(s0, v1), L(s1, v1), [F.V[0], F.V[1]]], v0: [L(s1, v0), L(s0, v0), [-F.V[0], -F.V[1]]],
        s1: [L(s1, v1), L(s1, v0), [F.U[0], F.U[1]]], s0: [L(s0, v0), L(s0, v1), [-F.U[0], -F.U[1]]],
      };
      const opp = { v0: 'v1', v1: 'v0', s0: 's1', s1: 's0' }[front];
      const ends = front[0] === 'v' ? ['s0', 's1'] : ['v0', 'v1'];
      const base = kind === 'dark' ? 'dark' : kind;
      CK.put(wall[front][0], wall[front][1], gy, `${base}-front`);
      CK.put(wall[opp][0], wall[opp][1], gy, `${base}-back`);
      for (const e of ends) CK.put(wall[e][0], wall[e][1], gy, `${base}-side`);
      // a point on a wall: t metres along it from its left end, d out from it
      const on = (side, t, d) => { const [a, b, n] = wall[side], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [a[0] + (b[0] - a[0]) * t / l + n[0] * d, a[1] + (b[1] - a[1]) * t / l + n[1] * d]; };
      const yawOf = (side) => { const [a, b] = wall[side]; return Math.atan2(-(b[1] - a[1]), b[0] - a[0]); };
      const lenOf = (side) => { const [a, b] = wall[side]; return Math.hypot(b[0] - a[0], b[1] - a[1]); };
      const fl = lenOf(front), fy = yawOf(front);
      // the roof: long axis along the front
      const along = (() => { const [a, b] = wall[front]; return [(b[0] - a[0]) / fl, (b[1] - a[1]) / fl]; })(), across = wall[front][2];
      const half = lenOf(ends[0]) / 2;
      p.add(hipRoof(C, along, across, fl / 2 + 0.55, half + 0.55, gy + E, Lk.rise, Lk.deck), Lk.roof, 0, 0, 0);
      // the fascia round the eaves and the gutter
      for (const [side, l] of [[front, fl], [opp, fl], [ends[0], half * 2], [ends[1], half * 2]]) {
        const q = on(side, l / 2, 0.5);
        p.box(l + 1.1, 0.22, 0.12, Lk.trim, q[0], gy + E - 0.08, q[1], yawOf(side));
      }
      // downpipes at the corners of the front and back
      for (const side of [front, opp]) for (const t of [0.35, lenOf(side) - 0.35]) { const q = on(side, t, 0.12); p.box(0.1, E, 0.1, kind === 'dark' ? 0x2a2a2c : 0x9a9ea3, q[0], gy + E / 2, q[1]); }
      // chimneys: white ones through the ridge of the old houses, two dark ones on the new
      const roofAt = (ka) => [C[0] + along[0] * ka, C[1] + along[1] * ka];
      const chims = kind === 'dark' ? [[-3.2, 1.2], [3.2, -1.2]] : [[-4.6, 1.3], [-4.6, -1.3], [4.6, 1.3], [4.6, -1.3]];
      for (const [ka, kb] of chims) {
        const q = roofAt(ka), x = q[0] + across[0] * kb, z = q[1] + across[1] * kb;
        const top = gy + E + Lk.rise * Math.min(Lk.deck, 0.92) + 0.9;
        p.box(0.62, top - gy - E, 0.62, Lk.chim, x, (top + gy + E) / 2, z, fy);
        p.box(0.78, 0.14, 0.78, kind === 'dark' ? 0x26272a : 0xc9c6bf, x, top + 0.07, z, fy);
      }
      if (kind === 'dark') {
        // the glazed box in the front of the roof, its white frame
        const t = fl / 2, w = 3.8, y0 = gy + E - 0.4, y1 = gy + E + 3.0;
        const c0 = on(front, t, -1.4);
        p.box(w, y1 - y0, 3.0, 0x2a2a2c, c0[0], (y0 + y1) / 2, c0[1], fy);
        const f0 = on(front, t, 0.12);
        p.box(w - 0.5, y1 - y0 - 0.7, 0.06, 0x34404c, f0[0], (y0 + y1) / 2 + 0.1, f0[1], fy);
        const fr = on(front, t, 0.2);
        p.box(w + 0.1, 0.28, 0.2, 0xf0efea, fr[0], y1 - 0.14, fr[1], fy);
        p.box(w + 0.1, 0.28, 0.2, 0xf0efea, fr[0], y0 + 0.28, fr[1], fy);
        for (const dt of [-w / 2 + 0.1, w / 2 - 0.1]) { const q = on(front, t + dt, 0.2); p.box(0.25, y1 - y0, 0.2, 0xf0efea, q[0], (y0 + y1) / 2, q[1], fy); }
        const rail = on(front, t, 0.15); p.box(w - 0.5, 0.05, 0.05, 0x1e2124, rail[0], y0 + 1.5, rail[1], fy);
        // two small roof windows either side of it
        for (const dt of [-5.2, 5.2]) { const q = on(front, t + dt, -1.9); p.box(1.0, 0.1, 1.2, 0x2f3a46, q[0], gy + E + 1.0, q[1], fy); }
        // the door's canopy and step
        const cn = on(front, t, 0.6); p.box(2.2, 0.12, 1.2, 0x2a2a2c, cn[0], gy + 2.85, cn[1], fy);
        const st = on(front, t, 0.7); p.box(2.4, 0.3, 1.4, 0x9c9a96, st[0], gy + 0.1, st[1], fy);
        // the garden side: balconies at the quarters on the two upper floors, terraces of boards below
        const bl = lenOf(opp), by = yawOf(opp);
        for (const q of [0.22, 0.78]) {
          for (const y of [3.45, 6.35]) {
            const c = on(opp, bl * q, 0.85); p.box(3.3, 0.18, 1.7, 0x3a3b3e, c[0], gy + y - 0.1, c[1], by);
            const r = on(opp, bl * q, 1.65); p.box(3.3, 1.0, 0.04, 0x1d2023, r[0], gy + y + 0.5, r[1], by);
            for (const dt of [-1.63, 1.63]) { const s = on(opp, bl * q + dt, 0.85); p.box(0.04, 1.0, 1.7, 0x1d2023, s[0], gy + y + 0.5, s[1], by); }
          }
          const tc = on(opp, bl * q, 1.5); p.box(3.8, 0.35, 3.0, 0x8b7a66, tc[0], gy + 0.05, tc[1], by);
          const tf = on(opp, bl * q, 3.0); p.box(3.8, 1.0, 0.04, 0x1d2023, tf[0], gy + 0.7, tf[1], by);
        }
      } else if (kind !== 'white' && kind !== 'brick') {
        // the brick stair bay at the door, its little gable and roof
        const t = fl / 2, d = 0.55, c = on(front, t, d / 2), top = gy + E + 0.2;
        p.box(RIS, top - gy + 0.6, d, 0x9a4c36, c[0], (top + gy - 0.6) / 2, c[1], fy);
        CK.put(on(front, t - RIS / 2, d), on(front, t + RIS / 2, d), gy, 'risalit', [[0, 0], [RIS, 0], [RIS, E + 0.2], [RIS / 2, E + 1.55], [0, E + 0.2]]);
        // its roof: two slopes from the gable back into the main roof (a three-sided prism, its ridge going in)
        const r = (RIS / 2 + 0.15) / 0.866, k = 1.35 / (1.5 * r);
        const g = new THREE.CylinderGeometry(r, r, 3.0, 3, 1).rotateZ(Math.PI / 2).rotateX(-Math.PI / 2).scale(1, k, 1).rotateY(Math.PI / 2 + fy);
        const rc = on(front, t, d + 0.05 - 1.5);
        p.add(g, Lk.roof, rc[0], gy + E + 0.2 + 0.5 * r * k, rc[1]);
        const cn = on(front, t, d + 0.55); p.box(1.9, 0.1, 0.9, 0x5f4a3a, cn[0], gy + 2.95, cn[1], fy);
        const st = on(front, t, d + 0.6); p.box(2.2, 0.32, 1.2, 0x9c9a96, st[0], gy + 0.1, st[1], fy);
      } else {
        // a porch roof over the middle door, two steps
        const t = fl / 2, cn = on(front, t, 0.6); p.box(2.4, 0.12, 1.2, kind === 'brick' ? 0x4c5560 : 0xe8e7e2, cn[0], gy + 2.95, cn[1], fy);
        for (const dt of [-1.05, 1.05]) { const q = on(front, t + dt, 1.1); p.box(0.12, 2.9, 0.12, 0xeeede8, q[0], gy + 1.45, q[1]); }
        const st = on(front, t, 0.7); p.box(2.4, 0.3, 1.4, 0x9c9a96, st[0], gy + 0.1, st[1], fy);
      }
      if (jobs.late()) yield;
    }
    // ================================================ across Sepa: the three blocks of flats
    const glassPos = [];
    const pane = (a, b, y0, y1) => glassPos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y0, a[1], b[0], y1, b[1], a[0], y1, a[1]);
    // a box in the frame between s and v at heights above the sea (not the ground)
    const fbox = (sa, sb, va, vb, y0, y1, c) => { const [x, z] = L((sa + sb) / 2, (va + vb) / 2); p.box(Math.abs(sb - sa), y1 - y0, Math.abs(vb - va), c, x, (y0 + y1) / 2, z, YAW); };
    const pieces = (a, b, key, size, y) => {                          // a wall in pieces of about `size` metres
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / size));
      for (let i = 0; i < n; i++) CK.put([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n], [a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n], y, key);
    };
    for (const B of BLOCKS) {
      // (its floor at the ground in the middle of the street side: the ground falls a metre or so along it, to the sea)
      const y0 = h(...L((B.s0 + B.s1) / 2, B.v0 - 1)) - 0.15, yE = y0 + BLK.E, yT = yE + BLK.T, len = B.s1 - B.s0;
      const gmin = Math.min(...[L(B.s0, B.v0), L(B.s1, B.v0), L(B.s1, B.v1), L(B.s0, B.v1)].map((q) => h(q[0], q[1])));
      fbox(B.s0, B.s1, B.v0, B.v1, y0, yE, 0x5a3027);
      fbox(B.s0 - 0.03, B.s1 + 0.03, B.v0 - 0.03, B.v1 + 0.03, Math.min(gmin, y0) - 0.6, y0 + 0.05, 0x3d3e41);
      CK.put(L(B.s1, B.v0), L(B.s0, B.v0), y0, 'kb-front');
      CK.put(L(B.s0, B.v1), L(B.s1, B.v1), y0, 'kb-back');
      CK.put(L(B.s0, B.v0), L(B.s0, B.v1), y0, 'kb-end');
      CK.put(L(B.s1, B.v1), L(B.s1, B.v0), y0, 'kb-end');
      // the top floor, in its pieces: a glass box out to the edge, the rest set back behind a terrace and its glass rail
      B.top.forEach(([sa, sb, vf], i) => {
        fbox(sa, sb, vf, B.v1, yE - 0.05, yT, 0x4a4c50);
        fbox(sa, sb, vf - 0.02, vf + 0.3, yT, yT + 0.22, 0x37393c);                     // its coping
        if (vf - B.v0 < 0.4) CK.put(L(sb, vf), L(sa, vf), yE, 'kb-box');
        else {
          pieces(L(sb, vf), L(sa, vf), 'kb-glass', 3, yE);
          fbox(sa, sb, B.v0, vf, yE - 0.02, yE + 0.05, 0x6e6660);                       // the terrace's boards
          pane(L(sa, B.v0 + 0.06), L(sb, B.v0 + 0.06), yE, yE + 1.1);
          fbox(sa, sb, B.v0 + 0.03, B.v0 + 0.09, yE + 1.08, yE + 1.14, 0x2a2b2d);
        }
        const nx = B.top[i + 1];
        if (nx && Math.abs(nx[2] - vf) > 0.2) pieces(L(sb, nx[2]), L(sb, vf), 'kb-wall', 3, yE);   // the step between two pieces
      });
      const f0 = B.top[0][2], f1 = B.top[B.top.length - 1][2];
      pieces(L(B.s0, f0), L(B.s0, B.v1), 'kb-wall', 3, yE);
      pieces(L(B.s1, B.v1), L(B.s1, f1), 'kb-wall', 3, yE);
      fbox(B.s0, B.s1, B.v1 - 0.3, B.v1 + 0.02, yT, yT + 0.22, 0x37393c);
      for (const [sx, v1] of [[B.s0, f0], [B.s1, f1]]) {
        fbox(sx - 0.02, sx + 0.02, f0 < v1 ? f0 : v1, B.v1, yT, yT + 0.22, 0x37393c);
        if (v1 - B.v0 > 0.4) { pane(L(sx, B.v0), L(sx, v1), yE, yE + 1.1); fbox(sx - 0.03, sx + 0.03, B.v0, v1, yE + 1.08, yE + 1.14, 0x2a2b2d); }
      }
      // on the roof: the vents, the hatches, two skylights
      const sc = (B.s0 + B.s1) / 2;
      for (const [ds, dv, a, b, hh] of [[-9, 108.5, 1.6, 1.1, 0.9], [8.5, 109.5, 1.6, 1.1, 0.9], [-1.5, 111, 2.2, 1.6, 1.3], [12, 112, 1.0, 1.0, 0.7], [-13, 111.5, 1.0, 1.0, 0.7]]) {
        fbox(sc + ds - a / 2, sc + ds + a / 2, dv - b / 2 + (B.v0 - 101.2), dv + b / 2 + (B.v0 - 101.2), yT, yT + hh, 0x6a6d72);
      }
      for (const ds of [-4.5, 3.5]) fbox(sc + ds - 0.6, sc + ds + 0.6, 109 + (B.v0 - 101.2), 110.4 + (B.v0 - 101.2), yT, yT + 0.35, 0x9fb4c2);
      // balconies stacked on the ends, by the street corner
      for (const k of [1, 2, 3, 4]) {
        const y = y0 + BLK.floors[k];
        for (const [sa, sb, so] of [[B.s0 - 1.5, B.s0, B.s0 - 1.47], [B.s1, B.s1 + 1.5, B.s1 + 1.47]]) {
          fbox(sa, sb, B.v0 + 0.4, B.v0 + 3.4, y - 0.18, y, 0x3a3b3e);
          pane(L(so, B.v0 + 0.4), L(so, B.v0 + 3.4), y, y + 1.1);
          for (const v of [B.v0 + 0.42, B.v0 + 3.38]) pane(L(sa, v), L(sb, v), y, y + 1.1);
          fbox(so - 0.03, so + 0.03, B.v0 + 0.4, B.v0 + 3.4, y + 1.08, y + 1.14, 0x2a2b2d);
        }
      }
      // the door: its glass canopy on two rods, the landing and steps; low hedges along the front either side
      const door = B.s1 - len * (BLK.LEN / 2 - 0.15) / BLK.LEN;
      fbox(door - 2.3, door + 2.3, B.v0 - 1.5, B.v0, y0 + 3.05, y0 + 3.17, 0x2e3033);
      for (const ds of [-2.0, 2.0]) { const [x, z] = L(door + ds, B.v0 - 1.35); p.box(0.06, 0.06, 1.4, 0x2e3033, x, y0 + 3.4, z, YAW); }
      fbox(door - 2.4, door + 2.4, B.v0 - 1.6, B.v0, Math.min(gmin, y0) - 0.3, y0 + 0.02, 0xaaa8a3);
      fbox(door - 2.4, door + 2.4, B.v0 - 2.3, B.v0 - 1.6, Math.min(gmin, y0) - 0.3, (y0 + h(...L(door, B.v0 - 2.4))) / 2, 0xaaa8a3);
      A.hedge([L(B.s0 + 0.8, B.v0 - 1.0), L(door - 2.8, B.v0 - 1.0)], 0.85, 0.7, [0.42, 0.62, 0.42]);
      A.hedge([L(door + 2.8, B.v0 - 1.0), L(B.s1 - 0.8, B.v0 - 1.0)], 0.85, 0.7, [0.42, 0.62, 0.42]);
      if (jobs.late()) yield;
    }
    // the old works' brick chimney behind them: iron rings, the dark top, its foot
    {
      const C = CHIMNEY, [x, z] = L(C.s, C.v), y = h(x, z) - 0.3, H = C.hh, rAt = (t) => C.r0 + (C.r1 - C.r0) * t;
      p.add(new THREE.CylinderGeometry(C.r1, C.r0, H, 18, 1, true), 0x8b4b36, x, y + H / 2, z);
      p.add(new THREE.CylinderGeometry(C.r1 + 0.1, rAt(0.97) + 0.1, H * 0.03, 18, 1), 0x3e2c26, x, y + H * 0.985, z);
      for (const t of [0.3, 0.52, 0.72, 0.88]) p.add(new THREE.CylinderGeometry(rAt(t) + 0.05, rAt(t) + 0.05, 0.16, 18, 1, true), 0x35312f, x, y + H * t, z);
      p.add(new THREE.CylinderGeometry(C.r0 + 0.3, C.r0 + 0.4, 2.2, 18, 1), 0x7a5546, x, y + 1.1, z);
    }
    if (glassPos.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(glassPos, 3));
      g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xa9c3cf, transparent: true, opacity: 0.36, side: THREE.DoubleSide, depthWrite: false }));
      m.renderOrder = 2;
      group.add(m);
    }
    yield 'frame';
    CK.finish();
    yield 'frame';

    // ================================================ Sepa
    const wide = (s) => SEPA_WIDE.some(([a, b]) => s > a - 0.01 && s < b + 0.01);
    lay(SEPA.s0, SEPA.s1, 63.9, 66.3, 'paver');
    {
      // the verge between the crossings
      const cuts = [...SEPA_WIDE, ...SEPA_DOOR.map((c) => [c - 0.75, c + 0.75])].sort((a, b) => a[0] - b[0]);
      let s = SEPA.s0;
      for (const [a, b] of cuts) { if (a > s) lay(s, a, 66.3, 69.8, 'lawn'); lay(a, b, 66.3, 69.8, 'red'); s = b; }
      lay(s, SEPA.s1, 66.3, 69.8, 'lawn');
    }
    lay(SEPA.s0, SEPA.s1, 69.8, 74.6, 'red');
    for (let s = SEPA.s0; s <= SEPA.s1 + 0.01; s += 2.5) if (!wide(s) && !wide(s - 1.2) && !wide(s + 1.2)) line(s - 0.05, s + 0.05, 70.1, 74.3);
    kerb(SEPA.s0, 74.65, SEPA.s1, 74.65);
    kerb(SEPA.s0, 69.75, SEPA.s1, 69.75, 0.06, 0xa9a7a3);
    yield;
    // the island's bays and its grass
    for (const [a, b] of SEPA_ISLE) {
      lay(a, b, 81.6, 86.4, 'red');
      for (let s = a; s <= b + 0.01; s += 2.5) line(s - 0.05, s + 0.05, 81.9, 86.1);
    }
    lay(-52, -48, 81.6, 86.4, 'lawn'); lay(48.5, 59.5, 81.6, 86.4, 'lawn'); lay(68, 72, 81.6, 86.4, 'lawn');
    lay(21.3, 23.8, 74.6, 92.5, 'red');
    for (let v = 87.0; v < 92.2; v += 1.0) line(21.4, 23.7, v, v + 0.5);                    // the zebra over the street
    kerb(-52, 81.55, 72, 81.55); kerb(-52, 86.45, 72, 86.45);
    kerb(-52, 81.55, -52, 86.45); kerb(72, 81.55, 72, 86.45);
    yield;
    // across the street: the verge (grass, a few bays along the street), the pavement, lawns up to the blocks and
    // between them with a path through each gap, paths to the doors
    const E0 = -64, E1 = 84;
    for (const [a, b] of [[E0, -8.5], [10.5, 21.3], [23.8, E1]]) lay(a, b, 91.75, 93.8, 'lawn');
    lay(-8.5, 10.5, 91.75, 93.8, 'paver');
    for (const sl of [-8.5, -2.9, 2.7, 8.3]) line(sl - 0.05, sl + 0.05, 91.9, 93.7);
    lay(21.3, 23.8, 92.5, 93.8, 'red');
    lay(E0, E1, 93.8, 97.6, 'paver');
    kerb(E0, 91.7, 21.2, 91.7); kerb(23.9, 91.7, E1, 91.7);
    kerb(E0, 97.62, E1, 97.62, 0.04, 0xa9a7a3);
    for (const B of BLOCKS) {
      const door = B.s1 - (B.s1 - B.s0) * (BLK.LEN / 2 - 0.15) / BLK.LEN;
      lay(B.s0 - 1.6, door - 2.4, 97.6, B.v0, 'lawn'); lay(door + 2.4, B.s1 + 1.6, 97.6, B.v0, 'lawn');
      lay(door - 2.4, door + 2.4, 97.6, B.v0 - 2.3, 'paver');
    }
    for (const [a, b] of [[-22.75, -8.64], [30.39, 42.18]]) {
      const m = (a + b) / 2;
      lay(a, m - 1.1, 97.6, 116.5, 'lawn'); lay(m + 1.1, b, 97.6, 116.5, 'lawn'); lay(m - 1.1, m + 1.1, 97.6, 116.5, 'paver');
    }
    yield;
    // the young trees' stakes and ties, the lamps
    for (const s of SEPA_TREES) {
      const [x, z] = L(s, 68.1), y = h(x, z);
      for (const d of [[0.4, 0], [-0.4, 0]]) { const q = L(s + d[0], 68.1 + d[1]); p.box(0.07, 1.8, 0.07, 0xb08d62, q[0], y + 0.9, q[1]); }
      const t = L(s, 68.1); p.box(0.9, 0.06, 0.05, 0xb08d62, t[0], y + 1.55, t[1], YAW);
      p.box(1.3, 0.04, 1.3, 0x4c3a2c, x, y + 0.08, z, YAW);
    }
    for (const s of SEPA_LAMPS) { const [x, z] = L(s, 68.1); A.lamp(x, z, [F.V[0], F.V[1]], 7, 1.0); }
    for (const s of [-30, 10, 50]) { const [x, z] = L(s, 93.6); A.lamp(x, z, [-F.V[0], -F.V[1]], 7, 1.0); }
    // the signs at the south end: no parking, the crossing
    {
      const [x, z] = L(-44.5, 67.2), y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.035, 0.035, 2.6, 6), 0x9aa0a6, x, y + 1.3, z);
      p.add(new THREE.CylinderGeometry(0.3, 0.3, 0.03, 16).rotateX(Math.PI / 2), 0x2456b4, x, y + 2.35, z, YAW + Math.PI / 2);
      for (const sgn of [-1, 1]) { const [xa, za] = L(21.3 + (sgn > 0 ? 3.3 : -0.8), sgn > 0 ? 92.9 : 74.2); p.add(new THREE.CylinderGeometry(0.035, 0.035, 2.6, 6), 0x9aa0a6, xa, h(xa, za) + 1.3, za); p.box(0.6, 0.6, 0.03, 0x2456b4, xa, h(xa, za) + 2.3, za, YAW + Math.PI / 2); }
    }
    yield;

    // ================================================ 3. liin
    lay(MID.s0, MID.s1, -15.2, -12.8, 'paver'); lay(MID.s0, MID.s1, 3.2, 5.3, 'paver');
    lay(MID.s0, MID.s1, -12.8, -7.3, 'red'); lay(MID.s0, MID.s1, -1.9, 3.2, 'red');
    kerb(MID.s0, -7.3, MID.s1, -7.3, 0.05); kerb(MID.s0, -1.9, MID.s1, -1.9, 0.05);
    const oval = new THREE.CylinderGeometry(1, 1, 1, 18);
    for (const s of MID.isles) {
      for (const v of [MID.vw, MID.ve]) {
        const [x, z] = L(s, v), y = h(x, z);
        p.add(oval.clone().scale(1.62, 0.26, 2.22), 0xb7b5b0, x, y + 0.03, z, YAW);
        p.add(oval.clone().scale(1.48, 0.06, 2.08), 0x5d8a43, x, y + 0.17, z, YAW);
      }
      for (const j of [1, 2]) { const t = s + 1.6 + j * 2.4; if (t < MID.s1 - 1) { line(t - 0.05, t + 0.05, -12.6, -7.6); line(t - 0.05, t + 0.05, -1.6, 2.9); } }
    }
    for (const s of [-36, -4, 28, 62]) { const [x, z] = L(s, -14.0); A.lamp(x, z, [F.V[0], F.V[1]], 6.5, 0.9); }
    yield;

    // ================================================ 4. liin
    lay(WEST.s0, WEST.s1, -86.3, -76.4, 'red'); lay(WEST.s0, WEST.s1, -76.4, -74.1, 'paver');
    kerb(WEST.s0, -76.4, WEST.s1, -76.4, 0.04);
    for (const s of WEST.isles) {
      const [x, z] = L(s, -77.4), y = h(x, z);
      p.add(oval.clone().scale(0.95, 0.24, 1.6), 0xb7b5b0, x, y + 0.03, z, YAW);
      p.add(oval.clone().scale(0.82, 0.06, 1.46), 0x5d8a43, x, y + 0.16, z, YAW);
    }
    for (const s of [-30, 8, 40]) { const [x, z] = L(s, -75.4); A.lamp(x, z, [-F.V[0], -F.V[1]], 6.5, 0.9); }
    yield;

    // ================================================ the gardens' black fences between the houses, a gate in each
    for (const [a, b, v, col] of GAPS) {
      const out = col === 0 || col === 2 ? -0.2 : 0.2, vv = v + out, m = (a + b) / 2;
      A.mesh([L(a + 0.1, vv), L(m - 0.8, vv)], 1.15); A.mesh([L(m + 0.8, vv), L(b - 0.1, vv)], 1.15);
      A.gate(L(m - 0.8, vv), L(m + 0.8, vv), 1.15, 0x24272b);
    }
    // the gardens' paths through the gaps: pale slabs from the lane to the middle of the block
    for (const [a, b, v, col] of GAPS) { const m = (a + b) / 2, dir = col === 0 || col === 2 ? 1 : -1; lay(m - 0.8, m + 0.8, Math.min(v, v + dir * 11), Math.max(v, v + dir * 11), 'concrete'); }
    yield;

    // ================================================ the promenade
    // red brick where paths meet the shore path
    for (const [s, v, size] of CROSSINGS) lay(s - size / 2, s + size / 2, v - size / 2, v + size / 2, 'red');
    // the square at the end of Sepa, the brick path north beside it, the grey slabs, the brick wedge to the shore
    lay(SQUARE.s0, SQUARE.s1, SQUARE.v0, SQUARE.v1, 'red');
    lay(78, 152, 87.6, 91.6, 'red');
    lay(135, 142, 79, 86, 'concrete');
    K.ribbon(F, 133, 145, (s) => 72 + (s - 133) * 1.3, () => 87.6, 'red', true);
    // the car park at the end of Sepa: its bays
    for (let s = 88; s <= 120.1; s += 2.5) { line(s - 0.05, s + 0.05, 70.3, 75.0); line(s - 0.05, s + 0.05, 81.2, 85.9); }
    yield;
    // the playground's sand, its grass, the long rusty edge along the path, the mound and the slide
    const FP = flatPaint(hb, 0.07);
    {
      const q = SAND.map(([s, v]) => L(s, v));
      // (in a grid of pieces both ways, so the paint follows the ground's rises and the air photo under it stays hidden)
      const mix = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
      const grid = (a, b, c, d, hex, nu, nv) => { for (let j = 0; j < nv; j++) FP.quad(mix(a, d, j / nv), mix(b, c, j / nv), mix(b, c, (j + 1) / nv), mix(a, d, (j + 1) / nv), hex, nu); };
      grid(q[0], q[1], q[2], q[3], 0xd8c79c, 14, 12);
      for (const t of SAND_GRASS) { const r = t.map(([s, v]) => L(s, v)); grid(r[0], r[1], r[2], r[2], 0x6d9150, 6, 4); }
      const [e0, e1] = EDGE.map(([s, v]) => L(s, v));
      for (let i = 0; i < 4; i++) A.bar([e0[0] + (e1[0] - e0[0]) * i / 4, e0[1] + (e1[1] - e0[1]) * i / 4], [e0[0] + (e1[0] - e0[0]) * (i + 1) / 4, e0[1] + (e1[1] - e0[1]) * (i + 1) / 4], 0.22, -0.2, 0.5, 0x7b4a2c);
      // the mound: the dome the wheels feel, drawn on the ground's own heights; a red rubber pad on its top
      const my = hb(mx, mz);
      const domeGeo = (rMax, lift) => {
        const pts = [];
        for (let k = 9; k >= 0; k--) { const r = rMax * k / 8; pts.push(new THREE.Vector2(r, 0)); }   // (one ring past the foot)
        const g = new THREE.LatheGeometry(pts, 16), a = g.attributes.position;
        for (let k = 0; k < a.count; k++) a.setY(k, h(mx + a.getX(k), mz + a.getZ(k)) + lift - my);
        g.computeVertexNormals();
        return g;
      };
      p.add(domeGeo(MR, 0.06), 0xd8c79c, mx, my, mz);
      p.add(domeGeo(0.7, 0.09), 0xc62a2a, mx, my, mz);
      // the slide: down the mound's east side, lying on it in four pieces
      const ss = MOUND[0] - 0.4, on = (v) => { const [x, z] = L(ss, v); return [x, h(x, z) + 0.05, z]; };
      for (let k = 0; k < 4; k++) {
        const a = on(MOUND[1] + 0.6 + k * 0.6), b = on(MOUND[1] + 0.6 + (k + 1) * 0.6);
        const len = Math.hypot(b[0] - a[0], b[2] - a[2]), pitch = Math.atan2(a[1] - b[1], len), L3 = Math.hypot(len, a[1] - b[1]) + 0.02;
        const cx = (a[0] + b[0]) / 2, cy = (a[1] + b[1]) / 2, cz = (a[2] + b[2]) / 2;
        p.add(new THREE.BoxGeometry(0.62, 0.04, L3).rotateX(-pitch), 0xc9ced3, cx, cy, cz, YAW - Math.PI / 2);
        for (const sgn of [-1, 1]) p.add(new THREE.BoxGeometry(0.05, 0.16, L3).rotateX(-pitch).translate(sgn * 0.33, 0.06, 0), 0xb5bbc2, cx, cy, cz, YAW - Math.PI / 2);
      }
    }
    {
      // the swings: a red frame of four legs and a beam, two seats
      const [x, z] = L(...SWING), y = h(x, z), Hs = 2.6;
      for (const e of [-2.1, 2.1]) {
        const top = [...L(SWING[0], SWING[1] + e)];
        for (const d of [-0.85, 0.85]) { const f = L(SWING[0] + d, SWING[1] + e); p.add(rod([f[0], y - 0.1, f[1]], [top[0], y + Hs, top[1]], 0.06), 0xc42b2b, 0, 0, 0); }
      }
      const b0 = L(SWING[0], SWING[1] - 2.2), b1 = L(SWING[0], SWING[1] + 2.2);
      p.add(rod([b0[0], y + Hs, b0[1]], [b1[0], y + Hs, b1[1]], 0.07), 0xc42b2b, 0, 0, 0);
      for (const e of [-0.85, 0.85]) {
        const q = L(SWING[0], SWING[1] + e);
        for (const d of [-0.22, 0.22]) { const r = L(SWING[0] + d, SWING[1] + e); p.add(rod([r[0], y + 0.5, r[1]], [q[0], y + Hs, q[1]], 0.012, 4), 0x50545a, 0, 0, 0); }
        p.box(0.5, 0.05, 0.2, 0x1f2124, q[0], y + 0.48, q[1], YAW);
      }
      p.box(5.0, 0.04, 2.4, 0x6a6e70, x, y + 0.06, z, YAW);
    }
    {
      // the rope pyramid: four red ropes from the corners to the mast's top, rings of rope round it
      const [x, z] = L(...PYRAMID), y = h(x, z), Hp = 4.2, R = 2.0;
      p.add(new THREE.CylinderGeometry(0.07, 0.09, Hp + 0.3, 8), 0xb8bec4, x, y + (Hp + 0.3) / 2, z);
      const cs = [[-R, -R], [R, -R], [R, R], [-R, R]].map(([ds, dv]) => L(PYRAMID[0] + ds, PYRAMID[1] + dv));
      for (const c of cs) p.add(rod([c[0], y, c[1]], [x, y + Hp, z], 0.04), 0xc42b2b, 0, 0, 0);
      for (const k of [0.25, 0.5, 0.75]) {
        const rr = cs.map((c) => [x + (c[0] - x) * (1 - k), y + Hp * k, z + (c[1] - z) * (1 - k)]);
        for (let i = 0; i < 4; i++) p.add(rod(rr[i], rr[(i + 1) % 4], 0.025, 4), 0xc42b2b, 0, 0, 0);
      }
      for (const c of cs) p.box(0.25, 0.25, 0.25, 0x6a6e70, c[0], y + 0.1, c[1], YAW);
    }
    yield;
    // the wooden steps down to the beach: each tread on top of the highest ground under it, so the boards always
    // stand clear of the grass (1 Dec: on the flat top they had sunk into it), stepping down only where the slope does
    for (const [[s, v], [ds, dv], n] of STEPS) {
      const yaw = Math.atan2(-(F.U[1] * ds + F.V[1] * dv), F.U[0] * ds + F.V[0] * dv);
      for (let k = 0; k < n; k++) {
        const c = [s + ds * 1.45 * k, v + dv * 1.45 * k], [x, z] = L(...c);
        let gMax = -Infinity, gMin = Infinity;
        for (const a of [-0.75, 0, 0.75]) for (const b of [-1.05, 0, 1.05]) {
          const q = L(c[0] + ds * a - dv * b, c[1] + dv * a + ds * b), g = h(q[0], q[1]);
          gMax = Math.max(gMax, g); gMin = Math.min(gMin, g);
        }
        const y = gMax + 0.14, y0 = gMin - 0.15;
        p.box(1.5, y - y0, 2.1, 0x9a8b77, x, (y + y0) / 2, z, yaw);
        for (const e of [-0.6, -0.3, 0, 0.3, 0.6]) { const q = [x + Math.cos(yaw) * e, z - Math.sin(yaw) * e]; p.box(0.025, 0.012, 2.1, 0x6d6152, q[0], y + 0.006, q[1], yaw); }
      }
    }
    // lamp masts: black, slim, a flat round head
    for (const [s, v] of MASTS) {
      const [x, z] = L(s, v), y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.06, 0.09, 6.6, 8), 0x1d1e21, x, y + 3.3, z);
      p.add(new THREE.CylinderGeometry(0.42, 0.42, 0.07, 16), 0x1d1e21, x, y + 6.62, z);
      p.add(new THREE.CylinderGeometry(0.34, 0.34, 0.02, 16), 0xe8e6dc, x, y + 6.575, z);
      p.box(0.24, 0.24, 0.24, 0xd8d6cf, x, y + 0.12, z);
    }
    // the information board by the square (the benches and bins along the path are the map's own)
    {
      const [x, z] = L(125.5, 72.6), y = h(x, z);
      for (const e of [-0.6, 0.6]) { const q = L(125.5 + e, 72.6); p.box(0.08, 1.7, 0.08, 0x2a2c30, q[0], y + 0.85, q[1]); }
      p.box(1.4, 0.9, 0.06, 0x2a2c30, x, y + 1.45, z, YAW);
      p.box(1.3, 0.8, 0.02, 0xe7e2d2, x - F.V[0] * 0.04, y + 1.45, z - F.V[1] * 0.04, YAW);
    }
    yield;
    yield* K.finishSteps();
    group.add(FP.mesh());
    yield;

    // ================================================ the lawns: the two blocks of gardens, the park between the houses and the shore path
    // (kept off the map's paths)
    const G = streetKit(world, group, { shadows, offRoads: true });
    yield* G.roadsAround([L(-50, -80), L(-50, 66), L(160, -80), L(160, 66)], 20);
    const Fv = frame(O, F.V);                                       // t along v, lat = -s
    const sPath = (v) => { for (let i = 1; i < PATH.length; i++) if (PATH[i][1] >= v) { const a = PATH[i - 1], b = PATH[i]; return a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]); } return PATH[PATH.length - 1][0]; };
    // (in 10 m pieces: each cell is tested against the paths, about 20 ms for a whole block)
    for (const [a, b, v0, v1] of [[-44.5, 47.5, -58.4, -30.6], [-44.5, 82, 21.0, 48.3]]) {
      for (let s = a; s < b - 0.01; s += 10) { G.ribbon(F, s, Math.min(b, s + 10), v0, v1, 'lawn', true); if (jobs.late()) yield; }
    }
    yield;
    for (const [v0, v1, sTop] of [[-76, -15, 48.5], [-15, 5, 96], [5, 37, 82.5]]) {
      // (laid up to just short of the path's middle: offRoads moves its edge out to the path's edge, smoothly)
      for (let v = v0; v < v1 - 0.01; v += 4) { G.ribbon(Fv, v, Math.min(v1, v + 4), (t) => -(sPath(t) - 0.6), () => -sTop, 'lawn', true); if (jobs.late()) yield; }
      yield;
    }
    yield* G.finishSteps();
    yield;

    // ================================================ the boulders, as stones the car feels
    const list = [...ROCKS];
    let seed = 5;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i + 1 < SHORE.length; i++) {
      const [a, b] = [SHORE[i], SHORE[i + 1]];
      for (let k = 0; k < 3; k++) { const t = rnd(); list.push([a[0] + (b[0] - a[0]) * t + (rnd() - 0.5) * 3, a[1] + (b[1] - a[1]) * t + (rnd() - 0.5) * 3, 0.35 + rnd() * 0.75]); }
    }
    const mesh = new THREE.InstancedMesh(rockGeometry(false), new THREE.MeshLambertMaterial({ vertexColors: true }), list.length);
    mesh.receiveShadow = true; mesh.castShadow = shadows;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), pv = new THREE.Vector3(), sv = new THREE.Vector3(), c = new THREE.Color();
    const felt = [];
    list.forEach(([s, v, r], k) => {
      const [x, z] = L(s, v), gy = h(x, z), yaw = rnd() * Math.PI * 2, tall = 0.6 + 0.3 * rnd();
      q.setFromEuler(e.set((rnd() - 0.5) * 0.4, yaw, (rnd() - 0.5) * 0.4));
      sv.set(r * (1 + 0.25 * rnd()), r * tall, r * (0.85 + 0.25 * rnd()));
      mesh.setMatrixAt(k, m4.compose(pv.set(x, gy + r * tall * 0.3, z), q, sv));
      const val = 0.27 + 0.13 * rnd(), warm = rnd();                // weathered granite: grey, some of it pinkish
      mesh.setColorAt(k, c.setRGB(val, val * (0.9 + 0.08 * (1 - warm)), val * (0.86 + 0.12 * (1 - warm))));
      if (r > 0.45) felt.push({ x, z, a: sv.x * 0.95, b: sv.z * 0.95, cs: Math.cos(yaw), sn: Math.sin(yaw), h: r * tall, gy });
    });
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    group.add(still(mesh));
    world.addStones(felt);
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: KL_CARS.length, houses: HOUSES.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![L(-55, -80), L(-55, 60), L(80, -70), L(80, 80), L(150, 60), L(60, -120), L(0, 125), L(-36, 158)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'kopli liinid');
    },
  };
}
