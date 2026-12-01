// Tartu maantee's roadside from Ülemiste out to the Peetri dealers (Martin, 1 Dec 2026, with his Street View shot of
// October 2025 at Tartu mnt 169: "add some 110 speed signs also which are led"). Read on street photos of 2025 and
// 2026 taken every 250 m along the road both ways (Mapillary) and measured on the Land Board's 2025 air photo
// (src/world/tln/tartumntsidedata.js, made by tools/tln/tartumnt/side.py):
//  - the LED speed signs: a black box on a grey post, a red ring with 110 in white lights under a red warning
//    triangle (lit on the pair at Tartu mnt 169 as on his shot), one in the median and one on the verge, four pairs;
//  - the median's guard rail from the Mõigu junction to the Peetri dealers, a W-beam on each face, solid to cars;
//  - the median's tall lamps with an arm over each carriageway (props.js TWINLAMP) in place of the map's one-armed
//    ones, past Ülemiste and from Mõigu on;
//  - the noise walls at Mõigu: grey panels over a pale green band on a concrete foot on the north-east side, clear
//    panels on the south-west, steel posts every 5 m, solid to cars.
// Built in small steps through the work queue when the car comes near a piece (the signs, the rail in four pieces,
// the walls); what stops a car is known at once. Tallinn only.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit } from '../handbuilt.js';
import { canvasTex } from './culture.js';
import { pastel } from '../pastel.js';
import { RAIL, TWINS, CLEAR, SIGNS, WALLS } from './tartumntsidedata.js';

const ROADLIGHT = 0, TWINLAMP = 57;
const unit = (x, z) => { const l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
const mid = (pts) => pts[Math.floor(pts.length / 2)];

// ---------------------------------------------------------------- the lamps (src/world/props.js)
// the map's one-armed lamps in the median: their ids, from the props' own data
export function tmsClear(data) {
  const out = new Set();
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) {
      if (a[k] !== ROADLIGHT) continue;
      const x = a[k + 1], z = a[k + 2];
      if (x < -2700 || x > -1000 || z < 5400 || z > 7900) continue;
      if (CLEAR.some((q) => Math.abs(q[0] - x) < 0.6 && Math.abs(q[1] - z) < 0.6)) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}
export const tmsProps = () => TWINS.map(([x, z, b]) => [TWINLAMP, x, z, b, 0]);

// ---------------------------------------------------------------- the LED sign's face
// The lights of a sign seen from the road: a grid of round lights, lit where the picture is (a red ring and white
// figures, a red triangle with a white mark), the rest dark. Two faces side by side: the triangle lit and not.
const COLS = 30, ROWS = 54, PX = 6;                 // lights across and up, pixels a light
// (the lights keep their own red: an LED sign greyed to the pastel of the painted places did not read as lit, so its
// face is painted with the pastel pass held off; a soft coral red rather than a hard one)
function ledFace() {
  const was = pastel.on;
  pastel.on = false;
  try { return ledPaint(); } finally { pastel.on = was; }
}
function ledPaint() {
  const W = COLS * PX, H = ROWS * PX;
  const cv = document.createElement('canvas');
  cv.width = W * 2; cv.height = H;
  const g = cv.getContext('2d');
  // the shapes at one pixel a light
  const sm = document.createElement('canvas');
  sm.width = COLS * 2; sm.height = ROWS;
  const s = sm.getContext('2d');
  s.fillStyle = '#000'; s.fillRect(0, 0, sm.width, sm.height);
  for (const k of [0, 1]) {
    const ox = k * COLS, cx = ox + COLS / 2;
    // the ring and the figures in its lower part
    s.strokeStyle = '#ff2a2a'; s.lineWidth = 3;
    s.beginPath(); s.arc(cx, 38, 12.5, 0, Math.PI * 2); s.stroke();
    s.fillStyle = '#ffffff'; s.font = 'bold 12px Arial, sans-serif'; s.textAlign = 'center'; s.textBaseline = 'middle';
    s.fillText('110', cx, 38.5, 20);
    // the triangle over it
    if (k) {
      s.strokeStyle = '#ff2a2a'; s.lineWidth = 2.2; s.lineJoin = 'round';
      s.beginPath(); s.moveTo(cx, 2.5); s.lineTo(ox + 26.5, 21.5); s.lineTo(ox + 3.5, 21.5); s.closePath(); s.stroke();
      s.fillStyle = '#ffffff'; s.fillRect(cx - 1, 8, 2, 7); s.fillRect(cx - 1, 16.5, 2, 2);
    }
  }
  const px = s.getImageData(0, 0, sm.width, sm.height).data;
  g.fillStyle = '#0d0d10'; g.fillRect(0, 0, cv.width, cv.height);
  // each light in its colour, an unlit one a dull grey; one path per colour
  const groups = new Map();
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS * 2; i++) {
    const q = (j * sm.width + i) * 4, r = px[q], gg = px[q + 1], b = px[q + 2], lum = (r + gg + b) / 3;
    const col = lum > 150 ? '#fffdf4' : r > 110 ? '#ff5249' : '#26272c';
    let a = groups.get(col);
    if (!a) groups.set(col, (a = []));
    a.push(i, j);
  }
  for (const [col, a] of groups) {
    g.fillStyle = col; g.beginPath();
    for (let k = 0; k < a.length; k += 2) { const x = a[k] * PX + PX / 2, y = a[k + 1] * PX + PX / 2; g.moveTo(x + PX * 0.38, y); g.arc(x, y, PX * 0.38, 0, Math.PI * 2); }
    g.fill();
  }
  sm.width = sm.height = 0;
  return canvasTex(cv, false);
}

