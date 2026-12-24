// Pärnu south of the Kesklinna bridge (Martin, 8 Dec 2026, kaardista: "coming down the bridge from the south, detail all
// the buildings you see"), batch 1, from his Street View shots (Sept 2022, May and Sept 2023) and the Land Board's oblique
// air photos of 2023 and 2024 (measured, never pasted):
//   - the flag lawn at the foot of the bridge: a row of white poles along its north edge and a few on the lawn, each with
//     the blue and white flag and a basket of flowers, and the low stone memorial at the lawn's south end;
//   - the twin towered blocks either side of the park, Akadeemia 1 (west) and Vee 4 (east): grey-beige render over a
//     rusticated ground floor, four storeys of white-framed windows, a cornice, red tile roofs, and at the corner on the
//     bridge side the square tower with its row of small arched windows, its railed top and the glazed octagonal lantern;
//   - the central library (Akadeemia 3): grey with rows of windows, its green glass hall on the south side and the glass
//     front to the square with the three rings of its sign;
//   - Akadeemia 5: white, four storeys, the door in the middle up its steps, under a red hipped roof with dormers;
//   - Endla's sides to Keskväljak and to Akadeemia: the glazed front with the theatre's name over it and the curved dark
//     canopy over the doors (on the square side, as his shots show it: it was on the park side until now), the round
//     windows high on both sides of the front, the east wing's shop floor under its flat canopy with the concrete fins
//     above, the theatre café's glass along Akadeemia, rows of windows on the south and the stage house.
// Walls are painted a wall at a time through skinHouses (16 px a metre), the parts in one plain-colour mesh, when the
// car comes within 420 m. Window counts and door places are fitted to each wall (guessed where no shot shows the wall).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { PRN_PREVIEW } from '../../city.js';
import { askPage, bakedPage, pageMaterial } from './blend.js';
import { layEndla, endlaGround, endlaSolids } from './endlafine.js';

const SQ = '5_4', SX = 2400, SZ = 1760;
// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 275, base: 298, base: 327, base: 269, base: 415)
const TILE = 0xb0705e, DARKROOF = 0x5d6066;
const GLASS = '#5a6a7c', DGLASS = '#3f4b58', GGLASS = '#6f9693';
const FRAME = '#f3f1ec';

