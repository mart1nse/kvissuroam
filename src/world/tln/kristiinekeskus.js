// The car parks of Kristiine keskus, Endla 45, and the mall's two fronts over them: the big lot south of the mall
// with the orange walls and the white frame over the doors, and the west lot under the sign boards (Martin, 30 Nov
// 2026: "very nice expert detailing to all these areas based on ortos mapillary etc. Tone of the tarmac, lines,
// facades kerbstones everything"; the fourth of Tallinn's car places). Tallinn only.
//
// Read from the Land Board's 2025 air photo at 10 cm a pixel (measured only, never pasted: the rows' middle lines
// and every block's bay lines come from brightness profiles in the rows' own frame), its slanted air photo of May
// 2024 looking north and street photos of September 2025 taken in the lot. The two lots do not lie the same way:
// the south lot's rows run along the mall's front (frame F), the west lot's along its west kerb, 12.7 degrees off
// (frame W). The map's lamps stand on the rows' middle lines already.
//  - the ground: pale worn tarmac, the dark mends where it was dug up, the darker lane along the east edge, the
//    two brick walkways that cross the south lot toward the doors, the pale forecourt;
//  - the south lot: four double rows 17 m apart in three blocks (8, 18 and 11 bays a side, with the drive between
//    the middle and east blocks), the single rows by the mall and along the south kerb, the row along the east
//    edge, the two groups of blue bays by the doors; the paved islands at the rows' east ends and where the
//    slanting lane cuts the west ends; three trolley shelters;
//  - the west lot: the single rows along the kerb and by the wall, two double rows, the row under the bridge, the
//    green charging bays with their chargers, the two yellow keep-clear boxes, the walkway, the green containers;
//  - the mall's south front, 78 m: the grey block with its shop names, the green band and the blue one, the two
//    orange walls on white posts either side of the doors, the white frame with its banner; the west front, 75 m:
//    the black sign boards over the pale ground floor. The mall's other walls lose their made-up windows.
// Parked cars: KR_CARS (src/world/parked.js), more of them toward the doors. Built in small steps through the work
// queue when the car comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, inRing, boxOf, painterFor, glass, wallQuads, flatPaint } from './culture.js';

const P0 = [-6900, 4200];
const F = frame(P0, [0.91954737, -0.39297918]);            // the south lot: u east along the rows, v south from the mall
const W = frame(P0, [0.81065524, -0.58552376]);            // the west lot: u east across the rows, v south along them
const L = F.at, LW = W.at;
const SEC = '-10_7', SX0 = -7200, SZ0 = 3680;
const CENTRE = L(55, 80);
const rect = (f, u0, v0, u1, v1) => [f.at(u0, v0), f.at(u1, v0), f.at(u1, v1), f.at(u0, v1)];

// ---------------------------------------------------------------- the ground
// tones as roadtex.js reads them: brightness, warmth (128 neutral), and 31 to 87 for smooth hand-laid tarmac that
// lets little of the photo through (the photo has the cars of the day it was taken)
const TONE = { lot: 'rgb(168,130,54)', mend: 'rgb(120,126,50)', lane: 'rgb(134,127,52)', walk: 'rgb(142,172,255)', fore: 'rgb(202,133,44)' };
const LOT = [LW(-29.2, -6.3), LW(33.2, -6.3), L(39.1, 54.4), L(118.9, 55.7), L(119.7, 22), L(131.5, 22), L(131.5, 47.6), L(130.8, 47.6), L(130.8, 110.5), L(126.3, 112.5),
  L(126.3, 126), L(125.5, 132.5), L(123, 137), L(119.5, 139.8), L(117, 141.2), L(116.6, 145.3), L(18.5, 145.3), L(9.2, 128), L(8.7, 123.3), L(0, 118), L(-4, 109), LW(-29.2, 96)];
// the forecourt along the south front, out to the kerb between the two groups of blue bays
const FORE = [L(39.1, 54.4), L(118.9, 55.7), L(118.9, 60.3), L(97.6, 60.3), L(97.6, 65.4), L(70.2, 65.4), L(70.2, 60.3), L(39.1, 60.3)];
const WALKS = [rect(F, 22.3, 71, 24.3, 134), rect(F, 82.6, 70, 84.4, 133.5)];
const EASTLANE = rect(F, 119.6, 22, 125.5, 127);
// the dark mends: [u0, v0, u1, v1] in the south lot's frame
const MENDS = [[32.5, 83.5, 48, 87.9], [54, 84.2, 57, 88.6], [60.2, 83.8, 76.6, 88.4], [114.5, 83.5, 119.4, 86], [40, 117.5, 52.5, 122], [62, 118, 64.5, 121.5], [67, 117, 69, 123.5],
  [63.5, 134, 69, 138.5], [75.5, 132, 79, 135.5], [17.5, 117, 22, 122.5], [24.6, 133.8, 36.5, 138], [80.5, 135, 92.5, 140], [93, 135, 101, 138], [-7, 82, -0.6, 92], [0.5, 109, 8.5, 114]];
