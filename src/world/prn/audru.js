// The Audru circuit's surface and furniture (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it", then with
// his onboard video, nine photos from the track's edge and sixteen of the Land Board's 2024 oblique photos: "make all
// the track edges smooth ... check all the angles from the sky to color the track accordingly, where it is darker,
// where there are patches ... do not use the porsche logo anywhere", and "rework fully the realism, no often repeating
// patterns on the ground on tarmac, grass etc ... make it complex and real looking, with still keeping some of the
// vaporwave aesthetic").
// Nothing on the ground repeats, because the ground is the air photo itself:
//  - the tarmac is the photo's own tarmac, unwrapped along the lap into eight grey pictures (tools/race/audru-dress.py:
//    public/data/prn/audru/tarmac-N.jpg, 0.2 m a pixel) and laid on the lap's smooth edges: the darker new patches, the
//    rubbered line, the tyre marks, the grid's boxes are the real ones. A fine grain is multiplied over it from one
//    small sheet of noise read at three sizes and turns that never line up, so no tile shows;
//  - the grass is the map's photo (its straw of an early spring flight turned green by tools/bake/green_grass.py, the
//    mowing lines, dry and wet places and sand as they are), with fine blades multiplied over it beside the track;
//  - white edge lines, left out at link roads' mouths; the kerbs where the photo has them, each with its own stripes
//    as the photo shows them (worn, uneven), ribbed; thin tar lines over cracks (their places made up);
//  - what stands (tools/race/audru-walls.py: the photo's thin black lines that the 2024 lidar finds standing): the pit
//    wall with its catch fence, stacks of black tyres, long barriers of black conveyor belt on posts, the steel rail
//    by the start with its red and white end; the white truss of the start gantry 10 m past the line (plain: no name
//    on it), the row of flags before the line (plain), orange cones across the link roads' mouths.
// Built once through the work queue when the car is at the circuit and the tarmac's pictures have arrived; what stops
// a car is known from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { DATA } from '../../city.js';
import { tyrePile, instanced } from '../tln/culture.js';
import LAP from '../../race/audru.json';
import DRESS from './audru-dress.json';

const CENTRE = [20, 220], NEAR = 900;
// (the kerbs as Martin's photos show them: low ribbed slabs, a worn blue and an off white, a soft take on both)
const BLUE = 0x5672b4, WHITE = 0xe6e3dc, LINE = 0xe9e6df;
const TAR = 0x4b4c53;                    // the black tar lines poured over the tarmac's cracks and seams
const TARMAC = 0xf2f4ff;                 // over the photo's grey: a touch of the evening's blue
const CONCRETE = 0xa7a49d, CONCRETE_TOP = 0xb6b3ac, WALL_WHITE = 0xe7e4dd, TYRE = [0x2b2a31, 0x34333b, 0x24232a];
const BELT = 0x2c2b31, BELT_TOP = 0x3b3a41;
const STEEL = 0xb9bec6, POST = 0x8d929b, CONE = 0xf0925a, FLAG = 0xf1eee8, GANTRY = 0xeceae6, RED = 0xd9706c;
const PIT_T = 0.3, TYRE_D = 0.62, BELT_T = 0.24, RAIL_H = 0.8;      // m: the pit wall's thickness, a tyre across, a belt barrier's
const GANTRY_AT = 5;                     // lap points past the line (10 m), as the photo has it

