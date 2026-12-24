// Pärnu, Riia mnt's north-west end from the Tammsaare corner to Maxima XXX, batch 4 (Martin, 8 Dec 2026, kaardista "some
// facades on riia (all the stores and malls and buildings), papiniidu (mai kino etc)"), from his Street View shots (May and
// Sept 2023, July 2026) and the Land Board's oblique air photos of 2024 (measured, never pasted):
//   - Maxima XXX (Riia mnt 131): the black glass corner to Riia mnt with its white lettering and the three flags, the
//     khaki ribbed hall along the road with IKEA's logo and the red board, the car park front with MAXIMA, XXX and 8-22;
//   - the Alevi cemetery along the road: the white gate of three pointed arches under its bell turret and spire, the grey
//     board fence between white plastered pillars (OpenStreetMap's fence line), both gates left open;
//   - the pale green board house with the pub across from the gate (Riia mnt 129a);
//   - the sports hall (Riia mnt 129): dark grey panels, the glass ground floor, the long window band, its glass corner;
//   - the rescue centre's training tower (graphite, orange edges, the climbing wall) and the yellow board house by it;
//   - the long red brick barracks across the Tammsaare corner, white trimmed windows and stepped gables.
// Walls are painted through skinHouses (10 to 12 px a metre), the gate, the fence and the flags are plain coloured shapes
// in one mesh, when the car comes within 420 m. No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 520, base: 584, base: 587, base: 582, base: 470, base: 547)
const GLASS = '#55657a';

