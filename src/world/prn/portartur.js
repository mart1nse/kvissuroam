// Pärnu old town, batch 4 (Martin, 8 Dec 2026, kaardista): Port Artur 1 and the Pikk / Ringi / Hommiku corner, from his
// Street View shots (Sept 2023, June 2024, June 2026) and the Land Board's oblique air photos of May 2024 (measured,
// never pasted):
//   - Port Artur 1: the dark blue-grey shopping hall with its name in big letters, the red ground-floor fascia over the
//     shop glass to Pikk and Ringi (the fuel station under its overhang is the map's own Circle K), the red block with
//     the organic market's sign to the square;
//   - the old red brick warehouse across Hommiku: blind arches under the eaves, the fire escape on its Pikk gable, the
//     big arched window to Hommiku;
//   - Pikk 11: pale stone panels and dark glass bands, the glazed corner to Ringi, the tall red LANGE sign;
//   - Pikk 12: red brick, six storeys of big dark-framed windows;
//   - Hommiku 3's red brick flats with the red-brown top storey.
// Walls are painted a wall at a time through skinHouses (9 to 12 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import * as THREE from 'three';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 327, base: 499, base: 344, base: 349, base: 462)
const GLASS = '#55657a';
const DARK = '#4e5a68';

export function portArturWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '6_4', 3040, 1760, [
    e(327, 3115, 1905, 0x4a5260, 0x5c6066, 18),            // Port Artur 1
    e(327, 3138, 1915, 0x4a5260, 0x5c6066, 16),
    e(327, 3120, 1932, 0x4a5260, 0x5c6066, 10),
    e(499, 3080, 1915, 0x9c4a38, 0x6a6c70, 18),            // the brick warehouse
    e(344, 3157, 1971, 0xc9c4bb, 0x6c7076, 16),            // Pikk 11
    e(349, 3204, 1908, 0xa04834, 0x5f6266, 22),            // Pikk 12
    e(462, 3106, 1979, 0xa8543c, 0x6a5a52, 16),            // Hommiku 3
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// Port Artur 1: dark blue-grey panels, the red fascia over the shop glass, the name, the red block to the square
function pa1(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, [, mz] = W.mid;
  P.r(0, P.y0, len, P.y1, '#4a5260');
  for (let y = 4.0; y < top; y += 1.5) P.r(0, y, len, y + 0.03, '#56606e');
  for (let x = 1.5; x < len; x += 3.0) P.r(x, P.y0, x + 0.03, top, '#56606e');
  if (raised) return;
  const toPikk = W.nz > 0.5 || W.nx > 0.5, toSquare = W.nz < -0.9;
  if (toPikk) {
    P.r(0, 0, len, 3.2, '#3a4048'); for (let x = 0.4; x + 2.2 < len; x += 2.6) P.r(x, 0.3, x + 2.2, 3.0, GLASS);
    P.r(0, 3.2, len, 3.9, '#c8463c');
    if (len > 20) { P.text('PORT', len * 0.38, top * 0.62, 2.0, '#f2f0ec', '600 %px Georgia, serif', 'right'); P.text('ARTUR', len * 0.4, top * 0.62, 2.0, '#d9534a', '600 %px Georgia, serif', 'left'); }
  } else if (toSquare && len > 30) {
    P.r(len * 0.62, 0, len * 0.86, top - 1.0, '#c8463c'); P.r(len * 0.62, 0, len * 0.86, 3.0, '#a33a32');
    P.text('BIOMARKET', len * 0.74, 5.2, 0.7, '#e6efe0', '700 %px Arial, sans-serif');
    P.text('PORTARTUR', len * 0.32, top - 4.0, 2.2, '#f2f0ec', '500 %px Georgia, serif');
    P.r(0, 0, len * 0.62, 3.0, '#353b44'); for (let x = len * 0.36; x + 2.0 < len * 0.6; x += 2.4) P.r(x, 0.3, x + 2.0, 2.7, GLASS);
    P.door(len * 0.5 - 1.0, len * 0.5 + 1.0, 2.6, GLASS, { frame: '#d0d4d8', panels: 2, light: 0 });
  } else if (len > 12 && mz > 1905) { for (let x = 2.0; x + 4 < len; x += 7.0) P.r(x, 4.0, x + 4.0, 10.0, '#5e6c7e'); }
}

// the old warehouse: red brick, blind arches under the eaves, the fire escape on the Pikk gable, the arched window
function warehouse(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [158, 76, 58], Math.round(W.mid[1]));
  if (raised) return;
  const gable = W.nz > 0.9 && len > 15, east = W.nx > 0.9 && len > 9;
  const m = n(len - 1, gable ? 3.0 : 3.4);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    P.arc(x, top - 1.9, 0.6, '#7c3a2c', Math.PI, Math.PI * 2); P.r(x - 0.6, top - 2.9, x + 0.6, top - 1.9, '#8a4434');
    for (const y of [1.4, 4.6]) if ((k + (y > 2 ? 1 : 0)) % 2 === 0 || !gable) P.win(x - 0.5, y, x + 0.5, y + 1.6, { frame: '#f2efe8', glass: GLASS, bars: 1, rails: 1, sill: 0.06 });
  }
  if (gable) {
    P.door(len * 0.55 - 0.7, len * 0.55 + 0.7, 2.6, '#3c3432', { frame: '#d8d2c8', panels: 2, light: 0.6 });
    const x0 = len * 0.72;                                                   // the fire escape, zigzag up the gable
    for (let s = 0; s < 3; s++) { const ya = 2.0 + s * 3.0; P.line(x0, ya, x0 + 3.0, ya + 3.0, '#3a3a3a', 0.08); P.r(x0 - 0.2, ya - 0.05, x0 + 3.2, ya + 0.04, '#3a3a3a'); for (let t = 0; t < 8; t++) P.r(x0 + t * 0.375, ya + t * 0.375, x0 + t * 0.375 + 0.3, ya + t * 0.375 + 0.04, '#3a3a3a'); }
    if (P.y1 > top + 2) for (let k = -2; k <= 2; k++) { const x = len / 2 + k * 1.6; P.arc(x, top + 1.3 - Math.abs(k) * 0.5, 0.45, '#7c3a2c', Math.PI, Math.PI * 2); }
  }
  if (east) { const x = len * 0.6; P.r(x - 1.3, 0.8, x + 1.3, 4.2, '#c8b49a'); P.arc(x, 4.2, 1.3, '#c8b49a', Math.PI, Math.PI * 2); P.r(x - 1.1, 0.9, x + 1.1, 4.2, '#7a5a42'); P.arc(x, 4.2, 1.1, '#7a5a42', Math.PI, Math.PI * 2); }
}

