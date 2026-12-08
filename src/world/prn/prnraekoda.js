// Pärnu old town, batch 2 (Martin, 8 Dec 2026, kaardista): the town hall corner of Nikolai, Uus and Malmö, from his Street
// View shots (Sept 2023, Sept 2024, July 2014) and the Land Board's oblique air photos of May 2024 (measured, never pasted):
//   - the town hall: the classical house of 1797 to Uus, pale yellow with white pilasters, the pediment over the middle and
//     the door between two lanterns; the Art Nouveau wing of 1911 to Nikolai and Malmö in grey rough render, its stepped
//     gable over the great arch, the arched loggia, the door under the two flags, the ivy on its Malmö side;
//   - Uus 6's little half-timbered house at the square: white timbers on the red gable, red boards, the white door up steps;
//   - Malmö 19: yellow render below, the zinc-clad top storeys with their deep balconies;
//   - Nikolai 8 on the Uus corner in dark red boards; Nikolai 10, white Art Nouveau with its arched loggias and green door;
//     Nikolai 12 in pale yellow;
//   - Nikolai 7 to Nikolai: warm yellow, the oriel on its north corner (its Rüütli front and the Apotheka turret: ruutli.js).
// Walls are painted a wall at a time through skinHouses (13 to 15 px a metre), the flags, steps and the oriel in one
// plain-colour mesh, when the car comes within 420 m. Window counts are fitted to each wall (guessed where no shot shows
// the wall). No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 480, base: 524, base: 518, base: 446, base: 492, base: 493)
const GLASS = '#55657a';
const TILE = 0xa0604c;

