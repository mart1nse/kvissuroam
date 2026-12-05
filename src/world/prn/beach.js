// Pärnu beach (Martin, 5 Dec 2026: "high definition replicas of the top10"): Rannahotell, the Mud Baths with the
// Hedon spa wing, and the beach café (Rannakohvik) with its mushroom balcony, from the Land Board's oblique air
// photos of 2023 and 2024 (four sides each; measured, never pasted). The map's own blocks keep their shape and get
// their real colours with no generated windows; on them go painted bays (one small atlas a place: a bay is painted
// once and repeated along the wall) and the parts the blocks lack:
//   - Rannahotell: ribbon windows floor by floor, the glazed restaurant wing with its pergola and roof rail, the
//     round sea end as a half drum with its rings of balconies, the balconies over the sea, the terrace steps of
//     the east wing, the glass stair drum at the entrance, flagpoles;
//   - Mud Baths: the old house cream with white roofs, its portico columns and dome, the courtyard pool; the Hedon
//     wing dark-roofed, glass and white balcony frames on every side;
//   - Rannakohvik: white with ribbon windows, the gallery along the sea side, the wooden deck, the mushroom's stem
//     and rails, the long white changing-cabin row.
// Each place builds itself in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { cellKit } from '../handbuilt.js';

const WHITE = 0xf3f1eb, WHITE2 = 0xe4e2db, RAIL = 0x4a4f57, GLASS = 0x56697f, WOOD = 0xc9b596, ROOFW = 0xdfe3e6;
const HR = '6_6', HRX = 3040, HRZ = 3040;       // Rannahotell's map square
const MB = '5_6', MBX = 2400, MBZ = 3040;       // the Mud Baths' and the café's

export function beachWalls(walls) {
  addHouseColours(walls, HR, HRX, HRZ, [
    { base: 146, x: 3125, z: 3352, wall: WHITE, roof: ROOFW, reach: 62, plain: true },
    { base: 616, x: 3134, z: 3346, wall: WHITE, roof: ROOFW, reach: 14, plain: true },
  ]);
  const old = { wall: 0xf0e7d6, roof: 0xe9ebec, reach: 26 }, hed = { wall: 0xe6e9eb, roof: 0x3b3e44, reach: 30, plain: true };
  addHouseColours(walls, MB, MBX, MBZ, [
    ...[[2700, 3088], [2722, 3090], [2737, 3092], [2752, 3112], [2740, 3127], [2725, 3118], [2710, 3115], [2690, 3110], [2681, 3120]].map(([x, z]) => ({ base: -862, x, z, ...old })),
    ...[[2664, 3142], [2684, 3150], [2700, 3158], [2716, 3166], [2724, 3164]].map(([x, z]) => ({ base: -862, x, z, ...hed })),
    { base: 182, x: 2866, z: 3290, wall: WHITE, roof: 0xb7c4d0, reach: 48, plain: true },
    { base: 182, x: 2894, z: 3276, wall: WHITE, roof: 0xb7c4d0, reach: 16, plain: true },
    { base: 470, x: 2840, z: 3296, wall: WHITE, roof: 0xd9d6cd, reach: 12, plain: true },
    { base: 198, x: 2932, z: 3323, wall: WHITE, roof: 0x8fa3b8, reach: 50, plain: true },
  ]);
}

