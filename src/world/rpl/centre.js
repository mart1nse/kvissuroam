// Rapla, batch 2 (Martin, 12 Dec 2026, kaardista "create rapla city ... research the biggest sights to see and detail
// them highly"): the town centre along Tallinna mnt from the church to the central square, from his Street View shots
// (2018 to 2026) and the Land Board's oblique air photos (measured, never pasted):
//   - Maarja-Magdaleena church (1901, the country's only two-towered country church): dressed limestone, round-arched
//     windows, the red doors, the rose window, louvred belfries under the zinc spires, crosses on the spires, the low
//     limestone churchyard wall along Tallinna mnt with its gate pillars under pointed zinc caps;
//   - the stone bridge (kivisild) over the Vigala river: limestone parapets;
//   - the health centre (pale pink render, the name in its gable) and its limestone wall, the hospital's wings behind;
//   - Valgre's house (Tallinna mnt 9: cream boards, grey shutters), the white bank house with its flags (12), the state
//     house (14), Konsum (16: red-brown brick piers to Tallinna mnt, the yellow brick gable with its triangle to
//     Hariduse), the board house with the red tiled roof (15), the white house at the square (18);
//   - the culture centre (17a): red-brown brick, dark seamed roofs, round windows over the door, the cinema wing;
//   - the central square's fountain, the planted traffic islands.
// Walls are painted a wall at a time through skinHouses (9 to 12 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import * as THREE from 'three';
import { addHouseColours, setHouseColours } from '../streetkit.js';
import * as plant from '../plantings.js';
import { RAPLA, RPL_PREVIEW } from '../../city.js';
import { F, H, n, row, shopWin, looks, mesh, shapes, createSites, ashlar, stoneWall, pillar, board, GLASS, DGLASS } from './kit.js';
import { raplaWidth, raplaWord } from './lettering.js';

// (for tools/rpl/roadfronts.py, which leaves out the blocks hand-made places paint: base: 6307, base: 5869, base: 6026, base: 6088, base: 5978, base: 6292, base: 6024, base: 6602, base: 6175, base: 6144, base: 6028)
const LIME = [206, 199, 184], ZINC = '#aab2b6', DOORRED = '#8f3a30', KBRICK = [168, 98, 72];

export function centreWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  if (RPL_PREVIEW) setHouseColours(walls, '-4_3', -3360, 1120, [{ base: 6307, x: -2720, z: 1751, wall: 0xcec7b8, reach: 34, hide: true }]);      // (Blender's church stands there: marks.js; the survey's own entry for it would win over an added one)
  else addHouseColours(walls, '-4_3', -3360, 1120, [
    e(6307, -2740, 1751, 0xcec7b8, 0xaab2b6, 12), e(6307, -2725, 1751, 0xcec7b8, 0xaab2b6, 14), e(6307, -2708, 1751, 0xcec7b8, 0xaab2b6, 14), e(6307, -2698, 1751, 0xcec7b8, 0xaab2b6, 10),
  ]);
  addHouseColours(walls, '-4_4', -3360, 1760, [
    e(5869, -2835, 1800, 0xd9cfd0, 0x5a5c62, 24), e(5869, -2812, 1815, 0xd9cfd0, 0x5a5c62, 22), e(5869, -2850, 1835, 0xe9e9e6, 0x6c6e72, 26), e(5869, -2820, 1850, 0xe9e9e6, 0x6c6e72, 26),
    e(6026, -2737, 1934, 0xe4d6b4, 0x8a8e92, 17),                                             // Valgre's house
    e(6088, -2778, 1942, 0xf1f0ec, 0x74777c, 20),                                             // the bank house
    e(5978, -2835, 1975, 0xd5d7d8, 0x6a6d72, 26), e(5978, -2812, 1985, 0xd5d7d8, 0x6a6d72, 26), e(6292, -2855, 1978, 0xd5d7d8, 0x6a6d72, 18),
    e(6024, -2821, 2028, 0xd8c08c, 0xcfd6dc, 26), e(6024, -2821, 2050, 0xd8c08c, 0xcfd6dc, 26), e(6602, -2842, 2035, 0xd8c08c, 0xcfd6dc, 24),
    e(6175, -2757, 2051, 0xb9b07c, 0xa8483a, 18),                                             // Tallinna mnt 15
    e(6144, -2817, 2089, 0xf0eee8, 0x6a4f42, 15),                                             // Tallinna mnt 18
    ...(RPL_PREVIEW ? [[-2768, 2108, 30], [-2745, 2130, 24], [-2722, 2132, 24], [-2748, 2100, 20], [-2715, 2128, 20]].map(([x, z, reach]) => ({ base: 6028, x, z, wall: 0xa86248, reach, hide: true })) : [e(6028, -2765, 2105, 0xa86248, 0x4a4e54, 24), e(6028, -2745, 2130, 0xa86248, 0x4a4e54, 24), e(6028, -2722, 2132, 0xa86248, 0x4a4e54, 20), e(6028, -2748, 2100, 0xa86248, 0x4a4e54, 16)]),      // (Blender's stands there: tools/rpl/blender/places.py)
  ]);
}

