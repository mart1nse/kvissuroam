// Vantaa's kart track beside Helsinki's airport (a Helsinki page, ?fin=1, src/city.js VANTAA; Martin 24 Dec 2026: "Vantaa kart track. It
// is situated right beside the airport ... It has elevation changes and nice scenery and also quite a lot of trackside elements ... Build
// again everything in blender"). Its ground (the real heights and tilts, the grass's picture, what a wheel is on) is in the map's
// squares (tools/hel/vantaa/); its course is src/race/vantaa.json. Here is what stands and lies there, each thing where the air photo
// of 2026 or his video of September 2026 has it (vantaathings.json). Nobody stands there: no people, his rule for tracks.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { askBake, bakedCopies, bakedMesh, bakedModels } from '../tln/bake.js';
import { askWallLamps, wallLamps } from '../walllamps.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { createRxHalo } from '../prn/rxhalo.js';
import { trackEdge } from '../../race/trackedge.js';
import { SURFACE } from '../data.js';
import { DATA, RICH_LOOK } from '../../city.js';
import { CENTRE, find, HW, inRing, N, NX, NZ, P, border, half, tarmacEdge } from './vantaatrack.js';
import { kerbBumps, kerbHeight, kerbMeshes, KERBS, kerbRuns } from './vantaakerbs.js';
import { vantaaTyres } from './vantaatyres.js';
import { lines, pavers } from './vantaalines.js';
import VK from '../../race/vantaa.json';
import THINGS from './vantaathings.json';
import ROCKS from './vantaarocks.json';
import { fence, plantVantaa, sheets } from './vantaasides.js';
import GROUND from './vantaaground.json';

export { CENTRE };
const NEAR = 700;                                     // m from the middle: built as the car comes this near
const GRASS_PIC = { url: `${DATA}vantaa-grass.jpg`, x0: -60, z0: -8480, res: 1 };        // (tools/hel/vantaa/paint.py)
// the foot of the rock face, from the north (tools/hel/vantaa/blender/rocks.py FOOT)
const FOOT = [[50, -8520], [56, -8507.5], [70, -8492.5], [80, -8476], [92.5, -8466], [105, -8454], [117.5, -8441], [127.5, -8430], [137.5, -8415], [147.5, -8402.5], [157.5, -8392.5], [166, -8384], [173, -8376.5], [180, -8370.5]];
// what a car meets of each building: [middle along its front, middle back from it, half along, half back] in its own frame
// (the lamps by their doors, a house's own metres: along, out, up)
const LAMPS = { tower: [[0.1, 2.5, 2.2]], main: [[-3.0, 3.18, 2.2], [5.4, 3.18, 2.2]], box: [[0.2, 2.48, 2.2]], blue: [[0.2, 2.5, 2.2]] };
const BODY = { tower: [-0.6, -0.6, 3.6, 3], hall: [0, -1, 6.8, 3.6], box: [0, 0, 3, 2.5], terrace: [0, 0, 9.1, 1.5], blue: [0.5, 0, 3.8, 2.5], yard: [0, -0.6, 7.7, 6.9], main: [-3, 0.4, 10.2, 5.3], timing: [0.1, 0.1, 2.4, 1.1], deck: [0.45, -0.55, 3.25, 2.25] };
// set down by eye in the paddock, on the photo's own dark spots: karts [x, z, yaw], tables [x, z, yaw]
const LANE = 0.6981;
const KARTS = [[33.6, -8300.8, LANE], [37, -8296.2, LANE + 0.1], [31.9, -8288.9, LANE + 2.9], [35.8, -8289.4, LANE - 0.2], [39.5, -8288.8, LANE], [30.4, -8284.8, LANE + 0.05], [35.9, -8284.6, LANE - 0.1], [23.4, -8281.4, LANE], [29.6, -8279.4, LANE + 0.15], [16.5, -8284.6, LANE + 1.7], [45.9, -8296.4, LANE + 0.1], [59.9, -8307.8, LANE]];
const TABLES = [0, 1, 2].flatMap((i) => [0, 1, 2].map((j) => { const u = (i - 1) * 3.4 + (j % 2) * 0.4, v = 3.4 + j * 3; return [29.6 + u * Math.cos(LANE) + v * Math.sin(LANE), -8316.8 - u * Math.sin(LANE) + v * Math.cos(LANE), LANE + 0.2 * Math.sin(i * 5 + j * 3)]; }));
const HEAP = [77.6, -8314.6, LANE];

