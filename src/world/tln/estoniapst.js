// The Estonia theatre's square in Tallinn (Martin, 1 Dec 2026, a map with the block between Estonia puiestee, Georg
// Otsa, Pärnu maantee and Rävala marked green, and his Street View shots of 2023 and 2024): the houses keep the map's
// blocks (their roofs are there to land on) and their walls are painted through skinHouses when the car comes near
// (queued, a wall a step), and the square gets what the shots show along its streets:
//   - Rahvusooper Estonia (LOD2 base 923): cream render, the two round halls with tall windows between pilasters, the
//     wooden doors along the ground floor, the cornice, the copper-green roofs;
//   - Solaris (base 823, which also holds the concert hall): the curved glass front to Estonia puiestee under its cream
//     stone band with SOLARIS on it, the shop fronts (Apollo, Vapiano, Lido, Delice); its side to Teatri väljak cream
//     stone and glass; the concert hall to Rävala: the ribbed white wall, the two white towers with their slit windows,
//     the dark glass of the foyer (ALEXELA KONTSERDIMAJA, ARTIS) and the white office end;
//   - Eesti Draamateater (base 1107): limestone rubble with tall white windows, its entrance gable to the Pärnu mnt
//     corner cream above, the canopy with the theatre's name, the wooden doors;
//   - the court of appeal at Pärnu mnt 7 (base 1207): rusticated grey ground floor and first floor, yellow above with
//     white window surrounds and balconies;
//   - Teatri väljak 1 and 3 (base 640): grey-beige render, six storeys of windows, the shops on the ground floor;
//   - Islandi väljak 1 (base 935): white with dark ribbon windows;
//   - the clipped lindens along the opera's front by Estonia puiestee, the flower bed and the cars in the car park on
//     Teatri väljak, an advertising column on the Draamateater's corner.
// Painted pictures are pages of the shared skin atlas (1024 px, half on the extra low setup); everything else is one
// mesh of boxes. Built through the work queue when the car is within 520 m. Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { Parts } from '../../race/landmarks.js';
import { skinHouses, painter } from '../houseskin.js';
import { plainColours } from './culture.js';

const S86 = { sec: '-8_6', x0: -5920, z0: 3040 }, S76 = { sec: '-7_6', x0: -5280, z0: 3040 };
const CENTRE = [-5390, 3330];

