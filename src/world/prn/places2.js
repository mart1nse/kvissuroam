// Ten more of Pärnu's places (Martin, 5 Dec 2026: "find 10 more places"), from the Land Board's oblique air photos of
// 2023 and 2024 (measured, never pasted):
//   - the Estonia spa hotels on Tammsaare: the white hotel with its arcade and dark top floor, and across the road the
//     spa and conference house, pale grey with teal glass bands under a dark mansard;
//   - Estonia Ravispaa: the long white slab with its balcony bands, the tall block at its west end, the glass entrance;
//   - Rannastaadion: the long stand, white behind, rows of seats and its dark roof edge towards the field;
//   - Pärnu Muuseum: white, three floors of even windows;
//   - the market hall: dark grey, a glass band and shop doors all round, TURG over the doors;
//   - the Koidula museum: the small ochre and brown board houses with white frames and red roofs;
//   - Hotell Strand: white, a dark window band behind white balcony rails on every floor;
//   - Uue Kunsti Muuseum: white with pilasters and tall windows;
//   - Sanatoorium Tervis: pale walls with dark ribbon windows;
//   - Vallikääru song bowl: the round stage disk with its star, the concrete steps round it in three blocks, and the
//     white wedge of the memorial (there is no map block for these, so they are parts).
// Fronts are painted a wall at a time through skinHouses (big blocks at 10 to 12 px a metre), each place when the car
// comes within 420 m. Window counts and door places are fitted to each wall (guessed).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

const GLASS = '#55657a', DGLASS = '#3d4a58', WHITE = '#f1f1ee';

// a grid of colour entries over a big block, so no part keeps the survey's colour
function grid(base, [xa, xb], [za, zb], wall, roof, step = 18, plain = true) {
  const out = [];
  for (let x = xa; x <= xb + 0.1; x += step) for (let z = za; z <= zb + 0.1; z += step) out.push({ base, x, z, wall, roof, reach: step + 6, plain });
  return out;
}

