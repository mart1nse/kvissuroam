// Tartu maantee from Sikupilli to the Järvevana junction (Martin, 1 Dec 2026, the "areafahle" folder: batch 3 of that area,
// from the Street View shots of April 2023 and August 2024 and the Land Board's air photo). Tallinn only.
//
// What the shots show and is built here:
//  - the car dealers past the Peterburi tee viaduct, painted on the map's own blocks: Auto Forte's Peugeot showroom (Tartu
//    mnt 87d: navy blue cladding, the PEUGEOT name, the glass showroom, the blue pylon at its corner), the Lexus house
//    beyond it (light panels, dark glass, its name), and the small house before them with the big blue mural;
//  - the railway bridge over Tartu mnt at Ülemiste, seen from the road out of town: the two blue direction signs standing
//    on it (E263 TARTU, E67 PÄRNU, LENNUJAAM, TARTU mnt; E265 PALDISKI, MUSTAMÄE, JÄRVEVANA tee), the 4.3 m height signs
//    on its girder and the red and white stripes under its edge.
// Measured on the map's LOD2 blocks and bridge decks, OpenStreetMap and the Land Board's air photo (never pasted).
// Built through the work queue in steps when the car comes within 420 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { skinHouses } from '../houseskin.js';
import { rowAtlas, rowStrips, canvasTex } from './culture.js';

const CENTRE = [-3380, 4370];
function rng(seed) { let s = seed % 2147483647 || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }
// + facing south west, to Tartu mnt from the dealers' side
const toRoad = (W) => -W.nx * 0.58 + W.nz * 0.81;

