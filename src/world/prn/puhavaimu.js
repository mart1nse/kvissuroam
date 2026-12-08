// Pärnu old town, batch 1 (Martin, 8 Dec 2026, kaardista "old town and port artur area and sõõrikubaar"): Pühavaimu
// between Rüütli and Kuninga, and the Hospidali lane behind the town wall's line, from his Street View shots (July 2014,
// June 2026, Sept 2023) and the Land Board's oblique air photos of May 2024 (measured, never pasted):
//   - Pühavaimu 13: two storeys of red brick, the corbelled frieze under the parapet, the brown yard gate, the shop door;
//   - Pühavaimu 15, the Sõõrikubaar: the low pink house under its big tiled roof, its arched door and the red oval sign,
//     the white Saku umbrellas over the terrace in the street;
//   - Pühavaimu 16 (yellow boards), 18 (red boards under the broken mansard roof, the shuttered gable), 20;
//   - Hospidali 1, the almshouse (seegi maja): the pale yellow stone gable with its iron cross anchors, the stone-framed
//     door up its steps, the oval window; its lane side with the green and white shutters;
//   - Hospidali 6, the St. Peterburg hotel: cream walls with yellow brick window surrounds and brown shutters to Malmö,
//     the brown boarded top storey over the lane, the boarded bridge across the lane on its arch.
// Walls are painted a wall at a time through skinHouses (13 to 16 px a metre), the umbrellas, sign and bridge in one
// plain-colour mesh, when the car comes within 420 m. Window counts are fitted to each wall (guessed where no shot
// shows the wall). No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { paintScale } from '../paintscale.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 438, base: 456, base: 463, base: 428, base: 576, base: 545)
const GLASS = '#56667a';
const TILE = 0x9c5a48;

