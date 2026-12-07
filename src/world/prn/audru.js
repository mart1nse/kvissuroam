// The Audru circuit's surface and furniture (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it", then with
// his onboard video, nine photos from the track's edge and sixteen of the Land Board's 2024 oblique photos: "make all
// the track edges smooth ... check all the angles from the sky to color the track accordingly, where it is darker,
// where there are patches ... do not use the porsche logo anywhere", and "rework fully the realism, no often repeating
// patterns on the ground on tarmac, grass etc ... make it complex and real looking, with still keeping some of the
// vaporwave aesthetic").
// The ground is the map's own air photo and nothing is laid over its tarmac (Martin 5 Dec 2026, on the tarmac laid
// from the photo unwrapped along the lap, with a grain and tar lines: "remove the tarmac layer, it currently makes it
// a bit more unrealistic. just leave the initial tarmac"):
//  - the grass is the map's photo (its straw of an early spring flight turned green by tools/bake/green_grass.py, the
//    mowing lines, dry and wet places and sand as they are), with fine blades multiplied over it beside the track
//    from one small sheet of noise read at sizes and turns that never line up, so no tile shows;
//  - white edge lines on the lap's smooth edges, left out at link roads' mouths; the kerbs where the photo has them,
//    each with its own stripes as the photo shows them (worn, uneven), ribbed;
//  - what stands (tools/race/audru-walls.py: the photo's thin black lines that the 2024 lidar finds standing): the pit
//    wall with its catch fence, stacks of black tyres, long barriers of black conveyor belt on posts, the steel rail
//    by the start with its red and white end; the white truss of the start gantry 10 m past the line (plain: no name
//    on it), the row of flags before the line (plain), orange cones across the link roads' mouths (a car knocks them flying);
//  - at the line itself the game's own black gantry (Martin 5 Dec 2026: "Also add our black gantry"; src/race/arch.js),
//    bare: no neon lines, no START · FINISH on it ("you can remove the neon light effects from the ganry and the start
//    finish text with the racing checkers").
// Built once through the work queue when the car is at the circuit; what stops a car is known from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyrePile, instanced } from '../tln/culture.js';
import { buildArch } from '../../race/arch.js';
import LAP from '../../race/audru.json';
import DRESS from './audru-dress.json';
import { addRattle, RIB } from '../../race/rattle.js';
import { createCones } from '../../race/dragcones.js';
import { createAudruLine } from './audruline.js';
import DRIFT from '../../race/audrudrift.json';

const CENTRE = [20, 220], NEAR = 900;
// (the kerbs as Martin's photos show them: low ribbed slabs, a worn blue and an off white, a soft take on both; the blue
// as painted, past src/world/pastel.js, which made it #8c9ec5: Martin 6 Dec 2026, "add just a touch of blue back to the pastel kerbs")
const BLUE = 0x7b91c0, WHITE = 0xe6e3dc, LINE = 0xe9e6df;
const CONCRETE = 0xa7a49d, CONCRETE_TOP = 0xb6b3ac, WALL_WHITE = 0xe7e4dd, TYRE = [0x2b2a31, 0x34333b, 0x24232a];
const BELT = 0x2c2b31, BELT_TOP = 0x3b3a41;
const STEEL = 0xb9bec6, POST = 0x8d929b, CONE = 0xf0925a, CONE_FOOT = 0x3a3a40, FLAG = 0xf1eee8, GANTRY = 0xeceae6, RED = 0xd9706c;
const PIT_T = 0.3, TYRE_D = 0.62, BELT_T = 0.24, RAIL_H = 0.8;      // m: the pit wall's thickness, a tyre across, a belt barrier's
export const STRAIGHT_R = [86, 110];      // lap points: the right edge's line and glow straight between (the pit wall's straight end)
const LINE_IN = 0.02, LINE_OUT = 0.18;    // m: the painted edge line from just inside the lap's edge out over the photo's line
const GANTRY_AT = 5;                     // lap points past the line (10 m), as the photo has it
const FOOT_W = 0.3, FOOT_H = 0.09;       // m: the pit wall's concrete footing, out from each face and up from the ground
const CONE_SIZE = 0.56;                  // of the drag strip's 90 cm cone: these are 50 cm
const ARCH_CLEAR = 4.6;                  // m under the black gantry's beam at the line (src/race/decor.js: the finish halo reaches up to it)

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