// ---------------------------------------------------------------- the dealers (houseskin's painter: x from the viewer's
// left, y up from the wall's ground line)
const NAVY = '#1f2a44';
function showroom(P, x0, x1, y1, frame = '#d9dde2') {
  P.r(x0, P.y0, x1, y1, '#2b3138');
  P.grad(x0, 0.05, x1, y1 - 0.05, '#94a8b6', '#28323c');
  for (let x = x0; x <= x1 + 0.01; x += 2.0) P.r(x - 0.05, 0, x + 0.05, y1, frame);
  P.r(x0, y1 - 0.12, x1, y1, frame); P.r(x0, 0, x1, 0.12, '#8b9096');
}
function peugeotWall(P, W) {
  const L = W.len, top = Math.min(W.eaves, P.y1), glassTop = Math.min(4.6, top - 1.6);
  P.r(0, P.y0, L, top, NAVY);
  for (let x = 1.2; x < L; x += 1.2) P.r(x - 0.012, glassTop, x + 0.012, top, 'rgba(255,255,255,0.07)');
  if (!W.front) { P.r(0, P.y0, L, glassTop, '#a6abb0'); return; }
  showroom(P, 0.6, L - 0.6, glassTop);
  if (L > 25) {
    const y = glassTop + (top - glassTop) * 0.52, s = Math.min(1.25, (top - glassTop) * 0.55);
    P.text('PEUGEOT', L * 0.32, y, s, '#f3f4f6', '500 %px "Helvetica Neue", Arial, sans-serif', 'center');
    // (the letters spaced wide, as on the house: drawn again a little apart for the weight)
    P.text('PEUGEOT', L * 0.32 + 0.03, y, s, '#f3f4f6', '500 %px "Helvetica Neue", Arial, sans-serif', 'center');
    // the lion's shield
    const lx = L * 0.32 + s * 4.2;
    P.poly([[lx - s * 0.45, y + s * 0.55], [lx + s * 0.45, y + s * 0.55], [lx + s * 0.45, y - s * 0.2], [lx, y - s * 0.6], [lx - s * 0.45, y - s * 0.2]], '#f3f4f6');
    P.poly([[lx - s * 0.35, y + s * 0.45], [lx + s * 0.35, y + s * 0.45], [lx + s * 0.35, y - s * 0.15], [lx, y - s * 0.48], [lx - s * 0.35, y - s * 0.15]], NAVY);
    P.text('AUTO FORTE', L * 0.78, y, s * 0.36, '#d8dbe0', '700 %px Arial, sans-serif', 'center');
  }
}
function lexusWall(P, W) {
  const L = W.len, top = Math.min(W.eaves, P.y1), glassTop = Math.min(4.2, top - 1.2);
  P.r(0, P.y0, L, top, '#d6d8d8');
  for (let x = 1.5; x < L; x += 1.5) P.r(x - 0.012, glassTop, x + 0.012, top, 'rgba(70,74,78,0.25)');
  P.r(0, P.y0, L, 0.3, '#8d9195');
  if (!W.front) return;
  showroom(P, 0.8, L - 0.8, glassTop, '#6d7378');
  if (L > 12) {
    const y = glassTop + (top - glassTop) * 0.5, s = Math.min(0.9, (top - glassTop) * 0.5);
    P.r(L * 0.3 - s * 2.4, y - s * 0.7, L * 0.3 + s * 2.4, y + s * 0.7, '#2b2e31');
    P.text('LEXUS', L * 0.3, y, s * 0.75, '#e9eaeb', '600 %px "Helvetica Neue", Arial, sans-serif', 'center');
  }
}
// the mural: big blue shapes, a face in the middle, lighter strokes over them
function muralWall(P, W) {
  const L = W.len, top = P.y1, r = rng(Math.round(Math.abs(W.mid[0] * 13 + W.mid[1] * 7)) % 991 + 5);
  P.r(0, P.y0, L, top, '#27407a');
  const cols = ['#3a68b8', '#1b2f5e', '#6aa3d8', '#2d5aa0', '#9cc6e6', '#8a4f9e', '#e7c55a'];
  for (let k = 0; k < L * top * 0.5; k++) {
    const x = r() * L, y = r() * top, w = 0.4 + r() * 2.2, h = 0.3 + r() * 1.6;
    P.poly([[x, y], [x + w, y + h * 0.3], [x + w * 0.7, y + h], [x - w * 0.2, y + h * 0.8]], cols[Math.floor(r() * cols.length)]);
  }
  if (W.front) { const x = L * 0.5, y = top * 0.55; P.arc(x, y, top * 0.28, '#f0d9c2'); P.arc(x - top * 0.09, y + top * 0.05, top * 0.04, '#1b2f5e'); P.arc(x + top * 0.09, y + top * 0.05, top * 0.04, '#1b2f5e'); P.r(x - top * 0.08, y - top * 0.13, x + top * 0.08, y - top * 0.1, '#a3434b'); }
  for (let k = 0; k < L * 1.5; k++) { const x = r() * L, y = r() * top; P.line(x, y, x + (r() - 0.5) * 2, y + (r() - 0.5) * 2, 'rgba(240,246,255,0.5)', 0.06); }
  P.r(0, P.y0, L, 0.25, '#555b63');
}
const HOUSES = [
  { name: 'Tartu mnt 87d (Auto Forte, Peugeot)', sec: '-5_7', x0: -4000, z0: 3680, base: 3627, at: [-3422, 4263], r: 45, paint: peugeotWall },
  { name: 'Tartu mnt 87 (Lexus)', sec: '-4_7', x0: -3360, z0: 3680, base: 3738, at: [-3350, 4282], r: 45, paint: lexusWall },
  { name: 'Tartu mnt 89 (the mural)', sec: '-5_8', x0: -4000, z0: 4320, base: 3740, at: [-3421, 4325], r: 10, paint: muralWall },
];

// ---------------------------------------------------------------- the railway bridge's signs (the road out of town)
// its north face (the deck's edge from the map's bridge decks), x falling to the viewer's right
const BRIDGE_Z = 4451.4, ROAD = [-3350, 4451];
const SIGNS = [
  { row: 'S1', x: -3345.5, w: 6.4, h: 2.3 },                      // straight on: E263 TARTU, E67 PÄRNU, LENNUJAAM, TARTU mnt
  { row: 'S2', x: -3356.6, w: 5.2, h: 1.6 },                      // to the right: E265 PALDISKI, MUSTAMÄE, JÄRVEVANA tee
];
const DISCS = [-3361.5, -3337.5];                                 // the 4.3 m signs on the girder, at the opening's sides

