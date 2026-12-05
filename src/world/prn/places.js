// Five more of Pärnu's important places (Martin, 5 Dec 2026: "find 5 more important places and detail them"), from the
// Land Board's oblique air photos of 2023 and 2024 (measured, never pasted):
//   - Pärnu Keskus: the white mall with dark glass shop floors, its glass top floor and its name in red, and across the
//     lane the long row on Lai/Aia: ochre with dark window bands, the brick stair tower, the white block, the glass end;
//   - the bus station: the long low hall, pale grey with a teal band over dark glass, doors along the platform side;
//   - Kesklinna sild: the two granite obelisks with their lamps on both parapets over the middle piers (the road itself
//     is not touched);
//   - Tervise Paradiis: the white hotel slab with its window columns, the orange water park front with its glass band,
//     the round hall's glass ribbon, and the orange slides winding out of it;
//   - the Kuursaal: pale yellow boards, white trim and tall windows all round.
// Fronts are painted a wall at a time through skinHouses (18 px a metre), parts in one plain-colour mesh a place, each
// place when the car comes within 420 m. Window counts and door places are fitted to each wall (guessed).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

const GLASS = '#55657a', DGLASS = '#3d4a58';

export function placesWalls(walls) {
  addHouseColours(walls, '5_4', 2400, 1760, [
    ...[3010, 3030, 3046].map((x) => ({ base: 268, x, z: 1815, wall: 0xf1f1ee, roof: 0x8d9097, reach: 22, plain: true })),
  ]);
  addHouseColours(walls, '6_4', 3040, 1760, [
    ...[3010, 3035, 3060, 3082].map((x) => ({ base: 360, x, z: 1860, wall: 0xe6d6a8, roof: 0x8d9097, reach: 22, plain: true })),
    ...[3205, 3235, 3265].map((x) => ({ base: 363, x, z: 1963, wall: 0xd8dcdc, roof: 0xb8bcbf, reach: 18, plain: true })),
  ]);
  addHouseColours(walls, '6_6', 3040, 3040, [
    ...[3340, 3375, 3410, 3440].map((z) => ({ base: 164, x: 3630, z, wall: 0xf2f2ef, roof: 0x8d9097, reach: 20, plain: true })),
    ...[[3580, 3355], [3595, 3390], [3565, 3330]].map(([x, z]) => ({ base: 164, x, z, wall: 0xdadcde, roof: 0xe4e5e6, reach: 24, plain: true })),
  ]);
  addHouseColours(walls, '5_5', 2400, 2400, [
    ...[2572, 2594, 2616].flatMap((x) => [2990, 3012, 3034].map((z) => ({ base: 212, x, z, wall: 0xefe3b4, roof: 0x9fb0bf, reach: 24, plain: true }))),
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
function edges(P, W, top, trim) { P.r(0, top - 0.35, W.len, top, trim); P.r(0, P.y0, W.len, 0.4, '#8d8b87'); }

function keskus(P, W) {                              // the white mall
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#f1f1ee');
  P.weather(0, P.y0, len, P.y1, 0.1, 268);
  if (W.foot < 2 && len > 3) {
    for (let k = 0, m = n(len, 3.4); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 1.5, 0.4, x + 1.5, 4.0, { frame: '#3b3f46', glass: DGLASS, T: false, bars: 1, rails: 1, sill: 0, fw: 0.1 }); }
    P.r(0, 4.0, len, 4.5, '#d9d9d6');
  }
  if (top > 10) { P.r(0, top - 3.2, len, top - 0.6, DGLASS); for (let x = 0; x < len; x += 1.6) P.r(x, top - 3.2, x + 0.06, top - 0.6, '#9aa3ad'); }
  if (len > 30 && W.front) P.text('PÄRNU KESKUS', len * 0.5, Math.min(top - 4.6, 7), 1.6, '#c8433c', '700 %px Arial, sans-serif');
  edges(P, W, top, '#e2e2df');
}
function hansaRow(P, W) {                            // the row across the lane, west to east
  const len = W.len, top = Math.min(P.y1, W.eaves), x0 = W.mid[0] - (W.len / 2) * Math.abs(W.ux);
  P.r(0, P.y0, len, P.y1, '#e6d6a8');
  const part = (a, b, f) => { const s = Math.max(0, a - x0), e = Math.min(len, b - x0); if (e - s > 0.5) f(s, e); };
  const facing = W.nz < -0.5 || W.nz > 0.5;
  if (!facing) { for (let y = 4.5; y + 1.5 < top; y += 3.2) for (let k = 0, m = n(len, 2.6); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.6, y, x + 0.6, y + 1.5, { frame: '#eeeae0', glass: GLASS }); } edges(P, W, top, '#f1ece0'); return; }
  part(-1e9, 3027, (s, e) => { P.r(s, P.y0, e, P.y1, '#e3cf98'); for (let y = 4.6; y + 1.4 < top - 0.5; y += 3.1) P.r(s + 0.4, y, e - 0.4, y + 1.4, '#4d4038'); });
  part(3027, 3044, (s, e) => { P.brick(s, P.y0, e, P.y1, [150, 74, 58], 360); for (let y = 4.6; y + 1.6 < top; y += 3.1) P.r((s + e) / 2 - 0.6, y, (s + e) / 2 + 0.6, y + 1.6, DGLASS); });
  part(3044, 3070, (s, e) => { P.r(s, P.y0, e, P.y1, '#f2f2f0'); for (let y = 4.6; y + 1.5 < top; y += 3.1) for (let x = s + 1; x + 1.2 < e; x += 2.4) P.r(x, y, x + 1.2, y + 1.5, GLASS); });
  part(3070, 1e9, (s, e) => { P.grad(s, P.y0, e, top, '#6f8396', '#3c4a59'); for (let y = 4; y < top; y += 3.1) P.r(s, y, e, y + 0.12, '#a9b2bb'); for (let x = s; x < e; x += 1.5) P.r(x, P.y0, x + 0.05, top, '#a9b2bb'); });
  for (let k = 0, m = n(len, 3.6); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 1.5, 0.4, x + 1.5, 3.6, { frame: '#3b3f46', glass: DGLASS, T: false, bars: 1, sill: 0, fw: 0.1 }); }
  P.r(0, 3.7, len, 4.1, '#d9d4c4');
  edges(P, W, top, '#f1ece0');
}
function bussijaam(P, W) {                           // the bus station's long low hall
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#d8dcdc');
  P.r(0, 2.9, len, Math.min(top - 0.3, 4.1), '#86c2bd');
  if (len > 3) for (let k = 0, m = n(len, 3.0); k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (k % 4 === 2) P.door(x - 0.9, x + 0.9, 2.5, '#3b4c55', { frame: '#cfd6d6', panels: 1, light: 2.0 });
    else P.win(x - 1.3, 0.5, x + 1.3, 2.7, { frame: '#cfd6d6', glass: '#456070', T: false, bars: 1, sill: 0, fw: 0.08 });
  }
  edges(P, W, top, '#eef0f0');
}
function spa(P, W) {                                 // Tervise Paradiis
  const len = W.len, top = Math.min(P.y1, W.eaves);
  if (W.mid[0] > 3612 && top > 14) {                 // the hotel slab: white, columns of dark windows
    P.r(0, P.y0, len, P.y1, '#f2f2ef');
    for (let k = 0, m = n(len, 3.2); k < m; k++) { const x = ((k + 0.5) * len) / m; for (let y = 4.2; y + 1.6 < top - 0.6; y += 3.0) P.r(x - 0.85, y, x + 0.85, y + 1.6, DGLASS); }
    P.r(0, P.y0, len, 4.0, '#e2e3e1');
    for (let k = 0, m = n(len, 4); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 1.6, 0.4, x + 1.6, 3.4, { frame: '#cfd2d5', glass: GLASS, T: false, bars: 1, sill: 0 }); }
  } else if (W.nz < -0.4 || W.nx > 0.6) {            // the water park's front: orange with the glass band
    P.r(0, P.y0, len, P.y1, '#e9a24a');
    P.r(0, 3.2, len, 5.0, '#46586b'); for (let x = 0; x < len; x += 1.8) P.r(x, 3.2, x + 0.06, 5.0, '#c9cfd4');
    P.r(0, 0.4, len, 2.9, '#d48f3c');
  } else {                                           // the round hall: pale, a ribbon of glass
    P.r(0, P.y0, len, P.y1, '#dadcde');
    P.r(0, 2.0, len, Math.min(top - 1.2, 7.5), '#4c5e70'); for (let x = 0; x < len; x += 2.0) P.r(x, 2.0, x + 0.07, Math.min(top - 1.2, 7.5), '#c3c9ce');
  }
  edges(P, W, top, '#f4f4f2');
}
function kuursaal(P, W) {                            // the Kuursaal: pale yellow boards, white trim, tall windows
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [239, 227, 180], 0.14, true);
  P.r(0, P.y0, len, 0.6, '#b7ab8c');
  P.r(0, 0, 0.18, top, '#f7f4ea'); P.r(len - 0.18, 0, len, top, '#f7f4ea');
  if (len > 2.5 && top > 2.6) for (let k = 0, m = n(len, 2.4); k < m; k++) {
    const x = ((k + 0.5) * len) / m, y1 = Math.min(top - 0.7, 3.6);
    if (y1 - 0.8 < 1) continue;
    P.win(x - 0.65, 0.8, x + 0.65, y1, { frame: '#f7f4ea', glass: GLASS, T: true, bars: 1, rails: 2, surround: 0.12, sc: '#f7f4ea', sill: 0.08 });
  }
  if (top > 6) for (let k = 0, m = n(len, 2.4); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.5, top - 2.6, x + 0.5, top - 1.0, { frame: '#f7f4ea', glass: GLASS, bars: 1 }); }
  edges(P, W, top, '#f7f4ea');
}