// ---- the drift run's course (Martin 7 Dec 2026; src/race/driftrules.js, tools/race/audru-drift.py): a spot at course
// point i, off metres past the tarmac's edge to the side (1 left, -1 right), and how near a spot is to its tarmac
const DP = DRIFT.pts, DN = DP.length;
const dNorm = (i) => { const a = DP[Math.max(0, i - 1)], b = DP[Math.min(DN - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };
const dAt = (i, side, off) => { const [nx, nz] = dNorm(i), w = (side > 0 ? DRIFT.wl[i] : DRIFT.wr[i]) + off; return [DP[i][0] + nx * side * w, DP[i][1] + nz * side * w]; };
function onDrift(x, z, more) {
  for (let i = DRIFT.gantry; i < Math.min(DN, DRIFT.finish + 12); i++) if (Math.hypot(DP[i][0] - x, DP[i][1] - z) < Math.max(DRIFT.wl[i], DRIFT.wr[i]) + more) return true;
  return false;
}
const START_FLAG = new THREE.Color(0x17161c);   // the start line's feather flags: black, as the event's
const CLIP_FLAG = [0xe9a9cf, 0x9fd6e0];   // the clips' feather flags: a soft pink and a soft cyan in turn

export function createAudru(scene, world, { shadows = true, sound = null } = {}) {
  const group = still(new THREE.Group());
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false, cones = null;
  const line = createAudruLine(group, world);      // (the worn racing line and tyre marks, src/world/prn/audruline.js)
  // The circuit is dressed in one go as the car comes, but its map squares come one by one: where a square's ground was
  // not in yet, the ground's height was the far coarse grid's, 5 to 15 cm under the real ground on the north and south
  // ends, and the kerbs and white lines laid on it were under the ground that came later. From afar they showed (their
  // depth pulled forward a little), and as the car came near the ground covered them (Martin 6 Dec 2026: "some kerbs
  // keep disappearing before me when i aproach them"). So the whole build reads the heights as they were when it began
  // (`rough`: the squares not in then, read on the coarse grid all through), and when such a square comes, whatever was
  // laid on it is lifted by the difference, once, in the work queue (settle). Nothing is done in a frame meanwhile.
  const SEC = world.meta.sector, rough = new Set(), laid = [], laidInst = [];
  const sectorAt = (x, z) => world.sectors.get((Math.floor((x - SEC.grid0) / SEC.size) + 512) * 4096 + (Math.floor((z - SEC.grid0) / SEC.size) + 512));
  function* settle(s) {
    if (s.state !== 'ready') { rough.add(s); return; }
    const lift = (x, z) => world.heightAt(x, z) - world.coarseHeight(x, z);
    const inS = (x, z) => x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1;
    for (const m of laid) {
      const pa = m.geometry.attributes.position, a = pa.array;
      let moved = false;
      for (let i = 0; i < a.length; i += 3) {
        if (!inS(a[i], a[i + 2])) continue;
        a[i + 1] += lift(a[i], a[i + 2]); moved = true;
        if ((i & 3071) === 0 && jobs.late()) yield;
      }
      if (moved) { pa.needsUpdate = true; m.geometry.computeBoundingSphere(); }
    }
    const mx = new THREE.Matrix4();
    for (const im of laidInst) {
      let moved = false;
      for (let k = 0; k < im.count; k++) {
        im.getMatrixAt(k, mx);
        const e = mx.elements;
        if (!inS(e[12], e[14])) continue;
        e[13] += lift(e[12], e[14]); im.setMatrixAt(k, mx); moved = true;
      }
      if (moved) { im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); }
      if (jobs.late()) yield;
    }
    cones?.reground();
  }
  const settleSoon = (s) => { if (!done || !rough.delete(s)) return; jobs.add(function* () { yield* settle(s); }, 'audru circuit: ground came'); };
  world.onSectorLoad(settleSoon);
  // where the tyres rattle: every kerb, from a tyre's half width inside its edge to just past its far side
  // (src/race/rattle.js; positions only, a few hundred flat pieces)
  for (const k of DRESS.kerbs) for (let j = 0; j < k.n; j++) addRattle([atF(k.a + j, 0, -0.15, k.s), atF(k.a + j, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, -0.15, k.s)], RIB);
  // what stops a car, known at once: a box a wall's stretch between two of its points
  {
    const solids = [];
    const T = { p: PIT_T, t: TYRE_D, b: BELT_T, r: 0.24, g: 0.24 };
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

  function* build() {
    for (const s of world.sectors.values()) if (s.state !== 'ready') rough.add(s);
    const h = (x, z) => { const s = sectorAt(x, z); return s && rough.has(s) ? world.coarseHeight(x, z) : world.heightAt(x, z); };
    // a wall's own heights: the ground's under each of its points, evened out along it (the lidar's ground wobbles 3 to
    // 5 cm from one 2 m point to the next beside a wall, and a wall standing on that had a wavy foot and top, plain to see
    // on the simple ground of the low graphics: Martin 5 Dec 2026, "wavy edge to the barrier on the right")
    const wallYs = new Map();
    const wallY = (w) => {
      let Y = wallYs.get(w);
      if (Y) return Y;
      const raw = w.pts.map((q) => h(q[0], q[1])), n = raw.length, R = w.k === 'p' ? 5 : 3;
      Y = raw.map((_, j) => { const r = Math.min(R, j, n - 1 - j); let t = 0; for (let k = j - r; k <= j + r; k++) t += raw[k]; return t / (2 * r + 1); });
      wallYs.set(w, Y);
      return Y;
    };
    const mesh = (pos, col, idx, mat, uv = null, asPainted = false) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      if (col) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      if (col && asPainted) (g.attributes.color.userData ||= {}).pastel = true;      // (src/world/pastel.js leaves these colours)
      if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, mat);
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m); laid.push(m);
      return m;
    };
    const flat = (order) => new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -order, polygonOffsetUnits: -order });
    const quad = (pos, col, idx, pts, c) => { const o = pos.length / 3; for (const q of pts) { pos.push(q[0], q[1], q[2]); if (col) col.push(c.r, c.g, c.b); } idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); };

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
          const d0 = HW[k] + (kerbW[s][k] ? kerbW[s][k] - 0.05 : LINE_OUT - 0.01), d1 = HW[k] + v, mid = d0 + (d1 - d0) * 0.6;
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
        group.add(m); laid.push(m);
      }
    }
    yield;
    // ---- the white edge lines, laid on the photo's own (Martin 5 Dec 2026: "make the your side painted white lines follow
    // the white lines that are visible from looking above"): the lap's edge is the inner side of the photo's line, read
    // off it as one smooth curve (tools/race/build-audru.py), and the line covers it from there out, 20 cm; none across
    // a link road's mouth
    {
      const pos = [], col = [], idx = [];
      const cl = new THREE.Color(LINE);
      const y = (q) => [q[0], h(q[0], q[1]) + 0.03, q[1]];
      // (beside the pit wall's straight end the right line runs straight, as the wall and the edge glow do: race.js,
      // tools/race/audru-pitend.py; Martin 6 Dec 2026, "also the white line could use some better trajectory")
      const [sa, sb] = STRAIGHT_R, along = [0];
      for (let i = sa + 1; i <= sb; i++) along.push(along[along.length - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
      const lineAt = (i, s, out) => {
        if (s === 1 || i < sa || i > sb) return at(i, s * (HW[i] + out));
        const A = at(sa, -(HW[sa] + out)), B = at(sb, -(HW[sb] + out)), f = along[i - sa] / along[sb - sa];
        return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f];
      };
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          const j = (i + 1) % N;
          if (O[i] || O[j]) continue;
          quad(pos, col, idx, [y(lineAt(i, s, -LINE_IN)), y(lineAt(i, s, LINE_OUT)), y(lineAt(j, s, -LINE_IN)), y(lineAt(j, s, LINE_OUT))], cl);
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
      // (how near a piece is to its corner's apex, 0..1: the lap's bend there against the sharpest of that kerb, each piece's own)
      const wear = [];
      const bend = (i) => { const a = P[wrap(i - 2)], b = P[wrap(i)], c = P[wrap(i + 2)]; return Math.abs(Math.atan2((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0]), (c[0] - b[0]) * (b[0] - a[0]) + (c[1] - b[1]) * (b[1] - a[1]))); };
      for (const k of DRESS.kerbs) {
        const bs = []; for (let j = -2; j <= k.n + 2; j++) bs.push(bend(k.a + j));
        const sm = bs.map((_, j) => { let t = 0, n = 0; for (let q = Math.max(0, j - 3); q <= Math.min(bs.length - 1, j + 3); q++) { t += bs[q]; n++; } return t / n; });
        const top = Math.max(...sm) || 1;
        const apexAt = (f) => { const j = Math.min(sm.length - 1, Math.max(0, Math.round(f) + 2)); return Math.pow(sm[j] / top, 1.5); };
        for (let e = 0; e < k.p.length; e++) {
          const f0 = e * E, f1 = Math.min(k.n, f0 + E);
          if (f1 <= f0) break;
          const i0 = k.a + Math.floor(f0), i1 = k.a + Math.floor(f1 - 1e-6);
          // (every piece a shade of its own: paint worn by tyres and weather)
          const c = (k.p[e] === '1' ? cw : cb).clone().multiplyScalar(0.86 + rnd() * 0.2);
          quad(pos, col, idx, [yk(atF(i0, f0 - Math.floor(f0), -0.02, k.s)), yk(atF(i0, f0 - Math.floor(f0), k.w, k.s)), yk(atF(i1, f1 - (i1 - k.a), -0.02, k.s)), yk(atF(i1, f1 - (i1 - k.a), k.w, k.s))], c);
          uv.push(0, f0 * 4, 1, f0 * 4, 0, f1 * 4, 1, f1 * 4);            // (a rib every 50 cm along the kerb)
          const w0 = apexAt(f0), w1 = apexAt(f1);
          wear.push(w0, w0, w1, w1);
        }
      }
      const km = flat(4);
      km.map = ribTex();
      wornKerbs(km);
      if (idx.length) mesh(pos, col, idx, km, uv, true).geometry.setAttribute('wear', new THREE.Float32BufferAttribute(wear, 1));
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
        const T = w.k === 'p' ? PIT_T : BELT_T, Y = wallY(w);
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) continue;
          const ya = Y[j], yb = Y[j + 1];
          if (w.k === 'g') {
            // the guardrail after the pit wall's end (tools/race/audru-pitexit.py): one steel beam on posts, its two
            // folds as two bands, low along the grass to the pit exit (Martin 5 Dec 2026: "the lower metal barrier")
            quad(pos, col, idx, [[a[0], ya + 0.42, a[1]], [b[0], yb + 0.42, b[1]], [a[0], ya + 0.57, a[1]], [b[0], yb + 0.57, b[1]]], steel);
            quad(pos, col, idx, [[a[0], ya + 0.57, a[1]], [b[0], yb + 0.57, b[1]], [a[0], ya + 0.72, a[1]], [b[0], yb + 0.72, b[1]]], white);
            box(a[0], ya - 0.1, a[1], 0.07, 0.82, 0.07, 0, post);
            if (j === w.pts.length - 2) box(b[0], yb - 0.1, b[1], 0.07, 0.82, 0.07, 0, post);
            continue;
          }
          if (w.k === 'r') {
            // the steel rail: three rails on posts; its last 2 m at the gantry's end red and white
            const last = j >= w.pts.length - 2 || j === 0;
            [[0.12, 0.3], [0.36, 0.54], [0.6, RAIL_H]].forEach(([y0, y1], n) => quad(pos, col, idx, [[a[0], ya + y0, a[1]], [b[0], yb + y0, b[1]], [a[0], ya + y1, a[1]], [b[0], yb + y1, b[1]]], last ? (n % 2 ? white : red) : steel));
            box(a[0], ya, a[1], 0.05, RAIL_H + 0.04, 0.05, 0, post);
            continue;
          }
          const nx = -dz / len * T / 2, nz = dx / len * T / 2;
          // (down into the ground: the ground drawn wobbles under the evened line)
          const al = [a[0] + nx, ya - 0.4, a[1] + nz], ar = [a[0] - nx, ya - 0.4, a[1] - nz], bl = [b[0] + nx, yb - 0.4, b[1] + nz], br = [b[0] - nx, yb - 0.4, b[1] - nz];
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
          // its footing: a low concrete step along both faces, its top a straight line over the ground's wobble and its
          // outer face steep, so where it meets the ground does not wander
          for (const e of [1, -1]) {
            const fx = e * nx / (T / 2), fz = e * nz / (T / 2);
            const pt = (q, yy, out, up) => [q[0] + fx * (T / 2 + out), yy + up, q[1] + fz * (T / 2 + out)];
            quad(pos, col, idx, [pt(a, ya, 0, FOOT_H), pt(b, yb, 0, FOOT_H), pt(a, ya, FOOT_W, FOOT_H), pt(b, yb, FOOT_W, FOOT_H)], topc);
            quad(pos, col, idx, [pt(a, ya, FOOT_W, FOOT_H), pt(b, yb, FOOT_W, FOOT_H), pt(a, ya, FOOT_W + 0.08, -0.4), pt(b, yb, FOOT_W + 0.08, -0.4)], side);
          }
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
      // the drift run's feather flags (as the event's photos show them at the clips): one on the grass behind each outer
      // clip, and a taller plain pair at the finish on the diagonal road. Plain colours, in this same mesh.
      const feather = (x, z, yaw, tall, c) => {
        const y0 = h(x, z);
        box(x, y0, z, 0.025, tall, 0.025, 0, post);
        box(x + Math.cos(yaw) * 0.36, y0 + tall * 0.24, z - Math.sin(yaw) * 0.36, 0.33, tall * 0.74, 0.012, yaw, c);
      };
      DRIFT.clips.forEach(([a, b, sd, lap], k) => {
        if (lap) return;                                                    // (on the lap's own road: nothing stood there, Martin 7 Dec 2026)
        const i = Math.round((a + b) / 2), [x, z] = dAt(i, sd, 2.4), [nx, nz] = dNorm(i);
        feather(x, z, Math.atan2(-nz, nx) + Math.PI / 2, 3.6, new THREE.Color(CLIP_FLAG[k % 2]));
      });
      for (const sd of [1, -1]) { const [x, z] = dAt(DRIFT.finish, sd, 2.2), [nx, nz] = dNorm(DRIFT.finish); feather(x, z, Math.atan2(-nz, nx), 4.6, flag); }
      // the start line in the link's mouth, 2 m off the lap's edge: a pair of tall black feather flags (the event's own are
      // black; no lettering on ours)
      for (const sd of [1, -1]) { const [x, z] = dAt(DRIFT.start, sd, 1.3), [nx, nz] = dNorm(DRIFT.start); feather(x, z, Math.atan2(-nz, nx), 4.6, START_FLAG); }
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
          const ya = wallY(w)[j] + w.h, yb = wallY(w)[j + 1] + w.h;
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
      for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 420; group.add(im); laidInst.push(im); yield; }
    }
    // ---- orange cones: a row across each link road's mouth, as the photos show them closed off; a car knocks them flying
    // (Martin 6 Dec 2026: "let the cones on the track fly away"): the drag strip's cones (src/race/dragcones.js) at the
    // size of these, three instanced meshes that only move when hit; stood up again when the car is put somewhere
    {
      const spots = [];
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          if (!O[i] || i % 2) continue;
          if (s === PIT_SIDE && (i > N - 150 || i < 110)) continue;        // (the pit straight's own wide tarmac is no mouth)
          const [x, z] = at(i, s * (HW[i] + 0.35));
          if (onDrift(x, z, 1.2)) continue;                                 // (the drift run goes through this mouth: left open)
          spots.push([x, z, Math.atan2(NX[i], -NZ[i]) + (i % 6) * 0.13]);
        }
      }
      // the drift run's eight outer clips, as the event stood them: a few cones on the grass just past the tarmac's
      // edge along each zone (a rear that hangs over the edge sends them flying), and two each side of the finish
      // (a zone on the lap's own road: its cones on the edge line itself, not on the road; no flag there. Martin 7 Dec 2026)
      for (const [a, b, sd, lap] of DRIFT.clips) for (let k = 0; k < 4; k++) { const i = Math.round(a + (b - a) * k / 3), [x, z] = dAt(i, sd, lap ? 0.1 : 0.45); spots.push([x, z, k * 0.7]); }
      for (const sd of [1, -1]) for (const off of [0.5, 1.3]) { const [x, z] = dAt(DRIFT.finish, sd, off); spots.push([x, z, off]); }
      cones = createCones({ group, spots, groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: NEAR, size: CONE_SIZE, color: CONE, footColor: CONE_FOOT, sound });
      for (const m of cones.meshes) m.castShadow = shadows;
    }
    yield;
    // ---- the game's black gantry over the line (Martin 5 Dec 2026: "Also add our black gantry"): the one of the Majoraadi
    // stage and the velodrome, bare (no flame cannons, no neon lines); one tower on the grass across from the pits, in
    // front of the steel rail, the other behind the pit wall
    {
      const far = HW[0] + 1.0, pit = PIT.off + PIT_T / 2 + 0.15;
      const [x, z] = at(0, (FAR * far + PIT_SIDE * pit) / 2);
      buildArch({ group, world, x, z, tx: -NZ[0], tz: NX[0], half: (far + pit) / 2, clear: ARCH_CLEAR, neon: true, lines: false });
    }
    done = true;
    // (the squares that came while it was being built: lifted now)
    for (const s of [...rough]) if (s.state === 'ready') settleSoon(s);
  }

  return {
    info: () => ({ built, done, kerbs: DRESS.kerbs.length, walls: (DRESS.walls || []).length, cones: cones ? cones.meshes[0].count : 0, knocked: cones ? cones.knocked : 0 }),
    // every frame: our car (null while watching somebody) and the others drawn near (src/net/multiplayer.js players())
    cones(car, dt, others) { if (cones) cones.update(car, dt, others && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR ? others() : null); },
    // (all of them up again: the car put somewhere, src/main.js place)
    resetCones() { cones?.reset(); },
    line,
    update(car) {
      if (car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR + 600) line.update(car);
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'audru circuit');
    },
  };
}