// ---------------------------------------------------------------- the place
const SIGN_W = 1.1, SIGN_H = 1.98, SIGN_Y = 2.5;      // the face, and its foot over the ground
const WALL = { foot: 0.9, band: 0.45, top: 3.7 };     // the noise walls: concrete foot, green band over it, the top
const NEAR = 520;

export function createTartuMntSide(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z);

  // ---- what stops a car, at once: the rail and the walls in pieces along their lines, the signs' posts
  const solids = [];
  const along = (pts, hz) => {
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      solids.push({ x: (ax + bx) / 2, z: (az + bz) / 2, yaw: Math.atan2(-(bz - az), bx - ax), hx: Math.hypot(bx - ax, bz - az) / 2 + 0.05, hz });
    }
  };
  along(RAIL, 0.22);
  for (const w of WALLS) along(w.p, 0.2);
  for (const [x, z] of SIGNS) solids.push({ x, z, yaw: 0, hx: 0.1, hz: 0.1 });
  world.addSolids(solids);

  // ---- the pieces built near the car
  const pieces = [];
  const RAIL_PIECE = 40;                                  // points: 320 m of rail
  for (let i = 0; i < RAIL.length - 1; i += RAIL_PIECE) {
    const pts = RAIL.slice(i, Math.min(RAIL.length, i + RAIL_PIECE + 1));
    pieces.push({ kind: 'rail', pts, first: i === 0, last: i + RAIL_PIECE >= RAIL.length - 1, at: mid(pts) });
  }
  for (const w of WALLS) pieces.push({ kind: 'wall', w, at: mid(w.p) });
  for (let i = 0; i < SIGNS.length; i += 2) pieces.push({ kind: 'signs', list: SIGNS.slice(i, i + 2), at: SIGNS[i] });
  let face = null, faceMat = null, glassMat = null, made = 0;

  function* railPiece(P) {
    const A = areaKit(world, group, { shadows });
    const { p } = A;
    A.walk(P.pts, 2, ([x, z]) => p.box(0.14, 0.78, 0.12, 0x8d9096, x, h(x, z) + 0.39, z));
    for (let i = 0; i < P.pts.length - 1; i++) {
      const a = P.pts[i], b = P.pts[i + 1], [ux, uz] = unit(b[0] - a[0], b[1] - a[1]), n = [-uz, ux];
      for (const s of [-1, 1]) {
        const o = (q) => [q[0] + n[0] * 0.13 * s, q[1] + n[1] * 0.13 * s];
        A.bar(o(a), o(b), 0.05, 0.45, 0.6, 0xc4c8ce);
        A.bar(o(a), o(b), 0.06, 0.6, 0.75, 0xb4b8be);
      }
      if (i % 10 === 9 && jobs.late()) yield;
    }
    // the ends turned down into the ground
    const ends = [];
    if (P.first) ends.push([P.pts[1], P.pts[0]]);
    if (P.last) ends.push([P.pts[P.pts.length - 2], P.pts[P.pts.length - 1]]);
    for (const [a, b] of ends) {
      const [ux, uz] = unit(b[0] - a[0], b[1] - a[1]), e = [b[0] + ux * 4, b[1] + uz * 4];
      p.box(4.2, 0.12, 0.3, 0xb4b8be, (b[0] + e[0]) / 2, h(e[0], e[1]) + 0.3, (b[1] + e[1]) / 2, Math.atan2(-uz, ux));
    }
    yield;
    yield* A.finishSteps();
  }

  function* wallPiece(P) {
    const A = areaKit(world, group, { shadows });
    const { p } = A, pts = P.w.p, clear = P.w.k === 1;
    const glass = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1], g = Math.min(h(a[0], a[1]), h(b[0], b[1]));
      A.bar(a, b, 0.3, -0.3, WALL.foot, 0xc9c8c3, g);                                     // the concrete foot
      if (clear) {
        glass.push([a, b, g]);
        A.bar(a, b, 0.08, WALL.top - 0.12, WALL.top, 0x7d8288, g);                         // the clear panels' top rail
      } else {
        A.bar(a, b, 0.16, WALL.foot, WALL.foot + WALL.band, 0x8fcf9c, g);                   // the green band
        A.bar(a, b, 0.16, WALL.foot + WALL.band, WALL.top, i % 2 ? 0xa3a8ae : 0x9da2a8, g); // the grey panels
        A.bar(a, b, 0.17, WALL.top - 0.08, WALL.top, 0x8a8f95, g);                           // their cap
      }
      p.box(0.2, WALL.top + 0.15, 0.2, 0x5d6168, a[0], g + (WALL.top + 0.15) / 2, a[1]);    // the steel post
      if (i % 12 === 11 && jobs.late()) yield;
    }
    { const b = pts[pts.length - 1], g = h(b[0], b[1]); p.box(0.2, WALL.top + 0.15, 0.2, 0x5d6168, b[0], g + (WALL.top + 0.15) / 2, b[1]); }
    yield;
    if (glass.length) {
      // the clear panels: one see-through sheet along the wall (both sides alike, drawn in one go)
      const pos = [];
      for (const [a, b, g] of glass) {
        const y0 = g + WALL.foot, y1 = g + WALL.top - 0.12;
        pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y0, a[1], b[0], y1, b[1], a[0], y1, a[1]);
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.computeVertexNormals(); geo.computeBoundingSphere();
      glassMat ||= new THREE.MeshLambertMaterial({ color: 0xcfe2e8, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false });
      const m = new THREE.Mesh(geo, glassMat);
      m.matrixAutoUpdate = false; m.renderOrder = 2;
      group.add(m);
    }
    yield* A.finishSteps();
  }

  function* signPiece(P) {
    if (!face) {
      face = ledFace();
      yield;
      jobs.upload(face);
      yield;
      faceMat = new THREE.MeshBasicMaterial({ map: face, toneMapped: false });
    }
    const A = areaKit(world, group, { shadows });
    const { p } = A;
    const pos = [], uv = [];
    for (const [x, z, bearing, tri] of P.list) {
      const b = bearing * Math.PI / 180, fx = Math.sin(b), fz = -Math.cos(b), yaw = Math.atan2(-fx, -fz), g = h(x, z);   // (yaw: the box's x along the face's right, as bar() in handbuilt.js)
      // the post behind the box, the box, its frame
      p.box(0.15, SIGN_Y + SIGN_H * 0.8, 0.15, 0x8d9096, x - fx * 0.2, g + (SIGN_Y + SIGN_H * 0.8) / 2, z - fz * 0.2);
      p.box(SIGN_W + 0.16, SIGN_H + 0.16, 0.2, 0x2b2d31, x, g + SIGN_Y + SIGN_H / 2, z, yaw);
      // the face just in front of the box: a quad facing (fx, fz)
      const cx = x + fx * 0.105, cz = z + fz * 0.105, rx = fz, rz = -fx;    // (rx, rz): the face's right as seen from the road
      const y0 = g + SIGN_Y, y1 = y0 + SIGN_H, u0 = tri ? 0.5 : 0, u1 = u0 + 0.5;
      const L = [cx - rx * SIGN_W / 2, cz - rz * SIGN_W / 2], R = [cx + rx * SIGN_W / 2, cz + rz * SIGN_W / 2];
      pos.push(L[0], y0, L[1], R[0], y0, R[1], R[0], y1, R[1], L[0], y0, L[1], R[0], y1, R[1], L[0], y1, L[1]);
      uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.computeVertexNormals(); geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, faceMat);
    m.matrixAutoUpdate = false;
    group.add(m);
    yield;
    yield* A.finishSteps();
  }

  return {
    info: () => ({ pieces: pieces.length, built: made, twins: TWINS.length, signs: SIGNS.length, rail: RAIL.length, walls: WALLS.length }),
    update(car) {
      if (!car) return;
      for (const P of pieces) {
        if (P.built || Math.hypot(car.x - P.at[0], car.z - P.at[1]) > NEAR) continue;
        if (!world.ready(P.at[0], P.at[1])) continue;
        P.built = true;
        const run = P.kind === 'rail' ? railPiece : P.kind === 'wall' ? wallPiece : signPiece;
        jobs.add(function* () { yield* run(P); made++; }, `tartu mnt ${P.kind}`);
      }
    },
  };
}
