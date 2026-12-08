// Pärnu south of the Kesklinna bridge, batch 2 (Martin, 8 Dec 2026, kaardista), Akadeemia tn from Rüütli down to Lõuna tn,
// from his Street View shots (May 2023, Sept 2023, Sept 2024) and the Land Board's oblique air photos of 2023 and 2024
// (measured, never pasted):
//   - Akadeemia 7: the long grey-green block on the street's west side, three storeys of white-framed windows over a
//     limestone plinth, the tall glass atrium near its north end up a wide flight of steps under a small canopy, the yellow
//     flags on the lawn, the mural on its south gable and the café's umbrellas below it;
//   - Rüütli 5 behind it at the Rüütli corner: light grey, four storeys;
//   - Kuninga 3a across the street: the pale box at the Kuninga corner with its long dark ribbon window, the Estonian flags
//     on staffs over its door and the flag on its roof; the grey five-storey wing south of it with louvred windows over a
//     row of pillars; the beige block east along Kuninga;
//   - Kuninga 1 on the west corner: cream, two storeys under a red roof, a round window in its cross gable and its gable end;
//   - the white flats with glass balconies and the white functionalist villa south of them, its lawn at the Lõuna corner
//     behind a low wall and a blue rail, its flagpole and the grey garden walls;
//   - the hostel on Lõuna 1: yellow brick with red brick bands, pilasters and window heads, a fieldstone plinth, the tall
//     blue HOSTEL sign on its corner.
// Walls are painted a wall at a time through skinHouses (14 px a metre), the parts in one plain-colour mesh, when the car
// comes within 420 m. Window counts and door places are fitted to each wall (guessed where no shot shows the wall).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

const SQ = '5_4', SX = 2400, SZ = 1760;
// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 360, base: 361, base: 335, base: 349, base: 337, base: 223, base: 325, base: 294)
const TILE = 0xb0705e;
const GLASS = '#5a6a7c', DGLASS = '#3f4b58';