function paintSigns(R) {
  const plate = (P, m, h) => { P.r(0, 0, m, h, '#f4f6f8'); P.r(0.06, 0.06, m - 0.06, h - 0.06, '#1f5fb0'); };
  const eroad = (P, s, y, t) => { P.r(s - 0.36, y - 0.17, s + 0.36, y + 0.17, '#2f8f4a'); P.r(s - 0.33, y - 0.14, s + 0.33, y + 0.14, '#2f8f4a'); P.text(t, s, y, 0.24, '#f4f6f8', '700'); };
  const num = (P, s, y, t) => { P.r(s - 0.22, y - 0.17, s + 0.22, y + 0.17, '#d7262e'); P.text(t, s, y, 0.26, '#f4f6f8', '700'); };
  const arrowUp = (P, s, y0, y1, col = '#f4f6f8') => {
    P.r(s - 0.05, y0, s + 0.05, y1 - 0.22, col);
    const g = P.g; g.fillStyle = col; g.beginPath(); g.moveTo(P.X(s), P.Y(y1)); g.lineTo(P.X(s + 0.18), P.Y(y1 - 0.26)); g.lineTo(P.X(s - 0.18), P.Y(y1 - 0.26)); g.closePath(); g.fill();
  };
  {
    const P = R.S1.P, m = R.S1.m, h = R.S1.h;
    plate(P, m, h);
    // the white field of the town's places at the foot
    P.r(0.35, 0.2, m - 0.35, 0.95, '#f4f6f8');
    num(P, 1.0, 1.85, '2'); eroad(P, 1.65, 1.85, 'E263'); P.text('TARTU', 3.1, 1.85, 0.34, '#f4f6f8', '700');
    num(P, 1.0, 1.42, '4'); eroad(P, 1.65, 1.42, 'E67'); P.text('PÄRNU', 3.1, 1.42, 0.34, '#f4f6f8', '700');
    P.text('LENNUJAAM', 2.9, 0.75, 0.26, '#1f2a44', '700'); P.text('TARTU mnt', 2.9, 0.4, 0.26, '#1f2a44', '700');
    P.r(4.25, 0.45, 4.85, 0.75, '#1f5fb0'); P.text('✈', 4.55, 0.6, 0.26, '#f4f6f8', '700');
    arrowUp(P, 0.45, 1.1, 2.15); arrowUp(P, m - 0.45, 1.1, 2.15);
  }
  {
    const P = R.S2.P, m = R.S2.m, h = R.S2.h;
    plate(P, m, h);
    // the arrow up and to the right
    const g = P.g, c = '#f4f6f8';
    P.r(0.45, 0.25, 0.57, 0.95, c); P.r(0.45, 0.85, 0.95, 0.97, c);
    g.fillStyle = c; g.beginPath(); g.moveTo(P.X(1.2), P.Y(0.91)); g.lineTo(P.X(0.92), P.Y(1.12)); g.lineTo(P.X(0.92), P.Y(0.7)); g.closePath(); g.fill();
    num(P, 1.6, 1.25, '8'); eroad(P, 2.25, 1.25, 'E265'); P.text('PALDISKI', 3.75, 1.25, 0.3, c, '700');
    P.r(1.3, 0.2, m - 0.3, 0.95, c);
    P.text('MUSTAMÄE', 3.2, 0.74, 0.24, '#1f2a44', '700'); P.text('JÄRVEVANA tee', 3.2, 0.4, 0.24, '#1f2a44', '700');
  }
  {
    // the height sign: a red ring on white, 4,3 m, the arrows over and under
    const P = R.HD.P, m = R.HD.m, h = R.HD.h;
    P.disc(m / 2, h / 2, m / 2, '#d7262e'); P.disc(m / 2, h / 2, m / 2 - 0.08, '#f4f6f8');
    P.text('4,3m', m / 2, h / 2, 0.2, '#1a1a1a', '700');
    const g = P.g; g.fillStyle = '#1a1a1a';
    for (const [y, d] of [[h / 2 + 0.25, -1], [h / 2 - 0.25, 1]]) { g.beginPath(); g.moveTo(P.X(m / 2), P.Y(y + d * 0.08)); g.lineTo(P.X(m / 2 + 0.08), P.Y(y - d * 0.04)); g.lineTo(P.X(m / 2 - 0.08), P.Y(y - d * 0.04)); g.closePath(); g.fill(); }
  }
  {
    // the stripes under the bridge's edge
    const P = R.ST.P, m = R.ST.m, h = R.ST.h, g = P.g;
    P.r(0, 0, m, h, '#f4f6f8'); g.fillStyle = '#d7262e';
    for (let s = -h; s < m; s += 0.5) { g.beginPath(); g.moveTo(P.X(s), P.Y(0)); g.lineTo(P.X(s + 0.25), P.Y(0)); g.lineTo(P.X(s + 0.25 + h), P.Y(h)); g.lineTo(P.X(s + h), P.Y(h)); g.closePath(); g.fill(); }
  }
}