export function puhavaimuWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '5_4', 2400, 1760, [
    e(438, 3010, 2140, 0xb0604c, TILE, 14),               // Pühavaimu 13
    e(438, 3010, 2158, 0xf2dcd4, TILE, 14),               // Pühavaimu 15, the Sõõrikubaar
    e(456, 3033, 2137, 0xeadba4, 0x8a8d90, 12),           // Pühavaimu 16
    e(463, 3033, 2148, 0xb24a3e, 0x7d6a62, 8),            // Pühavaimu 18
    e(428, 3038, 2160, 0xf0d6bc, TILE, 14),               // Pühavaimu 20
  ]);
  addHouseColours(walls, '6_4', 3040, 1760, [
    e(576, 3068, 2030, 0xefe1ac, TILE, 20),               // Hospidali 1, the almshouse
    e(545, 3086, 2022, 0xf1e8d2, 0x8a5a4c, 26),           // Hospidali 6, St. Peterburg
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const BRICK = [168, 86, 66];

// roof tiles seen face-on above low eaves: the Sõõrikubaar's big roof stands where the map's block has wall
function tiles(P, x0, x1, y0, y1, seed) {
  P.r(x0, y0, x1, y1, '#9c5a48');
  for (let y = y0 + 0.28, k = 0; y < y1; y += 0.3, k++) P.r(x0, y - 0.05, x1, y, k % 3 ? '#87493b' : '#7c4236');
  P.weather(x0, y0, x1, y1, 0.25, seed);
}

// Pühavaimu 13 (the north 9.6 m of the wall, red brick) and the Sõõrikubaar (the rest, pink, one storey, a big roof)
function p13soori(P, W) {
  const len = W.len, b = len - 9.6, top = P.y1;
  // --- Pühavaimu 13
  P.brick(b, P.y0, len, top, BRICK, 13);
  P.r(b, P.y0, len, 0.35, '#6e5a52');
  P.r(len - 3.5, 0.2, len - 0.5, 3.3, '#5a3a2c');                        // the yard gate in the brick wall
  for (let x = len - 3.4; x < len - 0.6; x += 0.18) P.r(x, 0.25, x + 0.03, 3.2, '#4a2e24');
  P.r(len - 3.5, 1.7, len - 0.5, 1.78, '#4a2e24');
  P.door(len - 5.6, len - 4.5, 2.3, '#5e3a2c', { frame: '#7a4a3a', panels: 2, light: 0.45 });
  P.r(len - 8.6, 0.8, len - 6.4, 2.5, '#3f3a36'); P.grad(len - 8.5, 0.9, len - 6.5, 2.4, '#8a9aa8', '#4e5866');
  P.r(len - 8.4, 2.65, len - 6.6, 3.05, '#f4f2ec'); P.text('FINE SELECTION', len - 7.5, 2.85, 0.16, '#a03a32', '700 %px Arial, sans-serif');
  for (const x of [len - 5.0, len - 7.5, len - 2.2]) { P.win(x - 0.55, 3.9, x + 0.55, 5.6, { frame: '#f4f2ec', glass: GLASS, T: true, sill: 0.06 }); P.brick(x - 0.7, 5.6, x + 0.7, 5.85, [140, 66, 50], x); }
  for (let x = b + 0.2; x < len - 0.1; x += 0.36) P.r(x, top - 1.0, x + 0.18, top - 0.75, '#7c3c2c');     // the corbelled frieze
  P.brick(b, top - 0.7, len, top - 0.55, [142, 70, 54], 7);
  // --- the Sõõrikubaar
  const ev = 3.4;
  P.r(0, P.y0, b, ev, '#f2dcd4'); P.weather(0, P.y0, b, ev, 0.2, 15);
  P.r(0, P.y0, b, 0.45, '#b9aaa4');
  tiles(P, 0, b, ev + 0.25, top, 15);
  P.r(0, ev - 0.05, b, ev + 0.28, '#f6f1ec');                             // the white eaves board
  P.poly([[b * 0.3, ev + 0.25], [b * 0.42, Math.min(top - 0.2, ev + 2.8)], [b * 0.54, ev + 0.25]], '#f2dcd4');   // the cross gable
  P.poly([[b * 0.3, ev + 0.25], [b * 0.42, Math.min(top - 0.2, ev + 2.8)], [b * 0.43, Math.min(top - 0.2, ev + 2.8) - 0.2], [b * 0.32, ev + 0.25]], '#f6f1ec');
  P.win(b * 0.42 - 0.35, ev + 0.8, b * 0.42 + 0.35, ev + 1.6, { frame: '#f6f1ec', glass: GLASS, bars: 1, sill: 0.04 });
  const dx = b - 2.2;                                                      // the arched door at the north end
  P.r(dx - 1.0, 0.3, dx + 1.0, 2.6, '#f6f1ec'); P.arc(dx, 2.6, 1.0, '#f6f1ec', Math.PI, Math.PI * 2);
  P.r(dx - 0.8, 0.3, dx + 0.8, 2.6, '#4a3226'); P.arc(dx, 2.6, 0.8, '#4a3226', Math.PI, Math.PI * 2);
  P.r(dx - 0.03, 0.3, dx + 0.03, 3.3, '#2f2018');
  // (the red SÕÕRIKUD sign hangs out from the wall on its bracket: soorSign in parts)
  const m = n(dx - 3.4, 2.6);
  for (let k = 0; k < m; k++) { const x = 0.6 + ((k + 0.5) * (dx - 3.4)) / m; P.win(x - 0.55, 1.0, x + 0.55, 2.5, { frame: '#f6f1ec', glass: GLASS, T: true, surround: 0.1, sc: '#faf3f0', sill: 0.06 }); }
}

// a board house: boards, white or cream corner boards and frames, windows on two floors (Pühavaimu 16, 18)
function boarded(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
    P.boards(0, P.y0, len, P.y1, o.boards, 0.16);
    P.r(0, P.y0, len, 0.45, '#8f8a84');
    P.r(0, 0.45, 0.16, top, o.trim); P.r(len - 0.16, 0.45, len, top, o.trim);
    if (raised) return;
    const floors = top > 5.6 ? [1.0, 4.0] : [1.0];
    const m = n(len - 1.2, o.pitch || 2.3);
    for (const y of floors) for (let k = 0; k < m; k++) {
      const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
      if (y < 2 && o.door && k === o.door(m)) { P.door(x - 0.5, x + 0.5, 2.2, o.doorCol || '#f2efe8', { frame: o.trim, panels: 3, light: 0.4 }); continue; }
      P.win(x - 0.5, y, x + 0.5, y + 1.45, { frame: o.frame || '#f4f1ea', glass: GLASS, T: true, surround: 0.1, sc: o.trim, sill: 0.06 });
    }
    if (P.y1 > top + 1.8) {                                                 // the gable: a shuttered window, a small one over it
      P.win(len / 2 - 0.45, top + 0.5, len / 2 + 0.45, top + 1.7, { frame: o.frame || '#f4f1ea', glass: GLASS, bars: 1, sill: 0.04 });
      if (o.shutters) { P.r(len / 2 - 1.05, top + 0.45, len / 2 - 0.5, top + 1.75, o.shutters); P.r(len / 2 + 0.5, top + 0.45, len / 2 + 1.05, top + 1.75, o.shutters); }
      if (P.y1 > top + 3.4) P.win(len / 2 - 0.3, top + 2.3, len / 2 + 0.3, top + 3.0, { frame: o.frame || '#f4f1ea', glass: GLASS, bars: 0, sill: 0 });
    }
  };
}
const P16 = boarded({ boards: [232, 218, 164], trim: '#f6f2e4', door: (m) => m - 1 });
const P18 = boarded({ boards: [178, 74, 62], trim: '#e9d9a6', frame: '#f2e8c8', shutters: '#a03c32', door: () => 0, doorCol: '#e9d9a6' });

// Pühavaimu 20: pale peach plaster, white frames
function p20(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#f0d6bc'); P.weather(0, P.y0, len, P.y1, 0.12, 20);
  if (raised) return;
  P.r(0, P.y0, len, 0.6, '#a49a92');
  const m = n(len - 1, 2.5);
  for (let y = 1.1; y + 1.6 < top - 0.4; y += 3.1) for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.55, y, x + 0.55, y + 1.6, { frame: '#f6f3ec', glass: GLASS, T: true, surround: 0.1, sc: '#faf1e6', sill: 0.07 }); }
  P.r(0, top - 0.4, len, top, '#faf1e6');
}

