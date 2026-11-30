// Ülemiste in Tallinn, round the car park of src/world/tln/ulemistekeskus.js: the north corner of Ülemiste keskus, the
// T1 mall across the railway and Ülemiste railway station between them (Martin, 30 Nov 2026: "detail ülemiste keskus
// and its surrounding buildings like T1 etc and the railroad station. check also kaldaerofotod", with ten Street View
// shots of Aug 2018 and Aug 2024). Tallinn only.
//
// Read from his shots, the Land Board's slanted air photos of April and May 2024 (from the west, north and east) and
// its 2025 air photo (measured only, never pasted), over the map's own models (LOD2 base 3807 the mall, 3920 T1):
//  - Ülemiste keskus' north-west corner: the map has it in steps, here it is one round wall (its middle measured so
//    that every step of the map's lies behind it) and the straight north wall, white perforated panels with their dot
//    pictures, the shop windows along the foot, Casino Olympic's glass door and its red name, the sign tower with
//    TRAMPOLINO, KFC, Gym!, O'Learys, VAPIANO, Burger King, McDonald's and GUESS; the low north block; the north wall
//    of the east part with the Rimi, Sportland, JYSK, LIDO and Euronics board;
//  - T1: the Ferris wheel on the roof (the map's model had two posts there, cut), its two round car park ramps with
//    their concrete bands climbing round them, and its fronts on one picture: the IMAX corner's triangle glass with
//    the IMAX letters and the T1 sign, the white bands of the car park, the open car park with the outlet posters
//    and the SELVER, SKYPARK, T1, SPORTLAND OUTLET, rademar and CINAMON signs on its roof edge, the dark east part
//    with the T1 sign and PEIM's badge, the north and east walls with their window bands;
//  - Ülemiste station: the two platforms, their four wavy black canopies with the Elron sign on each support (the
//    map's flat roofs hidden), the lamps and the railing, the ÜLEMISTE boards, the retaining wall by the steps with
//    its leaf drawing and the platform names, the memorial boards of the March 1949 deportation under the canopy,
//    the Rail Baltica board and the blue fence panels by the road, and three tower cranes of the Rail Baltica works.
// The Neste station of the 2018 shot is gone by the 2024 air photos (an office house stands there) and is not built.
// Everything is built in small steps through the work queue when the car comes within 600 m; the pictures are sized
// by paintScale().
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { painterFor, glass, wallQuads } from './culture.js';
import { addHouseColours } from '../streetkit.js';

const SEC = '-4_8', SX0 = -3360, SZ0 = 4320;
const CENTRE = [-2930, 4440];

// ---------------------------------------------------------------- Ülemiste keskus: the north corner
// the round wall: a quarter circle from the west wall (its west point) to the north wall (its north point), then the
// straight north wall; the map's steps all lie inside it (the farthest 0.15 m in)
const ARC_C = [-2997, 4567.5], ARC_R = 41, ARC_END = -2967.4, UM_TOP = 50.8;
const ARC_LEN = (ARC_R * Math.PI) / 2, NWALL = ARC_END - ARC_C[0];
const arcAt = (s) => {                                       // a point along the round wall and the straight one
  if (s >= ARC_LEN) return [ARC_C[0] + (s - ARC_LEN), ARC_C[1] - ARC_R];
  const t = s / ARC_R;
  return [ARC_C[0] - ARC_R * Math.cos(t), ARC_C[1] - ARC_R * Math.sin(t)];
};
// the low north block (its west side, north wall and east side) and the east part's north wall: [a, b] outside on the right
const NBLOCK = [[[-2967.4, 4526.5], [-2967.47, 4514.13]], [[-2967.47, 4514.13], [-2922.53, 4514.13]], [[-2922.53, 4514.13], [-2922.53, 4524.93]], [[-2922.53, 4524.93], [-2899.2, 4524.93]]];
const EWALL = [[-2891.4, 4585.93], [-2805.4, 4585.93]];
const TOWER = { s: 30.5, w: 8.4, d: 1.6, top: 59.2 };       // the sign tower: its middle along the round wall
// the picture, 10 pixels a metre: three strips of the walls one under the other, the tower's front beside them
const UPPM = 10, UAW = 1024, UAH = 512, UYB = 35.6, USH = 15.5;
const UREG = [{ x: 0, y: 0, w: ARC_LEN + NWALL, h: USH }, { x: 0, y: USH, w: 81, h: USH }, { x: 0, y: USH * 2, w: 86, h: USH }];
const UTOWER = { x: 94, y: 0, w: TOWER.w, h: 22 };

// ---------------------------------------------------------------- T1
const T1_BASE = 3920, T1_CUT = (x, z, top) => top > 79.6 && x > -3013 && x < -2988 && z > 4376 && z < 4393;
// the wheel: its hub over the roof, its face along the mall's south wall (the map's two posts were its top)
const WHEEL = { x: -3000.5, z: 4384.6, y: 99.6, r: 15, yaw: Math.atan2(4, 14), roof: 74.8, n: 28 };
const SPIRALS = [{ x: -3020.0, z: 4410.75, r: 10.95, top: 70.3 }, { x: -2864.05, z: 4410.78, r: 10.45, top: 70.4 }];
// the fronts: polylines with the outside on the right (x east, z south), their top, what is painted on them
const T1F = [
  { k: 'imax', top: 70.2, pts: [[-3017.7, 4322.8], [-3025.2, 4325.8], [-3032.4, 4330.4], [-3038.0, 4335.6], [-3042.8, 4342.3], [-3046.0, 4349.0], [-3047.6, 4355.5], [-3048.2, 4362.8], [-3048.0, 4377.8], [-3047.7, 4379.2]] },
  { k: 'imaxs', top: 75.0, pts: [[-3047.7, 4379.2], [-3040.6, 4404.8]] },
  { k: 'park', top: 74.8, pts: [[-3040.6, 4404.8], [-3023.2, 4400.2]] },
  { k: 'park', top: 69.7, pts: [[-3009.7, 4415.8], [-2978.6, 4407.1]] },
  { k: 'grid', top: 70.0, pts: [[-2975.0, 4415.4], [-2945.6, 4416.0], [-2889.1, 4400.8]], signs: true },
  { k: 'dark', top: 74.9, pts: [[-2861.8, 4393.0], [-2869.4, 4366.0], [-2867.2, 4343.8], [-2866.0, 4332.3]] },
  { k: 'east', top: 73.9, pts: [[-2853.8, 4328.4], [-2790.2, 4327.6]] },
  { k: 'east', top: 70.1, pts: [[-2790.2, 4327.6], [-2790.2, 4313.8], [-2791.0, 4307.6], [-2793.2, 4300.1], [-2796.1, 4294.1], [-2800.2, 4288.6], [-2804.9, 4283.7], [-2810.4, 4279.9], [-2817.2, 4276.2], [-2825.3, 4274.2], [-2833.2, 4273.6], [-2838.7, 4274.2], [-2844.1, 4275.4], [-2868.0, 4281.8]], round: true },
  { k: 'north', top: 62.9, pts: [[-2868.0, 4281.8], [-2920.6, 4296.2]] },
  { k: 'north', top: 70.2, pts: [[-2981.9, 4313.0], [-3017.7, 4322.8]] },
];
const TPPM = 5, TAW = 1024, TAH = 1024, TYB = 38.5, TSH = 40, TSTRIP = TAW / TPPM;

