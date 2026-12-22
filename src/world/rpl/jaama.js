// Rapla, batch 1 (Martin, 12 Dec 2026, kaardista "create rapla city"): the Jaama end of Viljandi mnt and Jaama tn up
// to the railway station, from his Street View shots (2011, 2019, March and May 2023) and the Land Board's oblique air
// photos of 2022 to 2024 (measured, never pasted):
//   - Coop Konsum Ehituskeskus (Viljandi mnt 126): pale silicate brick under a brown board gable, the name over the
//     door on the car park's end, yellow and blue banners in the roadside windows, the door's canopy, three flags;
//   - the Hepa station (124): pink canopy fascia with the name, the pink price pylon on the grass island, flags, the
//     beige shop with pink frames; the blue timber yard hall behind it (124a);
//   - the dairy (91): pale blue halls with white fins to the road, the three-storey office with its stair tower, the
//     tall blue tower block; the old silicate boiler houses with their guyed steel chimney, the two rusty tanks;
//   - Viljandi mnt 118's white flats behind their hedge, the yellow house with the red tiled roof (89), the brick barn,
//     the four-storey brick mill with its round windows and the concrete hall beside it (Jaama 2, 4);
//   - the railway station (red brick, cream trim), the red rendered building beside it, the grey flats of Jaama 7, the
//     old brick railway house, the flower bed in the turning circle.
// Walls are painted a wall at a time through skinHouses (9 to 12 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import { addHouseColours } from '../streetkit.js';
import * as plant from '../plantings.js';
import { RAPLA, RPL_PREVIEW } from '../../city.js';
import { F, H, n, row, shopWin, sheet, gate, looks, mesh, board, shapes, createSites, paintWall, GLASS, DGLASS } from './kit.js';

// (for tools/rpl/roadfronts.py, which leaves out the blocks hand-made places paint: base: 6337, base: 6345, base: 6313, base: 6370, base: 6375, base: 6247, base: 6264, base: 6223, base: 6216, base: 6195, base: 6290, base: 6170, base: 6189, base: 6205, base: 6179, base: 6273, base: 6130, base: 6187, base: 6196, base: 6172, base: 6144, base: 6169, base: 6176, base: 6171, base: 6142)
const PINK = '#e2457c', BROWN = '#5b4435', SIL = [226, 221, 208], OLDSIL = [205, 201, 192], BRICK = [152, 74, 56], PALEBLUE = '#a9c4df';

export function jaamaWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '0_6', -800, 3040, [
    e(6337, -395, 3650, 0xe2ddd0, 0xb9c3cc, 22), e(6337, -372, 3672, 0xe2ddd0, 0xb9c3cc, 22), e(6337, -355, 3692, 0xe2ddd0, 0xb9c3cc, 22),    // Konsum Ehituskeskus
    e(6370, -459, 3627, 0xd9cdb4, 0x8d9299, 14),                                              // Hepa's shop
    e(6375, -488, 3660, 0x8ea6bd, 0xd9dde0, 30),                                              // the timber yard hall
    e(6247, -510, 3530, 0xa9c4df, 0x5c6066, 26), e(6247, -480, 3545, 0xa9c4df, 0x5c6066, 26),  // the dairy
    e(6264, -470, 3525, 0xa9c4df, 0x5c6066, 30), e(6264, -435, 3545, 0xa9c4df, 0x5c6066, 20),
    e(6223, -457, 3503, 0xa9c4df, 0x5c6066, 34), e(6216, -491, 3485, 0xa9c4df, 0x5c6066, 18), e(6195, -506, 3475, 0xa9c4df, 0x9ea6ad, 16),
    e(6290, -450, 3552, 0xeef0f2, 0x6a6e74, 18),
    e(6170, -598, 3476, 0xcdc9c0, 0x77787a, 14), e(6189, -609, 3474, 0xcdc9c0, 0x77787a, 14), e(6205, -633, 3474, 0xc4c1ba, 0x6c6e72, 18),
    e(6179, -564, 3481, 0xbdbab2, 0x55585c, 34), e(6179, -545, 3470, 0xbdbab2, 0x55585c, 24),
    e(6273, -603, 3530, 0xeeeeea, 0x6a5348, 16),                                              // Viljandi mnt 118
    e(6130, -670, 3443, 0xe3c56b, 0xa8483a, 14),                                              // the yellow house
    e(6187, -647, 3429, 0x984a38, 0x8a8c8e, 15),                                              // the brick barn
    e(6196, -628, 3397, 0x924a38, 0x6f7174, 24), e(6172, -626, 3421, 0xa9a8a2, 0x6c6e70, 16),  // the mill, its concrete hall
    e(6144, -595, 3420, 0xbdbab2, 0x5f6164, 34), e(6169, -569, 3404, 0xb3b1ab, 0x66686b, 20),
    RPL_PREVIEW ? { base: 6176, x: -546, z: 3319, wall: 0x9e4836, reach: 20, hide: true } : e(6176, -546, 3319, 0x9e4836, 0x4a4442, 18),                                              // the station
    e(6171, -521, 3358, 0xa8433a, 0x3c3e42, 11),
    e(6142, -596, 3294, 0xcdcbc6, 0x7a7c80, 28),                                              // Jaama 7
    e(6170, -591, 3259, 0x9a4c3a, 0x8f9194, 11),                                              // the railway house
  ]);
  addHouseColours(walls, '0_7', -800, 3680, [
    e(6345, -394, 3717, 0xdcd8cf, 0x8a8880, 36), e(6313, -411, 3760, 0xdcd8cf, 0x8a8880, 36),
  ]);
}