// ------------------------------------------------------------------------------------------------ parts
function mesh(K, group, shadows, within) {
  const m = K.mesh(shadows);
  if (m) { m.userData.within = within; group.add(m); }
}
// Kesklinna sild: the obelisks over the two middle piers, both sides
const SILD = [[2685.3, 1501.4], [2723.8, 1762.0]];
function* sild(world, group, shadows) {
  const K = shapes(), [a, b] = SILD, L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L, nx = -uz, nz = ux;
  for (const t of [0.44, 0.56]) for (const sd of [-1, 1]) {
    const x = a[0] + ux * L * t + nx * sd * 7.6, z = a[1] + uz * L * t + nz * sd * 7.6, y = world.topAt(a[0] + ux * L * t, a[1] + uz * L * t, 1);
    const yaw = Math.atan2(-uz, ux);
    K.box(x, z, y - 0.2, y + 1.3, 1.9, 1.9, yaw, 0xb4aca3, 0xc2bbb2);
    K.box(x, z, y + 1.3, y + 1.55, 1.5, 1.5, yaw, 0xc9c2b9);
    K.post(x, z, y + 1.55, y + 6.6, 0.42, 0xbcb5ac, 4, 0.22);
    K.post(x, z, y + 6.6, y + 7.4, 0.2, 0x3c3f45, 6);
    K.post(x, z, y + 7.4, y + 7.75, 0.28, 0xf3efd8, 8, 0.16);
  }
  yield;
  mesh(K, group, shadows, 700);
}
// the slides out of the water park's round hall: orange tubes winding down on white legs
function* slides(world, group, shadows) {
  const K = shapes(), g = world.heightAt(3548, 3330);
  const helix = (cx, cz, r, y0, y1, turns, a0, hex) => {
    let p = null;
    for (let i = 0, N = Math.round(turns * 22); i <= N; i++) {
      const a = a0 + (i / N) * turns * Math.PI * 2, q = [cx + Math.cos(a) * r, y1 + (y0 - y1) * (i / N), cz + Math.sin(a) * r];
      if (p) K.bar(p, q, 1.2, hex);
      if (i % 11 === 0 && q[1] > g + 1) K.bar([q[0], g, q[2]], [q[0], q[1] - 0.6, q[2]], 0.18, 0xe9ebec);
      p = q;
    }
    return p;
  };
  const e1 = helix(3546, 3322, 5.5, g + 2.5, g + 12.5, 1.6, 0.3, 0xe58a2f);
  K.bar(e1, [e1[0] - 4, g + 1.0, e1[2] + 4], 1.2, 0xe58a2f);
  helix(3542, 3342, 4.2, g + 1.5, g + 9.5, 1.3, 2.2, 0xf0a640);
  yield;
  mesh(K, group, shadows, 700);
}

