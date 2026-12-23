// The FK Keskus outdoor kart track at Paldiski mnt 229a, between the Paldiski road and the Harku lake (Martin, 30 Nov
// 2026: "very nice expert detailing to all these areas based on ortos mapillary etc. Tone of the tarmac, lines,
// facades kerbstones everything"; the first of Tallinn's car places). Tallinn only.
//
// Read from the Land Board's 2025 air photo at 10 cm a pixel (measured only, never pasted) and its slanted air photos
// of May 2024 from four sides (the walls):
//  - the track: the map had it as a road 7.6 m wide all the way round. Its asphalt is laid here to the real edge
//    (the grey of the photo traced along the map's centre line, src/world/tln/fkdata.js TRACK), a worn cool grey; the
//    lighter concrete it is mended with on the inside of its corners (PATCHES); the white lines along the two top
//    straights and the long one, the white edges of three corners and the timing line (BARS); the red and white
//    painted kerbs on three corners (KERBS).
//  - its tyres, about 600: black rows round the western corners, red and white ones from the middle to the pit,
//    double where the photo has them, and the wall between the yard and the track west of the karts (TYRES;
//    Martin, 30 Nov 2026: the arc that stood round the karts' east side moved there). A car clipping them rides their
//    edge like a kerbstone, up to 20 cm in; deeper they are a barrier that throws it over into a lean
//    (src/cars/tyrestacks.js; Martin, 30 Nov 2026).
//  - the pit yard: tarmac to its real outline, the karts in their bays, the three sheds in their own white profiled
//    sheet with painted walls (the long house with the black FK banner, its porch and windows; the kart garage with
//    its red container end and its lean-to; the hut by the track), the terrace with its tables, the chequered board,
//    the lamps round the track, the fence along the path with its banners.
//  - the paintball field north of the yard: grey tyre stacks on the lawn, its wooden huts and the small "church".
// Parked cars at the long house (FK_CARS, src/world/parked.js).
// Built in small steps through the work queue when the car comes within 380 m; what stops a car is known at once.
// With TLN_PREVIEW (23 Dec 2026) the houses, the terrace, the lean-to, the huts, the board, the kerbs and the banners are Blender's
// (tools/tln/blender/fk.py, set down by remaster.js), and the tyres, stacks and karts near the car its copies (fkblend.js): what
// is left here of them is what a car meets and the far forms.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { Parts } from '../../race/landmarks.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, inRing, boxOf, painterFor, corrugated, wallQuads, tyrePile, instanced } from './culture.js';
import { TRACK, YARD, PATCHES, BARS, TYRES, STACKS, KERBS, SOLIDS } from './fkdata.js';
import { addRattleStrip, RIB } from '../../race/rattle.js';
import { addTyreStacks } from '../../cars/tyrestacks.js';
import { askBake } from './bake.js';
import { remastered } from './remaster.js';
import { createFkCopies } from './fkblend.js';
import PLAN from './fkplan.json';

const SEC = '-19_11', SX0 = -12960, SZ0 = 6240;
const CENTRE = [-12560, 6378];
// tones as roadtex.js reads them: brightness, warmth (128 neutral), and 31 to 87 for smooth hand-laid tarmac that
// lets little of the photo through (the photo has the karts, people and tyres of the day it was taken)
const TONE = { track: 'rgb(150,124,52)', yard: 'rgb(166,133,48)', patch: 'rgb(214,131,44)' };

// the three sheds, their corners on the map (the LOD2 model's) and the tops of their walls
const MAIN = { NW: [-12421.0, 6405.4], NE: [-12394.0, 6407.8], SE: [-12394.8, 6415.8], SW: [-12421.7, 6413.3], c: [-12408, 6410.6], top: 8.85 };
const SHED = { NW: [-12456.2, 6414.3], NE: [-12435.4, 6415.9], SE: [-12435.8, 6422.2], SW: [-12456.6, 6420.5], c: [-12446, 6418.2], top: 7.45 };
const HUT = { NW: [-12447.8, 6392.0], NE: [-12439.6, 6391.2], SE: [-12439.2, 6395.6], SW: [-12447.5, 6396.2], c: [-12443.5, 6393.7], top: 8.1 };

const RINGS = [...TRACK, YARD];
const BOXES = RINGS.map((r) => boxOf([r]));
const onTarmac = (x, z) => RINGS.some((r, k) => x > BOXES[k][0] && x < BOXES[k][2] && z > BOXES[k][1] && z < BOXES[k][3] && inRing(r, x, z));
// (for the tyres' grip and sound: the map's 1 m surface cells, before the map squares load)
if (TALLINN) for (const r of RINGS) surfaceArea(r, SURFACE.PAVED);

