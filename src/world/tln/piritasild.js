// The Pirita bridge and the houses round it, on the Pirita-Kose lap (Martin, 30 Nov 2026, with 16 Street View shots of
// June to August 2024 and four more: "detail the houses on the merivälja tee. when coming from kloostrimetsa, at the end
// of the straight there is a white building, turning left there is this lihapood. then on the right again a white wide
// house. detail the road before the bridge, detail the bridge start, the lamps in the middle, the bridge barriers and
// the houses near the bridge and across the river ... also this house on the right after the bridge (with the smallish
// tower). and also at the end of the pirita tee straight the house on the right").
//
// Each house is drawn by hand where the map's own block stood (hidden: piritaSildWalls), from the photos, the OSM
// outlines and the air photo:
//  - Pirita Vaba Aja Keskus (Merivälja tee 3), straight ahead at the end of Kloostrimetsa tee: white, one storey with a
//    deep porch on square columns and its red name on the beam over them, the grey low hipped roofs with red eaves,
//    the upper storey in the middle and the lower one on the right, the yellow panel by the corner.
//  - Jaani Lihapood (Merivälja tee 22), on the left past the turn: a pale box with a glass front under a dark grey band
//    with its name, the plain wall to the road, the low glass annex, the clipped shrubs and the flower basket's pole.
//  - Merivälja tee 1 (Wine Way, Uusmaa, Glasaken), on the right: two storeys, long, both ends round; the upper floor's
//    row of windows on a colonnade of round pillars, a thin dark canopy, the black glass end, the long white canopy on
//    posts beyond it, the bronze globe on its pole in the planted round island in front.
//  - The district office by the river (Kloostri tee 6) and the white villa beside it keep the map's blocks, white with
//    dark roofs; the three flags on the river side, motor boats along the quay.
//  - Across the river: the Kalev yacht club (Pirita tee 13, "the house with the smallish tower"): the white tower with
//    red trim, round portholes, the cabin and its balcony on top and a mast; the two-storey clapboard house with its
//    gable to the road; the red-brown deck between them with its stairs and banner; six flag poles and the hedge. The
//    marina's yachts with their masts on the pontoons, the red Kalev billboard by the bank.
//  - Purje 1 at the end of the Pirita tee straight: the yellow wooden house with its blue tin roofs, white trim, the small
//    tower of its cross wing, the porch, and the blue board fence round the corner.
// And the bridge (createPiritaSild's bridge part, laid along the lap): the raised middle strip of red hexagon paving
// between low concrete walls (solid, the lap's right-hand side there) from just before the bridge to just past it, its
// twin lamps with the Estonian flag banners, the big grey flower bowls, the orange-red railings with bowed posts along
// both outer edges in place of the map's plain ones (decks.js `nr`), their concrete end posts, and the black bollards at
// the footways' edges. Nothing stands on the carriageway.
//
// Everything is built near the car, a house at a time, through the work queue, in plain coloured shapes (no painted
// walls: one small picture holds the names and the billboard).
import * as THREE from 'three';
import { breakableBollards } from './bollards.js';
import { lapShapes } from './lapshapes.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours, leafyPlants } from '../streetkit.js';
import { FORGE, offer } from '../forge.js';

// ---------------------------------------------------------------------------------------------------------------------
// a frame on the map: origin o, u the unit way from o towards a, w square to it (to the left of u seen from above);
// P(u, w) the map point
function frame(o, a) {
  const l = Math.hypot(a[0] - o[0], a[1] - o[1]), ux = (a[0] - o[0]) / l, uz = (a[1] - o[1]) / l, wx = -uz, wz = ux;
  return { o, ux, uz, wx, wz, P: (u, w) => [o[0] + ux * u + wx * w, o[1] + uz * u + wz * w], yaw: Math.atan2(-uz, ux) };
}

// plain coloured shapes, one mesh in the end
export function shapes() {
  const pos = [], col = [], idx = [], C = new THREE.Color();
  const push = (p, hex, k) => { pos.push(p[0], p[1], p[2]); C.setHex(hex); col.push(C.r * k, C.g * k, C.b * k); };
  // four corners [x, y, z] round it
  function quad(a, b, c, d, hex, k = 1) {
    const n = pos.length / 3;
    push(a, hex, k); push(b, hex, k); push(c, hex, k); push(d, hex, k);
    idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  function tri(a, b, c, hex, k = 1) { const n = pos.length / 3; push(a, hex, k); push(b, hex, k); push(c, hex, k); idx.push(n, n + 1, n + 2); }
  // an upright face from map point p to q between heights y0 and y1 (or [y0p, y0q], [y1p, y1q])
  function wall(p, q, y0, y1, hex, k = 1) {
    const a0 = Array.isArray(y0) ? y0 : [y0, y0], a1 = Array.isArray(y1) ? y1 : [y1, y1];
    quad([p[0], a0[0], p[1]], [q[0], a0[1], q[1]], [q[0], a1[1], q[1]], [p[0], a1[0], p[1]], hex, k);
  }
  // a box w long along yaw, d across, from y0 to y1, its foot's middle at (x, z)
  function box(x, z, y0, y1, w, d, yaw, hex, top = hex, sides = true) {
    const cs = Math.cos(yaw), sn = Math.sin(yaw);
    const c = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([a, b]) => [x + a * cs + b * sn, z - a * sn + b * cs]);
    if (sides) for (let k = 0; k < 4; k++) wall(c[k], c[(k + 1) % 4], y0, y1, hex, k % 2 ? 0.88 : 1);
    if (top !== null) quad(...c.map((q) => [q[0], y1, q[1]]), top);
    return c;
  }
  // a bar of square section t between two points [x, y, z]
  function bar(p, q, t, hex, k = 1) {
    const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], l = Math.hypot(...d) || 1;
    d[0] /= l; d[1] /= l; d[2] /= l;
    let s = Math.abs(d[1]) > 0.95 ? [1, 0, 0] : [d[2], 0, -d[0]];
    const sl = Math.hypot(...s); s = s.map((v) => (v / sl) * t / 2);
    const u = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]];
    const ul = Math.hypot(...u) || 1, U = u.map((v) => (v / ul) * t / 2);
    const c = (o, a, b) => [o[0] + s[0] * a + U[0] * b, o[1] + s[1] * a + U[1] * b, o[2] + s[2] * a + U[2] * b];
    const ring = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
    for (let j = 0; j < 4; j++) {
      const [a, b] = ring[j], [a2, b2] = ring[(j + 1) % 4];
      quad(c(p, a, b), c(p, a2, b2), c(q, a2, b2), c(q, a, b), hex, k * (j % 2 ? 0.86 : 1));
    }
  }
  // an n-sided upright post
  function post(x, z, y0, y1, r, hex, n = 6, r1 = r) {
    for (let j = 0; j < n; j++) {
      const a = (j / n) * Math.PI * 2, b = ((j + 1) / n) * Math.PI * 2;
      quad([x + Math.cos(a) * r, y0, z + Math.sin(a) * r], [x + Math.cos(b) * r, y0, z + Math.sin(b) * r], [x + Math.cos(b) * r1, y1, z + Math.sin(b) * r1], [x + Math.cos(a) * r1, y1, z + Math.sin(a) * r1], hex, 0.84 + 0.16 * Math.abs(Math.cos(a + 0.7)));
    }
  }
  // a flat polygon [[x, z]...] at height y (or y(x, z))
  function flat(ring, y, hex, k = 1) {
    const pts = ring.map((p) => new THREE.Vector2(p[0], p[1]));
    const tris = THREE.ShapeUtils.triangulateShape(pts, []);
    const n = pos.length / 3;
    for (const p of ring) push([p[0], typeof y === 'function' ? y(p[0], p[1]) : y, p[1]], hex, k);
    for (const t of tris) idx.push(n + t[0], n + t[1], n + t[2]);
  }
  // the walls of an outline from y0 to y1 and a flat top (top: colour or null)
  function prism(ring, y0, y1, hex, top = null) {
    for (let j = 0; j < ring.length; j++) wall(ring[j], ring[(j + 1) % ring.length], y0, y1, hex, 0.92 + 0.08 * ((j * 7) % 3) / 2);
    if (top !== null) flat(ring, y1, top);
  }
  // a hipped roof over the rectangle c (four map corners in order round it), eaves at y, rising `rise`, out over the
  // walls by `over`; trim: the eaves' fascia colour
  function hip(c, y, rise, over, hex, trim = null) {
    const m = [(c[0][0] + c[2][0]) / 2, (c[0][1] + c[2][1]) / 2];
    const e = c.map((p) => { const dx = p[0] - m[0], dz = p[1] - m[1], l = Math.hypot(dx, dz); return [p[0] + (dx / l) * over * 1.414, p[1] + (dz / l) * over * 1.414]; });
    const l01 = Math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]), l12 = Math.hypot(e[2][0] - e[1][0], e[2][1] - e[1][1]);
    // the ridge runs along the longer sides, half the shorter side in from each end
    const long = l01 >= l12, half = (long ? l12 : l01) / 2;
    const A = long ? [e[0], e[1], e[2], e[3]] : [e[1], e[2], e[3], e[0]];
    const L = long ? l01 : l12, ux = (A[1][0] - A[0][0]) / L, uz = (A[1][1] - A[0][1]) / L;
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    const s0 = mid(A[0], A[3]), s1 = mid(A[1], A[2]);
    const r0 = [s0[0] + ux * Math.min(half, L / 2), y + rise, s0[1] + uz * Math.min(half, L / 2)], r1 = [s1[0] - ux * Math.min(half, L / 2), y + rise, s1[1] - uz * Math.min(half, L / 2)];
    const E = A.map((p) => [p[0], y, p[1]]);
    quad(E[0], E[1], r1, r0, hex, 1); quad(E[2], E[3], r0, r1, hex, 0.9);
    tri(E[1], E[2], r1, hex, 0.95); tri(E[3], E[0], r0, hex, 0.85);
    if (trim !== null) for (let j = 0; j < 4; j++) wall(A[j], A[(j + 1) % 4], y - 0.22, y + 0.02, trim);
  }
  // a gable roof over c, the ridge along c0..c1 (and c3..c2), gable walls in `gableHex` under the two ends
  function gable(c, y, rise, over, hex, gableHex, trim = null) {
    const ux = c[1][0] - c[0][0], uz = c[1][1] - c[0][1], L = Math.hypot(ux, uz), dx = ux / L, dz = uz / L;
    const ox = c[3][0] - c[0][0], oz = c[3][1] - c[0][1], W = Math.hypot(ox, oz), ex = ox / W, ez = oz / W;
    const pt = (u, w) => [c[0][0] + dx * u + ex * w, c[0][1] + dz * u + ez * w];
    const a = pt(-over, -over), b = pt(L + over, -over), cc = pt(L + over, W + over), d = pt(-over, W + over);
    const ra = pt(-over, W / 2), rb = pt(L + over, W / 2), drop = (rise / (W / 2)) * over;
    quad([a[0], y - drop, a[1]], [b[0], y - drop, b[1]], [rb[0], y + rise, rb[1]], [ra[0], y + rise, ra[1]], hex, 1);
    quad([cc[0], y - drop, cc[1]], [d[0], y - drop, d[1]], [ra[0], y + rise, ra[1]], [rb[0], y + rise, rb[1]], hex, 0.88);
    for (const u of [0, L]) { const p = pt(u, 0), q = pt(u, W), r = pt(u, W / 2); tri([p[0], y, p[1]], [q[0], y, q[1]], [r[0], y + rise, r[1]], gableHex, 0.95); }
    if (trim !== null) {
      for (const u of [-over, L + over]) {
        const p = pt(u, -over), q = pt(u, W + over), r = pt(u, W / 2);
        bar([p[0], y - drop + 0.05, p[1]], [r[0], y + rise + 0.05, r[1]], 0.16, trim);
        bar([r[0], y + rise + 0.05, r[1]], [q[0], y - drop + 0.05, q[1]], 0.16, trim);
      }
    }
  }
  // a window on the face p..q (map points, the outside on the face's right seen from above when `side` is 1), from
  // along a to b metres and y0 to y1: a frame and the glass inset in it
  function win(p, q, a, b, y0, y1, glass, frame, side = 1, fw = 0.08, out = 0.03) {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / l, uz = (q[1] - p[1]) / l, nx = -uz * side, nz = ux * side;
    const at = (s, o) => [p[0] + ux * s + nx * o, p[1] + uz * s + nz * o];
    if (frame !== null) wall(at(a, out), at(b, out), y0, y1, frame);
    wall(at(a + fw, out + 0.015), at(b - fw, out + 0.015), y0 + fw, y1 - fw, glass);
  }
  function count() { return idx.length / 3; }
  function mesh(shadows) {
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false;
    if (FORGE) offer(m, pos, col, pos.length / 3);          // (the piece as Blender made it takes its place, if there is one)
    return m;
  }
  return { quad, tri, wall, box, bar, post, flat, prism, hip, gable, win, mesh, count };
}