export function akadeemiaWalls(walls) {
  const grid = (base, x0, x1, z0, z1, wall, roof, step = 16) => {
    const out = [];
    for (let x = x0; x <= x1 + 0.1; x += step) for (let z = z0; z <= z1 + 0.1; z += step) out.push({ base, x, z, wall, roof, reach: step + 2, plain: true });
    return out;
  };
  addHouseColours(walls, SQ, SX, SZ, [
    ...grid(275, 2650, 2682, 1878, 1958, 0xa59d92, TILE),          // Akadeemia 1
    ...grid(298, 2794, 2828, 1866, 1946, 0xb2a797, TILE),          // Vee 4
    ...grid(327, 2600, 2656, 1976, 2000, 0x8f9796, 0x6b6e72),      // the central library
    ...grid(269, 2676, 2690, 2006, 2038, 0xefece6, 0xa86a58),      // Akadeemia 5
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const at = (W, s) => [W.a[0] + W.ux * s, W.a[1] + W.uz * s];

// The twin towered blocks: grey-beige render, rusticated ground floor, four rows of windows, the tower's arched windows
function twin(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
    const tower = Math.hypot(W.mid[0] - o.tower[0], W.mid[1] - o.tower[1]) < 6.5 && W.peak > 17;
    P.r(0, P.y0, len, P.y1, o.wall);
    P.weather(0, P.y0, len, P.y1, 0.18, Math.round(W.mid[0] + W.mid[1]));
    const win = { frame: FRAME, glass: GLASS, T: true, sill: 0.1, sc: o.trim, surround: 0.08 };
    if (raised && !tower) {                         // a dormer or a chimney stack standing on the roof
      if (len > 1.2 && len < 4 && P.y1 - W.foot > 1.0) P.win(len / 2 - 0.45, W.foot + 0.3, len / 2 + 0.45, Math.min(P.y1 - 0.25, W.foot + 1.3), win);
      return;
    }
    if (!raised) {
      P.r(0, P.y0, len, 3.4, o.rust);                 // the ground floor's rusticated render
      for (let y = 0.95; y < 3.4; y += 0.48) P.r(0, y, len, y + 0.05, o.groove);
      P.r(0, P.y0, len, 0.9, o.plinth);
      P.r(0, 3.4, len, 3.62, o.trim);
    }
    const m = n(len - 0.6, tower ? 2.2 : 3.0);
    const doors = !raised && !tower && len > 30 ? [0.22, 0.5, 0.78].map((f) => Math.min(m - 1, Math.floor(f * m))) : [];
    for (let k = 0; k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      if (!raised) {
        if (doors.includes(k)) {
          P.door(x - 0.75, x + 0.75, 2.55, '#5b4c40', { frame: o.trim, panels: 3, light: 0.5 });
          P.r(x - 1.0, 2.75, x + 1.0, 2.9, o.trim);
        } else {
          P.win(x - 0.3, 0.32, x + 0.3, 0.72, { frame: '#d6d1c8', glass: DGLASS, bars: 1, sill: 0 });      // a cellar window
          P.win(x - 0.62, 1.4, x + 0.62, 3.05, win);
        }
      }
      for (let y = 4.6; y + 1.9 < top - 0.5; y += 3.45) {
        if (y + 1.9 < W.foot + 0.3) continue;
        P.win(x - (tower ? 0.5 : 0.65), y, x + (tower ? 0.5 : 0.65), y + 1.9, tower ? { ...win, T: false, bars: 1 } : win);
      }
    }
    if (tower) {                                      // the tower: a row of small arched windows under its top, a cornice
      const yt = W.peak - 3.6, k = Math.max(2, Math.round(len / 1.5));
      P.r(0, yt - 0.5, len, yt - 0.3, o.trim);
      for (let j = 0; j < k; j++) {
        const x = ((j + 0.5) * len) / k;
        P.r(x - 0.32, yt, x + 0.32, yt + 1.4, DGLASS); P.arc(x, yt + 1.4, 0.32, DGLASS, Math.PI, Math.PI * 2);
        P.r(x - 0.02, yt, x + 0.02, yt + 1.6, '#e8e4dc');
      }
      P.r(0, W.peak - 1.0, len, W.peak - 0.55, o.trim); P.r(0, W.peak - 0.55, len, W.peak, shade(o.wall, 0.92));
    } else if (!raised) {
      P.r(0, top - 0.55, len, top, o.trim); P.r(0, top - 0.68, len, top - 0.55, 'rgba(0,0,0,0.13)');
    }
  };
}
function shade(hex, k) {
  const v = parseInt(hex.slice(1), 16);
  const c = [(v >> 16) & 255, (v >> 8) & 255, v & 255].map((x) => Math.round(x * k));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

// The library: grey with rows of windows, the glass hall along the south side and the glass front to the square
function library(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  const south = W.nz > 0.7, west = W.nx < -0.7, east = W.nx > 0.7, mx = W.mid[0];
  P.r(0, P.y0, len, P.y1, '#8f9796');
  P.weather(0, P.y0, len, P.y1, 0.12, 327);
  const glass = (y0, y1, pitch = 1.5) => {
    P.grad(0, y0, len, y1, '#8fb3b0', GGLASS);
    for (let x = pitch; x < len; x += pitch) P.r(x - 0.04, y0, x + 0.04, y1, '#cdd8d6');
    for (let y = y0 + 3.3; y < y1; y += 3.3) P.r(0, y - 0.06, len, y + 0.06, '#cdd8d6');
    P.r(0, y0 + 0.2, len, y0 + 2.6, 'rgba(225,238,236,0.12)');
    P.r(0, y1 - 0.25, len, y1, '#b9c5c4');
  };
  if (east && mx > 2655) {                        // the glass front to the square, its three rings and the book in the middle one
    glass(P.y0, top);
    for (const [k, x] of [[0, len * 0.28], [1, len * 0.42], [2, len * 0.56]]) {
      const y = 4.4;
      ring(P, x, y, 1.15); ring(P, x, y, 0.82);
      if (k === 1) { P.poly([[x - 0.5, y - 0.3], [x, y - 0.12], [x, y + 0.35], [x - 0.5, y + 0.2]], '#eef3f2'); P.poly([[x + 0.5, y - 0.3], [x, y - 0.12], [x, y + 0.35], [x + 0.5, y + 0.2]], '#eef3f2'); } else ring(P, x, y, 0.5);
    }
    return;
  }
  if (!raised && (south || west)) {               // the glass hall round the south and west foot
    const hall = south && mx > 2620 ? top : Math.min(top, 7.2);
    glass(P.y0, hall);
    if (hall >= top - 0.3) return;
  }
  const from = !raised && (south || west) ? 8.0 : raised ? W.foot + 0.6 : 1.2;
  if (!raised && !(south || west)) { P.r(0, P.y0, len, 0.6, '#77807f'); }
  const m = n(len - 0.6, 2.7);
  for (let y = from; y + 1.6 < top - 0.4; y += 3.3) for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    P.win(x - 0.75, y, x + 0.75, y + 1.6, { frame: '#eef0ef', glass: GLASS, bars: 1, rails: 0, sill: 0.06, sc: '#b7bcbb' });
  }
  P.r(0, top - 0.3, len, top, '#a7adac');
}
function ring(P, x, y, r) {                       // a thin white ring: two discs, the inner one in the glass's colour
  P.arc(x, y, r, '#eef3f2'); P.arc(x, y, r - 0.1, GGLASS);
}

// Akadeemia 5: white, four storeys, its door up the steps in the middle of the street front
function ak5(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#efece6');
  P.weather(0, P.y0, len, P.y1, 0.12, 269);
  const win = { frame: '#fbfaf7', glass: GLASS, T: true, sill: 0.09, sc: '#dedad2', surround: 0.06 };
  if (raised) { if (len < 4 && P.y1 - W.foot > 0.9) P.win(len / 2 - 0.45, W.foot + 0.25, len / 2 + 0.45, Math.min(P.y1 - 0.2, W.foot + 1.2), win); return; }
  P.r(0, P.y0, len, 0.75, '#b9b5ad');
  const m = n(len - 0.5, 2.8), street = W.nx > 0.7 && len > 20, door = Math.floor(m / 2);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    for (let y = 1.3, f = 0; y + 1.7 < top - 0.4; y += 3.6, f++) {
      if (street && k === door && f === 0) { P.door(x - 0.7, x + 0.7, 2.6, '#6a5546', { frame: '#dedad2', panels: 2, light: 0.55 }); P.r(x - 1.1, 2.8, x + 1.1, 2.95, '#dedad2'); continue; }
      P.win(x - 0.6, y, x + 0.6, y + 1.7, win);
    }
  }
  P.r(0, top - 0.35, len, top, '#e2ded6'); P.r(0, top - 0.45, len, top - 0.35, 'rgba(0,0,0,0.1)');
}

// Endla: which of its sides a wall is decides how it is painted
const ENDLA = '#a9aaa8', ETRIM = '#c4c5c2', FIN = '#b8b9b6';
function endla(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, ENDLA);
  P.weather(0, P.y0, len, P.y1, 0.1, 415);
  // the front to Keskväljak: the theatre's name over two bands of glass, the doors under the curved canopy
  if (W.nz < -0.9 && mx > 2734 && mx < 2761 && mz < 2020 && !raised) {
    const fr = 1.3;
    P.r(0, P.y0, len, P.y1, ETRIM);
    const g = (y0, y1) => { P.grad(fr, y0, len - fr, y1, '#6b7d8d', DGLASS); for (let x = fr + 1.55; x < len - fr; x += 1.55) P.r(x - 0.05, y0, x + 0.05, y1, '#585e64'); P.r(fr, y0, len - fr, y0 + 0.12, '#585e64'); P.r(fr, y1 - 0.12, len - fr, y1, '#585e64'); };
    const up = Math.min(14.6, top - 1.6);           // (the top of the front plane: the band over the glass carries the name)
    g(9.6, up); g(5.0, 8.9);
    P.r(fr, 0, len - fr, 4.3, '#7d8186');
    for (let x = fr + 0.4; x + 1.6 < len - fr; x += 2.1) P.win(x, 0.05, x + 1.6, 3.4, { frame: '#4c5157', glass: DGLASS, bars: 1, rails: 0, sill: 0, fw: 0.08 });
    P.text('E N D L A   T E A T E R', len / 2, (up + top) / 2, Math.min(1.1, (top - up) * 0.75), '#4b4f55', '700 %px Arial, sans-serif');
    for (const x of [0.15, len - 1.15]) {                // the play's banners on the frame either side
      P.r(x, 6.2, x + 1.0, up, '#d9cfc8'); P.r(x + 0.1, 6.4, x + 0.9, 11.0, '#8c7f86'); P.r(x + 0.1, 11.2, x + 0.9, up - 0.2, '#b29a9e');
      P.text('ENDLA', x + 0.5, 7.0, 0.32, '#f4f1ec');
    }
    return;
  }
  // the tall block's sides either side of the front: round windows high up near the square
  if (Math.abs(W.nx) > 0.9 && raised && mz < 2036 && W.peak > 15) {
    const L = Math.min(len, 7.5), x0 = W.nx > 0 ? 0 : len - L;        // (the north end of the wall: its left or its right)
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) {
      const x = x0 + L * (c + 0.5) / 3, y = W.foot + 2.0 + r * 2.4;
      if (y + 0.6 > top) continue;
      P.arc(x, y, 0.62, ETRIM); P.arc(x, y, 0.5, DGLASS); P.arc(x - 0.12, y + 0.14, 0.16, 'rgba(210,225,235,0.25)');
    }
    P.r(0, top - 0.4, len, top, ETRIM);
    return;
  }
  // the east wing: shop glass under a flat canopy, concrete fins with narrow windows between them above
  if (mx > 2758 && mz < 2054 && !raised && W.peak < 11.5) {
    for (let x = 0.3; x + 3.2 < len; x += 3.6) P.win(x, 0.15, x + 3.2, 3.9, { frame: '#3f4449', glass: '#566878', bars: 2, sill: 0, fw: 0.08 });
    P.r(0, 3.95, len, 4.4, '#7a7e83');
    for (let x = 0.3; x < len - 0.3; x += 1.25) { P.r(x, 4.6, x + 0.38, top - 0.5, FIN); P.r(x + 0.5, 5.0, x + 1.1, top - 0.9, DGLASS); P.r(x + 0.5, 6.9, x + 1.1, 7.05, '#8e9296'); }
    P.r(0, top - 0.45, len, top, ETRIM);
    return;
  }
  // the café along Akadeemia: glass from the pavement up, its name over the door
  if (W.nx < -0.9 && mx < 2724 && !raised) {
    P.r(0, P.y0, len, 4.4, '#4a4f55');
    for (let x = 0.2; x + 2.2 < len; x += 2.5) P.win(x, 0.1, x + 2.2, 4.1, { frame: '#3a3e43', glass: '#5d6f80', bars: 1, rails: 1, sill: 0, fw: 0.07 });
    if (len > 20) P.text('TEATRI KOHVIK', len * 0.62, 4.7, 0.45, '#eeeae2');
    const m = n(len, 2.6);
    for (let y = 5.6; y + 1.5 < top - 0.3; y += 3.2) for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.7, y, x + 0.7, y + 1.5, { frame: '#e6e6e3', glass: GLASS, bars: 1, sill: 0.05, sc: ETRIM }); }
    P.r(0, top - 0.4, len, top, ETRIM);
    return;
  }
  // the south end and the low wings: rows of tall windows; the stage house: plain, a line at each panel
  if ((W.nz > 0.9 && mz > 2070) || (!raised && W.peak < 13)) {
    const m = n(len - 0.4, 2.3);
    for (let y = raised ? W.foot + 0.9 : 1.0; y + 1.8 < top - 0.4; y += 3.3) for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.55, y, x + 0.55, y + 1.8, { frame: '#e6e6e3', glass: GLASS, bars: 0, rails: 1, sill: 0.05 }); }
  } else {
    for (let y = (raised ? W.foot : 0) + 3; y < top; y += 3) P.r(0, y, len, y + 0.04, 'rgba(0,0,0,0.07)');
  }
  P.r(0, top - 0.4, len, top, ETRIM);
}

