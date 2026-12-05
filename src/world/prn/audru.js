// The Audru circuit's surface and furniture (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it", then with
// his onboard video: "make all the track edges smooth ... use some proper looking grass ... check all the angles from
// the sky to color the track accordingly, where it is darker, where there are patches ... small cones in some places
// and other furniture that can be found in the video ... do not use the porsche logo anywhere").
// Everything lies on the lap's own edges (src/race/audru.json: read off the air photo's white lines and smoothed by
// tools/race/build-audru.py, the same width either side), so the tarmac, the lines, the kerbs, the grass and the lap's
// halo share one smooth curve:
//  - the tarmac, one mesh from edge to edge, dark as in the video, each point lighter or darker as the air photo
//    shows it there (tools/race/audru-dress.py `tone`: the worn line, the darker stretches, the patches), with a
//    fine grain; the white edge lines, left out at link roads' mouths; the blue and white kerbs;
//  - mown grass beside the track as far as the photo's grass goes (the game's own grass, src/world/streetkit.js);
//  - the pit wall (2024 lidar, tools/race/audru-walls.py) with its catch fence, the black tyre walls;
//  - from the video: the start gantry (plain: no name on it), the row of flags (plain), the steel barrier across
//    the track from the pits, orange cones across the link roads' mouths.
// Built once through the work queue when the car is at the circuit; the walls and the barrier stop a car from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyrePile, instanced } from '../tln/culture.js';
import LAP from '../../race/audru.json';
import DRESS from './audru-dress.json';

const CENTRE = [20, 220], NEAR = 900;
const STRIPE = 2.5;          // m of a kerb's one colour, as on the photo
// (the kerbs as Martin's photos show them: low ribbed slabs, a worn dark blue and an off white)
const BLUE = 0x4763a4, WHITE = 0xe6e3dc, LINE = 0xe9e6df;
const TAR = 0x43444b;                    // the black tar lines poured over the tarmac's cracks and seams
const TURF = 6;                          // m of one tile of the mown grass
const TARMAC = [0x5b, 0x5e, 0x68];       // the video's dark, slightly blue tarmac, lifted a little toward the game's light
const CONCRETE = 0xa7a49d, CONCRETE_TOP = 0xb6b3ac, WALL_WHITE = 0xe7e4dd, TYRE = [0x2b2a31, 0x34333b, 0x24232a];
const STEEL = 0xb9bec6, POST = 0x8d929b, CONE = 0xf0925a, FLAG = 0xf1eee8, GANTRY = 0xeceae6;
const PIT_T = 0.3, TYRE_D = 0.62;      // m: the pit wall's thickness, a tyre across

const P = LAP.pts, HW = LAP.hw, N = P.length;
// each lap point's way across: NX, NZ to one side ("L", the python scripts' +1), the other its opposite
const NX = new Float32Array(N), NZ = new Float32Array(N);
for (let i = 0; i < N; i++) { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l; }
const at = (i, off) => { const k = ((i % N) + N) % N; return [P[k][0] + NX[k] * off, P[k][1] + NZ[k] * off]; };
// which side the pits are on at the line (the pit wall's nearest point): the barrier and the flags stand across from it
const PIT_SIDE = (() => {
  let best = 1e9, s = -1;
  for (const w of DRESS.walls || []) if (w.k === 'p') for (const q of w.pts) { const d = Math.hypot(q[0] - P[0][0], q[1] - P[0][1]); if (d < best) { best = d; s = (q[0] - P[0][0]) * NX[0] + (q[1] - P[0][1]) * NZ[0] > 0 ? 1 : -1; } }
  return s;
})();
const FAR = -PIT_SIDE;
// the steel barrier: across from the pits, from 190 m before the line to 20 m past it, 3 m off the edge
const RAIL = { from: N - 95, to: N + 10, off: 3.2, h: 0.95 };
const railPts = () => { const out = []; for (let i = RAIL.from; i <= RAIL.to; i++) out.push(at(i, FAR * (HW[((i % N) + N) % N] + RAIL.off))); return out; };