// the outline's outward side: +1 when its points run clockwise seen from above (x east, z south)
function outward(ring) {
  let a = 0;
  for (let i = 0; i < ring.length; i++) { const p = ring[i], q = ring[(i + 1) % ring.length]; a += p[0] * q[1] - q[0] * p[1]; }
  return a > 0 ? -1 : 1;
}

// ---------------------------------------------------------------------------------------------------------------------
// The names on the houses and the billboard: one small picture, a row of 1/ROWS of its height each
const NAMES = [
  { key: 'vaba', w: 16, h: 0.62, draw: (g, W, H) => { g.fillStyle = '#9b2430'; g.font = `700 ${H * 0.78}px Georgia, "Times New Roman", serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PIRITA VABA AJA KESKUS', W / 2, H * 0.55); } },
  { key: 'liha', w: 9.5, h: 1.1, draw: (g, W, H) => {
    g.fillStyle = '#ffffff'; g.font = `700 ${H * 0.5}px Arial, sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('LIHAPOOD', W * 0.36, H * 0.55);
    g.fillStyle = '#d0202e'; g.font = `italic 700 ${H * 0.82}px "Brush Script MT", "Segoe Script", cursive`; g.fillText('Jaani', W * 0.04, H * 0.5);
  } },
  { key: 'uusmaa', w: 5.2, h: 0.9, draw: (g, W, H) => {
    g.fillStyle = '#1d3f8f'; g.font = `800 ${H * 0.62}px Arial, sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('UUSMAA', W * 0.17, H * 0.42);
    g.beginPath(); g.moveTo(W * 0.02, H * 0.72); g.lineTo(W * 0.13, H * 0.12); g.lineTo(W * 0.13, H * 0.72); g.fill();
    g.font = `600 ${H * 0.16}px Arial, sans-serif`; g.fillText('KINNISVARABÜROO', W * 0.17, H * 0.85);
  } },
  { key: 'glas', w: 3.6, h: 0.55, draw: (g, W, H) => { g.fillStyle = '#e8661e'; g.fillRect(0, H * 0.78, W, H * 0.1); g.font = `700 ${H * 0.6}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('GLASAKEN', W / 2, H * 0.42); } },
  { key: 'wine', w: 2.0, h: 1.0, draw: (g, W, H) => {
    g.fillStyle = '#b5121b'; g.beginPath(); g.ellipse(W / 2, H / 2, W * 0.48, H * 0.44, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#ffffff'; g.lineWidth = H * 0.04; g.stroke();
    g.fillStyle = '#ffffff'; g.font = `italic 700 ${H * 0.3}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Wine Way', W / 2, H * 0.52);
  } },
  { key: 'kalev', w: 6, h: 3, draw: (g, W, H) => {
    g.fillStyle = '#e62b2b'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#b4146e'; g.beginPath(); g.ellipse(W * 0.2, H * 0.55, W * 0.11, H * 0.3, -0.3, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#2b6fd6'; g.beginPath(); g.ellipse(W * 0.27, H * 0.5, W * 0.07, H * 0.24, 0.4, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffffff'; g.font = `700 ${H * 0.12}px Arial, sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillText('Tule Kalevi poodi', W * 0.42, H * 0.36); g.fillText('nämmigavalikut!', W * 0.42, H * 0.52);
    g.font = `italic 800 ${H * 0.16}px Georgia, serif`; g.fillText('Kalev', W * 0.68, H * 0.8);
  } },
  { key: 'amserv', w: 3.2, h: 0.9, draw: (g, W, H) => {
    g.fillStyle = '#e03a3a'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#ffffff'; g.font = `800 ${H * 0.46}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('AMSERV', W / 2, H * 0.4);
    g.font = `600 ${H * 0.12}px Arial, sans-serif`; g.fillText('TOYOTA ON MEIE ASI', W / 2, H * 0.78);
  } },
  { key: 'keep', w: 0.7, h: 0.7, draw: (g, W, H) => {
    g.fillStyle = '#ffffff'; g.beginPath(); g.arc(W / 2, H / 2, W * 0.49, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#1f55b4'; g.beginPath(); g.arc(W / 2, H / 2, W * 0.44, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#ffffff'; g.lineWidth = W * 0.09; g.beginPath(); g.moveTo(W * 0.32, H * 0.3); g.lineTo(W * 0.66, H * 0.66); g.stroke();
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(W * 0.72, H * 0.72); g.lineTo(W * 0.48, H * 0.7); g.lineTo(W * 0.7, H * 0.48); g.fill();
  } },
];
const ROWS = NAMES.length;
let namesTex = null;
function* paintNames() {
  if (namesTex) return namesTex;
  const k = paintScale(), W = Math.round(1024 * k), RH = Math.round(96 * k);
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = RH * ROWS;
  const g = cv.getContext('2d');
  NAMES.forEach((n, r) => {
    // each name keeps its own shape: as wide as its row allows for its height
    const w = Math.min(W, Math.round(RH * (n.w / n.h)));
    n.u1 = w / W; n.v0 = 1 - (r + 1) / ROWS; n.v1 = 1 - r / ROWS;
    g.save(); g.translate(0, r * RH); g.beginPath(); g.rect(0, 0, w, RH); g.clip();
    n.draw(g, w, RH);
    g.restore();
  });
  yield;
  namesTex = new THREE.CanvasTexture(cv);
  namesTex.colorSpace = THREE.SRGBColorSpace; namesTex.anisotropy = 4;
  jobs.upload(namesTex);
  return namesTex;
}
// quads showing the names: label(name, p, q, y0, y1, side) on a face from map point p to q, standing `out` in front of it
function labels() {
  const pos = [], uv = [], idx = [];
  function label(key, p, q, y0, y1, side = 1, out = 0.06) {
    if (side < 0) { [p, q] = [q, p]; side = 1; }          // (read from the outside: p on the reader's left)
    const n = NAMES.find((e) => e.key === key), l = Math.hypot(q[0] - p[0], q[1] - p[1]), nx = (-(q[1] - p[1]) / l) * side * out, nz = ((q[0] - p[0]) / l) * side * out;
    const o = pos.length / 3;
    // (seen from the outside the name reads from p to q when side is 1, the outside to the right of p..q)
    pos.push(p[0] + nx, y0, p[1] + nz, q[0] + nx, y0, q[1] + nz, q[0] + nx, y1, q[1] + nz, p[0] + nx, y1, p[1] + nz);
    uv.push(0, 0, 1, 0, 1, 1, 0, 1);
    for (let j = uv.length - 8; j < uv.length; j += 2) { uv[j] *= n.u1; uv[j + 1] = n.v0 + uv[j + 1] * (n.v1 - n.v0); }
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  function mesh(tex) {
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: tex, transparent: false, alphaTest: 0.35, side: THREE.DoubleSide }));
    m.matrixAutoUpdate = false; m.receiveShadow = true;
    return m;
  }
  return { label, mesh };
}

// ---------------------------------------------------------------------------------------------------------------------
// the map's blocks of the houses drawn here: hidden; the district office and the villa by the river recoloured
const HIDE = [
  ['0_0', -800, -800, [[466, -745, -567, 24], [874, -733, -565, 10], [529, -699, -510, 16]]],
  ['-1_0', -1440, -800, [[440, -808, -403, 32], [837, -814, -427, 14], [313, -934, -256, 24], [891, -944, -249, 6]]],
  ['-1_1', -1440, -160, [[365, -1066, -95, 10]]],
];
export function piritaSildWalls(walls) {
  for (const [key, x0, z0, list] of HIDE) setHouseColours(walls, key, x0, z0, list.map(([base, x, z, reach]) => ({ base, x, z, reach, wall: 0xf0f0ec, roof: 0x8a8d90, hide: true })));
  setHouseColours(walls, '0_0', -800, -800, [
    { base: 180, x: -737, z: -304, reach: 32, wall: 0xf1f0eb, roof: 0x4c5056 },      // the district office: white, dark grey roofs
    { base: 186, x: -717, z: -274, reach: 16, wall: 0xf4f2ec, roof: 0x6c6f73 },      // the villa beside it
  ]);
  setHouseColours(walls, '-1_0', -1440, -800, [
    { base: 165, x: -960, z: -301, reach: 30, wall: 0xeceae4, roof: 0x5a5d62 },      // the Kalev club's buildings by the marina
    { base: 133, x: -950, z: -325, reach: 26, wall: 0x9b7458, roof: 0x5a5d62 },
  ]);
}
// before the map squares: the shops' signs drawn here instead, and the bridge's railings and lamps left to us
const SIGNS = [[-705.03, -519.35], [-712.1, -508.34], [-796.84, -402.99], [-800.21, -393.98], [-808.66, -415.38], [-946.89, -268.25]];
export const PIRITA_SILD = 'Pirita sild';
export function piritaSildWorld(world) {
  const prev = world.signSkip;
  world.signSkip = (x, z) => SIGNS.some((p) => Math.hypot(x - p[0], z - p[1]) < 1.5) || (prev ? prev(x, z) : false);
  for (const d of world.decks) if (d.name === PIRITA_SILD) d.nr = 1;
}

// ---------------------------------------------------------------------------------------------------------------------
// The houses. Each is a generator over (K: shapes, T: labels, h: the ground's height) yielding between its parts.
const WHITE = 0xf1f0eb, OFFWHITE = 0xe6e5df, ROOFGREY = 0xa7abae, DARK = 0x3d4146;
const GLASS = 0x3e4d5a, GLASS_SKY = 0x7790a3, GREEN_GLASS = 0x56685a, FRAME_W = 0xeeeeea;

