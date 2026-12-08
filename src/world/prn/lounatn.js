// Pärnu south of the Kesklinna bridge, batch 3 (Martin, 8 Dec 2026, kaardista): Lõuna tn's north side from the hostel
// to Nikolai, from his Street View shots (May 2023, July 2019) and the Land Board's oblique air photos of 2023 and 2024
// (measured, never pasted):
//   - Lõuna 4: the small yellow wooden house behind a white picket fence; Lõuna 6: the long pale yellow wooden house;
//   - Lõuna 8 on the Vee corner: three storeys of dark brown boards with white windows;
//   - Lõuna 10 across Vee: the old roughcast house with its arched window high in the gable to the street, and the long
//     low wing up Vee (Vee 12);
//   - Lõuna 12: the light blue wooden house of three storeys; the small green one, and the yellow ones (Lõuna 14, 16);
//   - Lõuna 18: white, behind the brown board fence and the clipped hedge along the pavement to Nikolai;
//   - south of the street: Nikolai 17 (white under a red roof) and the low white rail along the ice rink.
// Walls are painted a wall at a time through skinHouses (14 px a metre), the fences in one plain-colour mesh, when the car
// comes within 420 m. Window counts are fitted to each wall (guessed where no shot shows the wall).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { PARNU } from '../../city.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import * as plant from '../plantings.js';

const SQ = '5_4', SX = 2400, SZ = 1760;
// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 365, base: 354, base: 332, base: 325, base: 337, base: 362, base: 369, base: 385, base: 395, base: 349)
const RED = 0xa86a58, GREY = 0x7d8085;
const GLASS = '#5a6a7c';

export function lounaWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 14) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, SQ, SX, SZ, [
    e(365, 2771, 2283, 0xe2d08c, 0x8a8f96, 8),            // Lõuna 4
    e(354, 2780, 2280, 0xe9dea0, RED), e(354, 2793, 2266, 0xe9dea0, RED),           // Lõuna 6
    e(332, 2808, 2274, 0x82644a, GREY, 12),                // Lõuna 8
    e(325, 2833, 2274, 0xdedad1, RED, 10),                 // Lõuna 10
    e(337, 2836, 2236, 0xdedad1, RED), e(337, 2836, 2256, 0xdedad1, RED),           // Vee 12
    e(332, 2848, 2272, 0xa8c2d6, RED, 12),                 // Lõuna 12
    e(362, 2870, 2265, 0x80a87a, 0x6f7378, 16),            // the green house
    e(369, 2878, 2250, 0xdecc8c, RED), e(369, 2893, 2265, 0xdecc8c, RED),           // Lõuna 14
    e(385, 2894, 2262, 0xdecc8c, RED, 14),                 // Lõuna 16
    e(395, 2910, 2250, 0xece8de, RED, 16),                 // Lõuna 18
    e(349, 2914, 2314, 0xe7e2d8, RED, 18),                 // Nikolai 17
  ]);
}
// the hedge behind Lõuna 18's board fence (the map's own leafy lumps, built with the map square)
if (PARNU) { plant.hedge([[2884.5, 2276.6], [2895.5, 2275.8]], 1.6, 1.0); plant.hedge([[2900.5, 2275.4], [2932.5, 2273.0]], 1.6, 1.0); }

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// A wooden house: boards, white corner boards and window surrounds, a band between the storeys, a window in the gable
function wood(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = W.nz > 0.9;
    P.boards(0, P.y0, len, P.y1, o.rgb, 0.16, !!o.upright);
    P.weather(0, P.y0, len, P.y1, 0.1, Math.round(W.mid[0]));
    const win = { frame: o.trim, glass: GLASS, T: true, surround: 0.11, sc: o.trim, sill: 0.08 };
    if (raised) { if (P.y1 - W.foot > 1.4 && len > 1.6) P.win(len / 2 - 0.45, W.foot + 0.35, len / 2 + 0.45, Math.min(P.y1 - 0.25, W.foot + 1.5), win); return; }
    P.r(0, P.y0, len, 0.55, o.plinth || '#8f8a82');
    P.r(0, 0.55, 0.2, top, o.trim); P.r(len - 0.2, 0.55, len, top, o.trim);
    const m = n(len - 0.8, o.pitch), door = street && len > 8 ? Math.min(m - 1, Math.floor(m * 0.6)) : -1;
    o.rows.forEach((y, f) => {
      if (y + o.wh > top - 0.3) return;
      if (f > 0) P.r(0, y - 0.45, len, y - 0.32, o.trim);
      for (let k = 0; k < m; k++) {
        const x = 0.4 + ((k + 0.5) * (len - 0.8)) / m;
        if (f === 0 && k === door) { P.door(x - 0.5, x + 0.5, 2.2, o.door || '#6b5646', { frame: o.trim, panels: 2, light: 0.4 }); continue; }
        P.win(x - o.ww / 2, y, x + o.ww / 2, y + o.wh, win);
      }
    });
    P.r(0, top - 0.25, len, top, o.trim);
    if (P.y1 > top + 1.6 && len < 16) {                                 // a window in the gable
      const y = top + Math.min(1.0, (P.y1 - top) * 0.25);
      P.win(len / 2 - o.ww / 2, y, len / 2 + o.ww / 2, Math.min(P.y1 - 0.6, y + o.wh), win);
    }
  };
}