export function createAudru(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false;
  // what stops a car, known at once: a box a wall's stretch between two of its points
  {
    const solids = [];
    const run = (pts, hz) => {
      for (let j = 0; j + 1 < pts.length; j++) {
        const a = pts[j], b = pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
        if (len > 6 || len < 0.01) continue;
        solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: len / 2 + 0.05, hz });
      }
    };
    for (const w of DRESS.walls || []) run(w.pts, w.k === 'p' ? PIT_T / 2 : TYRE_D / 2);
    run(railPts(), 0.12);
    // (the gantry's two legs)
    for (const s of [1, -1]) { const [x, z] = at(0, s * (HW[0] + 1.6)); solids.push({ x, z, yaw: 0, hx: 0.25, hz: 0.25 }); }
    world.addSolids(solids);
  }

  function* build() {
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

    // ---- the tarmac: COLS points across at every lap point, the photo's tone in each
    {
      const C = DRESS.cols, pos = [], col = [], uv = [], idx = [];
      let run = 0;
      for (let i = 0; i <= N; i++) {
        const k = i % N;
        if (i) run += Math.hypot(P[k][0] - P[(i - 1) % N][0], P[k][1] - P[(i - 1) % N][1]);
        for (let c = 0; c < C; c++) {
          const f = -1 + 2 * c / (C - 1), [x, z] = at(k, f * HW[k]);
          pos.push(x, h(x, z) + 0.02, z);
          // (the photo's tone round its middle, a little stronger than it shows from the air)
          const t = Math.max(0.72, Math.min(1.32, 1 + (DRESS.tone[k * C + c] - 128) / 128 * 0.9));
          col.push(TARMAC[0] / 255 * t, TARMAC[1] / 255 * t, TARMAC[2] / 255 * t);
          uv.push(f * HW[k] / 3, run / 3);
        }
        if (i) for (let c = 0; c + 1 < C; c++) { const a = (i - 1) * C + c, b = i * C + c; idx.push(a, a + 1, b, b, a + 1, b + 1); }
        if ((i & 63) === 63 && jobs.late()) yield;
      }
      const mat = flat(2);
      mat.map = grainTex();
      mesh(pos, col, idx, mat, uv);
    }
    yield;
    // ---- mown grass beside the track, out from the edge (or the kerb) as far as the photo's grass goes
    {
      const pos = [], uv = [], idx = [];
      const kerbW = { 1: new Float32Array(N), '-1': new Float32Array(N) };
      for (const k of DRESS.kerbs) for (let j = 0; j < k.n; j++) kerbW[k.s][(k.a + j) % N] = k.w;
      for (const s of [1, -1]) {
        const V = s === 1 ? DRESS.vergeL : DRESS.vergeR;
        let open = false, o = 0;
        for (let i = 0; i <= N; i++) {
          const k = i % N, v = V[k];
          if (!(v > 0)) { open = false; continue; }
          const d0 = HW[k] + (kerbW[s][k] ? kerbW[s][k] - 0.05 : -0.02), d1 = HW[k] + v, mid = (d0 + d1) / 2;
          const n0 = pos.length / 3;
          for (const d of [d0, mid, d1]) { const [x, z] = at(k, s * d); pos.push(x, h(x, z) + 0.035, z); uv.push(x / TURF, z / TURF); }
          if (open) idx.push(o, o + 1, n0, n0, o + 1, n0 + 1, o + 1, o + 2, n0 + 1, n0 + 1, o + 2, n0 + 2);
          open = true; o = n0;
          if ((i & 63) === 63 && jobs.late()) yield;
        }
      }
      if (idx.length) mesh(pos, null, idx, new THREE.MeshLambertMaterial({ map: turfTex(), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }), uv);
    }
    yield;
    // ---- the white edge lines (15 cm, just inside each edge, none across a link road's mouth) and the kerbs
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
    {
      const pos = [], col = [], idx = [], uv = [];
      const cb = new THREE.Color(BLUE), cw = new THREE.Color(WHITE);
      const yk = (q) => [q[0], h(q[0], q[1]) + 0.045, q[1]];
      for (const k of DRESS.kerbs) {
        let run = 0;
        for (let n = 0; n + 1 < k.n; n++) {
          const i = (k.a + n) % N, j = (i + 1) % N;
          const c = Math.floor(run / STRIPE) & 1 ? cw : cb, r0 = run;
          run += Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]);
          uv.push(0, r0 / 0.5, 1, r0 / 0.5, 0, run / 0.5, 1, run / 0.5);        // (a rib every 50 cm along the kerb)
          quad(pos, col, idx, [yk(at(i, k.s * (HW[i] - 0.02))), yk(at(i, k.s * (HW[i] + k.w))), yk(at(j, k.s * (HW[j] - 0.02))), yk(at(j, k.s * (HW[j] + k.w)))], c);
        }
      }
      const km = flat(4);
      km.map = ribTex();
      mesh(pos, col, idx, km, uv);
    }
    yield;
    // ---- the tar lines: long wandering ones along the track where cracks were sealed, short ones across at patch seams
    // (their places are made up, the same every time; the photo from the air is too coarse to show each)
    {
      const pos = [], col = [], idx = [], c = new THREE.Color(TAR);
      let seed = 71;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      const y = (q) => [q[0], h(q[0], q[1]) + 0.026, q[1]];
      for (let n = 0; n < 150; n++) {
        const i0 = (rnd() * N) | 0, len = 3 + ((rnd() * 14) | 0), w = 0.012 + rnd() * 0.016;
        let f = (rnd() * 2 - 1) * 0.85, drift = (rnd() - 0.5) * 0.05;
        for (let j = 0; j < len; j++) {
          const a = (i0 + j) % N, b = (a + 1) % N, f2 = Math.max(-0.92, Math.min(0.92, f + drift + (rnd() - 0.5) * 0.09));
          quad(pos, col, idx, [y(at(a, f * HW[a] - w)), y(at(a, f * HW[a] + w)), y(at(b, f2 * HW[b] - w)), y(at(b, f2 * HW[b] + w))], c);
          f = f2;
        }
        if ((n & 31) === 31 && jobs.late()) yield;
      }
      for (let n = 0; n < 70; n++) {
        const i = (rnd() * N) | 0, j = (i + 1) % N, f0 = rnd() * 1.4 - 0.95, f1 = Math.min(0.95, f0 + 0.3 + rnd() * 1.2), t0 = rnd() * 0.9, t1 = t0 + 0.02;
        const p = (k, f, t) => { const A = at(k, f * HW[k]), B = at((k + 1) % N, f * HW[(k + 1) % N]); return y([A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t]); };
        quad(pos, col, idx, [p(i, f0, t0), p(i, f0, t1), p(i, f1, t0 + (rnd() - 0.5) * 0.06), p(i, f1, t1 + (rnd() - 0.5) * 0.06)], c);
      }
      const m = mesh(pos, col, idx, flat(3));
      m.userData.within = 260;
    }
    yield;
    // ---- upright things in one mesh of plain colours: the pit wall, the steel barrier, the gantry, the flag poles
    {
      const pos = [], col = [], idx = [];
      const box = (x, y0, z, hx, hy, hz, yaw, c) => {      // a box from y0 up by hy, hx along its yaw, hz across
        const cs = Math.cos(yaw), sn = Math.sin(yaw), o = pos.length / 3;
        for (const [a, b, e] of [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]) { pos.push(x + a * hx * cs + e * hz * sn, y0 + b * hy, z - a * hx * sn + e * hz * cs); col.push(c.r, c.g, c.b); }
        for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
      };
      const side = new THREE.Color(CONCRETE), white = new THREE.Color(WALL_WHITE), topc = new THREE.Color(CONCRETE_TOP), steel = new THREE.Color(STEEL), post = new THREE.Color(POST), gan = new THREE.Color(GANTRY);
      for (const w of DRESS.walls || []) {
        if (w.k !== 'p') continue;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) continue;
          const nx = -dz / len * PIT_T / 2, nz = dx / len * PIT_T / 2, ya = h(a[0], a[1]), yb = h(b[0], b[1]);
          const al = [a[0] + nx, ya - 0.1, a[1] + nz], ar = [a[0] - nx, ya - 0.1, a[1] - nz], bl = [b[0] + nx, yb - 0.1, b[1] + nz], br = [b[0] - nx, yb - 0.1, b[1] - nz];
          const up = (q, yy) => [q[0], yy + w.h, q[2]];
          // (which face looks at the track: painted white there, raw concrete toward the pits)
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
      // the steel barrier: three rails on posts
      const rp = railPts();
      for (let j = 0; j + 1 < rp.length; j++) {
        const a = rp[j], b = rp[j + 1], ya = h(a[0], a[1]), yb = h(b[0], b[1]);
        for (const [y0, y1] of [[0.18, 0.42], [0.48, 0.72], [0.78, RAIL.h]]) quad(pos, col, idx, [[a[0], ya + y0, a[1]], [b[0], yb + y0, b[1]], [a[0], ya + y1, a[1]], [b[0], yb + y1, b[1]]], steel);
        if (j % 2 === 0) box(a[0] - FAR * NX[0] * 0.1, ya, a[1] - FAR * NZ[0] * 0.1, 0.05, RAIL.h, 0.05, 0, post);
      }
      // the start gantry over the line: two legs and a white beam with a dark clock box at the pits' end (no name on it)
      {
        const yaw = Math.atan2(-NZ[0], NX[0]), L = at(0, HW[0] + 1.6), R = at(0, -(HW[0] + 1.6)), y0 = Math.min(h(L[0], L[1]), h(R[0], R[1]));
        for (const q of [L, R]) box(q[0], y0 - 0.1, q[1], 0.2, 6.3, 0.2, yaw, gan);
        box(P[0][0], y0 + 5.2, P[0][1], HW[0] + 1.8, 1.0, 0.18, yaw, gan);
        const e = at(0, PIT_SIDE * (HW[0] + 0.6));
        box(e[0], y0 + 5.3, e[1], 0.9, 0.8, 0.22, yaw, new THREE.Color(0x2a2b31));
        const mid = at(0, 0);
        box(mid[0], y0 + 4.7, mid[1], 0.5, 0.5, 0.16, yaw, new THREE.Color(0x30323a));      // the start lights' box under the beam
      }
      // the flags: six poles across from the pits before the line, each a tall plain banner
      const flag = new THREE.Color(FLAG);
      for (let n = 0; n < 6; n++) {
        const i = N - 34 + n * 5, [x, z] = at(i, FAR * (HW[i % N] + 6.5)), y0 = h(x, z);
        box(x, y0, z, 0.04, 8.5, 0.04, 0, post);
        const yaw = Math.atan2(-NZ[i % N], NX[i % N]) + Math.PI / 2;
        box(x + Math.cos(yaw) * 0.55, y0 + 4.2, z - Math.sin(yaw) * 0.55, 0.5, 4.2, 0.015, yaw, flag);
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
      for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 600; group.add(im); yield; }
    }
    // ---- orange cones: a row across each link road's mouth, as the video shows them closed off
    {
      const list = [];
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          if (!O[i] || i % 2) continue;
          if (s === PIT_SIDE && (i > N - 260 || i < 60)) continue;        // (the pit straight's own wide tarmac is no mouth)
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
      jobs.add(build, 'audru circuit');
    },
  };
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

