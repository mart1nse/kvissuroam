// Pirita Selver, Rummu tee 4, and the Neste station beside it on Pirita tee, at the Pirita lap's last corner and
// along Rummu tee to the lap's start (Martin, 30 Nov 2026: "Detail the Rummu tee corner selver from both sides and
// continue until the spawn area", with Street View shots of June and August 2024 from Rummu tee and Pirita tee).
// Tallinn only.
//
// Measured on the Land Board's 10 cm air photo (never pasted) and the map's outline; the store is square to one frame
// F: s along its north wall (towards east north east, Rummu tee), v across it (towards the car park in the south).
//   - the front on Rummu tee: the grey ribbed hall at the corner with its window band and SELVER high on the wall, the
//     red block east of it with its small window and the dark glazed strip, the long pale hall on to the start, and
//     the tall red block at the east end: black plinth with its door, the white band, the glass band over a yellow
//     strip, its east side white with a louvre;
//   - the red and white striped cone tower at the corner (bands, an open white top and a spire) and the striped
//     board fence in front of the red block, the grey hut beside it;
//   - the west side to Pirita tee: the ribbed wall with SELVER in big letters and the low yellow entrance wing; the
//     south side to the car park in plain white with the glazed entrance and its letters; solar panels on the roofs;
//   - the Neste station: the canopy (blue with the lime band and NESTE all round, white underneath), lime pillars,
//     two pump islands, the price pylon by Pirita tee;
//   - the red SELVER arrow board on the lawn at the east end, by the lap's start.
// Nothing on the road or the lap's line, no parked cars. Built in steps through the work queue when the car comes within
// 450 m; the map's own models of the store, its entrance wings and the Neste canopy are hidden (selverWalls), the
// store's footprint still stops cars.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours } from '../streetkit.js';
import { plainColours, rowAtlas, rowStrips, lid, canvasTex, inRing } from './culture.js';
import { keepColour } from '../pastel.js';

const F = frame([-1104.5, 48.6], [112, 27.7]);
const at = F.at;
const CENTRE = at(60, 25);
const KEY = '-1_1', X0 = -1440, Z0 = -160;                      // the map square of the store's model

// ---------------------------------------------------------------- the store's parts: outline in F, height, look
const PARTS = {
  frontG: { o: [[0, 0], [24, 0], [24, 9], [0, 9]], h: 9.5, roof: 0x9b9893 },
  frontR: { o: [[24, 0], [40, 0], [40, 9], [24, 9]], h: 9.5, roof: 0x9b9893 },
  west: { o: [[0, 9], [40, 9], [40, 36.7], [42.3, 36.7], [40.3, 40.8], [36.4, 48.7], [30.3, 54.8], [0, 54.8]], h: 8.2, roof: 0x8f8276 },
  annex: { o: [[-5.6, 42.5], [0, 42.5], [0, 54.8], [-5.6, 54.8]], h: 4.4, roof: 0xa3a5a6 },
  east: { o: [[40, 0], [115.4, 0], [115.4, 18.3], [107.5, 34.8], [100.5, 34.9], [88, 33.5], [49.8, 33.4], [45.2, 36.7], [40, 36.7]], h: 9.8, roof: 0x8f9295 },
  entr: { o: [[67.3, 33.5], [88, 33.5], [100.5, 34.9], [88, 44.6], [78.9, 44.6], [78.9, 38.1], [67.3, 38]], h: 5.0, roof: 0xa3a5a6 },
  ne: { o: [[115.4, -1.8], [130.5, -1.8], [130.4, 18.3], [115.4, 18.3]], h: 11.2, roof: 0x45474a },
};
// which picture each side shows, by the way it faces (n: outward, in F)
const SIDE = (n) => (n[1] < -0.7 ? 'N' : n[1] > 0.7 ? 'S' : n[0] < -0.7 ? 'W' : n[0] > 0.7 ? 'E' : n[1] > 0 ? 'S' : 'N');
const LOOK = {
  frontG: { N: 'RIBWIN', W: 'RIB', E: null, S: 'RIB' },
  frontR: { N: 'REDWIN', E: null, S: 'RED', W: null },
  west: { N: null, W: 'RIB', S: 'WHITE', E: null },
  annex: { N: 'YELLOW', W: 'YELLOW', S: 'YELLOW', E: null },
  east: { N: 'WHITE', S: 'WHITE', W: 'WHITE', E: null },
  entr: { N: null, S: 'ENTR', E: 'ENTR', W: 'ENTR' },
  ne: { N: 'NERED', E: 'NEEAST', S: 'WHITE', W: 'RED' },
};
const TOWER = [-2.3, 6.0];                                      // the cone tower, just off the west wall (F)
const FENCE = [[-1092.0, 43.6], [-1060.2, 46.3]];               // the striped fence, map points
const HUT = [-1054.9, 49.6];
// the grey hut on the yard's edge and the small switch house in front of it (map points, Rummu tee side first)
const HUT_O = [[-1057.8, 45.9], [-1050.8, 47.9], [-1052.2, 53.0], [-1059.2, 51.1]], HUT_H = 3.4;
const KIOSK_O = [[-1055.4, 41.5], [-1051.3, 43.0], [-1052.3, 45.9], [-1056.5, 44.3]], KIOSK_H = 2.7;
// the 2005 race's box truck (Martin's pick from the 2005 lap, first parked on the verge by race2005.js), then on the
// delivery drive along the store's north wall; 1 Dec 2026 (Martin: "bring the food truck around 20m closer to the road")
// 18 m nearer Rummu tee, then ("sorry, 8m back inside the truck") 8 m back from there: 10 m nearer the road than
// at first, just east of the yard's way in, its road side 9.6 m off the lap's edge
const TRUCK = frame(F.at(70, -13.6), F.U);
// the Neste station: the canopy's corners (map), the pylon by Pirita tee
const NESTE = [[-1144.1, 69.5], [-1134.4, 80.0], [-1127.1, 73.4], [-1136.7, 62.6]];
const NF = frame(NESTE[0], [NESTE[1][0] - NESTE[0][0], NESTE[1][1] - NESTE[0][1]]);
const NL = Math.hypot(NESTE[1][0] - NESTE[0][0], NESTE[1][1] - NESTE[0][1]), NW = -NF.sv(...NESTE[3])[1];
const PYLON = frame([-1146.3, 60.4], [0.658, 0.753]);           // s across Pirita tee's way, v along it
const BOARD = frame([-984.5, 70.5], [0.947, 0.32]);             // the SELVER arrow board, along Rummu tee
const COL = { grey: '#c4c8cb', red: '#c2101b', white: '#e3e4e0', yellow: '#e2c25a', black: '#2e3033', glassHi: '#9fb4c0', glassLo: '#26313a' };
keepColour('#c2101b', '#cc0a18');                // (the brand reds stay red: src/world/pastel.js)

