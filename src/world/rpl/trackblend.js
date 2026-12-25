// What stands round Rapla's two laps, made in Blender (Martin, 23 Dec 2026, of the ideas for KART and SUPERMOTO: "enrichment: do 1,
// 2, 3, 4, 5, 6, 8, 9, 10, 11. with one caveat - do not add people anywhere"). Only a page with ?fin=1 has it (RPL_PREVIEW); the
// models are tools/rpl/blender/tracks.py's (public/data/rpl/bake/{pit,paddock,things}.bin, trackplan.json).
// - The paddock (vans, tents, trailers, the food stall, the bikes on their stands, strings of bulbs) and the bank of benches with its
//   flags are new and stand 16 m and more from either lap's middle line. The cabins, the hut, the tent, the karts and both gantries
//   take the place of the plain ones near the camera, which stand on past `NEAR` and in the looks the car's paint mirrors.
// - Nothing a lap was driven with changes: walls, kerbs' heights, tyre rows, the gantries' towers and every box a car meets by the
//   track are the old ones. The straw bales fly off without taking any speed, the stones are only for the eye.
// - What moves is worked out on the graphics card from the clock: the flags, the grill's smoke, and birds that rise from the
//   edge of the wood as the car comes by.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze, nearby } from '../../still.js';
import { askBake, bakedMesh, bakedModels, bakeMat } from '../tln/bake.js';
import { paintScale } from '../paintscale.js';
import { cardOnly } from '../cardonly.js';
import { raplaHand, raplaHandWidth } from './lettering.js';
import PLAN from './trackplan.json';

const SMALL = 1 / 8;                                    // (tracks.py `small`: what has bolts and stones is written eight times its size)
const O = PLAN.origin;
const UP = new THREE.Vector3(0, 1, 0), _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3();
const rndOf = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

// what a car meets that is new: [{ x, z, yaw, hx, hz }]
export const trackSolids = () => PLAN.solids.map(([x, z, yaw, hx, hz]) => ({ x, z, yaw, hx, hz }));

// a file's models, read once for whoever asks (the kart track's job and the bridge's both use `pit`)
const files = new Map();
export function askTracks() { for (const n of ['pit', 'paddock', 'things']) askBake(n); }
function* models(name) {
  let f = files.get(name);
  if (!f) {
    files.set(name, (f = { got: undefined }));
    f.got = yield* bakedModels(name);
  }
  while (f.got === undefined) yield 'wait';
  return f.got;
}

// `fine` drawn within `near` m and `plain` beyond it: one ball round them all, so exactly one of the two is drawn
function swap(plain, fine, near) {
  const ball = new THREE.Sphere(), one = new THREE.Sphere();
  let n = 0;
  for (const m of [...plain, ...fine]) {
    if (m.isInstancedMesh) { m.computeBoundingSphere(); one.copy(m.boundingSphere); } else { if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); one.copy(m.geometry.boundingSphere); }
    one.center.add(m.position);
    if (n++) ball.union(one); else ball.copy(one);
  }
  for (const m of [...plain, ...fine]) { m.boundingSphere = ball.clone(); m.boundingSphere.center.sub(m.position); }
  for (const m of plain) m.userData.beyond = near;
  for (const m of fine) m.userData.within = near;
}

function* lay(group, parts, o) {
  const out = [];
  for (const { part, geo } of parts) { const m = bakedMesh(part, geo, o); group.add(m); out.push(m); yield; }
  return out;
}

// ---- the pit lane's cabins, tent and karts, the hut by the last corner. old: { pit: [the plain meshes], hut: [...] }
export function* setPit(group, old, { phone, shadows }) {
  const M = yield* models('pit');
  if (!M) return;
  for (const [name, near] of [['pit', phone ? 45 : 150], ['hut', phone ? 40 : 150]]) {
    const fine = yield* lay(group, M[name], { x: O[0], y: O[1], z: O[2], shadows, name: `rapla ${name}` });
    swap(old[name], fine, near);
  }
}

// ---- a start gantry as an open truss: which 'kart' or 'sm', arch what buildArch gave (its first mesh the plain towers and beam)
export function* setGantry(arch, which, { phone, shadows }) {
  const M = yield* models('pit');
  if (!M) return;
  const plain = arch.group.children[0], fine = yield* lay(arch.group, M[which], { shadows, name: `rapla gantry ${which}` });
  swap([plain], fine, phone ? 60 : 170);
}

