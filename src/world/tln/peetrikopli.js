// Kopli tee in Peetri by hand (Martin, 29 Nov 2026: "full details for these two houses in Kopli tee in Peetri", his
// Google Street View shots of May 2023 and a pink outline on the air photo), read against the Land Board's oblique
// air photos of 2 May 2024 from all four sides and the LOD2 model:
//   - no. 58 and no. 56, the two white flat-roofed houses his shots show, in full: their fronts to the street as
//     photographed (dark-framed windows, the tall slim stair window through both floors, the horizontal window bands,
//     58's white garage door with the round wall lights either side, 56's dark grey one, the entrance doors), the
//     roof terraces over their garage wings with a glass rail, the white pergola that reaches out over 58's terrace
//     on a post and the timber-lined one on 56, steel flues;
//   - the street side: the grassy verge and ditch, the black upright-bar fences on top of it with their sliding
//     gates standing open, the white rendered gate pillars (58's wide one with its number and letter box), the grey
//     setts drives, the small pines along the ditch, the clipped columns and balls by the gates, the blue spruce in
//     front of 56, the birch in 58's garden, the rows of thujas on the plot lines, the wheelie bins at 56's gate and
//     the street's slim galvanised lamps;
//   - the rest of his outline in their colours with painted walls: the dark grey house behind them (no. 54, with
//     its timber), no. 60 at the Uusmaa corner, no. 52 by the lane and no. 41 across the street (beige, with its
//     glass-roofed timber pergola), their fences, drives and lawns.
// The houses keep their LOD2 shells (so their roofs are there to land on): walls painted through skinHouses, the
// rest built in small steps through the work queue when the car comes within 450 m. Fences knock over
// (breakfence.js), the gate pillars are solid.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours, streetKit, lawnTex } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { breakableFence } from '../breakfence.js';
import { signPlate } from '../arhitekti.js';

const SEC = '-3_13', SX0 = -2720, SZ0 = 7520;
// the street's frame: s along Kopli tee from its bend at the eastern side street towards Uusmaa tee, v across it,
// positive on the west side (56, 58, 60), negative on the east (41)
const O = [-2600, 7768], U = [0.7289, 0.6846], N = [-0.6846, 0.7289];
const L = (s, v) => [O[0] + U[0] * s + N[0] * v, O[1] + U[1] * s + N[1] * v];
const YAW = Math.atan2(-U[1], U[0]);          // a box with its x along the street
const CENTRE = L(15, 10);
const FENCE = 10.6;                           // the fences on top of the ditch, both sides

const COL = {
  render: [243, 242, 238], frame: '#33353d', glass: '#4a586e', coping: '#2f3138', plinth: '#62646b',
  black: 0x1f2026, white: 0xf1f0ec, cap: 0xb9b8bc, setts: [176, 174, 180], post: 0x23242a,
};

// ---------------------------------------------------------------- the houses
const WHITE = { kind: 'smooth', wall: COL.render, trim: COL.coping, corners: false, eaves: 0.1, plinth: { h: 0.28, type: 'plaster', col: COL.plinth },
  win: { w: 1.3, pitch: 3.4, frame: COL.frame, glass: COL.glass, bars: 0, T: false, surround: 0, sill: 0.04, sc: '#dcdcdc' }, door: '#3a3c44', attic: null, storey: 2.9, lit: 0.1 };
const DARK = { ...WHITE, wall: [86, 88, 96], plinth: { h: 0.25, type: 'plaster', col: '#45474e' }, win: { ...WHITE.win, frame: '#1f2026', glass: '#3f4c60' } };
const BEIGE = { ...WHITE, wall: [214, 203, 184], win: { ...WHITE.win, frame: '#3b3331', glass: '#4b5568' }, door: '#4a3a32' };

