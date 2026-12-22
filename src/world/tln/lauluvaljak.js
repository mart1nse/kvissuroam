// Lauluväljak, the song festival grounds (Martin's landmark list, 28 Nov 2026; drawn again 30 Nov 2026 from his Street
// View shots from the arena and the field, the Maa-amet oblique and orthophotos: "It could look a lot nicer. detail the
// houses aswell, there is also somekind of a bridge connection to the left house. Also the stairs start a lot more
// further out and go up higher"). The LOD2 model has the arch as a closed hump (base 1068 in '-3_4'), its open mouth
// walled up, and the control tower as a plain block (base 1196); both are hidden and drawn here:
//   - the shell: the leaf-shaped plan measured on the LOD2 roof; its front lip an ellipse over the field (34 m at the
//     top, as seen from the field) down to the legs' feet 9.5 m up at the two tips, the back edge 18.5 m up; pale sheet
//     metal on top, wooden boards underneath (a small repeating picture), a deep white concrete rim along the front
//     with its rail on top and the row of little teeth under its inner edge, a white foot under each tip;
//   - the glazed back wall under the shell's back edge, white mullions in front of the glass, and the conductor's
//     box in the middle at the top of the tiers;
//   - the singers' tiers: rows following the tiers' front as the orthophoto shows it (14 m in front of the tips in the
//     middle, 24 to 33 m at the ends), 1.2 m deep and 0.48 m up a row, up to 13 m at the back, between the two wings
//     and under the shell; the four stair heads on them; a ramp over the rows' noses for the cars;
//   - the wings: a white beam 8 to 9.8 m up from each foot of the arch to a tower, a stone-clad wall under it, and an
//     open passage under the beam at the tower's end (the "bridge" to the glazed control tower);
//   - the control tower at the south wing: a dark stone ground floor, three glazed floors with light blue spandrels,
//     the floor slabs reaching out at its far end, the small top storey, antennas and three flags;
//   - the fire tower at the north wing: a stone-clad shaft 35 m high, the column of windows with white sills, the
//     glazed top, the white cap with its rail, the lantern and the bowl;
//   - the arena: the brown and white stone lines (the axis to the stage and the line across), the posts in front of
//     the tiers.
// Built in steps through the work queue when the car comes within 450 m. Two pictures of 256 x 256 (paintScale).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { setHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { flatPaint } from './culture.js';
import { TLN_PREVIEW } from '../../city.js';
import { createLauluBlend } from './laulublend.js';
export { lauluWallHide } from './laulublend.js';

// the shell's frame: O the north tip, E along the mouth to the south tip (L long), N out of the mouth to the field
const O = [-2226.1, 2032.8], E = [-0.4006, 0.9163], N = [0.9163, 0.4006], L = 93.9;
// the shell's front lip and back edge, v (metres back from the tips' line, minus = in front) along u
const VF = [[0, 0], [8, -1], [15.6, -2.5], [23.5, -8.5], [31.3, -11.5], [39.1, -12.5], [47, -14.5], [54.8, -14.5], [62.6, -12], [70.4, -8.5], [78.2, -5.5], [86, -2.5], [93.9, 0]];
const VB = [[0, 0], [8, 2], [15.6, 9.5], [23.5, 15.5], [31.3, 18.5], [39.1, 21.5], [47, 21.5], [54.8, 19], [62.6, 18.5], [70.4, 15.5], [78.2, 9.5], [86, 2], [93.9, 0]];
// the tiers' front (the orthophoto's line between the white rows and the arena's tarmac), ends at the wings
const VT = [[-11, -28.4], [-1.7, -24.4], [10.5, -18.9], [23.3, -14.6], [36.7, -14.0], [48.4, -14.7], [60.6, -16.8], [74.7, -21.9], [88.5, -27.9], [101, -34]];
const G0 = 11.6;                                     // the ground under the stage
const H_LIP = 34, H_BACK = 18.5, H_FOOT = 9.5, THICK = 0.5;
const TREAD = 1.2, RISE = 0.52;
const FIRE = { x: -2184, z: 2039.5, w: 5.0, d: 3.6, h: 35 };           // the fire tower: its foot, x and z widths, the shaft's height
const CTRL = { c: [-2227.4, 2145.1], a: [0.586, 0.809], len: 13.5, dep: 5.8 };   // the control tower (LOD2 base 1196): middle, long side
const KEY = '-3_4', BASE = 1068, X0 = -2720, Z0 = 1760;
const COL = {
  top: 0xb9c7d1, rim: 0xf1f1ed, teeth: 0xe6e6e2, rail: 0x34465e, wall: 0xe4e2dc, glass: 0x41505c,
  tread: 0xd9dcdb, riser: 0xa9b0b5, beam: 0xf0f0ec, white: 0xeaeae6, dark: 0x2c3138,
  gl: 0x2b3c48, span: 0x9fbfd2, base: 0x6b665f, sign: 0x2a62b0,
};

