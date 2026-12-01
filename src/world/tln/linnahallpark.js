// The three car parks at Linnahall: the two that flank the promenade south of the hall, where Tallinn's car people
// meet, and the one south of Rumbi tänav by the tram loop (Martin, 30 Nov 2026: "very nice expert detailing to all
// these areas based on ortos mapillary etc. Tone of the tarmac, lines, facades kerbstones everything"; the fifth of
// Tallinn's car places). Tallinn only. The hall itself, its promenade roof and the pier are src/world/tln/linnahall.js.
//
// Read from the Land Board's 2025 air photo at 10 cm a pixel (measured only, never pasted: the planted strips and
// every row's bay lines come from brightness profiles in the rows' own frame), its slanted air photo of May 2024
// looking north and street photos of 2022 and 2023 taken in the lots. All three lie the same way, square to the
// promenade and 5 degrees off the map's east (frame F: u east across the promenade's axis, v south). The map's six
// lamps of the west lot stand in its planted strips already.
//  - the west lot: pale concrete with its joints, no painted bays (people park by the trees); five planted strips
//    21 m apart, each with its row of big limes; the white booth in the first strip;
//  - the east lot: grey tarmac, four hedge strips with their trees, 167 painted bays in six rows at one pitch
//    (2.61 m), the row of slanting bays north of the second strip, the short marks of the bays along the first
//    one, the arrows in the lanes;
//  - the south lot: tarmac inside a pale concrete yard, a row by the north kerb, a double row, a row by the south
//    kerb with the marks of the bays along the street behind it, the lawn islands at the rows' ends.
// Parked cars: LP_CARS (src/world/parked.js), the south lot the fullest as on every photo. Built in small steps
// through the work queue when the car comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { areaKit, frame } from '../handbuilt.js';
import { inRing, boxOf, flatPaint } from './culture.js';
import * as plant from '../plantings.js';

const P0 = [-5245, 2000];                                  // on the promenade's axis
const F = frame(P0, [0.996118, -0.088025]);                // u east (5.05 degrees toward north), v south
const L = F.at;
const CENTRE = L(0, 50);
const rect = (u0, v0, u1, v1) => [L(u0, v0), L(u1, v0), L(u1, v1), L(u0, v1)];

// ---------------------------------------------------------------- the ground
// tones as roadtex.js reads them: brightness, warmth (128 neutral), and 31 to 87 for smooth hand-laid paving that
// lets little of the photo through (the photo has the cars and the bare trees' shadows of the day it was taken)
const TONE = { concrete: 'rgb(188,137,44)', tarmac: 'rgb(166,131,50)', dark: 'rgb(150,129,54)', mend: 'rgb(124,127,50)' };
const WEST = rect(-113.8, -34.9, -28.9, 61.5);
const EAST = [L(28.9, -32.4), L(113.4, -32.4), L(113.4, 58.5), L(44.5, 58.5), L(36.5, 54), L(36.5, 62), L(28.9, 62)];
const SOUTH = [L(-90.3, 100.7), L(-43.5, 100.7), L(-43.5, 89.5), L(-28.9, 89.5), L(-28.9, 141), L(-101, 141), L(-101, 136), L(-105, 131), L(-113, 131), L(-113, 120.4), L(-102.4, 120.4)];
const SOUTHTAR = rect(-83.5, 107.5, -41, 133.7);           // the tarmac inside the south lot's concrete
const LOTS = [WEST, EAST, SOUTH], BOXES = LOTS.map((r) => boxOf([r]));
const inLot = (x, z) => LOTS.some((r, k) => x > BOXES[k][0] && x < BOXES[k][2] && z > BOXES[k][1] && z < BOXES[k][3] && inRing(r, x, z));
// (for the tyres' grip and sound: the map's 1 m surface cells, before the map squares load)
if (TALLINN) for (const r of LOTS) surfaceArea(r, SURFACE.PAVED);