const P = LAP.pts, HW = LAP.hw, N = P.length;
// each lap point's way across: NX, NZ to one side ("L", the python scripts' +1), the other its opposite
const NX = new Float32Array(N), NZ = new Float32Array(N);
for (let i = 0; i < N; i++) { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l; }
const wrap = (i) => ((i % N) + N) % N;
const at = (i, off) => { const k = wrap(i); return [P[k][0] + NX[k] * off, P[k][1] + NZ[k] * off]; };
// (between two lap points: f lap points on from point i, off m to the side of the half width there)
const atF = (i, f, out, s) => { const a = wrap(i), b = wrap(i + 1), h = HW[a] + (HW[b] - HW[a]) * f + out; return [P[a][0] + (P[b][0] - P[a][0]) * f + (NX[a] + (NX[b] - NX[a]) * f) * s * h, P[a][1] + (P[b][1] - P[a][1]) * f + (NZ[a] + (NZ[b] - NZ[a]) * f) * s * h]; };
// which side the pits are on at the line, and how far the pit wall is from the lap there
const PIT = (() => {
  let best = 1e9, s = -1;
  const g = P[GANTRY_AT];
  for (const w of DRESS.walls || []) if (w.k === 'p') for (const q of w.pts) { const d = Math.hypot(q[0] - g[0], q[1] - g[1]); if (d < best) { best = d; s = (q[0] - g[0]) * NX[GANTRY_AT] + (q[1] - g[1]) * NZ[GANTRY_AT] > 0 ? 1 : -1; } }
  return { side: s, off: best < 40 ? best : HW[GANTRY_AT] + 3 };
})();
const PIT_SIDE = PIT.side, FAR = -PIT_SIDE;
// the gantry's two feet: on the grass across from the pits, and behind the pit wall
const FEET = [at(GANTRY_AT, FAR * (HW[GANTRY_AT] + 1.7)), at(GANTRY_AT, PIT_SIDE * (PIT.off + 2.6))];

