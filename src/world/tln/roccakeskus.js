// The car park of Rocca al Mare keskus, Paldiski mnt 102: the big lot between the mall and the Paldiski road where
// Tallinn's cars meet in the evenings (Martin, 30 Nov 2026: "very nice expert detailing to all these areas based on
// ortos mapillary etc. Tone of the tarmac, lines, facades kerbstones everything"; the second of Tallinn's car places).
// Tallinn only.
//
// Read from the Land Board's 2025 air photo at 10 cm a pixel (measured only, never pasted), turned into the rows'
// own frame (u along the mall's front, v away from it), its slanted air photos of May 2024 and street photos of
// 2025 (the mall's front):
//  - the tarmac: an old pale grey to the lot's real outline, darker where it was mended (the entry from the west,
//    the strips across the middle lane), the pale concrete forecourt along the mall;
//  - the bays: 20 double rows 17 m apart, 13 bays a side 2.68 m wide in the upper block, the lower block's rows as
//    long as each really is (5, 8 bays, the two slanted rows, none east of the burger house), the half row at the
//    west end, the 45 degree bays along the forecourt; the blue bays by the doors, the green charging bays, the
//    yellow hatched box; the four wide zebra crossings with a speed bump either side;
//  - the islands: a kerbed, planted one with its tree at the head of every row, a concrete one at its foot and at
//    the head of the lower block, the white painted ends at the bottom; the lamp masts on every third island and
//    along the bottom, the trolley shelters, the thujas and flag poles on the forecourt;
//  - the mall's front, 325 m: the dark screen over a pale wall, the big white ROCCA AL MARE letters and the shops'
//    names where the photos have them, the crimson supermarket end, doors and shop windows at the ground, the blue
//    glass porch of the main door and the east door's green one. The mall's other walls lose their made-up windows.
// Parked cars: RK_CARS (src/world/parked.js), more of them toward the doors as on the photo.
// Built in small steps through the work queue when the car comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, inRing, boxOf, painterFor, glass, wallQuads, flatPaint } from './culture.js';
import * as plant from '../plantings.js';

// ---------------------------------------------------------------- the rows' frame
const P0 = [-11150, 4300], EU = [0.90490135, -0.42562136], EV = [0.42562136, 0.90490135];
const L = (u, v) => [P0[0] + u * EU[0] + v * EV[0], P0[1] + u * EU[1] + v * EV[1]];
const UV = (x, z) => [(x - P0[0]) * EU[0] + (z - P0[1]) * EU[1], (x - P0[0]) * EV[0] + (z - P0[1]) * EV[1]];
const F = frame(P0, EU);                                   // F.at(u, v) = L(u, v)
const YAW = Math.atan2(-EU[1], EU[0]);                     // of a box lying along u
const SEC = '-16_7', SX0 = -11040, SZ0 = 3680;
const CENTRE = L(165, 55);
const ring = (uv) => uv.map(([u, v]) => L(u, v));

// tones as roadtex.js reads them: brightness, warmth (128 neutral), and 31 to 87 for smooth hand-laid tarmac that
// lets little of the photo through (the photo has the cars of the day it was taken)
const TONE = { lot: 'rgb(176,131,56)', mend: 'rgb(124,126,50)', fore: 'rgb(212,134,44)' };
const LOT = ring([[-9, 21], [30, 21], [30, 17.2], [322, 17.2], [336, 21], [347, 32], [347, 73], [318, 75], [318, 88], [266, 88], [266, 108], [-9, 108]]);
const FORE = ring([[10, 11.2], [324, 9.5], [322, 17.2], [30, 17.2], [30, 21], [10, 21]]);
const MENDS = [[[-9, 57], [7, 63.5], [7, 70], [-9, 66]], [[45.5, 69], [65.5, 69], [65.5, 70.2], [45.5, 70.2]], [[103, 67.4], [122, 67.4], [122, 74], [103, 74]], [[214, 22], [221, 22], [221, 26.6], [214, 26.6]]].map(ring);
const LOTBOX = boxOf([LOT]);
const inLot = (x, z) => x > LOTBOX[0] && x < LOTBOX[2] && z > LOTBOX[1] && z < LOTBOX[3] && inRing(LOT, x, z);
if (TALLINN) { surfaceArea(LOT, SURFACE.PAVED); surfaceArea(FORE, SURFACE.PAVED); }

