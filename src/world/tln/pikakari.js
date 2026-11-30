// The end of Paljassaare tee at Pikakari beach, where the road stops at the sea and Tallinn's car people park up
// for the evening (Martin, 30 Nov 2026, on the list of Tallinn's car places: "very nice expert detailing to all
// these areas based on ortos mapillary etc. Tone of the tarmac, lines, facades kerbstones everything"). Tallinn only.
//
//  - The beach car park: old grey tarmac with its three rows of bays (18 by the north kerb and the two blue ones,
//    a double row of 18 with a crossed-out box at either end, 23 slanting along the hedge), the pale concrete at
//    its east end on the way to the pier, the timber rails round it, the three bottle banks, the two blue cabins.
//  - The overflow yard south of it: concrete grass grids inside timber rails, and the slip down to the water.
//  - The gravel car park by the roundabout: crushed limestone, the row of 18 concrete blocks along its field side,
//    the low wall on the shore side, the crossing over its mouth.
//  - The roundabout: the full width of its carriageway, the sett apron, the flower bed in the middle.
//  - The avenue between them: the globe willows of its west side and the few of its east side, the timber rail,
//    the lamps.
//
// Measured on the Land Board's 2025 air photo at 10 cm a pixel (nothing of it is pasted): the car park's bay lines
// from brightness profiles in the rows' own frames (the middle row leans 1.4 degrees against the north one, the
// south row 10.5), the kerbs, the rails, the blocks. Surfaces and furniture from street photos of 2022 and 2024.
// By eye only: the willows' places (a crown's middle, to a metre or two), the lamps (where a mast's shadow
// starts). Parked cars: PK_CARS (src/world/parked.js). Built in small steps through the work queue when the car
// comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { canvasTex } from '../arhitekti.js';
import { LOOK } from '../groundlook.js';
import { inRing, boxOf } from './culture.js';

// L: the car park's frame, u east along its north kerb, v south. S: its south row's, u along the hedge.
const L = frame([-7090, -1040], [0.99995882, -0.00907559]);
const S = frame(L.at(12, 42), [0.981627, -0.190809]);
const CENTRE = [-7100, -950];
const lp = (list) => list.map(([u, v]) => L.at(u, v));

// ---------------------------------------------------------------- the ground
const LOT = [...lp([[3.0, 2.3], [69.2, 2.3], [69.2, 10.6], [68.2, 11.4], [68.4, 32.7]]), S.at(56.2, 0.5), S.at(-4.5, 0.5),
  ...lp([[8.2, 36.5], [-4, 40.6], [-6, 32.4], [4.5, 27.8], [5.6, 26], [5.6, 22], [4.4, 19], [4.3, 11.5], [3.8, 9.5]])];
const CONC = lp([[57.4, 2.3], [69.2, 2.3], [69.2, 10.6], [68.2, 11.4], [68.4, 24.5], [57.4, 27]]);
const BLUE = lp([[50.4, 2.5], [57.3, 2.5], [57.3, 7.6], [50.4, 7.6]]);
const YARD_UV = [[-2.3, 51], [33.5, 43.8], [51.2, 42.6], [53.2, 52.6], [51.6, 60.2], [48, 78.4], [1, 66.5], [-0.4, 62], [-1.8, 55]];
const YARD = lp(YARD_UV);
const SLIP = lp([[52.6, 53.6], [72, 56.0], [80, 57.2], [80, 63.4], [72, 62.3], [51.8, 59.9]]);
// the gravel car park: its tarmac mouth on the avenue (reaching into the road's own tarmac), the gravel behind it
const APRON = [[-7150.5, -884.6], [-7141.8, -908.9], [-7131.5, -907], [-7127.5, -905.3], [-7129.5, -884]];
const GRAVEL = [[-7128, -905.6], [-7122, -901.6], [-7086.5, -874.5], [-7084, -871.5], [-7085.5, -868.5], [-7098, -848.5], [-7103, -852.5], [-7111.5, -850], [-7121.5, -855.5], [-7126.5, -862],
  [-7128.2, -871], [-7130.3, -879], [-7131, -884.3]];