// Pirita Vaba Aja Keskus: u along its front to the north, w into it (west)
const VABA = frame([-727.7, -582.2], [-730.3, -570.6]);
const VABA_RING = [[11.9, 0], [11.9, 3.2], [27.4, 3.1], [27.4, 0], [35.6, -0.1], [35.6, 11.1], [32.2, 11.2], [32.5, 20.6], [28.6, 20.6], [28.7, 23.3],
  [25.3, 23.2], [25.2, 30.4], [13.6, 30.4], [13.5, 20.5], [8.8, 20.3], [8.8, 17.5], [5.3, 17.6], [5.3, 11.1], [-0.2, 11.2], [-0.2, 5.7], [-2.8, 5.8], [-0.1, 3.1], [0, 0]];
function* vabaAja(K, T, h) {
  const F = VABA, P = F.P, G = h(...P(18, 12)), H1 = 4.2;
  const ring = VABA_RING.map(([u, w]) => P(u, w));
  K.prism(ring, G - 0.6, G + H1, WHITE, ROOFGREY);
  // the red eaves all round, a little out from the walls
  const s = outward(ring);
  for (let j = 0; j < ring.length; j++) {
    const p = ring[j], q = ring[(j + 1) % ring.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), nx = (-(q[1] - p[1]) / l) * s * 0.35, nz = ((q[0] - p[0]) / l) * s * 0.35;
    K.wall([p[0] + nx, p[1] + nz], [q[0] + nx, q[1] + nz], G + H1 - 0.26, G + H1 + 0.04, 0xa3343a);
  }
  // the low roof's slope: a shallow rise from the eaves to the upper storey's foot (a band 2.5 m in from the front)
  const slope = (u0, u1, w0, w1, rise) => {
    const a = P(u0, w0), b = P(u1, w0), c = P(u1, w1), d = P(u0, w1);
    K.quad([a[0], G + H1 + 0.04, a[1]], [b[0], G + H1 + 0.04, b[1]], [c[0], G + H1 + rise, c[1]], [d[0], G + H1 + rise, d[1]], ROOFGREY, 0.96);
  };
  slope(-0.6, 35.9, -1.9, 3.0, 0.9);
  yield;
  // the porch along the front: square columns, the beam with the name, the roof over it
  const beam = [P(-0.6, -1.9), P(35.9, -1.9)];
  K.wall(beam[0], beam[1], G + H1 - 0.8, G + H1 + 0.04, WHITE);
  K.flat([P(-0.6, -1.9), P(35.9, -1.9), P(35.9, 0), P(-0.6, 0)], G + H1 - 0.8, 0xdcdbd5);
  K.wall(P(-0.7, -2.0), P(36.0, -2.0), G + H1 - 0.2, G + H1 + 0.07, 0xa3343a);
  for (let u = 1.2; u < 35.5; u += 5.6) { const c = P(u, -1.55); K.box(c[0], c[1], G - 0.1, G + H1 - 0.8, 0.5, 0.5, F.yaw, WHITE); }
  T.label('vaba', P(8.2, -1.95), P(24.2, -1.95), G + H1 - 0.72, G + H1 - 0.1, -1);
  // the front wall under the porch: green-curtained windows, the doors, the notice board, the yellow panel by the corner
  const front = [P(0, 0), P(35.6, 0)];
  for (const [a, b] of [[1.6, 3.8], [13.6, 15.8], [19.4, 21.6], [24.6, 26.6]]) K.win(front[0], front[1], a, b, G + 0.9, G + 3.0, GREEN_GLASS, 0xd6d5cf, -1);
  K.win(front[0], front[1], 8.3, 10.2, G + 0.05, G + 2.6, 0x2c3238, 0xcfcec8, -1);
  K.win(front[0], front[1], 29.6, 31.2, G + 0.05, G + 2.6, 0x2c3238, 0xcfcec8, -1);
  K.win(front[0], front[1], 4.8, 6.4, G + 1.2, G + 2.4, 0xa8524a, 0x6d6f73, -1, 0.06);
  K.win(front[0], front[1], 32.2, 35.4, G + 0.7, G + 3.3, 0xe7c443, null, -1);
  // the steps' red railings in front of the doors
  for (const u of [7.6, 10.9, 28.9, 31.9]) {
    const a = P(u, -0.9), b = P(u, -2.6);
    K.bar([a[0], G + 0.95, a[1]], [b[0], G + 0.8, b[1]], 0.05, 0xa3343a);
    for (const p of [a, b]) K.bar([p[0], G, p[1]], [p[0], G + 0.95, p[1]], 0.05, 0xa3343a);
  }
  yield;
  // the upper storey in the middle and the lower one on the right, their own hipped roofs and red eaves; the chimney
  const up = [P(9, 3.2), P(27.4, 3.2), P(27.4, 20.4), P(9, 20.4)];
  K.prism(up, G + H1 - 0.2, G + H1 + 3.3, WHITE, null);
  K.hip(up, G + H1 + 3.3, 1.5, 0.45, ROOFGREY, 0xa3343a);
  const right = [P(27.4, 0.4), P(35.6, 0.4), P(35.6, 11), P(27.4, 11)];
  K.prism(right, G + H1 - 0.2, G + H1 + 1.8, OFFWHITE, null);
  K.hip(right, G + H1 + 1.8, 1.0, 0.4, ROOFGREY, 0xa3343a);
  { const c = P(28.4, 7.4); K.box(c[0], c[1], G + H1, G + H1 + 4.7, 0.8, 0.8, F.yaw, 0xe9e8e2, 0x6d6f73); }
  for (const [a, b, y0, y1] of [[16.3, 16.9, 6.2, 6.8], [20.2, 20.8, 6.2, 6.8], [12.6, 14.2, 6.05, 6.15], [22.4, 24.0, 6.05, 6.15]]) K.win(up[0], up[1], a - 9, b - 9, G + y0, G + y1, 0x46525e, 0xd9d8d2, -1, 0.05);
  K.win(right[0], right[1], 3.4, 4.3, G + H1 + 0.6, G + H1 + 1.4, 0x46525e, 0xd9d8d2, -1, 0.05);
  // windows on the side to Merivälja tee's south end and the back
  const south = [P(0, 11.2), P(0, 0)];
  for (const a of [1.5, 5.5]) K.win(south[0], south[1], a, a + 2.2, G + 1.0, G + 2.8, GREEN_GLASS, 0xd6d5cf, -1);
}

// Jaani Lihapood: u to the west along its north face, w to the north (the building lies at w < 0)
const LIHA = frame([-685.4, -515.1], [-709.6, -520.3]);
function* lihapood(K, T, h, leafy) {
  const F = LIHA, P = F.P, G = h(...P(12, -8)), H = 4.7, HA = 3.6;
  const main = [[0, 0], [24.8, 0], [24.8, -6.9], [23.5, -6.8], [23.4, -8.5], [12, -8.5], [12, -13.3], [0, -13.3]].map(([u, w]) => P(u, w));
  const annex = [[12, -8.5], [23.4, -8.5], [24.6, -8.6], [24.7, -18.6], [12.4, -18.6], [11.9, -18.2], [12, -15.3], [9.3, -15.3], [9.3, -13.3], [12, -13.3]].map(([u, w]) => P(u, w));
  K.prism(main, G - 0.6, G + H, 0xdcdcd8, 0x7f8286);
  K.prism(annex, G - 0.6, G + HA, 0xd2d3d0, 0x83868a);
  for (const [r, y] of [[main, H], [annex, HA]]) {          // a parapet's dark capping all round
    for (let j = 0; j < r.length; j++) K.wall(r[j], r[(j + 1) % r.length], G + y, G + y + 0.12, 0x6a6d71);
  }
  yield;
  // the north front: glass the whole way under a dark band with the name
  const n0 = P(0, 0), n1 = P(24.8, 0);
  for (let u = 0.7; u + 1.25 < 23.9; u += 1.3) K.win(n0, n1, u, u + 1.3, G + 0.3, G + 3.0, u < 12 ? GLASS_SKY : GLASS, 0xe9e9e6, 1, 0.07);
  const band = (p, q, y0, y1, depth) => {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], yaw = Math.atan2(-(q[1] - p[1]), q[0] - p[0]);
    K.box(m[0], m[1], y0, y1, l, depth, yaw, 0x4b4e53, 0x55585d);
  };
  band(P(-0.25, 0.15), P(25.05, 0.15), G + 3.05, G + H + 0.05, 0.3);
  T.label('liha', P(4.2, 0.31), P(13.7, 0.31), G + 3.25, G + 4.4, 1, 0.01);
  // the west end to the road: plain, its upper band and the street number; the low glass annex beyond
  band(P(24.95, 0.1), P(24.95, -6.9), G + 3.05, G + H + 0.05, 0.3);
  const a0 = P(24.6, -8.6), a1 = P(24.7, -18.6);
  for (let u = 0.4; u + 1.2 < 9.8; u += 1.25) K.win(a0, a1, u, u + 1.25, G + 0.3, G + 2.75, GLASS, 0xe9e9e6, 1, 0.07);
  band(P(24.85, -8.6), P(24.85, -18.6), G + 2.85, G + HA + 0.05, 0.25);
  K.win(P(24.8, 0), P(24.8, -6.9), 4.4, 4.9, G + 2.3, G + 2.6, 0x2f5f9c, 0xffffff, 1, 0.03);
  yield;
  // in front of the glass: the clipped shrubs (some red-leaved), the pole with its basket of pink flowers
  if (leafy.ok) {
    for (let u = 1.5, k = 0; u < 23; u += 2.6, k++) {
      const p = P(u, 2.6 + (k % 2) * 0.7), red = k % 3 === 1;
      leafy.bush(p[0], h(p[0], p[1]) - 0.05, p[1], 3.0, red ? 1.3 : 1.1, k * 1.3, red ? [0.78, 0.45, 0.42] : [0.72, 0.92, 0.66]);
    }
    for (let u = 3, k = 0; u < 21; u += 3.4, k++) { const p = P(u, 5.2); leafy.bush(p[0], h(p[0], p[1]) - 0.05, p[1], 3.2, 0.9, k * 2.1, [0.66, 0.88, 0.6]); }
  }
  const pole = P(26.2, 3.6), gy = h(...pole);
  K.post(pole[0], pole[1], gy - 0.1, gy + 6.2, 0.07, 0xa2a6aa);
  K.post(pole[0], pole[1], gy + 3.7, gy + 4.6, 0.55, 0xd9558a, 7, 0.35);
  K.post(pole[0], pole[1], gy + 3.45, gy + 3.7, 0.25, 0xd9558a, 7, 0.55);
}