const LOTBOX = boxOf([LOT]);
const inLot = (x, z) => x > LOTBOX[0] && x < LOTBOX[2] && z > LOTBOX[1] && z < LOTBOX[3] && inRing(LOT, x, z);
if (TALLINN) surfaceArea(LOT, SURFACE.PAVED);

// ---------------------------------------------------------------- the rows
// A half row: bays side by side along one axis of a frame ('u' or 'v'), from a0, n of them w wide, reaching d from
// the line c (a double row's middle line, or a single row's back kerb) toward `side`. mid: this half draws the
// double row's middle line. kind: 'blue' the bays for disabled drivers, 'ev' the charging bays.
const ROWS = [];
const row = (f, along, c, side, a0, n, w, d, mid = 0, kind = '') => ROWS.push({ f, along, c, side, a0, n, w, d, mid, kind });
const pair = (f, along, c, a0, n, w, d) => { row(f, along, c, -1, a0, n, w, d, 1); row(f, along, c, 1, a0, n, w, d); };
const at = (r, t, e) => (r.along === 'u' ? r.f.at(t, r.c + r.side * e) : r.f.at(r.c + r.side * e, t));
const SPV = [77.1, 94.3, 111.2, 128.2], D = 5.3;          // the south lot's four middle lines
for (const v of SPV) { pair(F, 'u', v, 24.82, 18, 2.78, D); pair(F, 'u', v, 85.2, 1, 2.4, D); pair(F, 'u', v, 87.6, 10, 2.75, D); }   // the middle block; the east one, its first bay narrow
pair(F, 'u', SPV[0], -0.14, 8, 2.78, D); pair(F, 'u', SPV[1], -0.14, 8, 2.78, D); pair(F, 'u', SPV[2], 13.76, 3, 2.78, D);       // the west block, cut by the slanting lane
row(F, 'u', 145.2, -1, 26.76, 33, 2.68, 5.2);                                       // along the south kerb
row(F, 'u', 60.3, 1, 27.18, 8, 2.82, 5.2); row(F, 'u', 60.3, 1, 49.74, 1, 2.46, 5.2);   // by the mall
row(F, 'u', 60.3, 1, 52.2, 5, 3.56, 5.2, 0, 'blue'); row(F, 'u', 60.3, 1, 97.8, 5, 3.5, 5.2, 0, 'blue');
row(F, 'v', 131.2, -1, 26.62, 8, 2.62, 5.0); row(F, 'v', 130.5, -1, 47.58, 10, 2.62, 5.0); row(F, 'v', 130.5, -1, 86.88, 8, 2.62, 5.0);   // along the east edge, either side of the way out
row(W, 'v', -29.2, 1, 1.6, 22, 2.8, 5.0);                                           // the west lot: along the kerb,
pair(W, 'v', -12.8, 5.8, 20, 2.75, 5.0); pair(W, 'v', 4.3, 8.29, 20, 2.71, 5.0);    // its two double rows,
row(W, 'v', 21.2, -1, 13.1, 3, 2.8, 4.9); row(W, 'v', 21.2, -1, 21.5, 6, 2.8, 4.9, 0, 'ev'); row(W, 'v', 21.2, -1, 38.3, 8, 2.8, 4.9);   // by the wall, with the charging bays,
row(W, 'u', -5.5, 1, -7.1, 6, 2.9, 5.3);                                            // and under the bridge
// the trolley shelters, [u0, u1, v0, v1] in the south lot's frame; the green containers, the chargers, the yellow
// boxes and the walkway of the west lot in its frame
const TROLLEYS = [[24.9, 27.5, 108.4, 115.2], [72.2, 74.8, 108.6, 115.6], [85.3, 87.6, 93, 99.4]];
const BINS = [[17.4, 19.6, -4.3, 2.4], [19.9, 22.1, -4.3, 2.4], [23.4, 26, 13, 21], [26.6, 29.2, 13, 21]];
const CHARGERS = [[22, 27.6], [22, 31.3], [22, 35]];
const YBOX = [[-11.2, -5.4, -7.2, -0.6], [18.4, 4.6, 30.2, 13.6]];
const ZEBRA = [16.7, 18.2, 4.6, 13.2];
// the paved islands: round ended ones along a line [frame, u0, v0, u1, v1, half width], and the two cut by the
// slanting lane in the south west (rings in F)
const ISLES = [...SPV.map((v) => [F, 117, v - 3.5, 117, v + 3.5, 1.7]), [W, -17.3, 4.4, -8.3, 4.4, 0.45], [W, -17.3, 61.5, -8.3, 61.5, 0.5], [W, -0.2, 7.2, 8.8, 7.2, 0.45], [W, -0.2, 63.3, 8.8, 63.3, 0.5]];
const BEDS = [[[10.4, 107], [13.5, 106.2], [13.5, 116.4]], [[18.8, 122.9], [22.1, 122.9], [22.1, 134], [24.6, 134.2], [22.6, 131], [20, 126.5]]];