export function kuningaWalls(walls) {
  const grid = (base, x0, x1, z0, z1, wall, roof, step = 14) => {
    const out = [];
    for (let x = x0; x <= x1 + 0.1; x += step) for (let z = z0; z <= z1 + 0.1; z += step) out.push({ base, x, z, wall, roof, reach: step + 2, plain: true });
    return out;
  };
  addHouseColours(walls, SQ, SX, SZ, [
    ...grid(360, 2686, 2700, 2154, 2208, 0x87908b, 0x6c7075),     // Akadeemia 7
    ...grid(361, 2656, 2684, 2152, 2176, 0xd8d7d0, 0x77797c),     // Rüütli 5
    ...grid(335, 2726, 2742, 2224, 2256, 0xc9c3b8, 0x5d6066),     // Kuninga 3a
    ...grid(349, 2746, 2768, 2222, 2244, 0xd9cbbb, 0x66686c),     // its block along Kuninga
    ...grid(337, 2694, 2714, 2225, 2239, 0xe6d6a8, 0x9b5b48),     // Kuninga 1
    ...grid(223, 2698, 2713, 2249, 2261, 0xe9e8e4, 0x8d8f91),     // the flats
    ...grid(325, 2696, 2710, 2271, 2281, 0xf3f2ee, 0xb9bab8),     // the villa
    ...grid(294, 2728, 2758, 2257, 2289, 0xccb480, TILE),         // the hostel
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const sAt = (W, x, z) => (x - W.a[0]) * W.ux + (z - W.a[1]) * W.uz;          // a point's place along a wall, from its left end
const rows = (from, top, step, h, fn) => { for (let y = from, f = 0; y + h < top - 0.5; y += step, f++) fn(y, f); };

// Akadeemia 7: grey-green render over a limestone plinth, the glass atrium, the mural on the south gable
const AK7 = '#87908b', AK7D = '#6f7773', LIME = '#cdc4ae';
function ak7(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid;
  P.r(0, P.y0, len, P.y1, AK7);
  P.weather(0, P.y0, len, P.y1, 0.16, 360);
  if (W.foot > 1.6) return;                              // (a stub on the roof)
  if (W.nz > 0.9 && mz > 2205) { mural(P, len, top); return; }
  const front = W.nx > 0.9 && mx > 2695;
  let a0 = sAt(W, 2699.05, 2171), a1 = sAt(W, 2697.95, 2160);
  if (a0 > a1) [a0, a1] = [a1, a0];
  const atrium = front && a1 > 0 && a0 < len;
  P.r(0, P.y0, len, 1.25, LIME);
  for (let x = 1.6; x < len; x += 1.6) P.r(x - 0.02, P.y0, x + 0.02, 1.25, '#b3aa95');
  P.r(0, 1.25, len, 1.38, '#b9b1a0');
  const win = { frame: '#f2f1ec', glass: GLASS, bars: 1, sill: 0.07, sc: '#e3e1da' };
  const m = n(len - 0.4, 3.0);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (atrium && x > a0 - 1.2 && x < a1 + 1.2) continue;
    rows(1.95, top, 3.3, 1.65, (y) => P.win(x - 0.68, y, x + 0.68, y + 1.65, win));
  }
  if (atrium) {
    const g0 = Math.max(0, a0), g1 = Math.min(len, a1);
    P.r(g0 - 0.55, 1.25, g1 + 0.55, top - 0.35, AK7D);
    P.grad(g0, 1.3, g1, top - 0.9, '#63717d', '#3d4852');
    for (let x = g0 + 1.25; x < g1 - 0.3; x += 1.25) P.r(x - 0.04, 1.3, x + 0.04, top - 0.9, '#2f363d');
    for (let y = 3.9; y < top - 1.0; y += 1.65) P.r(g0, y - 0.04, g1, y + 0.04, '#2f363d');
    P.r(g0, 1.3, g1, 1.45, '#2f363d'); P.r(g0, top - 1.05, g1, top - 0.9, '#2f363d');
    P.r(g0, 1.4, g1, 3.8, 'rgba(235,220,190,0.10)');                  // the hall's lamps behind the glass
    const c = (g0 + g1) / 2 - 1.2;                                    // the doors
    P.r(c - 1.3, 1.3, c + 1.3, 3.75, '#2f363d');
    for (let x = c - 1.2; x < c + 1.2; x += 0.8) P.r(x + 0.05, 1.4, x + 0.75, 3.65, '#56636f');
  }
  if (front && !atrium) {                                             // the yellow board over the south end's door
    const s = sAt(W, 2702.6, 2203.5);
    if (s > 1.5 && s < len - 1.5) { P.r(s - 1.4, 3.15, s + 1.4, 3.75, '#e2c766'); P.r(s - 1.2, 3.35, s + 0.6, 3.5, '#6f6650'); P.door(s - 0.75, s + 0.75, 2.85, '#4f5458', { frame: '#e3e1da', panels: 1, light: 0.6 }); }
  }
  P.r(0, top - 0.3, len, top, '#a1a8a4'); P.r(0, top - 0.4, len, top - 0.3, 'rgba(0,0,0,0.12)');
}
function mural(P, len, top) {                    // the south gable: a figure flying through a pale sky, pastel
  P.grad(0.25, 0.4, len - 0.25, top - 0.3, '#a9d3e3', '#e7f1ee');
  for (const [x, y, r] of [[0.2, 0.78, 1.3], [0.32, 0.8, 1.0], [0.72, 0.62, 1.5], [0.83, 0.6, 1.1], [0.55, 0.3, 1.2], [0.66, 0.28, 0.9]]) P.arc(len * x, top * y, r, 'rgba(255,255,255,0.85)');
  const fx = len * 0.48, fy = top * 0.5;
  P.poly([[fx - 3.2, fy - 2.6], [fx - 2.0, fy - 3.2], [fx + 2.6, fy + 1.4], [fx + 1.8, fy + 2.2]], '#e9eef0');     // the body
  P.poly([[fx - 0.6, fy - 0.1], [fx + 0.4, fy - 1.8], [fx + 1.2, fy - 1.2], [fx + 0.2, fy + 0.6]], '#e48f86');      // the scarf
  P.arc(fx + 2.6, fy + 2.4, 0.75, '#f0d9c4');                                                                    // the head
  P.poly([[fx - 1.0, fy + 0.6], [fx - 3.6, fy + 2.2], [fx - 3.2, fy + 2.7], [fx - 0.4, fy + 1.2]], '#d7e4e8');     // an arm
  P.poly([[fx + 3.4, fy + 3.2], [fx + 4.8, fy + 4.8], [fx + 3.8, fy + 6.0], [fx + 2.6, fy + 4.6]], '#e48f86');      // the kite
  P.line(fx + 3.0, fy + 2.8, fx + 3.6, fy + 4.6, '#6f7d86', 0.05);
  P.r(0, top - 0.3, len, top, '#a1a8a4');
}

// Rüütli 5: light grey, four storeys of windows
function r5(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#d8d7d0');
  P.weather(0, P.y0, len, P.y1, 0.14, 361);
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.9, '#a9a59c');
  const m = n(len - 0.4, 2.9), door = W.nz < -0.9 && len > 25 ? Math.floor(m / 2) : -1;
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    rows(1.5, top, 3.25, 1.6, (y, f) => {
      if (k === door && f === 0) { P.door(x - 0.8, x + 0.8, 2.7, '#5d5348', { frame: '#e8e6e0', panels: 2, light: 0.5 }); return; }
      P.win(x - 0.65, y, x + 0.65, y + 1.6, { frame: '#f3f2ee', glass: GLASS, bars: 1, sill: 0.06 });
    });
  }
  P.r(0, top - 0.35, len, top, '#c4c3bc');
}

