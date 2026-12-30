// Tapa's autocross track (a Tallinn page with the town joined to its map, src/city.js TAPA; Martin 23 Dec 2026: "recreate the 2023 autokross
// tapa etapp track, its layout, the look and feel of the whole track with all the details ... and modeled in blender ... do
// not add people"). The ground itself (its real heights, the clay, the banks, what a wheel is on) is in the map's squares
// (tools/tapa/cross/); here is what stands on it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby, still } from '../../still.js';
import { askBake, bakedCopies, bakedMesh, bakedModels } from './bake.js';
import { flatPaint } from './culture.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { CLAY, DATA, RICH_TALLINN } from '../../city.js';
import { tapaTyres } from './tapatyres.js';
import { drawnBy, tapaClay } from './tapaclay.js';
import GROOVE from './tapagroove.json';
import { createTapaClods } from './tapaclods.js';
import { createTape } from '../../race/tape.js';
import { createRxHalo } from '../prn/rxhalo.js';
import { paintScale } from '../paintscale.js';
import TX from '../../race/tapacross.json';
import YARD from '../../race/tapapaddock.json';

const P = TX.pts, N = P.length;
export const CENTRE = [13350, 3450];
const NEAR = 700;                                     // m from the middle: built as the car comes this near (the track is 0.5 km across)