// a street front drawn as photographed: x along the wall from its end on the viewer's left, y up from its ground
function front(items) {
  return (P, W, spec) => {
    const len = W.len;
    P.r(0, P.y0, len, P.y1, `rgb(${spec.wall.join(',')})`);
    P.weather(0, 0, len, P.y1, 0.25, Math.round(Math.abs(W.mid[0] * 3 + W.mid[1])) % 97 + 1);
    P.r(0, P.y0, len, spec.plinth.h, spec.plinth.col);
    P.r(0, P.y1 - 0.1, len, P.y1, spec.trim);
    for (const [kind, ...a] of items) {
      if (kind === 'win') {                    // [x0, y0, x1, y1, bars]: a dark aluminium frame flush with the render
        const [x0, y0, x1, y1, bars = 0] = a;
        P.r(x0 - 0.03, y0 - 0.06, x1 + 0.03, y0, '#c9c9cb');
        P.win(x0, y0, x1, y1, { frame: spec.win.frame, glass: spec.win.glass, fw: 0.07, bars, surround: 0, sill: 0 });
        P.r(x0 + 0.08, y1 - 0.25, x1 - 0.08, y1 - 0.08, 'rgba(255,255,255,0.10)');      // the sky in the glass
      } else if (kind === 'door') {            // [x0, x1, h, colour]: a flush door with a slim glass strip and a bar handle
        const [x0, x1, h, col] = a;
        P.r(x0 - 0.06, 0, x1 + 0.06, h + 0.06, spec.win.frame);
        P.r(x0, 0, x1, h, col);
        P.r(x0 + (x1 - x0) * 0.22, 0.25, x0 + (x1 - x0) * 0.34, h - 0.25, spec.win.glass);
        P.r(x1 - 0.16, 0.7, x1 - 0.12, 1.75, '#b8babf');
      } else if (kind === 'garage') {          // [x0, x1, h, colour]: a sectional door, its panels and the frame
        const [x0, x1, h, col] = a, dark = col === 'dark';
        P.r(x0 - 0.05, 0, x1 + 0.05, h + 0.05, dark ? '#3a3c43' : '#d9d8d4');
        P.r(x0, 0, x1, h, dark ? '#4d5058' : '#eeede9');
        for (let y = h / 4; y < h - 0.05; y += h / 4) P.r(x0, y - 0.015, x1, y + 0.015, dark ? '#40434a' : '#cfcec9');
        P.r(x0, 0, x1, 0.08, dark ? '#36383e' : '#bdbcb8');
      } else if (kind === 'lamp') {            // [x, y]: a round wall light, up and down
        const [x, y] = a;
        P.r(x - 0.06, y - 0.15, x + 0.06, y + 0.15, '#6b6d74');
        P.r(x - 0.05, y + 0.15, x + 0.05, y + 0.19, '#d8d6cf');
      } else if (kind === 'vent') {
        const [x, y] = a;
        P.arc(x, y, 0.07, '#8c8e94');
      }
    }
  };
}

