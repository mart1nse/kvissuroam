// Haabersti by Rocca al Mare, from Martin's street photos of 30 Nov 2026 ("detail unibet arena and the surrounding
// selvce rand circle k. also rocca al mare shopping keskus and the tall glass audi building"). Tallinn only.
//  - Unibet Arena (Saku Suurhall, Paldiski mnt 104): the blue-grey hall with its curved front, the four round corner
//    towers in horizontal cladding with their glass tops, the roof's overhang, the big UNIBET, the six green dots and
//    ARENA over the entrance, the side walls' braces and window band, the canopy on four pillars with its rods, the
//    stairs with their green rails, the flag poles. The map's own model of it (LOD2 base 895 in -17_7, and its
//    canopy 1615) is hidden; the hall keeps that model's footprint and heights.
//  - beside it: the ice hall's east wall with JÄÄHALL and its red-framed windows, MyFitness's blue front with its red
//    board, the Rimi / JYSK block's east end (Rimi 8-22 HYPER, JYSK, MASKU, my sushi, OLYMPIC), each a painted
//    picture a few centimetres off the map's own wall, and those buildings in their own colours;
//  - the Circle K station at the Haabersti junction: the dark shop with its red band and the car wash's red portal,
//    the canopy over three pump islands, the AUTOGAAS tank, the flags (the map's 1055 and 1609 hidden);
//  - Rocca al Mare keskus's east end (beside src/world/tln/roccakeskus.js, which has the car park and the long
//    front): the green box with its white swoosh and screen over the east door, the white H&M band, the black PRISMA
//    tower, euronics's white east wall on Mõisa and the P signs on the car park above it; the round Rocca al Mare
//    pylon on the lawn and McDonald's beside it (brick walls, dark hip roof, its signs and the tall M; base 628
//    hidden);
//  - the glass Audi tower at Mõisa 4 (base 468 hidden): its footprint and curved top from the map's model, in three
//    glass blocks turned a little against each other with dark open floors between them, the rings at the top.
// Built in small steps through the work queue as soon as the map squares are in (the arena and the tower are seen
// from far away); one picture of 1024 x 1024 at 10 pixels a metre (scaled by paintScale) for all of it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { painterFor, glass } from './culture.js';
import { addHouseColours } from '../streetkit.js';

const S7 = ['-17_7', -11680, 3680], S8 = ['-17_8', -11680, 4320], R7 = ['-16_7', -11040, 3680];

// ---------------------------------------------------------------- the map's own buildings
// every survey entry of a map building (one building often has several, each claiming the triangles nearest it) gets
// the same treatment, or a new entry is added where the survey has none: hide (modelled here) or plain (own colour)
function own(walls, [key, x0, z0], { base, x, z, reach, wall, roof, hide = false, plain = false }) {
  const a = (walls.sectors[key] ||= []), extra = ((walls.extra ||= {})[key] ||= {});
  let seen = false;
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] !== base || Math.hypot(a[i + 1] / 10 + x0 - x, a[i + 2] / 10 + z0 - z) > reach) continue;
    a[i + 3] = wall; extra[i / 4] = { ...(extra[i / 4] || {}), roof, reach, hide, plain };
    seen = true;
  }
  if (!seen) addHouseColours(walls, key, x0, z0, [{ base, x, z, wall, roof, reach, hide, plain }]);
}
export function hbWalls(walls) {
  if (!walls || !walls.sectors) return;
  own(walls, S7, { base: 895, x: -11255, z: 4245, wall: 0x7f9ab9, roof: 0x3b4148, reach: 75, hide: true });
  own(walls, S7, { base: 1615, x: -11248, z: 4303, wall: 0x7f9ab9, roof: 0x3b4148, reach: 25, hide: true });
  own(walls, S8, { base: 1055, x: -11289, z: 4448, wall: 0x3a3c41, roof: 0x55585c, reach: 20, hide: true });
  own(walls, S8, { base: 1609, x: -11290, z: 4464, wall: 0xf2f2f0, roof: 0xf2f2f0, reach: 16, hide: true });
  own(walls, R7, { base: 628, x: -10850, z: 4268, wall: 0x8a3d2c, roof: 0x3d332d, reach: 24, hide: true });
  own(walls, R7, { base: 468, x: -10773, z: 4127, wall: 0x3f6f9a, roof: 0x2a2e33, reach: 32, hide: true });
  // the ice hall, the fitness hall and the Rimi block in their own colours, without made-up windows
  own(walls, S7, { base: 1092, x: -11422, z: 4240, wall: 0x8b9095, roof: 0xb9bcbf, reach: 70, plain: true });
  own(walls, S7, { base: 1018, x: -11385, z: 4155, wall: 0x9ea3a8, roof: 0xc3c6c8, reach: 75, plain: true });
  own(walls, S8, { base: 1030, x: -11455, z: 4370, wall: 0x2e3f94, roof: 0x5a5e63, reach: 100, plain: true });
  own(walls, S7, { base: 1030, x: -11430, z: 4318, wall: 0x2e3f94, roof: 0x5a5e63, reach: 60, plain: true });
}

// ---------------------------------------------------------------- frames
const AF = frame([-11252.6, 4253.0], [0.994, -0.1096]);               // the arena: s east, v south (its front)
const CF = frame([-11289.3, 4447.8], [27.8, -2.4]);                   // Circle K's shop
const MF = frame([-10850.55, 4268.5], [0.902, -0.432]);               // McDonald's (front at v = -8.35)
const RL = frame([-11150, 4300], [0.90490135, -0.42562136]);          // roccakeskus.js's rows' frame (u, v)
const PYLON = [-10810.5, 4266.6], MPOLE = [-10877, 4276];
// the Audi tower's footprint, from the map's model
const AUDI = [[-10789.7, 4137.5], [-10777.6, 4145.4], [-10775.7, 4142], [-10773.3, 4139], [-10770.4, 4136.4], [-10767.2, 4134.5], [-10763.6, 4133.1], [-10759.8, 4132.4], [-10756.5, 4132.3],
  [-10756.1, 4121.6], [-10758.1, 4121.6], [-10761.8, 4121.0], [-10765.4, 4119.8], [-10768.8, 4117.9], [-10771.8, 4115.5], [-10774.3, 4112.6], [-10776.3, 4109.2],
  [-10787.4, 4114.8], [-10786.0, 4118.2], [-10785.4, 4122.0], [-10785.2, 4125.8], [-10785.8, 4129.6], [-10787.1, 4133.2], [-10789.0, 4136.6]];

// the arena, in its frame: four towers, the side walls, the curved front and the block at the back
const DR = 6.4, TW = [[-30.4, 29.05], [30.0, 29.05], [-30.4, -27.6], [30.0, -27.6]];
const WEST = -34.4, EAST = 33.9, ARC = { s: -0.2, v: 2.3, r: 41.7, phi: 0.688 }, BACK = [-26, 25.5, -54, -33.8];
const EAVES = 28.3, CROWN = 33.0, CAN = [-16, 15.4, 41, 55, 15.15, 16.7];     // canopy: s0, s1, v0, v1, underside, top

