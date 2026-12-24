// Tartu maantee into town and the Stockmann corner in Tallinn (Martin, 1 Dec 2026: the kaardista area_viru map, the
// pink stretch of Tartu mnt out past no. 35, and his Street View shots of June and August 2024). Batch 3 of that area,
// after the Estonia theatre's square (estoniapst.js) and Rävala (ravala.js). The houses keep the map's blocks and their
// walls are painted through skinHouses when the car comes near (queued, a wall a step):
//   - Tartu mnt 24 and 26 (LOD2 base 702), 28 (base 699) and 30 (base 796), the long houses on the south side: cream
//     render with white window surrounds, a rusticated ground floor with shop windows, a cornice;
//   - the low hotel at Tartu mnt 29 and 31 (base 678): grey-lilac render, white windows, a red door;
//   - Kanga by Tartu mnt 35 (base 730): grey render, the tall factory windows, the arched gate, the green KANGA DŽUNGEL
//     XXL board and the graffiti over it;
//   - Stockmann (base 490): black glass in bands, STOCKMANN in white along the front to the corner, the red brick end
//     with its big picture board;
//   - the towers at Tartu mnt 16, 16d and 18 (bases 631, 588, 659) and Novira Plaza (640): blue-grey glass;
//   - Jaani seek (base 567): white render with arched windows, the red roof.
// Painted pictures are pages of the shared skin atlas; built through the work queue when the car is within 520 m.
// Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { skinHouses } from '../houseskin.js';
import { plainColours } from './culture.js';
import { classic } from './estoniapst.js';
import { remastered } from './remaster.js';

const S76 = { sec: '-7_6', x0: -5280, z0: 3040 }, S66 = { sec: '-6_6', x0: -4640, z0: 3040 };
const CENTRE = [-4640, 3460];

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
const board = (P, x0, x1, y0, y1, bg, ink, word, size = null, font) => { P.r(x0, y0, x1, y1, bg); if (word) P.text(word, (x0 + x1) / 2, (y0 + y1) / 2, size || (y1 - y0) * 0.62, ink, font); };
const skipRoof = (W, P) => W.foot > 1.6 && P.y1 - W.foot < 3;

// ---------------------------------------------------------------- the long houses on the south side
const CREAM = { wall: '#e6dcc2', trim: '#f5f0e3', frame: '#f6f3ea', glass: '#56657a', weather: 0.12, pitch: 3.3, plinth: 0.5, plinthCol: '#8f8a80',
  rustic: 4.3, rusticCol: '#cfc4aa', belts: [4.3],
  storeys: [{ sill: 0.9, h: 2.7, w: 2.1, bars: 1, rails: 0, door: 4, doorCol: '#5b4a3c' }, { sill: 5.3, h: 1.9, w: 1.35 }, { sill: 8.6, h: 1.9, w: 1.35, balcony: 4 }, { sill: 11.9, h: 1.9, w: 1.35 }, { sill: 15.2, h: 1.9, w: 1.35 }, { sill: 18.5, h: 1.8, w: 1.3 }, { sill: 21.6, h: 1.6, w: 1.2 }] };
const longWall = (o) => (P, W) => { classic(P, W, o); };
const SHOPS = ['GRUUSIA KÖÖK', 'APTEEK', 'KOHVIK', 'LILLED', 'OPTIKA', 'PUBI'];
function tartu24(P, W) {
  classic(P, W, CREAM);
  if (W.foot > 1.6 || W.len < 30 || W.nz > 0) return;        // shop boards along the front to Tartu mnt
  for (let x = 6, k = Math.abs(Math.round(W.mid[0])) % SHOPS.length; x < W.len - 6; x += 17, k++) board(P, x, x + 5.5, 3.5, 4.1, '#3b4250', '#f2efe6', SHOPS[k % SHOPS.length], 0.36);
}

// ---------------------------------------------------------------- the hotel at Tartu mnt 29 and 31
const HOTEL = { wall: '#cbc7d2', trim: '#efedf2', frame: '#f4f3f6', glass: '#4f5b6c', weather: 0.1, pitch: 3.0, plinth: 0.6, plinthCol: '#7c7a80',
  storeys: [{ sill: 0.9, h: 1.9, w: 1.3, door: 5, doorCol: '#a83a35' }, { sill: 4.2, h: 1.7, w: 1.25 }, { sill: 7.4, h: 1.7, w: 1.25 }, { sill: 10.4, h: 1.5, w: 1.1 }] };

