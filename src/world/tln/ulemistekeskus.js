// The west car park of Ülemiste keskus, Suur-Sõjamäe 4, and the mall's front over it: Tallinn's biggest mall and the
// car park by the airport road where the city's cars gather (Martin, 30 Nov 2026: "very nice expert detailing to all
// these areas based on ortos mapillary etc. Tone of the tarmac, lines, facades kerbstones everything"; the third of
// Tallinn's car places). Tallinn only.
//
// Read from the Land Board's 2025 air photo at 10 cm a pixel (measured only, never pasted: the bay lines' places come
// from brightness profiles beside each row's middle line), its slanted air photo of May 2024 looking east (the mall's
// front) and street photos of 2025 and 2026. The lot lies square to the map: rows run north to south.
//  - the tarmac: grey asphalt in the lanes, paler concrete stones in the bays, the pale forecourt by the mall;
//  - the bays: seven double rows 17.5 m apart in five blocks (13, 12, 16, 10 bays a side and the short rows of the
//    south end, each as long as it really is where the slanting lanes cut it), a dashed line down each row's
//    middle, the single rows along the west and east edges (the wide bays by the door), the three zebra walkways
//    that cross the whole lot toward the door, the black and yellow speed strips across every lane;
//  - the islands: the half-round planted ones at the head of the rows, the lawn ones between the blocks, the pair
//    either side of the main walkway, the triangles where a slanting lane cuts a row, the hedge strips; the trolley
//    shelters; the glass pylon by the road; the flag poles, the terrace wall and the hedge along the forecourt;
//  - the mall's west front, 135 m: the white wall, the white board with the shops' names, the glass wall, the dark
//    band with the four-leaf sign and the big ÜLEMISTE letters over the doors, the cinema's box on the roof. The
//    mall's other walls lose their made-up windows.
// The lamps are the map's own (they stand on the islands already). Parked cars: UK_CARS (src/world/parked.js), more
// of them toward the door. Built in small steps through the work queue when the car comes within 420 m; what stops a
// car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, inRing, boxOf, painterFor, glass, wallQuads } from './culture.js';
import * as plant from '../plantings.js';
import { GRASS } from '../streetkit.js';

const SEC = '-4_8', SX0 = -3360, SZ0 = 4320;
const F = frame([0, 0], [1, 0]);                           // s = x (east), v = z (south)
const CENTRE = [-3120, 4620];

// ---------------------------------------------------------------- the ground
// tones as roadtex.js reads them: brightness, warmth (128 neutral), and 31 to 87 for smooth hand-laid tarmac that
// lets little of the photo through (the photo has the cars of the day it was taken)
const TONE = { lane: 'rgb(160,128,56)', bay: 'rgb(192,131,50)', fore: 'rgb(208,134,44)', cobble: 'rgb(146,132,72)' };
const LOT = [[-3168, 4508.2], [-3070, 4508.2], [-3064, 4511], [-3060.6, 4515], [-3059.7, 4519.5], [-3059.7, 4689.6], [-3050, 4689.6], [-3048.2, 4691.5], [-3048.2, 4741],
  [-3073, 4741], [-3089, 4724.5], [-3101, 4714], [-3112.5, 4704.5], [-3132, 4689], [-3188.5, 4626.5], [-3192.5, 4618], [-3197, 4608], [-3199, 4601],
  [-3199, 4541], [-3193.6, 4541], [-3192, 4534], [-3186, 4524], [-3180, 4516], [-3176.5, 4511.5], [-3176.5, 4508.2]];