// Hospidali 1, the almshouse: the stone gable to the south, the lane side
const ANCHOR = '#3a3330';
function anchor(P, x, y) { P.r(x - 0.03, y - 0.3, x + 0.03, y + 0.3, ANCHOR); P.r(x - 0.22, y + 0.05, x + 0.22, y + 0.11, ANCHOR); P.arc(x - 0.22, y + 0.15, 0.07, ANCHOR); P.arc(x + 0.22, y + 0.15, 0.07, ANCHOR); P.arc(x, y + 0.32, 0.07, ANCHOR); }
function seegi(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [, mz] = W.mid;
  P.r(0, P.y0, len, P.y1, '#efe1ac'); P.weather(0, P.y0, len, P.y1, 0.35, 576);
  P.r(0, P.y0, len, 0.5, '#b8ad90');
  if (W.nz > 0.9 && mz > 2040) {                                           // the gable
    const c = len / 2;
    P.r(c - 1.6, 0.5, c + 1.6, 1.3, '#c8c2b4'); for (let k = 0; k < 4; k++) P.r(c - 1.4 + k * 0.1, 0.5 + k * 0.2, c + 1.4 - k * 0.1, 0.7 + k * 0.2, '#b4ae9f');
    P.r(c - 1.0, 1.3, c + 1.0, 3.6, '#d8d2c2'); P.arc(c, 3.6, 1.0, '#d8d2c2', Math.PI, Math.PI * 2);
    P.r(c - 0.75, 1.3, c + 0.75, 3.6, '#4f6a52'); P.arc(c, 3.6, 0.75, '#4f6a52', Math.PI, Math.PI * 2);
    for (let k = -4; k <= 4; k++) P.line(c - 0.75, 1.5 + (k + 4) * 0.28, c + 0.75, 1.5 + (k + 4) * 0.28 + 0.6, '#e8e0c8', 0.05);
    for (const x of [c - 3.0, c + 3.0]) P.win(x - 0.6, 1.6, x + 0.6, 3.0, { frame: '#5a4a3e', glass: GLASS, bars: 1, rails: 1, surround: 0.14, sc: '#d8d2c2', sill: 0.08 });
    for (const x of [c - 1.6, c + 1.6]) P.win(x - 0.55, top + 0.6, x + 0.55, top + 1.8, { frame: '#5a4a3e', glass: GLASS, bars: 1, rails: 1, surround: 0.12, sc: '#d8d2c2', sill: 0.06 });
    if (P.y1 > top + 4) P.win(c - 0.5, top + 3.2, c + 0.5, top + 4.3, { frame: '#5a4a3e', glass: GLASS, bars: 1, rails: 1, surround: 0.12, sc: '#d8d2c2', sill: 0.06 });
    if (P.y1 > top + 6) { P.arc(c, top + 5.6, 0.5, '#d8d2c2'); P.arc(c, top + 5.6, 0.38, GLASS); }
    for (const [x, y] of [[c - 2.2, 4.6], [c + 2.2, 4.6], [c - 3.0, top + 2.6], [c + 3.0, top + 2.6], [c - 1.6, top + 3.0], [c + 1.6, top + 3.0], [c, top + 4.9]]) if (y < P.y1 - 0.6) anchor(P, x, y);
    P.r(c + 1.5, 2.8, c + 1.9, 3.3, '#2e2a28');                            // the lantern
    return;
  }
  if (W.foot > 1.6) return;
  const m = n(len - 1.2, 3.2);
  for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
    for (const y of top > 5.5 ? [1.1, 3.9] : [1.1]) {
      P.win(x - 0.5, y, x + 0.5, y + 1.4, { frame: '#f2efe6', glass: GLASS, bars: 1, rails: 1, surround: 0.1, sc: '#f6efd4', sill: 0.06 });
      if (W.nx > 0.9) for (const s of [-1, 1]) {                           // green and white striped shutters to the lane
        const a = x + s * 0.55, b2 = x + s * 1.05;
        P.r(Math.min(a, b2), y, Math.max(a, b2), y + 1.4, '#f2efe6');
        for (let t = 0; t < 5; t++) P.poly([[Math.min(a, b2), y + t * 0.3], [Math.max(a, b2), y + t * 0.3 + 0.18], [Math.max(a, b2), y + t * 0.3 + 0.32], [Math.min(a, b2), y + t * 0.3 + 0.14]], '#5f8a62');
      } else for (const s of [-1, 1]) P.r(x + s * 0.55, y, x + s * 1.0, y + 1.4, '#6a4a38');
    }
  }
}