// Merivälja tee 1: u along its front to the north-west, w to the north-east (the house lies at w < 0); round ends
const WINE = frame([-784.0, -389.4], [-808.6, -413.2]);
const arc = (cu, cw, r, a0, a1, step = 15) => { const out = []; const n = Math.max(2, Math.round(Math.abs(a1 - a0) / step)); for (let k = 0; k <= n; k++) { const a = ((a0 + ((a1 - a0) * k) / n) * Math.PI) / 180; out.push([cu + r * Math.cos(a), cw + r * Math.sin(a)]); } return out; };
const WINE_BACK = [[1.0, -12.3], [0.9, -16.9], [20.8, -16.9], [20.7, -18.8], [34.4, -18.8], [34.4, -17.2], [52.9, -17.2], [52.8, -11.7]];
// the long canopy beyond its north-west end (OSM), and the globe on its pole in the round island in front
const CANOPY = [[-818.5, -423.2], [-818.5, -425.9], [-818.4, -427.6], [-817.8, -430.2], [-817.1, -432.3], [-816.2, -434.2], [-815.5, -435.5], [-814.9, -436.6], [-813.7, -438.1], [-812.7, -439.3],
  [-808.4, -435.8], [-809.7, -434.1], [-810.8, -432.3], [-812.0, -429.8], [-812.7, -427.7], [-812.9, -425.8], [-812.9, -423.8], [-812.8, -422.3], [-812.3, -420.2], [-811.4, -417.9], [-810.2, -416.4], [-807.8, -414.0], [-808.6, -413.2], [-815.3, -419.7]];