// ---------------------------------------------------------------- the mall's walls, as the map's model has them
const YB = 7.4, SH = 14.8, TOP = 21.8;                     // the pictures' foot and height, the walls' top (m above the sea; the ground at their foot is at 8.4)
const SOUTH = { a: L(39.4, 54.7), b: L(117.8, 56), len: 78.41 }, WEST = { a: L(30.5, -19.5), b: L(39.4, 54.7), len: 74.73 };
// The picture: the two fronts one under the other at 13 pixels a metre, and under them the orange wall's slats and
// the banner in the frame.
const PPM = 13, AW = 1024, AH = 512;
const REG = (i) => ({ x: 0, y: i * SH, w: 78.7, h: SH });
const ORANGE = { x: 0, y: 30, w: 16, h: 9 }, BANNER = { x: 16.5, y: 30, w: 3.4, h: 8 };
// the orange walls: [u, v] of the foot's ends and the way it bows out toward the doors, foot and top above the ground
const WAVES = [{ u0: 57.8, u1: 72.2, v0: 56.5, v1: 60.7, y0: 2.6, ya: 13, yb: 12.5, flip: false }, { u0: 89.8, u1: 105.2, v0: 61, v1: 56.9, y0: 2.6, ya: 12.3, yb: 13, flip: true }];
const waveV = (w, t) => (w.flip ? w.v1 + (w.v0 - w.v1) * Math.pow(1 - t, 1.6) : w.v0 + (w.v1 - w.v0) * Math.pow(t, 1.6));
// the white frame over the doors: its posts [u, v, height]
const POSTS = [[72.9, 61.6, 14.2], [78.4, 62.6, 14.8], [84, 62.6, 14.8], [89.3, 61.6, 14.2], [75.6, 57.2, 15.1], [86.6, 57.2, 15.1]];
const WAVEPOSTS = WAVES.flatMap((w) => (w.flip ? [0.05, 0.4, 0.75] : [0.25, 0.6, 0.95]).map((t) => [w.u0 + (w.u1 - w.u0) * t, waveV(w, t) - 0.3]));

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw). More of them toward the doors, as on every photo.
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 4551, nw = 0;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  const door = L(84, 66), wdoor = LW(22, 50);
  ROWS.forEach((r, ri) => {
    for (let j = 0; j < r.n; j++) {
      const west = r.f === W, [cx, cz] = at(r, r.a0 + (j + 0.5) * r.w, r.d / 2 + 0.1), d = west ? Math.hypot(cx - wdoor[0], cz - wdoor[1]) : Math.hypot(cx - door[0], cz - door[1]);
      const want = r.kind === 'blue' ? 0.12 : r.kind === 'ev' ? 0.34 : west ? (d < 30 ? 0.22 : 0.07) : d < 32 ? 0.42 : d < 55 ? 0.24 : d < 80 ? 0.1 : 0.035, q = rnd(), a = rnd(), b = rnd(), c = rnd();
      if (q > want || (west ? nw >= 14 : out.length - nw >= 44)) continue;
      if (west) nw++;
      const [u, v] = F.sv(cx, cz);
      if (TROLLEYS.some(([u0, u1, v0, v1]) => u > u0 - 1.6 && u < u1 + 1.6 && v > v0 - 2.8 && v < v1 + 2.8)) continue;
      // nose in (toward the middle line or the kerb) seven times in ten
      const o = at(r, r.a0 + (j + 0.5) * r.w, 0), nose = a < 0.7 ? 1 : -1, dx = (o[0] - cx) * nose, dz = (o[1] - cz) * nose;
      out.push([cx, cz, Math.atan2(dx, -dz) + (b - 0.5) * 0.05, IDS[Math.floor(c * IDS.length)], PAINTS[(ri * 5 + j * 3) % PAINTS.length]]);
    }
  });
  return out;
}
export const KR_CARS = cars();