// LOD2 base, a point inside, colours and the walls drawn as photographed (near: the wall's middle)
const HOUSES = [
  { name: '58', base: 4039, x: -2592, z: 7807, r: 13, wall: 0xf3f2ee, roof: 0x6d6f77, spec: WHITE, walls: [
    // the two-storey part to the street: the upstairs window, the window band, the tall stair window
    { near: [-2585.4, 7806.3], ppm: 32, only: front([['win', 0.45, 3.45, 1.95, 4.75, 1], ['win', 0.45, 0.95, 2.75, 1.75, 1], ['win', 4.8, 1.0, 5.45, 5.1]]) },
    // its narrow step forward: the front door, a window over it
    { near: [-2589.7, 7804.4], ppm: 32, only: front([['door', 1.35, 2.35, 2.35, '#f2f1ed'], ['win', 1.5, 3.65, 2.25, 4.75], ['lamp', 0.9, 2.15]]) },
    // the garage wing: the white door, a light either side, two small windows at the far end
    { near: [-2592.2, 7799.7], ppm: 32, only: front([['garage', 0.75, 5.15, 2.3, 'white'], ['lamp', 0.4, 2.0], ['lamp', 5.5, 2.0], ['win', 5.85, 1.0, 6.15, 1.75], ['win', 6.4, 1.0, 6.7, 1.75]]) },
    // the upper floor seen over the terrace (its north-west wall): a wide window and a door out
    { near: [-2594.7, 7806.2], only: front([['win', 1.2, 0.8, 3.4, 2.4, 1], ['win', 4.6, 0.05, 5.6, 2.4], ['vent', 7.4, 2.2]]) },
  ] },
  { name: '56', base: 4033, x: -2617, z: 7784, r: 13, wall: 0xf3f2ee, roof: 0x6d6f77, spec: WHITE, walls: [
    // to the street: the big window upstairs, the band below, the tall stair window
    { near: [-2611.6, 7782.0], ppm: 32, only: front([['win', 1.4, 3.5, 3.2, 4.8, 1], ['win', 1.4, 1.0, 3.65, 1.65, 1], ['win', 5.05, 0.9, 5.6, 5.0]]) },
    // the narrow part by the garage: a small window over the entrance door
    { near: [-2616.0, 7780.0], ppm: 32, only: front([['win', 0.85, 3.8, 1.45, 4.85], ['door', 0.75, 1.75, 2.3, '#3d4048'], ['lamp', 2.3, 2.1]]) },
    // the garage wing: the dark grey door
    { near: [-2618.7, 7775.3], ppm: 32, only: front([['garage', 2.35, 6.05, 2.3, 'dark'], ['lamp', 1.9, 2.0], ['lamp', 6.5, 2.0]]) },
    // the south-east side: two tall narrow windows on each floor
    { near: [-2611.7, 7789.0], only: front([['win', 0.7, 0.6, 1.15, 2.55], ['win', 2.1, 0.6, 2.55, 2.55], ['win', 0.7, 3.55, 1.15, 5.4], ['win', 2.1, 3.55, 2.55, 5.4]]) },
    { near: [-2610.4, 7785.1], only: front([['win', 1.0, 3.6, 2.2, 4.9]]) },
    // the upper floor over the terrace: a glass door and a window
    { near: [-2620.3, 7781.9], only: front([['win', 1.3, 0.05, 2.4, 2.4], ['win', 4.2, 0.8, 6.6, 2.4, 1]]) },
  ] },
  { name: '54', base: 4054, x: -2629, z: 7813, r: 14, wall: 0x56585f, roof: 0x4d4f57, spec: DARK, walls: [] },
  { name: '60', base: 4013, x: -2565, z: 7829, r: 13, wall: 0xf3f2ee, roof: 0x6d6f77, spec: WHITE, walls: [] },
  { name: '60 wing', base: 4352, x: -2572, z: 7829, r: 9, wall: 0xf3f2ee, roof: 0x6d6f77, spec: { ...WHITE, storey: 3.2, maxFloors: 1 }, walls: [] },
  { name: '52', base: 4010, x: -2645, z: 7762, r: 14, wall: 0xeeeeec, roof: 0x74767e, spec: WHITE, walls: [] },
  { name: '41', base: 3949, x: -2570, z: 7766, r: 12, wall: 0xd6cbb8, roof: 0x5f5d62, spec: BEIGE, walls: [] },
];
// 41's glass-roofed timber pergola round its south-east and back sides: a floating slab in the LOD2 model, hidden
// and built again (posts, beams, glass)
const PERGOLA41 = { base: 4222, x: -2562, z: 7768, r: 9 };

export function peetriKopliWalls(walls) {
  addHouseColours(walls, SEC, SX0, SZ0, [...HOUSES.map(({ base, x, z, wall, roof, r }) => ({ base, x, z, wall, roof, reach: r + 2, plain: true })),
    { ...PERGOLA41, wall: 0x6b4f3c, reach: PERGOLA41.r, hide: true }]);
}

// the map's own lamps standing on 56's, 58's and 60's drives (one tall street lamp on 56's): skipped
export function peetriKopliSkip(x, z) {
  const dx = x - O[0], dz = z - O[1], s = dx * U[0] + dz * U[1], v = dx * N[0] + dz * N[1];
  return v > 3.5 && v < 18 && ((s > -13.2 && s < -4.6) || (s > 23.6 && s < 31.4) || (s > 76 && s < 82));
}

