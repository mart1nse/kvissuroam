// Kadaka tee 3a: the row of car workshops at the Mustamäe end of Kadaka tee, with its car park (Martin, 30 Nov 2026,
// on the list of Tallinn's car places, "Paldiski mnt and Kadaka tee industrial area: tuning shops and garages":
// "very nice expert detailing to all these areas based on ortos mapillary etc. Tone of the tarmac, lines, facades
// kerbstones everything"). Tallinn only.
//
//  - The row itself, 111 m of white render stepping up and down along the yard (one block on the map, blank till
//    now): its front painted as it stands, the workshops' doors and openings, the windows over them, the boards
//    over the doors, the two pink stair towers and the four pink piers between the doors.
//  - The car park before it: old pale tarmac, the row of bays under the hedge, the double row in the middle with
//    its small lawn island, the double row along the east side; cars in some of the bays.
//  - The brick chimney of the old boiler house behind the row, 40 m of it, seen from all over Mustamäe.
//  - The willows between the car park and Kadaka tee, a few tyres by a workshop's door.
//
// Measured: the bays and the kerbs on the Land Board's 2025 air photo at 10 cm a pixel, in the row's own frame
// (nothing of the photo is pasted); the front on the 2024 slanted air photo, a metre mark every 2 m along the
// wall's foot, and on street photos of 2018 (the piers were orange then). The walls' heights are the map's.
// By eye: the windows' heights, the chimney's height, the willows' places. The boards carry what such a row
// sells (the real ones name the firms). Parked cars: KD_CARS (src/world/parked.js). Built in small steps through
// the work queue when the car comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, inRing, boxOf, painterFor, glass, wallQuads, tyrePile, instanced } from './culture.js';

// the row's frame: u east along its front from its west corner, v south (the car park lies at v < 0)
const F = frame([-9142.1, 5441.5], [0.88861723, 0.45864955]);
const lp = (list) => list.map(([u, v]) => F.at(u, v));
const SEC = '-13_9', SX0 = -9120, SZ0 = 4960, BASE = 923;
const CENTRE = F.at(55, -15);

// ---------------------------------------------------------------- the ground
// the car park's tarmac (its east side and its north-east corner reach into the map's own streets)
const LOT_UV = [[-5.5, -38.5], [5.5, -39.5], [5.5, -47.2], [96.5, -47.2], [98.5, -50], [106.5, -50], [106.5, -37], [113, -36], [113, 2.5], [111.3, 2.5], [111.3, -2.4], [90.3, -2.6], [90.3, 0.7], [-5.5, 0.7]];
const LOT = lp(LOT_UV), LOTBOX = boxOf([LOT]);
const inLot = (x, z) => x > LOTBOX[0] && x < LOTBOX[2] && z > LOTBOX[1] && z < LOTBOX[3] && inRing(LOT, x, z);
const TONE = 'rgb(184,131,60)';                             // (as roadtex.js reads it: pale, a little warm, smooth: the photo's parked cars must not show through)
if (TALLINN) surfaceArea(LOT, SURFACE.PAVED);
// the bays: under the hedge, the double row, the block by the east side
const BAY = 2.7, ROW0 = 6.8, NORTH = { n: 33, v0: -46.7, v1: -41.7 }, MID = { n: 33, v0: -32.3, spine: -27.2, v1: -22.1 };
const EAST = { n: 12, w: 2.55, v0: -35, u0: 101.3, spine: 106.5, u1: 111.7 };
const ISLE = { u0: 79.5, u1: 84.5, v: -24.9, half: 2.0 };  // the lawn island in the double row's south half (its ends are round)
function lines() {
  const out = [], bar = (u0, v0, u1, v1) => out.push([F.at(u0, v0), F.at(u1, v1)]);
  for (let k = 0; k <= NORTH.n; k++) bar(ROW0 + BAY * k, NORTH.v0, ROW0 + BAY * k, NORTH.v1);
  for (let k = 0; k <= MID.n; k++) { const u = ROW0 + BAY * k; bar(u, MID.v0, u, u > ISLE.u0 - ISLE.half - 0.5 && u < ISLE.u1 + ISLE.half + 0.5 ? MID.spine : MID.v1); }
  for (let k = 0; k < 9; k++) bar(ROW0 + (BAY * MID.n * k) / 9, MID.spine, ROW0 + (BAY * MID.n * (k + 1)) / 9, MID.spine);
  for (let k = 0; k <= EAST.n; k++) bar(EAST.u0, EAST.v0 + EAST.w * k, EAST.u1, EAST.v0 + EAST.w * k);
  for (let k = 0; k < 3; k++) bar(EAST.spine, EAST.v0 + (EAST.w * EAST.n * k) / 3, EAST.spine, EAST.v0 + (EAST.w * EAST.n * (k + 1)) / 3);
  return out;
}