export function createAudru(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false;
  // what stops a car, known at once: a box a wall's stretch between two of its points
  {
    const solids = [];
    const T = { p: PIT_T, t: TYRE_D, b: BELT_T, r: 0.24 };
    for (const w of DRESS.walls || []) {
      for (let j = 0; j + 1 < w.pts.length; j++) {
        const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
        if (len > 6 || len < 0.01) continue;
        solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: len / 2 + 0.05, hz: T[w.k] / 2 });
      }
    }
    for (const [x, z] of FEET) solids.push({ x, z, yaw: 0, hx: 0.35, hz: 0.35 });
    world.addSolids(solids);
  }

  function* build(pics) {
    const h = (x, z) => world.heightAt(x, z);
    const mesh = (pos, col, idx, mat, uv = null) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      if (col) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, mat);
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m);
      return m;
    };
    const flat = (order) => new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -order, polygonOffsetUnits: -order });
    const quad = (pos, col, idx, pts, c) => { const o = pos.length / 3; for (const q of pts) { pos.push(q[0], q[1], q[2]); if (col) col.push(c.r, c.g, c.b); } idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); };

    // ---- the tarmac: the photo's own, a picture for each eighth of the lap, five points across at every lap point
    {
      const S = DRESS.strips, C = 5, rows = S.per * S.px + 1;
      for (let k = 0; k < S.n; k++) {
        const pos = [], uv = [], idx = [], a = k * S.per;
        for (let j = 0; j <= S.per; j++) {
          const i = wrap(a + j);
          for (let c = 0; c < C; c++) {
            const d = (-1 + 2 * c / (C - 1)) * HW[i], [x, z] = at(i, d);
            pos.push(x, h(x, z) + 0.02, z);
            uv.push((d + S.half) / (2 * S.half), (j * S.px + 0.5) / rows);
          }
          if (j) for (let c = 0; c + 1 < C; c++) { const p0 = (j - 1) * C + c, p1 = j * C + c; idx.push(p0, p0 + 1, p1, p1, p0 + 1, p1 + 1); }
        }
        const mat = new THREE.MeshLambertMaterial({ color: pics[k] ? TARMAC : 0x666a74, map: pics[k] || null, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
        grained(mat);
        mesh(pos, null, idx, mat, uv);
        yield;
      }
    }
    // ---- the grass's blades beside the track, multiplied over the photo as far as its grass goes (fading out to its far side)
    {
      const pos = [], fade = [], idx = [];
      const kerbW = { 1: new Float32Array(N), '-1': new Float32Array(N) };
      for (const k of DRESS.kerbs) for (let j = 0; j <= k.n; j++) kerbW[k.s][(k.a + j) % N] = k.w;
      for (const s of [1, -1]) {
        const V = s === 1 ? DRESS.vergeL : DRESS.vergeR;
        let open = false, o = 0;
        for (let i = 0; i <= N; i++) {
          const k = i % N, v = V[k];
          if (!(v > 0)) { open = false; continue; }
          const d0 = HW[k] + (kerbW[s][k] ? kerbW[s][k] - 0.05 : -0.02), d1 = HW[k] + v, mid = d0 + (d1 - d0) * 0.6;
          const n0 = pos.length / 3;
          for (const [d, f] of [[d0, 1], [mid, 1], [d1, 0]]) { const [x, z] = at(k, s * d); pos.push(x, h(x, z) + 0.03, z); fade.push(f); }
          if (open) idx.push(o, o + 1, n0, n0, o + 1, n0 + 1, o + 1, o + 2, n0 + 1, n0 + 1, o + 2, n0 + 2);
          open = true; o = n0;
          if ((i & 63) === 63 && jobs.late()) yield;
        }
      }
      if (idx.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setAttribute('aFade', new THREE.Float32BufferAttribute(fade, 1));
        g.setIndex(idx);
        const m = new THREE.Mesh(g, bladesMaterial());
        m.matrixAutoUpdate = false; m.renderOrder = 1;
        group.add(m);
      }
    }
    yield;
    // ---- the white edge lines (15 cm, just inside each edge, none across a link road's mouth)
    {
      const pos = [], col = [], idx = [];
      const cl = new THREE.Color(LINE);
      const y = (q) => [q[0], h(q[0], q[1]) + 0.03, q[1]];
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          const j = (i + 1) % N;
          if (O[i] || O[j]) continue;
          quad(pos, col, idx, [y(at(i, s * (HW[i] - 0.19))), y(at(i, s * (HW[i] - 0.04))), y(at(j, s * (HW[j] - 0.19))), y(at(j, s * (HW[j] - 0.04)))], cl);
        }
        if (jobs.late()) yield;
      }
      mesh(pos, col, idx, flat(4));
    }
    // ---- the kerbs: each with the stripes the photo shows on it (a white or a blue piece every 0.6 m), ribbed
    {
      const pos = [], col = [], idx = [], uv = [];
      const cb = new THREE.Color(BLUE), cw = new THREE.Color(WHITE), E = 0.3;      // (a piece is 0.3 of a lap point)
      const yk = (q) => [q[0], h(q[0], q[1]) + 0.045, q[1]];
      let seed = 31;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (const k of DRESS.kerbs) {
        for (let e = 0; e < k.p.length; e++) {
          const f0 = e * E, f1 = Math.min(k.n, f0 + E);
          if (f1 <= f0) break;
          const i0 = k.a + Math.floor(f0), i1 = k.a + Math.floor(f1 - 1e-6);
          // (every piece a shade of its own: paint worn by tyres and weather)
          const c = (k.p[e] === '1' ? cw : cb).clone().multiplyScalar(0.86 + rnd() * 0.2);
          quad(pos, col, idx, [yk(atF(i0, f0 - Math.floor(f0), -0.02, k.s)), yk(atF(i0, f0 - Math.floor(f0), k.w, k.s)), yk(atF(i1, f1 - (i1 - k.a), -0.02, k.s)), yk(atF(i1, f1 - (i1 - k.a), k.w, k.s))], c);
          uv.push(0, f0 * 4, 1, f0 * 4, 0, f1 * 4, 1, f1 * 4);            // (a rib every 50 cm along the kerb)
        }
      }
      const km = flat(4);
      km.map = ribTex();
      if (idx.length) mesh(pos, col, idx, km, uv);
    }
    yield;
    // ---- the tar lines: thin wandering ones along the track where cracks were sealed, short ones across at seams
    // (their places are made up, the same every time; the photo from the air is too coarse to show each)
    {
      const pos = [], col = [], idx = [], c = new THREE.Color(TAR);
      let seed = 71;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      const y = (q) => [q[0], h(q[0], q[1]) + 0.026, q[1]];
      for (let n = 0; n < 120; n++) {
        const i0 = (rnd() * N) | 0, len = 3 + ((rnd() * 14) | 0), w = 0.012 + rnd() * 0.014;
        let f = (rnd() * 2 - 1) * 0.85, drift = (rnd() - 0.5) * 0.05;
        for (let j = 0; j < len; j++) {
          const a = (i0 + j) % N, b = (a + 1) % N, f2 = Math.max(-0.92, Math.min(0.92, f + drift + (rnd() - 0.5) * 0.09));
          quad(pos, col, idx, [y(at(a, f * HW[a] - w)), y(at(a, f * HW[a] + w)), y(at(b, f2 * HW[b] - w)), y(at(b, f2 * HW[b] + w))], c);
          f = f2;
        }
        if ((n & 31) === 31 && jobs.late()) yield;
      }
      for (let n = 0; n < 50; n++) {
        const i = (rnd() * N) | 0, f0 = rnd() * 1.4 - 0.95, f1 = Math.min(0.95, f0 + 0.3 + rnd() * 1.2), t0 = rnd() * 0.9, t1 = t0 + 0.02;
        const p = (k, f, t) => { const A = at(k, f * HW[k]), B = at((k + 1) % N, f * HW[(k + 1) % N]); return y([A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t]); };
        quad(pos, col, idx, [p(i, f0, t0), p(i, f0, t1), p(i, f1, t0 + (rnd() - 0.5) * 0.06), p(i, f1, t1 + (rnd() - 0.5) * 0.06)], c);
      }
      const m = mesh(pos, col, idx, flat(3));
      m.userData.within = 260;
    }
    yield;
    // ---- upright things in one mesh of plain colours: the pit wall, the belt barriers, the steel rail, the gantry, the flag poles
    {
      const pos = [], col = [], idx = [];
      const box = (x, y0, z, hx, hy, hz, yaw, c) => {      // a box from y0 up by hy, hx along its yaw, hz across
        const cs = Math.cos(yaw), sn = Math.sin(yaw), o = pos.length / 3;
        for (const [a, b, e] of [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]) { pos.push(x + a * hx * cs + e * hz * sn, y0 + b * hy, z - a * hx * sn + e * hz * cs); col.push(c.r, c.g, c.b); }
        for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
      };
      // a bar of square section t from one point in space to another (the gantry's lattice)
      const bar = (a, b, t, c) => {
        const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), u = new THREE.Vector3(0, 1, 0);
        if (Math.abs(d.clone().normalize().y) > 0.9) u.set(1, 0, 0);
        const s1 = new THREE.Vector3().crossVectors(d, u).normalize().multiplyScalar(t / 2), s2 = new THREE.Vector3().crossVectors(d, s1).normalize().multiplyScalar(t / 2), o = pos.length / 3;
        for (const e of [a, b]) for (const [p1, p2] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(e[0] + s1.x * p1 + s2.x * p2, e[1] + s1.y * p1 + s2.y * p2, e[2] + s1.z * p1 + s2.z * p2); col.push(c.r, c.g, c.b); }
        for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
      };
      const side = new THREE.Color(CONCRETE), white = new THREE.Color(WALL_WHITE), topc = new THREE.Color(CONCRETE_TOP), steel = new THREE.Color(STEEL), post = new THREE.Color(POST), gan = new THREE.Color(GANTRY);
      const belt = new THREE.Color(BELT), beltTop = new THREE.Color(BELT_TOP), red = new THREE.Color(RED);
      for (const w of DRESS.walls || []) {
        if (w.k === 't') continue;
        const T = w.k === 'p' ? PIT_T : BELT_T;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) continue;
          const ya = h(a[0], a[1]), yb = h(b[0], b[1]);
          if (w.k === 'r') {
            // the steel rail: three rails on posts; its last 2 m at the gantry's end red and white
            const last = j >= w.pts.length - 2 || j === 0;
            [[0.12, 0.3], [0.36, 0.54], [0.6, RAIL_H]].forEach(([y0, y1], n) => quad(pos, col, idx, [[a[0], ya + y0, a[1]], [b[0], yb + y0, b[1]], [a[0], ya + y1, a[1]], [b[0], yb + y1, b[1]]], last ? (n % 2 ? white : red) : steel));
            box(a[0], ya, a[1], 0.05, RAIL_H + 0.04, 0.05, 0, post);
            continue;
          }
          const nx = -dz / len * T / 2, nz = dx / len * T / 2;
          const al = [a[0] + nx, ya - 0.1, a[1] + nz], ar = [a[0] - nx, ya - 0.1, a[1] - nz], bl = [b[0] + nx, yb - 0.1, b[1] + nz], br = [b[0] - nx, yb - 0.1, b[1] - nz];
          const up = (q, yy) => [q[0], yy + w.h, q[2]];
          if (w.k === 'b') {
            // a belt barrier: black conveyor belt a metre high, a post behind it every other stretch
            quad(pos, col, idx, [al, bl, up(al, ya), up(bl, yb)], belt); quad(pos, col, idx, [br, ar, up(br, yb), up(ar, ya)], belt);
            quad(pos, col, idx, [up(al, ya), up(bl, yb), up(ar, ya), up(br, yb)], beltTop);
            if (j % 2 === 0) box(a[0], ya, a[1], 0.06, w.h + 0.08, 0.06, 0, post);
            continue;
          }
          // (the pit wall: which face looks at the track is painted white, raw concrete toward the pits)
          let bd = 1e9, tx = 0, tz = 0;
          for (let q = 0; q < N; q += 2) { const d = (P[q][0] - a[0]) ** 2 + (P[q][1] - a[1]) ** 2; if (d < bd) { bd = d; tx = P[q][0] - a[0]; tz = P[q][1] - a[1]; } }
          const tl = Math.hypot(tx, tz) || 1, lt = tx * nx + tz * nz > 0;
          quad(pos, col, idx, [al, bl, up(al, ya), up(bl, yb)], lt ? white : side); quad(pos, col, idx, [br, ar, up(br, yb), up(ar, ya)], lt ? side : white);
          quad(pos, col, idx, [up(al, ya), up(bl, yb), up(ar, ya), up(br, yb)], topc);
          // (the catch fence's posts, one every other stretch: up 2.6 m over the wall, the top leaning to the track)
          if (j % 2 === 0) {
            box(a[0], ya + w.h, a[1], 0.05, 2.6, 0.05, 0, post);
            box(a[0] + tx / tl * 0.28, ya + w.h + 2.6, a[1] + tz / tl * 0.28, 0.3, 0.07, 0.04, Math.atan2(-tz, tx), post);
          }
        }
        if (jobs.late()) yield;
      }
      // the start gantry: a white lattice beam on two lattice legs, from the grass across from the pits over the track
      // and the pit wall; a dark box of start lights under it over the track's middle (no name on it)
      {
        const [L, R] = FEET, y0 = Math.min(h(L[0], L[1]), h(R[0], R[1])) - 0.1, TOP = 6.4, D = 0.9, HB = 1.0;
        const dx = R[0] - L[0], dz = R[1] - L[1], len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len, vx = -uz, vz = ux;
        const pt = (s, y, e) => [L[0] + ux * s + vx * e * D / 2, y0 + y, L[1] + uz * s + vz * e * D / 2];
        for (const s of [0, len]) {
          for (const e of [-1, 1]) for (const o of [-0.3, 0.3]) bar(pt(s + o, 0, e), pt(s + o, TOP, e), 0.09, gan);
          for (let y = 0.4, n = 0; y < TOP - HB - 0.3; y += 0.75, n++) for (const e of [-1, 1]) bar(pt(s - 0.3, y, e), pt(s + 0.3, y + 0.75, n % 2 ? e : e), 0.05, gan);
        }
        for (const e of [-1, 1]) for (const y of [TOP - HB, TOP]) bar(pt(-0.3, y, e), pt(len + 0.3, y, e), 0.09, gan);
        const bays = Math.max(4, Math.round(len / 1.1));
        for (let n = 0; n < bays; n++) {
          const s0 = len * n / bays, s1 = len * (n + 1) / bays;
          for (const e of [-1, 1]) bar(pt(s0, n % 2 ? TOP : TOP - HB, e), pt(s1, n % 2 ? TOP - HB : TOP, e), 0.05, gan);
          bar(pt(s0, TOP, -1), pt(s0, TOP, 1), 0.05, gan); bar(pt(s0, TOP - HB, -1), pt(s0, TOP - HB, 1), 0.05, gan);
        }
        const yaw = Math.atan2(-uz, ux), mid = at(GANTRY_AT, 0);
        box(mid[0], y0 + TOP - HB - 0.62, mid[1], 1.3, 0.55, 0.14, yaw, new THREE.Color(0x30323a));
      }
      // the flags: eight poles on the grass across from the pits before the line (the photo shows their shadows), each a tall plain banner
      const flag = new THREE.Color(FLAG);
      for (let n = 0; n < 8; n++) {
        const i = wrap(-18 + n * 2), [x, z] = at(i, FAR * (HW[i] + 2.0)), y0 = h(x, z);
        box(x, y0, z, 0.04, 7.5, 0.04, 0, post);
        const yaw = Math.atan2(-NZ[i], NX[i]) + Math.PI / 2;
        box(x + Math.cos(yaw) * 0.5, y0 + 3.3, z - Math.sin(yaw) * 0.5, 0.45, 4.1, 0.015, yaw, flag);
      }
      const m = mesh(pos, col, idx, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
      m.castShadow = shadows;
    }
    yield;
    // ---- the catch fence's mesh over the pit wall: one see-through sheet
    {
      const pos = [], idx = [];
      for (const w of DRESS.walls || []) {
        if (w.k !== 'p') continue;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1];
          if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 6) continue;
          const ya = h(a[0], a[1]) + w.h, yb = h(b[0], b[1]) + w.h;
          quad(pos, null, idx, [[a[0], ya, a[1]], [b[0], yb, b[1]], [a[0], ya + 2.6, a[1]], [b[0], yb + 2.6, b[1]]], null);
        }
      }
      if (idx.length) { const m = mesh(pos, null, idx, new THREE.MeshBasicMaterial({ color: 0x9aa0aa, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false })); m.receiveShadow = false; m.userData.within = 500; }
    }
    yield;
    // ---- the tyre walls: stacks a tyre apart along each, as high as the lidar found the wall
    {
      const list = [], cols = TYRE.map((c) => new THREE.Color(c));
      let seed = 11;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (const w of DRESS.walls || []) {
        if (w.k !== 't') continue;
        let carry = 0;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) { carry = 0; continue; }
          for (let d = carry; d < len; d += TYRE_D) { const x = a[0] + dx * d / len, z = a[1] + dz * d / len; list.push([x, h(x, z) - 0.02, z, rnd() * 6.283, w.h / 0.4, cols[(rnd() * cols.length) | 0]]); }
          carry = (carry - len) % TYRE_D; if (carry < 0) carry += TYRE_D;
        }
        if (jobs.late()) yield;
      }
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 420; group.add(im); yield; }
    }
    // ---- orange cones: a row across each link road's mouth, as the photos show them closed off
    {
      const list = [];
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          if (!O[i] || i % 2) continue;
          if (s === PIT_SIDE && (i > N - 150 || i < 110)) continue;        // (the pit straight's own wide tarmac is no mouth)
          const [x, z] = at(i, s * (HW[i] + 0.35));
          list.push([x, h(x, z), z, 0, 1, null]);
        }
      }
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      for (const im of instanced(coneShape(), mat, list, 80)) { im.castShadow = shadows; im.userData.within = 350; group.add(im); }
    }
    done = true;
  }

  return {
    info: () => ({ built, done, kerbs: DRESS.kerbs.length, walls: (DRESS.walls || []).length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      // the tarmac's pictures first (unpacked away from the game's own thread), then the build in the work queue; a
      // picture that does not come leaves its stretch plain grey
      loadPictures((pics) => jobs.add(function* () { yield* build(pics); }, 'audru circuit'));
    },
  };
}

