// The big junction by Stockmann where Tartu maantee comes into town and meets Pronksi, Rävala puiestee and Liivalaia
// (Martin, 1 Dec 2026, of the view from the Tartu maantee spawn: "cover the junction ... Check all the traffic
// islands, crossroads, lines, actual traffic lights where possible, kerbstones and actual sidewalks behind them").
// Tallinn only. The shapes are in tartupronksidata.js (OpenStreetMap checked against the 10 cm air photo).
//
// The map had it as tarmac from wall to wall with the streets' made-up lines across it. Now:
//  - the carriageway from kerb to kerb, granite kerbs round the five corners with the footway behind them raised to
//    the stone and paved (kerb.js), coming down to the road where a crossing meets it;
//  - the seven traffic islands, paved and kerbed all round (Pronksi's metre-wide separator, Liivalaia's median, the
//    triangles by the three slip lanes, the refuge by the tram tracks, Tartu mnt's long island with its grass);
//  - the tram strip along Tartu mnt as it comes in: warm paving between the rails, a kerb each side, the black
//    bollards between it and the lane into Pronksi (a car breaks them off: bollards.js), the plaza's beds behind it;
//  - the zebra crossings where they are (props.js ZEBRA), stop lines, the lane lines on the ways in, the lines
//    between the two ways of Rävala and Tartu mnt; the map's own lines and Mapillary's signals and crossings here
//    give way to these;
//  - the traffic lights: a grey post with its head toward the cars, a walkers' head toward the crossing and the blue
//    crossing sign at each end of a crossing with lights (props.js TLIGHT, knocked over like the other posts), and
//    the four gantries over the ways in with a head over each lane (and the two blue direction boards over Tartu
//    mnt, as in Martin's shot from the spawn).
//
//   tpVectors(vectors): before the map is painted;  tpClear(data) / tpProps(): the props;  createTartuPronksi(): the
//   kerbs, bollards and gantries, built through the work queue as the car comes near (all of it within 75 m of one
//   point, so it is one place to the game).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { surfaceArea, SURFACE } from '../data.js';
import { TALLINN } from '../../city.js';
import { areaKit } from '../handbuilt.js';
import { bed } from '../plantings.js';
import { pastel } from '../pastel.js';
import { grassTex } from '../streetkit.js';
import { inRing } from './culture.js';
import { createKerb, shaped } from './kerb.js';
import { breakableBollards } from './bollards.js';
import { CORNERS, ISLES, GRASS, BEDS, TRACK_N, TRACK_S, HULL, CROSS, APPROACH, MIDDLE, GANTRIES } from './tartupronksidata.js';

const ZEBRA = 7, SIGNAL = 2, TLIGHT_L = 58, TLIGHT_R = 59;
const MID = [-4700, 3435];
const NEAR = 400;                                   // m: the kerbs and gantries are built from here on
const TONE = { car: 'rgb(170,140,0)', walk: 'rgb(206,134,255)', isle: 'rgb(196,132,255)', tram: 'rgb(172,174,0)' };

const unit = (x, z) => { const l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
const bearing = (fx, fz) => (Math.atan2(fx, -fz) * 180) / Math.PI;
// a polyline moved d metres to its left (as seen on a map with north up, kerb.js's side)
function offset(pts, d) {
  return pts.map((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], [ux, uz] = unit(b[0] - a[0], b[1] - a[1]);
    return [p[0] + uz * d, p[1] - ux * d];
  });
}
const band = (pts, w) => [...pts, ...offset(pts, w).reverse()];
const box = (ring, m = 0) => {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const [x, z] of ring) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  return [x0 - m, z0 - m, x1 + m, z1 + m];
};
const inBox = (b, x, z) => x > b[0] && x < b[2] && z > b[1] && z < b[3];

// the tram strip: 2 m either side of the two tracks' middles
const STRIP_N = offset(TRACK_N, -2), STRIP_S = offset(TRACK_S, 2);
const STRIP = [...STRIP_N, ...STRIP_S.slice().reverse()];
const BANDS = CORNERS.map((c) => band(c.p, c.band));
const HULL_BOX = box(HULL, 1);
const inHull = (x, z) => inBox(HULL_BOX, x, z) && inRing(HULL, x, z);
const onFoot = (x, z) => ISLES.some((r) => inRing(r, x, z)) || BANDS.some((r) => inRing(r, x, z)) || BEDS.some((r) => inRing(r, x, z)) || inRing(STRIP, x, z);