// the street's slim galvanised lamps on the west verge, their heads over the road (none on 56's and 58's drives: Martin,
// 1 Dec 2026, "the peetri two houses have smaller light posts in their driveway, remove those")
export function peetriKopliProps() {
  return [63, 99].map((s) => { const [x, z] = L(s, 5.3); return [41, x, z, 43.2]; });
}

// ---------------------------------------------------------------- the ground and the plants (in the street's frame)
// drives and paths: [s0, s1, v0, v1, kind]
const PAVED = [
  [-12.4, -5.4, 4.2, 17.6, 'paver'], [-13.2, -4.6, 10.4, 12.2, 'paver'],        // 56: the drive to its garage, wide at the gate
  [-5.4, -3.2, 10.6, 17.9, 'paver'],                                             // its path to the door
  [24.2, 30.6, 4.2, 17.6, 'paver'], [23.6, 31.4, 10.2, 12.0, 'paver'],          // 58: the drive (the BMW stands on it)
  [30.6, 33.6, 14.8, 17.8, 'paver'],                                             // the step to its door
  [76.0, 82.0, 4.2, 18.0, 'paver'],                                              // 60's drive
  [5.0, 11.5, -4.2, -16.0, 'paver'],                                             // 41's drive across the street
];
// nothing planted on a drive or path (Martin 29 Nov 2026: the young pine and the thuja that stood in 58's and 56's drives)
const onPaved = (s, v) => PAVED.some(([s0, s1, v0, v1]) => s > Math.min(s0, s1) - 0.6 && s < Math.max(s0, s1) + 0.6 && v > Math.min(v0, v1) - 0.6 && v < Math.max(v0, v1) + 0.6);
// the white rendered pillars: [s, v, width, height, number]
const PILLARS = [
  [-13.5, FENCE, 0.5, 1.45], [-4.3, FENCE, 1.3, 1.25, '56'], [-19.6, FENCE, 0.9, 1.45],
  [23.3, FENCE, 0.5, 1.45], [32.0, FENCE, 1.5, 1.25, '58'], [12.6, FENCE, 0.5, 1.45], [46.0, FENCE, 0.5, 1.45],
  [75.6, FENCE, 0.5, 1.45], [82.4, FENCE, 0.5, 1.45], [4.6, -FENCE, 0.5, 1.45], [11.9, -FENCE, 0.5, 1.45],
];
// fences: runs of [s, v] posts; gate leaves slid open behind the fence get a brace
const FENCES = [
  [[-19.6, FENCE], [-13.5, FENCE]], [[-4.3, FENCE], [12.6, FENCE]], [[12.6, FENCE], [23.3, FENCE]],
  [[32.0, FENCE], [46.0, FENCE]], [[46.0, FENCE], [75.6, FENCE]], [[82.4, FENCE], [96, FENCE]],
  [[-19.6, FENCE], [-19.6, 44]],                                                  // 56 along the lane
  [[-2.5, -FENCE], [4.6, -FENCE]], [[11.9, -FENCE], [40, -FENCE]],                 // 41 across the street
];
const GATES = [[[-12.8, FENCE + 0.25], [-7.6, FENCE + 0.25]], [[32.6, FENCE + 0.25], [38.2, FENCE + 0.25]]];
// thuja rows on the plot lines: [s0, v0, s1, v1, height]
// (the plot lines seen from the street; the back lines are left to the map's own trees)
const THUJAS = [[12.6, 12, 12.6, 40, 2.9], [46.0, 12, 46.0, 40, 3.1], [-19.0, 12, -19.0, 30, 2.4]];
// trees: [s, v, height, crown, type 0 broadleaf / 1 conifer]
const TREES = [
  [0.6, 14.6, 4.2, 1.5, 1],                                                      // the blue spruce in front of 56
  [27.6, 8.4, 2.6, 1.3, 1], [8, 8.0, 2.2, 1.1, 1], [52, 8.3, 2.4, 1.2, 1], [66, 8.0, 2.0, 1.0, 1],     // young pines along the ditch
  [14, -8.2, 2.6, 1.3, 1], [24, -8.0, 2.2, 1.1, 1], [31, -8.4, 2.8, 1.4, 1], [36, -7.9, 2.0, 1.0, 1],
  [41.5, 14.5, 8.5, 2.4, 0],                                                     // the birch in 58's front garden
  [-14.5, 24, 5.5, 2.2, 0],                                                      // a young tree by 56's lane fence
];