// shrubs on the roundabout by the church and on the small one at the bank house, the hedge before the health centre
if (RAPLA) {
  plant.round(-2785.4, 1770.0, 5.5, 0.9, 0.5);
  plant.round(-2758.0, 1976.5, 5.0, 0.7, 0.45);
  plant.hedge([[-2806.0, 1784.5], [-2790.5, 1791.5]], 1.3, 1.0);
}

// ------------------------------------------------------------------------------------------------ painters
const arched = (P, x, y, w, h, frame, glass, bars = 1) => {
  P.r(x - w / 2 - 0.14, y - 0.12, x + w / 2 + 0.14, y + h, frame); P.arc(x, y + h, w / 2 + 0.14, frame, Math.PI, Math.PI * 2);
  P.r(x - w / 2, y, x + w / 2, y + h, glass); P.arc(x, y + h, w / 2, glass, Math.PI, Math.PI * 2);
  for (let k = 1; k <= bars; k++) { const xx = x - w / 2 + (w * k) / (bars + 1); P.r(xx - 0.035, y, xx + 0.035, y + h + w * 0.4, frame); }
  P.r(x - w / 2, y + h - 0.04, x + w / 2, y + h + 0.04, frame);
};
// the church
function church(P, W) {
  const len = W.len, raised = W.foot > 2.5, seed = Math.round(W.mid[0] * 3 + W.mid[1] * 7);
  ashlar(P, 0, P.y0, len, P.y1, LIME, seed);
  const TRIM = '#e3ddce', GL = '#3f4c5c';
  if (raised) {                                            // the towers' upper stages: paired louvred belfry openings
    if (len > 3 && len < 8 && P.y1 - P.y0 > 6) {
      const y = Math.max(P.y0 + 1.2, Math.min(W.eaves, P.y1) - 5.2);
      for (const d of [-0.75, 0.75]) { arched(P, len / 2 + d, y, 0.95, 2.6, TRIM, '#5a5148', 0); for (let k = 0; k < 7; k++) P.r(len / 2 + d - 0.47, y + 0.2 + k * 0.36, len / 2 + d + 0.47, y + 0.3 + k * 0.36, '#8a7f72'); }
      P.r(0, y - 0.6, len, y - 0.45, TRIM);
    }
    return;
  }
  P.r(0, P.y0, len, 0.9, '#b3ac9c'); P.r(0, 0.9, len, 1.02, TRIM);
  const west = W.nx < -0.9, side = Math.abs(W.nz) > 0.9, top = Math.min(P.y1, W.eaves);
  if (west && len > 18) {                                  // the west front: the towers at its ends, the door and the rose
    const m = len / 2;
    P.r(m - 2.3, 0, m + 2.3, 6.4, TRIM); P.poly([[m - 2.6, 6.4], [m + 2.6, 6.4], [m, 8.6]], TRIM);
    P.r(m - 1.5, 0, m + 1.5, 3.6, DOORRED); P.arc(m, 3.6, 1.5, DOORRED, Math.PI, Math.PI * 2); P.r(m - 0.03, 0, m + 0.03, 5.0, '#5c241e');
    for (const d of [-1, 1]) for (let k = 0; k < 3; k++) P.r(m + d * 0.75 - 0.5, 0.3 + k * 1.05, m + d * 0.75 + 0.5, 1.15 + k * 1.05, '#7c3028');
    P.arc(m, 11.2, 1.7, TRIM); P.arc(m, 11.2, 1.4, GL); for (let k = 0; k < 8; k++) P.line(m, 11.2, m + Math.cos(k * Math.PI / 4) * 1.4, 11.2 + Math.sin(k * Math.PI / 4) * 1.4, TRIM, 0.08); P.arc(m, 11.2, 0.35, TRIM);
    for (const d of [-1, 1]) { arched(P, m + d * 3.4, 3.2, 0.7, 2.4, TRIM, GL, 0); }
    if (W.topAt(m) > 16) { arched(P, m, 14.6, 0.8, 1.6, TRIM, GL, 0); }
    for (const x of [3.25, len - 3.25]) {                  // the towers: a door-high window, slits, the clock-high pair
      arched(P, x, 2.2, 1.1, 2.8, TRIM, GL, 1);
      for (const y of [8.0, 12.6, 17.2]) if (W.topAt(x) > y + 3.5) { arched(P, x - 0.7, y, 0.7, 2.0, TRIM, GL, 0); arched(P, x + 0.7, y, 0.7, 2.0, TRIM, GL, 0); }
      for (const y of [6.9, 11.5, 16.1, 20.7]) if (W.topAt(x) > y + 1) P.r(x - 3.2, y, x + 3.2, y + 0.16, TRIM);
    }
  } else if (side && len > 30) {                           // the nave: tall round-arched windows, a door in the middle bay
    const m = n(len - 10, 4.6);
    for (let k = 0; k < m; k++) {
      const x = 8.5 + ((k + 0.5) * (len - 10)) / m;
      if (k === Math.floor(m / 2)) { P.r(x - 1.3, 0, x + 1.3, 4.3, TRIM); P.poly([[x - 1.6, 4.3], [x + 1.6, 4.3], [x, 5.6]], TRIM); P.r(x - 0.85, 0, x + 0.85, 2.7, DOORRED); P.arc(x, 2.7, 0.85, DOORRED, Math.PI, Math.PI * 2); arched(P, x, 6.6, 1.0, 2.0, TRIM, GL, 1); continue; }
      if (W.topAt(x) > 10) arched(P, x, 3.4, 1.35, 5.2, TRIM, GL, 2);
      P.r(x + ((len - 10) / m) / 2 - 0.35, 1.02, x + ((len - 10) / m) / 2 + 0.35, Math.min(top, 11), '#c6bfae');
    }
    for (const x of [3.3]) if (W.topAt(x) > 12) { arched(P, x, 2.2, 1.1, 2.8, TRIM, GL, 1); for (const y of [8.0, 12.6, 17.2]) if (W.topAt(x) > y + 3.5) { arched(P, x - 0.7, y, 0.7, 2.0, TRIM, GL, 0); arched(P, x + 0.7, y, 0.7, 2.0, TRIM, GL, 0); } }
    P.r(0, Math.min(top, 12.6) - 0.3, len, Math.min(top, 12.6), TRIM);
  } else if (len > 3.5) {                                  // the apse, the tower sides, the sacristy
    const m = n(len - 1, 4.2);
    for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; if (W.topAt(x) > 7.5) arched(P, x, 2.6, 1.0, 3.4, TRIM, GL, 1); else if (W.topAt(x) > 4.2) arched(P, x, 1.6, 0.8, 1.6, TRIM, GL, 0); }
    for (const y of [6.9, 11.5, 16.1, 20.7]) if (len < 8 && W.eaves > y + 2) P.r(0, y, len, y + 0.16, TRIM);
  }
}