// ---------------------------------------------------------------- the picture: regions in metres
const PPM = 10, AW = 1024, AH = 1024;
const RG = {
  front: { x: 0, y: 0, w: 57.4, h: 20 }, glassA: { x: 58, y: 0, w: 44, h: 20 },
  side: { x: 0, y: 20, w: 47, h: 20 }, drum: { x: 47, y: 20, w: 20.1, h: 20 }, column: { x: 68, y: 20, w: 2.2, h: 16 },
  mcd: { x: 71, y: 20, w: 16, h: 3 }, ckband: { x: 71, y: 23.5, w: 17.4, h: 1 }, letA: { x: 71, y: 25, w: 2, h: 2 }, letB: { x: 73, y: 25, w: 2, h: 2 },
  mw: { x: 75, y: 25, w: 2.5, h: 2 }, pp: { x: 77.5, y: 25, w: 2.5, h: 2.5 }, rings: { x: 80, y: 25, w: 9, h: 3 }, prisma: { x: 90, y: 20, w: 3, h: 11 },
  ring: { x: 71, y: 32, w: 22.6, h: 1.8 },
  jaa: { x: 0, y: 40, w: 72, h: 12.5 }, hm: { x: 73, y: 40, w: 16, h: 2.6 }, green: { x: 72, y: 43, w: 18, h: 10 },
  rimi: { x: 0, y: 53, w: 70.5, h: 11 }, ck: { x: 0, y: 64.5, w: 28, h: 5.3 }, fit: { x: 28.5, y: 64.5, w: 29.5, h: 9.5 },
  euro: { x: 0, y: 75, w: 79.5, h: 14 },
};
const WHITE = '#f3f3f0', SILVER = '#dde1e5';