// ---- before the map squares load (main.js)
const tone = (l, warm = 124) => `rgb(${l},${warm},25)`;            // (25: a kart track's small stones, roadtex.js EVEN)
const ringAt = (side, off = 0) => { const out = []; for (let m = 0; m < N; m++) { const [x, z, ox, oz] = tarmacEdge(m, side); out.push([x + ox * off, z + oz * off]); } return out; };
const stretch = (from, to, cut = 0) => { const a = [], b = []; for (let m = from; m <= to; m++) { a.push(tarmacEdge(m + cut * (m === from || m === to ? 1 : 0), 1).slice(0, 2)); b.push(tarmacEdge(m, -1).slice(0, 2)); } return [...a, ...b.reverse()]; };
export function vantaaWorld(world) {
  const v = world.vectors, areas = (v.areas ||= []), over = (v.overPaint ||= []), tones = (v.toneOver ||= []);
  const course = { outer: ringAt(-1), holes: [ringAt(1)] };        // (driven anticlockwise: its right hand border is the outer one)
  for (const [name, [outer, ...holes]] of Object.entries(GROUND.paved)) { areas.push({ t: 1, outer, holes }); tones.push({ outer, tone: tone(name === 'pad' || name === 'yard' ? 172 : 166, 127) }); }
  areas.push({ t: 1, ...course });
  for (const outer of Object.values(GROUND.gravel)) over.push({ outer, cover: '#00f' });
  over.push({ ...course, cover: '#f00' });
  // (its tarmac: older and paler, but for the stretch by the rock and the patch before the last bends, laid again since)
  tones.push({ outer: course.outer, tone: tone(164) });
  tones.push({ outer: stretch(273, 396), tone: tone(142, 123) }, { outer: stretch(58, 132), tone: tone(154, 123) }, { outer: stretch(1015, 1039), tone: tone(128, 122) }, { outer: stretch(1236, 1286), tone: tone(150, 123) });
  exactEdge(world);
  kerbBumps(world);
  world.addSolids(solids());
  plantVantaa();
}

// what each wheel is on, to the centimetre at the tarmac's edge and on the kerbs (src/race/trackedge.js)
function exactEdge(world) {
  // (where a link road, the pit's or the paddock's tarmac joins the track the map answers)
  const join = { 1: new Uint8Array(N), '-1': new Uint8Array(N) }, rings = Object.entries(GROUND.paved).filter(([k]) => k !== 'circuit').map(([, r]) => r[0]);
  for (const side of [1, -1]) for (let i = 0; i < N; i++) for (const d of [0.8, 1.8, 3]) { const [x, z] = border(i, side, d); if (rings.some((r) => inRing(r, x, z))) join[side][i] = 1; }
  // (trackEdge's side 1 is the right one, its normals point right)
  const edge = trackEdge({ P, HW: Float32Array.from(HW, (w) => w + 0.35), NORM: P.map((p, i) => [-NX[i], -NZ[i]]) }, (s, side) => tarmacEdge(s, -side), Array.from({ length: N * 2 }, (_, k) => k / 2), kerbRuns(), { edge: 0, out: 3.6, keep: (i, side) => join[-side][((i % N) + N) % N] === 1 });
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s > SURFACE.GRAVEL) return s;
    const e = edge.at(x, z);
    if (e < 0 || e === s || (e === 0 && s === SURFACE.GRAVEL)) return s;        // (gravel beside the track is the map's)
    return y !== undefined && y - this.heightAt(x, z) > 0.9 ? s : e;
  };
  world.surfaceAt.map = (x, z, y) => mapAt.call(world, x, z, y);
}

