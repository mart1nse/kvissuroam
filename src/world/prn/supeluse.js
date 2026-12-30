// Pärnu's villa quarter, Supeluse tn and Suvituse tn (Martin, 8 Dec 2026, kaardista: "in pärnu a few more facades from
// supeluse, suvituse, tammsaare"), batch 1, from his Street View shots (Sept 2023, May 2023, July 2026) and the Land
// Board's oblique air photos of 2023 and 2024 (measured, never pasted):
//   - Supeluse 26 on the Tammsaare corner: red-brown brick, white windows, arched ones on the ground floor, red tiles;
//     Supeluse 24 beside it, the same brick with a balcony;
//   - Supeluse 22: the two pale grey functionalist villas with black balcony rails, the round hood over the door, the
//     glass stair between them and the clipped thujas along the front;
//   - Supeluse 21 across the street: white with brown half-timbered gables behind white posts and red-brown boards;
//   - Supeluse 19 and 17: the white-grey wooden house, the red-brown one with the balcony, the light blue one;
//   - Supeluse 23 on the Suvituse corner: the yellow wooden villa with its glazed loggia, behind a low stone wall with
//     black railings; the long white brick garage row along Suvituse with its mossy roof;
//   - the green Bravo Burger kiosk on the corner, its band of pictures and its picnic tables;
//   - Wasa (Suvituse 14): white over a dark wooden and glass ground floor, the dark wooden blocks behind it;
//   - Suvituse 5 (white functionalist) and Sõprus (Suvituse 7: white boards, green trim, green veranda) behind white
//     posts and mesh; Villa Johanna (Suvituse 6: pale green boards, brown tiles, a round window in the gable, its name)
//     behind its picket fence; Mere pst 14 on the corner: red-brown boards, a big arched window, the tower, the white
//     picket fence along Mere puiestee.
// Walls are painted a wall at a time through skinHouses (14 px a metre), fences and tables in one plain-colour mesh,
// when the car comes within 420 m. Window counts are fitted to each wall (guessed where no shot shows the wall).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { PARNU, PRN_PREVIEW } from '../../city.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import * as plant from '../plantings.js';

const SQ = '5_5', SX = 2400, SZ = 2400;
// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 226, base: 257, base: 271, base: 212, base: 273, base: 264, base: 274, base: 196, base: 202, base: 197, base: 223, base: 235, base: 232, base: 184, base: 175, base: 161, base: 164, base: 160)
const RED = 0xa8634e, GREYROOF = 0x989ca1;
const GLASS = '#56667a', DGLASS = '#3d4855';

// the side of each street the houses face (outward wall normals toward the street)
const SUP_E = [-0.85, -0.52], SUP_W = [0.85, 0.52], SUV_N = [-0.27, 0.96], SUV_S = [0.27, -0.96], MERE_E = [-1, 0];
const faces = (W, n) => W.nx * n[0] + W.nz * n[1] > 0.75;

