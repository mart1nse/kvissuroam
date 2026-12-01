// Tartu maantee north of Peetri Selver, at Raudkivi tee and Lambi (Martin, 1 Dec 2026, the Peetri Selver area, Street
// View of October 2025; batch 2 of the area). Tallinn only.
//   - Circle K Peetri (Raudkivi tee 1): the dark brick shop with its glass front under the canopy, the red AUTOPESU car
//     wash at its south end with the white doors and its poster, the canopy (red band with CIRCLE K, white under), three
//     pump islands with their white blocks, the red price pylon by the road;
//   - the two black advertising frames over the verges (an upright leg of black glass panels, the screen across the top
//     towards the road, a pale post under it): HEAD TEED! on the west one;
//   - the noise wall along the east footway from Lambi to Oomi (concrete foot, grey and beige slats with the green
//     stripe, some clear panels, posts), open where Vati tänav comes out.
// Measured on the Land Board's 10 cm air photo (never pasted), OpenStreetMap's outline and the oblique air photo of April
// 2023. Built in steps through the work queue when the car comes within 450 m; the map's shop and canopy are hidden.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours } from '../streetkit.js';
import { rowAtlas, rowStrips, lid, canvasTex, inRing } from './culture.js';

// Circle K: s along the shop's front to the road from its north corner, v into the shop (west south west)
const C = frame([-2008.3, 6606.5], [11.1, 17.6]);
const CENTRE = [-1960, 6600];
const KEY = '-2_11', X0 = -2080, Z0 = 6240;
const PARTS = {
  shop: { o: [[0, 0], [15.6, 0], [15.6, 20.75], [14.7, 20.7], [10.8, 22.9], [0.2, 4.7]], h: 7.2, roof: 0x6c6f73 },
  wash: { o: [[15.6, 0], [20.8, 0], [20.9, 22.0], [16.3, 22.0], [16.5, 20.8], [15.6, 20.75]], h: 5.2, roof: 0x7a7d80 },
};
const CANOPY = [[0.6, -1.2], [16.4, -1.2], [16.5, -23.0], [0.4, -22.6]];
const PUMPS = [[8.4, -7.2], [8.4, -13.2], [8.4, -19.0]];             // the islands' middles (along s)
const CKPYL = frame(C.at(23, -46), [0.545, 0.839]);
// the advertising frames: leg foot (map), the way the screen reaches (towards the road)
const ROAD_U = [0.545, 0.839];
const BOARDS = [
  { at: [-1927.0, 6614.0], reach: [0.839, -0.545], text: 'HEAD TEED!' },
  { at: [-1899.0, 6599.7], reach: [-0.839, 0.545], text: null },
];
// the noise wall, map points, east of the footway: Lambi to the leg of the east frame, Vati to Oomi
const WALLS = [
  [[-1937.6, 6543.0], [-1900.7, 6597.2]],
  [[-1891.6, 6610.5], [-1857.6, 6659.8], [-1840.6, 6686.9]],
];
const COL = { brick: '#5b4c46', red: '#c8483e', ckred: '#d9452f', glassHi: '#9fb4c0', glassLo: '#26313a' };

export function peetriNorthWalls(walls) {
  setHouseColours(walls, KEY, X0, Z0, [{ base: 3843, x: -2009.4, z: 6620.9, wall: 0x5b4c46, roof: 0x6c6f73, reach: 18, hide: true }]);
  for (const sh of [false, true]) setHouseColours(walls, KEY, X0, Z0, [{ base: 4360, x: -1994.1, z: 6607.0, wall: 0xeeeeee, roof: 0xeeeeee, reach: 16, hide: true, ...(sh ? { shelter: true } : {}) }]);
}