// a run of pieces `step` long from a to b: [x, z, turn], its faces towards the track
function* bays(a, b, step) {
  let l = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
  const n = Math.max(1, Math.round(l / step)), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
  if ((-uz) * (CENTRE[0] - mx) + ux * (CENTRE[1] - mz) < 0) { ux = -ux; uz = -uz; [a, b] = [b, a]; }
  for (let k = 0; k < n; k++) { const t = (k + 0.5) * l / n; yield [a[0] + ux * t, a[1] + uz * t, Math.atan2(-uz, ux)]; }
}
// a bent line's points again, `step` apart along it: one piece from each to the next
function even(line, step) {
  const out = [line[0]];
  let need = step;
  for (let k = 0; k + 1 < line.length; k++) {
    const [x, z] = line[k], dx = line[k + 1][0] - x, dz = line[k + 1][1] - z, l = Math.sqrt(dx * dx + dz * dz);
    for (; need <= l; need += step) out.push([x + dx * need / l, z + dz * need / l]);
    need -= l;
  }
  return out;
}
const wall = (a, b, hz, tall) => ({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) / 2, hz, tall });
function solids() {
  const out = [];
  const run = (pts, hz, tall) => { for (let k = 0; k + 1 < pts.length; k++) out.push(wall(pts[k], pts[k + 1], hz, tall)); };
  for (const { kind, at: [x, z], yaw } of THINGS.houses) { const [u, v, hx, hz] = BODY[kind], c = Math.cos(yaw), s = Math.sin(yaw); out.push({ x: x + u * c + v * s, z: z - u * s + v * c, yaw, hx, hz, tall: kind === 'terrace' ? 1.3 : kind === 'deck' ? 2.4 : 3 }); }
  run(THINGS.barrier, 0.18, 0.6);
  for (const L of THINGS.screens) run(L, 0.06, 2.2);
  for (const L of THINGS.boards) run(L, 0.08, 1.3);
  for (const [x, z] of [...THINGS.masts, ...THINGS.tall]) out.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12, tall: 9 });
  for (const { at: [x, z], yaw } of THINGS.huts) out.push({ x, z, yaw, hx: 1.05, hz: 0.9, tall: 2.6 });
  for (const [x, z, yaw] of KARTS) out.push({ x, z, yaw, hx: 0.9, hz: 0.65, tall: 0.6 });
  for (const [x, z, yaw] of TABLES) out.push({ x, z, yaw, hx: 0.85, hz: 0.8, tall: 0.75 });
  out.push({ x: HEAP[0], z: HEAP[1], yaw: HEAP[2], hx: 1.7, hz: 0.9, tall: 1.1 });
  // (the rock: from a little behind its foot, as thick as a step up its lowest ledge)
  for (let k = 0; k + 1 < FOOT.length; k++) { const w = wall(FOOT[k], FOOT[k + 1], 0.9, 6); w.x += 0.9 * Math.sin(w.yaw); w.z += 0.9 * Math.cos(w.yaw); if ((w.x - CENTRE[0]) ** 2 + (w.z - CENTRE[1]) ** 2 < ((FOOT[k][0] + FOOT[k + 1][0]) / 2 - CENTRE[0]) ** 2 + ((FOOT[k][1] + FOOT[k + 1][1]) / 2 - CENTRE[1]) ** 2) { w.x -= 1.8 * Math.sin(w.yaw); w.z -= 1.8 * Math.cos(w.yaw); } w.hx += 0.4; out.push(w); }
  for (const [x, z, turn, size] of ROCKS.stones) if (size >= 1) out.push({ x, z, yaw: turn, hx: 0.42 * size, hz: 0.34 * size, tall: 0.62 * size });
  return out;
}