export function selverWalls(walls) {
  // hidden: built here instead (the store, its yellow wing and the entrance wing, the Neste canopy)
  const hide = (base, x, z, reach, shelter = false) => setHouseColours(walls, KEY, X0, Z0, [{ base, x, z, wall: 0xd9dad6, roof: 0x8f9295, reach, hide: true, ...(shelter ? { shelter: true } : {}) }]);
  hide(423, -1049.7, 80.1, 95);
  hide(447, HUT[0], HUT[1], 8); hide(478, -1053.9, 44.0, 6);          // the hut and the switch house: built here
  for (const sh of [false, true]) { hide(747, -1119.2, 96.0, 12, sh); hide(754, -1043.1, 104.2, 10, sh); hide(861, -1135.5, 71.5, 14, sh); }
  // the grey hut and the small house north of the store, the white one by the east end: plain, no made-up windows
  plainColours(walls, KEY, X0, Z0, [
    { base: 674, x: -1001.7, z: 68.4, wall: 0xe0e1dd, roof: 0x85888b, reach: 8 },
  ]);
}

// ---------------------------------------------------------------- pictures
function ribs(P, w, h, base) {
  P.r(0, 0, w, h, base);
  for (let s = 0.04; s < w; s += 0.25) P.r(s, 0.4, s + 0.07, h, 'rgba(0,0,0,0.075)');
  for (let s = 0.12; s < w; s += 0.25) P.r(s, 0.4, s + 0.03, h, 'rgba(255,255,255,0.12)');
  P.r(0, h - 0.6, w, h, '#d5d8da'); P.r(0, h - 0.62, w, h - 0.56, 'rgba(0,0,0,0.12)');
  P.r(0, 0, w, 0.4, '#8e9092');
  P.grad(0, 0.4, w, 1.4, [[0, 'rgba(80,72,60,0)'], [1, 'rgba(80,72,60,0.12)']]);
}
function band(P, s0, y0, s1, y1, bay = 1.2) {
  P.r(s0 - 0.06, y0 - 0.06, s1 + 0.06, y1 + 0.06, '#5d6166');
  P.grad(s0, y0, s1, y1, [[0, COL.glassHi], [0.45, '#5b6f7c'], [1, COL.glassLo]]);
  for (let s = s0 + bay; s < s1 - 0.1; s += bay) P.r(s - 0.035, y0, s + 0.035, y1, '#5d6166');
}
function redPanels(P, w, h) {
  P.r(0, 0, w, h, COL.red);
  for (let s = 1.5; s < w; s += 1.5) P.r(s - 0.012, 0.4, s + 0.012, h, 'rgba(0,0,0,0.1)');
  for (let y = 1.6; y < h - 0.5; y += 1.2) P.r(0, y - 0.01, w, y + 0.01, 'rgba(0,0,0,0.07)');
  P.r(0, h - 0.45, w, h, '#a33438'); P.r(0, 0, w, 0.4, '#5a5c5f');
}
function whitePanels(P, w, h) {
  P.r(0, 0, w, h, COL.white);
  for (let s = 3; s < w; s += 3) P.r(s - 0.012, 0.5, s + 0.012, h, 'rgba(0,0,0,0.07)');
  P.r(0, h - 0.5, w, h, '#d3d5d3'); P.r(0, h - 0.52, w, h - 0.48, 'rgba(0,0,0,0.1)');
  P.r(0, 0, w, 0.5, '#8e9092');
  P.grad(0, 0.5, w, 1.5, [[0, 'rgba(80,72,60,0)'], [1, 'rgba(80,72,60,0.1)']]);
}
function paintRows(A) {
  const R = A.rows;
  ribs(R.RIB.P, R.RIB.m, R.RIB.h, COL.grey);
  { const P = R.RIBWIN.P, w = R.RIBWIN.m; ribs(P, w, R.RIBWIN.h, COL.grey); band(P, 0.3, 3.3, w - 0.3, 4.3, 1.4); }
  redPanels(R.RED.P, R.RED.m, R.RED.h);
  {
    // the red block's north face, once along it (16 m): a small window with a blue blind, the outdoor unit, a canopy
    // line over the door below, the dark glazed strip at its east end (the viewer's right)
    const P = R.REDWIN.P, w = R.REDWIN.m;
    redPanels(P, w, R.REDWIN.h);
    P.r(3.0, 6.1, 4.7, 7.5, '#e9eaea'); P.grad(3.1, 6.2, 4.6, 7.4, [[0, '#7fa6d6'], [1, '#3b5f8c']]);
    P.r(1.4, 6.2, 2.4, 6.9, '#d9dadb'); P.r(1.5, 6.3, 2.3, 6.8, '#b9bcbe');
    P.r(1.0, 3.1, 10.5, 3.25, '#3c3e41'); P.r(5.2, 0.4, 6.6, 2.6, '#3a3c3f'); P.r(5.3, 0.45, 6.5, 2.55, '#4c4f53');
    P.r(14.5, 0.4, 16, R.REDWIN.h - 0.45, '#1f2428'); P.grad(14.6, 0.5, 15.9, R.REDWIN.h - 0.55, [[0, '#55697a'], [1, '#1b2127']]);
    for (let y = 1.5; y < R.REDWIN.h - 0.5; y += 1.4) P.r(14.6, y - 0.03, 15.9, y + 0.03, '#2b3035');
  }
  whitePanels(R.WHITE.P, R.WHITE.m, R.WHITE.h);
  {
    // the tall red block at the east end, its north face: viewer's left is its east corner
    const P = R.NERED.P, w = R.NERED.m, h = R.NERED.h;
    redPanels(P, w, h);
    P.r(0.55, 0.4, 1.15, h - 0.5, '#20262b'); P.grad(0.6, 0.5, 1.1, h - 0.6, [[0, '#6f8796'], [1, '#1c2329']]);
    P.r(2.0, 0, w, 2.7, COL.black);
    P.r(2.0, 2.7, w, 4.4, '#ece7d8');
    P.r(2.0, 4.4, w - 0.4, 4.85, '#e0b832');
    band(P, 2.05, 4.85, w - 0.45, 7.7, 1.3);
    P.r(2.0, 7.7, w - 0.4, 7.85, '#3d4045');
    P.r(8.9, 0, 10.2, 2.3, '#3b3e42'); P.r(9.0, 0.05, 10.1, 2.2, '#24282c'); P.r(9.35, 1.1, 9.75, 1.8, '#6e7d88');
  }
  {
    // its east side: white, a louvre high up, the red corner and the glazed slit on the right (north)
    const P = R.NEEAST.P, w = R.NEEAST.m, h = R.NEEAST.h;
    whitePanels(P, w, h);
    P.r(3.0, 6.2, 4.4, 9.6, '#b4b8bb'); for (let y = 6.3; y < 9.6; y += 0.16) P.r(3.0, y, 4.4, y + 0.05, '#8d9195');
    P.r(w - 0.9, 0, w, h, COL.red); P.r(w - 0.75, 0.5, w - 0.3, h - 0.6, '#20262b');
  }
  {
    // the yellow wing to Pirita tee: glass and grey below, the yellow fascia
    const P = R.YELLOW.P, w = R.YELLOW.m, h = R.YELLOW.h;
    P.r(0, 0, w, h, '#9a9ea2'); band(P, 0.3, 0.3, w - 0.3, 2.6, 1.5);
    P.r(0, 2.75, w, h, COL.yellow); P.r(0, 2.75, w, 2.85, 'rgba(0,0,0,0.15)'); P.r(0, h - 0.12, w, h, '#c9a945');
  }
  {
    // the entrance wing: glass and doors, the yellow line, white fascia
    const P = R.ENTR.P, w = R.ENTR.m, h = R.ENTR.h;
    P.r(0, 0, w, h, COL.white); band(P, 0.15, 0.05, w - 0.15, 3.1, 1.5);
    P.r(2.2, 0.05, 3.8, 2.3, '#3f4549'); P.r(2.98, 0.05, 3.02, 2.3, '#9ca3a8');
    P.r(0, 3.15, w, 3.5, COL.yellow); P.r(0, h - 0.15, w, h, '#c8cac8');
  }
  {
    // the striped board fence: narrow slats in warm colours (soft), dark gaps, a rail along the top
    const P = R.FENCE.P, w = R.FENCE.m, h = R.FENCE.h;
    const C = ['#e2dccf', '#e0bd62', '#c76455', '#e8e1d2', '#d99a5a', '#9a6a52', '#e6cb7a', '#c45a4f', '#ddd5c4', '#d58a4e'];
    P.r(0, 0, w, h, '#4a4442');
    let i = 0;
    for (let s = 0.01; s < w - 0.05; s += 0.12) P.r(s, 0.06, s + 0.1, h - 0.06, C[i++ % C.length]);
    P.r(0, h - 0.07, w, h, '#6f6a66');
  }
  {
    // the grey hut: profiled sheet, a plinth; its road side once along it with the door, a barred window, a plate
    const hut = (P, w, h) => {
      P.r(0, 0, w, h, '#b7bbbe');
      for (let s = 0.05; s < w; s += 0.2) P.r(s, 0.3, s + 0.06, h, 'rgba(0,0,0,0.08)');
      P.r(0, 0, w, 0.3, '#8a8c8e'); P.r(0, h - 0.18, w, h, '#a2a6a9');
      P.grad(0, 0.3, w, 1.0, [[0, 'rgba(80,72,60,0)'], [1, 'rgba(80,72,60,0.12)']]);
    };
    hut(R.HUT.P, R.HUT.m, R.HUT.h);
    const P = R.HUTN.P;
    hut(P, R.HUTN.m, R.HUTN.h);
    P.r(1.25, 0.0, 2.25, 2.15, '#596370'); P.r(1.3, 0.05, 2.2, 2.1, '#6a7482'); P.r(2.0, 1.0, 2.12, 1.06, '#c9ccd0');
    P.r(1.15, 2.15, 2.35, 2.22, '#4a4f55');
    P.r(4.1, 1.35, 5.5, 2.25, '#e4e5e3'); P.grad(4.17, 1.42, 5.43, 2.18, [[0, '#8ea3b0'], [1, '#2f3a43']]);
    for (let s = 4.3; s < 5.4; s += 0.16) P.r(s, 1.42, s + 0.025, 2.18, '#55595e');
    P.r(2.6, 1.55, 3.2, 1.85, '#e9e6dc'); P.r(2.65, 1.6, 3.15, 1.8, '#5f7f9c');
  }
  {
    // the switch house: pale render in panels, two grey green steel doors with louvres, a small warning plate
    const render = (P, w, h) => {
      P.r(0, 0, w, h, '#d2ccbf');
      for (let s = 1.1; s < w; s += 1.1) P.r(s - 0.01, 0.25, s + 0.01, h, 'rgba(0,0,0,0.08)');
      P.r(0, 0, w, 0.25, '#9b968c'); P.r(0, h - 0.15, w, h, '#bdb8ab');
    };
    render(R.KIOSKP.P, R.KIOSKP.m, R.KIOSKP.h);
    { const P = R.KIOSKP.P; P.r(1.6, 1.8, 2.4, 2.3, '#8f9a93'); for (let y = 1.85; y < 2.28; y += 0.08) P.r(1.62, y, 2.38, y + 0.025, '#6d7871'); }
    const P = R.KIOSK.P;
    render(P, R.KIOSK.m, R.KIOSK.h);
    for (const [s0, s1] of [[0.5, 2.1], [2.5, 3.9]]) {
      P.r(s0, 0.1, s1, 2.25, '#7e8f87'); P.r((s0 + s1) / 2 - 0.015, 0.1, (s0 + s1) / 2 + 0.015, 2.25, '#5b6962');
      for (const y of [0.35, 1.75]) for (let yy = y; yy < y + 0.35; yy += 0.07) P.r(s0 + 0.15, yy, s1 - 0.15, yy + 0.025, '#66766e');
    }
    P.r(2.18, 1.45, 2.42, 1.69, '#e8d57a'); P.r(2.27, 1.5, 2.33, 1.64, '#3a3a3a');
  }
}
// decals, one transparent picture: the letters, the arrow board, NESTE, the pylon's face (regions in pixels)
const DW = 1024, DH = 600;
const DEC = { letters: { x: 0, y: 0, w: 720, h: 170 }, neste: { x: 730, y: 0, w: 290, h: 60 }, board: { x: 0, y: 174, w: 480, h: 150 }, pylon: { x: 490, y: 174, w: 80, h: 400 } };
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col, stroke = null) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1);
    if (stroke) { g.lineWidth = size * 0.06; g.strokeStyle = stroke; g.strokeText(t, 0, 0); }
    g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    const [x, y, w, h] = R(DEC.letters);
    g.save(); g.translate(x + w / 2, y + h * 0.54); g.transform(1, 0, -0.12, 1, 0, 0);
    fit('SELVER', 0, 0, w * 0.96, h * 0.92, '900', '#cc0a18', 'rgba(70,20,20,0.55)');
    g.restore();
  }
  {
    const [x, y, w, h] = R(DEC.neste);
    fit('NESTE', x + w / 2, y + h * 0.55, w * 0.9, h * 0.8, '800', '#f4f6f8');
  }
  {
    // the arrow board: red, a white arrow head to the left, SELVER and the opening hours, a pale frame
    const [x, y, w, h] = R(DEC.board);
    g.fillStyle = '#f1ece6';
    g.beginPath(); g.moveTo(x, y + h / 2); g.lineTo(x + h * 0.5, y); g.lineTo(x + w, y); g.lineTo(x + w, y + h); g.lineTo(x + h * 0.5, y + h); g.closePath(); g.fill();
    g.fillStyle = '#c0353c';
    const e = h * 0.07;
    g.beginPath(); g.moveTo(x + e * 1.6, y + h / 2); g.lineTo(x + h * 0.5 + e * 0.3, y + e); g.lineTo(x + w - e, y + e); g.lineTo(x + w - e, y + h - e); g.lineTo(x + h * 0.5 + e * 0.3, y + h - e); g.closePath(); g.fill();
    g.fillStyle = '#f3efe9'; g.fillRect(x + h * 0.55, y + h * 0.3, h * 0.28, h * 0.4);
    fit('SELVER', x + w * 0.62, y + h * 0.62, w * 0.6, h * 0.48, '900', '#f6f2ec');
    fit('avatud 8-23', x + w * 0.6, y + h * 0.24, w * 0.4, h * 0.16, '700', '#f6f2ec');
  }
  {
    // the pylon: blue, the lime crown with the drop, NESTE, futura, three prices
    const [x, y, w, h] = R(DEC.pylon);
    g.fillStyle = '#4a67a6'; g.fillRect(x, y, w, h);
    g.fillStyle = '#a4c96c'; g.beginPath(); g.ellipse(x + w / 2, y + h * 0.07, w * 0.42, h * 0.055, 0, 0, 7); g.fill();
    fit('NESTE', x + w / 2, y + h * 0.18, w * 0.84, h * 0.045, '800', '#f2f4f6');
    fit('futura', x + w / 2, y + h * 0.235, w * 0.6, h * 0.028, '600', '#cfe3a5');
    ['1639', '1469', '1719'].forEach((t, i) => {
      g.fillStyle = '#1d2733'; g.fillRect(x + w * 0.12, y + h * (0.28 + i * 0.06), w * 0.76, h * 0.05);
      fit(t, x + w / 2, y + h * (0.305 + i * 0.06), w * 0.66, h * 0.042, '700', i === 2 ? '#8fd16a' : '#ff6b5e');
    });
    g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(x, y + h * 0.48, w, h * 0.005);
  }
}