// (what the map itself has there, a little wider on the shore side: taken off first)
const GRAVEL_MAP = [[-7111.3, -848.8], [-7119.3, -856.7], [-7121.5, -860.5], [-7124.1, -871.2], [-7126.7, -879.3], [-7129.1, -883], [-7131.2, -884.7], [-7135.2, -886.3], [-7139.9, -886.8], [-7143.7, -886.1],
  [-7145.6, -884.6], [-7139.7, -908.9], [-7138.3, -907.1], [-7136.9, -906.3], [-7126.4, -903.2], [-7122, -901.4], [-7086.1, -875.3], [-7080.2, -869.7], [-7082, -865.6], [-7099.5, -841.7], [-7105.6, -847.2]];
// the roundabout: its middle, the flower bed, the sett apron, the carriageway's outer kerb
const RB = { c: [-7165.8, -868.2], bed: 4.3, apron: 7.7, out: 13.3 };
const disc = ([x, z], r, n = 40) => Array.from({ length: n }, (_, k) => [x + Math.cos((k / n) * Math.PI * 2) * r, z + Math.sin((k / n) * Math.PI * 2) * r]);
// tones as roadtex.js reads them: brightness, warmth (128 neutral), then 31..87 smooth hand-laid tarmac, 255 setts
const TONE = { old: 'rgb(186,131,44)', concrete: 'rgb(206,137,44)', blue: 'rgb(222,78,50)', mend: 'rgb(150,128,50)', fresh: 'rgb(152,128,52)', setts: 'rgb(176,130,255)', gravel: 'rgb(200,128,0)' };

const AREAS = [LOT, YARD, SLIP, APRON, GRAVEL].map((r) => ({ r, box: boxOf([r]) }));
const inArea = (x, z) => AREAS.some(({ r, box }) => x > box[0] && x < box[2] && z > box[1] && z < box[3] && inRing(r, x, z));
// (for the tyres' grip and sound: the map's 1 m surface cells, before the map squares load)
if (TALLINN) {
  surfaceArea(GRAVEL_MAP, SURFACE.GRASS);
  for (const r of [LOT, YARD, SLIP, APRON]) surfaceArea(r, SURFACE.PAVED);
  surfaceArea(GRAVEL, SURFACE.GRAVEL);
  surfaceArea(disc(RB.c, RB.out, 24), SURFACE.PAVED);
}

// ---------------------------------------------------------------- the bays
// the middle row leans: its north end, middle line and south end at u
const midN = (u) => 14.5 - 0.0245 * (u - 7.5), MID_D = 5.15;
function lines() {
  const out = [], l = (a, b) => out.push([a, b]);
  for (let k = 0; k <= 18; k++) l(L.at(5.3 + 2.5 * k, 2.6), L.at(5.3 + 2.5 * k, 7.6));                    // by the north kerb,
  for (const u of [53.8, 57.3]) l(L.at(u, 2.6), L.at(u, 7.6));                                           // the two blue bays,
  for (let k = 2; k <= 20; k++) { const u = 7.5 + 2.5 * k; l(L.at(u, midN(u)), L.at(u, midN(u) + 2 * MID_D)); }   // the double row
  for (let u = 12.5; u < 57; u += 9) l(L.at(u, midN(u) + MID_D), L.at(u + 9, midN(u + 9) + MID_D));       // and its middle line,
  for (const [a, b] of [[7.5, 12.5], [57.5, 66]]) {                                                      // the crossed-out box at either end
    const p = [L.at(a, midN(a)), L.at(b, midN(b)), L.at(b, midN(b) + 2 * MID_D), L.at(a, midN(a) + 2 * MID_D)];
    l(p[0], p[1]); l(p[1], p[2]); l(p[2], p[3]); l(p[3], p[0]); l(p[0], p[2]); l(p[1], p[3]);
  }
  for (let k = 0; k <= 23; k++) l(S.at(-3 + 2.5 * k, -4.4), S.at(-3 + 2.5 * k, 0.4));                     // along the hedge
  return out;
}