// the hedge along the road before Viljandi mnt 118, the station's hedge by its car park, the flower bed in the turning
// circle before the station (the map's own leafy lumps)
if (RAPLA) {
  plant.hedge([[-614.5, 3510.2], [-590.0, 3522.0]], 1.5, 1.2);
  plant.round(-568.6, 3336.0, 2.6, 0.5);
}

// ------------------------------------------------------------------------------------------------ painters
// Konsum Ehituskeskus
function konsum(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  if (raised) { P.boards(0, P.y0, len, P.y1, [91, 68, 53], 0.18, true); return; }
  P.brick(0, P.y0, len, P.y1, SIL, 7);
  P.r(0, P.y0, len, 0.35, '#8e8a84');
  const front = looks(W, -0.66, -0.75) && len > 20, road = looks(W, 0.75, -0.66) && len > 50;
  if (front) {                                             // the car park's end: the boarded gable, the name, the shop glass
    P.boards(0, 5.2, len, P.y1, [91, 68, 53], 0.18, true);
    P.r(0, 3.6, len, 5.2, '#f1efe9');
    P.r(1.0, 3.75, 6.6, 5.05, '#fdfdfb'); P.text('coop', 3.8, 4.42, 1.15, '#1f55a5', '700 %px Arial, sans-serif');
    P.text('Konsum', len * 0.47, 4.42, 0.8, '#2c3a52', '700 %px Arial, sans-serif'); P.r(len * 0.61, 3.9, len * 0.61 + 0.06, 4.95, '#2c3a52');
    P.text('Ehituskeskus', len * 0.78, 4.42, 0.62, '#2c3a52', '700 %px Arial, sans-serif');
    for (const [a, b] of [[1.2, len * 0.38], [len * 0.62, len - 1.2]]) {
      shopWin(P, a, 0.7, b, 3.0, '#d9d6cf', Math.round((b - a) / 2.2));
      for (let x = a + 0.3, k = 0; x + 1.7 < b; x += 2.2, k++) { P.r(x, 0.9, x + 1.6, 2.8, k % 2 ? '#f4d23c' : '#2a5db0'); P.text('K', x + 0.8, 1.85, 1.2, k % 2 ? '#2a5db0' : '#f4d23c'); }
    }
    P.r(len * 0.4, 0, len * 0.6, 3.2, '#3d444c'); P.grad(len * 0.42, 0.1, len * 0.58, 3.0, '#a9bccb', '#506274'); P.r(len * 0.5 - 0.05, 0.1, len * 0.5 + 0.05, 3.0, '#3d444c');
  } else if (road) {                                       // the long wall to Viljandi mnt: banners in the high windows, coolers
    P.r(0, top - 0.75, len, top, BROWN);
    const m = n(len - 12, 4.6);
    for (let k = 0; k < m; k++) {
      const x = 2 + ((k + 0.5) * (len - 12)) / m;
      P.r(x - 1.4, 2.5, x + 1.4, 4.3, '#eceae4');
      if (k % 3 !== 1) { P.r(x - 1.3, 2.6, x + 1.3, 4.2, k % 2 ? '#f4d23c' : '#2a5db0'); P.text('K', x, 3.4, 1.3, k % 2 ? '#2a5db0' : '#f4d23c'); } else P.grad(x - 1.3, 2.6, x + 1.3, 4.2, '#8ea0b2', '#5a6a7c');
      if (k % 2) { P.r(x + 1.7, 4.6, x + 2.7, 5.4, '#d7d9da'); P.arc(x + 2.2, 5.0, 0.3, '#9da2a6'); }
    }
    P.r(len - 9.0, 3.0, len - 1.0, 5.6, '#fdfdfb'); P.r(len - 9.0, 3.0, len - 1.0, 3.25, '#1f55a5'); P.text('coop', len - 5.0, 4.45, 1.6, '#1f55a5');
  } else {
    P.r(0, top - 0.75, len, top, BROWN);
    if (len > 20 && looks(W, -0.75, 0.66)) for (let x = 6; x + 4 < len; x += 11) gate(P, x, x + 3.6, 3.4, '#6f7d86');
  }
}
// the old limewashed stores behind it
const oldStore = { kind: 'plaster', wall: [222, 218, 208], trim: '#cfcabf', plinth: { h: 0.5, type: 'rubble' }, corners: false, eaves: false, attic: false, weather: 0.5, door: '#6b5a48', win: { w: 0.9, pitch: 5.2, T: false, bars: 1, rails: 1, surround: 0, frame: '#8a8478', glass: DGLASS, sill: 0.05 }, floors: [{ sill: 1.5, h: 0.9 }] };
const oldStoreDoors = (W) => (W.len > 30 ? { doors: [0.2, 0.5, 0.8].map((k) => ({ x: W.len * k, w: 2.6, h: 2.7, col: '#6b5a48', panels: 3, light: 0 })) } : {});