// ------------------------------------------------------------------------------------------------ parts
const TWINS = [
  // the tower's top: middle, half width, its height over the sea, turned with the block
  { c: [2676.9, 1880.75], half: 2.5, top: 28.1, yaw: Math.atan2(0.09, 1) },
  { c: [2792.2, 1869.9], half: 2.3, top: 28.2, yaw: Math.atan2(0.09, 1) },
];
// the flag lawn: the row of poles along its north edge (an arc), and those on the lawn
const POLES = [
  ...Array.from({ length: 12 }, (_, k) => { const a = ((205 + (120 * k) / 11) * Math.PI) / 180; return [2731 + Math.cos(a) * 20, 1850 + Math.sin(a) * 20]; }),
  [2721.5, 1846.5], [2727.5, 1840.5], [2738.5, 1843.0], [2744.0, 1846.5],
];
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the towers' tops: a rail round the roof, the glazed octagonal lantern, its flat cap and mast
  for (const t of TWINS) {
    const [cx, cz] = t.c, y = t.top, cs = Math.cos(t.yaw), sn = Math.sin(t.yaw);
    const P = (u, v) => [cx + u * cs + v * sn, cz - u * sn + v * cs], e = t.half + 0.05;
    K.box(cx, cz, y - 0.05, y + 0.12, e * 2 + 0.3, e * 2 + 0.3, t.yaw, 0xcbc6bc, 0xa9a39a);
    const c4 = [P(-e, -e), P(e, -e), P(e, e), P(-e, e)];
    for (let j = 0; j < 4; j++) {
      const a = c4[j], b = c4[(j + 1) % 4];
      K.bar([a[0], y + 1.05, a[1]], [b[0], y + 1.05, b[1]], 0.06, 0x8d9298);
      K.bar([a[0], y + 0.55, a[1]], [b[0], y + 0.55, b[1]], 0.04, 0x8d9298);
      for (let i = 0; i < 4; i++) { const f = i / 4; K.bar([a[0] + (b[0] - a[0]) * f, y + 0.1, a[1] + (b[1] - a[1]) * f], [a[0] + (b[0] - a[0]) * f, y + 1.05, a[1] + (b[1] - a[1]) * f], 0.05, 0x8d9298); }
    }
    K.post(cx, cz, y + 0.1, y + 0.5, 1.95, 0x9c968d, 8);
    K.post(cx, cz, y + 0.5, y + 2.9, 1.75, 0x4d5964, 8);
    for (let j = 0; j < 8; j++) { const a = (j / 8) * Math.PI * 2; K.bar([cx + Math.cos(a) * 1.77, y + 0.5, cz + Math.sin(a) * 1.77], [cx + Math.cos(a) * 1.77, y + 2.9, cz + Math.sin(a) * 1.77], 0.12, 0xe4e1da); }
    K.post(cx, cz, y + 1.65, y + 1.75, 1.78, 0xe4e1da, 8);
    K.post(cx, cz, y + 2.9, y + 3.15, 2.25, 0x6f747a, 8);
    K.post(cx, cz, y + 3.15, y + 3.6, 2.1, 0x6f747a, 8, 0.7);
    K.post(cx, cz, y + 3.6, y + 6.4, 0.05, 0xd8d8d4, 4);
  }
  yield;
  // the flag lawn
  for (const [x, z] of POLES) {
    const g = h(x, z);
    K.post(x, z, g - 0.2, g + 0.25, 0.22, 0x9a958d, 6);
    K.post(x, z, g, g + 10.0, 0.065, 0xf1f0ec, 6, 0.045);
    K.post(x, z, g + 10.0, g + 10.15, 0.09, 0xd9d6cf, 6);
    // the flower basket
    K.post(x, z, g + 2.4, g + 2.75, 0.34, 0x6f8a5c, 7, 0.42);
    K.post(x, z, g + 2.75, g + 2.95, 0.42, 0xd99ab2, 7, 0.3);
    // the flag: blue, a white cross towards the pole
    const top = g + 9.85, w = 1.8, hh = 1.15, dx = 1, dz = 0.12, l = Math.hypot(dx, dz), ex = (dx / l) * w, ez = (dz / l) * w;
    const q = (u0, u1, v0, v1, hex) => K.quad([x + ex * u0, top - v0 - 0.12 * u0, z + ez * u0], [x + ex * u1, top - v0 - 0.12 * u1, z + ez * u1], [x + ex * u1, top - v1 - 0.12 * u1, z + ez * u1], [x + ex * u0, top - v1 - 0.12 * u0, z + ez * u0], hex);
    q(0, 1, 0, hh, 0x4f86c6);
    const o = 0.012, X = (u0, u1, v0, v1) => K.quad([x + ex * u0 - ez * o / w, top - v0 - 0.12 * u0, z + ez * u0 + ex * o / w], [x + ex * u1 - ez * o / w, top - v0 - 0.12 * u1, z + ez * u1 + ex * o / w], [x + ex * u1 - ez * o / w, top - v1 - 0.12 * u1, z + ez * u1 + ex * o / w], [x + ex * u0 - ez * o / w, top - v1 - 0.12 * u0, z + ez * u0 + ex * o / w], 0xf6f6f2);
    X(0.3, 0.42, 0, hh); X(0, 1, hh * 0.42, hh * 0.58);
  }
  // the memorial at the lawn's south end: a low granite slab and a row of round stones
  {
    const x = 2733.5, z = 1852.5, g = h(x, z), yaw = 0.09;
    K.box(x, z, g - 0.2, g + 0.45, 6.4, 0.9, yaw, 0x9b958f, 0xb3ada6);
    for (let k = 0; k < 4; k++) K.post(x - 2.4 + k * 1.6, z + 1.3, g - 0.1, g + 0.55, 0.38, 0x7f7a75, 8, 0.25);
  }
  yield;
  // Endla: the curved dark canopy over the doors to the square, two broad steps; the east wing's flat canopy (Blender's in the preview)
  if (!PRN_PREVIEW) {
    const a = [2737.0, 2018.35], b = [2757.8, 2016.55], nx = -0.087, nz = -0.996, g = h(2747.4, 2014.5), y = g + 4.35;
    const seg = 10, pts = [];
    for (let i = 0; i <= seg; i++) {
      const f = i / seg, d = 1.2 + 2.0 * Math.sin(Math.PI * f);
      pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, d]);
    }
    for (let i = 0; i < seg; i++) {
      const p = pts[i], q = pts[i + 1];
      const p2 = [p[0] + nx * p[2], p[1] + nz * p[2]], q2 = [q[0] + nx * q[2], q[1] + nz * q[2]];
      K.quad([p[0], y + 0.35, p[1]], [q[0], y + 0.35, q[1]], [q2[0], y + 0.35, q2[1]], [p2[0], y + 0.35, p2[1]], 0x3f4449);
      K.quad([p[0], y, p[1]], [p2[0], y, p2[1]], [q2[0], y, q2[1]], [q[0], y, q[1]], 0x4a5056);
      K.wall(p2, q2, y, y + 0.35, 0x353a3f);
    }
    for (let k = 0; k < 2; k++) {
      const d = 1.9 - k * 0.7, c = [(a[0] + b[0]) / 2 + nx * d / 2, (a[1] + b[1]) / 2 + nz * d / 2];
      K.box(c[0], c[1], g - 0.4, g + 0.16 * (k + 1), 21.5, d, Math.atan2(-(b[1] - a[1]), b[0] - a[0]), 0xb9b8b3, 0xc6c5c0);
    }
    const yw = h(2770, 2008) + 4.25;
    K.box(2768.6 - 0.12, 2011.9 - 1.0, yw, yw + 0.28, 19.6, 2.0, Math.atan2(0.09, 1), 0x6f7378, 0x7b7f84);
    K.box(2781.2 + 1.0, 2031.9 + 0.1, yw, yw + 0.28, 42.0, 2.0, Math.atan2(-41.8, 3.8), 0x6f7378, 0x7b7f84);
  }
  yield;
  const m = K.mesh(shadows);
  if (m) { m.userData.within = 700; group.add(m); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, base, x, z, r, only, pick = null) => ({ name, sec: SQ, base, at: [x, z], r, spec: {}, pick, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'akadeemia square', ppm: 16, at: [2735, 1905], need: [[2665, 1915], [2810, 1905], [2740, 1830]], build: parts, fronts: [
    F('akadeemia 1', 275, 2667, 1918, 62, twin({ tower: [2676.9, 1880.75], wall: '#a59d92', rust: '#978f85', groove: '#857e75', plinth: '#7d776f', trim: '#c2bbb0' })),
    F('vee 4', 298, 2810, 1905, 62, twin({ tower: [2792.2, 1869.9], wall: '#b2a797', rust: '#a29785', groove: '#908676', plinth: '#857c70', trim: '#cec5b6' })),
  ] },
  { name: 'keskvaljak', ppm: 14, at: [2700, 2010], need: [[2625, 1988], [2750, 2045]], fronts: [
    F('library', 327, 2627, 1988, 50, library),
    F('akadeemia 5', 269, 2684, 2022, 30, ak5),
    ...(PRN_PREVIEW ? [] : [F('endla', 415, 2750, 2048, 60, endla)]),
  ] },
  ...(PRN_PREVIEW ? [{ name: 'endla', at: [2747, 2045], need: [[2712, 2020], [2785, 2080], [2747, 2000]], build: blenderEndla }] : []),
];
function* blenderEndla(world, group, shadows) {
  const page = yield* bakedPage('endla');
  if (!page) return;
  yield* layEndla(page, group, pageMaterial(page, { shine: shadows }), { shadows, phone: !shadows });
  yield* world.addSolidsSteps(endlaSolids());
}

export function createAkadeemia(scene, world, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  if (PRN_PREVIEW) endlaGround(world);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    update(car) {
      if (!car) return;
      if (PRN_PREVIEW && Math.hypot(car.x - 2747, car.z - 2045) < 700) askPage('endla');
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