// the health centre: pale pink render, white frames, the name in the gable; the hospital's white wings behind
function health(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, front = W.mid[1] < 1826 && W.mid[0] > -2850;
  P.r(0, P.y0, len, P.y1, front ? '#d9cfd0' : '#e9e9e6');
  if (raised || len < 3) return;
  P.r(0, P.y0, len, 0.8, '#8f8d8c');
  const floors = Math.max(1, Math.min(5, Math.floor((top - 1.0) / 3.1))), m = n(len - 1, front ? 2.9 : 2.6);
  for (let f = 0; f < floors; f++) for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m, y = 1.5 + f * 3.1;
    if (W.topAt(x) < y + 2.0) continue;
    if (front) P.win(x - 0.6, y, x + 0.6, y + 1.6, { frame: '#f6f5f2', glass: GLASS, T: true, surround: 0.1, sc: '#efe9e9', sill: 0.07 });
    else { P.r(x - 1.25, y - 0.1, x + 1.25, y + 1.55, '#c9cdd0'); P.grad(x - 1.15, y, x + 1.15, y + 1.45, '#8fa0b0', '#566575'); P.r(x - 0.03, y, x + 0.03, y + 1.45, '#e9e9e6'); }
  }
  if (front && looks(W, 0.43, -0.91) && len > 18) {
    P.door(len / 2 - 0.9, len / 2 + 0.9, 2.4, '#7f93a6', { frame: '#f6f5f2', panels: 1, light: 0.4 });
  }
}
// its name in letters over the porch, in the middle of the gable, whose two halves are walls of their own (painted on the wings
// before, it lay over their eaves, where there is no wall): RAPLA in the map's lettering, what the house is in narrow capitals as high
function* healthName(world, group) {
  board(group, -2819.93, 1801.5, 67.2, 68.0, 5.5, Math.atan2(0.375, -0.927), 48, (P) => {
    const c = P.c, h = 0.42, w = raplaWidth(h), x = (P.w - w - 0.26 - 3.6) / 2;
    c.fillStyle = '#5a5458'; raplaWord(c, P.X(x), P.Y(0.2), h * P.ppm);
    c.font = `700 ${Math.round(h * P.ppm / 0.716)}px Arial, sans-serif`; c.fillText('TERVISEKESKUS', P.X(x + w + 0.26), P.Y(0.2), 3.6 * P.ppm);
  }, { alpha: true, both: false, within: 260 });
}