export function supeluseWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, SQ, SX, SZ, [
    e(226, 2914, 2834, 0x9a5a48, RED, 18), e(226, 2936, 2846, 0x9a5a48, RED, 14),          // Supeluse 26
    e(257, 2937, 2813, 0x94584a, RED, 10),                                                    // Supeluse 24
    e(271, 2952, 2792, 0xd6d6d4, 0x8796a4, 18), e(271, 2976, 2808, 0xd6d6d4, 0x86948a, 18), // Supeluse 22
    e(212, 2892, 2775, 0xefede7, 0x5e5550, 20),                                              // Supeluse 21
    e(273, 2920, 2727, 0xa8c4d6, GREYROOF, 10), e(273, 2928, 2743, 0xa8c4d6, GREYROOF, 10),  // Supeluse 17
    e(264, 2912, 2748, 0x9c5c48, 0x8c9094, 8),                                               // Supeluse 19/2
    e(274, 2919, 2760, 0xd9d9d3, GREYROOF, 9),                                               // Supeluse 19/1
    e(196, 2806, 2911, 0xe4ce7c, 0x9a9ea2, 16),                                              // Supeluse 23
    e(202, 2842, 2886, 0x96b2a0, 0x6e8a78, 9),                                               // the kiosk
    e(197, 2809, 2892, 0xdcd9d0, 0x707a58, 16),                                              // the garage row
    e(223, 2718, 2895, 0xeeeeec, 0x6b6e72, 34),                                              // Wasa
    e(235, 2721, 2906, 0x5c4638, 0x5f6266, 10), e(235, 2727, 2925, 0x5c4638, 0x5f6266, 10), e(232, 2738, 2910, 0x5c4638, 0x5f6266, 10),
    e(184, 2652, 2812, 0xf0efea, 0x8a8e94, 14),                                              // Suvituse 5
    e(175, 2692, 2814, 0xeeede6, 0xa86a58, 14),                                              // Sõprus
    e(161, 2579, 2837, 0xdedcae, 0x8a5a48, 9), e(164, 2591, 2838, 0xdedcae, 0x8a5a48, 9),   // Villa Johanna
    e(160, 2546, 2788, 0x96604c, 0xa87560, 16),                                              // Mere pst 14
    // the north half (batch 2)
    e(322, 3039, 2628, 0xe0b858, 0x8c98a8, 13),                                              // Karusselli café
    e(328, 3016, 2676, 0xb8d8c0, 0x6a5a52, 18),                                              // Supeluse 14, HØØD
    e(341, 3034, 2652, 0xece4ce, 0x8c9094, 15),                                              // Supeluse 12/1
    e(279, 2936, 2730, 0xb2beb0, 0x8d9490, 12),                                              // Supeluse 15
    e(320, 3026, 2584, 0xf0eee8, 0xb87a68, 11),                                              // Supelsaksad
  ]);
  addHouseColours(walls, '6_5', 3040, 2400, [
    e(299, 3041, 2558, 0xb06250, 0x5a5450, 14),                                              // Supeluse 3
    e(318, 3057, 2507, 0xc48c70, 0x6a5048, 13),                                              // Supeluse 1, the bicycle hire
    e(244, 3115, 2948, 0xc9c4bb, 0x77797c, 12),                                              // Tammsaare 8
  ]);
  // Tammsaare puiestee (batch 4)
  addHouseColours(walls, SQ, SX, SZ, [e(239, 2936, 2861, 0xd6a848, 0x7a6a86, 12)]);         // Tammsaare 2
  addHouseColours(walls, '6_6', 3040, 3040, [
    e(227, 3208, 3067, 0xc4d6b8, 0x8fa48a, 13),                                              // Tammsaare 9
    e(214, 3245, 3079, 0xe8e0cc, 0x6e5048, 16),                                              // Tammsaare 11/2, Kaks Peika
    e(192, 3263, 3100, 0xeeeeea, 0x9aa0a6, 18),                                              // Tammsaare 11/1
    e(235, 3379, 3070, 0xf2f2f0, 0x77797c, 10),                                              // Tammsaare 22
    e(201, 3523, 3127, 0xaaacaa, 0x8a8c90, 14), e(205, 3548, 3133, 0xeef0f2, 0x77797c, 16),  // Tammsaare 24, its hotel
  ]);
}
// the clipped thujas along Supeluse 22's front, the hedge round Villa Johanna's garden (the map's own leafy lumps)
if (PARNU) {
  plant.hedge([[2933.2, 2786.4], [2928.4, 2794.3]], 2.2, 0.9);
  plant.hedge([[2925.9, 2798.4], [2921.2, 2806.0]], 2.2, 0.9);
  plant.hedge([[2601.5, 2829.0], [2603.0, 2846.0]], 1.4, 0.9);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const dormer = (P, W, win) => { if (P.y1 - W.foot > 1.4 && W.len > 1.6) P.win(W.len / 2 - 0.45, W.foot + 0.35, W.len / 2 + 0.45, Math.min(P.y1 - 0.25, W.foot + 1.5), win); };

// A wooden house: boards, white corner boards and window surrounds, a band between the storeys, a window in the gable.
// o.st: the street side (door); o.loggia: a glazed loggia upstairs on the street side; o.arch: a big arched window
// below on the street side; o.round: a round window in the gable; o.name: a name over the door; o.veranda: a glazed
// veranda below on the street side in o.vc
function wood(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = faces(W, o.st);
    P.boards(0, P.y0, len, P.y1, o.rgb, 0.16, !!o.upright);
    P.weather(0, P.y0, len, P.y1, 0.1, Math.round(W.mid[0] + W.mid[1]));
    const win = { frame: o.frame || o.trim, glass: GLASS, T: true, surround: 0.11, sc: o.trim, sill: 0.08 };
    if (raised) {
      if (top - W.foot > 3.2 && len < 6) { for (let y = W.foot + 0.6; y + 1.4 < top - 0.2; y += 3.0) P.win(len / 2 - 0.35, y, len / 2 + 0.35, y + 1.4, win); }   // a tower
      else dormer(P, W, win);
      return;
    }
    P.r(0, P.y0, len, 0.55, o.plinth || '#8f8a82');
    P.r(0, 0.55, 0.2, top, o.trim); P.r(len - 0.2, 0.55, len, top, o.trim);
    const m = n(len - 0.8, o.pitch), door = street && len > 7 ? Math.min(m - 1, Math.floor(m * 0.6)) : -1;
    const loggia = street && o.loggia && len > 8 ? [len * 0.3, len * 0.68] : null;
    const veranda = street && o.veranda && len > 6 ? [len * 0.12, len * 0.5] : null;
    const arch = street && o.arch && len > 7 ? len * 0.3 : -1;
    o.rows.forEach((y, f) => {
      if (y + o.wh > top - 0.3) return;
      if (f > 0) P.r(0, y - 0.45, len, y - 0.32, o.trim);
      for (let k = 0; k < m; k++) {
        const x = 0.4 + ((k + 0.5) * (len - 0.8)) / m;
        if (f === 0 && k === door) {
          P.door(x - 0.5, x + 0.5, 2.2, o.door || '#6b5646', { frame: o.trim, panels: 2, light: 0.4 });
          if (o.name) P.text(o.name, x, 2.75, 0.42, '#4b4a3e', 'italic 700 %px Georgia, serif');
          continue;
        }
        if (f === 1 && loggia && x > loggia[0] - 0.6 && x < loggia[1] + 0.6) continue;
        if (f === 0 && veranda && x > veranda[0] - 0.6 && x < veranda[1] + 0.6) continue;
        if (f === 0 && arch > 0 && Math.abs(x - arch) < 1.6) continue;
        P.win(x - o.ww / 2, y, x + o.ww / 2, y + o.wh, win);
      }
    });
    if (loggia) {                                                       // the glazed loggia: rows of small white-framed panes
      const y0 = o.rows[1] - 0.35, y1 = Math.min(top - 0.3, y0 + 2.3), [a, b] = loggia;
      P.r(a - 0.12, y0 - 0.12, b + 0.12, y1 + 0.12, o.trim);
      P.grad(a, y0, b, y1, '#8aa0b4', DGLASS);
      for (let x = a; x <= b + 0.01; x += (b - a) / Math.max(2, Math.round((b - a) / 0.55))) P.r(x - 0.04, y0, x + 0.04, y1, o.trim);
      for (const f of [0.33, 0.7]) P.r(a, y0 + (y1 - y0) * f - 0.035, b, y0 + (y1 - y0) * f + 0.035, o.trim);
      P.r(a, y0, b, y0 + 0.75, o.trim);
    }
    if (veranda) {                                                      // the glazed veranda in its own trim colour
      const [a, b] = veranda, y0 = 0.7, y1 = Math.min(top - 0.4, 3.0);
      P.r(a - 0.12, y0 - 0.1, b + 0.12, y1 + 0.12, o.vc);
      P.grad(a, y0 + 0.6, b, y1, '#8aa0b4', DGLASS);
      for (let x = a; x <= b + 0.01; x += (b - a) / Math.max(2, Math.round((b - a) / 0.7))) P.r(x - 0.05, y0, x + 0.05, y1, o.vc);
      P.r(a, y0, b, y0 + 0.6, o.vc);
      P.r(a, y1 - 0.5, b, y1 - 0.42, o.vc);
    }
    if (arch > 0) {                                                     // the big arched window
      const r = 1.05, y0 = 0.95, y1 = Math.min(top - 1.4, 2.6);
      P.r(arch - r - 0.14, y0 - 0.1, arch + r + 0.14, y1, o.trim); P.arc(arch, y1, r + 0.14, o.trim, Math.PI, Math.PI * 2);
      P.r(arch - r, y0, arch + r, y1, GLASS); P.arc(arch, y1, r, GLASS, Math.PI, Math.PI * 2);
      for (const dx of [-0.5, 0, 0.5]) P.r(arch + dx * r * 1.4 - 0.035, y0, arch + dx * r * 1.4 + 0.035, y1 + (dx ? 0.75 : 1.0), o.trim);
      P.r(arch - r, y1 - 0.035, arch + r, y1 + 0.035, o.trim);
    }
    P.r(0, top - 0.25, len, top, o.trim);
    if (P.y1 > top + 1.6 && len < 16) {                                 // the gable: a round window or an upright one
      const y = top + Math.min(1.1, (P.y1 - top) * 0.3);
      if (o.round) { const c = y + 0.55; P.arc(len / 2, c, 0.55, o.trim); P.arc(len / 2, c, 0.43, DGLASS); P.r(len / 2 - 0.43, c - 0.025, len / 2 + 0.43, c + 0.025, o.trim); }
      else P.win(len / 2 - o.ww / 2, y, len / 2 + o.ww / 2, Math.min(P.y1 - 0.6, y + o.wh), win);
      for (let yy = top + 0.4; yy < P.y1 - 0.3; yy += 0.7) P.r(0, yy, len, yy + 0.03, 'rgba(0,0,0,0.06)');
    }
  };
}