// lamps round the track: [x, z] of the mast, two heads each
// (the mast's foot on the grass, where its head shows on the air photo; its shadow runs 8 m north, over the track)
const LAMPS = [[-12721.9, 6364.7], [-12693.4, 6360.9], [-12629.7, 6352.7], [-12579.7, 6377.4], [-12550.6, 6367.1], [-12505.9, 6342.4], [-12526.9, 6410.2], [-12478.9, 6388.7], [-12501.2, 6385]];
// the karts in their bays: [x, z, yaw]
const KARTS = [];
for (let k = 0; k < 4; k++) { KARTS.push([-12456.7, 6402.4 + k * 1.75, Math.PI / 2 + 0.06 * (k % 2)], [-12455.0, 6402.6 + k * 1.75, Math.PI / 2 - 0.05 * (k % 3)]); }
// (four more before the garage; in the remaster in a row along it, so the way between the yard and the track stands open)
if (remastered('fk')) KARTS.push([-12441.6, 6407.4, 0.62], [-12444.1, 6408.2, 0.4], [-12446.7, 6409.0, 0.5], [-12449.3, 6409.8, 0.36]);
else KARTS.push([-12442.6, 6403.4, 0.5], [-12441.4, 6405.3, 0.62], [-12443.9, 6407.4, 0.4], [-12447.2, 6400.6, 1.4]);
// the paintball field's huts: [x, z, yaw of its ridge, length, depth, wall height, ridge height]
const HUTS = [[-12452.5, 6348.2, 0.2, 4.2, 3.0, 2.3, 3.1], [-12435.5, 6347.2, -0.15, 3.4, 3.2, 4.4, 5.0], [-12425.8, 6357, 1.3, 4.0, 3.0, 2.2, 2.9],
  [-12456.5, 6380.5, 1.35, 5.0, 3.2, 2.4, 3.3], [-12442, 6384.2, 0.1, 3.2, 3.0, 2.1, 2.8]];
const CHURCH = [-12447, 6364.5, 1.05];
const BOARD = [[-12438.6, 6390.2], [-12434.8, 6391.1]];
// the fence between the track and the path along the lake side: north of the path's edge
const pathZ = (x) => 6393.4 + (x + 12760.8) * 0.0977 - 2.9;

// parked at the long house: [x, z, yaw, id, paint] (forward is (sin yaw, -cos yaw))
export const FK_CARS = [
  [-12406.0, 6403.3, Math.PI + 0.09, 'passat', 'black'], [-12402.8, 6403.6, Math.PI + 0.09, 'rav4', 'silver'], [-12399.6, 6403.9, Math.PI + 0.09, 'mazda6', 'white'],
  [-12391.6, 6409.5, -Math.PI / 2 + 0.09, 'model3', 'white'], [-12391.9, 6412.6, -Math.PI / 2 + 0.09, 'mazda6', 'red'],
  [-12412.5, 6418.0, Math.PI / 2 + 0.09, 'passat', 'grey'],
];

// The map's things, before the ground is painted: the track's asphalt to its real edge, its tone, the concrete
// patches, the yard, the white lines.
export function fkVectors(vectors) {
  const road = vectors.roads.find((r) => r.type === 'Rada' && r.w === 7.6 && Math.hypot(r.pts[0][0] + 12664.4, r.pts[0][1] - 6346.5) < 1);
  if (road) { road.w = 4.6; road.tone = TONE.track; }            // (its middle only: the edge is the traced one)
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  for (const r of TRACK) { over.push({ cover: '#f00', outer: r }); tone.push({ outer: r, tone: TONE.track }); }
  over.push({ cover: '#f00', outer: YARD }); tone.push({ outer: YARD, tone: TONE.yard });
  for (const p of PATCHES) tone.push({ outer: p, tone: TONE.patch });
  const bars = (vectors.extraBars ||= []);
  for (const [x1, z1, x2, z2] of BARS) bars.push(x1, z1, x2, z2, 0.13, 0);
}

export function fkWalls(walls) {
  plainColours(walls, SEC, SX0, SZ0, [
    { base: 501, x: MAIN.c[0], z: MAIN.c[1], wall: 0xe6e6e2, roof: 0xcdd6dc, reach: 18 },
    { base: 501, x: -12426.5, z: 6384, wall: 0x8d877c, roof: 0x77736d, reach: 9 },          // the paintball field's shed
    { base: 486, x: SHED.c[0], z: SHED.c[1], wall: 0xe6e6e2, roof: 0xcdd6dc, reach: 14 },
    { base: 511, x: HUT.c[0], z: HUT.c[1], wall: 0xe6e6e2, roof: 0xd2dade, reach: 8 },
  ]);
}