// ---- the paddock and the bank of benches
export function* setPaddock(group, { phone, shadows }) {
  const M = yield* models('paddock');
  if (!M) return;
  for (const name of ['paddock', 'stand']) yield* lay(group, M[name], { x: O[0], y: O[1], z: O[2], shadows, within: phone ? 95 : 260, name: `rapla ${name}` });
}

// ---- the tyre rows: the piles nearest the car in Blender's shape over the plain ones, which lie inside them and cast the shadows.
// plain: the InstancedMeshes that hold them (a pile's height is their own scale, 1.6 for the model's 64 cm)
export function* setPiles(group, plain, { phone }) {
  const M = yield* models('things');
  if (!M) return null;
  const at = [], ROOM = phone ? 14 : 40, REACH = phone ? 22 : 42, STEP = 5;
  for (const im of plain) for (let i = 0; i < im.count; i++) at.push([im, i]);
  const x = new Float32Array(at.length), z = new Float32Array(at.length), near = [];
  at.forEach(([im, i], k) => { im.getMatrixAt(i, _m); x[k] = _m.elements[12]; z[k] = _m.elements[14]; });
  const [{ part, geo }] = M.pile, fine = new THREE.InstancedMesh(geo, bakeMat(part, ' copies'), ROOM);
  fine.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  fine.count = 0; fine.receiveShadow = true; fine.matrixAutoUpdate = false; fine.name = 'rapla tyre piles';
  fine.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
  fine.userData.shadowStill = true; fine.userData.ahead = true;
  haze.inAside(fine, false);
  group.add(fine);
  let lx = 1e9, lz = 1e9;
  const d2 = (k) => (x[k] - lx) * (x[k] - lx) + (z[k] - lz) * (z[k] - lz), nearer = (a, b) => d2(a) - d2(b);
  // moved: some of the plain ones have just been put elsewhere
  return function piles(car, moved) {
    const dx = car.x - lx, dz = car.z - lz;
    if (!moved && dx * dx + dz * dz < STEP * STEP) return;
    if (moved && !fine.count) return;
    if (!moved) { lx = car.x; lz = car.z; near.length = 0; for (let k = 0; k < at.length; k++) if (d2(k) < REACH * REACH) near.push(k); if (near.length > ROOM) near.sort(nearer); }
    const n = Math.min(near.length, ROOM);
    if (!n && !fine.count) return;
    for (let i = 0; i < n; i++) {
      const im = at[near[i]][0], from = im.instanceMatrix.array, o = at[near[i]][1] * 16, to = fine.instanceMatrix.array;
      for (let e = 0; e < 16; e++) to[i * 16 + e] = from[o + e];
      for (let e = 4; e < 7; e++) to[i * 16 + e] *= 0.625;
    }
    fine.count = n; fine.visible = n > 0;
    fine.instanceMatrix.needsUpdate = true;
    if (n) { fine.boundingSphere.center.set(lx, plain[0].instanceMatrix.array[13], lz); fine.boundingSphere.radius = REACH + 6; }
  };
}

// ---- copies of one of the small things, the list of matrices written by `put(i, matrix)`; a piece each `cell` metres
function copies(group, parts, n, put, { within, name, shadows = false }) {
  for (const { part, geo } of parts) {
    const im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies'), n);
    for (let i = 0; i < n; i++) { put(i, _m); im.setMatrixAt(i, _m); }
    im.computeBoundingSphere();
    im.castShadow = shadows; im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = name;
    im.userData.within = within; im.userData.ahead = true;
    group.add(im);
  }
}

// ---- what the tyres throw out of the bends: list of [x, y, z, yaw, size]; three handfuls of stones and clods by turns
export function* setStones(group, list, { phone }) {
  const M = yield* models('things');
  if (!M || !list.length) return;
  const own = nearby(new THREE.Group()), cells = new Map();
  own.name = 'supermoto stones';
  list.forEach((s, i) => { const k = `${Math.floor(s[0] / 24)} ${Math.floor(s[2] / 24)} ${i % 3}`; let c = cells.get(k); if (!c) cells.set(k, (c = [])); c.push(s); });
  for (const [k, l] of cells) {
    copies(own, M[`stones${+k.split(' ')[2] + 1}`], l.length, (i, m) => m.compose(_p.set(l[i][0], l[i][1], l[i][2]), _q.setFromAxisAngle(UP, l[i][3]), _s.setScalar(SMALL * l[i][4])), { within: phone ? 14 : 30, name: 'supermoto stones' });
    if (jobs.late()) yield;
  }
  group.add(own);
}