// one small sheet of noise for the whole circuit: red a fine grain, green soft blotches. Read at sizes and turns that
// never line up, it gives the grass its blades without a tile showing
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

// a kerb's ribs: light and shade across the slab, one pair a tile (multiplied with the stripe's colour)
let ribs = null;
// Kerbs that have seen racing, not fresh paint (Martin 6 Dec 2026: "add some texture and realism to the kerbs. first of all
// they should not look pristine and then most likely around the edges and apexes they are a touch more worn"): over the
// painted stripes and ribs, grime in soft blotches everywhere, rubber laid on from the track's side (the cars' inside wheels
// ride its first half metre) and heavier toward the corner's apex (`wear`, 0..1 a vertex), the paint chipped through to
// grey concrete in small flakes, more where it is worn, and a fine grain. All from the circuit's one noise sheet, read at
// the ground's own place: no picture of its own, one shader program as before. (The worn line and the tyre marks lie over
// the kerbs as well: src/world/prn/audruline.js.)
function wornKerbs(m) {
  m.customProgramCacheKey = () => 'audru-kerb-worn';
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uAudruNoise = { value: noiseTex() };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float wear;\nvarying float vWear;\nvarying vec2 vKerbW;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWear = wear;\nvKerbW = (modelMatrix * vec4(transformed, 1.0)).xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D uAudruNoise;\nvarying float vWear;\nvarying vec2 vKerbW;' + READ)
      .replace('#include <color_fragment>', `#include <color_fragment>
  {
    vec3 n = audruNoise(vKerbW, 0.12);                          // (fine: flakes of 3 cm, middling: 11 cm, broad: metres)
    float blot = texture2D(uAudruNoise, vKerbW * 0.31 + 0.53).g;  // (soft blotches of a few tens of cm)
    float streak = texture2D(uAudruNoise, vec2(vMapUv.x * 0.35, vMapUv.y * 0.011) + 0.21).g;   // (long along the kerb)
    float across = vMapUv.x;                                     // 0 at the track's edge, 1 at the grass
    float ride = 1.0 - smoothstep(0.0, 0.6, across);             // where the wheels run up on it
    float worn = clamp(0.3 * ride + 0.5 * ride * vWear + 0.25 * vWear, 0.0, 1.0);
    // grime everywhere in blotches; rubber where it is worn, in streaks along the kerb
    float grime = 0.1 + 0.3 * smoothstep(0.3, 0.85, blot) + 0.1 * n.z + 0.6 * worn * smoothstep(0.2, 0.75, streak);
    diffuseColor.rgb *= mix(vec3(1.0), vec3(0.4, 0.39, 0.4), clamp(grime, 0.0, 0.85));
    // chips: the paint gone to the concrete in small flakes, more where it is worn
    float chip = smoothstep(0.66 - 0.12 * worn, 0.74 - 0.12 * worn, n.x * 0.6 + n.y * 0.4);
    float lum = dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11));
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.56, 0.55, 0.53) * (0.7 + 0.5 * lum), chip * 0.75);
    diffuseColor.rgb *= 0.9 + 0.2 * n.y;                         // (grain)
  }`);
  };
}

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
