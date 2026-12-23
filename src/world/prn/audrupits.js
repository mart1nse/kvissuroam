// The Audru circuit's pit buildings seen from the paddock (Martin 6 Dec 2026, with two photos from the paddock: "back
// side of the pits, make it look real, the bulding facades etc"). Measured on the map's own 3D blocks and the Land
// Board's 2024 oblique photos (four sides), never pasted:
//   - the race control tower on the paddock side of the row: white and charcoal squares three by three on every face,
//     windows in the dark squares, a glass door at the foot, its plant on the roof; and the low block before it on the
//     pit lane, glazed to the lane (both by hand: the map's block for them is hidden);
//   - the garage rows on either side, white with a dark grey roof: wide grey sectional doors to the pit lane; to the
//     paddock a door, a window and an air conditioner a garage, each with its red number tag (22 and 23 beside the
//     tower as the photo has them, 1 at the far south east end, 31 at the north west end); the two storey block's
//     upper windows;
//   - the roof terrace from the north west block over the tower's low block to the two storey block: red railings round
//     it, the red band under its pit lane edge, the red stairs up to it along the tower's north west face;
//   - lamp posts along the paddock, a row of plain white flags, thujas in pots at the tower's foot.
// No name, crest or lettering of anybody's on any of it (Martin's rule: no Porsche, and no other sponsors).
// The red goes through the pastel paint like every place's (src/world/pastel.js). Built through the work queue in a few steps when the car comes within 700 m (it starts
// 270 m away, under GETTING READY), one small atlas and one mesh of plain colours.
import * as THREE from 'three';
import { farPlace } from '../farplace.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours, leafyPlants } from '../streetkit.js';
import { kit } from './beach.js';
import { painter } from '../houseskin.js';
import { PRN_PREVIEW } from '../../city.js';
import { askPage, bakedPage, pageMaterial, createLay } from './blend.js';
import { layPits } from './pitsfine.js';

const WHITE = 0xeeeee9, ROOF = 0x6c7075, ROOF_SE = 0x7b7f85, TERRACE = 0x5d6065, RED = 0xc23b35, STEP = 0x8f9196;
const DARK = 0x33363c, POLE = 0x9aa0a8, HVAC = 0xc5c8cc, POT = 0x3d4046, FLAG = 0xf2f0ea;
const AT = [-60, 170], NEAR = 700;

// the row's own frame: r along it to the south east, p across it to the paddock (north east)
const R = [0.8161, 0.5775], PN = [0.5775, -0.8161];
const W = (r, p) => [R[0] * r + PN[0] * p, R[1] * r + PN[1] * p];
const YAW = Math.atan2(-R[1], R[0]);
// the lines of the map's blocks (its 3D houses' walls)
const PIT = -179.5, PAD = -171.6;                    // the south east row's and the low blocks' pit lane and paddock faces
const SE0 = 14.1, SE1 = 215.2, TWO0 = 35, TWO1 = 71.6;   // the south east row, and its two storey block
const B419 = [-17.9, 2.2], LOW = [2.2, 14.2];         // the north west low block and the tower's low block before it
const TOWER = { r0: 2.4, r1: 14.3, p0: -171.5, p1: -157.5, tall: 13.9 };
// the north west row: its paddock and pit lane faces as the map has them (it follows the bend)
const NW_PAD = [[-168.2, 73.6], [-163.4, 80.6], [-158.3, 87.8], [-152.3, 95.4], [-146.8, 101.9], [-135.4, 113.4], [-121.7, 124.5]];
const NW_PIT = [[-174.6, 77.6], [-171.4, 82.8], [-167.5, 88.2], [-164.6, 92.3], [-159.3, 99.5], [-152.3, 107.4], [-143, 116.8], [-134.3, 124.7], [-126.2, 130.6]];
const ROOF_419 = { pad: 8.63, pit: 8.84 }, ROOF_LOW = 8.75;
export const PITS_FRAME = { R, PN, W, YAW, PIT, PAD, SE0, SE1, SEBAY: (SE1 - SE0) / 21 };

// The garages standing open, or with the door half up, on the pit lane (Martin 9 Dec 2026: "make some doors half open
// or open and add a car inside"): the south east row's by garage number, the north west row's by its door from the
// tower's side. Their doors, the gloom inside and the cars are src/world/prn/audrupaddock.js's.
export const PIT_OPEN = { se: { 3: 'open', 6: 'half', 9: 'open', 11: 'half', 14: 'open', 18: 'open', 20: 'half' }, nw: { 2: 'open', 5: 'half' } };
const seBay = (SE1 - SE0) / 21;
// the pit lane doors: { row, n, c (middle of the door, on the wall), u (along it), n (out to the lane), w, h, open,
// iw: the garage's half width inside, D: its depth } (the inside is src/world/prn/audrupaddock.js's; Martin 9 Dec 2026:
// every garage can be driven into, its door opening as a car comes at it)
export function pitDoors() {
  const out = [], mPN = [-PN[0], -PN[1]];
  for (let k = 0; k < 21; k++) {
    const num = 21 - k, c = W(SE0 + seBay * (k + 0.5), PIT);
    out.push({ row: 'se', num, c, u: R, n: mPN, w: 4.8, h: 3.9, open: PIT_OPEN.se[num] || null, iw: 3.1, D: 6.9 });
  }
  // the north west low block's two doors to the lane (its garages 22 and 23 open to the paddock)
  [-3.4, -13.0].forEach((r, i) => out.push({ row: 'low', num: i + 1, c: W(r, PIT), u: R, n: mPN, w: 4.8, h: 3.9, open: null, iw: 3.1, D: 5.0 }));
  let door = 0;
  for (let i = NW_PIT.length - 2; i >= 0; i--) {
    const a = NW_PIT[i], b = NW_PIT[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (len < 4.5) continue;
    const u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    let n = [-u[1], u[0]];
    if (n[0] * mPN[0] + n[1] * mPN[1] < 0) n = [-n[0], -n[1]];
    const num = ++door, narrow = len < 5.8;
    const w = narrow ? 4.0 : 4.8;
    out.push({ row: 'nw', num, c: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], u, n, w, h: narrow ? 3.5 : 3.9, open: PIT_OPEN.nw[num] || null, iw: Math.max(w / 2 + 0.1, Math.min(w / 2 + 0.7, len / 2 - 0.5)), D: 5.0 });
  }
  return out;
}