// ---------------------------------------------------------------- painting helpers (x along the wall from the end on
// the viewer's left, y up from the wall's ground)
const along = (W, nx, nz) => W.nx * nx + W.nz * nz;
// a classical front: rendered wall, a plinth, rows of windows between pilasters, a cornice; storeys [{ sill, h, w, arch }]
export function classic(P, W, o) {
  const L = W.len, top = P.y1, raised = W.foot > 1.6;
  P.r(0, P.y0, L, top, o.wall);
  if (o.weather) P.weather(0, P.y0, L, top, o.weather, Math.round(Math.abs(W.mid[0] * 3 + W.mid[1])));
  if (raised) {                                              // a wall above a roof: plain, a row of small windows if tall
    if (top - Math.max(P.y0, W.foot) > 3.5 && L > 4) for (let x = 2; x < L - 1.5; x += o.pitch || 3.2) P.win(x - 0.45, W.foot + 1.2, x + 0.45, W.foot + 2.4, { frame: o.frame || '#f4f1ea', glass: '#5d6a7c', bars: 1, sill: 0.06, sc: o.trim });
    P.r(0, top - 0.35, L, top, o.trim);
    return;
  }
  if (o.rustic) {                                            // a rusticated base: courses of stone in grey
    P.r(0, P.y0, L, o.rustic, o.rusticCol);
    for (let y = 0.55; y < o.rustic; y += 0.55) P.r(0, y - 0.04, L, y + 0.02, 'rgba(40,40,45,0.35)');
    P.r(0, o.rustic, L, o.rustic + 0.3, o.trim);
  }
  P.r(0, P.y0, L, o.plinth || 0.6, o.plinthCol || '#8f8c88');
  const pitch = o.pitch || 3.4, n = Math.max(1, Math.round((L - 1) / pitch)), dx = L / n;
  if (o.pilasters) for (let k = 0; k <= n; k++) { const x = k * dx; P.r(x - 0.35, o.pilasters[0], x + 0.35, o.pilasters[1], o.pilasterCol || o.trim); }
  for (const b of o.belts || []) if (b < W.eaves - 0.3) P.r(0, b, L, b + 0.28, o.trim);
  for (const s of o.storeys) {
    for (let k = 0; k < n; k++) {
      const x = (k + 0.5) * dx, w = Math.min(s.w, dx - 0.6);
      if (s.sill + s.h > W.eaves - 0.3 || W.topAt(x) < s.sill + s.h + 0.3) continue;
      if (s.door && k % s.door === Math.floor(n / 2) % s.door) { P.door(x - w / 2, x + w / 2, s.h, s.doorCol || '#6b4a35', { frame: o.trim, light: 0.4, panels: 2 }); continue; }
      if (s.arch) P.arc(x, s.sill + s.h, w / 2 + 0.12, o.trim, Math.PI, 0);
      P.win(x - w / 2, s.sill, x + w / 2, s.sill + s.h, { frame: o.frame || '#f4f1ea', glass: o.glass || '#56657a', bars: s.bars ?? 1, rails: s.rails ?? 1, surround: o.surround ?? 0.14, sc: o.trim, sill: 0.08, hood: s.hood || 0 });
      if (s.arch) P.arc(x, s.sill + s.h, w / 2, o.glass || '#56657a', Math.PI, 0);
      if (s.balcony && k % s.balcony === 1) { P.r(x - w / 2 - 0.4, s.sill - 0.2, x + w / 2 + 0.4, s.sill + 0.0, o.trim); for (let b = x - w / 2 - 0.3; b < x + w / 2 + 0.35; b += 0.18) P.r(b, s.sill, b + 0.04, s.sill + 0.95, s.rail || '#2c2c30'); P.r(x - w / 2 - 0.4, s.sill + 0.9, x + w / 2 + 0.4, s.sill + 1.0, s.rail || '#2c2c30'); }
    }
  }
  const eav = Math.min(W.eaves, top);
  if (o.cornice !== false) { P.r(0, eav - 0.7, L, eav - 0.25, o.trim); P.r(0, eav - 0.25, L, eav, o.cornice || o.trim); }
}

// glass: the sky in the upper panes, the inside darker below, mullions every `bay` metres and transoms every `row`
function glassGrid(P, x0, y0, x1, y1, { bay = 1.5, row = 3.5, frame = '#5b646d', glass = ['#9db4c6', '#43566a'] } = {}) {
  P.grad(x0, y0, x1, y1, glass[0], glass[1]);
  for (let x = x0; x <= x1 + 0.01; x += bay) P.r(x - 0.05, y0, x + 0.05, y1, frame);
  for (let y = y0; y <= y1 + 0.01; y += row) P.r(x0, y - 0.06, x1, y + 0.06, frame);
}
const board = (P, x0, x1, y0, y1, bg, ink, word, size = null, font) => { P.r(x0, y0, x1, y1, bg); if (word) P.text(word, (x0 + x1) / 2, (y0 + y1) / 2, size || (y1 - y0) * 0.62, ink, font); };

// ---------------------------------------------------------------- Rahvusooper Estonia
const OPERA = { wall: '#efe3c0', trim: '#f8f3e4', frame: '#f6f2e6', glass: '#5a6a80', weather: 0.12, pitch: 3.6, plinth: 0.9, plinthCol: '#b9ad92',
  pilasters: [1.0, 17.5], pilasterCol: '#f6eed6', belts: [4.6, 10.2],
  storeys: [{ sill: 1.1, h: 3.2, w: 1.8, arch: true, door: 2, doorCol: '#7a4e32' }, { sill: 5.6, h: 3.6, w: 1.6, arch: true, rails: 2 }, { sill: 11.2, h: 2.4, w: 1.4 }, { sill: 15.0, h: 1.3, w: 1.1, rails: 0 }] };
function operaWall(P, W) {
  classic(P, W, OPERA);
  if (W.foot > 1.6) return;
  // the front to Estonia puiestee: the name on the frieze over the middle doors, lamps by the doors
  if (W.len > 60 && along(W, 0.59, 0.81) > 0.9) {
    const m = W.len / 2;
    P.r(m - 14, 18.0, m + 14, 19.4, '#f8f3e4');
    P.text('RAHVUSOOPER  ESTONIA', m, 18.7, 1.0, '#7a6a4c', '600 %px Georgia, serif');
    for (const d of [-7.2, 7.2]) { P.r(m + d - 0.06, 2.8, m + d + 0.06, 3.9, '#3b3b3e'); P.arc(m + d, 4.0, 0.22, '#fff1c9'); }
  }
}

