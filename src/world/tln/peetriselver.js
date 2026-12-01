// Peetri Selver (Veesaare tee 2) by Tartu maantee, its car park and the Neste Express station beside it (Martin, 1 Dec
// 2026, the Peetri Selver area from a map outline and Street View shots of October 2025 from Tartu mnt; batch 1 of the
// area: the store's side of the road). Tallinn only.
//
// Measured on the Land Board's 10 cm air photo (never pasted), OpenStreetMap's outline and the oblique air photo of April
// 2023 (the whole front in one picture). The store is square to one frame F: s along its front to the car park and Tartu
// mnt (from its north corner towards the south east), v across it (into the store, towards the south west).
//   - the front, from the south east: the yellow end (the Hesburger pylon in front of it), Armudu's dark grey bay with its
//     gold letters, a red block rising over the roof, the dark grey bay with the white strip of Apteek, smart and Lilled,
//     the long yellow face with the big red SELVER and 8-23, the second red block, a dark grey bay to the corner; under it
//     all the pale panels, shop windows and doors and the brown red canopy over the walk;
//   - the north west end (seen from the Circle K side): dark grey with yellow upright panels; the white box with the two
//     shopping basket signs on its frame over the north corner;
//   - the taller back wing with its roof units, the low block behind it, the back and the south east end in plain grey;
//   - the HESBURGER / omniva / Peetri Pizza pylon at the south east end, two red Selver booths in the car park's outer
//     row, rows of parked cars in front;
//   - the Neste Express station: the canopy (lime fascia with a blue lip, white under), two pump islands, the pay
//     terminal, the blue price pylon with the lime head on the lawn by Veesaare tee.
// Built in steps through the work queue when the car comes within 450 m; the map's own blocks of the store and the
// canopy are hidden (peetriSelverWalls); the store's footprint still stops cars.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours } from '../streetkit.js';
import { rowAtlas, rowStrips, lid, canvasTex, inRing } from './culture.js';
import { keepColour } from '../pastel.js';

const F = frame([-1922.5, 6740.2], [53.2, 80.5]);
const at = F.at;
const CENTRE = at(60, 0);
const KEY = '-2_11', X0 = -2080, Z0 = 6240;                     // the map square of the store's model
const LEN = 96.5;                                               // the front, north corner to east corner

// ---------------------------------------------------------------- the store's parts: outline in F, wall height
const PARTS = {
  main: { o: [[0, 0], [LEN, 0], [LEN, 48.6], [0, 48.6]], h: 8.3, roof: 0x8e9297 },
  back: { o: [[0, 48.6], [60, 48.6], [60, 66], [0, 66]], h: 10.6, roof: 0x85898e },
  low: { o: [[0, 66], [10.5, 66], [10.5, 77.2], [0, 77.2]], h: 5.1, roof: 0x8e9297 },
  redA: { o: [[12.5, -0.2], [21.5, -0.2], [21.5, 4], [12.5, 4]], h: 9.3, roof: 0x94121a },
  redB: { o: [[74, -0.2], [78, -0.2], [78, 4], [74, 4]], h: 9.3, roof: 0x94121a },
};
const SIDE = (n) => (n[1] < -0.7 ? 'N' : n[1] > 0.7 ? 'S' : n[0] < -0.7 ? 'W' : 'E');   // by its outward way, in F
const LOOK = {
  main: { N: 'FRONT', W: 'NWS', E: 'DARK', S: 'GREY' },
  back: { N: 'GREY', W: 'NWS', E: 'GREY', S: 'GREY' },
  low: { N: null, W: 'LOW', E: 'LOW', S: 'LOW' },
  redA: { N: 'RED', W: 'RED', E: 'RED', S: 'RED' },
  redB: { N: 'RED', W: 'RED', E: 'RED', S: 'RED' },
};
const LOGO = [1.8, 1.8];                                        // the basket sign's frame on the roof (F)
const HPYL = frame(at(99.6, -5.5), F.U);               // the Hesburger / omniva / Peetri Pizza pylon
const BOOTHS = [[23.5, -41.5], [73.5, -41.5]];                  // the red Selver booths (F)
// the Neste canopy (OpenStreetMap's outline), its frame along the long side; the price pylon on the lawn
const NE = [[-1859.0, 6853.3], [-1871.4, 6861.4], [-1866.6, 6868.9], [-1854.1, 6860.8]];
const NF = frame(NE[0], [NE[1][0] - NE[0][0], NE[1][1] - NE[0][1]]);
const NL = Math.hypot(NE[1][0] - NE[0][0], NE[1][1] - NE[0][1]), NW = -NF.sv(...NE[3])[1];
const NPYL = frame([-1845, 6876], F.U);
const COL = { yellow: '#e6c53e', red: '#c2101b', dark: '#474c54', pale: '#d3d6d8', glassHi: '#9fb4c0', glassLo: '#26313a', canopy: '#7d3b34' };
keepColour('#c2101b', '#cc0a18', 0x94121a, 0x9e141c);                // (the brand reds stay red: src/world/pastel.js)

