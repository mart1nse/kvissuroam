// What lies on a race track beside the line, and what a car does to it (Martin, 25 Dec 2026: "away from the ideal line, there is
// perhaps a bit of dust, some rubber bits, fine a nd a few coarser. driving over them kicks up the dust and throws the rubber?", then
// of more such things "1, 2, 3 and perhaps a not so dramatci 5 too. lets build them. make everything in belnder and make sure that it is
// videorealistic as much as possible": stones dragged onto the road, clods and grass, pine needles and cones, the powder over an oil spill).
// `?litter=0` without. Behind ?fin=1: Ahvenisto has it (src/world/hml/tracklitter.js). Only for the eye: no grip, no lap time asks any of it.
//
// Three things, three programs, all made with the place that builds them, none while somebody drives:
//  - the fine bits and the dust lying on the tarmac: strips with pictures of real bits (litterfine.js);
//  - the coarse ones, each a small model (BITS below, a file of Blender units): one piece of copies a kind, holding those round the car, written
//    again every few metres driven. A bit a wheel runs over, or the wind of a car takes, flies to where it comes down and lies there from then on. The
//    graphics card flies it, from its place, where it lands, when it left and how high it goes: the page writes sixteen figures once.
//    Each has the shade it throws on the road in its own model, a soft spot along the sun's way that stays below as it flies;
//  - the dust a wheel raises: soft puffs, a picture of sixteen real ones lit from three sides (puffs.webp), flown the same way.
//
// This file knows no track. A place makes it once and says what lies where:
//
//   const litter = createLitter({ world, phone, sun: lights.sunOffset, kinds: { ...BITS, leaf: {...} }, units: ['data/litter/units.bin', 'data/hel/thunder/litter.bin'],
//                                 mayLand: (x, z) => !inTheWall(x, z), sound: (kind, level) => ... });
//   const bits = litter.list();  bits.put('leaf', x, y, z, turn, size, tint);        // as many as wanted, in the place's own build
//   yield* litter.build(group, bits, fine);                                          // in its queued job; fine: null, or what layFine asks for (litterfine.js)
//   litter.update(car, own, dt, others);                                             // once a frame: round whom, the player's own car or null, the other cars (mp.remotes())
//
// What lies by squares of the ground that come and go with the car (leaves all over a city): `room: 6000` in createLitter keeps places for so many, a kind says
// itself how many of it are ever round a car (`cap`), and then, whenever wanted (a job's step for some hundreds):
//   const h = litter.add(bits);  ...  litter.drop(h);
// `most`: how many bits a frame may set off (26; more for leaves: each is some microseconds, the ground's height where it comes down).
// A bed of loose gravel off the lap (Ahvenisto's rallycross): `bed(x, z)` says how much of it lies there, 0 none, and `puffs` more places for the cloud a car
// draws over it than the few that a road's edge wants. It needs `fine` too, whose picture and program the puffs are.
// And the wind that is there without a car (src/world/wind.js): `litter.breeze(gustAt, way)` once a frame lifts a few light ones where a gust passes,
// `litter.fall(kind, x, y, z, tint, ux, uz)` lets one down from up in a tree.
//
// A kind's figures (all optional), so that a paper cup and a stone need no lines of their own here:
//   see      m it is drawn to (a bit of 2 cm is under a pixel from some 25 m)        phone  the share of them a phone keeps (0.4)
//   lift, out how high and how far aside a tyre throws it, 1 a crumb of rubber       spin   whole turns on its way
//   float    how long it hangs in the air (0 a stone, 2 a leaf)                      sway   how far it swings to and fro meanwhile, m
//   wind     how surely the wind of a passing car takes it (0 never, 1 at some 90 km/h beside it), air: m from the car's side it is felt to
//   whirl    how much higher the wind behind a car throws it than a crumb of its lift (1; leaves 3.8: they stand up in the wake as high as the boot lid)
//   back     the share of its way it comes back after (a leaf against a wall: 0.9, so it stirs and settles where it lay)
//   breaks   [kind, how many] of its crumbs that fly as a wheel goes over it          rattle the sound under the car (0 to 1)
//   tint     [a, b] two colours its copies' own tint goes between, where the model leaves the colour to it
//   shade    how dark the spot of shade under it (1 a stone, 0.25 a few needles)
//   glow     how much of its own colour it gives whatever light there is (0 to 0.45): a thin leaf lets light through and is no black spot in a cold evening
//   cap      how many of it are ever round a car at once (else counted from what the place laid); where it is full the farthest are left out
//   pale     how many times as light as its model it is at a tint of white (1): rubber grey with dust, `tint` going from black to it
//   stay     it never flies itself (moss in a joint); with `breaks` it gives off what it is made of, under a wheel and in a car's wind (a drift of leaves)
//   rough    'leaf' or 'lump': it has a plainer shape from `fine` m on (15; roughOf below)
//   curl     how far its way bends to one side, of its length (leaves whirl, a stone does not)
//   spare    how many more of it may lie about than the place laid: those a car brings along or that break off
import * as THREE from 'three';
import { haze } from '../still.js';
import { jobs } from '../jobs.js';
import { thickens } from '../thickair.js';
import { PIECE_FX } from '../world/rpl/grassfx.js';
import { groundOf } from '../world/rpl/splash.js';
import { layFine, KINDS as FINE } from './litterfine.js';

export const LITTER = typeof location === 'undefined' || !/[?&]litter=0/.test(location.search);
export const BITS = {
  roll: { rough: 'lump', flat: true, see: 26, lift: 1, out: 1, spin: 4, float: 0.25, wind: 0.12, air: 0.9, spare: 40, glow: 0.05, tint: [0xffffff, 0xb4b2ae] },
  crumb: { rough: 'lump', flat: true, see: 26, lift: 1.1, out: 1.1, spin: 5, float: 0.15, wind: 0.1, air: 0.8, spare: 90, glow: 0.05, tint: [0xffffff, 0xb4b2ae] },
  shred: { rough: 'lump', flat: true, see: 34, lift: 0.8, out: 1, spin: 2, float: 0.5, wind: 0.2, air: 1, sway: 0.03, spare: 0, glow: 0.05, tint: [0xffffff, 0xa8a6a2] },
  stone: { rough: 'lump', see: 28, lift: 1, out: 0.9, spin: 5, rattle: 1, spare: 60, tint: [0xf0e6d8, 0x9f978d] },
  pebble: { rough: 'lump', see: 28, lift: 0.8, out: 0.8, spin: 4, rattle: 0.7, spare: 20, phone: 0.3, tint: [0xe6d6bd, 0xa08d78] },
  clod: { see: 50, lift: 0.35, out: 0.5, spin: 1, breaks: ['soil', 5], spare: 16, phone: 0.6, glow: 0.12 },
  soil: { rough: 'lump', of: 'pebble', see: 30, lift: 0.9, out: 0.9, spin: 4, float: 0.1, spare: 90, glow: 0.1, tint: [0xb98d63, 0x7a5a40] },
  turf: { rough: 'leaf', see: 40, lift: 0.5, out: 0.7, spin: 1, float: 0.5, wind: 0.35, air: 1.4, sway: 0.05, spare: 16, shade: 0.5, glow: 0.16 },
  needles: { see: 32, lift: 0.55, out: 0.7, spin: 1, float: 1.2, wind: 1, air: 2.2, back: 0.35, sway: 0.1, spare: 30, shade: 0.25, glow: 0.16 },
  cone: { see: 38, lift: 0.9, out: 1.3, spin: 4, phone: 0.7, glow: 0.1 },
  twig: { rough: 'lump', see: 34, lift: 0.6, out: 0.8, spin: 1, float: 0.4, wind: 0.25, air: 1.2, phone: 0.3, shade: 0.4, glow: 0.1 },
};

const S = 16, G = 9.81;                      // figures a bit; the way down
const CELL = 4, HASH = 16384, FILL = 6;       // m a square of the ground bits are looked up by; m driven between two fillings
const PUFFS = 160, PUFFS_PHONE = 48, FAR = 60, CARS = 6;
const t00 = performance.now() / 1000;