// ---------------------------------------------------------------- the station
// the canopies: west and east ends, the middle line's z, waves
const CANOPIES = [[-2917.2, -2878.8, 4467.25, 3], [-2806.7, -2780.4, 4466.1, 2], [-2896.9, -2882.2, 4452.8, 1], [-2831.9, -2805.8, 4452.6, 2]];
const HIDE = [[4301, -2889.5, 4452.8], [4427, -2898, 4467.3], [4713, -2818.8, 4452.6], [4730, -2793.5, 4466.1]];
// the platforms: [x0, x1, z0, z1]
const PLATFORMS = [[-2894, -2795, 4449.6, 4455.8], [-2925, -2772, 4463.6, 4469.8]];
const RAIL_Z = 4459.5;
const MURAL = { x0: -2940, x1: -2913, z: 4475.6 };
const STEPS = [[-2911.5, 4477.6], [-2899.5, 4470.0]];
const BOARD = [-2871, 4474.5];
const HOARD = [[-2866, 4476.2], [-2838, 4476.2]];
const CRANES = [{ x: -2770, z: 4418, h: 48, jib: 50, yaw: 2.6 }, { x: -2745, z: 4360, h: 56, jib: 46, yaw: 0.5 }, { x: -2680, z: 4410, h: 44, jib: 40, yaw: -1.2 }];
const SPPM = 16, SAW = 512, SAH = 512;
const SR = { mural: { x: 0, y: 0, w: 32, h: 4.4 }, hoard: { x: 0, y: 4.4, w: 28, h: 2.2 }, board: { x: 0, y: 6.6, w: 5.6, h: 7.6 },
  mem: [0, 1, 2, 3].map((i) => ({ x: 5.8 + i * 2.6, y: 6.6, w: 2.5, h: 2.1 })), sign: { x: 5.8, y: 8.9, w: 3.2, h: 0.7 }, elron: { x: 9.2, y: 8.9, w: 1.4, h: 1.4 } };

// ---------------------------------------------------------------- the map's buildings
export function t1Walls(walls) {
  if (!walls || !walls.sectors) return;
  // T1 in a dark grey without the made-up windows, the posts the map had for the wheel cut away
  const a = walls.sectors[SEC] || [], extra = ((walls.extra ||= {})[SEC] ||= {});
  let n = 0;
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] !== T1_BASE) continue;
    a[i + 3] = 0x55555a; extra[i / 4] = { ...(extra[i / 4] || {}), roof: 0x5e6064, reach: 200, plain: true, cut: T1_CUT }; n++;
  }
  const list = n ? [] : [{ base: T1_BASE, x: -2925, z: 4350, wall: 0x55555a, roof: 0x5e6064, reach: 200, plain: true, cut: T1_CUT }];
  // the station's four flat roofs: built again here
  for (const [base, x, z] of HIDE) list.push({ base, x, z, wall: 0x222326, roof: 0x222326, reach: 25, hide: true });
  addHouseColours(walls, SEC, SX0, SZ0, list);
}

// ---------------------------------------------------------------- painting helpers
// a random generator of our own, the same every time
function rng(seed) { return () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296); }
// the dots of the perforated panels: a field of small squares, thicker where `dense(s, y)` says (0..1)
function dots(P, s0, y0, s1, y1, dense, r, col = 'rgba(60,64,70,0.75)', step = 0.42) {
  const g = P.g, k = P.px;
  g.fillStyle = col;
  for (let y = y0 + step / 2; y < y1; y += step) {
    for (let s = s0 + step / 2; s < s1; s += step) {
      if (r() > dense(s, y)) continue;
      const d = (0.09 + dense(s, y) * 0.1) * k;
      g.fillRect(P.X(s) - d / 2, P.Y(y) - d / 2, Math.max(1, d), Math.max(1, d));
    }
  }
}
// a soft blob for dot pictures
const blob = (cs, cy, rs, ry) => (s, y) => Math.max(0, 1 - ((s - cs) / rs) ** 2 - ((y - cy) / ry) ** 2);
// a person on a poster, in a few flat shapes
function person(P, cs, y0, h, coat, legs, bg) {
  P.r(cs - h * 0.24, y0, cs + h * 0.24, y0 + h * 1.05, bg);
  P.r(cs - h * 0.06, y0 + h * 0.05, cs - h * 0.01, y0 + h * 0.48, legs); P.r(cs + h * 0.01, y0 + h * 0.05, cs + h * 0.06, y0 + h * 0.48, legs);
  P.r(cs - h * 0.09, y0 + h * 0.46, cs + h * 0.09, y0 + h * 0.8, coat);
  P.disc(cs, y0 + h * 0.88, h * 0.065, '#d9b49a'); P.r(cs - h * 0.07, y0 + h * 0.9, cs + h * 0.07, y0 + h * 0.95, '#3b2a20');
}