// Kuninga 3a: the pale box at the corner, the grey louvred wing, the beige block along Kuninga
const BOX = '#d2cbbf';
function k3a(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
  if (mz < 2236 && W.base !== 349) {                                   // the box
    P.r(0, P.y0, len, P.y1, BOX);
    P.weather(0, P.y0, len, P.y1, 0.12, 335);
    if (raised) { if (W.peak > 15.2 && len > 4) for (let x = 0.8; x + 1.0 < len; x += 1.9) P.win(x, W.foot + 0.15, x + 1.0, Math.min(P.y1 - 0.1, W.foot + 0.5), { frame: '#e8e4dc', glass: DGLASS, bars: 0, sill: 0 }); return; }
    if (W.nz < -0.9) {                                                  // the front to Kuninga
      P.r(0, P.y0, len, 4.2, '#b0a99d');
      P.r(0, 4.2, len, 4.45, '#e2ddd3');
      for (let x = 1.2; x + 1.0 < len * 0.38; x += 2.2) P.win(x, 1.6, x + 1.0, 2.6, { frame: '#e8e4dc', glass: DGLASS, bars: 0, sill: 0 });
      const d = len * 0.47;
      P.r(d - 1.6, 0, d + 1.6, 3.5, '#43494f');
      for (let x = d - 1.5; x < d + 1.5; x += 0.75) P.r(x + 0.05, 0.05, x + 0.7, 3.4, '#5c6b78');
      for (let x = d + 2.6; x + 1.0 < len - 0.8; x += 2.2) P.win(x, 1.6, x + 1.0, 2.6, { frame: '#e8e4dc', glass: DGLASS, bars: 0, sill: 0 });
      P.r(d - 3.4, 2.4, d - 2.9, 2.9, '#4f7fb8'); P.r(d + 2.0, 2.4, d + 2.5, 2.9, '#4f7fb8');       // the blue signs
      const r1 = len * 0.82;                                             // the long dark ribbon window
      P.r(0.35, 4.85, r1 + 0.15, 9.85, '#e7e2d8');
      P.grad(0.5, 5.0, r1, 9.7, '#56636f', '#323c46');
      for (let x = 0.5 + 1.5; x < r1; x += 1.5) P.r(x - 0.04, 5.0, x + 0.04, 9.7, '#2a3138');
      P.r(0.5, 7.25, r1, 7.32, '#2a3138');
      P.r(0.5, 5.0, r1, 5.2, 'rgba(255,255,255,0.10)');
    } else if (W.nx < -0.9) {                                           // the side to Akadeemia: narrow windows, pillars below
      P.r(0, P.y0, len, 3.6, '#7a756d');
      for (let x = 0.2; x < len; x += 3.8) P.r(x, P.y0, x + 0.45, 3.6, '#cfc8bc');
      P.r(0, 3.6, len, 3.85, '#e2ddd3');
      for (let x = 2.0; x + 0.5 < len - 1; x += 3.2) P.win(x, 5.0, x + 0.5, 11.5, { frame: '#e8e4dc', glass: DGLASS, bars: 0, rails: 2, sill: 0 });
    }
    P.r(0, top - 0.4, len, top, '#e2ddd3');
    return;
  }
  if (W.base === 349) {                                                 // the beige block along Kuninga
    P.r(0, P.y0, len, P.y1, '#d9cbbb');
    P.weather(0, P.y0, len, P.y1, 0.14, 349);
    if (raised) return;
    P.r(0, P.y0, len, 0.8, '#a99d8f');
    const m = n(len - 0.4, 2.7);
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; rows(1.4, top, 3.2, 1.6, (y) => P.win(x - 0.6, y, x + 0.6, y + 1.6, { frame: '#f2efe9', glass: GLASS, bars: 1, sill: 0.06 })); }
    P.r(0, top - 0.35, len, top, '#c9bcac');
    return;
  }
  // the grey wing: panels, a grid of windows with their louvres, the pillared walk under it to Akadeemia
  P.r(0, P.y0, len, P.y1, '#b4b3ad');
  P.weather(0, P.y0, len, P.y1, 0.12, 336);
  if (W.peak < 4.3) {                                                   // the low front of the walk: dark, pillars
    P.r(0, P.y0, len, P.y1, '#5f625f');
    for (let x = 0.3; x < len; x += 4.2) P.r(x, P.y0, x + 0.5, P.y1, '#c9c8c2');
    P.r(0, P.y1 - 0.4, len, P.y1, '#c9c8c2');
    return;
  }
  const from = raised ? W.foot + 0.9 : 1.2, m = n(len - 0.4, 2.5);
  for (let y = from; y + 1.7 < top - 0.5; y += 3.15) {
    P.r(0, y - 0.6, len, y - 0.52, 'rgba(0,0,0,0.08)');
    for (let k = 0; k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      P.win(x - 0.75, y, x + 0.75, y + 1.7, { frame: '#d9d8d2', glass: GLASS, bars: 1, sill: 0 });
      for (let s = y + 0.95; s < y + 1.7; s += 0.14) P.r(x - 0.78, s, x + 0.78, s + 0.07, '#8b847a');     // the louvres
    }
  }
  P.r(0, top - 0.35, len, top, '#c9c8c2');
}