// ---------------------------------------------------------------- the planted strips
// the west lot's: the line of the kerb the trees stand by, the strip reaching 3.9 m south of it
const WS = [-26.5, -5.8, 15.2, 36.2, 57.0], WBAND = 3.9, WU0 = -112.6, WU1 = -36.2;
// the east lot's hedge strips: [u0, u1, v0, v1]
const HEDGES = [[37.6, 113, -24.9, -21.0], [37.2, 113.2, -4.4, -0.5], [37.2, 113.2, 17.6, 20.6], [36.2, 108.2, 37.8, 40.8]];
// their hedges: leafy lumps like the map's own, laid with the map squares (src/world/plantings.js)
if (TALLINN) for (const [u0, u1, v0, v1] of HEDGES) plant.hedge([L(u0 + 0.7, (v0 + v1) / 2), L(u1 - 0.7, (v0 + v1) / 2)], 0.85, v1 - v0 - 1.5);
// the trees, where each trunk's shadow starts on the air photo: u along each strip
const WTREES = [[-106.4, -98.2, -89.4, -80.6, -72.5, -63.9, -54.8, -46, -37.4], [-106.6, -89.7, -81, -71.1, -64.4, -53.5, -42.9, -36.4], [-106.8, -98.5, -90, -81.7, -61.9, -52.3, -43.5],
  [-107.6, -99, -90.5, -80.8, -72.5, -64.7, -55.1, -44.9, -36.8], [-108.6, -98.3, -90.2, -82.5, -73.8, -64, -52.6, -44, -36.8]];
const ETREES = [[42.2, 52.1, 60.5, 69.1, 79.5, 87.6, 95.5, 104.2], [43, 51.5, 60.9, 68.6, 77.5, 85.1, 94.6, 102.9, 112.1], [43.2, 51.5, 60.4, 68.5, 76.9, 85.6, 95, 102.7, 110.5], [42.6, 51.1, 59.6, 68.1, 76.2, 85.1, 93.7, 101.6]];
const VERGE = [64, 72.5, 81, 89.5, 98, 106.5];             // the limes between the east lot and Rumbi (v 60.2)
function trees() {
  const out = [];
  let seed = 9173;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  WTREES.forEach((row, i) => { for (const u of row) { const [x, z] = L(u, WS[i] + 0.9); out.push([x, z, 12 + rnd() * 3, 8.6 + rnd() * 1.8, 0]); } });
  ETREES.forEach((row, i) => { const [, , v0, v1] = HEDGES[i]; for (const u of row) { const [x, z] = L(u, (v0 + v1) / 2); out.push([x, z, 10 + rnd() * 2.5, 7 + rnd() * 1.6, 0]); } });
  for (const u of VERGE) { const [x, z] = L(u, 60.2); out.push([x, z, 12 + rnd() * 2, 8.5 + rnd() * 1.5, 0]); }
  return out;
}
// the white booth in the west lot's first strip, and the lamps of the east lot (the map has none there)
const BOOTH = [-51.1, -24.4, 2.4, 2.8];
const ELAMPS = [[56, -22.9], [94, -22.9], [56, 19.1], [94, 19.1]];