// ---------------------------------------------------------------- Kanga
function kangaWall(P, W) {
  const L = W.len, top = P.y1;
  if (skipRoof(W, P)) return;
  P.r(0, P.y0, L, top, '#b9b6ae');
  P.weather(0, P.y0, L, top, 0.22, Math.round(W.mid[0]));
  P.r(0, P.y0, L, 0.7, '#77736c');
  if (W.foot > 1.6) return;
  const eav = Math.min(W.eaves, top), n = Math.max(1, Math.round((L - 2) / 4)), dx = L / n;
  for (let k = 0; k < n; k++) {
    const x = (k + 0.5) * dx;
    for (const s of [1.2, 5.6, 10]) {
      if (s + 2.8 > eav - 0.6) continue;
      P.win(x - 0.9, s, x + 0.9, s + 2.8, { frame: '#eceae4', glass: '#4a5560', bars: 2, rails: 3, fw: 0.05, sill: 0.08 });
    }
  }
  if (W.nz > 0.8 && L > 15 && W.mid[1] > 3460) {              // the front to Tartu mnt: the gate, the board, the graffiti
    const m = L / 2;
    P.r(m - 2.4, P.y0, m + 2.4, 3.9, '#dedbd3');
    P.arc(m, 3.9, 2.4, '#dedbd3', Math.PI, 0);
    P.r(m - 2.0, P.y0, m + 2.0, 3.9, '#3b3e42');
    P.arc(m, 3.9, 2.0, '#3b3e42', Math.PI, 0);
    board(P, m - 7.5, m - 2.8, 2.7, 3.5, '#2f6d3c', '#f3f0e2', 'KANGA DŽUNGEL XXL', 0.32);
    if (eav > 9) {
      const y = eav - 2.4, s = Math.min(2.6, eav - 7);
      for (const [dxx, dyy, c] of [[0.12, -0.12, '#3c3f55'], [0, 0, '#c8b6e8']]) P.text('KSHS', m + dxx, y + dyy, s, c, '900 %px Arial Black, Arial, sans-serif');
      P.text('KSHS', m - 0.06, y + 0.05, s * 0.86, '#8fd2d0', '900 %px Arial Black, Arial, sans-serif');
    }
  }
}