export function places2Walls(walls) {
  addHouseColours(walls, '5_5', 2400, 2400, [
    ...grid(231, [2970, 3015], [2830, 2900], 0xf1f1ee, 0x6f747b),
    ...grid(220, [2950, 2960], [2865, 2875], 0xf1f1ee, 0x6f747b, 10),
    ...grid(204, [2755, 2850], [2735, 2810], 0xf0f0ec, 0x8d9097),
    ...grid(188, [2718, 2750], [2713, 2758], 0xf0f0ec, 0x8d9097, 15),
    ...grid(217, [2788, 2818], [2695, 2735], 0xe9ebec, 0x8d9097, 15),
    ...grid(239, [2812, 2836], [2715, 2750], 0xe9ebec, 0x8d9097, 15),
  ]);
  addHouseColours(walls, '6_5', 3040, 2400, [
    ...grid(287, [3045, 3115], [2885, 2938], 0xcfd3d2, 0x5b6067),
    ...grid(461, [3482, 3556], [2378, 2448], 0x5a5f66, 0x4b4f55),
  ]);
  addHouseColours(walls, '6_6', 3040, 3040, [...grid(181, [3062, 3184], [3225, 3290], 0xf2f2ef, 0x50555c, 20)]);
  addHouseColours(walls, '5_4', 2400, 1760, [
    ...grid(285, [2885, 2928], [1868, 1885], 0xf0efea, 0x8d9097, 14),
    ...grid(428, [3030, 3047], [2155, 2166], 0xf3f2ee, 0x55595f, 10),
  ]);
  addHouseColours(walls, '4_3', 1760, 1120, [
    ...grid(436, [2026, 2045], [1429, 1440], 0xd6aa5c, 0xa64a3a, 10),
    ...grid(475, [2085, 2097], [1421, 1432], 0xd6aa5c, 0xa64a3a, 10),
    ...grid(445, [2092, 2103], [1406, 1470], 0x7a5440, 0xa64a3a, 12),
    ...grid(457, [2055, 2112], [1430, 1467], 0x7a5440, 0xa64a3a, 14),
  ]);
  addHouseColours(walls, '7_6', 3680, 3040, [...grid(229, [4130, 4222], [3327, 3434], 0xf3f3f1, 0x6f747b)]);
  addHouseColours(walls, '4_4', 1760, 1760, [
    ...grid(151, [2140, 2270], [2308, 2392], 0xe8e9e7, 0x5d6168, 20),
    ...grid(177, [2138, 2198], [2268, 2335], 0xe8e9e7, 0x5d6168, 18),
    ...grid(178, [2172, 2278], [2256, 2320], 0xe8e9e7, 0x5d6168, 18),
    ...grid(179, [2212, 2278], [2268, 2312], 0xe8e9e7, 0x5d6168, 18),
    ...grid(192, [2236, 2250], [2287, 2302], 0xe8e9e7, 0x5d6168, 10),
    ...grid(195, [2256, 2268], [2274, 2285], 0xe8e9e7, 0x5d6168, 10),
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const cols = (len, pitch, f) => { for (let k = 0, m = n(len, pitch); k < m; k++) f(((k + 0.5) * len) / m, k, m); };
function edges(P, W, top, trim, plinth = '#8d8b87') { P.r(0, top - 0.35, W.len, top, trim); P.r(0, P.y0, W.len, 0.4, plinth); }
const topOf = (P, W) => Math.min(P.y1, W.eaves);
const big = (W) => W.len > 4;

function estonia(P, W) {                            // the white hotel: arcade below, dark top floor
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, WHITE);
  P.weather(0, P.y0, len, P.y1, 0.08, 231);
  if (!big(W)) return edges(P, W, top, '#e6e6e3');
  const roofY = top > 12 ? top - 3.0 : top;
  for (let y = 4.2; y + 1.6 < roofY - 0.4; y += 3.0) cols(len, 2.8, (x) => P.win(x - 0.7, y, x + 0.7, y + 1.6, { frame: '#e8e8e5', glass: GLASS, bars: 1, sill: 0.06 }));
  if (W.foot < 2) cols(len, 3.6, (x, k) => (k % 5 === 2 ? P.door(x - 1.0, x + 1.0, 2.8, '#3f4a55', { frame: '#e8e8e5', panels: 2, light: 2.2 }) : P.win(x - 1.4, 0.5, x + 1.4, 3.3, { frame: '#e8e8e5', glass: DGLASS, T: true, bars: 1, sill: 0, fw: 0.1 })));
  if (roofY < top) { P.r(0, roofY, len, top, '#6f747b'); cols(len, 2.8, (x) => P.win(x - 0.55, roofY + 0.6, x + 0.55, roofY + 2.0, { frame: '#e8e8e5', glass: GLASS })); }
  edges(P, W, roofY, '#e6e6e3');
}
function estoniaSpa(P, W) {                         // the spa and conference house: grey, teal glass bands, dark mansard
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#cfd3d2');
  if (!big(W)) return edges(P, W, top, '#e0e3e2');
  const roofY = top > 12 ? top - 3.2 : top;
  for (let y = 3.8; y + 1.7 < roofY - 0.3; y += 3.1) { P.r(0, y, len, y + 1.7, '#5f8a8c'); for (let x = 0.75; x < len; x += 1.5) P.r(x, y, x + 0.06, y + 1.7, '#c9d2d2'); }
  if (W.foot < 2) { P.r(0, 0.4, len, 3.2, '#4d5f6a'); for (let x = 0; x < len; x += 1.8) P.r(x, 0.4, x + 0.07, 3.2, '#c9d2d2'); }
  if (roofY < top) { P.r(0, roofY, len, top, '#5b6067'); cols(len, 2.6, (x) => P.win(x - 0.5, roofY + 0.7, x + 0.5, roofY + 2.1, { frame: '#e0e3e2', glass: GLASS })); }
  edges(P, W, roofY, '#e0e3e2');
}
function ravispaa(P, W) {                           // the long white slab with balcony bands; the tall block plain windows
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#f0f0ec');
  P.weather(0, P.y0, len, P.y1, 0.08, 204);
  if (!big(W)) return edges(P, W, top, '#e4e4e0');
  const long = len > 25 && (Math.abs(W.nz) > 0.5 || Math.abs(W.nx) > 0.5) && top < 22;
  if (top > 22) for (let y = 3.8; y + 1.5 < top - 0.6; y += 2.9) cols(len, 2.7, (x) => P.win(x - 0.75, y, x + 0.75, y + 1.5, { frame: '#e4e4e0', glass: GLASS, bars: 1, sill: 0.05 }));
  else if (long) for (let y = 3.6; y + 1.6 < top - 0.4; y += 3.0) {
    P.r(0, y, len, y + 1.6, '#4a5866');
    P.r(0, y - 0.1, len, y + 0.9, '#f4f4f1');
    for (let x = 0; x < len; x += 3.3) P.r(x, y - 0.1, x + 0.12, y + 1.7, '#d8d8d4');
  } else for (let y = 3.8; y + 1.5 < top - 0.6; y += 3.0) cols(len, 2.8, (x) => P.win(x - 0.7, y, x + 0.7, y + 1.5, { frame: '#e4e4e0', glass: GLASS, bars: 1 }));
  if (W.foot < 2) {
    if (top < 15 && len > 12 && W.nz > 0.4) { P.r(len * 0.3, 0.4, len * 0.7, Math.min(top - 1, 6.5), '#5b7287'); for (let x = len * 0.3; x < len * 0.7; x += 1.5) P.r(x, 0.4, x + 0.06, Math.min(top - 1, 6.5), '#cdd4d8'); }
    else cols(len, 3.0, (x) => P.win(x - 1.0, 0.6, x + 1.0, 2.8, { frame: '#e4e4e0', glass: DGLASS, T: false, bars: 1, sill: 0 }));
  }
  edges(P, W, top, '#e4e4e0');
}
function stand(P, W) {                              // Rannastaadion: seats towards the field, white behind
  const len = W.len, top = topOf(P, W);
  if (W.nz < -0.7 && len > 30) {
    P.r(0, P.y0, len, P.y1, '#c9ccce');
    P.r(0, top - 1.6, len, top, '#50555c');
    for (let y = 2.6, k = 0; y < top - 2.2; y += 0.42, k++) P.r(0, y, len, y + 0.24, k % 2 ? '#7f9bb1' : '#8aa7bd');
    for (let x = 6; x < len - 3; x += 18) P.r(x, 2.6, x + 1.3, top - 2.2, '#b9bdc0');
    P.r(0, 1.1, len, 2.6, '#e8e9e8');
    for (let x = 3; x < len; x += 9) P.r(x - 0.06, 2.6, x + 0.06, top - 1.6, '#7a7f85');
  } else {
    P.r(0, P.y0, len, P.y1, '#f2f2ef');
    if (big(W)) { cols(len, 6, (x, k) => (k % 3 === 1 ? P.door(x - 0.9, x + 0.9, 2.4, '#5d6670', { frame: '#dcdcd8', panels: 2 }) : P.win(x - 1.2, 0.9, x + 1.2, 2.3, { frame: '#dcdcd8', glass: GLASS, bars: 1 }))); if (top > 8) cols(len, 4.5, (x) => P.r(x - 1.5, top - 4.2, x + 1.5, top - 2.8, DGLASS)); }
    P.r(0, top - 1.0, len, top, '#50555c');
  }
  P.r(0, P.y0, len, 0.4, '#8d8b87');
}
function muuseum(P, W) {                            // Pärnu Muuseum: white, three floors of even windows
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#f0efea');
  if (big(W)) {
    for (let y = 1.0; y + 1.7 < top - 0.6; y += 3.3) cols(len, 2.6, (x) => P.win(x - 0.65, y, x + 0.65, y + 1.75, { frame: '#e2e1dc', glass: GLASS, T: true, bars: 1, sill: 0.08 }));
    if (len > 30 && W.nz > 0.5) P.door(len * 0.5 - 1.2, len * 0.5 + 1.2, 2.9, '#40464d', { frame: '#e2e1dc', panels: 2, light: 2.4 });
  }
  edges(P, W, top, '#e2e1dc');
}
function turg(P, W) {                               // the market hall: dark grey, glass band, shop doors, TURG
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#5a5f66');
  if (big(W) && W.foot < 2) {
    P.r(0, 3.3, len, Math.min(top - 0.5, 5.2), '#7c94a6'); for (let x = 0; x < len; x += 1.6) P.r(x, 3.3, x + 0.06, Math.min(top - 0.5, 5.2), '#c2c8cd');
    cols(len, 4.2, (x, k) => (k % 3 === 0 ? P.door(x - 1.2, x + 1.2, 2.7, '#3c4b55', { frame: '#cfd3d6', panels: 2, light: 2.2 }) : P.win(x - 1.5, 0.6, x + 1.5, 2.8, { frame: '#cfd3d6', glass: '#4e6475', T: false, bars: 1, sill: 0 })));
    if (len > 40) P.text('TURG', len * 0.5, Math.min(top - 0.7, 6.4), 1.0, '#f2efe6', '700 %px Arial, sans-serif');
  }
  edges(P, W, top, '#6c7178', '#44484e');
}
function koidula(P, W) {                            // small board houses: ochre or brown, white frames
  const len = W.len, top = topOf(P, W), brown = W.mid[0] > 2050 && !(W.mid[0] > 2080 && W.mid[0] < 2100 && W.mid[1] < 1436);
  P.boards(0, P.y0, len, P.y1, brown ? [122, 84, 64] : [214, 170, 92], 0.14, true);
  P.r(0, P.y0, len, 0.6, '#9a9690');
  P.r(0, 0, 0.16, top, '#f4f1e8'); P.r(len - 0.16, 0, len, top, '#f4f1e8');
  if (len > 2.5 && top > 2.5) cols(len, 2.6, (x) => P.win(x - 0.5, 0.95, x + 0.5, Math.min(top - 0.5, 2.5), { frame: '#f4f1e8', glass: GLASS, T: true, bars: 1, rails: 1, surround: 0.1, sc: '#f4f1e8', sill: 0.07 }));
  if (top > 5.2) cols(len, 2.6, (x) => P.win(x - 0.45, 3.6, x + 0.45, Math.min(top - 0.4, 5.0), { frame: '#f4f1e8', glass: GLASS, bars: 1 }));
  P.r(0, top - 0.25, len, top, '#f4f1e8');
}
function balconies(P, W, seed) {                    // Hotell Strand: dark window band behind white rails, every floor
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#f3f3f1');
  P.weather(0, P.y0, len, P.y1, 0.07, seed);
  if (!big(W)) return edges(P, W, top, '#e6e6e3');
  if (len > 14) for (let y = 3.6; y + 1.6 < top - 0.4; y += 3.0) {
    P.r(0, y, len, y + 1.7, '#46576a');
    P.r(0, y - 0.15, len, y + 0.95, '#f6f6f4');
    for (let x = 0; x < len; x += 3.6) P.r(x, y - 0.15, x + 0.2, y + 1.7, '#e1e1de');
  } else for (let y = 3.6; y + 1.6 < top - 0.4; y += 3.0) P.r(0.3, y, len - 0.3, y + 1.6, '#4c5d70');
  if (W.foot < 2) { P.r(0, 0.5, len, 3.0, '#56697c'); for (let x = 0; x < len; x += 1.8) P.r(x, 0.5, x + 0.07, 3.0, '#d3d8dc'); }
  edges(P, W, top, '#e6e6e3');
}
function ukm(P, W) {                                // Uue Kunsti Muuseum: white, pilasters, tall windows
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#f3f2ee');
  P.r(0, P.y0, len, 1.0, '#c9c6bd');
  if (big(W)) {
    const m = n(len, 3.4);
    for (let k = 0; k <= m; k++) { const x = (k * len) / m; P.r(x - 0.3, 1.0, x + 0.3, top - 1.0, '#e4e2dc'); }
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.75, 1.5, x + 0.75, Math.min(top - 1.6, 4.6), { frame: '#e8e6e0', glass: GLASS, T: true, bars: 1, rails: 2, sill: 0.1 }); if (top > 9) P.win(x - 0.7, 6.0, x + 0.7, Math.min(top - 1.4, 8.3), { frame: '#e8e6e0', glass: GLASS, bars: 1, sill: 0.08 }); }
    P.r(0, top - 1.0, len, top - 0.65, '#dcd9d1');
  }
  edges(P, W, top, '#e8e6e0', '#a9a69e');
}
function tervis(P, W) {                             // Sanatoorium Tervis: pale walls, dark ribbon windows
  const len = W.len, top = topOf(P, W);
  P.r(0, P.y0, len, P.y1, '#e8e9e7');
  P.weather(0, P.y0, len, P.y1, 0.1, 151);
  if (!big(W)) return edges(P, W, top, '#dcdedd');
  if (len > 10) for (let y = 1.0; y + 1.5 < top - 0.6; y += 3.0) { P.r(0, y, len, y + 1.5, '#38444f'); for (let x = 0; x < len; x += 1.4) P.r(x, y, x + 0.05, y + 1.5, '#8f9aa3'); }
  else for (let y = 1.0; y + 1.5 < top - 0.6; y += 3.0) cols(len, 2.6, (x) => P.win(x - 0.6, y, x + 0.6, y + 1.5, { frame: '#dcdedd', glass: DGLASS }));
  edges(P, W, top, '#dcdedd');
}