// what stops a car by the pit buildings (the map's own blocks aside): the pots at the tower's foot, the stairs, the
// paddock's lamp posts and flags
const lampAt = (k) => W(SE0 + (SE1 - SE0) / 21 * k, PAD + 2.2), flagAt = (k) => W(-17.0 + k * 1.5, PAD + 3.2), potAt = (k) => W(TOWER.r0 + 1.3 + k * 2.3, TOWER.p1 + 0.65);
function pitsSolids(world) {
  const out = [];
  for (let k = 0; k < 5; k++) { const q = potAt(k); out.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.3, hz: 0.3, tall: 1 }); }
  {
    const rIn = TOWER.r0 - 0.12, rOut = rIn - 1.5, pa = TOWER.p1 - 2.0, pb = TOWER.p0 - 0.1;
    const foot = W((rIn + rOut) / 2, pa), mid = W((rIn + rOut) / 2, (pa + pb) / 2);
    out.push({ x: mid[0], z: mid[1], yaw: YAW, hx: 0.8, hz: (pa - pb) / 2, tall: ROOF_419.pad - world.heightAt(foot[0], foot[1]) });
  }
  for (let k = 2; k <= 20; k += 2) { const q = lampAt(k); out.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.12, hz: 0.12, tall: 9 }); }
  for (let k = 0; k < 6; k++) { const q = flagAt(k); out.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.06, hz: 0.06, tall: 6 }); }
  return out;
}

// the stretches of a row's face as straight pieces, each with its way out
const stretches = (pts, side) => {
  const list = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    let n = [-u[1], u[0]];
    if (n[0] * side[0] + n[1] * side[1] < 0) n = [-n[0], -n[1]];
    list.push({ a, len, u, n });
  }
  return list;
};

// the map's blocks there: white with dark grey roofs, no made-up windows; the tower's block hidden (built by hand)
export function audruPitsWalls(walls) {
  // (style 0.6: the white sandwich panels of the real rows, their joints and the weather on them: src/world/scenery.js)
  const row = { wall: WHITE, roof: ROOF, plain: true, style: 0.6 };
  addHouseColours(walls, '1_1', -160, -160, [
    { base: 416, x: -140, z: 105, reach: 45, ...row },
    { base: 416, x: -58, z: 174, reach: 45, ...row, roof: ROOF_SE },
    { base: 416, x: 15, z: 225, reach: 95, ...row, roof: ROOF_SE },
    { base: 419, x: -108, z: 139, reach: 22, ...row, roof: TERRACE },
    { base: 404, x: -90, z: 142, reach: 24, hide: true },
    { base: 366, x: 119, z: 235, reach: 22, wall: 0xe9e8e3, roof: 0x55585e, plain: true, style: 0.6 },
  ]);
  addHouseColours(walls, '0_1', -800, -160, [{ base: 429, x: -166, z: 83, reach: 22, ...row }]);
}