// ---------------------------------------------------------------- Solaris and the concert hall (one block in the map)
const CREAM = '#e9e0cc', STONE = '#ddd3bd';
function solarisFront(P, W) {          // the curved glass to Estonia puiestee and its corners
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, CREAM);
  const band = Math.min(top, W.eaves) - 3.2;
  glassGrid(P, 0, 4.6, L, band, { bay: 1.6, row: 3.6 });
  P.r(0, band, L, band + 3.2, STONE);
  P.r(0, 3.6, L, 4.6, STONE);
  if (L > 10) { P.text('SOLARIS', L / 2, band + 1.6, 2.0, '#8b8478', '300 %px "Helvetica Neue", Arial, sans-serif'); P.text('SOLARIS', L / 2, 4.1, 0.75, '#8b8478', '300 %px "Helvetica Neue", Arial, sans-serif'); }
  glassGrid(P, 0.4, 0.1, L - 0.4, 3.5, { bay: 2.2, row: 3.4, frame: '#3c4248', glass: ['#7f97a8', '#2f3c48'] });
  const shops = [['APOLLO', '#2a2a2e', '#e5443a'], ['DELICE', '#1e1e22', '#f3e7c9'], ['VAPIANO', '#f1ece2', '#c8322b'], ['LIDO', '#1d3a78', '#f2e9c8'], ['iDeal', '#24262a', '#f0f0f0']];
  let s = 0;
  for (let x = 1.2; x + 3.4 < L; x += 6.5) { const [t, bg, ink] = shops[(s++ + Math.abs(Math.round(W.mid[0]))) % shops.length]; board(P, x, x + 3.4, 2.75, 3.4, bg, ink, t, 0.42); }
}
function solarisSide(P, W) {           // the side to Teatri väljak: stone with tall windows, glass round the corner
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, CREAM);
  if (W.foot > 1.6) { P.r(0, top - 0.4, L, top, STONE); return; }
  const eav = Math.min(W.eaves, top);
  const g1 = Math.min(L, 26);
  glassGrid(P, L - g1, 4.6, L, eav - 3.0, { bay: 1.6, row: 3.6 });          // the glass round the corner from the front
  for (let x = 2.5; x < L - g1 - 1.5; x += 3.2) for (let y = 5.2; y < eav - 4; y += 3.6) P.win(x - 0.7, y, x + 0.7, y + 2.2, { frame: '#c9c2b3', glass: '#4d5b6b', bars: 1, sill: 0.06, sc: STONE });
  P.r(0, eav - 3.0, L, eav, STONE);
  P.r(0, 3.6, L, 4.6, STONE);
  glassGrid(P, 0.4, 0.1, L - 0.4, 3.5, { bay: 2.4, row: 3.4, frame: '#3c4248', glass: ['#7f97a8', '#2f3c48'] });
  if (L > 40) board(P, L - 22, L - 15, 2.6, 3.4, '#2a2a2e', '#e5443a', 'APOLLO KINO', 0.5);
}
// (three walls of the map along Rävala, from the left: the hall's ribbed wall with the first tower at its end, the
// foyer between the towers, the white office end)
function concertHall(P, W) {
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, '#eeece6');
  if (W.foot > 1.6) return;
  const eav = Math.min(W.eaves, top);
  const tower = (tx) => {
    P.r(tx - 2.2, 0, tx + 2.2, eav, '#f4f3ef');
    P.r(tx + 2.0, 0, tx + 2.2, eav, 'rgba(90,90,100,0.2)');
    for (const sx of [-1.1, 0, 1.1]) { P.r(tx + sx - 0.3, eav - 12, tx + sx + 0.3, eav - 2.5, '#3a4048'); P.arc(tx + sx, eav - 2.5, 0.3, '#3a4048', Math.PI, 0); }
  };
  const [mx, mz] = W.mid;
  if (mz > 3440) {                     // the ribbed wall of the hall
    for (let x = 0.6; x < L - 5; x += 1.3) { P.r(x - 0.25, 1.0, x + 0.25, eav - 0.8, '#e2e0d9'); P.r(x + 0.25, 1.0, x + 0.38, eav - 0.8, 'rgba(90,90,100,0.18)'); }
    tower(L - 2.4);
  } else if (mx < -5318) {             // the foyer: dark glass with the name, the second tower on its right
    glassGrid(P, 0.2, 0.1, L - 4.8, eav - 1, { bay: 1.4, row: 2.8, frame: '#202428', glass: ['#4e5b66', '#15191d'] });
    const m = (L - 4.8) / 2;
    P.text('ALEXELA', m, eav - 4.2, 1.2, '#f2f2f0', '700 %px Arial, sans-serif');
    P.text('KONTSERDIMAJA', m, eav - 5.5, 0.6, '#f2f2f0');
    board(P, m - 2.4, m + 2.4, 3.3, 4.3, '#1a1c20', '#f2f2f0', 'ARTIS', 0.7);
    tower(L - 2.4);
  } else {                             // the office end: white with bands of glass
    for (let y = 4.4; y < eav - 2; y += 3.4) glassGrid(P, 1.0, y, L - 1.0, y + 2.1, { bay: 1.5, row: 2.1, frame: '#7d858d', glass: ['#9db4c6', '#4b6074'] });
    glassGrid(P, 0.6, 0.1, L - 0.6, 3.5, { bay: 2.0, row: 3.4, frame: '#3c4248', glass: ['#7f97a8', '#2f3c48'] });
    P.text('SOLARIS', L / 2, eav - 1.0, 1.0, '#8b8478', '300 %px "Helvetica Neue", Arial, sans-serif');
  }
}
function solarisRest(P, W) {           // the side to Sakala and the courts: cream with rows of windows
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, CREAM);
  if (W.foot > 1.6) return;
  const eav = Math.min(W.eaves, top);
  for (let x = 2; x < L - 1.2; x += 3) for (let y = 4.8; y < eav - 2.5; y += 3.6) P.win(x - 0.7, y, x + 0.7, y + 2.0, { frame: '#c9c2b3', glass: '#4d5b6b', bars: 1, sill: 0.06, sc: STONE });
  P.r(0, 3.6, L, 4.4, STONE);
  P.r(0, eav - 1.0, L, eav, STONE);
  for (let x = 1; x < L - 3; x += 5) glassGrid(P, x, 0.2, x + 3.4, 3.3, { bay: 1.7, row: 3.3, frame: '#3c4248', glass: ['#7f97a8', '#2f3c48'] });
}
function solarisWall(P, W) {
  const [mx, mz] = W.mid;
  if (mz > 3398 && along(W, 0.63, 0.78) > 0.7) return concertHall(P, W);
  if ((mz < 3335 && (along(W, -0.63, -0.77) > 0.5 || along(W, 0.43, -0.91) > 0.9)) || (mz < 3365 && along(W, -1, 0.07) > 0.85)) return solarisFront(P, W);
  if (along(W, 0.78, -0.63) > 0.9 && mx > -5345) return solarisSide(P, W);
  return solarisRest(P, W);
}