// ---------------------------------------------------------------- what flies them: lines before three.js's own, which go on reading `instanceMatrix`
const FLY = /* glsl */ `
attribute vec4 aLitC;      // (a corner's colour as square roots, a: 1 where the copy's own tint takes hold; at the shade's corners how dark that is)
attribute vec4 aLitK;      // (x 1: a corner of its shade on the ground, under that its glow; y its height, of 0.5 m; z its sway, of 1 m; w how far it is seen, of 100 m)
uniform vec4 uLit;         // (the clock; yz: how far a shadow falls over the ground for a metre of height; w how dark)
varying vec4 vLitC;
varying vec3 vLitS;
mat4 litM;
vec3 litHue(float k) { return vec3(mod(k, 64.0), mod(floor(k / 64.0), 64.0), floor(k / 4096.0)) / 63.0; }
void litPut() {
  mat4 r = instanceMatrix;
  float s = clamp((uLit.x - r[2].x) / max(r[2].y, 0.001), 0.0, 1.0), left = 1.0 - s, p = 1.0 - left * sqrt(left), air = 4.0 * s * left;
  float u = s < 0.72 ? s / 0.72 : (s - 0.72) / 0.28, hop = r[2].z * (s < 0.72 ? 1.0 : 0.14) * 4.0 * u * (1.0 - u);
  vec3 at = mix(r[0].xyz, r[1].xyz, p);
  // (what sways goes round in a screw and turns with it, whole turns, so it comes down as it is to lie)
  float turn = r[1].w + left * sqrt(left) * 6.2831853 * floor(aLitK.z * 8.0), c = cos(turn), q = sin(turn), round = s * 15.0 + r[1].w * 3.0;
  at.xz += r[3].zw * air + aLitK.z * air * vec2(sin(round), cos(round));
  // (gone once it lands: what is only thrown up for the moment; smaller towards where it is not seen any more)
  float size = max(1e-4, abs(r[0].w) * (r[0].w < 0.0 ? 1.0 - smoothstep(0.75, 1.0, s) : 1.0) * (1.0 - smoothstep(0.7, 1.0, distance(at, cameraPosition) / (aLitK.w * 100.0))));
  float H = aLitK.y * 0.5 * size;
  vec2 tip = (vec2(mod(r[3].x, 1024.0), floor(r[3].x / 1024.0)) - 512.0) / 1000.0;
  if (aLitK.x > 0.5) {
    vec2 o = vec2(c * position.x + q * position.z, c * position.z - q * position.x) * size;
    o += uLit.yz * (hop + H * smoothstep(-0.2, 0.8, dot(normalize(o + 1e-6), normalize(uLit.yz + 1e-6))));
    litM = mat4(vec4(1e-3, 0.0, 0.0, 0.0), vec4(0.0, 1e-3, 0.0, 0.0), vec4(0.0, 0.0, 1e-3, 0.0), vec4(at.x + o.x, at.y + dot(o, tip) + 0.003, at.z + o.y, 1.0));
    vLitS = vec3(normal.xz, 1.0); vLitC = vec4(0.0, 0.0, 0.0, size < 2e-4 ? 0.0 : uLit.w * aLitC.a / (1.0 + 12.0 * hop));
    return;
  }
  vLitS = vec3(0.0, 0.0, aLitK.x); vLitC = vec4(aLitC.rgb * aLitC.rgb, 1.0);
  if (aLitC.a > 0.5) { vec3 h = litHue(r[3].y); vLitC.rgb *= h * h; }
  mat3 M = mat3(c, 0.0, -q, 0.0, 1.0, 0.0, q, 0.0, c);
  M = mat3(1.0, tip.x, 0.0, 0.0, 1.0, 0.0, 0.0, tip.y, 1.0) * M;
  if (s > 0.0 && s < 1.0 && r[2].w != 0.0) {
    // whole turns about the axis across its way, so it lies as it did once it is down
    vec2 way = r[1].xz - r[0].xz + r[3].zw; float l = length(way);
    vec3 a = l > 1e-3 ? vec3(way.y, 0.0, -way.x) / l : vec3(c, 0.0, -q);
    float t = 6.2831853 * r[2].w * (1.0 - left * sqrt(sqrt(left))), ct = cos(t), st = sin(t);
    M = (mat3(ct, a.z * st, 0.0, -a.z * st, ct, a.x * st, 0.0, -a.x * st, ct) + (1.0 - ct) * outerProduct(a, a)) * M;
  }
  vec3 mid = vec3(0.0, 0.5 * H, 0.0);
  at += vec3(0.0, hop, 0.0) + mid - M * mid;
  litM = mat4(vec4(M[0] * size, 0.0), vec4(M[1] * size, 0.0), vec4(M[2] * size, 0.0), vec4(at, 1.0));
}
#define instanceMatrix litM
`;
const START = /void\s+main\s*\(\s*\)\s*\{/;
// Loose rubber, and anything in its far form, leaves no depth (2 Jan 2027, Martin, standing at Biķernieki: "marbles still are doing it to some extent"). Whatever
// is laid on the frame out of its depths, the cars' lamps most of all, asked a bit under a pixel which way it faces and how far off it stands, and it stood now in the
// one frame and not in the next: dark and bright dots hopped along the whole ridge. By the road's own depth it is lit, and kept over the frames, as the road is.
const DEPTHLESS = typeof location === 'undefined' || !/[?&]bitdepth=1/.test(location.search);
function bitMaterial(uniform, flat) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, side: THREE.DoubleSide, forceSinglePass: true, depthWrite: !(flat && DEPTHLESS) });
  m.name = 'track litter';
  m.onBeforeCompile = (s) => {
    s.uniforms.uLit = uniform;
    // (looked at a little nearer than it lies, so the road under it, whose corners stand elsewhere, never cuts it)
    s.vertexShader = FLY + s.vertexShader.replace(START, 'void main() {\n  litPut();').replace('#include <defaultnormal_vertex>', `#include <defaultnormal_vertex>
  transformedNormal = normalize(normalize(transformedNormal) + 0.75 * (viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);      // (small and rounded, it takes more of the sky than its flat faces would, lying or in the air: as bright as the road round it)`)
      .replace('#include <project_vertex>', `#include <project_vertex>
  { vec3 to = normalize(mvPosition.xyz); float low = max(abs(dot(to, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz))), 0.07); gl_Position = projectionMatrix * vec4(mvPosition.xyz - to * (0.012 / low), 1.0); }`);
    s.fragmentShader = 'varying vec4 vLitC;\nvarying vec3 vLitS;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  diffuseColor = vLitC;
  if (vLitS.z > 0.5) { float d = dot(vLitS.xy, vLitS.xy); diffuseColor.a *= 1.0 - smoothstep(0.15, 1.0, d); if (d >= 1.0 || diffuseColor.a < 0.02) discard; }`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  if (vLitS.z < 0.5) totalEmissiveRadiance += vLitC.rgb * vLitS.z;');
  };
  m.customProgramCacheKey = () => 'track-litter';
  return m;
}
// the puffs of dust: a sheet to the camera, its light from the picture's three sides by where the sun stands
const PUFF = /* glsl */ `
uniform vec4 uLit;
uniform vec3 uLitSun;
varying vec2 vPuff;
varying vec4 vPuffL;
varying vec4 vPuffC;
mat4 litM;
void litPut() {
  mat4 r = instanceMatrix;
  float age = uLit.x - r[0].w, s = clamp(age / max(r[1].w, 0.01), 0.0, 1.0), k = 2.3, way = (1.0 - exp(-k * max(age, 0.0))) / k;
  float size = max(1e-4, (r[2].x + r[2].y * sqrt(s)) * step(0.0, age) * step(s, 0.999)), cell = floor(r[2].w), turn = (r[2].w - cell) * 6.2831853 + (mod(cell, 2.0) - 0.5) * 1.3 * s;
  vec3 at = r[0].xyz + r[1].xyz * vec3(way, way, way) + vec3(0.0, r[3].w * age + 0.22 * size, 0.0);
  float c = cos(turn), q = sin(turn);
  vec3 X = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), Y = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  litM = mat4(vec4((X * c + Y * q) * size, 0.0), vec4((Y * c - X * q) * size, 0.0), vec4(cross(X, Y) * size, 0.0), vec4(at, 1.0));
  vec3 sun = (viewMatrix * vec4(uLitSun, 0.0)).xyz; sun.xy = vec2(c * sun.x + q * sun.y, c * sun.y - q * sun.x);
  vPuffL = vec4(max(sun.x, 0.0), max(sun.y, 0.0), max(-sun.x, 0.0), 0.30 * abs(sun.z) + 0.25 * max(-sun.y, 0.0));
  // (thinner as it spreads, in within a tenth of its life; and none in the camera's eye)
  float near = smoothstep(0.5, 2.2, distance(at, cameraPosition));
  vPuffC = vec4(r[3].rgb, r[2].z * smoothstep(0.0, 0.1, s) * (1.0 - s) * sqrt(1.0 - s) * near);
  vec2 px = vec2(position.x + 0.5, 0.5 - position.y) * 0.98 + 0.01;
  vPuff = vec2((mod(cell, 4.0) + px.x) * 0.25, (floor(cell * 0.25) + px.y) * 0.125);
}
#define instanceMatrix litM
`;
function puffMaterial(tex, uniform, sun) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, depthWrite: false });
  m.name = 'track dust';
  m.onBeforeCompile = (s) => {
    s.uniforms.uLit = uniform; s.uniforms.uLitSun = sun; s.uniforms.uPuffs = { value: tex };
    s.vertexShader = PUFF + s.vertexShader.replace(START, 'void main() {\n  litPut();').replace('#include <project_vertex>', `#include <project_vertex>
  vNormal = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);      // (lit as the road it comes from)
  gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - min(0.5, 0.5 * length(litM[0].xyz) / max(length(mvPosition.xyz), 0.1))), 1.0);`);
    s.fragmentShader = 'uniform sampler2D uPuffs;\nvarying vec2 vPuff;\nvarying vec4 vPuffL;\nvarying vec4 vPuffC;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  { float thick = texture2D(uPuffs, vPuff + vec2(0.0, 0.5)).r; diffuseColor = vec4(vPuffC.rgb * (0.55 + 0.9 * (dot(texture2D(uPuffs, vPuff).rgb, vPuffL.rgb) + vPuffL.a)), vPuffC.a * thick); if (diffuseColor.a < 0.004) discard; }`);
  };
  m.customProgramCacheKey = () => 'track-litter-dust';
  return m;
}

