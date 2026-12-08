// Pärnu, Riia mnt at Papiniidu, batch 1 (Martin, 8 Dec 2026, kaardista "some facades on riia (all the stores and malls
// and buildings), papiniidu (mai kino etc)"), from his Street View shots (Sept 2025, July 2026) and the Land Board's
// oblique air photos of 2023 and 2024 (measured, never pasted):
//   - Riia Maja on the west corner: two storeys of terracotta brick tiles, rows of tall dark windows, the shops' poster
//     windows, the dark sign band along the top (RIIA MAJA, TAMREX, VISU sport, ITAK), the recessed corner to the junction,
//     copper panels on its back and its south-west end, the big screen on its roof;
//   - the old two-storey log house next to it along Riia mnt, weathered brown boards, white windows;
//   - Mai Ärimaja up Papiniidu: three storeys at the Papiniidu end, light timber boards between white fins, the dark corner
//     block with MAI ÄRIMAJA on both its faces and its big windows, the shops' glass under the blue Tööriista Market band,
//     and the long low black-ribbed hall behind it along Metsa;
//   - Kaubamajakas across the junction: the red corner block with its ribbon of glass and the shops' logos, the low blue-grey
//     halls under a red band, the Rimi Hyper boxes, the 8-22 entrance and KAUBAMAJAKAS in white on red;
//   - the tall Kaubamajakas pylon in the car park's corner, KM on its red head and its shops' panels under it.
// Walls are painted a wall at a time through skinHouses (10 to 12 px a metre), the parts in one plain-colour mesh and the
// pylon's two faces in one small picture, when the car comes within 420 m. Window counts are fitted to each wall (guessed
// where no shot shows the wall). No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 557, base: 570, base: 491, base: 558)
const GLASS = '#55657a', DGLASS = '#3b4652';

export function riiaMajaWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '10_7', 5600, 3680, [
    e(557, 5700, 3715, 0xa45a3c, 0x55585c, 24),            // Riia Maja
    e(570, 5684, 3686, 0x8a765c, 0x8c5a46, 12),            // the log house
    e(491, 5630, 3770, 0xc6b298, 0x7a7c80, 26),            // Mai Ärimaja
    e(491, 5605, 3745, 0x34383d, 0x7a7c80, 22),
  ]);
  addHouseColours(walls, '10_6', 5600, 3040, [
    e(558, 5870, 3700, 0xb8513f, 0x6a6c70, 24),            // Kaubamajakas: the red corner block
    e(558, 5900, 3760, 0x5d6676, 0x6a6c70, 30),            // its halls
    e(558, 5885, 3640, 0x5d6676, 0x6a6c70, 30),
  ]);
}

