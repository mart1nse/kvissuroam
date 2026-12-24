// Rävala puiestee in Tallinn (Martin, 1 Dec 2026: the kaardista area_viru map, the pink stretch along Rävala, and his
// Street View shots of August 2024). Batch 2 of that area, after the Estonia theatre's square (estoniapst.js). The
// houses keep the map's blocks (their roofs are there to land on) and their walls are painted through skinHouses
// when the car comes near (queued, a wall a step):
//   - Radisson Collection, Rävala pst 3 (LOD2 base 506): the tower white with dark bands of windows on its south and
//     west and the south end of its east side, blue glass on the rest, RADISSON COLLECTION at the top; the podium's
//     dark glass;
//   - Rävala pst 5 (base 645): teal glass between grey columns, the shops on the ground floor (PERE OPTIKA);
//   - Rävala pst 4, Hüpoteekpank (base 447): grey panels with square windows, the white bay at its west end with the
//     bank's name at the top and the casino and Telia boards;
//   - Ants Laikmaa 15 behind it (base 561): blue glass;
//   - SEB's head office, Tornimäe 2 (base 269): pale blue glass with white floor lines, the glass crown with its white
//     V and SEB on it, the flags by the door;
//   - Maakri torn (base 456): blue glass tower over a darker glass podium, dark stone at the foot;
//   - the red brick house at Maakri 19 (base 405): limestone ground floor, arched windows in red brick;
//   - the Tornimäe towers (base 453): dark blue glass with light floor lines;
//   - on the street: the white advertising columns on the median, the half-ball bollards at the Kivisilla corner, the
//     raised beds with clipped hedges in front of Rävala pst 5.
// Painted pictures are pages of the shared skin atlas (1024 px, half on the extra low setup) at 7 px a metre on the
// big fronts (glass needs no more); everything else is one mesh of boxes. Built through the work queue when the car is
// within 520 m. Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { Parts } from '../../race/landmarks.js';
import { skinHouses } from '../houseskin.js';
import { plainColours } from './culture.js';
import { remastered } from './remaster.js';
import * as plant from '../plantings.js';

const S76 = { sec: '-7_6', x0: -5280, z0: 3040 };
const CENTRE = [-4920, 3330];

// ---------------------------------------------------------------- painting helpers (x along the wall from the end on
// the viewer's left, y up from the wall's ground)
const along = (W, nx, nz) => W.nx * nx + W.nz * nz;
const hash = (x, z, k = 0) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return s - Math.floor(s); };
// a curtain wall: the sky in the upper panes, darker below, a pane here and there a shade off, mullions every `bay`
// metres and a floor line every `row`
function curtain(P, W, x0, y0, x1, y1, { bay = 1.5, row = 3.6, frame = '#5b646d', glass = ['#9db4c6', '#43566a'], line = null, odd = 0.18 } = {}) {
  if (x1 - x0 < 0.2 || y1 - y0 < 0.2) return;
  P.grad(x0, y0, x1, y1, glass[0], glass[1]);
  const seed = Math.abs(W.mid[0] * 3 + W.mid[1]);
  if (odd) for (let y = y0; y < y1 - 0.5; y += row) for (let x = x0; x < x1 - 0.5; x += bay) {
    const h = hash(x + seed, y);
    if (h < odd) P.r(x, y, Math.min(x1, x + bay), Math.min(y1, y + row), h < odd / 2 ? 'rgba(20,30,45,0.28)' : 'rgba(235,244,255,0.22)');
  }
  for (let x = x0; x <= x1 + 0.01; x += bay) P.r(x - 0.05, y0, x + 0.05, y1, frame);
  for (let y = y0; y <= y1 + 0.01; y += row) P.r(x0, y - 0.07, x1, y + 0.07, line || frame);
}
const board = (P, x0, x1, y0, y1, bg, ink, word, size = null, font) => { P.r(x0, y0, x1, y1, bg); if (word) P.text(word, (x0 + x1) / 2, (y0 + y1) / 2, size || (y1 - y0) * 0.62, ink, font); };
// a shop floor: dark glass in frames, the doors a little darker
function shopFloor(P, L, h = 4.2, frame = '#3b4046') {
  P.r(0, P.y0, L, h, frame);
  curtain(P, { mid: [L, h] }, 0.3, 0.15, L - 0.3, h - 0.5, { bay: 2.4, row: h, frame, glass: ['#7d8d9a', '#28313a'], odd: 0 });
}