// ---- painted pieces (each its own small cell, laid over the white wall only where it is)
const CELLS = {
  // a pit garage's sectional door to the lane: grey blue panels, a door let into it
  gd: [4.8, 3.9, '#c9ccd1', (P) => {
    P.r(0.1, 0, 4.7, 3.8, '#58616e');
    for (let y = 0.48; y < 3.8; y += 0.48) P.r(0.1, y - 0.02, 4.7, y + 0.02, '#4a525e');
    P.r(3.2, 0, 4.15, 2.1, '#4f5865'); P.line(3.2, 0, 3.2, 2.1, '#3e4550', 0.03); P.line(4.15, 0, 4.15, 2.1, '#3e4550', 0.03);
    P.r(3.3, 1.0, 3.4, 1.06, '#c8ccd2');
    P.r(0, 3.8, 4.8, 3.9, '#b9bdc3');
  }],
  // the same, narrower with a window, as garage 23 in the photo
  gw: [4.0, 3.5, '#c9ccd1', (P) => {
    P.r(0.08, 0, 3.92, 3.42, '#5d6571');
    for (let y = 0.46; y < 3.4; y += 0.46) P.r(0.08, y - 0.02, 3.92, y + 0.02, '#4f5763');
    P.r(1.55, 0, 2.45, 2.05, '#565f6b'); P.win(1.68, 1.25, 2.32, 1.9, { frame: '#e8eaec', glass: '#6f8196', bars: 0, fw: 0.05, sill: 0 });
  }],
  // a garage standing open (22 in the photo): its dark inside, a shelf and a car's nose in the gloom
  go: [3.0, 3.3, '#c9ccd1', (P) => {
    P.grad(0.08, 0, 2.92, 3.22, '#2b2a2b', '#3d3a36');
    P.r(0.25, 1.5, 1.1, 1.56, '#5a554e'); P.r(0.25, 2.2, 1.1, 2.26, '#5a554e');
    P.r(1.4, 0.15, 2.7, 0.75, '#4a4c52'); P.r(1.5, 0.75, 2.6, 0.95, '#3a3c41');
    P.r(0.08, 3.12, 2.92, 3.22, '#8b8f95');
  }],
  // a person's door from the paddock
  pd: [1.2, 2.35, '#d8dadd', (P) => { P.r(0.08, 0, 1.12, 2.27, '#3a3f46'); P.r(0.9, 1.0, 1.0, 1.05, '#b7bcc2'); P.win(0.3, 1.45, 0.9, 2.05, { frame: '#3a3f46', glass: '#5b6b7e', bars: 0, fw: 0.04, sill: 0 }); }],
  // a window: white frame, one upright
  pw: [1.6, 1.3, '#f4f4f1', (P) => P.win(0.06, 0.06, 1.54, 1.24, { frame: '#f6f6f3', glass: '#5d6f86', bars: 1, fw: 0.06, sill: 0.05, sc: '#dcdcd8' })],
  // the two storey block's upper windows
  uw: [1.4, 1.25, '#f4f4f1', (P) => P.win(0.05, 0.05, 1.35, 1.2, { frame: '#f6f6f3', glass: '#55677e', bars: 1, fw: 0.06, sill: 0.04, sc: '#dcdcd8' })],
  // the tower's low block to the pit lane: glass from the knee up between slim frames
  gl: [9.0, 3.0, '#e9e9e5', (P) => { P.r(0, 0, 9, 0.5, '#d4d5d2'); P.win(0.1, 0.5, 8.9, 2.9, { frame: '#3c4047', glass: '#41505f', bars: 5, fw: 0.08, sill: 0 }); }],
  // the tower's squares: white (its panels' joints), charcoal with a window, charcoal with the glass door
  tW: [4.3, 4.3, '#efefea', (P) => { P.line(0, 2.15, 4.3, 2.15, '#dedfdb', 0.03); P.line(2.15, 0, 2.15, 4.3, '#dedfdb', 0.03); P.r(0, 0, 4.3, 0.05, '#d9dad6'); }],
  tB: [4.3, 4.3, '#34373d', (P) => P.win(0.45, 0.75, 3.85, 3.55, { frame: '#2a2c31', glass: '#4e6075', bars: 2, fw: 0.08, sill: 0 })],
  tD: [4.3, 4.3, '#34373d', (P) => { P.win(0.4, 0, 2.6, 3.0, { frame: '#2a2c31', glass: '#55687d', bars: 1, fw: 0.09, sill: 0 }); P.win(2.9, 1.0, 3.9, 3.4, { frame: '#2a2c31', glass: '#4e6075', bars: 0, fw: 0.08, sill: 0 }); }],
  tT: [4.3, 1.0, '#575a60', (P) => P.r(0, 0.85, 4.3, 1.0, '#6b6e74')],
};
// the teams' and workshops' signs over some of the pit lane doors (Martin 9 Dec 2026: "every now and then add some
// small texts or logos ontop of the garages"). Made-up names, never a real team's, make's or sponsor's (no Porsche);
// pale pastel plates with soft ink, each painted once on the pits' atlas: [w, h, plate, draw]
const INK = '#4a4366';
const wave = (P, x, y, s, col) => { for (let k = 0; k < 3; k++) P.line(x + k * s * 0.5, y, x + k * s * 0.5 + s * 0.25, y + s * 0.22, col, s * 0.12), P.line(x + k * s * 0.5 + s * 0.25, y + s * 0.22, x + k * s * 0.5 + s * 0.5, y, col, s * 0.12); };
const gull = (P, x, y, s, col) => { P.line(x - s, y + s * 0.35, x, y, col, s * 0.18); P.line(x, y, x + s, y + s * 0.35, col, s * 0.18); };
const chequer = (P, x0, y0, n, m, s, a, b) => { for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) P.r(x0 + i * s, y0 + j * s, x0 + (i + 1) * s, y0 + (j + 1) * s, (i + j) & 1 ? a : b); };
const stripes = (P, x0, y0, h, cols) => cols.forEach((c, k) => P.poly([[x0 + k * 0.16, y0], [x0 + k * 0.16 + 0.1, y0], [x0 + k * 0.16 + 0.1 + h * 0.45, y0 + h], [x0 + k * 0.16 + h * 0.45, y0 + h]], c));
// a name in the plate's ink, made narrower where it would run past maxW (m)
const say = (P, str, x, y, size, col, font, maxW) => {
  P.c.save(); P.c.font = font.replace('%', Math.max(4, Math.round(size * P.ppm)));
  const k = Math.min(1, maxW * P.ppm / P.c.measureText(str).width); P.c.restore();
  if (k >= 1) return P.text(str, x, y, size, col, font);
  P.c.save(); P.c.translate(P.X(x), 0); P.c.scale(k, 1); P.c.translate(-P.X(x), 0); P.text(str, x, y, size, col, font); P.c.restore();
};
const F = (w = 800, it = true) => (it ? 'italic ' : '') + w + ' %px Arial, sans-serif';
const SIGNS = {
  // LAINE MOTORSPORT: lilac, a wave before it
  sLaine: [3.2, 0.55, '#d9cdf0', (P) => { P.r(0, 0, 3.2, 0.05, '#b9a8dc'); wave(P, 0.14, 0.2, 0.42, '#7d68b5'); say(P, 'LAINE MOTORSPORT', 1.97, 0.29, 0.3, INK, F(), 2.2); }],
  // KIIR RACING: cream, a chequer at its end
  sKiir: [2.6, 0.5, '#f4ecdc', (P) => { chequer(P, 0.12, 0.09, 4, 4, 0.08, '#55607a', '#f4ecdc'); say(P, 'KIIR RACING', 1.5, 0.27, 0.28, '#3f4a66', F(), 1.85); P.r(0.6, 0.04, 2.5, 0.07, '#e7a9b9'); }],
  // a round badge: a gull on mint
  sGull: [0.75, 0.75, '#e9f3ee', (P) => { P.arc(0.375, 0.375, 0.36, '#f1f6f3'); P.arc(0.375, 0.375, 0.31, '#7fc4ab'); gull(P, 0.375, 0.33, 0.18, '#ffffff'); }],
  // RANNA TUNING: peach
  sRanna: [2.7, 0.5, '#f6d6c4', (P) => { say(P, 'RANNA', 0.74, 0.26, 0.3, '#7a4a48', F(900), 1.1); say(P, 'TUNING', 1.92, 0.26, 0.3, '#a86e64', F(500), 1.1); }],
  // TEAM KAJAKAS: sky blue, a gull over the name
  sKajakas: [2.9, 0.55, '#c7def0', (P) => { gull(P, 0.32, 0.26, 0.15, '#3b5f86'); say(P, 'TEAM KAJAKAS', 1.7, 0.28, 0.29, '#2f4c6e', F(), 2.15); }],
  // NORD SPEED: white, three slanted pastel stripes
  sNord: [2.5, 0.5, '#f7f6f2', (P) => { stripes(P, 0.12, 0.08, 0.34, ['#f2b5c8', '#c9b5ea', '#a9dccb']); say(P, 'NORD SPEED', 1.6, 0.26, 0.28, '#5a4f7a', F(), 1.55); }],
  // a square monogram plate: VR in a hexagon
  sVR: [0.7, 0.7, '#f3e6c9', (P) => {
    const hx = (r) => [...Array(6)].map((_, k) => [0.35 + r * Math.cos(k * Math.PI / 3), 0.35 + r * Math.sin(k * Math.PI / 3)]);
    P.poly(hx(0.34), '#f3e6c9'); P.poly(hx(0.29), '#8f84b8'); P.text('VR', 0.35, 0.35, 0.26, '#fff7e8', F(900));
  }],
  // SUVI AUTOSPORT: pale yellow, a low sun
  sSuvi: [3.0, 0.55, '#f7efc6', (P) => { P.arc(0.34, 0.12, 0.22, '#f2b6a0', Math.PI, Math.PI * 2); P.r(0.08, 0.1, 0.6, 0.13, '#f7efc6'); P.r(0.08, 0.06, 0.6, 0.08, '#e7a58f'); say(P, 'SUVI AUTOSPORT', 1.8, 0.29, 0.29, '#6a5a3c', F(), 2.15); }],
  // TÖÖKODA (the workshop): grey blue, a spanner
  sTookoda: [2.2, 0.5, '#dfe3ea', (P) => {
    P.line(0.18, 0.12, 0.46, 0.38, '#6c7a92', 0.07); P.arc(0.5, 0.4, 0.09, '#6c7a92'); P.arc(0.53, 0.43, 0.045, '#dfe3ea');
    say(P, 'TÖÖKODA', 1.4, 0.26, 0.28, '#46536b', F(800, false), 1.35);
  }],
  // LINNARING: the game's own, lilac on dusk
  sLinna: [2.8, 0.55, '#3f3866', (P) => { P.grad(0, 0, 2.8, 0.55, '#4a3f78', '#3a3460'); P.r(0, 0.03, 2.8, 0.06, '#e9a6cf'); say(P, 'LINNARING', 1.4, 0.3, 0.32, '#f3d6f0', F(900), 2.5); }],
  // HALJAS GARAGE: pale green, two words
  sHaljas: [2.6, 0.5, '#d7ecd9', (P) => { say(P, 'HALJAS', 0.76, 0.26, 0.28, '#3e6650', F(900), 1.1); say(P, 'GARAGE', 1.9, 0.26, 0.24, '#5f8a6f', F(600, false), 1.05); }],
};
// Painted as drawn above, shrunk to fit the strip of wall over the doors: the south east row's wall top is 4.56 m
// over the lane, its doors 3.9 m; the north west row's top is 4.3 m, so there the plate sits on the door's head.
// A sign's cell key is its name and its scale ('sGull:0.95').
const SIGN_ROW = { se: [1.0, 3.96, 4.51], nw: [0.76, 3.82, 4.26] };     // [scale, foot, highest top]
const shrunk = (name, S) => { const [w, h, base, draw] = SIGNS[name]; return [w * S, h * S, base, (P) => {
  const c = P.c, x0 = P.X(0), y0 = P.Y(P.y1);
  c.save(); c.translate(x0, y0); c.scale(S, S); c.translate(-x0, -y0);
  const Q = painter(c, x0, y0, w, 0, h, P.ppm);
  draw(Q);
  if (!CUT[name]) { c.strokeStyle = 'rgba(70,62,104,0.35)'; c.lineWidth = Math.max(1, 0.025 * P.ppm); c.strokeRect(Q.X(0.0125), Q.Y(h - 0.0125), (w - 0.025) * P.ppm, (h - 0.025) * P.ppm); }
  c.restore();
}]; };
// the round and six sided ones are cut to their shape (no square plate round them)
const ring = (n, r, c) => [...Array(n)].map((_, k) => [c + r * Math.cos(k * 2 * Math.PI / n), c + r * Math.sin(k * 2 * Math.PI / n)]);
const CUT = { sGull: (S) => ring(14, 0.365 * S, 0.375 * S), sVR: (S) => ring(6, 0.345 * S, 0.35 * S) };
// which doors get one: the south east row's (by garage number) and the north west row's (by its stretch along the
// pit lane, from the tower's side), each [sign, along the door (m, + to the south east)]. (Not 20 and 21: the terrace's
// red band comes down to their doors.)
const SE_SIGNS = { 2: ['sKiir', 0], 4: ['sGull', -1.6], 7: ['sLaine', 0], 9: ['sTookoda', 0.9], 12: ['sNord', 0], 13: ['sVR', 1.7],
  15: ['sKajakas', 0], 17: ['sSuvi', 0], 19: ['sLinna', 0] };