export function kdVectors(vectors) {
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // the map's lane through the car park: no lines of its own there
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || r.nomark || !r.pts.some((p) => inLot(p[0], p[1]))) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inLot(x, z) && (!keep || keep(x, z));
  }
  over.push({ cover: '#ff0', outer: LOT });
  tone.push({ outer: LOT, tone: TONE });
  for (const [a, b] of lines()) bars.push(a[0], a[1], b[0], b[1], 0.1, 0);
}

// the row is one block the colour survey does not know: its own white, no made-up windows (its front is painted here)
export function kdWalls(walls) {
  const [x, z] = F.at(52, 22);
  plainColours(walls, SEC, SX0, SZ0, [{ base: BASE, x, z, wall: 0xe4e3df, roof: 0x8b8c8a, reach: 80 }]);
}

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw)
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 3391;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // a car at (u, v) heading (du, dv) in the row's frame
  const car = (u, v, du, dv) => {
    const [x, z] = F.at(u, v), dx = F.U[0] * du + F.V[0] * dv, dz = F.U[1] * du + F.V[1] * dv;
    out.push([x, z, Math.atan2(dx, -dz) + (rnd() - 0.5) * 0.06, IDS[Math.floor(rnd() * IDS.length)], PAINTS[out.length % PAINTS.length]]);
  };
  // n bays from a0, each w wide: `share` of them taken, `most` at most; put(middle of the bay, which way round)
  const row = (a0, n, w, share, most, put, skip = () => false) => {
    let got = 0;
    for (let j = 0; j < n && got < most; j++) {
      const q = rnd(), flip = rnd() < 0.2 ? -1 : 1, a = a0 + (j + 0.5) * w;
      if (q > share || skip(a)) continue;
      got++; put(a, flip);
    }
  };
  row(ROW0, NORTH.n, BAY, 0.3, 8, (u, f) => car(u, -44.3, 0, -f));                                             // under the hedge, nose to it
  row(ROW0, MID.n, BAY, 0.3, 8, (u, f) => car(u, -29.8, 0, f));                                                // the double row's north half
  row(ROW0, MID.n, BAY, 0.26, 6, (u, f) => car(u, -24.6, 0, -f), (u) => u > ISLE.u0 - ISLE.half - 1.4 && u < ISLE.u1 + ISLE.half + 1.4);   // and its south half, not on the island
  row(EAST.v0, EAST.n, EAST.w, 0.5, 5, (v, f) => car(103.9, v, f, 0));                                         // the east block's two halves
  row(EAST.v0, EAST.n, EAST.w, 0.45, 5, (v, f) => car(109.1, v, -f, 0));
  for (const [u, v] of [[57.3, -3.3], [92.6, -5.6], [95.4, -5.6]]) if (rnd() < 0.8) car(u, v, 0, 1);               // nosed up to the wall
  return out;
}
export const KD_CARS = TALLINN ? cars() : [];