// the walk along the east row, and the forecourt under the mall's canopy
const FORE = [[[-3059.7, 4519.5], [-3056.6, 4519.5], [-3056.6, 4594.5], [-3059.7, 4594.5]], [[-3059.7, 4594.5], [-3037.7, 4594.5], [-3037.7, 4681], [-3056.9, 4681], [-3059.7, 4689.6]]];
const COBBLE = [[-3112, 4690.6], [-3106, 4690.6], [-3106, 4703.4], [-3111, 4703.4]];
const LOTBOX = boxOf([LOT]);
const inLot = (x, z) => x > LOTBOX[0] && x < LOTBOX[2] && z > LOTBOX[1] && z < LOTBOX[3] && inRing(LOT, x, z);
if (TALLINN) { surfaceArea(LOT, SURFACE.PAVED); for (const f of FORE) surfaceArea(f, SURFACE.PAVED); }

// ---------------------------------------------------------------- the rows
// the double rows' middle lines (x), 17.5 m apart; the bays reach D either side
const SP = [-3181.3, -3163.8, -3146.3, -3128.8, -3111.3, -3093.8, -3076.3], SPE = -3059.9, D = 4.85;
// half rows: [x of the middle line (or the back kerb of a single row), side (-1 west, 1 east), z of the first line,
// bays, a bay's width, depth, 1 when this half draws the dashed middle line]
const ROWS = [];
const both = (x, z0, n, w = 2.7, n2 = n) => { ROWS.push([x, -1, z0, n, w, D, 1, Math.max(n, n2)], [x, 1, z0, n2, w, D, 0, 0]); };
both(SP[0], 4537.6, 5); both(SP[1], 4521.4, 11);                                   // block A: the two west rows start below their triangle
for (let k = 2; k < 7; k++) both(SP[k], 4516, 13);
for (let k = 0; k < 7; k++) both(SP[k], 4554.5, 12);                                // block B
both(SP[0], 4605.5, 3); both(SP[1], 4605.5, 9);                                    // block C: cut by the slanting lane in the west
for (let k = 2; k < 7; k++) both(SP[k], 4605.5, 16);
both(SP[3], 4653.2, 8, 2.69, 10);                                                  // block D
for (let k = 4; k < 7; k++) both(SP[k], 4653.2, 10, 2.69);
both(SP[5], 4694.1, 6, 2.67, 7); both(SP[6], 4694.1, 10, 2.67, 12); both(SPE, 4694.1, 16, 2.67);   // block E, the south end
ROWS.push([-3198.8, 1, 4541, 21, 2.7, 5.0, 0, 0]);                                  // the single row along the west edge
ROWS.push([-3059.7, -1, 4521.4, 11, 2.7, 5.3, 0, 0], [-3059.7, -1, 4554.5, 12, 2.7, 5.3, 0, 0]);   // and along the east edge:
ROWS.push([-3059.7, -1, 4608, 8, 3.5, 5.3, 0, 0], [-3059.7, -1, 4658.5, 7, 3.55, 5.3, 0, 0]);       // the wide bays by the door
// the zebra walkways toward the door: [x0, x1, z0, z1], stripes along the lanes half a metre wide, a metre apart
const ZEBRA = [[-3198.4, -3059.9, 4597.9, 4602.1], [-3151.4, -3059.9, 4648.7, 4652.3], [-3112.2, -3059.9, 4684.4, 4687.5], [-3065, -3059.9, 4598.2, 4601.6]];
const BUMPS = [4554.4, 4586.9];                              // the black and yellow strips across every lane
// islands along x: [middle x, z, half length, half width, kind]: 'top' shrubs, 'lawn', 'walk' lawn and shrubs, 'hedge'
const ISLES = [];
for (let k = 2; k < 7; k++) ISLES.push([SP[k], 4515, 3.8, 1.0, 'top']);
for (const k of [0, 1, 2, 4, 5]) ISLES.push([SP[k], 4552.75, 3.4, 1.5, 'lawn']);
ISLES.push([SP[3] + 2.6, 4552.75, 0.9, 1.5, 'lawn']);
for (let k = 0; k < 7; k++) ISLES.push([SP[k], 4587.25, 3.7, 0.6, 'hedge'], [SP[k], 4596.2, 3.3, 1.6, 'walk'], [SP[k], 4603.7, 3.4, 1.45, 'walk']);
ISLES.push([-3062.3, 4596.6, 1.0, 1.25, 'walk']);
for (let k = 3; k < 7; k++) ISLES.push([SP[k], 4682.35, 3.05, 1.8, 'lawn']);
ISLES.push([SPE, 4738.5, 3.5, 1.3, 'hedge']);
// the kerbed beds where a slanting lane cuts a row, and the hedge beds of the south end: rings
const BEDS = [[[-3168, 4521], [-3159.5, 4521], [-3159.5, 4514.6]], [[-3185.5, 4537.3], [-3176.5, 4537.3], [-3176.5, 4531]], [[-3168.5, 4630], [-3159, 4630], [-3159, 4641.5]],
  [[-3151, 4654], [-3141.5, 4654], [-3141.5, 4664]], [[-3133.6, 4675], [-3129, 4675], [-3129, 4680.3]],
  [[-3098.4, 4710.6], [-3093.8, 4710.6], [-3093.8, 4713], [-3089, 4713], [-3089, 4717.2]], [[-3081.2, 4721.2], [-3076.3, 4721.2], [-3076.3, 4726.4], [-3071.4, 4726.4], [-3071.4, 4730.4], [-3081.2, 4722.9]],
  [[-3056.7, 4623], [-3053.6, 4623.4], [-3053.5, 4631.5]]];
