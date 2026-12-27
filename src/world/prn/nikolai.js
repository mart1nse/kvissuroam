// Pärnu south of the Kesklinna bridge, batch 4 (Martin, 8 Dec 2026, kaardista): round Nikolai tn between Kuninga and
// Lõuna, from his Street View shots (July 2019) and the Land Board's oblique air photos of 2023 and 2024 (measured,
// never pasted):
//   - St Elisabeth's church: its walls painted at last (it had only its colour): brick-red render, white pilasters and
//     corner stones, the tall round-headed windows with their small panes, the cream tower with its arched openings and
//     clock, the cream south gable with the round window, the wooden doors;
//   - Nikolai 24/1 just south of it: the little red wooden house with its cream shutters;
//   - Steffani on the Lõuna corner: dark red boards below, white half-timbering above, the terrace in front behind its
//     orange slatted fence with the flower tiles, under the two white tent roofs;
//   - Nikolai 13 on the Kuninga corner: the restaurant's glass on the ground floor, grey-green boards above and the
//     half-timbered gable to Kuninga.
// Walls are painted a wall at a time through skinHouses (14 px a metre, the church at 12), the terrace in one plain-colour
// mesh, when the car comes within 420 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { DRIVE_IN } from '../../city.js';

const SQ = '5_4', SX = 2400, SZ = 1760;
// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 407, base: 457, base: 412, base: 416, base: 400)
const RED = 0xa86a58;
const GLASS = '#5a6a7c';

