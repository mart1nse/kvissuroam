// The Biķernieki speedway (?riga=1&city=riga; Martin, 27 Dec 2026: "build also the speedway track. go frame by frame and all in blender"): the
// 383 m oval of red shale beside the circuit's start straight, as it stands on the evening of a big meeting: eight steel stands behind the fence
// with their netting, the air cushions round the bends, the start gate with its tapes, a stage and rows of lamps on the grass. Its ground is in the
// map's squares 13_-2 and 13_-1, its course src/race/speedway.json; what stands where is speedway-plan.json, what it looks like Blender's
// (tools/riga/speedway/README.md). Nobody stands there: no people, his rule for tracks.
//
// Light by its making: every bay, stand and thing has a fine form near the car and a plain one past that, merged or copies, two drawings a part;
// nothing of it is asked for before the car is near, and nothing works a frame but the tapes and a cone that was hit.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { underLeaves } from '../leaftop.js';
import { keepWet } from '../wettop.js';
import { packedSteps } from '../../ktx2.js';
import { skyPics } from '../../sky/skypics.js';
import { bakedCopies, bakedLot, bakedMesh, bakedModels } from '../tln/bake.js';
import { createShelf } from '../shelf.js';
import { flatPaint } from '../tln/culture.js';
import { SURFACE } from '../data.js';
import { addSnags, snagsAlong } from '../../cars/snag.js';
import { createSpeedLoose } from './speedloose.js';
import { createRuts, RUTS } from './speedruts.js';
import SW from '../../race/speedway.json';
import PLAN from './speedway-plan.json';

// ---- where a place is by the course: the nearest of its points out of a grid of 4 m, then metres right of the middle (q)
const { pts: P, L, R } = SW, N = P.length, RX = new Float32Array(N), RZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
for (let i = 0; i < N; i++) {
  const dx = R[i][0] - L[i][0], dz = R[i][1] - L[i][1], l = Math.sqrt(dx * dx + dz * dz);
  RX[i] = dx / l; RZ[i] = dz / l;
  WL[i] = Math.sqrt((P[i][0] - L[i][0]) ** 2 + (P[i][1] - L[i][1]) ** 2); WR[i] = l - WL[i];
  x0 = Math.min(x0, R[i][0]); x1 = Math.max(x1, R[i][0]); z0 = Math.min(z0, R[i][1]); z1 = Math.max(z1, R[i][1]);
}
x0 -= 8; z0 -= 8; x1 += 8; z1 += 8;
const wrap = (i) => ((i % N) + N) % N;
const G = 4, GC = Math.ceil((x1 - x0) / G), GR = Math.ceil((z1 - z0) / G), grid = new Int16Array(GC * GR);
for (let r = 0; r < GR; r++) for (let c = 0; c < GC; c++) {
  let best = Infinity;
  for (let i = 0; i < N; i++) { const dx = P[i][0] - x0 - (c + 0.5) * G, dz = P[i][1] - z0 - (r + 0.5) * G, d = dx * dx + dz * dz; if (d < best) { best = d; grid[r * GC + c] = i; } }
}
const at = { i: -1, q: 0 };                       // (the one answer object, used again by the next call)
function find(x, z) {
  at.i = -1;
  if (x < x0 || z < z0 || x >= x1 || z >= z1) return at;
  const g = grid[Math.floor((z - z0) / G) * GC + Math.floor((x - x0) / G)];
  let best = Infinity, i = g;
  for (let k = g - 5; k <= g + 5; k++) { const j = k < 0 ? k + N : k >= N ? k - N : k, dx = x - P[j][0], dz = z - P[j][1], d = dx * dx + dz * dz; if (d < best) { best = d; i = j; } }
  at.i = i; at.q = (x - P[i][0]) * RX[i] + (z - P[i][1]) * RZ[i];
  return at;
}
// (metres past the shale: over 0 on the grass inside or behind the fence)
const outOf = (f) => (f.q < 0 ? -f.q - WL[f.i] : f.q - WR[f.i]);
const inside = (x, z) => { const f = find(x, z); return f.i >= 0 && f.q < WR[f.i] + 0.5; };
const FENCE_SCRUB = 0.2;                          // what the fence takes of a car's speed while it leans on it (Helsinki Thunder's, src/world/hel/thunderplan.js), with ends that stand 10 cm out of it and throw a car round: riding it round a bend never pays