// Valgre's house: cream boards, white corner boards, grey shutters, brown doors
const valgre = { kind: 'wood', wall: [228, 214, 180], trim: '#f6f2e6', pitch: 0.16, plinth: { h: 0.5, type: 'rubble' }, corners: 0.16, attic: { w: 0.8, h: 1.0 }, door: '#6b4a38', shutters: '#6f7378', win: { w: 0.95, pitch: 2.5, T: true, surround: 0.1, sc: '#f6f2e6', frame: '#fbf9f2', glass: GLASS, sill: 0.07 }, floors: [{ sill: 1.0, h: 1.5, shutters: '#6f7378' }, { sill: 4.1, h: 1.4, shutters: '#6f7378' }] };
const valgrePer = (W) => (looks(W, -0.96, -0.29) && W.len > 20 ? { doors: [{ x: W.len * 0.3, w: 1.1, h: 2.2, steps: 1 }, { x: W.len * 0.7, w: 1.1, h: 2.2, steps: 1 }] } : {});
// the bank house: white render, three floors of dark panes, arched brown doors and flags to the roundabout
function bank(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#f1f0ec');
  if (raised || len < 3) return;
  P.r(0, P.y0, len, 0.7, '#a5a29c'); P.r(0, top - 0.3, len, top, '#dedcd6');
  const front = looks(W, 0.94, 0.32) && len > 18, m = n(len - 1.2, 2.7);
  for (let f = 0; f < 3; f++) for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m, y = 1.3 + f * 3.2;
    if (W.topAt(x) < y + 2.2) continue;
    if (front && f === 0 && (k === 1 || k === m - 2)) { P.r(x - 0.75, 0, x + 0.75, 2.5, '#8a4a38'); P.arc(x, 2.5, 0.75, '#8a4a38', Math.PI, Math.PI * 2); P.r(x - 0.02, 0, x + 0.02, 3.2, '#5c3024'); continue; }
    P.win(x - 0.62, y, x + 0.62, y + 1.7, { frame: '#3a3d42', glass: '#56647a', bars: 1, rails: 1, fw: 0.06, sill: 0.08, sc: '#dedcd6' });
  }
  if (front) for (let k = 0; k < 3; k++) { const x = len * 0.42 + k * 1.6; P.line(x, 3.6, x + 0.5, 6.2, '#cfd2d4', 0.06); P.poly([[x + 0.5, 6.2], [x + 1.4, 5.9], [x + 1.25, 4.9], [x + 0.32, 5.2]], ['#2f66b8', '#f1c232', '#2e7d4f'][k]); }
}
// the state house: pale grey panels, ribbons of windows, the higher block the same
function stateHouse(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#d5d7d8');
  for (let x = 0; x < len; x += 3.0) P.r(x, P.y0, x + 0.04, P.y1, '#bfc2c4');
  if (len < 3) return;
  if (!raised) P.r(0, P.y0, len, 0.6, '#85888c');
  const y0 = raised ? W.foot + 0.9 : 1.4;
  for (let y = y0; y + 2.4 < P.y1; y += 3.3) for (let x = 0.5; x + 2.4 < len; x += 3.0) { if (W.topAt(x + 1.2) < y + 2.2) continue; P.r(x, y - 0.08, x + 2.5, y + 1.68, '#eceeef'); P.grad(x + 0.1, y, x + 2.4, y + 1.6, '#8a9bab', '#526171'); P.r(x + 1.22, y, x + 1.28, y + 1.6, '#eceeef'); }
  if (!raised && looks(W, 0.98, 0.17) && len > 12) shopWin(P, len * 0.3, 0.2, len * 0.7, 2.9, '#5a5e64', 4);
}
// Konsum: red-brown brick piers and shop glass to Tallinna mnt, the yellow brick gable with its triangle to Hariduse
function konsumC(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, YB = [216, 192, 140];
  const east = looks(W, 0.99, 0.14), south = looks(W, -0.14, 0.99);
  if (east && !raised) {
    P.brick(0, P.y0, len, P.y1, [150, 84, 62], 4);
    for (let x = 0.3; x < len; x += 3.6) P.r(x, 0, x + 0.6, P.y1, '#7f4634');
    for (let x = 0.9; x + 3.0 < len; x += 3.6) shopWin(P, x + 0.15, 0.4, x + 2.85, 2.9, '#3f3a38', 2);
    P.r(0, 3.2, len, 4.1, '#ece9e2');
    P.text('Konsum', len * 0.5, 3.65, 0.62, '#1f55a5'); P.text('coop', len * 0.2, 3.65, 0.6, '#1f55a5'); P.text('apteek', len * 0.8, 3.65, 0.5, '#2e7d4f');
    return;
  }
  P.brick(0, P.y0, len, P.y1, YB, 9);
  if (raised || len < 3) return;
  P.r(0, P.y0, len, 0.5, '#8d8a84');
  if (south && len > 25) {
    const m = len / 2;
    if (P.y1 > top + 2) { const a = Math.min(4.2, (P.y1 - top) * 0.6); P.poly([[m - a, top + 0.6], [m + a, top + 0.6], [m, top + 0.6 + a * 1.1]], '#5f6a76'); P.poly([[m - a + 0.5, top + 0.85], [m + a - 0.5, top + 0.85], [m, top + 0.35 + a * 1.1]], '#9fb0c0'); }
    P.r(0, 3.3, len, 3.9, '#b8a070');
    for (let x = 2.0; x + 3.6 < len; x += 4.4) { if (Math.abs(x + 1.8 - m) < 3) continue; shopWin(P, x, 0.6, x + 3.6, 2.9, '#6a5a44', 3); }
    P.r(m - 2.6, 0, m + 2.6, 3.2, '#4b4640'); P.grad(m - 2.3, 0.1, m + 2.3, 3.0, '#a9bccb', '#526476'); P.r(m - 0.05, 0.1, m + 0.05, 3.0, '#4b4640');
    P.text('Konsum', m, 4.7, 0.9, '#1f55a5');
    row(P, 2.5, len - 2.5, 5.8, 1.4, 1.6, { frame: '#6a5a44', glass: GLASS, bars: 1 }, n(len - 5, 5.5));
  } else if (len > 12) for (let x = 3; x + 2 < len; x += 7) P.win(x, Math.min(4.6, top - 2.6), x + 2.0, Math.min(4.6, top - 2.6) + 1.3, { frame: '#6a5a44', glass: DGLASS, bars: 1, sill: 0.06 });
}
// Tallinna mnt 15: olive boards between brown posts and rails, white-framed panes, the gabled porch
const t15 = { kind: 'wood', wall: [186, 178, 122], trim: '#6b4a38', pitch: 0.15, plinth: { h: 0.55, type: 'rubble' }, corners: 0.18, belts: [3.2], attic: { w: 0.8, h: 0.9 }, door: '#6b4a38', win: { w: 1.05, pitch: 2.5, T: true, surround: 0.1, sc: '#6b4a38', frame: '#fbf9f2', glass: GLASS, sill: 0.07 }, floors: [{ sill: 1.0, h: 1.5 }] };
const t15Per = (W) => (looks(W, -0.98, -0.22) && W.len > 9 ? { doors: [{ x: W.len * 0.5, w: 1.2, h: 2.2, canopy: '#a8483a', steps: 2 }] } : {});
// Tallinna mnt 18: white render, shop glass downstairs to the road, dark-framed panes above
const t18 = { kind: 'smooth', wall: '#f0eee8', trim: '#f8f7f3', plinth: { h: 0.5, col: '#9a9792' }, corners: false, attic: { w: 0.8, h: 1.0 }, door: '#5f4a3c', win: { w: 1.1, pitch: 2.7, T: false, bars: 1, surround: 0, frame: '#5a5048', glass: GLASS, sill: 0.07 }, floors: [{ sill: 1.0, h: 1.6 }, { sill: 4.1, h: 1.4 }] };
const t18Per = (W) => (looks(W, 0.98, 0.16) && W.len > 20 ? { doors: [{ x: W.len * 0.5, w: 1.2, h: 2.3, light: 0.4 }], floors: [{ sill: 0.7, h: 2.0, w: 1.9 }, { sill: 4.1, h: 1.4 }] } : {});