// Hepa's shop: beige render, pink frames and a pink band under the eaves, the door to the pumps
const hepaShop = { kind: 'smooth', wall: '#d9cdb4', trim: PINK, plinth: { h: 0.4, col: '#8d8a86' }, corners: false, eaves: 0.4, attic: false, door: '#e9e6e0', win: { w: 1.7, pitch: 3.2, T: false, bars: 1, surround: 0, frame: PINK, glass: '#6f8296', sill: 0.05 }, floors: [{ sill: 0.9, h: 1.5 }] };
const hepaPer = (W) => (looks(W, 0.44, -0.9) && W.len > 12 ? { doors: [{ x: W.len * 0.5, w: 1.8, h: 2.3, col: '#7f93a6', frame: PINK, light: 0.3, panels: 1 }], draw: (P) => P.text('Pood', W.len * 0.5, 2.95, 0.42, PINK) } : {});

// the timber yard's hall: blue-grey sheet, a darker band under the roof, tall doors, the trade's name to the station
function yardHall(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  sheet(P, 0, P.y0, len, P.y1, '#8ea6bd', '#8199b0');
  P.r(0, top - 1.2, len, top, '#3f5f8a');
  if (raised) return;
  P.r(0, P.y0, len, 0.5, '#e3c84a');
  if (looks(W, 0.44, -0.9) && len > 25) { gate(P, len * 0.2, len * 0.2 + 4.2, 4.4, '#dfe3e6'); gate(P, len * 0.62, len * 0.62 + 4.2, 4.4, '#dfe3e6'); P.text('PUIDU MÜÜK', len * 0.5, top - 0.6, 0.75, '#f2f4f5'); }
  else if (len > 15) gate(P, len * 0.5 - 2.1, len * 0.5 + 2.1, 4.4, '#dfe3e6');
}