// ---------------------------------------------------------------- Stockmann
// (Martin, 1 Dec 2026, his shot from the Tartu mnt / Liivalaia corner: "stockmann missing". The black drum on the corner
// with STOCKMANN round it, the glass doors under a canopy, the grey Liivalaia front with its big posters, the red brick
// piece by the tower with its picture board. The drum is ten narrow faces of the map's block: the lettering runs round
// them, each face drawing its share of the word, the rest clipped.)
const DRUM = [-4769.5, 3447.3], DRUM_R = 32;
const drumAngle = (x, z) => Math.atan2(z - DRUM[1], x - DRUM[0]);
const onDrum = (W) => Math.abs(Math.hypot(W.mid[0] - DRUM[0], W.mid[1] - DRUM[1]) - DRUM_R) < 2.6 && (W.mid[0] - DRUM[0]) * W.nx + (W.mid[1] - DRUM[1]) * W.nz > 0.93 * DRUM_R && W.mid[1] > 3422;
const nearCorner = (W) => Math.hypot(W.mid[0] - DRUM[0], W.mid[1] - DRUM[1]) < DRUM_R + 4;
function drumWall(P, W, top) {
  const L = W.len;
  P.r(0, P.y0, L, top, '#17191d');
  for (let y = 6.5; y < top - 0.5; y += 0.9) P.r(0, y - 0.04, L, y + 0.04, '#2b2e34');
  // the word round the drum: arc length from the drum's angle, whichever way the face runs
  const sa = DRUM_R * drumAngle(W.a[0], W.a[1]), sb = DRUM_R * drumAngle(W.a[0] + W.ux * L, W.a[1] + W.uz * L), dir = sb > sa ? 1 : -1;
  const at = (deg) => (DRUM_R * deg * Math.PI / 180 - sa) * dir;
  if (top > 18) {
    P.text('STOCKMANN', at(-5), top - 6, 3.7, '#f4f4f2', '700 %px Arial, sans-serif');
    const lx = at(22);                                        // the white S mark left of the word
    P.poly([[lx - 1.6, top - 9.5], [lx - 0.6, top - 9.5], [lx + 1.0, top - 6], [lx, top - 6]], '#f4f4f2');
    P.poly([[lx, top - 6], [lx + 1.0, top - 6], [lx - 0.6, top - 2.5], [lx - 1.6, top - 2.5]], '#f4f4f2');
    P.text('my ◎ sushi', at(-15), top - 11.6, 1.2, '#f4f4f2', 'italic 600 %px Arial, sans-serif');
  }
  // the shop floor: glass, the doors under the canopy in the middle of the drum
  curtain(P, W, 0, 0.3, L, 5.6, { bay: 1.8, row: 5.3, frame: '#2a2d31', glass: ['#b7c3cb', '#4b5862'], odd: 0 });
  curtain(P, W, 0, 5.6, L, 8.6, { bay: 1.8, row: 3.0, frame: '#2a2d31', glass: ['#8e9aa3', '#2f3840'], odd: 0 });
  const c0 = at(-22), c1 = at(2);
  P.r(Math.min(c0, c1), 5.5, Math.max(c0, c1), 6.1, '#e3e5e6');
}
function stockmannWall(P, W) {
  const L = W.len, top = P.y1;
  if (skipRoof(W, P)) return;
  const y0 = Math.max(P.y0, W.foot);
  if (W.foot < 1.6 && onDrum(W) && top < 31) return drumWall(P, W, top);
  if (W.foot < 1.6 && nearCorner(W) && W.nz < -0.6) {          // the red brick piece by the tower, its picture board to the junction
    P.brick(0, P.y0, L, top, [150, 70, 54], Math.round(W.mid[0]));
    if (top > 20) { const m = L / 2; P.r(m - 3.2, top - 20, m + 3.2, top - 6, '#ece6df'); P.grad(m - 2.9, top - 19.7, m + 2.9, top - 6.3, '#e8d9cd', '#7d6a63'); P.text('TUNNE MIS KESTAB', m, top - 16, 0.45, '#f6f1ea'); }
    return;
  }
  if (W.nz > 0.8 && W.foot < 1.6) {                             // the red brick end with its picture board
    P.brick(0, P.y0, L, top, [150, 70, 54], Math.round(W.mid[0]));
    if (L > 14 && top > 14) { board(P, L / 2 - 5, L / 2 + 5, top - 13, top - 3, '#d9cfc8', null, null); P.grad(L / 2 - 4.6, top - 12.6, L / 2 + 4.6, top - 3.4, '#e9d8cf', '#8a6e66'); }
    return;
  }
  if (W.foot < 1.6 && along(W, 0.88, 0.47) > 0.95 && W.mid[1] < 3500 && L > 25) {   // the grey Liivalaia front next to the drum: panels, two big posters, shop windows
    P.r(0, P.y0, L, top, '#3a3d42');
    for (let x = 0; x < L; x += 1.2) P.r(x - 0.03, 8.6, x + 0.03, top, '#2e3135');
    for (let y = 8.6; y < top; y += 1.2) P.r(0, y - 0.03, L, y + 0.03, '#2e3135');
    curtain(P, W, 0, 0.3, L, 4.6, { bay: 2.4, row: 4.3, frame: '#24272b', glass: ['#a9b5bd', '#3e4a53'], odd: 0 });
    for (let x = 3; x < L - 3; x += 5.5) P.r(x, 1, x + 2, 3.6, hash(x, W.mid[0]) < 0.5 ? '#efe6ea' : '#d9dde8');
    if (top > 20) {
      const x1 = L - 1.5, x0 = x1 - 9;                             // nearest the drum: denim and white
      P.r(x0, top - 16, x1, top - 2, '#f1f1ef'); P.grad(x0 + 4.5, top - 15, x1 - 0.6, top - 3, '#8fa6c6', '#41587c');
      P.r(x0 - 10, top - 15, x0 - 1, top - 3, '#f3f3f1'); P.grad(x0 - 8.5, top - 13, x0 - 2.5, top - 5, '#c9cfd8', '#7a8494');
    }
    return;
  }
  curtain(P, W, 0, y0, L, top, { bay: 1.6, row: 3.0, frame: '#121417', glass: ['#4a515c', '#1b1e23'], line: '#2c3036', odd: 0.1 });
  for (let y = y0 + 3; y < top - 1; y += 3) P.r(0, y - 0.2, L, y + 0.2, '#2a2d33');
  if (W.foot < 1.6) curtain(P, W, 0, 0.3, L, 4.4, { bay: 2.4, row: 4.1, frame: '#202327', glass: ['#9aa6ae', '#3a434b'], odd: 0 });
  if (along(W, 0.88, 0.47) > 0.95 && L > 40 && top > 12) {
    P.text('STOCKMANN', L / 2, top - 3.6, 3.6, '#f5f5f3', '700 %px Arial, sans-serif');
    P.text('my ✳ kaubamaja', L / 2 + 9, top - 7.2, 0.9, '#f5f5f3', '600 %px Arial, sans-serif');
  }
}
const along = (W, nx, nz) => W.nx * nx + W.nz * nz;