export function peetriSelverWalls(walls) {
  // hidden: built here instead (the store, both of its colour entries; the Neste canopy)
  for (const [x, z] of [[-1941.2, 6819.0], [-1939.2, 6815.8]]) setHouseColours(walls, KEY, X0, Z0, [{ base: 3740, x, z, wall: 0xd3d6d8, roof: 0x8e9297, reach: 80, hide: true }]);
  for (const sh of [false, true]) setHouseColours(walls, KEY, X0, Z0, [{ base: 4389, x: -1862.7, z: 6861.1, wall: 0xeeeeee, roof: 0xeeeeee, reach: 14, hide: true, ...(sh ? { shelter: true } : {}) }]);
}

// ---------------------------------------------------------------- parked cars in front: rows of bays across the front
function cars() {
  if (!TALLINN) return [];
  const out = [], ids = ['passat', 'rav4', 'mazda6', 'modely', 'merce', 'rav4', 'passat', 'mercglc', 'accord', 'model3', 'bz4x', 'mazda6'];
  const paints = ['white', 'black', 'silver', 'grey', 'white', 'blue', 'silver', 'black', 'grey', 'red', 'white', 'bronze', 'silver', 'black'];
  let seed = 7, n = 0;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const into = Math.atan2(-F.V[0], F.V[1]);                     // facing the store (forward = sin yaw, -cos yaw)
  for (const [v, s0, s1, face] of [[-8, 6, 94, 1], [-25.5, 4, 92, -1], [-34.5, 4, 92, 1], [-41.5, 8, 82, 1]]) {
    for (let s = s0; s < s1; s += 2.6) {
      if ((s > 25.5 && s < 29) || (s > 71 && s < 76.5) || (v === -8 && s > 52 && s < 63)) continue;   // the crossings, the doors
      if (v === -41.5 && BOOTHS.some(([bs]) => Math.abs(bs - s) < 2.6)) continue;
      if (rnd() < 0.3) continue;
      const [x, z] = at(s, v + (rnd() - 0.5) * 0.3);
      out.push([x, z, into + (face < 0 ? Math.PI : 0) + (rnd() - 0.5) * 0.06, ids[n % ids.length], paints[(n * 5) % paints.length]]);
      n++;
    }
  }
  return out;
}
export const PS_CARS = cars();