// Red-brown brick: white windows, arched ones on the ground floor of the street side, a white cornice, a dormer
function brick(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = o.st.some((s) => faces(W, s));
    P.brick(0, P.y0, len, P.y1, o.rgb, Math.round(W.mid[0] * 3 + W.mid[1]));
    P.weather(0, P.y0, len, P.y1, 0.12, Math.round(W.mid[0]));
    const win = { frame: '#f3f1ec', glass: GLASS, T: true, sill: 0.1, sc: '#e7e2d8', surround: 0 };
    if (raised) { dormer(P, W, win); return; }
    P.r(0, P.y0, len, 0.6, o.plinth);
    const m = n(len - 0.8, 2.5), door = street && len > 9 ? Math.floor(m / 2) : -1;
    for (let k = 0; k < m; k++) {
      const x = 0.4 + ((k + 0.5) * (len - 0.8)) / m;
      if (k === door) { P.door(x - 0.6, x + 0.6, 2.4, '#5a4234', { frame: '#e7e2d8', panels: 2, light: 0.5 }); P.arc(x, 2.5, 0.7, '#e7e2d8', Math.PI, Math.PI * 2); P.arc(x, 2.5, 0.58, DGLASS, Math.PI, Math.PI * 2); }
      else if (street) {                                                // an arched window
        P.r(x - 0.62, 1.0, x + 0.62, 2.4, '#f3f1ec'); P.arc(x, 2.4, 0.62, '#f3f1ec', Math.PI, Math.PI * 2);
        P.r(x - 0.52, 1.08, x + 0.52, 2.4, GLASS); P.arc(x, 2.4, 0.52, GLASS, Math.PI, Math.PI * 2);
        P.r(x - 0.03, 1.08, x + 0.03, 2.9, '#f3f1ec'); P.r(x - 0.52, 2.1, x + 0.52, 2.16, '#f3f1ec');
        P.r(x - 0.75, 0.88, x + 0.75, 1.0, '#cfc8bc');
      } else P.win(x - 0.55, 1.2, x + 0.55, 2.7, win);
      for (let y = 4.1; y + 1.6 < top - 0.4; y += 3.1) P.win(x - 0.55, y, x + 0.55, y + 1.6, win);
    }
    if (o.balcony && street && len > 8 && top > 6) {                    // the balcony on its brackets, black rail
      const a = len * 0.15, b = len * 0.48, y = 3.75;
      P.r(a - 0.1, y - 0.18, b + 0.1, y, '#cfc8bc');
      P.r(a, y + 0.95, b, y + 1.02, '#2c2c2e');
      for (let x = a; x <= b; x += 0.12) P.r(x, y, x + 0.025, y + 0.98, '#2c2c2e');
    }
    P.r(0, 3.45, len, 3.6, '#a45f4a');
    P.r(0, top - 0.32, len, top, '#ece8e0'); P.r(0, top - 0.42, len, top - 0.32, 'rgba(0,0,0,0.12)');
  };
}