// ---- the straw bales' shape for the things a car knocks about (src/race/dragcones.js `own`)
export function* baleForms() {
  const M = yield* models('things');
  return M ? M.bale.map(({ part, geo }) => [geo, bakeMat(part, ' copies')]) : null;
}

// ---- the white bridge close up: list of [kind ('joint', 'tray', 'anchor'), x, y, z, along [x, y, z] a metre along the bridge,
// out 1 or -1 (which side of it is outwards), how long]
export function* setBridge(group, list, { phone }) {
  const M = yield* models('things');
  if (!M) return;
  const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3();
  for (const kind of ['joint', 'tray', 'anchor']) {
    const l = list.filter((q) => q[0] === kind);
    if (!l.length) continue;
    copies(group, M[kind], l.length, (i, m) => {
      const [, x, y, z, a, out, long = 1] = l[i];
      // (its own x along the bridge, z outwards: turned about on the side where that would mirror it)
      X.set(a[0], a[1], a[2]).normalize().multiplyScalar(out); Z.crossVectors(X, UP).normalize(); Y.crossVectors(Z, X);
      m.makeBasis(X, Y, Z).scale(_s.set(SMALL * long, SMALL, SMALL)).setPosition(x, y, z);
    }, { within: phone ? 8 : 34, name: `supermoto bridge ${kind}s` });
    yield;
  }
}

// ---- the air: flags, the grill's smoke, birds
const U = { uAir: { value: 0 }, uUp: { value: new THREE.Vector4(-1e3, -1e3, -1e3, -1e3) }, uFogCol: { value: new THREE.Color() }, uSunny: { value: new THREE.Color(1.0, 0.86, 0.74) } };
function clock() { U.uAir.value = (performance.now() / 1000) % 3600; }
const WIND = [0.927, 0.375];