const lerpT = (T, u) => { for (let i = 1; i < T.length; i++) if (u <= T[i][0]) { const [u0, v0] = T[i - 1], [u1, v1] = T[i]; return v0 + ((v1 - v0) * (u - u0)) / (u1 - u0); } return T[T.length - 1][1]; };
const at = (u, v) => [O[0] + E[0] * u - N[0] * v, O[1] + E[1] * u - N[1] * v];
const uvOf = (x, z) => { const dx = x - O[0], dz = z - O[1]; return [dx * E[0] + dz * E[1], -(dx * N[0] + dz * N[1])]; };
const YAW = Math.atan2(-E[1], E[0]);                                     // (a box's local x along the mouth, local z back)
const HALF = L / 2;
const arc = (u) => Math.sqrt(Math.max(0, 1 - ((u - HALF) / HALF) ** 2));
const lipH = (u) => H_FOOT + (H_LIP - H_FOOT) * arc(u);
const backH = (u) => H_FOOT + (H_BACK - H_FOOT) * arc(u);
// the shell's top, absolute: high and nearly level at the lip, falling faster towards the back edge
function shellH(u, v) {
  const vf = lerpT(VF, u), vb = lerpT(VB, u), s = vb - vf > 0.01 ? Math.min(1, Math.max(0, (v - vf) / (vb - vf))) : 0;
  const a = lipH(u), b = backH(u);
  return G0 + b + (a - b) * (1 - s ** 1.4);
}

// the wings: from each foot of the arch to its tower (u, v), and which side of them the tiers are on
const WN = [[1.2, -1.5], uvOf(FIRE.x - FIRE.w / 2, FIRE.z)];
const CA = [CTRL.c[0] - CTRL.a[0] * CTRL.len / 2, CTRL.c[1] - CTRL.a[1] * CTRL.len / 2];        // the control tower's end facing the stage
const WS = [[L - 1.2, -1.5], uvOf(...CA)];
const sideOf = (W, u, v) => { const [[u0, v0], [u1, v1]] = W, du = u1 - u0, dv = v1 - v0; return (du * (v - v0) - dv * (u - u0)) / Math.hypot(du, dv); };
const SN = Math.sign(sideOf(WN, 47, -10)), SS = Math.sign(sideOf(WS, 47, -10));
const inWings = (u, v, m) => sideOf(WN, u, v) * SN >= m && sideOf(WS, u, v) * SS >= m;
// the back wall: 2.2 m inside the back edge, and half way between the lip and the edge near the tips
const wallV = (u) => { const c = Math.min(L, Math.max(0, u)), vb = lerpT(VB, c); return Math.max(vb - 2.2, (vb + lerpT(VF, c)) / 2); };
const backOf = (u) => wallV(u) - 0.25;                                 // (its face)
const WALL_M = 0.45;                                                   // (half the wing wall's thickness)

// the shell's underside over the ground (local), less a man's height: where the tiers stop rising
function capOf(u, v, g) {
  if (u <= 0 || u >= L || v < lerpT(VF, u)) return Infinity;
  return shellH(u, v) - THICK - 2.2 - g;
}

// the tiers as ground for the cars (Martin, 29 Nov 2026: "let me drive up the stairs under the song festival dome"):
// a ramp over the rows' noses, RISE up for each TREAD back, from the arena a row in front of the first to the last row
// at this place along the mouth, and level from there to the back wall; -Infinity off the tiers
function tierRamp(u, v) {
  const vt = lerpT(VT, u);
  if (v < vt - TREAD || u < -12 || u > 102 || !inWings(u, v, WALL_M)) return -Infinity;
  const back = backOf(u);
  if (v > back + 0.2) return -Infinity;
  const kmax = Math.floor((back - 0.3 - vt) / TREAD);
  if (kmax < 0) return -Infinity;
  const r = Math.max(0, Math.min((RISE * (v - vt + TREAD)) / TREAD, (kmax + 1) * RISE));
  return Math.min(r, capOf(u, v, G0 + 0.4));
}

export function lauluvaljakWalls(walls) {
  // (the control tower is in the colour survey: its entry there is the one hidden, or the survey's would still draw it)
  setHouseColours(walls, KEY, X0, Z0, [
    { base: BASE, x: -2245, z: 2075, wall: COL.wall, roof: COL.top, reach: 70, hide: true },
    { base: 1196, x: CTRL.c[0], z: CTRL.c[1], wall: COL.white, roof: COL.white, reach: 14, hide: true },
  ]);
}