// ---- painted bays
export const BAYS = {
  // an upper floor of ribbon windows
  rib: [3.2, 3.25, '#f3f1eb', (P) => { P.win(0.2, 1.0, 3.0, 2.45, { frame: '#fbfaf6', glass: '#56697f', bars: 3, fw: 0.06, sill: 0.06, sc: '#d9d6cd' }); P.r(0, 3.17, 3.2, 3.25, '#e6e3db'); }],
  // the hotel's tall ground floor
  gnd: [3.2, 4.6, '#f3f1eb', (P) => { P.r(0, 0, 3.2, 0.55, '#d6d3ca'); P.win(0.35, 1.05, 2.85, 3.7, { frame: '#fbfaf6', glass: '#4f6276', bars: 2, rails: 1, fw: 0.07, sill: 0.08, sc: '#d9d6cd' }); P.r(0, 4.5, 3.2, 4.6, '#e6e3db'); }],
  // the restaurant wing: glass from the floor up between slim white piers
  rest: [3.5, 4.3, '#f3f1eb', (P) => { P.r(0, 0, 3.5, 0.45, '#d6d3ca'); P.win(0.16, 0.5, 3.34, 3.75, { frame: '#fbfaf6', glass: '#5f7890', bars: 2, rails: 1, fw: 0.08, sill: 0 }); P.r(0, 4.12, 3.5, 4.3, '#e6e3db'); }],
  // the café's ground floor
  cafe: [3.4, 3.7, '#f3f1eb', (P) => { P.r(0, 0, 3.4, 0.4, '#d6d3ca'); P.win(0.2, 0.75, 3.2, 3.05, { frame: '#fbfaf6', glass: '#5f7890', bars: 3, fw: 0.07, sill: 0.06, sc: '#d9d6cd' }); }],
  // the Hedon wing: a room's glass behind a glass balcony front, white slab and fin
  hb: [3.2, 2.9, '#e9ecee', (P) => {
    P.win(0.1, 0.14, 3.2, 2.9, { frame: '#f7f8f8', glass: '#6c8a9e', bars: 1, fw: 0.07, sill: 0 });
    P.r(0.1, 0.14, 3.2, 1.1, 'rgba(232,240,244,0.5)'); P.r(0.1, 1.08, 3.2, 1.14, '#fbfbfb');
    P.r(0, 0, 3.2, 0.16, '#fbfbfb'); P.r(0, 0, 0.13, 2.9, '#fbfbfb');
  }],
  // and its dark glazed ground floor, set back under the rooms
  hg: [3.2, 3.2, '#2e3238', (P) => { P.win(0.1, 0.1, 3.1, 3.05, { frame: '#22262b', glass: '#3d4c59', bars: 1, fw: 0.08, sill: 0 }); }],
};

export function kit(world, group, shadows) {
  const CK = cellKit(group, { shadows, size: 512 }), p = new Parts(), geos = [], solids = [];
  const keep = (g) => (geos.push(g), g);
  const use = (key) => { const [w, h, base, draw, ppm = 40] = BAYS[key]; return CK.cell(key, w, 0, h, base, draw, ppm); };
  // bays of `key` along the wall a..b whose outside is on n's side, their foot at gy (with an outline: one piece, cut to it)
  function face(a, b, n, gy, key, outline = null) {
    const C = use(key);
    let ux = b[0] - a[0], uz = b[1] - a[1];
    if (-uz * n[0] + ux * n[1] < 0) { [a, b] = [b, a]; ux = -ux; uz = -uz; }
    const len = Math.hypot(ux, uz), k = outline ? 1 : Math.max(1, Math.round(len / C.w));
    const ox = (-uz / len) * 0.07, oz = (ux / len) * 0.07;         // (clear of the block's wall, whose corners sit on a 5 cm grid)
    a = [a[0] + ox, a[1] + oz];
    for (let i = 0; i < k; i++) CK.put([a[0] + (ux * i) / k, a[1] + (uz * i) / k], [a[0] + (ux * (i + 1)) / k, a[1] + (uz * (i + 1)) / k], gy, key, outline);
  }
  // a box lying along a..b, moved `out` metres to n's side
  function bar(a, b, n, out, y0, y1, depth, hex) {
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
    p.box(len, y1 - y0, depth, hex, (a[0] + b[0]) / 2 + n[0] * out, (y0 + y1) / 2, (a[1] + b[1]) / 2 + n[1] * out, Math.atan2(-uz, ux));
  }
  // a rail: a top bar, a mid bar and posts
  function rail(a, b, n, out, y, hex = RAIL, h = 1.05) {
    bar(a, b, n, out, y + h - 0.05, y + h, 0.05, hex); bar(a, b, n, out, y + h * 0.5, y + h * 0.5 + 0.03, 0.03, hex);
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(len / 2.4));
    for (let i = 0; i <= k; i++) p.box(0.05, h, 0.05, hex, a[0] + ((b[0] - a[0]) * i) / k + n[0] * out, y + h / 2, a[1] + ((b[1] - a[1]) * i) / k + n[1] * out);
  }
  // part of a drum standing at c, its middle looking along d: a wall (open) or a slab (closed)
  function drum(c, d, r, y0, y1, hex, { open = false, arc = Math.PI, seg = 14 } = {}) {
    const th = Math.atan2(d[0], d[1]);
    p.add(keep(new THREE.CylinderGeometry(r, r, y1 - y0, seg, 1, open, th - arc / 2, arc)), hex, c[0], (y0 + y1) / 2, c[1]);
  }
  function* finish() {
    yield 'frame';
    CK.finish();
    yield 'frame';
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 30) { world.addSolids(solids.slice(i, i + 30)); yield; }
  }
  const ground = (a, b, n) => world.heightAt((a[0] + b[0]) / 2 + n[0] * 1.5, (a[1] + b[1]) / 2 + n[1] * 1.5);
  return { CK, p, face, bar, rail, drum, finish, solids, ground, keep };
}