// Kuninga 1: cream with white corners and window surrounds, a round window in each gable
const K1 = '#e6d6a8', K1T = '#f5f0e2';
function kun1(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, K1);
  P.weather(0, P.y0, len, P.y1, 0.14, 337);
  const roundw = (x, y) => { P.arc(x, y, 0.55, K1T); P.arc(x, y, 0.42, DGLASS); P.r(x - 0.42, y - 0.02, x + 0.42, y + 0.02, K1T); P.r(x - 0.02, y - 0.42, x + 0.02, y + 0.42, K1T); };
  if (raised) {                                                         // the cross gable over the front
    if (P.y1 - W.foot > 3 && len > 4) { roundw(len / 2, W.foot + (P.y1 - W.foot) * 0.42); P.r(0, W.foot, len, W.foot + 0.25, K1T); }
    return;
  }
  P.r(0, P.y0, len, 0.7, '#b8ad97');
  P.r(0, 0.7, 0.45, top, K1T); P.r(len - 0.45, 0.7, len, top, K1T);
  const win = { frame: '#fbf9f3', glass: GLASS, T: true, sill: 0.08, sc: K1T, surround: 0.1 };
  const front = W.nz < -0.9 && len > 12, m = n(len - 1.2, 2.7);
  if (front) { P.r(len * 0.12, 3.2, len * 0.58, 3.85, '#8f4a3e'); P.r(len * 0.14, 3.32, len * 0.56, 3.36, '#d9b48c'); }
  for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
    if (front && x > len * 0.12 && x < len * 0.58) P.win(x - 0.85, 0.85, x + 0.85, 3.0, { ...win, T: false, bars: 1, rails: 0 });
    else P.win(x - 0.58, 1.1, x + 0.58, 2.85, win);
    P.win(x - 0.58, 4.4, x + 0.58, 6.1, win);
  }
  P.r(0, top - 0.45, len, top, K1T);
  if (P.y1 > top + 2.5 && len < 15) roundw(len / 2, top + (P.y1 - top) * 0.45);      // the gable ends
}