// ---------------------------------------------------------------- Eesti Draamateater
const LIME = [[186, 178, 160], [168, 160, 146], [198, 190, 172], [176, 166, 150], [158, 152, 144], [190, 180, 160]];
// (the stone is one small tile painted once for each sharpness and laid as a pattern: a whole wall of single stones
// was thousands of little paintings in one step)
const tiles = new Map();
function limestone(P) {
  const k = Math.round(P.ppm * 4) / 4;
  let pat = tiles.get(k);
  if (!pat) {
    const cv = document.createElement('canvas');
    cv.width = Math.max(8, Math.round(6 * k)); cv.height = Math.max(8, Math.round(3.6 * k)); cv.keptTile = true;
    const g = cv.getContext('2d');
    painter(g, 0, 0, cv.width / k, 0, cv.height / k, k).rubble(0, 0, cv.width / k, cv.height / k, 7, '#8e877c', LIME, 1.2);
    pat = P.c.createPattern(cv, 'repeat');
    tiles.set(k, pat);
  }
  return pat;
}
function dramaWall(P, W) {
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, limestone(P));
  const eav = Math.min(W.eaves, top);
  // the entrance gable to the corner of Pärnu mnt and G. Otsa
  if (Math.hypot(W.mid[0] + 5526.5, W.mid[1] - 3210.4) < 3) {
    const m = L / 2;
    P.r(3.5, 10.5, L - 3.5, top, '#eadfc4');                       // the plastered gable over the stone
    P.poly([[m - 2.4, top - 2.6], [m + 2.4, top - 2.6], [m + 1.6, top - 5.2], [m - 1.6, top - 5.2]], '#f3ecdc');   // the relief
    P.arc(m, top - 3.9, 1.0, '#e2d6b8');
    for (const k of [-1, 0, 1]) for (const [y, h] of [[5.2, 2.6], [8.6, 2.6], [12.0, 3.2]]) P.win(m + k * 2.4 - 0.7, y, m + k * 2.4 + 0.7, y + h, { frame: '#f2efe6', glass: '#4f5d6e', bars: 1, rails: 2, sill: 0.08, sc: '#f2efe6' });
    // the canopy with the name, the doors under it
    P.r(m - 6.8, 3.8, m + 6.8, 4.6, '#3a332c');
    P.text('EESTI DRAAMATEATER', m, 4.2, 0.5, '#efe8d6', '600 %px Georgia, serif');
    for (let k = -2; k <= 2; k++) P.door(m + k * 2.4 - 0.75, m + k * 2.4 + 0.75, 3.0, '#7a5434', { frame: '#5a4636', light: 0.5, panels: 2 });
    P.r(m - 7, 0, m + 7, 0.35, '#a59d90');
    return;
  }
  if (W.foot > 1.6) return;
  for (let x = 2.2; x < L - 1.5; x += 3.1) {
    if (W.topAt(x) < 4.5) continue;
    P.win(x - 0.55, 1.4, x + 0.55, 3.4, { frame: '#f2efe6', glass: '#4f5d6e', bars: 1, rails: 1, sill: 0.06, sc: '#efe9dc' });
    if (eav > 8.5 && W.topAt(x) > 8.2) P.win(x - 0.55, 5.2, x + 0.55, 7.6, { frame: '#f2efe6', glass: '#4f5d6e', bars: 1, rails: 2, sill: 0.06, sc: '#efe9dc' });
  }
}