// ---- where a point is by the course: its nearest middle point, how far to the left of it and how far past the nearer
// border (m, <= 0 inside); -1 where the course is over 16 m off
const CELL = 8, grid = new Map(), key = (c, r) => c * 100003 + r;
export const NX = new Float32Array(N), NZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
for (let i = 0; i < N; i++) {
  const p = P[(i + N - 1) % N], q = P[(i + 1) % N], l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) || 1;
  NX[i] = (q[1] - p[1]) / l; NZ[i] = -(q[0] - p[0]) / l;                // (to the left)
  WL[i] = Math.sqrt((TX.L[i][0] - P[i][0]) ** 2 + (TX.L[i][1] - P[i][1]) ** 2);
  WR[i] = Math.sqrt((TX.R[i][0] - P[i][0]) ** 2 + (TX.R[i][1] - P[i][1]) ** 2);
  const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
  for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
}
const near = { i: -1, off: 0, out: 0 };
export function find(x, z) {
  near.i = -1;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  let best = Infinity, bi = -1;
  for (let j = 0; j < a.length; j++) { const i = a[j], dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
  near.i = bi; near.off = off; near.out = off >= 0 ? off - WL[bi] : -off - WR[bi];
  return near;
}

// a place by the lap: m metres along it, off to the left of its middle (- right): [x, z, the way along (x, z)]
export function at(m, off) {
  const k = Math.floor(m), f = m - k, i = ((k % N) + N) % N, j = (i + 1) % N, nx = NX[i] + (NX[j] - NX[i]) * f, nz = NZ[i] + (NZ[j] - NZ[i]) * f, l = Math.sqrt(nx * nx + nz * nz) || 1;
  return [P[i][0] + (P[j][0] - P[i][0]) * f + (nx / l) * off, P[i][1] + (P[j][1] - P[i][1]) * f + (nz / l) * off, -nz / l, nx / l];
}
const ZERO = new Float32Array(N);
const half = (m, side) => { const i = ((Math.round(m) % N) + N) % N; return side > 0 ? WL[i] : WR[i]; };

// ---- what stands by it: [model, m, off, turned from facing the cars that come, size]
const FACE = [
  ['finis', 191, 11.4, 0.15], ['lap3', 186.2, 10.6, 0.1], ['lap2', 187.3, 10.7, 0.1], ['lap1', 188.4, 10.8, 0.1],
  ['banner1', 160, 12.6, 1.25], ['banner2', 166.4, 13.2, 1.3], ['banner3', 206, 12.8, 1.2], ['banner1', 212, 12.9, 1.05], ['banner2', 1190, 11.6, 1.2], ['banner2', 474, 11.5, 0.9], ['banner1', 480.6, 11.5, 0.7],
  ['start', 100, 13.4, 0.2], ['tapa', 247, 12.4, 0.5], ['drum', 14, 13.5, 1.2], ['pipe', 1229.5, -15.4, 1.75],
];
// (red and white plastic across the mouths of the lanes the 2023 stage did not use, and at the west corner: his video of the trucks going round it)
const BARRIERS = [[843.5, 11.2, 0], [848.2, 11.6, 0], [853.6, 10.9, 0], [896.5, 7.8, 1], [899, 8, 0], [901.5, 8, 1], [263, -10.6, 0], [265, -10.8, 1], [1024.4, -9.6, 0], [1165, -8.2, 1], [1167.2, -8.4, 0]];
const MARKERS = [[36, -7.4], [44, -7.4], [52, -7.6], [208, -9.8], [222, -10.4], [238, -9.6], [344, -9.2], [356, -9], [490, -8.6], [503, -8.6], [527, 8], [536, 8.2], [820, -7.4], [836, -8.2], [852, -7.8], [864, -7.2], [914, -6.8], [926, -6.8], [1196, -9], [1212, -9], [1340, 7], [1352, 7.2], [1396, -8]];
const HEAPS = [['heap2', 729.5, -11.6], ['heap1', 733.5, -12.6], ['heap2', 738, -12.2], ['heap3', 742.6, -13], ['heap1', 789.6, -11.4], ['heap3', 775.4, -11.6], ['heap2', 1210.5, -11.4], ['heap3', 1206, -11.8], ['heap1', 1276, -10.6],
  ['heap3', 431, -13.6], ['heap1', 515, -13.4], ['heap3', 1110.6, -12.6], ['heap2', 716, -14.4], ['heap1', 976.6, -10.8], ['heap3', 998.4, -14.2], ['heap1', 555, -11.4], ['heap3', 1188, 9.6], ['heap1', 984.4, 10.4], ['heap3', 625, 9.4]];
// (the stage's red and white tape: along the banks people watched from, and across the lanes not driven; off m from the middle)
const TAPES = [
  [[112, 17], [126, 17.5], [140, 16.5], [152, 16], [170, 15.4], [183, 15]], [[198, 15.5], [214, 16], [230, 16], [246, 15.6], [258, 15.4]],
  [[284, 14], [300, 13.4], [318, 13.6], [334, 14.4]], [[216, -12], [226, -12.6], [235, -12]], [[770, -11.4], [776, -17]], [[1094, -9.6], [1104, -10.4]], [[1118, -10.6], [1127, -9.4]],
  [[908, 11.4], [926, 11.6], [944, 11], [962, 11.4]], [[1288, 10], [1304, 10], [1320, 10.4], [1336, 11]],
];
// the pond at the infield's top: its outline and how high its water stands
const POND = { y: 44.45, ring: [[13486.3, 3290.4], [13493, 3287.6], [13500.8, 3284.6], [13505.6, 3282.7], [13506.4, 3287], [13506, 3292.9], [13498.8, 3293.3], [13495, 3297.7], [13489.2, 3296.2], [13485.4, 3294.4]] };      // (tools/tapa/cross/ground.py)
const GRASS_PIC = { url: `${DATA}tapa-grass.jpg`, x0: 13100, z0: 3230, res: 1 };       // (tools/tapa/cross/green.py)
const FEATHERS = [[197, 13, 0x23242b], [202.4, 13.2, 0xe59ac0], [218.6, 13.6, 0x23242b], [224, 13.8, 0x7fd0da], [212, -11.8, 0x23242b], [146, 12.2, 0x23242b], [140, 12.4, 0xe8c95a]];

export const tapaSolids = () => YARD.solids.map(([x, z, yaw, hx, hz]) => ({ x, z, yaw, hx, hz }));

// before the map squares load (main.js): no tree or bush of the map's on the course or its start straight
export function tapaWorld(world) {
  const C = TX.corridor.pts;
  world.addClearing({ bushes: true, test: (x, z) => {
    if (x < 13100 || x > 13668 || z < 3230 || z > 3690) return false;
    if (x > 13588 && z > 3449 && z < 3514 && (x < 13657 || z > 3476)) return true;        // (the paddock's grass)
    const w = find(x, z);
    if (w.i >= 0 && w.out < 3.5) return true;
    for (let k = 0; k < C.length; k++) if ((x - C[k][0]) ** 2 + (z - C[k][1]) ** 2 < 144) return true;
    return false;
  } });
  world.addSolids(tapaSolids());
  if (CLAY) {                                                       // (where a tyre leaves its mark in the clay, src/skidmarks.js; and how packed everybody's line has it there already)
    world.shaleAt = (x, z) => { if (x < 13100 || x > 13668 || z < 3230 || z > 3690) return false; const w = find(x, z); return w.i >= 0 && w.out < 0.3; };
    world.wornAt = (x, z) => { const w = find(x, z); if (w.i < 0) return 0; const d = Math.abs(w.off + GROOVE.right[w.i]); return d < 1.2 ? 1 : d > 2.8 ? 0 : (2.8 - d) / 1.6; };
  }
}

// the feathers' sails: cloth on Blender's bent rods, waving in the wind from the clock (one mesh, one program)
const U = { uAir: { value: 0 } }, clock = () => { U.uAir.value = performance.now() / 1000; };
const WIND = [0.927, 0.375];
function sails(list, h) {
  const k = paintScale(), c = document.createElement('canvas'), W = Math.round(128 * k), H = Math.round(512 * k);
  c.width = W * 2; c.height = H;
  const g = c.getContext('2d');
  ['TAPA', 'AUTOKROSS'].forEach((t, i) => {
    g.fillStyle = '#fff'; g.fillRect(i * W, 0, W, H);
    for (let y = 0; y < H; y += 4) { g.fillStyle = `rgba(60,50,90,${0.03 + 0.05 * Math.sin(y * 0.09) ** 2})`; g.fillRect(i * W, y, W, 4); }
    g.save(); g.translate((i + 0.5) * W, H * 0.5); g.rotate(-Math.PI / 2); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.globalCompositeOperation = 'source-over';
    g.fillStyle = 'rgba(0,0,0,0.55)'; g.font = `900 ${Math.round((i ? 0.44 : 0.7) * W)}px "Arial Black", Arial, sans-serif`; g.fillText(t, 0, 0, H * 0.84); g.restore();
  });
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4;
  const pos = [], nor = [], uv = [], col = [], wave = [], idx = [], C = new THREE.Color(), NU = 4, NV = 12;
  list.forEach(([x, z, hex], q) => {
    const o0 = pos.length / 3, y0 = h(x, z), dir = WIND;
    C.setHex(hex);
    for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) {
      const v = j / NV, f = i / NU, up = 0.95 + 3.95 * v, rod = v < 0.45 ? 0 : 0.7 * ((v - 0.45) / 0.55) ** 2.4, wide = 0.72 * (1 - 0.72 * v ** 3) * (0.75 + 0.25 * Math.min(1, v * 5));
      const a = rod + (wide - (v > 0.8 ? rod * 0.25 : 0)) * f;
      pos.push(x + dir[0] * a, y0 + up - 0.12 * f * (1 - v), z + dir[1] * a); nor.push(-dir[1], 0, dir[0]); uv.push(((q % 2) + 0.03 + 0.94 * f) / 2, v); col.push(C.r, C.g, C.b); wave.push(f, f * 0.4 + v * 0.8, (q * 0.37) % 1);
      if (i < NU && j < NV) { const o = o0 + j * (NU + 1) + i; idx.push(o, o + 1, o + NU + 2, o, o + NU + 2, o + NU + 1); }
    }
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setAttribute('aWave', new THREE.Float32BufferAttribute(wave, 3)); geo.setIndex(idx); geo.computeBoundingSphere();
  const mat = new THREE.MeshLambertMaterial({ map, vertexColors: true, side: THREE.DoubleSide }), prev = mat.onBeforeCompile;
  mat.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uAir = U.uAir;
    s.vertexShader = `attribute vec3 aWave;\nuniform float uAir;\n${s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
  float wvA = aWave.y * 7.0 - uAir * 5.0 + aWave.z * 40.0;
  transformed += normal * aWave.x * (0.1 * sin(wvA) + 0.04 * sin(wvA * 2.3 + uAir * 3.1));`)}`;
  };
  mat.customProgramCacheKey = () => 'tapa-sails';
  const m = new THREE.Mesh(geo, mat);
  m.name = 'tapa sails'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.onBeforeRender = clock;
  return m;
}

export function createTapaCross(scene, world, { shadows = true, phone = false, water = null, renderer = null, fine = false, sun = null } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'tapa autocross';
  scene.add(group);
  // the glowing lines along both borders, as low as the supermoto loop's (src/world/prn/rxhalo.js; main.js sets when they show).
  // No other lap crosses this one, so there is no circuit to keep them off
  const halo = createRxHalo(scene, world, { course: TX, circuit: { pts: [], hw: [] }, name: 'tapa halo', band: 0.45, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.6, smooth: 1, edge: 1.5 });
  const h = (x, z) => world.heightAt(x, z), tapes = [];
  const there = () => world.ready(P[0][0], P[0][1]) && world.ready(P[840][0], P[840][1]);
  let built = false, done = false, tyres = null, last = 0, clods = null;
  function* build() {
    askBake('tapacross'); askBake('tapapaddock');
    tyres = tapaTyres(world, at, half);
    yield;
    if (CLAY) {
      const clay = yield* tapaClay(group, world, { at, half, phone, fine, renderer });
      if (clay) jobs.add(clay.sharpen, 'tapa clay, fine');
    }
    // (its loose clods, once the rest stands)
    clods = createTapaClods({ world, phone, sun, P, at, half, h: CLAY && phone ? drawnBy(world) : h, may: (x, z) => find(x, z).i >= 0 && near.out < 0.6 });
    const M = yield* bakedModels('tapacross');
    if (!M) { done = true; return; }
    yield* tyres.build(group, M, { shadows, phone });
    // ---- boards, posts, barriers, heaps of sand, stones: copies of Blender's, a list a model
    const lists = new Map(), put = (name, x, y, z, yaw, c, k = 1) => { let l = lists.get(name); if (!l) lists.set(name, (l = [])); l.push([x, y, z, yaw, c, k]); };
    for (const [name, m, off, turn, k = 1] of FACE) { const [x, z, tx, tz] = at(m, off); put(name, x, h(x, z), z, Math.atan2(-tx, -tz) + turn, undefined, k); }
    const RED = new THREE.Color(0xb8483f), PALE = new THREE.Color(0xe4e1da);
    for (const [m, off, white] of BARRIERS) { const [x, z, tx, tz] = at(m, off); put('barrier', x, h(x, z) - 0.02, z, Math.atan2(-tz, tx) + 0.35 * Math.sin(m), white ? PALE : RED); }
    for (const [m, off] of MARKERS) { const [x, z] = at(m, off); put('marker', x, h(x, z), z, m); }
    for (const [name, m, off] of HEAPS) { const [x, z] = at(m, off); put(name, x, Math.min(h(x, z), h(x + 1, z), h(x - 1, z), h(x, z + 1), h(x, z - 1)) + 0.04, z, m * 1.7); }
    { const [x, z] = at(191, 9.6); put('flagstand', x, h(x, z) - 0.05, z, 0.4); }
    { const [x, z] = at(871, 9.2); put('slabstone', x, h(x, z) - 0.05, z, 0.8); }
    // (limestone rubble the scrapers left along the banks: on their outer side, more where the pit's wall is near)
    for (let k = 0; k < 74; k++) {
      const m = 7 + k * 19.1, side = Math.sin(k * 2.3) > 0 ? 1 : -1, w = half(m, side), [x, z] = at(m, side * (w + 2.6 + 3.8 * Math.abs(Math.sin(k * 5.7))));
      if (find(x, z).i < 0 || near.out < 1.6) continue;
      put(k % 3 ? 'blocks1' : 'blocks2', x, h(x, z), z, k * 2.1, undefined, 0.7 + 0.6 * Math.abs(Math.sin(k * 3.1)));
    }
    for (const [m, off] of FEATHERS) { const [x, z] = at(m, off); put('feather', x, h(x, z), z, Math.atan2(-WIND[1], WIND[0])); }
    yield;
    const SEEN = { barrier: 240, finis: 260, banner1: 260, banner2: 260, banner3: 260, feather: 240, heap1: 220, heap2: 260, heap3: 180, drum: 300, blocks1: 70, blocks2: 60, marker: 130 };
    for (const [name, l] of lists) {
      if (!M[name]) continue;
      // (things that stand all round the lap: a piece for each part of it, so what is behind is left out)
      const cells = new Map();
      for (const e of l) { const k = `${Math.floor(e[0] / 90)} ${Math.floor(e[2] / 90)}`; let c = cells.get(k); if (!c) cells.set(k, (c = [])); c.push(e); }
      for (const c of cells.values()) for (const m of bakedCopies(M[name], c, { shadows: shadows && !name.startsWith('blocks'), within: (SEEN[name] || 120) * (phone ? 0.6 : 1), name: `tapa ${name}` })) group.add(m);
      if (jobs.late()) yield;
    }
    // ---- the sails, the finish's pale line across the clay, the tapes
    const s = sails(FEATHERS.map(([m, off, c]) => { const [x, z] = at(m, off); return [x, z, c]; }), h);
    s.userData.within = phone ? 90 : 240; group.add(s);
    jobs.upload(s.material.map);
    yield;
    const paint = flatPaint(h, 0.02), a = at(191, half(191, 1) - 1.2), b = at(191, -half(191, -1) + 1.2), T = [a[2] * 0.19, a[3] * 0.19];
    for (let k = 0; k < 24; k++) {
      const p = (t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], u = p(k / 24), v = p((k + 1) / 24), w = Math.abs((k + 0.5) / 12 - 1), hex = [0xcfc4ab, 0xd9cfb8, 0xc2b597][k % 3];
      if (w < 0.62 && k % 2 && k % 5) continue;           // (worn through where the wheels go)
      paint.quad([u[0] - T[0], u[1] - T[1]], [v[0] - T[0], v[1] - T[1]], [v[0] + T[0], v[1] + T[1]], [u[0] + T[0], u[1] + T[1]], hex, 2);
    }
    const line = paint.mesh(); line.name = 'tapa line'; line.userData.within = 90; group.add(line);
    for (const L of TAPES) {
      const g = still(new THREE.Group()), pts = [];
      for (let k = 0; k + 1 < L.length; k++) for (let e = L[k][0]; e < L[k + 1][0]; e += 1) { const t = (e - L[k][0]) / (L[k + 1][0] - L[k][0]), [x, z] = at(e, L[k][1] + (L[k + 1][1] - L[k][1]) * t); pts.push([x, z]); }
      const [x, z] = at(...L[L.length - 1]); pts.push([x, z]);
      const t = createTape({ world, group: g, step: 4.5, stick: 1.05, tie: 0.9, wide: 0.075, cull: true });
      t.build([pts], () => true); tapes.push(t); group.add(g);
      yield;
    }
    if (water) {
      // (a stride wider than its outline: the bank covers what is too much)
      const cx = 13496.5, cz = 3290.6, geo = new THREE.ShapeGeometry(new THREE.Shape(POND.ring.map(([x, z]) => new THREE.Vector2(cx + (x - cx) * 1.2, -cz - (z - cz) * 1.3)))).rotateX(-Math.PI / 2).translate(0, POND.y, 0), p = geo.attributes.position, uv = geo.attributes.uv;
      for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i), p.getZ(i));                  // (its ripples in metres)
      water(geo, POND.y).userData.within = phone ? 200 : 500;
    }
    // ---- rough grass along both borders, from where the sand ends (the plants over it: src/world/prn/greens.js, the kind PIT)
    if (RICH_TALLINN) yield* tallGrass(group, world, { P, HW: ZERO, NORM: P.map((p, i) => [NX[i], NZ[i]]), N }, (side, s) => half(s, side) + 0.7, { phone, thin: 0.85, pic: GRASS_PIC, tone: 0.95, tip: 0.7, blades: 9, tall: 2.3, tint: [0.36, 0.56, 0.14, 0.5], own: true });
    // ---- the paddock on the grass by the concrete slab
    const Y = yield* bakedModels('tapapaddock');
    if (Y) for (const [name, within] of [['paddock', phone ? 150 : 420], ['small', phone ? 60 : 130]]) for (const { part, geo } of Y[name]) { group.add(bakedMesh(part, geo, { x: YARD.at[0], y: YARD.at[1], z: YARD.at[2], shadows, within, name: `tapa ${name}` })); yield; }
    jobs.add(function* () { yield* clods.build(group); }, 'tapa clods', there);
    done = true;
  }
  return {
    group,
    halo,
    info: () => ({ built, done, tyres: tyres?.list.length, runs: tyres?.runs.length }),
    tyres: () => tyres,
    clods: () => clods?.info(),
    // once a frame: round whom, our own car or null, the time, the other cars (tapaclods.js)
    drive(round, own, dt, others) { if (done && round && Math.abs(round.x - CENTRE[0]) < NEAR && Math.abs(round.z - CENTRE[1]) < NEAR) clods?.drive(round, own, dt, others); },
    update(car) {
      if (!car) return;
      if (Math.abs(car.x - CENTRE[0]) < NEAR && Math.abs(car.z - CENTRE[1]) < NEAR) halo.update(car.x, car.z);
      if (built) {
        if (Math.abs(car.x - CENTRE[0]) > NEAR || Math.abs(car.z - CENTRE[1]) > NEAR) return;
        tyres?.update(car);
        const now = performance.now(), dt = Math.min(0.05, (now - (last || now)) / 1000);
        last = now;
        for (let k = 0; k < tapes.length; k++) {
          const t = tapes[k];
          if (!t.built) continue;
          const c = t.centre, dx = car.x - c[0], dz = car.z - c[1];
          if (t.dirty && dx * dx + dz * dz > (c[2] + 300) * (c[2] + 300)) t.reset();
          t.update(car, dt);
        }
        return;
      }
      if (Math.abs(car.x - CENTRE[0]) > NEAR || Math.abs(car.z - CENTRE[1]) > NEAR) return;
      if (!there()) return;
      built = true;
      jobs.add(build, 'tapa autocross', there);
    },
  };
}