// ---------------------------------------------------------------- shapes
// quads [a, b, c, d] of [x, y, z] corners in order round them, each flat, into a Parts in one colour
function quads(p, list, hex) {
  if (!list.length) return;
  const pos = new Float32Array(list.length * 18), nor = new Float32Array(list.length * 18);
  let o = 0;
  for (const [a, b, c, d] of list) {
    const ux = c[0] - a[0], uy = c[1] - a[1], uz = c[2] - a[2], vx = d[0] - b[0], vy = d[1] - b[1], vz = d[2] - b[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    for (const q of [a, b, c, a, c, d]) { pos[o] = q[0]; pos[o + 1] = q[1]; pos[o + 2] = q[2]; nor[o] = nx; nor[o + 1] = ny; nor[o + 2] = nz; o += 3; }
  }
  p.put(pos, nor, null, list.length * 6, 1, 1, 1, hex, 0, 0, 0, 0);
}
// a six-sided block from its four bottom and four top corners (in the same order round)
const block = (b, t) => [[b[0], b[1], t[1], t[0]], [b[1], b[2], t[2], t[1]], [b[2], b[3], t[3], t[2]], [b[3], b[0], t[0], t[3]], [t[0], t[1], t[2], t[3]], [b[3], b[2], b[1], b[0]]];

// textured quads: corners [x, y, z] and their picture places [s, t] (metres over the picture's size: it repeats)
function uvQuads() {
  const pos = [], uv = [], nor = [], idx = [];
  function quad(a, b, c, d, ta, tb, tc, td) {
    const ux = c[0] - a[0], uy = c[1] - a[1], uz = c[2] - a[2], vx = d[0] - b[0], vy = d[1] - b[1], vz = d[2] - b[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const o = pos.length / 3;
    for (const q of [a, b, c, d]) { pos.push(q[0], q[1], q[2]); nor.push(nx, ny, nz); }
    uv.push(...ta, ...tb, ...tc, ...td);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  // an upright wall from map point a to b, between y0 and y1 (absolute), the picture in metres from s0 along it
  function wall(a, b, y0, y1, S = 4, s0 = 0) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    quad([a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]], [s0 / S, y0 / S], [(s0 + l) / S, y0 / S], [(s0 + l) / S, y1 / S], [s0 / S, y1 / S]);
  }
  function mesh(mat) {
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.matrixAutoUpdate = false; m.receiveShadow = true;
    return m;
  }
  return { quad, wall, mesh };
}

// ---------------------------------------------------------------- the two pictures (4 x 4 m each, repeating)
function rnd(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
// boards running along the shell, 0.2 m wide, warm brown in slightly different tones, dark joints
function paintWood(k) {
  const n = Math.round(256 * k), cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const g = cv.getContext('2d'), r = rnd(7), px = n / 4;
  g.fillStyle = '#7b4d2c'; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 20; i++) {
    const y = (i * n) / 20, t = 0.9 + r() * 0.18;
    g.fillStyle = `rgb(${Math.round(146 * t)},${Math.round(94 * t)},${Math.round(52 * t)})`;
    g.fillRect(0, y, n, n / 20);
    for (let j = 0; j < 2; j++) { g.fillStyle = `rgba(${r() < 0.5 ? '60,34,18' : '170,120,74'},0.1)`; g.fillRect(0, y + r() * (n / 20), n, Math.max(1, px * 0.015)); }
    g.fillStyle = 'rgba(40,22,10,0.55)'; g.fillRect(0, y, n, Math.max(1, px * 0.025));
    const cut = r() * n;                                             // a board's end
    g.fillRect(cut, y, Math.max(1, px * 0.02), n / 20);
  }
  return cv;
}
// dolomite cladding: courses 0.22 to 0.45 m high, stones 0.3 to 1.1 m long in greys and buffs, darker joints
function paintStone(k) {
  const n = Math.round(256 * k), cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const g = cv.getContext('2d'), r = rnd(11), px = n / 4;
  g.fillStyle = '#5e5a54'; g.fillRect(0, 0, n, n);
  const rows = [0.3, 0.38, 0.26, 0.42, 0.32, 0.24, 0.36, 0.3, 0.4, 0.28, 0.34, 0.38, 0.32];      // (they make up 4 m)
  let y = 0;
  for (const h of rows) {
    let s = -r() * 0.8;
    while (s < 4) {
      const w = 0.3 + r() * 0.8, t = 0.8 + r() * 0.35, warm = r() * 10;
      g.fillStyle = `rgb(${Math.round((138 + warm) * t)},${Math.round((132 + warm * 0.6) * t)},${Math.round(122 * t)})`;
      for (const o of [0, 4]) g.fillRect((s + o) * px + 1, y * px + 1, w * px - 1.5, h * px - 1.5);
      if (s + w > 4) g.fillRect(0, y * px + 1, (s + w - 4) * px - 1.5, h * px - 1.5);
      s += w;
    }
    y += h;
  }
  return cv;
}
function texOf(cv) {
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  return t;
}

// the stone lines across the arena: a brown band between two white ones (the axis to the stage, the line across)
// (front: more of it, a line of map points: along the stand's foot)
export function arenaLines(h, front = []) {
  const fp = flatPaint(h, 0.05);
  const between = ([xa, za], [xb, zb]) => {
    const dx = xb - xa, dz = zb - za, l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l, n = Math.ceil(l / 4);
    const strip = (o0, o1, hex) => fp.quad([xa + nx * o0, za + nz * o0], [xb + nx * o0, zb + nz * o0], [xb + nx * o1, zb + nz * o1], [xa + nx * o1, za + nz * o1], hex, n);
    strip(-0.24, -0.16, 0xe8e6df); strip(-0.16, 0.16, 0x8a6a4a); strip(0.16, 0.24, 0xe8e6df);
  };
  const line = (a, b) => between(at(...a), at(...b));
  for (let i = 1; i < front.length; i++) between(front[i - 1], front[i]);
  line([47.6, lerpT(VT, 47.6) - 0.3], [42.6, -85.3]);
  line([5.5, -35.3], [85.9, -38.7]);
  return fp.mesh();
}

export function createLauluvaljak(scene, world, o = {}) {
  if (TLN_PREVIEW) return createLauluBlend(scene, world, { ...o, lines: arenaLines, plain: () => plainLaulu(scene, world, o) });
  return plainLaulu(scene, world, o);
}
function plainLaulu(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the hump the map has here is hidden: its footprint is freed of the map's wall (the back wall drawn here is the
  // solid), and the tiers are a ramp (the ground's height read as it is asked: the map may not be there yet)
  world.addFree([{ x: at(47, 3.5)[0], z: at(47, 3.5)[1], yaw: YAW, hx: 48.5, hz: 19.5 }]);      // (from in front of the lip to behind the back wall)
  // (the hump's own roofs are left out of the roof grid: low at its back edges, unseen, they caught a car coming off
  // the tiers; the shell drawn here is the roof to land on instead)
  world.dropRoofs?.([{ base: BASE, x0: -2290, z0: 2010, x1: -2170, z1: 2140 }]);
  world.addSlab({
    x0: -2290, x1: -2170, z0: 2010, z1: 2140,
    at(x, z) {
      const [u, v] = uvOf(x, z);
      return u < 0 || u > L || v < lerpT(VF, u) || v > lerpT(VB, u) ? -Infinity : shellH(u, v);
    },
  });
  {
    const cs = [[-12, -36], [102, -36], [-12, 22], [102, 22]].map(([u, v]) => at(u, v));
    world.addSlab({
      x0: Math.min(...cs.map((c) => c[0])), x1: Math.max(...cs.map((c) => c[0])), z0: Math.min(...cs.map((c) => c[1])), z1: Math.max(...cs.map((c) => c[1])),
      at(x, z) {
        const [u, v] = uvOf(x, z), r = tierRamp(u, v);
        return r === -Infinity ? r : world.heightAt(x, z) + r;
      },
    });
  }

  function* build() {
    const p = new Parts(), solids = [], h = (x, z) => world.heightAt(x, z);
    const k = paintScale();
    const wood = uvQuads(), stone = uvQuads();

    // ---- the shell: the metal top, the wooden underside (boards along the mouth)
    {
      const nu = 40, nv = 12, top = [], grid = [];
      for (let i = 0; i <= nu; i++) {
        const u = (L * i) / nu, vf = lerpT(VF, u), vb = lerpT(VB, u), row = [];
        for (let j = 0; j <= nv; j++) { const v = vf + ((vb - vf) * j) / nv, [x, z] = at(u, v); row.push([x, shellH(u, v), z, u, v]); }
        grid.push(row);
      }
      for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
        const a = grid[i][j], b = grid[i + 1][j], c = grid[i + 1][j + 1], d = grid[i][j + 1];
        top.push([a, b, c, d].map((q) => [q[0], q[1] + 0.02, q[2]]));
        const dn = (q) => [q[0], q[1] - THICK, q[2]], tx = (q) => [q[3] / 4, q[4] / 4];
        wood.quad(dn(a), dn(b), dn(c), dn(d), tx(a), tx(b), tx(c), tx(d));
      }
      quads(p, top, COL.top);
    }
    yield;
    // ---- the rim along the front lip: its face, its soffit, its inner face, the rail on top, the teeth under it
    {
      const n = 56, face = [], soffit = [], inner = [], cap = [], rail = [], pts = [];
      for (let i = 0; i <= n; i++) {
        const u = (L * i) / n, vf = lerpT(VF, u), y = shellH(u, vf), [x, z] = at(u, vf - 0.05), [xi, zi] = at(u, vf + 1.4), [xc, zc] = at(u, vf + 1.6);
        pts.push({ u, y, x, z, xi, zi, yi: shellH(u, vf + 1.4) - THICK, xc, zc, yc: shellH(u, vf + 1.6) + 0.04 });
      }
      for (let i = 0; i < n; i++) {
        const a = pts[i], b = pts[i + 1];
        face.push([[a.x, a.y + 0.5, a.z], [b.x, b.y + 0.5, b.z], [b.x, b.y - 1.9, b.z], [a.x, a.y - 1.9, a.z]]);
        soffit.push([[a.x, a.y - 1.9, a.z], [b.x, b.y - 1.9, b.z], [b.xi, b.y - 1.9, b.zi], [a.xi, a.y - 1.9, a.zi]]);
        inner.push([[a.xi, a.y - 1.9, a.zi], [b.xi, b.y - 1.9, b.zi], [b.xi, b.yi, b.zi], [a.xi, a.yi, a.zi]]);
        cap.push([[a.x, a.y + 0.5, a.z], [b.x, b.y + 0.5, b.z], [b.xc, b.yc, b.zc], [a.xc, a.yc, a.zc]]);
        if (a.u > 6 && b.u < L - 6) rail.push([[a.x, a.y + 1.45, a.z], [b.x, b.y + 1.45, b.z], [b.x, b.y + 1.38, b.z], [a.x, a.y + 1.38, a.z]]);
      }
      quads(p, face, COL.rim); quads(p, soffit, COL.teeth); quads(p, inner, COL.teeth); quads(p, cap, COL.rim); quads(p, rail, COL.rail);
      // the rail's posts, and the teeth hanging under the rim's inner edge, every few metres along it
      for (let i = 0; i <= 44; i++) {
        const u = 5 + ((L - 10) * i) / 44, vf = lerpT(VF, u), y = shellH(u, vf), [x, z] = at(u, vf - 0.05);
        const du = 0.5, [xa, za] = at(u - du, lerpT(VF, u - du)), [xb, zb] = at(u + du, lerpT(VF, u + du)), yaw = Math.atan2(-(zb - za), xb - xa);
        p.box(0.05, 1.0, 0.05, COL.rail, x, y + 0.95, z, yaw);
        if (i % 2 === 0 && u > 7 && u < L - 7) { const [xt, zt] = at(u, vf + 1.15); p.box(0.3, 0.9, 0.6, COL.teeth, xt, y - 2.3, zt, yaw); }
      }
      // the back edge: a narrower band
      const back = [];
      for (let i = 0; i < 40; i++) {
        const ua = (L * i) / 40, ub = (L * (i + 1)) / 40, va = lerpT(VB, ua), vb = lerpT(VB, ub), ya = shellH(ua, va), yb = shellH(ub, vb);
        const [xa, za] = at(ua, va + 0.05), [xb, zb] = at(ub, vb + 0.05);
        back.push([[xa, ya + 0.25, za], [xb, yb + 0.25, zb], [xb, yb - 0.85, zb], [xa, ya - 0.85, za]]);
      }
      quads(p, back, COL.rim);
      // the feet: white blocks under the two tips, wider at the ground
      for (const [u, s] of [[0.4, 1], [L - 0.4, -1]]) {
        const c = at(u, -0.4), g = h(...c) - 0.2, y = G0 + H_FOOT + 0.5;
        const corner = (du, dv, y) => { const [x, z] = at(u + du * s, -0.4 + dv); return [x, y, z]; };
        quads(p, block([corner(-1.6, -2.2, g), corner(2.2, -2.2, g), corner(2.2, 2.0, g), corner(-1.6, 2.0, g)],
          [corner(-0.6, -1.0, y), corner(1.2, -1.0, y), corner(1.2, 1.0, y), corner(-0.6, 1.0, y)]), COL.rim);
        solids.push({ x: c[0], z: c[1], yaw: YAW, hx: 1.9, hz: 2.1 });
      }
    }
    yield;
    // ---- the back wall under the shell's back edge: white, glazed, mullions in front
    {
      const n = 34, u0 = 2.5, u1 = L - 2.5, CEN = at(47, 2);
      for (let i = 0; i < n; i++) {
        const ua = u0 + ((u1 - u0) * i) / n, ub = u0 + ((u1 - u0) * (i + 1)) / n, um = (ua + ub) / 2;
        const va = wallV(ua), vb = wallV(ub), vm = (va + vb) / 2;
        const [xa, za] = at(ua, va), [xb, zb] = at(ub, vb), [x, z] = at(um, vm);
        const len = Math.hypot(xb - xa, zb - za) + 0.08, yaw = Math.atan2(-(zb - za), xb - xa);
        const g = Math.min(h(xa, za), h(xb, zb)) - 0.4, top = shellH(um, vm) - THICK + 0.05;
        p.box(len, top - g, 0.5, COL.wall, x, (top + g) / 2, z, yaw);
        const out = [Math.sin(yaw) * 0.32, Math.cos(yaw) * 0.32];               // (local +z: to the back)
        const sgn = (out[0] * (x - CEN[0]) + out[1] * (z - CEN[1])) > 0 ? 1 : -1;   // (whichever side faces away from the stage)
        const gl = g + 4.4, gt = top - 1.2;
        if (gt > gl + 1) {
          p.box(len, gt - gl, 0.1, COL.glass, x + out[0] * sgn, (gl + gt) / 2, z + out[1] * sgn, yaw);
          p.box(0.28, gt - gl + 0.4, 0.3, COL.rim, x + out[0] * sgn * 1.2, (gl + gt) / 2, z + out[1] * sgn * 1.2, yaw);
        }
        solids.push({ x, z, yaw, hx: len / 2, hz: 0.4, tall: top - h(x, z) });
        if (jobs.late()) yield;
      }
    }
    yield;
    // ---- the tiers: rows along the tiers' front, from wing to wing, clipped by the back wall and kept under the shell
    const gF = []; // the ground at the tiers' front, every metre along the mouth from u = -12
    for (let u = -12; u <= 103; u++) gF.push(h(...at(u, lerpT(VT, u))));
    const gAt = (u) => { const f = Math.min(114.999, Math.max(0, u + 12)), i = Math.floor(f); return gF[i] + (gF[i + 1] - gF[i]) * (f - i); };
    const rowY = (k, u, v) => { const g = gAt(u); return g + Math.max(0, Math.min((k + 1) * RISE, capOf(u, v, g))); };
    const vOf = (k, u) => lerpT(VT, u) + k * TREAD;
    const valid = (k, u) => { const v = vOf(k, u); return inWings(u, v, WALL_M) && inWings(u, v + TREAD, WALL_M - 0.4) && v + 0.3 <= backOf(u); };
    {
      const treads = [], risers = [], ends = [];
      for (let k = 0; k < 40; k++) {
        let ua = null, ub = null;
        for (let u = -12; u <= 102; u += 0.25) if (valid(k, u)) { if (ua === null) ua = u; ub = u; }
        if (ua === null) break;
        const n = Math.max(1, Math.ceil((ub - ua) / 2.4)), P = [];
        for (let i = 0; i <= n; i++) {
          const u = ua + ((ub - ua) * i) / n, v0 = vOf(k, u), v1 = Math.min(v0 + TREAD, backOf(u)), g = gAt(u);
          const y = rowY(k, u, v0 + 0.6), y0 = k ? rowY(k - 1, u, v0 - 0.6) : g - 0.15;
          P.push({ f: at(u, v0), b: at(u, v1), y, y0, g });
        }
        for (let i = 0; i < n; i++) {
          const a = P[i], b = P[i + 1];
          treads.push([[a.f[0], a.y, a.f[1]], [b.f[0], b.y, b.f[1]], [b.b[0], b.y, b.b[1]], [a.b[0], a.y, a.b[1]]]);
          risers.push([[a.f[0], a.y0, a.f[1]], [b.f[0], b.y0, b.f[1]], [b.f[0], b.y, b.f[1]], [a.f[0], a.y, a.f[1]]]);
        }
        for (const e of [P[0], P[n]]) ends.push([[e.f[0], e.g - 0.15, e.f[1]], [e.b[0], e.g - 0.15, e.b[1]], [e.b[0], e.y, e.b[1]], [e.f[0], e.y, e.f[1]]]);
        if (jobs.late()) yield;
      }
      quads(p, treads, COL.tread); quads(p, risers, COL.riser); quads(p, ends, COL.riser);
    }
    yield;
    // the four stair heads on the tiers (white side walls, the dark well between, a white frame with its blue number)
    {
      const ramp = (u, v) => gAt(u) + Math.max(0, Math.min((RISE * (v - lerpT(VT, u) + TREAD)) / TREAD, 40));
      for (const u of [25, 41.5, 58, 75.5]) {
        const v0 = vOf(6, u) - 0.1, v1 = vOf(10, u) + 0.2;
        const c = (du, v, dy) => { const [x, z] = at(u + du, v); return [x, ramp(u, v) + dy, z]; };
        quads(p, [[c(-1.15, v0, 0.04), c(1.15, v0, 0.04), c(1.15, v1, 0.04), c(-1.15, v1, 0.04)]], COL.dark);
        for (const s of [-1, 1]) {
          const a = 1.15 * s, b = 1.4 * s;
          quads(p, block([c(a, v0, -0.6), c(b, v0, -0.6), c(b, v1, -0.6), c(a, v1, -0.6)], [c(a, v0, 0.75), c(b, v0, 0.75), c(b, v1, 0.75), c(a, v1, 0.75)]), COL.white);
          quads(p, [[c(a * 1.1, v0, 1.15), c(a * 1.1, v1, 1.15), c(a * 1.1, v1, 1.1), c(a * 1.1, v0, 1.1)]], COL.rail);
        }
        const [x, z] = at(u, v1 + 0.15), y = ramp(u, v1);
        p.box(3.0, 1.6, 0.35, COL.white, x, y + 0.8, z, YAW);
        p.box(0.6, 0.45, 0.06, COL.sign, ...((q) => [q[0], y + 1.25, q[1]])(at(u, v1 - 0.05)), YAW);
      }
    }
    // the conductor's box in the middle at the top of the tiers, its windows to the field
    {
      const u = 47, v = backOf(u) - 1.6, [x, z] = at(u, v), y = rowY(Math.floor((backOf(u) - 0.3 - lerpT(VT, u)) / TREAD), u, v);
      p.box(7.5, 3.0, 3.2, COL.white, x, y + 1.5, z, YAW);
      const [xf, zf] = at(u, v - 1.62);
      p.box(6.6, 1.1, 0.06, COL.dark, xf, y + 1.9, zf, YAW);
      p.box(7.9, 0.25, 3.6, COL.white, x, y + 3.1, z, YAW);
      solids.push({ x, z, yaw: YAW, hx: 3.75, hz: 1.6, tall: 3.2 });
    }
    yield;
    // ---- the wings: the white beam from the arch's foot to the tower, the stone wall under it, the passage at the tower
    for (const [W, pass] of [[WN, 10], [WS, 6.5]]) {
      const A = at(...W[0]), B = at(...W[1]), dx = B[0] - A[0], dz = B[1] - A[1], len = Math.hypot(dx, dz), ex = dx / len, ez = dz / len;
      const yaw = Math.atan2(-dz, dx), nx = -ez, nz = ex;
      const yb = Math.max(h(...A), h(...B)) + 7.9;                                    // (the beam is level)
      const end = len + 0.4, mid = [A[0] + ex * end / 2, A[1] + ez * end / 2];
      p.box(end, 1.8, 1.4, COL.beam, mid[0], yb + 0.9, mid[1], yaw);
      p.box(end, 0.12, 1.5, 0xd6d6d2, mid[0], yb + 1.86, mid[1], yaw);
      for (let s = 3; s < len; s += 4.5) p.box(0.3, 0.22, 0.3, COL.dark, A[0] + ex * s, yb + 2.0, A[1] + ez * s, yaw);    // (its lamps)
      // the wall: stone on both faces and its end, from 3.5 m out of the foot to the passage
      const s0 = 3.5, s1 = len - pass, at2 = (s, o) => [A[0] + ex * s + nx * o, A[1] + ez * s + nz * o];
      const n = Math.ceil((s1 - s0) / 6);
      for (let i = 0; i < n; i++) {
        const sa = s0 + ((s1 - s0) * i) / n, sb = s0 + ((s1 - s0) * (i + 1)) / n, g = Math.min(h(...at2(sa, 0)), h(...at2(sb, 0))) - 0.3;
        for (const o of [-WALL_M, WALL_M]) stone.wall(at2(sa, o), at2(sb, o), g, yb + 0.02, 4, sa);
      }
      { const g = h(...at2(s1, 0)) - 0.3; stone.wall(at2(s1, -WALL_M), at2(s1, WALL_M), g, yb + 0.02, 4, 0); stone.wall(at2(s0, -WALL_M), at2(s0, WALL_M), g, yb + 0.02, 4, 0); }
      for (let s = s0; s < s1 - 0.5; s += 6) { const e = Math.min(s1, s + 6), c = at2((s + e) / 2, 0); solids.push({ x: c[0], z: c[1], yaw, hx: (e - s) / 2, hz: WALL_M + 0.05 }); }
    }
    yield;
    // ---- the fire tower
    {
      const { x, z, w, d } = FIRE, g = h(x, z), H = FIRE.h, W2 = w / 2, D2 = d / 2;
      const c4 = [[x - W2, z + D2], [x + W2, z + D2], [x + W2, z - D2], [x - W2, z - D2]];
      for (let i = 0; i < 4; i++) stone.wall(c4[i], c4[(i + 1) % 4], g - 0.3, g + H, 4, i * 3);
      p.box(w + 0.5, 0.7, d + 0.5, COL.white, x, g + 0.3, z);
      // the column of small windows near the south face's west edge, white sills under them
      for (let i = 0; i < 11; i++) {
        const y = g + 4.2 + i * 2.55;
        p.box(0.9, 1.3, 0.06, COL.dark, x - W2 + 0.85, y, z + D2 + 0.03);
        p.box(1.3, 0.28, 0.75, COL.white, x - W2 + 0.85, y - 0.8, z + D2 + 0.3);
      }
      p.box(1.2, 2.3, 0.06, COL.dark, x + 0.6, g + 1.15, z + D2 + 0.03);                  // (the door)
      // the glazed top of the shaft on its south and west faces, white mullions
      p.box(w - 0.6, 4.2, 0.06, COL.gl, x, g + H - 3.0, z + D2 + 0.04);
      p.box(0.06, 4.2, d - 0.6, COL.gl, x - W2 - 0.04, g + H - 3.0, z);
      for (let i = 0; i <= 3; i++) p.box(0.12, 4.2, 0.12, COL.white, x - W2 + 0.3 + (i * (w - 0.6)) / 3, g + H - 3.0, z + D2 + 0.06);
      // the cap, its rail, the lantern and the bowl
      p.box(w + 1.2, 0.7, d + 1.2, COL.white, x, g + H + 0.35, z);
      for (const [lx, lz, sx, sz] of [[0, D2 + 0.55, w + 1.1, 0.06], [0, -D2 - 0.55, w + 1.1, 0.06], [W2 + 0.55, 0, 0.06, d + 1.1], [-W2 - 0.55, 0, 0.06, d + 1.1]]) {
        p.box(sx, 0.06, sz, COL.rail, x + lx, g + H + 1.75, z + lz);
        for (const t of [-0.5, 0, 0.5]) p.box(0.05, 1.05, 0.05, COL.rail, x + lx + (sz > sx ? 0 : t * sx), g + H + 1.2, z + lz + (sz > sx ? t * sz : 0));
      }
      p.box(2.8, 2.3, 2.3, COL.gl, x, g + H + 1.85, z);
      for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) p.box(0.16, 2.3, 0.16, COL.white, x + a * 1.4, g + H + 1.85, z + b * 1.15);
      p.box(3.3, 0.3, 2.8, COL.white, x, g + H + 3.15, z);
      p.add(new THREE.CylinderGeometry(0.25, 0.35, 1.2, 8), COL.white, x, g + H + 3.9, z);
      p.add(new THREE.CylinderGeometry(1.25, 0.55, 1.0, 14), COL.dark, x, g + H + 4.9, z);
      // the white landing west of it, under the beam's end
      p.box(8, 0.6, 5, COL.white, x - W2 - 4.2, g + 0.25, z + 0.4);
      solids.push({ x, z, yaw: 0, hx: W2 + 0.25, hz: D2 + 0.25 });
    }
    yield;
    // ---- the control tower: frame s along its long side (from the stage's end), w across (from the glazed front)
    {
      const [ax, az] = CTRL.a, bx = -az, bz = ax, yaw = Math.atan2(-az, ax), c = CTRL.c;
      const F = (s, w) => [c[0] + ax * s + bx * w, c[1] + az * s + bz * w];
      const g = h(...c), L2 = CTRL.len / 2, D2 = CTRL.dep / 2;
      const bx_ = (ls, hh, lw, col, s, w, y) => { const [x, z] = F(s, w); p.box(ls, hh, lw, col, x, y, z, yaw); };
      bx_(CTRL.len, 3.5, CTRL.dep, COL.base, 0, 0, g + 1.6);                            // the dark stone ground floor
      bx_(CTRL.len - 0.2, 9.3, CTRL.dep - 0.2, COL.white, 0, 0, g + 3.3 + 4.65);
      for (let f = 0; f < 3; f++) {
        const y0 = g + 3.3 + 3.1 * f;
        bx_(CTRL.len + 0.5, 0.3, CTRL.dep + 0.5, COL.white, 0, 0, y0 + 0.15);              // the floor's slab, round it
        bx_(1.6, 0.28, CTRL.dep, COL.white, L2 + 0.8, 0, y0 + 0.14);                       // (reaching out at the far end)
        bx_(0.05, 1.0, CTRL.dep, COL.rail, L2 + 1.55, 0, y0 + 0.8);
        bx_(CTRL.len - 0.5, 0.75, 0.1, COL.span, 0, -D2 - 0.02, y0 + 0.3 + 0.375);         // the glazed front: light spandrel, dark glass
        bx_(CTRL.len - 0.5, 1.95, 0.1, COL.gl, 0, -D2 - 0.02, y0 + 1.05 + 0.975);
        for (let i = 0; i <= 5; i++) bx_(0.14, 2.75, 0.2, COL.white, -L2 + 0.25 + (i * (CTRL.len - 0.5)) / 5, -D2 - 0.05, y0 + 0.3 + 1.375);
        bx_(CTRL.len - 0.5, 1.3, 0.1, COL.gl, 0, D2 + 0.02, y0 + 1.8);                    // the back's band of windows
        bx_(0.1, 1.95, CTRL.dep - 0.6, COL.gl, L2 + 0.02, 0, y0 + 2.0);                   // the far end's
      }
      bx_(CTRL.len + 0.6, 0.4, CTRL.dep + 0.6, COL.white, 0, 0, g + 12.8);               // the roof, its rail
      for (const [s, w, ls, lw] of [[0, -D2 - 0.25, CTRL.len + 0.5, 0.05], [0, D2 + 0.25, CTRL.len + 0.5, 0.05], [L2 + 0.25, 0, 0.05, CTRL.dep + 0.5], [-L2 - 0.25, 0, 0.05, CTRL.dep + 0.5]]) bx_(ls, 0.05, lw, COL.rail, s, w, g + 14.0);
      bx_(8.6, 2.5, 4.2, COL.white, -0.4, 0.4, g + 14.25);                               // the top storey
      bx_(8.0, 1.0, 0.08, COL.gl, -0.4, 0.4 - 2.12, g + 14.6);
      bx_(9.2, 0.3, 4.8, COL.white, -0.4, 0.4, g + 15.65);
      for (const [s, w, ls, lw] of [[-0.4, -2.0, 9.0, 0.05], [-0.4, 2.8, 9.0, 0.05], [4.1, 0.4, 0.05, 4.6], [-4.9, 0.4, 0.05, 4.6]]) bx_(ls, 0.05, lw, COL.rail, s, w, g + 16.75);
      for (const [s, w, hh] of [[-3.8, 1.8, 3.2], [-2.2, 2.4, 2.2], [2.6, 2.2, 2.8], [3.4, 1.2, 1.6], [0.6, 2.5, 3.6]]) bx_(0.08, hh, 0.08, COL.dark, s, w, g + 15.8 + hh / 2);   // antennas
      bx_(1.0, 0.8, 0.8, 0xc9cbcd, 1.6, 1.6, g + 16.2);
      // three flags over the front, flying towards the stage
      for (const s of [-3.4, 0, 3.4]) {
        const [x, z] = F(s, -1.5);
        p.add(new THREE.CylinderGeometry(0.04, 0.07, 7.6, 6), 0xd9d9d6, x, g + 15.8 + 3.8, z);
        const [fx, fz] = F(s - 1.12, -1.5), top = g + 15.8 + 7.4;
        p.box(2.2, 0.46, 0.03, 0x0072ce, fx, top - 0.23, fz, yaw);
        p.box(2.2, 0.46, 0.03, 0x15171a, fx, top - 0.69, fz, yaw);
        p.box(2.2, 0.46, 0.03, 0xf4f4f2, fx, top - 1.15, fz, yaw);
      }
      const [dx, dz] = F(-L2 - 0.03, 0);
      p.box(0.06, 2.3, 1.2, COL.dark, dx, g + 1.15, dz, yaw);                           // (a door at the stage's end)
      solids.push({ x: c[0], z: c[1], yaw, hx: L2, hz: D2 });
    }
    yield;
    // ---- the arena: the posts in front of the tiers, low rails between them
    for (let u = 4, prev = null; u <= L - 3; u += 6.6) {
      const v = lerpT(VT, u) - 3.5, [x, z] = at(u, v), g = h(x, z);
      p.box(0.08, 2.4, 0.08, 0x55585d, x, g + 1.2, z);
      p.box(0.3, 0.16, 0.3, 0x3d4045, x, g + 2.45, z);
      if (prev) { const dx = x - prev[0], dz = z - prev[1]; p.box(Math.hypot(dx, dz), 0.05, 0.05, 0x8c9094, (x + prev[0]) / 2, (g + prev[2]) / 2 + 1.0, (z + prev[1]) / 2, Math.atan2(-dz, dx)); }
      prev = [x, z, g];
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    yield;
    group.add(arenaLines(h));
    yield 'frame';
    // the pictures: the shell's boards and the walls' stone
    const woodTex = texOf(paintWood(k)), stoneTex = texOf(paintStone(k));
    const wm = wood.mesh(new THREE.MeshLambertMaterial({ map: woodTex, side: THREE.DoubleSide }));
    if (wm) { wm.castShadow = shadows; group.add(wm); }
    jobs.upload(woodTex);
    yield 'frame';
    const sm = stone.mesh(new THREE.MeshLambertMaterial({ map: stoneTex, side: THREE.DoubleSide }));
    if (sm) { sm.castShadow = shadows; group.add(sm); }
    jobs.upload(stoneTex);
    yield;
    for (let i = 0; i < solids.length; i += 40) { world.addSolids(solids.slice(i, i + 40)); yield; }
  }

  let built = false;
  const MID = at(47, -4), CORNERS = [O, at(L, 0), [FIRE.x, FIRE.z], CTRL.c];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID) || CORNERS.some((c) => !world.ready(...c))) return;
      built = true;
      jobs.add(build, 'lauluvaljak');
    },
  };
}