// Pale functionalist render: tall white-framed windows, black balcony rails, a round hood over the door, a glass stair
function func(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = faces(W, o.st);
    P.r(0, P.y0, len, P.y1, o.wall);
    P.weather(0, P.y0, len, P.y1, 0.08, Math.round(W.mid[0] + W.mid[1]));
    const win = { frame: '#f6f5f2', glass: DGLASS, bars: 1, sill: 0.06 };
    if (raised) { if (len > 2) P.win(len / 2 - 0.6, W.foot + 0.6, len / 2 + 0.6, Math.min(P.y1 - 0.3, W.foot + 2.2), win); return; }
    P.r(0, P.y0, len, 0.55, o.plinth || '#6d7074');
    const m = n(len - 0.6, 2.7), door = street && len > 6 ? Math.floor(m / 2) : -1;
    const stair = o.stair && !street && len > 12 ? len * 0.5 : -1;
    for (let k = 0; k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      if (stair > 0 && Math.abs(x - stair) < 1.5) continue;
      for (let y = 1.0, f = 0; y + 1.7 < top - 0.3; y += 3.0, f++) {
        if (f === 0 && k === door) {
          P.door(x - 0.55, x + 0.55, 2.3, '#3a3b3e', { frame: '#f6f5f2', panels: 1, light: 0.6 });
          P.arc(x, 2.75, 0.95, '#3a3d40', Math.PI, Math.PI * 2); P.r(x - 0.95, 2.62, x + 0.95, 2.75, '#3a3d40');
          continue;
        }
        P.win(x - 0.62, y, x + 0.62, y + 1.7, win);
        if (f > 0 && (k + f) % 2 === (o.odd || 0) && (street || o.allRails)) {      // a balcony: slab and black rail
          P.r(x - 1.15, y - 0.32, x + 1.15, y - 0.2, '#c9c9c6');
          P.r(x - 1.1, y + 0.75, x + 1.1, y + 0.8, '#202124');
          for (let xx = x - 1.1; xx <= x + 1.1; xx += 0.14) P.r(xx, y - 0.2, xx + 0.025, y + 0.78, '#202124');
        }
      }
    }
    if (stair > 0) { P.r(stair - 1.4, 0.3, stair + 1.4, top - 0.2, '#3c4a56'); P.grad(stair - 1.3, 0.4, stair + 1.3, top - 0.3, '#9eb2c2', '#4e6070'); for (let y = 0.4; y < top; y += 1.5) P.r(stair - 1.3, y, stair + 1.3, y + 0.05, '#3c4a56'); }
    P.r(0, top - 0.3, len, top, '#f4f3f0');
  };
}

// Supeluse 21: white render, small-paned windows, brown half-timbering in the gables and the upper storey
function halftimber(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = faces(W, SUP_W);
  const BEAM = '#6b4a36', WALL = '#efede7';
  P.r(0, P.y0, len, P.y1, WALL);
  P.weather(0, P.y0, len, P.y1, 0.1, 212);
  const win = { frame: '#f6f4ee', glass: DGLASS, bars: 1, rails: 2, sill: 0.08, fw: 0.06 };
  const timber = (y0, y1) => {
    P.r(0, y0, len, y0 + 0.16, BEAM); P.r(0, y1 - 0.16, len, y1, BEAM);
    const k = Math.max(2, Math.round(len / 1.1));
    for (let j = 0; j <= k; j++) { const x = (j * (len - 0.16)) / k; P.r(x, y0, x + 0.16, y1, BEAM); }
    for (let j = 0; j < k; j += 2) { const xa = (j * (len - 0.16)) / k, xb = ((j + 1) * (len - 0.16)) / k; P.line(xa, y0 + 0.1, xb + 0.16, y1 - 0.1, BEAM, 0.13); }
  };
  if (raised) { timber(W.foot, P.y1); dormer(P, W, win); return; }
  P.r(0, P.y0, len, 0.6, '#9e9a93');
  const m = n(len - 0.8, 2.4), door = street && len > 7 ? Math.floor(m / 2) : -1;
  if (top > 6) timber(3.6, top);
  for (let k = 0; k < m; k++) {
    const x = 0.4 + ((k + 0.5) * (len - 0.8)) / m;
    if (k === door) P.door(x - 0.55, x + 0.55, 2.3, '#6a4c3a', { frame: '#f6f4ee', panels: 2, light: 0.45 });
    else P.win(x - 0.6, 1.1, x + 0.6, 2.75, win);
    if (top > 6) P.win(x - 0.5, 4.3, x + 0.5, 5.75, win);
  }
  if (P.y1 > top + 1.5) {                                             // the gable's timbers, a window pair in the middle
    timber(top, P.y1);
    if (len < 14) { P.win(len / 2 - 0.95, top + 0.6, len / 2 - 0.1, top + 1.8, win); P.win(len / 2 + 0.1, top + 0.6, len / 2 + 0.95, top + 1.8, win); }
  }
  P.r(0, top - 0.2, len, top, BEAM);
}