// the dairy's halls: pale blue sheet, white fins to the road, a grey foot
function dairyHall(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  sheet(P, 0, P.y0, len, P.y1, PALEBLUE, '#9ab7d4', 0.6);
  P.r(0, top - 0.3, len, top, '#e9edf0');
  if (raised) return;
  P.r(0, P.y0, len, 0.6, '#8f9296');
  if (looks(W, -0.5, 0.87) && len > 40) for (let x = 1.5; x < len; x += 3.0) { P.r(x - 0.22, 0.6, x + 0.22, top - 0.3, '#eef1f3'); P.r(x + 0.22, 0.6, x + 0.3, top - 0.3, '#8ea9c4'); }
  else if (len > 18 && top > 7) for (let x = 4; x + 4 < len; x += 14) gate(P, x, x + 3.8, 4.0, '#3f6fb4');
}
// the tall tower block: the same blue in big panels, a louvre high up
function dairyTower(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, PALEBLUE);
  for (let y = 3; y < top; y += 3) P.r(0, y, len, y + 0.04, '#93b1cf');
  for (let x = 0; x < len; x += 3) P.r(x, P.y0, x + 0.04, P.y1, '#93b1cf');
  P.r(0, top - 0.4, len, top, '#e9edf0');
  if (len > 12 && top > 18) { P.r(len * 0.3, top - 5.0, len * 0.7, top - 3.2, '#7d8fa3'); for (let y = top - 4.9; y < top - 3.2; y += 0.25) P.r(len * 0.3, y, len * 0.7, y + 0.06, '#5f7084'); }
}
// the office: white bands and blue panels between ribbons of windows on three floors, the pale stair tower at the road
// front's left end, blue doors low down on the yard's side
function dairyOffice(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#eef0f2');
  if (raised) { P.r(0, P.y0, len, P.y1, PALEBLUE); return; }
  const front = looks(W, -0.5, 0.87) && len > 14, x0 = front ? 4.6 : 0.6;
  for (let f = 0; f < 3; f++) {
    const y = 1.1 + f * 3.9;
    for (let x = x0 + 0.15, k = 0; x + 1.5 < len - 0.5; x += 1.75, k++) {
      if (Math.min(W.topAt(x), W.topAt(x + 1.5)) < y + 3.0) continue;
      P.r(x - 0.15, y + 1.9, x + 1.65, y + 2.9, '#4f80c2'); P.r(x - 0.15, y, x + 1.65, y + 1.9, '#dfe3e6');
      P.grad(x, y + 0.12, x + 1.5, y + 1.78, k % 4 === 3 ? '#4f80c2' : '#8fa4b8', k % 4 === 3 ? '#4775b5' : '#55677a');
    }
  }
  P.r(0, P.y0, len, 0.5, '#7f8388');
  if (front) {                                             // the stair tower: pale panels, a strip of glass up its middle
    P.r(0, 0.5, 4.2, P.y1, '#e3d9c2'); P.r(1.5, 2.6, 2.7, top - 1.0, '#6f8296');
    for (let y = 2.6; y < top - 1.0; y += 1.3) P.r(1.5, y, 2.7, y + 0.06, '#e3d9c2');
    P.door(1.5, 2.7, 2.2, '#4f80c2', { frame: '#e9edf0', panels: 1, light: 0 });
  } else if (looks(W, 0.87, 0.5) && len > 12) { gate(P, len * 0.25, len * 0.25 + 3.4, 3.6, '#3f6fb4'); gate(P, len * 0.6, len * 0.6 + 3.4, 3.6, '#3f6fb4'); }
}
// the old boiler houses by the road: grey-white silicate gone streaky, steel-framed panes, green doors
function oldPlant(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, OLDSIL, 11);
  P.weather(0, P.y0, len, P.y1, 1.3, Math.round(W.mid[0]));
  if (raised) return;
  P.r(0, P.y0, len, 0.4, '#8a8782');
  const road = W.nz > 0.85;
  if (road && len > 8) {
    const m = n(len - 2, 5.5);
    for (let k = 0; k < m; k++) {
      const x = 1 + ((k + 0.5) * (len - 2)) / m;
      if (top > 9) P.win(x - 1.1, 5.2, x + 1.1, 8.4, { frame: '#8f8f8a', glass: '#4f5a66', bars: 3, rails: 5, fw: 0.05, sill: 0.1, sc: '#bdb9b0' });
      if (k % 2 === 0) gate(P, x - 1.5, x + 1.5, 3.3, '#5f8a6a', 'rgba(0,0,0,0.12)'); else P.win(x - 1.1, 1.3, x + 1.1, 3.4, { frame: '#8f8f8a', glass: '#4f5a66', bars: 3, rails: 3, fw: 0.05, sill: 0.1, sc: '#bdb9b0' });
    }
  } else if (len > 10) for (let x = 3; x + 2.2 < len; x += 6.5) P.win(x, Math.min(4.6, top - 3.4), x + 2.2, Math.min(4.6, top - 3.4) + 2.4, { frame: '#8f8f8a', glass: '#4f5a66', bars: 3, rails: 3, fw: 0.05, sill: 0.1, sc: '#bdb9b0' });
}