// the tarmac's grain: a small grey sheet of fine light and dark specks, laid every 3 m (multiplied with each point's tone)
let grain = null;
function grainTex() {
  if (grain) return grain;
  const S = 256, cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d'), im = g.createImageData(S, S);
  let seed = 5;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let k = 0; k < S * S; k++) { const r = rnd(), v = 232 + (r < 0.06 ? 23 : r < 0.2 ? -34 : (rnd() - 0.5) * 26); im.data[k * 4] = im.data[k * 4 + 1] = im.data[k * 4 + 2] = v; im.data[k * 4 + 3] = 255; }
  g.putImageData(im, 0, 0);
  grain = new THREE.CanvasTexture(cv);
  grain.colorSpace = THREE.SRGBColorSpace;
  grain.wrapS = grain.wrapT = THREE.RepeatWrapping;
  grain.anisotropy = 4;
  return grain;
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

// the circuit's grass as his photos show it: a bright mown green, lighter and darker blades, a dandelion here and there
// (the city lawns' muted grass, src/world/streetkit.js, reads grey beside this track's photo)
let turf = null;
function turfTex() {
  if (turf) return turf;
  const S = 256, cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d'), im = g.createImageData(S, S);
  let seed = 9;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let k = 0; k < S * S; k++) {
    const v = 0.82 + rnd() * 0.3 + (rnd() < 0.08 ? -0.16 : 0), dry = rnd() < 0.05 ? 18 : 0;
    im.data[k * 4] = (104 + dry) * v; im.data[k * 4 + 1] = (140 + dry * 0.5) * v; im.data[k * 4 + 2] = 58 * v; im.data[k * 4 + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  // (blades: short strokes a shade off)
  for (let n = 0; n < 900; n++) { const x = rnd() * S, y = rnd() * S, d = rnd() < 0.5; g.strokeStyle = d ? 'rgba(70,104,40,0.5)' : 'rgba(150,182,84,0.45)'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 3, y - 2 - rnd() * 4); g.stroke(); }
  g.fillStyle = 'rgba(232,206,70,0.9)';
  for (let n = 0; n < 16; n++) g.fillRect((rnd() * S) | 0, (rnd() * S) | 0, 2, 2);
  turf = new THREE.CanvasTexture(cv);
  turf.colorSpace = THREE.SRGBColorSpace;
  turf.wrapS = turf.wrapT = THREE.RepeatWrapping;
  turf.anisotropy = 4;
  return turf;
}