export function riiaNwWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 14) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '9_6', 4960, 3040, [
    e(520, 5122, 3224, 0xa8a493, 0x8a8c8f, 90),        // Maxima XXX
  ]);
  addHouseColours(walls, '8_5', 4320, 2400, [
    e(584, 4960, 3023, 0xb4c4a2, 0x5a3a34, 12),        // the pub's board house
    e(587, 4858, 3013, 0x4a4e55, 0x7a7c80, 70),        // the sports hall
    e(582, 4821, 2913, 0x3b3e43, 0x3b3e43, 5),         // the training tower
    e(470, 4798, 2898, 0xcfc27a, 0xa4473c, 14),        // the yellow board house
    e(547, 4733, 2847, 0xa45a44, 0x5d5f62, 30),        // the red brick barracks
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
function row(P, W, y0, y1, pitch, win, w = 1.0, edge = 0.9) {
  const len = W.len, m = n(len - 2 * edge, pitch);
  if (len < 2.4) return;
  for (let k = 0; k < m; k++) {
    const x = edge + ((k + 0.5) * (len - 2 * edge)) / m;
    if (W.topAt(x) < y1 + 0.35) continue;
    P.win(x - w / 2, y0, x + w / 2, y1, win);
  }
}
const ribs = (P, x0, x1, y0, y1, base, line, pitch = 0.5) => { P.r(x0, y0, x1, y1, base); for (let x = x0 + 0.2; x < x1; x += pitch) P.r(x, y0, x + 0.05, y1, line); };

// Maxima XXX: which part a wall is by where it stands and how high it is
const NE = (W) => W.nx > 0.5 && W.nz < -0.5, NW = (W) => W.nx < -0.5 && W.nz < -0.5;
const WORDS = ['PÄRNU', 'TERE', 'SUVI', 'RAND', 'MERI', 'KOHV', 'JAZZ', 'LINN', 'PÄIKE', 'TUUL', 'HEA', 'KOOS'];
function blackGlass(P, W, x0 = 0, x1 = W.len) {
  const len = x1, top = Math.min(P.y1, W.peak);
  P.r(x0, P.y0, len, top, '#1d2024');
  for (let x = x0 + 0.15; x < len - 0.2; x += 1.6) P.grad(x + 0.08, 0.3, x + 1.52, top - 0.5, '#4a5560', '#2a3038');
  for (let x = x0 + 0.15; x < len; x += 1.6) P.r(x, P.y0, x + 0.09, top, '#15171a');
  for (let y = 3.4; y < top - 0.5; y += 3.0) P.r(x0, y, len, y + 0.08, '#15171a');
  // the white lettering over the glass, big and small words packed in rows
  let k = Math.round(W.mid[0] * 7) % WORDS.length;
  for (let y = 1.0; y < top - 1.2; y += 0.95) {
    for (let x = x0 + 0.4; x < len - 1.0; ) {
      const w = WORDS[k++ % WORDS.length], s = 0.35 + ((k * 37) % 5) * 0.12;
      P.text(w, x, y, s, '#e9ecef', '900 %px Arial, sans-serif', 'left');
      x += w.length * s * 0.72 + 0.35;
    }
  }
  P.r(x0, top - 0.45, len, top, '#15171a');
}
function maxima(P, W) {
  const len = W.len, top = Math.min(P.y1, W.peak);
  if (W.foot > 1.6) { P.r(0, P.y0, len, P.y1, '#a8a493'); return; }
  // the black glass block is the 10 m high part at the north corner: where the wall stands that high (one LOD plane
  // runs on along the lower hall, so it is found along the wall, not by the wall's peak)
  // (by the LOD's tops: the block stands ~2 m over the hall, whatever the ground's height under the plane)
  let g0 = -1, g1 = -1;
  if (NE(W) || NW(W)) {
    const t = Array.from({ length: 120 }, (_, k) => W.topAt((k + 0.5) * len / 120)), hi = Math.max(...t);
    const lo = [...t].sort((p, q) => p - q)[Math.floor(t.length / 2)];
    if (hi - lo > 1.5) t.forEach((v, k) => { if (v > hi - 0.8) { const x = (k + 0.5) * len / 120; if (g0 < 0) g0 = x; g1 = x; } });
    else if (hi > 6.6) { g0 = 0; g1 = len; }                          // (the hall stands ~5.5 m over the game ground, the block ~7.5)
  }
  const glass = g1 - g0 > 8 ? [Math.max(0, g0 - len / 240), Math.min(len, g1 + len / 240)] : null;
  if (glass && glass[1] - glass[0] > len - 3) { blackGlass(P, W); return; }
  if (glass) { maximaLow(P, W, glass); blackGlass(P, W, glass[0], glass[1]); return; }
  maximaLow(P, W, null);
}
function maximaLow(P, W, glass) {
  const len = W.len, top = glass ? Math.min(P.y1, W.topAt(glass[0] < 1 ? len - 1 : 1)) : Math.min(P.y1, W.peak);
  // (the free stretch beside the glass block, o..e, carries the signs)
  const o = glass && glass[0] < 1 ? glass[1] : 0, e = glass && glass[1] > len - 1 ? glass[0] : len, n = e - o;
  if (NE(W) && len > 40) {                                              // the khaki hall along Riia mnt: IKEA's logo, the red board
    ribs(P, 0, len, P.y0, top, '#aaa58f', '#97927c', 0.6);
    P.r(0, P.y0, len, 0.4, '#77746a');
    P.r(0, top - 0.4, len, top, '#8f8b77');
    const x = e - 12;
    P.r(x - 2.6, top - 3.6, x + 2.6, top - 1.2, '#0058a3');
    P.poly([[x - 2.25, top - 2.4], [x, top - 1.45], [x + 2.25, top - 2.4], [x, top - 3.35]], '#ffdb00');
    P.text('IKEA', x, top - 2.4, 0.85, '#0058a3', '900 %px Arial Black, Arial, sans-serif');
    P.r(x - 9.5, 1.6, x - 4.5, 3.2, '#c8302a');
    P.text('Hesburger', x - 7, 2.4, 0.55, '#ffffff', '800 %px Arial, sans-serif');
    P.r(x - 14, 0, x - 11.5, 2.4, '#4a4f56');
    return;
  }
  if (NW(W) && len > 40) {                                              // the car park front
    P.r(0, P.y0, len, top, '#9aa1aa');
    for (let y = 1.0; y < top; y += 1.0) P.r(0, y, len, y + 0.03, '#8b929b');
    P.r(0, P.y0, len, 0.35, '#6f747a');
    P.r(o + 4, 0, o + 16, 4.6, '#3b4046'); P.grad(o + 4.15, 0.1, o + 15.85, 4.45, '#8ea2b2', '#4d606e');
    for (let x = o + 4.15; x < o + 15.85; x += 1.5) P.r(x, 0.1, x + 0.07, 4.45, '#3b4046');
    P.r(o + 3.6, 4.6, o + 16.4, 5.2, '#c8352f');
    P.text('MAXIMA', o + n * 0.45, top - 1.8, 1.6, '#3b5cb8', '900 %px Arial Black, Arial, sans-serif');
    P.text('XXX', o + n * 0.68, top - 1.8, 1.3, '#d62b2b', '900 %px Arial Black, Arial, sans-serif');
    P.r(o + n * 0.84, top - 2.6, o + n * 0.95, top - 1.0, '#e9802c'); P.text('8-22', o + n * 0.895, top - 1.8, 0.9, '#ffffff', '900 %px Arial, sans-serif');
    return;
  }
  ribs(P, 0, len, P.y0, top, '#a8aab0', '#979aa1', 0.6);
  P.r(0, P.y0, len, 0.35, '#6f747a');
  if (len > 20) for (let x = 6; x < len - 6; x += 18) P.r(x, 0, x + 3.6, 3.8, '#8b9096');     // loading doors
}

// the pub's board house: pale green boards, white trim, its windows
function pub(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [180, 198, 160], 0.15);
  P.weather(0, P.y0, len, P.y1, 0.15, 584);
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.5, '#8d8c84');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.5, x + 0.1, top, '#f1efe8');
  const win = { frame: '#f2f0ea', glass: GLASS, T: true, sill: 0.07, surround: 0.1, sc: '#f1efe8' };
  row(P, W, 0.95, 2.35, 2.2, win, 0.95);
  const best = Math.max(...Array.from({ length: 20 }, (_, k) => W.topAt((k + 0.5) * len / 20)));
  if (best > top + 2.4) P.win(len / 2 - 0.45, top + 0.5, len / 2 + 0.45, top + 1.6, win);
}