// ---------------------------------------------------------------- the rows
// A half row: bays side by side along u, from a0, n of them w wide, reaching d from the line v = c toward `side`
// (a double row's middle line, or a single row's kerb). mid: this half draws the double row's middle line.
// kind 'bare': no painted lines (the west lot), the row is only where cars stand.
const ROWS = [];
const row = (c, side, a0, n, w, d, mid = 0, kind = '') => ROWS.push({ c, side, a0, n, w, d, mid, kind, lot: c > 90 ? 2 : a0 > 0 ? 1 : 0 });
const at = (r, t, e) => L(t, r.c + r.side * e);
WS.forEach((s, i) => { if (i) row(s, -1, -112.2, 29, 2.6, 5, 0, 'bare'); if (i < 4) row(s + WBAND, 1, -112.2, 29, 2.6, 5, 0, 'bare'); });
row(-0.5, 1, 37.3, 29, 2.61, 5.2);                                                  // the east lot: south of the second strip,
row(17.6, -1, 37.3, 29, 2.61, 5); row(20.6, 1, 37.3, 29, 2.61, 5);                  // either side of the third
row(37.8, -1, 37.3, 27, 2.61, 5); row(40.8, 1, 37.3, 27, 2.61, 5);                  // and the fourth,
row(58.5, -1, 45.1, 26, 2.61, 5);                                                   // and by the south kerb
row(100.7, 1, -90.3, 14, 2.73, 5);                                                  // the south lot: by the north kerb,
row(116.8, -1, -82.4, 13, 2.73, 5.2, 1); row(116.8, 1, -82.4, 13, 2.73, 5.2);       // the double row,
row(133.8, -1, -83.5, 14, 2.83, 5.3);                                               // by the south kerb
// the slanting bays north of the east lot's second strip: lines at 45 degrees, 5.63 m apart along the strip
const SLANT = { u0: 38.5, pitch: 5.63, n: 13, v0: -11.5, v1: -5.05, du: 6.45 };
// the short marks of the bays along a kerb: [u of each, v0, v1]
const TICKS = [[[45, 51, 57, 63, 69, 75, 81, 87, 93, 99, 105], -27, -24.9], [[-80, -74, -68, -62, -55.9, -49.9], 134.5, 137.1]];
// the arrows in the east lot's lanes: [u, v, +1 east or -1 west]
const ARROWS = [[40.5, -15, 1], [40.5, 9, -1], [78, 9, -1], [38.5, 29, 1], [78, 29, 1]];
// the south lot's lawn islands: [u0, v0, u1, v1, half width], and the kerb between its south row and the street's bays
const ISLES = [[-46.2, 102.4, -46.2, 104], [-44.7, 114.4, -44.7, 120], [-84.5, 130, -84.5, 132.9, 1], [-41.7, 130.6, -41.7, 132.5]].map(([a, b, c, d, hw = 1.7]) => [a, b, c, d, hw]);
const SKERB = [-85.6, -39.4, 134.05];

// ---------------------------------------------------------------- parked cars (src/world/parked.js)
// [x, z, yaw, id, paint]: forward is (sin yaw, -cos yaw)
function cars() {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 7741;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  const got = [0, 0, 0], MOST = [20, 16, 22], WANT = [0.075, 0.085, 0.42];
  ROWS.forEach((r, ri) => {
    for (let j = 0; j < r.n; j++) {
      const q = rnd(), a = rnd(), b = rnd(), c = rnd();
      // (the west lot fills from the street side, the east one from its south rows)
      const u = r.a0 + (j + 0.5) * r.w, want = WANT[r.lot] * (r.lot === 0 ? (u < -75 ? 1.6 : 0.7) : r.lot === 1 ? (r.c > 30 ? 1.7 : 0.6) : 1);
      if (q > want || got[r.lot] >= MOST[r.lot]) continue;
      got[r.lot]++;
      const [cx, cz] = at(r, u, r.d / 2 + 0.15), o = at(r, u, 0), nose = a < 0.7 ? 1 : -1, dx = (o[0] - cx) * nose, dz = (o[1] - cz) * nose;
      out.push([cx, cz, Math.atan2(dx, -dz) + (b - 0.5) * (r.kind ? 0.09 : 0.05), IDS[Math.floor(c * IDS.length)], PAINTS[(ri * 5 + j * 3) % PAINTS.length]]);
    }
  });
  // two in the slanting bays, nose toward the strip
  for (const k of [3, 9]) {
    const [x, z] = L(SLANT.u0 + (k + 0.5) * SLANT.pitch + SLANT.du / 2, (SLANT.v0 + SLANT.v1) / 2 + 0.3), [ax, az] = L(1, 1), d = [ax - P0[0], az - P0[1]];
    out.push([x, z, Math.atan2(d[0], -d[1]), IDS[k % IDS.length], PAINTS[k % PAINTS.length]]);
  }
  return out;
}
export const LP_CARS = cars();