// The flats: white, glass balconies to the street and to the south
function flats(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#e9e8e4');
  P.weather(0, P.y0, len, P.y1, 0.1, 223);
  if (raised) { if (len > 3 && P.y1 - W.foot > 1.6) P.win(len / 2 - 0.8, W.foot + 0.3, len / 2 + 0.8, W.foot + 1.7, { frame: '#d9dcdd', glass: GLASS, bars: 1, sill: 0 }); return; }
  P.r(0, P.y0, len, 0.8, '#9b9c99');
  const balc = (W.nx > 0.9 || W.nz > 0.9) && len > 8, m = n(len - 0.4, 3.2);
  rows(1.2, top, 2.95, 1.9, (y, f) => {
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.85, y, x + 0.85, y + 1.9, { frame: '#d9dcdd', glass: GLASS, bars: 1, sill: 0 }); }
    if (balc && f > 0) { P.r(len * 0.08, y - 0.3, len * 0.92, y + 0.75, 'rgba(176,196,204,0.85)'); P.r(len * 0.08, y + 0.72, len * 0.92, y + 0.8, '#8f979b'); P.r(len * 0.08, y - 0.42, len * 0.92, y - 0.3, '#c8c9c6'); }
  });
  P.r(0, top - 0.3, len, top, '#d4d4d0');
}

// The villa: white functionalism, long windows in thin frames, a porthole by the door
function villa(P, W) {
  const len = W.len, top = Math.min(P.y1, W.peak), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#f3f2ee');
  P.weather(0, P.y0, len, P.y1, 0.07, 325);
  const f = { frame: '#e4e8ea', glass: '#55626e', bars: 2, rails: 0, sill: 0.05, fw: 0.06 };
  if (!raised) P.r(0, P.y0, len, 1.0, '#8e908d');
  const m = Math.max(1, Math.round(len / 4.6));
  rows(raised ? W.foot + 0.8 : 1.5, top, 3.0, 1.35, (y) => {
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m, w = Math.min(1.2, len / m / 2 - 0.4); if (w > 0.4) P.win(x - w, y, x + w, y + 1.35, f); }
  });
  if (W.nx > 0.9 && !raised && len > 8) {
    P.arc(len * 0.36, 2.3, 0.46, '#dfe2e3'); P.arc(len * 0.36, 2.3, 0.36, '#55626e');
    P.door(len * 0.5, len * 0.5 + 1.0, 2.4, '#6f7a82', { frame: '#e4e8ea', panels: 1, light: 0.7 });
  }
  P.r(0, top - 0.25, len, top, '#e4e3df');
}