export function createPeetriKopli(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the lots are cleared of the map's own trees and planted again as the photos show them
  const inLots = (x, z) => {
    const dx = x - O[0], dz = z - O[1], s = dx * U[0] + dz * U[1], v = dx * N[0] + dz * N[1];
    return (s > -19.5 && s < 46 && v > 4.5 && v < 45) || (s > 2 && s < 40 && v < -4.5 && v > -42);
  };
  world.addClearing({ test: inLots });
  // (the shared grass picture is painted once a page, 50 ms; in Tallinn these lawns are its first use, so it is
  // painted here behind the loading screen, not in a step of the build as the car comes)
  const grass = lawnTex();
  world.addTrees(TREES.filter(([s, v]) => !onPaved(s, v)).map(([s, v, hh, c, t]) => [...L(s, v), hh, c, t]));
  world.addSolids(PILLARS.map(([s, v, w]) => { const [x, z] = L(s, v); return { x, z, yaw: YAW, hx: w / 2 + 0.05, hz: 0.3 }; }));

  function* build() {
    skinHouses(world, group, HOUSES.map((H) => ({ sec: SEC, base: H.base, at: [H.x, H.z], r: H.r, spec: H.spec, walls: H.walls, name: H.name })),
      { label: 'peetri kopli fronts', ppm: 26, far: 8, shadows, faces: (W) => W.len > 1.2 && W.foot < 2 });
    yield;
    const K = streetKit(world, group, { shadows, offRoads: true });
    const F = { at: L };
    const h = (x, z) => world.heightAt(x, z);
    // (the map's roads round the lots, so that no lawn or verge lies on one: the corner of 60's garden on the street
    // that runs off at an angle, the verge across the mouth of the side street by 41; Martin 29 Nov 2026)
    yield* K.roadsAround([L(-25, -45), L(100, -45), L(-25, 45), L(100, 45)], 20);
    yield;
    // ground: the verges and ditches, lawns, drives
    for (let v = 4.3; v < FENCE - 0.05; v += 0.53) { K.ribbon(F, -19.5, 100, v, Math.min(FENCE, v + 0.53), 'verge'); K.ribbon(F, -2, 42, -v, -Math.min(FENCE, v + 0.53), 'verge'); if (jobs.late()) yield; }
    yield;
    for (const [s0, s1, v0, v1] of [[-19.4, 12.4, FENCE + 0.2, 44.5], [12.8, 45.8, FENCE + 0.2, 44.5], [46.2, 96, FENCE + 0.2, 40], [4.8, 40.2, -FENCE - 0.2, -41.5]]) {
      K.ribbon(F, s0, s1, v0, v1, 'lawn');
      if (jobs.late()) yield;
    }
    for (const [s0, s1, v0, v1, kind] of PAVED) K.ribbon(F, s0, s1, v0, v1, kind, true);
    yield;
    // gate pillars: white render, a grey cap; 56's and 58's wide ones with the number and a letter box
    for (const [s, v, w, hh, no] of PILLARS) {
      const [x, z] = L(s, v), y = h(x, z);
      K.p.box(w, hh, 0.5, COL.white, x, y + hh / 2, z, YAW);
      K.p.box(w + 0.06, 0.05, 0.56, COL.cap, x, y + hh + 0.025, z, YAW);
      if (no) {
        const [bx, bz] = L(s - w * 0.18, v - 0.27);
        K.p.box(0.32, 0.4, 0.06, 0x2a2b31, bx, y + 0.95, bz, YAW);
        const [nx, nz] = L(s + w * 0.22, v - 0.255);
        signPlate(group, nx, y + 1.0, nz, YAW + Math.PI, 0.26, 0.16, (g, w2, h2) => { g.fillStyle = '#f1f0ec'; g.fillRect(0, 0, w2, h2); g.fillStyle = '#2a2b31'; g.font = `600 ${h2 * 0.82 | 0}px Arial`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(no, w2 / 2, h2 * 0.54); });
      }
    }
    // fence posts, square black, every 2.5 m
    for (const run of FENCES) for (let i = 0; i < run.length - 1; i++) {
      const a = run[i], b = run[i + 1], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2.5));
      for (let k = 1; k < n; k++) { const [x, z] = L(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); K.p.box(0.07, 1.38, 0.07, COL.post, x, h(x, z) + 0.69, z, YAW); }
    }
    yield;
    // the black upright-bar fences (knock over), and the gate leaves slid open behind them with their brace
    const bars = (P, w, hh, brace) => {
      P.r(0, 0.12, w, 0.17, '#1f2026'); P.r(0, hh - 0.2, w, hh - 0.15, '#1f2026');
      for (let x = 0.03; x < w - 0.02; x += 0.105) P.r(x, 0.04, x + 0.04, hh - 0.02, '#202127');
      if (brace) P.poly([[0.05, 0.15], [0.12, 0.15], [w - 0.05, hh - 0.18], [w - 0.12, hh - 0.18]], '#1f2026');
    };
    for (const run of FENCES) {
      const pts = [];
      for (let i = 0; i < run.length - 1; i++) {
        const a = run[i], b = run[i + 1], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2.5));
        for (let k = i ? 1 : 0; k <= n; k++) pts.push(L(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n));
      }
      breakableFence(world, group, pts, { h: 1.35, label: 'peetri kopli fence', ppm: 96, draw: (P, w, hh) => bars(P, w, hh, false) });
      yield;
    }
    for (const [a, b] of GATES) {
      breakableFence(world, group, [L(...a), L(...b)], { h: 1.35, label: 'peetri kopli gate', ppm: 96, draw: (P, w, hh) => bars(P, w, hh, true) });
      yield;
    }
    // 58: the roof terrace over the garage wing, its glass rail and the white pergola from the upper floor on a post
    const roof58 = 43.62, roof56 = 43.52;
    const terrace = (s0, s1, v0, v1, y, glassFrom, pergola, soffit) => {
      // parapet: a low rim along the open sides, a glass rail along the street side
      for (const [sa, sb, va, vb] of [[s0, s1, v0, v0], [s0, s0, v0, v1], [s0, s1, v1, v1]]) {
        const [x, z] = L((sa + sb) / 2, (va + vb) / 2), len = Math.hypot(sb - sa, vb - va) + 0.25;
        K.p.box(sa === sb ? 0.25 : len, 0.32, sa === sb ? len : 0.25, COL.white, x, y + 0.16, z, YAW);
        K.p.box(sa === sb ? 0.27 : len + 0.02, 0.05, sa === sb ? len + 0.02 : 0.27, 0x2f3138, x, y + 0.345, z, YAW);
      }
      const [gx, gz] = L((glassFrom + s1) / 2, v0 + 0.05);
      K.p.box(s1 - glassFrom, 0.75, 0.025, 0xb9d4dc, gx, y + 0.72, gz, YAW);
      K.p.box(s1 - glassFrom, 0.04, 0.06, 0x9fa2aa, gx, y + 1.1, gz, YAW);
      // the pergola: a white frame, slats under it, on one post at its outer corner
      const [ps0, ps1, pv0, pv1, py] = pergola, [cx, cz] = L((ps0 + ps1) / 2, (pv0 + pv1) / 2);
      K.p.box(ps1 - ps0, 0.22, pv1 - pv0, COL.white, cx, py, cz, YAW);
      for (let v = pv0 + 0.3; v < pv1 - 0.2; v += 0.32) { const [x, z] = L((ps0 + ps1) / 2, v); K.p.box(ps1 - ps0 - 0.2, 0.12, 0.07, soffit, x, py - 0.17, z, YAW); }
      const [qx, qz] = L(ps0 + 0.15, pv0 + 0.15);
      K.p.box(0.16, py - y, 0.16, COL.white, qx, (py + y) / 2, qz, YAW);
    };
    terrace(24.1, 29.9, 18.0, 28.8, roof58, 24.6, [25.2, 29.9, 18.4, 23.2, roof58 + 2.85], 0xf4f3ef);
    terrace(-12.0, -5.2, 18.2, 29.0, roof56, -11.4, [-9.6, -5.2, 18.5, 23.4, roof56 + 2.9], 0xb08a62);
    // 41's pergola: dark timber posts and beams under a glass roof, round two sides of the house
    {
      const top = 42.7, wood = 0x5e4434;
      for (const [s0, s1, v0, v1] of [[28.6, 32.3, -20.0, -30.0], [22.4, 28.6, -26.6, -30.0]]) {
        const [cx, cz] = L((s0 + s1) / 2, (v0 + v1) / 2);
        K.p.box(s1 - s0, 0.04, v1 - v0, 0xbcd3da, cx, top, cz, YAW);
        for (const v of [v0, v1]) { const [x, z] = L((s0 + s1) / 2, v); K.p.box(s1 - s0 + 0.1, 0.2, 0.12, wood, x, top - 0.12, z, YAW); }
        for (let s = s0 + 0.6; s < s1; s += 0.9) { const [x, z] = L(s, (v0 + v1) / 2); K.p.box(0.07, 0.14, Math.abs(v1 - v0), wood, x, top - 0.1, z, YAW); }
      }
      for (const [s, v] of [[32.2, -20.1], [32.2, -25], [32.2, -29.9], [27, -29.9], [22.5, -29.9]]) { const [x, z] = L(s, v), y = h(x, z); K.p.box(0.14, top - y, 0.14, wood, x, (top + y) / 2, z, YAW); }
    }
    // steel flues on the roofs, a satellite dish on 56
    for (const [s, v, y] of [[3.8, 24.5, 46.85], [-1.2, 23.0, 46.75], [36.5, 23.5, 46.85]]) { const [x, z] = L(s, v); K.p.add(new THREE.CylinderGeometry(0.11, 0.11, 1.3, 8), 0xa8abb2, x, y + 0.65, z); K.p.add(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 8), 0x8e9198, x, y + 1.33, z); }
    // wheelie bins at 56's gate and by the lane
    for (const [s, v] of [[-14.2, 9.9], [-3.4, 9.8], [-21.0, 9.6]]) { const [x, z] = L(s, v), y = h(x, z); K.p.box(0.58, 1.0, 0.72, 0x23252b, x, y + 0.5, z, YAW); K.p.box(0.62, 0.06, 0.78, 0x2c2e35, x, y + 1.03, z, YAW); }
    yield;
    // plants: thuja rows on the plot lines, the clipped columns by 56's gate, round box balls by 58's and 56's corner
    for (const [s0, v0, s1, v1, hh] of THUJAS) {
      const n = Math.max(1, Math.round(Math.hypot(s1 - s0, v1 - v0) / 1.35));
      for (let k = 0; k <= n; k++) { const [x, z] = L(s0 + (s1 - s0) * k / n, v0 + (v1 - v0) * k / n); K.thuja(x, z, hh * (0.92 + 0.16 * ((k * 7) % 5) / 5), 0.42, k); }
      if (jobs.late()) yield;
    }
    for (const [s, v, hh] of [[-6.8, 11.6, 2.4], [-2.6, 11.6, 2.7], [21.8, 11.6, 2.1]].filter(([s, v]) => !onPaved(s, v))) { const [x, z] = L(s, v); K.thuja(x, z, hh, 0.38, s); }
    for (const [s, v, r] of [[33.4, 9.6, 0.55], [34.5, 9.7, 0.5], [-18.6, 9.7, 0.6], [-17.4, 9.6, 0.55], [12.0, 11.6, 0.45]].filter(([s, v]) => !onPaved(s, v))) {
      const [x, z] = L(s, v);
      K.leafy.bush(x, h(x, z) - 0.05, z, r * 2.2, r * 1.6, s, [0.82, 0.95, 0.8]);
    }
    yield 'frame';
    jobs.upload(grass);
    yield;
    yield* K.finishSteps();
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![L(-20, 0), L(96, 0), L(15, 45), L(15, -42)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'peetri kopli');
    },
  };
}