// the culture centre: red-brown brick, white-framed panes under flat brick arches, round windows high on the fronts to
// Tallinna mnt, the doors under them; the cinema wing's glass to the square
function kultuur(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, KBRICK, Math.round(W.mid[0]));
  if (raised || len < 2.5) return;
  P.r(0, P.y0, len, 0.6, '#7c5a48');
  const west = looks(W, -0.99, -0.14), south = looks(W, -0.14, 0.99) && W.mid[1] > 2128;
  const m = n(len - 1.2, 3.1), two = top > 6.6;
  for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
    if (west && len > 12 && k === Math.floor(m / 2)) { P.r(x - 1.4, 0, x + 1.4, 3.3, '#e9e2d2'); P.door(x - 1.0, x + 1.0, 2.6, '#5a3a2c', { frame: '#e9e2d2', panels: 2, light: 0.5 }); P.text('KULTUURIKESKUS', x, 3.9, 0.36, '#f1ead8'); continue; }
    if (south && len > 20) { shopWin(P, x - 1.2, 0.5, x + 1.2, 3.0, '#4a3a32', 2); if (two) P.win(x - 0.6, 4.5, x + 0.6, 6.0, { frame: '#f2ede0', glass: GLASS, bars: 1, sill: 0.08 }); continue; }
    if (W.topAt(x) > 3.6) { P.r(x - 0.75, 2.75, x + 0.75, 3.0, '#8c4c38'); P.win(x - 0.6, 1.1, x + 0.6, 2.8, { frame: '#f2ede0', glass: GLASS, T: true, sill: 0.08, sc: '#e9e2d2' }); }
    if (two && W.topAt(x) > 6.9) { if (west) { P.arc(x, 5.3, 0.62, '#e9e2d2'); P.arc(x, 5.3, 0.46, GLASS); } else P.win(x - 0.6, 4.4, x + 0.6, 5.9, { frame: '#f2ede0', glass: GLASS, T: true, sill: 0.08, sc: '#e9e2d2' }); }
  }
  if (west && P.y1 > top + 1.2) for (const d of [-1.6, 0, 1.6]) { P.arc(len / 2 + d, top + 0.5, 0.5, '#e9e2d2'); P.arc(len / 2 + d, top + 0.5, 0.36, GLASS); }
  P.r(0, top - 0.25, len, top, '#8c4c38');
}