// ---------------------------------------------------------------- the row's front
// Its runs from west to east: [from u, to u, the wall's v, its top (m over the sea), pink (a stair tower)].
const RUNS = [[0, 5.9, -0.12, 17.9], [5.9, 18.0, -0.12, 18.8], [18.0, 24.36, -0.12, 20.9], [24.36, 28.47, -2.06, 21.3, 1], [28.45, 54.57, 0.24, 20.9], [54.57, 67.25, 0.42, 20.0], [67.25, 72.33, 0.57, 19.1],
  [72.34, 74.88, -0.37, 20.4, 1], [74.87, 90.07, 1.25, 19.3], [90.13, 111.1, -2.86, 14.1]];
const runAt = (u) => RUNS.find((r) => u >= r[0] && u <= r[1]) || RUNS[RUNS.length - 1];
// the towers' side walls: [u, from v, to v, top, 1 facing west / -1 facing east]
const SIDES = [[24.36, -2.06, -0.05, 21.3, 1], [28.47, -1.93, 0.24, 21.3, -1], [72.34, -0.37, 0.59, 20.4, 1], [74.88, -0.33, 1.25, 20.4, -1]];
// the pink piers between the doors: [from u, to u] (0.45 m proud of the wall, a door in two of them)
const PIERS = [[35.1, 37.0, 1], [47.2, 49.3, 1], [59.0, 61.2, 0], [65.4, 67.6, 0]];
// What is on the wall, west to east. Heights from the ground, but an 'up' window hangs from the wall's top.
//   open: a workshop's open door, dark inside [u0, u1, height]     door: a sectional door with its row of panes
//   win: a window [u0, u1, sill, head]     up: an upper window     glz: a glazed door [u0, u1, height]
//   sign: a board [u0, u1, y0, y1, its colour, the letters' colour, the word]     tw: a stair tower's column of windows
const FRONT = [
  ['open', 2.3, 6.4, 2.9], ['win', 7.8, 11.1, 0.9, 3.0], ['glz', 11.3, 12.3, 2.2], ['win', 13.5, 17.5, 0.9, 3.0], ['sign', 11.6, 14.6, 3.45, 4.3, '#c9474c', '#f4f1ec', 'VARUOSAD'], ['up', 8.8, 12.0], ['up', 13.4, 16.7],
  ['open', 19.3, 23.4, 3.8], ['sign', 19.2, 23.5, 3.85, 4.55, '#e3cd5e', '#3b3a36', 'AUTOKAUBAD'], ['up', 20.0, 23.3],
  ['tw', 24.9, 25.9], ['tw', 27.0, 28.0], ['sign', 25.95, 26.95, 5.0, 5.9, '#ecebe7', '', ''],
  ['sign', 30.2, 34.9, 3.9, 4.75, '#efeeea', '#33456f', 'TEHNOÜLEVAATUS'], ['open', 32.0, 34.9, 3.8], ['up', 31.6, 34.9], ['win', 37.6, 38.6, 1.2, 2.4], ['up', 37.5, 40.7], ['win', 43.8, 47.1, 3.3, 4.4], ['up', 43.7, 47.1],
  ['door', 49.7, 53.5, 4.0], ['up', 49.6, 52.6],
  ['win', 55.7, 58.9, 1.0, 3.2], ['up', 55.5, 58.9], ['door', 61.5, 64.2, 3.4], ['sign', 61.4, 64.3, 3.5, 4.3, '#ebe9e4', '#c9474c', 'REHVID'], ['up', 61.1, 64.0], ['open', 67.9, 71.0, 3.0], ['up', 67.8, 69.6],
  ['glz', 75.4, 77.3, 2.4], ['up', 75.2, 77.4], ['door', 78.6, 83.0, 3.6], ['sign', 79.1, 82.5, 3.8, 4.65, '#c9474c', '#f4f1ec', 'AUTOHELI'], ['up', 78.3, 83.2], ['door', 85.2, 88.3, 3.6],
  ['sign', 85.4, 88.1, 3.8, 4.4, '#ebe9e4', '#a8842a', 'AUTOREMONT'], ['up', 84.3, 89.1],
  ['win', 90.6, 92.5, 2.0, 3.1], ['win', 93.3, 95.4, 2.0, 3.1], ['open', 97.5, 100.4, 3.0], ['sign', 97.2, 100.7, 3.1, 3.95, '#e0875a', '#f6f2ea', 'AUTOTEENINDUS'], ['win', 102.3, 103.3, 1.3, 2.4],
  ['glz', 104.4, 105.6, 2.1], ['sign', 104.2, 108.4, 3.0, 3.7, '#4a4f58', '#dcdad4', 'KONTOR'], ['win', 107.5, 108.5, 1.3, 2.4],
];
const COL = { wall: '#e6e5e1', pink: '#e4c3cb', plinth: '#a9a9a5', frame: '#33373c', door: '#a7aaad', dark: '#2a2e33' };
// the picture: two strips of the front, each 58 m long and 12.6 m high from YB up, drawn as seen from the car park
// (the east end on the left); the east strip's last metres are plain pink and plain white for the towers' sides
const PPM = 26, SW = 58, SH = 12.6, YB = 8.8, CUT = 55.2, STRIP = [{ u1: 58, y: 0 }, { u1: 113, y: 13.0 }];
const AW = SW * PPM, AH = Math.ceil((13.0 + SH) * PPM);
const stripOf = (u) => (u <= CUT ? 0 : 1);            // (nothing on the wall crosses CUT)
const REG = (i) => ({ x: 0, y: STRIP[i].y, w: SW, h: SH });
const PINK = [0.25, 1.05];                                  // (metres of the east strip, from its left edge)