// ---------------------------------------------------------------- Radisson Collection, Rävala pst 3
const BLUE = ['#86b4dc', '#244a74'];
function radissonWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  if (top < 36) {                                             // the podium: dark glass in bands, a grey parapet
    curtain(P, W, 0, P.y0, L, top, { bay: 1.6, row: 3.6, frame: '#2e3338', glass: ['#6b7d8c', '#1f272f'], line: '#4b5157' });
    P.r(0, top - 0.9, L, top, '#8d9196');
    if (W.foot < 1.6) shopFloor(P, L, 4.4);
    return;
  }
  // the tower: white with dark window bands on its south and west, and on the south end of its east side
  let white = [0, 0];
  if (W.nx < -0.5 || W.nz > 0.5) white = [0, L];
  else if (W.nx > 0.5) white = [0, L * 0.42];
  const y0 = Math.max(P.y0, W.foot);
  curtain(P, W, 0, y0, L, top, { bay: 1.5, row: 3.4, frame: '#4c6178', glass: BLUE });
  if (white[1] > 0) {
    P.r(white[0], y0, white[1], top, '#eef0ef');
    for (let y = Math.ceil(y0 / 3.4) * 3.4 + 1.2; y < top - 2; y += 3.4) {
      P.grad(white[0] + 0.4, y, white[1] - 0.4, y + 1.35, '#5f7d99', '#253445');
      for (let x = white[0] + 0.4; x < white[1] - 0.3; x += 1.5) P.r(x - 0.04, y, x + 0.04, y + 1.35, '#d9dcdc');
    }
    P.weather(white[0], y0, white[1], top, 0.06, Math.round(W.mid[0]));
  }
  P.r(0, top - 0.6, L, top, '#d4d8da');
  // the name at the top of the glass, on the sides to Rävala and to the east
  if ((W.nz < -0.5 || W.nx > 0.5) && L > 18 && top > 70) {
    const m = white[1] > 0 ? (white[1] + L) / 2 : L / 2, w = Math.min(16, (L - white[1]) * 0.9);
    board(P, m - w / 2, m + w / 2, top - 5.2, top - 1.6, '#f4f4f2', '#2c2c30', null);
    P.text('RADISSON', m, top - 2.85, 1.7, '#2c2c30', '700 %px Arial, sans-serif');
    P.text('COLLECTION', m, top - 4.35, 0.85, '#2c2c30', '600 %px Arial, sans-serif');
  }
  if (W.foot < 1.6) shopFloor(P, L, 4.4);
}

// ---------------------------------------------------------------- Rävala pst 5: teal glass between grey columns
function ravala5Wall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = Math.max(P.y0, W.foot);
  P.r(0, y0, L, top, '#8e959a');
  const n = Math.max(1, Math.round(L / 6)), dx = L / n;
  for (let k = 0; k < n; k++) curtain(P, W, k * dx + 0.7, Math.max(y0, 4.6), (k + 1) * dx - 0.7, top - 1.2, { bay: dx / 3 - 0.47, row: 3.3, frame: '#3f4549', glass: ['#9fd0cf', '#2b5759'] });
  P.r(0, top - 1.2, L, top, '#a7adb1');
  if (W.foot < 1.6) {
    shopFloor(P, L, 4.4, '#45494d');
    if (along(W, 0, -1) > 0.9 && L > 40) {                    // the shops to Rävala
      board(P, 4, 15, 3.3, 4.3, '#f4f2f6', '#5a3f8c', 'PERE OPTIKA', 0.62);
      board(P, 22, 30, 3.3, 4.3, '#2c2f33', '#f1f1f1', 'APTEEK', 0.6);
    }
  }
}