// ---------------------------------------------------------------- timber rails, blocks, the shore wall
// a log on posts, knee high, round every lot (street photos of 2022 and 2024): each a line of map points
const RAILS = [
  lp([[2, 1.6], [47.5, 1.2]]), lp([[57.6, 1.3], [79, 1.3]]), [...lp([[68.3, 11.6], [68.5, 33]]), S.at(56.3, 0.9), S.at(44, 0.9)],
  lp([[-22.5, 39.4], [-10, 34.2], [-2, 31], [3.8, 28.2]]),
  lp([[-2, 54.8], [-2.5, 50.8], [33.5, 43.6], [51.4, 42.4], [53.4, 52.4]]), lp([[51.9, 60.3], [48.2, 78.7], [0.8, 66.7], [-0.6, 62.2]]),
];
// the avenue's west side: from the roundabout to the car park's hedge, 4.6 m off the road's middle
const AV = [[-7155.1, -878.1], [-7145.4, -904], [-7134.4, -946.3], [-7128.9, -963.9], [-7123.8, -976.8], [-7119, -986], [-7112.3, -993.6]];
function avenueRail() {
  const out = [];
  for (let k = 1; k < AV.length; k++) {
    const a = AV[k - 1], b = AV[k], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), n = [dz / l, -dx / l];      // (to the left going north: west)
    if (k === 1) out.push([a[0] + dx * 0.45 + n[0] * 4.7, a[1] + dz * 0.45 + n[1] * 4.7]);
    out.push([b[0] + n[0] * 4.7, b[1] + n[1] * 4.7]);
  }
  return out.slice(0, -1);
}
RAILS.push(avenueRail());
const BLOCKS = Array.from({ length: 18 }, (_, k) => [-7128.5 + (44 * k) / 17, -908.5 + (34.5 * k) / 17]);
const WALL = [[-7083.6, -869.6], [-7099.4, -844.6]];
const BANKS = [[5.4, 12.6, 0x6f9fc4], [5.5, 15.4, 0xd9c873], [5.6, 18.2, 0x79ab87]];       // the bottle banks: [u, v, colour]
const CABINS = [[67.2, 21.4], [67.2, 22.8]];
// the dark thujas between the south row and the yard, in the south row's frame: [u0, u1]
const THUJAS = [[-3, 19], [29.5, 44]];
// the darker mended patches in the lane between the rows: [u0, v0, u1, v1]
const MENDS = [[25.5, 30, 31.5, 31.5], [34, 30, 38.5, 31.2], [10, 31.5, 13.5, 33.5], [37.5, 25.2, 41.5, 27.4]];

// ---------------------------------------------------------------- trees
// globe willows (their crowns are balls, clipped by nature): the avenue's west row, the few of its east side
const WILLOWS = [[-7160.5, -891], [-7157, -899], [-7154, -908.5], [-7152.5, -917], [-7151, -925.5], [-7148.5, -933], [-7147, -941], [-7145, -948.5], [-7143, -956], [-7141, -964], [-7138.5, -971],
  [-7135.5, -978.5], [-7132, -986.5], [-7127, -993.5], [-7133, -917.5], [-7131, -924], [-7123.5, -954.5], [-7121.5, -962], [-7118.5, -976]];
function trees() {
  let seed = 5519;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  return WILLOWS.map(([x, z]) => [x, z, 6.2 + rnd() * 1.2, 7 + rnd() * 1.4, 0]);
}

