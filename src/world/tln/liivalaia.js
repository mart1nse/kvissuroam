// Liivalaia in Tallinn, from Stockmann down to the Olümpia (Martin, 1 Dec 2026: the kaardista area_viru map, the pink
// stretch along Liivalaia, and his Street View shots of August 2024). Batch 4 of that area, after the Estonia theatre's
// square (estoniapst.js), Rävala (ravala.js) and Tartu mnt (kanga.js). The houses keep the map's blocks and their walls
// are painted through skinHouses when the car comes near (queued, a wall a step):
//   - Luminor, Liivalaia 45 (LOD2 base 642): blue glass, the bank's name at the top;
//   - the three wooden houses at Liivalaia 39, 41 and 43 (bases 1063, 1086, 1033): pale yellow boards, white windows in
//     two rows, the doors;
//   - Arter, Liivalaia 34 (base 1268): dark smoked glass;
//   - Radisson Blu Hotel Olümpia, Liivalaia 33 (base 1004): beige piers with rows of windows, a glass stripe up the
//     middle, the name at the top;
//   - Liivalaia 40 (base 695): brown-grey render with rows of windows;
//   - Liivalaia 42 (base 680): grey with ribbon windows;
//   - the wooden Kaasani church (base 1172) in its colours.
// Built through the work queue when the car is within 520 m. Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { skinHouses } from '../houseskin.js';
import { plainColours } from './culture.js';
import { remastered } from './remaster.js';
import { classic } from './estoniapst.js';

const S76 = { sec: '-7_6', x0: -5280, z0: 3040 }, S77 = { sec: '-7_7', x0: -5280, z0: 3680 };
const CENTRE = [-4880, 3680];

const hash = (x, z, k = 0) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return s - Math.floor(s); };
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
const skipRoof = (W, P) => W.foot > 1.6 && P.y1 - W.foot < 3;

// ---------------------------------------------------------------- Luminor
function luminorWall(P, W) {
  if (skipRoof(W, P)) return;
  const L = W.len, top = P.y1, y0 = Math.max(P.y0, W.foot);
  curtain(P, W, 0, y0, L, top, { bay: 1.4, row: 3.7, frame: '#2f5b8a', glass: ['#8cc0ea', '#173f6f'], line: '#a7c6e2' });
  P.r(0, top - 0.6, L, top, '#c9d3dc');
  if (L > 25 && top > 40) P.text('Luminor', L / 2, top - 3, 2.2, '#f4f6f8', '700 %px Arial, sans-serif');
  if (W.foot < 1.6) curtain(P, W, 0, 0.2, L, 4.6, { bay: 2.4, row: 4.4, frame: '#25303b', glass: ['#8fa2b2', '#25303b'], odd: 0 });
}

// ---------------------------------------------------------------- the wooden houses
function woodWall(P, W) {
  const L = W.len, top = P.y1;
  if (skipRoof(W, P)) return;
  P.boards(0, P.y0, L, top, [226, 212, 168], 0.16, false);
  P.weather(0, P.y0, L, top, 0.18, Math.round(W.mid[0]));
  P.r(0, P.y0, L, 0.7, '#8f877a');
  P.r(0, 0.7, L, 0.85, '#f1ece0');
  if (W.foot > 1.6) return;
  const eav = Math.min(W.eaves, top), n = Math.max(1, Math.round((L - 1) / 2.6)), dx = L / n;
  for (let k = 0; k < n; k++) {
    const x = (k + 0.5) * dx;
    if (k === Math.floor(n / 2) && L > 9) P.door(x - 0.55, x + 0.55, 2.3, k % 2 ? '#7a3b2e' : '#8a3f30', { frame: '#f1ece0', light: 0.3 });
    else P.win(x - 0.55, 1.2, x + 0.55, 2.7, { frame: '#f6f3ec', glass: '#4c5867', bars: 1, rails: 1, surround: 0.12, sc: '#f6f3ec', sill: 0.08 });
    if (4.0 + 1.4 < eav - 0.3 && W.topAt(x) > 5.8) P.win(x - 0.52, 4.0, x + 0.52, 5.4, { frame: '#f6f3ec', glass: '#4c5867', bars: 1, rails: 1, surround: 0.12, sc: '#f6f3ec', sill: 0.08 });
  }
  P.r(0, eav - 0.25, L, eav, '#f1ece0');
}