// ---------------------------------------------------------------- Rävala pst 4 (Hüpoteekpank) and Ants Laikmaa 15
function greyGrid(P, W, x0, x1, y0, top) {
  P.r(x0, y0, x1, top, '#c3c6c4');
  P.weather(x0, y0, x1, top, 0.08, Math.round(W.mid[1]));
  const n = Math.max(1, Math.round((x1 - x0) / 3.1)), dx = (x1 - x0) / n;
  for (let y = Math.max(y0, 4.4) + 0.9; y < top - 2; y += 3.3) {
    P.r(x0, y - 0.95, x1, y - 0.9, '#aeb1b0');
    for (let k = 0; k < n; k++) { const x = x0 + (k + 0.5) * dx; P.win(x - 0.8, y, x + 0.8, y + 1.6, { frame: '#3c4146', glass: '#36414c', bars: 1, fw: 0.06, sill: 0.04 }); }
  }
  P.r(x0, top - 0.7, x1, top, '#9fa3a3');
}
function hypoWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = Math.max(P.y0, W.foot);
  const bay = along(W, -0.39, 0.92) > 0.95 && L > 20 && top > 24 ? 10 : 0;   // the white bay at the west end of the front to Rävala
  greyGrid(P, W, bay, L, y0, top);
  if (bay) {
    P.r(0, y0, bay, top, '#f3f3f1');
    P.grad(bay / 2 - 0.9, 4.6, bay / 2 + 0.9, top - 4.5, '#6f8aa4', '#1f2a36');
    for (let y = 4.6; y < top - 4.5; y += 3.3) P.r(bay / 2 - 0.9, y - 0.05, bay / 2 + 0.9, y + 0.05, '#c9cdd0');
    P.text('Hüpoteekpank', bay / 2, top - 2.2, 1.15, '#2a3550', '700 %px Arial, sans-serif');
    board(P, 1.0, bay / 2 - 1.3, top - 9.5, top - 7.6, '#ffffff', '#c8202a', 'FENIX', 1.1);
    board(P, 1.0, bay / 2 - 1.3, top - 12.5, top - 10.6, '#c8202a', '#ffffff', 'GRAND X', 0.8);
    board(P, bay / 2 + 1.2, bay - 0.8, 8.0, top - 9, '#6a2c91', '#ffffff', null);
    P.text('Telia', (bay / 2 + 1.2 + bay - 0.8) / 2, top - 11, 0.9, '#ffffff');
  }
  if (W.foot < 1.6) shopFloor(P, L, 4.4, '#3d4247');
}
function laikmaaWall(P, W) {
  const top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  curtain(P, W, 0, Math.max(P.y0, W.foot), W.len, top, { bay: 1.5, row: 3.5, frame: '#3f4d5c', glass: ['#9cc1e0', '#2d4a6a'] });
  P.r(0, top - 0.5, W.len, top, '#c6cacd');
  if (W.foot < 1.6) shopFloor(P, W.len, 4.4);
}

// ---------------------------------------------------------------- SEB, Tornimäe 2
function sebWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = Math.max(P.y0, W.foot), crown = top > 60 ? top - 14 : top;
  curtain(P, W, 0, y0, L, crown, { bay: 1.5, row: 3.6, frame: '#7c97b4', glass: ['#b6d3ee', '#3f6c9c'], line: '#eef3f8' });
  if (crown < top) {                                          // the glass crown with its white V
    curtain(P, W, 0, crown, L, top, { bay: 1.5, row: 3.6, frame: '#a9bed2', glass: ['#dbe8f4', '#8fb1d2'], odd: 0 });
    if (L > 14) { P.poly([[L * 0.18, top], [L / 2, crown + 1.5], [L * 0.82, top]], '#f2f5f7'); P.poly([[L * 0.3, top], [L / 2, crown + 5], [L * 0.7, top]], '#cfe0f0'); }
    if (L > 30) P.text('SEB', L / 2, crown - 3.2, 3.4, '#f7f9fa', '900 %px Arial, sans-serif');
  }
  if (W.foot < 1.6) { P.r(0, P.y0, L, 0.8, '#3b3f44'); curtain(P, W, 0, 0.8, L, 7.2, { bay: 2.2, row: 6.4, frame: '#3c4a58', glass: ['#8aa6bf', '#2a3a4b'], odd: 0 }); }
}