// the sports hall: dark grey panels, the glass ground floor and window band on the road side, glass up its corner
function hall(P, W) {
  const len = W.len, top = Math.min(P.y1, W.peak);
  P.r(0, P.y0, len, P.y1, '#4a4e55');
  for (let y = 1.2; y < top; y += 1.2) P.r(0, y, len, y + 0.03, '#40444a');
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.3, '#33363a');
  const road = W.nx > 0.5 && W.nz < -0.6;
  if (road && len > 15) {
    P.r(0.5, 0.3, len - 0.5, 3.6, '#2c3036'); P.grad(0.6, 0.4, len - 0.6, 3.5, '#8ea2b2', '#4d606e');
    for (let x = 0.6; x < len - 0.6; x += 1.8) P.r(x, 0.4, x + 0.07, 3.5, '#2c3036');
    if (top > 8) { P.r(3, 5.4, len * 0.7, 6.6, '#2c3036'); P.grad(3.1, 5.5, len * 0.7 - 0.1, 6.5, '#7f93a3', '#4c5d6a'); }
    if (top > 12) { P.r(len - 6, 0.3, len - 0.5, top - 0.6, '#2c3036'); P.grad(len - 5.9, 0.4, len - 0.6, top - 0.7, '#8ea2b2', '#4d606e'); for (let y = 3.5; y < top; y += 3.5) P.r(len - 6, y, len - 0.5, y + 0.1, '#2c3036'); }
    return;
  }
  if (len > 10) for (let x = 3; x < len - 3; x += 7) P.r(x, 0.3, x + 1.6, 2.4, '#33363a');
}

// the training tower: graphite panels, orange on its edges, windows a floor, the climbing wall on its road side
function tower(P, W) {
  const len = W.len, top = P.y1;
  P.r(0, P.y0, len, top, '#3b3e43');
  P.r(0, P.y0, 0.35, top, '#e0703a'); P.r(len - 0.35, P.y0, len, top, '#e0703a');
  if (W.foot > 1.6) return;
  for (let y = 3.0; y < top - 1; y += 3.0) for (const x of [len * 0.3, len * 0.7]) P.r(x - 0.5, y, x + 0.5, y + 1.3, '#1f2226');
  if (W.nx > 0.5) {
    P.r(len * 0.12, 0.2, len * 0.88, top - 2.5, '#6b7178');
    for (let k = 0; k < 60; k++) P.arc(len * 0.15 + ((k * 0.37) % 1) * len * 0.7, 0.5 + ((k * 0.61) % 1) * (top - 3.5), 0.12, ['#e0703a', '#f2d23a', '#3d8f55', '#2c6db5'][k % 4]);
  }
}

// the yellow board house by the tower: yellow boards, white trim and windows
function yellow(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [214, 200, 126], 0.15);
  P.weather(0, P.y0, len, P.y1, 0.15, 470);
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.5, '#8d8a80');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.5, x + 0.1, top, '#f3f1ea');
  const win = { frame: '#f2f0ea', glass: GLASS, T: true, sill: 0.07, surround: 0.12, sc: '#f3f1ea' };
  row(P, W, 0.95, 2.4, 2.4, win, 1.0);
  if (W.nx > 0.5 && W.nz < -0.5 && len > 12) P.door(len * 0.4, len * 0.4 + 1.0, 2.2, '#9c4a3a', { frame: '#f3f1ea', panels: 3, light: 0.35 });
}