// The bays that were put together badly, one every FENCE_GAP m: from its middle on the next length stands 10 cm out of the one before it (`airb1` ... `brdb2` of speedthings.py), and
// that edge catches whoever rides the fence (src/cars/snag.js; Martin, 30 Dec 2026: "almost like usual, but with some irregularity due to how the people put them together").
// Always at a bay's middle: at the joint of two a car could stick between them. `bad`: bay -> its model.
const FENCE_GAP = 12, bad = new Map();
const fenceSnags = () => {
  const F = PLAN.solids.filter((s) => s[6]), out = [];
  for (const g of snagsAlong(F.map(([x, z, yaw, hx, hz]) => ({ x, z, yaw, hx, hz, ox: -Math.sin(yaw), oz: -Math.cos(yaw) })), FENCE_GAP)) {
    let best = Infinity, i = -1;
    F.forEach(([x, z], j) => { const d = (x - g.x) ** 2 + (z - g.z) ** 2; if (d < best && PLAN.bays[j][0] !== 'airend') { best = d; i = j; } });
    if (bad.has(i)) continue;
    const [x, z, yaw, , hz] = F[i];
    bad.set(i, `${PLAN.bays[i][0].slice(0, 3)}b${1 + (out.length % 2)}`);
    out.push({ x: x - Math.sin(yaw) * hz, z: z - Math.cos(yaw) * hz, nx: -Math.sin(yaw), nz: -Math.cos(yaw) });
  }
  return out;
};

