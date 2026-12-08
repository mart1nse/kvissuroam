// Pärnu old town, batch 5 (Martin, 8 Dec 2026, kaardista): the Lai and Aia end of his outline, from his Street View
// shots (July 2014, Sept 2023, July 2026) and the Land Board's oblique air photos of May 2024 (measured, never pasted):
//   - Pikk 12a, the old fieldstone house on the car park south of Port Artur 2: grey and brown boulders, pale corners,
//     the red roof;
//   - the red brick church on Aia (the Transfiguration church, Aia 5): pointed windows, buttresses, pale trims;
//   - Lai 15 at the flower roundabout: white, the dark glass of its balconies, the shop glass below;
//   - Lai 18, the black box of the bowling and play centre with its name, the brick-red base.
// Walls are painted a wall at a time through skinHouses (9 to 12 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import * as THREE from 'three';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 378, base: 275, base: 261)
const GLASS = '#55657a';

export function prnLaiWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '6_4', 3040, 1760, [
    e(363, 3250, 1842, 0x8e8a84, 0xa8503c, 16),            // Pikk 12a, fieldstone, red roof
    e(378, 3290, 2186, 0x9a4a36, 0x5c6066, 18),            // the church on Aia
    e(275, 3322, 1768, 0xf0f1ef, 0x8d9196, 18),            // Lai 15
  ]);
  addHouseColours(walls, '6_3', 3040, 1120, [
    e(261, 3338, 1708, 0x2c2c30, 0x55585c, 22),            // Lai 18
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// Pikk 12a: fieldstone, pale corner quoins, small white windows, the door to the car park
function fieldstone(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.rubble(0, P.y0, len, P.y1, Math.round(W.mid[0]));
  for (const x of [0, len - 0.5]) for (let y = 0; y < top; y += 0.6) P.r(x, y, x + 0.5, y + 0.3, '#d8d2c6');
  if (W.foot > 1.6) return;
  const m = n(len - 1, 3.2);
  for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.5, 1.0, x + 0.5, 2.3, { frame: '#f2efe8', glass: GLASS, bars: 1, rails: 1, surround: 0.1, sc: '#d8d2c6', sill: 0.06 }); }
  if (W.nz < -0.9 && len > 20) P.door(len * 0.35 - 0.6, len * 0.35 + 0.6, 2.2, '#5a3c2c', { frame: '#d8d2c6', panels: 2, light: 0.4 });
  if (P.y1 > top + 1.5 && len < 14) P.win(len / 2 - 0.4, top + 0.6, len / 2 + 0.4, top + 1.6, { frame: '#f2efe8', glass: GLASS, bars: 1 });
}

// the church: red brick, tall pointed windows between buttresses, pale stone trims
function church(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [150, 70, 52], Math.round(W.mid[0] + W.mid[1]));
  P.r(0, P.y0, len, 0.9, '#a49c90'); P.r(0, top - 0.5, len, top - 0.3, '#d6cbb4');
  const m = n(len - 0.6, 3.4);
  for (let k = 0; k <= m; k++) { const x = 0.3 + (k * (len - 0.6)) / m; P.r(x - 0.3, P.y0, x + 0.3, top - 0.8, '#8a3e2e'); }
  for (let k = 0; k < m; k++) {
    const x = 0.3 + ((k + 0.5) * (len - 0.6)) / m, w = Math.min(0.7, ((len - 0.6) / m) * 0.25);
    const y0 = raised ? Math.max(P.y0 + 0.8, 1.0) : 2.0, y1 = Math.min(top - 1.6, y0 + 5.0);
    if (y1 - y0 < 1.5) continue;
    P.r(x - w - 0.12, y0 - 0.15, x + w + 0.12, y1, '#d6cbb4'); P.poly([[x - w - 0.12, y1], [x + w + 0.12, y1], [x, y1 + w * 1.8 + 0.2]], '#d6cbb4');
    P.r(x - w, y0, x + w, y1, '#4c5868'); P.poly([[x - w, y1], [x + w, y1], [x, y1 + w * 1.8]], '#4c5868');
    P.r(x - 0.03, y0, x + 0.03, y1, '#d6cbb4');
  }
  if (P.y1 > top + 2 && len < 14) { const c = len / 2; P.arc(c, top + 1.6, 0.8, '#d6cbb4'); P.arc(c, top + 1.6, 0.62, '#4c5868'); }
}

// Lai 15: white, bands of dark balcony glass, the shop glass below
function lai15(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#f0f1ef');
  if (W.foot > 1.6) return;
  P.r(0, 0, len, 3.4, '#4a5562'); for (let x = 0.3; x + 2.0 < len; x += 2.4) P.r(x, 0.2, x + 2.0, 3.2, GLASS);
  for (let y = 4.0; y + 2.2 < top - 0.4; y += 3.0) {
    for (let x = 0.6; x + 3.0 < len; x += 4.2) { P.r(x, y, x + 3.0, y + 2.2, '#5a6878'); P.r(x, y, x + 3.0, y + 1.0, '#8b98a6'); }
    P.r(0, y - 0.2, len, y, '#dfe2e2');
  }
}

// Lai 18: the black box, its name big on the corner to the roundabout, a brick-red base
function okok(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, '#2c2c30');
  if (W.foot > 1.6) return;
  P.r(0, 0, len, 3.0, '#8a4232'); P.brick(0, 0, len, 3.0, [140, 66, 50], 18);
  for (let x = 1.0; x + 2.0 < len; x += 5.0) P.r(x, 0.3, x + 2.0, 2.7, GLASS);
  if (len > 15 && W.nx < -0.4) P.text('OKOK', len * 0.5, top - 2.6, 2.4, '#f4f1ea', '800 %px Arial, sans-serif');
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'lai', ppm: 10, at: [3300, 1760], need: [[3250, 1842], [3322, 1768], [3338, 1708]], fronts: [
    F('pikk 12a', '6_4', 363, 3250, 1842, 20, fieldstone, (x, z) => z < 1852),
    F('lai 15', '6_4', 275, 3324, 1768, 26, lai15),
    F('lai 18', '6_3', 261, 3338, 1708, 36, okok),
  ] },
  { name: 'aia church', ppm: 12, at: [3290, 2186], need: [[3290, 2186]], fronts: [
    F('aia church', '6_4', 378, 3291, 2186, 20, church),
  ] },
];

export function createPrnLai(scene, world, { shadows = true } = {}) {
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