// the red brick barracks: brick, white trimmed arched windows, the stepped gables on its ends
function barracks(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.brick(0, P.y0, len, P.y1, [162, 80, 58], 547);
  P.weather(0, P.y0, len, P.y1, 0.3, 547);
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.55, '#8a6f62');
  P.r(0, top - 0.45, len, top - 0.25, '#e9e4da');
  const win = { frame: '#efece4', glass: '#4f5b68', bars: 1, sill: 0.06, surround: 0.14, sc: '#e9e4da', hood: 0.12 };
  row(P, W, 0.95, 2.6, 2.6, win, 1.0);
  const best = Math.max(...Array.from({ length: 20 }, (_, k) => W.topAt((k + 0.5) * len / 20)));
  if (best > top + 1.6 && len < 14) {                                    // a stepped gable: white bands and a round window
    for (let k = 1; k <= 3; k++) P.r(len / 2 - (4 - k) * 1.2, top + (k - 1) * 0.9, len / 2 + (4 - k) * 1.2, top + (k - 1) * 0.9 + 0.12, '#e9e4da');
    P.arc(len / 2, top + 1.4, 0.4, '#e9e4da'); P.arc(len / 2, top + 1.4, 0.3, '#4f5b68');
  }
}

// ------------------------------------------------------------------------------------------------ the cemetery and the flags
// OpenStreetMap's fence along Riia mnt (way 665894931), the gates at its nodes 6233515920 and 6233515914
const FENCE = [[4891.0, 2913.7], [4987.2, 2987.2], [5062.4, 3044.7], [5082.8, 3060.3], [5079.0, 3064.8], [5113.9, 3097.1], [5133.1, 3114.9], [5145.5, 3126.3], [5187.7, 3165.3], [5239.7, 3213.3]];
const GATE = [4987.2, 2987.2], GATE2 = [5113.9, 3097.1];
const WHITE = 0xe9e7e1, BOARD = 0x8f8a80, ROOF = 0x4a4d52;