// ---------------------------------------------------------------- the ground and the map's own buildings
export function krVectors(vectors) {
  // the map's lanes through the lot: no lines of their own there, and no kerbs for the ones that lie in it
  for (const r of vectors.roads) {
    if (r.type !== 'Tänav') continue;
    const n = r.pts.filter((p) => inLot(p[0], p[1])).length;
    if (!n) continue;
    const keep = r.markKeep; r.markKeep = (x, z) => !inLot(x, z) && (!keep || keep(x, z));
    if (n === r.pts.length || n >= 3) r.noKerb = true;
  }
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  over.push({ cover: '#f00', outer: LOT });
  tone.push({ outer: LOT, tone: TONE.lot }, { outer: EASTLANE, tone: TONE.lane }, { outer: FORE, tone: TONE.fore });
  for (const [u0, v0, u1, v1] of MENDS) tone.push({ outer: rect(F, u0, v0, u1, v1), tone: TONE.mend });
  for (const w of WALKS) tone.push({ outer: w, tone: TONE.walk });
  // ---- the white lines: every bay's two sides, the double rows' middle lines in pieces (the ground is not level)
  const bars = (vectors.extraBars ||= []);
  const bar = (a, b, w = 0.12) => bars.push(a[0], a[1], b[0], b[1], w, 0);
  for (const r of ROWS) {
    for (let j = 0; j <= r.n; j++) bar(at(r, r.a0 + j * r.w, 0), at(r, r.a0 + j * r.w, r.d));
    if (r.mid) { const len = r.n * r.w, n = Math.max(1, Math.ceil(len / 14)); for (let i = 0; i < n; i++) bar(at(r, r.a0 + len * i / n, 0), at(r, r.a0 + len * (i + 1) / n, 0)); }
  }
  // the west lot's walkway to the door: stripes half a metre wide, a metre apart
  for (let v = ZEBRA[2] + 0.35; v < ZEBRA[3]; v += 1) bar(LW(ZEBRA[0], v), LW(ZEBRA[1], v), 0.5);
}

export function krWalls(walls) {
  // the mall is one block on the map with 26 surveyed colours: all of them the grey wall, no made-up windows
  const a = (walls && walls.sectors && walls.sectors[SEC]) || [], list = [];
  for (let i = 0; i < a.length; i += 4) if (a[i] === 715) list.push({ base: 715, x: a[i + 1] / 10 + SX0, z: a[i + 2] / 10 + SZ0, wall: 0x878a8e, roof: 0xc6c5bf, reach: 60 });
  plainColours(walls, SEC, SX0, SZ0, list);
}

// a flat bed with a kerb round it: a ring on the ground, from y0 to y1 above it
function slab(ring, y0, y1) {
  const cx = ring.reduce((s, q) => s + q[0], 0) / ring.length, cz = ring.reduce((s, q) => s + q[1], 0) / ring.length;
  const sh = new THREE.Shape(ring.map(([x, z]) => new THREE.Vector2(x - cx, -(z - cz))));
  const g = new THREE.ExtrudeGeometry(sh, { depth: y1 - y0, bevelEnabled: false }).rotateX(-Math.PI / 2);
  return { g, cx, cz };
}
const shrink = (ring, t) => { const cx = ring.reduce((s, q) => s + q[0], 0) / ring.length, cz = ring.reduce((s, q) => s + q[1], 0) / ring.length; return ring.map(([x, z]) => { const l = Math.hypot(x - cx, z - cz) || 1; return [x - (x - cx) / l * t, z - (z - cz) / l * t]; }); };

