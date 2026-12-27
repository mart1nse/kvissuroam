// Pärnu old town (Martin, 5 Dec 2026: "high definition replicas of the top10"): Tallinn Gate, the Red Tower, St
// Catherine's and St Elizabeth's churches and the town hall, from the Land Board's oblique air photos of 2023 and
// 2024 (measured, never pasted). The map's own blocks keep their shape and get their colours; painted bays and the
// parts the blocks lack go on them (see beach.js for the kit):
//   - Tallinn Gate: the white gate house under its red roof, both fronts with pilasters, pediment and the dark arch (in the
//     preview Blender's, marksfine.js: the round gable to the moat, the iron gate);
//   - Red Tower: limewashed white, red cone, window slits, door, vane;
//   - St Catherine's: pale walls, green roofs, the onion domes with crosses, arched windows;
//   - St Elizabeth's: red walls with white pilasters and tall arched windows, the white tower with its louvres;
//   - the town hall in its yellow.
// Each builds in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { kit, BAYS } from './beach.js';
import { DRIVE_IN, PRN_PREVIEW } from '../../city.js';
import { layGate, gateCut } from './marksfine.js';
import { askPage, bakedPage, pageMaterial } from './blend.js';

const SQ = '5_4', X0 = 2400, Z0 = 1760;
const RED = 0xc4796b, GREEN = 0x86b596, LIME = 0xf1eee6, DARK = 0x3d4350, GOLD = 0xd9c27a;

export function oldTownWalls(walls) {
  addHouseColours(walls, SQ, X0, Z0, [
    ...[[2645, 2233], ...(PRN_PREVIEW ? [[2640.1, 2239.6], [2651.7, 2225.1]] : [])].map(([x, z]) => ({ base: 277, x, z, wall: 0xebe8e1, roof: RED, reach: 18, plain: true, ...(PRN_PREVIEW && { cut: gateCut }) })),
    { base: 485, x: 2817, z: 2049, wall: 0xf2ecd9, roof: GREEN, reach: 20, plain: true },
    { base: 407, x: 2950, z: 2218, wall: 0xd9a694, roof: 0xc98a72, reach: 28, plain: true },
    { base: 480, x: 2894, z: 2024, wall: 0xeedfa6, roof: RED, reach: 24 },
  ]);
  addHouseColours(walls, '6_4', 3040, 1760, [{ base: 551, x: 3109, z: 2069, wall: LIME, roof: RED, reach: 9, plain: true }]);
}