// ---------------------------------------------------------------- the rows
const SPINE = (k) => 19.3 + 17 * k, ROWS = 20;
const UP0 = 29.8, UPW = 2.68, UPN = 13;                    // the upper block: from the tree island to the foot island
const LO0 = 77.3, LOW = 2.8;                               // the lower block
// bays a side in the lower block, by row (0: none; 'a': the slanted rows)
const LOWER = [8, 5, 5, 5, 8, 8, 8, 8, 8, 8, 8, 'a', 'a', 8, 0, 0, 0, 0, 0, 0];
const LOWISLE = 16;                                        // rows with an island at the lower block's head
// the 45 degree bays along the forecourt: [from u, to u] of their kerb ends, 3.7 m apart
const SLANT = [[41.8, 106.5], [118.2, 144], [157.2, 165], [216.5, 260]];
const BLUE = [[34, 41], [168, 179], [201.5, 215], [263, 277]];        // the blue bays, slanted like the rest
// zebra crossings over the lane along the mall: [u0, u1, v0, v1]
const ZEBRA = [[11.8, 26.8, 21.4, 27], [109.6, 114, 17.6, 26.8], [180, 200, 21.4, 27], [279, 304, 21.4, 27]];
const BUMPS = [11.3, 27.3, 109.1, 114.6, 179.6, 200.5, 278.5, 304.6];  // speed bumps across that lane, by u
const MASTS = [0, 3, 6, 9, 12, 15, 18];                    // the rows whose foot island carries a tall lamp mast
const LOWLAMPS = [22, 54.2, 86.4, 118.6, 150.8, 183, 215.2];
const TROLLEYS = [[55.6, 54.2], [221.2, 61.6], [273.4, 61.2], [327.6, 58.8]];
const THUJAS = [33, 39, 45.1, 51.1, 55.8, 61.5, 67.4, 73.4, 79.4, 85.5, 103.2, 109.3, 139.6, 145.6, 151.6, 157.4, 163.6, 169.6, 175.6, 199.6, 205.5, 211.5, 217.4, 229.6, 235.6];
// the shrubs on the rows' end islands: leafy lumps like the map's own, laid with the map squares (src/world/plantings.js)
if (TALLINN) for (let k = 0; k < ROWS; k++) for (const d of [-2.4, 2.4]) { const u = SPINE(k) + d; plant.hedge([L(u - 1.0, 28.2), L(u + 1.0, 28.2)], 0.68, 1.3); }
const POLES = [[-5.4, 11.8], [0.6, 13.1], [6.3, 14.4], [63.6, 15.4], [69.8, 15.4], [201.5, 15.6], [207.5, 15.6], [213, 15.6], [246, 15.4], [252, 15.4], [258, 15.4], [264, 15.4], [270, 15.4]];
// the two glass porches: [u0, u1, v0, v1, height, glass, band]
const PORCHES = [[178.8, 197.6, 11.0, 14.6, 5.2, 0x2f86bd, 0x1d5f8c], [288, 300.5, 10.2, 14.0, 4.6, 0x2a3540, 0x58b548]];

// ---------------------------------------------------------------- the mall's front wall, as the map's model has it
// pieces [u0, u1, top of the wall (m above the sea)], and the wall's line v(u)
const PIECES = [[-0.9, 16.5, 17.0], [16.5, 40.4, 15.9], [42.5, 51.3, 15.8], [51.3, 55.6, 18.0], [55.6, 110, 16.7], [110, 114.7, 16.7], [114.7, 120.7, 18.4], [120.7, 125.4, 17.7],
  [125.4, 176, 15.0], [176, 183.9, 15.0], [183.9, 242, 14.9], [242, 280.9, 14.9], [306.4, 324.2, 12.5]];