// how far (x, z) is from a crossing's line, and whether it is beside the crossing (not past its ends)
function nearCrossing(x, z, by) {
  for (const c of CROSS) {
    const [ux, uz] = unit(c.b[0] - c.a[0], c.b[1] - c.a[1]), L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]);
    const t = (x - c.a[0]) * ux + (z - c.a[1]) * uz, d = Math.abs((x - c.a[0]) * uz - (z - c.a[1]) * ux);
    if (t > -1.6 && t < L + 1.6 && d < by) return true;
  }
  return false;
}

// The ground for the tyres: tarmac from kerb to kerb, the islands, footways and strip paved, the grass as grass
if (TALLINN) {
  surfaceArea(HULL, SURFACE.PAVED);
  for (const r of [...ISLES, ...BANDS, STRIP]) surfaceArea(r, SURFACE.PAVED);
  for (const r of [...GRASS, ...BEDS]) surfaceArea(r, SURFACE.GRASS);
  // the beds' shrubs (the map's own leafy lumps: plantings.js)
  for (const r of BEDS) bed(r, 0.75);
}

// ---------------------------------------------------------------------------------------------------------------------
// The map: before it is painted
export function tpVectors(vectors) {
  if (!TALLINN) return;
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // the map's made-up lines keep off the junction, and so do the lines and arrows measured there before (they were
  // read across the whole width, islands and all)
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || !r.pts.some(([x, z]) => inBox(HULL_BOX, x, z))) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inHull(x, z) && (!keep || keep(x, z));
  }
  for (let i = bars.length - 6; i >= 0; i -= 6) {
    if (inHull((bars[i] + bars[i + 2]) / 2, (bars[i + 1] + bars[i + 3]) / 2)) bars.splice(i, 6);
  }
  // the carriageway, then the footways, islands, tram strip and grass on it
  over.push({ cover: '#ff0', outer: HULL });
  tone.push({ outer: HULL, tone: TONE.car });
  for (const r of BANDS) { over.push({ cover: '#f00', outer: r }); tone.push({ outer: r, tone: TONE.walk }); }
  for (const r of ISLES) { over.push({ cover: '#f00', outer: r }); tone.push({ outer: r, tone: TONE.isle }); }
  over.push({ cover: '#f00', outer: STRIP });
  tone.push({ outer: STRIP, tone: TONE.tram });
  for (const r of [...GRASS, ...BEDS]) over.push({ cover: '#000', outer: r });

  // the lines
  const bar = (a, b, w) => bars.push(a[0], a[1], b[0], b[1], w, 0);
  const at = (p, u, s) => [p[0] + u[0] * s, p[1] + u[1] * s];
  const STOP = 2.7;                                   // m: the stop line behind the crossing's middle line
  for (const A of APPROACH) {
    const u = unit(A.u[0], A.u[1]), a = at(A.a, u, STOP), b = at(A.b, u, STOP);
    bar(a, b, 0.4);
    // the lane lines: solid for 18 m behind the stop line, then broken (3 m in every 9)
    for (let k = 1; k < A.lanes; k++) {
      const p = [a[0] + (b[0] - a[0]) * k / A.lanes, a[1] + (b[1] - a[1]) * k / A.lanes];
      const solid = Math.min(18, A.len);
      if (solid > 0.5) bar(at(p, u, 0.3), at(p, u, solid), 0.13);
      for (let s = solid + 6; s + 3 <= A.len; s += 9) bar(at(p, u, s), at(p, u, s + 3), 0.13);
    }
  }
  for (const m of MIDDLE) {
    const pts = shaped(m, 0.5, 4);
    let s = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      if (s >= STOP + 2.2) bar(pts[i], pts[i + 1], 0.15);
      s += l;
    }
  }
}

// ---------------------------------------------------------------------------------------------------------------------
// The props: Mapillary's signals and crossings in the junction go (these replace them), and whatever of theirs stands
// on what is now the carriageway
export function tpClear(data) {
  const out = new Set();
  if (!TALLINN) return out;
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) {
      const kind = a[k], x = a[k + 1], z = a[k + 2];
      if (!inBox(HULL_BOX, x, z)) continue;
      if (kind === SIGNAL || kind === ZEBRA || (inHull(x, z) && !onFoot(x, z))) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}