export function prnRaekodaWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '5_4', 2400, 1760, [
    e(480, 2894, 2044, 0xefe3ac, 0x8d9196, 12),           // the town hall's classical house
    e(480, 2890, 2022, 0xa9a7a0, TILE, 12),               // its Art Nouveau wing
    e(480, 2902, 2028, 0xa9a7a0, TILE, 8),
    e(524, 2947, 2031, 0x9a4538, 0x6f5a52, 8),            // Uus 6, the half-timbered house
    e(518, 2957, 2020, 0xe9cf86, 0xa6aaae, 14),           // Malmö 19
    e(446, 2923, 2062, 0x8e3f34, 0x7a5a50, 12),           // Nikolai 8
    e(492, 2925, 2078, 0xeef0ec, 0x8d9196, 8),            // Nikolai 10
    e(493, 2926, 2090, 0xeee2b4, 0x8a5a4c, 9),            // Nikolai 12
    e(480, 2900, 2090, 0xe9cf7a, 0x8d9196, 16),           // Nikolai 7
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// the town hall: the classical house (z > 2035.5) and the Art Nouveau wing
function raekoda(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [, mz] = W.mid, raised = W.foot > 1.6;
  const classical = mz > 2036 || (W.nz > 0.9 && mz > 2034);
  if (classical) {
    P.r(0, P.y0, len, P.y1, '#efe3ac'); P.weather(0, P.y0, len, P.y1, 0.1, 480);
    if (raised) return;
    P.r(0, P.y0, len, 0.8, '#e9e4d6');
    const m = n(len - 1, 3.1);
    for (let k = 0; k <= m; k++) { const x = 0.35 + (k * (len - 0.7)) / m; P.r(x - 0.3, 0.8, x + 0.3, top - 0.6, '#f7f3e6'); P.r(x - 0.38, top - 1.0, x + 0.38, top - 0.6, '#f7f3e6'); }
    for (let k = 0; k < m; k++) {
      const x = 0.35 + ((k + 0.5) * (len - 0.7)) / m;
      for (let y = 1.4; y + 2.0 < top - 0.9; y += 3.5) P.win(x - 0.6, y, x + 0.6, y + 2.0, { frame: '#f7f3e6', glass: GLASS, bars: 1, rails: 2, surround: 0.12, sc: '#f7f3e6', hood: y > 3 ? 0 : 0.15, sill: 0.08 });
    }
    P.r(0, 3.85, len, 4.05, '#f7f3e6');
    P.r(0, top - 0.6, len, top, '#f7f3e6');
    if (W.nz > 0.9 && len > 18) {                                          // the front to Uus: pediment, door, lanterns
      const c = len / 2;
      P.poly([[c - 4.6, top], [c + 4.6, top], [c, Math.min(P.y1, top + 2.2)]], '#f7f3e6');
      P.poly([[c - 3.9, top + 0.15], [c + 3.9, top + 0.15], [c, Math.min(P.y1, top + 2.2) - 0.35]], '#efe3ac');
      P.r(c - 1.1, 0.8, c + 1.1, 3.4, '#f7f3e6');
      P.door(c - 0.8, c + 0.8, 3.0, '#7a3e34', { frame: '#f7f3e6', panels: 3, light: 0.6 });
      for (const s of [-1.6, 1.6]) { P.r(c + s - 0.04, 2.2, c + s + 0.04, 2.9, '#2e2a28'); P.r(c + s - 0.18, 2.9, c + s + 0.18, 3.4, '#3a3634'); P.r(c + s - 0.12, 2.95, c + s + 0.12, 3.3, '#f0e2b8'); }
    }
    return;
  }
  // the Art Nouveau wing: grey rough render, windows in threes between stone mullions. (Its front to Nikolai is two
  // planes in the map's block, a low one and the rest set back 0.8 m: both are painted from the ground line, each
  // shows its own part; places on it are given in world z.)
  P.r(0, P.y0, len, P.y1, '#a9a7a0'); P.weather(0, P.y0, len, P.y1, 0.45, 1911);
  if (raised && W.nx < 0.9) {
    if (P.y1 - W.foot > 2.2 && len > 2.2) { P.r(len / 2 - 0.5, W.foot + 0.8, len / 2 + 0.5, W.foot + 2.0, '#8f8d86'); P.win(len / 2 - 0.4, W.foot + 0.9, len / 2 + 0.4, W.foot + 1.9, { frame: '#e9e6de', glass: GLASS, bars: 1, sill: 0 }); }
    return;
  }
  P.r(0, P.y0, len, 1.0, '#8f8d86');
  const threes = (x, y) => { for (const d of [-0.75, 0, 0.75]) P.win(x + d - 0.3, y, x + d + 0.3, y + 1.8, { frame: '#e9e6de', glass: GLASS, bars: 0, rails: 1, sill: 0.06 }); P.r(x - 1.15, y - 0.25, x + 1.15, y - 0.1, '#8f8d86'); };
  if (W.nz < -0.9) {                                                       // to Malmö: ivy over the west half
    const m = n(len - 1, 4.2);
    for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; for (let y = 1.6; y + 1.8 < top - 0.8; y += 3.8) threes(x, y); }
    for (let k = 0; k < 140; k++) { const x = (Math.sin(k * 12.9898) * 0.5 + 0.5) * len * 0.55, y = (Math.sin(k * 78.233) * 0.5 + 0.5) * Math.min(top, 7); P.arc(x, y, 0.35 + (k % 5) * 0.08, k % 3 ? '#5c7a4a' : '#6e8c56'); }
    return;
  }
  if (W.nx > 0.9) {                                                        // to Nikolai: the arch, the loggia, the door
    const at = (z) => (2907 - W.a[0]) * W.ux + (z - W.a[1]) * W.uz;
    const a = at(2017.2), d = at(2023.6);
    for (const z of [2027.0, 2031.0]) { const x = at(z); if (x > 1 && x < len - 1) for (let y = 1.6; y + 1.8 < top - 0.8; y += 3.8) threes(x, y); }
    P.r(a - 2.4, 0, a + 2.4, 3.4, '#8f8d86'); P.arc(a, 3.4, 2.4, '#8f8d86', Math.PI, Math.PI * 2);
    P.r(a - 2.0, 0, a + 2.0, 3.4, '#4a4744'); P.arc(a, 3.4, 2.0, '#4a4744', Math.PI, Math.PI * 2);
    P.r(a - 1.6, 7.0, a + 1.6, 9.0, '#8f8d86'); P.arc(a, 9.0, 1.6, '#8f8d86', Math.PI, Math.PI * 2);
    P.r(a - 1.3, 7.0, a + 1.3, 9.0, '#55524e'); P.arc(a, 9.0, 1.3, '#55524e', Math.PI, Math.PI * 2);
    P.r(a - 1.3, 7.0, a + 1.3, 7.9, '#a9a7a0'); for (let b = -1.2; b <= 1.2; b += 0.3) P.r(a + b - 0.04, 7.0, a + b + 0.04, 7.9, '#8f8d86');
    for (const y of [12.0, 14.6]) threes(a, y);
    P.r(d - 1.0, 0.4, d + 1.0, 3.0, '#8f8d86'); P.arc(d, 3.0, 1.0, '#8f8d86', Math.PI, Math.PI * 2);
    P.door(d - 0.7, d + 0.7, 2.7, '#4f6a58', { frame: '#8f8d86', panels: 3, light: 0.5 });
    P.r(d - 0.55, 3.25, d + 0.55, 3.75, '#e9e6de'); P.arc(d, 3.5, 0.22, '#3d6a9a');
    threes(d, 5.4);
  }
}

