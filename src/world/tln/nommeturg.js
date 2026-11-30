// Nõmme turg, Turu plats 6/8 in Tallinn's Nõmme, and the "suusasild" footbridge over Ehitajate tee north of it
// (Martin, 30 Nov 2026: "detail the nõmme turg and its surrounding buildings, also the suusasild is red and with a bit of
// a different design", with street photos of 2018 and 2024 and the game's own view from Turu plats, which the Nõmme star
// on the big map now lands on: src/world/tln/spots.js). Tallinn only.
//
// Measured on the Land Board's air photo (10 cm a pixel, never pasted) and the map's own models; everything here stands
// square to one frame F: s along the stall rows toward east north east, t along the hall toward south south east.
//  - the market hall (Nõmme turuhoone): the two low wings with their raised windowed naves, the taller middle block
//    with the windows all round its top and NÕMME TURG over the doors, the lantern on its roof; sage green boards,
//    dark green pilasters, white window frames, grey metal roofs; the canopy over the doors, benches, the beds;
//  - the low green house north of it (Turu plats 6) with the orange Omniva parcel lockers on its north wall and the
//    NÕMME bicycle rack of bent steel letters on the paving in front;
//  - the four rows of covered stalls between the hall and the car park: brown roofs with white gable boards, the
//    counters under striped awnings, the green board fence toward the car park; the map's small pavilions and the long
//    gallery round the market keep their shapes in the market's green and grey;
//  - Turu plats 5, the block west of the road: the pink tower of eight floors with its dark top floor and the red
//    strip at its corner, the beige wing of shops and four floors along the road, the grey green part behind;
//  - the footbridge: the map's deck with a red box girder round it, white rails, flower boxes on the market side,
//    1918 | 1936 TTÜ 1986 | 2018 along both sides, and white V legs instead of the map's concrete piers.
// Built in small steps through the work queue when the car comes within 450 m; the map's models of the hall, the
// small house, the stall roofs and the block are hidden (nommeWalls) and what stops a car is set at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { plainColours, painterFor } from './culture.js';
import { setHouseColours } from '../streetkit.js';

const F = frame([-9180, 8330], [0.914, -0.406]);
const at = F.at;
const CENTRE = at(15, 30);
const SECW = '-14_14', XW = -9760, SECE = '-13_14', XE = -9120, Z0 = 8160;

// ---------------------------------------------------------------- the hall (boxes in F: [s0, s1, t0, t1])
const WING_N = [-2.9, 9.7, 42.5, 55.2], WING_S = [-2.9, 9.7, 68.7, 82.0];
const NAVE = [0.2, 6.4, 45.6, 78.6];
const CROSS = [-3.9, 10.4, 55.2, 68.7];
const LANTERN = [0.6, 5.8, 59.6, 64.8];
const H = { wing: 4.6, wingRoof: 5.9, nave: 7.9, naveTop: 8.8, cross: 7.4, crossTop: 9.2, lantern: 10.6, lanternTop: 11.8 };
// the low house north of the hall, its lockers and the rack in front
const ANNEX = [-3.0, 11.0, 27.5, 32.0], ANNEX_H = 3.0;
const LOCKERS = [-2.2, 2.3];                                 // along s, on the north wall
const RACK = { s: -4.2, t: 25.9 };
// the stall rows: [s0, s1, t0, t1, the side their counters face (-1 north, 1 south)]
const ROWS = [[13.5, 42.5, 28.5, 35.3, -1], [13.5, 42.5, 36.0, 43.5, 1], [45.2, 74.0, 27.3, 34.6, -1], [45.2, 74.0, 35.4, 42.0, 1]];
const SEG = 7.25;                                            // a roof's length between two white gables
// Turu plats 5: [s0, s1, t0, t1, top (above the sea), skin]
const BLOCK = [
  [-63.4, -38.5, 25.6, 43.2, 79.2, 'pink'], [-61.6, -39.6, 27.1, 41.2, 82.2, 'dark'],
  [-38.5, -33.2, 27.1, 68.6, 66.9, 'beige'], [-65.0, -39.4, 50.7, 68.3, 76.1, 'green'], [-64.5, -38.5, 43.2, 50.7, 57.6, 'beige'],
];
const COL = {
  boards: '#98b98a', boardLine: 'rgba(30,60,30,0.2)', pilaster: '#55734f', trim: '#eef0ea', glass0: '#5d6f78', glass1: '#27323a',
  roof: 0x9aa3a8, roofDark: 0x7f888d, fascia: 0xe9ebe6, plinth: 0x8e8c86, green: 0x5f775f,
  stallRoof: 0x5d4842, stallWall: 0x86a878, white: 0xeeeeea, fence: [104, 130, 98],
};

// ---------------------------------------------------------------- the map's own buildings
const near = (s, t) => at(s, t);
export function nommeWalls(walls) {
  // hidden: built here instead
  const hide = (key, x0, base, s, t, reach, shelter = false) => { const [x, z] = near(s, t); setHouseColours(walls, key, x0, Z0, [{ base, x, z, wall: 0x9db194, roof: COL.roof, reach, hide: true, ...(shelter ? { shelter: true } : {}) }]); };
  hide(SECW, XW, 5320, 3.2, 62, 28);                        // the hall
  hide(SECW, XW, 5342, 4, 29.8, 9);                         // the low house north of it
  hide(SECW, XW, 5113, -50, 46, 32);                        // Turu plats 5
  for (const sh of [false, true]) {                          // the stall rows' roofs (a roof on posts is a shelter to the map)
    hide(SECW, XW, 5531, 28.6, 36.5, 20, sh);
    hide(SECE, XE, 5530, 59.5, 38.5, 16, sh);
    hide(SECE, XE, 5540, 59.3, 30.2, 16, sh);
  }
  // the market's pavilions and the gallery round it: green boards and grey metal, no made-up windows
  const pav = (key, x0, base, x, z, roof = COL.roof) => ({ key, x0, e: { base, x, z, wall: 0x8eae82, roof, reach: 9 } });
  const list = [
    pav(SECW, XW, 5323, -9140.5, 8408.4), pav(SECW, XW, 5332, -9124.3, 8385.3), pav(SECW, XW, 5332, -9127.4, 8401.7), pav(SECW, XW, 5338, -9135.8, 8366.7),
    pav(SECW, XW, 5335, -9131, 8376.2), pav(SECE, XE, 5312, -9091.9, 8393.4), pav(SECE, XE, 5309, -9077.5, 8385), pav(SECE, XE, 5319, -9111.7, 8400),
    pav(SECE, XE, 5343, -9097.2, 8345.3), pav(SECE, XE, 5337, -9114.5, 8370.5), pav(SECE, XE, 5337, -9080, 8352.4), pav(SECE, XE, 5325, -9088.7, 8338.1),
    pav(SECE, XE, 5325, -9078.5, 8373.2), pav(SECE, XE, 5335, -9105.4, 8388.2), pav(SECE, XE, 5335, -9092, 8355.2), pav(SECE, XE, 5336, -9106.9, 8376.1),
    pav(SECE, XE, 5338, -9092, 8368.3), pav(SECE, XE, 5345, -9106.4, 8350.1), pav(SECE, XE, 5339, -9101.3, 8360.1), pav(SECE, XE, 5358, -9094, 8308.4),
    pav(SECE, XE, 5308, -9072.6, 8377), pav(SECE, XE, 5316, -9082.4, 8398.5), pav(SECE, XE, 5289, -9076.3, 8341.8, 0x7d6d62),
  ];
  for (const key of [SECW, SECE]) plainColours(walls, key, key === SECW ? XW : XE, Z0, list.filter((q) => q.key === key).map((q) => q.e));
}