const LINE = [[-0.9, 3.8], [16.5, 9.2], [40.4, 11.3], [42.5, 11.7], [55.6, 11.7], [114.7, 11.3], [183.9, 11.0], [280.9, 10.6], [306.4, 7.7], [324.2, 7.7]];
function wallV(u) {
  for (let i = 0; i + 1 < LINE.length; i++) if (u <= LINE[i + 1][0]) { const [a, va] = LINE[i], [b, vb] = LINE[i + 1]; return va + (vb - va) * Math.max(0, Math.min(1, (u - a) / (b - a))); }
  return LINE[LINE.length - 1][1];
}
// The picture: five strips of the front, each 68 m by 10 m at 15 pixels a metre, one under the other. A strip's
// foot is at a fixed height above the sea (YB), so that what is painted sits right on a sloping lot.
const PPM = 15, AW = 1024, AH = 768;
const STRIPS = [{ u0: -0.9, u1: 55.6, yb: 7.5, m: (u) => u + 0.9 }, { u0: 55.6, u1: 110, yb: 7.2, m: (u) => u - 55.6 }, { u0: 110, u1: 176, yb: 6.5, m: (u) => u - 110 },
  { u0: 176, u1: 242, yb: 5.5, m: (u) => u - 176 }, { u0: 242, u1: 324.2, yb: 5.0, m: (u) => (u < 290 ? u - 242 : u - 306.4 + 40) }];
const stripOf = (u) => STRIPS.findIndex((s) => u >= s.u0 - 0.01 && u < s.u1 + 0.01);
const REG = (i) => ({ x: 0, y: i * 10, w: 68, h: 10 });
const DARK = { x: 0, y: 50.3, w: 4, h: 0.6 };
const COL = { light: '#cfcdc6', plinth: '#a3a19b', screen: '#222a27', grid: 'rgba(255,255,255,0.055)', crimson: '#cf2f55', white: '#f3f2ee', glass: '#1d2328' };
// names on the screen: [text, u, height of its middle above the ground, size (m), font]
const BIG = '700', IT = 'italic 800';
const NAMES = [
  ['SELVER', 7.8, 5.9, 2.3, '800'], ['APOTHEKA', 21.2, 2.75, 0.62, '700'],
  ['cropp', 46.8, 6.4, 1.0, IT], ['NEW YORKER', 53, 6.6, 0.8, '800'], ['house', 46.8, 4.9, 1.0, '800'], ['LINDEX', 53, 4.9, 1.0, '600'],
  ['HALDJA', 144.6, 4.6, 0.62, '700'], ['GOLDTIME', 152.6, 6.4, 0.7, IT], ['SKECHERS', 152.6, 5.4, 0.72, IT], ['TOMMY', 152.6, 4.4, 0.62, '700'],
  ['H&M', 199.4, 5.3, 1.9, IT], ['KFC', 203.4, 6.9, 0.9, '800'], ['weekend.ee', 205.8, 4.4, 0.8, '700'], ['HEMTEX', 208.4, 6.2, 0.62, '700'], ['VISION CENTER', 211.4, 7.4, 0.52, '700'],
  ['Rademar', 217.6, 6.3, 1.1, IT], ['pepco', 215.4, 4.7, 1.0, '800'], ['SPORTLAND', 224, 5.5, 0.85, IT], ['DANIJA', 225, 7.3, 0.6, '700'], ['iDeal', 232, 7.3, 0.85, '700'], ['I.L.U', 232, 6.2, 0.9, '600'], ['MACTA BEAUTY', 235.6, 5.1, 0.55, '700'],
  ['LONAS', 250, 7.1, 1.1, '600'], ['POLARN O. PYRET', 259.6, 7.2, 0.62, '700'], ['euronics', 270.6, 7.1, 0.9, '800'], ['Telia', 247.4, 5.9, 0.9, '800'], ['Arvutitark', 253.8, 5.9, 0.78, IT], ['omniva', 261, 5.9, 0.9, '700'],
  ['APOLLO', 268.4, 5.9, 0.9, '800'], ['pet city', 247.4, 4.7, 0.8, '800'], ['EVELATUS', 255.6, 4.7, 0.62, '700'], ['TELE2', 261.6, 4.7, 0.7, '800'], ['WENDRE', 268.6, 4.7, 0.66, '600'], ['CONFIDO', 275.8, 4.7, 0.66, '800'],
];
// the mall's own letters, one by one where the slanted photos have them
const LETTERS = [['R', 67.5], ['O', 73.2], ['C', 78.9], ['C', 84.6], ['A', 90.3], ['A', 101.3], ['L', 107], ['M', 115.6], ['A', 122], ['R', 127.6], ['E', 132.3]];
// at the ground: [u0, u1, kind]
const DOORS = [[17, 25.5, 'glass'], [49, 51.7, 'door'], [56, 57.5, 'door'], [61, 66, 'board'], [67.5, 70.5, 'locker'], [105.4, 106.6, 'win'], [107.4, 108.6, 'win'], [109.4, 110, 'win'], [111.4, 112.6, 'win'],
  [115.6, 117, 'door'], [119.8, 121.5, 'door'], [135.6, 136.8, 'door'], [137.5, 142, 'glass'], [146.8, 148.4, 'door'], [149, 150.5, 'door'],
  [200, 206, 'red'], [209.5, 212, 'door'], [219, 223, 'glass'], [225, 241.6, 'glass'], [243, 280.4, 'glass'], [308, 322.6, 'glass']];

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw). More of them toward the doors at the east end, as on the
// photo, and a row of old ones at the quiet bottom of the lot.
const nose = (U) => Math.atan2(U[0], -U[1]);
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey'];
  let seed = 41;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let k = 0; k < ROWS; k++) for (const side of [-1, 1]) for (let j = 0; j < UPN; j++) {
    const want = k >= 15 ? 0.2 : k >= 10 ? 0.13 : k >= 5 ? 0.05 : 0.025, r = rnd(), a = rnd(), b = rnd(), c = rnd();
    if (r > want || out.length >= 44) continue;
    out.push([...L(SPINE(k) + side * 2.5, UP0 + (j + 0.5) * UPW), nose(a < 0.7 ? [-side * EU[0], -side * EU[1]] : [side * EU[0], side * EU[1]]) + (b - 0.5) * 0.05, IDS[Math.floor(c * IDS.length)], PAINTS[(k * 3 + j + (side > 0 ? 1 : 0)) % PAINTS.length]]);
  }
  [['w201', 'bmwred'], ['f31', 'black'], ['w201', 'silver'], ['accord', 'white'], ['w201', 'black']].forEach(([id, paint], i) => out.push([...L(SPINE(6) + 2.5, LO0 + (i + 2.5) * LOW), nose([-EU[0], -EU[1]]), id, paint]));
  return out;
}
export const RK_CARS = cars();