// Uus 6: the half-timbered gable to the south, red boards, the white door up its steps
function fachwerk(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [154, 69, 56], 0.16);
  P.r(0, P.y0, len, 0.5, '#8a8580');
  if (W.nz > 0.9) {                                                        // the gable: white timbers over red
    for (let x = 0.1; x < len; x += 1.1) P.r(x, 0.5, x + 0.16, P.y1, '#f2efe8');
    for (let y = 0.5; y < P.y1; y += 1.4) P.r(0, y, len, y + 0.16, '#f2efe8');
    for (let x = 0.1; x + 1.1 < len; x += 2.2) for (let y = top; y + 1.4 < P.y1; y += 1.4) P.line(x, y, x + 1.1, y + 1.4, '#f2efe8', 0.12);
    for (const f of [0.3, 0.7]) { const x = len * f; P.win(x - 0.45, 1.2, x + 0.45, 2.5, { frame: '#f6f3ec', glass: GLASS, T: true, sill: 0.05 }); if (P.y1 > top + 1.6) P.win(x - 0.35, top + 0.5, x + 0.35, top + 1.5, { frame: '#f6f3ec', glass: GLASS, bars: 1, sill: 0.04 }); }
    return;
  }
  const m = n(len - 1, 2.4);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    if (k === 1 && W.nx < -0.9) { P.door(x - 0.5, x + 0.5, 2.6, '#f2efe8', { frame: '#f2efe8', panels: 3, light: 0.5 }); continue; }
    P.win(x - 0.5, 1.4, x + 0.5, 2.8, { frame: '#f6f3ec', glass: GLASS, T: true, surround: 0.1, sc: '#f2efe8', sill: 0.06 });
  }
}

// Malmö 19: yellow render, the zinc-clad top storeys, deep balconies
function malmo19(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, zinc = 7.0;
  P.r(0, P.y0, len, P.y1, '#e9cf86');
  P.r(0, Math.max(P.y0, zinc), len, P.y1, '#b9bdc0');
  for (let x = 0.25; x < len; x += 0.5) P.r(x, Math.max(P.y0, zinc), x + 0.03, P.y1, '#a3a7aa');
  if (raised && W.foot > zinc) { if (len > 2) P.win(len / 2 - 0.6, W.foot + 0.5, len / 2 + 0.6, Math.min(P.y1 - 0.3, W.foot + 2.2), { frame: '#6d7276', glass: GLASS, bars: 1, sill: 0 }); return; }
  P.r(0, P.y0, len, 0.5, '#8c8a84');
  const m = n(len - 1, 3.0);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    P.win(x - 0.8, 0.8, x + 0.8, 2.9, { frame: '#5f6468', glass: GLASS, bars: 1, sill: 0.04 });
    if (top > 6) P.win(x - 0.6, 4.0, x + 0.6, 5.8, { frame: '#f2efe8', glass: GLASS, bars: 1, sill: 0.05 });
    for (let y = zinc + 0.6; y + 2.2 < top; y += 3.1) {
      if (k % 2 === 0) { P.r(x - 1.2, y - 0.3, x + 1.2, y + 2.4, '#4c5256'); P.r(x - 1.25, y - 0.35, x + 1.25, y + 0.75, 'rgba(200,214,222,0.55)'); P.r(x - 1.25, y + 0.72, x + 1.25, y + 0.78, '#d8dcde'); }
      else P.win(x - 0.55, y, x + 0.55, y + 1.7, { frame: '#6d7276', glass: GLASS, bars: 1, sill: 0.04 });
    }
  }
}

