// Rüütli tänav, Pärnu's walking street (Martin, 5 Dec 2026: "high definition replicas of the top10"): every house
// front from the court house at the park (19) to the corner of Hospidali (40, 43), house by house in its own colour,
// from the Land Board's oblique air photos of May 2024 (measured, never pasted). The map's own blocks keep their shapes;
// each street front gets a painted wall: the shop floor with its big panes and doors, the rows of windows above,
// belt and cornice, and what marks the house out (the court house's balcony, the Mohr house's pedimented door, the dark
// functionalist block's window bands, the yellow house's awnings). Roofs take their real colours, tile red or tin grey.
// Colours and floors are read off the photos; window counts and door places are fitted to each wall's length (guessed).
//
// Freeze frames: the fronts are painted a wall at a time in the work queue (skinHouses, 18 pixels a metre), when the
// car comes within 420 m. No street name anywhere.
import * as THREE from 'three';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';

const TILE = 0xb0705e, TIN = 0xb4bac0, DARK = 0x6a6d74, BROWN = 0x8a6252;
const GLASS = '#58677a';

// what a front is made of: wall colour, trim, floors above the shop floor, shop (frame colour, band colour) or none
// [name, square, base, x from, x to, z of the front, side (1: faces south, the north row), roof, style]
const HOUSES = [
  ['nik7', '5_4', 480, 2874.5, 2914.3, 2117.1, 1, TIN, { wall: '#e9cf7a', trim: '#f8f0d8', floors: 2, shop: { frame: '#4f7d6a', band: '#f4f1ea' }, win: { w: 1.2, h: 1.6, pitch: 2.5, surround: 0.1 }, extra: apotheka }],     // (yellow with the Apotheka on its corner: Martin's Street View shot of July 2014, 8 Dec)
  ['r16', '5_4', 492, 2921.0, 2947.2, 2112.9, 1, BROWN, { wall: '#ecd98c', trim: '#f6f1e2', floors: 1, shop: { frame: '#f3efe4', band: null }, win: { w: 1.05, h: 1.65, pitch: 2.4, surround: 0.1 } }],
  ['r18', '5_4', 507, 2947.2, 2963.3, 2113.0, 1, TILE, { brick: [150, 76, 58], trim: '#9c5a46', floors: 1, shop: { frame: '#4a3a32', band: null }, win: { w: 1.0, h: 1.6, pitch: 2.3, frame: '#efe9dc' }, extra: nikkolo }],     // (red brick, the shop's sign and the flowered balcony: Martin's shot of Aug 2018)
  ['r20', '5_4', 515, 2963.3, 2970.2, 2110.5, 1, TILE, { boards: [214, 212, 204], trim: '#f2f1ec', floors: 1, shop: { frame: '#5a5e64', band: null }, win: { w: 0.95, h: 1.5, pitch: 2.1, frame: '#f4f2ec' } }],     // (pale boards: the shot of Aug 2018)
  ['r22', '5_4', 514, 2973.0, 2985.7, 2110.2, 1, DARK, { boards: [158, 154, 146], trim: '#c9c6bf', floors: 1, win: { w: 0.95, h: 1.45, pitch: 2.2, frame: '#e4e1d9' }, g: 3.0 }],
  ['r24', '5_4', 511, 2985.7, 3000.9, 2107.2, 1, 0x8d99a6, { wall: '#aed4d0', trim: '#f2f1ea', floors: 1, shop: { frame: '#a8605a', band: '#b9736b' }, win: { w: 1.0, h: 1.6, pitch: 2.2, surround: 0.1 } }],
  ['r26', '5_4', 504, 3000.9, 3020.9, 2108.9, 1, TILE, { wall: '#f3f2ee', trim: '#dcdad2', floors: 1, shop: { frame: '#f4f2ec', band: null }, win: { w: 1.05, h: 1.7, pitch: 2.4, surround: 0.1, hood: 0.14 }, extra: pediment }],
  ['r28', '6_4', 485, 3028.6, 3051.2, 2105.4, 1, TIN, { wall: '#d9dcdb', trim: '#f4f5f3', floors: 2, shop: { frame: '#a6a49c', band: '#eceeec' }, win: { w: 1.1, h: 1.75, pitch: 2.4, surround: 0.12, hood: 0.16 }, belt: true, extra: marat }],     // (light grey, the Marat shop: the shot of Aug 2018)
  ['r30', '6_4', 522, 3051.4, 3075.7, 2099.8, 1, DARK, { wall: '#ece3c8', trim: '#f6f1e2', floors: 1, shop: { frame: '#f1ede2', band: null }, win: { w: 1.0, h: 1.5, pitch: 2.4 } }],
  ['r32', '6_4', 495, 3086.1, 3096.5, 2098.6, 1, TILE, { wall: '#eec3bd', trim: '#f8eeea', floors: 1, shop: { frame: '#8a5a54', band: '#f4dcd7' }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 } }],
  ['r34', '6_4', 538, 3097.0, 3106.5, 2099.4, 1, TIN, { wall: '#cfdde6', trim: '#f2f4f5', floors: 1, shop: { frame: '#5c6a78', band: '#e6edf1' }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 } }],
  ['r36', '6_4', 503, 3106.9, 3118.4, 2098.4, 1, TILE, { wall: '#f0e7d0', trim: '#faf6ea', floors: 1, shop: { frame: '#6d5a48', band: null }, win: { w: 1.05, h: 1.65, pitch: 2.3, surround: 0.12, hood: 0.14 }, extra: bay }],
  ['r38', '6_4', 525, 3118.8, 3148.1, 2094.0, 1, TILE, { wall: '#eed58a', trim: '#f8f2de', floors: 1, shop: { frame: '#4c4a48', band: null }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 }, extra: ephesus }],
  ['r40', '6_4', 489, 3161.0, 3198.1, 2088.1, 1, TILE, { wall: '#ecd2cc', trim: '#f8f6f2', floors: 1, arch: true, win: { w: 1.1, h: 1.8, pitch: 2.6, surround: 0.12 }, belt: true, extra: pediment }],     // (pink, white trim, the pediment with its oculus: the shot of June 2026; its other sides: ruutlieast.js)
  ['r19', '5_4', 433, 2814.2, 2845.6, 2135.2, -1, TIN, { wall: '#dfe1e4', trim: '#f4f5f6', floors: 1, arch: true, win: { w: 1.1, h: 1.9, pitch: 2.5, surround: 0.14, hood: 0.18 }, belt: true, g: 4.0, extra: balcony }],
  ['r21', '5_4', 433, 2846.4, 2851.6, 2134.7, -1, TILE, { wall: '#e9b4b4', trim: '#f6e6e4', floors: 1, win: { w: 0.95, h: 1.6, pitch: 2.2, surround: 0.1 } }],
  ['r23', '5_4', 478, 2854.6, 2875.1, 2130.9, -1, TILE, { wall: '#f4f3f0', trim: '#dedcd6', floors: 1, win: { w: 1.05, h: 1.7, pitch: 2.5, surround: 0.1 }, belt: true, extra: mohr }],
  ['r25a', '5_4', 478, 2875.5, 2886.3, 2129.6, -1, DARK, { wall: '#c9dcc0', trim: '#f1f4ec', floors: 1, shop: { frame: '#f1f1ea', band: null }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 } }],
  ['r25b', '5_4', 482, 2886.3, 2897.1, 2128.7, -1, TILE, { wall: '#efd77a', trim: '#f8f2dc', floors: 1, shop: { frame: '#f1efe4', band: null }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 } }],
  ['nik9', '5_4', 347, 2903.9, 2916.1, 2127.7, -1, TIN, { wall: '#efe8c8', trim: '#e2dab8', floors: 3, shop: { frame: '#5b5f66', band: '#e2dab8' }, win: { w: 1.5, h: 1.5, pitch: 3.0, frame: '#eceae2', bars: 2 } }],
  ['r27', '5_4', 482, 2926.2, 2951.2, 2125.0, -1, BROWN, { wall: '#f1ead6', trim: '#faf7ec', floors: 2, shop: { frame: '#5c4a3c', band: '#e6dcc2' }, win: { w: 1.05, h: 1.7, pitch: 2.3, surround: 0.12, hood: 0.15 }, belt: true }],
  ['r29', '5_4', 478, 2951.2, 2969.7, 2122.5, -1, BROWN, { wall: '#e8bfb6', trim: '#f6e9e5', floors: 1, shop: { frame: '#7c4f48', band: '#f1d9d3' }, win: { w: 1.0, h: 1.6, pitch: 2.3, surround: 0.1 } }],
  ['r31', '5_4', 509, 2970.3, 2989.0, 2122.7, -1, DARK, { wall: '#f0d0b4', trim: '#faf3ea', floors: 1, shop: { frame: '#9a4a44', band: null }, win: { w: 1.05, h: 1.65, pitch: 2.3, surround: 0.12 }, extra: bay }],     // (peach, the white glazed oriel over the door: the shots of Aug 2018; the oriel itself: ruutlieast.js)
  ['r33', '5_4', 484, 2995.8, 3013.3, 2118.5, -1, BROWN, { wall: '#ecd592', trim: '#f7f1dc', floors: 1, shop: { frame: '#6a4b3a', band: null }, win: { w: 0.95, h: 1.4, pitch: 2.3 }, g: 3.0 }],
  ['r37', '5_4', 492, 3024.8, 3051.3, 2116.5, -1, TIN, { wall: '#74777d', trim: '#8b8e94', floors: 2, shop: { frame: '#2f3136', band: '#5b5e64' }, bands: true, win: { w: 1.7, h: 1.4, pitch: 2.3 } }],
  ['r39', '6_4', 456, 3051.3, 3076.1, 2114.6, -1, TIN, { wall: '#d5d6d8', trim: '#ecedee', floors: 2, shop: { frame: '#50545b', band: '#c4c6c9' }, win: { w: 1.2, h: 1.6, pitch: 2.5, surround: 0.08 } }],
  ['r41', '6_4', 495, 3085.8, 3113.4, 2110.3, -1, TILE, { boards: [226, 207, 158], trim: '#f4ecd6', floors: 1, shop: { frame: '#45604f', band: '#5a7765' }, win: { w: 1.0, h: 1.6, pitch: 2.2, frame: '#f4f0e4', surround: 0.1 } }],
  ['r43a', '6_4', 495, 3113.4, 3131.0, 2110.1, -1, TILE, { wall: '#f0c6c0', trim: '#faeeeb', floors: 2, shop: { frame: '#8c5c56', band: '#f6dfdb' }, win: { w: 1.05, h: 1.7, pitch: 2.3, surround: 0.12, hood: 0.15 } }],
  ['r43b', '6_4', 507, 3131.0, 3146.0, 2106.7, -1, TILE, { brick: [196, 160, 106], trim: '#b0503c', floors: 1, shop: { frame: '#3a3634', band: null }, win: { w: 1.1, h: 1.6, pitch: 2.3, frame: '#f2efe6' }, extra: vova }],     // (buff brick with red bands, the round corner to Hommiku: the shots of May 2023)
];
const hex = (s) => parseInt(s.slice(1), 16);
const rgb = (a) => (a[0] << 16) | (a[1] << 8) | a[2];
const SQ = { '5_4': [2400, 1760], '6_4': [3040, 1760] };