// the trolley shelters: [x0, x1, z0, z1]
const TROLLEYS = [[-3134.5, -3129.6, 4550.1, 4554.4], [-3081.7, -3076.6, 4550.1, 4554.4], [-3134.5, -3124.5, 4625.6, 4629.4], [-3081.3, -3071.2, 4626, 4629.3], [-3076, -3071.6, 4649.2, 4653.4]];
const TOTEM = [-3203.5, 4574];
// the canopy over the doors, a thin wedge high over the forecourt: its corners and the height of its underside
const CANOPY = [[-3040.2, 4615.6], [-3038.2, 4615.6], [-3038.1, 4681.3], [-3053.6, 4684.2]], CANOPY_Y = 56.6;
const POLES = [[-3057.6, 4582.2], [-3057.6, 4585.4], [-3057.6, 4588.6], [-3057.6, 4591.8]], FLAGS = [0x8a4fb0, 0xe3c63a, 0x3fae5a, 0x2c6fb7];

// ---------------------------------------------------------------- the mall's west wall, as the map's model has it
const WALL = [[-3037.3, 4573.6], [-3036.6, 4616.0], [-3035.4, 4680.7], [-3034.9, 4708.6]], TOP = 50.85;
function wallX(z) {
  for (let i = 0; i + 1 < WALL.length; i++) if (z <= WALL[i + 1][1]) { const [xa, za] = WALL[i], [xb, zb] = WALL[i + 1]; return xa + (xb - xa) * Math.max(0, Math.min(1, (z - za) / (zb - za))); }
  return WALL[WALL.length - 1][0];
}
// The picture: two strips of the front, each 68 m by 12 m at 15 pixels a metre, one under the other, their foot at
// 39 m above the sea; under them the cinema's box.
const PPM = 15, AW = 1024, AH = 512, YB = 39, SH = 12;
const STRIPS = [{ z0: 4573.6, z1: 4641 }, { z0: 4641, z1: 4708.6 }];
const REG = (i) => ({ x: 0, y: i * SH, w: 68, h: SH });
const APO = { x: 0, y: 24.3, w: 13.7, h: 3.6, z0: 4596, z1: 4609.7 };
const COL = { wall: '#e7e6e1', board: '#f6f6f3', plinth: '#9d9c97', band: '#2a2e32', white: '#f4f4f2', red: '#c8202c', black: '#16171a', grey: '#a7adab' };

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw). More of them toward the door, as on every photo.
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 77;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  ROWS.forEach(([x, side, z0, n, w, depth], ri) => {
    for (let j = 0; j < n; j++) {
      const cx = x + side * (depth / 2 + 0.1), cz = z0 + (j + 0.5) * w, d = Math.hypot(cx + 3052, cz - 4662);
      const want = d < 45 ? 0.3 : d < 85 ? 0.14 : d < 130 ? 0.05 : 0.018, r = rnd(), a = rnd(), b = rnd(), c = rnd();
      if (r > want || out.length >= 46) continue;
      if (TROLLEYS.some(([x0, x1, t0, t1]) => cx > x0 - 2.6 && cx < x1 + 2.6 && cz > t0 - 1.4 && cz < t1 + 1.4)) continue;
      out.push([cx, cz, (a < 0.7 ? -side : side) * Math.PI / 2 + (b - 0.5) * 0.05, IDS[Math.floor(c * IDS.length)], PAINTS[(ri * 5 + j * 3) % PAINTS.length]]);
    }
  });
  return out;
}
export const UK_CARS = cars();