// (a phone's half as fine)
async function picture(file, wide, high, phone) {
  try {
    const r = await fetch(`${import.meta.env.BASE_URL}data/riga/bake/${file}`);
    if (!r.ok) throw new Error(`${r.status}`);
    const map = new THREE.Texture(await createImageBitmap(await r.blob(), phone ? { resizeWidth: wide / 2, resizeHeight: high / 2, resizeQuality: 'high' } : undefined));
    map.wrapS = map.wrapT = THREE.RepeatWrapping; map.anisotropy = phone ? 2 : 8; map.name = file.split('.')[0].replace('-', ' '); map.needsUpdate = true;
    return map;
  } catch (e) { console.warn(file, e?.message || e); return null; }
}
// What the cars and riders have made of it (tools/riga/speedway/blender/worn.py; `&swworn=0` without): the light on the ruts and ridges, how packed the ground is and how
// much lies loose, over the whole lap in one picture. The shale's own picture says where within a few centimetres the one gives way to the other, so an edge is grains, not a blur;
// packed shale is darker, damper and smooth, what is thrown out paler and coarse (the same picture read again, larger, where it lies).
const WORN = !/[?&]swworn=0/.test(globalThis.location?.search || ''), WORN_OUT = 16;
const ruts = WORN && RUTS ? createRuts({ find, L, RX, RZ, WL, WR }) : null;                                     // (its ruts and ridges under the wheels: speedruts.js)
// A computer reads the light and the packed ground from a picture four times as fine across and twice along once that is in (FINE, below; Martin, the same evening: "looks a bit
// soft and low resolution when more far away ... on computers if there is room, then perhaps indeed make it sharper"): `sharp` is the soft picture until then, whose first two channels are the same.
// And the white line is in the shale, not a strip laid on it, and the shale goes on inside it (`verge`: the same material on a rim of its own; Martin, 30 Dec 2026, of a still of the
// inside of a bend: "the transition to the inside corner around the white line ... should perhaps be more unified"): a hand wide, dusty, buried here and there, as wide as it is in every dot, so it does not blink.
const LINE = [0.03, 0.18];                        // (m out from the inner edge)
function wornShale(m, worn, turns, phone, sharp, verge = false) {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uWorn = { value: worn }; sh.uniforms.uSharp = sharp;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D uWorn;${phone ? '' : '\nuniform sampler2D uSharp;'}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      {
        vec2 at = vec2(vMapUv.x / ${turns.toFixed(1)}, ${verge ? 'abs(vMapUv.y)' : 'vMapUv.y'} * ${(TILE / WORN_OUT).toFixed(4)});
        vec3 w = texture2D(uWorn, at).rgb;${phone ? '' : `
        w.rg = texture2D(uSharp, at).rg;`}${verge ? `
        float away = clamp(-vMapUv.y * ${(TILE / 0.9).toFixed(3)}, 0.0, 1.0);
        w = mix(w, vec3(0.5, 0.0, 0.34), away);` : ''}
        float t = sampledDiffuseColor.g / 0.52;
        float lo = smoothstep(0.24, 0.62, w.b + 0.30 * (t - 1.0));
        float pk = smoothstep(0.08, 0.78, w.g - 0.16 * (t - 1.0)) * (1.0 - lo);
        ${phone ? 'float big = 1.0 + 0.5 * (t - 1.0);' : 'float big = 1.0; if (lo > 0.0) big = 1.0 + 1.5 * (texture2D(map, vMapUv.yx * 1.63).g / 0.52 - 1.0);'}
        diffuseColor.rgb *= mix(1.0, 1.0 / max(t, 0.4), 0.55 * pk);
        diffuseColor.rgb *= mix(vec3(1.0), vec3(0.65, 0.585, 0.52), pk) * mix(vec3(1.0), vec3(1.13, 1.105, 1.065) * big, lo);
        diffuseColor.rgb *= clamp(mix(1.0, 2.0 * w.r, 0.76), 0.54, 1.5);${verge ? `
        diffuseColor.a = smoothstep(0.30, 0.62, diffuseColor.a + 0.45 * (t - 1.0));` : `
        float q = vMapUv.y * ${TILE.toFixed(1)}, dot_ = max(fwidth(q), 0.004);
        float line = (clamp(q + 0.5 * dot_, ${LINE[0]}, ${LINE[1]}) - clamp(q - 0.5 * dot_, ${LINE[0]}, ${LINE[1]})) / dot_;
        if (line > 0.0) {
          float lies = textureLod(map, vec2(vMapUv.x * 0.37, 0.31), 2.0).g / 0.52 - 1.0;
          line *= 0.9 - 0.78 * smoothstep(-0.12, 0.34, 0.9 * lies + 0.35 * w.b + 0.55 * (t - 1.0));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.62, 0.59, 0.55) * (0.82 + 0.18 * t), line);
        }`}
      }`);
  };
  m.customProgramCacheKey = () => `speedway worn ${turns} ${phone} ${verge}`;
}

// the shale's top as it is drawn, for what lies on it (its glowing edges: src/cities/riga.js), and whether its ruts are in yet
export const shaleTop = (world) => (x, z) => world.heightAt(x, z) + (ruts ? ruts.even(x, z) - ruts.at(x, z) : 0);
export const shaleKnown = () => !ruts || ruts.here || ruts.gone;

// ---- before the map squares load (src/world/riga/world.js)
export function speedWorld(world) {
  const v = world.vectors, ring = { outer: R, holes: [L.slice().reverse()] };
  // (shale to the wheels; its look is the ground picture's own, tools/riga/speedway/paint.py, so no gravel or tarmac is painted over it)
  (v.areas ||= []).push({ t: 2, ...ring });
  (v.overPaint ||= []).push({ outer: R, holes: [], cover: '#000' });
  const was = v.markSkip;
  v.markSkip = (x, z, level) => inside(x, z) || (was ? was(x, z, level) : false);
  v.markSkip.baked = true;
  world.addClearing({ bushes: true, test: (x, z) => { const f = find(x, z); return f.i >= 0 && f.q < WR[f.i] + 1.5; } });
  // what each wheel is on, to the centimetre: shale from the white strip's inner side to the fence, the grass inside it
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    if (x >= x0 && x < x1 && z >= z0 && z < z1) {
      const f = find(x, z);
      if (f.i >= 0 && f.q < WR[f.i] + 0.3 && (y === undefined || y - this.heightAt(x, z) < 0.9)) return f.q > -WL[f.i] - 0.1 ? SURFACE.GRAVEL : SURFACE.GRASS;
    }
    return mapAt.call(this, x, z, y);
  };
  world.surfaceAt.map = mapAt.map || ((x, z, y) => mapAt.call(world, x, z, y));
  world.addSolids(PLAN.solids.map(([x, z, yaw, hx, hz, tall, fence]) => ({ x, z, yaw, hx, hz, tall, ...(fence ? { scrub: FENCE_SCRUB } : {}) })));
  if (ruts) world.addBump({ x0, z0, x1, z1, noKerb: true, clearOf: () => true, at: ruts.at });
  if (WORN) world.shaleAt = (x, z) => { if (x < x0 || x >= x1 || z < z0 || z >= z1) return false; const f = find(x, z); return f.i >= 0 && f.q > -WL[f.i] && f.q < WR[f.i]; };      // (where a tyre leaves a track like the worn ones: src/skidmarks.js)
  addSnags(world, fenceSnags());                  // (and the ends that catch whoever rides it: src/cars/snag.js)
  world.wallSwing = true;                         // (and a hard hit throws the car off and round: only at what says `scrub`, so here alone in Riga)
}

// ---- how near its fine form, how far any of it (m); what is not here goes by squares of ground. KEPT: a good computer keeps the stands fine from anywhere on the oval (Martin, 30 Dec 2026:
// "th egrandstand detail can perhaps in good computers be kept an dnot built in and out every lap")
const REACH = { van: [32, 400], vanopen: [32, 400], st: [70, 900], temp: [60, 600], mast: [60, 900], stage: [55, 500], tent: [45, 400] }, KEPT = { st: [270, 900], temp: [270, 600], mast: [120, 900] }, SMALL = [38, 260], SQUARE = 50;
const NET_UP = 0.02, TILE = 4;                    // (m the net lies over its own heights; m the shale's picture covers)
const SW_BENDS = [[80, 215], [262, 397]];         // (course points of the two bends, as src/race/speedwayrules.js)
const TAPE_UP = 2.6, TAPE_V = 14;                 // the tapes' way up the posts (m), and how fast they fly

export function createSpeedway(scene, world, { shadows = true, phone = false, sun = null, renderer = null, fine = false } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'speedway';
  scene.add(group);
  // the ground as it was measured, and the shale's top as it is drawn: the ruts evened over its own corners' distance, never under the map's ground
  const h = (x, z) => world.heightAt(x, z) - (ruts ? ruts.at(x, z) : 0), top = (x, z) => h(x, z) + (ruts ? ruts.even(x, z) : 0), f = phone ? 0.6 : 1;
  const reach = fine ? { ...REACH, ...KEPT } : REACH;
  const sharp = { value: null };                 // (what the shale's program reads its light and packed ground from: wornShale)
  let built = false, done = false, tape = null, tapeY = 0, tapeV = 0, cones = null, flying = 0;

  const loose = WORN ? createSpeedLoose({ world, phone, sun, may: (x, z) => { const w = find(x, z); return w.i >= 0 && w.q > -WL[w.i] && w.q < WR[w.i] - 0.1; },
    at: (s, q) => { const u = s * N, i = Math.floor(u) % N, j = (i + 1) % N, k = u - Math.floor(u), l = Math.min(q, WL[i] + WR[i] - 0.1); return [(L[i][0] + RX[i] * l) * (1 - k) + (L[j][0] + RX[j] * l) * k, (L[i][1] + RZ[i] * l) * (1 - k) + (L[j][1] + RZ[j] * l) * k]; } }) : null;

  // a fine lot and a plain one share a ball, so one of the two is drawn at any distance
  const share = (made) => {
    const ball = made[0].isInstancedMesh ? made[0].boundingSphere.clone() : made[0].geometry.boundingSphere.clone();
    for (const m of made) ball.union(m.isInstancedMesh ? m.boundingSphere : m.geometry.boundingSphere);
    for (const m of made) { if (m.isInstancedMesh) m.boundingSphere = ball; else m.geometry.boundingSphere = ball.clone(); if (m.userData.beyond) m.userData.casts = true; on.add(m); }
  }, on = createShelf(group, phone);              // (a phone's small lists on shared ones)
  function* build() {
    const M = yield* bakedModels('speedwaythings');
    const S = yield* bakedModels('speedwaystands');
    if (!M || !S) return;
    Object.assign(M, S);
    yield 'frame';
    if (ruts) { let in_ = false; ruts.load().then(() => { in_ = true; }); while (!in_) yield 'wait'; if (ruts.here) world.rutTug = ruts.tug; }
    yield* shale();
    yield* paint();
    yield* flag();
    // ---- the start's tapes, a piece of their own: they fly up
    const ty = h(PLAN.start.x, PLAN.start.z);
    tape = M.tape.map(({ part, geo }) => { const m = bakedMesh(part, geo, { x: PLAN.start.x, y: ty, z: PLAN.start.z, yaw: PLAN.start.yaw, shadows, within: 160 * f, name: 'speedway tapes' }); m.scale.x = PLAN.start.wide / 12; m.updateMatrix(); m.userData.y = ty; group.add(m); return m; });
    // ---- what stands once
    const lots = new Map(), row = [];
    for (const [name, x, z, yaw, up] of PLAN.things) {
      if (!M[name]) { console.warn(`speedway: no model ${name}`); continue; }
      if (name === 'cone') { row.push([x, h(x, z), z, yaw]); continue; }
      const kind = reach[name.replace(/\d+$|f$/, '')], key = kind ? `${name} ${x}` : `${Math.floor(x / SQUARE)} ${Math.floor(z / SQUARE)}`;
      let l = lots.get(key);
      if (!l) lots.set(key, (l = { reach: kind || SMALL, fine: [], far: [] }));
      const y = h(x, z) + up;
      l.fine.push([M[name], x, y, z, yaw]);
      if (M[`${name}far`]) l.far.push([M[`${name}far`], x, y, z, yaw]);
      if (jobs.late()) yield;
    }
    for (const { reach: [near, far], fine, far: plain } of lots.values()) {
      const made = yield* bakedLot(fine, { shadows: shadows && !plain.length, within: plain.length ? near * f : far * f, name: 'speedway things' });
      if (plain.length) made.push(...(yield* bakedLot(plain, { shadows, beyond: near * f, within: far, name: 'speedway far things' })));
      share(made);
      yield;
    }
    // ---- the green net pegged down over the field, modelled on the measured ground (its heights are the map's own, over y)
    const nets = [];
    for (const [name, x, z, y] of PLAN.nets) if (M[name]) nets.push([M[name], x, y + NET_UP, z, 0]);
    for (const m of yield* bakedLot(nets, { shadows: false, within: 420 * f, name: 'speedway nets' })) on.add(m);
    yield;
    // ---- the fence: copies of a few bays, each leaned along the ground
    // (and none stands quite in line with the next: a degree askew, a centimetre or two out or up, for the eye alone)
    const lists = new Map(), off = (i, n) => { const s = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
    for (let i = 0; i < PLAN.bays.length; i++) {
      const [was, X, Z, turn, k] = PLAN.bays[i], name = bad.get(i) || was, yaw = turn + 0.011 * off(i, 1), v = 0.012 * off(i, 2), x = X + Math.sin(turn) * v, z = Z + Math.cos(turn) * v;
      const w = ((name === 'airend' ? 1 : name.startsWith('air') ? 3 : 2.5) * k) / 2, c = Math.cos(yaw) * w, s = -Math.sin(yaw) * w, a = h(x - c, z - s), b = h(x + c, z + s);
      const e = [x, (a + b) / 2 + 0.012 * off(i, 3), z, yaw, undefined, [k, 1, 1], (b - a) / (2 * w) + 0.006 * off(i, 4)];
      for (const n of [name, `${name}far`]) if (M[n]) { const key = `${n} ${z < (z0 + z1) / 2 ? 'n' : 's'}${x < (x0 + x1) / 2 ? 'w' : 'e'}`; let l = lists.get(key); if (!l) lists.set(key, (l = [])); l.push(e); }
    }
    const quarters = new Map();
    for (const [key, list] of lists) {
      const [n, q] = key.split(' '), far = n.endsWith('far'), plain = !!M[`${n}far`];
      let l = quarters.get(q);
      if (!l) quarters.set(q, (l = []));
      l.push(...bakedCopies(M[n], list, { shadows: shadows && (far || !plain), within: far ? 500 : plain ? 45 * f : 500, beyond: far ? 45 * f : 0, name: `speedway ${n}` }));
      if (jobs.late()) yield;
    }
    for (const l of quarters.values()) { share(l); yield; }
    yield* on.flush();
    // ---- the row of cones along the grass, a car sends them flying
    if (row.length) { cones = { made: bakedCopies(M.cone, row, { shadows: false, within: 140 * f, name: 'speedway cones' }), all: row.map(([x, y, z, yaw]) => ({ x, y, z, yaw, X: x, Y: y, Z: z, vx: 0, vy: 0, vz: 0, turn: 0, spin: 0, hit: false })) }; for (const m of cones.made) { m.boundingSphere.radius += 25; group.add(m); } }
    done = true;
    if (loose) yield* loose.build(group);
    if (fine && sharp.value) sharpen();
  }
  // FINE: 8192 x 1024 of the same tracks (tools/riga/speedway/blender/worn.py fine), two channels packed by the sky pictures' worker (BC5, 11 MB on the card) and sent 2 MB a frame; the
  // soft one stands until it is all there, and stays where a card reads no such blocks
  function sharpen() {
    skyPics(`${import.meta.env.BASE_URL}data/riga/bake/speedway-worn-fine.bin`, (_, t) => {
      if (!t.isCompressedTexture) return;
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; t.name = 'speedway worn, fine'; t.needsUpdate = true;
      jobs.add(function* () { yield* packedSteps(renderer, t); yield 'frame'; sharp.value = t; }, 'speedway wear, fine');
    });
  }
  // the shale: one piece from the white strip to the fence, its picture Blender's (tools/riga/speedway/blender/shale.py), the long lines of a meeting's
  // slides and the loose stuff thrown out to the fence in its corners' colours
  function* shale() {
    let map, worn; picture('speedway-shale.jpg', 512, 512, phone).then((m) => { if (m) m.colorSpace = THREE.SRGBColorSpace; map = m; });
    if (WORN) picture('speedway-worn.webp', 4096, 256, phone).then((m) => { worn = m; }); else worn = null;
    while (map === undefined || worn === undefined) yield 'wait';
    if (map) { jobs.upload(map); yield; }
    if (worn) { jobs.upload(worn); yield; }
    const step = phone ? 2 : 1, cols = phone ? 10 : ruts?.here ? 36 : 18, rows = Math.ceil(N / step) + 1, n = rows * (cols + 1), pos = new Float32Array(n * 3), col = new Uint8Array(n * 4), uv = new Float32Array(n * 2), idx = new Uint16Array((rows - 1) * cols * 6), turns = Math.round(SW.length / TILE) / (rows - 1);
    let k = 0, t = 0;
    for (let r = 0; r < rows; r++) {
      const i = r === rows - 1 ? 0 : Math.min(N - 1, r * step), wide = WL[i] + WR[i] + 0.1;
      for (let c = 0; c <= cols; c++, k++) {
        const q = (c / cols) * wide, x = L[i][0] + RX[i] * q, z = L[i][1] + RZ[i] * q;
        pos[k * 3] = x; pos[k * 3 + 1] = h(x, z) + 0.006; pos[k * 3 + 2] = z;
        uv[k * 2] = r * turns; uv[k * 2 + 1] = q / TILE;
        tint(r === rows - 1 ? 0 : r * step, c / cols, col, k * 4, worn ? 0 : 1);
        if (r < rows - 1 && c < cols) { const a = k, b = k + cols + 1; idx[t++] = a; idx[t++] = a + 1; idx[t++] = b; idx[t++] = a + 1; idx[t++] = b + 1; idx[t++] = b; }
      }
      if (jobs.late()) yield;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals();                      // (the light on the ruts themselves is in their picture)
    if (ruts?.here) for (let i = 0; i < n; i++) { pos[i * 3 + 1] += ruts.even(pos[i * 3], pos[i * 3 + 2]); if (jobs.late()) yield; }
    g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
    yield 'frame';
    const mat = new THREE.MeshLambertMaterial({ map, vertexColors: true, polygonOffset: true, polygonOffsetFactor: -1.5, polygonOffsetUnits: -1.5 });
    if (map && worn) { sharp.value = worn; wornShale(mat, worn, turns * (rows - 1), phone, sharp); underLeaves(mat); }
    const m = new THREE.Mesh(g, mat);
    m.name = 'speedway shale'; m.userData.noOcc = true; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.ahead = true;
    group.add(m);
    if (!map || !worn) return;
    yield 'frame';
    // what the wheels have carried over the line: a rim inside it, the same shale, greyer and with weeds in it, its edge in grains and nowhere the same width
    const VC = phone ? 3 : 5, V = 3.4, vn = rows * (VC + 1), vp = new Float32Array(vn * 3), vc = new Uint8Array(vn * 4), vu = new Float32Array(vn * 2), vi = new Uint16Array((rows - 1) * VC * 6);
    k = t = 0;
    for (let r = 0; r < rows; r++) {
      const i = r === rows - 1 ? 0 : Math.min(N - 1, r * step), reach = 1.9 + 0.8 * (ridge(i / 9) + ridge(20 + i / 3.7) * 0.6);
      for (let c = 0; c <= VC; c++, k++) {
        const q = V * (c / VC) ** 1.3, x = L[i][0] - RX[i] * q, z = L[i][1] - RZ[i] * q, weed = 0.5 * Math.max(0, ridge(i / 2.3 + c * 13) + 0.15) * Math.min(1, q / 0.8), grey = Math.min(1, q / 1.6);
        vp[k * 3] = x; vp[k * 3 + 1] = h(x, z) + 0.006; vp[k * 3 + 2] = z; vu[k * 2] = r * turns; vu[k * 2 + 1] = -q / TILE;
        tint(i, 0, vc, k * 4, 0);
        const a = (vc[k * 4] + vc[k * 4 + 1] + vc[k * 4 + 2]) / 3;
        vc[k * 4] += (a - vc[k * 4]) * 0.45 * grey - 60 * weed; vc[k * 4 + 1] += (a - vc[k * 4 + 1]) * 0.45 * grey - 22 * weed; vc[k * 4 + 2] += (a - vc[k * 4 + 2]) * 0.45 * grey - 62 * weed;
        vc[k * 4 + 3] = c === VC ? 0 : 255 * Math.min(1, Math.max(0, 0.5 + (reach - q) / 1.6));
        if (r < rows - 1 && c < VC) { const a = k, b = k + VC + 1; vi[t++] = a; vi[t++] = b; vi[t++] = a + 1; vi[t++] = a + 1; vi[t++] = b; vi[t++] = b + 1; }
      }
      if (jobs.late()) yield;
    }
    const vg = new THREE.BufferGeometry();
    vg.setAttribute('position', new THREE.BufferAttribute(vp, 3)); vg.setAttribute('color', new THREE.BufferAttribute(vc, 4, true)); vg.setAttribute('uv', new THREE.BufferAttribute(vu, 2)); vg.setIndex(new THREE.BufferAttribute(vi, 1));
    vg.computeVertexNormals(); vg.computeBoundingBox(); vg.computeBoundingSphere(); vg.userData.boxed = true;
    const vm = new THREE.MeshLambertMaterial({ map, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    wornShale(vm, worn, turns * (rows - 1), phone, sharp, true); underLeaves(vm); keepWet(vm);
    const rim = new THREE.Mesh(vg, vm);
    rim.name = 'speedway rim'; rim.userData.noOcc = true; rim.receiveShadow = true; rim.matrixAutoUpdate = false; rim.userData.ahead = true; rim.renderOrder = -1;
    group.add(rim);
  }
  // the long flag of Latvia over the seats of the two stands by the start line: cloth that Blender let fall there (tools/riga/speedway/blender/flag.py)
  function* flag() {
    let b, map; const FLAG = [-14.6, 7.3, 5.4];   // (MID there)
    fetch(`${import.meta.env.BASE_URL}data/riga/bake/speedway-flag.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null).then((x) => { b = x; });
    picture('speedway-flag.webp', 2048, 512, phone).then((m) => { if (m) m.colorSpace = THREE.SRGBColorSpace; map = m; });
    while (b === undefined || map === undefined) yield 'wait';
    if (!b || !map) return;
    jobs.upload(map); yield;
    const [nu, nv] = new Uint16Array(b, 0, 2), p = new Int16Array(b, 4), n = nu * nv, S = PLAN.things.find((t) => t[0] === 'st3'), c = Math.cos(S[3]), s = Math.sin(S[3]), y0 = h(S[1], S[2]) + S[4];
    const pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), idx = new Uint16Array((nu - 1) * (nv - 1) * 6);
    for (let j = 0, k = 0, t = 0; j < nv; j++) for (let i = 0; i < nu; i++, k++) {
      const u = p[k * 3] / 500 + FLAG[0], v = p[k * 3 + 1] / 500 + FLAG[1];
      pos[k * 3] = S[1] + u * c + v * s; pos[k * 3 + 1] = y0 + p[k * 3 + 2] / 500 + FLAG[2]; pos[k * 3 + 2] = S[2] - u * s + v * c;
      uv[k * 2] = i / (nu - 1); uv[k * 2 + 1] = j / (nv - 1);
      if (i < nu - 1 && j < nv - 1) { const a = k, d = k + nu; idx[t++] = a; idx[t++] = d; idx[t++] = a + 1; idx[t++] = a + 1; idx[t++] = d; idx[t++] = d + 1; }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide }));
    m.name = 'speedway flag'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.ahead = true; m.userData.within = 900 * f;
    group.add(m);
    yield;
  }
  // (across the track v 0 at the strip, 1 at the fence; `plain` 1 without the picture of the wear: a darker groove where the bends are ridden, thrown up against the fence)
  const SAND = new THREE.Color(0xab967a).multiplyScalar(1 / 0.52), lines = new Float32Array(64).map((_, i) => Math.sin(i * 12.9898) * 43758.5453 % 1);
  const ridge = (u) => { const a = Math.floor(u), f = u - a, w = f * f * (3 - 2 * f); return lines[a & 63] * (1 - w) + lines[(a + 1) & 63] * w; };
  function tint(i, v, col, o, plain) {
    const s = (i / N) * Math.PI * 2, bend = SW_BENDS.reduce((m, [a, b]) => Math.max(m, Math.min(1, Math.max(0, Math.min(i - a, b - i) / 25))), 0), sway = 0.09 * Math.sin(s * 2 + 0.6) + 0.05 * Math.sin(s * 5 + 2);
    const ride = 0.30 + 0.22 * bend, d = (v - ride - sway) / 0.24, heap = Math.max(0, (v - 0.86) / 0.14);
    const k = 1 - plain * (0.13 * Math.exp(-d * d) - 0.10 * ridge((v + sway) * 23) - 0.05 * ridge(40 + (v - sway * 0.6) * 57) + 0.10 * heap) + 0.05 * Math.sin(s * 9 + v * 4) * (1 - heap), warm = 1 + 0.05 * ridge(20 + i / 17 + v * 3);
    col[o] = Math.min(255, Math.round(255 * SAND.r * k * warm)); col[o + 1] = Math.min(255, Math.round(255 * SAND.g * k)); col[o + 2] = Math.min(255, Math.round(255 * SAND.b * k / warm)); col[o + 3] = 255;
  }
  // the start line over the shale and the four riders' places before it
  function* paint() {
    const p = flatPaint(top, 0.012), WHITE = 0xe2ddd8;
    const F = SW.finish, dx = RZ[F], dz = -RX[F], spot = (a, q) => [P[F][0] + dx * a + RX[F] * q, P[F][1] + dz * a + RZ[F] * q];
    const bar = (a, b, q, e, n = 1) => p.quad(spot(a, q), spot(a, e), spot(b, e), spot(b, q), WHITE, n);
    bar(-0.1, 0.1, -WL[F], WR[F] - 0.1, 40);
    for (let k = 0; k <= 4; k++) { const q = -WL[F] + 0.4 + (k * (WL[F] + WR[F] - 0.9)) / 4; bar(-2.2, -0.1, q - 0.05, q + 0.05, 2); }
    const m = p.mesh();
    m.traverse((o) => { o.userData.ahead = true; });
    m.name = 'speedway lines'; m.userData.within = 220 * f;
    group.add(m);
    yield;
  }
  const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _1 = new THREE.Vector3(1, 1, 1);
  const set = (i) => { const c = cones.all[i]; _m.compose(_p.set(c.X, c.Y, c.Z), _q.setFromEuler(_e.set(c.turn, c.yaw, c.turn * 0.6)), _1); for (const im of cones.made) { im.setMatrixAt(i, _m); im.instanceMatrix.needsUpdate = true; } };
  function fly(car, dt) {
    const all = cones.all, s = Math.sin(car.yaw), c = Math.cos(car.yaw), hl = car.halfLen + 0.1, hw = car.halfWid + 0.1, v = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
    for (let i = 0; i < all.length; i++) {
      const k = all[i];
      if (!k.hit) {
        const dx = k.X - car.x, dz = k.Z - car.z, a = dx * s - dz * c, b = dx * c + dz * s;
        if (a > hl || a < -hl || b > hw || b < -hw || v < 1) continue;
        k.hit = true; flying++;
        const go = Math.min(v, 22) * (0.7 + 0.3 * ((i * 7) % 5) / 5), out = b >= 0 ? 1 : -1;
        k.vx = s * go + c * out * 1.6; k.vz = -c * go + s * out * 1.6; k.vy = 1.5 + go * 0.16; k.spin = 6 + go * 0.5;
      }
      if (k.vx === 0 && k.vz === 0 && k.vy === 0) continue;
      k.X += k.vx * dt; k.Y += k.vy * dt; k.Z += k.vz * dt; k.vy -= 9.8 * dt; k.turn += k.spin * dt;
      const f0 = find(k.X, k.Z);
      if (f0.i >= 0 && f0.q > WR[f0.i] - 0.25) { const i0 = f0.i, w = k.vx * RX[i0] + k.vz * RZ[i0]; if (w > 0) { k.vx -= 1.4 * w * RX[i0]; k.vz -= 1.4 * w * RZ[i0]; } }        // (back off the fence)
      const g = world.heightAt(k.X, k.Z);
      if (k.Y < g) {
        k.Y = g; k.vx *= 0.6; k.vz *= 0.6; k.vy = -k.vy * 0.35; k.spin *= 0.6;
        if (k.vx * k.vx + k.vz * k.vz < 0.3) { k.vx = k.vy = k.vz = 0; k.turn = Math.PI * Math.round(k.turn / Math.PI) + 1.45; k.Y = g + 0.06; flying--; }
      }
      set(i);
    }
  }
  const near = (x, z, r) => x > x0 - r && x < x1 + r && z > z0 - r && z < z1 + r;
  const ready = () => { for (const i of [0, 60, 120, 180, 240, 300, 350]) if (!world.ready(R[i][0], R[i][1])) return false; return true; };
  // (dry and loose: a car draws its dust behind it here as on the rallycross's bed beside it, src/smoke.js)
  if (WORN) { const was = world.dustAt; world.dustAt = (x, z) => { if (x > x0 && x < x1 && z > z0 && z < z1) { const w = find(x, z); if (w.i >= 0 && w.q > -WL[w.i] && w.q < WR[w.i]) return 1; } return was ? was(x, z) : 0; }; }
  return {
    group,
    // every frame: round whom the loose stones are drawn, our own car or null, the others'
    drive(round, own, dt, others) { if (loose && done && round && near(round.x, round.z, 60)) loose.update(round, own, dt, others); },
    info: () => ({ sharp: sharp.value?.name, loose: loose?.info(), built, done, bays: PLAN.bays.length, things: PLAN.things.length, solids: PLAN.solids.length, tape: tapeY, hit: cones ? cones.all.filter((c) => c.hit).length : 0 }),
    // every frame (main.js): the tapes stand across the track while the car waits before them, and fly up as it goes; a cone it hits
    tick(car, dt) {
      if (!done || !near(car.x, car.z, 30)) return;
      const w = find(car.x, car.z);
      let to = TAPE_UP;
      if (w.i >= 0 && w.q < WR[w.i] + 1) { let d = SW.finish - w.i; if (d < -N / 2) d += N; else if (d > N / 2) d -= N; if (d > 0.5 && d < 60 && car.vx * car.vx + car.vy * car.vy < 0.6) to = 0; }
      if (tapeY !== to) {
        tapeV = Math.min(TAPE_V, tapeV + 60 * dt);
        tapeY = to > tapeY ? Math.min(to, tapeY + tapeV * dt) : Math.max(to, tapeY - 1.6 * dt);
        if (tapeY === to) tapeV = 0;
        for (const m of tape) { m.position.y = m.userData.y + tapeY; m.updateMatrix(); m.matrixWorld.copy(m.matrix); }
      }
      if (cones && w.i >= 0 && w.q < 4 - WL[w.i]) fly(car, dt); else if (flying > 0) fly(car, dt);
    },
    // H and the garage: its cones stand again
    mend() { if (!cones) return; flying = 0; cones.all.forEach((c, i) => { if (!c.hit) return; Object.assign(c, { X: c.x, Y: c.y, Z: c.z, vx: 0, vy: 0, vz: 0, turn: 0, spin: 0, hit: false }); set(i); }); },
    update(car) {
      if (built || !car || !near(car.x, car.z, phone ? 260 : 420) || !ready()) return;
      built = true;
      jobs.add(build, 'the speedway', ready);
    },
  };
}