// Wasa: white render over a ground floor of dark boards and tall glass, dark-framed windows, deep balconies
function wasaWood(P, W) {                                             // the dark wooden blocks behind
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  {
    P.boards(0, P.y0, len, P.y1, [92, 72, 58], 0.12, true);
    P.weather(0, P.y0, len, P.y1, 0.1, 235);
    if (raised) return;
    const m = n(len - 0.6, 3.2);
    for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; for (let y = 0.9; y + 1.8 < top - 0.3; y += 3.1) P.win(x - 0.75, y, x + 0.75, y + 1.8, { frame: '#2f2f31', glass: DGLASS, bars: 0, sill: 0 }); }
  }
}
function wasa(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, street = faces(W, SUV_S) || W.nx > 0.75;
  P.r(0, P.y0, len, P.y1, '#efefed');
  P.weather(0, P.y0, len, P.y1, 0.06, 223);
  if (raised) return;
  const g = 3.6;                                                       // the ground floor: boards, glass
  P.boards(0, P.y0, len, g, [84, 62, 50], 0.13, true);
  const m0 = n(len - 0.4, 3.4);
  for (let k = 0; k < m0; k++) {
    const x = ((k + 0.5) * len) / m0;
    if ((k + Math.round(W.mid[0])) % 4 === 1) continue;
    P.r(x - 1.35, 0.15, x + 1.35, g - 0.25, '#2a2b2d');
    P.grad(x - 1.28, 0.2, x + 1.28, g - 0.3, '#8fa6b8', '#3f4d5a');
    P.r(x - 0.03, 0.2, x + 0.03, g - 0.3, '#2a2b2d');
  }
  if (street && len > 20) P.text('R  E  S  T  O  R  A  N', len * 0.3, 1.25, 0.32, 'rgba(235,235,230,0.75)', '400 %px Arial, sans-serif');
  P.r(0, g, len, g + 0.25, '#e2e2df');
  const m = n(len - 0.6, 2.6);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m, deep = (k * 7 + Math.round(W.mid[1])) % 5 === 2;
    for (let y = g + 0.9; y + 1.9 < top - 0.25; y += 3.1) {
      if (deep) {                                                       // a deep balcony: dark, a glass rail
        P.r(x - 0.95, y - 0.4, x + 0.95, y + 2.1, '#2d3034');
        P.grad(x - 0.9, y - 0.35, x + 0.9, y + 0.6, 'rgba(170,190,200,0.55)', 'rgba(120,140,150,0.55)');
      } else P.win(x - 0.45, y, x + 0.45, y + 1.9, { frame: '#303235', glass: DGLASS, bars: 0, sill: 0, fw: 0.06 });
    }
  }
}

// The kiosk: pale green boards, a ring of big windows, the band of pictures, the red sign
function kiosk(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [150, 178, 160], 0.13, true);
  P.weather(0, P.y0, len, P.y1, 0.08, 202);
  if (W.foot > 1.6) return;
  const m = n(len - 0.4, 1.3), band = Math.min(top - 0.1, 2.45);
  for (let k = 0; k < m; k++) {
    const x = ((k + 0.5) * len) / m;
    if (k === Math.floor(m / 2) && len > 6) { P.door(x - 0.45, x + 0.45, 2.1, '#5d7a68', { frame: '#e8ece6', panels: 1, light: 1.2 }); continue; }
    P.win(x - 0.52, 0.95, x + 0.52, 2.05, { frame: '#e6ebe5', glass: '#617486', bars: 0, sill: 0.05 });
  }
  if (top > band + 0.4) {                                             // the band of pictures over the windows
    const tones = ['#c8823e', '#9c4a32', '#e0b45e', '#b86a3c', '#efe2c8'];
    P.r(0, band, len, top, '#e9e2d2');
    for (let x = 0.15, k = 0; x + 0.9 < len; x += 1.05, k++) { P.r(x, band + 0.12, x + 0.9, top - 0.12, tones[(k + Math.round(W.mid[0])) % tones.length]); P.r(x + 0.15, band + 0.25, x + 0.75, top - 0.3, tones[(k + 2) % tones.length]); }
  }
  if (faces(W, SUV_N) || faces(W, SUP_W)) {                           // the red sign over the long side
    P.r(len * 0.2, band - 0.05, len * 0.85, band + 0.5, '#c2563c');
    P.text('BRAVO BURGER', len * 0.525, band + 0.22, 0.34, '#f8efe0', 'italic 800 %px Arial, sans-serif');
  }
  P.r(0, P.y0, len, 0.25, '#6e7a72');
}

// The garage row along Suvituse: whitewashed brick gone grey, the moss on its eaves
function garages(P, W) {
  const len = W.len;
  P.brick(0, P.y0, len, P.y1, [218, 214, 204], 197);
  P.weather(0, P.y0, len, P.y1, 0.3, 197);
  P.r(0, P.y1 - 0.18, len, P.y1, '#7d8664');
  for (let x = 2; x < len - 2; x += 7.3) P.line(x, 0.6, x + 1.6, 1.4, 'rgba(150,120,150,0.35)', 0.08);       // old scribbles
}

const S26 = brick({ rgb: [150, 84, 64], plinth: '#6d5d55', st: [SUP_E, [-0.51, 0.86]] });
const S24 = brick({ rgb: [138, 78, 62], plinth: '#6d5d55', st: [SUP_E], balcony: true });
const S22 = func({ wall: '#d6d6d4', st: SUP_E, stair: true, allRails: true });
const S17 = wood({ rgb: [168, 196, 214], trim: '#f6f6f2', rows: [1.1, 4.0], pitch: 2.2, ww: 1.0, wh: 1.4, st: SUP_W });
const S192 = wood({ rgb: [156, 92, 72], trim: '#f1ece2', rows: [1.1, 4.0], pitch: 2.2, ww: 1.0, wh: 1.4, st: SUP_W });
const S191 = wood({ rgb: [216, 216, 210], trim: '#f6f6f2', rows: [1.1, 4.1], pitch: 2.3, ww: 1.0, wh: 1.45, st: SUP_W });
const S23 = wood({ rgb: [228, 206, 124], trim: '#f6f3e8', rows: [1.2, 4.5], pitch: 2.4, ww: 1.05, wh: 1.6, st: SUP_W, loggia: true });
const SUV5 = func({ wall: '#f0efea', plinth: '#9a9894', st: SUV_N, odd: 1 });
const SOPRUS = wood({ rgb: [236, 236, 230], trim: '#f7f7f3', frame: '#5f8a5a', rows: [1.2, 4.4], pitch: 2.4, ww: 1.05, wh: 1.55, st: SUV_N, veranda: true, vc: '#5f8a5a' });
const JOHANNA = wood({ rgb: [222, 220, 172], trim: '#f6f4e8', rows: [1.1, 4.2], pitch: 2.3, ww: 1.0, wh: 1.45, st: SUV_S, round: true, name: 'Villa Johanna' });
const JOHANNA2 = wood({ rgb: [222, 220, 172], trim: '#f6f4e8', rows: [1.1, 4.2], pitch: 2.3, ww: 1.0, wh: 1.45, st: SUV_S, round: true });
const MERE14 = wood({ rgb: [150, 96, 76], trim: '#f1e8d8', rows: [1.2, 4.4], pitch: 2.4, ww: 1.05, wh: 1.6, st: MERE_E, arch: true });