// ---------------------------------------------------------------- the Blender units: tools/race/blender/litter.py says how a file is laid out
const files = new Map();
const unitFile = (url) => files.get(url) || files.set(url, fetch(import.meta.env.BASE_URL + url).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then((buf) => {
  const D = new DataView(buf), out = new Map(), n = D.getUint32(0, true);
  for (let k = 0, o = 4; k < n; k++) {
    const l = D.getUint8(o); let name = ''; for (let i = 0; i < l; i++) name += String.fromCharCode(D.getUint8(o + 1 + i));
    o += 1 + l; const c = D.getUint32(o, true), t = D.getUint32(o + 4, true); o += 8;
    out.set(name, { buf, at: o, corners: c, count: t }); o += c * 16 + t * 2;
  }
  return out;
})).get(url);
// a unit's shape as drawn here: its corners, and four more for the shade it throws
function shapeOf(u, K) {
  const C = u.corners, D = new DataView(u.buf, u.at), pos = new Float32Array((C + 4) * 3), nor = new Int8Array((C + 4) * 4), col = new Uint8Array((C + 4) * 4), kin = new Uint8Array((C + 4) * 4), idx = new Uint16Array(u.count + 6);
  let lo = 9, hi = -9, ex = 0, ez = 0;
  for (let i = 0; i < C; i++) { const y = D.getInt16(i * 16 + 2, true) / 20000; if (y < lo) lo = y; if (y > hi) hi = y; }
  lo *= 0.8;                                                                   // (what the model has under the ground comes up onto the tarmac, but for a little)
  const H = hi - lo, k = [Math.round(Math.min(0.45, K.glow || 0) * 255), Math.min(255, Math.round(H / 0.5 * 255)), Math.min(255, Math.round((K.sway || 0) * 255)), Math.min(255, Math.round(K.see * 2.55))];
  for (let i = 0; i < C; i++) {
    const b = i * 16, x = D.getInt16(b, true) / 20000, z = D.getInt16(b + 4, true) / 20000;
    pos[i * 3] = x; pos[i * 3 + 1] = D.getInt16(b + 2, true) / 20000 - lo; pos[i * 3 + 2] = z; ex += x * x; ez += z * z;
    for (let j = 0; j < 3; j++) { nor[i * 4 + j] = D.getInt8(b + 8 + j); const v = D.getUint8(b + 12 + j) / 255, li = v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; col[i * 4 + j] = Math.min(255, Math.round(255 * Math.sqrt(li * (K.pale || 1)))); }
    col[i * 4 + 3] = D.getUint8(b + 15); kin.set(k, i * 4);
  }
  ex = 2.1 * Math.sqrt(ex / C); ez = 2.1 * Math.sqrt(ez / C);                   // (its shade as wide as most of it, not as its farthest blade)
  for (let i = 0; i < 4; i++) { const sx = i & 1 ? 1 : -1, sz = i & 2 ? 1 : -1, q = C + i; pos[q * 3] = sx * ex * 1.25; pos[q * 3 + 2] = sz * ez * 1.25; nor[q * 4] = sx * 127; nor[q * 4 + 2] = sz * 127; kin.set(k, q * 4); kin[q * 4] = 255; col[q * 4 + 3] = Math.round(255 * (K.shade ?? 1)); }
  // (the shade first: it lies under the thing, and both write their depth)
  idx.set([C, C + 2, C + 1, C + 1, C + 2, C + 3]); idx.set(new Uint16Array(u.buf.slice(u.at + C * 16, u.at + C * 16 + u.count * 2)), 6);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
  g.setAttribute('aLitC', new THREE.BufferAttribute(col, 4, true)); g.setAttribute('aLitK', new THREE.BufferAttribute(kin, 4, true)); g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 0.2);
  return g;
}

// The same shape for a bit too far off to see it well: a leaf or each leaf of a drift by its four outermost corners (`rough` 'leaf'), a stone or a bit of rubber by the six outermost ('lump'). It shares
// the fine one's lists and has only an order of its own, so it costs the card nothing but some hundred figures (26 Dec 2026: a park's leaves were a quarter of all a frame drew there).
function roughOf(g, how) {
  const P = g.attributes.position.array, I = g.index.array, n = P.length / 3 - 4, over = Int32Array.from({ length: n }, (_, i) => i), at = new Map(), of = new Map(), out = [...I.subarray(0, 6)];
  const top = (i) => { while (over[i] !== i) i = over[i] = over[over[i]]; return i; };
  for (let i = 0; i < n; i++) { const key = `${P[i * 3]},${P[i * 3 + 1]},${P[i * 3 + 2]}`; if (at.has(key)) over[top(i)] = top(at.get(key)); else at.set(key, i); }
  for (let t = 6; t < I.length; t += 3) { over[top(I[t])] = top(I[t + 1]); over[top(I[t + 1])] = top(I[t + 2]); }
  for (let t = 6; t < I.length; t += 3) { const r = top(I[t]); if (!of.has(r)) of.set(r, []); of.get(r).push(I[t], I[t + 1], I[t + 2]); }
  const V = (i) => new THREE.Vector3().fromArray(P, i * 3), most = (l, f) => l.reduce((a, b) => (f(b) > f(a) ? b : a));
  for (const l of of.values()) {
    if (l.length < 12) continue;                                                  // (a stalk)
    const mid = l.reduce((v, i) => v.add(V(i)), new THREE.Vector3()).divideScalar(l.length), up = new THREE.Vector3();
    for (let t = 0; t < l.length; t += 3) { const a = V(l[t]); up.add(V(l[t + 1]).sub(a).cross(V(l[t + 2]).sub(a))); }
    if (how === 'lump') {
      const [x, X, y, Y, z, Z] = [[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]].map((d) => { const w = new THREE.Vector3(...d); return most(l, (i) => V(i).dot(w)); });
      for (const [a, b, c] of [[X, Y, Z], [Z, Y, x], [x, Y, z], [z, Y, X], [X, y, z], [z, y, x], [x, y, Z], [Z, y, X]]) {
        const u = V(a), w = V(b).sub(u).cross(V(c).sub(u)); if (w.dot(u.sub(mid)) >= 0) out.push(a, b, c); else out.push(a, c, b);
      }
      continue;
    }
    const a = most(l, (i) => V(i).distanceToSquared(mid)), b = most(l, (i) => V(i).distanceToSquared(V(a))), side = V(b).sub(V(a)).cross(up).normalize();
    // (as wide as makes it the leaf's own size: a maple's tips stand out further than it is broad)
    const wide = up.length() / 2 / V(a).distanceTo(V(b)), out2 = (i) => V(i).sub(V(a)).dot(side);
    const c = most(l, (i) => -Math.abs(out2(i) - wide)), d = most(l, (i) => -Math.abs(out2(i) + wide));
    out.push(a, c, b, a, b, d);      // (the way round that faces `up`: side is to the right of a to b seen from above)
    const u = V(a), w = V(c).sub(u).cross(V(b).sub(u)); if (w.dot(up) < 0) { out.length -= 6; out.push(a, b, c, a, d, b); }
  }
  const r = new THREE.BufferGeometry();
  for (const k in g.attributes) r.setAttribute(k, g.attributes[k]);
  r.setIndex(new THREE.BufferAttribute(new Uint16Array(out), 1)); r.boundingSphere = g.boundingSphere;
  return r;
}