// ------------------------------------------------------------------------------------------------ Rannahotell
const SEA = [-0.44, 0.9], LAND = [0.44, -0.9], EAST = [0.9, 0.44], WEST = [-0.9, -0.44];
function* rannahotell(world, group, shadows) {
  const K = kit(world, group, shadows), { p, face, bar, rail, drum } = K;
  const F1 = 6.75, F2 = 10.0;
  const up = (a, b, n) => { face(a, b, n, F1, 'rib'); face(a, b, n, F2, 'rib'); };
  const all = (a, b, n) => { face(a, b, n, K.ground(a, b, n) - 0.05, 'gnd'); up(a, b, n); };
  // the restaurant wing along the sea, glass between piers; a white pergola before it and a rail round its roof
  {
    const a = [3077.8, 3350.0], b = [3116.0, 3368.6], gy = K.ground(a, b, SEA);
    face(a, b, SEA, gy - 0.05, 'rest');
    face([3082.3, 3340.8], a, WEST, gy - 0.05, 'rest');
    rail(a, b, SEA, -0.25, 6.3); rail([3082.3, 3340.8], a, WEST, -0.25, 6.3);
    const n = 12;
    for (let i = 0; i <= n; i++) {
      const x = a[0] + ((b[0] - a[0]) * i) / n, z = a[1] + ((b[1] - a[1]) * i) / n;
      p.box(0.28, 3.5, 0.28, WHITE, x + SEA[0] * 3.4, gy + 1.75, z + SEA[1] * 3.4);
      p.box(0.2, 0.3, 3.5, WHITE, x + SEA[0] * 1.7, gy + 3.6, z + SEA[1] * 1.7, Math.atan2(-EAST[1], EAST[0]));
    }
    bar(a, b, SEA, 3.4, gy + 3.45, gy + 3.75, 0.24, WHITE);
    bar(a, b, SEA, 1.7, gy + 0.02, gy + 0.14, 3.6, 0xd9d4c8);          // its paved floor
  }
  yield;
  // the main wing over it: two floors of ribbon windows, a balcony along each
  {
    const a = [3095.2, 3348.0], b = [3122.3, 3361.0];
    up(a, b, SEA); up([3087.5, 3344.4], [3095.1, 3348.1], SEA);
    for (const y of [F1, F2]) { bar(a, b, SEA, 0.6, y - 0.14, y, 1.2, WHITE); rail(a, b, SEA, 1.15, y, RAIL, 1.0); }
  }
  // the east wing: three floors to the sea, the broad terrace steps before it; its far side and the north block
  {
    const a = [3138.6, 3360.5], b = [3159.4, 3370.6], gy = K.ground(a, b, SEA);
    all(a, b, SEA);
    for (let k = 0; k < 4; k++) bar(a, b, SEA, 1.2 + k * 0.45, gy - 0.3, gy + 0.9 - k * 0.3, 0.9 + (k ? 0 : 1.5), 0xdcd8ce);
    all([3159.3, 3365.4], [3169.6, 3344.2], EAST);
    all([3170.3, 3344.6], [3173.2, 3338.4], EAST);
    all([3173.2, 3338.4], [3160.8, 3332.4], LAND);
    all([3152.3, 3357.0], [3139.8, 3351.0], LAND);
    all([3152.3, 3357.0], [3159.6, 3342.1], WEST);
  }
  yield;
  // the land side: the main wing, the west wing, the tower with the glass stair drum over the entrance
  {
    all([3124.0, 3349.2], [3109.4, 3342.2], LAND);
    all([3103.8, 3335.6], [3110.9, 3339.0], LAND);
    all([3104.6, 3333.9], [3095.1, 3329.2], LAND);
    all([3095.1, 3329.2], [3088.1, 3343.6], WEST);
    all([3096.6, 3330.0], [3104.6, 3333.9], LAND);
    const a = [3139.8, 3351.0], b = [3126.3, 3344.4], gy = K.ground(a, b, LAND), c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    face(a, [c[0] + EAST[0] * 2.6, c[1] + EAST[1] * 2.6], LAND, F1 + 0.5, 'rib'); face([c[0] - EAST[0] * 2.6, c[1] - EAST[1] * 2.6], b, LAND, F1 + 0.5, 'rib');
    face(a, [c[0] + EAST[0] * 2.6, c[1] + EAST[1] * 2.6], LAND, F2 + 0.5, 'rib'); face([c[0] - EAST[0] * 2.6, c[1] - EAST[1] * 2.6], b, LAND, F2 + 0.5, 'rib');
    drum(c, LAND, 2.3, 7.1, 18.6, GLASS, { open: true, seg: 12 });
    for (let y = 7.1; y <= 18.7; y += 2.3) drum(c, LAND, 2.38, y - 0.09, y + 0.09, WHITE, { seg: 12 });
    for (let k = -2; k <= 2; k++) { const t = Math.atan2(LAND[0], LAND[1]) + k * 0.62; p.box(0.1, 11.5, 0.1, WHITE, c[0] + Math.sin(t) * 2.36, 12.85, c[1] + Math.cos(t) * 2.36); }
    // doors under the canopy, four flagpoles on the forecourt
    bar([c[0] - EAST[0] * 3, c[1] - EAST[1] * 3], [c[0] + EAST[0] * 3, c[1] + EAST[1] * 3], LAND, 0.06, gy, gy + 2.6, 0.08, 0x3e4d5c);
    for (let k = 0; k < 4; k++) {
      const x = c[0] + LAND[0] * 17 + EAST[0] * (k * 2.6 - 3.9), z = c[1] + LAND[1] * 17 + EAST[1] * (k * 2.6 - 3.9), y = world.heightAt(x, z);
      p.box(0.09, 9, 0.09, 0xd5d7da, x, y + 4.5, z); p.box(1.5, 0.9, 0.03, [0x8fb4d9, 0xf1efe8, 0x8fb4d9, 0xe9d28f][k], x + 0.78, y + 8.4, z);
    }
  }
  yield;
  // the round sea end: a wide ground drum under a terrace, two floors of windows above, a roof deck with a rail
  {
    const c = [3120.6, 3376.8], cg = [c[0] - SEA[0] * 1.5, c[1] - SEA[1] * 1.5], gy = world.heightAt(c[0] + SEA[0] * 10, c[1] + SEA[1] * 10);
    const RG = 7.4, R = 5.1;
    drum(cg, SEA, RG, gy - 0.4, 6.2, WHITE, { open: true, seg: 18 });
    drum(cg, SEA, RG + 0.04, gy + 0.9, 5.2, GLASS, { open: true, seg: 18, arc: 2.75 });
    drum(cg, SEA, RG + 0.3, 6.1, 6.32, WHITE, { seg: 18 });
    drum(cg, SEA, RG + 0.2, 7.3, 7.36, RAIL, { open: true, seg: 18 });
    drum(cg, SEA, RG + 0.2, 6.85, 6.89, RAIL, { open: true, seg: 18 });
    drum(c, SEA, R, 6.2, 14.5, WHITE, { open: true });
    for (const y of [F1, F2]) {
      drum(c, SEA, R + 0.04, y + 1.0, y + 2.45, GLASS, { open: true, arc: 2.85 });
      if (y > F1) { drum(c, SEA, R + 1.1, y - 0.14, y, WHITE); drum(c, SEA, R + 1.05, y + 1.0, y + 1.05, RAIL, { open: true }); drum(c, SEA, R + 1.05, y + 0.5, y + 0.53, RAIL, { open: true }); }
    }
    const t0 = Math.atan2(SEA[0], SEA[1]);
    for (let k = -5; k <= 5; k++) {                                   // the uprights between the panes, ground and above
      const t = t0 + k * 0.26;
      p.box(0.14, 4.3, 0.14, WHITE, cg[0] + Math.sin(t) * (RG + 0.05), gy + 3.05, cg[1] + Math.cos(t) * (RG + 0.05), t);
      for (const y of [F1, F2]) p.box(0.1, 1.45, 0.1, WHITE, c[0] + Math.sin(t) * (R + 0.05), y + 1.72, c[1] + Math.cos(t) * (R + 0.05), t);
    }
    drum(c, SEA, R + 0.25, 14.45, 14.6, WHITE);
    drum(c, SEA, R + 0.15, 15.55, 15.6, RAIL, { open: true }); drum(c, SEA, R + 0.15, 15.05, 15.08, RAIL, { open: true });
    // the upper box of the wing behind the drum: windows on both flanks
    up([3116.0, 3374.6], [3122.5, 3361.0], WEST); up([3127.5, 3374.2], [3131.6, 3365.4], EAST);
    face([3131.0, 3375.8], [3138.6, 3360.5], EAST, gy - 0.05, 'gnd');
    K.solids.push({ x: cg[0] + SEA[0] * 3, z: cg[1] + SEA[1] * 3, yaw: Math.atan2(-EAST[1], EAST[0]), hx: 6.6, hz: 3.4, tall: 5 });
  }
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ the Mud Baths
function* mudaravila(world, group, shadows) {
  const K = kit(world, group, shadows), { p, face, bar, drum } = K;
  const G = 1.9, STONE = 0xf7f3ea;
  // the Hedon wing: a dark glazed ground floor, three floors of glass rooms with balconies on every side
  const S1 = [-0.53, 0.85], S2 = [-0.21, 0.98], W = [-0.85, -0.53], E = [0.86, 0.52], N = [0.53, -0.85], N2 = [0.25, -0.97];
  const wing = [
    [[2654.4, 3152.2], [2672.5, 3163.5], S1], [[2672.5, 3163.5], [2701.8, 3170.0], S2], [[2701.8, 3170.0], [2719.4, 3181.0], S1],
    [[2719.4, 3181.0], [2733.6, 3157.5], E], [[2654.4, 3152.2], [2671.4, 3125.1], W],
    [[2680.4, 3131.2], [2696.7, 3141.4], N], [[2707.5, 3147.7], [2724.8, 3152.2], N2], [[2724.8, 3152.2], [2733.6, 3157.5], N], [[2671.4, 3125.1], [2680.4, 3131.2], N],
  ];
  for (const [a, b, n] of wing) {
    face(a, b, n, G, 'hg');
    for (let f = 0; f < 3; f++) face(a, b, n, G + 3.2 + f * 2.8, 'hb');
    bar(a, b, n, 0.5, G + 3.1, G + 3.22, 1.2, STONE);                   // the rooms stand out over the ground floor
    bar(a, b, n, 0.25, 13.5, 13.75, 0.7, 0x3b3e44);                     // the roof's dark edge
    if (jobs.late()) yield;
  }
  yield;
  // the terrace before it on the sea side: a wooden deck with dark sun shades
  {
    const a = [2676, 3166.5], b = [2712, 3178.5], n = [-0.32, 0.95], gy = world.heightAt(2692, 3180);
    bar(a, b, n, 5, gy + 0.05, gy + 0.3, 9, WOOD);
    for (let k = 0; k < 5; k++) { const x = a[0] + (b[0] - a[0]) * (0.12 + k * 0.19) + n[0] * 6, z = a[1] + (b[1] - a[1]) * (0.12 + k * 0.19) + n[1] * 6; p.box(4.6, 0.1, 3.6, 0x4b4f55, x, gy + 2.9, z, Math.atan2(-0.32, 0.95)); for (const [dx, dz] of [[-2, -1.5], [2, -1.5], [-2, 1.5], [2, 1.5]]) p.box(0.1, 2.6, 0.1, 0x4b4f55, x + dx * 0.95 + dz * 0.32, gy + 1.6, z + dz * 0.95 - dx * 0.32); }
  }
  yield;
  // the old house's entrance on the roundabout side: four columns under a plain entablature, the low dome over it
  {
    const a = [2730.2, 3082.4], b = [2744.8, 3091.4], n = [0.52, -0.85], u = [0.85, 0.52], c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], gy = K.ground(a, b, n);
    const col = K.keep(new THREE.CylinderGeometry(0.42, 0.48, 7.0, 10));
    for (let k = 0; k < 4; k++) {
      const s = (k - 1.5) * 2.7, x = c[0] + u[0] * s + n[0] * 1.1, z = c[1] + u[1] * s + n[1] * 1.1;
      p.add(col, STONE, x, gy + 3.9, z); p.box(1.1, 0.4, 1.1, STONE, x, gy + 0.2, z, Math.atan2(-u[1], u[0])); p.box(1.05, 0.3, 1.05, STONE, x, gy + 7.5, z, Math.atan2(-u[1], u[0]));
      K.solids.push({ x, z, yaw: 0, hx: 0.5, hz: 0.5, tall: 7 });
    }
    bar([c[0] - u[0] * 5.6, c[1] - u[1] * 5.6], [c[0] + u[0] * 5.6, c[1] + u[1] * 5.6], n, 0.85, gy + 7.65, gy + 8.7, 1.9, STONE);
    bar([c[0] - u[0] * 4.2, c[1] - u[1] * 4.2], [c[0] + u[0] * 4.2, c[1] + u[1] * 4.2], n, 0.04, gy + 0.3, gy + 6.6, 0.06, 0x4d5b68);     // the dark doorway behind
    bar([c[0] - u[0] * 5.6, c[1] - u[1] * 5.6], [c[0] + u[0] * 5.6, c[1] + u[1] * 5.6], n, 1.6, gy - 0.2, gy + 0.22, 2.6, 0xdcd8ce);     // its step
    p.add(K.keep(new THREE.SphereGeometry(3.3, 14, 5, 0, Math.PI * 2, 0, Math.PI / 2)), 0xdfe3e6, 2732.2, 13.1, 3095.4);
    p.box(0.12, 1.6, 0.12, 0xd5d7da, 2732.2, 17.1, 3095.4);
  }
  // the courtyard pool and its pale deck
  {
    const u = [0.52, -0.85], yaw = Math.atan2(-u[1], u[0]);
    p.box(22, 0.2, 10, 0xe6e1d6, 2697.6, G + 0.12, 3110.5, yaw);
    p.box(14, 0.08, 4.2, 0x7fb6c9, 2698.4, G + 0.25, 3111.0, yaw);
    for (let k = 0; k < 6; k++) p.box(0.7, 0.3, 1.9, STONE, 2693.0 + u[0] * (k * 1.5 - 4) , G + 0.4, 3108.6 + u[1] * (k * 1.5 - 4), yaw);
  }
  // the bay with tall windows at the south-west corner (the old bath hall's rounded end)
  drum([2682.6, 3100.4], [-0.85, -0.52], 4.0, G + 1.2, G + 4.0, 0x6f8296, { open: true, arc: 2.6, seg: 10 });
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ Rannakohvik
function* rannakohvik(world, group, shadows) {
  const K = kit(world, group, shadows), { p, face, bar, rail, drum } = K;
  const S = [-0.46, 0.89], N = [0.46, -0.89], W = [-0.89, -0.46], E = [0.89, 0.46];
  const a = [2840.7, 3289.3], b = [2887.8, 3313.6], gy = K.ground(a, b, S), F = 5.75;
  // the long sea side: glass below, a gallery with a rail above and the ribbon windows behind it
  face(a, b, S, gy - 0.05, 'cafe'); face(a, b, S, F, 'rib');
  bar(a, b, S, 1.0, F - 0.16, F, 2.0, WHITE); rail(a, b, S, 1.95, F, 0xe9e7e0, 1.0);
  for (let k = 0; k <= 8; k++) p.box(0.22, F - gy, 0.22, WHITE, a[0] + ((b[0] - a[0]) * k) / 8 + S[0] * 1.9, (F + gy) / 2, a[1] + ((b[1] - a[1]) * k) / 8 + S[1] * 1.9);
  // the tall west end
  for (const [q0, q1, n] of [[[2832.6, 3285.1], [2840.7, 3289.3], S], [[2832.6, 3285.1], [2840.7, 3269.5], W], [[2840.7, 3269.5], [2848.3, 3268.4], N]]) {
    face(q0, q1, n, gy - 0.05, 'cafe'); face(q0, q1, n, F - 0.6, 'rib'); if (n !== N) face(q0, q1, n, F + 2.4, 'rib');
  }
  yield;
  // the land side and the kitchen wing
  face([2848.3, 3268.4], [2883.7, 3286.8], N, gy + 0.9, 'rib');
  face([2883.7, 3286.8], [2895.6, 3263.8], W, gy + 0.9, 'rib');
  face([2896.3, 3283.2], [2904.1, 3268.2], E, gy + 0.9, 'rib');
  // the wooden deck on the sand before the café, its rail to the sea
  {
    const d0 = [2852, 3295.2], d1 = [2887.8, 3313.6];
    bar(d0, d1, S, 6.2, gy - 0.5, gy + 0.22, 8.4, WOOD);
    rail(d0, d1, S, 10.3, gy + 0.22, 0xe9e7e0, 1.0);
    K.solids.push({ x: (d0[0] + d1[0]) / 2 + S[0] * 6.2, z: (d0[1] + d1[1]) / 2 + S[1] * 6.2, yaw: Math.atan2(-0.46, 0.89), hx: 20.1, hz: 4.2, tall: 0.25, low: true });
  }
  // the mushroom: its stem under the round balcony, a ring rail on top, the round terrace at its foot
  {
    const c = [2840.1, 3296.3], g0 = world.heightAt(c[0], c[1] + 9);
    p.add(K.keep(new THREE.CylinderGeometry(1.9, 0.75, 5.2 - g0 - 1.4, 14)), WHITE, c[0], (5.2 - 1.4 + g0) / 2 + 0.0, c[1]);
    drum(c, S, 7.45, 5.16, 5.26, WHITE2, { arc: Math.PI * 2, seg: 24 });            // the balcony's pale floor
    drum(c, S, 7.3, 6.2, 6.26, 0xe9e7e0, { open: true, arc: Math.PI * 2, seg: 24 });
    drum(c, S, 7.3, 5.7, 5.73, 0xe9e7e0, { open: true, arc: Math.PI * 2, seg: 24 });
    for (let k = 0; k < 16; k++) p.box(0.05, 1.0, 0.05, 0xe9e7e0, c[0] + Math.sin(k * 0.3927) * 7.3, 5.7, c[1] + Math.cos(k * 0.3927) * 7.3);
    drum(c, S, 11.5, g0 - 0.5, g0 + 0.3, 0xdcd8ce, { arc: Math.PI * 1.25, seg: 20 });
    K.solids.push({ x: c[0], z: c[1], yaw: 0, hx: 0.8, hz: 0.8, tall: 4 });
  }
  yield;
  // the long white row of changing cabins east of the café: doors along the beach side, the block at its end
  {
    const q0 = [2908.5, 3313.3], q1 = [2956.2, 3338.0], g1 = K.ground(q0, q1, S);
    for (let k = 0; k < 20; k++) {
      const f = (k + 0.5) / 20, x = q0[0] + (q1[0] - q0[0]) * f + S[0] * 0.05, z = q0[1] + (q1[1] - q0[1]) * f + S[1] * 0.05;
      p.box(0.95, 2.1, 0.06, k % 2 ? 0x9fb6cc : 0xc9d6e2, x, g1 + 1.1, z, Math.atan2(-0.46, 0.89));
    }
    face([2961.1, 3349.2], [2968.0, 3335.9], E, g1 + 0.6, 'rib'); face([2952.6, 3344.9], [2961.1, 3349.2], S, g1 + 0.6, 'rib');
  }
  yield* K.finish();
}

const SITES = [
  { name: 'rannahotell', at: [3125, 3352], build: rannahotell },
  { name: 'mudaravila', at: [2700, 3130], build: mudaravila },
  { name: 'rannakohvik', at: [2880, 3295], build: rannakohvik },
];

export function createBeach(scene, world, { shadows = true } = {}) {
  const sites = SITES.map((s) => ({ ...s, built: false, group: null }));
  return {
    info: () => sites.map((s) => [s.name, s.built]),
    update(car) {
      if (!car) return;
      for (const s of sites) {
        if (s.built || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 450 || !world.ready(...s.at)) continue;
        s.built = true;
        s.group = still(new THREE.Group());
        scene.add(s.group);
        jobs.add(function* () { yield* s.build(world, s.group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