// the north half (batch 2)
const KARU = wood({ rgb: [224, 184, 88], trim: '#8a5a48', frame: '#f3eee2', rows: [1.2, 4.4], pitch: 2.4, ww: 1.05, wh: 1.6, st: SUP_E, veranda: true, vc: '#8a5a48', name: 'Karusselli' });
const HOODW = wood({ rgb: [184, 216, 192], trim: '#eef3ec', frame: '#6f9c7e', rows: [0.75], pitch: 2.6, ww: 1.05, wh: 1.3, st: SUP_E });   // (its LOD eaves are 2.7 m: low windows)
function hood(P, W) {                                               // mint boards below, brown boarded gables above, the shop's name
  if (W.foot > 1.6) {
    P.boards(0, P.y0, W.len, P.y1, [132, 92, 64], 0.16, true);
    dormer(P, W, { frame: '#eef3ec', glass: GLASS, T: true, surround: 0.1, sc: '#eef3ec', sill: 0.06 });
    return;
  }
  HOODW(P, W);
  if (faces(W, SUP_E) && W.len > 12) P.text('HØØD', W.len * 0.3, Math.min(2.7, W.eaves - 0.5), 0.55, '#2a2a2a', '700 %px Arial, sans-serif');
}
const S121 = wood({ rgb: [236, 228, 206], trim: '#7a5a44', frame: '#f4efe2', rows: [1.2, 4.4, 7.6], pitch: 2.3, ww: 1.0, wh: 1.6, st: SUP_E, loggia: true });
const S15 = wood({ rgb: [178, 190, 176], trim: '#f4f4ef', rows: [1.1, 4.1], pitch: 2.4, ww: 1.1, wh: 1.5, st: SUP_W });
const SAKSAD = wood({ rgb: [240, 238, 232], trim: '#d9a0a6', frame: '#d48f98', rows: [1.1], pitch: 2.4, ww: 1.0, wh: 1.5, st: [0.86, 0.52], name: 'Supelsaksad' });
const S3 = wood({ rgb: [176, 98, 78], trim: '#efe6d8', rows: [1.2, 4.4], pitch: 2.4, ww: 1.05, wh: 1.6, st: SUP_W });
const RATTA = wood({ rgb: [196, 140, 112], trim: '#e8d6c4', rows: [1.2, 4.6], pitch: 2.4, ww: 1.05, wh: 1.7, st: [0.98, -0.18], veranda: true, vc: '#e8e2d6', name: 'RATTARENT' });

// Tammsaare puiestee (batch 4): TS = a house on the north side looking south over the boulevard, TN = on the south side
const TS = [-0.42, 0.9], TN = [0.43, -0.9];
// modern render with storey-high glass in light frames
function glassy(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves);
    P.r(0, P.y0, len, P.y1, o.wall);
    if (W.foot > 1.6 || len < 2) return;
    P.r(0, P.y0, len, 0.4, '#7a7d82');
    const a = 0.5, b = len - 0.5;
    for (let y = 0.6; y + 2.2 < top - 0.2; y += 3.1) {
      P.grad(a, y, b, y + 2.4, '#9fb4c6', DGLASS);
      const k = Math.max(1, Math.round((b - a) / 1.4));
      for (let i = 0; i <= k; i++) { const x = a + ((b - a) * i) / k; P.r(x - 0.04, y, x + 0.04, y + 2.4, o.frame || '#d8dadc'); }
      P.r(a, y + 2.4, b, y + 2.62, o.wall);
    }
  };
}
const T2 = wood({ rgb: [214, 168, 72], trim: '#f3efe4', rows: [1.1, 4.2], pitch: 2.4, ww: 1.0, wh: 1.5, st: TS });
const T8 = func({ wall: '#c9c4bb', plinth: '#8f8b86', st: TS });
const T9 = wood({ rgb: [196, 214, 184], trim: '#f6f6f0', rows: [1.1, 4.1], pitch: 2.4, ww: 1.0, wh: 1.5, st: TN, veranda: true, vc: '#f2f2ec' });
const PEIKA = wood({ rgb: [232, 224, 204], trim: '#8a4a3c', frame: '#8a4a3c', rows: [0.9], pitch: 2.6, ww: 1.2, wh: 1.5, st: TN, name: 'Kaks Peika' });
const T111 = wood({ rgb: [238, 238, 234], trim: '#ffffff', frame: '#8a8f96', rows: [1.2, 4.4], pitch: 2.3, ww: 1.0, wh: 1.6, st: TN, loggia: true });
const T22 = glassy({ wall: '#f2f2f0' });
const T24 = wood({ rgb: [170, 172, 170], trim: '#f4f4f2', rows: [1.1, 4.2], pitch: 2.4, ww: 1.0, wh: 1.5, st: TS });
const T241 = glassy({ wall: '#eef0f2', frame: '#3c4a5c' });