// Viljandi mnt 118: white render, two floors of three-light windows
const flats118 = { kind: 'smooth', wall: '#eeeeea', trim: '#f6f5f1', plinth: { h: 0.7, col: '#9a9894' }, corners: false, attic: { w: 0.8, h: 0.9 }, door: '#7a5a48', win: { w: 1.45, pitch: 3.1, T: false, bars: 2, surround: 0, frame: '#fbfaf6', glass: GLASS, sill: 0.08 }, floors: [{ sill: 1.5, h: 1.5 }, { sill: 4.6, h: 1.5 }] };
// the yellow house: yellow render, white bands and frames, big panes downstairs
const yellow = { kind: 'smooth', wall: '#e3c56b', trim: '#f6f1e4', plinth: { h: 0.55, col: '#a39d94' }, corners: 0.22, belts: [3.5], attic: { w: 0.9, h: 1.2 }, door: '#6b4a3a', win: { w: 1.15, pitch: 2.9, T: true, surround: 0.12, sc: '#f6f1e4', frame: '#fbf8f0', glass: GLASS, sill: 0.08 }, floors: [{ sill: 1.0, h: 1.9, w: 1.5 }, { sill: 4.5, h: 1.6 }] };
const yellowPer = (W) => (looks(W, 0.94, 0.35) && W.len > 6 ? { doors: [{ x: W.len * 0.5, w: 1.1, h: 2.3, panels: 2, light: 0.4, steps: 2 }] } : {});
// the brick barn: red brick, a few low panes, plank doors on its yard side
const barn = { kind: 'brick', wall: BRICK, trim: '#c9b9a4', plinth: { h: 0.45, type: 'rubble' }, eaves: false, attic: { w: 0.7, h: 0.9 }, weather: 0.5, door: '#6f6a62', win: { w: 0.9, pitch: 4.6, T: false, bars: 1, rails: 1, surround: 0, frame: '#d8d2c6', glass: DGLASS, sill: 0.06 }, floors: [{ sill: 1.4, h: 0.9 }] };
const barnPer = (W) => (looks(W, 0.8, -0.6) && W.len > 20 ? { doors: [{ x: W.len * 0.3, w: 2.4, h: 2.6, panels: 3, light: 0 }, { x: W.len * 0.7, w: 2.4, h: 2.6, panels: 3, light: 0 }] } : {});

// the mill: dark red brick, four floors of small arched windows, round ones under the eaves
function mill(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [146, 74, 56], 5);
  P.weather(0, P.y0, len, P.y1, 0.9, Math.round(W.mid[1]));
  if (raised || len < 5) return;
  P.r(0, P.y0, len, 0.6, '#7d7873');
  const m = n(len - 1.5, 3.3), floors = Math.max(1, Math.min(4, Math.floor((top - 1.4) / 2.9)));
  for (let k = 0; k < m; k++) {
    const x = 0.75 + ((k + 0.5) * (len - 1.5)) / m;
    for (let f = 0; f < floors; f++) {
      const y = 1.3 + f * 2.9;
      if (f === floors - 1 && floors > 2) { P.arc(x, y + 0.75, 0.62, '#b7a48f'); P.arc(x, y + 0.75, 0.47, '#39424c'); continue; }
      P.r(x - 0.62, y - 0.1, x + 0.62, y + 1.5, '#b7a48f'); P.arc(x, y + 1.5, 0.62, '#b7a48f', Math.PI, Math.PI * 2);
      P.r(x - 0.5, y, x + 0.5, y + 1.5, f === 0 && k % 3 === 1 ? '#8b8378' : '#39424c'); P.arc(x, y + 1.5, 0.5, f === 0 && k % 3 === 1 ? '#8b8378' : '#39424c', Math.PI, Math.PI * 2);
      P.r(x - 0.03, y, x + 0.03, y + 1.9, '#b7a48f');
    }
  }
  P.r(0, top - 0.35, len, top, '#7c3c2e');
}
// the concrete halls round it: grey panels with their joints, a band of small panes under the roof
function concrete(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#a9a8a2');
  for (let x = 0; x < len; x += 6) P.r(x, P.y0, x + 0.06, P.y1, '#8f8e88');
  for (let y = 1.2; y < top; y += 1.2) P.r(0, y, len, y + 0.04, '#9b9a94');
  P.weather(0, P.y0, len, P.y1, 0.9, Math.round(W.mid[0]));
  if (raised || len < 8) return;
  if (top > 5.5) { P.r(0.8, top - 2.4, len - 0.8, top - 1.0, '#6f7377'); for (let x = 0.9; x + 1.0 < len - 0.8; x += 1.2) P.grad(x, top - 2.3, x + 1.0, top - 1.1, '#8a9aa8', '#56616c'); }
  if (len > 20) for (let x = 5; x + 3.6 < len; x += 16) gate(P, x, x + 3.6, 3.8, '#77766f');
}