// ---------------------------------------------------------------- Arter
function arterWall(P, W) {
  if (skipRoof(W, P)) return;
  const L = W.len, top = P.y1, y0 = Math.max(P.y0, W.foot);
  curtain(P, W, 0, y0, L, top, { bay: 1.6, row: 3.6, frame: '#16191d', glass: ['#5c6773', '#14171b'], line: '#2a2f35', odd: 0.12 });
  for (let k = 0; k < L / 9; k++) { const x = k * 9 + (hash(W.mid[0], k) * 4); P.poly([[x, y0], [x + 2.2, y0], [x + 10, top], [x + 7.8, top]], 'rgba(150,170,190,0.12)'); }
  P.r(0, top - 0.5, L, top, '#3a3f45');
}

// ---------------------------------------------------------------- the Olümpia
function olympiaWall(P, W) {
  if (skipRoof(W, P)) return;
  const L = W.len, top = P.y1, y0 = Math.max(P.y0, W.foot);
  P.r(0, y0, L, top, '#cfc2a6');
  P.weather(0, y0, L, top, 0.08, Math.round(W.mid[1]));
  const stripe = L > 30 ? [L / 2 - 4, L / 2 + 4] : null;
  const n = Math.max(1, Math.round(L / 2.1)), dx = L / n;
  for (let y = Math.max(y0, 0) + 5.2; y < top - 2.5; y += 3.05) {
    for (let k = 0; k < n; k++) {
      const x = (k + 0.5) * dx;
      if (stripe && x > stripe[0] - 0.5 && x < stripe[1] + 0.5) continue;
      P.r(x - dx / 2 + 0.3, y, x + dx / 2 - 0.3, y + 1.55, '#3e4a57');
      P.r(x - 0.03, y, x + 0.03, y + 1.55, '#b9ae96');
    }
  }
  if (stripe) curtain(P, W, stripe[0], Math.max(y0, 4.8), stripe[1], top - 2, { bay: 1.3, row: 3.05, frame: '#304860', glass: ['#9cc0de', '#244266'] });
  P.r(0, top - 1.6, L, top, '#bcae92');
  if (stripe && top > 60) P.text('Radisson Blu Olümpia', L / 2, top - 0.8, 1.0, '#2a3f78', '700 %px Arial, sans-serif');
  if (W.foot < 1.6) curtain(P, W, 0, 0.2, L, 4.6, { bay: 2.6, row: 4.4, frame: '#3a3d40', glass: ['#9aa8b3', '#2b333b'], odd: 0 });
}

// ---------------------------------------------------------------- Liivalaia 40 and 42
const L40 = { wall: '#9e9286', trim: '#c9c0b4', frame: '#ecebe6', glass: '#46505c', weather: 0.16, pitch: 3.1, plinth: 0.8, plinthCol: '#6a645d', surround: 0,
  storeys: [{ sill: 1.0, h: 2.3, w: 2.0, door: 5, doorCol: '#5a4a3c' }, ...[4.3, 7.3, 10.3, 13.3, 16.3, 19.3, 22.3, 25.3].map((s) => ({ sill: s, h: 1.7, w: 1.4 }))] };
function ribbonWall(P, W) {
  if (skipRoof(W, P)) return;
  const L = W.len, top = P.y1, y0 = Math.max(P.y0, W.foot);
  P.r(0, y0, L, top, '#a9adb0');
  for (let y = Math.max(y0, 0) + 4.6; y < top - 1.6; y += 3.3) {
    P.r(0.4, y, L - 0.4, y + 1.6, '#39424c');
    P.grad(0.5, y + 0.08, L - 0.5, y + 1.52, '#7d92a4', '#2d3741');
    for (let x = 0.4; x < L - 0.3; x += 1.5) P.r(x - 0.04, y, x + 0.04, y + 1.6, '#d6d9da');
  }
  if (W.foot < 1.6) curtain(P, W, 0, 0.2, L, 3.9, { bay: 2.4, row: 3.7, frame: '#33373b', glass: ['#9aa6ae', '#2f383f'], odd: 0 });
}