// The footbridge: the map's deck keeps its top and its rails for the cars; its sides, rails and piers are drawn here.
const BRIDGE_AT = [-9190.5, 8285.6];
const isBridge = (d) => d.x0 < BRIDGE_AT[0] && d.x1 > BRIDGE_AT[0] && d.z0 < BRIDGE_AT[1] && d.z1 > BRIDGE_AT[1] && d.pts.length > 20 && d.hw < 4
  && Math.hypot(d.pts[0][0] + 9156.7, d.pts[0][1] - 8270.8) < 3;
export function nommeDeck(decks) {
  const d = decks.find(isBridge);
  if (!d) return null;
  d.os = 1;                                                 // no rails or structure of the map's own
  d.prOwn = 1;                                              // nor its pier walls (their push for a car below stays)
  return d;
}

// ---------------------------------------------------------------- small geometry helpers
// triangles in world coordinates, each turned to face up (or outward for an upright one: `out` is a point inside)
function tris(list, inside = null) {
  const pos = [];
  for (const [a, b, c] of list) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    let flip = ny < -1e-6;
    if (Math.abs(ny) <= 1e-6 && inside) flip = nx * (a[0] - inside[0]) + nz * (a[2] - inside[1]) < 0;
    if (flip) pos.push(...a, ...c, ...b); else pos.push(...a, ...b, ...c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
// a roof from the outer rectangle o at y0 up to the inner one i at y1 (a ridge or a point when i has no width), in F
function ringRoof(o, i, y0, y1, cap = true) {
  const P = (s, t, y) => { const [x, z] = at(s, t); return [x, y, z]; };
  const O = [P(o[0], o[2], y0), P(o[1], o[2], y0), P(o[1], o[3], y0), P(o[0], o[3], y0)];
  const I = [P(i[0], i[2], y1), P(i[1], i[2], y1), P(i[1], i[3], y1), P(i[0], i[3], y1)];
  const sides = [[], [], [], []];
  for (let k = 0; k < 4; k++) { const a = O[k], b = O[(k + 1) % 4], c = I[(k + 1) % 4], d = I[k]; sides[k].push([a, b, c], [a, c, d]); }
  const inside = at((o[0] + o[1]) / 2, (o[2] + o[3]) / 2);
  const out = sides.map((s) => tris(s, inside));
  if (cap && i[1] - i[0] > 0.01 && i[3] - i[2] > 0.01) out.push(tris([[I[0], I[1], I[2]], [I[0], I[2], I[3]]]));
  return out;                                               // [north, east, south, west sides, (top)]
}
// a beam from p to q (world points with y), w across and d deep
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _y = new THREE.Vector3(0, 1, 0);
function beam(p, q, w, d) {
  const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], l = Math.hypot(dx, dy, dz);
  const g = new THREE.BoxGeometry(w, l, d);
  _q.setFromUnitVectors(_y, _v.set(dx / l, dy / l, dz / l));
  g.applyMatrix4(_m.compose(_v.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), _q, new THREE.Vector3(1, 1, 1)));
  return g;
}

// Upright quads in F or between map points with a picture that repeats along them: rows of one atlas, each row a
// tile `m` metres wide (u wraps) and `h` metres high. face(a, b, y0, y1, row, m0): a on the viewer's left.
function strips(rows) {
  const pos = [], uv = [], nor = [], idx = [];
  function face(a, b, y0, y1, row, m0 = 0, yIn = 0) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, o = pos.length / 3;
    const R = rows[row], f = (y) => R.v0 + (R.v1 - R.v0) * Math.max(0, Math.min(1, y / R.h)), v0 = f(yIn), v1 = f(yIn + y1 - y0);
    pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]);
    uv.push(m0 / R.m, v0, (m0 + l) / R.m, v0, (m0 + l) / R.m, v1, m0 / R.m, v1);
    for (let k = 0; k < 4; k++) nor.push(nx, 0, nz);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  // the four walls of a box in F, standing `out` off its sides
  function box(b, y0, y1, row, out = 0.04, yIn = 0, skip = '') {
    const [s0, s1, t0, t1] = b;
    const c = [at(s0 - out, t0 - out), at(s1 + out, t0 - out), at(s1 + out, t1 + out), at(s0 - out, t1 + out)];
    if (!skip.includes('n')) face(c[1], c[0], y0, y1, row, 0, yIn);
    if (!skip.includes('e')) face(c[2], c[1], y0, y1, row, 0, yIn);
    if (!skip.includes('s')) face(c[3], c[2], y0, y1, row, 0, yIn);
    if (!skip.includes('w')) face(c[0], c[3], y0, y1, row, 0, yIn);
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
  return { face, box, mesh };
}
// an atlas of rows: { name: [tile width m, height m] } -> canvas, rows with v ranges and a painter for each
function atlas(spec, W) {
  const k = paintScale(), rows = {}, list = Object.entries(spec);
  let y = 0;
  for (const [name, [m, h]] of list) { const px = Math.round((h * W) / m); rows[name] = { m, h, y, px }; y += px + 4; }
  const cv = document.createElement('canvas');
  cv.width = Math.round(W * k); cv.height = Math.round(y * k);
  const g = cv.getContext('2d');
  for (const R of Object.values(rows)) {
    R.v0 = 1 - (R.y + R.px) / y; R.v1 = 1 - R.y / y;
    const ppm = W / R.m;
    R.P = painterFor(g, { x: 0, y: R.y / ppm, w: R.m, h: R.h }, ppm, k);
  }
  return { cv, g, rows };
}
function canvasTex(cv, repeat = true) {
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repeat) t.wrapS = THREE.RepeatWrapping;
  return t;
}