// ---------------------------------------------------------------- pictures
function grid(P, s0, y0, s1, y1, base, dx, dy, line = 'rgba(0,0,0,0.09)') {
  P.r(s0, y0, s1, y1, base);
  for (let s = s0 + dx; s < s1; s += dx) P.r(s - 0.015, y0, s + 0.015, y1, line);
  if (dy) for (let y = y0 + dy; y < y1; y += dy) P.r(s0, y - 0.012, s1, y + 0.012, line);
}
function glassBand(P, s0, y0, s1, y1, bay = 1.5) {
  P.r(s0 - 0.06, y0 - 0.06, s1 + 0.06, y1 + 0.06, '#5d6166');
  P.grad(s0, y0, s1, y1, [[0, COL.glassHi], [0.45, '#5b6f7c'], [1, COL.glassLo]]);
  for (let s = s0 + bay; s < s1 - 0.1; s += bay) P.r(s - 0.035, y0, s + 0.035, y1, '#5d6166');
}
function doors(P, s, w = 2.2) {
  P.r(s - w / 2 - 0.1, 0, s + w / 2 + 0.1, 2.5, '#3f4549');
  P.grad(s - w / 2, 0.02, s + w / 2, 2.4, [[0, '#7f95a3'], [1, '#2a333b']]);
  P.r(s - 0.02, 0, s + 0.02, 2.4, '#9ca3a8');
}
function word(P, t, s, y, size, col, font = '900', wmax = 0, skew = 0) {
  const g = P.g;
  g.save(); g.font = `${font} ${size * P.px}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const mw = g.measureText(t).width, sx = wmax ? Math.min(1, (wmax * P.px) / mw) : 1;
  g.translate(P.X(s), P.Y(y)); if (skew) g.transform(1, 0, skew, 1, 0, 0); g.scale(sx, 1);
  g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
}
// the front, once along it (m from the viewer's left = the store's south east end: s = LEN - m)
function paintFront(P, w, h) {
  const FAS = 3.6;                                                // the fascia's foot, over the canopy
  // the ground floor: pale panels, shop windows, doors
  grid(P, 0, 0, w, FAS, COL.pale, 1.5, 0);
  P.r(0, 0, w, 0.35, '#8d9093');
  for (const [s0, s1] of [[0.6, 8.2], [9.8, 17.8], [23.2, 39.2], [41, 52], [59, 73.6], [85, 92]]) glassBand(P, s0, 0.45, s1, 2.9);
  for (const s of [4.4, 13.8, 31, 38.5, 55.5, 66, 88.5]) doors(P, s, s === 55.5 ? 3.6 : 2.2);
  // the fascia bays
  const bay = (m0, m1, col) => { P.r(m0, FAS, m1, h, col); P.r(m0, FAS, m1, FAS + 0.12, 'rgba(0,0,0,0.18)'); };
  bay(0, 9, COL.yellow); bay(9, 18.5, COL.dark); bay(18.5, 22.5, COL.red); bay(22.5, 40, COL.dark);
  bay(40, 75, COL.yellow); bay(75, 84, COL.red); bay(84, w, COL.dark);
  for (const [m0, m1] of [[9, 18.5], [22.5, 40], [84, w]]) for (let s = m0 + 1.2; s < m1; s += 1.2) P.r(s - 0.01, FAS + 0.15, s + 0.01, h - 0.2, 'rgba(255,255,255,0.05)');
  for (const [m0, m1] of [[0, 9], [40, 75]]) for (let s = m0 + 3; s < m1; s += 3) P.r(s - 0.012, FAS + 0.15, s + 0.012, h - 0.2, 'rgba(0,0,0,0.06)');
  P.r(0, h - 0.18, w, h, '#b9bdc0');
  // the red under the yellow end (behind the pylon) and under the red blocks
  P.r(0, 0.4, 2.2, FAS, COL.red); P.r(18.5, 0.4, 22.5, FAS, COL.red); P.r(75, 0.4, 76.6, FAS, COL.red);
  // Armudu in gold, the white strip with Apteek | smart | Lilled
  word(P, 'Armüdü', 13.75, 6.0, 1.25, '#d8b45a', '700', 7.6);
  { const y = 5.9; P.r(24.2, y - 0.45, 37.6, y + 0.45, '#f3f3f1'); P.r(24.2, y - 0.47, 37.6, y - 0.44, 'rgba(0,0,0,0.2)');
    P.disc(24.9, y, 0.26, '#d8303a'); word(P, 'Apteek', 26.6, y, 0.48, '#d8303a', '700', 2.6);
    word(P, 'smart', 30.0, y, 0.48, '#3a7fc4', '700', 2.4); P.r(31.7, y - 0.4, 36.0, y + 0.4, '#d7dbe6'); word(P, 'Lilled', 35.8, y, 0.5, '#7a7f8a', '700', 2.6); }
  // SELVER and its hours
  word(P, 'SELVER', 55.5, 5.85, 3.3, '#cc0a18', '900', 23, -0.12);
  P.r(66.6, 6.75, 69.0, 7.6, '#cc0a18'); word(P, '8-23', 67.8, 7.17, 0.6, '#f3e4b0', '800', 2.1);
  // a white sign with a round mark on the dark bay at the north end, the red Selver box under it
  P.r(85.6, 5.5, 90.4, 6.4, '#f3f3f1'); P.disc(88, 5.95, 0.32, '#3c8c4a');
  P.r(89.5, 0.4, 92.5, 2.7, '#c2101b'); P.r(89.6, 2.1, 92.4, 2.6, '#f2f2f0');
}
function paintRows(R, k) {
  grid(R.DARK.P, 0, 0, R.DARK.m, R.DARK.h, COL.dark, 1.2, 0, 'rgba(255,255,255,0.05)');
  R.DARK.P.r(0, 0, R.DARK.m, 0.4, '#3a3e44'); R.DARK.P.r(0, R.DARK.h - 0.18, R.DARK.m, R.DARK.h, '#b9bdc0');
  {
    // the north west end: dark grey with a yellow upright panel a bay
    const P = R.NWS.P, w = R.NWS.m, h = R.NWS.h;
    grid(P, 0, 0, w, h, COL.dark, 1.2, 0, 'rgba(255,255,255,0.05)');
    P.r(2.4, 0.5, 5.6, h - 0.3, COL.yellow);
    for (let s = 3.4; s < 5.6; s += 1) P.r(s - 0.01, 0.5, s + 0.01, h - 0.3, 'rgba(0,0,0,0.07)');
    P.r(0, 0, w, 0.4, '#3a3e44'); P.r(0, h - 0.18, w, h, '#b9bdc0');
  }
  for (const n of ['GREY', 'LOW']) {
    const P = R[n].P, w = R[n].m, h = R[n].h;
    grid(P, 0, 0, w, h, '#a7abaf', 1.0, 0, 'rgba(0,0,0,0.06)');
    P.r(0, 0, w, 0.45, '#7e8286'); P.r(0, h - 0.2, w, h, '#c7cacc');
    P.grad(0, 0.45, w, 1.6, [[0, 'rgba(70,64,56,0)'], [1, 'rgba(70,64,56,0.12)']]);
  }
  grid(R.RED.P, 0, 0, R.RED.m, R.RED.h, COL.red, 1.5, 1.2, 'rgba(0,0,0,0.08)');
  R.RED.P.r(0, R.RED.h - 0.3, R.RED.m, R.RED.h, '#a33a35');
}
// decals, one transparent picture (regions in pixels): the basket sign, the Hesburger pylon's face, the Neste pylon,
// NESTE on the canopy
const DW = 1024, DH = 512;
const DEC = { basket: { x: 0, y: 0, w: 256, h: 256 }, hpyl: { x: 260, y: 0, w: 300, h: 380 }, npyl: { x: 570, y: 0, w: 96, h: 420 }, neste: { x: 680, y: 0, w: 300, h: 64 } };
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    // the white box's face: two shopping baskets, red with yellow goods
    const [x, y, w, h] = R(DEC.basket);
    g.fillStyle = '#f4f4f2'; g.fillRect(x, y, w, h);
    g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = w * 0.02; g.strokeRect(x + w * 0.01, y + h * 0.01, w * 0.98, h * 0.98);
    for (const cx of [x + w * 0.28, x + w * 0.72]) {
      const bw = w * 0.3, by = y + h * 0.42;
      g.fillStyle = '#e7b830'; g.beginPath(); g.ellipse(cx, by, bw * 0.38, h * 0.1, 0, Math.PI, 0); g.fill();
      g.fillStyle = '#cc0a18';
      g.beginPath(); g.moveTo(cx - bw / 2, by); g.lineTo(cx + bw / 2, by); g.lineTo(cx + bw * 0.36, by + h * 0.24); g.lineTo(cx - bw * 0.36, by + h * 0.24); g.closePath(); g.fill();
      g.strokeStyle = '#cc0a18'; g.lineWidth = w * 0.025; g.beginPath(); g.moveTo(cx - bw / 2, by); g.lineTo(cx - bw * 0.6, by - h * 0.14); g.stroke();
      g.fillStyle = '#3a3d42'; for (const dx of [-0.25, 0.25]) { g.beginPath(); g.arc(cx + bw * dx, by + h * 0.3, w * 0.03, 0, 7); g.fill(); }
    }
  }
  {
    // the pylon's face: grey board, HESBURGER in red on white, omniva, Peetri Pizza in script
    const [x, y, w, h] = R(DEC.hpyl);
    g.fillStyle = '#5f6469'; g.fillRect(x, y, w, h);
    g.fillStyle = '#4a4e53'; g.fillRect(x + w * 0.03, y + h * 0.03, w * 0.94, h * 0.94);
    g.fillStyle = '#f2f1ee'; g.fillRect(x + w * 0.1, y + h * 0.06, w * 0.8, h * 0.14);
    fit('HESBURGER', x + w / 2, y + h * 0.135, w * 0.72, h * 0.11, '900', '#d1262f');
    g.strokeStyle = '#f2f2f2'; g.lineWidth = w * 0.025; g.strokeRect(x + w * 0.12, y + h * 0.33, w * 0.13, h * 0.1);
    fit('omniva', x + w * 0.58, y + h * 0.38, w * 0.62, h * 0.13, '600', '#f2f2f2');
    g.fillStyle = '#f2f1ee'; g.fillRect(x + w * 0.1, y + h * 0.55, w * 0.8, h * 0.16);
    fit('Peetri Pizza', x + w / 2, y + h * 0.63, w * 0.72, h * 0.1, 'italic 800', '#2d3036');
    g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(x + w * 0.03, y + h * 0.78, w * 0.94, h * 0.005);
  }
  {
    // the Neste pylon: blue, the lime head with the drop, NESTE, four prices, Express up the side, RAE VALD at the foot
    const [x, y, w, h] = R(DEC.npyl);
    g.fillStyle = '#2f5aa6'; g.fillRect(x, y, w, h);
    g.fillStyle = '#9fcf4f'; g.beginPath(); g.ellipse(x + w / 2, y + h * 0.075, w * 0.44, h * 0.06, 0, 0, 7); g.fill();
    fit('NESTE', x + w / 2, y + h * 0.16, w * 0.84, h * 0.04, '800', '#f2f4f6');
    ['1594', '1294', '1224', '1552'].forEach((t, i) => {
      g.fillStyle = '#1b2430'; g.fillRect(x + w * 0.1, y + h * (0.2 + i * 0.065), w * 0.8, h * 0.055);
      fit(t, x + w / 2, y + h * (0.228 + i * 0.065), w * 0.7, h * 0.045, '700', i === 3 ? '#8fd16a' : '#ff5a4e');
    });
    g.save(); g.translate(x + w * 0.5, y + h * 0.66); g.rotate(-Math.PI / 2); fit('Express', 0, 0, h * 0.24, w * 0.34, '700', '#f2f4f6'); g.restore();
    g.fillStyle = '#f2f2ee'; g.fillRect(x + w * 0.08, y + h * 0.84, w * 0.84, h * 0.06);
    fit('RAE VALD', x + w / 2, y + h * 0.87, w * 0.76, h * 0.035, '800', '#2f5aa6');
  }
  {
    const [x, y, w, h] = R(DEC.neste);
    fit('NESTE', x + w / 2, y + h * 0.55, w * 0.9, h * 0.8, '800', '#2f5aa6');
  }
}

// ---------------------------------------------------------------- the place
export function createPeetriSelver(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const ring = (o) => o.map(([s, v]) => at(s, v));
  const inStore = (s, v) => Object.values(PARTS).some((p) => inRing(p.o, s, v));
  world.addClearing({ test: (x, z) => {
    if (x < -1995 || x > -1845 || z < 6735 || z > 6875) return false;            // (the whole place's box first: cheap)
    const [s, v] = F.sv(x, z);
    if (inStore(s, v) || (s > -1 && s < LEN + 1 && v > -3 && v < 0)) return true;   // (and the canopy's walk)
    const [a, b] = NF.sv(x, z);
    return a > -1 && a < NL + 1 && b < 1 && b > -NW - 1;
  } });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  world.addSolids([
    solid(HPYL, 0, 0, 3.6, 0.8), solid(NPYL, 0, 0, 1.4, 0.8),
    solid(NF, 4.2, -NW / 2, 1.3, 5.6), solid(NF, NL - 4.2, -NW / 2, 1.3, 5.6),
    ...BOOTHS.map(([s, v]) => solid(F, s, v, 2.6, 2.2)),
    ...Array.from({ length: 12 }, (_, i) => solid(F, 4 + i * 8, -2.1, 0.3, 0.3)),
  ]);
  // the shop names the map hangs on the store's walls: not here (they are painted on the front)
  { const prev = world.signSkip; world.signSkip = (x, z) => { const [s, v] = F.sv(x, z); return (s > -8 && s < LEN + 8 && v > -12 && v < 85) || (prev ? prev(x, z) : false); }; }

  let built = false, done = false;
  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const G = h(...at(48, 24));
    const k = paintScale();

    // ---- the pictures: the front once along it, the rest as tiles
    const FA = rowAtlas({ FRONT: [LEN, PARTS.main.h] }, 3072, k);
    paintFront(FA.rows.FRONT.P, LEN, PARTS.main.h);
    yield;
    const RA = rowAtlas({ DARK: [6, 8.3], NWS: [8, 10.6], GREY: [6, 10.6], LOW: [6, 5.1], RED: [6, 9.3] }, 256, k);
    paintRows(RA.rows, k);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const frontTex = canvasTex(FA.cv, false), wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });

    // ---- the store: painted walls round each part, a flat roof with its edge
    const fs = rowStrips(FA.rows), ws = rowStrips(RA.rows);
    const toF = (nx, nz) => [nx * F.U[0] + nz * F.U[1], nx * F.V[0] + nz * F.V[1]];
    for (const [name, P] of Object.entries(PARTS)) {
      const pts = ring(P.o), low = Math.min(...pts.map((q) => h(q[0], q[1]))) - 0.35, top = G + P.h;
      const look = (i, a, b, nx, nz) => LOOK[name][SIDE(toF(nx, nz))];
      ws.prism(pts, low, top, (i, a, b, nx, nz) => { const r = look(i, a, b, nx, nz); return r === 'FRONT' ? null : r; }, 0.02, low - G);
      if (name === 'main') fs.prism(pts, low, top, (i, a, b, nx, nz) => (look(i, a, b, nx, nz) === 'FRONT' ? 'FRONT' : null), 0.02, low - G);
      const g = lid(pts, top - 0.02); p.add(g, P.roof, 0, 0, 0); g.dispose();
      for (let i = 0; i < pts.length; i++) A.bar(pts[i], pts[(i + 1) % pts.length], 0.26, top - 0.16, top + 0.2, name.startsWith('red') ? 0x9e141c : 0xc3c6c9, 0);
    }
    yield;
    {
      // roof: hatches and fans on the hall (as on the air photo), the chillers and ducts on the back wing
      for (const [s, v] of [[8, 8], [20, 14], [34, 10], [48, 20], [62, 12], [76, 18], [88, 9], [14, 30], [30, 36], [52, 34], [70, 30], [86, 38], [40, 44], [22, 44]]) A.box(F, s, v, 1.1, 1.1, 0, 0.5, 0xe4e6e8, G + PARTS.main.h);
      for (let i = 0; i < 5; i++) A.box(F, 22 + i * 3.2, 56, 2.6, 2.2, 0, 1.4, 0xd5d8da, G + PARTS.back.h);
      for (let i = 0; i < 3; i++) A.box(F, 6 + i * 2.6, 52, 2.2, 2.2, 0, 1.2, 0xcfd2d5, G + PARTS.back.h);
      A.box(F, 44, 58, 1.0, 9, 0, 0.8, 0x9fa3a7, G + PARTS.back.h);
      p.add(new THREE.CylinderGeometry(0.9, 0.9, 1.0, 12), 0xb0b4b8, ...xyz(F, 52, 60, G + PARTS.back.h + 0.5));
    }
    yield;
    {
      // the canopy over the walk: a brown red slab on slim posts, its fascia line
      const c0 = 2, c1 = LEN, cy = G + 3.3;
      A.box(F, (c0 + c1) / 2, -1.0, c1 - c0, 2.1, 0, 0.3, 0x7d3b34, cy);
      A.box(F, (c0 + c1) / 2, -2.02, c1 - c0, 0.06, -0.06, 0.34, 0x8f4038, cy);
      for (let i = 0; i < 12; i++) { const s = 4 + i * 8; A.box(F, s, -2.1, 0.14, 0.14, 0, 3.3, 0x55595e, G); }
      // the walk under it: pale slabs
      A.pave(F, c0, c1, -2.6, 0, 'concrete');
    }
    yield;
    {
      // the basket sign: a lattice frame from the roof, the white box on top
      const [lx, lz] = at(...LOGO), r0 = G + PARTS.main.h, b0 = r0 + 3.3, bs = 3.0;
      for (const ds of [-1.1, 1.1]) for (const dv of [-1.1, 1.1]) A.box(F, LOGO[0] + ds, LOGO[1] + dv, 0.12, 0.12, 0, b0 - r0, 0x8d9195, r0);
      for (const y of [0.9, 2.1]) for (const [ds, dv, ls, lv] of [[0, -1.1, 2.3, 0.08], [0, 1.1, 2.3, 0.08], [-1.1, 0, 0.08, 2.3], [1.1, 0, 0.08, 2.3]]) A.box(F, LOGO[0] + ds, LOGO[1] + dv, ls, lv, y, y + 0.08, 0x8d9195, r0);
      A.box(F, LOGO[0], LOGO[1], bs, bs, 0, bs, 0xf2f2f0, b0);
      const o = bs / 2 + 0.02;
      for (const [a, b] of [[[-o, -o], [o, -o]], [[o, -o], [o, o]], [[o, o], [-o, o]], [[-o, o], [-o, -o]]]) {
        decal(at(LOGO[0] + b[0], LOGO[1] + b[1]), at(LOGO[0] + a[0], LOGO[1] + a[1]), b0 + 0.05, b0 + bs - 0.05, DEC.basket, 0);
      }
      void lx; void lz;
    }
    yield;
    {
      // the Hesburger pylon: a grey board on a plinth, faces both ways
      const [px, pz] = HPYL.at(0, 0), py = h(px, pz), W2 = 1.7, H = 5.2;
      A.box(HPYL, 0, 0, 2 * W2, 0.55, -0.3, H, 0x55595e, py);
      A.box(HPYL, 0, 0, 2 * W2 + 0.3, 0.8, -0.3, 0.3, 0x9a9c9e, py);
      decal(HPYL.at(W2, -0.29), HPYL.at(-W2, -0.29), py + 0.6, py + H - 0.1, DEC.hpyl, 0);
      decal(HPYL.at(-W2, 0.29), HPYL.at(W2, 0.29), py + 0.6, py + H - 0.1, DEC.hpyl, 0);
      // the red booths: a red box, a white band, a grey lid
      for (const [s, v] of BOOTHS) {
        const gy = h(...at(s, v));
        A.box(F, s, v, 2.4, 2.0, -0.1, 2.3, 0xc2101b, gy);
        A.box(F, s, v, 2.42, 2.02, 1.75, 2.05, 0xf0f0ee, gy);
        A.box(F, s, v, 2.6, 2.2, 2.3, 2.45, 0x8d9195, gy);
        A.box(F, s, v - 1.01, 0.9, 0.04, 0.1, 1.9, 0x8f2c30, gy);
      }
    }
    yield;
    {
      // the Neste station: the canopy, its fascia and lip, two islands with pumps, the pay terminal
      const [cx, cz] = NF.at(NL / 2, -NW / 2), g0 = h(cx, cz), lo = g0 + 4.9, hi = g0 + 5.9;
      A.box(NF, NL / 2, -NW / 2, NL, NW, lo - g0 + 0.1, hi - g0, 0xf0f1ef, g0);
      A.box(NF, NL / 2, -NW / 2, NL + 0.08, NW + 0.08, lo - g0, hi - g0 - 0.12, 0x9fcf4f, g0);
      A.box(NF, NL / 2, -NW / 2, NL + 0.1, NW + 0.1, hi - g0 - 0.14, hi - g0, 0x2f5aa6, g0);
      A.box(NF, NL / 2, -NW / 2, NL - 0.3, NW - 0.3, lo - g0 - 0.05, lo - g0 + 0.02, 0xf6f6f4, g0);
      for (const s of [4.2, NL - 4.2]) {
        A.box(NF, s, -NW / 2, 1.2, 5.4, -0.2, 0.18, 0xbdbfc1, g0);
        A.box(NF, s, -NW / 2, 0.45, 0.45, 0.18, lo - g0, 0xe9ebec, g0);
        for (const dv of [-1.7, 1.7]) {
          A.box(NF, s, -NW / 2 + dv, 0.55, 0.9, 0.18, 1.9, 0xf2f3f3, g0);
          A.box(NF, s, -NW / 2 + dv, 0.57, 0.92, 1.6, 1.9, 0x9fcf4f, g0);
          A.box(NF, s, -NW / 2 + dv, 0.6, 0.5, 1.05, 1.45, 0x2a2f36, g0);
        }
      }
      A.box(NF, NL / 2, -NW / 2, 0.7, 0.5, 0, 1.8, 0x2f5aa6, g0);            // the pay terminal
      A.box(NF, NL / 2, -NW / 2 - 0.26, 0.45, 0.02, 1.0, 1.5, 0x1b2430, g0);
      for (const [sa, va, sb, vb] of [[NL / 2 - 2.6, 0.06, NL / 2 + 2.6, 0.06], [NL / 2 + 2.6, -NW - 0.06, NL / 2 - 2.6, -NW - 0.06]]) {
        decal(NF.at(sa, va), NF.at(sb, vb), lo + 0.18, lo + 0.18 + (Math.hypot(sb - sa, vb - va) * DEC.neste.h) / DEC.neste.w, DEC.neste, 0);
      }
      // the price pylon on the lawn
      const [px, pz] = NPYL.at(0, 0), py = h(px, pz);
      A.box(NPYL, 0, 0, 1.2, 0.4, -0.3, 6.2, 0x2f5aa6, py);
      A.box(NPYL, 0, 0, 1.5, 0.7, -0.3, 0.25, 0x9a9c9e, py);
      decal(NPYL.at(0.6, -0.21), NPYL.at(-0.6, -0.21), py + 0.2, py + 6.2, DEC.npyl, 0.01);
      decal(NPYL.at(-0.6, 0.21), NPYL.at(0.6, 0.21), py + 0.2, py + 6.2, DEC.npyl, 0.01);
    }
    yield;
    {
      const fm = fs.mesh(new THREE.MeshLambertMaterial({ map: frontTex })); fm.castShadow = shadows; group.add(fm);
      const wm = ws.mesh(new THREE.MeshLambertMaterial({ map: wallTex })); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2; dm.receiveShadow = true;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(frontTex);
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
      if (![at(0, 0), at(LEN, 0), at(0, 77), at(LEN, 48), NE[0], NPYL.O].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'peetri selver');
    },
  };
}

// a point of a frame at height y, as x, y, z
function xyz(Fr, s, v, y) { const [x, z] = Fr.at(s, v); return [x, y, z]; }