// a board house in dark red (Nikolai 8): white frames
function nik8(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [142, 63, 52], 0.15);
  P.r(0, P.y0, len, 0.55, '#7e7a76');
  P.r(0, 0.55, 0.15, top, '#e9e2d6'); P.r(len - 0.15, 0.55, len, top, '#e9e2d6');
  if (raised) return;
  const m = n(len - 1, 2.3);
  for (const y of top > 5.6 ? [1.1, 4.0] : [1.1]) for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.5, y, x + 0.5, y + 1.5, { frame: '#f4f1ea', glass: GLASS, T: true, surround: 0.1, sc: '#e9e2d6', sill: 0.06 }); }
  if (P.y1 > top + 1.8 && len < 12) P.win(len / 2 - 0.45, top + 0.6, len / 2 + 0.45, top + 1.8, { frame: '#f4f1ea', glass: GLASS, bars: 1, sill: 0.04 });
}

// Nikolai 10: white Art Nouveau, arched loggias with iron railings, the green door, the gable's oculus
function nik10(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#eef0ec'); P.weather(0, P.y0, len, P.y1, 0.12, 10);
  if (raised) return;
  P.r(0, P.y0, len, 0.9, '#c9cbc6');
  const m = n(len - 1, 2.6);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m, mid = k === Math.floor(m / 2);
    if (mid && W.nx < -0.9) { P.door(x - 0.6, x + 0.6, 2.6, '#4f7a62', { frame: '#f6f7f4', panels: 3, light: 0.6 }); }
    else P.win(x - 0.55, 1.4, x + 0.55, 3.0, { frame: '#f6f7f4', glass: GLASS, T: true, surround: 0.12, sc: '#fafbf8', sill: 0.07 });
    for (const y of [4.4, 7.6]) {
      if (y + 2 > top) continue;
      if (mid) {                                                           // the loggia
        P.r(x - 0.9, y - 0.2, x + 0.9, y + 2.1, '#fafbf8'); P.arc(x, y + 2.1, 0.9, '#fafbf8', Math.PI, Math.PI * 2);
        P.r(x - 0.7, y, x + 0.7, y + 2.1, '#46525e'); P.arc(x, y + 2.1, 0.7, '#46525e', Math.PI, Math.PI * 2);
        for (let b = -0.65; b <= 0.65; b += 0.13) P.r(x + b - 0.015, y, x + b + 0.015, y + 0.9, '#2e3236');
        P.r(x - 0.72, y + 0.88, x + 0.72, y + 0.94, '#2e3236');
      } else P.win(x - 0.5, y, x + 0.5, y + 1.7, { frame: '#f6f7f4', glass: GLASS, T: true, surround: 0.12, sc: '#fafbf8', hood: 0.12, sill: 0.07 });
    }
  }
  P.r(0, top - 0.45, len, top, '#fafbf8');
  if (P.y1 > top + 2.5 && len < 14) { P.arc(len / 2, top + 1.6, 0.5, '#fafbf8'); P.arc(len / 2, top + 1.6, 0.36, GLASS); }
}