// ------------------------------------------------------------------------------------------------ parts
// Vallikääru song bowl: centre of the stage disk, steps from 18 to 31 m round the west side in three blocks
const BOWL = [2537, 2157];
function* bowl(world, group, shadows) {
  const K = shapes(), [cx, cz] = BOWL, g = (x, z) => world.heightAt(x, z);
  const ring = (r, a0, a1, N = 48) => Array.from({ length: N + 1 }, (_, i) => { const a = a0 + ((a1 - a0) * i) / N; return [cx + Math.cos(a) * r, cz + Math.sin(a) * r]; });
  const disk = (r, y, hex) => K.flat(ring(r, 0, Math.PI * 2, 40).slice(0, 40), y, hex);
  const y0 = g(cx, cz);
  disk(13, y0 + 0.08, 0xd9d4c6);
  const star = [];
  for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, r = i % 2 ? 2.6 : 5.0; star.push([cx + Math.cos(a) * r, cz + Math.sin(a) * r]); }
  K.flat(star, y0 + 0.1, 0xc58f6b);
  yield;
  // three blocks between the two aisles (photo: the steps run from 79 to 250 deg, aisles at 135 and 191 deg)
  const D = Math.PI / 180, parts = [[79 * D, 133 * D], [137 * D, 189 * D], [193 * D, 250 * D]];
  const rows = 14, r0 = 18, r1 = 31, rise = 0.32;
  for (const [a0, a1] of parts) {
    for (let k = 0; k < rows; k++) {
      const ra = r0 + ((r1 - r0) * k) / rows, rb = r0 + ((r1 - r0) * (k + 1)) / rows, N = Math.max(4, Math.round(((a1 - a0) * rb) / 2.2));
      for (let i = 0; i < N; i++) {
        const t0 = a0 + ((a1 - a0) * i) / N, t1 = a0 + ((a1 - a0) * (i + 1)) / N;
        const p = (r, t) => [cx + Math.cos(t) * r, cz + Math.sin(t) * r];
        const A = p(ra, t0), B = p(ra, t1), C = p(rb, t1), E = p(rb, t0);
        const base = Math.min(g(...A), g(...C)) - 0.3, top = y0 + rise * (k + 1);
        const yt = Math.max(top, base + 0.5);
        K.quad([A[0], yt, A[1]], [B[0], yt, B[1]], [C[0], yt, C[1]], [E[0], yt, E[1]], k % 2 ? 0xbdb9b0 : 0xc6c2b9);
        K.wall(A, B, base, yt, 0xa9a59d, 0.9);
        if (k === rows - 1) K.wall(C, E, base, yt, 0xa9a59d, 0.8);
      }
      if (jobs.late()) yield;
    }
    const ends = [a0, a1];
    for (const t of ends) {               // the end walls of each block
      const prof = [];
      for (let k = 0; k <= rows; k++) prof.push(r0 + ((r1 - r0) * k) / rows);
      for (let k = 0; k < rows; k++) {
        const A = [cx + Math.cos(t) * prof[k], cz + Math.sin(t) * prof[k]], B = [cx + Math.cos(t) * prof[k + 1], cz + Math.sin(t) * prof[k + 1]];
        K.wall(A, B, Math.min(g(...A), g(...B)) - 0.3, y0 + rise * (k + 1), 0xa9a59d, 0.85);
      }
    }
    yield;
  }
  // the memorial's white wedge south-east of the disk
  const m0 = [2555.5, 2167], m1 = [2573, 2181], wy = g(...m0);
  const ux = m1[0] - m0[0], uz = m1[1] - m0[1], L = Math.hypot(ux, uz), nx = -uz / L * 1.6, nz = ux / L * 1.6;
  const a = [m0[0] + nx, m0[1] + nz], b = [m0[0] - nx, m0[1] - nz], c = [m1[0] - nx, m1[1] - nz], d = [m1[0] + nx, m1[1] + nz];
  const hi = wy + 2.4;
  K.quad([a[0], wy, a[1]], [b[0], wy, b[1]], [c[0], hi, c[1]], [d[0], hi, d[1]], 0xf2f1ec);
  K.wall(d, c, wy - 0.3, hi, 0xe6e4de, 0.9);
  K.tri([a[0], wy - 0.3, a[1]], [d[0], wy - 0.3, d[1]], [d[0], hi, d[1]], 0xe0ded8);
  K.tri([b[0], wy - 0.3, b[1]], [c[0], hi, c[1]], [c[0], wy - 0.3, c[1]], 0xe0ded8);
  yield;
  const m = K.mesh(shadows);
  if (m) { m.userData.within = 600; group.add(m); }
}