// ---------------------------------------------------------------- Pärnu mnt 7 (the court of appeal)
const COURT = { wall: '#ecd9a2', trim: '#f7f2e2', frame: '#f4f0e6', glass: '#536276', weather: 0.1, pitch: 3.2, plinth: 0.7, plinthCol: '#77736f',
  rustic: 7.2, rusticCol: '#8e8b88', belts: [], storeys: [{ sill: 1.4, h: 2.4, w: 1.3, door: 4, doorCol: '#5a3a2a' }, { sill: 4.4, h: 2.2, w: 1.3 }, { sill: 8.4, h: 2.3, w: 1.3, balcony: 3, rail: '#d9cfb5' }, { sill: 11.6, h: 2.2, w: 1.3 }, { sill: 14.6, h: 1.9, w: 1.2 }] };
const courtWall = (P, W) => classic(P, W, along(W, 0.47, -0.88) > 0.9 ? { ...COURT, wall: '#f1e8cf' } : COURT);   // the G. Otsa side paler

// ---------------------------------------------------------------- Teatri väljak 1 and 3
const TEATRI = { wall: '#c9c1b0', trim: '#dfd8c8', frame: '#e9e6de', glass: '#4f5c6c', weather: 0.14, pitch: 3.1, plinth: 0.5, plinthCol: '#7d7a74', cornice: '#b8b0a0',
  storeys: [{ sill: 0.5, h: 3.0, w: 2.4, bars: 2, rails: 0 }, { sill: 4.6, h: 1.8, w: 1.4, balcony: 4 }, { sill: 7.6, h: 1.8, w: 1.4, balcony: 4 }, { sill: 10.6, h: 1.8, w: 1.4 }, { sill: 13.6, h: 1.8, w: 1.4 }, { sill: 16.6, h: 1.7, w: 1.3 }] };
const teatriWall = (P, W) => classic(P, W, TEATRI);

