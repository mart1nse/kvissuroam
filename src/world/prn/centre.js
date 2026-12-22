// Pärnu centre (Martin, 5 Dec 2026: "high definition replicas of the top10"): Endla theatre, the Concert Hall, Port
// Artur and the Koidula monument, from the Land Board's oblique air photos of 2023 and 2024 (measured, never pasted).
// As beach.js: the map's blocks in their colours, painted bays on them, the parts they lack by hand.
//   - Endla: its colours here; its walls, front and canopy are painted in src/world/prn/akadeemia.js (8 Dec 2026), or
//     Blender's in the preview (endlafine.js);
//   - Concert Hall: the rounded glass hall under its white roof, glass all the way round in slim bays; in the preview Blender's
//     (marksfine.js), as it is: folded steel between strips of window, the foyer's glass to the west, its walk on columns;
//   - Port Artur 2: dark panels over a muted red shop floor on all four sides, its name on both long sides;
//   - Koidula: the bronze figure on its granite plinth at the head of the garden.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { kit, BAYS } from './beach.js';
import { PRN_PREVIEW } from '../../city.js';
import { endlaCut } from './endlafine.js';
import { layHall } from './marksfine.js';
import { askPage, bakedPage, pageMaterial } from './blend.js';

export function centreWalls(walls) {
  addHouseColours(walls, '5_4', 2400, 1760, [
    // (Endla in a grid of entries: the colour survey has several of its own for this one block, and the nearest wins)
    ...[2726, 2744, 2762, 2780].flatMap((x) => [2018, 2036, 2054, 2072].map((z) => ({ base: 415, x, z, wall: 0xd3d3d0, roof: 0x5a5d63, reach: 24, plain: true, ...(PRN_PREVIEW && { cut: endlaCut }) }))),
    { base: 252, x: 2935, z: 1816, wall: 0x55626e, roof: 0xe9e9e6, reach: 40, plain: true },
    // (the walk round the hall, which the map has as a slab at the roof's height: marksfine.js builds it where it is)
    { base: 573, x: 2935, z: 1815, wall: 0xe9e9e6, roof: 0xe9e9e6, reach: 74, plain: true, hide: PRN_PREVIEW },
  ]);
  addHouseColours(walls, '6_4', 3040, 1760, [
    ...[[3170, 1800], [3205, 1798], [3240, 1796]].map(([x, z]) => ({ base: 18, x, z, wall: 0x4c4f57, roof: 0x4f5259, reach: 46, plain: true })),
    { base: 327, x: 3125, z: 1914, wall: 0xa8706c, roof: 0x5a5d63, reach: 36 },
  ]);
}

Object.assign(BAYS, {
  // the Concert Hall: dark glass in slim panes, a pale line at each floor
  kglass: [2.4, 24.6, '#55626e', (P) => {
    P.grad(0, 0, 2.4, 24.6, '#6b7c8a', '#44525e');
    for (let y = 4.2; y < 24; y += 4.0) P.r(0, y, 2.4, y + 0.14, '#93a1ab');
    for (const x of [0, 1.2]) P.r(x, 0, x + 0.07, 24.6, '#9aa7b0');
    P.r(0.07, 0, 1.2, 3.9, 'rgba(210,225,235,0.10)'); P.r(1.27, 8.3, 2.4, 12.2, 'rgba(210,225,235,0.08)'); P.r(0.07, 16.3, 1.2, 20.2, 'rgba(210,225,235,0.07)');
  }, 18],
  // Port Artur: dark panels over the muted red shop floor
  pa: [6.0, 9.6, '#4c4f57', (P) => {
    P.r(0, 0, 6.0, 4.0, '#bf6b68'); P.win(0.4, 0.25, 5.6, 3.2, { frame: '#3a3c42', glass: '#59697a', bars: 3, fw: 0.08, sill: 0 }); P.r(0, 3.9, 6.0, 4.1, '#d98a86');
    P.r(0, 6.7, 6.0, 6.76, '#5d6068'); for (const x of [0, 3]) P.r(x, 4.1, x + 0.05, 9.6, '#5d6068');
  }, 22],
  pasign: [15, 2.4, '#4c4f57', (P) => { P.text('PORT ARTUR', 7.5, 1.2, 1.5, '#f1efe9', '300 %px Georgia, serif'); }, 24],
});