const all = (only, min = 1.5) => [{ near: [0, 0], within: 1e9, skip: (W) => W.len < min, only }];
const H = (name, sec, base, at, r, only, min) => ({ name, sec, base, at, r, spec: {}, walls: all(only, min) });

const SITES = [
  { name: 'estonia', ppm: 10, at: [3035, 2885], need: [[2965, 2830], [3115, 2940]], fronts: [
    H('estonia hotel', '5_5', 231, [2992, 2865], 48, estonia), H('estonia annex', '5_5', 220, [2955, 2870], 16, estonia),
    H('estonia spa', '6_5', 287, [3080, 2912], 48, estoniaSpa),
  ] },
  { name: 'ravispaa', ppm: 9, at: [2790, 2745], need: [[2715, 2715], [2850, 2810]], fronts: [
    H('ravispaa', '5_5', 204, [2800, 2771], 66, ravispaa), H('ravispaa tower', '5_5', 188, [2733, 2736], 36, ravispaa),
    H('ravispaa hall', '5_5', 217, [2802, 2714], 28, ravispaa), H('ravispaa wing', '5_5', 239, [2824, 2733], 24, ravispaa),
  ] },
  { name: 'rannastaadion', ppm: 10, at: [3120, 3255], need: [[3060, 3222], [3185, 3290]], fronts: [H('stand', '6_6', 181, [3122, 3258], 80, stand)] },
  { name: 'muuseum', ppm: 14, at: [2906, 1877], need: [[2882, 1866], [2931, 1887]], fronts: [H('muuseum', '5_4', 285, [2906, 1877], 30, muuseum)] },
  { name: 'turg', ppm: 12, at: [3519, 2413], need: [[3480, 2380], [3558, 2450]], fronts: [H('turg', '6_5', 461, [3519, 2413], 56, turg)] },
  { name: 'koidula', ppm: 16, at: [2068, 1440], need: [[2024, 1428], [2112, 1470]], fronts: [
    H('koidula 1', '4_3', 436, [2035, 1434], 16, koidula, 1.2), H('koidula 2', '4_3', 475, [2091, 1426], 14, koidula, 1.2),
    H('koidula 3', '4_3', 445, [2097, 1438], 38, koidula, 1.2), H('koidula 4', '4_3', 457, [2084, 1448], 40, koidula, 1.2),
  ] },
  { name: 'strand', ppm: 10, at: [4177, 3380], need: [[4128, 3325], [4225, 3437]], fronts: [H('strand', '7_6', 229, [4177, 3380], 80, (P, W) => balconies(P, W, 229))] },
  { name: 'ukm', ppm: 14, at: [3039, 2160], need: [[3028, 2153], [3049, 2168]], fronts: [H('ukm', '5_4', 428, [3039, 2160], 18, ukm)] },
  { name: 'tervis', ppm: 8, at: [2210, 2320], need: [[2140, 2260], [2275, 2390]], fronts: [
    H('tervis', '4_4', 151, [2205, 2350], 90, tervis), H('tervis 2', '4_4', 177, [2168, 2302], 50, tervis),
    H('tervis 3', '4_4', 178, [2225, 2288], 64, tervis), H('tervis 4', '4_4', 179, [2245, 2290], 46, tervis),
    H('tervis 5', '4_4', 192, [2243, 2295], 16, tervis), H('tervis 6', '4_4', 195, [2262, 2279], 14, tervis),
  ] },
  { name: 'laulukaar', at: BOWL, need: [[2505, 2125], [2545, 2190]], build: bowl },
];

export function createPlaces2(scene, world, { shadows = true } = {}) {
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