function paintAll(g, k) {
  const P = (r) => painterFor(g, r, PPM, k);
  const steps = [];
  // ---- the arena's front: from the ground up to the roof's edge (20 m)
  steps.push(() => {
    const p = P(RG.front), W = RG.front.w, mid = W / 2;
    p.r(0, 0, W, 20, '#a2abb4');
    for (let y = 12.6; y < 20; y += 0.42) p.r(0, y, W, y + 0.05, 'rgba(0,0,0,0.07)');
    p.r(0, 0, W, 12, '#7f9ab9');
    for (let y = 3.6; y < 11; y += 1.8) p.r(0, y, W, y + 0.04, 'rgba(255,255,255,0.12)');
    p.r(0, 0, W, 3.6, '#6f8399');
    p.r(0, 11.8, W, 12.2, '#6c86a6');
    // the window band under the roof and the small square windows of the lower front
    for (const [a, b] of [[3, 16.5], [W - 16.5, W - 3]]) glass(p, a, 13.4, b, 14.7, { bay: 1.6, sky: true, frame: '#e9ecef' });
    for (const y0 of [5.6, 8.4]) for (const s of [15.5, 18.5, 21.5, 35.9, 38.9, 41.9]) { p.r(s - 0.55, y0 - 0.55, s + 0.55, y0 + 0.55, '#e4e8ec'); p.r(s - 0.4, y0 - 0.4, s + 0.4, y0 + 0.4, '#3d4c5c'); }
    // the doors under the canopy
    glass(p, mid - 14.5, 0.2, mid + 14.5, 3.2, { bay: 1.8, ys: [2.4], sky: false, frame: '#d7dbe0' });
    // the letters: UNIBET, the six green dots, ARENA
    p.text('UNIBET', mid + 0.12, 17.1 - 0.12, 4.9, 'rgba(40,48,58,0.55)', '900', 3.45);
    p.text('UNIBET', mid, 17.1, 4.9, SILVER, '900', 3.45);
    for (let i = 0; i < 6; i++) { const s = mid + (i - 2.5) * 1.95; p.disc(s, 13.0, 0.98, '#0d5a2c'); p.disc(s - 0.2, 13.25, 0.45, 'rgba(255,255,255,0.12)'); }
    p.text('ARENA', mid + 0.1, 10.6 - 0.1, 2.7, 'rgba(40,48,58,0.5)', '900', 2.1);
    p.text('ARENA', mid, 10.6, 2.7, SILVER, '900', 2.1);
    // the small signs either side of the doors
    for (const s of [6.5, W - 6.5]) { p.text('UNIBET', s, 6.3, 1.0, WHITE, '900', 0.72); for (let i = 0; i < 6; i++) p.disc(s + (i - 2.5) * 0.42, 5.35, 0.18, '#0d5a2c'); p.text('ARENA', s, 4.6, 0.6, WHITE, '800', 0.42); }
  });
  // ---- the side walls: blue, a window band at the top, the braces, grey cladding at the ground
  steps.push(() => {
    const p = P(RG.side), W = RG.side.w;
    p.r(0, 0, W, 20, '#6f8db3');
    for (let y = 3.2; y < 16.4; y += 2.2) p.r(0, y, W, y + 0.04, 'rgba(255,255,255,0.09)');
    p.r(0, 0, W, 3.2, '#8f979f');
    for (let y = 0.3; y < 3.2; y += 0.35) p.r(0, y, W, y + 0.04, 'rgba(0,0,0,0.08)');
    glass(p, 0.4, 16.6, W - 0.4, 18.7, { bay: 1.5, sky: true, frame: '#eef0f2' });
    p.r(0, 18.7, W, 20, '#6a88ad');
    g.lineCap = 'butt';
    for (let s = 2; s < W; s += 9.4) {
      g.strokeStyle = '#506d93'; g.lineWidth = 0.45 * PPM * k; g.beginPath(); g.moveTo(p.X(s), p.Y(3.2)); g.lineTo(p.X(s + 5.5), p.Y(16.5)); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 0.08 * PPM * k; g.beginPath(); g.moveTo(p.X(s + 0.2), p.Y(3.2)); g.lineTo(p.X(s + 5.7), p.Y(16.5)); g.stroke();
    }
    for (const s of [8, 26, 41]) { p.r(s, 0, s + 2.2, 2.6, '#55606b'); p.r(s + 1.08, 0, s + 1.12, 2.6, '#2f353b'); }
  });
  // ---- the corner towers: horizontal cladding up to a glass ring under the roof
  steps.push(() => {
    const p = P(RG.drum), W = RG.drum.w;
    p.r(0, 0, W, 20, '#9ba6b0');
    for (let y = 0.2; y < 15.3; y += 0.34) { p.r(0, y, W, y + 0.08, 'rgba(40,50,60,0.22)'); p.r(0, y + 0.08, W, y + 0.12, 'rgba(255,255,255,0.18)'); }
    glass(p, 0, 15.4, W, 19.1, { bay: 1.25, ys: [17.3], sky: true, frame: '#eef0f2' });
    p.r(0, 19.1, W, 20, '#8a96a2');
  });
  // ---- small pieces: the towers' letters, McDonald's signs, Circle K's band, the P signs, the rings, PRISMA
  steps.push(() => {
    for (const [r, t] of [[RG.letA, 'A'], [RG.letB, 'B']]) { const p = P(r); p.r(0, 0, 2, 2, '#9ba6b0'); p.disc(1, 1, 0.92, '#14532f'); p.text(t, 1, 0.98, 1.2, WHITE, '800'); }
    { const p = P(RG.mcd); p.r(0, 0, 16, 3, '#3b2f29'); p.text("McDonald's", 8, 1.45, 1.75, WHITE, '800'); }
    { const p = P(RG.mw); p.r(0, 0, 2.5, 2, WHITE); p.text('M', 1.25, 0.95, 2.0, '#ffbc0d', '900'); }
    { const p = P(RG.pp); p.r(0, 0, 2.5, 2.5, '#1f5fb4'); p.r(0.1, 0.1, 2.4, 2.4, '#2a6fc9'); p.text('P', 1.25, 1.2, 2.0, WHITE, '900'); }
    { const p = P(RG.ckband); p.r(0, 0, 17.4, 1, WHITE); p.r(0, 0, 17.4, 0.22, '#da291c'); p.r(6.2, 0.12, 11.2, 0.95, '#da291c'); p.text('CIRCLE K', 8.7, 0.55, 0.62, WHITE, '900'); }
    {
      const p = P(RG.rings); p.r(0, 0, 9, 3, '#1b1e22');
      g.strokeStyle = '#d9dbde'; g.lineWidth = 0.2 * PPM * k;
      for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(p.X(2.3 + i * 1.47), p.Y(1.5), 0.95 * PPM * k, 0, 7); g.stroke(); }
    }
    {
      const p = P(RG.prisma); p.r(0, 0, 3, 11, '#15171a');
      g.save(); g.translate(p.X(1.5), p.Y(5.2)); g.rotate(-Math.PI / 2); g.fillStyle = WHITE; g.font = `900 ${2.1 * PPM * k}px "Helvetica Neue", Arial, sans-serif`;
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PRISMA', 0, 0); g.restore();
      const tri = (s, y, c, up) => { g.fillStyle = c; g.beginPath(); g.moveTo(p.X(s - 0.42), p.Y(up ? y : y + 0.72)); g.lineTo(p.X(s + 0.42), p.Y(up ? y : y + 0.72)); g.lineTo(p.X(s), p.Y(up ? y + 0.72 : y)); g.fill(); };
      tri(1.08, 9.7, '#ffc20e', true); tri(1.92, 9.7, '#e2231a', true); tri(1.5, 9.7, '#0070b8', false);
    }
    { const p = P(RG.hm); p.r(0, 0, 16, 2.6, '#f2f2f0'); p.text('H&M', 12, 1.3, 2.0, '#d6001c', 'italic 900'); }
    {
      const p = P(RG.ring), W = RG.ring.w;
      p.r(0, 0, W, 1.8, '#22262a'); p.r(0, 1.62, W, 1.8, '#3a4046'); p.r(0, 0, W, 0.16, '#3a4046');
      for (const s of [W / 4, W * 3 / 4]) { p.text('Rocca al Mare', s + 0.7, 0.88, 1.05, WHITE, '600'); p.text('✲', s - 4.3, 0.88, 1.0, WHITE, '700'); }
    }
    {
      const p = P(RG.column); p.r(0, 0, 2.2, 16, '#2a2e33');
      const pan = (y0, y1, bg, t, col, size, font = '800') => { p.r(0.12, y0, 2.08, y1, bg); if (t) p.text(t, 1.1, (y0 + y1) / 2, size, col, font); };
      pan(14.6, 15.6, '#1d4fa0', 'euronics', WHITE, 0.42, 'italic 800'); pan(13.5, 14.4, '#d7262f', 'APOLLO', WHITE, 0.4);
      pan(12.4, 13.3, '#f2f2f0', 'H&M', '#d6001c', 0.6, 'italic 900'); pan(11.3, 12.2, '#f2f2f0', 'lindex', '#222', 0.42);
      p.grad(0.12, 5.4, 2.08, 11.0, [[0, '#2f7fd8'], [0.4, '#d84f9b'], [0.75, '#f2b632'], [1, '#2a9d6a']]);
      p.r(0.12, 6.4, 2.08, 9.6, 'rgba(255,255,255,0.18)');
      pan(3.9, 4.9, '#2a2e33', 'Rocca al Mare', WHITE, 0.3, '600'); pan(2.9, 3.8, '#2a2e33', 'E–L 10–21', WHITE, 0.3, '600'); pan(1.6, 2.7, '#0070b8', 'PRISMA', WHITE, 0.36, '900');
    }
  });
  // ---- the Audi tower's glass: sky in the upper panes, mullions, the floors
  steps.push(() => {
    const p = P(RG.glassA), W = RG.glassA.w;
    p.grad(0, 0, W, 20, [[0, '#a8c7e0'], [0.35, '#5f8fbb'], [0.7, '#2f5683'], [1, '#1a2c45']]);
    let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    for (let i = 0; i < 26; i++) { const s = rnd() * W, y = 6 + rnd() * 13, w = 2 + rnd() * 6; p.r(s, y, s + w, y + 0.8 + rnd() * 2, `rgba(225,238,250,${0.1 + rnd() * 0.25})`); }
    for (let i = 0; i < 18; i++) { const s = Math.floor(rnd() * W / 1.5) * 1.5, y = Math.floor(rnd() * 5) * 3.4; p.r(s, y, s + 1.5, y + 3.4, `rgba(12,20,32,${0.15 + rnd() * 0.25})`); }
    for (let s = 0; s <= W; s += 1.5) p.r(s - 0.04, 0, s + 0.04, 20, 'rgba(18,26,36,0.55)');
    for (let y = 0; y <= 20; y += 3.4) p.r(0, y - 0.12, W, y + 0.12, 'rgba(18,26,36,0.7)');
  });
  // ---- the ice hall's east wall
  steps.push(() => {
    const p = P(RG.jaa), W = RG.jaa.w, H = RG.jaa.h;
    p.r(0, 0, W, H, '#8b9095');
    for (let s = 0.12; s < W; s += 0.25) p.r(s, 0, s + 0.05, H, 'rgba(0,0,0,0.07)');
    p.r(0, H - 0.8, W, H, '#62676c'); p.r(0, 0, W, 0.5, '#6d7176');
    for (let s = 2; s < 19; s += 2.2) { p.r(s, 5.4, s + 1.5, 7.2, '#c4302b'); p.r(s + 0.12, 5.52, s + 1.38, 7.08, '#2d3339'); }
    g.strokeStyle = '#c4302b'; g.lineWidth = 0.22 * PPM * k; g.beginPath(); g.moveTo(p.X(11), p.Y(0.3)); g.lineTo(p.X(17.5), p.Y(5.3)); g.lineTo(p.X(19.5), p.Y(5.3)); g.stroke();
    p.r(20, 0, 22.4, 2.5, '#4c5157');
    p.text('JÄÄHALL', 44, 5.6, 6.6, '#f4f4f2', '900', 5.3);
  });
  // ---- MyFitness's front
  steps.push(() => {
    const p = P(RG.fit), W = RG.fit.w;
    p.r(0, 0, W, 9.5, '#2f63b5'); p.r(0, 7.6, W, 8.0, '#e8edf3'); p.r(0, 8.0, W, 9.5, '#3d70bf');
    for (let y = 0.4; y < 7.6; y += 0.6) p.r(0, y, W, y + 0.04, 'rgba(0,0,0,0.08)');
    p.r(3.5, 3.3, 13.5, 6.7, '#d22a43'); p.text('myfitness', 8.5, 5.0, 1.55, WHITE, 'italic 800');
    glass(p, 15, 0.1, 27, 3.0, { bay: 2, sky: false, frame: '#d6dbe0' });
  });
  // ---- the Rimi block's east end
  steps.push(() => {
    const p = P(RG.rimi), W = RG.rimi.w;
    p.r(0, 0, W, 11, '#2e3f94'); p.r(0, 6.2, W, 8.6, '#d42a2e');
    p.r(0, 8.6, W, 10.4, '#f1efe9');
    let seed = 3; const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    for (let s = 0; s < W; s += 0.9) { const c = rnd(); p.disc(s + rnd() * 0.6, 8.9 + rnd() * 1.3, 0.35 + rnd() * 0.3, c < 0.4 ? '#c8323a' : c < 0.7 ? '#5f6066' : '#a8a9ad'); }
    p.r(0, 10.4, W, 11, '#23306e');
    for (let y = 0.7; y < 5.6; y += 0.36) p.r(22, y, 68, y + 0.16, '#26387f');
    p.r(0, 0, W, 0.6, '#3a3f48');
    p.r(0, 3.8, 7, 10.6, '#d42a2e'); p.text('Rimi', 3.4, 8.9, 1.9, WHITE, 'italic 900'); p.text('8-22', 5.7, 7.2, 0.75, WHITE, 'italic 800'); p.text('HYPER', 2.4, 6.9, 0.5, WHITE, '800');
    p.r(9, 6.1, 15, 8.8, '#2e3f94'); p.text('JYSK', 12.2, 7.45, 1.35, WHITE, '900');
    p.text('MASKU', 19.4, 7.4, 1.25, WHITE, '900');
    p.r(23, 6.6, 26, 8.2, '#d8e0b4'); p.text('Dege', 24.5, 7.4, 0.5, '#3c7a3c', '700');
    p.r(37, 8.4, 44, 10.6, '#1d4fa0'); p.text('my sushi', 40.5, 9.5, 0.85, WHITE, '700');
    p.r(47.5, 8.2, 51.5, 10.8, '#b51d24'); p.text('OLYMPIC', 49.5, 9.3, 0.7, '#f2c14e', '900'); p.text('CASINO', 49.5, 10.3, 0.32, '#f2c14e', '800');
    p.text('JYSK', 38.5, 3.1, 2.3, WHITE, '900');
    p.r(15, 0.6, 17, 3.0, '#c9cbcf'); p.r(29.5, 0.6, 35, 2.4, '#e6e7e9');
  });
  // ---- Circle K's shop, seen from the north
  steps.push(() => {
    const p = P(RG.ck), W = RG.ck.w;
    p.r(0, 0, W, 5.3, '#3a3c41');
    for (let s = 0; s < W; s += 1.2) p.r(s, 0, s + 0.03, 4.6, 'rgba(255,255,255,0.08)');
    for (let y = 0.6; y < 4.6; y += 0.6) p.r(0, y, W, y + 0.03, 'rgba(255,255,255,0.08)');
    p.r(0, 4.6, W, 5.3, '#da291c');
    p.r(0.3, 0, 7.2, 4.4, '#da291c'); p.r(0.8, 0, 6.7, 3.7, '#2a2d31');
    for (let y = 0.4; y < 3.7; y += 0.3) p.r(0.8, y, 6.7, y + 0.04, 'rgba(255,255,255,0.12)');
    p.text('AUTOPESU', 3.75, 4.05, 0.42, WHITE, '900');
    glass(p, 9, 0.6, 14, 2.6, { bay: 1.25, sky: false, frame: '#5a5d62' }); p.r(9.3, 0.8, 13.7, 1.3, '#e98c1a');
    p.r(15, 0, 16.6, 2.4, '#5a5d62'); glass(p, 15.15, 0.05, 16.45, 2.3, { bay: 0.65, sky: false, frame: '#5a5d62' });
    p.r(18.5, 2.9, 22.5, 4.3, '#da291c'); p.text('CIRCLE K', 20.5, 3.6, 0.48, WHITE, '900');
    p.r(23, 0.8, 26.5, 3.2, '#f1f1ef'); p.text('LPG', 24.75, 2.6, 0.5, '#da291c', '900');
  });
  // ---- euronics's white east wall on Mõisa
  steps.push(() => {
    const p = P(RG.euro), W = RG.euro.w;
    p.r(0, 0, W, 14, '#eceeee'); p.r(54, 0, W, 14, '#c9cdd0');
    for (let s = 0; s < W; s += 3) p.r(s, 0, s + 0.03, 14, 'rgba(0,0,0,0.05)');
    p.r(0, 13.3, W, 14, '#b9bdc0'); p.r(0, 0, W, 0.4, '#8e9296');
    for (let s = 6; s < 52; s += 7.5) p.r(s, 7.3, s + 4.2, 8.3, '#3a4148');
    glass(p, 1, 0.4, 30, 3.6, { bay: 2.2, ys: [2.8], sky: false, frame: '#5d6369' });
    p.r(0, 3.6, 54, 4.1, '#c6c9cc');
    p.text('euronics', 22, 10.6, 3.0, '#1b4fa0', 'italic 800');
    p.text('×', 12.6, 10.9, 2.6, '#f39200', '900');
    glass(p, 58, 0.4, 66, 3.2, { bay: 2, sky: false, frame: '#5d6369' });
  });
  // ---- the green box over Rocca al Mare's east door
  steps.push(() => {
    const p = P(RG.green), W = RG.green.w;
    p.grad(0, 0, W, 10, [[0, '#5fc04c'], [1, '#43a238']]);
    g.strokeStyle = WHITE; g.lineCap = 'round'; g.lineWidth = 0.75 * PPM * k;
    g.beginPath(); g.moveTo(p.X(13.6), p.Y(9.2)); g.bezierCurveTo(p.X(10.4), p.Y(8.2), p.X(10.4), p.Y(5.6), p.X(13.0), p.Y(5.1));
    g.bezierCurveTo(p.X(10.0), p.Y(4.4), p.X(10.2), p.Y(1.4), p.X(13.8), p.Y(0.6)); g.stroke();
    p.r(0.8, 2.6, 8.8, 7.4, '#16191c'); p.grad(1.0, 2.8, 8.6, 7.2, [[0, '#2155a6'], [0.5, '#d12f3c'], [1, '#f2b232']]);
    p.text('-70%', 4.8, 5.0, 1.6, WHITE, '900');
  });
  return steps;
}