// ---------------------------------------------------------------- the painted walls (one picture, 1024 x 288)
const PPM = 20, AW = 1024, AH = 288;
const R = {
  mainN: { x: 0, y: 0, w: 27.1, h: 3.8 }, mainS: { x: 0, y: 3.9, w: 27.0, h: 3.8 }, mainE: { x: 27.3, y: 0, w: 8.0, h: 3.8 }, mainW: { x: 35.5, y: 0, w: 8.0, h: 3.8 },
  hutS: { x: 27.3, y: 3.9, w: 8.3, h: 3.1 }, hutN: { x: 35.8, y: 3.9, w: 8.3, h: 3.1 }, hutE: { x: 44.3, y: 3.9, w: 4.4, h: 3.1 },
  shedN: { x: 0, y: 7.9, w: 20.9, h: 2.5 }, shedS: { x: 21.1, y: 7.9, w: 20.9, h: 2.5 }, shedW: { x: 42.2, y: 7.9, w: 6.3, h: 2.5 }, cont: { x: 42.2, y: 10.5, w: 6.3, h: 2.5 },
  board: { x: 0, y: 10.6, w: 4.0, h: 2.8 }, banners: { x: 4.2, y: 10.6, w: 24, h: 1.0 },
};
const WHITE = '#e9e9e5', FASCIA = '#c9d2d8';
function chequer(P, s0, y0, s1, y1, sq, a = '#f1f1ee', b = '#141518') {
  P.r(s0, y0, s1, y1, a);
  let i = 0;
  for (let s = s0; s < s1 - 1e-6; s += sq, i++) { let j = 0; for (let y = y0; y < y1 - 1e-6; y += sq, j++) if ((i + j) & 1) P.r(s, y, Math.min(s1, s + sq), Math.min(y1, y + sq), b); }
}
function fkBadge(P, s, y, r) {
  // the track's round badge: red, a white ring, FK, the two chequered flags behind
  const g = P.g;
  for (const sgn of [-1, 1]) { g.save(); g.translate(P.X(s + sgn * r * 1.15), P.Y(y + r * 0.2)); g.rotate(sgn * 0.35); const q = r * 0.3 * P.px; for (let i = -2; i < 2; i++) for (let j = -2; j < 1; j++) { g.fillStyle = (i + j) & 1 ? '#151515' : '#f4f4f4'; g.fillRect(i * q, j * q, q, q); } g.restore(); }
  P.disc(s, y, r, '#f4f4f2'); P.disc(s, y, r * 0.88, '#c9211e');
  P.text('FK', s, y - r * 0.03, r * 1.0, '#ffffff', 'italic 900');
}
function window1(P, s0, y0, s1, y1) {
  P.r(s0 - 0.07, y0 - 0.07, s1 + 0.07, y1 + 0.07, '#f7f7f5');
  P.grad(s0, y0, s1, y1, [[0, '#7f95a3'], [0.5, '#4d5f6b'], [1, '#27323a']]);
  P.r((s0 + s1) / 2 - 0.025, y0, (s0 + s1) / 2 + 0.025, y1, '#f7f7f5');
}
function paintMain(g, k) {
  // the yard side, from its east end: the black banner, the porch, two windows
  let P = painterFor(g, R.mainN, PPM, k);
  corrugated(P, 0, 0, 27.1, 3.8, WHITE, { pitch: 0.25 });
  P.r(0.3, 0.45, 14.2, 3.2, '#15171a');
  g.save(); g.beginPath(); g.rect(P.X(0.3), P.Y(3.2), P.X(14.2) - P.X(0.3), P.Y(0.45) - P.Y(3.2)); g.clip();
  g.fillStyle = '#e9e9e6';                                    // the slanted white strokes at its east end
  for (const s of [0.9, 1.9, 2.9]) { g.beginPath(); g.moveTo(P.X(s), P.Y(0.7)); g.lineTo(P.X(s + 1.5), P.Y(3.0)); g.lineTo(P.X(s + 1.95), P.Y(3.0)); g.lineTo(P.X(s + 0.45), P.Y(0.7)); g.closePath(); g.fill(); }
  g.fillStyle = '#c9211e'; g.beginPath(); g.moveTo(P.X(3.9), P.Y(0.7)); g.lineTo(P.X(5.4), P.Y(3.0)); g.lineTo(P.X(5.6), P.Y(3.0)); g.lineTo(P.X(4.1), P.Y(0.7)); g.closePath(); g.fill();
  g.restore();
  chequer(P, 6.3, 0.95, 8.8, 2.7, 0.25);
  P.text('FK', 11.4, 1.85, 1.9, '#ffffff', 'italic 900');
  P.r(9.6, 0.7, 13.4, 0.78, '#c9211e');
  // the porch: its dark door, the brown awning's shadow
  P.r(14.8, 0, 17.6, 2.75, '#d9d9d5'); P.r(15.6, 0, 16.7, 2.1, '#3a2c24'); P.r(15.7, 1.2, 16.6, 2.0, '#27323a');
  P.grad(14.8, 2.2, 17.6, 2.75, [[0, 'rgba(0,0,0,0.35)'], [1, 'rgba(0,0,0,0)']]);
  window1(P, 19.0, 1.05, 20.8, 2.3); window1(P, 22.6, 1.05, 24.4, 2.3);
  P.r(0, 3.52, 27.1, 3.8, FASCIA); P.r(0, 0, 27.1, 0.18, '#b9b9b3');
  // the side to the path, from its west end: small windows high up, the back door, a cooler
  P = painterFor(g, R.mainS, PPM, k);
  corrugated(P, 0, 0, 27.0, 3.8, WHITE, { pitch: 0.25 });
  for (const s of [3, 7, 11, 19, 23]) window1(P, s, 1.65, s + 0.95, 2.35);
  P.r(14.4, 0, 15.5, 2.1, '#6d5340'); P.r(14.55, 0.15, 15.35, 1.95, '#7c6049');
  P.r(20.3, 0.35, 21.3, 1.05, '#b8bcc0'); P.disc(20.8, 0.7, 0.26, '#8d9195');
  P.r(0, 3.52, 27.0, 3.8, FASCIA); P.r(0, 0, 27.0, 0.18, '#b9b9b3');
  // its ends: plain sheet under the roof's low pitch; a door and a window to the terrace at the west one
  for (const [reg, west] of [[R.mainE, false], [R.mainW, true]]) {
    P = painterFor(g, reg, PPM, k);
    corrugated(P, 0, 0, 8.0, 3.8, WHITE, { pitch: 0.25 });
    if (west) { P.r(2.2, 0, 3.2, 2.1, '#4a4d52'); P.r(2.32, 1.1, 3.08, 1.95, '#27323a'); window1(P, 4.4, 1.05, 6.2, 2.3); }
    P.r(0, 3.52, 8.0, 3.8, FASCIA); P.r(0, 0, 8.0, 0.18, '#b9b9b3');
  }
}
function paintHut(g, k) {
  let P = painterFor(g, R.hutS, PPM, k);
  corrugated(P, 0, 0, 8.3, 3.1, WHITE);
  P.r(1.7, 0.95, 4.1, 2.1, '#f7f7f5'); P.grad(1.8, 1.05, 4.0, 2.0, [[0, '#55656f'], [1, '#232c33']]); P.r(1.6, 0.9, 4.2, 0.98, '#8d9195');
  P.r(5.5, 0, 6.45, 2.05, '#4a4d52');
  fkBadge(P, 7.35, 2.2, 0.42);
  P.r(0, 2.9, 8.3, 3.1, FASCIA);
  P = painterFor(g, R.hutN, PPM, k); corrugated(P, 0, 0, 8.3, 3.1, WHITE); P.r(0, 2.9, 8.3, 3.1, FASCIA);
  P = painterFor(g, R.hutE, PPM, k); corrugated(P, 0, 0, 4.4, 3.1, WHITE); P.r(1.6, 0, 2.5, 2.0, '#4a4d52'); P.r(0, 2.9, 4.4, 3.1, FASCIA);
}
function container(P, s0, s1, h, doors) {
  P.r(s0, 0, s1, h, '#8c2f28');
  for (let s = s0 + 0.14; s < s1; s += 0.28) P.r(s, 0.1, s + 0.1, h - 0.1, 'rgba(0,0,0,0.14)');
  P.grad(s0, h - 0.5, s1, h, [[0, 'rgba(120,70,40,0.55)'], [1, 'rgba(120,70,40,0)']]);       // rust under the roof's edge
  P.r(s0, h - 0.1, s1, h, '#6f2621'); P.r(s0, 0, s1, 0.1, '#6f2621');
  if (doors) for (const s of [s0 + (s1 - s0) * 0.2, s0 + (s1 - s0) * 0.4, s0 + (s1 - s0) * 0.6, s0 + (s1 - s0) * 0.8]) P.r(s - 0.025, 0.12, s + 0.025, h - 0.12, '#c9c4bc');
}
function paintShed(g, k) {
  // the yard side, from its east end: the red container, the garage's open bays under the lean-to, the white sheet with the badge
  let P = painterFor(g, R.shedN, PPM, k);
  corrugated(P, 0, 0, 20.9, 2.5, WHITE);
  container(P, 0, 2.5, 2.5, false);
  P.grad(2.7, 0, 9.5, 2.25, [[0, '#15181b'], [1, '#30353a']]);
  for (const s of [3.4, 5.6, 7.7]) { P.r(s, 0.12, s + 1.3, 0.42, '#0d0e10'); P.r(s + 0.25, 0.42, s + 0.9, 0.75, '#22262a'); P.r(s + 0.1, 0.3, s + 1.2, 0.36, '#b5231f'); }
  for (const s of [2.7, 6.1, 9.4]) P.r(s - 0.05, 0, s + 0.05, 2.3, '#8d9195');
  fkBadge(P, 13.3, 1.45, 0.52);
  P.r(0, 2.36, 20.9, 2.5, FASCIA);
  P = painterFor(g, R.shedS, PPM, k);
  corrugated(P, 0, 0, 20.9, 2.5, WHITE, { dirt: 0.16 });
  container(P, 18.4, 20.9, 2.5, false);
  P.r(0, 2.36, 18.4, 2.5, FASCIA);
  P = painterFor(g, R.shedW, PPM, k); corrugated(P, 0, 0, 6.3, 2.5, WHITE); P.r(0, 2.36, 6.3, 2.5, FASCIA);
  P = painterFor(g, R.cont, PPM, k); container(P, 0, 6.3, 2.5, true);
}
function paintSigns(g, k) {
  let P = painterFor(g, R.board, PPM, k);
  chequer(P, 0, 0, 4.0, 2.8, 0.4);
  P.r(0, 2.3, 4.0, 2.8, '#c9211e'); fkBadge(P, 2.0, 1.25, 0.6);
  // six banners on the fence, four metres each: flat colours and stripes (no lettering)
  P = painterFor(g, R.banners, PPM, k);
  const B = [['#f2c21a', '#d4281f'], ['#f4f4f1', '#1f4ea1'], ['#c9211e', '#f4f4f1'], ['#16181b', '#f4f4f1'], ['#1f4ea1', '#f2c21a'], ['#f4f4f1', '#c9211e']];
  B.forEach(([a, b], i) => {
    const s = i * 4;
    P.r(s + 0.04, 0, s + 3.96, 1.0, a);
    if (i === 3) chequer(P, s + 0.04, 0, s + 3.96, 1.0, 0.25);
    else if (i & 1) { P.r(s + 0.04, 0.12, s + 3.96, 0.26, b); P.r(s + 0.04, 0.74, s + 3.96, 0.88, b); } else { P.r(s + 0.5, 0.25, s + 1.3, 0.75, b); P.r(s + 2.7, 0.25, s + 3.5, 0.75, b); }
  });
}