// ---------------------------------------------------------------- the ground and the map's own buildings
export function ukVectors(vectors) {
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
  tone.push({ outer: LOT, tone: TONE.lane });
  for (const f of FORE) { over.push({ cover: '#f00', outer: f }); tone.push({ outer: f, tone: TONE.fore }); }
  tone.push({ outer: COBBLE, tone: TONE.cobble });
  // the bays' paler stones, row by row
  for (const [x, side, z0, n, w, depth] of ROWS) { const x1 = x + side * depth, a = Math.min(x, x1), b = Math.max(x, x1); tone.push({ outer: [[a, z0], [b, z0], [b, z0 + n * w], [a, z0 + n * w]], tone: TONE.bay }); }
  // ---- the white lines
  const bars = (vectors.extraBars ||= []);
  const bar = (x1, z1, x2, z2, w = 0.12) => bars.push(x1, z1, x2, z2, w, 0);
  for (const [x, side, z0, n, w, depth, mid, long] of ROWS) {
    for (let j = 0; j <= n; j++) bar(x, z0 + j * w, x + side * depth, z0 + j * w);
    if (mid) for (let j = 0; j < long; j++) bar(x, z0 + (j + 0.5) * w - 0.68, x, z0 + (j + 0.5) * w + 0.68);
  }
  for (const [x0, x1, z0, z1] of ZEBRA) for (let x = x0 + 0.4; x < x1; x += 1) bar(x, z0, x, z1, 0.5);
}