// The hostel: yellow brick, red brick bands, pilasters and window heads, a fieldstone plinth
const YB = [204, 180, 128], RB = [158, 76, 56];
function hostel(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, YB, Math.round(mx * 3 + mz));
  if (raised) {                                                          // the gables and their stepped edges: red brick lines
    P.brick(0, P.y0, 0.6, P.y1, RB, 7); P.brick(len - 0.6, P.y0, len, P.y1, RB, 8);
    if (P.y1 - W.foot > 2.5 && len > 3) { const x = len / 2; P.r(x - 0.5, W.foot + 0.8, x + 0.5, W.foot + 2.0, DGLASS); P.arc(x, W.foot + 2.0, 0.5, DGLASS, Math.PI, Math.PI * 2); P.brick(x - 0.7, W.foot + 0.6, x + 0.7, W.foot + 0.8, RB, 9); }
    return;
  }
  if (W.peak < 4.2) { P.rubble(0, P.y0, len, Math.min(1.1, P.y1), Math.round(mz)); P.brick(0, P.y1 - 0.3, len, P.y1, RB, 3); return; }
  P.rubble(0, P.y0, len, 1.1, Math.round(mx + mz));
  P.brick(0, 1.1, 0.75, top, RB, 4); P.brick(len - 0.75, 1.1, len, top, RB, 5);
  const m = n(len - 1.5, 2.6);
  rows(1.75, top, 3.3, 2.0, (y) => {
    P.brick(0, y - 0.4, len, y - 0.1, RB, Math.round(y * 10));
    for (let k = 0; k < m; k++) {
      const x = 0.75 + ((k + 0.5) * (len - 1.5)) / m;
      P.win(x - 0.6, y, x + 0.6, y + 2.0, { frame: '#f4f1ea', glass: GLASS, T: true, sill: 0.08 });
      P.brick(x - 0.78, y + 2.0, x + 0.78, y + 2.38, RB, k);
    }
  });
  P.brick(0, top - 0.65, len, top, RB, 6);
  const c = W.nz > 0.9 ? sAt(W, 2730.9, 2290.1) : -1;                    // the tall HOSTEL sign on the corner to Akadeemia
  if (c > 0.3 && c < len - 1.5) {
    P.r(c, 3.0, c + 1.0, 9.6, '#5c79b8'); P.r(c + 0.05, 3.05, c + 0.95, 9.55, '#4f6caa');
    [...'HOSTEL'].forEach((ch, i) => P.text(ch, c + 0.5, 9.0 - i * 1.0, 0.8, '#f6f3ea'));
  }
  if (W.nx < -0.9) {                                                     // the door near the south end and the small sign over it
    const s = sAt(W, 2729.4, 2284.5);
    if (s > 1.2 && s < len - 1.2) {
      P.brick(s - 1.0, 0.0, s + 1.0, 3.3, RB, 11);
      P.door(s - 0.65, s + 0.65, 2.9, '#6b4a3a', { frame: '#e8e2d6', panels: 2, light: 0.4 });
      P.r(s - 1.1, 6.0, s + 1.1, 6.9, '#4f6caa'); P.text('HOSTEL LÕUNA', s, 6.45, 0.34, '#f6f3ea');
    }
  }
}