// a kart: its tray, four slick tyres, the seat, the wheel and the engine, the red nose and side pods (local +x forward)
export function kartShape() {
  const p = new Parts();
  p.box(1.5, 0.05, 0.62, 0x2a2c30, 0, 0.09, 0);
  const tyre = new THREE.CylinderGeometry(0.135, 0.135, 0.17, 8).rotateX(Math.PI / 2);
  for (const [x, z] of [[0.52, 0.52], [0.52, -0.52], [-0.52, 0.58], [-0.52, -0.58]]) p.add(tyre, 0x101012, x, 0.135, z);
  p.box(0.42, 0.34, 0.4, 0x1b1c1f, -0.2, 0.32, 0); p.box(0.1, 0.42, 0.4, 0x1b1c1f, -0.43, 0.42, 0);       // the seat
  p.box(0.34, 0.26, 0.24, 0x55585e, -0.36, 0.28, 0.36);                                                      // the engine
  p.box(0.04, 0.34, 0.04, 0x2a2c30, 0.2, 0.34, 0); p.box(0.05, 0.22, 0.26, 0x101012, 0.16, 0.52, 0);          // column and wheel
  p.box(0.32, 0.16, 0.7, 0xb5231f, 0.78, 0.17, 0); p.box(0.2, 0.2, 0.3, 0xe6e6e2, 0.56, 0.3, 0);              // nose, number plate
  for (const s of [-1, 1]) p.box(0.6, 0.15, 0.14, 0xb5231f, 0, 0.17, s * 0.5);
  p.box(0.12, 0.12, 1.1, 0x2a2c30, -0.74, 0.16, 0);
  return p.mesh(null).geometry;
}