const gateFront = (w, a0, a1) => (P) => {
  P.r(0, 0, w, 0.6, '#d3d0c8');
  for (const x of [0.45, a0 - 1.25, a1 + 0.75, w - 0.95]) { P.r(x, 0.6, x + 0.5, 8.3, '#f8f6f1'); P.r(x - 0.08, 7.95, x + 0.58, 8.3, '#ffffff'); P.r(x - 0.08, 0.6, x + 0.58, 0.95, '#ffffff'); }
  P.r(0, 8.3, w, 9.3, '#f8f6f1'); P.r(0, 9.14, w, 9.3, '#cfccc4'); P.r(0, 8.3, w, 8.4, '#cfccc4');
  P.poly([[0.5, 9.5], [w - 0.5, 9.5], [w / 2, 11.5]], '#f8f6f1'); P.line(0, 9.3, w / 2, 11.8, '#d6d3cb', 0.18); P.line(w, 9.3, w / 2, 11.8, '#d6d3cb', 0.18);
  const m = (a0 + a1) / 2, r = (a1 - a0) / 2;
  P.arc(m, 4.3, r + 0.3, '#f8f6f1', Math.PI, Math.PI * 2); P.r(a0 - 0.3, 0, a1 + 0.3, 4.3, '#f8f6f1');
  P.arc(m, 4.3, r, '#343945', Math.PI, Math.PI * 2); P.r(a0, 0, a1, 4.3, '#343945');
  P.r(a0, 0, a1, 0.12, '#8d8a92');
};
Object.assign(BAYS, {
  gsw: [13.5, 11.8, '#ebe8e1', gateFront(13.5, 4.95, 8.55), 30],
  gne: [8.7, 11.5, '#ebe8e1', gateFront(8.7, 2.7, 6.0), 30],
  gside: [4.8, 9.0, '#ebe8e1', (P) => { P.r(0, 0, 4.8, 0.6, '#d3d0c8'); P.win(1.8, 3.2, 3.0, 5.0, { frame: '#fbfaf6', glass: '#4f6276', bars: 1, rails: 1, surround: 0.12, sc: '#f8f6f1' }); P.r(0, 8.6, 4.8, 9.0, '#f8f6f1'); }, 30],
  // St Catherine's: an arched window between flat white pilasters
  karch: [3.2, 9.6, '#f2ecd9', (P) => {
    P.r(0, 0, 3.2, 0.9, '#cdc8ba'); P.r(0, 0.9, 0.3, 9.0, '#fbf8ee'); P.r(2.9, 0.9, 3.2, 9.0, '#fbf8ee'); P.r(0, 9.0, 3.2, 9.6, '#fbf8ee'); P.r(0, 8.95, 3.2, 9.05, '#d8d2c0');
    P.arc(1.6, 6.0, 0.78, '#fbf8ee', Math.PI, Math.PI * 2); P.r(0.82, 2.9, 2.38, 6.0, '#fbf8ee');
    P.arc(1.6, 6.0, 0.6, '#4a5566', Math.PI, Math.PI * 2); P.r(1.0, 3.05, 2.2, 6.0, '#4a5566');
    P.r(1.57, 3.05, 1.63, 6.6, '#e8e4d6'); P.r(1.0, 4.5, 2.2, 4.56, '#e8e4d6'); P.arc(1.6, 7.9, 0.34, '#fbf8ee'); P.arc(1.6, 7.9, 0.22, '#4a5566');
  }, 30],
  // St Elizabeth's: a tall arched window in the red wall between white pilasters
  earch: [3.4, 13.6, '#d9a694', (P) => {
    P.r(0, 0, 3.4, 1.3, '#b9b0a6'); P.r(0, 1.3, 0.36, 12.6, '#f6f1e8'); P.r(3.04, 1.3, 3.4, 12.6, '#f6f1e8'); P.r(0, 12.6, 3.4, 13.6, '#f6f1e8'); P.r(0, 12.55, 3.4, 12.68, '#cfc6b8');
    P.arc(1.7, 9.2, 0.98, '#f6f1e8', Math.PI, Math.PI * 2); P.r(0.72, 3.5, 2.68, 9.2, '#f6f1e8');
    P.arc(1.7, 9.2, 0.8, '#454f60', Math.PI, Math.PI * 2); P.r(0.9, 3.7, 2.5, 9.2, '#454f60');
    P.r(1.67, 3.7, 1.73, 10.0, '#ddd6ca'); for (const y of [5.0, 6.4, 7.8, 9.2]) P.r(0.9, y, 2.5, y + 0.05, '#ddd6ca');
  }, 28],
  ewest: [5.5, 13.6, '#f6f1e8', (P) => {
    P.r(0, 0, 5.5, 1.3, '#c9c2b6'); P.r(0, 12.6, 5.5, 13.6, '#fffdf7'); P.r(0, 12.55, 5.5, 12.68, '#cfc6b8');
    P.arc(2.75, 8.2, 0.8, '#454f60', Math.PI, Math.PI * 2); P.r(1.95, 4.6, 3.55, 8.2, '#454f60'); P.r(2.72, 4.6, 2.78, 9.0, '#ddd6ca'); P.r(1.95, 6.4, 3.55, 6.45, '#ddd6ca');
  }, 24],
});

// an onion dome on its neck with a cross, its widest part r wide, its foot at y
function onion(K, x, y, z, r, hex) {
  const pts = [[0.55, 0], [0.62, 0.25], [1.0, 0.75], [0.95, 1.15], [0.62, 1.6], [0.25, 2.0], [0.06, 2.45], [0, 2.6]].map(([a, b]) => new THREE.Vector2(a * r, b * r));
  K.p.add(K.keep(new THREE.LatheGeometry(pts, 10)), hex, x, y, z);
  K.p.box(0.07 * r + 0.04, r * 1.1, 0.07 * r + 0.04, GOLD, x, y + r * 3.1, z); K.p.box(r * 0.55, 0.07 * r + 0.04, 0.07 * r + 0.04, GOLD, x, y + r * 3.3, z);
}