// ---------------------------------------------------------------- lamps (src/world/props.js)
const LIGHT = 0, ROADLAMP = 43;
export function pkProps() {
  const out = [], bearing = (dx, dz) => (Math.atan2(dx, -dz) * 180) / Math.PI;
  // the roundabout's steel masts, each reaching toward its middle; the avenue's wooden poles, toward the road
  for (const [x, z] of [[-7146.9, -885.7], [-7150.5, -875], [-7165.8, -852.6], [-7182.6, -872.5]]) out.push([ROADLAMP, x, z, bearing(RB.c[0] - x, RB.c[1] - z), 0]);
  for (const [x, z, tx, tz] of [[-7137, -916.5, -1, -0.25], [-7129.6, -945, -1, -0.25], [-7118, -977.2, -0.9, -0.45]]) out.push([LIGHT, x, z, bearing(tx, tz), 0]);
  return out;
}

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw)
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 6203;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // a car at a map point heading (dx, dz)
  const car = ([x, z], dx, dz) => out.push([x, z, Math.atan2(dx, -dz) + (rnd() - 0.5) * 0.06, IDS[Math.floor(rnd() * IDS.length)], PAINTS[out.length % PAINTS.length]]);
  // a row of a frame: n bays w wide from a0, the cars' middles at v, nose toward +v when `nose` > 0; `share` of them taken, `most` at most
  const row = (F, a0, n, w, v, nose, share, most, lean = () => 0) => {
    let got = 0;
    for (let j = 0; j < n && got < most; j++) {
      const q = rnd(), flip = rnd() < 0.25 ? -1 : 1;
      if (q > share) continue;
      got++;
      const u = a0 + (j + 0.5) * w;
      car(F.at(u, v + lean(u)), F.V[0] * nose * flip, F.V[1] * nose * flip);
    }
  };
  row(L, 5.3, 18, 2.5, 5.2, -1, 0.42, 7);                                         // by the north kerb, nose to the lawn,
  row(L, 12.5, 18, 2.5, 2.6, -1, 0.4, 7, midN);                                   // the double row's north half
  row(L, 12.5, 18, 2.5, 7.7, 1, 0.22, 4, midN);                                   // and its south half,
  row(S, -3, 23, 2.5, -2.0, 1, 0.4, 8);                                           // along the hedge
  // the gravel car park: along its field side and by the shore wall, as they stand on the photo
  for (const [x, z, dx, dz] of [[-7124.5, -899.8, 0.3, -1], [-7110.6, -889.6, 0.62, -0.78], [-7089.5, -875.2, -0.8, -0.6], [-7089.6, -865.3, -0.75, -0.66], [-7092.4, -860.5, 0.8, 0.6], [-7097.2, -857.6, -0.8, -0.6],
    [-7124.6, -877.2, -0.7, 0.7], [-7112.5, -853.6, 0.66, 0.75]]) if (rnd() < 0.8) car([x, z], dx, dz);
  // two on the grass grids
  car(L.at(21.5, 48.3), L.U[0], L.U[1]); car(L.at(29.5, 73), -0.97, -0.24);
  return out;
}
export const PK_CARS = TALLINN ? cars() : [];

// ---------------------------------------------------------------- the ground: cover, tones, white lines
export function pkVectors(vectors) {
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // the map's lanes through the lots: no lines of their own there
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || r.nomark || !r.pts.some((p) => inArea(p[0], p[1]))) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inArea(x, z) && (!keep || keep(x, z));
  }
  over.push({ cover: '#000', outer: GRAVEL_MAP });
  for (const r of [LOT, APRON]) over.push({ cover: '#ff0', outer: r });
  over.push({ cover: '#f00', outer: SLIP }, { cover: '#00f', outer: GRAVEL });
  tone.push({ outer: LOT, tone: TONE.old }, { outer: CONC, tone: TONE.concrete }, { outer: BLUE, tone: TONE.blue }, { outer: SLIP, tone: TONE.concrete },
    { outer: APRON, tone: TONE.fresh }, { outer: GRAVEL, tone: TONE.gravel });
  for (const [u0, v0, u1, v1] of MENDS) tone.push({ outer: lp([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]), tone: TONE.mend });
  // the roundabout: the carriageway out to its real kerb, the sett apron round the bed
  over.push({ cover: '#ff0', outer: disc(RB.c, RB.out) });
  tone.push({ outer: disc(RB.c, RB.out), tone: TONE.fresh }, { outer: disc(RB.c, RB.apron), tone: TONE.setts });
  const bar = (a, b, w = 0.12) => bars.push(a[0], a[1], b[0], b[1], w, 0);
  for (const [a, b] of lines()) bar(a, b);
  // the crossing over the gravel car park's mouth: the footway's stripes, leaning with it
  for (let z = -904; z < -886.5; z += 1) { const x = -7135.5 - (z + 904) * (4 / 17); bar([x - 1.6, z], [x + 1.6, z], 0.5); }
}