function* kontserdimaja(world, group, shadows) {
  const page = PRN_PREVIEW ? yield* bakedPage('marks') : null;
  if (page) {
    const solids = [];
    yield* layHall(page, group, pageMaterial(page, { shine: shadows }), { shadows, phone: !shadows }, solids);
    for (let i = 0; i < solids.length; i += 30) { world.addSolids(solids.slice(i, i + 30)); yield; }
    return;
  }
  const K = kit(world, group, shadows), { face, drum, p } = K;
  // the hall's outline: a rectangle with round corners, turned a little off east-west
  const C = [2935.3, 1816.4], U = [0.9994, -0.034], V = [0.034, 0.9994], HX = 30.3, HZ = 18.75, R = 13;
  const pts = [], at = (u, v) => [C[0] + U[0] * u + V[0] * v, C[1] + U[1] * u + V[1] * v];
  for (const [cu, cv, a0] of [[HX - R, HZ - R, 0], [-(HX - R), HZ - R, 90], [-(HX - R), -(HZ - R), 180], [HX - R, -(HZ - R), 270]]) {
    for (let k = 0; k <= 6; k++) { const a = ((a0 + k * 15) * Math.PI) / 180; pts.push([...at(cu + Math.cos(a) * R, cv + Math.sin(a) * R), Math.cos(a), Math.sin(a)]); }
  }
  const g = Math.min(world.heightAt(...at(0, HZ + 3)), world.heightAt(...at(0, -HZ - 3))) - 0.2;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length], mu = (a[2] + b[2]) / 2, mv = (a[3] + b[3]) / 2;
    face([a[0], a[1]], [b[0], b[1]], [U[0] * mu + V[0] * mv, U[1] * mu + V[1] * mv], g, 'kglass');
    if (jobs.late()) yield;
  }
  // the doors' canopy on the square side and the white edge of the roof
  const d = at(-6, HZ + 0.2);
  p.box(12, 0.25, 3.2, 0xe9e9e6, d[0] + V[0] * 1.5, g + 3.6, d[1] + V[1] * 1.5, Math.atan2(-U[1], U[0]));
  p.box(10, 3.2, 0.1, 0x3a4450, d[0] + V[0] * 0.12, g + 1.7, d[1] + V[1] * 0.12, Math.atan2(-U[1], U[0]));
  void drum;
  yield* K.finish();
}

function* portArtur(world, group, shadows) {
  const K = kit(world, group, shadows, { kind: 'smooth', belts: false }), { face } = K, N = [-0.08, -1], S = [0.08, 1], W = [-0.96, 0.28], E = [1, -0.08];
  for (const [a, b, n] of [[[3155.6, 1778.0], [3260.0, 1769.8], N], [[3159.6, 1828.8], [3264.0, 1820.7], S], [[3145.0, 1778.8], [3159.6, 1828.8], W], [[3260.0, 1769.8], [3264.0, 1820.7], E]]) {
    face(a, b, n, K.ground(a, b, n) - 0.05, 'pa');
    yield;
  }
  face([3200.0, 1825.7], [3215.0, 1824.5], S, 14.5, 'pasign'); face([3218.0, 1776.7], [3233.0, 1775.6], N, 15.5, 'pasign');
  yield* K.finish();
}

function* koidula(world, group, shadows) {
  const K = kit(world, group, shadows), { p } = K, x = 3164, z = 2252, g = world.heightAt(x, z), BR = 0x71837c, ST = 0xb9aea3;
  p.box(2.6, 0.35, 2.6, ST, x, g + 0.17, z); p.box(2.0, 0.3, 2.0, ST, x, g + 0.5, z); p.box(1.5, 2.3, 1.5, 0xc4b9ad, x, g + 1.8, z); p.box(1.7, 0.2, 1.7, ST, x, g + 3.05, z);
  // the seated figure: a long dress, the body, the head, a book on the knee
  p.add(K.keep(new THREE.CylinderGeometry(0.42, 0.72, 1.2, 9)), BR, x, g + 3.75, z);
  p.add(K.keep(new THREE.CylinderGeometry(0.3, 0.4, 0.95, 9)), BR, x, g + 4.8, z);
  p.add(K.keep(new THREE.SphereGeometry(0.24, 9, 7)), BR, x, g + 5.5, z);
  p.box(0.75, 0.16, 0.2, BR, x, g + 4.95, z); p.box(0.4, 0.06, 0.3, BR, x + 0.1, g + 4.4, z + 0.45);
  K.solids.push({ x, z, yaw: 0, hx: 1.3, hz: 1.3, tall: 5 });
  yield* K.finish();
}

const SITES = [
  { name: 'kontserdimaja', at: [2935, 1816], build: kontserdimaja },
  { name: 'port artur', at: [3205, 1798], build: portArtur },
  { name: 'koidula', at: [3164, 2252], build: koidula },
];

export function createCentre(scene, world, { shadows = true } = {}) {
  const sites = SITES.map((s) => ({ ...s, built: false }));
  return {
    info: () => sites.map((s) => [s.name, s.built]),
    update(car) {
      if (!car) return;
      if (PRN_PREVIEW && Math.hypot(car.x - 2935, car.z - 1816) < 700) askPage('marks');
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