// ---------------------------------------------------------------- the houses
const PLAIN = { kind: 'smooth', wall: [205, 200, 190], trim: '#eeeae2', corners: false, eaves: 0.15, floors: [], attic: null, plinth: { h: 0.5, type: 'plaster', col: '#8f8a80' } };
let groundAt = () => -1e9;
const small = (W) => W.len < 5 || W.yhi - W.ylo < 3 || W.ylo - groundAt(W.mid[0] + W.nx * 0.6, W.mid[1] + W.nz * 0.6) > 2.5 && W.yhi - W.ylo < 6;
const ALL = (only) => ({ near: [0, 0], within: 1e9, only, skip: small });
const HOUSES = [
  { name: 'Luminor, Liivalaia 45', glass: true, ...S76, base: 642, at: [-4850, 3593], r: 30, spec: PLAIN, walls: [ALL(luminorWall)] },
  { name: 'Liivalaia 39', ...S76, base: 1063, at: [-4902, 3668], r: 15, spec: PLAIN, walls: [ALL(woodWall)] },
  { name: 'Liivalaia 41', ...S76, base: 1086, at: [-4888, 3655], r: 16, spec: PLAIN, walls: [ALL(woodWall)] },
  { name: 'Liivalaia 43', ...S76, base: 1033, at: [-4869, 3638], r: 14, spec: PLAIN, walls: [ALL(woodWall)] },
  { name: 'Arter, Liivalaia 34', glass: true, ...S77, base: 1268, at: [-4899, 3791], r: 45, spec: PLAIN, walls: [ALL(arterWall)] },
  { name: 'Radisson Blu Hotel Olümpia', ...S77, base: 1004, at: [-5005, 3720], r: 55, spec: PLAIN, walls: [ALL(olympiaWall)] },
  { name: 'Liivalaia 40', ...S77, base: 695, at: [-4805, 3705], r: 60, spec: PLAIN, walls: [ALL((P, W) => classic(P, W, L40))] },
  { name: 'Liivalaia 42', ...S76, base: 680, at: [-4737, 3560], r: 38, spec: PLAIN, walls: [ALL(ribbonWall)] },
].filter((H) => !(H.base === 642 && remastered('cityplaza')));       // (that one is Blender's in the remaster)
const COLOURS = [
  { ...S76, base: 642, pts: [[-4850, 3593]], wall: 0x3f74aa, roof: 0x8b8f93 },
  { ...S76, base: 1063, pts: [[-4902, 3668]], wall: 0xe2d4a8, roof: 0x7a6a62 },
  { ...S76, base: 1086, pts: [[-4888, 3655]], wall: 0xe2d4a8, roof: 0x7a6a62 },
  { ...S76, base: 1033, pts: [[-4869, 3638]], wall: 0xe2d4a8, roof: 0x7a6a62 },
  { ...S77, base: 1172, pts: [[-4861, 3699]], wall: 0xe9dcae, roof: 0x5f7f6a },
  { ...S77, base: 1268, pts: [[-4899, 3791], [-4920, 3770], [-4880, 3810]], wall: 0x2a2f36, roof: 0x5d6166 },
  { ...S77, base: 1004, pts: [[-5005, 3720], [-4990, 3700], [-5025, 3735]], wall: 0xcfc2a6, roof: 0x8b8f93 },
  { ...S77, base: 695, pts: [[-4805, 3705], [-4810, 3735], [-4798, 3675]], wall: 0x9e9286, roof: 0x6d6a66 },
  { ...S76, base: 680, pts: [[-4737, 3560], [-4755, 3545], [-4720, 3575]], wall: 0xa9adb0, roof: 0x7d8086 },
];

export function liivalaiaWalls(walls) {
  for (const C of COLOURS) plainColours(walls, C.sec, C.x0, C.z0, C.pts.map(([x, z]) => ({ base: C.base, x, z, wall: C.wall, roof: C.roof, reach: 30 })));
}

export function createLiivalaia(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  groundAt = (x, z) => world.heightAt(x, z);
  let built = false;
  const houses = HOUSES.map((H) => ({ name: H.name, sec: H.sec, base: H.base, at: H.at, r: H.r, spec: H.spec, walls: H.walls, glass: H.glass }));   // (glass: its walls mirror as glass, houseskin.js)
  function* build() {
    skinHouses(world, group, houses, { ppm: 7, far: 4, shadows, label: 'liivalaia', faces: (W) => W.len > 12 });
    yield;
  }
  return {
    info: () => ({ built, houses: HOUSES.length }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 520) return;
      if (!HOUSES.every((H) => world.ready(H.at[0], H.at[1]))) return;
      built = true;
      jobs.add(build, 'liivalaia');
    },
  };
}