// ---------------------------------------------------------------- the place
// where the yard's edge lies at u: [v0, v1]
function yardSpan(u) {
  const vs = [];
  for (let k = 0; k < YARD_UV.length; k++) {
    const a = YARD_UV[k], b = YARD_UV[(k + 1) % YARD_UV.length];
    if ((a[0] > u) !== (b[0] > u)) vs.push(a[1] + ((b[1] - a[1]) * (u - a[0])) / (b[0] - a[0]));
  }
  return vs.length < 2 ? null : [Math.min(...vs), Math.max(...vs)];
}

export function createPikakari(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the paving, nor where a willow is planted
  world.addClearing({ test: (x, z) => inArea(x, z) || WILLOWS.some((q) => Math.abs(q[0] - x) < 3.4 && Math.abs(q[1] - z) < 3.4) });
  world.addTrees(trees());
  // what stops a car: the rails, the blocks, the shore wall, the bottle banks, the cabins
  const solids = [];
  const seg = (a, b, hz) => solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, hz });
  for (const r of RAILS) for (let k = 1; k < r.length; k++) seg(r[k - 1], r[k], 0.15);
  for (const [x, z] of BLOCKS) solids.push({ x, z, yaw: 0.66, hx: 0.55, hz: 0.55 });
  seg(WALL[0], WALL[1], 0.3);
  for (const [u, v] of BANKS) { const [x, z] = L.at(u, v); solids.push({ x, z, yaw: 0, hx: 0.8, hz: 0.8 }); }
  for (const [u, v] of CABINS) { const [x, z] = L.at(u, v); solids.push({ x, z, yaw: L.YAW, hx: 0.6, hz: 0.6 }); }
  for (const [u0, u1] of THUJAS) seg(S.at(u0, 2.4), S.at(u1, 2.4), 0.7);
  world.addSolids(solids);
  // the flower bed's kerb is a step
  world.addBump({ x0: RB.c[0] - RB.bed, z0: RB.c[1] - RB.bed, x1: RB.c[0] + RB.bed, z1: RB.c[1] + RB.bed, at: (x, z) => (Math.hypot(x - RB.c[0], z - RB.c[1]) < RB.bed ? 0.15 : 0) });

  function* build() {
    const A = areaKit(world, group, { shadows }), p = A.p, h = A.h;
    // ---- the yard's grass grids: pale concrete ribs, the grass in their cells thin and dry as in spring
    const GRID = { look: LOOK.SETTS, tile: 1.6, map: canvasTex(128, 128, (g, w) => {
      g.fillStyle = 'rgb(180,176,164)'; g.fillRect(0, 0, w, w);
      let s = 77;
      const r = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
        const v = 0.86 + r() * 0.26;
        g.fillStyle = `rgb(${Math.round(134 * v)},${Math.round(152 * v)},${Math.round(104 * v)})`;
        g.fillRect(((i * 16 + (j % 2) * 8 + 3) % w), j * 16 + 3, 10, 10);
      }
    }) };
    for (let u = -2; u < 53; u += 1) {
      const a = yardSpan(u + 0.02), b = yardSpan(u + 0.98);
      if (a && b) A.pave(L, u, u + 1, Math.max(a[0], b[0]), Math.min(a[1], b[1]), GRID, 0.05);
      if (jobs.late()) yield;
    }
    yield;

    // ---- the timber rails: a post every 2.4 m, the log on top
    const POST = 0x8a8072, LOG = 0x9a8f7e;
    for (const r of RAILS) {
      A.walk(r, 2.4, ([x, z]) => p.box(0.16, 0.56, 0.16, POST, x, h(x, z) + 0.28, z));
      for (let k = 1; k < r.length; k++) {
        const a = r[k - 1], b = r[k], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 6));
        for (let j = 0; j < n; j++) A.bar([a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n], [a[0] + ((b[0] - a[0]) * (j + 1)) / n, a[1] + ((b[1] - a[1]) * (j + 1)) / n], 0.15, 0.5, 0.65, LOG);
      }
      if (jobs.late()) yield;
    }
    yield;

    // ---- the thujas behind the south row
    for (const [u0, u1] of THUJAS) { A.hedge([S.at(u0, 2.4), S.at(u1, 2.4)], 3.4, 1.9, [0.36, 0.52, 0.4]); yield; }

    // ---- the gravel car park's concrete blocks and the wall on its shore side
    const CONCRETE = 0xc2beb4;
    for (const [x, z] of BLOCKS) p.box(1.1, 0.75, 1.1, CONCRETE, x, h(x, z) + 0.3, z, 0.66);
    for (let k = 0; k < 6; k++) {
      const a = [WALL[0][0] + ((WALL[1][0] - WALL[0][0]) * k) / 6, WALL[0][1] + ((WALL[1][1] - WALL[0][1]) * k) / 6], b = [WALL[0][0] + ((WALL[1][0] - WALL[0][0]) * (k + 1)) / 6, WALL[0][1] + ((WALL[1][1] - WALL[0][1]) * (k + 1)) / 6];
      A.bar(a, b, 0.6, -0.3, 0.55, CONCRETE);
    }
    yield;

    // ---- the bottle banks (domes on drums) and the two cabins
    for (const [u, v, c] of BANKS) {
      const [x, z] = L.at(u, v), y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.78, 0.84, 1.25, 12), c, x, y + 0.62, z);
      p.add(new THREE.SphereGeometry(0.78, 12, 5, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.55, 1), c, x, y + 1.25, z);
    }
    for (const [u, v] of CABINS) {
      const y = h(...L.at(u, v));
      A.box(L, u, v, 1.15, 1.15, 0, 2.2, 0x6f9fc4, y); A.box(L, u, v, 1.25, 1.25, 2.2, 2.32, 0xe6e6e2, y); A.box(L, u - 0.58, v, 0.03, 0.7, 0.15, 1.95, 0x86aecd, y);
    }
    yield;

    // ---- the roundabout's bed: a granite kerb, soil, the low plants in their ring and the clump in the middle
    {
      const [x, z] = RB.c, y = h(x, z);
      p.add(new THREE.CylinderGeometry(RB.bed, RB.bed, 0.36, 28), 0xbdbab6, x, y, z);
      p.add(new THREE.CylinderGeometry(RB.bed - 0.22, RB.bed - 0.22, 0.06, 28), 0x6f6355, x, y + 0.19, z);
      const clump = new THREE.IcosahedronGeometry(1, 1);
      for (let k = 0; k < 11; k++) { const a = (k / 11) * Math.PI * 2; p.add(clump.clone().scale(0.62, 0.3, 0.62), k % 2 ? 0x9aa67c : 0xb9ad84, x + Math.cos(a) * 2.75, y + 0.3, z + Math.sin(a) * 2.75); }
      for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2 + 0.4; p.add(clump.clone().scale(0.5, 0.36, 0.5), 0x8d9c74, x + Math.cos(a) * 1.1, y + 0.34, z + Math.sin(a) * 1.1); }
    }
    yield;
    yield* A.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: PK_CARS.length, lines: lines().length, willows: WILLOWS.length, rails: RAILS.length, blocks: BLOCKS.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![L.at(10, 10), L.at(60, 20), L.at(25, 65), RB.c, [-7105, -875], [-7140, -935]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'pikakari');
    },
  };
}