// plain plaster, framed windows (Nikolai 12; Nikolai 7 to Nikolai)
function plaster(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
    P.r(0, P.y0, len, P.y1, o.wall); P.weather(0, P.y0, len, P.y1, 0.12, Math.round(W.mid[1]));
    if (raised) return;
    P.r(0, P.y0, len, 0.7, o.plinth || '#a9a399');
    const m = n(len - 1, o.pitch || 2.6);
    for (let y = 1.2; y + 1.7 < top - 0.4; y += 3.2) for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.55, y, x + 0.55, y + 1.7, { frame: '#f6f3ec', glass: GLASS, T: true, surround: 0.12, sc: o.trim, sill: 0.07 }); }
    P.r(0, top - 0.45, len, top, o.trim);
    if (o.oriel && W.nx > 0.9 && len > 20) { const x = len - 2.2; P.r(x - 1.3, 3.6, x + 1.3, top - 0.6, '#ddc070'); P.r(x - 1.3, 3.6, x - 1.15, top - 0.6, o.trim); P.r(x + 1.15, 3.6, x + 1.3, top - 0.6, o.trim); }
  };
}
const N12 = plaster({ wall: '#eee2b4', trim: '#f8f2de' });
const N7 = plaster({ wall: '#e9cf7a', trim: '#f8f0d8', oriel: true, pitch: 2.4 });

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the two flags over the town hall's door on Nikolai: the Estonian blue, black and white, Pärnu's blue and yellow
  const dz = 2023.6, dx = 2908.0;
  const g = h(dx + 1, dz);
  [[-0.75, [0x3a75c4, 0x222222, 0xf4f4f4]], [0.75, [0x3a6fb8, 0xf0c93a, 0x3a6fb8]]].forEach(([o, cols]) => {
    const z0 = dz + o, x1 = dx + 1.5, y0 = g + 3.5, y1 = y0 + 0.8;
    K.bar([dx, y0, z0], [x1, y1, z0], 0.05, 0x6a6560);
    for (let b = 0; b < 3; b++) K.box(dx + 0.85, z0, y1 - 0.08 - (b + 1) * 0.3, y1 - 0.08 - b * 0.3, 1.2, 0.03, 0, cols[b], cols[b]);
  });
  // steps up to Uus 6's door
  { const x = 2943.6, z = 2030.4, gg = h(x - 1, z); for (let s = 0; s < 3; s++) K.box(x - 0.45 - s * 0.3, z, gg - 0.2, gg + 0.2 + s * 0.18, 0.6, 1.4, Math.PI / 2 - 0.09, 0x8f8a84); }
  yield;
  // Nikolai 7's oriel on its north corner to Nikolai: a box out over the pavement, a little hipped roof
  { const x = 2909.3, z = 2074.3, gg = h(x, z); K.box(x + 0.45, z, gg + 3.6, gg + 9.4, 2.6, 0.9, Math.PI / 2 - 0.095, 0xddc070); K.box(x + 0.45, z, gg + 9.4, gg + 9.7, 2.9, 1.2, Math.PI / 2 - 0.095, 0xf8f0d8); }
  // and its oriel turret on the Rüütli corner, grey-green under a green cap (Martin's shot of July 2014)
  { const x = 2913.6, z = 2117.5, gg = h(x, z); K.post(x, z, gg + 3.6, gg + 4.0, 0.5, 0xb8bcb4, 6, 1.5); K.post(x, z, gg + 4.0, gg + 10.0, 1.5, 0x9aa69c, 6); K.post(x, z, gg + 10.0, gg + 10.3, 1.65, 0xeeeee8, 6); K.post(x, z, gg + 10.3, gg + 11.6, 1.5, 0x5f7f6a, 6, 0.25); K.post(x, z, gg + 11.6, gg + 12.2, 0.05, 0x4a4a48, 4); }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 500; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'raekoda', ppm: 14, at: [2915, 2045], need: [[2894, 2032], [2950, 2030], [2924, 2080]], build: parts, fronts: [
    F('town hall', '5_4', 480, 2894, 2032, 24, raekoda, (x, z) => z < 2052),
    F('uus 6', '5_4', 524, 2947, 2031, 9, fachwerk),
    F('malmo 19', '5_4', 518, 2957, 2020, 16, malmo19, (x, z) => x < 2950 || z > 2029),
    F('nikolai 8', '5_4', 446, 2923, 2062, 11, nik8, (x, z) => x < 2918 || z < 2056),
    F('nikolai 10', '5_4', 492, 2924, 2078, 9, nik10, (x, z) => z < 2084.6 && (x < 2919.5 || z < 2073.6)),
    F('nikolai 12', '5_4', 493, 2925, 2090, 9, N12, (x) => x < 2921),
    F('nikolai 7', '5_4', 480, 2911, 2094, 24, N7, (x, z) => x > 2908.5 && z > 2070),
  ] },
];

export function createPrnRaekoda(scene, world, { shadows = true } = {}) {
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