// a tyre pile's radius (culture.js tyrePile), and whether a box of SOLIDS stands over a row of them
const PILE_R = 0.31;
function alongTyres([x, z, yaw, hx, hz]) {
  const c = Math.cos(yaw), sn = Math.sin(yaw);
  return TYRES.some(([tx, tz]) => { const dx = tx - x, dz = tz - z; return Math.abs(dx * c - dz * sn) < hx + 0.1 && Math.abs(dx * sn + dz * c) < hz + 0.1; });
}
const FINE = remastered('fk');
export function createFkKart(scene, world, { shadows = true, phone = !shadows } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the asphalt (the lidar's crowns reach over its edge in places)
  world.addClearing({ test: (x, z) => x > -12760 && x < -12380 && z > 6325 && z < 6425 && onTarmac(x, z) });
  // the tyres along the track: each pile one the car's wheels ride onto and its body meets (src/cars/tyrestacks.js)
  addTyreStacks(world, TYRES.map(([x, z]) => [x, z, PILE_R]));
  // what stops a car: the paintball stacks, the lamps, the karts, the board, the terrace, and the boxes that are not
  // along a row of tyres (the rows themselves were boxes before they were stacks to ride)
  const solids = SOLIDS.filter((b) => !alongTyres(b)).map(([x, z, yaw, hx, hz]) => ({ x, z, yaw, hx, hz }));
  for (const [x, z] of STACKS) solids.push({ x, z, yaw: 0, hx: 0.3, hz: 0.3 });
  for (const [x, z] of LAMPS) solids.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 });
  for (const [x, z, yaw] of KARTS) solids.push({ x, z, yaw: Math.PI / 2 - yaw, hx: 0.8, hz: 0.6 });
  solids.push({ x: (BOARD[0][0] + BOARD[1][0]) / 2, z: (BOARD[0][1] + BOARD[1][1]) / 2, yaw: Math.atan2(-(BOARD[1][1] - BOARD[0][1]), BOARD[1][0] - BOARD[0][0]), hx: 2.0, hz: 0.12 });
  for (const [x, z, yaw, l, d] of HUTS) solids.push({ x, z, yaw, hx: l / 2, hz: d / 2 });
  solids.push({ x: CHURCH[0], z: CHURCH[1], yaw: CHURCH[2], hx: 3.0, hz: 1.4 });
  const mainYaw = Math.atan2(-(MAIN.NE[1] - MAIN.NW[1]), MAIN.NE[0] - MAIN.NW[0]);
  const TER = frame(MAIN.NW, [MAIN.NE[0] - MAIN.NW[0], MAIN.NE[1] - MAIN.NW[1]]);     // s east along the long house's yard wall, v south
  { const [x, z] = TER.at(-2.5, 4.0); solids.push({ x, z, yaw: mainYaw, hx: 2.3, hz: 4.2 }); }
  // (what is new in the remaster: the barrier between the straights, the pit's rail, the hut's counter, the shelter's west end, a fence)
  if (FINE) for (const [x, z, yaw, hx, hz] of PLAN.solids) solids.push({ x, z, yaw, hx, hz });
  world.addSolids(solids);
  // the painted kerbs rattle under the tyres (src/race/rattle.js)
  for (const run of KERBS) addRattleStrip(run, run.map((q) => [q[2], q[3]]), -0.18, 0.6, RIB);

  function* build() {
    // (the ground without the tyres' edges, which are in the heights for the wheels)
    const h = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);
    const C = { black: new THREE.Color(0x17181b), red: new THREE.Color(0xb8392f), white: new THREE.Color(0xe8e6de), grey: new THREE.Color(0xaab0b6), pale: new THREE.Color(0xd4d8dc) };
    let seed = 7;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

    // ---- the tyres along the track and the stacks on the paintball field: one shape, drawn in clumps
    const pile = tyrePile();
    const tyreMat = new THREE.MeshLambertMaterial({ vertexColors: true });
    const list = [], stacks = [];
    const sorted = TYRES.slice().sort((a, b) => a[0] - b[0]);
    for (let i = 0; i < sorted.length; i++) {
      const [x, z, c] = sorted[i];
      list.push([x + (rnd() - 0.5) * 0.06, h(x, z) - 0.01, z + (rnd() - 0.5) * 0.06, rnd() * 6.283, rnd() < 0.3 ? 0.55 : 1, c === 0 ? C.black : c === 1 ? C.red : C.white]);
      if ((i & 127) === 127 && jobs.late()) yield;
    }
    yield;
    for (const [x, z] of STACKS) (FINE ? stacks : list).push([x, h(x, z) - 0.02, z, rnd() * 6.283, 1.9 + rnd() * 1.1, rnd() < 0.5 ? C.grey : C.pale]);
    for (const im of instanced(pile, tyreMat, list, 150)) { im.castShadow = shadows; group.add(im); yield; }

    // ---- the red and white painted kerbs: flat strips along the asphalt's edge, a metre a colour
    if (!FINE) {
      const pos = [], col = [], idx = [];
      const red = new THREE.Color(0xc9453c), white = new THREE.Color(0xe9e7e2);
      for (const run of KERBS) {
        for (let j = 0; j + 1 < run.length; j++) {
          const a = run[j], b = run[j + 1], c = (j >> 1) & 1 ? white : red, o = pos.length / 3;
          for (const [q, d] of [[a, -0.08], [a, 0.5], [b, -0.08], [b, 0.5]]) { const x = q[0] + q[2] * d, z = q[1] + q[3] * d; pos.push(x, h(x, z) + 0.035, z); col.push(c.r, c.g, c.b); }
          idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield;

    // ---- the picture of the walls
    if (!FINE) {
      const k = paintScale(), cv = document.createElement('canvas');
      cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
      const g = cv.getContext('2d');
      g.fillStyle = WHITE; g.fillRect(0, 0, cv.width, cv.height);
      paintMain(g, k);
      yield;
      paintHut(g, k); paintShed(g, k);
      yield;
      paintSigns(g, k);
      const tex = new THREE.CanvasTexture(cv);
      tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
      const mat = new THREE.MeshLambertMaterial({ map: tex });
      yield 'frame';
      const Q = wallQuads(AW, AH, PPM);
      const walls4 = (B, regs) => {
        const gy = Math.min(h(...B.NW), h(...B.NE), h(...B.SE), h(...B.SW)) - 0.1;
        Q.wall(B.NW, B.NE, B.c, gy, B.top + 0.02, regs[0]); Q.wall(B.SW, B.SE, B.c, gy, B.top + 0.02, regs[1]);
        Q.wall(B.NE, B.SE, B.c, gy, B.top + 0.02, regs[2]); Q.wall(B.NW, B.SW, B.c, gy, B.top + 0.02, regs[3]);
      };
      walls4(MAIN, [R.mainN, R.mainS, R.mainE, R.mainW]);
      walls4(SHED, [R.shedN, R.shedS, R.cont, R.shedW]);
      walls4(HUT, [R.hutN, R.hutS, R.hutE, R.hutE]);
      // the chequered board, seen from both sides
      { const gy = h(...BOARD[0]); Q.face(BOARD[0], BOARD[1], gy + 0.5, gy + 3.3, R.board); Q.face(BOARD[1], BOARD[0], gy + 0.5, gy + 3.3, R.board); }
      // the banners on the fence by the pit, facing the track
      for (let i = 0; i < 6; i++) {
        const x0 = -12462 - i * 6.5, x1 = x0 - 4, a = [x0, pathZ(x0) - 0.06], b = [x1, pathZ(x1) - 0.06], gy = (h(...a) + h(...b)) / 2;
        Q.face(a, b, gy + 0.25, gy + 1.25, R.banners, i * 4, i * 4 + 4);
      }
      const wm = Q.mesh(mat);
      wm.material.side = THREE.DoubleSide;
      group.add(wm);
      yield 'frame';
      jobs.upload(tex);
      yield;
    }

    // ---- the boxes
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const p = A.p;
    if (!FINE) {
      // the long house: its porch roof and step, the terrace at its west end with its rail and tables
      {
        const [x, z] = TER.at(10.9, -0.75), y = h(x, z);          // (the porch is 16.2 m from the east end: 10.9 from the west)
        p.box(3.2, 0.1, 1.5, 0x4a3a30, x, y + 2.55, z, mainYaw);
        for (const s of [9.4, 12.4]) { const q = TER.at(s, -1.4); p.box(0.08, 2.5, 0.08, 0x3a2c24, q[0], y + 1.25, q[1], mainYaw); }
        const st = TER.at(10.9, -0.5); p.box(1.6, 0.16, 1.0, 0x8a8a84, st[0], y + 0.08, st[1], mainYaw);
        const [tx, tz] = TER.at(-2.5, 4.0), ty = h(tx, tz);
        p.box(4.6, 0.35, 8.4, 0x3d3a37, tx, ty + 0.17, tz, mainYaw);
        for (const [s, v, ls, lv] of [[-4.8, 4.0, 0.06, 8.4], [-2.5, -0.2, 4.6, 0.06], [-2.5, 8.2, 4.6, 0.06]]) { const q = TER.at(s, v); p.box(ls, 0.06, lv, 0x26272b, q[0], ty + 1.3, q[1], mainYaw); p.box(ls, 0.05, lv, 0x26272b, q[0], ty + 0.85, q[1], mainYaw); }
        for (const v of [1.4, 4.0, 6.6]) {
          const q = TER.at(-2.6, v);
          p.box(1.8, 0.06, 0.8, 0x9a7a55, q[0], ty + 1.1, q[1], mainYaw);
          for (const d of [-0.62, 0.62]) { const b = TER.at(-2.6, v + d); p.box(1.8, 0.05, 0.28, 0x8a6b4e, b[0], ty + 0.8, b[1], mainYaw); }
          for (const e of [-0.7, 0.7]) { const l = TER.at(-2.6 + e, v); p.box(0.08, 0.75, 1.3, 0x6f5740, l[0], ty + 0.72, l[1], mainYaw); }
        }
      }
      yield;
      // the kart garage's lean-to: a dark profiled roof on steel posts over its open bays
      {
        const SF = frame(SHED.NW, [SHED.NE[0] - SHED.NW[0], SHED.NE[1] - SHED.NW[1]]), sy = Math.atan2(-(SHED.NE[1] - SHED.NW[1]), SHED.NE[0] - SHED.NW[0]);
        const [x, z] = SF.at(14.9, -2.7), y = h(x, z);
        p.box(7.2, 0.08, 5.6, 0x5b6066, x, y + 2.62, z, sy);
        for (const s of [11.5, 18.3]) for (const v of [-5.3, -0.2]) { const q = SF.at(s, v); p.box(0.09, 2.6, 0.09, 0x7d8288, q[0], y + 1.3, q[1], sy); }
      }
      // the board's legs
      for (const q of BOARD) p.box(0.12, 3.3, 0.12, 0x6d7076, q[0], h(...q) + 1.65, q[1]);
    }
    // the lamps round the track: a mast with a head each way
    for (const [x, z] of LAMPS) { A.lamp(x, z, [0.94, 0.34], 7.5, 1.1); A.lamp(x, z, [-0.94, -0.34], 7.5, 1.1); }
    yield;
    if (!FINE) {
      // the paintball field: weathered board huts, the small church, a net fence on its yard side
      for (const [x, z, yaw, l, d, wh, rh] of HUTS) A.shed(frame([x, z], [Math.cos(yaw), -Math.sin(yaw)]), 0, 0, l, d, wh, rh, 0x9a9488, 0x6f6a63);
      {
        const F = frame([CHURCH[0], CHURCH[1]], [Math.cos(CHURCH[2]), -Math.sin(CHURCH[2])]), [x, z] = F.at(-3.4, 0), y = h(x, z);
        A.shed(F, 0, 0, 6.0, 2.8, 2.6, 4.2, 0xcfccc4, 0x77736d);
        A.box(F, -3.4, 0, 1.4, 1.4, 0, 4.6, 0xcfccc4, y);
        p.add(new THREE.ConeGeometry(1.15, 1.5, 4).rotateY(Math.PI / 4), 0x77736d, x, y + 5.35, z, F.YAW);
      }
      yield;
    }
    A.mesh([[-12459, 6388.2], [-12448.5, 6389.2]], 3.0, 0x3a3d42);
    A.mesh([[-12438.5, 6389.6], FINE ? [-12434.1, 6389.5] : [-12431.5, 6389.4]], 3.0, 0x3a3d42);          // (up to the shelter that stands there in the remaster)
    // the fence between the track and the path, from the western hairpin to the kart garage
    {
      const pts = [];
      for (let x = -12700; x <= -12458; x += 20.17) pts.push([x, pathZ(x)]);
      A.mesh(pts, 1.5, 0x8f959b);
    }
    yield;
    // the thuja hedge south-east of the long house, the swing on the lawn by the path
    A.hedge([[-12409.5, 6421.2], [-12396.5, 6422.4]], 2.8, 2.6);
    A.swing(frame([-12430, 6419.6], [1, 0.09]), 0, 0);
    yield;
    yield* A.K.finishSteps();

    // ---- the karts
    const kartMat = new THREE.MeshLambertMaterial({ vertexColors: true });
    const kartList = KARTS.map(([x, z, yaw]) => [x, h(x, z) + 0.02, z, Math.PI / 2 - yaw, 1, null]);
    const karts = instanced(kartShape(), kartMat, kartList, 32);
    for (const im of karts) { im.castShadow = shadows; group.add(im); }
    // ---- Blender's, near the car
    if (FINE) {
      const old = instanced(pile, tyreMat, stacks, 150);
      for (const im of old) { im.castShadow = shadows; group.add(im); }
      yield;
      fine = yield* createFkCopies(group, { tyres: list, stacks, karts: kartList, oldStacks: old, oldKarts: karts, phone, shadows });
    }
    done = true;
  }

  let built = false, done = false, fine = null;
  return {
    info: () => ({ built, done, tyres: TYRES.length }),
    update(car) {
      fine?.update(car);
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 380) return;
      if (![[-12730, 6370], [-12600, 6375], [-12480, 6390], [-12410, 6410], [-12445, 6350]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      if (FINE) askBake('fkthings');
      jobs.add(build, 'fk kart track');
    },
  };
}