export function createVantaa(scene, world, { shadows = true, phone = false } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'vantaa kart track';
  scene.add(group);
  // the glowing lines along both borders, as low as the supermoto loop's (main.js sets when they show)
  const halo = createRxHalo(scene, world, { course: VK, circuit: { pts: [], hw: [] }, name: 'vantaa halo', band: 0.4, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.55, smooth: 1, edge: 1.5 });
  const tyres = vantaaTyres(world, { phone, shadows });
  const h = (x, z) => world.heightAt(x, z), bare = (x, z) => h(x, z) - kerbHeight(x, z);
  let built = false, done = false;

  // copies of Blender's models by 90 m of ground; a pair: the fine one nearer than d, the plain one past it (one ball for both, so
  // exactly one is drawn). lists: Map(model -> [[x, y, z, yaw, colour, size]])
  function* set(M, lists, { within = 200, d = 0, far = null, cast = shadows } = {}) {
    const cells = new Map();
    for (const [name, l] of lists) for (const e of l) { const k = `${Math.floor(e[0] / 90)} ${Math.floor(e[2] / 90)}`; let c = cells.get(k); if (!c) cells.set(k, (c = new Map())); let q = c.get(name); if (!q) c.set(name, (q = [])); q.push(e); }
    const s = phone ? 0.6 : 1;
    for (const c of cells.values()) {
      const made = [], ball = new THREE.Sphere(), rest = new Map();
      for (const [name, l] of c) {
        made.push(...bakedCopies(M[name], l, { shadows: cast, within: (d || within) * s, name: `vantaa ${name}` }));
        const f = far && far(name);
        if (f) { const q = rest.get(f); if (q) q.push(...l); else rest.set(f, [...l]); }
      }
      for (const [name, l] of rest) for (const m of bakedCopies(M[name], l, { shadows: cast, name: `vantaa ${name}` })) { m.userData.beyond = d * s; m.userData.within = within * s; made.push(m); }
      made.forEach((m, i) => { if (i) ball.union(m.boundingSphere); else ball.copy(m.boundingSphere); });
      for (const m of made) { m.boundingSphere = ball.clone(); group.add(m); }
      if (jobs.late()) yield;
    }
  }
  const listsOf = () => { const map = new Map(); map.put = (name, x, z, yaw, k, sink = 0) => { let l = map.get(name); if (!l) map.set(name, (l = [])); l.push([x, h(x, z) - sink, z, yaw, undefined, k]); }; return map; };

  function* build() {
    askBake('vantaa'); askBake('vantaahouses'); askBake('vantaarocks'); askWallLamps();
    yield* lines(group, h, { phone });
    yield* kerbMeshes(group, bare, { phone });
    yield* pavers(group, h, { phone });
    const M = yield* bakedModels('vantaa');
    if (M) {
      yield* tyres.build(group, M);
      yield* sheets(group, tyres, { phone });
      yield* fence(group, h, { phone, shadows });
      const L = listsOf();
      even(THINGS.barrier, 1.72).forEach((b, k, pts) => { if (k) for (const [x, z, yaw] of bays(pts[k - 1], b, 1.72)) L.put(k % 2 ? 'blockred' : 'blockwhite', x, z, yaw); });
      for (const { at: [x, z], yaw } of THINGS.huts) L.put('hut', x, z, yaw);
      yield* set(M, L, { within: 420, d: 70, far: (n) => `${n}far` });
      const S = listsOf();
      for (const line of THINGS.screens) for (let k = 0; k + 1 < line.length; k++) for (const [x, z, yaw] of bays(line[k], line[k + 1], 2.5)) S.put('screen', x, z, yaw);
      yield* set(M, S, { within: 420, d: 60, far: () => 'screenfar' });
      const T = listsOf();
      THINGS.boards.forEach(([a, b], j) => { let k = j; for (const [x, z, yaw] of bays(a, b, 2.95)) T.put(`cloth${(k++ % 4) + 1}`, x, z, yaw); });
      for (const [x, z] of THINGS.masts) T.put('mast', x, z, Math.atan2(CENTRE[0] - x, CENTRE[1] - z));
      for (const [x, z] of THINGS.tall) T.put('mastbig', x, z, Math.atan2(CENTRE[0] - x, CENTRE[1] - z));
      T.put('heap', ...HEAP);
      yield* set(M, T, { within: 480 });
      const Q = listsOf();
      for (const { at: [x, z], yaw, no } of THINGS.huts) Q.put(`no${no}`, x + 1.75 * Math.cos(yaw) + 0.6 * Math.sin(yaw), z - 1.75 * Math.sin(yaw) + 0.6 * Math.cos(yaw), yaw);
      TABLES.forEach(([x, z, yaw]) => Q.put('picnic', x, z, yaw));
      yield* set(M, Q, { within: 120 });
      const K = listsOf();
      KARTS.forEach(([x, z, yaw], k) => K.put(`kart${(k % 3) + 1}`, x, z, yaw));
      yield* set(M, K, { within: 200, d: 40, far: () => 'kartfar' });
    }
    const H = yield* bakedModels('vantaahouses'), lamps = [];
    if (H) for (const { kind, at: [x, z], yaw } of THINGS.houses) {
      // (on the lowest ground under its corners: the paddock is all but level)
      const [, , a, b] = BODY[kind], c = Math.cos(yaw), s = Math.sin(yaw);
      let y = Infinity;
      for (const [u, v] of [[0, 0], [a, b], [-a, b], [a, -b], [-a, -b]]) y = Math.min(y, h(x + u * c + v * s, z - u * s + v * c));
      for (const { part, geo } of H[kind]) group.add(bakedMesh(part, geo, { x, y, z, yaw, shadows, within: phone ? 320 : 640, name: `vantaa ${kind}` }));
      for (const [u, v, up] of LAMPS[kind] || []) lamps.push(['cage', x + u * c + v * s, y + up, z - u * s + v * c, yaw]);
      if (jobs.late()) yield;
    }
    yield* wallLamps(group, lamps, { phone, name: 'vantaa lamps' });
    const R = yield* bakedModels('vantaarocks');
    if (R) {
      const d = phone ? 60 : 130;
      for (const [name, [x, z, y]] of Object.entries(ROCKS.face)) {
        const make = (key, o) => R[key].map(({ part, geo }) => bakedMesh(part, geo, { x, y, z, shadows, name: `vantaa ${key}`, ...o }));
        const near = make(name, { within: d }), far = make(name.replace('face', 'facefar'), { beyond: d });
        for (let k = 0; k < near.length; k++) far[k].geometry.boundingSphere = near[k].geometry.boundingSphere;
        group.add(...near, ...far);
      }
      const B = listsOf();
      for (const [x, z, turn, size, which] of ROCKS.stones) B.put(`boulder${which}`, x, z, turn, size, 0.12 * size);
      yield* set(R, B, { within: 260, d: 45, far: (n) => `boulderfar${n.charCodeAt(7) & 1}` });
    }
    // ---- the lawn's own blades along both borders, from the tarmac or a kerb's back out; none on what is paved or gravel
    if (RICH_LOOK) {
      const hard = [...Object.entries(GROUND.paved).filter(([k]) => k !== 'circuit').map(([, r]) => r[0]), ...Object.values(GROUND.gravel)], back = { 1: new Float32Array(N), '-1': new Float32Array(N) };
      for (const s of [1, -1]) for (let i = 0; i < N; i++) { const [x, z] = border(i, s), t = tarmacEdge(i, s); back[s][i] = Math.sqrt((t[0] - x) ** 2 + (t[1] - z) ** 2) + 0.05; }
      for (const K of KERBS) for (let i = Math.floor(K.from); i <= Math.ceil(K.to); i++) back[K.side][((i % N) + N) % N] = Math.max(back[K.side][((i % N) + N) % N], K.ends + 0.08);
      for (const [s, a, b, , d1] of THINGS.pavers) for (let i = a - 1; i <= b + 1; i++) back[s][i] = d1 + 0.1;
      yield* tallGrass(group, world, { P, HW, NORM: P.map((p, i) => [NX[i], NZ[i]]), N }, (side, s) => back[side][((Math.round(s) % N) + N) % N], {
        phone, thin: 0.8, pic: GRASS_PIC, tone: 1, tip: 0.8, tall: 0.95, tint: [0.3, 0.56, 0.13, 0.65], own: true, bandOk: (x, z) => find(x, z).out > 0 && !hard.some((r) => inRing(r, x, z)) });
    }
    done = true;
  }
  return {
    group, halo, tyres,
    info: () => ({ built, done, tyres: tyres.list.length, runs: tyres.runs.length }),
    // the tyres sliding and ringing, each frame after the car has moved
    tick(car, dt, sound, own) { if (near(car)) tyres.tick(car, dt, sound, own); },
    mend() { tyres.mend(); },
    update(car) {
      if (!car || !near(car)) return;
      halo.update(car.x, car.z);
      if (built) return;
      const there = () => world.ready(P[0][0], P[0][1]) && world.ready(P[640][0], P[640][1]);
      if (!there()) return;
      built = true;
      jobs.add(build, 'vantaa kart track', there);
    },
  };
}
const near = (car) => Math.abs(car.x - CENTRE[0]) < NEAR && Math.abs(car.z - CENTRE[1]) < NEAR;
export const vantaaHalf = half;