// the map's own sign boards these walls now carry themselves (the post office's on Riia Maja, Tööriistamarket's)
export function riiaMajaSigns(world) {
  const prev = world.signSkip;
  world.signSkip = (x, z) => Math.hypot(x - 5696.8, z - 3732.4) < 3 || Math.hypot(x - 5610.4, z - 3765.4) < 3 || (prev ? prev(x, z) : false);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const sAt = (W, x, z) => (x - W.a[0]) * W.ux + (z - W.a[1]) * W.uz;          // a point's place along a wall, from its left end
const BAND = '#3a3e44', INK = '#f2f1ec';

// the shops' poster windows: dark frames, pale glass with the figures of the work-wear posters in it
function posters(P, a, b, h, seed) {
  P.r(a - 0.1, 0.05, b + 0.1, h + 0.1, '#2f3338');
  P.grad(a, 0.15, b, h, '#9fb2c2', '#5d7080');
  const cols = ['#d7d46a', '#3b4048', '#e9e7e2', '#59708e', '#c84f3c'];
  for (let x = a + 0.3, k = seed; x < b - 0.5; x += 0.85, k++) {
    const c = cols[k % cols.length];
    P.r(x, 0.3, x + 0.42, h - 0.9, c);                      // a figure in work wear
    P.arc(x + 0.21, h - 0.6, 0.17, '#d9b8a0');
  }
  for (let x = a + 1.6; x < b - 0.2; x += 1.6) P.r(x - 0.04, 0.15, x + 0.04, h, '#2f3338');
}

// Riia Maja: terracotta brick tiles to the streets, copper panels behind, the sign band
function maja(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, [mx, mz] = W.mid;
  const ne = W.nx > 0.5 && W.nz < -0.5, se = W.nx > 0.5 && W.nz > 0.5;
  const street = (ne && mx > 5703) || (se && len > 20) || (ne && len < 8.5) || (se && len < 8.5);
  if (raised || len < 4.5) { P.r(0, P.y0, len, P.y1, '#8f5a3e'); return; }
  if (!street) {                                         // copper panels: the back and the south-west end
    P.r(0, P.y0, len, P.y1, '#a8643f');
    for (let y = 0.4; y < top; y += 0.42) P.r(0, y, len, y + 0.03, '#8d5033');
    P.weather(0, P.y0, len, P.y1, 0.12, 557);
    P.r(0, P.y0, len, 0.35, '#6a6a68');
    if (W.nx < -0.5 && W.nz > 0.5 && len < 16) { P.r(len * 0.5 - 0.35, 1.0, len * 0.5 + 0.35, top - 1.6, '#2f3a44'); return; }   // the slot window at the south-west end
    if (len > 20) {
      for (const f of [0.78, 0.86, 0.93]) P.win(len * f - 0.5, 4.4, len * f + 0.5, 6.6, { frame: '#2f3338', glass: GLASS, bars: 0, sill: 0 });
      P.door(len * 0.42 - 0.5, len * 0.42 + 0.5, 2.2, '#4a4f55', { frame: '#2f3338', panels: 1, light: 0 });
    }
    P.r(0, top - 1.1, len, top, BAND);
    return;
  }
  P.brick(0, P.y0, len, P.y1, [182, 104, 66], Math.round(mx));
  P.r(0, P.y0, len, 0.3, '#5c5e60');
  if (len < 8.5) {                                       // the recessed corner to the junction: glass doors in the shade
    P.r(0, 0, len, 3.9, '#2c3036');
    P.grad(0.3, 0.1, len - 0.3, 3.5, '#6a7c8c', '#3a4652');
    for (let x = 1.4; x < len - 0.3; x += 1.4) P.r(x - 0.04, 0.1, x + 0.04, 3.5, '#22262a');
    P.r(0, top - 1.1, len, top, BAND);
    return;
  }
  // the dark spandrel band and the tall windows upstairs; the poster windows below
  const win = { frame: '#2f3338', glass: GLASS, bars: 0, rails: 1, sill: 0, fw: 0.06 };
  if (ne) {
    for (const [a, b] of [[5.0, 10.2], [11.2, 17.0]]) {
      if (b > len) continue;
      P.r(a - 0.1, 3.85, b + 0.1, 4.3, '#3c3f44');
      for (let k = 0; k < 3; k++) { const x0 = a + 0.15 + (k * (b - a - 0.3)) / 3; P.win(x0 + 0.08, 4.35, x0 + (b - a - 0.3) / 3 - 0.08, 6.95, win); }
      posters(P, a, b, 3.5, Math.round(a));
    }
    P.r(0, 0, 4.4, 3.9, '#2c3036');                       // the shade under the corner's overhang
    P.grad(0.4, 0.1, 4.0, 3.5, '#5d6f80', '#36424e');
  } else {
    const m = n(len - 2, 6.2);
    for (let k = 0; k < m; k++) {
      const a = 1.0 + (k * (len - 2)) / m + 0.4, b = 1.0 + ((k + 1) * (len - 2)) / m - 0.4;
      P.r(a - 0.1, 3.85, b + 0.1, 4.3, '#3c3f44');
      const q = (k % 3 === 1) ? 2 : 3, w = (b - a - 0.2) / q;
      for (let j = 0; j < q; j++) P.win(a + 0.1 + j * w + 0.08, 4.35, a + 0.1 + (j + 1) * w - 0.08, 6.95, win);
      if (k % 4 === 3) P.door(a + (b - a) / 2 - 0.9, a + (b - a) / 2 + 0.9, 2.6, '#3a4048', { frame: '#2f3338', panels: 1, light: 1.6 });
      else posters(P, a, b, 3.5, k * 3);
    }
  }
  // the sign band along the top
  P.r(0, top - 1.1, len, top, BAND);
  const y = top - 0.55, F = '800 %px Arial, sans-serif';
  if (ne) {
    P.text('RIIA MAJA', 2.4, y, 0.6, INK, '500 %px Arial, sans-serif');
    P.r(5.0, top - 0.95, 7.9, top - 0.15, '#c8483e'); P.text('TAMREX', 6.45, y, 0.46, INK, F);
    P.text('VISU', 9.6, y, 0.72, '#cf4a42', 'italic 900 %px Arial, sans-serif'); P.text('sport', 11.4, y - 0.12, 0.34, '#d8d8d4', 'italic 600 %px Arial, sans-serif');
    P.text('ITAK', 14.2, y, 0.5, '#d8dbe4', F);
  } else if (len > 20) {
    P.r(len - 7.6, top - 0.95, len - 4.7, top - 0.15, '#c8483e'); P.text('TAMREX', len - 6.15, y, 0.46, INK, F);
    P.text('VISU', len - 15.5, y, 0.72, '#cf4a42', 'italic 900 %px Arial, sans-serif'); P.text('sport', len - 13.7, y - 0.12, 0.34, '#d8d8d4', 'italic 600 %px Arial, sans-serif');
    P.text('ITAK', len - 10.6, y, 0.5, '#d8dbe4', F);
    P.text('RIIA MAJA', len - 2.2, y, 0.5, INK, '500 %px Arial, sans-serif');
  }
}

// the log house on Riia mnt: weathered brown boards, white windows, its door to the yard
function logHouse(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [126, 116, 102], 0.2);
  P.weather(0, P.y0, len, P.y1, 0.35, 570);
  if (raised) return;
  P.r(0, P.y0, len, 0.45, '#7d7770');
  for (const x of [0.12, len - 0.12]) P.r(x - 0.12, 0.45, x + 0.12, top, '#7a6550');
  const win = { frame: '#f2f0ea', glass: GLASS, T: true, sill: 0.06, surround: 0.1, sc: '#e9e6de' };
  const m = n(len - 1.5, 3.0);
  for (let k = 0; k < m; k++) {
    const x = 0.75 + ((k + 0.5) * (len - 1.5)) / m;
    if (top > 4.4) P.win(x - 0.5, 0.9, x + 0.5, 2.3, win);
    const y2 = top > 4.4 ? 3.4 : 0.9;
    if (W.topAt(x) > y2 + 1.6) P.win(x - 0.5, y2, x + 0.5, y2 + 1.35, win);
  }
  if (W.nx < -0.5 && len > 8) P.door(len - 2.2, len - 1.2, 2.1, '#6a5a48', { frame: '#e9e6de', panels: 3, light: 0 });
}