// ------------------------------------------------------------------------------------------------ parts
function* churchParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the crosses on the two spires
  for (const [x, z, y] of [[-2740.9, 1743.6, 105.2], [-2740.0, 1759.5, 104.7]]) { K.bar([x, y - 0.3, z], [x, y + 2.3, z], 0.14, 0x3c3e42); K.bar([x, y + 1.5, z - 0.6], [x, y + 1.5, z + 0.6], 0.12, 0x3c3e42); K.post(x, z, y - 0.3, y + 0.1, 0.22, 0xc9a548, 6); }
  yield;
  // the churchyard's low limestone wall along Tallinna mnt, the gate before the west door between two pillars
  stoneWall(K, world, [[-2764.0, 1727.0], [-2763.4, 1736.0], [-2762.0, 1749.2]]);      // (its north end stops short of the roundabout's exit lane)
  stoneWall(K, world, [[-2761.6, 1754.6], [-2760.6, 1765.0], [-2757.8, 1777.5]]);
  pillar(K, world, -2761.95, 1749.9); pillar(K, world, -2761.65, 1753.9);
  pillar(K, world, -2764.05, 1726.6, 2.0, 0.75); pillar(K, world, -2757.6, 1778.0, 2.0, 0.75);
  yield;
  // the War of Independence memorial south of the church: a grey stone on its steps
  { const x = -2749.4, z = 1776.2, g = h(x, z); K.box(x, z, g, g + 0.3, 3.2, 3.2, 0, 0xb9b4a8, 0xc6c1b5); K.box(x, z, g + 0.3, g + 0.6, 2.2, 2.2, 0, 0xb9b4a8, 0xc6c1b5); K.box(x, z, g + 0.6, g + 3.4, 1.1, 0.8, 0, 0x8f8f8c, 0x9c9c98); }
  if (!RPL_PREVIEW) mesh(K, group, shadows, 700);        // (the preview's are Blender's, marks.js: here only what stops a car)
}
function* bridgeParts(world, group, shadows) {
  const K = shapes(), LINES = [[[-2753.8, 1859.1], [-2751.75, 1884.9]], [[-2745.65, 1858.7], [-2743.7, 1884.9]]];
  if (RPL_PREVIEW) {                                    // (Blender's, stone by stone: tools/rpl/blender/places.py `sild`; what a car meets is the same)
    world.addSolids(LINES.map(([a, b]) => ({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, hz: 0.25 })));
    return;
  }
  // the stone bridge's parapets at the edges of its narrow deck (measured on the air photo: the deck is 5.6 m between
  // them, its axis a little off the map's road line; people walk over the two footbridges beside it)
  for (const [a, b] of LINES) {
    stoneWall(K, world, [a, b], 0.95, 0.5, undefined, undefined, (x, z) => world.topAt(x, z, 1));      // (on the deck, not on the river bed under it)
    for (const [px, pz] of [a, b]) { const g = world.topAt(px, pz, 1); K.box(px, pz, g - 0.2, g + 1.35, 0.8, 0.8, Math.atan2(-(b[1] - a[1]), b[0] - a[0]), 0xc4bdad, 0xd2ccbe); }
  }
  yield;
  mesh(K, group, shadows, 500);
}