// ---------------------------------------------------------------- the ground: cover, tones, white lines
export function lpVectors(vectors) {
  // the map's lane through the south lot: no lines of its own there, and no kerb
  for (const r of vectors.roads) {
    if (r.type !== 'Tänav') continue;
    const n = r.pts.filter((p) => inLot(p[0], p[1])).length;
    if (!n) continue;
    const keep = r.markKeep; r.markKeep = (x, z) => !inLot(x, z) && (!keep || keep(x, z));
    if (n === r.pts.length || n >= 3) r.noKerb = true;
  }
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  for (const r of LOTS) over.push({ cover: '#f00', outer: r });
  tone.push({ outer: WEST, tone: TONE.concrete }, { outer: EAST, tone: TONE.tarmac }, { outer: SOUTH, tone: TONE.concrete }, { outer: SOUTHTAR, tone: TONE.dark });
  // the east lot's patch where the kerb by the south row was dug up
  tone.push({ outer: rect(37, 51.2, 62, 53.4), tone: TONE.mend });
  const bars = (vectors.extraBars ||= []);
  const bar = (a, b, w = 0.12) => bars.push(a[0], a[1], b[0], b[1], w, 0);
  for (const r of ROWS) {
    if (r.kind) continue;
    for (let j = 0; j <= r.n; j++) bar(at(r, r.a0 + j * r.w, 0), at(r, r.a0 + j * r.w, r.d));
    if (r.mid) { const len = r.n * r.w, n = Math.ceil(len / 14); for (let i = 0; i < n; i++) bar(at(r, r.a0 + len * i / n, 0), at(r, r.a0 + len * (i + 1) / n, 0)); }
  }
  for (let k = 0; k < SLANT.n; k++) { const u = SLANT.u0 + k * SLANT.pitch; bar(L(u, SLANT.v0), L(u + SLANT.du, SLANT.v1), 0.14); }
  for (const [us, v0, v1] of TICKS) for (const u of us) bar(L(u, v0), L(u, v1));
  // an arrow: its shaft and the two strokes of its head
  for (const [u, v, d] of ARROWS) {
    bar(L(u - d * 1.1, v), L(u + d * 0.6, v), 0.16);
    bar(L(u + d * 1.25, v), L(u + d * 0.45, v - 0.45), 0.16); bar(L(u + d * 1.25, v), L(u + d * 0.45, v + 0.45), 0.16);
  }
}