function flagPicture() {
  const k = paintScale(), c = document.createElement('canvas');
  c.width = Math.round(512 * k); c.height = Math.round(256 * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  const bands = (x, list) => { let y = 0; for (const [col, h] of list) { g.fillStyle = col; g.fillRect(x, y, 128, h + 0.5); y += h; } };
  bands(0, [['#4a78c0', 28], ['#2b2a31', 28], ['#eeedeb', 28]]);
  bands(128, [['#8a3a48', 33.6], ['#eeedeb', 16.8], ['#8a3a48', 33.6]]);
  bands(256, [['#e3b950', 28], ['#3f8a5c', 28], ['#b84a48', 28]]);
  g.fillStyle = '#efeff0'; g.fillRect(384, 0, 128, 84); g.fillStyle = '#35568f'; g.fillRect(384, 31, 128, 23); g.fillRect(384 + 36, 0, 23, 84);
  // the track's own, its name by hand as on every flag here with a name (Martin, 25 Dec 2026: "make the flags round the track use handwritten logo stye"), and a chequered one
  g.fillStyle = '#4a3468'; g.fillRect(0, 84, 128, 84); g.fillStyle = '#7fc4cf'; g.fillRect(0, 84 + 64, 128, 7); g.fillStyle = '#ea9cc4'; g.fillRect(0, 84 + 71, 128, 7);
  g.fillStyle = '#f1ecf6'; raplaHand(g, 64 - raplaHandWidth(35) / 2, 84 + 42, 35);
  for (let y = 0; y < 6; y++) for (let x = 0; x < 9; x++) { g.fillStyle = (x + y) % 2 ? '#2b2a31' : '#ebeae8'; g.fillRect(128 + x * 14.3, 84 + y * 14, 14.6, 14.4); }
  // three feathers, each lying along the picture: a ground, slanting bands at the foot, the name along it (the cloth is drawn out 1.69 times along its height, the name not)
  for (const [[x, y], ground, band, ink] of [[FEATHER[0], '#c25a7c', '#4a3468', '#f6eef4'], [FEATHER[1], '#4a3468', '#7fc4cf', '#f0b6d8'], [FEATHER[2], '#c25a7c', '#e9e6ee', '#f6eef4']]) {
    g.fillStyle = ground; g.fillRect(x, y, 256, 84);
    g.fillStyle = band; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 40, y); g.lineTo(x + 22, y + 84); g.lineTo(x, y + 84); g.fill();
    g.globalAlpha = 0.5; g.beginPath(); g.moveTo(x + 49, y); g.lineTo(x + 58, y); g.lineTo(x + 40, y + 84); g.lineTo(x + 31, y + 84); g.fill(); g.globalAlpha = 1;
    g.fillStyle = ink; raplaHand(g, x + 98, y + 54, 46, 0.593);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
const FEATHER = [[256, 84], [0, 170], [256, 170]];                  // (each feather's cloth in it, 256 by 84)
const CELL = { est: [0, 0], lat: [128, 0], ltu: [256, 0], fin: [384, 0], line: [0, 84], chequer: [128, 84] };
// cloth waves from its pole out, larger towards the free edge, and hangs a little there (aWave: how free, its phase along, whose)
function waving(m) {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uAir = U.uAir;
    s.vertexShader = 'attribute vec3 aWave;\nuniform float uAir;\n' + s.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
  float wvA = aWave.y * 8.0 - uAir * 5.4 + aWave.z * 40.0;
  objectNormal = normalize(objectNormal + vec3(${WIND[0]}, 0.0, ${WIND[1]}) * aWave.x * -0.75 * cos(wvA));`).replace('#include <begin_vertex>', `#include <begin_vertex>
  transformed += normal * aWave.x * (0.13 * sin(wvA) + 0.05 * sin(wvA * 2.3 + uAir * 3.1));
  transformed.y -= aWave.x * aWave.x * (0.08 + 0.04 * sin(uAir * 1.3 + aWave.z * 40.0));`);
  };
  m.customProgramCacheKey = () => 'rapla-flags';
  return m;
}
function* flags(group, feathers, h, { phone }) {
  const pos = [], nor = [], uv = [], wave = [], idx = [];
  let n = 0;
  // a cloth of nu by nv cells: at(f along the wind, g up it) -> [m along, m up]; rect in the picture (x0, y0 its top, w, h); lying: the cloth's height runs along the picture.
  // Its two sides are two sheets in one place, each drawn from its own: a flag with a name (`reads`) has it the right way round on both, as the track passes some at their backs.
  // (the back's normal and how free it is are both turned over, so the two wave as one)
  const cloth = (x, y, z, dir, nu, nv, at, [x0, y0, w, hh], lying, reads) => {
    const who = (n++ * 0.37) % 1;
    for (const s of [1, -1]) {
      const o = pos.length / 3, turned = s < 0 && reads;
      for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
        const f = i / nu, g = j / nv, [u, up] = at(f, g), out = turned ? 1 - f : f, a = lying ? g : out, b = lying ? out : 1 - g;
        pos.push(x + dir[0] * u, y + up, z + dir[1] * u); nor.push(-dir[1] * s, 0, dir[0] * s);
        uv.push((x0 + 1 + (w - 2) * a) / 512, 1 - (y0 + 1 + (hh - 2) * b) / 256);
        wave.push(s * (lying ? f * 0.55 : f), lying ? g * 0.7 + f * 0.3 : f, who);
        if (i < nu && j < nv) { const q = o + j * (nu + 1) + i, e = q + nu + 1; if (s > 0) idx.push(q, q + 1, e + 1, q, e + 1, e); else idx.push(q, e + 1, q + 1, q, e, e + 1); }
      }
    }
  };
  for (const [x, top, z, w, hh, kind] of PLAN.flags) cloth(x + WIND[0] * 0.05, top - hh - 0.12, z + WIND[1] * 0.05, WIND, phone ? 6 : 10, phone ? 2 : 4, (f, g) => [f * w, g * hh], [...CELL[kind], 128, 84], false, kind === 'line');
  feathers.forEach(([x, z], i) => {
    // (the rod's bend, tracks.py ROD)
    const ROD = [[0, 0.05], [0, 2.4], [0.05, 3.0], [0.2, 3.5], [0.52, 3.72]], rod = (v) => { let k = 0; while (k < 3 && v > ROD[k + 1][1]) k++; const a = ROD[k], b = ROD[k + 1]; return a[0] + (b[0] - a[0]) * Math.min(1, (v - a[1]) / (b[1] - a[1])); };
    const dir = [Math.cos(1.82), -Math.sin(1.82)];
    cloth(x, h(x, z), z, dir, 3, 12, (f, g) => { const v = 0.62 + 3.06 * g, a = rod(v); return [a + (0.6 - a * 0.9) * f * Math.min(1, 0.55 + g * 1.4), v - 0.14 * f * (1 - g)]; }, [...FEATHER[i], 256, 84], true, true);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aWave', new THREE.Float32BufferAttribute(wave, 3)); g.setIndex(idx);
  g.computeBoundingSphere();
  cardOnly(g);
  yield 'frame';
  const map = flagPicture();
  jobs.upload(map);
  yield;
  const m = new THREE.Mesh(g, waving(new THREE.MeshLambertMaterial({ map, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 0.14 })));
  m.name = 'rapla flags'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.onBeforeRender = clock; m.userData.within = phone ? 90 : 240;
  group.add(m);
}

// smoke off the grill (soft puffs that face the camera, rising and thinning with the wind) and the birds: one program. aAt: where it
// starts and which (0 and up a flock, -1 smoke); aGo: its own numbers.
const AIR_VERT = /* glsl */ `
attribute vec4 aAt, aGo;
uniform float uAir;
uniform vec4 uUp;
varying vec2 vQ;
varying vec4 vC;                    // (how much it shows, bird or smoke, how lit, its age)
varying float vDepth;
void main() {
  vec3 w;
  vQ = position.xy;
  if (aAt.w < -0.5) {
    float t = fract(uAir * 0.085 + aGo.x), s = 0.16 + 1.15 * t;
    vec3 c = aAt.xyz + vec3(0.927, 0.0, 0.375) * (2.6 * t * t + 0.3 * sin(uAir * 0.9 + aGo.y * 6.3) * t) + vec3(0.0, 2.9 * t - 0.5 * t * t, 0.0);
    vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
    w = c + (right * position.x + up * position.y) * s;
    float d = length(c - cameraPosition);
    vC = vec4(0.34 * smoothstep(0.0, 0.1, t) * pow(1.0 - t, 1.6) * smoothstep(110.0, 70.0, d) * smoothstep(0.8, 3.0, d), 0.0, 1.0, aGo.y * 7.0 + t * 2.0);
  } else {
    // a bird: off its bough a moment after the others, up and away over the wood, turning; its wings hard at first, then in bursts
    float t = uAir - uUp[int(aAt.w + 0.5)] - aGo.z, on = step(0.0, t) * step(t, 11.0), v = 6.0 + 3.0 * aGo.y, a = aGo.x + 0.075 * t * (aGo.y - 0.35);
    vec3 dir = vec3(cos(a), 0.0, sin(a)), side = vec3(-dir.z, 0.0, dir.x);
    vec3 c = aAt.xyz + dir * v * (t - 0.8 * (1.0 - exp(-t * 1.2))) + vec3(0.0, 3.4 * (1.0 - exp(-t * 0.7)) + 1.1 * t + 0.6 * sin(t * 1.7 + aGo.y * 20.0), 0.0);
    float beat = sin(t * (17.0 - 5.0 * aGo.y) + aGo.y * 40.0) * mix(1.0, smoothstep(-0.3, 0.3, sin(t * 2.1 + aGo.y * 31.0)), smoothstep(2.0, 5.0, t));
    w = c + (side * position.x + dir * position.y + vec3(0.0, abs(position.x) * (0.15 + 0.95 * beat) + 0.02 * position.z, 0.0)) * (0.56 + 0.2 * aGo.y) * on;
    vC = vec4(smoothstep(11.0, 8.0, t), 1.0, 0.75 + 0.35 * step(0.0, beat), 0.0);
  }
  vec4 mv = viewMatrix * vec4(w, 1.0);
  vDepth = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const AIR_FRAG = /* glsl */ `
uniform vec3 uFogCol;
uniform float uAir;
varying vec2 vQ;
varying vec4 vC;
varying float vDepth;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n21(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + 1.0), f.x), f.y); }
void main() {
  if (vC.y > 0.5) gl_FragColor = vec4(mix(vec3(0.05, 0.045, 0.06) * vC.z, uFogCol, smoothstep(20.0, 190.0, vDepth) * 0.8), vC.x);
  else {
    float r = dot(vQ, vQ), n = n21(vQ * 1.7 + vC.w) * 0.65 + n21(vQ * 4.1 - vC.w * 1.7) * 0.35;
    float a = smoothstep(1.0, 0.1, r + (n - 0.5) * 0.9) * vC.x;
    gl_FragColor = vec4(mix(vec3(0.62, 0.58, 0.6), uFogCol, 0.45) * (0.85 + 0.3 * n), a);
  }
  if (gl_FragColor.a < 0.01) discard;
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
function airMesh(quads, scene, name, solid, within) {
  // quads: [[corners [x, y, z]...], at [x, y, z, which], go [a, b, c]]
  const g = new THREE.BufferGeometry(), pos = [], at = [], go = [], idx = [];
  for (const [corners, faces, a, b] of quads) { const o = pos.length / 3; for (const c of corners) { pos.push(...c); at.push(...a); go.push(...b, 0); } for (const f of faces) idx.push(o + f); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aAt', new THREE.Float32BufferAttribute(at, 4)); g.setAttribute('aGo', new THREE.Float32BufferAttribute(go, 4)); g.setIndex(idx);
  const ball = new THREE.Box3();
  for (const q of quads) ball.expandByPoint(_p.set(q[2][0], q[2][1], q[2][2]));
  g.boundingSphere = ball.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += solid ? 90 : 6;
  U.uFogCol.value = scene.fog ? scene.fog.color : U.uFogCol.value;
  // (both see-through, so one program; the birds write how far they are, or the picture kept over the frames would smear them: src/temporal.js)
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name: 'rapla air', uniforms: U, vertexShader: AIR_VERT, fragmentShader: AIR_FRAG, transparent: true, depthWrite: solid, side: THREE.DoubleSide, forceSinglePass: true, fog: false }));
  m.name = name; m.renderOrder = 2; m.matrixAutoUpdate = false; m.onBeforeRender = clock; m.userData.within = within; m.userData.noOcc = true;
  return m;
}

// where the birds sit: [x, z] of the lap that puts them up, the crown's side [x, y, z] some 40 m ahead of it, low enough to be in the picture, the way they go
// (a radian figure, x to z): on across the track and the open sky before the car, not away behind the trees
const FLOCKS = [[69, 47, 94, 76, 18, -2.13], [143, -123, 142.1, 76, -164, -2.68], [-41, -33, -77, 76, -39, 2.38], [-76, 74, -53, 77, 58, 0]], FLUSH = 20, REST = 55;
// scene, feathers: the feather flags' feet; -> once a frame: tick(car)
export function* setAir(group, scene, feathers, h, { phone }) {
  yield* flags(group, feathers, h, { phone });
  const rnd = rndOf(91), puffs = [], PQ = [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]];
  for (const [x, y, z] of PLAN.smoke) for (let i = 0; i < 11; i++) puffs.push([PQ, [0, 1, 2, 0, 2, 3], [x, y, z, -1], [i / 11 + rnd() * 0.05, rnd(), 0]]);
  group.add(airMesh(puffs, scene, 'rapla grill smoke', false, phone ? 60 : 110));
  yield;
  // a body with a tail and two wings, each bent at the elbow (x out along the wing, y ahead)
  const BIRD = [[0, 0.5, 0], [0.09, 0.05, 0], [0, -0.62, 0], [-0.09, 0.05, 0], [0.5, 0.26, 0], [0.42, -0.06, 0], [1.05, -0.02, 0], [-0.5, 0.26, 0], [-0.42, -0.06, 0], [-1.05, -0.02, 0]];
  const FACE = [0, 1, 2, 0, 2, 3, 1, 4, 5, 4, 6, 5, 3, 8, 7, 7, 8, 9], birds = [], spots = [];
  for (const [k, [px, pz, x, y, z, way]] of FLOCKS.entries()) {
    spots.push([px, pz, k]);
    for (let i = 0; i < (phone ? 9 : 16); i++) birds.push([BIRD, FACE, [x + (rnd() - 0.5) * 7, y + (rnd() - 0.6) * 3, z + (rnd() - 0.5) * 7, k], [way + (rnd() - 0.5) * 0.8, rnd(), rnd() * 1.1]]);
  }
  yield;
  group.add(airMesh(birds, scene, 'rapla birds', true, 170));
  const up = [-1e3, -1e3, -1e3, -1e3];
  return function air(car) {
    for (let i = 0; i < spots.length; i++) {
      const dx = car.x - spots[i][0], dz = car.z - spots[i][1];
      if (dx * dx + dz * dz > FLUSH * FLUSH || Math.abs(car.vx) < 7) continue;
      const k = spots[i][2], now = (performance.now() / 1000) % 3600;
      if (now >= up[k] && now - up[k] < REST) continue;
      up[k] = now; U.uUp.value.setComponent(k, now);
    }
  };
}