// Hospidali 6, St. Peterburg: cream with yellow brick surrounds and brown shutters (Malmö), boards above the lane
function peterburg(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#f1e8d2'); P.weather(0, P.y0, len, P.y1, 0.2, 545);
  if (raised) return;
  P.r(0, P.y0, len, 0.55, '#a39c8c');
  const lane = W.nx < -0.9;
  if (lane && top > 6) {                                                   // the brown boarded top storey over the lane
    P.boards(0, top - 2.9, len, top, [112, 64, 48], 0.17);
    P.r(0, top - 3.0, len, top - 2.85, '#5a3226');
    const m = n(len - 1, 3.0);
    for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.4, top - 2.4, x + 0.4, top - 1.2, { frame: '#e9e4d8', glass: GLASS, bars: 1, sill: 0.04 }); }
  }
  const floors = lane ? (top > 9 ? [1.1, 4.1] : [1.1]) : (top > 6 ? [1.1, 4.1] : [1.1]);
  const m = n(len - 1.2, 2.9);
  for (const y of floors) for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
    P.r(x - 0.72, y - 0.16, x + 0.72, y + 1.76, '#d9b26c'); for (let j = 0; j < 6; j++) P.r(x - 0.72, y - 0.16 + j * 0.32, x - 0.6, y - 0.02 + j * 0.32, '#c49a58');
    P.win(x - 0.56, y, x + 0.56, y + 1.6, { frame: '#f2efe6', glass: GLASS, bars: 1, rails: 1, sill: 0.06 });
    for (const s of [-1, 1]) { const a = x + s * 0.74; P.r(Math.min(a, a + s * 0.5), y, Math.max(a, a + s * 0.5), y + 1.6, '#6a3e2c'); for (let j = 1; j < 4; j++) P.r(Math.min(a, a + s * 0.5), y + j * 0.4, Math.max(a, a + s * 0.5), y + j * 0.4 + 0.03, '#552f20'); }
  }
  if (W.nz < -0.9 && len > 12) P.text('St. Peterburg', len * 0.5, top > 6 ? 3.3 : 2.9, 0.55, '#3a3634', 'italic 700 %px Georgia, serif');
  if (lane && len > 20) { P.r(len - 3.6, 2.8, len - 1.0, 3.5, '#f6f2e8'); P.text('St.-Peterburg Hotel', len - 2.3, 3.15, 0.2, '#3a3634', 'italic 700 %px Georgia, serif'); }
}