// ---------------------------------------------------------------- the place
export function createLinnahallPark(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree on the paving; the rows of limes are planted
  world.addClearing({ test: (x, z) => inLot(x, z) });
  world.addTrees(trees());
  // what stops a car: the hedge strips, the booth, the east lot's lamps (the trees stop it as the map's do)
  const solids = [];
  for (const [u0, u1, v0, v1] of HEDGES) { const [x, z] = L((u0 + u1) / 2, (v0 + v1) / 2); solids.push({ x, z, yaw: F.YAW, hx: (u1 - u0) / 2 - 0.3, hz: (v1 - v0) / 2 - 0.5 }); }
  { const [x, z] = L(BOOTH[0], BOOTH[1]); solids.push({ x, z, yaw: F.YAW, hx: BOOTH[2] / 2, hz: BOOTH[3] / 2 }); }
  for (const [u, v] of ELAMPS) { const [x, z] = L(u, v); solids.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 }); }
  world.addSolids(solids);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    // ---- the west lot's concrete: the joints between its slabs, along the rows where the air photo shows them
    // (8.1, 11.3, 14.5 and 17.7 m south of each line of trees) and across them every 6 m
    const FP = flatPaint(h, 0.03), JOINT = 0x8f8a80, t = 0.05;
    for (let i = 0; i < 4; i++) {
      const s = WS[i];
      for (const dv of [8.1, 11.3, 14.5, 17.7]) FP.quad(L(-113.6, s + dv - t), L(-36.4, s + dv - t), L(-36.4, s + dv + t), L(-113.6, s + dv + t), JOINT, 8);
      for (let u = -107.6; u < -37; u += 6) FP.quad(L(u - t, s + WBAND + 0.2), L(u - t, WS[i + 1] - 0.2), L(u + t, WS[i + 1] - 0.2), L(u + t, s + WBAND + 0.2), JOINT, 2);
      if (jobs.late()) yield;
    }
    group.add(FP.mesh());
    yield;

    // ---- the boxes
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const p = A.p, KERB = 0xc6c4be, SOIL = 0x5c5346, TURF = 0x66704a, WHITE = 0xecece8;
    // a strip u0..u1, v0..v1 in pieces that follow the ground: kerb stones round a bed, something on it
    const strip = (u0, u1, v0, v1, bed, top) => {
      const n = Math.ceil((u1 - u0) / 6.5), vm = (v0 + v1) / 2, lv = v1 - v0;
      for (let k = 0; k < n; k++) {
        const a = u0 + (u1 - u0) * k / n, b = u0 + (u1 - u0) * (k + 1) / n, um = (a + b) / 2, ea = k ? 0 : 0.16, eb = k < n - 1 ? 0 : 0.16;
        A.box(F, um, vm, b - a, lv, -0.2, 0.14, KERB);
        A.box(F, um + (ea - eb) / 2, vm, b - a - ea - eb, lv - 0.32, 0.14, 0.17, bed);
        if (top) A.box(F, um + (ea - eb) * 2, vm, b - a - (ea + eb) * 4, lv - 1.5, 0.17, 0.75, top);
      }
    };
    for (const s of WS) { strip(WU0, s > 50 ? -38 : WU1, s, s + WBAND, TURF, 0); yield; }
    for (const [u0, u1, v0, v1] of HEDGES) { strip(u0, u1, v0, v1, SOIL, 0); yield; }
    // the south lot: the lawn islands at the rows' ends, the kerb behind the south row
    for (const [u0, v0, u1, v1, hw] of ISLES) {
      A.island([L(u0, v0), L(u1, v1)], hw, 'grey');
      const [x, z] = L((u0 + u1) / 2, (v0 + v1) / 2);
      p.add(new THREE.CylinderGeometry(hw - 0.2, hw - 0.2, 0.05, 14).scale(1, 1, (Math.abs(v1 - v0) + hw * 2 - 0.4) / (hw * 2 - 0.4)), TURF, x, h(x, z) + 0.17, z, F.YAW);
    }
    for (let u = SKERB[0]; u < SKERB[1] - 0.01; u += 11.55) A.bar(L(u, SKERB[2]), L(Math.min(SKERB[1], u + 11.55), SKERB[2]), 0.5, -0.1, 0.14, KERB);
    yield;
    // the booth: a white cabin with a dark window band and a flat roof; the east lot's lamps, two heads each
    {
      const [u, v, lu, lv] = BOOTH, gy = h(...L(u, v));
      A.box(F, u, v, lu, lv, 0.17, 2.6, WHITE, gy); A.box(F, u, v, lu + 0.2, lv + 0.2, 2.6, 2.7, 0x8f9498, gy);
      A.box(F, u, v + lv / 2, lu - 0.6, 0.04, 1.2, 2.0, 0x27313a, gy); A.box(F, u - lu / 2, v, 0.04, 1.0, 0.25, 2.2, 0x9aa0a5, gy);
    }
    for (const [u, v] of ELAMPS) { const [x, z] = L(u, v); A.lamp(x, z, [F.V[0], F.V[1]], 9, 1.4); A.lamp(x, z, [-F.V[0], -F.V[1]], 9, 1.4); }
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done, cars: LP_CARS.length, bays: ROWS.reduce((s, r) => s + (r.kind ? 0 : r.n), 0), trees: WTREES.flat().length + ETREES.flat().length + VERGE.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![L(-70, 10), L(70, 10), L(-70, 120), L(-105, 50), L(105, 40)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'linnahall car parks');
    },
  };
}