// ---------------------------------------------------------------- textured pieces
function texBuilder() {
  const pos = [], uv = [], nor = [], idx = [];
  const U = (m) => (m * PPM) / AW, V = (m) => 1 - (m * PPM) / AH;
  // a wall from plan point P1 to P2, from y0 to y1, painted with region R (m0..m1 across, t0..t1 up from its foot);
  // `inside` is a point inside the building: the side away from it is the front, and m0 goes on its left
  function face(P1, P2, y0, y1, R, m0, m1, inside, t0 = 0, t1 = R.h, ya0 = y0, ya1 = y1) {
    let nx = -(P2[1] - P1[1]), nz = P2[0] - P1[0];
    const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l;
    if ((P1[0] + P2[0]) / 2 * nx + (P1[1] + P2[1]) / 2 * nz - (inside[0] * nx + inside[1] * nz) < 0) { nx = -nx; nz = -nz; }
    const right = [nz, -nx];
    let L = P1, Rr = P2, yl0 = y0, yl1 = y1, yr0 = ya0, yr1 = ya1;
    if (P1[0] * right[0] + P1[1] * right[1] > P2[0] * right[0] + P2[1] * right[1]) { L = P2; Rr = P1; yl0 = ya0; yl1 = ya1; yr0 = y0; yr1 = y1; }
    const o = pos.length / 3;
    pos.push(L[0], yl0, L[1], Rr[0], yr0, Rr[1], Rr[0], yr1, Rr[1], L[0], yl1, L[1]);
    const vb = V(R.y + R.h - t0), vt = V(R.y + R.h - t1);
    uv.push(U(R.x + m0), vb, U(R.x + m1), vb, U(R.x + m1), vt, U(R.x + m0), vt);
    for (let i = 0; i < 4; i++) nor.push(nx, 0, nz);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  // a round tower: centre, radius, y0..y1, region R wrapped twice round it
  function drum(c, r, y0, y1, R, n = 16, t0 = 0, t1 = R.h, wraps = 2) {
    for (let i = 0; i < n; i++) {
      const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2, half = n / wraps;
      const m0 = ((i % half) / half) * R.w, m1 = (((i % half) + 1) / half) * R.w;
      face([c[0] + Math.cos(a1) * r, c[1] + Math.sin(a1) * r], [c[0] + Math.cos(a0) * r, c[1] + Math.sin(a0) * r], y0, y1, R, m0, m1, c, t0, t1);
    }
  }
  function mesh(mat) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setIndex(idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    return m;
  }
  return { face, drum, mesh };
}

// a geometry of triangles given as corner lists (for Parts.add), each turned to face up, down or away from a point
function triGeo(tris, { up = false, down = false, out = null } = {}) {
  const pos = [];
  for (const t of tris) {
    const [a, b, c] = t, ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    let flip = false;
    if (up) flip = ny < 0; else if (down) flip = ny > 0;
    else if (out) flip = nx * ((a[0] + b[0] + c[0]) / 3 - out[0]) + nz * ((a[2] + b[2] + c[2]) / 3 - out[1]) < 0;
    for (const q of flip ? [a, c, b] : [a, b, c]) pos.push(q[0], q[1], q[2]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
// a thin rod between two points
function rod(p, a, b, r, hex) {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length();
  const geo = new THREE.CylinderGeometry(r, r, len, 5, 1, true);
  geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
  p.add(geo, hex, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
  geo.dispose();
}
function hull(pts) {
  const a = pts.slice().sort((p, q) => p[0] - q[0] || p[1] - q[1]);
  const cross = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]);
  const lo = [], up = [];
  for (const p of a) { while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  for (let i = a.length - 1; i >= 0; i--) { const p = a[i]; while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}

// ---------------------------------------------------------------- the place
export function createHaabersti(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // what stops a car at once: the canopy's pillars and the stairs, the flag poles, the pumps, the signs' posts
  const solids = [];
  const sol = (F, s, v, hs, hv) => { const [x, z] = F.at(s, v); solids.push({ x, z, yaw: Math.atan2(-F.U[1], F.U[0]), hx: hs, hz: hv }); };
  for (const s of [-14, -5, 4.5, 13.5]) sol(AF, s, 54.4, 0.6, 0.6);
  sol(AF, -0.3, 49.5, 15.2, 5.6);
  const FLAGS = [[-37, 61.5], [-33.5, 61.5], [21, 62.5], [24.6, 62.5], [28.2, 62.5], [31.8, 62.5], [35.4, 62.5], [39, 62.5]];
  for (const [s, v] of FLAGS) sol(AF, s, v, 0.1, 0.1);
  for (const s of [-6.5, -2, 2.5]) sol(CF, s, 15.6, 0.7, 3.2);
  solids.push({ x: PYLON[0], z: PYLON[1], yaw: Math.atan2(-RL.U[1], RL.U[0]), hx: 1.25, hz: 0.75 }, { x: MPOLE[0], z: MPOLE[1], yaw: 0, hx: 0.35, hz: 0.35 });
  { const [x, z] = RL.at(317.9, 9.05); solids.push({ x, z, yaw: Math.atan2(-RL.U[1], RL.U[0]), hx: 1.5, hz: 1.25 }); }
  world.addSolids(solids);

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const T = texBuilder();
    // ---- the picture
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#8b9095'; g.fillRect(0, 0, cv.width, cv.height);
    for (const step of paintAll(g, k)) { step(); yield; }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';
    jobs.upload(tex);
    yield;

    const A = areaKit(world, group, { shadows, fenceColour: 0x2f7d43 });
    const p = A.p;
    const at = (F, s, v) => F.at(s, v);

    // ================================================================ Unibet Arena
    const GY = Math.min(h(...AF.at(0, 60)), h(...AF.at(-30, 40)), h(...AF.at(30, 40)), h(...AF.at(0, 0)));
    const FOOT = Math.min(GY - 0.6, EAVES - 20), YB = EAVES - 20;
    const IN = AF.at(0, -5);
    // the front: the arc between the two front towers, in 16 pieces
    {
      const n = 16;
      for (let i = 0; i < n; i++) {
        const f0 = -ARC.phi + (2 * ARC.phi * i) / n, f1 = -ARC.phi + (2 * ARC.phi * (i + 1)) / n;
        const a = at(AF, ARC.s + ARC.r * Math.sin(f0), ARC.v + ARC.r * Math.cos(f0)), b = at(AF, ARC.s + ARC.r * Math.sin(f1), ARC.v + ARC.r * Math.cos(f1));
        T.face(a, b, YB, EAVES, RG.front, (RG.front.w * i) / n, (RG.front.w * (i + 1)) / n, IN);
        if (FOOT < YB) p.add(triGeo([[[a[0], FOOT, a[1]], [b[0], FOOT, b[1]], [b[0], YB, b[1]]], [[a[0], FOOT, a[1]], [b[0], YB, b[1]], [a[0], YB, a[1]]]], { out: IN }), 0x6f8399, 0, 0, 0);
      }
    }
    // the side walls between the towers, the block at the back
    for (const s of [WEST, EAST]) {
      const a = at(AF, s, -22.7), b = at(AF, s, 24.1);
      T.face(a, b, FOOT, EAVES, RG.side, 0, RG.side.w, IN);
    }
    {
      const [s0, s1, v0, v1] = BACK, c = at(AF, (s0 + s1) / 2, (v0 + v1) / 2);
      for (const [a, b] of [[[s0, v0], [s0, v1]], [[s1, v0], [s1, v1]], [[s0, v0], [s1, v0]]]) T.face(at(AF, ...a), at(AF, ...b), FOOT, EAVES, RG.side, 0, Math.min(RG.side.w, Math.hypot(b[0] - a[0], b[1] - a[1])), c);
      for (const [s, v] of [[-27.6, -33.8], [27.4, -33.8]]) A.box(AF, s, v, 2.6, 0.6, FOOT, EAVES, 0x6f8db3, 0);
    }
    yield;
    // the four towers, the letters A and B on the front two
    TW.forEach(([s, v], i) => {
      const c = at(AF, s, v);
      T.drum(c, DR, FOOT, EAVES, RG.drum, 20);
      p.add(new THREE.CylinderGeometry(DR + 0.15, DR + 0.15, 0.6, 20), 0x7d8893, c[0], EAVES - 0.2, c[1]);
      if (i < 2) {
        const dir = i === 0 ? -0.62 : 0.62, nx = Math.sin(dir), nv = Math.cos(dir);
        const m = [s + nx * (DR + 0.04), v + nv * (DR + 0.04)], tsn = [nv, -nx];
        T.face(at(AF, m[0] - tsn[0] * 0.9, m[1] - tsn[1] * 0.9), at(AF, m[0] + tsn[0] * 0.9, m[1] + tsn[1] * 0.9), GY + 5.2, GY + 7.0, i === 0 ? RG.letA : RG.letB, 0.1, 1.9, c, 0.1, 1.9);
      }
    });
    yield;
    // the roof: a low dome over the hall's outline and its overhang, a dark edge round it
    {
      const cand = [];
      for (let i = 0; i <= 20; i++) { const f = -ARC.phi - 0.05 + ((2 * ARC.phi + 0.1) * i) / 20; cand.push([ARC.s + (ARC.r + 1.8) * Math.sin(f), ARC.v + (ARC.r + 1.8) * Math.cos(f)]); }
      for (const [s, v] of TW) for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; cand.push([s + Math.cos(a) * (DR + 1.2), v + Math.sin(a) * (DR + 1.2)]); }
      for (const v of [-22.7, 0, 24.1]) cand.push([WEST - 1.8, v], [EAST + 1.8, v]);
      cand.push([BACK[0] - 0.6, BACK[2] - 0.6], [BACK[1] + 0.6, BACK[2] - 0.6]);
      const H = hull(cand), O = [-0.2, -4], rings = [0, 0.35, 0.6, 0.8, 1];
      const yOf = (t) => EAVES + 0.25 + (CROWN - EAVES) * (1 - t * t);
      const P3 = (q, t) => { const [x, z] = at(AF, O[0] + (q[0] - O[0]) * t, O[1] + (q[1] - O[1]) * t); return [x, yOf(t), z]; };
      const tris = [];
      for (let i = 0; i < H.length; i++) {
        const q0 = H[i], q1 = H[(i + 1) % H.length];
        for (let r = 0; r + 1 < rings.length; r++) {
          const a = P3(q0, rings[r]), b = P3(q1, rings[r]), c = P3(q1, rings[r + 1]), d = P3(q0, rings[r + 1]);
          if (r === 0) tris.push([a, c, d]); else tris.push([a, c, d], [a, b, c]);
        }
      }
      p.add(triGeo(tris, { up: true }), 0x4a5058, 0, 0, 0);
      for (let i = 0; i < H.length; i++) {
        const a = at(AF, ...H[i]), b = at(AF, ...H[(i + 1) % H.length]);
        A.bar(a, b, 0.25, EAVES - 0.9, EAVES + 0.35, 0x3a4047, 0);
        // the underside of the overhang
        const ai = at(AF, O[0] + (H[i][0] - O[0]) * 0.93, O[1] + (H[i][1] - O[1]) * 0.93), bi = at(AF, O[0] + (H[(i + 1) % H.length][0] - O[0]) * 0.93, O[1] + (H[(i + 1) % H.length][1] - O[1]) * 0.93);
        p.add(triGeo([[[a[0], EAVES - 0.8, a[1]], [b[0], EAVES - 0.8, b[1]], [bi[0], EAVES - 0.8, bi[1]]], [[a[0], EAVES - 0.8, a[1]], [bi[0], EAVES - 0.8, bi[1]], [ai[0], EAVES - 0.8, ai[1]]]], { down: true }), 0x8e98a2, 0, 0, 0);
      }
      // the boxes on the roof
      for (const [s, v] of [[-18, -20], [-14, -20], [10, 18], [20, -40], [-6, -46]]) A.box(AF, s, v, 3, 2.2, 0, 1.6, 0xc9ccd0, yOf(Math.min(1, Math.hypot(s - O[0], v - O[1]) / 44)) - 0.2);
    }
    yield;
    // the canopy over the stairs: a slab on four pillars, rods up to the front, the stairs and their green rails
    {
      const [s0, s1, v0, v1, y0, y1] = CAN, sm = (s0 + s1) / 2, vm = (v0 + v1) / 2;
      A.box(AF, sm, vm, s1 - s0, v1 - v0, y0 + 0.35, y1, 0x3d4f66, 0);
      A.box(AF, sm, vm, s1 - s0 - 0.4, v1 - v0 - 0.4, y0, y0 + 0.35, 0xb9c3cc, 0);
      for (const s of [-14, -5, 4.5, 13.5]) A.box(AF, s, 54.4, 1.2, 1.2, GY - 0.3, y0, 0xb7b9b6, 0);
      for (let s = s0 + 1; s <= s1 - 0.9; s += (s1 - s0 - 2) / 7) {
        const a = at(AF, s, v1 - 0.3), vf = ARC.v + Math.sqrt(ARC.r * ARC.r - (s - ARC.s) ** 2), b = at(AF, s, vf - 0.2);
        rod(p, [a[0], y1, a[1]], [b[0], YB + 13.0, b[1]], 0.07, 0xd0d4d8);
      }
      const n = 7, top = GY + 1.2;
      for (let i = 0; i < n; i++) { const v = 54.8 - i * 0.42; A.box(AF, sm, v, 29.5, 0.42, GY - 0.4, GY + (i + 1) * (1.2 / n), i & 1 ? 0xb1b3b0 : 0xbdbfbc, 0); }
      A.box(AF, sm, (51.9 + 43) / 2 - 0.1, 29.5, 51.9 - 43, GY - 0.4, top, 0xb4b6b3, 0);
      for (const s of [-12, -6, 0, 6, 12]) {
        const a = at(AF, s, 55.4), b = at(AF, s, 51.6);
        rod(p, [a[0], GY + 0.95, a[1]], [b[0], top + 0.95, b[1]], 0.035, 0x2f7d43);
        for (const q of [a, b]) rod(p, [q[0], q === a ? GY : top, q[1]], [q[0], (q === a ? GY : top) + 0.95, q[1]], 0.03, 0x2f7d43);
      }
    }
    yield;
    // the flag poles, the dark green flags
    for (const [s, v] of FLAGS) {
      const [x, z] = at(AF, s, v), y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.06, 0.09, 13, 7), 0xe9ebec, x, y + 6.5, z);
      const f = at(AF, s + 0.8, v); p.box(1.6, 2.4, 0.03, 0x173f2c, f[0], y + 11.3, f[1], Math.atan2(-AF.U[1], AF.U[0]));
    }
    yield;

    // ================================================================ beside it: the painted walls
    {
      // MyFitness, the Rimi block, euronics
      const flat = (A0, B0, top, R, inside, steps = 3) => {
        const dd = [B0[0] - A0[0], B0[1] - A0[1]], ll = Math.hypot(dd[0], dd[1]);
        let nx = -dd[1] / ll, nz = dd[0] / ll;
        const mx = (A0[0] + B0[0]) / 2, mz = (A0[1] + B0[1]) / 2;
        if ((mx - inside[0]) * nx + (mz - inside[1]) * nz < 0) { nx = -nx; nz = -nz; }
        const ybase = top - R.h;
        // which end is on the left seen from outside: m runs from there
        const right = [nz, -nx], aLeft = A0[0] * right[0] + A0[1] * right[1] < B0[0] * right[0] + B0[1] * right[1];
        const Lp = aLeft ? A0 : B0, dl = aLeft ? dd : [-dd[0], -dd[1]];
        for (let i = 0; i < steps; i++) {
          const t0 = i / steps, t1 = (i + 1) / steps;
          const q0 = [Lp[0] + dl[0] * t0 + nx * 0.08, Lp[1] + dl[1] * t0 + nz * 0.08], q1 = [Lp[0] + dl[0] * t1 + nx * 0.08, Lp[1] + dl[1] * t1 + nz * 0.08];
          const y0 = Math.max(ybase, Math.min(h(...q0), h(...q1)) - 0.3);
          T.face(q0, q1, y0, top, R, Math.min(R.w, ll) * t0, Math.min(R.w, ll) * t1, inside, y0 - ybase, R.h);
        }
      };
      flat([-11375.6, 4216.2], [-11398.1, 4284.3], 21.15, RG.jaa, [-11422, 4240], 5);
      flat([-11373.8, 4204.4], [-11346, 4193.6], 17.9, RG.fit, [-11385, 4160], 2);
      flat([-11392.4, 4420.4], [-11368.8, 4354.4], 19.1, RG.rimi, [-11455, 4370], 4);
      flat([-10849.3, 4138.3], [-10851.4, 4059.1], 18.6, RG.euro, [-10900, 4100], 5);
      // the P signs on the car park over euronics
      for (const z of [4062, 4066]) { const y = 22.6; T.face([-10851.0, z - 1.25], [-10851.0, z + 1.25], y, y + 2.5, RG.pp, 0, 2.5, [-10870, z]); p.box(0.2, 2.6, 2.6, 0x1f5fb4, -10851.15, y + 1.25, z); }
    }
    yield;

    // ================================================================ Circle K
    {
      const G = h(...CF.at(0, 0)), top = G + 5.25, IN2 = CF.at(0, 0);
      A.box(CF, 0, 0, 27.8, 12.4, -0.4, 5.25, 0x3a3c41, G);
      A.box(CF, 0, 0, 28.1, 12.7, 4.6, 5.3, 0xda291c, G);
      A.box(CF, 0, 0, 27.4, 12.0, 5.3, 5.5, 0x55585c, G);
      T.face(CF.at(13.95, -6.32), CF.at(-13.95, -6.32), G - 0.3, top, RG.ck, 0, RG.ck.w, IN2, 0, RG.ck.h);
      // the canopy over the pumps
      const cs = -2, cv = 15.6, ch = 16.09;
      A.box(CF, cs, cv, 15.1, 17.4, ch, ch + 0.25, 0xf4f4f2, 0);
      A.box(CF, cs, cv, 15.3, 17.6, ch + 0.25, ch + 1.15, 0xf4f4f2, 0);
      const c0 = CF.at(cs, cv);
      for (const [sa, va, sb, vb, w] of [[cs - 7.66, cv - 8.81, cs + 7.66, cv - 8.81, 15.3], [cs + 7.66, cv + 8.81, cs - 7.66, cv + 8.81, 15.3], [cs - 7.66, cv + 8.81, cs - 7.66, cv - 8.81, 17.4], [cs + 7.66, cv - 8.81, cs + 7.66, cv + 8.81, 17.4]]) {
        const w0 = (RG.ckband.w - Math.min(w, RG.ckband.w)) / 2;
        T.face(CF.at(sa, va), CF.at(sb, vb), ch + 0.25, ch + 1.16, RG.ckband, w0, w0 + Math.min(w, RG.ckband.w), c0, 0, 1);
      }
      for (const s of [-6.5, -2, 2.5]) {
        A.box(CF, s, cv, 1.3, 6.6, -0.2, 0.18, 0xb9bbbd, h(...CF.at(s, cv)));
        for (const v of [cv - 1.8, cv + 1.8]) { const gy = h(...CF.at(s, v)); A.box(CF, s, v, 0.6, 1.0, 0.18, 2.0, 0x8e9196, gy); A.box(CF, s, v, 0.62, 1.02, 2.0, 2.3, 0xda291c, gy); }
        A.box(CF, s, cv, 0.35, 0.35, 0.18, ch - h(...CF.at(s, cv)), 0xd9dbdd, h(...CF.at(s, cv)));
      }
      // the AUTOGAAS tank on its saddles and the small LPG roof
      const [tx, tz] = CF.at(-10.5, -14.8), ty = h(tx, tz);
      p.add(new THREE.CylinderGeometry(1.15, 1.15, 9, 14).rotateZ(Math.PI / 2), 0xf1f1ef, tx, ty + 1.75, tz, Math.atan2(-CF.U[1], CF.U[0]));
      for (const e of [-1, 1]) { const q = CF.at(-10.5 + e * 4.52, -14.8); p.add(new THREE.SphereGeometry(1.15, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2).rotateZ(-e * Math.PI / 2), 0xf1f1ef, q[0], ty + 1.75, q[1], Math.atan2(-CF.U[1], CF.U[0])); }
      A.box(CF, -10.5, -13.62, 7.2, 0.1, 1.45, 2.05, 0xda291c, ty);
      for (const e of [-3, 3]) A.box(CF, -10.5 + e, -14.8, 0.5, 1.6, 0, 0.9, 0x9a9c9f, ty);
      const lg = h(...CF.at(-12.5, -9.5));
      A.box(CF, -12.5, -9.5, 3.2, 3.2, 3.3, 3.6, 0xf1f1ef, lg); A.box(CF, -12.5, -9.5, 3.3, 3.3, 3.6, 4.1, 0xda291c, lg);
      for (const [ds, dv] of [[-1.4, -1.4], [1.4, -1.4], [-1.4, 1.4], [1.4, 1.4]]) A.box(CF, -12.5 + ds, -9.5 + dv, 0.14, 0.14, 0, 3.3, 0xd9dbdd, lg);
      A.box(CF, -12.5, -9.5, 0.6, 0.9, 0, 1.8, 0x8e9196, lg);
      // the flags by the road
      [[-11318, 4446, 0xf39200], [-11318, 4450.5, 0xda291c], [-11318, 4455, 0xf39200]].forEach(([x, z, c]) => {
        const y = h(x, z);
        p.add(new THREE.CylinderGeometry(0.05, 0.07, 8, 6), 0xe9ebec, x, y + 4, z);
        p.box(0.03, 2.2, 1.0, c, x, y + 6.5, z + 0.55);
      });
    }
    yield;

    // ================================================================ Rocca al Mare's east end
    {
      const G = h(...RL.at(290.5, 13));
      A.box(RL, 290.5, 10.2, 17.6, 2.4, -0.4, 10, 0x4fae3c, G);
      T.face(RL.at(281.7, 11.42), RL.at(299.3, 11.42), G - 0.2, G + 10, RG.green, 0, RG.green.w, RL.at(290.5, 5), 0, RG.green.h);
      const G2 = h(...RL.at(308, 12));
      A.box(RL, 308.5, 8.15, 15.4, 0.7, 9.9 - G2, 12.6 - G2, 0xf2f2f0, G2);
      T.face(RL.at(300.8, 8.52), RL.at(316.2, 8.52), 9.9, 12.6, RG.hm, 0, RG.hm.w, RL.at(308, 2), 0, 2.6);
      const G3 = h(...RL.at(317.9, 11));
      A.box(RL, 317.9, 9.05, 3, 2.5, -0.4, 11, 0x15171a, G3);
      T.face(RL.at(316.4, 10.32), RL.at(319.4, 10.32), G3, G3 + 11, RG.prisma, 0, 3, RL.at(317.9, 9), 0, 11);
    }
    yield;
    // ---- the round Rocca al Mare pylon on the lawn
    {
      const [x, z] = PYLON, y = h(x, z), PF = frame(PYLON, RL.U);
      A.box(PF, 0, 0, 2.4, 1.4, -0.3, 16.6, 0x2a2e33, y);
      for (const v of [-0.71, 0.71]) T.face(PF.at(-1.2, v), PF.at(1.2, v), y + 0.4, y + 16.4, RG.column, 0, RG.column.w, PYLON, 0, RG.column.h);
      T.drum(PYLON, 3.6, y + 16.6, y + 18.4, RG.ring, 24, 0, 1.8, 1);
      p.add(new THREE.CylinderGeometry(3.62, 3.62, 0.12, 24), 0x3a4046, x, y + 18.45, z);
      p.add(new THREE.CylinderGeometry(3.55, 3.55, 0.12, 24), 0x3a4046, x, y + 16.55, z);
    }
    yield;
    // ---- McDonald's: brick walls, dark windows, the hip roof, its signs and the thujas; the tall M by the road
    {
      const G = Math.min(h(...MF.at(-15, -8)), h(...MF.at(15, -8)), h(...MF.at(0, 8))), L = 31.3, W = 16.7, WH = 3.5;
      A.box(MF, 0, 0, L, W, -0.4, WH, 0x8a3d2c, G);
      A.box(MF, 0, 0, L + 0.3, W + 0.3, WH, WH + 0.45, 0x4a3226, G);
      for (const [s0, s1] of [[-13, -9.2], [-8.4, -5.2], [-3.2, 1.4], [3.0, 6.2], [10.5, 13.5]]) A.box(MF, (s0 + s1) / 2, -W / 2 - 0.03, s1 - s0, 0.08, 0.5, 2.9, 0x262b30, G);
      A.box(MF, -4.2, -W / 2 - 0.05, 1.8, 0.1, 0, 2.6, 0x1e2226, G);
      for (const [s0, s1] of [[-12, -4], [4, 12]]) A.box(MF, (s0 + s1) / 2, W / 2 + 0.03, s1 - s0, 0.08, 0.6, 2.7, 0x262b30, G);
      for (const v of [-4, 3]) A.box(MF, -L / 2 - 0.03, v, 0.08, 3.4, 0.6, 2.7, 0x262b30, G);
      // the hip roof
      const e = WH + 0.45, rt = WH + 3.0, hx = L / 2 + 1.3, hz = W / 2 + 1.3, rx = L / 2 - W / 2;
      const Q = (s, v, y) => { const [x, z] = MF.at(s, v); return [x, G + y, z]; };
      const c1 = Q(-hx, -hz, e), c2 = Q(hx, -hz, e), c3 = Q(hx, hz, e), c4 = Q(-hx, hz, e), r1 = Q(-rx, 0, rt), r2 = Q(rx, 0, rt);
      p.add(triGeo([[c1, r2, c2], [c1, r1, r2], [c3, r1, c4], [c3, r2, r1], [c2, r2, c3], [c4, r1, c1]], { up: true }), 0x3d332d, 0, 0, 0);
      // the signs: the white box with the M on the roof's west corner, McDonald's over the front, the board on top
      const sv = -W / 2 + 0.4;
      A.box(MF, -11.5, sv + 0.3, 3.0, 0.5, e, e + 2.2, 0xf4f4f2, G);
      T.face(MF.at(-13.0, sv + 0.04), MF.at(-10.0, sv + 0.04), G + e + 0.1, G + e + 2.1, RG.mw, 0, RG.mw.w, MF.at(-11.5, 3), 0, 2);
      T.face(MF.at(-3.0, -W / 2 - 1.05), MF.at(9.0, -W / 2 - 1.05), G + e + 0.05, G + e + 2.3, RG.mcd, 2, 14, MF.at(3, 0), 0.5, 2.6);
      A.box(MF, -1, -2, 8.0, 0.25, rt + 0.1, rt + 1.5, 0x2b3f9e, G);
      A.box(MF, -1, -2, 8.0, 0.27, rt + 0.6, rt + 1.0, 0xf2c230, G);
      for (const s of [-4, 2]) A.box(MF, s, -1.8, 0.15, 0.15, rt - 1.0, rt + 0.1, 0x4a4d52, G);
      // the thujas along the front, the drive-through's lane kerb
      for (let i = 0; i < 9; i++) { const s = i < 6 ? 1.5 + i * 1.5 : 11.5 + (i - 6) * 1.5, [x, z] = MF.at(s, -W / 2 - 1.6), hh = 3.2 + (i % 3) * 0.3; p.add(new THREE.ConeGeometry(0.55, hh, 7), 0x2e5a37, x, h(x, z) + hh / 2, z); }
      // the tall M
      const [mx, mz] = MPOLE, my = h(mx, mz);
      p.box(0.7, 17.5, 0.7, 0x6b3b2a, mx, my + 8.75, mz, Math.atan2(-MF.U[1], MF.U[0]));
      const MP = frame(MPOLE, MF.U);
      A.box(MP, 0, 0, 3.4, 0.7, 17.5, 20.7, 0xf4f4f2, my);
      for (const v of [-0.36, 0.36]) T.face(MP.at(-1.6, v), MP.at(1.6, v), my + 17.65, my + 20.55, RG.mw, 0, RG.mw.w, MPOLE, 0, 2);
      A.box(MP, 0, 0, 3.0, 0.5, 16.2, 17.4, 0xc8102e, my);
    }
    yield;

    // ================================================================ the Audi tower
    {
      const cx = AUDI.reduce((a, q) => a + q[0], 0) / AUDI.length, cz = AUDI.reduce((a, q) => a + q[1], 0) / AUDI.length, C = [cx, cz];
      const G = Math.min(...AUDI.filter((_, i) => i % 4 === 0).map((q) => h(q[0], q[1]))) - 0.3;
      const turn = (q, a, sc) => { const dx = q[0] - cx, dz = q[1] - cz, c = Math.cos(a), s = Math.sin(a); return [cx + (dx * c - dz * s) * sc, cz + (dx * s + dz * c) * sc]; };
      const dmax = Math.max(...AUDI.map((q) => Math.hypot(q[0] - cx, q[1] - cz)));
      const topOf = (q) => 64.6 + 4.4 * (Math.hypot(q[0] - cx, q[1] - cz) / dmax) ** 2;
      const BLOCKS = [[G, 23.5, 0], [26.5, 44.5, 0.03], [47.5, null, -0.02]];
      const GAPS = [[23.5, 26.5, 0.015], [44.5, 47.5, 0.005]];
      for (const [y0, y1, a] of BLOCKS) {
        const ring = AUDI.map((q) => turn(q, a, 1));
        let m = 0;
        for (let i = 0; i < ring.length; i++) {
          const q0 = ring[i], q1 = ring[(i + 1) % ring.length], len = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]);
          const top0 = y1 ?? topOf(AUDI[i]), top1 = y1 ?? topOf(AUDI[(i + 1) % ring.length]);
          const mm = m % 28;
          T.face(q0, q1, y0, top0, RG.glassA, mm, mm + len, C, 0, Math.min(20, top0 - y0), y0, top1);
          m += len;
        }
        yield;
      }
      for (const [y0, y1, a] of GAPS) {
        const ring = AUDI.map((q) => turn(q, a, 0.92));
        const tris = [];
        for (let i = 0; i < ring.length; i++) {
          const q0 = ring[i], q1 = ring[(i + 1) % ring.length];
          tris.push([[q0[0], y0, q0[1]], [q1[0], y1, q1[1]], [q1[0], y0, q1[1]]], [[q0[0], y0, q0[1]], [q0[0], y1, q0[1]], [q1[0], y1, q1[1]]]);
        }
        p.add(triGeo(tris, { out: C }), 0x1d2228, 0, 0, 0);
        for (let i = 0; i < AUDI.length; i += 3) { const q = turn(AUDI[i], a, 0.97); p.box(0.6, y1 - y0, 0.6, 0x8d9399, q[0], (y0 + y1) / 2, q[1]); }
        // the slabs at the gap's top and foot
        for (const y of [y0, y1]) {
          const ring2 = AUDI.map((q) => turn(q, a, 1.0)), t2 = [];
          for (let i = 0; i < ring2.length; i++) { const q0 = ring2[i], q1 = ring2[(i + 1) % ring2.length]; t2.push([[cx, y, cz], [q1[0], y, q1[1]], [q0[0], y, q0[1]]]); }
          p.add(triGeo(t2, y === y0 ? { up: true } : { down: true }), 0x2a2f35, 0, y === y0 ? 0.05 : -0.05, 0);
        }
      }
      // the roof, following the curved top
      {
        const ring = AUDI.map((q) => turn(q, -0.02, 1)), t2 = [];
        for (let i = 0; i < ring.length; i++) { const q0 = ring[i], q1 = ring[(i + 1) % ring.length]; t2.push([[cx, 64.4, cz], [q1[0], topOf(AUDI[(i + 1) % ring.length]) - 0.05, q1[1]], [q0[0], topOf(AUDI[i]) - 0.05, q0[1]]]); }
        p.add(triGeo(t2, { up: true }), 0x2a2e33, 0, 0, 0);
      }
      // the rings near the top of the west wall
      {
        const a = turn(AUDI[23], -0.02, 1), b = turn(AUDI[17], -0.02, 1), t = 0.5, w = 9 / Math.hypot(b[0] - a[0], b[1] - a[1]);
        const m0 = [a[0] + (b[0] - a[0]) * (t - w / 2), a[1] + (b[1] - a[1]) * (t - w / 2)], m1 = [a[0] + (b[0] - a[0]) * (t + w / 2), a[1] + (b[1] - a[1]) * (t + w / 2)];
        const nx = -(b[1] - a[1]), nz = b[0] - a[0], l = Math.hypot(nx, nz), sgn = ((m0[0] - cx) * nx + (m0[1] - cz) * nz) > 0 ? 1 : -1, o = [sgn * nx / l * 0.35, sgn * nz / l * 0.35];
        T.face([m0[0] + o[0], m0[1] + o[1]], [m1[0] + o[0], m1[1] + o[1]], 59.5, 62.5, RG.rings, 0, 9, C, 0, 3);
      }
    }
    yield;

    group.add(T.mesh(mat));
    yield 'frame';
    yield* A.K.finishSteps();
    done = true;
  }

  // built as soon as the map squares are in: the arena and the tower are seen from far away
  const READY = [AF.at(0, 0), CF.at(0, 0), MF.at(0, 0), [-10773, 4127], RL.at(300, 10)];
  let built = false, done = false;
  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x + 11050, car.z - 4250) > 1600) return;
      if (!READY.every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'haabersti');
    },
  };
}