// ---------------------------------------------------------------- the place
export function createJarvevana(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  let built = false, done = false;
  const houses = HOUSES.map((H) => ({ ...H, walls: [{ near: H.at, within: 1e4, only: H.paint }], spec: { kind: 'smooth', wall: [200, 202, 204], corners: false, eaves: false, floors: [], attic: null } }));

  function* build() {
    const A = areaKit(world, group, { shadows });
    const k = paintScale();
    skinHouses(world, group, houses, { ppm: 15, far: 6, shadows, label: 'jarvevana dealers', faces: (W) => toRoad(W) > 0.45 });
    yield;

    const SA = rowAtlas({ S1: [6.4, 2.3], S2: [5.2, 1.6], HD: [0.9, 0.9], ST: [8, 0.25] }, 512, k);
    paintSigns(SA.rows);
    yield;
    const tex = canvasTex(SA.cv, false);
    const ss = rowStrips(SA.rows);
    // the north face of the bridge looks north (to the viewer coming out of town): a on the viewer's left, the east end
    const g0 = world.heightAt(...ROAD);
    const deck = world.topAt(ROAD[0], BRIDGE_Z + 2, 1);
    const top = deck - g0 > 3 ? deck : g0 + 5.7;
    for (const S of SIGNS) {
      const y0 = top + 0.35, y1 = y0 + S.h, z = BRIDGE_Z - 0.35;
      ss.face([S.x + S.w / 2, z], [S.x - S.w / 2, z], y0, y1, S.row);
      // its posts and the plate's back
      const F = frame([S.x, z + 0.12], [1, 0]);
      for (const d of [-S.w / 2 + 0.5, S.w / 2 - 0.5]) A.box(F, d, 0, 0.12, 0.12, top - 0.6, y1 - 0.1, 0x9aa0a6, 0);
      A.box(F, 0, 0.04, S.w, 0.06, y0, y1, 0x9aa0a6, 0);
    }
    for (const x of DISCS) ss.face([x + 0.45, BRIDGE_Z - 0.06], [x - 0.45, BRIDGE_Z - 0.06], top - 1.25, top - 0.35, 'HD');
    for (let x = -3364; x < -3330; x += 8) ss.face([Math.min(-3330, x + 8), BRIDGE_Z - 0.05], [x, BRIDGE_Z - 0.05], top - 1.62, top - 1.37, 'ST');
    yield;
    group.add(ss.mesh(new THREE.MeshLambertMaterial({ map: tex, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
    yield 'frame';
    jobs.upload(tex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![ROAD, ...HOUSES.map((H) => H.at)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'jarvevana');
    },
  };
}