const POOL_Y = 61.55;                                   // (a finger under what the recipe prints)
let poolWater = null;

function* squareParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the fountain on the central square: a round granite basin, the water, a low jet's column
  // (under ?fin=1 the square is Blender's, tools/rpl/blender/places.py `valjak`: its pool lies level with the slabs, a car
  // drives through it; the water is a piece of the map's own, so it mirrors)
  if (RPL_PREVIEW) {
    if (poolWater) {
      const geo = new THREE.CircleGeometry(5.32, 40).rotateX(-Math.PI / 2).translate(-2770.8, POOL_Y, 2158.7), P = geo.attributes.position, uv = geo.attributes.uv;
      for (let i = 0; i < P.count; i++) uv.setXY(i, P.getX(i), P.getZ(i));                    // (its ripples in metres)
      poolWater(geo, POOL_Y);
    }
  }
  else { const x = -2771.3, z = 2158.6, g = h(x, z); K.post(x, z, g, g + 0.5, 5.0, 0xa9a6a0, 20); K.post(x, z, g + 0.42, g + 0.44, 4.6, 0x8fb4c8, 20, 0.01); K.post(x, z, g + 0.4, g + 1.5, 0.35, 0xdfe9ee, 8, 0.12);
    world.addSolids([{ x, z, yaw: 0, hx: 3.6, hz: 3.6 }]); }
  // the two sculptures on Tallinna mnt: a bronze head on a plinth, the manor lord's figure
  { const x = -2781.8, z = 2112.9, g = h(x, z); K.box(x, z, g, g + 1.1, 0.8, 0.8, 0, 0x8f8c86, 0x9c9a94); K.post(x, z, g + 1.1, g + 1.9, 0.38, 0x6a5a48, 8, 0.3); }
  { const x = -2803.8, z = 2099.5, g = h(x, z); K.box(x, z, g, g + 0.25, 1.0, 1.0, 0, 0x8f8c86, 0x9c9a94); K.post(x, z, g + 0.25, g + 1.5, 0.26, 0x5f5648, 7, 0.2); K.post(x, z, g + 1.5, g + 1.85, 0.16, 0x5f5648, 7, 0.13); }
  yield;
  mesh(K, group, shadows, 400);
}