// ---------------------------------------------------------------- the towers
const towerWall = (glass, frame) => (P, W) => {
  if (skipRoof(W, P)) return;
  const top = P.y1, y0 = Math.max(P.y0, W.foot);
  curtain(P, W, 0, y0, W.len, top, { bay: 1.5, row: 3.4, frame, glass, line: '#c7d0d8' });
  P.r(0, top - 0.6, W.len, top, '#c4cad0');
  if (W.foot < 1.6) curtain(P, W, 0, 0.2, W.len, 4.6, { bay: 2.4, row: 4.4, frame: '#2b3036', glass: ['#8a99a6', '#27303a'], odd: 0 });
};

// ---------------------------------------------------------------- Jaani seek
const SEEK = { wall: '#f1eee6', trim: '#fbfaf6', frame: '#f4f1ea', glass: '#4b5668', weather: 0.14, pitch: 3.2, plinth: 0.5, plinthCol: '#a19a8e', surround: 0,
  storeys: [{ sill: 1.4, h: 2.4, w: 1.1, arch: true, rails: 1, door: 4, doorCol: '#6a4630' }] };

// ---------------------------------------------------------------- the houses
const PLAIN = { kind: 'smooth', wall: [230, 222, 200], trim: '#f5f0e3', corners: false, eaves: 0.15, floors: [], attic: null, plinth: { h: 0.5, type: 'plaster', col: '#8f8a80' } };
let groundAt = () => -1e9;
const small = (W) => W.len < 5 || W.yhi - W.ylo < 3 || W.ylo - groundAt(W.mid[0] + W.nx * 0.6, W.mid[1] + W.nz * 0.6) > 2.5 && W.yhi - W.ylo < 6;
const ALL = (only) => ({ near: [0, 0], within: 1e9, only, skip: small });
const BLUEGREY = ['#a9c2d8', '#35506c'];
const HOUSES = [
  { name: 'Tartu mnt 24 and 26', ...S76, base: 702, at: [-4672, 3493], r: 45, spec: PLAIN, walls: [ALL(tartu24)] },
  { name: 'Tartu mnt 28', ...S66, base: 699, at: [-4577, 3508], r: 50, spec: PLAIN, walls: [ALL(longWall({ ...CREAM, wall: '#e9dcb4', rusticCol: '#d3c49c' }))] },
  { name: 'Tartu mnt 30', ...S66, base: 796, at: [-4505, 3560], r: 42, spec: PLAIN, walls: [ALL(longWall({ ...CREAM, wall: '#eadbc9', rusticCol: '#d4c3ae' }))] },
  { name: 'Tartu mnt 29 and 31', ...S66, base: 678, at: [-4607, 3404], r: 30, spec: PLAIN, walls: [ALL((P, W) => classic(P, W, HOTEL))] },
  { name: 'Kanga', ...S66, base: 730, at: [-4535, 3437], r: 42, spec: PLAIN, walls: [ALL(kangaWall)] },
  { name: 'Stockmann', glass: true, ...S76, base: 490, at: [-4792, 3497], r: 96, spec: PLAIN, walls: [{ near: [0, 0], within: 1e9, only: stockmannWall, skip: (W) => small(W) && !(onDrum(W) && W.len > 2.5) }] },
  { name: 'Tartu mnt 18', glass: true, ...S76, base: 659, at: [-4720, 3386], r: 24, spec: PLAIN, walls: [ALL(towerWall(BLUEGREY, '#41566c'))] },
  { name: 'Tartu mnt 16', glass: true, ...S76, base: 631, at: [-4741, 3368], r: 24, spec: PLAIN, walls: [ALL(towerWall(['#b8cfde', '#4a6680'], '#56697c'))] },
  { name: 'Tartu mnt 16d', glass: true, ...S76, base: 588, at: [-4758, 3350], r: 22, spec: PLAIN, walls: [ALL(towerWall(['#a2bfd8', '#2d4a68'], '#3d5168'))] },
  { name: 'Novira Plaza', glass: true, ...S76, base: 640, at: [-4694, 3360], r: 22, spec: PLAIN, walls: [ALL(towerWall(['#8fb6dc', '#1f4370'], '#33506e'))] },
  { name: 'Jaani seek', ...S76, base: 567, at: [-4770, 3320], r: 20, spec: PLAIN, walls: [ALL((P, W) => classic(P, W, SEEK))] },
].filter((H) => !(remastered(H.base === 490 ? 'stockmann' : 'tartumnt') && [490, 659, 631, 588, 640].includes(H.base)));       // (those five are Blender's in the remaster: tools/tln/blender/tartumnt.py)
const COLOURS = [
  { ...S76, base: 702, pts: [[-4672, 3493], [-4700, 3510], [-4650, 3475]], wall: 0xe6dcc2, roof: 0x8a6a5a },
  { ...S66, base: 699, pts: [[-4577, 3508], [-4610, 3495], [-4545, 3520]], wall: 0xe9dcb4, roof: 0x8a6a5a },
  { ...S66, base: 796, pts: [[-4505, 3560], [-4495, 3535], [-4515, 3590]], wall: 0xeadbc9, roof: 0x8a6a5a },
  { ...S66, base: 678, pts: [[-4607, 3404], [-4625, 3410], [-4590, 3398]], wall: 0xcbc7d2, roof: 0x7d8086 },
  { ...S66, base: 730, pts: [[-4535, 3437], [-4515, 3430], [-4550, 3460]], wall: 0xb9b6ae, roof: 0x6f7276 },
  { ...S76, base: 490, pts: [[-4812, 3522], [-4800, 3490], [-4825, 3545], [-4745, 3445], [-4755, 3480], [-4760, 3425]], wall: 0x2a2d33, roof: 0x7d8086 },
  { ...S76, base: 659, pts: [[-4720, 3386]], wall: 0x6f8fb0, roof: 0x8b8f93 },
  { ...S76, base: 631, pts: [[-4741, 3368]], wall: 0x86a3bd, roof: 0x8b8f93 },
  { ...S76, base: 588, pts: [[-4758, 3350]], wall: 0x6f8fb0, roof: 0x8b8f93 },
  { ...S76, base: 640, pts: [[-4694, 3360]], wall: 0x5f87b4, roof: 0x8b8f93 },
  { ...S76, base: 567, pts: [[-4770, 3320]], wall: 0xf1eee6, roof: 0xb8604a },
];

export function kangaWalls(walls) {
  for (const C of COLOURS) plainColours(walls, C.sec, C.x0, C.z0, C.pts.map(([x, z]) => ({ base: C.base, x, z, wall: C.wall, roof: C.roof, reach: 30 })));
}

export function createKanga(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  groundAt = (x, z) => world.heightAt(x, z);
  let built = false;
  const houses = HOUSES.map((H) => ({ name: H.name, sec: H.sec, base: H.base, at: H.at, r: H.r, spec: H.spec, walls: H.walls, glass: H.glass }));   // (glass: its walls mirror as glass, houseskin.js)
  function* build() {
    skinHouses(world, group, houses, { ppm: 9, far: 4, shadows, label: 'kanga', faces: (W) => W.len > 12 });
    yield;
  }
  return {
    info: () => ({ built, houses: HOUSES.length }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 520) return;
      if (!HOUSES.every((H) => world.ready(H.at[0], H.at[1]))) return;
      built = true;
      jobs.add(build, 'kanga');
    },
  };
}
