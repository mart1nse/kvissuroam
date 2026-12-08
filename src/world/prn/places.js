// Five more of Pärnu's important places (Martin, 5 Dec 2026: "find 5 more important places and detail them"), from the
// Land Board's oblique air photos of 2023 and 2024 (measured, never pasted):
//   - Pärnu Keskus: the white mall with dark glass shop floors, its glass top floor and its name in red, and across the
//     lane the long row on Lai/Aia: ochre with dark window bands, the brick stair tower, the white block, the glass end;
//   - the bus station: the long low hall, pale grey with a teal band over dark glass, doors along the platform side;
//   - (Kesklinna sild's obelisks were here; the whole bridge is src/world/prn/kesklinnasild.js since 8 Dec 2026);
//   - Tervise Paradiis: the white hotel slab (balconies floor by floor to the sea, tall black slits to the car park, its
//     north end on slanted legs, its name on the roof box), the orange water park front with its glass band and name,
//     the round hall's glass ribbon and its west door's columns, and the orange slides winding out of it (redone from
//     Martin's shots, 8 Dec 2026);
//   - (the Kuursaal was here; it is src/world/prn/kuursaal.js since 8 Dec 2026).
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
  const len = W.len, top = Math.min(P.y1, W.eaves), BLUE = '#5f80d8';
  if (W.foot > 26 && len > 6) {                      // the box on the roof with the name on it
    P.r(0, P.y0, len, P.y1, '#f3f3f1');
    if (Math.abs(W.nx) > 0.9) P.text('tervise paradiis', len / 2, (P.y0 + P.y1) / 2 + 0.6, Math.min(2.4, len / 9), BLUE, '700 %px Arial, sans-serif');
    return;
  }
  if (W.mid[0] > 3612 && top > 14) {                 // the hotel slab
    if (W.nx < -0.9) {                               // to the sea: glass doors behind the balconies, floor by floor
      P.r(0, P.y0, len, P.y1, '#e6e9eb');
      for (let y = 1.2; y + 2.4 < top; y += 3.0) {
        P.r(0, y - 0.25, len, y, '#f7f7f5');
        for (let k = 0, m = n(len, 3.0); k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 1.25, y + 0.1, x + 1.25, y + 2.5, { frame: '#d4d8dc', glass: '#5f7488', bars: 1, fw: 0.06, sill: 0 }); }
      }
    } else if (W.nx > 0.9) {                         // to the car park: white, the tall black slits, two ribbons of windows low down
      P.r(0, P.y0, len, P.y1, '#f2f2ef');
      P.weather(0, P.y0, len, P.y1, 0.12, 164);
      for (let x = 3; x < len - 1; x += 7.2) P.r(x, 7.0, x + 0.75, top - 1.0, '#2f3338');
      P.r(0, 2.0, len, 3.4, DGLASS); P.r(0, 4.8, len, 5.9, DGLASS);
      for (let x = 0; x < len; x += 1.5) { P.r(x, 2.0, x + 0.05, 3.4, '#b9bec4'); P.r(x, 4.8, x + 0.05, 5.9, '#b9bec4'); }
    } else {                                         // its ends: white, a blue glass band, the name on the north end
      P.r(0, P.y0, len, P.y1, '#f2f2ef');
      P.r(0.5, 1.0, 1.7, top - 0.8, '#58719a');
      if (W.nz < -0.9 && len > 8) P.text('tervise paradiis', len * 0.55, 11.5, 1.1, BLUE, '700 %px Arial, sans-serif');
    }
  } else if (W.nz < -0.4 || W.nx > 0.6) {            // the water park's front: orange panels with the glass band, its name in blue
    P.r(0, P.y0, len, P.y1, '#efb377');
    for (let x = 0; x < len; x += 2.6) P.r(x, P.y0, x + 0.05, P.y1, '#dba066');
    for (let y = 1.6; y < top; y += 1.6) P.r(0, y, len, y + 0.05, '#dba066');
    P.r(0, 3.2, len, 5.0, '#46586b'); for (let x = 0; x < len; x += 1.8) P.r(x, 3.2, x + 0.06, 5.0, '#c9cfd4');
    P.r(0, 0.4, len, 2.9, '#a9b0b8');
    if (len > 25 && top > 8) P.text('VEEKESKUS  ~  WATERPARK', len / 2, 6.6, 1.5, BLUE, '700 %px Arial, sans-serif');
  } else {                                           // the round hall: pale, a ribbon of glass, its name over the west door
    P.r(0, P.y0, len, P.y1, '#dadcde');
    P.r(0, 2.0, len, Math.min(top - 1.2, 7.5), '#4c5e70'); for (let x = 0; x < len; x += 2.0) P.r(x, 2.0, x + 0.07, Math.min(top - 1.2, 7.5), '#c3c9ce');
    if (W.nx < -0.8 && len > 8 && top > 10) P.text('VEEKESKUS', len / 2, Math.min(top - 1.2, 7.5) + 1.0, 1.1, BLUE, '700 %px Arial, sans-serif');
  }
  edges(P, W, top, '#f4f4f2');
}
// ------------------------------------------------------------------------------------------------ parts
function mesh(K, group, shadows, within) {
  const m = K.mesh(shadows);
  if (m) { m.userData.within = within; group.add(m); }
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
  // the hotel's balconies to the sea: a slab and a pale glass rail each floor, the upper floors over the hall, all of
  // them south of it
  const line = (x0, z0, k, za, zb, ys) => {
    for (const y of ys) {
      const xa = x0 + k * (za - z0) - 1.0, xb = x0 + k * (zb - z0) - 1.0, yaw = Math.atan2(-(zb - za), xb - xa), L = Math.hypot(xb - xa, zb - za);
      K.box((xa + xb) / 2, (za + zb) / 2, y - 0.2, y, L, 2.0, yaw, 0xf1f1ef);
      K.box((xa + xb) / 2 - 0.95, (za + zb) / 2, y, y + 1.0, L, 0.06, yaw, 0xb3c2cf);
    }
  };
  line(3613.9, 3356.8, 0.128, 3347, 3430, [16.2, 19.2, 22.2, 25.2, 28.2]);
  line(3619.4, 3392.8, 0.117, 3398, 3444, [4.2, 7.2, 10.2, 13.2]);
  yield;
  // the slab's north end on its slanted concrete legs over the water park's door
  for (const x of [3616.0, 3622.0]) {
    const z = 3341.2, gl = world.heightAt(x, z);
    K.bar([x, gl, z], [x - 1.8, gl + 6.5, z + 0.3], 0.5, 0xcfd1d3); K.bar([x, gl, z], [x + 1.8, gl + 6.5, z + 0.3], 0.5, 0xcfd1d3);
  }
  // the round hall's west door: four columns under the curved canopy
  { const gw = world.heightAt(3524, 3375); for (let k = 0; k < 4; k++) K.post(3523.6 + Math.abs(k - 1.5) * 0.5, 3366 + k * 6, gw, gw + 8.6, 0.32, 0xe6e8ea, 8); K.box(3525.5, 3375, gw + 8.6, gw + 9.5, 24, 4.6, Math.PI / 2, 0xd9dcdf); }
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
  { name: 'tervise paradiis', ppm: 10, at: [3590, 3375], need: [[3530, 3320], [3640, 3440]], build: slides, fronts: [
    { name: 'spa', sec: '6_6', base: 164, at: [3585, 3384], r: 72, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.5, only: spa }] },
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