// ------------------------------------------------------------------------------------------------ parts
// a run of fence from p to q: posts every `step`, `fill` draws the panel between two posts
function run(K, h, p, q, step, post, fill) {
  const l = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.round(l / step));
  for (let i = 0; i <= k; i++) {
    const x = p[0] + ((q[0] - p[0]) * i) / k, z = p[1] + ((q[1] - p[1]) * i) / k;
    post(x, z, h(x, z));
    if (i < k) fill([x, z], [p[0] + ((q[0] - p[0]) * (i + 1)) / k, p[1] + ((q[1] - p[1]) * (i + 1)) / k]);
  }
}
function picket(K, h, p, q, col, tall = 1.05, step = 2.4, postCol = col) {
  const yaw = Math.atan2(q[1] - p[1], q[0] - p[0]);
  run(K, h, p, q, step, (x, z, g) => K.box(x, z, g - 0.1, g + tall + 0.12, 0.1, 0.1, -yaw, postCol, postCol), (a, b) => {
    const ga = h(...a), gb = h(...b);
    for (const y of [0.3, tall - 0.25]) K.bar([a[0], ga + y, a[1]], [b[0], gb + y, b[1]], 0.04, col);
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.floor(l / 0.15);
    for (let j = 1; j < m; j++) { const f = j / m, x = a[0] + (b[0] - a[0]) * f, z = a[1] + (b[1] - a[1]) * f, g = h(x, z); K.box(x, z, g + 0.05, g + tall, 0.08, 0.022, -yaw, col, col); }
  });
}

function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // Supeluse 23: the low stone wall with black railings along Supeluse, its stone posts
  for (const [p, q] of [[[2840.6, 2904.3], [2821.5, 2934.9]]]) {
    const yaw = Math.atan2(q[1] - p[1], q[0] - p[0]);
    run(K, h, p, q, 5.2, (x, z, g) => K.box(x, z, g - 0.1, g + 1.85, 0.48, 0.48, -yaw, 0xd2cdc3, 0xe0dcd3), (a, b) => {
      const ga = h(...a), gb = h(...b);
      K.wall(a, b, Math.min(ga, gb) - 0.2, Math.min(ga, gb) + 0.62, 0x7a6e64); K.wall(b, a, Math.min(ga, gb) - 0.2, Math.min(ga, gb) + 0.62, 0x7a6e64);
      K.bar([a[0], ga + 0.66, a[1]], [b[0], gb + 0.66, b[1]], 0.3, 0x8a7e73);
      K.bar([a[0], ga + 1.55, a[1]], [b[0], gb + 1.55, b[1]], 0.035, 0x1f1f21);
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.floor(l / 0.16);
      for (let j = 1; j < m; j++) { const f = j / m; K.bar([a[0] + (b[0] - a[0]) * f, ga + 0.8, a[1] + (b[1] - a[1]) * f], [a[0] + (b[0] - a[0]) * f, ga + 1.62, a[1] + (b[1] - a[1]) * f], 0.022, 0x1f1f21); }
    });
  }
  yield;
  // Supeluse 21: white rendered posts and red-brown boards between them along the pavement
  {
    const p = [2926.9, 2766.1], q = [2909.0, 2795.1], yaw = Math.atan2(q[1] - p[1], q[0] - p[0]);
    run(K, h, p, q, 3.2, (x, z, g) => { K.box(x, z, g - 0.1, g + 1.55, 0.36, 0.36, -yaw, 0xefede8, 0xf6f5f1); }, (a, b) => {
      const ga = h(...a), gb = h(...b), g = Math.min(ga, gb);
      K.wall(a, b, g + 0.15, g + 1.25, 0x8e4f40); K.wall(b, a, g + 0.15, g + 1.25, 0x84493b);
      K.bar([a[0], ga + 1.28, a[1]], [b[0], gb + 1.28, b[1]], 0.06, 0x7c4436);
    });
  }
  yield;
  // Villa Johanna's pale picket fence along Suvituse; the white posts and mesh in front of Suvituse 5 and Sõprus
  picket(K, h, [2568.0, 2821.0], [2601.0, 2826.9], 0xe4e6c8, 1.1, 2.6, 0xd8dabb);
  for (const [p, q] of [[[2640.0, 2825.9], [2683.9, 2834.4]], [[2683.9, 2834.4], [2699.0, 2831.5]]]) {
    const yaw = Math.atan2(q[1] - p[1], q[0] - p[0]);
    run(K, h, p, q, 3.0, (x, z, g) => K.box(x, z, g - 0.1, g + 1.35, 0.42, 0.42, -yaw, 0xefeeea, 0xf6f5f2), (a, b) => {
      const ga = h(...a), gb = h(...b);
      K.wall(a, b, Math.min(ga, gb) - 0.1, Math.min(ga, gb) + 0.3, 0xdedcd6); K.wall(b, a, Math.min(ga, gb) - 0.1, Math.min(ga, gb) + 0.3, 0xdedcd6);
      for (const y of [0.32, 1.12]) K.bar([a[0], ga + y, a[1]], [b[0], gb + y, b[1]], 0.035, 0x6f7a72);
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.floor(l / 0.25);
      for (let j = 1; j < m; j++) { const f = j / m; K.bar([a[0] + (b[0] - a[0]) * f, ga + 0.32, a[1] + (b[1] - a[1]) * f], [a[0] + (b[0] - a[0]) * f, ga + 1.12, a[1] + (b[1] - a[1]) * f], 0.012, 0x7d8780); }
    });
  }
  yield;
  // Mere pst 14's white picket fence along Mere puiestee and round the corner into Suvituse
  picket(K, h, [2527.8, 2770.0], [2527.8, 2805.0], 0xf3f2ed, 1.2, 2.5);
  picket(K, h, [2527.8, 2805.0], [2558.0, 2810.4], 0xf3f2ed, 1.2, 2.5);
  yield;
  // the kiosk's picnic tables
  for (const [x, z, yaw] of [[2852.0, 2878.0, 0.53], [2849.6, 2873.4, 0.53]]) {
    const g = h(x, z), c = Math.cos(yaw), s = Math.sin(yaw);
    K.box(x, z, g + 0.72, g + 0.77, 1.9, 0.75, yaw, 0x8a6a4e, 0x9a7a5c);
    for (const o of [-0.62, 0.62]) K.box(x + s * o, z + c * o, g + 0.42, g + 0.46, 1.9, 0.28, yaw, 0x7d604a, 0x8d6e54);
    for (const d of [-0.75, 0.75]) K.box(x + c * d, z - s * d, g, g + 0.72, 0.08, 1.5, yaw, 0x5f4a3a);
  }
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 500; group.add(mesh); }
}