// the tarmac's pictures: tarmac-0.jpg ... beside the map's files
function loadPictures(done) {
  const n = DRESS.strips.n, pics = new Array(n).fill(null);
  let left = n;
  const dress = (tex) => {
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.flipY = false;                         // (a picture's first row is its stretch's first metres)
    tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true;
    tex.anisotropy = 8;
    tex.needsUpdate = true;
    return tex;
  };
  const got = (k, tex) => { pics[k] = tex; if (--left === 0) done(pics); };
  for (let k = 0; k < n; k++) {
    const url = `${DATA}audru/tarmac-${k}.jpg`;
    const plain = () => new THREE.TextureLoader().load(url, (tex) => got(k, dress(tex)), undefined, () => got(k, null));
    if (typeof createImageBitmap !== 'function') { plain(); continue; }
    fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status)))))
      .then((blob) => createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
      .then((bmp) => { const tex = new THREE.Texture(bmp); tex.addEventListener('dispose', () => bmp.close && bmp.close()); got(k, dress(tex)); }, plain);
  }
}

// one small sheet of noise for the whole circuit: red a fine grain, green soft blotches. Read at sizes and turns that
// never line up, it gives the tarmac its stones and the grass its blades without a tile showing
let noise = null;
function noiseTex() {
  if (noise) return noise;
  const S = 256, px = new Uint8Array(S * S * 4);
  let seed = 5;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // (the blotches: a coarse grid of values, smoothly joined, wrapping)
  const G = 16, grid = new Float32Array(G * G);
  for (let k = 0; k < G * G; k++) grid[k] = rnd();
  const sm = (t) => t * t * (3 - 2 * t);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const k = (y * S + x) * 4, r = rnd();
      px[k] = Math.round(128 + (r < 0.07 ? 96 : r < 0.22 ? -84 : (rnd() - 0.5) * 100));        // light stones, dark pits, the rest in between
      const gx = x / S * G, gy = y / S * G, x0 = Math.floor(gx), y0 = Math.floor(gy), fx = sm(gx - x0), fy = sm(gy - y0);
      const v = (a, b) => grid[((y0 + b) % G) * G + ((x0 + a) % G)];
      px[k + 1] = Math.round(255 * (v(0, 0) * (1 - fx) * (1 - fy) + v(1, 0) * fx * (1 - fy) + v(0, 1) * (1 - fx) * fy + v(1, 1) * fx * fy));
      px[k + 2] = 128; px[k + 3] = 255;
    }
  }
  noise = new THREE.DataTexture(px, S, S, THREE.RGBAFormat);
  noise.wrapS = noise.wrapT = THREE.RepeatWrapping;
  noise.generateMipmaps = true; noise.minFilter = THREE.LinearMipmapLinearFilter; noise.magFilter = THREE.LinearFilter;
  noise.anisotropy = 4;
  noise.needsUpdate = true;
  return noise;
}