// the posts with lights at the ends of the crossings that have them, and the crossings' stripes
let propList = null;
export function tpProps() {
  if (!TALLINN) return [];
  if (propList) return propList;
  const out = [];
  for (const c of CROSS) {
    const [dx, dz] = unit(c.b[0] - c.a[0], c.b[1] - c.a[1]), L = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]);
    const mid = [(c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2];
    out.push([ZEBRA, +mid[0].toFixed(2), +mid[1].toFixed(2), +bearing(-dz, dx).toFixed(1), +(L - 0.6).toFixed(1)]);
    [c.a, c.b].forEach((e, k) => {
      if (!c.sig[k]) return;
      const into = k ? [-dx, -dz] : [dx, dz];                  // from this end over the road
      // the traffic beside this end: one way's, or on a two-way road the way that has this end on its right
      let t = c.t ? unit(c.t[0], c.t[1]) : [-into[1], into[0]];
      if (!c.t && (-t[1]) * (e[0] - mid[0]) + t[0] * (e[1] - mid[1]) < 0) t = [-t[0], -t[1]];
      // a metre back from the kerb, up to 2.4 m before the crossing as the cars come, on the footway or island
      let p = null;
      for (const back of [2.4, 1.8, 1.2, 0.6]) {
        for (const off of [1.0, 0.7, 0.45]) {
          const q = [e[0] - into[0] * off - t[0] * back, e[1] - into[1] * off - t[1] * back];
          if (onFoot(q[0], q[1]) || !inHull(q[0], q[1])) { p = q; break; }
        }
        if (p) break;
      }
      if (!p) return;
      // the head looks back up the road; the walkers' head over the crossing, on its left or its right
      const f = [-t[0], -t[1]], left = [f[1], -f[0]];
      out.push([into[0] * left[0] + into[1] * left[1] > 0 ? TLIGHT_L : TLIGHT_R, +p[0].toFixed(2), +p[1].toFixed(2), +bearing(f[0], f[1]).toFixed(1), 0]);
    });
  }
  return (propList = out);
}

// ---------------------------------------------------------------------------------------------------------------------
// The blue direction boards over Tartu mnt's way in (Martin's shot from the spawn, Aug 2024)
function boardTexture() {
  const was = pastel.on;
  pastel.on = false;                                  // (traffic signs keep their own blue, as the props' signs do)
  try {
    const W = 512, H = 128, cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const g = cv.getContext('2d');
    const panel = (x0, lines, arrow) => {
      g.fillStyle = '#2b5fae'; g.fillRect(x0, 0, 256, H);
      g.strokeStyle = '#f2f2f2'; g.lineWidth = 4; g.strokeRect(x0 + 5, 5, 246, H - 10);
      g.fillStyle = '#f2f2f2'; g.textBaseline = 'middle'; g.textAlign = 'left';
      lines.forEach((t, k) => { g.font = 'bold 34px Arial, sans-serif'; g.fillText(t, x0 + 74, 38 + k * 50, 172); });
      // the arrow: up, or up and to the left
      g.save(); g.translate(x0 + 38, 64); g.rotate(arrow); g.beginPath();
      g.moveTo(0, -36); g.lineTo(20, -10); g.lineTo(7, -10); g.lineTo(7, 34); g.lineTo(-7, 34); g.lineTo(-7, -10); g.lineTo(-20, -10); g.closePath(); g.fill(); g.restore();
    };
    panel(0, ['Pärnu', 'Mustamäe'], -0.6);
    panel(256, ['Rävala pst', 'Kesklinn'], 0);
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  } finally { pastel.on = was; }
}