// ---------------------------------------------------------------- the ground and the map's own buildings
export function rkVectors(vectors) {
  // the map's two lanes through the lot: no lines or kerbs of their own (the lot is laid over them)
  for (const r of vectors.roads) {
    if (r.type !== 'Tänav' || (r.w !== 7.6 && r.w !== 5.6)) continue;
    const n = r.pts.filter((p) => inLot(p[0], p[1])).length;
    if (n < 3) continue;
    r.noKerb = true;
    const keep = r.markKeep; r.markKeep = (x, z) => !inLot(x, z) && (!keep || keep(x, z));
  }
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  over.push({ cover: '#f00', outer: LOT }, { cover: '#f00', outer: FORE });
  tone.push({ outer: LOT, tone: TONE.lot }, { outer: FORE, tone: TONE.fore });
  for (const m of MENDS) tone.push({ outer: m, tone: TONE.mend });
  // ---- the white lines
  const bars = (vectors.extraBars ||= []);
  const bar = (u1, v1, u2, v2, w = 0.12) => { const a = L(u1, v1), b = L(u2, v2); bars.push(a[0], a[1], b[0], b[1], w, 0); };
  for (let k = 0; k < ROWS; k++) {
    const u = SPINE(k);
    bar(u, UP0, u, UP0 + UPN * UPW / 2); bar(u, UP0 + UPN * UPW / 2, u, UP0 + UPN * UPW);                  // the spine, in two for the slope
    for (let j = 1; j < UPN; j++) { const v = UP0 + j * UPW; bar(u - 4.9, v, u, v); bar(u, v, u + 4.9, v); }
    const n = LOWER[k];
    if (n === 'a') {
      for (let j = 0; j < 6; j++) { const v = 79 + j * 3.7; bar(u - 5, v + 2, u, v); bar(u, v, u + 5, v - 2); }
    } else if (n) {
      bar(u, LO0, u, LO0 + n * LOW);
      for (let j = 1; j < n; j++) { const v = LO0 + j * LOW; bar(u - 4.9, v, u, v); bar(u, v, u + 4.9, v); }
    }
    if (k < 14) {                                                                                           // the white painted end at the bottom: its outline and hatching
      bar(u - 3.6, 100.2, u + 3.6, 100.2); bar(u - 3.6, 101.5, u + 3.6, 101.5); bar(u - 3.6, 100.2, u - 3.6, 101.5); bar(u + 3.6, 100.2, u + 3.6, 101.5);
      for (let s = -2.7; s < 3; s += 1.8) bar(u + s, 101.5, u + s + 0.9, 100.2);
    }
  }
  // the half row at the west end
  bar(1.3, 39.7, 1.3, 55.7);
  for (let j = 0; j < 6; j++) { const v = 41 + j * UPW; bar(-3.6, v, 1.3, v); bar(1.3, v, 6.2, v); }
  // the slanted bays along the forecourt (and round the blue ones)
  for (const [s0, s1] of [...SLANT, ...BLUE]) for (let s = s0; s <= s1 + 0.01; s += 3.7) bar(s, 17.35, s + 4.15, 21.5);
  // the zebra crossings: stripes along the lane, half a metre wide, a metre apart, in pieces for the slope
  for (const [u0, u1, v0, v1] of ZEBRA) {
    const n = Math.max(1, Math.round((u1 - u0) / 6));
    for (let v = v0 + 0.35; v < v1; v += 1) for (let i = 0; i < n; i++) bar(u0 + (u1 - u0) * i / n, v, u0 + (u1 - u0) * (i + 1) / n, v, 0.5);
  }
}