function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z), solids = [];
  // the fence: white pillars about every 5.5 m, grey boards between, left open at the two gates
  for (let k = 0; k + 1 < FENCE.length; k++) {
    const a = FENCE[k], b = FENCE[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L, yaw = Math.atan2(-uz, ux);
    const m = Math.max(1, Math.round(L / 5.5));
    for (let j = 0; j <= m; j++) {
      const p = [a[0] + ux * L * j / m, a[1] + uz * L * j / m];
      if (Math.hypot(p[0] - GATE[0], p[1] - GATE[1]) < 6.5 || Math.hypot(p[0] - GATE2[0], p[1] - GATE2[1]) < 2.2) continue;
      if (j < m || k === FENCE.length - 2) { const g = h(p[0], p[1]); K.box(p[0], p[1], g - 0.3, g + 2.0, 0.55, 0.55, yaw, WHITE); K.box(p[0], p[1], g + 2.0, g + 2.14, 0.68, 0.68, yaw, 0xd6d3cc); }
      if (j === m) continue;
      const q = [a[0] + ux * L * (j + 0.5) / m, a[1] + uz * L * (j + 0.5) / m], w = L / m - 0.55;
      if (Math.hypot(q[0] - GATE[0], q[1] - GATE[1]) < 6.5 || Math.hypot(q[0] - GATE2[0], q[1] - GATE2[1]) < 2.6) continue;
      const g = h(q[0], q[1]);
      K.box(q[0], q[1], g + 0.15, g + 1.75, w, 0.06, yaw, BOARD);
      K.box(q[0], q[1], g + 1.6, g + 1.7, w, 0.12, yaw, 0x77736a);
      solids.push({ x: q[0], z: q[1], yaw, hx: w / 2 + 0.3, hz: 0.2 });
    }
    if (k % 3 === 2) yield;
  }
  // the gate: three pointed arches, white, under steep dark roofs, the bell turret and its spire over the middle one
  {
    const ux = 0.794, uz = 0.607, nx = -uz, nz = ux, yaw = Math.atan2(-uz, ux), g = h(...GATE);
    const at = (s, o) => [GATE[0] + ux * s + nx * o, GATE[1] + uz * s + nz * o];
    const part = (s, w, hgt, rise) => {
      const c = at(s, 0);
      K.box(c[0], c[1], g - 0.3, g + hgt, w, 1.5, yaw, WHITE);
      const q = [at(s - w / 2, -0.75), at(s + w / 2, -0.75), at(s + w / 2, 0.75), at(s - w / 2, 0.75)];
      K.gable([q[0], q[3], q[2], q[1]], g + hgt, rise, 0.12, ROOF, WHITE);
      for (const o of [-0.77, 0.77]) {                                  // the pointed opening on both faces
        const ow = w * 0.48, oh = hgt * 0.62;
        K.wall(at(s - ow / 2, o), at(s + ow / 2, o), g, g + oh, 0x2a2c2f);
        const l = at(s - ow / 2, o), r = at(s + ow / 2, o), c = at(s, o);
        K.tri([l[0], g + oh, l[1]], [r[0], g + oh, r[1]], [c[0], g + oh + ow * 0.6, c[1]], 0x2a2c2f);
      }
      for (const e of [-w / 2, w / 2]) { const p = at(s + e, -0.75); K.post(p[0], p[1], g + hgt - 0.2, g + hgt + 1.3, 0.18, WHITE, 4, 0.02); const r = at(s + e, 0.75); K.post(r[0], r[1], g + hgt - 0.2, g + hgt + 1.3, 0.18, WHITE, 4, 0.02); }
    };
    part(0, 5.0, 5.2, 2.2);
    part(-4.3, 2.6, 3.6, 1.6);
    part(4.3, 2.6, 3.6, 1.6);
    const c = at(0, 0);
    K.box(c[0], c[1], g + 5.2, g + 9.6, 1.9, 1.9, yaw, WHITE);
    for (const o of [-0.97, 0.97]) K.wall(at(-0.4, o), at(0.4, o), g + 7.6, g + 8.9, 0x2a2c2f);
    K.post(c[0], c[1], g + 9.6, g + 13.4, 1.3, ROOF, 4, 0.03);
    K.bar([c[0], g + 13.3, c[1]], [c[0], g + 14.5, c[1]], 0.08, 0x3a3c3f);
    const cl = at(-0.35, 0), cr = at(0.35, 0);
    K.bar([cl[0], g + 14.1, cl[1]], [cr[0], g + 14.1, cr[1]], 0.08, 0x3a3c3f);
    for (const s of [-6.0, 6.0]) { const p = at(s, 0); solids.push({ x: p[0], z: p[1], yaw, hx: 1.4, hz: 0.8 }); }
    for (const s of [-2.6, 2.6]) { const p = at(s, 0); solids.push({ x: p[0], z: p[1], yaw, hx: 0.3, hz: 0.8 }); }
  }
  yield;
  // Maxima XXX's three flags on the Riia mnt side of its glass corner
  {
    const ux = -0.69, uz = -0.73, nx = 0.73, nz = -0.69;                     // along the face to its north corner; out to the road
    const base = [5112.0, 3162.1];
    [0xe9d64a, 0xc8352f, 0x2c5db5].forEach((col, i) => {
      const p = [base[0] + ux * i * 2.2 + nx * 6.5, base[1] + uz * i * 2.2 + nz * 6.5], g = h(p[0], p[1]);
      K.post(p[0], p[1], g, g + 9.0, 0.06, 0xd8d9db);
      K.wall([p[0] + 0.05 * ux, p[1] + 0.05 * uz], [p[0] + ux * 0.05 + nx * 1.4, p[1] + uz * 0.05 + nz * 1.4], g + 6.0, g + 8.8, col);
    });
  }
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 700; group.add(mesh); }
  yield* world.addSolidsSteps(solids);
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
const SITES = [
  { name: 'maxima xxx', ppm: 10, at: [5110, 3180], need: [[5122, 3224], [5045, 3217]], fronts: [
    F('maxima xxx', '9_6', 520, 5122, 3224, 100, maxima),
  ] },
  { name: 'alevi cemetery', ppm: 12, at: [4960, 3010], need: [[4987, 2987], [5114, 3097], [4891, 2914]], build: parts, fronts: [
    F('riia pub house', '8_5', 584, 4960, 3023, 14, pub),
    F('riia sports hall', '8_5', 587, 4858, 3013, 70, hall),
  ] },
  { name: 'riia tammsaare corner', ppm: 12, at: [4790, 2890], need: [[4821, 2913], [4733, 2847]], fronts: [
    F('rescue tower', '8_5', 582, 4821, 2913, 5, tower),
    F('riia yellow house', '8_5', 470, 4798, 2898, 14, yellow),
    F('riia barracks', '8_5', 547, 4733, 2847, 32, barracks),
  ] },
];

export function createRiiaNw(scene, world, { shadows = true } = {}) {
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