// ---------------------------------------------------------------- Islandi väljak 1
function islandiWall(P, W) {
  const L = W.len, top = P.y1;
  P.r(0, P.y0, L, top, '#efefeb');
  if (W.foot > 1.6 && top - W.foot < 3) return;
  const y0 = W.foot > 1.6 ? W.foot : 0, eav = Math.min(W.eaves, top);
  if (y0 === 0) glassGrid(P, 0.5, 0.2, L - 0.5, 3.6, { bay: 1.8, row: 3.4, frame: '#3a3f45', glass: ['#8098aa', '#2e3a46'] });
  for (let y = y0 + 4.6; y < eav - 1.6; y += 3.25) {
    P.r(0.6, y, L - 0.6, y + 1.55, '#3c4650');
    P.grad(0.7, y + 0.08, L - 0.7, y + 1.47, '#6f8698', '#2f3a45');
    for (let x = 0.6; x < L - 0.5; x += 1.5) P.r(x - 0.04, y, x + 0.04, y + 1.55, '#c9ccd0');
  }
  P.r(0, eav - 1.2, L, eav, '#d9dbd9');
}

// ---------------------------------------------------------------- the houses
const PLAIN = { kind: 'smooth', wall: [236, 226, 194], trim: '#f6f1e2', corners: false, eaves: 0.15, floors: [], attic: null, plinth: { h: 0.6, type: 'plaster', col: '#9a958c' } };
// (the last entry: every wall not named before it. Walls under 5 m long, or less than 3 m high, or standing on a roof are
// left in the map's own colour: the opera alone has some 300 bits of parapet and dormer, and painted they were 20
// megapixels of pictures for the square, too much for a phone's graphics memory)
let groundAt = () => -1e9;
const small = (W) => W.len < 5 || W.yhi - W.ylo < 3 || W.ylo - groundAt(W.mid[0] + W.nx * 0.6, W.mid[1] + W.nz * 0.6) > 2.5;
const ALL = (only) => ({ near: [0, 0], within: 1e9, only, skip: small });
const HOUSES = [
  { name: 'Rahvusooper Estonia', ...S86, base: 923, at: [-5400, 3220], r: 85, spec: PLAIN, walls: [ALL(operaWall)] },
  { name: 'Solaris and the concert hall', ...S86, base: 823, at: [-5350, 3388], r: 110, spec: PLAIN, walls: [ALL(solarisWall)] },
  { name: 'Eesti Draamateater', ...S86, base: 1107, at: [-5500, 3224], r: 45, spec: PLAIN, walls: [ALL(dramaWall)] },
  { name: 'Pärnu mnt 7', ...S86, base: 1207, at: [-5555, 3258], r: 40, spec: PLAIN, walls: [ALL(courtWall)] },
  { name: 'Teatri väljak 1 and 3', ...S86, base: 640, at: [-5292, 3264], r: 62, spec: PLAIN, walls: [ALL(teatriWall)] },
  { name: 'Islandi väljak 1', ...S76, base: 935, at: [-5190, 3462], r: 62, spec: PLAIN, walls: [ALL(islandiWall)] },
];
// the colours the map's own walls and roofs take (seen where the painted walls do not reach: roofs, parapets)
const COLOURS = [
  { ...S86, base: 923, pts: [[-5400, 3220], [-5440, 3240], [-5360, 3200], [-5420, 3190], [-5380, 3250]], wall: 0xefe3c0, roof: 0x86b3a0 },
  { ...S86, base: 823, pts: [[-5350, 3388], [-5380, 3330], [-5330, 3440], [-5320, 3360], [-5370, 3420]], wall: 0xe9e0cc, roof: 0x8d9094 },
  { ...S86, base: 1107, pts: [[-5500, 3224], [-5520, 3212], [-5484, 3230]], wall: 0xbab29f, roof: 0xbf6c50 },
  { ...S86, base: 1207, pts: [[-5555, 3258], [-5540, 3250], [-5570, 3266]], wall: 0xecd9a2, roof: 0x8a8d91 },
  { ...S86, base: 640, pts: [[-5292, 3264], [-5305, 3240], [-5280, 3300]], wall: 0xc9c1b0, roof: 0xae6752 },
  { ...S76, base: 935, pts: [[-5190, 3462], [-5160, 3480], [-5215, 3455]], wall: 0xefefeb, roof: 0x8b8f94 },
];

export function estoniaPstWalls(walls) {
  for (const C of COLOURS) plainColours(walls, C.sec, C.x0, C.z0, C.pts.map(([x, z]) => ({ base: C.base, x, z, wall: C.wall, roof: C.roof, reach: 60 })));
}