function* gate(world, group, shadows) {
  const K = kit(world, group, shadows, {}), { p, face } = K, G = 0.8;
  const SW = [-0.62, 0.79], NE = [0.62, -0.79], NW = [-0.79, -0.62], SE = [0.79, 0.62];
  const page = PRN_PREVIEW ? yield* bakedPage('marks') : null;       // (its two fronts Blender's in the preview: marksfine.js)
  if (page) yield* layGate(page, group, pageMaterial(page, { shine: shadows }), { shadows, phone: !shadows });
  else {
    face([2634.8, 2235.4], [2645.4, 2243.8], SW, G, 'gsw', [[0, 0], [13.5, 0], [13.5, 9.3], [6.75, 11.8], [0, 9.3]]);
    face([2648.2, 2222.4], [2655.1, 2227.8], NE, G, 'gne', [[0, 0], [8.7, 0], [8.7, 9.3], [4.35, 11.5], [0, 9.3]]);
  }
  face([2645.4, 2243.8], [2651.4, 2236.2], SE, G, 'gside'); face([2649.6, 2234.8], [2655.1, 2227.8], SE, G, 'gside');
  face([2634.8, 2235.4], [2640.8, 2227.8], NW, G, 'gside'); face([2642.8, 2229.3], [2648.2, 2222.4], NW, G, 'gside');
  // the cobbled way up to the arch on the town side and two bollards
  for (const s of [-1, 1]) p.box(0.3, 0.9, 0.3, 0x6d6f78, 2651.65 + NE[0] * 2 + SE[0] * 2.4 * s, world.heightAt(2653, 2223) + 0.45, 2225.1 + NE[1] * 2 + SE[1] * 2.4 * s);
  yield* K.finish();
}

function* redTower(world, group, shadows) {
  const K = kit(world, group, shadows), { p, drum } = K, c = [3108.9, 2069.05], R = 5.06, g = world.heightAt(c[0], c[1] + 7);
  const at = (deg, r = R) => { const t = (deg * Math.PI) / 180; return [c[0] + Math.sin(t) * r, c[1] + Math.cos(t) * r, t]; };
  for (const [deg, y] of [[20, 9.5], [110, 8.6], [200, 9.8], [290, 8.9], [65, 12.4], [245, 12.2], [155, 6.4], [335, 6.6]]) { const [x, z, t] = at(deg); p.box(0.55, 0.95, 0.16, DARK, x, y, z, t); p.box(0.75, 0.1, 0.2, 0xdedad0, x, y - 0.55, z, t); }
  { const [x, z, t] = at(170); p.box(1.3, 2.3, 0.16, 0x6b4a3c, x, g + 1.15, z, t); p.box(1.6, 0.14, 0.3, 0xdedad0, x, g + 2.4, z, t); }
  drum(c, [0, 1], R + 0.02, g - 0.3, g + 0.9, 0xd9d4c8, { open: true, arc: Math.PI * 2, seg: 18 });       // the stone foot
  p.box(0.08, 2.2, 0.08, 0x3c3f46, c[0], 21.2, c[1]); p.box(0.7, 0.3, 0.04, 0x3c3f46, c[0] + 0.4, 21.9, c[1]);
  yield* K.finish();
}

function* katariina(world, group, shadows) {
  const K = kit(world, group, shadows, {}), { p, face } = K, G = 2.9, N = [-0.09, -0.99], S = [0.09, 0.99], E = [0.99, -0.09], W = [-0.99, 0.09];
  face([2805.2, 2045.4], [2814.9, 2044.5], N, G, 'karch'); face([2814.6, 2041.3], [2824.2, 2040.4], N, G, 'karch');
  face([2816.8, 2058.0], [2825.4, 2057.2], S, G, 'karch'); face([2828.4, 2043.2], [2829.3, 2052.9], E, G, 'karch');
  face([2805.2, 2045.4], [2806.2, 2055.9], W, G, 'karch');
  p.box(0.16, 3.0, 1.7, 0x5a4636, 2805.55, G + 1.5, 2050.6, -0.09);                   // the west door
  yield;
  onion(K, 2819.4, 20.6, 2051.5, 2.9, GREEN);                                        // the great dome over the crossing
  onion(K, 2808.7, 30.9, 2049.9, 1.7, GREEN);                                        // the bell tower's, on its top
  for (const [x, z] of [[2815.6, 2045.6], [2823.6, 2044.9], [2816.6, 2056.6], [2824.4, 2056.0]]) onion(K, x, 16.4, z, 0.95, GREEN);
  yield* K.finish();
}