export function ukWalls(walls) {
  // the mall is one block on the map with 54 surveyed colours: all of them the pale wall, no made-up windows; the
  // glass trolley house in the lot
  const a = (walls && walls.sectors && walls.sectors[SEC]) || [], list = [];
  for (let i = 0; i < a.length; i += 4) if (a[i] === 3807) list.push({ base: 3807, x: a[i + 1] / 10 + SX0, z: a[i + 2] / 10 + SZ0, wall: 0xe4e3de, roof: 0xb9bab6, reach: 60 });
  list.push({ base: 3959, x: -3076.4, z: 4667.3, wall: 0x9fb4bd, roof: 0xb4c4ca, reach: 10 }, { base: 5610, x: -3046, z: 4650, wall: 0xd9d9d4, roof: 0xcbcbc6, reach: 45, hide: true });   // (the canopy over the doors is built here: the map's is black from below)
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

// ---------------------------------------------------------------- the shrubs and hedges
// leafy lumps like the map's own hedges, laid with the map squares (src/world/plantings.js): the islands' shrubs and
// clipped hedges, the beds' low shrubs, the hedge by the forecourt and the long one between the east walk and the road
if (TALLINN) {
  for (const [x, z, hl, hw, kind] of ISLES) {
    if (kind === 'hedge') plant.hedge([[x - hl, z], [x + hl, z]], 0.8, hw * 2 - 0.45);
    else if (kind === 'top') for (const d of [-2.6, -1.3, 0, 1.3, 2.6]) plant.shrub(x + d, z + (d % 2.6 ? 0.15 : -0.1), 1.6, 0.75);
    else if (kind === 'walk') for (const d of [-hl * 0.75, -hl * 0.4, hl * 0.4, hl * 0.75]) plant.shrub(x + d, z + (Math.abs(d) > hl * 0.5 ? 0.2 : -0.25), 1.6, 0.75);
  }
  for (const ring of BEDS) plant.bed(shrink(ring, 1.0), 0.85);
  plant.hedge([[-3055.3, 4595.8], [-3055.3, 4604.6]], 0.9, 2.3);
  plant.hedge([[-3055.1, 4521.4], [-3055.1, 4592.6]], 1.15, 2.6);
}

// ---------------------------------------------------------------- the place
export function createUlemisteKeskus(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the tarmac
  world.addClearing({ test: (x, z) => inLot(x, z) });
  // what stops a car: the trolley shelters, the pylon, the flag poles
  const solids = [];
  for (const [x0, x1, z0, z1] of TROLLEYS) solids.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: 0, hx: (x1 - x0) / 2, hz: (z1 - z0) / 2 });
  solids.push({ x: TOTEM[0], z: TOTEM[1], yaw: 0, hx: 2.0, hz: 2.0 });
  for (const [x, z] of POLES) solids.push({ x, z, yaw: 0, hx: 0.1, hz: 0.1 });
  world.addSolids(solids);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);

    // ---- the picture of the mall's front
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = COL.wall; g.fillRect(0, 0, cv.width, cv.height);
    for (let i = 0; i < STRIPS.length; i++) {
      const S = STRIPS[i], P = painterFor(g, REG(i), PPM, k), m = (z) => z - S.z0, len = S.z1 - S.z0;
      const ground = (z) => h(wallX(z) - 1.5, z) - YB;
      const span = (za, zb, fn) => { const a = Math.max(za, S.z0), b = Math.min(zb, S.z1); if (b > a) fn(m(a), m(b), ground((a + b) / 2)); };
      // the white panels and their joints, the plinth along the ground, the grey band at the north end
      for (let y = 1.2; y < SH; y += 1.2) P.r(0, y, len, y + 0.025, 'rgba(0,0,0,0.05)');
      for (let s = 0; s < len; s += 3) P.r(s, 0, s + 0.025, SH, 'rgba(0,0,0,0.04)');
      for (let z = S.z0; z < S.z1; z += 4) span(z, z + 4.02, (a, b, gy) => P.r(a, 0, b, gy + 0.4, COL.plinth));
      span(4573.6, 4584, (a, b, gy) => P.r(a, gy + 0.4, b, gy + 1.7, COL.grey));
      span(4589, 4590.6, (a, b, gy) => { P.r(a - 0.1, gy, b + 0.1, gy + 2.5, '#8d9093'); P.r(a, gy + 0.05, b, gy + 2.4, '#6f7377'); });
      span(4699.5, 4701.5, (a, b, gy) => { P.r(a - 0.1, gy, b + 0.1, gy + 2.5, '#8d9093'); P.r(a, gy + 0.05, b, gy + 2.4, '#6f7377'); });
      yield;
      // the white board with the shops' names over a shop window
      span(4610, 4629.5, (a, b, gy) => {
        P.r(a, gy + 2.9, b, SH, COL.board); P.r(a, gy + 2.78, b, gy + 2.9, '#b9b9b4'); P.r(a, gy + 2.9, a + 0.06, SH, '#cfcfca'); P.r(b - 0.06, gy + 2.9, b, SH, '#cfcfca');
        glass(P, a + 0.4, gy + 0.2, b, gy + 2.78, { bay: 2.4, sky: false, frame: '#3a3d41' });
        const c = (a + b) / 2;
        P.text('H&M', c - 3.3, gy + 9.5, 1.3, COL.red, 'italic 800'); P.text('ZARA', c + 2.3, gy + 9.5, 1.15, COL.black, '500', 1.3, 'Georgia, "Times New Roman", serif');
        P.text('RESERVED', c, gy + 8.1, 0.95, COL.black, '600', 1.05);
        P.text('LINDEX', c, gy + 6.8, 1.0, COL.red, '500', 1.15);
        P.text('Massimo Dutti', c, gy + 5.5, 1.0, COL.black, 'italic 500', 0, 'Georgia, "Times New Roman", serif');
        P.text('NEW YORKER', c, gy + 4.2, 0.95, COL.red, '900');
      });
      // the glass wall between the board and the doors
      span(4629.5, 4645, (a, b, gy) => { glass(P, a, gy + 0.15, b, gy + 10.6, { bay: 2.2, ys: [gy + 3.3, gy + 5.7, gy + 8.1], frame: '#4a4f55' }); P.r(a, gy + 0.2, b, gy + 3.25, 'rgba(18,22,26,0.5)'); });
      yield;
      // the doors under the dark band: glass, the green strip over the doors, the dark porch
      span(4645, 4693, (a, b, gy) => {
        glass(P, a, gy + 0.1, b, gy + 4.7, { bay: 2.4, ys: [gy + 2.7], sky: false, frame: '#3a3d41' });
        P.r(a, gy + 4.7, b, gy + 8.7, COL.band);
        for (let y = gy + 4.95; y < gy + 8.7; y += 0.25) P.r(a, y, b, y + 0.03, 'rgba(255,255,255,0.045)');
        P.r(a, gy + 8.7, b, gy + 8.82, '#c9c9c4');
      });
      span(4653, 4668, (a, b, gy) => { P.r(a, gy + 2.78, b, gy + 3.6, '#2fa866'); for (let s = a + 0.6; s < b - 1; s += 2.5) P.r(s, gy + 2.98, s + 1.5, gy + 3.4, 'rgba(255,255,255,0.75)'); P.r(a + 2.5, gy + 0.12, b - 2.5, gy + 2.7, 'rgba(170,200,215,0.22)'); });
      span(4680, 4689, (a, b, gy) => { P.r(a, gy, b, gy + 3.3, '#2f3338'); glass(P, a + 2, gy + 0.1, b - 2, gy + 2.6, { bay: 1.25, sky: false, frame: '#55595e' }); });
      // the four-leaf sign and the big letters on the band
      if (i === 1) {
        const gy = ground(4651), c = m(4651), y = gy + 6.7, r = 0.98, o = 0.92;
        P.disc(c - o, y + o, r, '#2fb4e9'); P.disc(c - o, y - o, r, '#b8d430'); P.disc(c + o, y + o, r, '#e5399b'); P.disc(c + o, y - o, r, '#7a3fa0');
        P.r(c - 0.07, y - 1.9, c + 0.07, y + 1.9, COL.band); P.r(c - 1.9, y - 0.07, c + 1.9, y + 0.07, COL.band);
        P.text('ÜLEMISTE', m(4672.6), ground(4672.6) + 6.62, 2.9, COL.white, '300', 4.05);
      }
      yield;
    }
    {                                                          // the cinema's box on the roof
      const P = painterFor(g, APO, PPM, k);
      P.r(0, 0, APO.w, APO.h, COL.board); P.r(0, 0, APO.w, 0.08, '#b9b9b4'); P.r(0, APO.h - 0.06, APO.w, APO.h, '#d5d5d0');
      P.text('APOLLO', APO.w / 2, 2.25, 1.5, '#ef7d1a', '900', 1.75);
      P.text('KINO · CINEMA', APO.w / 2, 0.85, 0.62, '#2a2c30', '700', 0.72);
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(AW, AH, PPM);
    for (let i = 0; i < STRIPS.length; i++) {
      const S = STRIPS[i], R = REG(i), n = Math.ceil((S.z1 - S.z0) / 8.5);
      const cuts = [S.z0, ...WALL.map((q) => q[1]).filter((z) => z > S.z0 + 0.5 && z < S.z1 - 0.5)];
      for (let j = 1; j <= n; j++) cuts.push(S.z0 + (S.z1 - S.z0) * j / n);
      cuts.sort((a, b) => a - b);
      for (let j = 0; j + 1 < cuts.length; j++) {
        const za = cuts[j], zb = cuts[j + 1];
        if (zb - za < 0.05) continue;
        const y0 = Math.max(YB, Math.min(h(wallX(za) - 1.5, za), h(wallX(zb) - 1.5, zb)) - 0.4);
        Q.face([wallX(za) - 0.07, za], [wallX(zb) - 0.07, zb], y0, TOP, { x: R.x, y: R.y + (YB + SH - TOP), w: R.w, h: TOP - y0 }, za - S.z0, zb - S.z0);
      }
    }
    const ax = wallX(4603) - 0.9;
    Q.face([ax, APO.z0], [ax, APO.z1], TOP, TOP + APO.h, APO);
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---- the boxes
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const p = A.p, KERB = 0xc6c4be, SOIL = 0x5a5044, LAWN = GRASS.hex;
    p.box(0.8, APO.h, APO.z1 - APO.z0, 0xf0f0ed, ax + 0.42, TOP + APO.h / 2, (APO.z0 + APO.z1) / 2, 0);
    // the islands: kerb stones round a bed of lawn or soil (the shrubs and hedges on them are the map's leafy lumps)
    let n = 0;
    for (const [x, z, hl, hw, kind] of ISLES) {
      const y = h(x, z);
      A.island([[x - hl, z], [x + hl, z]], hw, 'grey');
      if (kind === 'lawn' || kind === 'walk') p.box(hl * 2 + hw, 0.06, hw * 2 - 0.45, LAWN, x, y + 0.17, z, 0);
      else p.box(hl * 2 + hw * 0.6, 0.05, hw * 2 - 0.4, SOIL, x, y + 0.17, z, 0);
      if ((++n & 7) === 7 && jobs.late()) yield;
    }
    yield;
    for (const ring of BEDS) {
      const { g: kerb, cx, cz } = slab(ring, -0.2, 0.14), y = h(cx, cz);
      p.add(kerb, KERB, cx, y, cz);
      const inner = shrink(ring, 0.45), bed = slab(inner, 0.14, 0.2);
      p.add(bed.g, SOIL, bed.cx, y, bed.cz);
      kerb.dispose(); bed.g.dispose();
    }
    yield;
    // the black and yellow strips across the lanes, between the rows
    const lanes = [[-3193.7, SP[0] - D]];
    for (let k = 0; k + 1 < SP.length; k++) lanes.push([SP[k] + D, SP[k + 1] - D]);
    lanes.push([SP[6] + D, -3065.1]);
    for (const z of BUMPS) for (const [x0, x1] of lanes) for (let x = x0 + 0.3, i = 0; x < x1 - 0.3; x += 0.5, i++) p.box(0.5, 0.05, 0.32, i & 1 ? 0xd7b62f : 0x1e1f22, x + 0.25, h(x, z) + 0.025, z, 0);
    yield;
    // the trolley shelters: a clear roof on posts, the trolleys pushed together under it, the green board at the end
    for (const [x0, x1, z0, z1] of TROLLEYS) {
      const x = (x0 + x1) / 2, z = (z0 + z1) / 2, y = h(x, z), lx = x1 - x0, lz = z1 - z0;
      p.box(lx, 0.07, lz, 0x9db2be, x, y + 2.3, z, 0);
      for (const dx of [-lx / 2 + 0.1, lx / 2 - 0.1]) for (const dz of [-lz / 2 + 0.1, lz / 2 - 0.1]) p.box(0.08, 2.3, 0.08, 0x7d8288, x + dx, y + 1.15, z + dz, 0);
      for (let d = -lx / 2 + 0.9; d < lx / 2 - 0.5; d += 1.1) p.box(0.55, 0.95, lz - 1.2, 0xb9bdc2, x + d, y + 0.55, z, 0);
      p.box(lx, 0.5, 0.05, 0x2f8f4f, x, y + 2.0, z - lz / 2, 0);
    }
    // the canopy: a pale slab, and its underside lit like a ceiling (a face that looks down would be black at dusk)
    {
      const { g: top, cx, cz } = slab(CANOPY, 0, 0.3);
      p.add(top, 0xcfcfca, cx, CANOPY_Y, cz);
      const under = new THREE.BufferGeometry(), q = CANOPY.map(([x, z]) => [x - cx, 0, z - cz]);
      under.setAttribute('position', new THREE.Float32BufferAttribute([...q[0], ...q[1], ...q[2], ...q[0], ...q[2], ...q[3]], 3));
      under.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
      p.add(under, 0xa9aaa7, cx, CANOPY_Y - 0.01, cz);
      under.dispose(); top.dispose();
    }
    // the glass pylon by the road: three sides, the sign's white band at its top
    {
      const [x, z] = TOTEM, y = h(x, z);
      p.add(new THREE.CylinderGeometry(3.1, 3.1, 11.5, 3), 0x2d3f4c, x, y + 5.75, z, 0.5);
      p.add(new THREE.CylinderGeometry(3.16, 3.16, 2.4, 3), 0xe9e9e6, x, y + 12.7, z, 0.5);
      p.add(new THREE.CylinderGeometry(3.2, 3.2, 0.5, 3), 0x8a8f95, x, y + 0.25, z, 0.5);
    }
    yield;
    // the forecourt: the terrace's wall and rail by the walk, the hedge beds' soil, the flag poles
    {
      const ty = h(-3050, 4606) + 0.05;
      for (const [a, b] of [[[-3053.9, 4595], [-3053.9, 4606.5]], [[-3053.9, 4606.5], [-3053.9, 4618]], [[-3053.9, 4618], [-3052.6, 4624.5]], [[-3053.9, 4595], [-3045.2, 4595]]]) {
        A.bar(a, b, 0.3, -1.6, 0.12, 0xbdbbb5, ty);
        A.bar(a, b, 0.05, 0.95, 1.0, 0x9aa0a6, ty);
        const steps = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.9));
        for (let i = 0; i <= steps; i++) p.box(0.05, 0.9, 0.05, 0x9aa0a6, a[0] + (b[0] - a[0]) * i / steps, ty + 0.55, a[1] + (b[1] - a[1]) * i / steps, 0);
      }
      // the hedge beds under the forecourt's hedge and the long one by the road: dark soil (their hedges are leafy lumps)
      p.box(2.3, 0.05, 9.5, SOIL, -3055.3, h(-3055.3, 4600.2) + 0.03, 4600.2, 0);
      for (let z = 4521; z < 4593; z += 9) { const zb = Math.min(4593, z + 9); p.box(2.6, 0.06, zb - z, SOIL, -3055.1, h(-3055.1, (z + zb) / 2) + 0.03, (z + zb) / 2, 0); }
    }
    POLES.forEach(([x, z], i) => {
      const y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.045, 0.07, 9, 8), 0xd4d7da, x, y + 4.5, z);
      p.box(0.03, 2.6, 0.95, FLAGS[i], x, y + 7.6, z + 0.5, 0);
    });
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: UK_CARS.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![[-3180, 4530], [-3070, 4530], [-3120, 4620], [-3050, 4650], [-3060, 4730], [-3200, 4575]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'ulemiste keskus car park');
    },
  };
}