// ---------------------------------------------------------------- the pictures
function boards(P, w, y0, y1) {
  P.r(0, y0, w, y1, COL.boards);
  for (let y = y0 + 0.15; y < y1; y += 0.15) P.r(0, y - 0.012, w, y + 0.006, COL.boardLine);
}
function window_(P, s0, y0, s1, y1, cols = 2, rows = 2) {
  P.r(s0 - 0.07, y0 - 0.07, s1 + 0.07, y1 + 0.07, COL.trim);
  P.grad(s0, y0, s1, y1, [[0, '#93a7b2'], [0.5, COL.glass0], [1, COL.glass1]]);
  for (let i = 1; i < cols; i++) { const s = s0 + ((s1 - s0) * i) / cols; P.r(s - 0.035, y0, s + 0.035, y1, COL.trim); }
  for (let j = 1; j < rows; j++) { const y = y0 + ((y1 - y0) * j) / rows; P.r(s0, y - 0.03, s1, y + 0.03, COL.trim); }
}
function paintHall(A) {
  const { WING, NAVE: NV, CROSS: CR, LANT, ANNEX: AX, FENCE: FE } = A.rows;
  // the wings: boards, a pilaster at each bay's edge, the window band high on the wall, the white board under the eaves
  {
    const P = WING.P, w = WING.m;
    boards(P, w, 0, WING.h); P.r(0, 0, w, 0.35, '#8f8d87');
    P.r(0, 0.35, 0.22, WING.h, COL.pilaster); P.r(w - 0.04, 0.35, w, WING.h, COL.pilaster);
    window_(P, 0.45, 2.75, w - 0.3, 3.95, 4, 2);
    P.r(0.22, 2.5, w - 0.04, 2.6, COL.pilaster);
    P.r(0, WING.h - 0.22, w, WING.h, COL.trim);
  }
  // the naves' raised walls: windows all along
  {
    const P = NV.P, w = NV.m;
    P.r(0, 0, w, NV.h, COL.pilaster); boards(P, w, 0, 0.62);
    window_(P, 0.18, 0.75, w - 0.18, 2.05, 3, 2);
    P.r(0, NV.h - 0.2, w, NV.h, COL.trim);
  }
  // the middle block: boards below, the transom band, the upper windows under the eaves
  {
    const P = CR.P, w = CR.m;
    boards(P, w, 0, CR.h); P.r(0, 0, w, 0.35, '#8f8d87');
    P.r(0, 0.35, 0.24, CR.h, COL.pilaster); P.r(w - 0.04, 0.35, w, CR.h, COL.pilaster);
    window_(P, 0.5, 2.4, w - 0.35, 3.1, 3, 1);
    P.r(0.24, 4.7, w - 0.04, 4.85, COL.pilaster);
    window_(P, 0.4, 5.25, w - 0.25, 6.85, 2, 2);
    P.r(0, CR.h - 0.22, w, CR.h, COL.trim);
  }
  // the lantern's windows
  {
    const P = LANT.P, w = LANT.m;
    P.r(0, 0, w, LANT.h, COL.pilaster);
    boards(P, w, 0, 0.42); window_(P, 0.15, 0.55, w - 0.15, LANT.h - 0.2, 2, 2);
    P.r(0, LANT.h - 0.12, w, LANT.h, COL.trim);
  }
  // the low house: boards, a small window now and then
  {
    const P = AX.P, w = AX.m;
    boards(P, w, 0, AX.h); P.r(0, 0, w, 0.3, '#8f8d87');
    P.r(0, 0.3, 0.18, AX.h, COL.pilaster);
    window_(P, 1.6, 1.4, 3.0, 2.3, 2, 1);
    P.r(0, AX.h - 0.18, w, AX.h, COL.trim);
  }
  // the board fence toward the car park: upright boards with dark gaps, a rail along the top
  {
    const P = FE.P, w = FE.m;
    P.r(0, 0, w, FE.h, '#2f3a2e');
    for (let s = 0.01; s < w; s += 0.125) P.r(s, 0, s + 0.1, FE.h - 0.04, s % 0.25 < 0.12 ? '#6f8a66' : '#67815f');
    P.r(0, FE.h - 0.12, w, FE.h, '#5d7656'); P.r(0, 0.3, w, 0.36, 'rgba(0,0,0,0.25)');
  }
}
// decals on their own transparent picture: the hall's letters and doors, the lockers' face, the bridge's lettering
// (regions in pixels, each m metres wide)
const DW = 1024, DH = 480;
const DEC = { letters: { x: 0, y: 0, w: 1024, h: 104, m: 9.0 }, bridge: { x: 0, y: 108, w: 1024, h: 52, m: 16 }, omniva: { x: 0, y: 164, w: 480, h: 214, m: 4.5 }, door: { x: 490, y: 164, w: 384, h: 310, m: 3.6 } };
function paintDecals(g, k) {
  const P = (R) => { const ppm = R.w / R.m; return painterFor(g, { x: R.x / ppm, y: R.y / ppm, w: R.m, h: R.h / ppm }, ppm, k); };
  {
    const L = P(DEC.letters);
    g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowOffsetY = 2 * k;
    L.text('NÕMME TURG', 4.5, 0.43, 0.82, '#2c2622', '700', 0.86, '"Copperplate", "Copperplate Gothic Light", Georgia, "Times New Roman", serif');
    g.restore();
  }
  {
    const B = P(DEC.bridge);
    B.text('1918 | 1936  TTÜ  1986 | 2018', 8, 0.5, 0.52, 'rgba(238,236,232,0.95)', '600', 0, '"Helvetica Neue", Arial, sans-serif');
    B.r(1.2, 0.12, 14.8, 0.17, 'rgba(238,236,232,0.85)');
  }
  {
    const O = P(DEC.omniva), w = 4.5, h = 2.0, ppm = DEC.omniva.w / 4.5;
    O.r(0, 0, w, h, '#e9662c');
    for (let s = 0.15; s < w - 0.1; s += 0.36) for (let y = 0.15; y < h - 0.25; y += 0.3) O.r(s, y, s + 0.33, y + 0.27, 'rgba(255,255,255,0.08)');
    O.r(1.55, 0.7, 2.25, 1.55, '#3b3d40'); O.r(1.65, 0.85, 2.15, 1.45, '#5d6a74');
    g.lineWidth = 0.09 * ppm * k; g.strokeStyle = '#f7efe9';
    g.strokeRect(O.X(0.35), O.Y(1.65), 0.62 * ppm * k, 0.62 * ppm * k);
    O.text('omniva', 3.3, 1.35, 0.26, '#f7efe9', '500');
  }
  {
    const D = P(DEC.door), w = 3.6;
    D.r(0, 0, w, 2.9, '#4c6650');
    for (const s0 of [0.25, w / 2 + 0.05]) { D.r(s0, 0.05, s0 + w / 2 - 0.3, 2.25, '#3e5642'); D.grad(s0 + 0.12, 0.9, s0 + w / 2 - 0.42, 2.1, [[0, '#7e95a0'], [1, '#2b363d']]); }
    D.r(w / 2 - 0.03, 0, w / 2 + 0.03, 2.3, '#2f3f33');
    window_(D, 0.2, 2.42, w - 0.2, 2.82, 4, 1);
  }
}
// Turu plats 5: one storey of each wall, 3 m by 3 m, side by side down one picture
function paintBlock(A) {
  const tile = (R, wall, opts = {}) => {
    const P = R.P, w = R.m;
    P.r(0, 0, w, R.h, wall);
    P.r(0, R.h - 0.05, w, R.h, 'rgba(0,0,0,0.08)');
    if (opts.shop) { P.grad(0.15, 0.2, w - 0.15, 2.6, [[0, '#8193a0'], [1, '#2a333b']]); P.r(0, 2.6, w, 3.0, opts.band || '#3d3f42'); return; }
    if (opts.none) return;
    const s0 = (w - 1.5) / 2;
    P.r(s0 - 0.06, 0.94, s0 + 1.56, 2.56, '#eeeeea');
    P.grad(s0, 1.0, s0 + 1.5, 2.5, [[0, '#7e909c'], [0.6, '#4a5862'], [1, '#262e35']]);
    P.r(s0 + 0.72, 1.0, s0 + 0.78, 2.5, '#eeeeea');
    if (opts.rail) { P.r(s0 - 0.25, 0.9, s0 + 1.75, 0.98, '#e2e2de'); for (let s = s0 - 0.2; s < s0 + 1.75; s += 0.16) P.r(s, 0.05, s + 0.03, 0.95, 'rgba(225,225,220,0.85)'); P.r(s0 - 0.25, 0.0, s0 + 1.75, 0.06, '#cfcfca'); }
  };
  tile(A.rows.pink, '#b98582'); tile(A.rows.red, '#8d3b38'); tile(A.rows.beige, '#d8b382', { rail: true });
  tile(A.rows.green, '#6f8c86'); tile(A.rows.dark, '#3b3d41'); tile(A.rows.shop, '#d8b382', { shop: true, band: '#d8b382' });
  tile(A.rows.plain, '#d8b382', { none: true });
}