// ---------------------------------------------------------------- Maakri torn and the Tornimäe towers
function maakriWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = Math.max(P.y0, W.foot);
  if (top > 45) curtain(P, W, 0, y0, L, top, { bay: 1.35, row: 3.5, frame: '#3b5f8a', glass: ['#8fbbe6', '#1f4677'] });
  else curtain(P, W, 0, y0, L, top, { bay: 1.8, row: 3.8, frame: '#2d3d4c', glass: ['#7f9db2', '#22313f'], line: '#54646f' });
  P.r(0, top - 0.5, L, top, '#b9c0c6');
  if (W.foot < 1.6) { P.r(0, P.y0, L, 4.4, '#34312f'); curtain(P, W, 0.6, 0.3, L - 0.6, 3.9, { bay: 3, row: 3.6, frame: '#26282a', glass: ['#7c8b96', '#262e35'], odd: 0 }); }
}
function tornimaeWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = Math.max(P.y0, W.foot);
  curtain(P, W, 0, y0, L, top, { bay: 1.5, row: 3.4, frame: '#26405f', glass: ['#7aa6d6', '#142d4f'], line: '#a8bcd0' });
  P.r(0, top - 0.6, L, top, '#c2c8ce');
  if (W.foot < 1.6) shopFloor(P, L, 4.8, '#2b3036');
}

// ---------------------------------------------------------------- the red brick house, Maakri 19
function brickWall(P, W) {
  const L = W.len, top = P.y1;
  if (W.foot > 1.6) { P.brick(0, P.y0, L, top, [146, 64, 46], Math.round(W.mid[0])); return; }
  const eav = Math.min(W.eaves, top);
  P.rubble(0, P.y0, L, 3.8, Math.round(W.mid[1]));
  P.r(0, 3.8, L, 4.1, '#d8d0c0');
  P.brick(0, 4.1, L, top, [146, 64, 46], Math.round(W.mid[0]));
  const n = Math.max(1, Math.round((L - 1.5) / 3)), dx = L / n;
  for (let k = 0; k < n; k++) {
    const x = (k + 0.5) * dx;
    if (k === Math.floor(n / 2) && L > 12) P.door(x - 0.8, x + 0.8, 2.7, '#4b3326', { frame: '#e8e1d2', light: 0.4 });
    else P.win(x - 0.65, 1.0, x + 0.65, 2.9, { frame: '#efe9dc', glass: '#46525f', bars: 1, sill: 0.08 });
    for (const s of [5.0, 8.4, 11.8]) {
      if (s + 2.2 > eav - 0.4 || W.topAt(x) < s + 2.5) continue;
      P.arc(x, s + 1.9, 0.82, '#c98a67', Math.PI, 0);
      P.win(x - 0.62, s, x + 0.62, s + 1.9, { frame: '#efe9dc', glass: '#46525f', bars: 1, rails: 1, sill: 0.1 });
      P.arc(x, s + 1.9, 0.62, '#46525f', Math.PI, 0);
    }
  }
  if (eav > 6) P.r(0, eav - 0.45, L, eav, '#d8d0c0');
}