// ------------------------------------------------------------------------------------------------ the place
const SITES = [
  { name: 'church', ppm: 11, at: [-2725, 1751], need: [[-2725, 1751], [-2760, 1770]], build: churchParts, fronts: RPL_PREVIEW ? null : [
    F('church', '-4_3', 6307, -2719, 1751, 34, church),
  ] },
  { name: 'kivisild', at: [-2749, 1872], need: [[-2749, 1872]], build: bridgeParts },
  { name: 'health centre', ppm: 9, at: [-2830, 1830], need: [[-2830, 1830], [-2800, 1860]], build: healthName, fronts: [
    F('health centre', '-4_4', 5869, -2832, 1829, 62, health),
  ] },
  { name: 'tallinna mnt 9-14', ppm: 11, at: [-2780, 1960], need: [[-2737, 1934], [-2823, 1983]], fronts: [
    H('valgre', '-4_4', 6026, -2737, 1934, 18, valgre, valgrePer),
    F('bank house', '-4_4', 6088, -2778, 1942, 22, bank),
    F('state house', '-4_4', 5978, -2823, 1983, 40, stateHouse), F('state house west', '-4_4', 6292, -2855, 1978, 20, stateHouse),
  ] },
  { name: 'konsum', ppm: 10, at: [-2810, 2045], need: [[-2821, 2037], [-2757, 2051]], fronts: [
    F('konsum', '-4_4', 6024, -2821, 2037, 34, konsumC), F('konsum west', '-4_4', 6602, -2842, 2035, 25, konsumC),
    H('tallinna 15', '-4_4', 6175, -2757, 2051, 20, t15, t15Per),
    H('tallinna 18', '-4_4', 6144, -2817, 2089, 16, t18, t18Per),
  ] },
  { name: 'kultuurikeskus', ppm: 10, at: [-2750, 2115], need: [[-2744, 2113], [-2771, 2158]], build: squareParts, fronts: RPL_PREVIEW ? null : [
    F('kultuurikeskus', '-4_4', 6028, -2744, 2113, 48, kultuur),
  ] },
];

export function createCentre(scene, world, opts) { poolWater = opts.water; return createSites(scene, world, SITES, 'rpl', opts); }