// A plastered house: smooth or roughcast, window surrounds, a cornice; `arch` puts the arched window high in the street gable
function plaster(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = W.nz > 0.9;
    P.r(0, P.y0, len, P.y1, o.wall);
    P.weather(0, P.y0, len, P.y1, o.rough ? 0.22 : 0.1, Math.round(W.mid[0] + W.mid[1]));
    const win = { frame: '#f6f4ee', glass: GLASS, T: true, surround: 0.1, sc: o.trim, sill: 0.08 };
    if (raised) { if (P.y1 - W.foot > 1.4 && len > 1.6) P.win(len / 2 - 0.45, W.foot + 0.35, len / 2 + 0.45, Math.min(P.y1 - 0.25, W.foot + 1.5), win); return; }
    P.r(0, P.y0, len, 0.7, o.plinth);
    const m = n(len - 0.6, o.pitch), door = street && len > 7 ? Math.floor(m / 2) : -1;
    o.rows.forEach((y, f) => {
      if (y + 1.6 > top - 0.3) return;
      for (let k = 0; k < m; k++) {
        const x = ((k + 0.5) * len) / m;
        if (f === 0 && k === door) { P.door(x - 0.55, x + 0.55, 2.3, '#5f4c40', { frame: o.trim, panels: 2, light: 0.45 }); continue; }
        P.win(x - 0.58, y, x + 0.58, y + 1.6, win);
      }
    });
    P.r(0, top - 0.35, len, top, o.trim); P.r(0, top - 0.45, len, top - 0.35, 'rgba(0,0,0,0.1)');
    if (P.y1 > top + 1.6 && len < 16) {
      const y = top + (P.y1 - top) * 0.3, r = o.arch && street ? 0.62 : 0.42;
      P.r(len / 2 - r - 0.12, y - 0.12, len / 2 + r + 0.12, y + 1.1, o.trim); P.arc(len / 2, y + 1.1, r + 0.12, o.trim, Math.PI, Math.PI * 2);
      P.r(len / 2 - r, y, len / 2 + r, y + 1.1, GLASS); P.arc(len / 2, y + 1.1, r, GLASS, Math.PI, Math.PI * 2);
      P.r(len / 2 - 0.03, y, len / 2 + 0.03, y + 1.1 + r, '#f6f4ee');
    }
    if (o.posters && street && len > 8) { P.r(len * 0.08, 1.0, len * 0.08 + 0.9, 2.3, '#e7e2d6'); P.r(len * 0.08 + 0.1, 1.15, len * 0.08 + 0.8, 1.9, '#b9a6a0'); }
  };
}