export function rkWalls(walls) {
  // the mall is one block on the map with twenty surveyed colours: all of them the pale wall, no made-up windows
  const a = (walls && walls.sectors && walls.sectors[SEC]) || [], list = [];
  for (let i = 0; i < a.length; i += 4) if (a[i] === -2360) list.push({ base: -2360, x: a[i + 1] / 10 + SX0, z: a[i + 2] / 10 + SZ0, wall: 0xcfcdc6, roof: 0xb7b9b7, reach: 60 });
  plainColours(walls, SEC, SX0, SZ0, list);
}

// ---------------------------------------------------------------- the place
export function createRoccaKeskus(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the tarmac (the islands' trees are planted here)
  world.addClearing({ test: (x, z) => inLot(x, z) && UV(x, z)[1] < 103 });
  const trees = [];
  for (let k = 0; k < 14; k++) trees.push([...L(SPINE(k) + (k === 13 ? 2 : 0), 28.2), k % 3 === 1 ? 9.5 : 7 + (k % 4) * 0.5, k % 3 === 1 ? 1.7 : 2.6, k % 3 === 1 ? 1 : 0]);
  trees.push([...L(0.2, 29.4), 6.5, 2.4, 0], [...L(-9.5, 29.4), 7, 2.6, 0]);
  world.addTrees(trees);
  // what stops a car: the masts and lamps, the trolley shelters, the porches, the flag poles
  const solids = [];
  for (const k of MASTS) { const [x, z] = L(SPINE(k), 65.6); solids.push({ x, z, yaw: 0, hx: 0.18, hz: 0.18 }); }
  for (const u of LOWLAMPS) { const [x, z] = L(u, 101.9); solids.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 }); }
  for (const [u, v] of TROLLEYS) { const [x, z] = L(u, v); solids.push({ x, z, yaw: YAW, hx: 2.0, hz: 2.3 }); }
  for (const [u0, u1, v0, v1] of PORCHES) { const [x, z] = L((u0 + u1) / 2, (v0 + v1) / 2); solids.push({ x, z, yaw: YAW, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }); }
  for (const [u, v] of POLES) { const [x, z] = L(u, v); solids.push({ x, z, yaw: 0, hx: 0.1, hz: 0.1 }); }
  world.addSolids(solids);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const G = (u, v = 13) => h(...L(u, v));

    // ---- paint on the ground: the blue bays, the green ones, the yellow box, the lower islands' white ends
    const FP = flatPaint(h);
    const slant = (s0, s1, hex) => FP.quad(L(s0, 17.35), L(s1, 17.35), L(s1 + 4.15, 21.5), L(s0 + 4.15, 21.5), hex, 2);
    for (const [s0, s1] of BLUE) slant(s0 + 0.1, s1 + 3.6, 0x5f93c4);
    for (const side of [-1, 1]) FP.quad(L(SPINE(0) + side * 0.15, UP0 + 0.1), L(SPINE(0) + side * 0.15, UP0 + 3 * UPW), L(SPINE(0) + side * 4.8, UP0 + 3 * UPW), L(SPINE(0) + side * 4.8, UP0 + 0.1), 0x7fc79a);
    FP.quad(L(SPINE(1) - 4.8, UP0 + UPW), L(SPINE(1) - 4.8, UP0 + 4 * UPW), L(SPINE(1) + 4.8, UP0 + 4 * UPW), L(SPINE(1) + 4.8, UP0 + UPW), 0xb9d6a8);
    // the yellow hatched box by the forecourt: its outline and its crosses
    {
      const Y = 0xd8b93a, t = 0.07;
      const line = (a, b) => { const d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(d[0], d[1]), n = [-d[1] / l * t, d[0] / l * t]; FP.quad(L(a[0] - n[0], a[1] - n[1]), L(b[0] - n[0], b[1] - n[1]), L(b[0] + n[0], b[1] + n[1]), L(a[0] + n[0], a[1] + n[1]), Y); };
      const c = [[145.5, 17.35], [156, 17.35], [160.1, 21.5], [149.6, 21.5]];
      for (let i = 0; i < 4; i++) line(c[i], c[(i + 1) % 4]);
      for (let i = 0; i < 3; i++) { const s = 145.5 + i * 3.5; line([s, 17.35], [s + 7.6, 21.5]); line([s + 3.5, 17.35], [s + 4.1, 21.5]); }
    }
    yield;

    // ---- the picture of the mall's front
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = COL.light; g.fillRect(0, 0, cv.width, cv.height);
    for (let i = 0; i < STRIPS.length; i++) {
      const S = STRIPS[i], P = painterFor(g, REG(i), PPM, k);
      const ground = (u) => G(u, wallV(u) + 1.2) - S.yb;
      // the screen over the pale wall, in three-metre steps along the sloping lot; crimson at the supermarket's end
      for (const [r0, r1] of i === 4 ? [[242, 281], [306.4, 324.2]] : [[S.u0, S.u1]]) for (let u = r0; u < r1; u += 3) {
        const ub = Math.min(r1, u + 3), m0 = S.m(u), m1 = S.m(ub) + 0.02, gy = ground((u + ub) / 2), sb = Math.round((gy + 3.4) * 4) / 4;
        P.r(m0, sb, m1, 10, u < 25.5 ? COL.crimson : COL.screen);
        P.r(m0, 0, m1, gy + 0.32, COL.plinth);
        if (u >= 25.5) {
          for (let y = sb + 1.25; y < 10; y += 1.25) P.r(m0, y, m1, y + 0.03, COL.grid);
          for (let m = Math.ceil(m0 / 1.5) * 1.5; m < m1 - 0.03; m += 1.5) P.r(m, sb, m + 0.03, 10, COL.grid);
        }
      }
      yield;
      // doors, shop windows and boards at the ground
      for (const [u0, u1, kind] of DOORS) {
        if (stripOf((u0 + u1) / 2) !== i) continue;
        const m0 = S.m(u0), m1 = S.m(u1), gy = ground((u0 + u1) / 2);
        if (kind === 'door') { P.r(m0 - 0.12, gy, m1 + 0.12, gy + 2.62, '#6a6d70'); glass(P, m0, gy + 0.05, m1, gy + 2.5, { bay: 1.3, sky: false, frame: '#3a3d41' }); }
        else if (kind === 'glass') glass(P, m0, gy + 0.2, m1, gy + 3.0, { bay: 2.6, ys: [gy + 2.3], sky: false, frame: '#3a3d41' });
        else if (kind === 'win') glass(P, m0, gy + 1.0, m1, gy + 2.3, { bay: 1.3, sky: false, frame: '#e4e2dc' });
        else if (kind === 'board') { P.r(m0, gy + 0.3, m1, gy + 2.0, '#c9d12e'); for (let s = m0 + 0.3; s < m1 - 0.3; s += 0.9) P.r(s, gy + 0.55, s + 0.6, gy + 1.75, '#aab31f'); }
        else if (kind === 'locker') { P.r(m0, gy + 0.05, m1, gy + 2.1, '#d9d9d6'); P.r(m0 + 0.3, gy + 0.3, m0 + 1.5, gy + 1.9, '#c92f35'); }
        else if (kind === 'red') { P.r(m0, gy + 0.6, m1, gy + 2.8, '#c22b2f'); P.text('KFC', (m0 + m1) / 2, gy + 1.7, 0.9, COL.white, '800'); }
      }
      // the names
      for (const [t, u, hh, size, font] of NAMES) if (stripOf(u) === i) P.text(t, S.m(u), ground(u) + hh, size, COL.white, font);
      for (const [t, u] of LETTERS) {
        if (stripOf(u) !== i) continue;
        const top = PIECES.find((q) => u >= q[0] && u < q[1])[2] - S.yb;
        P.text(t, S.m(u), Math.min(ground(u) + 5.75, top - 2.0), 4.5, COL.white, BIG);
      }
      yield;
    }
    { const P = painterFor(g, DARK, PPM, k); P.r(0, 0, DARK.w, DARK.h, COL.screen); }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(AW, AH, PPM);
    for (const [pa, pb, top] of PIECES) {
      const n = Math.max(1, Math.ceil((pb - pa) / 11));
      for (let j = 0; j < n; j++) {
        const ua = pa + (pb - pa) * j / n, ub = pa + (pb - pa) * (j + 1) / n, i = stripOf((ua + ub) / 2), S = STRIPS[i], R = REG(i);
        const a = L(ua, wallV(ua) + 0.07), b = L(ub, wallV(ub) + 0.07);
        const y0 = Math.max(S.yb, Math.min(h(...L(ua, wallV(ua) + 1.2)), h(...L(ub, wallV(ub) + 1.2))) - 0.3), y1 = Math.min(top + 0.02, S.yb + 10);
        Q.face(a, b, y0, y1, { x: R.x, y: R.y + (S.yb + 10 - y1), w: R.w, h: y1 - y0 }, S.m(ua), S.m(ub));
        if (top + 0.02 > y1 + 0.01) Q.face(a, b, y1, top + 0.02, DARK, 0.2, 3.8);
      }
    }
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---- the boxes
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const p = A.p;
    // the islands: planted at the head of each row, concrete at its foot and at the lower block's head
    for (let k = 0; k < ROWS; k++) {
      const u = SPINE(k);
      A.island([L(u - 3.3, 28.2), L(u + 3.3, 28.2)], 1.4, 'grey');
      { const [x, z] = L(u, 28.2), y = h(x, z); p.box(8.2, 0.05, 2.2, 0x5a5044, x, y + 0.17, z, YAW); }
      A.island([L(u - 3.3, 65.7), L(u + 3.3, 65.7)], 1.15, 'grey');
      if (k < LOWISLE) A.island([L(u - 3.3, 75.8), L(u + 3.3, 75.8)], 1.15, 'grey');
      if ((k & 3) === 3) yield;
    }
    A.island([L(-2, 57.9), L(4.5, 57.9)], 1.1, 'grey');
    // the island with the sign at the west end: a lawn behind its kerb
    A.island([L(-7.5, 32.5), L(1.5, 32.5)], 4.6, 'grey', 0.12);
    { const [x, z] = L(-3, 32.5); p.box(11.5, 0.06, 8.0, 0x5f8a4a, x, h(x, z) + 0.15, z, YAW); }
    yield;
    // the forecourt's kerb, in pieces along the slope, yellow where the photo has it yellow
    for (let u = 30; u < 322; u += 8) { const ub = Math.min(322, u + 8), yel = ZEBRA.some(([a, b]) => ub > a - 2 && u < b + 2); A.bar(L(u, 17.25), L(ub, 17.25), 0.16, -0.05, 0.13, yel ? 0xd3b53a : 0xc2bfb8); if (((u - 30) & 63) === 56 && jobs.late()) yield; }
    // the speed bumps either side of the crossings: black and yellow blocks across the lane
    for (const u of BUMPS) for (let i = 0; i < 12; i++) { const [x, z] = L(u, 21.1 + i * 0.5); p.box(0.36, 0.06, 0.5, i & 1 ? 0xd7b62f : 0x1e1f22, x, h(x, z) + 0.03, z, YAW); }
    yield;
    // the lamp masts on every third foot island (four heads), and the row of lamps along the bottom
    for (const k of MASTS) { const [x, z] = L(SPINE(k), 65.6); for (const d of [EU, [-EU[0], -EU[1]], EV, [-EV[0], -EV[1]]]) A.lamp(x, z, d, 12, 1.5); }
    for (const u of LOWLAMPS) { const [x, z] = L(u, 101.9); A.lamp(x, z, [-EV[0], -EV[1]], 9, 1.6); }
    yield;
    // the trolley shelters: a clear roof on four posts, the trolleys pushed together under it
    for (const [u, v] of TROLLEYS) {
      const [x, z] = L(u, v), y = h(x, z);
      p.box(4.0, 0.07, 4.6, 0x9db2be, x, y + 2.3, z, YAW);
      for (const du of [-1.9, 1.9]) for (const dv of [-2.2, 2.2]) { const q = L(u + du, v + dv); p.box(0.08, 2.3, 0.08, 0x7d8288, q[0], y + 1.15, q[1], YAW); }
      for (const du of [-1.0, 0, 1.0]) { const q = L(u + du, v - 0.3); p.box(0.55, 0.95, 3.4, 0xb9bdc2, q[0], y + 0.55, q[1], YAW); }
      const s = L(u, v + 2.25); p.box(4.0, 0.5, 0.05, 0x2f8f4f, s[0], y + 2.0, s[1], YAW);
    }
    // the two glass porches: glass walls, a band round the top, frames, the doors' dark middle
    for (const [u0, u1, v0, v1, hh, gl, band] of PORCHES) {
      const um = (u0 + u1) / 2, vm = (v0 + v1) / 2, gy = Math.min(G(u0, v1), G(u1, v1)) - 0.1;
      A.box(F, um, vm, u1 - u0, v1 - v0, 0, hh - 0.9, gl, gy);
      A.box(F, um, vm, u1 - u0 + 0.3, v1 - v0 + 0.3, hh - 0.9, hh, band, gy);
      for (let u = u0; u <= u1 + 0.01; u += (u1 - u0) / 6) A.box(F, u, v1 + 0.03, 0.12, 0.1, 0, hh - 0.9, 0xd9dde0, gy);
      A.box(F, um, v1 + 0.04, (u1 - u0) / 6 - 0.3, 0.08, 0, 2.5, 0x1b2126, gy);
    }
    yield;
    // the thujas along the forecourt (a few of them brown, as on the photo) and the flag poles
    THUJAS.forEach((u, i) => { const [x, z] = L(u, 15.9), hh = 3.0 + (i * 7 % 5) * 0.3; A.thuja(x, z, hh, 0.62, i, i % 6 === 4 ? [0.95, 0.66, 0.42] : undefined, 0.25); p.box(0.9, 0.3, 0.9, 0x8f8d88, x, h(x, z) + 0.15, z, YAW); });
    POLES.forEach(([u, v], i) => {
      const [x, z] = L(u, v), y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.045, 0.07, 9, 8), 0xd4d7da, x, y + 4.5, z);
      const f = L(u + 0.75, v); p.box(1.5, 0.95, 0.03, i % 3 === 1 ? 0x2c6fb7 : 0x2f8f5a, f[0], y + 8.3, f[1], YAW);
    });
    yield;
    yield* A.K.finishSteps();
    const fm = FP.mesh();
    group.add(fm);
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: RK_CARS.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![L(10, 30), L(90, 20), L(170, 60), L(250, 20), L(330, 50), L(120, 100)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'rocca keskus car park');
    },
  };
}