// Pikk 11: pale stone panels, dark glass bands, the glazed corner to Ringi, the red LANGE sign
function lange(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#c9c4bb');
  for (let x = 0; x < len; x += 1.5) P.r(x, P.y0, x + 0.03, P.y1, '#b3aea6');
  if (raised) return;
  P.r(0, 0, len, 3.6, '#3e4650'); for (let x = 0.3; x + 1.6 < len; x += 1.9) P.r(x, 0.2, x + 1.6, 3.4, GLASS);
  for (let y = 4.4; y + 2.0 < top - 0.6; y += 3.4) P.r(0.6, y, len - 0.6, y + 2.0, DARK);
  const pikk = W.nz < -0.9 && len > 15, ringi = W.nx > 0.9 && len > 15;
  // (x runs from right to left seen from the street: the Ringi corner is x = 0 on the Pikk front, x = len on the Ringi side)
  if (pikk) { P.r(0, 3.6, 6.0, top, '#4a5866'); for (let y = 3.6; y < top; y += 1.2) P.r(0, y, 6.0, y + 0.04, '#9aa6b2'); P.r(6.6, 4.0, 7.6, top - 1.5, '#c8323a'); P.text('LANGE', 7.1, (top + 2.5) / 2, 0.8, '#f4f1ea', '700 %px Arial, sans-serif', 'center', -Math.PI / 2); }
  if (ringi) { P.r(len - 5.0, 3.6, len, top, '#4a5866'); for (let y = 3.6; y < top; y += 1.2) P.r(len - 5.0, y, len, y + 0.04, '#9aa6b2'); }
}

// Pikk 12: red brick, big dark-framed windows in a grid
function pikk12(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [160, 72, 52], Math.round(W.mid[0]));
  if (raised) return;
  const m = n(len - 1, 2.6);
  for (let y = 0.6; y + 2.2 < top - 0.8; y += 3.6) for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    P.win(x - 0.85, y, x + 0.85, y + (y < 1 ? 2.8 : 2.2), { frame: '#2e2c2c', glass: GLASS, fw: 0.09, bars: 1, rails: 1, sill: 0 });
  }
  P.r(0, top - 0.5, len, top, '#8a3c2c');
}

// Hommiku 3's flats: red brick, white windows, the red-brown top storey
function homm3(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [168, 84, 60], Math.round(W.mid[1]));
  P.r(0, Math.max(P.y0, top - 3.4), len, top, '#9a4a3a');
  if (raised) return;
  const m = n(len - 1, 2.7);
  for (let y = 1.2; y + 1.6 < top - 0.5; y += 3.0) for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.6, y, x + 0.6, y + 1.6, { frame: '#f2efe8', glass: GLASS, bars: 1, sill: 0.06 }); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'port artur 1', ppm: 9, at: [3125, 1915], need: [[3080, 1915], [3150, 1925]], fronts: [
    F('port artur 1', '6_4', 327, 3126, 1914, 30, pa1),
    F('warehouse', '6_4', 499, 3081, 1915, 19, warehouse),
  ] },
  { name: 'pikk', ppm: 10, at: [3160, 1950], need: [[3157, 1971], [3204, 1908], [3106, 1979]], fronts: [
    F('pikk 11', '6_4', 344, 3157, 1971, 20, lange),
    F('pikk 12', '6_4', 349, 3204, 1908, 30, pikk12),
    F('hommiku 3', '6_4', 462, 3106, 1979, 20, homm3),
  ] },
];

export function createPortArtur(scene, world, { shadows = true } = {}) {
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
        skinHouses(world, group, s.fronts, { label: 'prn ' + s.name, shadows, ppm: s.ppm || 16, far: s.ppm || 16 });
      }
    },
  };
}