// the dust a wheel raises: puffs a second where much lies, how thick, how light, how wide, and the share of the car's speed it is drawn along at (the air behind a car goes with it:
// dust that stood where it was raised was past the camera behind the car in a quarter of a second, and nobody saw it)
export const DUST = { rate: 40, ratePhone: 14, thick: 1.3, tone: 1.25, wide: 1, along: 0.5 };
// ... and over a bed of loose gravel (`bed`): a rear wheel's puffs a second at speed (a front one's are a third)
export const BED = { rate: 48, ratePhone: 20, thick: 0.76, thickPhone: 1.05, tone: 1.25, along: 0.4 };
let seed = 77003;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const hue = (a, b, t) => { const q = (sh) => { const v = (((a >> sh) & 255) * (1 - t) + ((b >> sh) & 255) * t) / 255; return Math.round(63 * Math.sqrt(v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); }; return q(16) + 64 * q(8) + 4096 * q(0); };
const slope = (g) => Math.max(0, Math.min(1023, Math.round(g * 1000) + 512));

function poolOf(g, mat, cap, r, name) {
  const im = new THREE.InstancedMesh(g, mat, cap);
  im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceMatrix.array.fill(0);
  im.name = `track litter, ${name}`; im.count = 0; im.matrixAutoUpdate = false; im.castShadow = false; im.receiveShadow = true; im.renderOrder = 2.4; im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 400);
  haze.inAside(im, false);
  return { im, a: im.instanceMatrix.array, ids: new Int32Array(cap), n: 0, cap, r };
}