export function nikolaiWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 14) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, SQ, SX, SZ, [
    e(457, 2967, 2229, 0xe8dcc0, 0xc98a72, 12),           // the church's east end
    e(412, 2942, 2245, 0xa8564a, RED, 9),                 // Nikolai 24/1
    e(416, 2956, 2245, 0xefe8d8, RED), e(416, 2956, 2265, 0xefe8d8, RED),            // Steffani
    e(400, 2917, 2212, 0x96aa9f, RED), e(400, 2914, 2235, 0x96aa9f, RED),            // Nikolai 13
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// St Elisabeth's: red render, white pilasters, tall round-headed windows; the tower and the south gable cream
const ERED = '#c98670', EWHITE = '#f2ede2', ECREAM = '#e8dcc0';
function church(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
  const tower = Math.hypot(mx - 2937.4, mz - 2211.3) < 5.5 && W.peak > 18;
  const gable = W.nz > 0.9 && mz > 2235;
  const tall = (x, y0, y1, w) => {                                       // a round-headed window with small panes
    P.r(x - w - 0.15, y0 - 0.15, x + w + 0.15, y1, EWHITE); P.arc(x, y1, w + 0.15, EWHITE, Math.PI, Math.PI * 2);
    P.r(x - w, y0, x + w, y1, '#4c535b'); P.arc(x, y1, w, '#4c535b', Math.PI, Math.PI * 2);
    for (let y = y0 + 0.5; y < y1 + w * 0.7; y += 0.5) P.r(x - w, y - 0.02, x + w, y + 0.02, 'rgba(235,235,228,0.55)');
    for (let k = 1; k < 4; k++) { const xx = x - w + (2 * w * k) / 4; P.r(xx - 0.02, y0, xx + 0.02, y1 + w * 0.6, 'rgba(235,235,228,0.55)'); }
  };
  if (tower) {
    P.r(0, P.y0, len, P.y1, ECREAM);
    P.weather(0, P.y0, len, P.y1, 0.14, 407);
    P.r(0, P.y0, 0.45, P.y1, EWHITE); P.r(len - 0.45, P.y0, len, P.y1, EWHITE);
    for (let y = 6; y < P.y1; y += 6.5) P.r(0, y, len, y + 0.35, EWHITE);
    if (len > 3) {
      if (W.peak > 30 && P.y1 > 26) { P.arc(len / 2, 27.5, 0.95, EWHITE); P.arc(len / 2, 27.5, 0.8, '#3f4247'); P.line(len / 2, 27.5, len / 2, 28.1, '#e9dfb8', 0.08); P.line(len / 2, 27.5, len / 2 + 0.4, 27.5, '#e9dfb8', 0.08); }
      tall(len / 2, 21.0, 23.4, 0.5);
      if (!raised) { tall(len / 2, 9.5, 12.5, 0.55); P.r(len / 2 - 0.9, 0, len / 2 + 0.9, 3.4, '#6b4c3a'); P.arc(len / 2, 3.4, 0.9, '#6b4c3a', Math.PI, Math.PI * 2); P.r(len / 2 - 0.03, 0, len / 2 + 0.03, 3.4, '#4e382b'); }
    }
    return;
  }
  P.r(0, P.y0, len, P.y1, gable ? ECREAM : ERED);
  P.weather(0, P.y0, len, P.y1, 0.2, Math.round(mx + mz));
  if (raised) { P.r(0, P.y0, len, P.y0 + 0.4, EWHITE); return; }
  P.r(0, P.y0, len, 1.0, '#b9ab98');
  P.r(0, 1.0, 0.6, top, EWHITE); P.r(len - 0.6, 1.0, len, top, EWHITE);
  for (let y = 1.4; y < top; y += 0.9) { P.r(0.6, y, 0.95, y + 0.45, EWHITE); P.r(len - 0.95, y, len - 0.6, y + 0.45, EWHITE); }      // corner stones
  P.r(0, top - 0.7, len, top, EWHITE);
  if (gable) {                                                             // the south gable: the round window, two tall ones
    const y = Math.min(P.y1 - 3, top + 2.5);
    if (P.y1 > top + 3) { P.arc(len / 2, y, 1.3, EWHITE); P.arc(len / 2, y, 1.1, '#4c535b'); for (let k = 0; k < 8; k++) { const a = (k * Math.PI) / 4; P.line(len / 2, y, len / 2 + Math.cos(a) * 1.1, y + Math.sin(a) * 1.1, EWHITE, 0.07); } }
    if (len > 7) { tall(len * 0.3, 4.5, top - 3.0, 0.7); tall(len * 0.7, 4.5, top - 3.0, 0.7); }
    return;
  }
  const m = n(len - 1.4, 4.3);
  for (let k = 0; k < m; k++) {
    const x = 0.7 + ((k + 0.5) * (len - 1.4)) / m;
    if (k > 0) P.r(x - (len - 1.4) / m / 2 - 0.25, 1.0, x - (len - 1.4) / m / 2 + 0.25, top - 0.7, EWHITE);      // pilasters
    if (top > 9) tall(x, 3.6, top - 3.2, 0.85);
  }
  if (W.nx < -0.9 && len > 12) { P.r(len * 0.5 - 0.9, 0, len * 0.5 + 0.9, 3.2, '#6b4c3a'); P.arc(len * 0.5, 3.2, 0.9, '#6b4c3a', Math.PI, Math.PI * 2); }
}

// Nikolai 24/1: red boards, white frames, cream shutters
function red(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [168, 86, 70], 0.15);
  P.weather(0, P.y0, len, P.y1, 0.1, 412);
  if (raised) return;
  P.r(0, P.y0, len, 0.6, '#8b8277');
  P.r(0, 0.6, 0.2, top, '#f2ead6'); P.r(len - 0.2, 0.6, len, top, '#f2ead6');
  const m = n(len - 0.6, 2.4), door = W.nx < -0.9 && len > 9 ? Math.floor(m / 2) : -1;
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (k === door) { P.door(x - 0.6, x + 0.6, 2.4, '#f0e6cf', { frame: '#f6f1e4', panels: 0, light: 0.8 }); P.text('24', x + 1.05, 2.6, 0.28, '#f6f1e4'); continue; }
    P.win(x - 0.55, 1.1, x + 0.55, 2.6, { frame: '#f8f4ea', glass: GLASS, bars: 1, rails: 1, sill: 0.08 });
    P.r(x - 1.0, 1.05, x - 0.62, 2.65, '#efe2c2'); P.r(x + 0.62, 1.05, x + 1.0, 2.65, '#efe2c2');
  }
  P.r(0, top - 0.25, len, top, '#f2ead6');
  if (P.y1 > top + 1.6 && len < 11) P.win(len / 2 - 0.45, top + 0.6, len / 2 + 0.45, Math.min(P.y1 - 0.5, top + 1.9), { frame: '#f8f4ea', glass: GLASS, bars: 1, sill: 0 });
}