const GLOBE = [-773.3, -426.7];
function* wineWay(K, T, h, leafy) {
  const F = WINE, P = F.P, G = h(...P(26, -9)), G1 = 3.6, TOP = 8.4;
  const U = [...arc(0, -6, 6, 90, 270), ...WINE_BACK, ...arc(52.8, -5.85, 5.85, -90, 90)].map(([u, w]) => P(u, w));
  const Gr = [...arc(0, -6, 4.2, 90, 270), ...WINE_BACK, ...arc(52.8, -5.85, 5.85, -90, 90), [46, 0], [46, -1.8]].map(([u, w]) => P(u, w));
  K.prism(Gr, G - 0.6, G + G1, 0xdcd9d0, null);
  K.prism(U, G + G1, G + TOP + 0.6, WHITE, 0x5b5f64);
  K.flat(U, G + G1, 0xd4d3cd);
  for (let j = 0; j < U.length; j++) K.wall(U[j], U[(j + 1) % U.length], G + TOP + 0.6, G + TOP + 0.75, 0x6f7377);
  yield;
  // the front: shop windows behind round pillars, the thin dark canopy, the upper floor's row of windows
  const f0 = P(0, -1.8), f1 = P(46, -1.8);
  for (let u = 0.6; u + 2 < 45.6; u += 2.2) K.win(f0, f1, u, u + 2.0, G + 0.1, G + 2.9, (u > 20 && u < 23) ? 0x2c3238 : GLASS, 0x8a8e92, 1, 0.07);
  for (let u = 2.2; u < 45; u += 4.4) { const c = P(u, -0.45); K.post(c[0], c[1], G - 0.1, G + G1, 0.24, WHITE, 8); }
  for (let a = 110; a <= 250; a += 28) { const r = (a * Math.PI) / 180, c = P(5.45 * Math.cos(r), -6 + 5.45 * Math.sin(r)); K.post(c[0], c[1], G - 0.1, G + G1, 0.24, WHITE, 8); }
  for (let a = 95; a < 265; a += 20) {
    const r0 = (a * Math.PI) / 180, r1 = ((a + 20) * Math.PI) / 180;
    K.win(P(4.2 * Math.cos(r0), -6 + 4.2 * Math.sin(r0)), P(4.2 * Math.cos(r1), -6 + 4.2 * Math.sin(r1)), 0.1, 1.35, G + 0.1, G + 2.9, GLASS, 0x8a8e92, -1, 0.07);
  }
  const canopy = (pts) => {
    for (let k = 0; k + 1 < pts.length; k++) {
      const a = pts[k], b = pts[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      K.box(m[0], m[1], G + 3.2, G + 3.42, l + 0.05, 0.95, Math.atan2(-(b[1] - a[1]), b[0] - a[0]), 0x3d4045, 0x44474c);
    }
  };
  canopy([...arc(0, -6, 6.45, 250, 90, 12), [52.8, 0.45]].map(([u, w]) => P(u, w)));
  T.label('wine', P(18.4, 0.92), P(20.4, 0.92), G + 3.42, G + 4.42, 1, 0);
  const u0 = P(0, 0), u1 = P(52.8, 0);
  for (let u = 1.4; u + 1.8 < 44; u += 2.62) K.win(u0, u1, u, u + 1.8, G + 4.6, G + 6.3, GLASS_SKY, FRAME_W, 1, 0.07);
  K.win(u0, u1, 44.2, 52.8, G + G1 + 0.1, G + TOP + 0.5, 0x1f262d, 0x30353a, 1, 0.05);
  for (let a = -85; a < 85; a += 17) {
    const r0 = (a * Math.PI) / 180, r1 = ((a + 17) * Math.PI) / 180;
    K.win(P(52.8 + 5.85 * Math.cos(r0), -5.85 + 5.85 * Math.sin(r0)), P(52.8 + 5.85 * Math.cos(r1), -5.85 + 5.85 * Math.sin(r1)), 0.02, 1.72, G + 0.1, G + TOP + 0.5, 0x1f262d, null, -1, 0.02);
  }
  for (let a = 100; a < 260; a += 20) {
    const r0 = (a * Math.PI) / 180, r1 = ((a + 20) * Math.PI) / 180;
    K.win(P(6 * Math.cos(r0), -6 + 6 * Math.sin(r0)), P(6 * Math.cos(r1), -6 + 6 * Math.sin(r1)), 0.25, 1.85, G + 4.6, G + 6.3, GLASS_SKY, FRAME_W, -1, 0.07);
  }
  yield;
  // the back to the park: shop windows and doors, the upper windows, the agency's name by the round end
  const b0 = P(0.9, -16.9), b1 = P(20.8, -16.9), c0 = P(34.4, -17.2), c1 = P(52.9, -17.2);
  for (const [p, q, len] of [[b0, b1, 19.9], [c0, c1, 18.5]]) {
    for (let u = 0.8; u + 1.8 < len; u += 2.62) K.win(p, q, u, u + 1.8, G + 4.6, G + 6.3, GLASS_SKY, FRAME_W, -1, 0.07);
    for (let u = 0.6; u + 2.2 < len; u += 3.4) K.win(p, q, u, u + 2.4, G + 0.1, G + 2.8, GLASS, 0x8a8e92, -1, 0.07);
    canopy([[p[0] - F.wx * 0.45, p[1] - F.wz * 0.45], [q[0] - F.wx * 0.45, q[1] - F.wz * 0.45]]);
  }
  T.label('uusmaa', P(1.6, -17.0), P(6.8, -17.0), G + 6.7, G + 7.6, -1, 0.04);
  T.label('glas', P(2.0, -17.45), P(5.6, -17.45), G + 2.85, G + 3.4, -1, 0.03);
  yield;
  // the long white canopy on posts, the globe in the island
  {
    const y0 = h(-813, -427) + 3.15;
    K.flat(CANOPY, y0 + 0.22, 0xf2f2f0); K.flat(CANOPY, y0, 0xdcdcd8);
    for (let j = 0; j < CANOPY.length; j++) K.wall(CANOPY[j], CANOPY[(j + 1) % CANOPY.length], y0, y0 + 0.22, 0xe6e6e2);
    for (let j = 1; j < 10; j += 3) { const p = CANOPY[j], q = CANOPY[CANOPY.length - 1 - j - 1]; for (const r of [p, q]) K.post(r[0], r[1], h(r[0], r[1]) - 0.1, y0, 0.09, 0x9ea2a6, 6); }
  }
  {
    const [x, z] = GLOBE, y = h(x, z), cy = y + 6.3, R = 1.35;
    K.post(x, z, y - 0.1, cy - R, 0.09, 0x4a3a2a, 6);
    for (const [ax, tilt] of [[0, 0], [Math.PI / 2, 0], [0, Math.PI / 2], [Math.PI / 4, 0.5]]) {
      let prev = null;
      for (let k = 0; k <= 14; k++) {
        const a = (k / 14) * Math.PI * 2, lx = Math.cos(a) * R, ly = Math.sin(a) * R;
        const px = lx * Math.cos(tilt), pz = lx * Math.sin(tilt);
        const p = [x + px * Math.cos(ax) - pz * Math.sin(ax), cy + ly, z + px * Math.sin(ax) + pz * Math.cos(ax)];
        if (prev) K.bar(prev, p, 0.07, 0x5f4a33);
        prev = p;
      }
    }
    if (leafy.ok) for (let k = 0; k < 8; k++) { const a = k * 0.785, p = [x + Math.cos(a) * 3.4, z + Math.sin(a) * 3.4]; leafy.bush(p[0], h(...p) - 0.05, p[1], 3.0, 1.3, k, [0.62, 0.84, 0.58]); }
  }
}

// a round plate on a face from map point p to q (outside on its right when side is 1), s metres along it, at height y
function disc(K, p, q, s, y, r, hex, side = 1, out = 0.04, n = 10) {
  const l = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / l, uz = (q[1] - p[1]) / l, nx = -uz * side * out, nz = ux * side * out;
  const cx = p[0] + ux * s + nx, cz = p[1] + uz * s + nz;
  for (let k = 0; k < n; k++) {
    const a = (k / n) * Math.PI * 2, b = ((k + 1) / n) * Math.PI * 2;
    K.tri([cx, y, cz], [cx + ux * Math.cos(a) * r, y + Math.sin(a) * r, cz + uz * Math.cos(a) * r], [cx + ux * Math.cos(b) * r, y + Math.sin(b) * r, cz + uz * Math.cos(b) * r], hex);
  }
}
// a flag hanging from a pole's top at (x, top, z), blowing towards (dx, dz): stripes [colour...] from the top down
function flag(K, x, top, z, dx, dz, stripes, w = 1.5, hgt = 0.95) {
  const n = stripes.length, l = Math.hypot(dx, dz) || 1, ex = (dx / l) * w, ez = (dz / l) * w;
  stripes.forEach((c, k) => {
    const y1 = top - 0.1 - (hgt * k) / n, y0 = top - 0.1 - (hgt * (k + 1)) / n;
    K.quad([x, y0, z], [x + ex, y0 - 0.15, z + ez], [x + ex, y1 - 0.15, z + ez], [x, y1, z], c);
  });
}
const EST = [0x0072ce, 0x111111, 0xffffff];

// The Kalev yacht club (Pirita tee 13): u along the road to the south-west, w away from it (the house lies at w > 0)
const KALEV = frame([-913.6, -259.2], [-931.9, -242.5]);
function* kalevClub(K, T, h, leafy) {
  const F = KALEV, P = F.P, G = h(...P(9, 4)), RED = 0x9b2f27, BROWN = 0x7a3328, CREAM = 0xefebdf;
  // the tower: white, red trim on its corners and bands, three portholes to the road, the cabin's windows, its balcony
  {
    const c = P(3.0, 3.6), TOP = 12.0;
    const corners = K.box(c[0], c[1], G - 0.5, G + TOP, 5.6, 6.6, F.yaw, 0xf4f3ef, 0x8e9196);
    for (const q of corners) K.bar([q[0], G - 0.3, q[1]], [q[0], G + TOP, q[1]], 0.2, RED);
    for (const y of [9.0, TOP - 0.1]) K.box(c[0], c[1], G + y - 0.12, G + y + 0.18, 5.9, 6.9, F.yaw, RED, null);
    const r0 = P(0.2, 0.3), r1 = P(5.8, 0.3);
    for (const y of [2.4, 4.7, 7.0]) { disc(K, r0, r1, 2.8, G + y, 0.52, 0xf8f8f6, -1, 0.04); disc(K, r0, r1, 2.8, G + y, 0.4, 0x9b2f27, -1, 0.05); disc(K, r0, r1, 2.8, G + y, 0.32, 0x2d3640, -1, 0.06); }
    K.win(r0, r1, 1.4, 4.2, G + 9.5, G + 11.2, 0x3a4652, RED, -1, 0.1);
    const s0 = P(5.8, 0.3), s1 = P(5.8, 6.9);
    for (const y of [3.0, 5.6]) K.win(s0, s1, 1.6, 2.2, G + y, G + y + 1.5, 0x3a4652, RED, -1, 0.06);
    K.win(s0, s1, 1.5, 5.1, G + 9.5, G + 11.2, 0x3a4652, RED, -1, 0.1);
    // the balcony on the far side, its red railing; the mast on the roof
    const b = P(-1.0, 3.6);
    K.box(b[0], b[1], G + 8.85, G + 9.05, 2.4, 6.0, F.yaw, RED, 0x8c4a3a);
    const bc = [P(-2.2, 0.6), P(-2.2, 6.6), P(0.2, 6.6), P(0.2, 0.6)];
    for (let j = 0; j < 3; j++) {
      const p = j === 0 ? bc[3] : bc[j - 1], q = bc[j];
      K.bar([p[0], G + 10.1, p[1]], [q[0], G + 10.1, q[1]], 0.07, RED); K.bar([p[0], G + 9.55, p[1]], [q[0], G + 9.55, q[1]], 0.05, RED);
      K.bar([q[0], G + 9.0, q[1]], [q[0], G + 10.1, q[1]], 0.07, RED);
    }
    K.post(c[0], c[1], G + TOP, G + TOP + 4.2, 0.07, 0xdadada);
    flag(K, c[0], G + TOP + 4.1, c[1], -F.ux, -F.uz, [0xf4f4f4, 0x1f3b8c, 0xf4f4f4], 0.9, 0.6);
  }
  yield;
  // the clapboard house, its gable to the road
  {
    const c = [P(6.2, 0.6), P(6.2, 22), P(18.6, 22), P(18.6, 0.6)];
    K.prism(c, G - 0.5, G + 6.2, CREAM, null);
    // (the boards: a fine shadow line every 0.3 m on the road's gable end)
    for (let y = 0.35; y < 6.1; y += 0.3) K.wall(...[P(6.2, 0.58), P(18.6, 0.58)], G + y, G + y + 0.025, 0xc9c3b4);
    K.gable(c, G + 6.2, 3.2, 0.45, 0xb9bdc0, CREAM, RED);
    for (const q of c) K.bar([q[0], G - 0.3, q[1]], [q[0], G + 6.2, q[1]], 0.16, RED);
    const f0 = P(6.2, 0.6), f1 = P(18.6, 0.6);
    for (const [a, b] of [[1.0, 2.2], [4.0, 5.2], [8.0, 9.2], [10.6, 11.8]]) K.win(f0, f1, a, b, G + 0.8, G + 2.3, 0x34404b, RED, -1, 0.09);
    for (const [a, b] of [[1.8, 3.0], [5.6, 6.8], [9.4, 10.6]]) K.win(f0, f1, a, b, G + 3.7, G + 5.1, 0x34404b, RED, -1, 0.09);
    K.win(f0, f1, 5.7, 6.7, G + 6.7, G + 7.9, 0x34404b, RED, -1, 0.09);
    for (const [p, q] of [[P(18.6, 0.6), P(18.6, 22)], [P(6.2, 22), P(6.2, 0.6)]]) {
      for (let a = 1.5; a + 1.1 < 21; a += 3.2) for (const y of [0.8, 3.7]) K.win(p, q, a, a + 1.1, G + y, G + y + 1.4, 0x34404b, RED, -1, 0.09);
    }
  }
  yield;
  // the deck in front, at the first floor: red-brown posts, planks, the railing with its banner, the stairs
  {
    const y = G + 3.0, m = P(9.4, -0.9);
    K.box(m[0], m[1], y - 0.25, y, 18.6, 3.0, F.yaw, BROWN, 0x8c4a3a);
    for (let u = 0.6; u < 18.6; u += 2.6) { const p = P(u, -2.2); K.box(p[0], p[1], G - 0.1, y - 0.25, 0.22, 0.22, F.yaw, BROWN); }
    const r0 = P(0.2, -2.35), r1 = P(18.6, -2.35);
    K.bar([r0[0], y + 1.0, r0[1]], [r1[0], y + 1.0, r1[1]], 0.09, BROWN); K.bar([r0[0], y + 0.12, r0[1]], [r1[0], y + 0.12, r1[1]], 0.06, BROWN);
    for (let u = 0.2; u <= 18.6; u += 0.3) { const p = P(u, -2.35); K.bar([p[0], y + 0.1, p[1]], [p[0], y + 1.0, p[1]], 0.04, BROWN); }
    T.label('amserv', P(7.2, -2.4), P(10.4, -2.4), y + 0.08, y + 0.98, -1, 0.03);
    for (let k = 0; k < 12; k++) { const p = P(10.6 - k * 0.33, -3.0); K.box(p[0], p[1], G - 0.1, y - k * 0.25, 0.34, 1.1, F.yaw, BROWN, 0x8c4a3a); }
  }
  // six flag poles in front, the hedge along the road
  const FLAGS = [[0xf2f2f2, 0xd23a2a], [0x8a6a50, 0xe8e2d8], [0x1c1c1c, 0xf4f4f4], [0xf4f4f4], EST, [0xf4f4f4, 0xcc2222, 0xf4f4f4]];
  FLAGS.forEach((st, k) => {
    const p = P(1.2 + k * 2.5, -4.8), y = h(...p);
    K.post(p[0], p[1], y - 0.1, y + 9.6, 0.06, 0xe8e8e6, 6, 0.04);
    flag(K, p[0], y + 9.5, p[1], -F.ux, -F.uz, st, 1.0, 1.5);
  });
  if (leafy.ok) for (let u = -4, k = 0; u < 25; u += 2.3, k++) { const p = P(u, -7.2); leafy.bush(p[0], h(...p) - 0.05, p[1], 2.7, 1.45, k * 0.9, [0.6, 0.86, 0.52], 1.6); }
}

// Purje 1: the yellow wooden house; u from the road into the plot (north-west), w along the road (north-east)
const PURJE = frame([-1066.9, -86.8], [-1073.1, -91.5]);
function* purjeHouse(K, T, h, leafy, L) {
  const F = PURJE, P = F.P, G = h(...P(4, 6)), YEL = 0xe2b65a, BLUE = 0x2f63c4, WT = 0xf5f5f1, GL = 0x3a4550, H = 3.9;
  const main = [P(0, 0), P(0, 12.3), P(7.8, 12.3), P(7.8, 0)];
  K.prism(main, G - 0.5, G + H, YEL, null);
  K.gable(main, G + H, 3.6, 0.45, BLUE, YEL, WT);
  for (const q of main) K.bar([q[0], G - 0.3, q[1]], [q[0], G + H, q[1]], 0.15, WT);
  // the cross gable on the road side with its pair of windows, the porch with its own little roof
  K.gable([P(0, 3.2), P(3.9, 3.2), P(3.9, 7.4), P(0, 7.4)], G + H, 2.3, 0.35, BLUE, YEL, WT);
  K.wall(P(-0.01, 3.2), P(-0.01, 7.4), G + H - 0.1, G + H, YEL);
  const road0 = P(0, 0), road1 = P(0, 12.3);
  for (const [a, b] of [[4.4, 5.1], [5.5, 6.2]]) K.win(road0, road1, a, b, G + 4.3, G + 5.6, GL, WT, 1, 0.1);
  for (const [a, b] of [[1.0, 2.1], [3.6, 4.7], [10.6, 11.6]]) K.win(road0, road1, a, b, G + 0.9, G + 2.4, GL, WT, 1, 0.1);
  K.win(road0, road1, 7.6, 8.6, G + 0.05, G + 2.15, 0xe9e9e4, WT, 1, 0.08);
  {
    const pc = [P(-1.9, 6.5), P(0.2, 6.5), P(0.2, 10.2), P(-1.9, 10.2)];
    K.gable(pc, G + 2.6, 1.0, 0.2, BLUE, YEL, WT);
    for (const q of [P(-1.75, 6.65), P(-1.75, 10.05)]) K.bar([q[0], G, q[1]], [q[0], G + 2.6, q[1]], 0.14, WT);
    const f = P(-0.85, 8.35); K.box(f[0], f[1], G - 0.2, G + 0.25, 2.0, 3.6, F.yaw, 0xb8b4aa);
  }
  // the gable ends' windows
  for (const [p, q] of [[P(0, 12.3), P(7.8, 12.3)], [P(7.8, 0), P(0, 0)]]) {
    for (const [a, b] of [[1.2, 2.2], [5.4, 6.4]]) K.win(p, q, a, b, G + 0.9, G + 2.4, GL, WT, 1, 0.1);
    K.win(p, q, 3.3, 4.5, G + 4.4, G + 5.8, GL, WT, 1, 0.1);
  }
  yield;
  // the small tower: the cross wing behind, two storeys under a steep hipped roof
  const tw = [P(7.8, 5.9), P(10.8, 5.9), P(10.8, 11.4), P(7.8, 11.4)];
  K.prism(tw, G - 0.5, G + 6.0, YEL, null);
  K.hip(tw, G + 6.0, 2.6, 0.35, BLUE, WT);
  for (const q of [tw[1], tw[2]]) K.bar([q[0], G - 0.3, q[1]], [q[0], G + 6.0, q[1]], 0.15, WT);
  for (const [p, q] of [[tw[2], tw[3]], [tw[1], tw[2]]]) for (const y of [0.9, 3.7]) K.win(p, q, 1.0, 2.0, G + y, G + y + 1.4, GL, WT, -1, 0.1);
  K.win(P(0, 12.3), P(7.8, 12.3), 8.2, 9.0, G + 4.8, G + 5.7, GL, WT, 1, 0.08);
  // chimney on the ridge, two skylights on the slope to the road
  { const c = P(3.9, 9.2); K.box(c[0], c[1], G + H + 2.5, G + H + 4.4, 0.6, 0.9, F.yaw, 0xeeeeea, 0x5d6166); }
  for (const w of [1.8, 9.6]) {
    const q = [[1.3, w], [2.3, w], [2.3, w + 0.8], [1.3, w + 0.8]].map(([u, ww]) => { const p = P(u, ww); return [p[0], G + H + 3.6 * (u / 3.9) + 0.06, p[1]]; });
    K.quad(...q, 0x2c3540);
  }
  yield;
  // the blue board fence round the corner, along the road and up Purje
  const RUN = [[-3.2, -6.5], [-3.2, 16.4], [14.5, 16.4]];
  const solids = [];
  for (let j = 0; j + 1 < RUN.length; j++) {
    const a = P(...RUN[j]), b = P(...RUN[j + 1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
    for (let s = 0; s < l - 0.01; s += 2.4) {
      const e = Math.min(l, s + 2.4), p = [a[0] + ux * s, a[1] + uz * s], q = [a[0] + ux * e, a[1] + uz * e];
      if (L && (L.onRoad(p[0], p[1], 0.3) || L.onRoad(q[0], q[1], 0.3))) continue;
      const y0 = h(...p), y1 = h(...q);
      K.wall(p, q, [y0 - 0.1, y1 - 0.1], [y0 + 1.55, y1 + 1.55], 0x35577f);
      for (let t = 0.16; t < e - s; t += 0.16) { const r = [p[0] + ux * t, p[1] + uz * t]; const y = y0 + ((y1 - y0) * t) / (e - s); K.bar([r[0] - uz * 0.03, y + 0.05, r[1] + ux * 0.03], [r[0] - uz * 0.03, y + 1.5, r[1] + ux * 0.03], 0.018, 0x203651); }
      K.bar([p[0], y0 + 1.6, p[1]], [q[0], y1 + 1.6, q[1]], 0.07, 0x2b4a6f);
      K.box(p[0], p[1], y0 - 0.1, y0 + 1.65, 0.1, 0.1, 0, 0x2b4a6f);
      solids.push({ x: (p[0] + q[0]) / 2, z: (p[1] + q[1]) / 2, yaw: Math.atan2(-uz, ux), hx: (e - s) / 2, hz: 0.12 });
    }
  }
  if (leafy.ok) for (const [u, w] of [[-1.5, 1], [-1.6, 3], [-1.5, 12.5], [-1.7, 14.5], [9, 15], [12, 15.2], [-2, -3], [6, -2]]) { const p = P(u, w); leafy.bush(p[0], h(...p) - 0.05, p[1], 2.6, 1.9, u + w, [0.6, 0.86, 0.55]); }
  return solids;
}

// ---------------------------------------------------------------------------------------------------------------------
// By the river: the district office's three flags on its lawn, the motor boats along its quay, the marina's pontoons
// and yachts across the river, Kalev's red billboard on the bank facing the bridge
const QUAY = [[-752, -262], [-700, -238]];
const OFFICE = [-737, -304];
const PONTOONS = [
  [[-874.7, -334.3], [-892.2, -316.9]], [[-880.5, -339.8], [-899.6, -320.6]], [[-894.2, -363.2], [-918.0, -339.4]],
  [[-901.4, -370.4], [-925.1, -346.5]], [[-923.4, -393.3], [-947.1, -369.5]],
];
const BILLBOARD = [-884, -298];
// a boat at (x, z) with its bow towards yaw's way (dx, dz), len long, wid wide, its waterline at y; a mast when sail
export function boat(K, x, z, dx, dz, len, wid, y, hull, sail, k) {
  const nx = -dz, nz = dx, P = (a, b) => [x + dx * a + nx * b, z + dz * a + nz * b];
  const ring = [P(-len / 2, -wid * 0.42), P(len * 0.15, -wid / 2), P(len / 2, 0), P(len * 0.15, wid / 2), P(-len / 2, wid * 0.42)];
  K.prism(ring, y - 0.3, y + 0.75, hull, null);
  K.flat(ring, y + 0.75, 0xd9d2c3);
  K.wall(ring[0], ring[1], y + 0.05, y + 0.18, k % 3 === 0 ? 0x1f3f7a : 0x2a2d31);
  K.wall(ring[3], ring[4], y + 0.05, y + 0.18, k % 3 === 0 ? 0x1f3f7a : 0x2a2d31);
  const c = P(-len * 0.08, 0), yaw = Math.atan2(-dz, dx);
  K.box(c[0], c[1], y + 0.75, y + (sail ? 1.35 : 1.75), len * (sail ? 0.34 : 0.4), wid * 0.62, yaw, 0xf2f2f0, sail ? 0xe9e9e6 : 0x6f7c88);
  if (!sail) { const w = P(len * 0.1, 0); K.wall(P(len * 0.1, -wid * 0.3), P(len * 0.1, wid * 0.3), y + 1.0, y + 1.65, 0x2f3c48); void w; }
  if (sail) {
    const m = P(len * 0.12, 0), top = y + 0.75 + sail;
    K.bar([m[0], y + 0.75, m[1]], [m[0], top, m[1]], 0.13, 0xd8dadd);
    const b = P(-len * 0.3, 0);
    K.bar([m[0], y + 1.9, m[1]], [b[0], y + 1.9, b[1]], 0.1, 0xd8dadd);
    // (the furled sail along the boom)
    K.bar([m[0], y + 2.08, m[1]], [b[0] + dx * 0.4, y + 2.04, b[1] + dz * 0.4], 0.24, k % 2 ? 0x24406d : 0xe8e6df);
    // (the forestay and backstay)
    const f = P(len / 2 - 0.2, 0), t = P(-len / 2 + 0.2, 0);
    K.bar([f[0], y + 0.8, f[1]], [m[0], top - 0.3, m[1]], 0.025, 0x9ea3a8);
    K.bar([t[0], y + 0.8, t[1]], [m[0], top - 0.1, m[1]], 0.025, 0x9ea3a8);
  }
}
function* riverSide(K, T, h, leafy, c) {
  const { world } = c;
  const wl = (x, z) => (world.waterLevelAt ? world.waterLevelAt(x, z) : world.meta.riverLevel);
  const land = (x, z) => h(x, z) > wl(x, z) + 0.3, water = (x, z) => h(x, z) < wl(x, z) - 0.25;
  // the office's flags: a row of three on the lawn between it and the quay
  {
    const [a, b] = QUAY, ql = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / ql, uz = (b[1] - a[1]) / ql;
    let nx = -uz, nz = ux;
    if ((OFFICE[0] - a[0]) * nx + (OFFICE[1] - a[1]) * nz < 0) { nx = -nx; nz = -nz; }
    const at = (t, o) => [a[0] + ux * t + nx * o, a[1] + uz * t + nz * o];
    let off = null;
    for (let o = 4; o <= 16 && off === null; o += 1) if ([-2.5, 0, 2.5].every((d) => land(...at(ql * 0.42 + d, o)))) off = o;
    if (off !== null) {
      const sets = [EST, [0x2a7a3a, 0xffffff, 0x2a7a3a], [0x003399]];
      [-2.5, 0, 2.5].forEach((d, k) => {
        const p = at(ql * 0.42 + d, off), y = h(...p);
        K.post(p[0], p[1], y - 0.1, y + 8.5, 0.06, 0xe8e8e6, 6, 0.045);
        flag(K, p[0], y + 8.4, p[1], ux, uz, sets[k], 1.6, 1.0);
      });
    }
    // the motor boats along the quay, side on to it
    let k = 0;
    for (let t = 6; t < ql - 4; t += 8.5, k++) {
      const p = at(t, -3.2);
      if (!water(...p) || !water(...at(t + 3.5, -3.2)) || !water(...at(t - 3.5, -3.2))) continue;
      boat(K, p[0], p[1], ux, uz, 7 + (k % 3), 2.6, wl(...p), k % 2 ? 0xf4f4f2 : 0xe9e6dc, 0, k);
    }
  }
  yield;
  // the marina: the pontoons, the yachts on both sides of each, bows in
  for (let r = 0; r < PONTOONS.length; r++) {
    const [a, b] = PONTOONS[r], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, nx = -uz, nz = ux;
    const y = wl(...a), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    K.box(m[0], m[1], y + 0.2, y + 0.5, l, 2.2, Math.atan2(-uz, ux), 0x6f6a62, 0x8f8576);
    for (let s = 0; s <= l; s += 6) K.post(a[0] + ux * s + nx * 1.2, a[1] + uz * s + nz * 1.2, y - 0.5, y + 0.95, 0.12, 0x5a534a);
    for (const side of [-1, 1]) {
      // how far the water goes on that side before the next pontoon
      let room = 30;
      for (let o = 0; o < PONTOONS.length; o++) {
        if (o === r) continue;
        const [c0, c1] = PONTOONS[o], cm = [(c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2], d = ((cm[0] - m[0]) * nx + (cm[1] - m[1]) * nz) * side;
        const along = Math.abs((cm[0] - m[0]) * ux + (cm[1] - m[1]) * uz);
        if (d > 0 && along < l) room = Math.min(room, d);
      }
      const len = Math.min(9.5, (room < 26 ? (room - 2.4) / 2 : 12) - 0.4);
      if (len < 5) continue;
      let k = r * 7 + (side > 0 ? 3 : 0);
      for (let s = 2.2; s < l - 1.5; s += 3.7, k++) {
        if ((k * 7) % 11 === 0) continue;                       // (a few berths empty)
        const L2 = len - (k % 3) * 0.6, c = [a[0] + ux * s + nx * side * (1.3 + L2 / 2), a[1] + uz * s + nz * side * (1.3 + L2 / 2)];
        if (!water(...c) || !water(c[0] + nx * side * L2 * 0.45, c[1] + nz * side * L2 * 0.45)) continue;
        const sail = k % 5 === 2 ? 0 : 10 + ((k * 3) % 5);
        boat(K, c[0], c[1], -nx * side, -nz * side, L2, 2.7 + (k % 2) * 0.4, y, k % 4 === 1 ? 0x2d3a52 : 0xf3f3f1, sail, k);
      }
    }
    yield;
  }
  // Kalev's billboard on the bank, its face to the bridge
  {
    let p = BILLBOARD;
    for (let k = 0; k < 12 && !land(...p); k++) p = [BILLBOARD[0] - k * 1.5, BILLBOARD[1] + k * 0.6];
    if (land(...p)) {
      const f = [c.face[0] - p[0], c.face[1] - p[1]], fl = Math.hypot(...f), fx = f[0] / fl, fz = f[1] / fl, dx = fz, dz = -fx;
      const q0 = [p[0] - dx * 3, p[1] - dz * 3], q1 = [p[0] + dx * 3, p[1] + dz * 3], y = h(...p);
      for (const q of [[p[0] - dx * 2, p[1] - dz * 2], [p[0] + dx * 2, p[1] + dz * 2]]) K.post(q[0] - fx * 0.2, q[1] - fz * 0.2, y - 0.2, y + 2.2, 0.1, 0x55595e);
      const mid = [p[0] - fx * 0.12, p[1] - fz * 0.12];
      K.box(mid[0], mid[1], y + 2.0, y + 5.2, 6.3, 0.2, Math.atan2(-dz, dx), 0x2b2e32, 0x2b2e32);
      T.label('kalev', q0, q1, y + 2.1, y + 5.1, 1, 0.02);
    }
  }
}

// ---------------------------------------------------------------------------------------------------------------------
// The bridge. Everything on it is laid along one straight line down the lap's carriageway (sildLine: the lap itself
// wanders by 0.3 m there, and the map's road widens for the turn at its far end, Martin 30 Nov: "the bridge ends can
// be straight and they do not have to turn in"). Offsets o are to the lap's right; the lap's carriageway is -3.8..3.8,
// the other one 10.3..17.9 beyond the middle strip.
const BRIDGE_I = [2290, 2430];                  // the lap's points to look for the bridge between
const LINE_I = [2318, 2398];                    // the lap's points the straight line runs through
const MID_IN = 4.05, MID_OUT = 10.05, MID_H = 0.42, PAVE = 0xc28da6, CONCRETE = 0xb9b6ae, RAILING = 0xc9583b;
// the kerbs: their faces and the footways behind them, up to the railings (Martin 30 Nov: "add a kerbstone and
// sidewalk to the whole bridge where the black bollards are")
const KERB_L = -4.0, KERB_R = 17.9, WALK_H = 0.13, GRANITE = 0x9d9c98;
export const EDGE_LINE = 3.25;                  // the lap's white edge lines on the bridge, either side of the line
export function sildLine(lap) {
  const A = lap.at(lap.SS[LINE_I[0]]), B = lap.at(lap.SS[LINE_I[1]]), l = Math.hypot(B[0] - A[0], B[1] - A[1]);
  const ux = (B[0] - A[0]) / l, uz = (B[1] - A[1]) / l, rx = -uz, rz = ux;
  return {
    ux, uz, rx, rz,
    P: (t, o) => [A[0] + ux * t + rx * o, A[1] + uz * t + rz * o],
    t: (x, z) => (x - A[0]) * ux + (z - A[1]) * uz,
    o: (x, z) => (x - A[0]) * rx + (z - A[1]) * rz,
  };
}
// where the lap crosses the bridge (s from and to, along the lap) and its two decks
export function sildSpan(world, lap) {
  const ds = (world.decks || []).filter((d) => (d.name || d.n) === PIRITA_SILD);
  if (!ds.length) return null;
  const own = ds.reduce((a, d) => (d.hw < a.hw ? d : a));
  const sOf = ([x, z]) => {
    let best = Infinity, bs = 0;
    for (let i = BRIDGE_I[0]; i < BRIDGE_I[1]; i++) { const p = lap.at(lap.SS[i]), d = Math.hypot(p[0] - x, p[1] - z); if (d < best) { best = d; bs = lap.SS[i]; } }
    return bs;
  };
  const e = [sOf(own.pts[0]), sOf(own.pts[own.pts.length - 1])];
  return { s0: Math.min(...e), s1: Math.max(...e), decks: ds, own };
}
// a deck's outer (left) edge as a straight line: its offset (the middle half of its stations) and how far along it runs
function deckRail(d, B) {
  const P = d.pts, os = [], ts = [];
  for (let i = 0; i < P.length; i++) {
    const a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, P.length - 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    const hw = d.ws ? d.ws[i] : d.hw, x = P[i][0] + (-dz / l) * hw, z = P[i][1] + (dx / l) * hw;
    ts.push(B.t(x, z));
    if (i >= P.length * 0.25 && i <= P.length * 0.75) os.push(B.o(x, z));
  }
  os.sort((p, q) => p - q);
  const o = os[os.length >> 1];
  return { o: o - Math.sign(o - 7) * 0.18, t0: Math.min(...ts), t1: Math.max(...ts) };
}
// The footways' tops in the ground's own look (Martin, 30 Nov: "bring the old colour and paint as it was lower, back
// again now higher onto the sidewalk"): the bridge's photo, drawn by the ground tiles WALK_H above the deck (world.addBump
// with a top and no height of its own, as kerb.js's pavements)
function footwayTops(world, lap, span) {
  const B = sildLine(lap), runs = [];
  for (const d of span.decks) {
    const R = deckRail(d, B), kerb = R.o < 7 ? KERB_L : KERB_R, out = Math.sign(R.o - kerb);
    runs.push({ a: kerb + out * 0.22, b: R.o + out * 0.05, y: kerb + out * 0.5, t0: R.t0, t1: R.t1 });
  }
  const pts = runs.flatMap((r) => [B.P(r.t0, r.a), B.P(r.t0, r.b), B.P(r.t1, r.a), B.P(r.t1, r.b)]);
  const x0 = Math.min(...pts.map((q) => q[0])) - 2, x1 = Math.max(...pts.map((q) => q[0])) + 2, z0 = Math.min(...pts.map((q) => q[1])) - 2, z1 = Math.max(...pts.map((q) => q[1])) + 2;
  world.addBump({
    x0, z0, x1, z1, at: () => 0,
    top(tx0, tz0, size, outA) {
      if (x1 < tx0 || x0 > tx0 + size || z1 < tz0 || z0 > tz0 + size) return;
      for (const r of runs) {
        const n = Math.max(2, Math.round((r.t1 - r.t0) / 2)), st = (r.t1 - r.t0) / n, m = Math.max(1, Math.round(Math.abs(r.b - r.a)));
        const yk = [];
        for (let k = 0; k <= n; k++) { const p = B.P(r.t0 + k * st, r.y); yk.push(world.topAt(p[0], p[1], 1) + WALK_H); }
        for (let k = 0; k < n; k++) for (let j = 0; j < m; j++) {
          const ta = r.t0 + k * st, tb = ta + st, oa = r.a + ((r.b - r.a) * j) / m, ob = r.a + ((r.b - r.a) * (j + 1)) / m;
          const cx = B.P((ta + tb) / 2, (oa + ob) / 2);
          if (cx[0] < tx0 || cx[0] >= tx0 + size || cx[1] < tz0 || cx[1] >= tz0 + size) continue;
          const A = [...B.P(ta, oa), yk[k]], Bq = [...B.P(tb, oa), yk[k + 1]], C = [...B.P(ta, ob), yk[k]], D = [...B.P(tb, ob), yk[k + 1]];
          for (const [p, q, w] of [[A, Bq, C], [C, Bq, D]]) {
            const tri = (q[1] - p[1]) * (w[0] - p[0]) - (q[0] - p[0]) * (w[1] - p[1]) >= 0 ? [p, q, w] : [p, w, q];
            for (const v of tri) outA.push(v[0], v[2], v[1]);
          }
        }
      }
    },
  });
}
function* bridge(K, T, h, leafy, c) {
  const { world, lap, span } = c, B = sildLine(lap);
  const top = (x, z) => world.topAt(x, z, 1);
  const P = B.P, ux = B.ux, uz = B.uz, yaw = Math.atan2(-uz, ux);
  const tOf = (s) => { const p = lap.at(s); return B.t(p[0], p[1]); };
  const ta = tOf(span.s0) - 6, tb = tOf(span.s1) + 4, tDeck0 = tOf(span.s0);
  // the middle strip: each end one round curve, a half circle as wide as the strip (Martin, 30 Nov: "make this
  // transition a touch smoother, in one line")
  const RN = (MID_OUT - MID_IN) / 2;
  const nose = (t) => { const d = Math.min(t - ta, tb - t); return d >= RN ? 1 : Math.sqrt(Math.max(0, 1 - (1 - d / RN) ** 2)); };
  const edge = (t) => { const m = (MID_IN + MID_OUT) / 2, w = ((MID_OUT - MID_IN) / 2) * nose(t); return [m - w, m + w]; };
  const ledges = c.ledges;
  for (let t = ta, e; t < tb - 0.01; t = e) {
    e = Math.min(tb, t + (t < ta + RN + 0.01 || t > tb - RN - 2.01 ? 0.375 : 2));
    const [a0, a1] = edge(t), [b0, b1] = edge(e);
    const A0 = P(t, a0), A1 = P(t, a1), B0 = P(e, b0), B1 = P(e, b1);
    const y = [top(A0[0], A0[1]), top(A1[0], A1[1]), top(B0[0], B0[1]), top(B1[0], B1[1])];
    // the concrete sides, the coping along both, the red paving between
    K.wall(A0, B0, [y[0] - 0.3, y[2] - 0.3], [y[0] + MID_H, y[2] + MID_H], CONCRETE, 0.92);
    K.wall(A1, B1, [y[1] - 0.3, y[3] - 0.3], [y[1] + MID_H, y[3] + MID_H], CONCRETE, 0.92);
    const ia = Math.min(0.3, (a1 - a0) / 2), ib = Math.min(0.3, (b1 - b0) / 2), IA0 = P(t, a0 + ia), IA1 = P(t, a1 - ia), IB0 = P(e, b0 + ib), IB1 = P(e, b1 - ib);
    K.quad([A0[0], y[0] + MID_H, A0[1]], [B0[0], y[2] + MID_H, B0[1]], [IB0[0], y[2] + MID_H, IB0[1]], [IA0[0], y[0] + MID_H, IA0[1]], 0xcfccc4);
    K.quad([IA1[0], y[1] + MID_H, IA1[1]], [IB1[0], y[3] + MID_H, IB1[1]], [B1[0], y[3] + MID_H, B1[1]], [A1[0], y[1] + MID_H, A1[1]], 0xcfccc4);
    K.quad([IA0[0], y[0] + MID_H - 0.02, IA0[1]], [IB0[0], y[2] + MID_H - 0.02, IB0[1]], [IB1[0], y[3] + MID_H - 0.02, IB1[1]], [IA1[0], y[1] + MID_H - 0.02, IA1[1]], PAVE, 0.92 + 0.08 * ((Math.round(t / 2) * 5) % 3) / 2);
    // (solid on both faces for the cars over the bridge itself, low enough to look over; on the way onto it the racing
    // line comes within a metre of its nose, which is left to be hit lightly as a kerb)
    const m = t + (e - t) / 2, hx = (e - t) / 2 + 0.05, ym = Math.min(...y);
    const f0 = P(m, (a0 + b0) / 2 + 0.3), f1 = P(m, (a1 + b1) / 2 - 0.3);
    if (t >= tDeck0 - 1 && Math.min(a1 - a0, b1 - b0) > 1.2) {
      ledges.push({ x: f0[0], z: f0[1], yaw, hx, hz: 0.3, top: ym + 1.2, low: ym - 3 });
      ledges.push({ x: f1[0], z: f1[1], yaw: yaw + Math.PI, hx, hz: 0.3, top: ym + 1.2, low: ym - 3 });
    }
  }
  yield;
  // the keep-right signs at both noses
  for (const [tt, dir] of [[ta + 0.7, -1], [tb - 0.7, 1]]) {
    const [o0, o1] = edge(tt), p = P(tt, (o0 + o1) / 2), y = top(p[0], p[1]) + MID_H;
    K.post(p[0], p[1], y - 0.05, y + 2.1, 0.04, 0x8f949a);
    const q0 = [p[0] + B.rx * 0.35 * dir, p[1] + B.rz * 0.35 * dir], q1 = [p[0] - B.rx * 0.35 * dir, p[1] - B.rz * 0.35 * dir];
    T.label('keep', q0, q1, y + 1.4, y + 2.1, 1, 0.05);
    K.wall([q0[0] - ux * 0.01 * dir, q0[1] - uz * 0.01 * dir], [q1[0] - ux * 0.01 * dir, q1[1] - uz * 0.01 * dir], y + 1.4, y + 2.1, 0x9da1a6);
  }
  // the twin lamps along the strip, the Estonian banners on them; flower bowls between
  const om = (MID_IN + MID_OUT) / 2;
  for (let t = tDeck0 + 8; t < tOf(span.s1) - 4; t += 28) {
    const base = P(t, om), y = top(base[0], base[1]) + MID_H;
    for (const side of [-1, 1]) {
      const p = P(t, om + side * 0.35), out = P(t, om + side * 2.75);
      K.post(p[0], p[1], y - 0.05, y + 10.5, 0.13, 0x8b9096, 8, 0.08);
      K.bar([p[0], y + 10.3, p[1]], [out[0], y + 10.55, out[1]], 0.1, 0x8b9096);
      K.box(out[0], out[1], y + 10.3, y + 10.55, 0.75, 0.34, yaw + Math.PI / 2, 0x4c5157, 0x5a6066);
      K.wall([out[0] - ux * 0.12, out[1] - uz * 0.12], [out[0] + ux * 0.12, out[1] + uz * 0.12], y + 10.28, y + 10.3, 0xfff0c8);
      // (the banner hangs from a short arm across the road, blue, black and white side by side)
      const rx = B.rx * side, rz = B.rz * side;
      for (let k = 0; k < 3; k++) {
        const u0 = 0.18 + k * 0.27, u1 = u0 + 0.27;
        K.quad([p[0] + rx * u0, y + 4.6, p[1] + rz * u0], [p[0] + rx * u1, y + 4.6, p[1] + rz * u1], [p[0] + rx * u1, y + 7.4, p[1] + rz * u1], [p[0] + rx * u0, y + 7.4, p[1] + rz * u0], EST[k]);
      }
      K.bar([p[0], y + 7.45, p[1]], [p[0] + rx * 1.05, y + 7.45, p[1] + rz * 1.05], 0.04, 0x8b9096);
    }
    for (const d of [-10, -6.5, 6.5, 10]) {
      const tt = t + d;
      if (tt < ta + 2 || tt > tb - 2) continue;
      const q = P(tt, om), yy = top(q[0], q[1]) + MID_H;
      K.post(q[0], q[1], yy - 0.02, yy + 0.62, 0.62, 0x9c9d99, 10, 0.92);
      K.post(q[0], q[1], yy + 0.62, yy + 0.66, 0.92, 0x8a8b87, 10, 0.86);
      if (leafy.ok) leafy.bush(q[0], yy + 0.5, q[1], 1.6, 0.95, tt, [1.08, 0.72, 0.86]);
    }
  }
  yield;
  // each deck's outer side, straight from end to end: the kerb stone, the footway up to the railing (the cars feel it
  // as a step, world.addSlab), the black bollards on it, the railing with bowed posts every 2 m and five rails, a
  // concrete post at each end
  for (const d of span.decks) {
    const R = deckRail(d, B), lapSide = R.o < 7;
    const kerb = lapSide ? KERB_L : KERB_R, out = Math.sign(R.o - kerb);       // (out: from the kerb towards the railing)
    const t0 = R.t0, t1 = R.t1, n = Math.max(2, Math.round((t1 - t0) / 2)), step = (t1 - t0) / n;
    // (the top along the kerb: the deck's, or at the ends, where the map's deck turns in, the road's)
    const yAt = (t, o) => { const p = P(t, o); return top(p[0], p[1]); };
    let prev = null;
    for (let k = 0; k <= n; k++) {
      const t = t0 + k * step, yk = yAt(t, kerb + out * 0.5), yr = yk;      // (level across: at the ends the bank falls away under the railing)
      const cur = { t, yk, yr, K0: P(t, kerb), K1: P(t, kerb + out * 0.22), W1: P(t, R.o + out * 0.05), r: P(t, R.o) };
      if (prev) {
        const a = prev, b = cur, s = WALK_H;
        // the stone's face and top, the footway
        K.wall(a.K0, b.K0, [a.yk - 0.05, b.yk - 0.05], [a.yk + s, b.yk + s], GRANITE, 0.86);
        K.quad([a.K0[0], a.yk + s, a.K0[1]], [b.K0[0], b.yk + s, b.K0[1]], [b.K1[0], b.yk + s, b.K1[1]], [a.K1[0], a.yk + s, a.K1[1]], GRANITE, 1.05);
        // (the footway itself is the ground's own picture raised with it: footwayTops below)
        // the railing: a concrete upstand, the rails
        const ra = a.r, rb = b.r, ya = a.yr + s, yb = b.yr + s;
        K.wall(P(a.t, R.o - out * 0.25), P(b.t, R.o - out * 0.25), [ya - 0.02, yb - 0.02], [ya + 0.2, yb + 0.2], CONCRETE, 0.9);
        K.quad([P(a.t, R.o - out * 0.25)[0], ya + 0.2, P(a.t, R.o - out * 0.25)[1]], [P(b.t, R.o - out * 0.25)[0], yb + 0.2, P(b.t, R.o - out * 0.25)[1]], [P(b.t, R.o + out * 0.12)[0], yb + 0.2, P(b.t, R.o + out * 0.12)[1]], [P(a.t, R.o + out * 0.12)[0], ya + 0.2, P(a.t, R.o + out * 0.12)[1]], 0xcdcac2);
        K.wall(P(a.t, R.o + out * 0.12), P(b.t, R.o + out * 0.12), [ya - 0.9, yb - 0.9], [ya + 0.2, yb + 0.2], CONCRETE, 0.8);
        for (const ry of [0.42, 0.62, 0.82, 1.0, 1.18]) {
          const o = ry > 1.1 ? 0.08 : 0.02;
          K.bar([ra[0] + B.rx * out * o, ya + ry, ra[1] + B.rz * out * o], [rb[0] + B.rx * out * o, yb + ry, rb[1] + B.rz * out * o], ry > 1.1 ? 0.09 : 0.04, RAILING);
        }
      }
      const [x, z] = cur.r, y = cur.yr + WALK_H, nx = B.rx * out, nz = B.rz * out;
      if (k > 0 && k < n) {
        // (bowed: out a little towards the river at the middle)
        K.bar([x, y + 0.2, z], [x + nx * 0.1, y + 0.7, z + nz * 0.1], 0.07, RAILING);
        K.bar([x + nx * 0.1, y + 0.7, z + nz * 0.1], [x + nx * 0.08, y + 1.2, z + nz * 0.08], 0.07, RAILING);
      } else K.box(x, z, y - 0.05, y + 1.35, 0.6, 0.6, yaw, CONCRETE, 0xd2cfc7);
      prev = cur;
    }
    // the stone's ends, down to the road
    for (const t of [t0, t1]) K.wall(P(t, kerb), P(t, R.o), yAt(t, kerb + out * 0.5) - 0.05, yAt(t, kerb + out * 0.5) + WALK_H, CONCRETE, 0.8);
    // bollards along the kerb, every 7 m: a car breaks them off and they fly (bollards.js, Martin 1 Dec 2026)
    for (let t = t0 + 3; t < t1 - 2; t += 7) {
      const p = P(t, kerb + out * 0.35), y = yAt(t, kerb + out * 0.35) + WALK_H;
      // (the railing behind it, `wall` metres on outwards: a bollard knocked that way bounces off it, not into the river)
      c.bollards.push({ x: p[0], y: y - 0.05, z: p[1], nx: B.rx * out, nz: B.rz * out, wall: Math.abs(R.o - (kerb + out * 0.35)) - 0.2 });
    }
    // the footway for the cars: the deck's top and the kerb's height, between the kerb's face and the railing
    const lo = Math.min(kerb, R.o), hi = Math.max(kerb, R.o), cs = [P(t0, lo), P(t0, hi), P(t1, lo), P(t1, hi)];
    c.slabs.push({
      x0: Math.min(...cs.map((q) => q[0])), z0: Math.min(...cs.map((q) => q[1])), x1: Math.max(...cs.map((q) => q[0])), z1: Math.max(...cs.map((q) => q[1])),
      at(x, z) { const t = B.t(x, z), o = B.o(x, z); if (t < t0 || t > t1 || o < lo || o > hi) return -Infinity; const p = P(t, kerb + out * 0.5); return world.topAt(p[0], p[1], 1) + WALK_H; },
    });
    yield;
  }
}

// ---------------------------------------------------------------------------------------------------------------------
// what is built as the car comes near: each place in its own queued job, its shapes in one mesh and its names in one
const NEAR = 450, FAR = 800;
export function createPiritaSild(scene, world, lap, L, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const span = sildSpan(world, lap);
  const face = span ? lap.at((span.s0 + span.s1) / 2).slice(0, 2) : [-800, -330];
  const h = (x, z) => world.heightAt(x, z);
  const ctx = { world, lap, L, span, face, solids: [], ledges: [], slabs: [], bollards: [] };
  const sites = [
    { name: 'vaba aja keskus', at: VABA.P(18, 12), make: vabaAja },
    { name: 'lihapood', at: LIHA.P(12, -8), make: lihapood },
    { name: 'merivalja tee 1', at: WINE.P(26, -9), make: wineWay },
    { name: 'river', at: [-820, -320], make: riverSide },
    { name: 'kalev', at: KALEV.P(9, 4), make: kalevClub },
    { name: 'purje 1', at: PURJE.P(4, 6), make: function* purje(K, T, hh, leafy, c) { c.solids.push(...(yield* purjeHouse(K, T, hh, leafy, c.L))); } },
  ];
  if (span) { sites.push({ name: 'bridge', at: face, make: bridge }); footwayTops(world, lap, span); }
  for (const s of sites) { s.built = false; s.meshes = []; }

  function* build(site) {
    const tex = yield* paintNames();
    const K = shapes(), T = labels(), leafy = leafyPlants(group, shadows);
    ctx.solids = []; ctx.ledges = []; ctx.slabs = []; ctx.bollards = [];
    yield* site.make(K, T, h, leafy, ctx);
    yield 'frame';
    const m = K.mesh(shadows);
    if (m) { m.name = 'pirita sild: ' + site.name; group.add(m); site.meshes.push(m); }
    yield;
    const t = T.mesh(tex);
    if (t) { group.add(t); site.meshes.push(t); }
    if (leafy.ok) { yield; const b = leafy.finish(); if (b) site.meshes.push(b); }
    if (ctx.solids.length) yield* world.addSolidsSteps(ctx.solids);
    if (ctx.ledges.length) world.addLedges(ctx.ledges);
    for (const sl of ctx.slabs) world.addSlab(sl);
    if (ctx.bollards.length) {
      yield;
      const b = breakableBollards(world, group, ctx.bollards, { shape: (yield* lapShapes())?.bollard, name: 'pirita sild: bollards' });
      bollards.push(b); site.meshes.push(b.mesh);
    }
  }
  const bollards = [];

  return {
    info: () => ({ built: sites.filter((s) => s.built).map((s) => s.name), tris: sites.reduce((n, s) => n + s.meshes.reduce((a, m) => a + (m.geometry.index ? m.geometry.index.count / 3 : 0) * (m.count || 1), 0), 0) }),
    bollards,
    // every frame after the car has moved: the bollards it breaks off, and their flight (for the sound: the hardest)
    tick(car, dt) {
      let snapped = 0, landed = 0;
      for (const b of bollards) { const r = b.tick(car, dt); snapped = Math.max(snapped, r.snapped); landed = Math.max(landed, r.landed); }
      return { snapped, landed };
    },
    mend() { for (const b of bollards) b.mend(); },
    update(car) {
      if (!car) return;
      for (const s of sites) {
        const d = Math.hypot(s.at[0] - car.x, s.at[1] - car.z);
        if (!s.built && d < NEAR && world.ready(s.at[0], s.at[1])) {
          s.built = true;
          jobs.add(function* piritaSild() { yield* build(s); }, 'pirita sild: ' + s.name);
        }
        for (const m of s.meshes) m.visible = d < FAR;
      }
    },
  };
}