export function createTartuPronksi(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'tartu mnt x pronksi';
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z);

  // ---- the kerbs: the corners' with their footways raised, the islands' and the tram strip's bare stones, each
  // broken where a crossing comes down to the road
  const runs = [];
  const cut = (pts, closed, props) => {
    let line = shaped(closed ? [...pts, pts[0]] : pts, 0.35, 0.8);
    if (closed) {
      // (start the ring at a lowered point, so no stretch of it wraps round the start)
      const k = line.findIndex(([x, z]) => nearCrossing(x, z, 2.0));
      if (k > 0) line = [...line.slice(k, -1), ...line.slice(0, k + 1)];
    }
    let cur = [];
    const flush = () => { if (cur.length > 2) runs.push(Object.assign(cur, props)); cur = []; };
    for (const p of line) { if (nearCrossing(p[0], p[1], 2.0)) flush(); else cur.push(p); }
    flush();
  };
  for (const c of CORNERS) cut(c.p, false, { walk: c.walk });
  // (an island's ring goes round with the island on its left: the other way round, it is turned)
  for (const r of ISLES) {
    let a = 0;
    for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; }
    cut(a > 0 ? r.slice().reverse() : r, true, { walk: 0 });
  }
  cut(STRIP_S.slice().reverse(), false, { walk: 0 });       // the strip's side by the lane (eastward: the strip on its left)
  cut(STRIP_N.slice().reverse(), false, { walk: 2.5 });     // the plaza's side
  const kerb = createKerb(world, group, runs, { H: 0.13, name: 'tartu x pronksi kerb' });

  // ---- what stops a car, known at once: the gantries' posts
  const solids = [];
  for (const G of GANTRIES) for (const e of [G.p[0], G.p[G.p.length - 1]]) solids.push({ x: e[0], z: e[1], yaw: 0, hx: 0.2, hz: 0.2 });
  world.addSolids(solids);

  // ---- the bollards along the tram strip, 0.4 m in from its kerb, every 2.4 m (none on the crossing)
  const bollardSpots = [];
  {
    const line = shaped(STRIP_S.slice().reverse(), 0, 0.5), side = offset(line, 0.4);
    let s = 0, next = 1.2;
    for (let i = 0; i < side.length - 1; i++) {
      const l = Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]);
      while (next <= s + l) {
        const t = (next - s) / l, x = side[i][0] + (side[i + 1][0] - side[i][0]) * t, z = side[i][1] + (side[i + 1][1] - side[i][1]) * t;
        if (!nearCrossing(x, z, 2.6) && x < -4642) bollardSpots.push([x, z]);
        next += 2.4;
      }
      s += l;
    }
  }
  let bollards = null;

  // ---- the gantries: two posts and a beam at 6.3 m, a head over each lane looking at the cars, the boards
  const lampMat = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: THREE.DoubleSide });
  lampMat.userData.pastel = true;
  const LAMPS = [[1, 0.16, 0.2], [1, 0.7, 0.2], [0.2, 1, 0.55]];
  function* gantries() {
    const A = areaKit(world, group, { shadows });
    const { p } = A;
    const lamp = { pos: [], col: [] };
    const quad = (cx, cy, cz, rx, rz, fx, fz, w, hgt, c) => {
      const x0 = cx - rx * w / 2 + fx * 0.002, z0 = cz - rz * w / 2 + fz * 0.002, x1 = cx + rx * w / 2 + fx * 0.002, z1 = cz + rz * w / 2 + fz * 0.002;
      const y0 = cy - hgt / 2, y1 = cy + hgt / 2;
      lamp.pos.push(x0, y0, z0, x1, y0, z1, x1, y1, z1, x0, y0, z0, x1, y1, z1, x0, y1, z0);
      for (let k = 0; k < 6; k++) lamp.col.push(c[0], c[1], c[2]);
    };
    for (const G of GANTRIES) {
      const pts = G.p, [fx, fz] = unit(G.face[0], G.face[1]), rx = -fz, rz = fx;     // (rx, rz): the head's right, seen by the driver
      const g0 = Math.min(...pts.map(([x, z]) => h(x, z))), TOP = 6.3;
      for (const e of [pts[0], pts[pts.length - 1]]) {
        p.box(0.32, TOP + 0.35, 0.32, 0x9a9ea6, e[0], h(e[0], e[1]) + (TOP + 0.35) / 2, e[1]);
        p.box(0.6, 0.12, 0.6, 0x8a8e96, e[0], h(e[0], e[1]) + 0.06, e[1]);
      }
      // the beam: a box truss of two chords and a web
      for (let i = 0; i < pts.length - 1; i++) {
        A.bar(pts[i], pts[i + 1], 0.16, TOP - 0.05, TOP + 0.11, 0x9a9ea6, g0);
        A.bar(pts[i], pts[i + 1], 0.16, TOP + 0.5, TOP + 0.66, 0x9a9ea6, g0);
        A.walk([pts[i], pts[i + 1]], 1.1, ([x, z]) => p.box(0.06, 0.55, 0.06, 0x9a9ea6, x, g0 + TOP + 0.3, z));
      }
      // the heads, evenly over the lanes between the posts
      const L = [0];
      for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      const along = (s) => {
        let i = 0;
        while (i < L.length - 2 && L[i + 1] < s) i++;
        const t = (s - L[i]) / (L[i + 1] - L[i]);
        return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t];
      };
      const total = L[L.length - 1], yaw = Math.atan2(-rz, rx);
      for (let k = 0; k < G.heads; k++) {
        const [x, z] = along(total * (0.18 + 0.7 * (k + 0.5) / G.heads)), y = g0 + TOP - 0.62;
        p.box(0.08, 0.5, 0.08, 0x2a2a30, x, g0 + TOP - 0.2, z);                         // the hanger
        p.box(0.36, 1.06, 0.26, 0x17161b, x, y, z, yaw);                               // the head
        p.box(0.56, 1.26, 0.03, 0x17161b, x - fx * 0.14, y, z - fz * 0.14, yaw);       // its backboard
        const on = (Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1) < 0.5 ? 0 : 2;
        LAMPS.forEach((c, j) => {
          const dim = j === on ? 1.6 : 0.12;
          quad(x + fx * 0.135, y + 0.32 - j * 0.32, z + fz * 0.135, rx, rz, fx, fz, 0.2, 0.2, c.map((v) => v * dim));
        });
        if (k % 2 && jobs.late()) yield;
      }
      if (G.boards) {
        // two boards over the beam, Pärnu and Mustamäe over the left lanes
        const tex = boardTexture();
        yield;
        jobs.upload(tex);
        yield;
        const pos = [], uv = [];
        [[0.72, 0], [0.3, 0.5]].forEach(([s, u0]) => {
          const [x, z] = along(total * s), w = 3.4, y0 = g0 + TOP + 0.75, y1 = y0 + 1.7;
          p.box(w + 0.1, 1.8, 0.08, 0x8a8e96, x - fx * 0.06, (y0 + y1) / 2, z - fz * 0.06, yaw);
          // (the driver's left is the (rx, rz) side: the picture's left edge goes there)
          const ax = x + rx * w / 2 + fx * 0.002, az = z + rz * w / 2 + fz * 0.002, bx = x - rx * w / 2 + fx * 0.002, bz = z - rz * w / 2 + fz * 0.002;
          pos.push(ax, y0, az, bx, y0, bz, bx, y1, bz, ax, y0, az, bx, y1, bz, ax, y1, az);
          uv.push(u0, 0, u0 + 0.5, 0, u0 + 0.5, 1, u0, 0, u0 + 0.5, 1, u0, 1);
        });
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        geo.computeVertexNormals(); geo.computeBoundingSphere();
        const mat = new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide });
        mat.userData.pastel = true;
        const m = new THREE.Mesh(geo, mat);
        m.matrixAutoUpdate = false;
        m.name = 'tartu x pronksi: boards';
        group.add(m);
      }
      yield;
    }
    // the grass on Tartu mnt's island, level with its kerb (the photo's grass under it was a dark smear)
    for (const r of GRASS) {
      const g = new THREE.ShapeGeometry(new THREE.Shape(r.map(([x, z]) => new THREE.Vector2(x, z))));
      const P = g.attributes.position, uv = [];
      for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getY(i); P.setXYZ(i, x, h(x, z) + 0.11, z); uv.push(x, z); }
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.computeVertexNormals(); g.computeBoundingSphere();
      const lawn = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: grassTex(1), side: THREE.DoubleSide }));
      lawn.matrixAutoUpdate = false; lawn.receiveShadow = true;
      lawn.name = 'tartu x pronksi: grass';
      group.add(lawn);
    }
    yield;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(lamp.pos, 3));
    const col = new THREE.Float32BufferAttribute(lamp.col, 3);
    col.userData = { pastel: true };                     // (lit lamps keep their colours)
    geo.setAttribute('color', col);
    geo.computeBoundingSphere();
    const lm = new THREE.Mesh(geo, lampMat);
    lm.matrixAutoUpdate = false;
    lm.name = 'tartu x pronksi: lamps';
    group.add(lm);
    yield 'frame';
    yield* A.finishSteps();
    if (bollardSpots.length) {
      yield;
      bollards = breakableBollards(world, group, bollardSpots.map(([x, z]) => ({ x, y: h(x, z) + 0.13, z })), { name: 'tartu x pronksi: bollards' });
    }
  }
  let built = false;

  return {
    kerb, runs,
    info: () => ({ runs: runs.length, built, bollards: bollardSpots.length, signals: tpProps().filter((q) => q[0] !== ZEBRA).length }),
    // every frame after the car has moved: the bollards it breaks off (for the sound: the hardest)
    tick(car, dt, sound) {
      if (!bollards) return;
      const b = bollards.tick(car, dt);
      if (b.snapped && sound) sound.rubber('post', Math.min(1.3, 0.35 + b.snapped / 20));
    },
    mend() { bollards?.mend(); },
    update(car) {
      if (!car) return;
      kerb.update(car);
      if (built || Math.hypot(car.x - MID[0], car.z - MID[1]) > NEAR || !world.ready(MID[0], MID[1])) return;
      built = true;
      jobs.add(function* () { yield* gantries(); }, 'tartu x pronksi gantries');
    },
  };
}