// the three readings of the noise at a place on the ground (w, metres): fine, middling, broad
const READ = `
  vec3 audruNoise(vec2 w, float fine) {
    float a = texture2D(uAudruNoise, w * fine).r;
    float b = texture2D(uAudruNoise, mat2(0.8, -0.6, 0.6, 0.8) * w * (fine * 0.283) + 0.37).r;
    float c = texture2D(uAudruNoise, mat2(0.342, 0.94, -0.94, 0.342) * w * 0.0437 + 0.11).g;
    return vec3(a, b, c);
  }`;

// a tarmac material gets its grain: stones a centimetre or two across near the car, mottling a metre across, and
// broad lighter and darker stretches of some 20 m, all multiplied over the photo's tarmac
function grained(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uAudruNoise = { value: noiseTex() };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vAudruW;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAudruW = position.xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\nuniform sampler2D uAudruNoise;\nvarying vec2 vAudruW;${READ}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
        {
          vec3 n = audruNoise(vAudruW, 0.61);
          diffuseColor.rgb *= (0.74 + 0.52 * n.x) * (0.8 + 0.4 * n.y) * (0.94 + 0.12 * n.z);
        }`);
  };
  mat.customProgramCacheKey = () => 'audru-grain';
  return mat;
}

// the grass's blades: nothing of its own colour, only light and shade multiplied twice over what is under it (the
// photo's grass with its mowing lines, dry places and sand), fading out with distance and toward the strip's far side
let blades = null;
function bladesMaterial() {
  if (blades) return blades;
  blades = new THREE.ShaderMaterial({
    uniforms: { uAudruNoise: { value: noiseTex() } },
    vertexShader: `
      attribute float aFade;
      varying vec2 vW;
      varying float vK;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vW = position.xz;
        vK = aFade * (1.0 - smoothstep(25.0, 90.0, length(mv.xyz)));
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform sampler2D uAudruNoise;
      varying vec2 vW;
      varying float vK;
      ${READ}
      void main() {
        // (blades: the fine grain drawn out one way, two layers at an angle to each other)
        vec3 n = audruNoise(vec2(vW.x * 3.1, vW.y * 0.9), 1.0);
        float m = audruNoise(vec2(vW.x * 0.7 + vW.y * 0.5, vW.y * 2.3 - vW.x * 0.4), 1.0).x;
        float d = (0.62 + 0.48 * n.x + 0.28 * m) * (0.84 + 0.32 * n.y) * (0.9 + 0.2 * n.z);
        vec3 tint = vec3(0.97, 1.03, 0.95);
        gl_FragColor = vec4(0.5 * mix(vec3(1.0), d * tint, vK), 1.0);
      }`,
    transparent: true, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.SrcColorFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  return blades;
}

// a traffic cone, 0.5 m: orange with two white bands and a dark foot, 8 sides
function coneShape() {
  const pos = [], col = [], idx = [];
  const S = 8, o = new THREE.Color(CONE), w = new THREE.Color(0xf3f0ea), d = new THREE.Color(0x3a3a40);
  const ring = (y, r, c) => { const a0 = pos.length / 3; for (let k = 0; k < S; k++) { const a = (k / S) * Math.PI * 2; pos.push(Math.cos(a) * r, y, Math.sin(a) * r); col.push(c.r, c.g, c.b); } return a0; };
  const rows = [ring(0, 0.2, d), ring(0.035, 0.2, d), ring(0.035, 0.14, o), ring(0.14, 0.112, o), ring(0.14, 0.112, w), ring(0.21, 0.094, w), ring(0.21, 0.094, o), ring(0.28, 0.076, o), ring(0.28, 0.076, w), ring(0.35, 0.058, w), ring(0.35, 0.058, o), ring(0.5, 0.025, o)];
  for (let r = 0; r + 1 < rows.length; r++) for (let k = 0; k < S; k++) { const k2 = (k + 1) % S; idx.push(rows[r] + k, rows[r + 1] + k, rows[r] + k2, rows[r] + k2, rows[r + 1] + k, rows[r + 1] + k2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

// a kerb's ribs: light and shade across the slab, one pair a tile (multiplied with the stripe's colour)
let ribs = null;
function ribTex() {
  if (ribs) return ribs;
  const cv = document.createElement('canvas');
  cv.width = 4; cv.height = 16;
  const g = cv.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, 4, 16);
  g.fillStyle = '#c9c9c9'; g.fillRect(0, 9, 4, 4);
  g.fillStyle = '#9d9d9d'; g.fillRect(0, 13, 4, 3);
  ribs = new THREE.CanvasTexture(cv);
  ribs.colorSpace = THREE.SRGBColorSpace;
  ribs.wrapS = ribs.wrapT = THREE.RepeatWrapping;
  ribs.anisotropy = 4;
  return ribs;
}