// the station: red brick, a cream plinth band and cream frames round tall windows, cream corners, doors mid-wall
function station(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [160, 74, 56], 3);
  if (raised) return;
  P.r(0, P.y0, len, 0.7, '#8f877c'); P.r(0, 0.7, len, 0.86, '#e8dcc0');
  P.r(0, 0.86, 0.3, top, '#e8dcc0'); P.r(len - 0.3, 0.86, len, top, '#e8dcc0');
  P.r(0, top - 0.3, len, top, '#e8dcc0');
  const long = len > 20, m = n(len - 1.6, long ? 2.9 : 2.6);
  for (let k = 0; k < m; k++) {
    const x = 0.8 + ((k + 0.5) * (len - 1.6)) / m, mid = long ? (k === Math.floor(m / 2) || k === Math.floor(m / 2) - (m % 2 ? 0 : 1)) : k === Math.floor(m / 2);
    if (mid) { P.r(x - 0.85, 0, x + 0.85, 3.1, '#e8dcc0'); P.door(x - 0.65, x + 0.65, 2.4, '#6a4634', { frame: '#e8dcc0', panels: 2, light: 0.5 }); continue; }
    P.win(x - 0.55, 1.3, x + 0.55, 3.2, { frame: '#f2ece0', glass: GLASS, T: true, surround: 0.14, sc: '#e8dcc0', hood: 0.14, sill: 0.1 });
  }
  if (P.y1 > top + 1.6) { P.arc(len / 2, top + 1.0, 0.6, '#e8dcc0'); P.arc(len / 2, top + 1.0, 0.45, GLASS); }
}
// the red rendered building beside it
const redHouse = { kind: 'smooth', wall: '#a8433a', trim: '#8f3830', plinth: { h: 0.5, col: '#4a4c50' }, corners: false, eaves: 0.25, attic: false, door: '#e9e6e0', win: { w: 1.0, pitch: 2.6, T: false, bars: 1, surround: 0, frame: '#f4f2ee', glass: GLASS, sill: 0.06 }, floors: [{ sill: 1.1, h: 1.3 }] };
const redPer = (W) => (looks(W, -0.55, -0.83) ? { doors: [{ x: W.len * 0.7, w: 1.0, h: 2.2, panels: 1, light: 0, steps: 2 }] } : {});
// Jaama 7: grey silicate flats, three floors
const flats7 = { kind: 'brick', wall: [206, 204, 198], trim: '#e4e2dc', plinth: { h: 0.8, col: '#8f8d8a' }, eaves: false, attic: false, weather: 0.4, door: '#6a5a4c', win: { w: 1.4, pitch: 3.1, T: false, bars: 2, surround: 0, frame: '#f4f2ee', glass: GLASS, sill: 0.08 }, storey: 2.9, maxFloors: 4 };
const flats7Per = (W) => (looks(W, 0.84, -0.54) && W.len > 40 ? { doors: [0.17, 0.5, 0.83].map((k) => ({ x: W.len * k, w: 1.2, h: 2.2, canopy: '#8a8884', light: 0.3 })) } : {});
// the old railway house: red brick, white frames
const railHouse = { kind: 'brick', wall: [156, 78, 60], trim: '#e8e0d0', plinth: { h: 0.5, type: 'rubble' }, eaves: false, attic: { w: 0.7, h: 0.9 }, weather: 0.4, door: '#5f6a5a', win: { w: 0.95, pitch: 2.7, T: true, surround: 0.1, sc: '#e8e0d0', frame: '#f4f1ea', glass: GLASS, sill: 0.08 }, floors: [{ sill: 1.1, h: 1.4 }] };

