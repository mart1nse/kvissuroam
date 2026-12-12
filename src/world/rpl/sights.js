// Rapla, batch 4 (Martin, 12 Dec 2026, kaardista "create rapla city ... research the biggest sights to see and detail
// them highly"): sights and big houses off the two main streets, from the Land Board's oblique air photos and his
// Street View shots of Viljandi mnt (measured, never pasted):
//   - Okta Centrum (Mahlamäe 10; 1977, Toomas Rein and Aulo Padar, a listed monument): the white octagon with its two
//     ribbons of windows, the black roof stepping up in white glazed rings;
//   - Sadolin Spordihoone: the white hall on its brown foot, the name to its car park;
//   - TREV-2's grey hall on Viljandi mnt (the band of windows high on the road side, the name over its west end, the
//     low office wing, the gates to the yard), the yellow workshop across the road, the rescue and police house on
//     Savi (pale render, red roofs, the three red doors of the fire engines).
// Walls are painted a wall at a time through skinHouses (9 to 11 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import { addHouseColours } from '../streetkit.js';
import { F, H, row, sheet, gate, looks, along, createSites, GLASS, DGLASS } from './kit.js';

// (for tools/rpl/roadfronts.py, which leaves out the blocks hand-made places paint: base: 5993, base: 6072, base: 6238, base: 6193, base: 6139)
export function sightsWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '-3_5', -2720, 2400, [e(5993, -2538, 2794, 0xf1f0ec, 0x2c2e31, 30)]);
  addHouseColours(walls, '-2_5', -2080, 2400, [e(6072, -1660, 2815, 0xf0f0ee, 0x8d9296, 34), e(6072, -1635, 2840, 0xf0f0ee, 0x8d9296, 34)]);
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
// Sadolin Spordihoone: white sheet, a brown foot, the name
function sadolin(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  sheet(P, 0, P.y0, len, P.y1, '#f0f0ee', '#e2e3e1', 0.5);
  if (raised) return;
  P.r(0, P.y0, len, 1.4, '#6f5546');
  if (len > 30 && (looks(W, 0.53, -0.85) || looks(W, -0.85, -0.53))) {
    P.text('SADOLIN', len * 0.5, top - 1.5, 1.3, '#d2232a', '700 %px Arial, sans-serif'); P.text('SPORDIHOONE', len * 0.5, top - 2.8, 0.7, '#3c4046', '700 %px Arial, sans-serif');
    P.r(len * 0.44, 0, len * 0.56, 3.0, '#3c4046'); P.grad(len * 0.45, 0.1, len * 0.55, 2.8, '#a9bccb', '#526476');
  } else if (len > 20) for (let x = 4; x + 2.4 < len; x += 8) P.win(x, 2.2, x + 2.4, 3.6, { frame: '#d9dbdc', glass: GLASS, bars: 2, sill: 0.06 });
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
  { name: 'okta centrum', ppm: 10, at: [-2538, 2794], need: [[-2538, 2794]], fronts: [F('okta centrum', '-3_5', 5993, -2538, 2794, 30, okta)] },
  { name: 'sadolin hall', ppm: 9, at: [-1647, 2828], need: [[-1647, 2828]], fronts: [F('sadolin hall', '-2_5', 6072, -1647, 2828, 62, sadolin)] },
  { name: 'savi', ppm: 10, at: [-1010, 3250], need: [[-1019, 3265], [-916, 3195], [-1099, 3357]], near: 460, fronts: [
    F('trev2', '-1_6', 6238, -1019, 3265, 50, trev), H('workshop', '-1_6', 6193, -1099, 3357, 30, workshop),
    H('rescue', '-1_6', 6139, -916, 3195, 40, police, policePer),
  ] },
];

export function createSights(scene, world, opts) { return createSites(scene, world, SITES, 'rpl', opts); }