// the clipped lindens along the opera's front, from the air photo: a row by the kerb of Estonia puiestee
const LINDENS = [];
for (let k = 0; k <= 12; k++) { const t = k / 12; LINDENS.push([-5409 + 75 * t, 3274 - 51 * t, 7.5, 4.6, 0]); }
// the car park on Teatri väljak: its flower bed (an oval on the air photo's bed)
const BED = { x: -5348, z: 3276, a: 12, b: 6.2, yaw: -0.72 };
// parked cars [x, z, yaw, id, paint] (forward is (sin yaw, -cos yaw)): nosed up to the bed, one in the row behind
export const ES_CARS = TALLINN ? [
  [-5349.0, 3286.2, -0.6, 'rav4', 'grey'], [-5345.2, 3283.6, -0.57, 'passat', 'silver'], [-5342.4, 3281.9, -0.6, 'mercglc', 'black'],
  [-5338.2, 3279.0, -0.58, 'model3', 'white'], [-5334.8, 3292.4, 2.55, 'mazda6', 'blue'],
] : [];
const COLUMN = [-5534, 3219];   // the advertising column on the Draamateater's corner, by Pärnu mnt

export function createEstoniaPst(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  world.addTrees(LINDENS);
  groundAt = (x, z) => world.heightAt(x, z);
  let built = false;
  const houses = HOUSES.map((H) => ({ name: H.name, sec: H.sec, base: H.base, at: H.at, r: H.r, spec: H.spec, walls: H.walls }));

  function* build() {
    skinHouses(world, group, houses, { ppm: 12, far: 6, shadows, label: 'estonia pst', faces: (W) => W.len > 12 });
    yield;
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    // the flower bed: a low kerb round it, the lawn and the red and white flowers
    {
      const { x, z, a, b, yaw } = BED, y = world.heightAt(x, z), c = Math.cos(yaw), s = Math.sin(yaw);
      const N = 18;
      for (let i = 0; i < N; i++) {
        const t0 = (i / N) * Math.PI * 2, t1 = ((i + 1) / N) * Math.PI * 2;
        const P0 = [a * Math.cos(t0), b * Math.sin(t0)], P1 = [a * Math.cos(t1), b * Math.sin(t1)];
        const mx = (P0[0] + P1[0]) / 2, mz = (P0[1] + P1[1]) / 2, len = Math.hypot(P1[0] - P0[0], P1[1] - P0[1]);
        const ang = Math.atan2(P1[1] - P0[1], P1[0] - P0[0]);
        p.box(len + 0.1, 0.18, 0.2, 0xb9b4aa, x + mx * c - mz * s, y + 0.09, z + mx * s + mz * c, -(ang + yaw));
      }
      const lawn = keep(new THREE.CylinderGeometry(1, 1, 0.16, 20).scale(a - 0.2, 1, b - 0.2).rotateY(-yaw));
      p.add(lawn, 0x86a86a, x, y + 0.08, z);
      for (let k = 0; k < 26; k++) {
        const t = (k / 26) * Math.PI * 2, r = 0.62 + (0.2 * ((k * 7) % 3)) / 2;
        const lx = a * r * Math.cos(t), lz = b * r * Math.sin(t);
        p.box(0.9, 0.28, 0.9, k % 3 ? 0xd2525a : 0xe8e2dc, x + lx * c - lz * s, y + 0.25, z + lx * s + lz * c, t);
      }
    }
    if (jobs.late()) yield;
    // the advertising column: dark green, a little dome on top
    {
      const [x, z] = COLUMN, y = world.heightAt(x, z);
      p.add(keep(new THREE.CylinderGeometry(0.6, 0.62, 3.0, 12)), 0x3a4a3c, x, y + 1.5, z);
      p.add(keep(new THREE.CylinderGeometry(0.56, 0.56, 2.2, 12)), 0xd8c9a2, x, y + 1.7, z);
      p.add(keep(new THREE.CylinderGeometry(0.15, 0.7, 0.5, 12)), 0x3a4a3c, x, y + 3.25, z);
      solids.push({ x, z, yaw: 0, hx: 0.62, hz: 0.62 });
    }
    yield 'frame';
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    yield* world.addSolidsSteps(solids);
  }

  return {
    info: () => ({ built, houses: HOUSES.length }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 520) return;
      if (!HOUSES.every((H) => world.ready(H.at[0], H.at[1]))) return;
      built = true;
      jobs.add(build, 'estonia pst');
    },
  };
}