function* elisabeth(world, group, shadows) {
  const K = kit(world, group, shadows, {}), { p, face } = K, G = 2.1, N = [-0.08, -1], S = [0.08, 1], E = [1, -0.08], W = [-1, 0.08];
  face([2944.0, 2202.9], [2960.8, 2201.5], N, G, 'earch'); face([2934.2, 2203.8], [2944.0, 2202.9], N, G, 'earch');
  face([2966.8, 2205.2], [2967.4, 2213.2], E, G, 'earch'); face([2960.8, 2201.5], [2966.8, 2205.2], [0.54, -0.84], G, 'earch'); face([2962.7, 2218.0], [2967.4, 2213.2], [0.72, 0.69], G, 'earch');
  face([2945.4, 2219.6], [2946.9, 2237.8], W, G, 'earch'); face([2946.9, 2237.8], [2958.5, 2236.9], S, G, 'earch'); face([2961.8, 2224.9], [2962.7, 2236.6], E, G, 'earch');
  face([2935.5, 2220.4], [2944.8, 2219.6], S, G, 'earch');
  yield;
  // the west front and the tower over it: white, the door, the louvres and the clock under the spire
  face([2934.2, 2203.8], [2935.5, 2220.4], W, G, 'ewest');
  const t = [2937.4, 2211.3], yaw = -0.08;
  p.box(5.9, 15.2, 5.0, 0xf6f1e8, t[0], 23.6, t[1], yaw);
  p.box(6.2, 0.35, 5.3, 0xfffdf7, t[0], 31.2, t[1], yaw); p.box(6.1, 0.3, 5.2, 0xfffdf7, t[0], 23.3, t[1], yaw);
  for (const [dx, dz, w, d] of [[-2.98, 0, 0.1, 1.5], [2.98, 0, 0.1, 1.5], [0, -2.53, 1.5, 0.1], [0, 2.53, 1.5, 0.1]]) {
    p.box(w, 2.6, d, DARK, t[0] + dx, 27.6, t[1] + dz, yaw); p.box(w * 0.99 + (w < 1 ? 0.02 : 0), 1.2, d * 0.99 + (d < 1 ? 0.02 : 0), 0xe9e2d2, t[0] + dx * 1.004, 24.6, t[1] + dz * 1.004, yaw);
  }
  p.box(0.16, 3.4, 2.0, 0x5a4636, 2934.72, G + 1.7, 2212.1, yaw);
  p.box(0.08, 2.4, 0.08, GOLD, t[0], 38.0, t[1]); p.box(0.9, 0.08, 0.08, GOLD, t[0], 38.5, t[1]);
  yield* K.finish();
}

const SITES = [
  { name: 'tallinn gate', at: [2645, 2233], build: gate },
  { name: 'red tower', at: [3109, 2069], build: redTower },
  { name: 'katariina', at: [2817, 2049], build: katariina },
  ...(DRIVE_IN ? [] : [{ name: 'elisabeth', at: [2950, 2218], build: elisabeth }]),        // (halls.js has the church, its doors open)
];

export function createOldTown(scene, world, { shadows = true } = {}) {
  const sites = SITES.map((s) => ({ ...s, built: false }));
  if (PRN_PREVIEW) { const prev = world.signSkip; world.signSkip = (x, z) => Math.hypot(x - 2640, z - 2240) < 8 || (prev ? prev(x, z) : false); }   // (the café's board lay across the gate's pilaster)
  return {
    info: () => sites.map((s) => [s.name, s.built]),
    update(car) {
      if (!car) return;
      if (PRN_PREVIEW && Math.hypot(car.x - 2645, car.z - 2233) < 700) askPage('marks');
      for (const s of sites) {
        if (s.built || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 450 || !world.ready(...s.at)) continue;
        s.built = true;
        const group = still(new THREE.Group());
        scene.add(group);
        jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