// ---------------------------------------------------------------- the houses
const PLAIN = { kind: 'smooth', wall: [190, 196, 202], trim: '#eef0f0', corners: false, eaves: 0.15, floors: [], attic: null, plinth: { h: 0.4, type: 'plaster', col: '#6f7378' } };
// (every wall of a house through one painter; walls under 5 m long, less than 3 m high or standing on a roof under
// 3 m are left in the map's colour: they are a lot of small pictures for nothing)
let groundAt = () => -1e9;
const small = (W) => W.len < 5 || W.yhi - W.ylo < 3 || W.ylo - groundAt(W.mid[0] + W.nx * 0.6, W.mid[1] + W.nz * 0.6) > 2.5 && W.yhi - W.ylo < 6;
const ALL = (only) => ({ near: [0, 0], within: 1e9, only, skip: small });
const HOUSES = [
  { name: 'Radisson Collection', glass: true, ...S76, base: 506, at: [-4975, 3352], r: 60, spec: PLAIN, walls: [ALL(radissonWall)] },
  { name: 'Rävala pst 5', glass: true, ...S76, base: 645, at: [-5044, 3355], r: 50, spec: PLAIN, walls: [ALL(ravala5Wall)] },
  { name: 'Rävala pst 4', glass: true, ...S76, base: 447, at: [-4922, 3272], r: 32, spec: PLAIN, walls: [ALL(hypoWall)] },
  { name: 'Ants Laikmaa 15', glass: true, ...S76, base: 561, at: [-4964, 3256], r: 40, spec: PLAIN, walls: [ALL(laikmaaWall)] },
  { name: 'SEB, Tornimäe 2', glass: true, ...S76, base: 269, at: [-4840, 3296], r: 45, spec: PLAIN, walls: [ALL(sebWall)] },
  { name: 'Maakri torn', glass: true, ...S76, base: 456, at: [-4869, 3375], r: 55, spec: PLAIN, walls: [ALL(maakriWall)] },
  { name: 'Maakri 19', ...S76, base: 405, at: [-4899, 3388], r: 35, spec: { ...PLAIN, wall: [146, 64, 46] }, walls: [ALL(brickWall)] },
  { name: 'Tornimäe towers', glass: true, ...S76, base: 453, at: [-4804, 3416], r: 60, spec: PLAIN, walls: [ALL(tornimaeWall)] },
].filter((H) => !(remastered('citytowers') && [506, 269, 456, 453].includes(H.base)));       // (those four are Blender's in the remaster)
// the colours the map's own walls and roofs take (seen where the painted walls do not reach: roofs, parapets)
const COLOURS = [
  { base: 506, pts: [[-4975, 3352], [-5000, 3360], [-4950, 3340], [-4960, 3370]], wall: 0xe8ebec, roof: 0x8f9499 },
  { base: 645, pts: [[-5044, 3355], [-5070, 3340], [-5015, 3360]], wall: 0x8e959a, roof: 0x8b8f93 },
  { base: 447, pts: [[-4922, 3272], [-4935, 3265], [-4910, 3280]], wall: 0xc3c6c4, roof: 0x8b8f93 },
  { base: 561, pts: [[-4964, 3256], [-4980, 3240], [-4950, 3270]], wall: 0x6f95b8, roof: 0x8b8f93 },
  { base: 269, pts: [[-4840, 3296], [-4855, 3285], [-4825, 3310]], wall: 0x8fb3d6, roof: 0xd9e2ea },
  { base: 456, pts: [[-4869, 3375], [-4890, 3360], [-4845, 3390]], wall: 0x4f7aa6, roof: 0x8b8f93 },
  { base: 405, pts: [[-4899, 3388], [-4910, 3372], [-4888, 3405]], wall: 0x92402e, roof: 0x5d5f63 },
  { base: 453, pts: [[-4804, 3416], [-4825, 3430], [-4785, 3400]], wall: 0x3e638c, roof: 0x8b8f93 },
];

export function ravalaWalls(walls) {
  for (const C of COLOURS) plainColours(walls, S76.sec, S76.x0, S76.z0, C.pts.map(([x, z]) => ({ base: C.base, x, z, wall: C.wall, roof: C.roof, reach: 60 })));
}