// Mai Ärimaja: timber boards between white fins, the dark corner block, the shops' glass under their bands, the low black hall
const WOOD = [196, 168, 132], FIN = '#f3f2ee', DARK = '#33373c', BLUE = '#3f5fa8';
function ribbed(P, len, ya, yb) { P.r(0, ya, len, yb, '#2f3236'); for (let x = 0.15; x < len; x += 0.3) P.r(x, ya, x + 0.06, yb, '#3c4045'); }
function shops(P, a, b, band, text) {
  P.r(a, 0, b, 3.6, '#2c3035');
  P.grad(a + 0.15, 0.1, b - 0.15, 3.0, '#8ea2b2', '#4f6070');
  for (let x = a + 1.8; x < b - 0.3; x += 1.8) P.r(x - 0.04, 0.1, x + 0.04, 3.0, '#2a2e33');
  if (band) { P.r(a, 3.0, b, 3.75, band); if (text) P.text(text, (a + b) / 2, 3.38, 0.42, INK, 'italic 800 %px Arial, sans-serif'); }
}
function arimaja(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  // the three-storey part is where the wall's top is over 9 m (a plane can run on from it along the low hall)
  let t0 = -1, t1 = -1;
  for (let x = 0.25; x < len; x += 0.5) if (W.topAt(x) > 9) { if (t0 < 0) t0 = x - 0.25; t1 = Math.min(len, x + 0.25); }
  if (t0 < 0 || raised) {                                  // the low hall (or a stub on its roof): black ribs
    ribbed(P, len, P.y0, P.y1);
    if (raised) return;
    P.r(0, P.y0, len, 0.3, '#55585c');
    if (W.nx > 0.5 && W.nz < -0.5) {                       // the market's sign by the door end
      const x = sAt(W, 5640, 3753);
      if (x > 3 && x < len + 2) {
        P.r(x - 2.6, 1.0, x - 0.4, 3.6, BLUE); P.text('TÖÖRIISTA', x - 1.5, 2.6, 0.26, INK, '800 %px Arial, sans-serif'); P.text('MARKET', x - 1.5, 2.2, 0.26, INK, '800 %px Arial, sans-serif');
        P.r(x - 0.4, 0, x + 1.6, 2.4, '#2c3035'); P.grad(x - 0.3, 0.05, x + 1.5, 2.3, '#7c90a0', '#4a5a68');
      }
    }
    return;
  }
  if (t0 > 0.6 || t1 < len - 0.6) { ribbed(P, len, P.y0, P.y1); P.r(0, P.y0, len, 0.3, '#55585c'); }
  const top = 10.9;
  const se = W.nx > 0.5 && W.nz > 0.5, ne = W.nx > 0.5 && W.nz < -0.5;
  const east = [5660.9, 3768.2], dA = Math.hypot(W.a[0] - east[0], W.a[1] - east[1]), dB = Math.hypot(W.b[0] - east[0], W.b[1] - east[1]);
  const toEast = dA < dB;                                  // (the corner block at the wall's start: x from 0)
  P.boards(t0, P.y0, t1, Math.min(P.y1, top), WOOD, 0.16);
  P.weather(t0, P.y0, t1, Math.min(P.y1, top), 0.08, 491);
  const cw = (se || ne) && Math.min(dA, dB) < 2 ? 8.6 : 0, c0 = toEast ? t0 : t1 - cw, c1 = toEast ? t0 + cw : t1;
  if (cw) {                                               // the corner block
    P.r(c0, P.y0, c1, P.y1, DARK);
    for (const y of [4.2, 7.4]) for (const [a, b] of [[0.5, 4.0], [4.6, 8.1]]) {
      const x0 = toEast ? t0 + a : t1 - b, x1 = toEast ? t0 + b : t1 - a;
      P.win(x0, y, x1, y + 2.4, { frame: '#25282c', glass: '#5b7088', bars: 1, sill: 0, fw: 0.08 });
    }
    P.text('MAI ÄRIMAJA', (c0 + c1) / 2, top - 0.75, 0.62, '#e6d9b8', '600 %px Georgia, serif');
    if (ne) {
      const x = toEast ? t0 + 5.9 : t1 - 5.9;
      P.r(x - 0.85, 7.6, x + 0.85, 8.1, '#6a7cc0'); P.text('TUDRIK', x, 7.85, 0.26, INK, '800 %px Arial, sans-serif');
      P.text('Hoole', x, 7.05, 0.3, INK, '700 %px Arial, sans-serif'); P.text('PÄRNU KESK', x, 6.4, 0.2, INK, '700 %px Arial, sans-serif');
    }
  }
  // fins between the windows on the faces to Papiniidu and Metsa, plain rows of windows elsewhere
  const f0 = cw && toEast ? t0 + cw : t0, f1 = cw && !toEast ? t1 - cw : t1;
  if (se || (W.nx < -0.5 && W.nz > 0.5)) {
    const m = n(f1 - f0, 2.1);
    for (let k = 0; k < m; k++) {
      const x = f0 + ((k + 0.5) * (f1 - f0)) / m;
      for (const y of [4.3, 7.4]) P.win(x - 0.32, y, x + 0.32, y + 2.3, { frame: '#2a2d31', glass: DGLASS, bars: 0, sill: 0, fw: 0.05 });
      const fx = f0 + (k * (f1 - f0)) / m;
      if (k) { P.r(fx - 0.24, 3.9, fx + 0.24, top - 0.2, FIN); P.r(fx + 0.12, 3.9, fx + 0.24, top - 0.2, '#d6d5d0'); }
    }
  } else {
    const m = n(f1 - f0, 2.4);
    for (let k = 0; k < m; k++) {
      const x = f0 + ((k + 0.5) * (f1 - f0)) / m;
      for (const y of [4.3, 7.4]) if (W.topAt(x) > y + 2.4) P.win(x - 0.3, y, x + 0.3, y + 2.1, { frame: '#2a2d31', glass: DGLASS, bars: 0, sill: 0, fw: 0.05 });
    }
  }
  P.r(t0, top - 0.25, t1, top, '#2d3034');
  // the ground floor: the shops' glass under their bands
  if (se) {
    const s = toEast ? (x) => t1 - x : (x) => t0 + x;     // (measured from the south corner)
    const [a, b] = [s(0.3), s(13.0)].sort((p, q) => p - q), [c, d] = [s(13.0), s(t1 - t0 - 0.3)].sort((p, q) => p - q);
    shops(P, a, b, BLUE, 'TÖÖRIISTA MARKET · coop');
    shops(P, c, d, '#2f3338', null);
    P.text('Hoole', (c + d) / 2 - 3, 3.38, 0.36, INK, '700 %px Arial, sans-serif'); P.text('TUDRIK', (c + d) / 2, 3.38, 0.34, '#b8c4ec', '800 %px Arial, sans-serif'); P.text('PÄRNU KESK', (c + d) / 2 + 3.2, 3.38, 0.28, INK, '700 %px Arial, sans-serif');
  } else if (ne) {
    const s = toEast ? (x) => t0 + x : (x) => t1 - x;
    const [a, b] = [s(0.3), s(9.2)].sort((p, q) => p - q), [c, d] = [s(9.2), s(t1 - t0 - 0.2)].sort((p, q) => p - q);
    shops(P, a, b, '#2f3338', null);
    P.r((a + b) / 2 - 2.6, 3.05, (a + b) / 2 - 0.4, 3.7, '#e9e8e4'); P.text('BAMBUSA MARKET', (a + b) / 2 - 1.5, 3.38, 0.2, '#3a3d42', '800 %px Arial, sans-serif');
    P.text('MAI ÄRIMAJA', (a + b) / 2 + 2.0, 3.38, 0.3, INK, '600 %px Georgia, serif');
    if (d - c > 2) shops(P, c, d, BLUE, 'TÖÖRIISTA MARKET');
  } else {
    P.r(t0, 0, t1, 0.4, '#5a5d60');
    for (let x = t0 + 3; x < t1 - 2; x += 6) P.win(x - 0.7, 0.9, x + 0.7, 2.6, { frame: '#2a2d31', glass: DGLASS, bars: 0, sill: 0 });
  }
}