// Half-timbering over a wall from y0 up: posts, a rail, braces
function timber(P, len, y0, y1, beam = '#6f4c3c') {
  P.r(0, y0, len, y0 + 0.2, beam); P.r(0, y1 - 0.2, len, y1, beam);
  const k = Math.max(2, Math.round(len / 1.4));
  for (let i = 0; i <= k; i++) { const x = (i * len) / k; P.r(x - 0.1, y0, x + 0.1, y1, beam); }
  const ym = (y0 + y1) / 2;
  P.r(0, ym - 0.08, len, ym + 0.08, beam);
  for (let i = 0; i < k; i += 2) { const x0 = (i * len) / k, x1 = ((i + 1) * len) / k; P.line(x0, y0 + 0.2, x1, ym, beam, 0.14); }
}

// Steffani: dark red boards below, white half-timbering above
function steffani(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#efe8d8');
  P.weather(0, P.y0, len, P.y1, 0.08, 416);
  if (raised) { if (P.y1 - W.foot > 1) timber(P, len, W.foot, P.y1); return; }
  P.boards(0, P.y0, len, Math.min(top, 3.3), [146, 72, 60], 0.15);
  const m = n(len - 0.6, 2.3);
  for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.6, 0.9, x + 0.6, 2.7, { frame: '#f4efe4', glass: GLASS, bars: 1, rails: 1, sill: 0.06 }); }
  if (top > 4.2) {
    timber(P, len, 3.3, top);
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.5, 3.9, x + 0.5, Math.min(top - 0.4, 5.3), { frame: '#f4efe4', glass: GLASS, bars: 1, sill: 0 }); }
  }
  if (P.y1 > top + 1.4) timber(P, len, top, P.y1);
}