// ---------------------------------------------------------------- the place
export function createUlemisteT1(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z);

  // what stops a car: the canopies' supports, the platforms, the tower, the cranes' masts, the board's posts
  const solids = [];
  const canopySupports = CANOPIES.map(([x0, x1, z, n]) => { const L = x1 - x0, out = []; for (let i = 0; i < n; i++) out.push([x0 + (L / n) * (i + 0.5), z]); return out; });
  for (const list of canopySupports) for (const [x, z] of list) solids.push({ x, z, yaw: 0, hx: 0.9, hz: 0.25 });
  for (const [x0, x1, z0, z1] of PLATFORMS) solids.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: 0, hx: (x1 - x0) / 2, hz: (z1 - z0) / 2 });
  for (const c of CRANES) solids.push({ x: c.x, z: c.z, yaw: 0, hx: 1.3, hz: 1.3 });
  solids.push({ x: (MURAL.x0 + MURAL.x1) / 2, z: MURAL.z - 0.3, yaw: 0, hx: (MURAL.x1 - MURAL.x0) / 2, hz: 0.35 });
  for (const d of [-2.2, 2.2]) solids.push({ x: BOARD[0] + d, z: BOARD[1], yaw: 0, hx: 0.12, hz: 0.12 });
  world.addSolids(solids);

  // ---- Ülemiste keskus' north corner
  function* mallCorner(A) {
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(UAW * k); cv.height = Math.round(UAH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#eceeed'; g.fillRect(0, 0, cv.width, cv.height);
    const r = rng(311);
    const Y = (P) => ({ ...P, r: (s0, y0, s1, y1, c) => P.r(s0, y0 - UYB, s1, y1 - UYB, c), text: (t, s, y, ...o) => P.text(t, s, y - UYB, ...o), disc: (s, y, rr, c) => P.disc(s, y - UYB, rr, c), grad: (s0, y0, s1, y1, st) => P.grad(s0, y0 - UYB, s1, y1 - UYB, st) });
    const panelJoints = (P, len) => { for (let y = 1.25; y < USH; y += 1.25) P.r(0, y, len, y + 0.025, 'rgba(0,0,0,0.045)'); for (let s = 0; s < len; s += 1.5) P.r(s, 0, s + 0.02, USH, 'rgba(0,0,0,0.035)'); };
    // strip 0: the round wall and the straight north wall
    {
      // (along the picture u runs from the straight wall's east end round to the west wall: so it reads from the
      // viewer's left to right; s, along the wall from the west, is len - u)
      const R0 = UREG[0], P0 = painterFor(g, R0, UPPM, k), P = Y(P0), len = R0.w, U = (s) => len - s;
      const gy = (u) => { const [x, z] = arcAt(len - u); return h(x, z); };
      panelJoints(P0, len);
      // the dot pictures: soft swirls along the wall, thick round the casino's door
      const pics = [blob(10, 46, 9, 4), blob(22, 44.5, 6, 3.5), blob(46, 45.5, 8, 4.5), blob(52, 47, 5, 2.5), blob(74, 46, 10, 4), blob(86, 44, 6, 3)];
      const dense = (s, y) => Math.min(0.95, 0.08 + pics.reduce((m, f) => Math.max(m, f(s, y)), 0) * 0.85);
      for (let s = 0; s < len; s += 12) { dots(P0, s, 4.6, Math.min(len, s + 12), USH - 0.5, (ss, yy) => dense(ss, yy + UYB), r); if (jobs.late()) yield; }
      // the foot: shop windows under the round wall, the plinth, a door now and then
      for (let u = 0; u < len; u += 4) {
        const y0 = gy(u + 2), s = U(u + 2);
        P.r(u, UYB, u + 4.02, y0 + 0.35, '#9a9a96');
        if (s < 24 || (s > 36 && s < 41) || (s > 56 && s < 64)) glass(P0, u, y0 + 0.35 - UYB, u + 4, y0 + 4.3 - UYB, { bay: 2, sky: false, frame: '#3c4045' });
      }
      yield;
      // Casino Olympic: the glass door in a white frame that leans out, the red name over it
      {
        const c = U(47.5), y0 = gy(c);
        P.r(c - 6.5, y0, c + 6.5, y0 + 5.6, '#f4f4f2');
        glass(P0, c - 5.2, y0 + 0.1 - UYB, c + 5.2, y0 + 4.9 - UYB, { bay: 1.7, ys: [y0 + 2.6 - UYB], sky: false, frame: '#2b2f34' });
        P.r(c - 5.2, y0 + 2.8, c + 5.2, y0 + 4.9, 'rgba(190,40,60,0.35)');
        P.r(c - 1.2, y0 + 0.1, c + 1.2, y0 + 2.5, '#3f464d');
        P.r(c - 6.7, y0 + 5.6, c + 6.7, y0 + 5.85, '#c9cac6');
        P.text('CASINO', c - 2.3, y0 + 9.2, 0.75, '#c71d2a', '800', 0.62);
        P.text('Olympic', c - 2.3, y0 + 7.9, 1.75, '#c71d2a', 'italic 900', 0, 'Georgia, "Times New Roman", serif');
        P.r(c - 4.2, y0 + 8.75, c - 0.4, y0 + 8.8, '#c71d2a');
      }
      // a service door and the plinth along the straight wall
      { const c = U(82), y0 = gy(c); P.r(c, y0, c + 2.4, y0 + 2.6, '#dadad6'); P.r(c + 0.1, y0 + 0.05, c + 2.3, y0 + 2.5, '#cfd0cc'); }
      P0.r(0, USH - 0.35, len, USH, '#d3d4d0');
    }
    yield 'frame';
    // strip 1: the low north block; strip 2: the east part's north wall with the shops' board
    {
      const R1 = UREG[1], P0 = painterFor(g, R1, UPPM, k), P = Y(P0);
      panelJoints(P0, R1.w);
      const d1 = blob(30, 45, 14, 4);
      for (let s = 0; s < R1.w; s += 14) { dots(P0, s, 3, Math.min(R1.w, s + 14), USH - 0.5, (ss, yy) => 0.06 + d1(ss, yy + UYB) * 0.7, r); if (jobs.late()) yield; }
      P.r(0, UYB, R1.w, 40.7, '#9a9a96');
      P.r(20, 40.5, 22.4, 43.1, '#d4d5d1'); P.r(20.1, 40.55, 22.3, 43, '#a9adb0');
      P0.r(0, USH - 0.35, R1.w, USH, '#d3d4d0');
    }
    yield;
    {
      const R2 = UREG[2], P0 = painterFor(g, R2, UPPM, k), P = Y(P0);
      panelJoints(P0, R2.w);
      const d2 = blob(60, 46, 18, 4);
      for (let s = 0; s < R2.w; s += 14) { dots(P0, s, 3, Math.min(R2.w, s + 14), USH - 0.5, (ss, yy) => 0.05 + d2(ss, yy + UYB) * 0.6, r); if (jobs.late()) yield; }
      P.r(0, UYB, R2.w, 40.9, '#9a9a96');
      // the board: Rimi with its hours, Sportland, JYSK, LIDO, Euronics
      const c = 20;
      P.r(c - 9, 43.8, c + 9, 49.6, '#f6f6f4'); P.r(c - 9, 43.8, c + 9, 43.9, '#c7c8c4');
      P.text('Rimi', c - 0.5, 48.4, 1.7, '#d2202f', 'italic 900', 0.95);
      P.r(c + 2.2, 47.6, c + 3.0, 49.2, '#d2202f');
      P.text('8-22', c + 1.6, 47.0, 0.55, '#d2202f', '700');
      P.text('SPORTLAND', c + 0.8, 46.1, 0.6, '#d2202f', 'italic 800');
      P.text('JYSK', c - 1.8, 45.1, 0.85, '#1d3e8f', '900'); P.r(c + 0.6, 44.7, c + 2.8, 45.5, '#2b5aa8'); P.text('LIDO', c + 1.7, 45.1, 0.45, '#f2d64a', '800');
      P.r(c - 2.2, 43.95, c + 1.4, 44.55, '#1f3a7a'); P.text('EURONICS', c - 0.4, 44.25, 0.42, '#ffffff', '800');
      P0.r(0, USH - 0.35, R2.w, USH, '#d3d4d0');
    }
    yield;
    // the sign tower's front
    {
      const T = painterFor(g, UTOWER, UPPM, k), w = UTOWER.w, c = w / 2, y0 = 0.8;
      T.r(0, 0, w, UTOWER.h, '#f3f3f1'); T.r(0, UTOWER.h - 0.25, w, UTOWER.h, '#d6d7d3'); T.r(0, 0, 0.08, UTOWER.h, '#d9dad6'); T.r(w - 0.08, 0, w, UTOWER.h, '#d9dad6');
      const Ty = (y) => y + y0 + 1.8;
      T.text('✕', 0.9, Ty(16.8), 1.1, '#3a8fd6', '900'); T.text('TRAMPOLINO', c + 0.45, Ty(16.75), 0.82, '#26313c', '900', 0.62);
      T.text('KFC', c - 1.9, Ty(14.6), 1.65, '#d01f2f', 'italic 900', 1.0); T.text('Gym!', c + 2.0, Ty(14.6), 1.5, '#2b2d31', '800');
      T.text("O'Learys", c - 1.8, Ty(12.6), 1.0, '#6b6e72', 'italic 700', 0, 'Georgia, "Times New Roman", serif'); T.text('VAPIANO', c + 2.1, Ty(12.5), 0.78, '#d01f2f', '800');
      T.disc(c - 1.8, Ty(10.1), 1.05, '#f2a51f'); T.disc(c - 1.8, Ty(10.1), 0.88, '#f7e3c0'); T.text('BURGER', c - 1.8, Ty(10.35), 0.36, '#d4202a', '900'); T.text('KING', c - 1.8, Ty(9.85), 0.36, '#d4202a', '900');
      T.r(c + 1.0, Ty(9.05), c + 3.0, Ty(11.15), '#1f6b3c'); T.text('M', c + 2.0, Ty(10.1), 1.6, '#f3c522', '900');
      T.text('GUESS', c, Ty(7.4), 1.05, '#1c1d20', '500', 1.05, 'Georgia, "Times New Roman", serif');
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(UAW, UAH, UPPM);
    // the round and straight walls: in pieces of about 2.5 m
    const len = ARC_LEN + NWALL, n = Math.ceil(len / 2.5);
    for (let i = 0; i < n; i++) {
      const s0 = (len * i) / n, s1 = (len * (i + 1)) / n, a = arcAt(s0), b = arcAt(s1);
      const y0 = Math.min(h(a[0], a[1]), h(b[0], b[1])) - 0.5;
      // (seen from outside, the farther end along the wall is on the left)
      Q.face(b, a, y0, UM_TOP + 0.3, { x: 0, y: UYB + USH - (UM_TOP + 0.3), w: UREG[0].w, h: UM_TOP + 0.3 - y0 }, len - s1, len - s0);
    }
    let m = 0;
    for (const [a, b] of NBLOCK) {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), y0 = Math.min(h(a[0], a[1]), h(b[0], b[1])) - 0.5;
      Q.face(b, a, y0, 50.5, { x: 0, y: USH + UYB + USH - 50.5, w: 81, h: 50.5 - y0 }, m, m + l); m += l;
    }
    {
      const [a, b] = EWALL, y0 = Math.min(h(a[0], a[1]), h(b[0], b[1])) - 0.5;
      // (the wall looks north: walking west keeps it on the right)
      Q.face(b, a, y0, 50.0, { x: 0, y: 2 * USH + UYB + USH - 50.0, w: 86, h: 50.0 - y0 }, 0, 86);
    }
    // the tower: its front a little off the round wall
    // (o: out of the wall there; u: along the front, so that a face from -u to +u looks out)
    const ts = TOWER.s, [tx, tz] = arcAt(ts), t = ts / ARC_R, ox = -Math.cos(t), oz = -Math.sin(t), ux = oz, uz = -ox;
    const fx = tx + ox * (TOWER.d + 0.02), fz = tz + oz * (TOWER.d + 0.02), ty0 = h(tx, tz) - 0.3, hw = TOWER.w / 2;
    Q.face([fx - ux * hw, fz - uz * hw], [fx + ux * hw, fz + uz * hw], ty0, TOWER.top, { x: UTOWER.x, y: UTOWER.y + UTOWER.h - (TOWER.top - ty0), w: UTOWER.w, h: TOWER.top - ty0 });
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;
    // the tower's body, the roof between the round wall and the map's steps, the round wall's cap
    A.p.box(TOWER.w, TOWER.top - ty0, TOWER.d, 0xf1f1ef, tx + ox * TOWER.d / 2, (TOWER.top + ty0) / 2, tz + oz * TOWER.d / 2, Math.atan2(-uz, ux));
    {
      const ring = [];
      for (let i = 0; i <= 16; i++) ring.push(arcAt((ARC_LEN * i) / 16));
      ring.push([ARC_END, ARC_C[1] - ARC_R], [ARC_END, 4545], [-3020, 4575], [-3038, 4575]);
      const v2 = ring.map(([x, z]) => new THREE.Vector2(x - ARC_C[0], -(z - ARC_C[1])));
      if (THREE.ShapeUtils.isClockWise(v2)) v2.reverse();
      const sh = new THREE.Shape(v2);
      const roof = new THREE.ShapeGeometry(sh).rotateX(-Math.PI / 2);
      A.p.add(roof, 0xc9cac7, ARC_C[0], UM_TOP - 0.04, ARC_C[1]); roof.dispose();
      for (let i = 0; i < n; i++) {
        const a = arcAt((len * i) / n), b = arcAt((len * (i + 1)) / n), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        A.p.box(l + 0.05, 0.3, 0.3, 0xd8d9d5, (a[0] + b[0]) / 2, UM_TOP + 0.15, (a[1] + b[1]) / 2, Math.atan2(-(b[1] - a[1]), b[0] - a[0]));
      }
    }
    yield;
  }

  // ---- T1's fronts on one picture
  function* t1Fronts() {
    // lay the fronts out along strips of the picture, piece by piece
    const segs = [];
    let strip = 0, m = 0;
    for (const f of T1F) {
      f.len = 0; f.ground = Infinity;
      for (let i = 0; i + 1 < f.pts.length; i++) {
        const a = f.pts[i], b = f.pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (m + l > TSTRIP) { strip++; m = 0; }
        segs.push({ f, a, b, u0: f.len, u1: f.len + l, strip, m0: m, m1: m + l });
        f.len += l; m += l + 0.4;
        f.ground = Math.min(f.ground, h(a[0], a[1]), h(b[0], b[1]));
      }
    }
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(TAW * k); cv.height = Math.round(TAH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#56565a'; g.fillRect(0, 0, cv.width, cv.height);
    // each piece: clipped to its own place on the picture, the whole front drawn shifted so that it lines up
    for (const sg of segs) {
      const R = { x: sg.m0 - sg.u0, y: sg.strip * TSH, w: sg.f.len, h: TSH };
      const P0 = painterFor(g, R, TPPM, k);
      const P = { ...P0, r: (s0, y0, s1, y1, c) => P0.r(s0, y0 - TYB, s1, y1 - TYB, c), text: (t, s, y, ...o) => P0.text(t, s, y - TYB, ...o), disc: (s, y, rr, c) => P0.disc(s, y - TYB, rr, c) };
      g.save(); g.beginPath();
      g.rect(P0.X(sg.u0), P0.Y(TSH), P0.X(sg.u1) - P0.X(sg.u0) + 1, P0.Y(0) - P0.Y(TSH)); g.clip();
      paintT1(P, P0, sg.f, rng(1000 + T1F.indexOf(sg.f)));     // (the same dice for every piece of a front)
      g.restore();
      yield;
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(TAW, TAH, TPPM);
    for (const sg of segs) {
      const { a, b, f } = sg, l = sg.u1 - sg.u0, dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l, nx = -dz * 0.08, nz = dx * 0.08;
      const y0 = Math.min(h(a[0], a[1]), h(b[0], b[1])) - 0.5, y1 = f.top + (f.signs ? 3.6 : 0.25);
      Q.face([a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], y0, y1, { x: sg.m0, y: sg.strip * TSH + TSH - (y1 - TYB), w: l, h: y1 - y0 }, 0, l);
    }
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;
  }
  // what each kind of front shows (heights above the sea; u along the front)
  function paintT1(P, P0, f, r) {
    const L = f.len, G = f.ground, top = f.top;
    if (f.k === 'imax' || f.k === 'imaxs') {
      // triangles of dark glass in many shades, a lighter one now and then
      const tones = ['#1e2a36', '#27384a', '#33495e', '#1a232d', '#3e586f', '#2d3f52', '#4a667e', '#22303e'];
      const tw = 1.6, th = 2.3;
      for (let y = G + 4.5, row = 0; y < top; y += th, row++) {
        for (let s = -(row % 2) * tw / 2, i = 0; s < L; s += tw / 2, i++) {
          P0.g.fillStyle = r() < 0.06 ? '#8fa2b0' : tones[Math.floor(r() * tones.length)];
          P0.g.beginPath();
          const up = (i + row) % 2 === 0, x0 = P0.X(s), x1 = P0.X(s + tw), xm = P0.X(s + tw / 2), ya = P0.Y(y - TYB), yb = P0.Y(Math.min(top, y + th) - TYB);
          if (up) { P0.g.moveTo(x0, ya); P0.g.lineTo(x1, ya); P0.g.lineTo(xm, yb); } else { P0.g.moveTo(x0, yb); P0.g.lineTo(x1, yb); P0.g.lineTo(xm, ya); }
          P0.g.fill();
        }
      }
      // the foot: the doors and the shop glass
      glass(P0, 0, G - TYB, L, G + 4.5 - TYB, { bay: 2.4, ys: [G + 3 - TYB], sky: false, frame: '#30353a' });
      P.r(0, G + 4.4, L, G + 4.8, '#9aa0a4');
      if (f.k === 'imaxs') {
        P.text('IMAX', L * 0.42, top - 2.6, 3.6, '#2f6ad8', '900', 2.5);
        // the T1 sign: a white T and 1 drawn in lines
        const c = L * 0.45, y = G + 18;
        P.r(c - 4.5, y + 6.2, c + 1.5, y + 7.6, '#f4f4f4'); P.r(c - 2.2, y - 1.5, c - 0.8, y + 6.2, '#f4f4f4');
        P.r(c + 2.4, y - 1.5, c + 3.8, y + 7.6, '#f4f4f4'); P.r(c + 1.2, y + 5.8, c + 2.4, y + 7.0, '#f4f4f4');
        P.r(c - 4.5, y + 6.6, c + 1.5, y + 6.8, '#9fb2c0');
      } else {
        P.r(8.5, G + 9, 10.4, G + 21, '#c9202c'); P.text('KINO', 9.45, G + 19.5, 0.9, '#ffffff', '800');
      }
      return;
    }
    if (f.k === 'park') {
      // the car park's white bands and the dark floors between them
      P.r(0, G - 1, L, top, '#34373a');
      for (let y = G + 2.2; y < top; y += 3.1) { P.r(0, y, L, y + 1.15, '#e9e9e5'); P.r(0, y + 1.1, L, y + 1.2, '#b9bab6'); }
      for (let s = 6; s < L; s += 7.6) P.r(s, G, s + 0.5, top, 'rgba(210,210,205,0.55)');
      for (let s = 2, i = 0; s < L; s += 3.3, i++) if (r() < 0.25) P.r(s, G + 3.45 + 3.1 * (i % 7), s + 0.25, G + 3.6 + 3.1 * (i % 7), '#5fd17a');
      P.r(0, top - 0.6, L, top + 0.3, '#eeeeea');
      return;
    }
    if (f.k === 'grid') {
      // the open car park: concrete frame, dark floors, cars' glints; the posters; the signs over the roof edge
      P.r(0, G - 1, L, top, '#2c2e31');
      for (let y = G + 0.8; y < top; y += 3.2) P.r(0, y, L, y + 0.55, '#8f8c86');
      for (let s = 1; s < L; s += 7.8) P.r(s, G, s + 0.6, top, '#8a8781');
      for (let y = G + 1.4; y < top - 2; y += 3.2) for (let s = 2; s < L; s += 2.6) if (r() < 0.35) P.r(s, y, s + 1.9, y + 0.5, ['#7a7f86', '#a8acb2', '#5b6168', '#8c2f2f'][Math.floor(r() * 4)]);
      const posters = [[12, '#efe8df', '#2e4b7a', '#2d3f5e'], [26, '#e6e9ec', '#3c3f44', '#1f2328'], [39, '#f2ece6', '#e0632f', '#d9b49a'], [52, '#ece6dc', '#7a8c5a', '#3b3b3b'], [66, '#e9eef0', '#c33a4a', '#2a2a2a'], [79, '#f0ebe2', '#465a72', '#30363d']];
      for (const [c, bg, coat, legs] of posters) {
        if (c > L - 4) continue;
        const y0 = G + 9.5, H = 13;
        P.r(c - 3.3, y0 - 0.3, c + 3.3, y0 + H + 0.3, '#d8d8d4');
        P.r(c - 3.1, y0, c + 3.1, y0 + H, bg);
        person(P, c, y0 + 1.8, H * 0.78, coat, legs, bg);
        P.text('T1 OUTLET', c, y0 + 0.9, 0.55, '#2a2a2a', '800');
      }
      // the signs on the roof edge
      const s0 = top + 0.15;
      P.r(0, top, L, top + 0.15, '#9b9a96');
      const sign = (c, w, bg, txt, col, size, font = '900', small) => { P.r(c - w / 2, s0, c + w / 2, s0 + 3.2, bg); P.text(txt, c, s0 + (small ? 1.95 : 1.6), size, col, font); if (small) P.text(small, c, s0 + 0.7, 0.75, col, '800'); };
      sign(10, 8.5, '#d4232c', 'SELVER', '#ffffff', 1.9, '900', '8-23');
      sign(21, 9, '#1a5aa8', 'SKYPARK', '#ffffff', 1.6, 'italic 900');
      P.text('T1', 30, s0 + 1.6, 3.2, '#f2f2f0', '900', 2.1);
      sign(46, 12, '#2a2c30', 'SPORTLAND', '#e8322f', 1.4, 'italic 900', 'OUTLET');
      sign(60, 12, '#2a2c30', 'rademar', '#ffffff', 1.7, 'italic 800', 'OUTLET');
      P.text('CINAMON', 75, s0 + 1.5, 2.6, '#d72f2a', '900', 1.95);
      return;
    }
    // the dark fronts: panels, window bands, the signs
    P.r(0, G - 1, L, top + 0.3, f.k === 'north' ? '#4b4c50' : '#544d48');
    for (let s = 0; s < L; s += 1.8) P.r(s, G, s + 0.04, top, 'rgba(0,0,0,0.14)');
    for (let y = G + 5; y < top; y += 4.2) P.r(0, y, L, y + 0.04, 'rgba(255,255,255,0.06)');
    glass(P0, 0, G - TYB, L, G + 4.2 - TYB, { bay: 2.6, ys: [G + 3 - TYB], sky: false, frame: '#2d3135' });
    if (f.k === 'north' || f.k === 'east') {
      for (const y of [G + 9.5, G + 17.5, G + 24]) for (let s = 3; s < L - 3; s += 3.2) if (r() < 0.7) P.r(s, y, s + 2.4, y + 1.3, '#3a4752');
    }
    P.r(0, top - 0.5, L, top + 0.3, '#3e3f42');
    if (f.k === 'dark') {
      // the white T1 and PEIM's round badge, small square windows
      const c = L * 0.7, y = G + 20;
      P.r(c - 3.2, y + 4.8, c + 1.2, y + 5.9, '#f2f2f0'); P.r(c - 1.55, y - 1, c - 0.45, y + 4.8, '#f2f2f0'); P.r(c + 2.0, y - 1, c + 3.1, y + 5.9, '#f2f2f0'); P.r(c + 1.1, y + 4.5, c + 2.0, y + 5.4, '#f2f2f0');
      P.disc(L * 0.38, G + 23, 1.7, '#efe9df'); P.disc(L * 0.38, G + 23, 1.5, '#2a2626'); P.text('PEIM', L * 0.38, G + 23, 0.8, '#efe9df', '900');
      for (const s of [L * 0.6, L * 0.66, L * 0.75, L * 0.81]) P.r(s, G + 16, s + 1.2, G + 16.8, '#d9dcdf');
    } else if (f.k === 'east') {
      if (f.round) { P.r(L * 0.32 - 6, top - 5.2, L * 0.32 + 6, top - 1.2, '#d4232c'); P.text('SELVER', L * 0.32, top - 3.2, 2.4, '#ffffff', '900'); }
      else {
        P.r(L * 0.5 - 4, G + 7, L * 0.5 + 4, G + 21, '#ece6dc'); person(P, L * 0.5, G + 8.5, 11, '#b53b4a', '#2a2a2a', '#ece6dc');
        P.text('T1', L * 0.8, top - 4.5, 3.4, '#f2f2f0', '900', 2.2);
      }
    }
  }

  // ---- the Ferris wheel and the round ramps
  function* wheelAndRamps(A) {
    const W = WHEEL, parts = [];
    const put = (geo, M) => { geo.applyMatrix4(M); parts.push(geo); };
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(1, 1, 1);
    // rims, a ring round the hub, the hub
    for (const z of [-1.25, 1.25]) put(new THREE.TorusGeometry(W.r, 0.24, 5, 64), M.makeTranslation(0, 0, z));
    for (const z of [-1.25, 1.25]) put(new THREE.TorusGeometry(W.r * 0.62, 0.12, 4, 40), M.makeTranslation(0, 0, z));
    put(new THREE.CylinderGeometry(1.1, 1.1, 3.6, 12).rotateX(Math.PI / 2), M.identity());
    // spokes from the hub to the rim on both sides, the cross bars where the cabins hang
    for (let i = 0; i < W.n; i++) {
      const a = (i / W.n) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
      for (const z of [-1.25, 1.25]) {
        Q.setFromAxisAngle(V.set(0, 0, 1), a);
        put(new THREE.BoxGeometry(W.r - 1, 0.09, 0.09), M.compose(V.set(c * (W.r + 1) / 2, s * (W.r + 1) / 2, z * 0.6), Q, S));
      }
      put(new THREE.CylinderGeometry(0.1, 0.1, 2.6, 5).rotateX(Math.PI / 2), M.makeTranslation(c * W.r, s * W.r, 0));
    }
    // the A-frame down to the roof, the boarding house
    const drop = W.y - W.roof;
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const foot = new THREE.Vector3(sx * 7.5, -drop, sz * 4.2), dir = foot.clone().normalize(), l = foot.length();
      Q.setFromUnitVectors(V.set(0, 1, 0), dir);
      put(new THREE.CylinderGeometry(0.35, 0.5, l, 8), M.compose(foot.clone().multiplyScalar(0.5), Q, S));
    }
    put(new THREE.BoxGeometry(12, 3.2, 6.5), M.makeTranslation(0, -drop + 1.6, 0));
    const white = mergeGeometries(parts.map((g) => (g.index ? g.toNonIndexed() : g)), false);
    parts.forEach((g) => g.dispose());
    yield;
    // the cabins: dark round ones hanging just outside the rim
    const cab = new THREE.SphereGeometry(1.15, 10, 7).scale(1, 1.2, 1), cabs = [];
    for (let i = 0; i < W.n; i++) { const a = ((i + 0.5) / W.n) * Math.PI * 2; cabs.push(cab.clone().translate(Math.cos(a) * (W.r + 0.5), Math.sin(a) * (W.r + 0.5) - 1.5, 0)); }
    const cabins = mergeGeometries(cabs, false);
    cabs.forEach((g) => g.dispose()); cab.dispose();
    A.p.add(white, 0xf1f2f0, W.x, W.y, W.z, W.yaw);
    A.p.add(cabins, 0x59616b, W.x, W.y, W.z, W.yaw);
    white.dispose(); cabins.dispose();
    yield;
    // the round ramps: a sleeve with the bands climbing round it, its cap
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
    const g = cv.getContext('2d');
    g.fillStyle = '#2f3134'; g.fillRect(0, 0, 64, 64);
    g.fillStyle = '#e4e4e0'; g.fillRect(0, 0, 64, 24);                   // the parapet band (1.15 m of the 3.1 m)
    g.fillStyle = '#b8b9b5'; g.fillRect(0, 23, 64, 2);
    g.fillStyle = '#d7d7d3'; g.fillRect(0, 24, 6, 40);                    // a column
    g.fillStyle = '#4a4d51'; g.fillRect(14, 50, 30, 8);                   // a car's shape in the dark
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    const PITCH = 3.1, BAYS = 12;
    for (const sp of SPIRALS) {
      const y0 = h(sp.x, sp.z) - 0.4, H = sp.top + 0.4 - y0, RS = 48;
      const geo = new THREE.CylinderGeometry(sp.r, sp.r, H, RS, 1, true);
      const uv = geo.attributes.uv, pos = geo.attributes.position;
      for (let i = 0; i < uv.count; i++) {
        const col = i % (RS + 1), y = pos.getY(i) + H / 2;
        uv.setXY(i, (col / RS) * BAYS, y / PITCH + col / RS);
      }
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(sp.x, y0 + H / 2, sp.z); mesh.receiveShadow = true;
      mesh.updateMatrix(); mesh.matrixAutoUpdate = false;
      group.add(mesh);
      A.p.add(new THREE.TorusGeometry(sp.r, 0.25, 4, 40).rotateX(Math.PI / 2), 0xe6e6e2, sp.x, sp.top + 0.3, sp.z);
    }
    yield 'frame';
    jobs.upload(tex);
    yield;
  }

  // ---- the station
  function* station(A) {
    const p = A.p, BLACK = 0x1f2124, RAIL = 0x3b3f44;
    // the platforms: concrete, their edges' white line, as high over the rails as the ground lets them
    const tops = [];
    for (const [x0, x1, z0, z1] of PLATFORMS) {
      let hi = -Infinity, rail = 0, n = 0;
      for (let x = x0; x <= x1; x += 4) { rail += h(x, RAIL_Z); n++; for (let z = z0; z <= z1; z += 1.5) hi = Math.max(hi, h(x, z)); }
      const top = Math.max(rail / n + 0.55, hi + 0.06), lx = x1 - x0, lz = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
      tops.push(top);
      p.box(lx, 1.6, lz, 0xb9b8b2, cx, top - 0.8, cz, 0);
      p.box(lx, 0.02, 0.3, 0xf1f1ee, cx, top + 0.01, z0 + 0.5, 0); p.box(lx, 0.02, 0.3, 0xf1f1ee, cx, top + 0.01, z1 - 0.5, 0);
      p.box(lx, 0.25, 0.25, 0xd8d6cf, cx, top - 0.12, z0 + 0.12, 0); p.box(lx, 0.25, 0.25, 0xd8d6cf, cx, top - 0.12, z1 - 0.12, 0);
    }
    const topAt = (x, z) => { for (let i = 0; i < PLATFORMS.length; i++) { const [x0, x1, z0, z1] = PLATFORMS[i]; if (x >= x0 - 1 && x <= x1 + 1 && z >= z0 - 1 && z <= z1 + 1) return tops[i]; } return h(x, z); };
    // the railing along the south platform's back, the lamps along both
    for (const [x0, x1, , z1] of PLATFORMS.slice(1)) {
      const y = topAt(x0 + 1, z1 - 0.3), l = x1 - x0;
      p.box(l, 0.06, 0.06, RAIL, (x0 + x1) / 2, y + 1.1, z1 - 0.25, 0); p.box(l, 0.05, 0.05, RAIL, (x0 + x1) / 2, y + 0.15, z1 - 0.25, 0);
      for (let x = x0 + 0.2; x < x1; x += 0.5) p.box(0.03, 0.95, 0.03, RAIL, x, y + 0.62, z1 - 0.25, 0);
      if (jobs.late()) yield;
    }
    for (const [x0, x1, z0, z1] of PLATFORMS) {
      const z = (z0 + z1) / 2;
      for (let x = x0 + 6; x < x1 - 3; x += 15) {
        const y = topAt(x, z);
        p.box(0.16, 5.2, 0.16, BLACK, x, y + 2.6, z + 1.2, 0);
        p.box(0.14, 0.14, 1.2, BLACK, x, y + 5.2, z + 0.62, 0);
        p.box(0.4, 0.12, 0.6, 0x2a2c2f, x, y + 5.1, z + 0.15, 0);
      }
    }
    yield;
    // the wavy canopies: a black roof dipping to each support, slats under it, the curved supports
    const roofs = [];
    for (let c = 0; c < CANOPIES.length; c++) {
      const [x0, x1, z, n] = CANOPIES[c], L = x1 - x0, wave = L / n, y0 = topAt((x0 + x1) / 2, z), W = 4.4;
      const yAt = (x) => { const s = (((x - x0) % wave) + wave) % wave - wave / 2; return y0 + 3.15 + 1.35 * (s / (wave / 2)) ** 2; };
      roofs.push(yAt);
      // the roof as one bent sheet
      const pos = [], idx = [], STEP = 0.7;
      const xs = []; for (let x = x0 - 0.6; x < x1 + 0.6; x += STEP) xs.push(x); xs.push(x1 + 0.6);
      for (const x of xs) { const y = yAt(Math.min(x1, Math.max(x0, x))) + (x < x0 ? (x0 - x) * 0.6 : x > x1 ? (x - x1) * 0.6 : 0); pos.push(x, y, z - W / 2, x, y, z + W / 2, x, y + 0.18, z - W / 2, x, y + 0.18, z + W / 2); }
      for (let i = 0; i + 1 < xs.length; i++) {
        const a = i * 4, b = a + 4;
        idx.push(a + 2, a + 3, b + 2, b + 2, a + 3, b + 3);           // top
        idx.push(a, b, a + 1, b, b + 1, a + 1);                       // underside
        idx.push(a, a + 2, b, b, a + 2, b + 2, a + 1, b + 1, a + 3, b + 1, b + 3, a + 3);   // edges
      }
      let sheet = new THREE.BufferGeometry();
      sheet.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); sheet.setIndex(idx);
      sheet = sheet.toNonIndexed(); sheet.computeVertexNormals();
      p.add(sheet, 0x25272a, 0, 0, 0); sheet.dispose();
      for (const x of xs) if (x > x0 && x < x1) p.box(0.22, 0.28, W - 0.3, 0x3a3d41, x, yAt(x) - 0.12, z, 0);
      for (const [sx] of canopySupports[c]) {
        // the support: a wide dark fin curving up into the roof, a glass pane beside it, the Elron sign on both sides
        const shape = new THREE.Shape([[-0.45, 0], [0.45, 0], [0.7, 1.1], [0.55, 2.2], [0.05, 2.9], [-1.0, 3.25], [-2.0, 3.3], [-1.4, 2.85], [-0.6, 2.2], [-0.4, 1.1]].map(([a, b]) => new THREE.Vector2(a, b)));
        const fin = new THREE.ExtrudeGeometry(shape, { depth: 0.36, bevelEnabled: false }).translate(0, 0, -0.18);
        p.add(fin, 0x26282b, sx, y0, z); fin.dispose();
        p.box(2.2, 2.1, 0.06, 0x7d939f, sx + 1.75, y0 + 1.25, z, 0);
      }
      if (jobs.late()) yield;
    }
    yield;
    // the retaining wall by the steps, its cap; the steps up the footway, their rails
    const wy = h((MURAL.x0 + MURAL.x1) / 2, MURAL.z + 1.5), wtop = topAt(MURAL.x1 - 1, PLATFORMS[1][3] - 1) + 0.5;
    p.box(MURAL.x1 - MURAL.x0, wtop - wy + 0.6, 0.6, 0xd6d6d2, (MURAL.x0 + MURAL.x1) / 2, (wtop + wy - 0.6) / 2, MURAL.z - 0.3, 0);
    p.box(MURAL.x1 - MURAL.x0 + 0.1, 0.12, 0.7, 0xbfbfba, (MURAL.x0 + MURAL.x1) / 2, wtop + 0.06, MURAL.z - 0.3, 0);
    {
      const [a, b] = STEPS, l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, yaw = Math.atan2(-uz, ux);
      const ya = h(a[0], a[1]), yb = topAt(b[0], b[1] - 1), n = Math.max(8, Math.round((yb - ya) / 0.16));
      for (let i = 0; i < n; i++) {
        const t = (i + 0.5) / n, x = a[0] + ux * l * t, zz = a[1] + uz * l * t, top = ya + (yb - ya) * ((i + 1) / n);
        const g0 = h(x, zz) - 0.3;
        p.box(l / n + 0.02, top - g0, 3.0, 0xc4c3bd, x, (top + g0) / 2, zz, yaw);
      }
      for (const side of [-1.55, 1.55]) {
        const ox = -uz * side, oz = ux * side, rise = yb - ya, pitch = Math.atan2(rise, l);
        const g = new THREE.BoxGeometry(Math.hypot(l, rise), 0.06, 0.06).rotateZ(pitch);
        p.add(g, RAIL, (a[0] + b[0]) / 2 + ox, (ya + yb) / 2 + 1.0, (a[1] + b[1]) / 2 + oz, yaw); g.dispose();
        for (let i = 0; i <= 6; i++) { const t = i / 6; p.box(0.05, 1.0, 0.05, RAIL, a[0] + ux * l * t + ox, ya + rise * t + 0.5, a[1] + uz * l * t + oz, 0); }
      }
    }
    // the Rail Baltica board on its two legs, the blue panels on the fence by the road
    {
      const [x, z] = BOARD, y = h(x, z);
      for (const d of [-2.2, 2.2]) p.box(0.2, 9.2, 0.2, 0x8d9095, x + d, y + 4.6, z + 0.15, 0);
      p.box(5.7, 7.7, 0.12, 0xe9e9e6, x, y + 5.25, z + 0.02, 0);
    }
    yield;
    // the cranes: lattice towers of the Rail Baltica works
    yield* cranes(A);
    // the pictures: the wall's leaves, the boards, the signs, the Elron sign
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(SAW * k); cv.height = Math.round(SAH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#e6e6e2'; g.fillRect(0, 0, cv.width, cv.height);
    {
      const P = painterFor(g, SR.mural, SPPM, k), rr = rng(53);
      P.r(0, 0, SR.mural.w, SR.mural.h, '#d9dad6');
      g.strokeStyle = 'rgba(110,112,112,0.85)'; g.lineWidth = Math.max(1, 1.6 * k);
      for (let i = 0; i < 26; i++) {
        // a leaf: an outline with its middle rib and a few side ribs
        const cs = 0.8 + i * 1.2 + rr() * 0.6, cy = 0.6 + rr() * 3.2, sz = 0.6 + rr() * 0.9, a = rr() * 6.28;
        const pt = (u, v) => [P.X(cs + Math.cos(a) * u * sz - Math.sin(a) * v * sz), P.Y(cy + Math.sin(a) * u * sz + Math.cos(a) * v * sz)];
        g.beginPath(); g.moveTo(...pt(-1, 0)); g.quadraticCurveTo(...pt(0, 0.75), ...pt(1, 0)); g.quadraticCurveTo(...pt(0, -0.75), ...pt(-1, 0)); g.stroke();
        g.beginPath(); g.moveTo(...pt(-1, 0)); g.lineTo(...pt(1, 0));
        for (let t = -0.6; t < 0.9; t += 0.3) { g.moveTo(...pt(t, 0)); g.lineTo(...pt(t + 0.25, 0.42)); g.moveTo(...pt(t, 0)); g.lineTo(...pt(t + 0.25, -0.42)); }
        g.stroke();
      }
      P.text('PLATVORM I    TARTU >', 12, 2.6, 0.42, '#8d8f8f', '500', 0.4);
      P.text('< PLATVORM II   TALLINN', 12, 2.0, 0.42, '#8d8f8f', '500', 0.4);
    }
    {
      const P = painterFor(g, SR.hoard, SPPM, k);
      P.r(0, 0, SR.hoard.w, SR.hoard.h, '#24418f');
      for (let s = 0; s < SR.hoard.w; s += 3.5) P.r(s, 0, s + 0.05, SR.hoard.h, '#1b3373');
      P.disc(9, 1.1, 0.85, '#f2f4f6'); P.disc(9, 1.1, 0.6, '#2fa36b'); P.disc(20, 1.1, 0.7, '#f2f4f6'); P.disc(20, 1.1, 0.5, '#24418f');
      P.text('Ülemiste terminal kui Eesti värav', 4.5, 1.7, 0.2, '#ffffff', '700');
      for (let i = 0; i < 4; i++) P.r(1.5, 0.5 + i * 0.25, 7, 0.6 + i * 0.25, 'rgba(255,255,255,0.6)');
    }
    {
      const P = painterFor(g, SR.board, SPPM, k), w = SR.board.w;
      P.r(0, 0, w, SR.board.h, '#f3f3f1');
      P.r(0.3, 4.8, w - 0.3, 7.3, '#8b8f93'); P.r(0.5, 5.0, w - 0.5, 7.1, '#a7aaad'); P.r(1.0, 5.3, 2.0, 6.6, '#55595d'); P.r(3.0, 5.2, 4.6, 6.8, '#6a6e72');
      P.text('RAIL BALTICA ÜLEMISTE', w / 2, 4.3, 0.3, '#2d2f33', '700');
      P.text('REISITERMINALI RAUDTEERAJATISTE', w / 2, 3.95, 0.26, '#2d2f33', '700');
      P.text('EHITUSTÖÖD', w / 2, 3.6, 0.28, '#2d2f33', '700');
      P.disc(w / 2 - 0.9, 2.8, 0.35, '#c8202c'); P.disc(w / 2 - 0.9, 2.8, 0.22, '#ffffff'); P.disc(w / 2 + 0.9, 2.8, 0.35, '#2a5ab0'); P.disc(w / 2 + 0.9, 2.8, 0.22, '#ffffff');
      for (let i = 0; i < 7; i++) P.r(0.6, 0.5 + i * 0.22, 0.6 + 1.5 + (i % 3) * 0.6, 0.58 + i * 0.22, '#7d8085');
    }
    const MEM = [['26.', 'märts 1949'], ['46', 'VAGUNIT'], ['611 NAIST', '277 LAST · 245 MEEST'], ['АДАДЫМ', 'МАЛЫЙ УНТА · УЖУР']];
    SR.mem.forEach((R, i) => {
      const P = painterFor(g, R, SPPM, k);
      P.r(0, 0, R.w, R.h, '#efefec'); P.r(0, 0, 0.04, R.h, '#bcbcb8');
      P.text(MEM[i][0], R.w / 2, 1.35, i === 1 ? 0.75 : 0.4, '#7a7c7e', '600');
      P.text(MEM[i][1], R.w / 2, 0.7, 0.22, '#7a7c7e', '700');
    });
    {
      const P = painterFor(g, SR.sign, SPPM, k);
      P.r(0, 0, SR.sign.w, SR.sign.h, '#3a3d41'); P.r(0.06, 0.06, SR.sign.w - 0.06, SR.sign.h - 0.06, '#f4f4f2');
      P.text('ÜLEMISTE', SR.sign.w / 2, 0.35, 0.38, '#1d1f22', '700', 0.3);
    }
    {
      const P = painterFor(g, SR.elron, SPPM, k), c = 0.7;
      P.r(0, 0, SR.elron.w, SR.elron.h, '#26282b');
      // three red strokes leaning together, the way Elron's sign has them
      g.fillStyle = '#e0262f';
      for (let i = 0; i < 3; i++) {
        g.beginPath();
        g.moveTo(P.X(c - 0.45), P.Y(0.35 + i * 0.27)); g.lineTo(P.X(c + 0.3), P.Y(0.35 + i * 0.27)); g.lineTo(P.X(c + 0.45 - i * 0.06), P.Y(0.52 + i * 0.27)); g.lineTo(P.X(c - 0.3), P.Y(0.52 + i * 0.27));
        g.fill();
      }
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    const Q = wallQuads(SAW, SAH, SPPM);
    { const hh = Math.min(SR.mural.h, wtop - wy + 0.3); Q.face([MURAL.x0, MURAL.z + 0.02], [MURAL.x1, MURAL.z + 0.02], wy - 0.3, wy - 0.3 + hh, { ...SR.mural, y: SR.mural.y + SR.mural.h - hh, h: hh }, 0, MURAL.x1 - MURAL.x0); }
    // (a face looks south when it runs east)
    Q.face([HOARD[0][0], HOARD[0][1]], [HOARD[1][0], HOARD[1][1]], h(HOARD[0][0], HOARD[0][1]) + 0.05, h(HOARD[0][0], HOARD[0][1]) + 0.05 + SR.hoard.h, SR.hoard, 0, HOARD[1][0] - HOARD[0][0]);
    { const [x, z] = BOARD, y = h(x, z); Q.face([x - 2.8, z + 0.1], [x + 2.8, z + 0.1], y + 1.4, y + 9.0, SR.board, 0, SR.board.w); }
    // the memorial boards under the west canopy, looking south, and the same seen from the platform
    {
      const z = CANOPIES[0][2] + 1.6;
      SR.mem.forEach((R, i) => {
        const x = -2915 + i * 2.8, y1 = Math.min(roofs[0](x), roofs[0](x + 1.25), roofs[0](x + 2.5)) - 0.35, y = y1 - R.h;
        Q.face([x, z], [x + 2.5, z], y, y1, R, 0, R.w); Q.face([x + 2.5, z - 0.03], [x, z - 0.03], y, y1, R, 0, R.w);
        for (const d of [0.3, 2.2]) p.box(0.03, 0.35, 0.03, BLACK, x + d, y1 + 0.17, z - 0.015, 0);
      });
    }
    // the ÜLEMISTE boards at the canopies' ends, both sides
    for (const [x0, , z] of CANOPIES) {
      const x = x0 - 2.5, y = topAt(x, z) + 2.4;
      Q.face([x - 1.6, z + 0.04], [x + 1.6, z + 0.04], y, y + 0.7, SR.sign, 0, SR.sign.w);
      Q.face([x + 1.6, z - 0.04], [x - 1.6, z - 0.04], y, y + 0.7, SR.sign, 0, SR.sign.w);
      for (const d of [-1.5, 1.5]) p.box(0.08, 3.1, 0.08, BLACK, x + d, y - 0.6 + 0.35, z, 0);
    }
    // the Elron sign on both sides of every support
    CANOPIES.forEach(([, , z], c) => {
      const y = topAt(canopySupports[c][0][0], z) + 1.65;
      for (const [sx] of canopySupports[c]) {
        Q.face([sx - 0.55, z + 0.2], [sx + 0.55, z + 0.2], y, y + 1.1, SR.elron, 0, SR.elron.w);
        Q.face([sx + 0.55, z - 0.2], [sx - 0.55, z - 0.2], y, y + 1.1, SR.elron, 0, SR.elron.w);
      }
    });
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;
  }

  // ---- the tower cranes: a lattice texture on boxes, one mesh
  function* cranes(A) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 32;
    const g = cv.getContext('2d');
    g.clearRect(0, 0, 32, 32);
    g.strokeStyle = '#fff'; g.lineWidth = 3;
    g.strokeRect(1.5, 1.5, 29, 29);
    g.lineWidth = 2; g.beginPath(); g.moveTo(0, 0); g.lineTo(32, 32); g.stroke();
    const tex = new THREE.CanvasTexture(cv);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshLambertMaterial({ map: tex, color: 0xf0a020, alphaTest: 0.5, side: THREE.DoubleSide });
    // a box whose faces repeat the lattice once every `tile` metres
    const lattice = (w, hh, d, tile) => {
      const b = new THREE.BoxGeometry(w, hh, d), uv = b.attributes.uv;
      const dims = [[d, hh], [d, hh], [w, d], [w, d], [w, hh], [w, hh]];
      for (let f = 0; f < 6; f++) for (let v = 0; v < 4; v++) { const i = f * 4 + v; uv.setXY(i, uv.getX(i) * dims[f][0] / tile, uv.getY(i) * dims[f][1] / tile); }
      return b;
    };
    const geos = [];
    for (const c of CRANES) {
      const y = h(c.x, c.z), M = new THREE.Matrix4().makeRotationY(c.yaw).setPosition(c.x, y, c.z);
      const add = (geo, x, yy, z) => { geo.translate(x, yy, z).applyMatrix4(M); geos.push(geo.index ? geo.toNonIndexed() : geo); };
      add(lattice(1.8, c.h, 1.8, 1.8), 0, c.h / 2, 0);
      add(lattice(c.jib, 1.5, 1.4, 1.5), c.jib / 2 + 1, c.h + 2.1, 0);
      add(lattice(14, 1.2, 1.4, 1.4), -7.5, c.h + 2.0, 0);
      add(lattice(1.4, 6, 1.4, 1.4), 0, c.h + 4.5, 0);
      // the slewing part, the cab, the counterweights, the ties, the foot
      const wl = (x, yy, z) => new THREE.Vector3(x, yy, z).applyMatrix4(M);
      const P1 = wl(0, c.h + 1.0, 0), P2 = wl(1.8, c.h + 1.2, 1.3), P3 = wl(-12, c.h + 1.6, 0), P4 = wl(0, -0.6, 0);
      A.p.box(2.4, 1.4, 2.4, 0xe39a1c, P1.x, P1.y, P1.z, c.yaw);
      A.p.box(2.0, 2.2, 1.6, 0xf2f2ef, P2.x, P2.y, P2.z, c.yaw);
      A.p.box(3.5, 2.4, 2.0, 0x9b9a95, P3.x, P3.y, P3.z, c.yaw);
      A.p.box(6, 1.2, 6, 0xb3b2ac, P4.x, P4.y, P4.z, 0);
      for (const x1 of [c.jib * 0.55, -13.5]) {
        const a = wl(0, c.h + 7.4, 0), b = wl(x1, c.h + 2.8, 0), l = a.distanceTo(b);
        const tie = new THREE.BoxGeometry(l, 0.06, 0.06), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), b.clone().sub(a).normalize());
        tie.applyQuaternion(q).translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
        A.p.add(tie, 0x55585c, 0, 0, 0); tie.dispose();
      }
    }
    const geo = mergeGeometries(geos, false);
    geos.forEach((q) => q.dispose());
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
    yield 'frame';
    jobs.upload(tex);
    yield;
  }

  function* build() {
    const A = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    yield* mallCorner(A);
    yield* t1Fronts();
    yield* wheelAndRamps(A);
    yield* station(A);
    yield* A.K.finishSteps();
    done = true;
  }

  let built = false, done = false;
  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 600) return;
      if (![[-2990, 4545], [-2860, 4590], [-2920, 4350], [-2800, 4300], [-2850, 4460], [-2700, 4400], [-3040, 4400]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'ulemiste T1 and station');
    },
  };
}