// Kaubamajakas: the red corner block and its logos, the blue-grey halls under the red band, Rimi Hyper, 8-22
const KRED = '#b8513f', KRED2 = '#a74636', HALL = '#5d6676';
const RED_BLOCK = [5867, 3705];
function logos(P, list, y0, y1, x0, x1) {
  const m = list.length;
  list.forEach((t, k) => {
    const x = x0 + ((k + 0.5) * (x1 - x0)) / m, y = k % 2 ? y0 : y1;
    P.text(t[0], x, y, t[1] || 0.5, INK, t[2] || '800 %px Arial, sans-serif');
  });
}
function rimiBox(P, x, y, w = 4.6) {
  P.r(x - w / 2, y - 1.2, x + w / 2, y + 1.2, '#c9463e');
  P.text('Rimi', x - 0.25, y + 0.2, 1.0, INK, 'italic 900 %px Arial, sans-serif');
  P.text('HYPER', x - 0.25, y - 0.75, 0.38, INK, '800 %px Arial, sans-serif');
  P.r(x + w / 2 - 1.1, y - 0.1, x + w / 2 - 0.35, y + 0.75, '#4a6fb5');
}
function kmj(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, [mx, mz] = W.mid;
  const sw = W.nx < -0.5 && W.nz > 0.5, nw = W.nx < -0.5 && W.nz < -0.5;
  const block = Math.hypot(mx - RED_BLOCK[0], mz - RED_BLOCK[1]) < 24 && top > 9.5;
  if (block) {
    P.r(0, P.y0, len, P.y1, KRED);
    for (let y = 0.5; y < P.y1; y += 0.6) P.r(0, y, len, y + 0.04, KRED2);
    if (raised) return;
    P.r(0, 0, len, 4.2, '#34383e');                          // the shops' floor in the shade of the block
    P.grad(0.3, 0.1, len - 0.3, 3.7, '#7d90a2', '#44525f');
    for (let x = 2.2; x < len - 0.3; x += 2.2) P.r(x - 0.05, 0.1, x + 0.05, 3.7, '#2b2f34');
    P.r(0, 4.2, len, 4.5, '#8f3c30');
    if (sw) {
      const a = len * 0.16, b = len * 0.78;
      P.r(a - 0.15, 5.9, b + 0.15, 9.3, '#2f3338');
      P.grad(a, 6.0, b, 9.2, '#a9bccb', '#5a6e80');
      for (let x = a + 1.5; x < b - 0.2; x += 1.5) P.r(x - 0.05, 6.0, x + 0.05, 9.2, '#2f3338');
      logos(P, [['my sushi', 0.6, 'italic 700 %px Arial, sans-serif'], ['VINCI', 0.6, '700 %px Georgia, serif'], ['cafe', 0.5, 'italic 600 %px Georgia, serif'], ['CHOP STI', 0.5], ['BabyBack Ribs & BBQ', 0.42, 'italic 600 %px Georgia, serif']], top - 2.3, top - 1.3, len * 0.12, len * 0.72);
      logos(P, [['KLICK', 0.5], ['SKYPARK', 0.62, 'italic 900 %px Arial, sans-serif'], ['TeleTec', 0.42], ['euronics', 0.6, '800 %px Arial, sans-serif'], ['DOUGLAS', 0.36]], 5.6, 8.8, len * 0.8, len * 0.98);
    } else if (nw) {
      const a = len * 0.55, b = len * 0.95;
      P.r(a - 0.15, 5.9, b + 0.15, 9.3, '#2f3338');
      P.grad(a, 6.0, b, 9.2, '#a9bccb', '#5a6e80');
      for (let x = a + 1.5; x < b - 0.2; x += 1.5) P.r(x - 0.05, 6.0, x + 0.05, 9.2, '#2f3338');
      logos(P, [['SPORTLAND', 0.5], ['APOLLO', 0.55], ['BAG', 0.5], ['GOLDTIME', 0.4]], 6.4, 8.4, 0.5, len * 0.5);
      P.text('KAUBAMAJAKAS', len * 0.75, top - 1.4, 0.9, INK, '800 %px Arial, sans-serif');
    }
    return;
  }
  // a hall: blue-grey metal under a red band
  P.r(0, P.y0, len, P.y1, HALL);
  for (let x = 0.2; x < len; x += 0.5) P.r(x, P.y0, x + 0.05, P.y1, '#535b6a');
  const band = Math.min(2.0, Math.max(1.2, top * 0.17));
  P.r(0, top - band, len, top, KRED);
  if (raised) return;
  P.r(0, P.y0, len, 0.35, '#7a7c80');
  if (!sw) {
    if (nw && len > 20) P.text('KAUBAMAJAKAS', len / 2, top - band / 2, band * 0.62, INK, '800 %px Arial, sans-serif');
    return;
  }
  // the car park's side: glass entrances, Rimi Hyper, 8-22, KAUBAMAJAKAS
  if (mz < 3745 && mz > 3725) {                               // next to the red block: the Rimi Hyper box and the city alko shop
    rimiBox(P, len * 0.62, top + 0.2 - band - 1.6);
    P.r(1.0, 0, len * 0.42, 3.2, '#2c3035'); P.grad(1.15, 0.1, len * 0.42 - 0.15, 2.9, '#8ea2b2', '#4f6070');
    P.text('CityAlko', len * 0.22, 4.3, 0.45, '#e9ecf2', '700 %px Arial, sans-serif');
  } else if (mz >= 3745 && mz < 3765) {                       // the entrance: the red pillar with 8-22
    P.r(len * 0.15, 0, len * 0.55, top, KRED);
    P.text('8-22', len * 0.35, top - 2.6, 0.9, INK, '800 %px Arial, sans-serif');
    P.r(len * 0.18, 0, len * 0.52, 3.4, '#2c3035'); P.grad(len * 0.2, 0.05, len * 0.5, 3.3, '#8ea2b2', '#4f6070');
  } else if (len > 30) {                                      // the long front to the south-east end
    P.r(0, top - band - 1.4, len * 0.45, top, KRED);
    P.text('KAUBAMAJAKAS', len * 0.225, top - (band + 1.4) / 2, 1.1, INK, '800 %px Arial, sans-serif');
    rimiBox(P, len * 0.68, top - band - 1.6);
    P.r(len * 0.5, 0, len * 0.62, 3.2, '#2c3035'); P.grad(len * 0.51, 0.05, len * 0.61, 3.1, '#8ea2b2', '#4f6070');
  }
}