const NW_SIGNS = { 1: ['sRanna', 0], 3: ['sGull', 0], 5: ['sHaljas', 0], 7: ['sVR', 0] };

// the garages' number tags: red, a white number (31 small cells)
const tag = (n) => [0.44, 0.44, '#c23b35', (P) => P.text(String(n), 0.22, 0.21, 0.3, '#ffffff', '700 %px Arial, sans-serif')];

const sKey = (key) => { const [n, S] = key.split(':'); return [n, +S]; };

function* build(world, group, shadows, shine) {
  const K = kit(world, group, shadows), { CK, p, bar } = K;
  K.solids.push(...pitsSolids(world));
  // (the preview's Blender page of these buildings; null: the painted cells and boxes below)
  const fine = PRN_PREVIEW ? yield* bakedPage('pits') : null, flags = fine ? yield* bakedPage('audru') : null;
  const cell = (key) => { const [w, h, base, draw, ppm = 26] = key[0] === 'n' ? [...tag(+key.slice(1)), 70] : key[0] === 's' ? [...shrunk(...sKey(key)), 40] : CELLS[key]; return CK.cell(key, w, 0, h, base, draw, ppm); };
  const gAt = (q, n, out = 1.5) => world.heightAt(q[0] + n[0] * out, q[1] + n[1] * out);
  // a cell laid flat on the wall: centred at c along u, its foot y over gy, on n's side
  // (`w`: as wide as that, the cell stretched to it)
  function put(key, c, u, n, gy, y = 0, w = 0) {
    const C = cell(key), o = key[0] === 's' ? (fine ? 0.175 : 0.09) : 0.07, hw = (w || C.w) / 2;
    let a = [c[0] - u[0] * hw + n[0] * o, c[1] - u[1] * hw + n[1] * o], b = [c[0] + u[0] * hw + n[0] * o, c[1] + u[1] * hw + n[1] * o];
    if (-(b[1] - a[1]) * n[0] + (b[0] - a[0]) * n[1] < 0) [a, b] = [b, a];
    const cut = key[0] === 's' && CUT[sKey(key)[0]];
    CK.put(a, b, gy + y, key, cut ? cut(sKey(key)[1]) : null);
  }
  // a team's sign over a door: its foot at the row's line, lower where it is tall (the badges)
  function sign(name, row, c, u, n, gy) {
    const [S, foot, top] = SIGN_ROW[row], key = name + ':' + S;
    put(key, c, u, n, gy, Math.min(foot, top - cell(key).y1));
  }
  // a railing of three broad red boards on posts from a to b (ground plan), its foot at y (as the photos have it: bold
  // bands, not thin bars)
  const BOARDS = [[0.12, 0.34], [0.48, 0.7], [0.84, 1.08]];
  function rail(a, b, y) {
    const n = [0, 0];
    for (const [y0, y1] of BOARDS) bar(a, b, n, 0, y + y0, y + y1, 0.05, RED);
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(len / 2.0));
    for (let i = 0; i <= k; i++) p.box(0.07, 1.1, 0.07, RED, a[0] + (b[0] - a[0]) * i / k, y + 0.55, a[1] + (b[1] - a[1]) * i / k);
  }
  const out = (q, s) => [q[0] + PN[0] * s, q[1] + PN[1] * s];         // (a step across the row)
  if (fine) {
    const phone = !shadows, nwPad = stretches(NW_PAD, PN).reverse(), nwPit = stretches(NW_PIT, [-PN[0], -PN[1]]).reverse();
    const c = W((TOWER.r0 + TOWER.r1) / 2, (TOWER.p0 + TOWER.p1) / 2), g0 = world.heightAt(c[0], c[1]), l = W((LOW[0] + LOW[1]) / 2, (PIT + TOWER.p0) / 2), gl = world.heightAt(l[0], l[1]);
    // (the tower's and its low block's own bodies behind the squares: the map's block for them is hidden)
    p.box(TOWER.r1 - TOWER.r0 - 0.34, TOWER.tall - 0.12, TOWER.p1 - TOWER.p0 - 0.34, 0x4a4c50, c[0], g0 + TOWER.tall / 2 - 0.08, c[1], YAW);
    p.box(LOW[1] - LOW[0], ROOF_LOW + 0.08 - (gl - 0.3), TOWER.p0 - PIT, 0xdcdad4, l[0], (ROOF_LOW + 0.08 + gl - 0.3) / 2, l[1], YAW);
    const lay = yield* layPits(fine, world, { W, R, PN, YAW, PIT, PAD, SE0, SE1, TWO0, TWO1, B419, LOW, TOWER, nwPad, nwPit, open: PIT_OPEN, ends: { near: [NW_PAD.at(-1), NW_PIT.at(-1)], far: [NW_PAD[0], NW_PIT[0]] } }, { phone });
    const mPN = [-PN[0], -PN[1]];
    for (let k = 0; k < 21; k++) { const num = 21 - k, sg = SE_SIGNS[num], cl = W(SE0 + seBay * (k + 0.5), PIT); if (sg) sign(sg[0], 'se', W(SE0 + seBay * (k + 0.5) + sg[1], PIT), R, mPN, gAt(cl, mPN) - 0.03); }
    let door = 0;
    for (const s of nwPit) {
      if (s.len < 4.5) continue;
      const c2 = [s.a[0] + s.u[0] * s.len / 2, s.a[1] + s.u[1] * s.len / 2], sg = NW_SIGNS[++door];
      if (sg) sign(sg[0], 'nw', [c2[0] + s.u[0] * sg[1], c2[1] + s.u[1] * sg[1]], s.u, s.n, gAt(c2, s.n) - 0.03);
    }
    const mat = pageMaterial(fine, { shine, env: 1.1 });
    for (const m of yield* lay.meshes(mat, { shadows })) { group.add(m); yield; }
    if (flags) {
      const fl = createLay(flags, { cell: 200, name: 'paddock flags' });
      for (let k = 0; k < 6; k++) { const q = flagAt(k); fl.put('flag', q[0], world.heightAt(q[0], q[1]), q[1], YAW + 0.15 * Math.sin(k * 2.3), 1, { sy: 0.85 }); }
      for (const m of yield* fl.meshes(pageMaterial(flags, { shine }), { shadows })) group.add(m);
    }
    const leafy = leafyPlants(group, shadows);
    if (leafy.ok) for (let k = 0; k < 5; k++) { const q = potAt(k); leafy.thuja(q[0], world.heightAt(q[0], q[1]) + 0.44, q[1], 1.7, 0.34, k); }
    leafy.finish();
    return yield* K.finish();
  }
  // (the tall cells first: the small atlas is filled row by row, and the signs' low rows go in the room left at its foot)
  for (const k of ['go', 'gw', 'gd']) cell(k);
  const mR = [-R[0], -R[1]], mPN = [-PN[0], -PN[1]];

  // ---- the tower and its low block before it on the pit lane (the map's block hidden)
  {
    const c = W((TOWER.r0 + TOWER.r1) / 2, (TOWER.p0 + TOWER.p1) / 2), g0 = world.heightAt(c[0], c[1]), TOP = g0 + TOWER.tall;
    const lw = TOWER.r1 - TOWER.r0, ld = TOWER.p1 - TOWER.p0;
    p.box(lw, TOP - 0.2 - (g0 - 0.3), ld, WHITE, c[0], (TOP - 0.2 + g0 - 0.3) / 2, c[1], YAW);
    p.box(lw + 0.1, 0.2, ld + 0.1, 0x8a8d92, c[0], TOP - 0.1, c[1], YAW);
    // its plant on the roof: boxes of fans and ducts, the stair's housing
    for (const [r, q, w, h, d, col] of [[5.0, -166.5, 3.2, 1.5, 4.5, HVAC], [9.5, -163, 4.2, 1.1, 2.6, HVAC], [11.6, -168.5, 2.0, 2.2, 2.4, 0xb4b8bd], [7.4, -160.5, 5.5, 0.6, 1.2, 0xa9adb2], [4.0, -160.2, 1.4, 0.9, 1.4, HVAC]]) {
      const q2 = W(r, q); p.box(w, h, d, col, q2[0], TOP + h / 2, q2[1], YAW);
    }
    const l = W((LOW[0] + LOW[1]) / 2, (PIT + TOWER.p0) / 2), gl = world.heightAt(l[0], l[1]);
    p.box(LOW[1] - LOW[0], ROOF_LOW - (gl - 0.3), TOWER.p0 - PIT, WHITE, l[0], (ROOF_LOW + gl - 0.3) / 2, l[1], YAW);
    p.box(LOW[1] - LOW[0] + 0.06, 0.08, TOWER.p0 - PIT + 0.06, TERRACE, l[0], ROOF_LOW + 0.04, l[1], YAW);
    // the squares: three by three on every face, one colour after the other round the tower
    const faces = [
      [W(TOWER.r0, TOWER.p1), W(TOWER.r1, TOWER.p1), PN],         // to the paddock
      [W(TOWER.r1, TOWER.p1), W(TOWER.r1, TOWER.p0), R],          // to the south east
      [W(TOWER.r1, TOWER.p0), W(TOWER.r0, TOWER.p0), mPN],        // to the pit lane (over the low block's roof)
      [W(TOWER.r0, TOWER.p0), W(TOWER.r0, TOWER.p1), mR],         // to the north west (the stairs before it)
    ];
    let col = 0;
    faces.forEach(([a, b, n], f) => {
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len], gy = g0 - 0.05;
      for (let k = 0; k < 3; k++, col++) {
        const c2 = [a[0] + u[0] * len * (k + 0.5) / 3, a[1] + u[1] * len * (k + 0.5) / 3];
        for (let row = 0; row < 3; row++) {
          const dark = (col + row) % 2 === 0;
          put(dark ? (f === 0 && row === 0 && k === 2 ? 'tD' : 'tB') : 'tW', c2, u, n, gy, row * 4.3, len / 3);
        }
        put('tT', c2, u, n, gy, 12.9, len / 3);
      }
      // (each square is its cell stretched to a third of the face: 4.0 to 4.7 m, edge to edge)
    });
    // the low block's glass to the pit lane, and its red band
    const lc = W((LOW[0] + LOW[1]) / 2, PIT);
    put('gl', lc, R, mPN, world.heightAt(...out(lc, -1.5)) - 0.05, 0.2);
    // thujas in pots at the tower's foot, to the paddock
    const leafy = leafyPlants(group, shadows);
    for (let k = 0; k < 5; k++) {
      const q = potAt(k), gy = world.heightAt(q[0], q[1]);
      p.box(0.55, 0.5, 0.55, POT, q[0], gy + 0.25, q[1], YAW);
      if (leafy.ok) leafy.thuja(q[0], gy + 0.48, q[1], 1.5, 0.32, k);
    }
    leafy.finish();
  }
  yield;

  // ---- the red stairs up to the roof terrace, along the tower's north west face, rising toward the pit lane
  {
    const rIn = TOWER.r0 - 0.12, rOut = rIn - 1.5, pa = TOWER.p1 - 2.0, pb = TOWER.p0 - 0.1;
    const foot = W((rIn + rOut) / 2, pa), g = world.heightAt(foot[0], foot[1]), top = ROOF_419.pad, rise = top - g, run = pa - pb;
    const n = Math.max(8, Math.round(rise / 0.18));
    for (let i = 0; i < n; i++) {
      const q = W((rIn + rOut) / 2, pa - (i + 0.5) * run / n);
      p.box(1.5, 0.06, run / n + 0.02, STEP, q[0], g + (i + 1) * rise / n - 0.03, q[1], YAW);
    }
    // its sides: a red stringer under each edge, the three red boards over the outer one, a hand rail along the wall
    const slope = (r, y0, t, w) => {
      const a = W(r, pa), b = W(r, pb), A = new THREE.Vector3(a[0], g + y0, a[1]), B = new THREE.Vector3(b[0], top + y0, b[1]);
      const len = A.distanceTo(B), geo = K.keep(new THREE.BoxGeometry(w, t, len));
      const m = new THREE.Matrix4().lookAt(A, B, new THREE.Vector3(0, 1, 0));
      geo.applyMatrix4(m);
      p.add(geo, RED, (A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2);
    };
    slope(rOut - 0.05, -0.2, 0.42, 0.1); slope(rIn + 0.05, -0.2, 0.42, 0.1);
    for (const [y0, y1] of BOARDS) slope(rOut - 0.05, (y0 + y1) / 2, y1 - y0, 0.06);
    slope(rIn + 0.03, 0.95, 0.06, 0.06);
    for (let i = 0; i <= 7; i++) {
      const f = i / 7, q = W(rOut - 0.04, pa - f * run), y = g + f * rise;
      p.box(0.07, 1.15, 0.07, RED, q[0], y + 0.5, q[1], YAW);
    }
    // the landing's posts down to the ground at its top end
    for (const r of [rIn, rOut]) { const q = W(r, pb + 0.3); p.box(0.12, top - g, 0.12, RED, q[0], (top + g) / 2, q[1], YAW); }
  }
  yield;

  // ---- the roof terrace's red rails and the red band under its pit lane edge
  {
    const y419 = (pp) => (pp > (PIT + PAD) / 2 ? ROOF_419.pad : ROOF_419.pit);
    // north west block: its paddock edge (open where the stairs come up), its north west end, its pit lane edge
    rail(W(B419[0] + 0.1, PAD - 0.1), W(TOWER.r0 - 1.75, PAD - 0.1), ROOF_419.pad);
    rail(W(B419[0] + 0.1, PIT + 0.1), W(B419[0] + 0.1, PAD - 0.1), (ROOF_419.pad + ROOF_419.pit) / 2);
    rail(W(B419[0] + 0.1, PIT + 0.1), W(LOW[0], PIT + 0.1), y419(PIT));
    // the tower's low block and the south east row up to the two storey block, both edges
    rail(W(LOW[0], PIT + 0.1), W(TWO0 - 0.1, PIT + 0.1), ROOF_LOW + 0.05);
    rail(W(SE0, PAD - 0.1), W(TWO0 - 0.1, PAD - 0.1), ROOF_LOW - 0.12);
    // the red band
    const a = W(B419[0], PIT - 0.06), b = W(TWO0, PIT - 0.06);
    bar(a, b, [0, 0], 0, ROOF_LOW - 0.55, ROOF_LOW - 0.02, 0.08, RED);
  }
  yield;

  // ---- the south east row: its 21 garages, numbered from its far end; the two storey block's upper windows
  {
    const bay = (SE1 - SE0) / 21;
    for (let k = 0; k < 21; k++) {
      const r = SE0 + bay * (k + 0.5), num = 21 - k;
      // to the paddock: the door, the window beside it, the air conditioner over that, the number by the door
      const cp = W(r - 1.2, PAD), gp = gAt(cp, PN) - 0.03;
      put('pd', cp, R, PN, gp);
      put('pw', W(r + 0.6, PAD), R, PN, gp, 1.0);
      put('n' + num, W(r - 0.25, PAD), R, PN, gp, 2.45);
      const ac = W(r + 1.4, PAD + 0.2);
      p.box(0.85, 0.6, 0.32, 0xd8dadc, ac[0], gp + 2.95, ac[1], YAW);
      // to the pit lane: the wide sectional door
      const cl = W(r, PIT);
      if (!PIT_OPEN.se[num]) put('gd', cl, R, mPN, gAt(cl, mPN) - 0.03);
      const sg = SE_SIGNS[num];
      if (sg) { const c = W(r + sg[1], PIT); sign(sg[0], 'se', c, R, mPN, gAt(cl, mPN) - 0.03); }
      if ((k & 3) === 3 && jobs.late()) yield;
    }
    for (let r = TWO0 + 1.5; r < TWO1 - 1; r += 2.6) {
      for (const [pp, n] of [[PAD, PN], [PIT, mPN]]) { const c = W(r, pp); put('uw', c, R, n, gAt(c, n) - 0.03, 5.6); }
    }
  }
  yield;

  // ---- the north west low block: garages 22 (standing open) and 23 to the paddock, two doors to the lane
  {
    const c22 = W(-3.4, PAD), g22 = gAt(c22, PN) - 0.03;
    put('go', c22, R, PN, g22); put('n22', W(-1.4, PAD), R, PN, g22, 3.35);
    const c23 = W(-11.6, PAD), g23 = gAt(c23, PN) - 0.03;
    put('gw', c23, R, PN, g23); put('n23', W(-9.1, PAD), R, PN, g23, 3.35);
    const ac = W(-6.6, PAD + 0.2);
    p.box(0.9, 0.62, 0.34, 0xd8dadc, ac[0], g22 + 1.7, ac[1], YAW);
    for (const r of [-13.0, -3.4]) { const c = W(r, PIT); put('gd', c, R, mPN, gAt(c, mPN) - 0.03); }
  }
  // ---- the north west row along the bend: a garage on each stretch of its paddock face (two on the long ones),
  // numbered on from 24 by the tower's side; a sectional door on each stretch to the pit lane
  {
    let num = 24;
    for (const s of stretches(NW_PAD, PN).reverse()) {
      const k = s.len > 13 ? 2 : 1;
      for (let j = k - 1; j >= 0; j--) {
        const f = (j + 0.5) / k, c = [s.a[0] + s.u[0] * s.len * f, s.a[1] + s.u[1] * s.len * f], gy = gAt(c, s.n) - 0.03;
        const at = (d) => [c[0] + s.u[0] * d, c[1] + s.u[1] * d];
        put('pd', at(1.0), s.u, s.n, gy); put('pw', at(-0.8), s.u, s.n, gy, 1.0); put('n' + num++, at(0.15), s.u, s.n, gy, 2.45);
        const q = at(-1.9);
        p.box(0.85, 0.6, 0.32, 0xd8dadc, q[0] + s.n[0] * 0.2, gy + 2.95, q[1] + s.n[1] * 0.2, Math.atan2(-s.u[1], s.u[0]));
      }
    }
    let door = 0;
    for (const s of stretches(NW_PIT, mPN).reverse()) {
      if (s.len < 4.5) continue;
      const c = [s.a[0] + s.u[0] * s.len / 2, s.a[1] + s.u[1] * s.len / 2], gy = gAt(c, s.n) - 0.03;
      if (!PIT_OPEN.nw[++door]) put(s.len < 5.8 ? 'gw' : 'gd', c, s.u, s.n, gy);
      const sg = NW_SIGNS[door];
      if (sg) sign(sg[0], 'nw', [c[0] + s.u[0] * sg[1], c[1] + s.u[1] * sg[1]], s.u, s.n, gy);
    }
  }
  yield;

  // ---- along the paddock: lamp posts by the south east row, a row of plain white flags by the north west block
  {
    for (let k = 2; k <= 20; k += 2) {
      const q = lampAt(k), g = world.heightAt(q[0], q[1]), arm = out(q, -0.6);
      p.box(0.16, 9.0, 0.16, POLE, q[0], g + 4.5, q[1], YAW);
      p.box(0.12, 0.1, 1.3, POLE, (q[0] + arm[0]) / 2, g + 8.9, (q[1] + arm[1]) / 2, YAW);
      p.box(0.36, 0.14, 0.6, 0x5a5e66, arm[0], g + 8.8, arm[1], YAW);
    }
    for (let k = 0; k < 6; k++) {
      const q = flagAt(k), g = world.heightAt(q[0], q[1]), fl = [q[0] + R[0] * 0.38, q[1] + R[1] * 0.38];
      p.box(0.05, 6.2, 0.05, POLE, q[0], g + 3.1, q[1], YAW);
      p.box(0.7, 3.4, 0.02, FLAG, fl[0], g + 4.2, fl[1], YAW);
    }
  }
  yield* K.finish();
}

export function createAudruPits(scene, world, { shadows = true, shine = false } = {}) {
  let built = false;
  if (PRN_PREVIEW) askPage('pits');
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - AT[0], car.z - AT[1]) > NEAR || !world.ready(...AT)) return;
      built = true;
      const group = farPlace(still(new THREE.Group()));
      group.name = 'audru pits';
      scene.add(group);
      jobs.add(function* () { yield* build(world, group, shadows, shine); }, 'audru pits');
    },
  };
}