// the chimney: its foot, its radius at the foot and at the top, its height
const CHIM = { at: F.at(86.4, 45.4), r0: 3.1, r1: 1.85, h: 40 };
// the willows on the strip between the car park and Kadaka tee: [u, height, crown]
const WILLOWS = [[9, 5.5, 3.0], [15.5, 6, 3.2], [22, 5, 2.8], [29, 6.5, 3.2], [36.5, 5.5, 3.0], [44, 6, 3.2], [51, 5, 2.8], [59, 6, 3.0], [65.5, 5.5, 3.0], [74, 4.5, 2.6], [86, 6, 3.2], [91.5, 5, 2.8]];

export function createKadaka(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the tarmac, and the strip's own willows in place of the map's
  world.addClearing({ test: (x, z) => { if (inLot(x, z)) return true; const [u, v] = F.sv(x, z); return u > 3 && u < 98 && v > -53.2 && v < -47; } });
  world.addTrees(WILLOWS.map(([u, hh, crown], i) => [...F.at(u, -50 + (i % 3) * 0.4), hh, crown, 0]));
  // what stops a car: the piers, the chimney, the tyres by the wall; the island's kerb is a step
  const solids = PIERS.map(([u0, u1]) => { const [x, z] = F.at((u0 + u1) / 2, runAt((u0 + u1) / 2)[2] - 0.22); return { x, z, yaw: F.YAW, hx: (u1 - u0) / 2, hz: 0.25 }; });
  solids.push({ x: CHIM.at[0], z: CHIM.at[1], yaw: 0, hx: CHIM.r0 * 0.9, hz: CHIM.r0 * 0.9 });
  { const [x, z] = F.at(57.4, 0); solids.push({ x, z, yaw: F.YAW, hx: 2.2, hz: 0.4 }); }
  world.addSolids(solids);
  {
    const c = lp([[ISLE.u0 - ISLE.half, ISLE.v - ISLE.half], [ISLE.u1 + ISLE.half, ISLE.v - ISLE.half], [ISLE.u1 + ISLE.half, ISLE.v + ISLE.half], [ISLE.u0 - ISLE.half, ISLE.v + ISLE.half]]), b = boxOf([c]);
    world.addBump({ x0: b[0], z0: b[1], x1: b[2], z1: b[3], at: (x, z) => { const [u, v] = F.sv(x, z); return u > ISLE.u0 - ISLE.half && u < ISLE.u1 + ISLE.half && Math.abs(v - ISLE.v) < ISLE.half ? 0.14 : 0; } });
  }

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const ground = (u) => h(...F.at(u, runAt(u)[2] - 1.0));

    // ---- the picture of the front
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = COL.wall; g.fillRect(0, 0, cv.width, cv.height);
    const P = [0, 1].map((i) => painterFor(g, REG(i), PPM, k));
    // a rectangle of the front between u0 and u1, heights in metres over the sea
    const on = (u0, u1) => { const i = stripOf((u0 + u1) / 2); return [P[i], STRIP[i].u1 - u1, STRIP[i].u1 - u0]; };
    const rect = (u0, y0, u1, y1, col) => { const [p, a, b] = on(u0, u1); p.r(a, y0 - YB, b, y1 - YB, col); };
    for (const [u0, u1, , top, pink] of RUNS) {
      for (const [a, b] of u0 < CUT && u1 > CUT ? [[u0, CUT], [CUT, u1]] : [[u0, u1]]) {
        const [p, m0, m1] = on(a, b), gy = Math.min(ground(a + 0.3), ground(b - 0.3)) - YB, t = top - YB;
        p.r(m0, 0, m1, SH, pink ? COL.pink : COL.wall);
        // rain streaks under the coping, splashes over the plinth, the coping and the plinth themselves
        p.grad(m0, t - 1.6, m1, t, [[0, 'rgba(96,98,94,0.16)'], [1, 'rgba(96,98,94,0)']]);
        p.grad(m0, gy, m1, gy + 1.1, [[0, 'rgba(110,104,92,0)'], [1, 'rgba(110,104,92,0.14)']]);
        p.r(m0, t - 0.14, m1, t + 0.1, '#8f908c');
        p.r(m0, 0, m1, gy + 0.32, COL.plinth);
      }
    }
    yield;
    for (const [u0, u1] of PIERS) rect(u0, YB, u1, YB + SH, COL.pink);
    { const p = P[1]; p.r(PINK[0] - 0.2, 0, PINK[1] + 0.2, SH, COL.pink); p.grad(PINK[0] - 0.2, SH - 3, PINK[1] + 0.2, SH, [[0, 'rgba(96,98,94,0.1)'], [1, 'rgba(96,98,94,0)']]); }
    let n = 0;
    for (const [kind, u0, u1, a, b, col, ink, word] of FRONT) {
      const [p, m0, m1] = on(u0, u1), um = (u0 + u1) / 2, gy = ground(um) - YB, top = runAt(um)[3] - YB;
      if (kind === 'open') {
        p.r(m0 - 0.12, gy, m1 + 0.12, gy + a + 0.12, '#74777b');
        p.grad(m0, gy, m1, gy + a, [[0, '#15181b'], [0.55, '#23272b'], [1, '#3a3d40']]);
        // a lift's posts and a car's back deep inside
        p.r(m0 + (m1 - m0) * 0.2, gy, m0 + (m1 - m0) * 0.2 + 0.14, gy + a * 0.7, '#3d4a5e'); p.r(m1 - (m1 - m0) * 0.2 - 0.14, gy, m1 - (m1 - m0) * 0.2, gy + a * 0.7, '#3d4a5e');
        p.r(m0 + (m1 - m0) * 0.3, gy + 0.35, m1 - (m1 - m0) * 0.3, gy + 1.25, '#4b5158');
      } else if (kind === 'door') {
        p.r(m0 - 0.1, gy, m1 + 0.1, gy + a + 0.1, '#6f7276');
        p.r(m0, gy, m1, gy + a, COL.door);
        for (let y = gy + 0.5; y < gy + a - 0.05; y += 0.5) p.r(m0, y - 0.015, m1, y + 0.015, 'rgba(0,0,0,0.16)');
        const nw = Math.max(2, Math.round((m1 - m0) / 0.95));
        for (let j = 0; j < nw; j++) { const s = m0 + ((m1 - m0) * (j + 0.5)) / nw; for (const y of [1.6, 2.1]) p.r(s - 0.26, gy + y, s + 0.26, gy + y + 0.3, '#39424b'); }
      } else if (kind === 'win') glass(p, m0, gy + a, m1, gy + b, { bay: 1.1, ys: b - a > 1.5 ? [gy + (a + b) / 2] : [], sky: false, frame: COL.frame });
      else if (kind === 'up') glass(p, m0, top - 3.45, m1, top - 1.35, { bay: 1.1, ys: [top - 2.2], sky: true, frame: COL.frame });
      else if (kind === 'glz') { p.r(m0 - 0.08, gy, m1 + 0.08, gy + a + 0.08, COL.frame); glass(p, m0, gy + 0.06, m1, gy + a, { bay: 1.0, ys: [gy + a - 0.5], sky: false, frame: COL.frame }); }
      else if (kind === 'tw') for (const [y0, y1] of [[1.0, 2.7], [4.3, 6.1], [7.6, 9.4]]) glass(p, m0, gy + y0, m1, gy + y1, { bay: 1.0, ys: [], sky: y0 > 3, frame: COL.frame });
      else if (kind === 'sign') {
        p.r(m0 - 0.04, gy + a - 0.04, m1 + 0.04, gy + b + 0.04, 'rgba(60,62,66,0.5)');
        p.r(m0, gy + a, m1, gy + b, col);
        if (word) p.text(word, (m0 + m1) / 2, gy + (a + b) / 2 - 0.02, Math.min((b - a) * 0.56, ((m1 - m0) * 1.45) / word.length), ink, '700');
      }
      if ((++n & 7) === 7) yield;
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(AW, AH, PPM);
    // (a quad shows its strip from the height y0 up: the strip's top is SH over YB)
    const sub = (i, y0, y1) => ({ x: 0, y: STRIP[i].y + (YB + SH - y1), w: SW, h: y1 - y0 });
    for (const [u0, u1, v, top] of RUNS) {
      for (const [a, b] of u0 < CUT && u1 > CUT ? [[u0, CUT], [CUT, u1]] : [[u0, u1]]) {
        const i = stripOf((a + b) / 2), y0 = Math.min(ground(a + 0.3), ground(b - 0.3)) - 0.3, y1 = top + 0.04;
        Q.face(F.at(b, v - 0.07), F.at(a, v - 0.07), y0, y1, sub(i, y0, y1), STRIP[i].u1 - b, STRIP[i].u1 - a);
      }
    }
    for (const [u, v0, v1, top, west] of SIDES) {
      const y0 = h(...F.at(u - west, v0)) - 0.3, y1 = top + 0.04, a = F.at(u - west * 0.07, west > 0 ? v0 : v1), b = F.at(u - west * 0.07, west > 0 ? v1 : v0);
      Q.face(a, b, y0, y1, sub(1, y0, y1), PINK[0], PINK[1]);
    }
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---- the boxes
    const A = areaKit(world, group, { shadows }), p = A.p;
    const PINKHEX = 0xe4c3cb;
    for (const [u0, u1, door] of PIERS) {
      const um = (u0 + u1) / 2, r = runAt(um), gy = ground(um);
      A.box(F, um, r[2] - 0.22, u1 - u0, 0.45, -0.3, r[3] - gy + 0.35, PINKHEX, gy);
      A.box(F, um, r[2] - 0.22, u1 - u0 + 0.16, 0.6, r[3] - gy + 0.35, r[3] - gy + 0.5, 0x8f908c, gy);
      if (door) { A.box(F, um, r[2] - 0.46, 1.0, 0.04, 0, 2.1, 0x7d4a44, gy); A.box(F, um, r[2] - 0.75, 1.5, 0.6, -0.1, 0.14, 0xaaa9a5, gy); }
    }
    yield;
    // the porch over the office's door at the east end: a hood on two posts
    {
      const gy = ground(105), v = runAt(105)[2];
      A.box(F, 105, v - 0.85, 1.9, 1.7, 2.3, 2.42, 0x9aa0a6, gy);
      for (const du of [-0.85, 0.85]) A.box(F, 105 + du, v - 1.6, 0.06, 0.06, 0, 2.3, 0x7d8288, gy);
    }
    // the island in the double row: kerb, soil, thin grass
    {
      A.island([F.at(ISLE.u0, ISLE.v), F.at(ISLE.u1, ISLE.v)], ISLE.half, 'grey');
      const [x, z] = F.at((ISLE.u0 + ISLE.u1) / 2, ISLE.v);
      p.box(ISLE.u1 - ISLE.u0 + 1.6, 0.05, ISLE.half * 2 - 0.8, 0x7f9a66, x, h(x, z) + 0.18, z, F.YAW);
    }
    yield;
    // the chimney: brick, its iron hoops, the gallery under its top
    {
      const [x, z] = CHIM.at, y = h(x, z) - 0.3, R = (t) => CHIM.r0 + (CHIM.r1 - CHIM.r0) * t;
      p.add(new THREE.CylinderGeometry(CHIM.r1, CHIM.r0, CHIM.h, 20, 1), 0xb8897a, x, y + CHIM.h / 2, z);
      p.add(new THREE.CylinderGeometry(CHIM.r0 + 0.35, CHIM.r0 + 0.5, 2.6, 20, 1), 0xa98072, x, y + 1.3, z);
      for (let j = 1; j <= 12; j++) { const t = j / 13.5; p.add(new THREE.CylinderGeometry(R(t) + 0.05, R(t) + 0.06, 0.16, 20, 1), 0x7c6862, x, y + CHIM.h * t, z); }
      p.add(new THREE.CylinderGeometry(R(0.93) + 0.75, R(0.93) + 0.75, 0.12, 20, 1), 0x6f7074, x, y + CHIM.h * 0.93, z);
      p.add(new THREE.CylinderGeometry(R(0.93) + 0.75, R(0.93) + 0.75, 1.0, 20, 1, true), 0x86878b, x, y + CHIM.h * 0.93 + 0.55, z);
      p.add(new THREE.CylinderGeometry(CHIM.r1 + 0.16, CHIM.r1 + 0.1, 0.7, 20, 1), 0x9c7669, x, y + CHIM.h - 0.2, z);
      p.add(new THREE.CylinderGeometry(CHIM.r1 - 0.3, CHIM.r1 - 0.3, 0.1, 20, 1), 0x1d1b1b, x, y + CHIM.h + 0.16, z);
    }
    yield;
    // the tyres by the wall between two doors: stacks of four to seven
    {
      const list = [], black = new THREE.Color(0x1b1c1f);
      let seed = 11;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (let j = 0; j < 7; j++) { const [x, z] = F.at(55.4 + j * 0.66, runAt(57)[2] - 0.42 - (j % 2) * 0.05); list.push([x, h(x, z) - 0.01, z, rnd() * 6.283, 2 + Math.floor(rnd() * 3) * 0.5, black]); }
      for (const [u, dv] of [[89.2, 0.5], [89.3, 1.15]]) { const [x, z] = F.at(u, runAt(88)[2] - dv); list.push([x, h(x, z) - 0.01, z, rnd() * 6.283, 1.5, black]); }
      for (const im of instanced(tyrePile(), new THREE.MeshLambertMaterial({ vertexColors: true }), list, 32)) { im.castShadow = shadows; group.add(im); }
    }
    yield;
    yield* A.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: KD_CARS.length, lines: lines().length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![F.at(5, -20), F.at(55, -30), F.at(108, -20), F.at(55, 10), CHIM.at].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'kadaka workshops');
    },
  };
}