// on the median between Rävala's two carriageways (x, z of its middle line, measured on the map's roads): the white
// advertising columns of the shots
const COLUMNS = [[-5075, 3301.6], [-5045, 3299.3], [-4960, 3300.9], [-4940, 3304.9]];
// the half balls of concrete along the south kerb east of Kivisilla (0.9 m in from the kerb, short of Väike-Pääsukese)
const BALLS = [];
for (let k = 0; k < 5; k++) { const x = -4908 + k * 5; BALLS.push([x, 3321.4 + (x + 4908) * 0.32 + 4.3 + 0.9]); }
// the raised beds in front of Rävala pst 5, 4.5 m out from its wall to Rävala, with clipped hedges in them
const BEDS = [];
for (const x of [-5068, -5056, -5032, -5020]) BEDS.push([x, 3331 - (x + 5046) * 0.09 - 4.5]);
if (TALLINN) for (const [x, z] of BEDS) plant.hedge([[x - 3.6, z + 0.32], [x + 3.6, z - 0.32]], 1.5, 1.2);
// SEB's flags, out in front of its side to Rävala
const FLAGS = [[-4858.9, 3309.0, 0x60cd3c], [-4856.2, 3310.2, 0x2a6fc4], [-4853.4, 3311.4, 0x1d3f9a]];

export function createRavala(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  groundAt = (x, z) => world.heightAt(x, z);
  let built = false;
  const houses = HOUSES.map((H) => ({ name: H.name, sec: H.sec, base: H.base, at: H.at, r: H.r, spec: H.spec, walls: H.walls, glass: H.glass }));   // (glass: its walls mirror as glass, houseskin.js)

  function* build() {
    skinHouses(world, group, houses, { ppm: 7, far: 4, shadows, label: 'ravala', faces: (W) => W.len > 12 });
    yield;
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    // the advertising columns: white, a dark band at the foot and a cap
    const col = keep(new THREE.CylinderGeometry(0.62, 0.62, 3.2, 14)), cap = keep(new THREE.CylinderGeometry(0.66, 0.66, 0.18, 14));
    for (const [x, z] of COLUMNS) {
      const y = world.heightAt(x, z);
      p.add(col, 0xf2f2f0, x, y + 1.6, z);
      p.add(cap, 0x9a9da2, x, y + 3.29, z);
      p.add(cap, 0x3d4045, x, y + 0.09, z);
      solids.push({ x, z, yaw: 0, hx: 0.62, hz: 0.62 });
    }
    if (jobs.late()) yield;
    // the half balls
    const ball = keep(new THREE.SphereGeometry(0.42, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2));
    for (const [x, z] of BALLS) { p.add(ball, 0xb8b4ad, x, world.heightAt(x, z) - 0.02, z); solids.push({ x, z, yaw: 0, hx: 0.4, hz: 0.4 }); }
    // the raised beds: concrete sides 0.8 m high round the hedge
    for (const [x, z] of BEDS) {
      const y = world.heightAt(x, z), yaw = 0.09;   // (along the wall: x one way, z back 0.09 a metre)
      p.box(8.0, 0.8, 1.9, 0xa9a7a2, x, y + 0.4, z, yaw);
      p.box(7.6, 0.06, 1.5, 0x5a4a3c, x, y + 0.79, z, yaw);
      solids.push({ x, z, yaw, hx: 4.0, hz: 0.95 });
    }
    if (jobs.late()) yield;
    // SEB's flags: white poles, the flags hanging out to the east
    for (const [x, z, c] of FLAGS) {
      const y = world.heightAt(x, z);
      p.box(0.12, 9.0, 0.12, 0xeceeef, x, y + 4.5, z, 0);
      p.box(1.9, 1.2, 0.04, c, x + 0.98, y + 7.9, z, -0.4);
      solids.push({ x, z, yaw: 0, hx: 0.1, hz: 0.1 });
    }
    yield 'frame';
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    yield* world.addSolidsSteps(solids);
  }

  return {
    info: () => ({ built, houses: HOUSES.length }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 520) return;
      if (!HOUSES.every((H) => world.ready(H.at[0], H.at[1]))) return;
      built = true;
      jobs.add(build, 'ravala');
    },
  };
}