// ------------------------------------------------------------------------------------------------ parts
// the Kaubamajakas pylon (the air photo's foot and its long shadow): 2.4 m wide, 17 m high, its face to the junction
const PYLON = [5781.5, 3714.5], PYLON_YAW = Math.atan2(-0.83, 0.55), PW = 2.4, PH = 17.0;
let pylTex = null;
function pylonTex() {
  if (pylTex) return pylTex;
  const k = paintScale(), W = Math.round(48 * k * 2), H = Math.round((W * PH) / PW), c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d'), m = H / PH;
  g.fillStyle = '#e8e8e4'; g.fillRect(0, 0, W, H);
  const panel = (y0, y1, bg, ink, text, font = '800') => {
    g.fillStyle = bg; g.fillRect(W * 0.06, H - y1 * m, W * 0.88, (y1 - y0) * m);
    g.fillStyle = ink; g.font = `${font} ${Math.round(Math.min((y1 - y0) * m * 0.5, W * 0.22))}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, W / 2, H - ((y0 + y1) / 2) * m);
  };
  // from the top: the red head with KM, then the shops' panels
  g.fillStyle = '#c8473c'; g.fillRect(0, 0, W, 2.6 * m);
  g.fillStyle = '#ffffff'; g.font = `900 ${Math.round(W * 0.5)}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('KM', W / 2, 1.3 * m);
  const list = [['#c8473c', '#ffffff', 'rimi'], ['#2e4f9c', '#ffffff', 'JYSK'], ['#3f8f55', '#ffffff', 'D'], ['#f2f2ee', '#c8473c', 'LINDEX'], ['#2c6db5', '#ffffff', 'Pepco'], ['#e7e6e1', '#2f3338', 'ATTI'], ['#c8473c', '#ffffff', 'SPORTS'], ['#f2f2ee', '#2e4f9c', 'Euronics']];
  list.forEach(([bg, ink, t], i) => panel(PH - 3.0 - (i + 1) * 1.45, PH - 3.0 - i * 1.45 - 0.12, bg, ink, t));
  g.fillStyle = '#9fa1a3'; g.fillRect(0, H - 1.1 * m, W, 1.1 * m);
  pylTex = new THREE.CanvasTexture(c);
  pylTex.colorSpace = THREE.SRGBColorSpace;
  return pylTex;
}

function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // Riia Maja's roof screen: a steel frame on the junction corner, the dark screen facing east
  {
    const x = 5704.0, z = 3706.5, roof = 14.2, nx = 0.9, nz = -0.44, ux = -nz, uz = nx, yaw = Math.atan2(-uz, ux);   // (the LOD's own eaves: its feet lie under the ground here)
    for (const s of [-2.6, 0, 2.6]) {
      const bx = x + ux * s - nx * 0.7, bz = z + uz * s - nz * 0.7;
      K.post(bx, bz, roof - 0.2, roof + 1.6, 0.1, 0x8c8f94, 4);
      K.bar([bx, roof, bz], [x + ux * s, roof + 1.5, z + uz * s], 0.08, 0x8c8f94);
    }
    K.box(x - nx * 0.25, z - nz * 0.25, roof + 1.2, roof + 1.5, 6.4, 0.6, yaw, 0x8c8f94);
    K.box(x, z, roof + 1.5, roof + 5.0, 6.6, 0.45, yaw, 0x1d1f23, 0x2a2c30);
    K.box(x + nx * 0.24, z + nz * 0.24, roof + 1.65, roof + 4.85, 6.3, 0.05, yaw, 0x2a3442, 0x2a3442);
  }
  yield;
  // the pylon: a grey foot, the slab, its faces a picture on both sides
  const [px, pz] = PYLON, pg = h(px, pz);
  K.box(px, pz, pg - 0.2, pg + 0.6, PW + 0.4, 1.1, PYLON_YAW, 0x9c9a96);
  K.box(px, pz, pg + 0.6, pg + PH, PW, 0.8, PYLON_YAW, 0xdedfdc, 0xc8473c);
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 700; group.add(mesh); }
  world.addSolids([{ x: px, z: pz, yaw: PYLON_YAW, hx: PW / 2 + 0.2, hz: 0.55 }]);
  yield 'frame';
  const fx = Math.cos(PYLON_YAW), fz = -Math.sin(PYLON_YAW), ox = -fz * 0.41, oz = fx * 0.41;
  const pos = [], uv = [];
  for (const s of [1, -1]) {
    const cx = px + ox * s, cz = pz + oz * s, a = [cx - fx * PW / 2, cz - fz * PW / 2], b = [cx + fx * PW / 2, cz + fz * PW / 2];
    const y0 = pg + 0.6, y1 = pg + PH;
    pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y0, a[1], b[0], y1, b[1], a[0], y1, a[1]);
    const [u0, u1] = s > 0 ? [0, 1] : [1, 0];
    uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  const face = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: pylonTex(), side: THREE.DoubleSide }));
  face.matrixAutoUpdate = false; face.userData.within = 700;
  group.add(face);
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
const SITES = [
  { name: 'riia maja', ppm: 12, at: [5690, 3720], need: [[5700, 3715], [5630, 3770], [5781, 3714]], build: parts, fronts: [
    F('riia maja', '10_7', 557, 5694, 3720, 34, maja),
    F('riia log house', '10_7', 570, 5683, 3685, 14, logHouse),
    F('mai arimaja', '10_7', 491, 5624, 3756, 52, arimaja),
  ] },
  { name: 'kaubamajakas', ppm: 10, at: [5880, 3710], need: [[5870, 3700], [5910, 3780], [5880, 3640]], fronts: [
    F('kaubamajakas', '10_6', 558, 5885, 3712, 95, kmj, (x, z) => x < 5945 && !(z > 3800)),
  ] },
];

export function createRiiaMaja(scene, world, { shadows = true } = {}) {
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