// ---------------------------------------------------------------- pictures
function glassBand(P, s0, y0, s1, y1, bay = 1.4) {
  P.r(s0 - 0.06, y0 - 0.06, s1 + 0.06, y1 + 0.06, '#4d5156');
  P.grad(s0, y0, s1, y1, [[0, COL.glassHi], [0.45, '#5b6f7c'], [1, COL.glassLo]]);
  for (let s = s0 + bay; s < s1 - 0.1; s += bay) P.r(s - 0.035, y0, s + 0.035, y1, '#4d5156');
}
function brick(P, w, h) {
  P.r(0, 0, w, h, COL.brick);
  for (let y = 0.075; y < h; y += 0.075) P.r(0, y - 0.006, w, y + 0.006, 'rgba(0,0,0,0.08)');
  P.r(0, 0, w, 0.35, '#3f3a37'); P.r(0, h - 0.25, w, h, '#4a4d51');
}
function word(P, t, s, y, size, col, font = '900', wmax = 0) {
  const g = P.g;
  g.save(); g.font = `${font} ${size * P.px}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const mw = g.measureText(t).width, sx = wmax ? Math.min(1, (wmax * P.px) / mw) : 1;
  g.translate(P.X(s), P.Y(y)); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
}
function paintRows(R) {
  {
    // the shop's front to the road (m from the viewer's left = its south end), under the canopy: glass and the door
    const P = R.SHOPF.P, w = R.SHOPF.m, h = R.SHOPF.h;
    brick(P, w, h);
    glassBand(P, 0.6, 0.4, 13.8, 3.3, 1.5);
    P.r(5.2, 0.4, 7.4, 2.6, '#3a4046'); P.grad(5.3, 0.45, 7.3, 2.5, [[0, '#7f95a3'], [1, '#2a333b']]);
    for (const s0 of [1.0, 4.2, 9.6, 12.4]) { P.r(s0 - 0.05, 4.6, s0 + 1.85, 6.1, '#3d3f42'); P.grad(s0, 4.65, s0 + 1.8, 6.05, [[0, '#7d909c'], [1, '#262d34']]); }
  }
  {
    // the other sides: brick, a row of small dark windows high up
    const P = R.SHOP.P, w = R.SHOP.m, h = R.SHOP.h;
    brick(P, w, h);
    P.r(1.6, 4.7, 3.4, 6.0, '#3d3f42'); P.grad(1.65, 4.75, 3.35, 5.95, [[0, '#7d909c'], [1, '#262d34']]);
  }
  {
    // the car wash's front: red, AUTOPESU on a white band, the white doors in four panes, the poster box
    const P = R.WASHF.P, w = R.WASHF.m, h = R.WASHF.h;
    P.r(0, 0, w, h, COL.red); P.r(0, 0, w, 0.3, '#7d3530');
    for (let s = 1.2; s < w; s += 1.2) P.r(s - 0.01, 0.3, s + 0.01, h, 'rgba(0,0,0,0.06)');
    P.r(0.3, 3.65, 3.7, 4.25, '#c8483e'); word(P, 'AUTOPESU', 2.0, 3.95, 0.42, '#f6f2ee', '900', 3.0);
    P.r(0.4, 0.3, 3.6, 3.4, '#eef0f0');
    for (let i = 0; i < 4; i++) { const s0 = 0.55 + i * 0.77; P.r(s0, 0.45, s0 + 0.65, 3.25, '#e3e6e8'); P.grad(s0 + 0.08, 1.7, s0 + 0.57, 3.1, [[0, '#8ea3b0'], [1, '#3a4652']]); P.r(s0 + 0.08, 0.6, s0 + 0.57, 1.5, '#c9cdd0'); }
    P.r(4.2, 0.6, 4.95, 2.4, '#f2f2f0'); P.r(4.25, 0.65, 4.9, 2.35, '#d84f43'); P.r(4.35, 1.3, 4.8, 2.0, '#f4d9a8');
  }
  {
    const P = R.WASH.P, w = R.WASH.m, h = R.WASH.h;
    brick(P, w, h); P.r(0, h - 1.0, w, h - 0.25, COL.red);
  }
  {
    // the canopy's band: red, CIRCLE K and the round mark, a white line under it
    const P = R.BAND.P, w = R.BAND.m, h = R.BAND.h;
    P.r(0, 0, w, h, COL.ckred); P.r(0, 0, w, 0.12, '#f4f1ec'); P.r(0, h - 0.06, w, h, '#b23a28');
  }
  {
    const P = R.BANDT.P, w = R.BANDT.m, h = R.BANDT.h;
    P.r(0, 0, w, h, COL.ckred); P.r(0, 0, w, 0.12, '#f4f1ec'); P.r(0, h - 0.06, w, h, '#b23a28');
    word(P, 'CIRCLE', w / 2 - 0.55, h * 0.52, 0.62, '#f8f5f0', '900', 3.6);
    P.disc(w / 2 + 1.75, h * 0.52, 0.34, '#f8f5f0'); word(P, 'K', w / 2 + 1.75, h * 0.5, 0.48, COL.ckred, '900');
  }
  {
    // the noise wall: concrete foot, grey and beige slats, the green stripe (soft), clear panels here and there
    const P = R.WALL.P, w = R.WALL.m, h = R.WALL.h;
    P.r(0, 0, w, 0.75, '#cfc9be'); P.r(0, 0.7, w, 0.78, 'rgba(0,0,0,0.12)');
    P.r(0, 0.78, w, h, '#b9b4aa');
    for (let y = 0.95; y < h; y += 0.16) P.r(0, y - 0.012, w, y + 0.012, 'rgba(0,0,0,0.1)');
    P.r(0, 0.95, w, 1.35, '#a9d98a');
    P.r(4.05, 0.78, 8, h, '#b8c3c9'); for (let y = 0.95; y < h; y += 0.16) P.r(4.05, y - 0.008, 8, y + 0.008, 'rgba(0,0,0,0.06)');
    P.r(4.05, 0.95, 8, 1.35, '#a9d98a');
    P.r(8.05, 0.78, 12, h, '#a6a7a6'); for (let y = 0.95; y < h; y += 0.16) P.r(8.05, y - 0.012, 12, y + 0.012, 'rgba(0,0,0,0.1)');
    P.r(8.05, 0.95, 12, 1.35, '#a9d98a');
    P.r(0, h - 0.08, w, h, '#8f9294');
  }
  {
    // the frames: black glass panels with their rivets
    const P = R.BLACK.P, w = R.BLACK.m, h = R.BLACK.h;
    P.grad(0, 0, w, h, [[0, '#30343a'], [0.5, '#1f2328'], [1, '#2b3036']]);
    for (let y = 1.2; y < h; y += 1.2) P.r(0, y - 0.012, w, y + 0.012, 'rgba(255,255,255,0.08)');
    for (let s = 0.9; s < w; s += 0.9) P.r(s - 0.01, 0, s + 0.01, h, 'rgba(255,255,255,0.06)');
    for (let y = 0.1; y < h; y += 0.6) for (let s = 0.08; s < w; s += 0.45) P.r(s - 0.015, y - 0.015, s + 0.015, y + 0.015, 'rgba(255,255,255,0.18)');
  }
}
// decals: the screen's words, the price pylon
const DW = 512, DH = 512;
const DEC = { head: { x: 0, y: 0, w: 512, h: 120 }, pyl: { x: 0, y: 130, w: 110, h: 380 } };
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    const [x, y, w, h] = R(DEC.head);
    g.shadowColor = 'rgba(120,150,255,0.9)'; g.shadowBlur = h * 0.12;
    fit('HEAD TEED!', x + w / 2, y + h * 0.55, w * 0.9, h * 0.62, '800', '#b9c9ff');
    g.shadowBlur = 0;
  }
  {
    const [x, y, w, h] = R(DEC.pyl);
    g.fillStyle = '#d9452f'; g.fillRect(x, y, w, h);
    g.fillStyle = '#f8f5f0'; g.beginPath(); g.arc(x + w / 2, y + h * 0.1, w * 0.3, 0, 7); g.fill();
    fit('K', x + w / 2, y + h * 0.1, w * 0.3, h * 0.08, '900', '#d9452f');
    fit('CIRCLE K', x + w / 2, y + h * 0.21, w * 0.84, h * 0.045, '900', '#f8f5f0');
    ['95  1.64', '98  1.74', 'D   1.59', 'miles'].forEach((t, i) => {
      g.fillStyle = '#26292e'; g.fillRect(x + w * 0.1, y + h * (0.27 + i * 0.07), w * 0.8, h * 0.06);
      fit(t, x + w / 2, y + h * (0.302 + i * 0.07), w * 0.72, h * 0.042, '700', i === 3 ? '#f8f5f0' : '#ffb25a');
    });
  }
}

// ---------------------------------------------------------------- the place
export function createPeetriNorth(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const ring = (o) => o.map(([s, v]) => C.at(s, v));
  const inShop = (s, v) => Object.values(PARTS).some((p) => inRing(p.o, s, v));
  // the boards' frames: s across the road (towards it), v along it
  const BF = BOARDS.map((b) => frame(b.at, b.reach));
  const wallPieces = [];
  for (const line of WALLS) for (let i = 0; i < line.length - 1; i++) {
    const a = line[i], b = line[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / 4));
    for (let j = 0; j < n; j++) wallPieces.push([[a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n], [a[0] + ((b[0] - a[0]) * (j + 1)) / n, a[1] + ((b[1] - a[1]) * (j + 1)) / n]]);
  }
  world.addClearing({ test: (x, z) => {
    if (x < -2030 || x > -1830 || z < 6530 || z > 6695) return false;            // (the whole place's box first: cheap)
    const [s, v] = C.sv(x, z);
    if (inShop(s, v) || inRing(CANOPY, s, v)) return true;
    for (const F of BF) { const [a, b] = F.sv(x, z); if (a > -2 && a < 6 && Math.abs(b) < 2) return true; }
    for (const [a, b] of wallPieces) { const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz, t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l2)); if (Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) < 1.2) return true; }
    return false;
  } });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  world.addSolids([
    ...PUMPS.map(([s, v]) => solid(C, s, v, 4.6, 1.3)),
    solid(CKPYL, 0, 0, 0.8, 1.8),
    ...BF.map((F) => solid(F, 0, 0, 2.6, 1.1)),
    ...wallPieces.map(([a, b]) => { const F = frame(a, [b[0] - a[0], b[1] - a[1]]), l = Math.hypot(b[0] - a[0], b[1] - a[1]); return solid(F, l / 2, 0, l, 0.3); }),
  ]);
  { const prev = world.signSkip; world.signSkip = (x, z) => { const [s, v] = C.sv(x, z); return (s > -6 && s < 27 && v > -26 && v < 28) || (prev ? prev(x, z) : false); }; }

  let built = false, done = false;
  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const G = h(...C.at(8, 10));
    const k = paintScale();
    const RA = rowAtlas({ SHOPF: [15.6, 7.2], SHOP: [12, 7.2], WASHF: [5.2, 5.2], WASH: [12, 5.2], BAND: [6, 1.0], BANDT: [16, 1.0], WALL: [12, 3.0], BLACK: [6, 6] }, 512, k);
    paintRows(RA.rows);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.2, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, emissive: 0x8090ff, emissiveMap: decTex, emissiveIntensity: 0.35 });
    const ws = rowStrips(RA.rows);
    const toC = (nx, nz) => [nx * C.U[0] + nz * C.U[1], nx * C.V[0] + nz * C.V[1]];

    // ---- the shop and the car wash
    for (const [name, P] of Object.entries(PARTS)) {
      const pts = ring(P.o), low = Math.min(...pts.map((q) => h(q[0], q[1]))) - 0.35, top = G + P.h;
      ws.prism(pts, low, top, (i, a, b, nx, nz) => {
        const n = toC(nx, nz), front = n[1] < -0.7;
        return name === 'shop' ? (front ? 'SHOPF' : 'SHOP') : (front ? 'WASHF' : 'WASH');
      }, 0.02, low - G);
      const g = lid(pts, top - 0.02); p.add(g, P.roof, 0, 0, 0); g.dispose();
      for (let i = 0; i < pts.length; i++) A.bar(pts[i], pts[(i + 1) % pts.length], 0.24, top - 0.14, top + 0.18, 0x4a4d51, 0);
    }
    { // a vent pipe and two units on the shop's roof
      p.add(new THREE.CylinderGeometry(0.22, 0.22, 2.0, 8), 0xb7babd, ...xyz(C, 7.5, 12, G + 8.1));
      A.box(C, 4, 8, 2.0, 1.4, 0, 1.1, 0xd5d8da, G + 7.2); A.box(C, 11, 15, 1.4, 1.4, 0, 0.9, 0xd5d8da, G + 7.2);
    }
    yield;

    // ---- the canopy: white underside, the red band all round (CIRCLE K on the road side and the ends), columns
    {
      const pts = ring(CANOPY), lo = G + 5.5, hi = G + 6.5;
      A.box(C, 8.45, -12.0, 15.4, 21.0, 5.56, 6.44, 0xf0f1ef, G);
      const n = pts.length;
      for (let i = 0; i < n; i++) {
        const a = pts[i], b = pts[(i + 1) % n], [sa, va] = C.sv(...a), [sb, vb] = C.sv(...b);
        const roadSide = Math.abs(va + 22.8) < 1 && Math.abs(vb + 22.8) < 1, end = Math.abs(sa - sb) < 1;
        if (Math.abs(va + 1.2) < 0.1 && Math.abs(vb + 1.2) < 0.1) continue;                       // (against the shop)
        const row = roadSide || end ? 'BANDT' : 'BAND';
        ws.face(b, a, lo, hi, row); ws.face(a, b, lo, hi, row);
      }
      for (const [s, v] of [[2.5, -10.2], [14.5, -10.2], [2.5, -16.2], [14.5, -16.2]]) A.box(C, s, v, 0.45, 0.45, 0, 5.5, 0xcfd2d4, G);
      for (const [s, v] of PUMPS) {
        A.box(C, s, v, 4.4, 1.1, -0.2, 0.18, 0xc4c6c7, G);                                         // the island
        for (const ds of [-1.0, 1.0]) {
          A.box(C, s + ds, v, 0.9, 0.5, 0.18, 1.9, 0xf2f3f3, G);
          A.box(C, s + ds, v, 0.92, 0.52, 1.55, 1.9, 0xd9452f, G);
          A.box(C, s + ds, v, 0.5, 0.56, 1.0, 1.4, 0x2a2f36, G);
        }
        for (const ds of [-2.5, 2.5]) A.box(C, s + ds, v, 0.6, 0.6, -0.1, 0.65, 0xe6e6e2, G);      // the white blocks
      }
      // the price pylon by the road
      const [px, pz] = CKPYL.at(0, 0), py = h(px, pz);
      A.box(CKPYL, 0, 0, 0.5, 1.5, -0.3, 6.8, 0xd9452f, py);
      A.box(CKPYL, 0, 0, 0.8, 1.8, -0.3, 0.3, 0x9a9c9e, py);
      decal(CKPYL.at(-0.26, -0.75), CKPYL.at(-0.26, 0.75), py + 0.4, py + 6.7, DEC.pyl, 0.01);
      decal(CKPYL.at(0.26, 0.75), CKPYL.at(0.26, -0.75), py + 0.4, py + 6.7, DEC.pyl, 0.01);
    }
    yield;

    // ---- the advertising frames
    BOARDS.forEach((B, bi) => {
      const F = BF[bi], gy = h(...F.at(0, 0)), LEG = 11, ARM = 3.4, REACH = 5.6, D = 1.1;
      // leg: black glass all round, the pale post under the arm on its road side
      const q = (s, v) => F.at(s, v);
      ws.prism([q(-1.3, -D / 2), q(1.3, -D / 2), q(1.3, D / 2), q(-1.3, D / 2)], gy - 0.3, gy + LEG - ARM, () => 'BLACK', 0.01);
      A.box(F, 1.6, 0, 0.6, 0.7, -0.3, LEG - ARM, 0xd4d6d6, gy);
      // the arm: black all round, its two long faces screens
      ws.prism([q(-1.3, -D / 2), q(REACH, -D / 2), q(REACH, D / 2), q(-1.3, D / 2)], gy + LEG - ARM, gy + LEG, () => 'BLACK', 0.01);
      A.box(F, (REACH - 1.3) / 2, 0, REACH + 1.3 + 0.1, D + 0.1, LEG - 0.05, LEG + 0.05, 0x3a3e44, gy);
      const g = lid([q(-1.3, -D / 2), q(REACH, -D / 2), q(REACH, D / 2), q(-1.3, D / 2)], gy + LEG); p.add(g, 0x2a2e33, 0, 0, 0); g.dispose();
      if (B.text) {
        // the words on the face towards the traffic coming out of town (from the north west)
        const nv = (F.V[0] * -ROAD_U[0] + F.V[1] * -ROAD_U[1]) > 0 ? 1 : -1, v = nv * (D / 2 + 0.02);
        const a = nv > 0 ? q(-1.0, v) : q(REACH - 0.3, v), b = nv > 0 ? q(REACH - 0.3, v) : q(-1.0, v);
        decal(a, b, gy + LEG - ARM + 0.7, gy + LEG - ARM + 0.7 + ((REACH - 0.7) * DEC.head.h) / DEC.head.w * 1.6, DEC.head, 0.02);
      }
    });
    yield;

    // ---- the noise wall: both faces painted, posts every piece
    {
      wallPieces.forEach(([a, b], i) => {
        const ya = h(...a), yb = h(...b), y = Math.min(ya, yb) - 0.25, m0 = (i * 4) % 12;
        ws.face(a, b, y, y + 3.25, 'WALL', m0, 0);
        ws.face(b, a, y, y + 3.25, 'WALL', (m0 + 4) % 12, 0);
        A.box(frame(a, [b[0] - a[0], b[1] - a[1]]), 0, 0, 0.22, 0.32, -0.3, 3.35, 0x9a9c9e, ya);
      });
      const last = WALLS.map((w) => w[w.length - 1]);
      for (const e of last) { const prev = wallPieces.find((w) => w[1] === e); if (prev) A.box(frame(e, [e[0] - prev[0][0], e[1] - prev[0][1]]), 0, 0, 0.22, 0.32, -0.3, 3.35, 0x9a9c9e, h(...e)); }
    }
    yield;
    {
      const wm = ws.mesh(new THREE.MeshLambertMaterial({ map: wallTex, side: THREE.FrontSide })); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2;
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
      if (![C.at(0, 0), C.at(20, 22), WALLS[0][0], WALLS[1][2], BOARDS[0].at].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'peetri north');
    },
  };
}

function xyz(Fr, s, v, y) { const [x, z] = Fr.at(s, v); return [x, y, z]; }