export function createLitter({ world, phone = false, sun, kinds = BITS, units = ['data/litter/units.bin'], mayLand = null, sound = null, room = 0, most = 26, bed = null, puffs = 0 }) {
  const NAMES = Object.keys(kinds), K = NAMES.map((n) => ({ see: 30, lift: 1, out: 1, spin: 2, float: 0, sway: 0, wind: 0, air: 0, back: 0, rattle: 0, spare: 0, phone: 0.4, curl: 0, whirl: 1, shade: 1, stay: false, rough: '', flat: false, fine: 15, ...kinds[n] })), M = K.length;
  for (const k of K) { if (phone) { k.fine *= 0.6; k.see *= 0.65; k.spare = Math.ceil(k.spare * 0.5); } k.br = k.breaks ? NAMES.indexOf(k.breaks[0]) : -1; k.bn = k.breaks ? k.breaks[1] : 0; }
  const U = { value: new THREE.Vector4(0, 0, 0, 0.7) }, SUN = { value: new THREE.Vector3(0, 1, 0) };
  // every bit's figures, as the card reads them: where it left, its size (under 0: gone once down) | where it lies, its turn | when it left, for how long,
  // how high, its turns | the ground's slope there, its tint, a bend in its way (x, z)
  let N = 0, A = null, KIND = null, SLOT = null, NEXT = null, made = false, fine = null, awake = 0, free = null, nFree = 0, here = false;
  let bx0 = 1e9, bx1 = -1e9, bz0 = 1e9, bz1 = -1e9;   // (the box all of it lies in: nothing is asked with the car away from it)
  const reachOf = (x, z) => { if (x < bx0) bx0 = x; if (x > bx1) bx1 = x; if (z < bz0) bz0 = z; if (z > bz1) bz1 = z; };
  const HEAD = new Int32Array(HASH).fill(-1), spare0 = new Int32Array(M), spareN = new Int32Array(M), spareAt = new Int32Array(M);
  // (a kind has a pool of copies near the car, and those that say `rough` a second one of the plainer shape, from `fine` m on: PIN which of them a bit is in)
  const pools = [], dirty = new Uint8Array(M * 2), FAR_OF = new Int8Array(M).fill(-1); let PIN = null;
  let fx = 1e9, fz = 1e9, now = 0, level = 1, thrown = 0, blown = 0, brought = 0, raised = 0, rattled = -1;
  const cellOf = (x, z) => ((Math.floor(x / CELL) * 73856093) ^ (Math.floor(z / CELL) * 19349663)) & (HASH - 1);
  function link(i) { const c = cellOf(A[i * S + 4], A[i * S + 6]); NEXT[i] = HEAD[c]; HEAD[c] = i; }
  function unlink(i) {
    const c = cellOf(A[i * S + 4], A[i * S + 6]); let j = HEAD[c];
    if (j === i) { HEAD[c] = NEXT[i]; return; }
    while (j >= 0) { const n = NEXT[j]; if (n === i) { NEXT[j] = NEXT[i]; return; } j = n; }
  }

  // ---- the copies round (x, z)
  function add(i, k) {
    const o = i * S;
    if (FAR_OF[k] >= 0) { const dx = A[o + 4] - fx, dz = A[o + 6] - fz, f = K[k].fine * (level > 0.9 ? 1 : level > 0.6 ? 0.6 : 0); if (dx * dx + dz * dz > f * f) k = FAR_OF[k]; }
    const p = pools[k];
    if (p.n >= p.cap) return;
    const a = p.a, d = p.n * S;
    for (let q = 0; q < S; q++) a[d + q] = A[o + q];
    p.ids[p.n] = i; SLOT[i] = p.n++; PIN[i] = k; dirty[k] = 1;
  }
  function fillCell(c, d, x, z, keep) {
    for (let i = HEAD[((c * 73856093) ^ (d * 19349663)) & (HASH - 1)]; i >= 0; i = NEXT[i]) {
      const o = i * S, px = A[o + 4], pz = A[o + 6], dx = px - x, dz = pz - z, r = pools[KIND[i]].r;
      // (other squares may share its list: a bit is taken with its own alone)
      if (dx * dx + dz * dz < r * r && (i & 63) < keep && Math.floor(px / CELL) === c && Math.floor(pz / CELL) === d && A[o] !== 0 && (A[o + 3] > 0 || now < A[o + 8] + A[o + 9])) add(i, KIND[i]);
    }
  }
  function fill(x, z) {
    fx = x; fz = z;
    for (let k = 0; k < pools.length; k++) { const p = pools[k]; for (let j = 0; j < p.n; j++) SLOT[p.ids[j]] = -1; p.n = 0; dirty[k] = 1; }
    // (by the squares of the ground round it, the nearest first: a lap may have a hundred thousand bits, and where a pool is full it is the farthest that are left out)
    const keep = Math.round(level * 64), cx = Math.floor(x / CELL), cz = Math.floor(z / CELL), R = Math.ceil(widestSeen / CELL);
    for (let ring = 0; ring <= R; ring++) for (let a = -ring; a <= ring; a++) for (let b = -ring; b <= ring; b += a === -ring || a === ring ? 1 : 2 * ring || 1) fillCell(cx + a, cz + b, x, z, keep);
    for (let k = 0; k < pools.length; k++) { const s = pools[k].im.boundingSphere; s.center.set(x, 0, z); s.radius = 400; }
  }
  // a bit's sixteen figures again, for the card
  function sent(i) {
    const j = SLOT[i];
    if (j < 0) { add(i, KIND[i]); return; }
    const k = PIN[i];
    const a = pools[k].a, d = j * S, o = i * S;
    for (let q = 0; q < S; q++) a[d + q] = A[o + q];
    dirty[k] = 1;
  }

  // ---- a bit leaves: at (vx, vz) m/s over the ground and vy up; share: how much of the way it comes back
  let near = -1;                                       // (the lap point the car that moves it is by, for the place's own `mayLand`)
  let lofted = 0;                                      // (how much of what the wind takes, leaves above all, has been thrown up so far: `WHIRLS` below)
  function fly(i, vx, vy, vz) {
    const k = K[KIND[i]], o = i * S, x0 = A[o + 4], y0 = A[o + 5], z0 = A[o + 6];
    const T = 2 * vy / G * (1 + k.float) + 0.12 + 0.1 * rnd(), go = T * (0.62 - 0.12 * Math.min(1, k.float));
    let dx = vx * go, dz = vz * go, bx = 0, bz = 0;
    if (k.back > 0) { bx = dx * k.back * 0.8; bz = dz * k.back * 0.8; dx *= 1 - k.back; dz *= 1 - k.back; }
    if (k.curl > 0) { const c = k.curl * (rnd() - 0.5) * 2; bx -= dz * c; bz += dx * c; }
    if (mayLand) for (let q = 0; q < 4 && !mayLand(x0 + dx, z0 + dz, near); q++) { if (q === 3) { dx = dz = 0; break; } dx *= 0.5; dz *= 0.5; }
    const x = x0 + dx, z = z0 + dz;
    unlink(i);
    A[o] = x0; A[o + 1] = y0; A[o + 2] = z0;
    A[o + 4] = x; A[o + 5] = world.floorAt(x, z, y0 + 0.4); A[o + 6] = z;
    A[o + 8] = now; A[o + 9] = T; A[o + 10] = Math.min(1.6, vy * vy / (2 * G) * (1 + 0.5 * k.float)); A[o + 11] = k.spin * (rnd() < 0.5 ? 1 : 0.5) | 0;
    A[o + 14] = bx; A[o + 15] = bz;
    link(i); sent(i); lofted += k.wind;
    if (now + T > awake) awake = now + T;
  }
  // one of a kind's spares, from (x, y, z): what breaks off, falls off a tyre or is only thrown up for the moment (`gone`)
  function loose(k, x, y, z, size, tint, vx, vy, vz, gone) {
    if (!spareN[k]) return;
    const i = spare0[k] + spareAt[k]; spareAt[k] = (spareAt[k] + 1) % spareN[k];
    const o = i * S;
    if (A[o] !== 0 || A[o + 4] !== 0) unlink(i);
    A[o + 3] = gone ? -size : size; A[o + 4] = x; A[o + 5] = y; A[o + 6] = z; A[o + 7] = rnd() * 6.283; A[o + 12] = 512 + 1024 * 512; A[o + 13] = tint;
    link(i); fly(i, vx, vy, vz);
  }
  const flying = (i) => now < A[i * S + 8] + A[i * S + 9];
  // some of what a drift is made of, thrown at (vx, vz) and vy up, each a little otherwise; the drift is the smaller for it
  function shed(i, n, vx, vy, vz) {
    const k = K[KIND[i]], o = i * S, kb = K[k.br], x = A[o + 4], y = A[o + 5], z = A[o + 6];
    for (; n > 0; n--) {
      const a = rnd() * 6.283, r = 0.45 * Math.sqrt(rnd()), f = 0.35 + 1.1 * rnd(), l = Math.sqrt(vx * vx + vz * vz) * 0.3 + 0.4;
      loose(k.br, x + Math.cos(a) * r, y + 0.02, z + Math.sin(a) * r, 0.75 + 0.4 * rnd(), HUES[k.br][(rnd() * 3) | 0], vx * f + (rnd() - 0.5) * 2 * l, vy * (0.35 + 1.1 * rnd()), vz * f + (rnd() - 0.5) * 2 * l, rnd() < 0.35);
    }
    if (A[o + 3] > 0.5) { A[o + 3] *= 0.9; sent(i); }
  }

  // ---- a wheel at (x1, z1), at (x0, z0) a frame ago, `hw` half its width: what lies in its way
  let hits = 0;
  function roll(x0, z0, x1, z1, y, hw, v, ux, uz, spin) {
    const wx = x1 - x0, wz = z1 - z0, l2 = wx * wx + wz * wz, pad = hw + 0.32;
    const c0 = Math.floor((Math.min(x0, x1) - pad) / CELL), c1 = Math.floor((Math.max(x0, x1) + pad) / CELL), d0 = Math.floor((Math.min(z0, z1) - pad) / CELL), d1 = Math.floor((Math.max(z0, z1) + pad) / CELL);
    for (let c = c0; c <= c1; c++) for (let d = d0; d <= d1; d++) {
      let i = HEAD[((c * 73856093) ^ (d * 19349663)) & (HASH - 1)];
      while (i >= 0 && hits < most) {
        const next = NEXT[i], o = i * S, px = A[o + 4] - x0, pz = A[o + 6] - z0;
        let t = l2 > 1e-6 ? (px * wx + pz * wz) / l2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
        const ex = px - wx * t, ez = pz - wz * t, e2 = ex * ex + ez * ez;
        if (e2 < pad * pad && A[o + 3] > 0 && Math.abs(A[o + 5] - y) < 0.5 && !flying(i)) strike(i, Math.sqrt(e2) - hw, ex * -uz + ez * ux, v, ux, uz, spin);
        i = next;
      }
    }
  }
  // off: m past the tyre's side (under 0: run over); side: which side of its middle; (ux, uz) the way the car goes
  function strike(i, off, side, v, ux, uz, spin) {
    const kd = KIND[i], k = K[kd], q = Math.min(1, v / 30), r = rnd();
    // (beside the tyre only what is light is blown along a little, and only at speed)
    if (off > 0 && (v < 12 || k.lift < 0.5 || rnd() > 0.45 * (1 - off / 0.32))) return;
    if (off <= 0 && r > 0.9) return;
    const soft = off > 0 ? 0.45 : 1, out = (side < 0 ? -1 : 1) * (0.25 + (0.4 + 2.4 * q) * rnd()) * k.out * soft, up = (0.55 + (0.5 + 2.7 * q) * rnd() * rnd() + 0.35 * Math.min(4, spin) * rnd()) * k.lift * soft;
    // (most are left behind on the road, a few carried along by the tyre; a wheel that spins throws them back)
    const on = v * (0.03 + 0.26 * rnd() * rnd()) * soft - spin * (0.3 + 0.4 * rnd());
    if (k.stay && k.br < 0) return;
    hits++; thrown++;
    if (k.stay) { shed(i, Math.max(1, Math.round(k.bn * soft * (0.4 + 0.6 * level) * (0.35 + 0.65 * q))), ux * on - uz * out, up, uz * on + ux * out); return; }
    if (k.rattle > 0 && sound && off <= 0 && now - rattled > 0.07) { rattled = now; sound('pebble', k.rattle * (0.25 + 0.75 * q)); }
    if (k.br >= 0 && off <= 0) {
      const o = i * S, x = A[o + 4], y = A[o + 5], z = A[o + 6], kb = K[k.br];
      for (let n = Math.round(k.bn * (0.5 + 0.5 * level)); n > 0; n--) loose(k.br, x + (rnd() - 0.5) * 0.12, y, z + (rnd() - 0.5) * 0.12, 0.6 + 1.3 * rnd() * rnd(), hue(kb.tint?.[0] ?? 0xffffff, kb.tint?.[1] ?? 0xffffff, rnd()),
        ux * v * 0.2 * rnd() - uz * (rnd() - 0.5) * 3 * (0.3 + q), 0.6 + 2 * q * rnd(), uz * v * 0.2 * rnd() + ux * (rnd() - 0.5) * 3 * (0.3 + q), rnd() < 0.4);
      A[o + 3] *= 0.86;                                // (and what is left of it is smaller)
    }
    fly(i, ux * on - uz * out, up, uz * on + ux * out);
  }
  // ---- the wind behind a car, its tail from (x0, z0) to (x1, z1) this frame: light things near its way stir, drawn after it and in towards its middle
  let widest = 0, widestSeen = 0;          // (m: how far off a kind feels it at most; how far off one is seen)
  function gust(x0, z0, x1, z1, y, half, v, ux, uz) {
    const wx = x1 - x0, wz = z1 - z0, l2 = wx * wx + wz * wz, pad = half + widest;
    if (l2 < 1e-6) return;
    const c0 = Math.floor((Math.min(x0, x1) - pad) / CELL), c1 = Math.floor((Math.max(x0, x1) + pad) / CELL), d0 = Math.floor((Math.min(z0, z1) - pad) / CELL), d1 = Math.floor((Math.max(z0, z1) + pad) / CELL), push = Math.min(1.4, (v / 25) * (v / 25)), stir = Math.min(1.15, v / 24);
    for (let c = c0; c <= c1; c++) for (let d = d0; d <= d1; d++) {
      let i = HEAD[((c * 73856093) ^ (d * 19349663)) & (HASH - 1)];
      while (i >= 0 && hits < most) {
        const next = NEXT[i], k = K[KIND[i]], o = i * S;
        if (k.wind > 0 && A[o + 3] > 0) {
          const px = A[o + 4] - x0, pz = A[o + 6] - z0, t = (px * wx + pz * wz) / l2;
          if (t >= 0 && t < 1) {                       // (passed by the tail in this very frame: once a car)
            const side = px * -uz + pz * ux, off = Math.max(0, Math.abs(side) - half), f = 1 - off / (k.air || 1), kf = k.stay && k.br >= 0 ? K[k.br] : k, w = kf.whirl > 1 ? stir : push;
            if (f > 0 && Math.abs(A[o + 5] - y) < 0.7 && rnd() < k.wind * w * f * 1.3 && !flying(i)) {
              const g = w * (0.35 + 0.65 * f), on = v * (0.05 + 0.16 * rnd()) * f, inn = -Math.sign(side) * (0.2 + 0.9 * rnd()) * g * (off > 0 ? 1 : -0.6);
              hits++; blown++;
              const r = rnd(), up = (0.35 + 1.5 * r * g + (kf.whirl - 1) * (0.25 + r * r) * g) * (0.5 + 0.5 * kf.lift);
              if (k.stay) shed(i, k.br < 0 ? 0 : Math.ceil(k.bn * f * 0.5 * level), ux * on - uz * inn, up, uz * on + ux * inn);
              else fly(i, ux * on - uz * inn, up, uz * on + ux * inn);
            }
          }
        }
        i = next;
      }
    }
  }

  // ---- the wind that goes over the land: a few of the light ones round the camera, picked anew each frame, go along with a gust
  function breeze(gustAt, wx, wz) {
    if (!made || !here) return;
    for (let q = phone ? 4 : 10; q > 0; q--) {
      const kd = (rnd() * M) | 0, k = K[kd], p = pools[kd], pf = FAR_OF[kd] < 0 ? null : pools[FAR_OF[kd]], n = p.n + (pf ? pf.n : 0);
      if (!n || k.wind < 0.5 || k.stay) continue;
      const j = (rnd() * n) | 0, i = j < p.n ? p.ids[j] : pf.ids[j - p.n], o = i * S;
      if (A[o + 3] <= 0 || flying(i)) continue;
      const g = gustAt(A[o + 4], A[o + 6]);
      if (g < 0.35 || rnd() > g * g * k.wind) continue;
      const v = 1.2 + 3.4 * g * rnd(), c = (rnd() - 0.5) * 1.4;
      fly(i, wx * v - wz * c, 0.3 + 1.5 * g * rnd() * rnd(), wz * v + wx * c);
    }
  }
  // one of a kind's spares, from (x, y, z) up in a tree to the ground under it, along with the wind
  function fall(kind, x, y, z, tint, vx, vz) {
    const k = NAMES.indexOf(kind);
    if (!made || !here || k < 0 || !spareN[k]) return;
    const ground = world.heightAt(x, z), T = Math.max(1.5, (y - ground) / (1.1 + 0.7 * rnd())), i = spare0[k] + spareAt[k], o = i * S; spareAt[k] = (spareAt[k] + 1) % spareN[k];
    if (A[o] !== 0 || A[o + 4] !== 0) unlink(i);
    const lx = x + vx * T * 0.7, lz = z + vz * T * 0.7;
    A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = 0.8 + 0.4 * rnd(); A[o + 4] = lx; A[o + 5] = world.floorAt(lx, lz, y); A[o + 6] = lz; A[o + 7] = rnd() * 6.283;
    A[o + 8] = now; A[o + 9] = T; A[o + 10] = 0; A[o + 11] = 2 + ((rnd() * 3) | 0); A[o + 12] = 512 + 1024 * 512; A[o + 13] = HUES[k][Math.min(2, (tint * 3) | 0)]; A[o + 14] = (rnd() - 0.5) * 2.4; A[o + 15] = (rnd() - 0.5) * 2.4;
    link(i); sent(i); if (now + T > awake) awake = now + T;
  }

  // ---- dust
  let puff = null, pa = null, pn = 0, pAt = 0, pLast = -9, pDirty = false;
  function raise(x, y, z, vx, vy, vz, life, size, grow, alpha, r, g, b, rise) {
    if (!pa) return;
    const o = pAt * S; pAt = (pAt + 1) % pn; raised++;
    pa[o] = x; pa[o + 1] = y; pa[o + 2] = z; pa[o + 3] = now; pa[o + 4] = vx; pa[o + 5] = vy; pa[o + 6] = vz; pa[o + 7] = life;
    pa[o + 8] = size; pa[o + 9] = grow; pa[o + 10] = alpha; pa[o + 11] = Math.floor(rnd() * 16) + rnd() * 0.99; pa[o + 12] = r; pa[o + 13] = g; pa[o + 14] = b; pa[o + 15] = rise;
    pDirty = true; if (now + life > pLast) pLast = now + life;
  }
  // under a wheel at (x, z): what lies fine there flies up as crumbs seen for a moment and as dust, by how much there is of it
  const LIES = new Float32Array(FINE), iRoll = NAMES.indexOf('roll'), iCrumb = NAMES.indexOf('crumb'), iStone = NAMES.indexOf('stone'), iSoil = NAMES.indexOf('soil'), iNeedles = NAMES.indexOf('needles'), iClod = NAMES.indexOf('clod'), iTurf = NAMES.indexOf('turf');
  const tintOf = (i) => (i >= 0 && K[i].tint ? [0, 0.5, 1].map((t) => hue(K[i].tint[0], K[i].tint[1], t)) : [262143, 262143, 262143]), HUES = NAMES.map((_, i) => tintOf(i));
  function crumbs(k, much, x, y, z, v, vx, vz, ux, uz, side, size, dt) {
    if (k < 0 || rnd() > much * Math.min(1, v / 18) * dt * level) return;
    const q = Math.min(1, v / 30), out = side * (0.2 + 2.2 * q * rnd()) + (rnd() - 0.5), on = v * (0.05 + 0.3 * rnd() * rnd());
    loose(k, x - ux * 0.25 * rnd() + (rnd() - 0.5) * 0.16, y + 0.02, z - uz * 0.25 * rnd() + (rnd() - 0.5) * 0.16, size * (0.45 + 0.4 * rnd()), HUES[k][(rnd() * 3) | 0], ux * on - uz * out, 0.7 + 2.6 * q * rnd(), uz * on + ux * out, true);
  }
  function stir(x, y, z, v, vx, vz, ux, uz, side, spin, dt, share) {
    const go = Math.min(1, Math.max(0, (v - 2) / 20)) + 0.35 * Math.min(1, spin / 4);
    if (go <= 0) return;
    const rub = LIES[0], gri = LIES[1], nee = LIES[2], soi = LIES[3], pow = LIES[4], dus = LIES[5], air = LIES[6];
    crumbs(rnd() < 0.5 ? iRoll : iCrumb, 20 * rub * share, x, y, z, v, vx, vz, ux, uz, side, 1, dt);
    crumbs(iStone, 24 * gri * share, x, y, z, v, vx, vz, ux, uz, side, 0.8, dt);
    crumbs(iNeedles, 14 * nee * share, x, y, z, v, vx, vz, ux, uz, side, 0.55, dt);
    crumbs(iSoil, 18 * soi * share, x, y, z, v, vx, vz, ux, uz, side, 1, dt);
    const much = 0.75 * dus + 0.9 * gri + 0.8 * soi + 1.3 * pow + 0.15 * nee + 0.12 * rub;
    if (much < 0.03 || rnd() > Math.min(1, much) * (phone ? DUST.ratePhone : DUST.rate) * go * share * air * level * dt) return;
    // (the colour of what it comes from: dust off tarmac, soil browner, powder paler; never brighter than what the light gives the road's own grit)
    const s = soi + 0.5 * nee, p = pow * 1.5, d = dus + gri + 0.12 * rub, w = 1 / (s + p + d + 1e-3), keep = DUST.along + 0.35 * rnd(), out = side * (0.2 + 0.9 * rnd()) * (0.4 + go);
    raise(x - ux * 0.3, y + 0.05, z - uz * 0.3, vx * keep - uz * out, 0.25 + 0.9 * rnd() * go, vz * keep + ux * out, 0.8 + 0.9 * rnd(), (0.26 + 0.2 * rnd()) * DUST.wide, (1 + 1.3 * rnd() * go) * (0.55 + 0.45 * air) * DUST.wide, (0.28 + 0.4 * Math.min(1, much)) * (0.5 + 0.5 * go) * (0.35 + 0.65 * air) * DUST.thick,
      (0.32 * d + 0.2 * s + 0.44 * p) * w * DUST.tone, (0.29 * d + 0.155 * s + 0.415 * p) * w * DUST.tone, (0.25 * d + 0.11 * s + 0.36 * p) * w * DUST.tone, 0.05 + 0.08 * rnd());
  }

  // under a wheel on a bed of gravel: a cloud that rolls out behind the car, the rear wheels' most, more of it as they spin or slide, and small stones and sand in it
  function plough(much, x, y, z, v, vx, vz, ux, uz, side, spin, dt, share, slide) {
    const go = Math.min(1, Math.max(0, (v - 1.5) / 16)) + 0.5 * Math.min(1, spin / 4) + 0.5 * slide;
    if (go <= 0) return;
    near = -1;
    crumbs(iStone, 9 * much * share * (1 + spin + 2 * slide), x, y, z, v, vx, vz, ux, uz, side, 0.9, dt);
    crumbs(iSoil, 11 * much * share * (1 + spin + 2 * slide), x, y, z, v, vx, vz, ux, uz, side, 0.9, dt);
    if (rnd() > (phone ? BED.ratePhone : BED.rate) * much * Math.min(1.5, go) * share * (0.4 + 0.6 * level) * dt) return;
    const big = Math.min(1, go), keep = BED.along * (0.6 + 0.8 * rnd()), out = side * (0.3 + 1.1 * rnd()) * (0.4 + big), t = BED.tone * (0.9 + 0.2 * rnd());
    raise(x - ux * 0.35, y + 0.08, z - uz * 0.35, vx * keep - uz * out, 0.35 + 0.9 * rnd() * big, vz * keep + ux * out, 1.1 + 1.1 * rnd(), 0.35 + 0.25 * rnd(), (1.5 + 1.7 * rnd()) * (0.4 + 0.6 * big), (phone ? BED.thickPhone : BED.thick) * (0.35 + 0.65 * big), 0.36 * t, 0.315 * t, 0.26 * t, 0.08 + 0.12 * rnd());
  }

  // ---- how thick the air is with it round a place, for whoever asks (src/thickair.js): the dust that hangs there, and the leaves a car has whirled up a moment ago (WHIRLS: where,
  // when, how many; one for each 0.08 s that a car throws some up, good for 0.9 s)
  const WHIRLS = new Float32Array(48 * 4).fill(-99), OWED = new Float32Array(CARS + 2), SAID = new Float32Array(CARS + 2).fill(-9);
  let whirlAt = 0, whirled = -9;
  function whirls(s, x, z, much) {
    OWED[s] += much;
    if (now - SAID[s] < 0.08) return;
    if (OWED[s] > 0.5) { WHIRLS[whirlAt] = x; WHIRLS[whirlAt + 1] = z; WHIRLS[whirlAt + 2] = whirled = now; WHIRLS[whirlAt + 3] = OWED[s]; whirlAt = (whirlAt + 4) % WHIRLS.length; }
    OWED[s] = 0; SAID[s] = now;
  }
  thickens((x, y, z) => {
    if (!here) return 0;
    let k = 0, leaves = 0;
    if (now < whirled + 0.9) for (let o = 0; o < WHIRLS.length; o += 4) {
      const s = (now - WHIRLS[o + 2]) / 0.9, dx = WHIRLS[o] - x, dz = WHIRLS[o + 1] - z, q = (dx * dx + dz * dz) / 20;
      if (s < 1 && q < 1) leaves += WHIRLS[o + 3] * (1 - s) * (1 - q);
    }
    if (pa && now < pLast) for (let o = 0; o < pn * S; o += S) {
      const age = now - pa[o + 3], s = age / pa[o + 7];
      if (!(s >= 0 && s < 1)) continue;
      const way = (1 - Math.exp(-2.3 * age)) / 2.3, r = 0.5 * (pa[o + 8] + pa[o + 9] * Math.sqrt(s)) + 0.6, dx = pa[o] + pa[o + 4] * way - x, dy = pa[o + 1] + pa[o + 5] * way + pa[o + 15] * age - y, dz = pa[o + 2] + pa[o + 6] * way - z, q = (dx * dx + dy * dy + dz * dz) / (r * r);
      if (q < 1) k += pa[o + 10] * Math.min(1, 10 * s) * (1 - s) * Math.sqrt(1 - s) * (1 - q);
    }
    return k + Math.min(0.6, leaves * 0.02);      // (however many they are, there is clear air between them)
  });

  // ---- what a car does in a frame. id: whose (its lap point and what its tyres carry are kept by it)
  const seats = new Map(), W0 = new Float32Array((CARS + 2) * 8), HAS = new Float32Array((CARS + 2) * 8), LAP = new Int32Array(CARS + 2).fill(-1), WHEN = new Float32Array(CARS + 2).fill(-9);
  function seat(id) {
    let s = seats.get(id);
    if (s === undefined) {
      let old = 1; for (let k = 1; k < CARS + 2; k++) if (WHEN[k] < WHEN[old]) old = k;
      for (const [q, k] of seats) if (k === old) { seats.delete(q); break; }
      seats.set(id, (s = old)); LAP[s] = -1; for (let q = 0; q < 8; q++) { W0[s * 8 + q] = NaN; HAS[s * 8 + q] = 0; }
    }
    return s;
  }
  function drives(car, s, dt, own) {
    const sn = Math.sin(car.yaw), cs = Math.cos(car.yaw), hx = sn, hz = -cs, sx = cs, sz = sn, vx = hx * car.vx + sx * car.vy, vz = hz * car.vx + sz * car.vy, v = Math.sqrt(vx * vx + vz * vz), spec = car.spec;
    const ux = v > 0.5 ? vx / v : hx, uz = v > 0.5 ? vz / v : hz, ht = spec.track / 2, a = car.a, b = car.b ?? spec.wheelbase / 2, tw = spec.tyreWidth, was = s * 8, again = now - WHEN[s] < 0.3;
    WHEN[s] = now;
    const before = lofted;
    if (fine) LAP[s] = near = fine.nearest(car.x, car.z, car.y, LAP[s]); else near = -1;
    for (let w = 0; w < 4; w++) {
      const along = w < 2 ? a : -b, side = w & 1 ? 1 : -1, x = car.x + hx * along + sx * side * ht, z = car.z + hz * along + sz * side * ht, x0 = W0[was + w * 2], z0 = W0[was + w * 2 + 1];
      W0[was + w * 2] = x; W0[was + w * 2 + 1] = z;
      const mx = x - x0, mz = z - z0;
      if (!again || !(mx * mx + mz * mz < 25)) continue;                       // (put there, or not seen for a while)
      const spin = Math.min(9, Math.abs((w < 2 ? car.slipVF : car.slipVR) || 0));
      if (v < 0.6 && spin < 1) continue;
      roll(x0, z0, x, z, car.y, 0.02 + 0.5 * (tw ? tw[w < 2 ? 0 : 1] : 0.24), v, ux, uz, spin);
      const loam = bed ? bed(x, z) : 0;
      if (loam > 0) { const p = near; plough(w < 2 ? loam * 0.33 : loam, x, car.y, z, v, vx, vz, ux, uz, side, spin, dt, own ? 1 : 0.5, v > 4 ? Math.min(1, Math.abs(car.vy) / 6) : 0); near = p; }
      else if (near >= 0) { fine.under(x, z, near, LIES); stir(x, car.y, z, v, vx, vz, ux, uz, side, spin, dt, own ? 1 : 0.5); }
      if (own && (near >= 0 || !fine)) brings(x, z, car.y, was + w, v, vx, vz, ux, uz, side, dt);
    }
    if (v > 7 && widest > 0) { const tail = b + 0.9; gust(car.x - hx * tail - vx * dt, car.z - hz * tail - vz * dt, car.x - hx * tail, car.z - hz * tail, car.y, ht + 0.2, v, ux, uz); }
    whirls(s, car.x - hx * b, car.z - hz * b, lofted - before);
  }
  // a wheel that comes back from the grass or the gravel brings some of it along: earth, tufts and stones fall off it over the next metres
  // (HAS: 4 wheels, how much; + 4 what: 1 earth, 2 stones)
  function brings(x, z, y, w, v, vx, vz, ux, uz, side, dt) {
    const g = groundOf(world, x, z);
    if (g !== 1) { if (g === 2 || g === 0 || g === 3) { HAS[w + 4] = g === 2 ? 2 : 1; HAS[w] = Math.min(1, HAS[w] + dt * Math.min(1, v / 8) * 2.2); } return; }
    if (HAS[w] < 0.05) return;
    const gone = v * dt / 11, much = HAS[w] * gone * 26 * level;
    HAS[w] *= 1 - Math.min(0.9, gone);
    if (rnd() > much) return;
    const r = rnd(), k = HAS[w + 4] === 2 ? iStone : r < 0.12 ? iClod : r < 0.26 ? iTurf : iSoil;
    if (k < 0) return;
    const big = k === iClod ? 0.3 + 0.35 * rnd() : k === iTurf ? 0.6 + 0.5 * rnd() : 0.6 + 1.1 * rnd() * rnd(), out = side * rnd() * 1.2 + (rnd() - 0.5) * 0.8, on = 0.12 + 0.3 * rnd();
    brought++;
    loose(k, x - ux * 0.3, y + 0.02, z - uz * 0.3, big, HUES[k][(rnd() * 3) | 0], vx * on - uz * out, 0.6 + 1.6 * rnd(), vz * on + ux * out, false);
  }

  return {
    NAMES,
    // what lies where: put(kind, x, y, z, turn, size 1 as modelled, tint 0 to 1 or a colour of its own, the ground's slope to x and z)
    list() {
      const at = [], kd = [];
      return {
        get n() { return kd.length; },
        put(kind, x, y, z, turn = 0, size = 1, tint = 0.5, gx = 0, gz = 0) {
          const k = NAMES.indexOf(kind);
          if (k < 0 || (phone && rnd() > K[k].phone)) return;
          at.push(x, y, z, size, turn, slope(gx) + 1024 * slope(gz), tint > 1 ? hue(tint, tint, 0) : K[k].tint ? hue(K[k].tint[0], K[k].tint[1], tint) : 262143); kd.push(k);
        },
        at, kd,
      };
    },
    // in the place's queued job. fineOf: what layFine (litterfine.js) asks for, or null
    *build(group, bits, fineOf = null) {
      let got = null, over = false, pic = null;
      Promise.all(units.map(unitFile)).then((l) => { got = new Map(); for (const m of l) for (const [k, u] of m) got.set(k, u); }).catch((e) => console.warn(`the track's litter could not be loaded (${e.message})`)).finally(() => { over = true; });
      // (dust is only raised from the fine layer: a place without one has no use for its picture and its program, nor one that says `dust: false`: rubber alone raises none)
      const img = new Image(), dusty = !!fineOf && fineOf.dust !== false; let seen = !dusty; img.onload = () => { pic = new THREE.Texture(img); seen = true; }; img.onerror = () => { seen = true; }; if (dusty) img.src = `${import.meta.env.BASE_URL}data/litter/puffs.webp`;
      if (fineOf) fine = yield* layFine(group, { ...fineOf, phone });
      while (!over || !seen) yield 'wait';
      if (!got) return;
      const have = K.map((k, i) => got.has(k.of || NAMES[i]));
      // (in no order: a level that keeps fewer of them leaves out one here and one there)
      const n0 = bits.kd.length; let n1 = n0; for (let k = 0; k < M; k++) { spare0[k] = n1; spareN[k] = have[k] ? K[k].spare : 0; n1 += spareN[k]; }
      n1 += room;
      N = n1; A = new Float32Array(N * S); KIND = new Uint8Array(N); SLOT = new Int32Array(N).fill(-1); PIN = new Uint8Array(N); NEXT = new Int32Array(N).fill(-1);
      const step = n0 > 1 ? [7919, 6007, 4909, 104729].find((p) => n0 % p) : 1;
      for (let j = 0, i = 0; j < n0; j++, i = (i + step) % n0) {
        const q = i * 7, o = j * S, a = bits.at; KIND[j] = bits.kd[i];
        A[o] = A[o + 4] = a[q]; A[o + 1] = A[o + 5] = a[q + 1]; A[o + 2] = A[o + 6] = a[q + 2]; A[o + 3] = have[KIND[j]] ? a[q + 3] : 0; A[o + 7] = a[q + 4]; A[o + 12] = a[q + 5]; A[o + 13] = a[q + 6]; A[o + 8] = -9; A[o + 9] = 0.01;
        link(j);
      }
      for (let k = 0; k < M; k++) for (let j = 0; j < spareN[k]; j++) { KIND[spare0[k] + j] = k; A[(spare0[k] + j) * S + 9] = 0.01; }
      free = new Int32Array(room); nFree = room; for (let j = 0; j < room; j++) free[j] = n1 - 1 - j;
      for (let j = 0; j < n0; j++) reachOf(A[j * S], A[j * S + 2]);
      yield;
      // how many of a kind are ever round a car at once: counted over squares of the ground
      const mat = bitMaterial(U, false), flat = bitMaterial(U, true);
      for (let k = 0; k < M; k++) {
        const r = K[k].see + FILL + (phone ? 4 : 7), q = r, cells = new Map(); let lot = 0;
        for (let j = 0; j < n0; j++) if (KIND[j] === k) { const key = Math.floor(A[j * S] / q) * 65536 + Math.floor(A[j * S + 2] / q); cells.set(key, (cells.get(key) || 0) + 1); }
        for (const [key, c] of cells) { let t = c; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (a || b) t += cells.get(key + a * 65536 + b) || 0; if (t > lot) lot = t; }
        const cap = Math.max(1, K[k].cap || Math.min(900, Math.ceil(lot * 0.85)) + spareN[k]), g = have[k] ? shapeOf(got.get(K[k].of || NAMES[k]), K[k]) : new THREE.BufferGeometry();
        pools.push(poolOf(g, K[k].flat ? flat : mat, cap, r, NAMES[k]));
        if (K[k].wind > 0 && K[k].air > widest) widest = K[k].air;
        if (r > widestSeen) widestSeen = r;
        if (have[k]) { group.add(pools[k].im); if (K[k].rough) FAR_OF[k] = M; }
        yield;
      }
      for (let k = 0; k < M; k++) if (FAR_OF[k] >= 0) {
        FAR_OF[k] = pools.length; pools.push(poolOf(roughOf(pools[k].im.geometry, K[k].rough), flat, pools[k].cap, pools[k].r, `${NAMES[k]}, far`)); group.add(pools[FAR_OF[k]].im);
        yield;
      }
      if (pic) {
        pic.colorSpace = THREE.NoColorSpace; pic.flipY = false; pic.generateMipmaps = false; pic.minFilter = pic.magFilter = THREE.LinearFilter; pic.name = 'track dust'; pic.needsUpdate = true;
        pn = (phone ? PUFFS_PHONE : PUFFS) + puffs;
        const g = new THREE.PlaneGeometry(1, 1); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
        puff = new THREE.InstancedMesh(g, puffMaterial(pic, U, SUN), pn); pa = puff.instanceMatrix.array; pa.fill(0); puff.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        puff.name = 'track dust'; puff.count = 0; puff.matrixAutoUpdate = false; puff.castShadow = false; puff.receiveShadow = true; puff.renderOrder = 3; puff.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
        haze.inAside(puff, false);
        yield 'frame'; jobs.sendNow(pic); yield 'frame';        // (nothing else tells the warmer of a picture that only the program's own lines read)
        group.add(puff);
      }
      made = true;
    },
    // bits that lie from now on, by a list as above; and those of a handle gone again, wherever they have flown meanwhile
    add(bits) {
      if (!made) return null;
      const n = Math.min(nFree, bits.kd.length), h = new Int32Array(n), keep = Math.round(level * 64);
      for (let j = 0; j < n; j++) {
        const i = h[j] = free[--nFree], q = j * 7, o = i * S, a = bits.at, k = KIND[i] = bits.kd[j];
        A.fill(0, o, o + S);
        A[o] = A[o + 4] = a[q]; A[o + 1] = A[o + 5] = a[q + 1]; A[o + 2] = A[o + 6] = a[q + 2]; A[o + 3] = a[q + 3]; A[o + 7] = a[q + 4]; A[o + 12] = a[q + 5]; A[o + 13] = a[q + 6]; A[o + 8] = -9; A[o + 9] = 0.01;
        link(i); reachOf(a[q], a[q + 2]);
        const dx = a[q] - fx, dz = a[q + 2] - fz, r = pools[k].r;
        if (dx * dx + dz * dz < r * r && (i & 63) < keep) add(i, k);
      }
      return h;
    },
    drop(h) {
      if (!h) return;
      for (let j = 0; j < h.length; j++) {
        const i = h[j], k = PIN[i], p = pools[k], s = SLOT[i];
        unlink(i); A[i * S] = 0; SLOT[i] = -1; free[nFree++] = i;
        if (s < 0) continue;
        const l = --p.n; dirty[k] = 1;
        if (s < l) { const m = p.ids[l]; p.ids[s] = m; SLOT[m] = s; p.a.copyWithin(s * S, l * S, l * S + S); }
      }
    },
    breeze, fall,
    // at: whom it is drawn round; own: the player's own car, or null (watching, a replay); others: every other car that drives (mp.remotes())
    update(at, own, dt, others) {
      if (!made || !at) return;
      const by = at.x > bx0 - 90 && at.x < bx1 + 90 && at.z > bz0 - 90 && at.z < bz1 + 90;
      if (!by && !here) return;
      if (!by) { here = false; fx = 1e9; for (let k = 0; k < pools.length; k++) pools[k].im.count = 0; if (puff) puff.count = 0; return; }
      here = true;
      now = performance.now() / 1000 - t00; hits = 0;
      const h = Math.sqrt(sun.x * sun.x + sun.z * sun.z), l = Math.sqrt(h * h + sun.y * sun.y) || 1, f = -Math.min(3, h / Math.max(0.05 * l, sun.y)) / (h || 1);
      U.value.set(now, sun.x * f, sun.z * f, 0.7); SUN.value.set(sun.x / l, sun.y / l, sun.z / l);
      const lv = PIECE_FX.value, dx = at.x - fx, dz = at.z - fz;
      if (lv !== level) { level = lv; fx = 1e9; if (fine) fine.reach = (phone ? 22 : 42) * (lv < 0.6 ? 0.6 : 1); }
      if (fx > 1e8 || dx * dx + dz * dz > FILL * FILL) fill(at.x, at.z);
      if (own && dt > 0 && !own.airborne) drives(own, 0, dt, true);
      if (others && dt > 0) for (let k = 0, n = 0; k < others.length && n < CARS; k++) { const o = others[k], ox = o.x - at.x, oz = o.z - at.z; if (ox * ox + oz * oz < FAR * FAR && o.spec) { drives(o, seat(o.id), dt, false); n++; } }
      for (let k = 0; k < pools.length; k++) if (dirty[k]) {
        const p = pools[k], im = p.im, b = im.instanceMatrix;
        dirty[k] = 0; im.count = p.n; b.clearUpdateRanges(); b.addUpdateRange(0, p.n * S); b.needsUpdate = true;
      }
      if (puff) { if (pDirty) { pDirty = false; puff.instanceMatrix.needsUpdate = true; } puff.count = now < pLast ? pn : 0; }
    },
    info: () => ({ made, bits: N, round: pools.map((p) => `${p.im.name.slice(14)} ${p.n}/${p.cap}`).join(', '), strips: fine?.count || 0, thrown, blown, brought, raised, level }),
    // (for the tests and the pictures)
    get clock() { return now; }, fine: () => fine, pools, raise, at: () => A,
  };
}