// ---------------------------------------------------------------- the place
export function createSelver(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const ring = (o) => o.map(([s, v]) => at(s, v));
  const inStore = (s, v) => Object.values(PARTS).some((p) => inRing(p.o, s, v));
  // no map tree inside the store, by the tower or under the canopy; what stops a car: the tower, the fence, the
  // station's pillars and islands, the pylon and the arrow board (the store's own footprint stops cars already)
  world.addClearing({ test: (x, z) => {
    const [s, v] = F.sv(x, z);
    if (inStore(s, v) || Math.hypot(s - TOWER[0], v - TOWER[1]) < 3.5) return true;
    const [ts, tv] = TRUCK.sv(x, z);
    if (Math.abs(ts) < 6 && Math.abs(tv) < 2.5) return true;
    const [a, b] = NF.sv(x, z);
    return a > -1 && a < NL + 1 && b < 1 && b > -NW - 1;
  } });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  const fl = Math.hypot(FENCE[1][0] - FENCE[0][0], FENCE[1][1] - FENCE[0][1]), FF = frame(FENCE[0], [FENCE[1][0] - FENCE[0][0], FENCE[1][1] - FENCE[0][1]]);
  world.addSolids([
    solid(F, TOWER[0], TOWER[1], 3.4, 3.4), solid(FF, fl / 2, 0, fl, 1.0),
    solid(NF, 3.6, -NW / 2, 1.4, 5.4), solid(NF, NL - 3.6, -NW / 2, 1.4, 5.4),
    solid(PYLON, 0, 0, 1.5, 1.0), solid(BOARD, 0, 0, 2.6, 1.0), solid(TRUCK, -0.1, 0, 9.6, 2.6),
  ]);
  // the shop names the map hangs round the store's walls (their shops are inside, by the car park entrance): not here
  { const prev = world.signSkip; world.signSkip = (x, z) => { const [s, v] = F.sv(x, z); return (s > -9 && s < 134 && v > -16 && v < 58) || (prev ? prev(x, z) : false); }; }

  let built = false, done = false;
  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const G = h(...at(60, 20));                                 // the roofs' level is measured from here
    const k = paintScale();

    // ---- the pictures
    const RA = rowAtlas({
      RIB: [6, 9.8], RIBWIN: [6, 9.8], RED: [6, 9.8], REDWIN: [16, 9.8], WHITE: [6, 9.8], NERED: [15.1, 11.2], NEEAST: [20.1, 11.2],
      YELLOW: [6, 4.4], ENTR: [6, 5.0], FENCE: [2.4, 1.9], HUT: [4, HUT_H], HUTN: [7.3, HUT_H], KIOSK: [4.4, KIOSK_H], KIOSKP: [4, KIOSK_H],
    }, 256, k);
    paintRows(RA);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const wallMat = new THREE.MeshLambertMaterial({ map: wallTex });
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });

    // ---- the store: painted walls round each part, a flat roof with its edge, panels and units on top
    const ws = rowStrips(RA.rows);
    const toF = (nx, nz) => [nx * F.U[0] + nz * F.U[1], nx * F.V[0] + nz * F.V[1]];
    for (const [name, P] of Object.entries(PARTS)) {
      const pts = ring(P.o), low = Math.min(...pts.map((q) => h(q[0], q[1]))) - 0.35, top = G + P.h;
      ws.prism(pts, low, top, (i, a, b, nx, nz) => LOOK[name][SIDE(toF(nx, nz))], 0.02, low - G);
      const g = lid(pts, top - 0.02); p.add(g, P.roof, 0, 0, 0); g.dispose();
      for (let i = 0; i < pts.length; i++) A.bar(pts[i], pts[(i + 1) % pts.length], 0.28, top - 0.18, top + 0.22, name === 'frontR' || name === 'ne' ? 0x9e3236 : 0xc9ccce, 0);
    }
    yield;
    {
      // solar panels in broken rows along s, where the air photo has them; a few roof units and lights
      let seed = 11;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      const rows = [[PARTS.west, 3, 37, 11.5, 51], [PARTS.east, 43, 113, 2.5, 31]];
      for (const [P, s0, s1, v0, v1] of rows) {
        const top = G + P.h;
        for (let v = v0; v < v1; v += 2.15) {
          let s = s0 + rnd() * 2;
          while (s < s1) {
            const len = 3 + rnd() * 8, e = Math.min(s1, s + len);
            if (rnd() > 0.18 && inRing(P.o, s, v) && inRing(P.o, e, v)) { const [x, z] = at((s + e) / 2, v); p.box(e - s, 0.1, 1.05, 0x2b3441, x, top + 0.42, z, F.YAW); }
            s = e + 0.8 + rnd() * 2.5;
          }
        }
      }
      for (const [s, v, ls, lv, hh, P] of [[20, 4, 3.2, 1.6, 1.3, PARTS.frontG], [27, 5, 2.4, 1.6, 1.1, PARTS.frontR], [33, 4.5, 2.4, 1.6, 1.1, PARTS.frontR], [104, 22, 2.6, 2.0, 1.2, PARTS.east], [96, 26, 1.2, 1.2, 1.6, PARTS.east]]) {
        A.box(F, s, v, ls, lv, 0, hh, 0xb9bcbe, G + P.h);
      }
      for (const [s, v] of [[60, 8], [72, 14], [88, 8], [52, 22], [80, 26], [12, 30], [24, 22]]) A.box(F, s, v, 1.0, 1.0, 0, 0.45, 0xe6e8ea, G + (s < 40 ? PARTS.west.h : PARTS.east.h));
    }
    yield;

    // ---- the cone tower: open legs, red and white bands narrowing up, a balcony, the white open top and its spire
    {
      const [tx, tz] = at(...TOWER), g0 = h(tx, tz) - 0.1;
      const r = (y) => 2.05 - (y / 20.5) * 1.75;
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a);
        const g = beamGeo([tx + c * r(0), g0, tz + sn * r(0)], [tx + c * r(3), g0 + 3, tz + sn * r(3)], 0.12); p.add(g, 0xd8dadb, 0, 0, 0); g.dispose();
      }
      const bands = 7, y0 = 3, y1 = 13.5, bh = (y1 - y0) / bands;
      for (let i = 0; i < bands; i++) {
        const ya = y0 + i * bh, yb = ya + bh;
        p.add(new THREE.CylinderGeometry(r(yb), r(ya), bh, 14, 1, true), i % 2 ? 0xeeeeea : 0xc23d42, tx, g0 + (ya + yb) / 2, tz);
      }
      p.add(new THREE.CylinderGeometry(r(3) + 0.05, r(3) + 0.05, 0.12, 14), 0xbfc2c4, tx, g0 + 3, tz);
      // the balcony at the roof's edge, a rail round it
      p.add(new THREE.CylinderGeometry(r(9) + 0.7, r(9) + 0.7, 0.14, 16), 0xa7aaad, tx, g0 + 9.0, tz);
      p.add(new THREE.TorusGeometry(r(9) + 0.68, 0.035, 4, 20).rotateX(Math.PI / 2), 0xd9dbdc, tx, g0 + 10.05, tz);
      for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; p.box(0.04, 1.05, 0.04, 0xd9dbdc, tx + Math.cos(a) * (r(9) + 0.68), g0 + 9.55, tz + Math.sin(a) * (r(9) + 0.68)); }
      // the open top: six legs to the point, rings round them, the spire
      const apex = [tx, g0 + 20.5, tz];
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.26, q = [tx + Math.cos(a) * r(13.5), g0 + 13.5, tz + Math.sin(a) * r(13.5)];
        const g = beamGeo(q, apex, 0.1); p.add(g, 0xf0f0ee, 0, 0, 0); g.dispose();
      }
      for (const y of [15.2, 16.9, 18.6]) p.add(new THREE.TorusGeometry(r(y), 0.045, 4, 14).rotateX(Math.PI / 2), 0xf0f0ee, tx, g0 + y, tz);
      p.add(new THREE.CylinderGeometry(0.03, 0.07, 3.2, 6), 0xd6d8d9, tx, g0 + 22.0, tz);
    }
    yield;

    // ---- the grey hut and the switch house in front of it
    for (const [o, hh, side, roof] of [[HUT_O, HUT_H, (n) => (SIDE(n) === 'N' ? 'HUTN' : 'HUT'), 0x6f7258], [KIOSK_O, KIOSK_H, (n) => (SIDE(n) === 'N' || SIDE(n) === 'E' ? 'KIOSK' : 'KIOSKP'), 0xbfc1bf]]) {
      const gl = Math.min(...o.map((q) => h(q[0], q[1]))), gt = Math.max(...o.map((q) => h(q[0], q[1]))), top = gt + hh;
      ws.prism(o, gl - 0.3, top, (i, a, b, nx, nz) => side(toF(nx, nz)), 0.02, gl - 0.3 - gt);
      const g = lid(o, top + 0.04); p.add(g, roof, 0, 0, 0); g.dispose();
      for (let i = 0; i < 4; i++) A.bar(o[i], o[(i + 1) % 4], 0.22, top - 0.12, top + 0.12, 0x8d9093, 0);
    }
    {
      // the hut: an outdoor unit and a downpipe on its road side, a lamp over the door
      const [a, b] = [HUT_O[0], HUT_O[1]], gy = Math.max(h(...a), h(...b)), d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(...d), u = [d[0] / l, d[1] / l], n = [u[1], -u[0]];
      const P = (t, o) => [a[0] + u[0] * t + n[0] * o, a[1] + u[1] * t + n[1] * o], yaw = Math.atan2(-u[1], u[0]);
      { const q = P(5.6, 0.3); p.box(0.85, 0.6, 0.35, 0xdcdedf, q[0], gy + 0.45, q[1], yaw); p.box(0.5, 0.5, 0.02, 0x55595d, q[0] + n[0] * 0.18, gy + 0.45, q[1] + n[1] * 0.18, yaw); }
      { const q = P(0.25, 0.08); p.add(new THREE.CylinderGeometry(0.05, 0.05, HUT_H, 6), 0x9a9ea2, q[0], gy + HUT_H / 2 - 0.2, q[1]); }
      { const q = P(1.75, 0.18); p.box(0.3, 0.12, 0.3, 0x3a3d40, q[0], gy + 2.35, q[1], yaw); }
    }
    yield;

    // ---- the 2005 race's box truck by Rummu tee
    {
      const gy = h(...TRUCK.at(0, 0)), T = (s, v, ls, lv, y0, y1, c) => A.box(TRUCK, s, v, ls, lv, y0, y1, c, gy);
      const span = (s0, s1, v0, v1, y0, y1, c) => T((s0 + s1) / 2, (v0 + v1) / 2, s1 - s0, v1 - v0, y0, y1, c);
      const GREYC = 0x9aa0a7, BODY = 0xbabec4, DARK = 0x2c2e32, GLASS = 0x2a3442;
      // the chassis, the box: body, rails, corner posts, side posts, the red band; rear doors with bars and hinges
      span(-4.6, 4.3, -0.45, 0.45, 0.72, 1.05, DARK);
      span(-4.75, 2.45, -1.25, 1.25, 1.2, 3.85, BODY);
      span(-4.78, 2.48, -1.27, 1.27, 3.75, 3.89, 0xd3d6d9);
      span(-4.78, 2.48, -1.27, 1.27, 1.14, 1.3, 0x7d8187);
      for (const s of [-4.72, 2.42]) for (const v of [-1.22, 1.22]) T(s, v, 0.1, 0.1, 1.2, 3.86, 0x868a90);
      for (let s = -3.55; s < 2.4; s += 1.2) for (const v of [-1.262, 1.262]) T(s, v, 0.05, 0.02, 1.3, 3.75, 0xa6aab0);
      span(-4.77, 2.47, -1.268, 1.268, 1.75, 2.25, 0xbd4a52);
      span(-4.79, -4.76, -0.02, 0.02, 1.25, 3.8, DARK);
      for (const v of [-0.9, -0.35, 0.35, 0.9]) A.p.add(new THREE.CylinderGeometry(0.025, 0.025, 2.45, 6), 0x8a8e94, ...xyz(TRUCK, -4.83, v, gy + 2.5));
      for (const v of [-1.2, 1.2]) for (const y of [1.6, 2.5, 3.4]) T(-4.8, v, 0.06, 0.12, y - 0.06, y + 0.06, 0x6f7379);
      // lights, the under-run bar, the plate, mud flaps
      for (const v of [-1.0, 1.0]) { T(-4.8, v, 0.05, 0.36, 0.98, 1.13, 0xc2101b); T(-4.8, v * 1.18, 0.05, 0.12, 0.98, 1.13, 0xe0a050); }
      span(-4.75, -4.62, -1.15, 1.15, 0.48, 0.62, DARK);
      for (const v of [-0.8, 0.8]) T(-4.6, v, 0.08, 0.08, 0.6, 1.0, DARK);
      T(-4.8, 0, 0.03, 0.52, 0.66, 0.79, 0xeeeeea);
      for (const v of [-1.05, 1.05]) { T(-3.15, v, 0.03, 0.5, 0.22, 1.05, 0x1a1b1e); span(-3.1, -1.7, v - 0.2, v + 0.2, 1.05, 1.13, 0x1a1b1e); }
      // side guards between the axles, the fuel tank on the road side
      for (const v of [-1.2, 1.2]) for (const y of [0.55, 0.9]) span(-1.6, 2.3, v - 0.015, v + 0.015, y - 0.05, y + 0.05, 0x8a8e94);
      { const g = new THREE.CylinderGeometry(0.3, 0.3, 1.2, 12).rotateZ(Math.PI / 2); A.p.add(g, 0xa9adb2, ...xyz(TRUCK, 1.2, -0.9, gy + 0.72), TRUCK.YAW); g.dispose(); }
      // the cab: body, roof, visor, glass all round the front, door seam, grille and slats, bumper, lamps, mirrors, steps
      span(2.6, 4.55, -1.22, 1.22, 1.05, 3.15, GREYC);
      span(2.55, 4.6, -1.2, 1.2, 3.15, 3.32, 0x878d94);
      span(4.55, 4.78, -1.1, 1.1, 2.97, 3.06, DARK);
      span(4.55, 4.6, -1.06, 1.06, 2.05, 2.94, GLASS);
      for (const v of [-1.232, 1.232]) { span(3.55, 4.45, v - 0.01, v + 0.01, 2.0, 2.86, GLASS); span(3.44, 3.48, v - 0.012, v + 0.012, 1.2, 2.9, DARK); T(3.7, v * 1.002, 0.22, 0.02, 1.78, 1.84, DARK); }
      span(4.55, 4.62, -0.76, 0.76, 1.3, 1.92, DARK);
      for (let y = 1.42; y < 1.9; y += 0.12) span(4.6, 4.63, -0.72, 0.72, y, y + 0.035, 0x6a6e74);
      span(4.5, 4.8, -1.25, 1.25, 0.55, 0.95, 0x3d4045);
      for (const v of [-0.95, 0.95]) { T(4.8, v, 0.04, 0.34, 0.72, 0.88, 0xf1efe4); T(4.8, v * 1.2, 0.04, 0.12, 0.72, 0.88, 0xe0a050); }
      T(4.81, 0, 0.03, 0.52, 0.6, 0.72, 0xeeeeea);
      for (const v of [-1, 1]) {
        T(4.35, v * 1.32, 0.05, 0.25, 2.62, 2.67, DARK);
        T(4.3, v * 1.45, 0.1, 0.22, 2.15, 2.75, DARK);
        for (const y of [0.6, 0.88]) span(3.6, 4.2, v * 1.02, v * 1.24, y - 0.03, y + 0.03, 0x55595e);
        span(2.95, 3.85, v * 0.95, v * 1.26, 1.02, 1.1, 0x1a1b1e);
      }
      // wheels: one on each side at the front, two at the back; black tyres, grey hubs
      const tyre = new THREE.CylinderGeometry(0.5, 0.5, 0.28, 16).rotateX(Math.PI / 2), hub = new THREE.CylinderGeometry(0.27, 0.27, 0.3, 10).rotateX(Math.PI / 2);
      for (const [s, vs] of [[3.4, [1.07]], [-2.4, [0.83, 1.13]]]) for (const v0 of vs) for (const sg of [-1, 1]) {
        A.p.add(tyre, 0x1d1e21, ...xyz(TRUCK, s, sg * v0, gy + 0.5), TRUCK.YAW);
        A.p.add(hub, 0x8b8f95, ...xyz(TRUCK, s, sg * (v0 + 0.01), gy + 0.5), TRUCK.YAW);
      }
      tyre.dispose(); hub.dispose();
    }
    yield;

    // ---- the striped fence and its posts
    {
      const a = FENCE[0], b = FENCE[1], fy = Math.min(h(...a), h(...b)) - 0.05;
      const n = Math.round(fl / 2.4);
      for (let i = 0; i < n; i++) {
        const q0 = FF.at((fl * i) / n, 0), q1 = FF.at((fl * (i + 1)) / n, 0), y = Math.min(h(...q0), h(...q1)) - 0.05;
        ws.face(FF.at((fl * i) / n, 0.03), FF.at((fl * (i + 1)) / n, 0.03), y, y + 1.9, 'FENCE');      // (both faces)
        ws.face(FF.at((fl * (i + 1)) / n, -0.03), FF.at((fl * i) / n, -0.03), y, y + 1.9, 'FENCE');
        p.box(0.08, 2.0, 0.08, 0x3d3a39, q0[0], y + 1.0, q0[1], FF.YAW);
      }
      { const q = FF.at(fl, 0); p.box(0.08, 2.0, 0.08, 0x3d3a39, q[0], fy + 1.0, q[1], FF.YAW); }
    }
    yield;

    // ---- the Neste station
    {
      const [cx, cz] = NF.at(NL / 2, -NW / 2), g0 = h(cx, cz), lo = g0 + 4.7, hi = g0 + 5.75;
      A.box(NF, NL / 2, -NW / 2, NL, NW, lo - g0 + 0.1, hi - g0, 0x4a67a6, g0);                  // the blue body
      A.box(NF, NL / 2, -NW / 2, NL + 0.06, NW + 0.06, lo - g0 - 0.02, lo - g0 + 0.3, 0xa4c96c, g0); // the lime band
      A.box(NF, NL / 2, -NW / 2, NL - 0.3, NW - 0.3, lo - g0 - 0.06, lo - g0, 0xeef0f0, g0);       // white underneath
      A.box(NF, NL / 2, -NW / 2, NL - 0.2, NW - 0.2, hi - g0, hi - g0 + 0.06, 0xd8dadb, g0);
      for (const s of [3.6, NL - 3.6]) {
        A.box(NF, s, -NW / 2, 1.3, 5.2, -0.2, 0.18, 0xbdbfc1, g0);                               // the island
        A.box(NF, s, -NW / 2, 0.5, 0.5, 0.18, lo - g0, 0xa4c96c, g0);                            // the pillar
        for (const dv of [-1.6, 1.6]) {                                                          // two pumps on it
          A.box(NF, s, -NW / 2 + dv, 0.55, 0.95, 0.18, 1.85, 0xf2f3f3, g0);
          A.box(NF, s, -NW / 2 + dv, 0.57, 0.97, 1.55, 1.85, 0x4a67a6, g0);
          A.box(NF, s, -NW / 2 + dv, 0.6, 0.5, 1.05, 1.4, 0x2a2f36, g0);
        }
        A.box(NF, s, -NW / 2 - 2.6, 0.35, 0.35, 0.18, 1.0, 0xe7e7e3, g0);                         // a bin and a stand
      }
      // NESTE on each side of the canopy, over the middle
      for (const [sa, va, sb, vb] of [[NL / 2 - 2.6, 0.06, NL / 2 + 2.6, 0.06], [NL / 2 + 2.6, -NW - 0.06, NL / 2 - 2.6, -NW - 0.06], [NL + 0.06, -NW / 2 + 2.0, NL + 0.06, -NW / 2 - 2.0], [-0.06, -NW / 2 - 2.0, -0.06, -NW / 2 + 2.0]]) {
        decal(NF.at(sa, va), NF.at(sb, vb), lo + 0.38, lo + 0.38 + (Math.hypot(sb - sa, vb - va) * DEC.neste.h) / DEC.neste.w, DEC.neste, 0);
      }
      // the pylon by Pirita tee
      const [px, pz] = PYLON.at(0, 0), py = h(px, pz);
      A.box(PYLON, 0, 0, 1.3, 0.42, -0.3, 6.5, 0x4a67a6, py);
      A.box(PYLON, 0, 0, 1.6, 0.7, -0.3, 0.25, 0x9a9c9e, py);
      decal(PYLON.at(0.65, -0.22), PYLON.at(-0.65, -0.22), py + 0.1, py + 6.5, DEC.pylon, 0.01);
      decal(PYLON.at(-0.65, 0.22), PYLON.at(0.65, 0.22), py + 0.1, py + 6.5, DEC.pylon, 0.01);
    }
    yield;

    // ---- the letters, the arrow board on the lawn at the east end
    {
      const T = (s0, v0, s1, v1, y0, w) => { const y1 = y0 + (w * DEC.letters.h) / DEC.letters.w; decal(at(s0, v0), at(s1, v1), y0, y1, DEC.letters, 0.06); };
      T(16.5, 0, 6.5, 0, G + 6.7, 10);                         // the north wall, by the tower (seen from Rummu tee)
      T(0, 25, 0, 37, G + 3.3, 12);                            // the west wall, to Pirita tee
      T(52, PARTS.east.o[6][1], 64, PARTS.east.o[6][1], G + 6.9, 12);   // the south wall, over the entrance
      const [bx, bz] = BOARD.at(0, 0), by = h(bx, bz);
      for (const s of [-0.8, 0.8]) A.box(BOARD, s, 0, 0.1, 0.1, -0.2, 2.35, 0x2b2d30, by);
      A.box(BOARD, 0, 0, 2.4, 0.06, 1.45, 2.2, 0xf1ece6, by);
      decal(BOARD.at(1.2, -0.04), BOARD.at(-1.2, -0.04), by + 1.45, by + 2.2, DEC.board, 0);        // (both faces)
      decal(BOARD.at(-1.2, 0.04), BOARD.at(1.2, 0.04), by + 1.45, by + 2.2, DEC.board, 0);
    }
    yield;
    {
      const wm = ws.mesh(wallMat); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2; dm.receiveShadow = true;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(wallTex);
    yield 'frame';
    jobs.upload(decTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }
  // decal quads (a on the viewer's left, standing `out` off towards the viewer)
  const decalPos = [], decalUv = [], decalNor = [], decalIdx = [];
  function decal(a, b, y0, y1, R, out = 0.06) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
    const A2 = [a[0] + nx * out, a[1] + nz * out], B2 = [b[0] + nx * out, b[1] + nz * out], o = decalPos.length / 3;
    decalPos.push(A2[0], y0, A2[1], B2[0], y0, B2[1], B2[0], y1, B2[1], A2[0], y1, A2[1]);
    const u0 = R.x / DW, u1 = (R.x + R.w) / DW, v0 = 1 - (R.y + R.h) / DH, v1 = 1 - R.y / DH;
    decalUv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    for (let q = 0; q < 4; q++) decalNor.push(nx, 0, nz);
    decalIdx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![at(0, 0), at(130, 0), at(60, 50), NESTE[0]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'pirita selver');
    },
  };
}

// a point of a frame at height y, as x, y, z
function xyz(Fr, s, v, y) { const [x, z] = Fr.at(s, v); return [x, y, z]; }

// a round-ish bar from p to q (world points with y), w thick
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _y = new THREE.Vector3(0, 1, 0), _one = new THREE.Vector3(1, 1, 1);
function beamGeo(p, q, w) {
  const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], l = Math.hypot(dx, dy, dz);
  const g = new THREE.BoxGeometry(w, l, w);
  _q.setFromUnitVectors(_y, _v.set(dx / l, dy / l, dz / l));
  g.applyMatrix4(_m.compose(_v.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), _q, _one));
  return g;
}