// ------------------------------------------------------------------------------------------------ parts
const AKF = (z) => [2697.6 + 0.0995 * (z - 2151.4), z];        // Akadeemia 7's street front, by z
const AKN = [0.995, -0.0995];                                    // and its outward normal
function flag(K, x, y, z, dx, dz, w, h, hexes) {                // a flag hanging off a pole along (dx, dz), stripes from the top
  const l = Math.hypot(dx, dz), ex = (dx / l) * w, ez = (dz / l) * w, k = hexes.length;
  hexes.forEach((hex, i) => {
    const v0 = (h * i) / k, v1 = (h * (i + 1)) / k;
    K.quad([x, y - v0, z], [x + ex, y - v0 - 0.08, z + ez], [x + ex, y - v1 - 0.08, z + ez], [x, y - v1, z], hex);
  });
}
const EST = [0x4f86c6, 0x2c2f34, 0xf6f6f2];
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // Akadeemia 7: the wide steps up to the atrium, the limestone terrace north of them, the canopy, the flags
  {
    const [fx, fz] = AKF(2166), g = h(fx + 3, fz), yaw = Math.atan2(-1, 0.0995);
    for (let k = 0; k < 6; k++) {
      const d = 3.6 - k * 0.5;
      K.box(fx + AKN[0] * d / 2, fz + AKN[1] * d / 2, g - 0.4, g + 0.2 * (k + 1), 11.5, d, yaw, 0xc2baa6, 0xcfc8b6);
    }
    const [tx, tz] = AKF(2155.5);
    K.box(tx + AKN[0] * 1.5, tz + AKN[1] * 1.5, g - 0.4, g + 1.2, 8.2, 3.0, yaw, 0xc8bfa9, 0xbdb6a6);
    const e0 = AKF(2151.6), e1 = AKF(2160.2);
    for (const y of [1.6, 2.2]) K.bar([e0[0] + AKN[0] * 2.9, g + y, e0[1] + AKN[1] * 2.9], [e1[0] + AKN[0] * 2.9, g + y, e1[1] + AKN[1] * 2.9], 0.035, 0x8a9096);
    for (let f = 0; f <= 4; f++) { const p = AKF(2151.6 + f * 2.15); K.bar([p[0] + AKN[0] * 2.9, g + 1.2, p[1] + AKN[1] * 2.9], [p[0] + AKN[0] * 2.9, g + 2.2, p[1] + AKN[1] * 2.9], 0.035, 0x8a9096); }
    const [cx, cz] = AKF(2164.8);
    K.box(cx + AKN[0] * 0.8, cz + AKN[1] * 0.8, g + 1.2 + 2.75, g + 1.2 + 3.0, 4.6, 1.6, yaw, 0x55595e, 0x61656a);
    for (const z of [2184, 2188.5, 2193]) {
      const [px, pz] = AKF(z), x = px + AKN[0] * 4.6, zz = pz + AKN[1] * 4.6, gp = h(x, zz);
      K.post(x, zz, gp - 0.1, gp + 8.0, 0.05, 0xeeeeea, 6, 0.04);
      K.post(x, zz, gp + 8.0, gp + 8.1, 0.07, 0xd9d6cf, 6);
      flag(K, x, gp + 7.9, zz, 0.2, 1, 0.75, 1.9, [0xe2c35e, 0xe2c35e, 0x6f9bd0]);
    }
  }
  yield;
  // the café's umbrellas under the mural
  for (const x of [2692.2, 2696.6, 2701.0]) {
    const z = 2212.2, g = h(x, z);
    K.post(x, z, g, g + 2.75, 0.035, 0xd8d4ca, 5);
    K.post(x, z, g + 2.15, g + 2.75, 1.55, 0xefe7d4, 8, 0.06);
    K.post(x, z, g + 0.0, g + 0.75, 0.45, 0x8c6c58, 6, 0.45);
  }
  // Kuninga 3a: two flags on staffs over the door, the flag on the roof
  {
    const a = [2723.8, 2223.6], b = [2744.0, 2221.8], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], nn = [u[1], -u[0]];
    const g = h(2733, 2219);
    for (const s of [7.3, 8.5]) {
      const p = [a[0] + u[0] * s + nn[0] * 0.1, a[1] + u[1] * s + nn[1] * 0.1], q = [p[0] + nn[0] * 1.5, p[1] + nn[1] * 1.5];
      K.bar([p[0], g + 4.6, p[1]], [q[0], g + 5.6, q[1]], 0.03, 0xd8d8d4);
      const m = [p[0] + nn[0] * 0.35, p[1] + nn[1] * 0.35];
      flag(K, m[0], g + 4.95, m[1], nn[0], nn[1], 1.0, 1.45, EST);
    }
    const rx = 2730.5, rz = 2226.0, gr = h(rx, rz) + 15.0;
    K.post(rx, rz, gr, gr + 6.0, 0.05, 0xe0e0dc, 6, 0.035);
    flag(K, rx, gr + 5.9, rz, 1, -0.1, 1.5, 0.95, EST);
  }
  yield;
  // the villa's lawn: the low wall and its blue rail to both streets, the grey garden walls, the white door, the flagpole
  {
    const low = (p, q) => {
      const g = Math.min(h(...p), h(...q));
      K.wall(p, q, g - 0.3, g + 0.8, 0xa3a39f); K.wall(q, p, g - 0.3, g + 0.8, 0x9a9a96);
      K.quad([p[0], g + 0.8, p[1]], [q[0], g + 0.8, q[1]], [q[0] + 0.01, g + 0.8, q[1] + 0.01], [p[0] + 0.01, g + 0.8, p[1] + 0.01], 0xb4b4b0);
      K.bar([p[0], g + 1.75, p[1]], [q[0], g + 1.75, q[1]], 0.04, 0x5f86b0);
      const l = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.round(l / 6));
      for (let i = 0; i <= k; i++) { const f = i / k, x = p[0] + (q[0] - p[0]) * f, z = p[1] + (q[1] - p[1]) * f; K.bar([x, g + 0.8, z], [x, g + 1.75, z], 0.035, 0x5f86b0); }
    };
    low([2714.6, 2271.6], [2714.6, 2293.0]); low([2714.6, 2293.0], [2697.8, 2293.0]);
    const high = (p, q, y) => { const g = Math.min(h(...p), h(...q)); K.wall(p, q, g - 0.3, g + y, 0xa8a7a2); K.wall(q, p, g - 0.3, g + y, 0x9f9e99); K.quad([p[0], g + y, p[1]], [q[0], g + y, q[1]], [q[0] + 0.25, g + y, q[1]], [p[0] + 0.25, g + y, p[1]], 0xb6b5b0); };
    high([2714.6, 2262.6], [2714.6, 2271.6], 2.5);
    high([2697.6, 2293.0], [2697.6, 2282.8], 2.2);
    const gd = h(2714.6, 2266.5);
    K.box(2714.62, 2266.5, gd, gd + 2.0, 0.06, 1.0, 0, 0xf2f2ee, 0xf2f2ee);
    K.post(2714.66, 2266.5, gd + 1.95, gd + 2.15, 0.5, 0xf2f2ee, 8);
    const fx = 2707.5, fz = 2288.0, gf = h(fx, fz);
    K.post(fx, fz, gf - 0.1, gf + 9.0, 0.06, 0xbfc2c4, 6, 0.04);
    flag(K, fx, gf + 8.9, fz, 0.3, 1, 0.5, 1.6, EST);
  }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 650; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, base, x, z, r, only) => ({ name, sec: SQ, base, at: [x, z], r, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only: (P, W) => only(P, { ...W, base }) }] });
const SITES = [
  { name: 'akadeemia 7', ppm: 14, at: [2700, 2185], need: [[2690, 2160], [2705, 2210]], build: parts, fronts: [
    F('akadeemia 7', 360, 2693, 2180, 34, ak7),
    F('ruutli 5', 361, 2670, 2163, 22, r5),
  ] },
  { name: 'kuninga 3a', ppm: 14, at: [2725, 2255], need: [[2734, 2240], [2705, 2276], [2743, 2272]], fronts: [
    F('kuninga 3a', 335, 2734, 2240, 24, k3a),
    F('kuninga 3a east', 349, 2757, 2233, 22, k3a),
    F('kuninga 1', 337, 2704, 2232, 16, kun1),
    F('akadeemia flats', 223, 2706, 2255, 12, flats),
    F('akadeemia villa', 325, 2703, 2276, 12, villa),
    F('hostel', 294, 2743, 2272, 26, hostel),
  ] },
];

export function createKuninga(scene, world, { shadows = true } = {}) {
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
