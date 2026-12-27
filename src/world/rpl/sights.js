// Rapla, batch 4 (Martin, 12 Dec 2026, kaardista "create rapla city ... research the biggest sights to see and detail
// them highly"): sights and big houses off the two main streets, from the Land Board's oblique air photos and his
// Street View shots of Viljandi mnt (measured, never pasted):
//   - Okta Centrum (Mahlamäe 10; 1977, Toomas Rein and Aulo Padar, a listed monument): the white octagon with its two
//     ribbons of windows, the black roof stepping up in white glazed rings;
//   - Sadolin Spordihoone: the cream hall under green roofs, open to drive into (halls/spordi.json);
//   - TREV-2's grey hall on Viljandi mnt (the band of windows high on the road side, the name over its west end, the
//     low office wing, the gates to the yard), the yellow workshop across the road, the rescue and police house on
//     Savi (pale render, red roofs, the three red doors of the fire engines).
// Walls are painted a wall at a time through skinHouses (9 to 11 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import { DRIVE_IN } from '../../city.js';
import { addHouseColours } from '../streetkit.js';
import { F, H, row, sheet, gate, looks, along, createSites, GLASS, DGLASS } from './kit.js';

// (for tools/rpl/roadfronts.py, which leaves out the blocks hand-made places paint: base: 5993, base: 6072, base: 6238, base: 6193, base: 6139)
export function sightsWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '-3_5', -2720, 2400, [e(5993, -2538, 2794, 0xf1f0ec, 0x2c2e31, 30)]);
  addHouseColours(walls, '-2_5', -2080, 2400, [e(6072, -1660, 2815, 0xe4dcd0, 0x5b776d, 34), e(6072, -1635, 2840, 0xe4dcd0, 0x5b776d, 34), ...DRIVE_IN ? [{ ...e(6418, -1672, 2805, 0xe4dcd0, 0x5b776d, 30), hide: true }] : []]);
  addHouseColours(walls, '-1_6', -1440, 3040, [
    e(6238, -1042, 3252, 0xc6cacd, 0x7d8286, 24), e(6238, -1018, 3262, 0xc6cacd, 0x7d8286, 24), e(6238, -996, 3274, 0xc6cacd, 0x7d8286, 24),
    e(6193, -1099, 3357, 0xd6c182, 0x4a4d52, 30),
    e(6139, -925, 3212, 0xece6d6, 0xb0282c, 18), e(6139, -916, 3194, 0xece6d6, 0xb0282c, 18), e(6139, -907, 3176, 0xece6d6, 0xb0282c, 18),
  ]);
}