// Nikolai 13: the restaurant's glass, grey-green boards above, the half-timbered gable to Kuninga
function nik13(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  if (raised && W.peak > 12) { P.r(0, P.y0, len, P.y1, '#efe6cf'); timber(P, len, W.foot, P.y1, '#6b4a3a'); if (len > 4) P.win(len / 2 - 1.0, W.foot + 1.2, len / 2 + 1.0, W.foot + 2.7, { frame: '#f6f1e4', glass: GLASS, bars: 2, sill: 0 }); return; }
  P.boards(0, P.y0, len, P.y1, [150, 170, 160], 0.16);
  P.weather(0, P.y0, len, P.y1, 0.1, 400);
  if (raised) return;
  const street = (W.nx > 0.9 || W.nz < -0.9) && len > 8;
  if (street) {
    P.r(0, P.y0, len, 3.6, '#4b4f52');
    for (let x = 0.3; x + 2.2 < len; x += 2.5) P.win(x, 0.3, x + 2.2, 3.3, { frame: '#3a3d40', glass: '#5d6c78', bars: 1, sill: 0, fw: 0.08 });
    P.r(0, 3.6, len, 3.85, '#f2ede2');
  }
  const m = n(len - 0.6, 2.4);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (!street) P.win(x - 0.55, 1.1, x + 0.55, 2.7, { frame: '#f6f1e4', glass: GLASS, T: true, sill: 0.06 });
    if (top > 6) P.win(x - 0.55, 4.6, x + 0.55, 6.2, { frame: '#f6f1e4', glass: GLASS, T: true, sill: 0.06, surround: 0.1, sc: '#f6f1e4' });
  }
  P.r(0, top - 0.25, len, top, '#f2ede2');
  if (P.y1 > top + 1.5 && len < 14) timber(P, len, top, P.y1);
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // Steffani's terrace: the orange slatted fence with its flower tiles along Nikolai and Lõuna, the two white tent roofs
  // on the pavement, 0.4 m inside the kerbs (x 2938.9 on Nikolai, z ~2275.5 on Lõuna), from the covered terrace's corner
  const runs = [[[2939.4, 2264.6], [2939.4, 2275.0]], [[2939.4, 2275.0], [2957.5, 2274.9]]];
  for (const [p, q] of runs) {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / l, uz = (q[1] - p[1]) / l, nx = uz, nz = -ux;
    const g = Math.min(h(...p), h(...q));
    K.wall(p, q, g - 0.1, g + 0.35, 0x7d6a5c); K.wall(q, p, g - 0.1, g + 0.35, 0x7d6a5c);
    K.bar([p[0], g + 0.35, p[1]], [q[0], g + 0.35, q[1]], 0.05, 0xd9894a);
    K.bar([p[0], g + 1.15, p[1]], [q[0], g + 1.15, q[1]], 0.06, 0xd9894a);
    for (let s = 0.08; s < l; s += 0.16) { const x = p[0] + ux * s, z = p[1] + uz * s; K.box(x, z, g + 0.35, g + 1.12, 0.09, 0.025, Math.atan2(-uz, ux), 0xe39a58, 0xe39a58); }
    for (let s = 1.2; s < l - 0.6; s += 2.4) {                       // the tiles: white with a green and red flower, on both sides
      const x = p[0] + ux * s, z = p[1] + uz * s;
      for (const sd of [1, -1]) {
        const o = 0.03 * sd, a = [x - ux * 0.35 + nx * o, z - uz * 0.35 + nz * o], b = [x + ux * 0.35 + nx * o, z + uz * 0.35 + nz * o];
        K.quad([a[0], g + 0.55, a[1]], [b[0], g + 0.55, b[1]], [b[0], g + 0.95, b[1]], [a[0], g + 0.95, a[1]], 0xf3f0e8);
        K.quad([x - ux * 0.15 + nx * o * 1.5, g + 0.65, z - uz * 0.15 + nz * o * 1.5], [x + ux * 0.15 + nx * o * 1.5, g + 0.65, z + uz * 0.15 + nz * o * 1.5], [x + ux * 0.15 + nx * o * 1.5, g + 0.85, z + uz * 0.15 + nz * o * 1.5], [x - ux * 0.15 + nx * o * 1.5, g + 0.85, z - uz * 0.15 + nz * o * 1.5], sd > 0 ? 0x7fae7a : 0xd96a6a);
      }
    }
  }
  yield;
  for (const [cx, cz] of [[2942.5, 2260.0], [2945.0, 2270.5]]) {
    const g = h(cx, cz), r = 3.2, e = g + 2.7, top = g + 5.0;
    for (const [dx, dz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.post(cx + dx * r * 0.95, cz + dz * r * 0.95, g, e, 0.05, 0xe8e6e0, 5);
    const c = [[cx - r, cz - r], [cx + r, cz - r], [cx + r, cz + r], [cx - r, cz + r]];
    for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4]; K.tri([a[0], e, a[1]], [b[0], e, b[1]], [cx, top, cz], 0xf4f3ee); K.tri([b[0], e, b[1]], [a[0], e, a[1]], [cx, top, cz], 0xe2e0da); K.wall(a, b, e - 0.4, e, 0xd98a52); }
  }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 600; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, base, x, z, r, only) => ({ name, sec: SQ, base, at: [x, z], r, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'nikolai', ppm: 13, at: [2940, 2240], need: [[2950, 2219], [2956, 2255], [2917, 2222]], build: parts, fronts: [
    ...(DRIVE_IN ? [] : [F('elisabeth', 407, 2950, 2219, 25, church)]),        // (halls.js has it, its doors open)
    F('elisabeth east', 457, 2967, 2229, 12, church),
    F('nikolai 24/1', 412, 2942, 2245, 9, red),
    F('steffani', 416, 2956, 2254, 21, steffani),
    F('nikolai 13', 400, 2915, 2224, 22, nik13),
  ] },
];

export function createNikolai(scene, world, { shadows = true } = {}) {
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