// ------------------------------------------------------------------------------------------------ the SÕÕRIKUD sign
// A bun-shaped red board with a gilt rim: a dome with KADRI KOHVIK over a ribbon with SÕÕRIKUD. One small canvas,
// painted once, on two faces back to back so it reads the right way round from both ends of the street.
const SIGN = { w: 1.15, h: 0.78, y: 3.08 };
let soorTex = null;
function soorSign() {
  if (!soorTex) {
    const k = paintScale(), W = Math.round(256 * k), H = Math.round(174 * k);
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const g = c.getContext('2d'); g.scale(W / 256, H / 174);
    const shape = (o) => {
      g.beginPath();
      g.moveTo(14 + o, 118);
      g.lineTo(14 + o, 96);                                                // the ribbon's west end
      g.lineTo(40 + o, 96);
      g.ellipse(128, 100, 88 - o, 92 - o, 0, Math.PI, 0);                  // the dome
      g.lineTo(242 - o, 96);
      g.lineTo(242 - o, 118);
      g.quadraticCurveTo(242 - o, 150 - o, 214 - o, 152 - o);              // rounded lower corners, the bottom sagging a little
      g.quadraticCurveTo(128, 168 - o, 42 + o, 152 - o);
      g.quadraticCurveTo(14 + o, 150 - o, 14 + o, 118);
      g.closePath();
    };
    shape(0); g.fillStyle = '#c9a24a'; g.fill();
    shape(6); g.fillStyle = '#a3302a'; g.fill();
    g.strokeStyle = '#c9a24a'; g.lineWidth = 3;
    g.beginPath(); g.moveTo(22, 100); g.lineTo(234, 100); g.stroke();      // the ribbon's upper edge
    g.fillStyle = '#e8c27a'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '700 15px Georgia, serif';
    const t = 'KADRI KOHVIK';
    for (let i = 0; i < t.length; i++) {                                   // arched along the dome
      const a = -Math.PI / 2 + (i - (t.length - 1) / 2) * 0.115;
      g.save(); g.translate(128 + Math.cos(a) * 62, 102 + Math.sin(a) * 62); g.rotate(a + Math.PI / 2); g.fillText(t[i], 0, 0); g.restore();
    }
    g.font = '900 38px Georgia, serif'; g.fillStyle = '#f3dc9c';
    g.fillText('SÕÕRIKUD', 128, 128, 214);
    soorTex = new THREE.CanvasTexture(c); soorTex.colorSpace = THREE.SRGBColorSpace; soorTex.anisotropy = 2;
  }
  const a = new THREE.PlaneGeometry(SIGN.w, SIGN.h), b = new THREE.PlaneGeometry(SIGN.w, SIGN.h);
  a.translate(0, 0, 0.012); b.rotateY(Math.PI); b.translate(0, 0, -0.012);
  const geo = mergeGeometries([a, b]); a.dispose(); b.dispose();
  const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: soorTex, alphaTest: 0.5 }));
  m.matrixAutoUpdate = false;
  return m;
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the Sõõrikubaar's Saku umbrellas: white, square, on a pole, 0.3 to 2.7 m out from its wall
  const wallX = (z) => 3016.8 + 0.0856 * (z - 2144.1);
  for (const z of [2147.5, 2152.0, 2156.5, 2161.0, 2165.5]) {
    const x = wallX(z) + 1.55, g = h(x, z);
    K.post(x, z, g, g + 2.45, 0.04, 0xdedbd4, 5);
    K.box(x, z, g + 2.15, g + 2.3, 2.4, 2.4, -0.0856, 0xf4f2ec, 0xf8f6f2);
    K.post(x, z, g + 2.3, g + 2.65, 1.7, 0xf6f4ee, 4, 0.08);
    K.post(x, z, g + 0.7, g + 0.74, 0.42, 0x8a6a4c, 8);                     // a table under it
    K.post(x, z, g, g + 0.7, 0.04, 0x3a3634, 4);
  }
  // the red SÕÕRIKUD sign on its iron bracket, 1.35 m out from the wall south of the door (Martin's shots 8 Dec 18.22-18.24),
  // and the black lantern over the door on a curled arm
  const IRON = 0x24211f, nx = 0.9964, nz = -0.0853;                       // the wall's outward normal (east)
  {
    const z = 2148.7, x = wallX(z), g = h(x + 1, z), yc = g + SIGN.y;
    const at = (u, y) => [x + nx * u, y, z + nz * u];
    K.bar(at(0, yc + 0.45), at(1.45, yc + 0.45), 0.05, IRON);               // the arm
    K.bar(at(0, yc + 0.24), at(0.2, yc + 0.43), 0.03, IRON);               // its short stay, clear of the board
    K.bar(at(0, yc + 0.2), at(0, yc + 0.6), 0.06, IRON);                   // the plate on the wall
    for (const u of [0.37, 1.23]) K.bar(at(u, yc + 0.45), at(u, yc + 0.32), 0.02, IRON);   // the hangers
    { const e = at(1.47, 0); K.post(e[0], e[2], yc + 0.41, yc + 0.49, 0.045, 0xc9a24a, 6); }   // a gilt knob on the arm's end
    const m = soorSign();
    m.position.set(x + nx * 0.8, yc, z + nz * 0.8);
    m.rotation.y = Math.atan2(0.0853, 0.9964);                             // the board's faces look north and south along the wall
    m.updateMatrix(); m.userData.within = 300; group.add(m);
  }
  {
    const z = 2146.0, x = wallX(z), g = h(x + 1, z), y = g + SIGN.y - 0.05, u = 0.55;
    const cx = x + nx * u, cz = z + nz * u;
    K.bar([x, y + 0.55, z], [cx, y + 0.55, cz], 0.04, IRON);               // the arm
    K.bar([x, y + 0.05, z], [x + nx * 0.3, y + 0.5, z + nz * 0.3], 0.03, IRON);   // the curl under it
    K.bar([cx, y + 0.55, cz], [cx, y + 0.42, cz], 0.02, IRON);
    K.post(cx, cz, y + 0.34, y + 0.42, 0.2, IRON, 4, 0.05);                 // the hood
    K.box(cx, cz, y - 0.12, y + 0.3, 0.26, 0.26, -0.0856, 0xf2e2b4, IRON); // the glass
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {           // the frame's corners
      const px = cx + (a * nx - b * nz) * 0.13, pz = cz + (a * nz + b * nx) * 0.13;
      K.bar([px, y - 0.12, pz], [px, y + 0.32, pz], 0.025, IRON);
    }
    K.post(cx, cz, y - 0.24, y - 0.12, 0.05, IRON, 4, 0.17);                // the foot
  }
  yield;
  // the boarded bridge over the Hospidali lane, on its plastered arch
  {
    const x0 = 3075.3, x1 = 3079.9, z = 2030.2, g = h(3077.6, z);
    K.box((x0 + x1) / 2, z, g + 3.3, g + 3.9, x1 - x0, 3.4, 0, 0xe9dfc4, 0xe9dfc4);
    K.box((x0 + x1) / 2, z, g + 3.9, g + 6.5, x1 - x0, 3.2, 0, 0x704030, 0x6a3e2e);
    for (const s of [-1, 1]) for (const dx of [-0.9, 0.9]) {
      K.box((x0 + x1) / 2 + dx, z + s * 1.61, g + 4.6, g + 5.8, 0.85, 0.02, 0, 0xeee8dc, 0xeee8dc);
      K.box((x0 + x1) / 2 + dx, z + s * 1.63, g + 4.7, g + 5.7, 0.65, 0.02, 0, 0x3e4a58, 0x3e4a58);
    }
    K.hip([[x0 - 0.1, z - 1.85], [x1 + 0.1, z - 1.85], [x1 + 0.1, z + 1.85], [x0 - 0.1, z + 1.85]], g + 6.5, 0.6, 0.15, 0x8a5040);
  }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 500; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'puhavaimu', ppm: 15, at: [3020, 2150], need: [[3010, 2150], [3035, 2150]], build: parts, fronts: [
    { ...F('puhavaimu 13 and 15', '5_4', 438, 3017, 2152, 20, p13soori, (x, z) => x > 3015.5), walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.nx < 0.9 || W.len < 20, only: p13soori }] },
    F('puhavaimu 16', '5_4', 456, 3027, 2137, 9, P16),
    F('puhavaimu 18', '5_4', 463, 3031, 2148, 8, P18),
    F('puhavaimu 20', '5_4', 428, 3028.2, 2161, 9, p20),
  ] },
  { name: 'hospidali', ppm: 14, at: [3078, 2025], need: [[3068, 2030], [3086, 2022]], fronts: [
    F('almshouse', '6_4', 576, 3070, 2035, 16, seegi, (x, z) => x > 3073 || z > 2044.5),
    F('st peterburg', '6_4', 545, 3082, 2020, 30, peterburg, (x, z) => x < 3081.5 || z < 2001),
  ] },
];

export function createPuhavaimu(scene, world, { shadows = true } = {}) {
  // the map's own 'Ferro' board hung where the café's SÕÕRIKUD sign is (Martin's shots): the hand sign takes its place
  const prev = world.signSkip;
  world.signSkip = (x, z) => Math.hypot(x - 3017.4, z - 2149.5) < 1.5 || (prev ? prev(x, z) : false);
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