// ---------------------------------------------------------------- the place
export function createNommeTurg(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // no map tree inside the hall, the house, the stall rows or the block
  const boxes = [WING_N, WING_S, CROSS, ANNEX, ...ROWS.map((r) => r.slice(0, 4)), ...BLOCK.map((b) => b.slice(0, 4))];
  world.addClearing({ test: (x, z) => { const [s, t] = F.sv(x, z); return boxes.some((b) => s > b[0] - 1 && s < b[1] + 1 && t > b[2] - 1 && t < b[3] + 1); } });
  // what stops a car: the stall rows, the house's lockers, the rack, the bridge's legs (the hall and the block stand on
  // the map's own footprints, which stop cars already)
  const solid = (s0, s1, t0, t1) => { const [x, z] = at((s0 + s1) / 2, (t0 + t1) / 2); return { x, z, yaw: F.YAW, hx: (s1 - s0) / 2, hz: (t1 - t0) / 2 }; };
  world.addSolids([...ROWS.map(([s0, s1, t0, t1]) => solid(s0, s1, t0, t1)), solid(ANNEX[0], ANNEX[1], ANNEX[2] - 0.7, ANNEX[3]), solid(RACK.s, RACK.s + 5.2, RACK.t - 0.25, RACK.t + 0.25)]);

  let built = false, done = false;
  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const hAt = (s, t) => h(...at(s, t));
    const A = areaKit(world, group, { shadows, fenceColour: 0x6d8a66 });
    const p = A.p;
    const addRoof = (parts, hexes) => parts.forEach((g, k) => { p.add(g, Array.isArray(hexes) ? hexes[k] ?? hexes[0] : hexes, 0, 0, 0); g.dispose(); });
    const fascia = (b, y, hex = COL.fascia, d = 0.2) => {
      const [s0, s1, t0, t1] = b, c = [at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)];
      for (let k = 0; k < 4; k++) A.bar(c[k], c[(k + 1) % 4], 0.08, y - d, y, hex, 0);
    };
    const grow = (b, e) => [b[0] - e, b[1] + e, b[2] - e, b[3] + e];

    // ---- the pictures
    const HA = atlas({ WING: [3.3, H.wing], NAVE: [3.1, H.nave - H.wingRoof + 0.3], CROSS: [3.6, H.cross], LANT: [2.6, H.lantern - H.crossTop + 0.4], ANNEX: [3.5, ANNEX_H], FENCE: [1.0, 1.85] }, 256);
    paintHall(HA);
    yield;
    const BA = atlas({ pink: [3, 3], red: [3, 3], beige: [3, 3], green: [3, 3], dark: [3, 3], shop: [3, 3], plain: [3, 3] }, 128);
    paintBlock(BA);
    const k = paintScale(), dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const hallTex = canvasTex(HA.cv), blockTex = canvasTex(BA.cv), decTex = canvasTex(dcv, false);
    const hallMat = new THREE.MeshLambertMaterial({ map: hallTex }), blockMat = new THREE.MeshLambertMaterial({ map: blockTex });
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.35, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });

    // ---- the hall: painted walls on plain cores, the roofs, the lantern
    const g0 = hAt(3.2, 62), y0 = g0 - 0.15;
    const hs = strips(HA.rows);
    for (const W of [WING_N, WING_S]) {
      hs.box(W, y0, g0 + H.wing, 'WING', 0.04, -0.15, W === WING_N ? 's' : 'n');
      A.box(F, (W[0] + W[1]) / 2, (W[2] + W[3]) / 2, W[1] - W[0], W[3] - W[2], -0.5, H.wing - 0.05, 0x6f856c, g0);
    }
    // the naves over the wings' roofs, split by the middle block
    for (const N of [[NAVE[0], NAVE[1], NAVE[2], CROSS[2]], [NAVE[0], NAVE[1], CROSS[3], NAVE[3]]]) {
      hs.box(N, g0 + H.wingRoof - 0.3, g0 + H.nave, 'NAVE', 0.04, 0, N[2] === NAVE[2] ? 's' : 'n');
      A.box(F, (N[0] + N[1]) / 2, (N[2] + N[3]) / 2, N[1] - N[0], N[3] - N[2], H.wing - 0.1, H.nave - 0.05, 0x5f775f, g0);
    }
    hs.box(CROSS, y0, g0 + H.cross, 'CROSS', 0.04, -0.15);
    A.box(F, (CROSS[0] + CROSS[1]) / 2, (CROSS[2] + CROSS[3]) / 2, CROSS[1] - CROSS[0], CROSS[3] - CROSS[2], -0.5, H.cross - 0.05, 0x6f856c, g0);
    hs.box(LANTERN, g0 + H.crossTop - 0.4, g0 + H.lantern, 'LANT', 0.04, 0);
    A.box(F, (LANTERN[0] + LANTERN[1]) / 2, (LANTERN[2] + LANTERN[3]) / 2, LANTERN[1] - LANTERN[0], LANTERN[3] - LANTERN[2], H.crossTop - 0.5, H.lantern - 0.05, 0x5f775f, g0);
    yield;
    // roofs: the wings' lean-to roofs round the naves, the naves' hips, the middle block's hip round the lantern, the
    // lantern's pyramid and its finial
    const eave = 0.45;
    addRoof(ringRoof(grow(WING_N, eave), [NAVE[0], NAVE[1], NAVE[2], WING_N[3] + eave], g0 + H.wing - 0.05, g0 + H.wingRoof, false), COL.roof);
    addRoof(ringRoof(grow(WING_S, eave), [NAVE[0], NAVE[1], WING_S[2] - eave, NAVE[3]], g0 + H.wing - 0.05, g0 + H.wingRoof, false), COL.roof);
    const mid = (NAVE[0] + NAVE[1]) / 2;
    addRoof(ringRoof(grow([NAVE[0], NAVE[1], NAVE[2], CROSS[2]], 0.35), [mid, mid, NAVE[2] + 2.6, CROSS[2] + 1], g0 + H.nave - 0.05, g0 + H.naveTop), COL.roof);
    addRoof(ringRoof(grow([NAVE[0], NAVE[1], CROSS[3], NAVE[3]], 0.35), [mid, mid, CROSS[3] - 1, NAVE[3] - 2.6], g0 + H.nave - 0.05, g0 + H.naveTop), COL.roof);
    addRoof(ringRoof(grow(CROSS, 0.5), LANTERN, g0 + H.cross - 0.05, g0 + H.crossTop), COL.roof);
    const lc = [(LANTERN[0] + LANTERN[1]) / 2, (LANTERN[2] + LANTERN[3]) / 2];
    addRoof(ringRoof(grow(LANTERN, 0.35), [lc[0], lc[0], lc[1], lc[1]], g0 + H.lantern - 0.05, g0 + H.lanternTop), COL.roofDark);
    { const [x, z] = at(...lc); p.box(0.5, 0.35, 0.5, COL.roofDark, x, g0 + H.lanternTop + 0.1, z, F.YAW); p.add(new THREE.CylinderGeometry(0.03, 0.05, 1.1, 6), 0xcfd3d6, x, g0 + H.lanternTop + 0.8, z); }
    // the white boards under the eaves and the gutters' downpipes at the corners
    for (const [b, y] of [[grow(WING_N, eave), H.wing], [grow(WING_S, eave), H.wing], [grow(CROSS, 0.5), H.cross], [grow(LANTERN, 0.35), H.lantern]]) fascia(b, g0 + y - 0.02);
    for (const [s, t] of [[WING_N[0], WING_N[2]], [WING_N[1], WING_N[2]], [WING_S[0], WING_S[3]], [WING_S[1], WING_S[3]], [CROSS[0], CROSS[2]], [CROSS[0], CROSS[3]], [CROSS[1], CROSS[2]], [CROSS[1], CROSS[3]]]) {
      const [x, z] = at(s + Math.sign(s - 3.2) * 0.12, t + Math.sign(t - 62) * 0.12), top = t > CROSS[2] - 0.1 && t < CROSS[3] + 0.1 ? H.cross : H.wing;
      p.add(new THREE.CylinderGeometry(0.06, 0.06, top, 6), 0xb7bcbf, x, g0 + top / 2 - 0.2, z);
    }
    yield;
    // the front: the doors, the canopy over them, NÕMME TURG on the wall above; benches, a bin and the beds by it
    const decal = (a, b, y0d, y1d, R, out = 0.07) => {
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l;
      const A2 = [a[0] + nx * out, a[1] + nz * out], B2 = [b[0] + nx * out, b[1] + nz * out];
      const o = decalPos.length / 3;
      decalPos.push(A2[0], y0d, A2[1], B2[0], y0d, B2[1], B2[0], y1d, B2[1], A2[0], y1d, A2[1]);
      const u0 = R.x / DW, u1 = (R.x + R.w) / DW, v0 = 1 - (R.y + R.h) / DH, v1 = 1 - R.y / DH;
      decalUv.push(u0, v0, u1, v0, u1, v1, u0, v1);
      for (let q = 0; q < 4; q++) decalNor.push(nx, 0, nz);
      decalIdx.push(o, o + 1, o + 2, o, o + 2, o + 3);
    };
    const decalPos = [], decalUv = [], decalNor = [], decalIdx = [];
    const fx = CROSS[0], dc = 62.3;                          // the west face and the middle of the doors along it
    decal(at(fx, dc - 1.8), at(fx, dc + 1.8), g0, g0 + 2.9, DEC.door, 0.06);
    decal(at(fx, dc - 4.5), at(fx, dc + 4.5), g0 + 4.0, g0 + 4.9, DEC.letters, 0.09);
    {
      const s = fx - 0.9, [x, z] = at(s, dc);
      p.box(1.9, 0.14, 5.4, COL.roofDark, x, g0 + 3.45, z, F.YAW);
      p.box(1.9, 0.05, 5.4, 0xd9dcd6, x, g0 + 3.37, z, F.YAW);
      for (const dt of [-2.55, 2.55]) A.bar(at(fx - 0.05, dc + dt), at(fx - 1.75, dc + dt), 0.06, 3.15, 3.38, 0x4b5a4c, g0);
    }
    for (const t of [49.5, 52.6, 71.5]) {                    // benches along the wings' west walls, facing the street
      const [x, z] = at(-4.6, t), y = h(x, z);
      p.box(0.45, 0.06, 1.8, 0x7a5a3e, x, y + 0.45, z, F.YAW); p.box(0.06, 0.4, 1.8, 0x7a5a3e, x - 0.2 * 0.914, y + 0.7, z + 0.2 * 0.406, F.YAW);
      for (const dt of [-0.75, 0.75]) { const [lx, lz] = at(-4.6, t + dt); p.box(0.5, 0.45, 0.06, 0x3f4245, lx, y + 0.22, lz, F.YAW); }
    }
    { const [x, z] = at(-4.9, 54.6), y = h(x, z); p.add(new THREE.CylinderGeometry(0.3, 0.27, 0.75, 10), 0xb9b6ae, x, y + 0.37, z); }
    A.bushes([[...at(-5.2, 56.8), 2.2, 0.9], [...at(-5.0, 59.0), 1.6, 0.7], ...[69.5, 71.8, 74.2, 76.6, 79.0, 81.3].map((t, i) => [...at(-4.5, t), 2.3, 0.8 + (i % 3) * 0.18])]);
    yield;

    // ---- the low house, its lockers and the rack
    {
      const gA = hAt(4, 29.8), aw = ANNEX[1] - ANNEX[0];
      hs.box(ANNEX, gA - 0.15, gA + ANNEX_H, 'ANNEX', 0.04, -0.15);
      A.box(F, (ANNEX[0] + ANNEX[1]) / 2, (ANNEX[2] + ANNEX[3]) / 2, aw, ANNEX[3] - ANNEX[2], -0.4, ANNEX_H - 0.05, 0x6f856c, gA);
      const ac = (ANNEX[0] + ANNEX[1]) / 2;
      addRoof(ringRoof(grow(ANNEX, 0.4), [ANNEX[0] + 2.2, ANNEX[1] - 2.2, 29.75, 29.75], gA + ANNEX_H - 0.05, gA + ANNEX_H + 1.1), COL.roof);
      fascia(grow(ANNEX, 0.4), gA + ANNEX_H - 0.03);
      void ac;
      // the lockers against the north wall, their face a picture; the small parcel box beside them
      const [l0, l1] = LOCKERS, lt = ANNEX[2] - 0.32;
      A.box(F, (l0 + l1) / 2, lt, l1 - l0, 0.6, 0, 2.05, 0xe36a2e, gA);
      A.box(F, (l0 + l1) / 2, lt, l1 - l0 + 0.1, 0.66, 2.05, 2.13, 0x8c8f92, gA);
      decal(at(l1, lt - 0.3), at(l0, lt - 0.3), gA + 0.02, gA + 2.02, DEC.omniva, 0.0);
      A.box(F, l1 + 0.45, ANNEX[2] - 0.25, 0.55, 0.42, 0.75, 1.35, 0xe36a2e, gA);
      A.box(F, l1 + 0.45, ANNEX[2] - 0.25, 0.12, 0.12, 0, 0.75, 0x2d2f31, gA);
      // NÕMME: bent steel tubes, each letter drawn twice 16 cm apart
      const gy = hAt(RACK.s + 2.5, RACK.t), T = 0.045, steel = 0x9ea4a9;
      const L = {
        N: [[[0, 0], [0, 0.95]], [[0, 0.95], [0.72, 0]], [[0.72, 0], [0.72, 0.95]]],
        M: [[[0, 0], [0, 0.95]], [[0, 0.95], [0.45, 0.32]], [[0.45, 0.32], [0.9, 0.95]], [[0.9, 0.95], [0.9, 0]]],
        E: [[[0.62, 0.95], [0, 0.95]], [[0, 0.95], [0, 0]], [[0, 0], [0.62, 0]], [[0, 0.48], [0.5, 0.48]]],
      };
      const ring = new THREE.TorusGeometry(0.4, T * 0.55, 5, 18);
      // (read from the car park, north of it: the word runs from east to west, each letter drawn toward the west)
      let s = RACK.s + 5.2;
      for (const ch of ['N', 'O', 'M', 'M', 'E']) {
        for (const dt of [-0.08, 0.08]) {
          const t = RACK.t + dt, P3 = (a, y) => { const [x, z] = at(s - a, t); return [x, gy + y, z]; };
          if (ch === 'O') {
            const [x, z] = at(s - 0.42, t);
            p.add(ring, steel, x, gy + 0.46, z, F.YAW);
            for (const [a0, y0t, a1, y1t] of [[0.12, 1.0, 0.3, 1.1], [0.3, 1.1, 0.52, 1.0], [0.52, 1.0, 0.72, 1.1]]) { const g = beam(P3(a0, y0t), P3(a1, y1t), T, T); p.add(g, steel, 0, 0, 0); g.dispose(); }
          } else for (const [[a0, y0t], [a1, y1t]] of L[ch]) { const g = beam(P3(a0, y0t), P3(a1, y1t), T, T); p.add(g, steel, 0, 0, 0); g.dispose(); }
        }
        s -= ch === 'M' ? 1.15 : ch === 'O' ? 1.05 : 0.98;
      }
      ring.dispose();
    }
    yield;

    // ---- the stall rows
    {
      const awn = [], awnUv = [];                            // striped awnings: one small mesh
      const pushAwn = (a, b, c, d) => { awn.push(...a, ...b, ...c, ...a, ...c, ...d); const l = Math.hypot(b[0] - a[0], b[2] - a[2]) / 0.5; awnUv.push(0, 0, l, 0, l, 1, 0, 0, l, 1, 0, 1); };
      let n = 0;
      for (const [s0, s1, t0, t1, side] of ROWS) {
        const gS = hAt((s0 + s1) / 2, (t0 + t1) / 2), front = side < 0 ? t0 : t1, back = side < 0 ? t1 : t0, inset = 1.1;
        const tf = front - side * inset;                     // the counters' wall, set back under the roof
        const body = side < 0 ? [s0, s1, tf, t1] : [s0, s1, t0, tf];
        A.box(F, (s0 + s1) / 2, (body[2] + body[3]) / 2, s1 - s0, body[3] - body[2], -0.3, 2.45, COL.stallWall, gS);
        // the roof, a gable along the row, broken every few metres by a white gable board
        const tm = (t0 + t1) / 2;
        addRoof(ringRoof([s0 - 0.25, s1 + 0.25, t0 - 0.35, t1 + 0.35], [s0 - 0.25, s1 + 0.25, tm, tm], gS + 2.5, gS + 3.75), [COL.stallRoof, COL.white, COL.stallRoof, COL.white]);
        const nseg = Math.max(1, Math.round((s1 - s0) / SEG));
        for (let i = 0; i <= nseg; i++) {
          const s = s0 + ((s1 - s0) * i) / nseg;
          for (const e of [t0 - 0.35, t1 + 0.35]) { const g = beam([...at(s, e).slice(0, 1), gS + 2.47, at(s, e)[1]], [at(s, tm)[0], gS + 3.8, at(s, tm)[1]], 0.3, 0.06); p.add(g, COL.white, 0, 0, 0); g.dispose(); }
        }
        // the counters, the goods on them, the awnings over them; between the stalls a green board wall (and toward
        // the car park the fence)
        for (let i = 0; i < nseg; i++) {
          const a = s0 + ((s1 - s0) * i) / nseg, b = s0 + ((s1 - s0) * (i + 1)) / nseg, c = (a + b) / 2, open = Math.min(4.2, b - a - 1.6);
          const tc = front - side * 0.45;                    // counters just inside the roof's edge
          A.box(F, c, tc, open, 0.6, 0, 0.9, 0x7f966f, gS);
          A.box(F, c, tc, open + 0.1, 0.66, 0.9, 0.96, 0xc9b28a, gS);
          for (let j = 0; j < 5; j++) {
            const sj = c - open / 2 + 0.45 + (j * (open - 0.9)) / 4, hue = [0xd9822b, 0xc0392b, 0x7fa83a, 0xe0b53a, 0xa4452f][(i + j + n) % 5];
            A.box(F, sj, tc, 0.55, 0.4, 0.96, 1.18, 0x9a7b55, gS); A.box(F, sj, tc, 0.5, 0.36, 1.18, 1.27, hue, gS);
          }
          for (const [s2, s3] of [[a, c - open / 2], [c + open / 2, b]]) A.box(F, (s2 + s3) / 2, front - side * 0.06, s3 - s2, 0.12, 0, 2.45, COL.stallWall, gS);
          const e0 = front + side * 0.35, e1 = front + side * 1.6, P3 = (s, t, y) => { const [x, z] = at(s, t); return [x, gS + y, z]; };
          pushAwn(P3(c - open / 2 - 0.2, e0, 2.45), P3(c + open / 2 + 0.2, e0, 2.45), P3(c + open / 2 + 0.2, e1, 1.95), P3(c - open / 2 - 0.2, e1, 1.95));
          if (side < 0) {
            const tF = front - 1.75;
            for (const [s2, s3] of [[a, c - open / 2 - 0.3], [c + open / 2 + 0.3, b]]) {
              if (s3 - s2 < 0.4) continue;
              const fy = hAt((s2 + s3) / 2, tF) - 0.05;
              hs.face(at(s3, tF - 0.03), at(s2, tF - 0.03), fy, fy + 1.85, 'FENCE'); hs.face(at(s2, tF + 0.03), at(s3, tF + 0.03), fy, fy + 1.85, 'FENCE');
              for (const s4 of [s2, s3]) { const [x, z] = at(s4, tF); p.box(0.09, 1.95, 0.09, 0x4f6449, x, fy + 0.95, z, F.YAW); }
            }
          }
        }
        if ((++n & 1) === 0) yield;
      }
      const cv = document.createElement('canvas'); cv.width = 32; cv.height = 4;
      const g = cv.getContext('2d'); g.fillStyle = '#f3ecd6'; g.fillRect(0, 0, 32, 4); g.fillStyle = '#e1b23a'; g.fillRect(0, 0, 16, 4);
      const at2 = canvasTex(cv); at2.colorSpace = THREE.SRGBColorSpace;
      const ag = new THREE.BufferGeometry();
      ag.setAttribute('position', new THREE.Float32BufferAttribute(awn, 3)); ag.setAttribute('uv', new THREE.Float32BufferAttribute(awnUv, 2)); ag.computeVertexNormals();
      const am = new THREE.Mesh(ag, new THREE.MeshLambertMaterial({ map: at2, side: THREE.DoubleSide }));
      am.castShadow = shadows; am.receiveShadow = true; am.matrixAutoUpdate = false;
      group.add(am);
      jobs.upload(at2);
    }
    yield;

    // ---- Turu plats 5: cores, floors of painted storeys, flat roofs with their edges
    const bs = strips(BA.rows);
    {
      const corners = (b) => [at(b[0], b[2]), at(b[1], b[2]), at(b[1], b[3]), at(b[0], b[3])];
      for (const [s0, s1, t0, t1, top, skin] of BLOCK) {
        const b = [s0, s1, t0, t1], gB = Math.min(...corners(b).map(([x, z]) => h(x, z))) - 0.3;
        A.box(F, (s0 + s1) / 2, (t0 + t1) / 2, s1 - s0, t1 - t0, 0, top - gB - 0.02, 0x55585c, gB);
        if (skin === 'dark') { bs.box(b, top - 3.0, top, 'dark', 0.05); continue; }
        const base = gB;
        // the ground floor: shops along the road (the beige wing's east side, the tower's north side), else wall
        if (skin === 'beige' && top > 60) { bs.box(b, base, base + 3, 'shop', 0.05, 0, 'nsw'); bs.box(b, base, base + 3, skin, 0.05, 0, 'e'); }
        else if (skin === 'pink') { bs.box(b, gB, base + 3, 'shop', 0.05, 0, 'esw'); bs.box(b, gB, base + 3, skin, 0.05, 0, 'n'); }
        else bs.box(b, base, base + 3, skin, 0.05);
        let y = base + 3;
        for (; y + 3 <= top - 0.5; y += 3) {
          bs.box(b, y, y + 3, skin, 0.05);
          if (skin === 'pink') bs.face(at(s1 + 0.08, t0 - 0.08), at(s1 - 3.4, t0 - 0.08), y, y + 3, 'red');
        }
        if (top - y > 0.05) bs.box(b, y, top, skin, 0.05);
        fascia([s0 - 0.08, s1 + 0.08, t0 - 0.08, t1 + 0.08], top + 0.12, 0x8d8f92, 0.25);
      }
    }
    yield;
    {
      const hm = hs.mesh(hallMat); hm.castShadow = shadows; group.add(hm);
      const bm = bs.mesh(blockMat); bm.castShadow = shadows; group.add(bm);
    }
    yield 'frame';
    jobs.upload(hallTex);
    yield 'frame';
    jobs.upload(blockTex);
    yield;

    // ---- the footbridge
    const deck = world.decks.find(isBridge);
    if (deck) {
      const P = deck.pts, mi = 2 + Math.floor((P[0].length - 2) / 2), hw = deck.hw, RED = 0xb8323d, RED2 = 0x9a2834, UNDER = 0xc3c6c8, RAIL = 0xd5d9dc;
      const off = (q, nx, nz, d) => [q[0] + nx * d, q[1] + nz * d];
      for (let i = 0; i + 1 < P.length; i++) {
        const a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
        const ya = a[mi], yb = b[mi], ym = (ya + yb) / 2;
        for (const side of [-1, 1]) {
          const A1 = off(a, nx, nz, side * (hw + 0.06)), B1 = off(b, nx, nz, side * (hw + 0.06));
          A.bar(A1, B1, 0.12, ym - 1.25, ym + 0.08, RED, 0);
          A.bar(off(a, nx, nz, side * (hw - 0.25)), off(b, nx, nz, side * (hw - 0.25)), 0.55, ym - 1.38, ym - 1.22, RED2, 0);
          // the railing: posts, a hand rail, two bars and a kick plate
          const R1 = off(a, nx, nz, side * (hw - 0.1)), R2 = off(b, nx, nz, side * (hw - 0.1));
          A.bar(R1, R2, 0.07, ym + 1.05, ym + 1.13, RAIL, 0);
          A.bar(R1, R2, 0.03, ym + 0.55, ym + 0.58, RAIL, 0);
          A.bar(R1, R2, 0.03, ym + 0.3, ym + 0.33, RAIL, 0);
          A.bar(R1, R2, 0.03, ym + 0.08, ym + 0.2, RAIL, 0);
          if (i % 1 === 0) p.box(0.05, 1.1, 0.05, RAIL, R1[0], ya + 0.55, R1[1]);
          if (side < 0 && i % 3 === 1 && i > 2 && i < P.length - 5) {   // flower boxes on the market side
            const Q = off([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], nx, nz, side * (hw + 0.22));
            p.box(1.1, 0.32, 0.36, 0x6e4a33, Q[0], ym + 0.95, Q[1], Math.atan2(-dz, dx));
            p.box(1.0, 0.18, 0.3, i % 2 ? 0xc94b6a : 0x5f8c46, Q[0], ym + 1.19, Q[1], Math.atan2(-dz, dx));
          }
        }
        // the underside: a pale plate between the girders and a rib across now and then
        const M = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
        p.box(l + 0.02, 0.06, hw * 2 - 0.2, UNDER, M[0], ym - 1.2, M[1], Math.atan2(-dz, dx));
        p.box(0.16, 0.5, hw * 2 - 0.2, UNDER, a[0], ya - 0.95, a[1], Math.atan2(-dz, dx));
        if ((i & 7) === 7 && jobs.late()) yield;
      }
      // the lettering along both sides, over the road
      {
        let k0 = 0, best = 1e9;
        for (let i = 0; i < P.length; i++) { const [s] = F.sv(P[i][0], P[i][1]); if (Math.abs(s - 6) < best) { best = Math.abs(s - 6); k0 = i; } }
        const a = P[Math.max(0, k0 - 4)], b = P[Math.min(P.length - 1, k0 + 4)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l, nx = -uz, nz = ux;
        const c = P[k0], y = c[mi], L2 = 7.2;
        for (const side of [-1, 1]) {
          const o = hw + 0.13, A1 = [c[0] + nx * o * side - ux * L2, c[1] + nz * o * side - uz * L2], B1 = [c[0] + nx * o * side + ux * L2, c[1] + nz * o * side + uz * L2];
          // a on the viewer's left: from the north (side 1) the west end, from the south the east end
          if (side > 0) decal(A1, B1, y - 1.0, y - 0.28, DEC.bridge, 0); else decal(B1, A1, y - 1.0, y - 0.28, DEC.bridge, 0);
        }
      }
      // the white V legs where the map had its piers, a tie across each, a pale footing
      for (const [px, pz] of deck.pr || []) {
        let k1 = 0, best = 1e9;
        for (let i = 0; i < P.length; i++) { const q = Math.hypot(P[i][0] - px, P[i][1] - pz); if (q < best) { best = q; k1 = i; } }
        const a = P[Math.max(0, k1 - 1)], b = P[Math.min(P.length - 1, k1 + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
        const fy = h(px, pz), top = P[k1][mi] - 1.38, spread = Math.min(4.2, (top - fy) * 0.42);
        const foot = [px, fy - 0.2, pz];
        const tops = [-1, 1].map((e) => [px + ux * spread * e, top, pz + uz * spread * e]);
        for (const tq of tops) { const g = beam(foot, tq, 0.45, 0.55); p.add(g, 0xeeeeec, 0, 0, 0); g.dispose(); }
        const f = 0.38, mid2 = tops.map((tq) => [foot[0] + (tq[0] - foot[0]) * f, foot[1] + (tq[1] - foot[1]) * f, foot[2] + (tq[2] - foot[2]) * f]);
        { const g = beam(mid2[0], mid2[1], 0.3, 0.35); p.add(g, 0xeeeeec, 0, 0, 0); g.dispose(); }
        p.box(1.3, 0.5, 1.3, 0xb7b5ae, px, fy + 0.05, pz, Math.atan2(-uz, ux));
      }
    }
    yield;
    {
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2; dm.receiveShadow = true;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(decTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![at(3, 62), at(-50, 46), at(60, 35), at(5, -44.7), at(-25, -44.7)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'nomme turg');
    },
  };
}