export function ruutliWalls(walls) {
  for (const key of Object.keys(SQ)) {
    const list = [];
    for (const [, sec, base, x0, x1, z, side, roof, o] of HOUSES) {
      if (sec !== key) continue;
      const wall = o.wall ? hex(o.wall) : rgb(o.brick || o.boards);
      for (let x = x0 + 4; x < x1; x += 9) for (const d of [5, 14]) list.push({ base, x, z: z - side * d, wall, roof, reach: 12 });
    }
    addHouseColours(walls, key, SQ[key][0], SQ[key][1], list);
  }
}

// ------------------------------------------------------------------------------------------------ the fronts
function front(P, W, o) {
  const len = W.len, top = Math.min(P.y1, W.eaves), g = o.g ?? 3.5, w = o.win, trim = o.trim;
  if (o.brick) P.brick(0, P.y0, len, P.y1, o.brick, 515);
  else if (o.boards) P.boards(0, P.y0, len, P.y1, o.boards, 0.14, false);
  else P.r(0, P.y0, len, P.y1, o.wall);
  P.weather(0, P.y0, len, P.y1, 0.12, Math.round(W.mid[0]));
  P.r(0, P.y0, len, 0.45, o.shop ? o.shop.frame : '#9c978e');
  const frame = w.frame || '#f4f1ea';
  const opts = { frame, glass: GLASS, T: !o.bands && !w.bars, bars: w.bars ?? (o.bands ? 2 : 1), rails: 0, surround: w.surround || 0, sc: trim, hood: w.hood || 0, sill: 0.07 };
  // the ground floor: shop panes with a door between them, or house windows and a door
  const n = Math.max(1, Math.round(len / (o.shop ? 3.3 : w.pitch))), door = Math.floor(n / 2);
  for (let k = 0; k < n; k++) {
    const x = ((k + 0.5) * len) / n;
    if (k === door && len > 4.5) { P.door(x - 0.6, x + 0.6, 2.35, o.shop ? o.shop.frame : '#6b5244', { frame: trim, panels: 2, light: o.shop ? 1.1 : 0.4 }); continue; }
    if (o.shop) P.win(x - 1.2, 0.6, x + 1.2, 2.55, { frame: o.shop.frame, glass: GLASS, T: false, bars: 1, rails: 0, sill: 0, fw: 0.09 });
    else if (o.arch) arched(P, x, 1.0, g - 0.9, w.w, frame, trim);
    else P.win(x - w.w / 2, 1.0, x + w.w / 2, Math.min(1.0 + w.h, g - 0.5), opts);
  }
  if (o.shop && o.shop.band) P.r(0, 2.8, len, 3.25, o.shop.band);
  if (o.belt || o.shop) { P.r(0, g - 0.14, len, g + 0.05, trim); }
  // the floors above
  const m = Math.max(1, Math.round((len - 0.4) / w.pitch));
  let y = g + 0.85;
  for (let f = 0; f < o.floors && y + w.h < top - 0.25; f++, y += w.h + 1.45) {
    if (o.bands) { P.r(0.3, y - 0.12, len - 0.3, y + w.h + 0.12, '#8b8e94'); }
    for (let k = 0; k < m; k++) {
      const x = ((k + 0.5) * len) / m;
      if (o.arch && f === 0) arched(P, x, y, y + w.h, w.w, frame, trim); else P.win(x - w.w / 2, y, x + w.w / 2, y + w.h, opts);
    }
  }
  P.r(0, top - 0.32, len, top, trim); P.r(0, top - 0.4, len, top - 0.32, 'rgba(0,0,0,0.12)');
  P.r(0, 0.45, 0.1, top, 'rgba(0,0,0,0.10)'); P.r(len - 0.1, 0.45, len, top, 'rgba(0,0,0,0.10)');
  if (o.extra) o.extra(P, W, o, g, top);
}
function arched(P, x, y0, y1, w, frame, trim) {
  P.r(x - w / 2 - 0.1, y0 - 0.1, x + w / 2 + 0.1, y1, trim); P.arc(x, y1, w / 2 + 0.1, trim, Math.PI, Math.PI * 2);
  P.r(x - w / 2, y0, x + w / 2, y1, GLASS); P.arc(x, y1, w / 2, GLASS, Math.PI, Math.PI * 2);
  P.r(x - 0.03, y0, x + 0.03, y1 + w / 2, frame); P.r(x - w / 2, y1 - 0.03, x + w / 2, y1 + 0.03, frame);
}
function pediment(P, W, o, g, top) {                 // 26: the low triangle over the middle three windows
  const x = W.len / 2, y = top - 0.35;
  if (W.len < 9) return;
  P.poly([[x - 3.6, y], [x + 3.6, y], [x, y + 1.1]], o.trim); P.poly([[x - 3.1, y + 0.1], [x + 3.1, y + 0.1], [x, y + 0.95]], o.wall);
}
function bay(P, W, o, g, top) {                      // a shallow bay over the door: its sides drawn as pale strips
  const x = W.len / 2;
  if (W.len < 8) return;
  P.r(x - 1.5, g, x - 1.38, top - 0.3, o.trim); P.r(x + 1.38, g, x + 1.5, top - 0.3, o.trim); P.r(x - 1.5, g - 0.1, x + 1.5, g + 0.12, o.trim);
}
function awnings(P, W) {                             // 38: the café's dark awnings along the shop floor
  for (let x = 0.6; x + 3.4 < W.len; x += 4.2) { P.poly([[x, 2.75], [x + 3.4, 2.75], [x + 3.4, 2.25], [x, 2.25]], '#5f626a'); P.r(x, 2.2, x + 3.4, 2.27, '#e9e6dc'); }
}
function apotheka(P, W, o, g) {                     // Nikolai 7's corner to Nikolai: the pharmacy's sign (its oriel turret: raekoda.js)
  if (W.len < 12) return;
  const x = W.len - 3.2;
  P.r(x - 1.9, 2.82, x + 1.9, 3.22, '#f4f1ea'); P.r(x - 1.9, 2.82, x - 1.5, 3.22, '#c8453c');
  P.text('Apotheka', x + 0.2, 3.02, 0.3, '#3f6f5c', '700 %px Arial, sans-serif');
}
function nikkolo(P, W, o, g, top) {                  // 18: red brick, the dark shop sign, a balcony of flowers, the brick cornice
  const len = W.len;
  if (len < 8) return;
  P.r(len * 0.62 - 1.0, 2.6, len * 0.62 + 1.0, 3.1, '#3a3634'); P.text('Ivo Nikkolo', len * 0.62, 2.85, 0.26, '#f2efe8', '%px Georgia, serif');
  const x = len * 0.42, y = g + 0.9;
  P.r(x - 1.5, y - 0.15, x + 1.5, y, '#3a3634'); for (let b = -1.45; b <= 1.45; b += 0.16) P.r(x + b - 0.015, y, x + b + 0.015, y + 0.9, '#2e2a28'); P.r(x - 1.5, y + 0.88, x + 1.5, y + 0.94, '#2e2a28');
  for (let k = 0; k < 14; k++) P.arc(x - 1.4 + k * 0.215, y + 1.0 + (k % 3) * 0.06, 0.13, k % 2 ? '#c8323a' : '#4f7a3e');
  for (let x2 = 0.2; x2 < len - 0.2; x2 += 0.5) P.r(x2, top - 0.9, x2 + 0.25, top - 0.6, '#7c3c2c');
}
function marat(P, W) {                               // 28: the Marat shop's name over its windows, its green awning
  const len = W.len;
  if (len < 12) return;
  for (let x = 2.2; x < len - 4; x += 4.2) P.text('MARAT', x, 3.0, 0.24, '#3a3a3a', '500 %px Georgia, serif');
  P.poly([[len - 3.6, 3.3], [len - 0.6, 3.3], [len - 0.4, 2.7], [len - 3.8, 2.7]], '#3f5a52'); P.text('marat', len - 2.1, 3.0, 0.24, '#f2efe8', 'italic 600 %px Georgia, serif');
}
function vova(P, W, o, g, top) {                     // 43b: red brick bands on buff brick, arched windows, the VOVA sign
  const len = W.len;
  for (let y = 1.2; y < top; y += 1.1) P.brick(0, y, len, y + 0.22, [168, 74, 56], Math.round(y * 10));
  if (len > 6) { P.r(len - 3.6, 2.7, len - 0.6, 3.25, '#2e2c2c'); P.text('VOVA', len - 2.1, 2.97, 0.36, '#f2efe8', '700 %px Georgia, serif'); }
}
function ephesus(P, W, o, g) {                       // 38: the café's dark awnings, the gold band of its corner (its sign is the map's own)
  awnings(P, W);
  const len = W.len;
  if (len < 8) return;
  P.r(len - 3.4, 3.4, len - 0.4, 3.5, '#d9a24a');
}
function balcony(P, W, o, g) {                       // 19, the court house: the balcony over the door on its consoles
  const x = W.len / 2;
  if (W.len < 12) return;
  P.r(x - 2.2, g + 0.1, x + 2.2, g + 0.3, o.trim);
  for (let b = -2.1; b <= 2.1; b += 0.2) P.r(x + b - 0.02, g + 0.3, x + b + 0.02, g + 1.2, '#3c3f45');
  P.r(x - 2.2, g + 1.2, x + 2.2, g + 1.27, '#3c3f45');
  for (const s of [-1.9, 1.9]) P.poly([[x + s - 0.15, g + 0.1], [x + s + 0.15, g + 0.1], [x + s, g - 0.6]], o.trim);
}
function mohr(P, W, o, g) {                          // 23, the Mohr house: the door in its frame under a small pediment
  const x = W.len / 2;
  if (W.len < 10) return;
  P.r(x - 1.1, 0.45, x + 1.1, 2.9, o.trim); P.poly([[x - 1.35, 2.9], [x + 1.35, 2.9], [x, 3.55]], o.trim);
  P.door(x - 0.7, x + 0.7, 2.5, '#5d4a3c', { frame: o.trim, panels: 3, light: 0.45 });
}

const AXIS = (x) => 2153.1 - 0.0927 * (x - 2571.6);
export function createRuutli(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  let built = false;
  const houses = () => HOUSES.map(([name, sec, base, x0, x1, z, side, , o]) => ({
    name, sec, base, at: [(x0 + x1) / 2, z], r: (x1 - x0) / 2 + 6, spec: {},
    pick: (x, zz) => x > x0 - 0.4 && x < x1 + 0.4 && Math.abs(zz - z) < 4.5,
    walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.nz * side < 0.6 || W.len < 2.5, only: (P, W) => front(P, W, o) }],
  }));
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - 2990, car.z - AXIS(2990)) > 420) return;
      if (![[2830, 2130], [2990, 2115], [3180, 2095]].every((q) => world.ready(...q))) return;
      built = true;
      skinHouses(world, group, houses(), { label: 'prn ruutli', shadows, ppm: 18, far: 18 });
    },
  };
}