// ---------------------------------------------------------------- the place
export function createKristiineKeskus(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the tarmac
  world.addClearing({ test: (x, z) => inLot(x, z) });
  // what stops a car: the trolley shelters, the containers, the chargers, the posts of the frame and the orange walls
  const solids = [];
  for (const [u0, u1, v0, v1] of TROLLEYS) { const [x, z] = L((u0 + u1) / 2, (v0 + v1) / 2); solids.push({ x, z, yaw: F.YAW, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }); }
  for (const [u0, u1, v0, v1] of BINS) { const [x, z] = LW((u0 + u1) / 2, (v0 + v1) / 2); solids.push({ x, z, yaw: W.YAW, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }); }
  for (const [u, v] of CHARGERS) { const [x, z] = LW(u, v); solids.push({ x, z, yaw: W.YAW, hx: 0.25, hz: 0.3 }); }
  for (const [u, v] of [...POSTS, ...WAVEPOSTS]) { const [x, z] = L(u, v); solids.push({ x, z, yaw: 0, hx: 0.2, hz: 0.2 }); }
  world.addSolids(solids);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const G = (u, v) => h(...L(u, v));

    // ---- the picture of the two fronts (heights in metres above the ground at the wall's foot)
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#8b8e92'; g.fillRect(0, 0, cv.width, cv.height);
    const C = { grey: '#8b8e92', pale: '#a3a6a9', dark: '#5a5d62', white: '#f2f2ef', black: '#17181b', red: '#c8202c', blue: '#1f4f9e', green: '#1c7a5c', brick: '#b3422e' };
    const SERIF = 'Georgia, "Times New Roman", serif';
    {                                                          // the south front: s metres from its west corner
      const P = painterFor(g, REG(0), PPM, k), len = SOUTH.len, gy = G(78, 58) - YB, top = TOP - YB;
      for (let y = gy + 1.5; y < SH; y += 1.5) P.r(0, y, len, y + 0.03, 'rgba(0,0,0,0.07)');
      for (let s = 3; s < len; s += 3) P.r(s, 0, s + 0.03, SH, 'rgba(0,0,0,0.05)');
      P.r(0, 0, len, gy + 0.3, '#6c6e71');
      // the grey block of the west end: shop windows under the blue band, the names, the green band under the terrace
      glass(P, 0.3, gy + 0.2, 18.4, gy + 2.7, { bay: 2.3, sky: false, frame: '#3d4146' });
      P.r(0, gy + 2.75, 18.6, gy + 3.55, C.blue);
      for (const s of [3.1, 9.3, 15.5]) P.text('LIDO', s, gy + 3.15, 0.52, C.white, '700', 0.55, SERIF);
      P.text('APOLLO', 4.6, gy + 5.0, 0.85, '#ef7d1a', '900', 0.86); P.text('KINO · RESTORAN', 4.6, gy + 4.3, 0.3, C.white, '700');
      'petcity'.split('').forEach((ch, i) => P.text(ch, 10.9 + i * 0.62, gy + 4.95, 0.92, ['#e6332a', '#f39200', '#ffd500', '#3aaa35', '#009fe3', '#e6332a', '#f39200'][i], '800'));
      P.text('H&M', 4.3, gy + 7.0, 1.2, C.red, 'italic 800');
      P.disc(9.6, gy + 7.0, 0.45, C.red); P.text('fitness', 12.9, gy + 7.0, 0.9, C.white, 'italic 700');
      P.r(0, gy + 9.3, 18.6, gy + 10.1, C.green); P.text("O'Learys", 9.3, gy + 9.7, 0.68, C.white, 'italic 700', 0, SERIF);
      P.r(1.2, gy + 9.64, 5.6, gy + 9.76, 'rgba(255,255,255,0.6)'); P.r(13, gy + 9.64, 17.4, gy + 9.76, 'rgba(255,255,255,0.6)');
      P.r(0, gy + 10.25, 18.6, gy + 11.75, '#34373c'); for (let s = 0.4; s < 18.6; s += 1.3) P.r(s, gy + 10.25, s + 0.05, gy + 11.2, '#9a9ea3'); P.r(0, gy + 11.15, 18.6, gy + 11.22, '#b4b8bc');
      yield;
      // behind the west orange wall: the brick red foot, dark above
      P.r(18.6, gy + 0.3, 33, SH, C.dark); P.r(18.6, gy + 0.3, 33, gy + 3.3, C.brick);
      // the doors under the frame: glass below, the grey mesh above
      P.r(33, gy + 0.3, 51, SH, '#6f7379');
      for (let y = gy + 7.6; y < SH; y += 0.5) P.r(33, y, 51, y + 0.04, 'rgba(0,0,0,0.1)');
      glass(P, 33.4, gy + 0.15, 45.6, gy + 7.2, { bay: 2.03, ys: [gy + 2.5, gy + 4.9], frame: '#e9e9e6' });
      P.r(33.4, gy + 0.15, 45.6, gy + 2.45, 'rgba(16,20,24,0.45)');
      // behind the east orange wall, and the plain grey wall of the east end
      P.r(51, gy + 0.3, 66.6, SH, C.dark); P.r(51, gy + 0.3, 55, gy + 3.2, C.brick);
      glass(P, 55.4, gy + 0.2, 66.2, gy + 2.6, { bay: 2.2, sky: false, frame: '#3d4146' });
      P.r(46, gy + 0.35, 53, gy + 2.35, C.black); P.text('KRISTIINE', 49.5, gy + 1.35, 0.8, C.white, '300', 0.68);
      P.r(66.6, gy + 0.3, len, SH, C.pale);
      for (let y = gy + 3.3; y < SH; y += 3.3) P.r(66.6, y, len, y + 0.05, 'rgba(0,0,0,0.12)');
      for (let s = 69.6; s < len; s += 3) P.r(s, gy + 0.3, s + 0.03, SH, 'rgba(0,0,0,0.07)');
      P.r(71, gy + 0.3, 73.4, gy + 2.5, '#74777b'); P.r(71.1, gy + 0.3, 73.3, gy + 2.4, '#5f6266');
      P.r(0, top - 0.25, len, top, '#b9bbbd');
    }
    yield;
    {                                                          // the west front: t metres from its north end
      const P = painterFor(g, REG(1), PPM, k), len = WEST.len, gy = G(33, 20) - YB, top = TOP - YB;
      P.r(0, 0, len, SH, '#9a9da0');
      for (let y = gy + 1.5; y < SH; y += 1.5) P.r(0, y, len, y + 0.03, 'rgba(0,0,0,0.06)');
      P.r(0, gy, len, gy + 3.5, '#b3b5b7'); P.r(0, 0, len, gy + 0.3, '#77797c');
      for (const t of [6.5, 15, 24.5, 37]) { P.r(t, gy + 0.3, t + 1.5, gy + 2.5, '#6d7075'); P.r(t + 0.08, gy + 0.3, t + 1.42, gy + 2.4, '#84878b'); }
      // the black sign boards, two lines of white letters each (by name the ones the photos let one read)
      const NAMES = { 5: ['Apotheka', C.red], 10: ['APOLLO', '#ef7d1a'] }, HUE = { 1: '#39b54a', 4: '#39b54a', 8: '#e8c53a' };
      for (let i = 0; i < 12; i++) {
        const t0 = 4.6 + i * 5.55, t1 = t0 + 5.2;
        P.r(t0, gy + 4.2, t1, gy + 11.7, C.black); P.r(t0, gy + 7.9, t1, gy + 8.0, '#2c2e32');
        for (let line = 0; line < 2; line++) {
          const y = gy + (line ? 6.1 : 9.8), nm = line === 0 && NAMES[i];
          if (nm) { P.text(nm[0], (t0 + t1) / 2, y, 0.9, nm[1], '800'); continue; }
          // letters as pale blocks: a word or two a line
          let s = t0 + 0.55 + ((i * 7 + line * 3) % 5) * 0.12;
          const col = line === 0 && HUE[i] ? HUE[i] : 'rgba(240,240,236,0.92)', hh = 0.58 + ((i + line) % 3) * 0.11;
          for (let n = 0; s < t1 - 0.8; n++) { const w = 0.3 + ((i * 5 + n * 7 + line) % 4) * 0.07; if ((i + n * 3 + line) % 6 !== 5) P.r(s, y - hh / 2, s + w, y + hh / 2, col); s += w + 0.13; }
        }
      }
      // the glass of the south end under the blue band that goes round the corner
      glass(P, 57.5, gy + 0.2, len - 0.3, gy + 2.7, { bay: 2.4, sky: false, frame: '#3d4146' });
      P.r(57.2, gy + 2.75, len, gy + 3.55, C.blue);
      for (const t of [60.5, 66.5, 72]) P.text('LIDO', t, gy + 3.15, 0.52, C.white, '700', 0.55, SERIF);
      P.r(0, top - 0.25, len, top, '#b9bbbd');
    }
    yield;
    {                                                          // the orange wall's slats, and the banner
      const P = painterFor(g, ORANGE, PPM, k);
      P.grad(0, 0, ORANGE.w, ORANGE.h, [[0, '#cf6b31'], [1, '#bb5a28']]);
      for (let y = 0.5; y < ORANGE.h; y += 0.5) P.r(0, y, ORANGE.w, y + 0.09, 'rgba(70,25,5,0.24)');
      for (let s = 2; s < ORANGE.w; s += 2) P.r(s - 0.04, 0, s + 0.04, ORANGE.h, 'rgba(70,25,5,0.3)');
      const B = painterFor(g, BANNER, PPM, k);
      B.r(0, 0, BANNER.w, BANNER.h, '#1d1b1c'); B.r(0.12, 0.12, BANNER.w - 0.12, BANNER.h - 0.12, '#262224');
      B.disc(BANNER.w / 2, 5.7, 0.95, '#a3202a'); B.r(0.6, 3.5, BANNER.w - 0.6, 3.72, 'rgba(255,255,255,0.8)'); B.r(0.9, 3.0, BANNER.w - 0.9, 3.18, 'rgba(255,255,255,0.6)'); B.r(0.8, 1.3, BANNER.w - 0.8, 1.9, '#c8202c');
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide });
    yield 'frame';
    const Q = wallQuads(AW, AH, PPM);
    const front = (S, i, n, out) => {
      const R = REG(i), dx = (S.b[0] - S.a[0]) / S.len, dz = (S.b[1] - S.a[1]) / S.len, nx = -dz * out, nz = dx * out;
      for (let j = 0; j < n; j++) {
        const m0 = S.len * j / n, m1 = S.len * (j + 1) / n, a = [S.a[0] + dx * m0 + nx, S.a[1] + dz * m0 + nz], b = [S.a[0] + dx * m1 + nx, S.a[1] + dz * m1 + nz];
        const y0 = Math.max(YB, Math.min(h(a[0] + nx * 20, a[1] + nz * 20), h(b[0] + nx * 20, b[1] + nz * 20)) - 0.4);
        Q.face(a, b, y0, TOP, { x: R.x, y: R.y + (YB + SH - TOP), w: R.w, h: TOP - y0 }, m0, m1);
      }
    };
    front(SOUTH, 0, 9, 0.07);                                 // (a on the viewer's left: the west corner seen from the south,
    front(WEST, 1, 9, 0.07);                                 // the north end seen from the west)
    // the orange walls, bowed, on eight flat pieces each; and the banner in the frame
    for (const w of WAVES) {
      const gy = G((w.u0 + w.u1) / 2, 62), n = 8;
      for (let j = 0; j < n; j++) {
        const t0 = j / n, t1 = (j + 1) / n, a = L(w.u0 + (w.u1 - w.u0) * t0, waveV(w, t0)), b = L(w.u0 + (w.u1 - w.u0) * t1, waveV(w, t1));
        const top = gy + w.ya + (w.yb - w.ya) * (t0 + t1) / 2;
        Q.face(a, b, gy + w.y0, top, ORANGE, ORANGE.w * (w.flip ? 1 - t0 : t0), ORANGE.w * (w.flip ? 1 - t1 : t1));
      }
    }
    { const gy = G(86, 62); Q.face(L(84.6, 62.45), L(88, 62.45), gy + 4.3, gy + 12.3, BANNER); }
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---- paint on the ground: the blue bays and the green ones, the yellow boxes
    const FP = flatPaint(h);
    for (const r of ROWS) {
      if (!r.kind) continue;
      for (let j = 0; j < r.n; j++) { const a = r.a0 + j * r.w + 0.08, b = r.a0 + (j + 1) * r.w - 0.08; FP.quad(at(r, a, 0.1), at(r, b, 0.1), at(r, b, r.d - 0.05), at(r, a, r.d - 0.05), r.kind === 'blue' ? 0x4f8fd0 : 0xb7d8ae); }
    }
    {
      const Y = 0xd8b93a, t = 0.07;
      const line = (a, b) => { const d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(d[0], d[1]), n = [-d[1] / l * t, d[0] / l * t]; FP.quad(LW(a[0] - n[0], a[1] - n[1]), LW(b[0] - n[0], b[1] - n[1]), LW(b[0] + n[0], b[1] + n[1]), LW(a[0] + n[0], a[1] + n[1]), Y, 2); };
      for (const [u0, v0, u1, v1] of YBOX) { const c = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]; for (let i = 0; i < 4; i++) line(c[i], c[(i + 1) % 4]); line(c[0], c[2]); line(c[1], c[3]); }
    }
    group.add(FP.mesh());
    yield;

    // ---- the boxes
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const p = A.p, KERB = 0xc6c4be, PAVE = 0x9a8d7e, WHITE = 0xecece8;
    // the kerb of the forecourt, yellow between the blue bays as on the photos
    for (const [u0, u1, v, yel] of [[39.1, 70.2, 60.3, 0], [70.2, 97.6, 65.4, 1], [97.6, 118.9, 60.3, 0]]) {
      for (let u = u0; u < u1 - 0.01; u += 8) { const ub = Math.min(u1, u + 8); A.bar(L(u, v), L(ub, v), 0.16, -0.05, 0.13, yel ? 0xd3b53a : KERB); }
    }
    A.bar(L(70.2, 60.3), L(70.2, 65.4), 0.16, -0.05, 0.13, KERB); A.bar(L(97.6, 60.3), L(97.6, 65.4), 0.16, -0.05, 0.13, KERB);
    yield;
    // the islands
    for (const [f, u0, v0, u1, v1, hw] of ISLES) A.island([f.at(u0, v0), f.at(u1, v1)], hw, 'red');
    for (const uv of BEDS) {
      const ring = uv.map(([u, v]) => L(u, v)), { g: kerb, cx, cz } = slab(ring, -0.2, 0.14), y = h(cx, cz);
      p.add(kerb, KERB, cx, y, cz);
      const top = slab(shrink(ring, 0.3), 0.14, 0.17);
      p.add(top.g, PAVE, top.cx, y, top.cz);
      kerb.dispose(); top.g.dispose();
    }
    yield;
    // the trolley shelters: a clear roof on posts, the trolleys pushed together under it, the board at the end
    for (const [u0, u1, v0, v1] of TROLLEYS) {
      const u = (u0 + u1) / 2, v = (v0 + v1) / 2, gy = G(u, v), lu = u1 - u0, lv = v1 - v0;
      A.box(F, u, v, lu, lv, 2.25, 2.32, 0x9db2be, gy);
      for (const du of [-lu / 2 + 0.1, lu / 2 - 0.1]) for (const dv of [-lv / 2 + 0.1, 0, lv / 2 - 0.1]) A.box(F, u + du, v + dv, 0.08, 0.08, 0, 2.25, 0x7d8288, gy);
      for (let d = -lv / 2 + 0.9; d < lv / 2 - 0.5; d += 1.1) A.box(F, u, v + d, lu - 1.1, 0.55, 0.08, 1.03, 0xb9bdc2, gy);
      A.box(F, u, v - lv / 2, lu, 0.05, 1.75, 2.25, 0xc8202c, gy);
    }
    // the west lot: the green containers, the chargers
    for (const [u0, u1, v0, v1] of BINS) { const u = (u0 + u1) / 2, v = (v0 + v1) / 2, gy = h(...LW(u, v)); A.box(W, u, v, u1 - u0, v1 - v0, 0, 2.5, 0x2f8f5b, gy); A.box(W, u, v, u1 - u0 + 0.06, v1 - v0 + 0.06, 2.5, 2.58, 0x27774b, gy); A.box(W, u, v, u1 - u0 + 0.04, 0.12, 0, 2.5, 0x27774b, gy); }
    for (const [u, v] of CHARGERS) { const gy = h(...LW(u, v)); A.box(W, u, v, 0.4, 0.6, 0, 1.75, WHITE, gy); A.box(W, u - 0.21, v, 0.02, 0.36, 1.05, 1.5, 0x20262c, gy); A.box(W, u, v, 0.5, 0.7, 0, 0.1, 0x8a8e92, gy); }
    yield;
    // the posts under the orange walls; the white frame over the doors: its posts, the two rings of beams, the
    // grey mesh between them, the beams back to the wall
    for (const [u, v] of WAVEPOSTS) A.box(F, u, v, 0.36, 0.36, 0, 3.4, WHITE);
    {
      const gy = G(81, 62);
      for (const [u, v, hh] of POSTS) A.box(F, u, v, 0.4, 0.4, 0, hh, WHITE, gy);
      const ringAt = (y, t) => { for (let i = 0; i < 3; i++) { const [ua, va] = POSTS[i], [ub, vb] = POSTS[i + 1]; A.bar(L(ua, va), L(ub, vb), t, y - t / 2, y + t / 2, WHITE, gy); } };
      ringAt(14.05, 0.3); ringAt(9.4, 0.22); ringAt(4.7, 0.22);
      for (const [i, j] of [[0, 4], [1, 4], [2, 5], [3, 5]]) A.bar(L(POSTS[i][0], POSTS[i][1]), L(POSTS[j][0], POSTS[j][1]), 0.22, 13.95, 14.2, WHITE, gy);
      A.bar(L(POSTS[4][0], POSTS[4][1]), L(POSTS[5][0], POSTS[5][1]), 0.22, 14.85, 15.1, WHITE, gy);
      for (let i = 0; i < 3; i++) { const [ua, va] = POSTS[i], [ub, vb] = POSTS[i + 1]; A.bar(L(ua + 0.3, va - 0.12), L(ub - 0.3, vb - 0.12), 0.05, 4.85, 13.9, 0x767a80, gy); }
      // the bicycle shelter by the east blue bays: a glass roof on a dark frame
      A.box(F, 95.2, 62.4, 3, 2.2, 2.1, 2.16, 0x9db2be, gy);
      for (const du of [-1.45, 1.45]) for (const dv of [-1.05, 1.05]) A.box(F, 95.2 + du, 62.4 + dv, 0.07, 0.07, 0, 2.1, 0x3a3e43, gy);
    }
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: KR_CARS.length, bays: ROWS.reduce((s, r) => s + r.n, 0) }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![L(0, 70), L(60, 60), L(120, 100), L(60, 142), L(20, 140), LW(-25, 5), LW(20, 30)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'kristiine keskus car parks');
    },
  };
}