// the white picket fences in front of Supeluse 3 and Supeluse 1
function* partsNorth(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  picket(K, h, [3045.6, 2573.1], [3055.9, 2555.9], 0xf3f2ed, 1.1, 2.4);
  picket(K, h, [3069.6, 2496.6], [3073.4, 2517.2], 0xf3f2ed, 1.1, 2.4);
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 500; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, base, x, z, r, only) => ({ name, sec: SQ, base, at: [x, z], r, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const F6 = (...a) => ({ ...F(...a), sec: '6_5' });
const F66 = (...a) => ({ ...F(...a), sec: '6_6' });
const SITES = [
  { name: 'supeluse 21-26', ppm: 14, at: [2915, 2790], need: [[2924, 2839], [2963, 2800], [2892, 2775]], build: parts, fronts: [
    F('supeluse 26', 226, 2924, 2839, 26, S26),
    F('supeluse 24', 257, 2937, 2813, 12, S24),
    F('supeluse 22', 271, 2963, 2800, 32, S22),
    F('supeluse 21', 212, 2892, 2775, 22, halftimber),
    F('supeluse 17', 273, 2924, 2736, 20, S17),
    F('supeluse 19/2', 264, 2912, 2748, 9, S192),
    F('supeluse 19/1', 274, 2919, 2760, 11, S191),
  ] },
  { name: 'supeluse 23', ppm: 14, at: [2800, 2890], need: [[2806, 2911], [2718, 2895]], fronts: [
    F('supeluse 23', 196, 2806, 2911, 19, S23),
    F('kiosk', 202, 2842, 2886, 10, kiosk),
    F('garages', 197, 2809, 2892, 17, garages),
    // (the Wasa is Blender's: marksplan.js; painted for a page without)
    ...(PRN_PREVIEW ? [] : [F('wasa', 223, 2718, 2895, 40, wasa),
      F('wasa 14/1', 235, 2721, 2906, 11, wasaWood), F('wasa 14/2', 235, 2727, 2925, 13, wasaWood), F('wasa 14/3', 232, 2738, 2910, 11, wasaWood)]),
  ] },
  { name: 'suvituse west', ppm: 14, at: [2610, 2820], need: [[2546, 2788], [2692, 2814]], fronts: [
    F('suvituse 5', 184, 2652, 2812, 14, SUV5),
    F('sopruse', 175, 2692, 2814, 16, SOPRUS),
    F('villa johanna', 161, 2579, 2837, 10, JOHANNA), F('villa johanna wing', 164, 2591, 2838, 10, JOHANNA2),
    F('mere 14', 160, 2546, 2788, 19, MERE14),
  ] },
  { name: 'supeluse north', ppm: 14, at: [3020, 2610], need: [[2936, 2730], [3057, 2507]], build: partsNorth, fronts: [
    F('karusselli', 322, 3039, 2628, 13, KARU),
    F('supeluse 14', 328, 3016, 2676, 18, hood),
    F('supeluse 12/1', 341, 3034, 2652, 15, S121),
    F('supeluse 15', 279, 2936, 2730, 12, S15),
    F('supelsaksad', 320, 3026, 2584, 11, SAKSAD),
    F6('supeluse 3', 299, 3041, 2558, 14, S3),
    F6('supeluse 1', 318, 3057, 2507, 13, RATTA),
  ] },
  { name: 'tammsaare west', ppm: 14, at: [3025, 2900], need: [[2936, 2861], [3115, 2948]], fronts: [
    F('tammsaare 2', 239, 2936, 2861, 12, T2),
    F6('tammsaare 8', 244, 3115, 2948, 12, T8),
  ] },
  { name: 'tammsaare 9-11', ppm: 14, at: [3240, 3085], need: [[3208, 3067], [3263, 3100]], fronts: [
    F66('tammsaare 9', 227, 3208, 3067, 13, T9),
    F66('kaks peika', 214, 3245, 3079, 16, PEIKA),
    F66('tammsaare 11/1', 192, 3263, 3100, 18, T111),
  ] },
  { name: 'tammsaare 22-24', ppm: 14, at: [3460, 3100], need: [[3379, 3070], [3548, 3133]], fronts: [
    F66('tammsaare 22', 235, 3379, 3070, 10, T22),
    F66('tammsaare 24', 201, 3523, 3127, 14, T24),
    F66('tammsaare 24 hotel', 205, 3548, 3133, 16, T241),
  ] },
];

export function createSupeluse(scene, world, { shadows = true } = {}) {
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
        if (s.fronts) skinHouses(world, group, s.fronts, { label: 'prn ' + s.name, shadows, ppm: s.ppm || 14, far: s.ppm || 14 });
        if (s.build) jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