const SITES = [
  { name: 'keskus', ppm: 12, at: [3045, 1840], need: [[3000, 1800], [3090, 1875]], fronts: [
    { name: 'keskus', sec: '5_4', base: 268, at: [3027, 1815], r: 34, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only: keskus }] },
    { name: 'hansa', sec: '6_4', base: 360, at: [3045, 1860], r: 52, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only: hansaRow }] },
  ] },
  { name: 'bussijaam', at: [3236, 1963], need: [[3195, 1963], [3275, 1963]], fronts: [
    { name: 'bussijaam', sec: '6_4', base: 363, at: [3234, 1963], r: 46, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only: bussijaam }] },
  ] },
  { name: 'kesklinna sild', at: [2705, 1632], need: SILD, build: sild },
  { name: 'tervise paradiis', ppm: 10, at: [3590, 3375], need: [[3530, 3320], [3640, 3440]], build: slides, fronts: [
    { name: 'spa', sec: '6_6', base: 164, at: [3585, 3384], r: 72, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only: spa }] },
  ] },
  { name: 'kuursaal', at: [2600, 3010], need: [[2560, 2980], [2630, 3045]], fronts: [
    { name: 'kuursaal', sec: '5_5', base: 212, at: [2594, 3012], r: 50, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: kuursaal }] },
  ] },
];

export function createPlaces(scene, world, { shadows = true } = {}) {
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
        if (s.fronts) skinHouses(world, group, s.fronts, { label: 'prn ' + s.name, shadows, ppm: s.ppm || 18, far: s.ppm || 18 });
        if (s.build) jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