const L4 = wood({ rgb: [226, 208, 140], trim: '#f4f1e6', rows: [1.1], pitch: 2.2, ww: 1.0, wh: 1.4 });
const L6 = wood({ rgb: [233, 222, 160], trim: '#f6f2e4', rows: [1.1, 4.2], pitch: 2.4, ww: 1.0, wh: 1.45 });
const L8 = wood({ rgb: [132, 102, 76], trim: '#efece4', rows: [1.2, 4.4, 7.6, 10.8], pitch: 2.4, ww: 1.1, wh: 1.6, plinth: '#6e6862', door: '#4e3f34' });
const L12 = wood({ rgb: [168, 194, 214], trim: '#f6f6f2', rows: [1.3, 4.4, 7.5], pitch: 2.5, ww: 1.1, wh: 1.6 });
const GREEN = wood({ rgb: [128, 168, 122], trim: '#f4f2ea', rows: [1.1], pitch: 2.3, ww: 1.0, wh: 1.4 });
const YELLOW = wood({ rgb: [222, 204, 140], trim: '#f6f2e4', rows: [1.2, 4.3], pitch: 2.4, ww: 1.05, wh: 1.5 });
const L10 = plaster({ wall: '#dedad1', trim: '#efece6', plinth: '#a7a299', rows: [1.2, 4.4], pitch: 2.6, rough: true, arch: true, posters: true });
const L18 = plaster({ wall: '#ece8de', trim: '#f8f6f0', plinth: '#a9a49a', rows: [1.3, 4.6], pitch: 2.6 });
const N17 = plaster({ wall: '#e7e2d8', trim: '#f6f3ec', plinth: '#a29d93', rows: [1.3, 4.6], pitch: 2.7 });

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the white picket fence in front of Lõuna 4's garden
  {
    const z = 2287.4, x0 = 2760.2, x1 = 2767.6;
    for (const y of [0.35, 0.85]) K.bar([x0, h(x0, z) + y, z], [x1, h(x1, z) + y, z], 0.04, 0xeeece6);
    for (let x = x0 + 0.06; x < x1; x += 0.15) { const g = h(x, z); K.box(x, z, g - 0.05, g + 1.05, 0.08, 0.025, 0, 0xf4f2ec, 0xf4f2ec); }
    for (const x of [x0, x1]) { const g = h(x, z); K.box(x, z + 0.05, g - 0.1, g + 1.15, 0.1, 0.1, 0, 0xe6e3dc, 0xe6e3dc); }
  }
  yield;
  // Lõuna 18's brown board fence along the pavement, its posts, the gap for the drive
  {
    const runs = [[[2884.3, 2277.4], [2896.0, 2276.6]], [[2900.2, 2276.3], [2932.8, 2273.9]]];
    for (const [p, q] of runs) {
      const g = Math.min(h(...p), h(...q));
      K.wall(p, q, g - 0.2, g + 1.25, 0x93695a); K.wall(q, p, g - 0.2, g + 1.25, 0x86604f);
      const l = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.round(l / 2.4));
      for (let i = 0; i <= k; i++) { const f = i / k, x = p[0] + (q[0] - p[0]) * f, z = p[1] + (q[1] - p[1]) * f, gp = h(x, z); K.box(x, z, gp - 0.1, gp + 1.4, 0.12, 0.12, 0, 0x7a5646, 0x7a5646); }
      K.bar([p[0], g + 1.28, p[1]], [q[0], g + 1.28, q[1]], 0.05, 0x7a5646);
    }
  }
  yield;
  // the low white rail along the ice rink, south of the street
  {
    const z = 2297.6, x0 = 2832, x1 = 2889;
    for (const y of [0.45, 1.0]) K.bar([x0, h(x0, z) + y, z], [x1, h(x1, z) + y, z], 0.035, 0xe9e8e3);
    for (let x = x0; x <= x1 + 0.1; x += 2.5) { const g = h(x, z); K.post(x, z, g - 0.1, g + 1.05, 0.04, 0xdedcd6, 5); }
  }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 600; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, base, x, z, r, only) => ({ name, sec: SQ, base, at: [x, z], r, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'louna west', ppm: 14, at: [2800, 2275], need: [[2771, 2283], [2833, 2274]], build: parts, fronts: [
    F('louna 4', 365, 2771, 2283, 6, L4),
    F('louna 6', 354, 2787, 2272, 17, L6),
    F('louna 8', 332, 2808, 2274, 13, L8),
    F('louna 10', 325, 2833, 2274, 10, L10),
    F('vee 12', 337, 2836, 2248, 21, L10),
    F('louna 12', 332, 2849, 2273, 12, L12),
  ] },
  { name: 'louna nikolai', ppm: 14, at: [2895, 2275], need: [[2870, 2265], [2914, 2314]], fronts: [
    F('green house', 362, 2870, 2265, 16, GREEN),
    F('louna 14', 369, 2886, 2258, 18, YELLOW),
    F('louna 16', 385, 2894, 2262, 14, YELLOW),
    F('louna 18', 395, 2910, 2249, 17, L18),
    F('nikolai 17', 349, 2914, 2314, 18, N17),
  ] },
];

export function createLounaTn(scene, world, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    update(car) {
      if (!car) return;
      for (const [i, s] of SITES.entries()) {
        if (built[i] || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 420 || !world.ready(...s.at) || !s.need.every((q) => world.ready(...q))) continue;
        built[i] = true;
        const group = still(new THREE.Group());
        scene.add(group);
        if (s.fronts) skinHouses(world, group, s.fronts, { label: 'prn ' + s.name, shadows, ppm: s.ppm || 16, far: s.ppm || 16 });
        if (s.build) jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