// ------------------------------------------------------------------------------------------------ parts
const flag = (K, x, z, g, h, hex, yaw = 0.5) => {
  K.post(x, z, g, g + h, 0.05, 0xdfe2e4, 5);
  K.quad([x, g + h - 1.9, z], [x + Math.cos(yaw) * 0.9, g + h - 1.9, z + Math.sin(yaw) * 0.9], [x + Math.cos(yaw) * 0.9, g + h - 0.1, z + Math.sin(yaw) * 0.9], [x, g + h - 0.1, z], hex);
};
function hepaFace(P) {                                     // the price pylon: 2 m wide, 7.6 high
  P.r(0, 0, 2, 7.6, PINK); P.r(0.12, 5.0, 1.88, 7.45, '#f6f3f1');
  P.poly([[0.55, 6.9], [1.0, 7.3], [1.45, 6.9], [1.0, 6.5]], PINK); P.text('hepa', 1.0, 5.75, 0.72, PINK, '700 %px Arial, sans-serif');
  for (const [k, lab, pr] of [[0, '95', '1.609'], [1, '98', '1.749'], [2, 'D', '1.399']]) {
    const y = 4.2 - k * 1.05;
    P.r(0.15, y - 0.42, 1.85, y + 0.42, '#3a2a32'); P.text(lab, 0.4, y, 0.42, '#f6f3f1'); P.text(pr, 1.3, y, 0.4, '#ffd9e6', '700 %px Arial, sans-serif');
  }
  P.arc(0.5, 0.75, 0.22, '#f6f3f1'); P.arc(1.0, 0.75, 0.22, '#f6f3f1'); P.arc(1.5, 0.75, 0.22, '#f6f3f1');
}
// a pink fascia round a canopy's edge with the name on its long sides: c the canopy's four corners, from y0 to y1
export function hepaCanopy(K, group, c, y0, y1) {
  for (let k = 0; k < 4; k++) {
    const a = c[k], b = c[(k + 1) % 4], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    K.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, y0, y1, L + 0.3, 0.3, Math.atan2(-(b[1] - a[1]), b[0] - a[0]), 0xe2457c);
  }
  K.flat(c, y1 + 0.01, 0xd9dde0);
  for (const k of [0, 2]) {
    const a = c[k], b = c[(k + 1) % 4], L = Math.hypot(b[0] - a[0], b[1] - a[1]), ox = (b[1] - a[1]) / L, oz = -(b[0] - a[0]) / L;
    for (const s of [1, -1]) board(group, (a[0] + b[0]) / 2 + ox * 0.17 * s, (a[1] + b[1]) / 2 + oz * 0.17 * s, y0, y1, Math.min(L, 4.6), Math.atan2(-(b[1] - a[1]), b[0] - a[0]) + (s > 0 ? Math.PI : 0), 40, (P) => { P.r(0, 0, P.w, y1 - y0, PINK); P.text('hepa', P.w / 2, (y1 - y0) / 2, (y1 - y0) * 0.78, '#fdf7f9'); }, { both: false, within: 260 });
  }
}
function* hepaParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  hepaCanopy(K, group, [[-464.0, 3619.6], [-457.4, 3606.4], [-449.2, 3610.4], [-455.6, 3623.8]], 68.25, 69.25);
  yield;
  // the pylon on the grass island by the road, its faces along the road; three flags beside it
  const px = -445.2, pz = 3593.0, g = h(px, pz), yaw = Math.atan2(-0.44, 0.9) + Math.PI / 2;
  K.box(px, pz, g, g + 7.6, 2.0, 0.34, yaw, 0xe2457c);
  world.addSolids([{ x: px, z: pz, yaw, hx: 1.0, hz: 0.3 }]);
  for (const s of [1, -1]) board(group, px + 0.9 * 0.18 * s, pz + 0.44 * 0.18 * s, g, g + 7.6, 2.0, yaw + (s > 0 ? 0 : Math.PI), 34, hepaFace, { both: false, within: 420 });
  for (let k = 0; k < 3; k++) flag(K, -449.0 - k * 2.4, 3591.4 - k * 1.15, h(-449.0 - k * 2.4, 3591.4 - k * 1.15), 8, [0xe2457c, 0xf6f3f1, 0xe2457c][k]);
  yield;
  // the parcel lockers at the yard's end
  K.box(-452.5, 3647.5, h(-452.5, 3647.5), h(-452.5, 3647.5) + 2.1, 4.6, 0.7, Math.atan2(0.44, 0.9), 0x2f66b8, 0xdfe3e6);
  mesh(K, group, shadows, 500);
}
function* konsumParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the door's canopy on the car park's end: a brown hipped roof on four posts
  const cx = -404.3 - 0.66 * 2.4, cz = 3642.85 - 0.75 * 2.4, g = h(cx, cz), yaw = Math.atan2(0.66, -0.75) + Math.PI;
  const c = K.box(cx, cz, g + 3.25, g + 3.4, 6.4, 4.4, Math.atan2(-0.66, 0.75) + Math.PI / 2, 0x5b4435);
  K.hip(c, g + 3.4, 1.1, 0.3, 0x6a5040, 0x4e3a2e);
  for (const q of c) K.post(q[0], q[1], h(q[0], q[1]), g + 3.25, 0.09, 0x4e3a2e, 5);
  void yaw;
  // three flags on the verge to Viljandi mnt
  for (let k = 0; k < 3; k++) { const x = -392.0 + k * 2.3, z = 3628.0 + k * 2.6; flag(K, x, z, h(x, z), 9, [0x1f55a5, 0xf4f4f1, 0x1f55a5][k], 2.2); }
  yield;
  mesh(K, group, shadows, 500);
}
function* dairyParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the boiler house's steel chimney, its three guy wires; the two rusty tanks in the yard behind
  const cx = -597.0, cz = 3457.5, g = h(cx, cz);
  K.post(cx, cz, g, g + 42, 0.55, 0x6f6660, 10, 0.5); K.post(cx, cz, g, g + 3, 0.9, 0x8a8782, 10, 0.7);
  for (let k = 0; k < 3; k++) { const a = 0.6 + (k * Math.PI * 2) / 3; K.bar([cx, g + 30, cz], [cx + Math.cos(a) * 16, h(cx + Math.cos(a) * 16, cz + Math.sin(a) * 16) + 0.2, cz + Math.sin(a) * 16], 0.05, 0x55585c); }
  for (const [x, z] of [[-557.2, 3421.0], [-551.5, 3429.5]]) { const gy = h(x, z); K.post(x, z, gy, gy + 6.2, 4.0, 0xa98a74, 16); K.post(x, z, gy + 6.2, gy + 7.2, 4.0, 0x9a7c68, 16, 0.4); }
  yield;
  // the dairy's steel silos by the office
  for (let k = 0; k < 4; k++) { const x = -428.6 + k * 2.2 * 0.5, z = 3524.6 + k * 2.2 * 0.87, gy = h(x, z); K.post(x, z, gy, gy + 9.5, 1.0, 0xcfd6dc, 10); K.post(x, z, gy + 9.5, gy + 10.2, 1.0, 0xbfc7ce, 10, 0.2); }
  mesh(K, group, shadows, 900);
}