// Okta Centrum: white panels, two ribbons of dark glass on the octagon's sides; each ring of the roof a white band over glass
function okta(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#f1f0ec');
  if (raised) { P.grad(0.2, P.y0 + 0.1, len - 0.2, Math.max(P.y0 + 0.3, P.y1 - 0.55), '#7f93a6', '#465463'); for (let x = 1.2; x < len; x += 1.2) P.r(x, P.y0, x + 0.04, P.y1 - 0.5, '#f1f0ec'); return; }
  P.r(0, P.y0, len, 0.5, '#8a8b8c');
  for (const y of [1.2, 4.3]) { if (y + 1.9 > Math.min(P.y1, W.eaves)) break; P.r(0.3, y - 0.08, len - 0.3, y + 1.78, '#3c4046'); for (let x = 0.4; x + 1.25 < len - 0.3; x += 1.4) P.grad(x, y, x + 1.25, y + 1.7, '#8799aa', '#4a5867'); }
  if (len > 15 && W.nz > 0.9) P.door(len / 2 - 1.0, len / 2 + 1.0, 2.5, '#6f8296', { frame: '#3c4046', panels: 1, light: 0.4 });
}
// Sadolin Spordihoone, after street photographs of 2022 and 2026: cream render under green roofs. To the car park small doors and a pair of windows in slats
// (its canopy, its green gates and the open doors are halls/spordi.json's); along the south a glazed way with green curtains, a band of slats and
// windows over it; the south corner all glass. Heights are the map's own (m), so what is painted meets what is open.
function sadolin(P, W) {
  const len = W.len, top = P.y1, at = (y) => y - W.yref, pane = (x0, y0, x1, y1) => { P.r(x0 - 0.07, y0 - 0.07, x1 + 0.07, y1 + 0.07, '#6f7b5c'); P.grad(x0, y0, x1, y1, '#8fa3b8', '#566a80'); };
  const slats = (x0, y0, x1, y1) => { P.r(x0, y0, x1, y1, '#8f8a82'); for (let x = x0 + 0.08; x < x1; x += 0.24) P.r(x, y0, x + 0.05, y1, '#6f6b66'); };
  P.r(0, P.y0, len, top, '#e4dcd0');
  for (let x = 6.4; x < len - 2; x += 6.4) P.r(x, P.y0, x + 0.03, top, '#d3cabd');
  if (looks(W, -0.848, -0.53) && len > 30) {                                              // the car park's front
    const f = (u) => along(W, -1657.1 - 0.5297 * u, 2784.75 + 0.8481 * u), span = (u0, u1) => [f(u0), f(u1)].sort((q, r) => q - r);
    P.r(0, P.y0, len, at(61.5), '#c9c3ba');
    { const [x0, x1] = span(1.75, 2.85); P.door(x0, x1, at(63.9), '#54746a', { frame: '#e9e4d8', panels: 1, light: 0 }); }
    { const [x0, x1] = span(8.5, 10); pane(x0, at(62.55), x1, at(63.8)); }
    { const [x0, x1] = span(11.7, 13.1); P.door(x0, x1, at(64.1), '#5d7a6e', { frame: '#e9e4d8', panels: 1, light: 0.7 }); }
    { const [x0, x1] = span(9.1, 10.9); slats(x0, at(67.35), x1, at(68.8)); pane(x0 + 0.05, at(66.1), x1 - 0.05, at(67.3)); pane(x0 + 0.05, at(68.85), x1 - 0.05, at(70.1)); }
    { const [x0, x1] = span(20.9, 35.4); slats(x0, at(66.35), x1, at(67.75)); for (let u = 21.8; u < 35.4; u += 1.72) { const [a, b] = span(u - 0.62, u + 0.62); pane(a, at(66.4), b, at(67.7)); } }
    { const [x0, x1] = span(26.2, 28.2); P.r(x0, at(69.6), x1, at(71.2), '#b9b2a6'); for (let y = at(69.7); y < at(71.2); y += 0.16) P.r(x0, y, x1, y + 0.05, '#9c958a'); }
    return;
  }
  const south = looks(W, -0.53, 0.848), raised = W.foot > 1.6;
  if (raised) { if (len > 25 && (south || looks(W, 0.53, -0.848))) for (let x = 2; x + 4.2 < len; x += 5.6) { slats(x, W.eaves - 2.1, x + 3.4, W.eaves - 0.55); slats(x + 3.5, W.eaves - 2.5, x + 5.4, W.eaves - 1.2); } return; }
  if (south && len > 35) {                                                                 // the glazed way
    P.r(0, at(62.05), len, at(65.05), '#6f7b5c');
    for (let x = 0.15, k = 0; x + 1.86 < len; x += 2.02, k++) {
      P.grad(x, at(62.15), x + 0.86, at(64.95), '#93a8ba', '#5b7084'); P.grad(x + 0.95, at(62.15), x + 1.86, at(64.95), '#93a8ba', '#5b7084');
      if ([1, 2, 5, 6, 9, 12, 13, 17].includes(k)) { P.r(x, at(62.15), x + 0.86, at(64.95), '#5fa08c'); for (let q = 0.12; q < 0.86; q += 0.2) P.r(x + q, at(62.15), x + q + 0.06, at(64.95), '#4a8874'); }
    }
    return;
  }
  const corner = len < 12 && len > 6 && looks(W, -0.81, 0.58, 0.96), glass = (x0, x1, y0, y1) => { P.r(x0, at(y0), x1, at(y1), '#6f7b5c'); const n = Math.max(1, Math.round((x1 - x0) / 1.6)), w = (x1 - x0) / n; for (let k = 0; k < n; k++) for (const [a, b] of [[y0 + 0.1, y0 + 2.5], [y0 + 2.6, y1 - 0.1]]) P.grad(x0 + k * w + 0.05, at(a), x0 + (k + 1) * w - 0.05, at(b), '#9bafc0', '#5b7084'); };
  if (corner) { glass(0, len, 62.0, 67.9); return; }
  if (south && len > 20) { const f = along(W, -1643.7, 2857.4), d = f < len / 2 ? 1 : -1, [g0, g1] = [f + 0.2 * d, f + 8 * d].sort((q, r) => q - r); glass(g0, g1, 62.0, 67.9); for (let x = 10; x + 2.2 < len; x += 4) pane(d > 0 ? x : len - x - 2.2, at(63), d > 0 ? x + 2.2 : len - x, at(64.5)); return; }                // (the school's yard: glass round the door, windows on)
  if (looks(W, 0.848, 0.53) && len > 12 && W.a[0] < -1630) for (let x = 2.4; x + 2.2 < len; x += 4.6) pane(x, at(63), x + 2.2, at(64.5));
}
// TREV-2's hall: pale grey panels with upright joints; to the road a band of dark windows high up and the name over its
// west end, the low office wing's small windows; gates and a band to the yard
function trev(P, W) {
  const len = W.len, raised = W.foot > 1.6, road = looks(W, -0.43, 0.91), yard = looks(W, 0.43, -0.91);
  const band = (a, b, y, h) => { P.r(a - 0.08, y - 0.08, b + 0.08, y + h + 0.08, '#2e3237'); const m = Math.max(1, Math.round((b - a) / 1.47)), w = (b - a) / m; for (let j = 0; j < m; j++) P.grad(a + j * w + 0.04, y, a + (j + 1) * w - 0.04, y + h, '#5f7183', '#2f3a46'); };
  P.r(0, P.y0, len, P.y1, '#c6cacd');
  for (let x = 8.8; x < len - 2; x += 8.8) P.r(x, P.y0, x + 0.07, P.y1, '#a9aeb2');
  if (raised) return;
  P.r(0, P.y0, len, 0.45, '#8b9094');
  // the hall and the low office wing share a plane: the hall is where the wall stands over 9 m
  let h0 = 0, h1 = len;
  while (h0 < len && W.topAt(h0 + 0.3) < 9) h0 += 0.5;
  while (h1 > h0 && W.topAt(h1 - 0.3) < 9) h1 -= 0.5;
  const hall = h1 - h0 > 20;
  if (road) {
    if (hall) {
      for (let k = 0; k < 6 && h0 + 9.7 + k * 7.2 < h1; k++) band(h0 + 3.6 + k * 7.2, h0 + 9.5 + k * 7.2, 5.9, 1.9);
      for (let j = 0; j < 4; j++) P.r(h0 + 3.3 - j * 0.14, 8.6 + j * 0.38, h0 + 4.7, 8.76 + j * 0.38, '#3c4046');
      P.text('TREV', h0 + 7.7, 9.35, 1.9, '#3c4046', 'italic 900 %px Arial, sans-serif'); P.text('2', h0 + 11.6, 9.35, 1.9, '#d2232a', 'italic 900 %px Arial, sans-serif');
    }
    if (h0 > 8) row(P, 1.2, h0 - 1, 1.25, 1.15, 1.1, { frame: '#e9ebec', glass: DGLASS, bars: 1 }, 6);      // the office wing
  } else if (yard && hall) {
    for (let x = h0 + 4; x + 4.2 < h1 - 2; x += 9.6) gate(P, x, x + 4.2, 4.2, '#e3e6e8');
    band(h0 + 2, h1 - 2, 6.4, 1.5);
  }
}
// the yellow brick workshop across the road
const workshop = { kind: 'brick', wall: [214, 193, 130], trim: '#e6dcb4', plinth: { h: 0.5, col: '#8d8672' }, corners: false, door: '#6b6f73', win: { w: 1.5, pitch: 3.3, T: false, bars: 2, surround: 0, frame: '#f1efe6', glass: GLASS, sill: 0.06 }, storey: 3.2, maxFloors: 2 };
// the rescue and police house: pale render under red roofs, white frames; the south wing's three red doors to Savi
const police = { kind: 'smooth', wall: '#ece6d6', trim: '#f8f5ec', plinth: { h: 0.6, col: '#8a8782' }, corners: false, door: '#7a5a48', win: { w: 1.3, pitch: 2.8, T: false, bars: 1, surround: 0, frame: '#fbfaf5', glass: GLASS, sill: 0.07 }, storey: 3.1, maxFloors: 3 };
const policePer = (W) => {
  if (!looks(W, -0.91, -0.42)) return {};
  const a = along(W, -927.3, 3204.0), b = along(W, -933.6, 3217.8);     // the south wing's face to Savi
  if (a < -1 || b > W.len + 1 || b - a < 12) return {};
  return { draw: (P) => { for (let k = 0; k < 3; k++) gate(P, a + 0.7 + k * 4.8, a + 4.3 + k * 4.8, 3.6, '#b8322a'); } };
};

const SITES = [
  !DRIVE_IN && { name: 'okta centrum', ppm: 10, at: [-2538, 2794], need: [[-2538, 2794]], fronts: [F('okta centrum', '-3_5', 5993, -2538, 2794, 30, okta)] },      // (else halls/okta.json's, open to drive into)
  { name: 'sadolin hall', ppm: 9, at: [-1647, 2828], need: [[-1647, 2828]], fronts: [F('sadolin hall', '-2_5', 6072, -1647, 2828, 62, sadolin)] },
  { name: 'savi', ppm: 10, at: [-1010, 3250], need: [[-1019, 3265], [-916, 3195], [-1099, 3357]], near: 460, fronts: [
    F('trev2', '-1_6', 6238, -1019, 3265, 50, trev), H('workshop', '-1_6', 6193, -1099, 3357, 30, workshop),
    H('rescue', '-1_6', 6139, -916, 3195, 40, police, policePer),
  ] },
].filter(Boolean);

export function createSights(scene, world, opts) { return createSites(scene, world, SITES, 'rpl', opts); }