// ------------------------------------------------------------------------------------------------ the place
const SITES = [
  { name: 'konsum', ppm: 10, at: [-395, 3660], need: [[-380, 3672], [-400, 3740]], build: konsumParts, fronts: [
    F('konsum ehituskeskus', '0_6', 6337, -378, 3674, 60, konsum),
    H('old stores', '0_7', 6345, -394, 3717, 42, oldStore, oldStoreDoors), H('old stores 2', '0_7', 6313, -411, 3760, 46, oldStore, oldStoreDoors),
  ] },
  { name: 'hepa', ppm: 12, at: [-465, 3630], need: [[-459, 3627], [-488, 3660]], build: hepaParts, fronts: [
    H('hepa shop', '0_6', 6370, -459, 3627, 16, hepaShop, hepaPer),
    F('timber yard', '0_6', 6375, -488, 3660, 34, yardHall),
  ] },
  { name: 'dairy', ppm: 9, at: [-480, 3520], need: [[-450, 3552], [-510, 3480]], build: dairyParts, fronts: [
    F('dairy road hall', '0_6', 6247, -494, 3531, 50, dairyHall), F('dairy hall', '0_6', 6264, -457, 3527, 55, dairyHall), F('dairy back hall', '0_6', 6223, -457, 3503, 40, dairyHall),
    F('dairy link', '0_6', 6216, -491, 3485, 20, dairyHall), F('dairy tower', '0_6', 6195, -506, 3475, 18, dairyTower),
    F('dairy office', '0_6', 6290, -450, 3552, 20, dairyOffice),
  ] },
  { name: 'old plant', ppm: 9, at: [-600, 3480], need: [[-598, 3476], [-633, 3474]], fronts: [
    F('boiler house', '0_6', 6170, -598, 3476, 15, oldPlant), F('boiler house 2', '0_6', 6189, -609, 3474, 16, oldPlant),
    F('old plant sheds', '0_6', 6205, -633, 3474, 20, oldPlant), F('old plant', '0_6', 6179, -564, 3481, 42, oldPlant),
    H('viljandi 118', '0_6', 6273, -603, 3530, 18, flats118),
  ] },
  { name: 'mill', ppm: 10, at: [-625, 3415], need: [[-670, 3443], [-595, 3420]], fronts: [
    H('yellow house', '0_6', 6130, -670, 3443, 15, yellow, yellowPer),
    H('brick barn', '0_6', 6187, -647, 3429, 16, barn, barnPer),
    F('mill', '0_6', 6196, -628, 3397, 26, mill),
    F('mill hall', '0_6', 6172, -626, 3421, 17, concrete), F('long hall', '0_6', 6144, -595, 3420, 38, concrete), F('panel hall', '0_6', 6169, -569, 3404, 21, concrete),
  ] },
  { name: 'station', ppm: 12, at: [-550, 3310], need: [[-546, 3319], [-596, 3294]], fronts: [
    ...(RPL_PREVIEW ? [] : [F('station', '0_6', 6176, -546, 3319, 18, station)]),      // (the preview's is Blender's: tools/rpl/blender/places.py)
    H('red house', '0_6', 6171, -521, 3358, 12, redHouse, redPer),
    H('jaama 7', '0_6', 6142, -596, 3294, 30, flats7, flats7Per),
    H('railway house', '0_6', 6170, -591, 3259, 11, railHouse),
  ] },
];

export function createJaama(scene, world, opts) { return createSites(scene, world, SITES, 'rpl', opts); }
