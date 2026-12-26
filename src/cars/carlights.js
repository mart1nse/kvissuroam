// The cars' lamps, lit (Martin, 26 Dec 2026, of Finland's two cities under the northern lights: "perhaps for finland darkness build also back and
// front lights to be working on all cars? nothing dramatic"). Every car that is driven has them, ours, the other players' and a replay's: head lamps on,
// tail lamps on and brighter on the brakes, white behind in reverse. A parked car's are off, as in life.
//
// Three parts, and none is a light of three.js's, a picture or a second drawing of anything:
// - What the lamps light (CAR_BEAMS): some lines in the pass that builds the picture up over several frames anyway (src/temporal.js, CARLIT there). A pixel's
//   depth says where it stands, so where it stands before each of the four cars there; the light there is worked out from that alone and lies on what the
//   frame has there, road, kerb, wall, tree or the car ahead alike, as much brighter as the light makes it. Low beams: a soft pool ahead that is gone by 55 m,
//   cut off at the lamps' own height, and a car that stands in it throws its shadow. A breath of red on the road behind, more of it on the brakes.
//   Our car and the two others nearest the camera (one on a phone and the middle rungs, on the bottom ones ours alone). Alone it is nothing the card would notice.
// - The lamps themselves: one small piece of quads for all cars together, two a car: the glass lit, as wide and high as that car's own lamp is, and a faint
//   round glow about it. Far off, where a car is a plain stand-in without lamps, that is what is seen of it: two white points or two red ones.
// - What shows of their light in the air (CAR_AIR): nothing where it is clear, an even glow where a car drives through mist, steam, smoke, dust or whirled up leaves.
//   In the finish's small pass that has the sun's rays already.
// How strong it all is goes by how dark the sky's style is (`night`), and by the look's `clights` CAR LIGHTS; that glow by `clrays` CAR LIGHT GLOW beside it.
//
// The same afternoon, of all that: "make them more led color, an perhaps abit of a neony blue and purple touchj, very subtle. make the fron lights throw a little less light. also use
// the same or dimilar stoney look for the ligth it throws on the tarmac ... review all rear ligths ... some back light on all the time, but of course a lot less intense as the brake
// lights. do no tlet braek lights and regular rear ligths go over the corner signal lights". So the white is an LED's, violet only at its edges; the road's stones break the light up
// (STONY); and each kind's red, brakes and reverse stand where that car has them, never on its amber (LAMPS).
//
// And that evening, of the faint rays the air had for an afternoon: "do not let the front lamps rays be such noticable visible and wide, revert to the intial solution when they just
// casted light, jjust with a bit of less intensity. also a bit of less intensity wehn other light mirroring or strong light is available around. increase a touch the always on rear
// light intensity adn reduce the rays, some more unifortm glow if driving through fog and dust and leaves". So the rays are gone; a car gives less light where street lamps stand
// about it (`heads`), and each spot takes the less of it the brighter it is already, by a lamp, a window or what it mirrors (`shyOf` in src/temporal.js).
//
// `?carlights=0` without all of it, `?carrays=0` without the glow in the air, `?carstone=0` with the light lying smooth on the road. A city has it by the line of its own in
// src/cities/<city>.js: the lamps by `createCarLights`, their light on the road and in the air only where it hands over CAR_BEAMS and CAR_AIR too. A new car wants its line in LAMPS,
// measured square on from the front and from behind.
import * as THREE from 'three';
import { CARS } from '../temporal.js';
import { haze } from '../still.js';
import { keepAlpha } from '../fogblack.js';
import { glintGLSL } from '../world/asphalt.js';
import { STONES, gravelPile } from '../world/terrain.js';
import { thickAt } from '../thickair.js';

// Each kind's lamps in its model's own space (m; the front is -z, the middle of the wheelbase on the road is 0). A lamp is [how far out from the middle, how high, how wide,
// how high the lit part of it is] and has its twin on the car's other side; a bar across the whole car is two halves that run into one another in the middle.
// - `ends`: the body's two ends; `at`: where the head lamps' and the tail lamps' glass stands (z)
// - `head`: the lamp of the low beam; `add`: how much the lit glass adds to what the model has there (1: a grey glass, less where the model lights a lamp of its own)
// - `tail`: what is red all the time; `stop`: what the brakes light, the same or more; `back`: the white of the reverse. Each where that car has it, measured on every model
//   square on from behind with a grid over it, by day and with its own lamps lit (Martin, 26 Dec 2026: "review all rear ligths. check logical places for the rear and back lights
//   to work ... do no tlet braek lights and regular rear ligths go over the corner signal lights"): the amber of the signals is nobody's
// - `red`: how red the picture of the model's own lamps is on the whole, which are lit in their own shape (`night` in src/cars/models/kit.js; 1: no picture)
// - `edge`: how far out the car's corner begins to turn away, where its lamps sit in a flat panel (else right beside the outermost of them)
const LAMPS = {
  w201: { ends: [-2.12, 2.34], at: [-1.875, 2.205], head: [0.62, 0.605, 0.23, 0.17], add: 1, red: 0.39, tail: [[0.562, 0.66, 0.19, 0.10]], stop: [[0.562, 0.66, 0.19, 0.10], [0.323, 0.66, 0.10, 0.10]], back: [0.42, 0.66, 0.08, 0.10] },
  audi200: { ends: [-2.38, 2.45], at: [-2.219, 2.313], head: [0.58, 0.645, 0.32, 0.125], add: 1, red: 0.67, tail: [[0.752, 0.705, 0.15, 0.085]], stop: [[0.752, 0.705, 0.15, 0.085], [0.49, 0.705, 0.35, 0.085]], back: [0.559, 0.797, 0.115, 0.05] },
  passat: { ends: [-2.28, 2.53], at: [-2.001, 2.157], head: [0.615, 0.68, 0.26, 0.13], add: 1, red: 0.63, tail: [[0.683, 0.85, 0.09, 0.11]], stop: [[0.683, 0.85, 0.09, 0.11], [0.76, 0.72, 0.07, 0.06]], back: [0.681, 0.741, 0.06, 0.075] },
  crv: { ends: [-2.22, 2.32], at: [-2.048, 2.179], head: [0.665, 0.925, 0.29, 0.10], add: 0.4, red: 1, tail: [[0.77, 1.07, 0.20, 0.11]], stop: [[0.77, 1.07, 0.20, 0.11]], back: [0.765, 1.19, 0.12, 0.07] },
  enyaq: { ends: [-2.26, 2.42], at: [-2.096, 2.346], head: [0.68, 0.838, 0.27, 0.045], add: 0.4, red: 1, tail: [[0.615, 1.045, 0.53, 0.04]], stop: [[0.615, 1.045, 0.53, 0.04], [0.77, 1.0, 0.14, 0.04]], back: [0.54, 0.987, 0.28, 0.04] },
  rav4: { ends: [-2.29, 2.33], at: [-2.121, 2.221], head: [0.725, 0.94, 0.25, 0.06], add: 0.4, red: 1, tail: [[0.65, 1.102, 0.49, 0.045]], stop: [[0.65, 1.102, 0.49, 0.045], [0.83, 1.09, 0.12, 0.08]], back: [0.50, 1.062, 0.17, 0.026] },
  mazda6: { ends: [-2.35, 2.47], at: [-2.134, 2.37], head: [0.715, 0.745, 0.21, 0.055], add: 0.4, red: 1, tail: [[0.64, 0.938, 0.49, 0.02]], stop: [[0.729, 0.9405, 0.095, 0.095]], back: [0.482, 0.924, 0.133, 0.014] },
  bz4x: { ends: [-2.36, 2.49], at: [-2.126, 2.374], head: [0.825, 0.86, 0.13, 0.03], add: 0.4, red: 1, tail: [[0.434, 1.089, 0.93, 0.028]], stop: [[0.434, 1.089, 0.93, 0.028], [0.76, 1.089, 0.28, 0.03]], back: [0.74, 1.053, 0.20, 0.02] },
  m3: { ends: [-2.20, 2.43], at: [-1.907, 2.191], head: [0.60, 0.63, 0.19, 0.10], add: 1, red: 0.67, tail: [[0.605, 0.765, 0.27, 0.06]], stop: [[0.605, 0.765, 0.27, 0.06], [0.615, 0.845, 0.23, 0.07]], back: [0.41, 0.80, 0.14, 0.05] },
  impreza: { ends: [-2.14, 2.16], at: [-1.879, 2.004], head: [0.54, 0.613, 0.24, 0.105], add: 1, red: 0.28, tail: [[0.60, 0.765, 0.30, 0.085]], stop: [[0.60, 0.765, 0.30, 0.085]], back: [0.457, 0.683, 0.06, 0.05] },
  focus: { ends: [-2.21, 2.10], at: [-1.828, 1.665], head: [0.59, 0.61, 0.22, 0.12], add: 1, red: 0.70, tail: [[0.57, 0.985, 0.09, 0.09]], stop: [[0.57, 0.985, 0.09, 0.09], [0.545, 1.08, 0.08, 0.12]], back: [0.585, 0.955, 0.05, 0.03] },
  f40: { ends: [-2.27, 2.16], at: [-1.946, 2.049], edge: 0.95, head: [0.61, 0.50, 0.11, 0.10], add: 1, red: 0.55, tail: [[0.565, 0.635, 0.145, 0.145]], stop: [[0.565, 0.635, 0.145, 0.145]], back: [0.743, 0.6345, 0.05, 0.05] },
  cgt: { ends: [-2.40, 2.24], at: [-1.933, 1.914], head: [0.69, 0.59, 0.21, 0.15], add: 1, red: 0.45, tail: [[0.72, 0.685, 0.30, 0.07]], stop: [[0.72, 0.685, 0.30, 0.07], [0.69, 0.755, 0.22, 0.06]], back: [0.595, 0.665, 0.05, 0.03] },
  lfa: { ends: [-2.22, 2.32], at: [-1.803, 2.084], head: [0.705, 0.655, 0.14, 0.125], add: 1, red: 0.63, tail: [[0.60, 0.835, 0.24, 0.07]], stop: [[0.60, 0.835, 0.24, 0.07]], back: [0.49, 0.80, 0.04, 0.03] },
  murcielago: { ends: [-2.29, 2.32], at: [-1.897, 2.148], head: [0.755, 0.567, 0.12, 0.10], add: 1, red: 0.43, tail: [[0.76, 0.715, 0.12, 0.085]], stop: [[0.76, 0.715, 0.12, 0.085], [0.518, 0.74, 0.055, 0.14]], back: [0.58, 0.74, 0.055, 0.14] },
  gt3rs: { ends: [-2.24, 2.30], at: [-1.753, 1.973], head: [0.70, 0.70, 0.19, 0.19], add: 1, red: 0.79, tail: [[0.41, 0.8235, 0.88, 0.018]], stop: [[0.41, 0.8235, 0.88, 0.018], [0.65, 0.792, 0.17, 0.03]], back: [0.585, 0.792, 0.06, 0.022] },
  e61: { ends: [-2.32, 2.57], at: [-2.05, 2.362], head: [0.64, 0.65, 0.20, 0.08], add: 0.4, red: 0.59, tail: [[0.655, 0.80, 0.36, 0.06]], stop: [[0.655, 0.80, 0.36, 0.06], [0.73, 0.785, 0.20, 0.09]], back: [0.547, 0.754, 0.095, 0.017] },
  rocket: { ends: [-2.15, 2.21], at: [-1.894, 2.09], head: [0.62, 0.565, 0.13, 0.07], add: 1, red: 0.49, tail: [[0.40, 0.865, 0.86, 0.025]], stop: [[0.40, 0.865, 0.86, 0.025]], back: [0.70, 0.845, 0.08, 0.02] },
  bus: { ends: [-6.10, 6.34], at: [-5.674, 6.328], head: [0.965, 0.81, 0.21, 0.10], add: 0.4, red: 1, tail: [[1.12, 0.86, 0.11, 0.11]], stop: [[1.12, 0.86, 0.11, 0.11], [1.12, 1.0, 0.11, 0.11]], back: [1.12, 0.58, 0.09, 0.09] },
};
const guess = new Map();      // (a car without its line: about where any car has them)
function lampsOf(spec, hw, hl) {
  const own = LAMPS[spec.id];
  if (own) return own;
  let g = guess.get(spec.id);
  if (!g) guess.set(spec.id, g = { ends: [-hl, hl], at: [0.25 - hl, hl - 0.12], head: [hw * 0.7, 0.66, 0.22, 0.12], add: 0.7, red: 1, tail: [[hw * 0.72, 0.82, 0.2, 0.1]], stop: [[hw * 0.72, 0.82, 0.2, 0.1]], back: [hw * 0.55, 0.8, 0.08, 0.05] });
  return g;
}

// ------------------------------------------------------------------ what they light
// For the pass of src/temporal.js: `beamsAt` gives the light on a place of the camera's space, now and as it was a frame ago (the beams go along with the car, so
// what the picture has kept of a place is brought from the one to the other, or the light would trail behind the car by some frames).
// (`carstone=0`: their light lies smooth on the road, as on a page whose ground has no stones, GRIT in src/world/terrain.js)
const STONY = STONES && !(typeof location !== 'undefined' && /[?&]carstone=0/.test(location.search));
// (the stones' picture is read at a level said outright, as a read inside a branch has none that is sure: how many of its dots a pixel spans, from the words of its place.
// One probe a read: read along the slant with the slopes said, as the ground does, the same stones cost five times as much, the dearest thing of all the lamps)
const dots = (uv) => `log2(sPix * ${uv.replace(/^\w+ \* p \* /, '').replace(/ \+ [\d.]+$/, '')})`;
export const CAR_BEAMS = {
  defines: STONY ? { STONY: '' } : {},
  // (a car's figures for a frame: how strong ahead, behind and in reverse, how thick the air is before its nose; its nose and its tail, the lamps' height, how far out they
  // stand; what stands in its light: which way (m to the side a metre ahead), how wide, from how far on, how much of it; how far ahead its light reaches; its tail lamps' place:
  // out, up, back, and how thick the air is behind them)
  size: 17,
  uniforms: () => {
    const v4 = () => Array.from({ length: CARS }, () => new THREE.Vector4());
    return { uBeams: { value: 0 }, uBeam: { value: v4() }, uBeamAt: { value: v4() }, uBeamBy: { value: v4() }, uBeamTail: { value: v4() }, uBeamTo: { value: new Float32Array(CARS) },
      uBeamZ: { value: Array.from({ length: CARS }, () => new THREE.Vector2()) }, uCarThen: { value: Array.from({ length: CARS }, () => new THREE.Matrix4()) },
      ...(STONY ? { tStones: { value: null }, uMapX: { value: new THREE.Vector4() }, uMapZ: { value: new THREE.Vector4() } } : {}) };
  },
  glsl: /* glsl */ `
uniform float uBeams;                 // how deep into the frame their light reaches at the most (as the depth picture has it; 0: no car's lamps shine here)
uniform vec2 uBeamZ[${CARS}];              // from where to where each car's does
uniform vec4 uBeam[${CARS}], uBeamAt[${CARS}], uBeamBy[${CARS}];
uniform float uBeamTo[${CARS}];
uniform mat4 uCarThen[${CARS}];              // a car's own space to what it was a frame ago
// (their colours against the blue of that night, as the street lamps' is: what is lit has the night's colour in it. Head lamps are electric, a hair colder than white, and
// where their light runs thin at the pool's edges it goes over to blue and violet: "make them more led color, an perhaps abit of a neony blue and purple touchj, very subtle")
const vec3 WHITE = vec3(1.22, 1.06, 0.98), THIN = vec3(0.94, 0.86, 1.46), RED = vec3(2.3, 0.10, 0.07);
float hump(float x) { return exp(-x * x); }
vec3 beam(int i, vec3 c) {
  vec4 K = uBeam[i], A = uBeamAt[i];
  float d = -c.z - A.x, x = abs(c.x), y = c.y - A.z;
  if (d > 0.0) {
    float to = uBeamTo[i];
    if (d > to) return vec3(0.0);
    // (each lamp's own cone, and what spills wide of both on the road close by; a low beam reaches a little further along the road's right edge)
    float w = 0.7 + 0.21 * d, k = 0.5 * (hump((x - A.w) / w) + hump((x + A.w) / w)) + 0.36 * hump(x / (1.4 + 0.75 * d)), e = d * (1.06 - 0.16 * smoothstep(-1.5, 3.5, c.x));
    k *= smoothstep(0.3, 5.0, d) * smoothstep(to, 0.31 * to, e) / (1.0 + 0.0035 * e * e);
    // (a low beam: little of it over the lamps' own height, half on what stands up from the road, or a car right ahead goes white; nothing on what lies far
    // under the car, a street under a bridge)
    k *= mix(1.0, 0.16, smoothstep(-0.04, 0.5 + 0.015 * d, y)) * mix(1.0, 0.45, smoothstep(0.1, 0.45, c.y)) * smoothstep(-5.0, -2.2, c.y) * smoothstep(9.0, 2.0, y);
    vec4 B = uBeamBy[i];
    if (B.w > 0.0 && d > B.z) {
      float soft = A.w * (1.0 / B.z - 1.0 / d) + 0.012;
      k *= 1.0 - B.w * smoothstep(0.1, 0.9, d - B.z) * smoothstep(B.y + soft, B.y - soft, abs(c.x / d - B.x));
    }
    return mix(THIN, WHITE, smoothstep(0.02, 0.4, k)) * (K.x * k);
  }
  float b = c.z - A.y;
  if (b <= 0.0 || b > 6.5) return vec3(0.0);
  float s = 0.55 + 0.4 * b, g = 0.6 * (hump((x - A.w) / s) + hump((x + A.w) / s)) * smoothstep(0.0, 0.9, b) * smoothstep(6.5, 3.0, b) * mix(1.0, 0.3, smoothstep(0.0, 1.2, y)) * smoothstep(-3.0, -1.2, c.y);
  return RED * (K.y * g * exp(-0.6 * b)) + WHITE * (K.z * g * exp(-0.3 * b));
}
#ifdef STONY
// The road throws their light back stone by stone, as it does the sun's and the moon's shine (Martin, 26 Dec 2026: "also use the same or dimilar stoney look for the ligth it
// throws on the tarmac if it makes sense?"): the same stones at the same spots (glint of src/world/asphalt.js, out of the ground's own picture of them). v: a place of
// the camera's space, n: the way the ground faces there; the stones are those this very pixel shows, not the frame's, which lies a part of a pixel beside it
uniform highp sampler2DArray tStones;
uniform vec4 uMapX, uMapZ;            // the camera's space to the map's x and z
const float STONY_DEEP = 0.7;          // (how much of the stones there is in it: all of it is the sun's own hard glint)
float sPix;                           // (how wide a pixel is on the ground, in the picture's dots a metre: nearer its narrow side than its long one, or the stones run together ahead)
${glintGLSL((uv, layer) => `textureLod(tStones, vec3(${uv}, ${layer}.0), ${dots(uv)})`)}
vec2 onMap(vec3 ray, vec3 n, float h) { vec4 q = vec4(ray * (h / dot(ray, n)), 1.0); return vec2(dot(uMapX, q), dot(uMapZ, q)); }
float stoneAt(vec3 v, vec3 n) {
  vec3 r = (uInv * vec4(vUv * 2.0 - 1.0, 1.0, 1.0)).xyz;
  float h = dot(v, n);
  vec2 p = onMap(r, n, h);
  float a = length(onMap(r + uInv[0].xyz * (2.0 / uOut.x), n, h) - p), b = length(onMap(r + uInv[1].xyz * (2.0 / uOut.y), n, h) - p), narrow = min(a, b), wide = max(a, b);
  sPix = float(textureSize(tStones, 0).x) * narrow * pow(wide / narrow, 0.2);
  return glint(p, 1.0, vec2(narrow, wide)).x;
}
#endif
void beamsAt(vec3 v, float z, out vec3 now, out vec3 was) {      // (z: its depth)
  now = was = vec3(0.0);
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    if (z < uBeamZ[i].x || z > uBeamZ[i].y) continue;
    vec3 c = (uCarIn[i] * vec4(v, 1.0)).xyz;
    if (abs(c.x) > 3.0 + 1.6 * abs(c.z) || c.z < -7.0 - uBeamTo[i] || c.z > 13.0 || abs(c.y) > 11.0) continue;
    now += beam(i, c); was += beam(i, (uCarThen[i] * vec4(c, 1.0)).xyz);
  }
}
`,
  // a car's figures (Float32Array of `size`, null: it has none) into the uniforms' place n; `then`: where it stood a frame ago, `now` where it stands; the camera's two
  // matrices. How deep into the frame its light reaches
  put(u, n, f, then, now, view, proj) {
    const Z = u.uBeamZ.value[n], v = view.elements;
    if (STONY && n === 0) {
      if (!u.tStones.value) u.tStones.value = gravelPile();
      u.uMapX.value.set(v[0], v[1], v[2], -(v[0] * v[12] + v[1] * v[13] + v[2] * v[14])); u.uMapZ.value.set(v[8], v[9], v[10], -(v[8] * v[12] + v[9] * v[13] + v[10] * v[14]));
    }
    if (!f) { Z.set(2, -1); u.uBeam.value[n].x = 0; return 0; }
    u.uBeam.value[n].fromArray(f, 0); u.uBeamAt.value[n].fromArray(f, 4); u.uBeamBy.value[n].fromArray(f, 8); u.uBeamTo.value[n] = f[12];
    u.uBeamTail.value[n].fromArray(f, 13);
    u.uCarThen.value[n].copy(then).invert().multiply(now);
    // how far off the car stands along the camera's way, how much of a metre ahead of it and of one to its side goes that way, and so between which two depths all of its light lies
    const e = now.elements, p = proj.elements, at = -(v[2] * e[12] + v[6] * e[13] + v[10] * e[14] + v[14]);
    const on = v[2] * e[8] + v[6] * e[9] + v[10] * e[10], side = Math.abs(v[2] * e[0] + v[6] * e[1] + v[10] * e[2]), a = f[4] + f[12], b = f[5] + 6.5;
    const aw = side * (3 + 1.6 * a) + 2, bw = side * (3 + 1.6 * b) + 2, lo = Math.min(at + on * a - aw, at - on * b - bw), hi = Math.max(at + on * a + aw, at - on * b + bw);
    const deep = 0.5 - 0.5 * p[10];
    Z.set(lo > 0.5 ? deep + 0.5 * p[14] / lo : 0, hi > 0.5 ? deep + 0.5 * p[14] / hi : -1);
    return Math.max(0, Z.y);
  },
};

// ------------------------------------------------------------------ what shows of their light in the air
// In clear air nothing (Martin, 26 Dec 2026, of the rays that were here for an afternoon: "do not let the front lamps rays be such noticable visible and wide, revert to the
// intial solution when they just casted light ... reduce the rays, some more unifortm glow if driving through fog and dust and leaves"). Where a car drives through mist, steam,
// smoke, dust or whirled up leaves (how thick they are there: src/thickair.js) that lights up: one soft even ball of light before the nose, a red one behind the tail, brighter on
// the brakes. No rays, nothing that parts or turns.
// Some lines in the finish's light pass (`lampAir` of createLook in src/look.js), a quarter of the frame's width and height and kept over the frames as the sun's
// rays there are (src/rays/light.js, whose depths and view it takes): how much of each pixel's way to what stands there goes through those balls. Only while there is one.
// - No car's paint goes pale in it: before another car's body a quarter of the white is left, before its own a third of the red. And seen from the front two fifths.
export const CAR_AIR = {
  uniforms: { uLampAir: { value: 0 } },      // (how strong, 0: none, nothing of it is worked out)
  shares: ['uCars', 'uCarIn', 'uCarWas', 'uCarLo', 'uCarHi', 'uBeam', 'uBeamAt', 'uBeamTail'],      // (what it takes of the pass that builds the picture up, src/temporal.js)
  glsl: /* glsl */ `
uniform float uLampAir;
uniform int uCars;
uniform mat4 uCarIn[${CARS}];
uniform vec3 uCarLo[${CARS}], uCarHi[${CARS}];
uniform vec4 uBeam[${CARS}], uBeamAt[${CARS}], uBeamTail[${CARS}];
// a soft ball of lit air, its middle at c, so many m to each side (size), on the way from the eye o along n: how much of it the whole way goes through (0: it passes it by), how quickly it
// comes and goes along the way, and how far on its middle lies (as a way back, m)
vec3 airBall(vec3 o, vec3 n, vec3 c, vec3 size) {
  vec3 p = (o - c) / size, m = n / size;
  float a = dot(m, m), b = dot(p, m) / a, r = dot(p, p) - a * b * b;
  return vec3(r > 6.0 ? 0.0 : 1.77 * exp(-r) / sqrt(a), sqrt(a), b);
}
// ... and how much of that lies on the first so many metres (to), what stands there hiding the rest
float airTo(vec3 g, float to) { vec2 e = smoothstep(-1.9, 1.9, g.y * vec2(g.z, g.z + to)); return g.x * (e.y - e.x); }
// what stands behind this pixel: how far off it is (m ahead: the mean of four of the frame's 16 under it) and which car it is of (-1: none)
void behind(vec2 uv, vec3 e, out float wall, out int on) {
  ivec2 size = textureSize(tDepth, 0) - 1, p = ivec2(uv * vec2(size + 1)) - 2;
  vec4 d = vec4(texelFetch(tDepth, clamp(p + ivec2(0, 1), ivec2(0), size), 0).r, texelFetch(tDepth, clamp(p + ivec2(2, 0), ivec2(0), size), 0).r,
    texelFetch(tDepth, clamp(p + ivec2(3, 2), ivec2(0), size), 0).r, texelFetch(tDepth, clamp(p + ivec2(1, 3), ivec2(0), size), 0).r);
  wall = dot(uDepth.x / (uDepth.z - uDepth.y * d), vec4(0.25)); on = -1;
  for (int k = 0; k < ${CARS}; k++) {
    if (k >= uCars) break;
    vec3 c = (uCarIn[k] * vec4(e * wall, 1.0)).xyz;
    if (c.y > 0.15 && all(greaterThan(c, uCarLo[k])) && all(lessThan(c, uCarHi[k]))) on = k;
  }
}
// adds their light to this pixel's (sum), and to how far off its light is on the whole (far: the root of the metres over 128, as the sun's rays say it)
void lampAir(vec2 uv, inout vec3 sum, inout float far) {
  vec3 e = vec3((uv * 2.0 - 1.0) * uRayTan.xy, -1.0), more = vec3(0.0);
  float len = length(e), wall = -1.0, much = 0.0, way = 0.0;
  int on = -1;
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    vec4 K = uBeam[i], A = uBeamAt[i], Q = uBeamTail[i];
    if (K.w + Q.w < 0.004) continue;
    vec3 o = uCarIn[i][3].xyz, n = mat3(uCarIn[i]) * e / len, a = airBall(o, n, vec3(0.0, A.z + 0.1, -A.x - 3.2), vec3(1.7, 0.75, 4.0)), b = airBall(o, n, vec3(0.0, Q.y, Q.z + 0.6), vec3(1.1, 0.55, 1.1));
    a.x *= K.w * K.x * 0.036; b.x *= Q.w * K.y * 0.078;
    if (a.x + b.x < 0.0004) continue;
    if (wall < 0.0) behind(uv, e, wall, on);
    float to = wall * len, w = airTo(a, to) * mix(0.4, 1.0, smoothstep(-5.0, 0.0, o.z)) * (on >= 0 && on != i ? 0.25 : 1.0), r = airTo(b, to) * (on == i ? 0.3 : 1.0);
    w = 0.17 * (1.0 - exp(-w / 0.17)); r = 0.14 * (1.0 - exp(-r / 0.14));
    more += w * vec3(0.78, 0.76, 1.33) + r * vec3(1.0, 0.07, 0.05); way += w * clamp(-a.z, 0.0, to) + r * clamp(-b.z, 0.0, to); much += w + r;
  }
  if (much <= 0.0) return;
  more *= uLampAir;
  float was = dot(sum, vec3(1.0)) + 1e-5, now = dot(more, vec3(1.0));
  sum += more;
  far = sqrt(mix(far * far, min(way / much / 128.0, 1.0), now / (was + now)));
}
`,
  // the light is kept over the frames (`RAYS_KEPT` in src/rays/light.js): where what shows at `at` (the camera's space) stood on the screen of the frame before. Theirs goes along with its car
  kept: /* glsl */ `
uniform float uLampAir;
uniform int uCars;
uniform mat4 uCarIn[${CARS}], uCarWas[${CARS}];
uniform vec4 uBeam[${CARS}], uBeamAt[${CARS}], uBeamTail[${CARS}];
vec4 lampWas(vec4 at, vec4 was) {
  if (uLampAir <= 0.0) return was;
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    if (uBeam[i].w + uBeamTail[i].w < 0.004) continue;
    vec3 c = (uCarIn[i] * at).xyz;
    if (abs(c.x) < 3.6 && c.y > -0.6 && c.y < 2.6 && c.z > -uBeamAt[i].x - 11.0 && c.z < uBeamTail[i].z + 3.6) return uCarWas[i] * vec4(c, 1.0);
  }
  return was;
}
`,
};

// ------------------------------------------------------------------ the lamps themselves
const VERT = /* glsl */ `
attribute vec4 aAt;      // where the lamp is, how wide its glow is (m)
attribute vec4 aWide;    // the car's way to the right, as long as half the glass is wide; half the glass's height
attribute vec4 aTint;    // its colour, how bright the glass
attribute vec2 aGlow;    // how bright the glow round it; how much of what stands behind the glass it covers
uniform float uPx;       // how high a pixel is a metre off
uniform float fogNear, fogFar;
varying vec4 vQ;
varying vec4 vTint;
varying vec2 vGlow;
void main() {
  vec4 mv = viewMatrix * vec4(aAt.xyz, 1.0);
  float d = length(mv.xyz), px = uPx * d;
  // the glass as the screen has it, half its width and half its height, never so thin that the picture loses it
  vec2 a = (mat3(viewMatrix) * aWide.xyz).xy, b = viewMatrix[1].xy * aWide.w;
  float w = length(aWide.xyz), la = max(1.3 * px, 0.35 * w), lb = max(1.3 * px, 0.4 * aWide.w);
  a = a.x < 0.0 ? -a : a;
  float na = length(a), nb = length(b), small = min(1.0, max(na, 0.35 * w) / la) * min(1.0, max(nb, 0.4 * aWide.w) / lb);
  a = na < la ? vec2(la, 0.0) : a; b = nb < lb ? vec2(0.0, lb) : b;
  float S = max(max(aAt.w, 3.4 * px), 1.35 * max(length(a), length(b)));
  vec2 q = position.xy * S;
  vQ = vec4(position.xy, vec2(q.x * b.y - q.y * b.x, q.y * a.x - q.x * a.y) / (a.x * b.y - a.y * b.x));
  // (lamps are seen further through the haze than what they stand on)
  float f = smoothstep(fogNear, floor(fogFar), -mv.z);
  float k = 1.0 - f * f;
  vTint = vec4(aTint.rgb * k, aTint.a * mix(0.45, 1.0, sqrt(small)));
  vGlow = vec2(aGlow.x, aGlow.y * k);
  mv.xy += q;
  // (before the car's own skin, which bends round the glass)
  mv.xyz *= 1.0 - min((0.28 + 0.004 * d) / d, 0.4);
  gl_Position = projectionMatrix * mv;
}`;
const FRAG = /* glsl */ `
varying vec4 vQ;
varying vec4 vTint;
varying vec2 vGlow;
void main() {
  float r = 1.0 - dot(vQ.xy, vQ.xy);
  if (r <= 0.0) discard;
  vec2 s = vQ.zw * vQ.zw;
  float glass = 1.0 - smoothstep(0.3, 1.2, dot(s, s));
  // (an electric white has a little violet and blue at its edges, of the glass and of the glow; what is red stays red)
  vec3 rim = mix(vec3(1.0), vec3(0.78, 0.66, 1.12), smoothstep(0.3, 0.9, vTint.b));
  // (as strong as the glow is it takes of what stands behind it: only added, it ran over the top on a white car, cream round a head lamp and pink round a red one)
  float ring = vGlow.x * r * r * r, over = vGlow.y * glass;
  gl_FragColor = vec4(vTint.rgb * (vTint.a * glass * mix(rim, vec3(1.0), glass * glass) + ring * mix(rim, vec3(1.0), r * r)), over + (1.0 - over) * ring * max(vTint.r, vTint.b));
}`;
const QUAD = new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]);
// (as the screen shows them: the frame adds them up there. The picture's film finish warms all that is bright and adds a warm bloom to what reaches its top, so a plain white came out
// cream: an LED's white is written much bluer than it is to be, and with `front` it stays under that top. FAR: a faint point far off is not warmed so, and was violet)
// (and what is red has next to nothing else in it, or the brakes come out orange, the colour of the signals beside them)
const TINT = [0.66, 0.74, 1.0], FAR = [0.84, 0.89, 1.0], TAIL = [1.0, 0.03, 0.05], STOP = [1.0, 0.0, 0.04], BACK = [0.78, 0.87, 1.0];
// How strong each part is.
// - The light on the road: `head` lamps, `tail` lamps, more on the brakes (`stop`), in reverse (`back`)
// - The model's own red lamps, lit in their own shape: all the time (`own`) and on the brakes (`ownStop`), some four times as bright ("also have some back light on all the time,
//   but of course a lot less intense as the brake lights", then "increase a touch the always on rear light"). No brighter than that: past some 0.8 the picture's tone curve turns a
//   red orange
// - The glass laid over them, near by and far off (a lamp of less than a pixel needs more): of the head lamps (`front`; `frontCover`: how much of the model's own lamp it stands in for, or
//   the two together burn out to cream), of the tail lamps (`rear`), of the brakes on top of that (`rearStop`),
//   of the reverse (`white`). And the round glow about each: of the head lamps (`frontGlow`, `frontFar` more far off), of the tail lamps (`rearGlow`, hardly any near by, where it would lie
//   pink on a white car and red on the signals; `rearFar`), on the brakes (`stopGlow`)
// - `bare`: on a plain stand-in, which has no lamp of its own there: the lit glass covers its paint, or red added to a white box would be a pale pink
// - `lampsBy`: how much of the head lamps' light on the road goes where street lamps light it all along
const S = {
  head: 3.4, tail: 0.62, stop: 1.5, back: 1.2, own: 0.20, ownStop: 0.68,
  front: 0.87, frontCover: 0.75, frontGlow: 0.08, frontFar: 0.37, rear: [0.05, 0.30], rearStop: [0.34, 0.40], rearGlow: 0.03, stopGlow: 0.07, rearFar: 0.27, white: 0.7, whiteGlow: 0.09,
  bare: 0.85, bareRear: 0.62, bareStop: 0.38, lampsBy: 0.25,
};
// (the model's own head lamps: what colour they have there, and what a scan's picture of warm bulbs is multiplied by to have it: hardly any red or green, which the tone curve gives
// them back; and what the red of a scan's picture is multiplied by)
const HUE = new THREE.Color(1, 0.15, 0.3);
const LED = new THREE.Color(0.13, 0.21, 1.1), LED_SCAN = new THREE.Color(0.33, 0.55, 3.4);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// phone: a phone's page; beams: false, the lit lamps alone, nothing of their light on the road or in the air (a city whose src/cities/<city>.js hands over no CAR_BEAMS);
// night: how dark it is there, 0 to 1, asked each frame, in a city whose sky has no styles to go by; heads: the street lamps' lit heads there, a list of x, y, z a map square
// (`heads` of src/world/props.js; one knocked over far under the ground)
export function createCarLights(scene, { phone = false, beams = true, night = null, heads = null } = {}) {
  const MAX = phone ? 56 : 140, REACH = phone ? 260 : 400, NEAR = 60;
  const at = new Float32Array(MAX * 4), wide = new Float32Array(MAX * 4), tint = new Float32Array(MAX * 4), glow = new Float32Array(MAX * 2);
  const geo = new THREE.InstancedBufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(QUAD, 3));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  const attrs = [['aAt', at, 4], ['aWide', wide, 4], ['aTint', tint, 4], ['aGlow', glow, 2]].map(([name, arr, k]) => { const a = new THREE.InstancedBufferAttribute(arr, k); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(name, a); return a; });
  geo.instanceCount = 0;
  const mat = keepAlpha(new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, fog: true, transparent: true, depthWrite: false, toneMapped: false,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uPx: { value: 0.001 } }]),
  }));
  const mesh = new THREE.Mesh(geo, mat);
  // (as far as the glass covers what stands behind it, that is taken off; else the light is added)
  mat.blendSrc = THREE.OneFactor; mat.blendDst = THREE.OneMinusSrcAlphaFactor;
  mesh.name = "cars' lamps";
  mesh.frustumCulled = false; mesh.matrixAutoUpdate = false;
  mesh.renderOrder = 4;                   // (after the car's own glass, the mist and the smoke behind it)
  haze.inAside(mesh, false);              // (not in the small looks round the car that its paint mirrors)
  scene.add(mesh);

  const pale = [0, 0, 0];
  let n = 0, k = 1, dark = 0.35, most = phone ? 1 : 2, rays = 1, airy = true, step = 0, clock = 0;
  const air = CAR_AIR.uniforms.uLampAir;
  // the cars near enough for their light to matter, used again each frame: [0] ours, if it is drawn
  const near = [], entry = () => ({ id: null, spec: null, L: null, x: 0, y: 0, z: 0, s: 0, c: 1, hw: 1, hl: 2, d: 0, on: 1, by: null, beam: new Float32Array(CAR_BEAMS.size) });
  let nears = 0;
  // what is kept of a car from frame to frame, each eased (ours here, the others' on their own records): how far on the brakes and in reverse it is, how thick the air is before its
  // nose and behind its tail, how much the street lamps light the road before it, and when that was last asked
  const own = { lampB: 0, lampR: 0, airF: 0, airT: 0, lampN: 0, lampT: 0, lampAsk: -1 };
  const eased = (was, to, quick, slow) => { const w = was || 0; return w + (to - w) * Math.min(1, step * (to > w ? quick : slow)); };
  function lampsAbout(x, z) {
    const lists = heads();
    let s = 0;
    for (let i = 0; i < lists.length; i++) for (let l = lists[i], j = 0; j < l.length; j += 3) { const dx = l[j] - x, dz = l[j + 2] - z, d2 = dx * dx + dz * dz; if (d2 < 1600 && l[j + 1] > -900) s += Math.exp(d2 / -196); }
    return Math.min(1, s);
  }
  // (the car's own ways: to the right, up and behind it, in the map's)
  const R = new Float64Array(9);
  function waysOf(q) {
    const { x, y, z, w } = q;
    R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y + z * w); R[2] = 2 * (x * z - y * w);
    R[3] = 2 * (x * y - z * w); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z + x * w);
    R[6] = 2 * (x * z + y * w); R[7] = 2 * (y * z - x * w); R[8] = 1 - 2 * (x * x + y * y);
  }
  function waysBy(yaw) { const s = Math.sin(yaw), c = Math.cos(yaw); R[0] = c; R[1] = 0; R[2] = s; R[3] = 0; R[4] = 1; R[5] = 0; R[6] = -s; R[7] = 0; R[8] = c; }
  function quad(ox, oy, oz, x, y, z, w, h, r, g, b, glass, ring, size, cover) {
    if (n >= MAX) return;
    const i = n++ * 4;
    at[i] = ox + R[0] * x + R[3] * y + R[6] * z; at[i + 1] = oy + R[1] * x + R[4] * y + R[7] * z; at[i + 2] = oz + R[2] * x + R[5] * y + R[8] * z; at[i + 3] = size;
    wide[i] = R[0] * w / 2; wide[i + 1] = R[1] * w / 2; wide[i + 2] = R[2] * w / 2; wide[i + 3] = h / 2;
    tint[i] = r; tint[i + 1] = g; tint[i + 2] = b; tint[i + 3] = glass;
    glow[i >> 1] = ring; glow[(i >> 1) + 1] = cover;
  }
  // A lamp and its twin on the other side, the eye `lat` m to the right of the car's middle and `b` m before that end. A car's corners are round and the lit glass is a flat
  // sheet: from across the car what lies out by the corner is round it, and would stand out past the car's own outline. `edge`: how far out the outermost lamp there reaches
  const round = (l, b, half) => (l > 0 && b > 0 ? Math.min(half, 0.25 * ((l + b) / Math.sqrt(l * l + b * b) - 1)) : 0);
  function pair(ox, oy, oz, P, z, edge, lat, b, tint, glass, ring, size, cover) {
    const w = P[2], out = P[0] + w / 2, gone = edge - out, c = Math.min(w / 2, Math.max(0, round(edge - lat, b, 0.2) - gone)), e = Math.min(w / 2, Math.max(0, round(edge + lat, b, 0.2) - gone));
    quad(ox, oy, oz, P[0] - c / 2, P[1], z, w - c, P[3], tint[0], tint[1], tint[2], glass, ring, size, cover);
    quad(ox, oy, oz, e / 2 - P[0], P[1], z, w - e, P[3], tint[0], tint[1], tint[2], glass, ring, size, cover);
  }
  const edgeOf = (L) => { let e = 0; for (const P of [...L.tail, ...L.stop, L.back]) e = Math.max(e, P[0] + P[2] / 2); return e; };
  // one car's lamps that face the eye: its place on the map, how solid it is drawn, how far on the brakes and in reverse it is; `bare`: a plain stand-in
  function lamps(L, ox, oy, oz, cam, d, on, brake, back, bare) {
    const ex = cam.x - ox, ey = cam.y - oy - 0.7, ez = cam.z - oz;
    // (how much the eye stands before its nose, or behind its tail: from the lamps, not from the car's middle)
    const f = -(R[6] * ex + R[7] * ey + R[8] * ez), H = L.head, za = L.at[0], zb = L.at[1], lat = R[0] * ex + R[1] * ey + R[2] * ez, side = Math.abs(lat), far = smooth(20, 90, d);
    const df = f + za, db = -f - zb, kf = smooth(-0.12, 0.5, df / Math.sqrt(df * df + side * side + ey * ey + 0.01)), kb = smooth(-0.12, 0.5, db / Math.sqrt(db * db + side * side + ey * ey + 0.01));
    if (kf > 0.02) {
      const glass = (bare ? S.bare : S.front * L.add) * kf * on, ring = (S.frontGlow + S.frontFar * far) * kf * kf * on;
      for (let i = 0, w = smooth(80, 170, d); i < 3; i++) pale[i] = TINT[i] + (FAR[i] - TINT[i]) * w;
      pair(ox, oy, oz, H, za, H[0] + H[2] / 2, lat, df, pale, glass, ring, 0.5, Math.min(1, (bare ? 1 : S.frontCover * L.add) * kf * on));
    }
    if (kb < 0.02) return;
    const q = kb * on, edge = L.edge || (L.edge = edgeOf(L)), ring = (S.rearGlow + S.stopGlow * brake + S.rearFar * far) * q;
    // far off, and on a stand-in, one red point a side; near by what is red all the time, what the brakes add, the white of the reverse, each where it is
    if (bare || d > NEAR) { pair(ox, oy, oz, L.tail[0], zb, edge, lat, db, TAIL, (bare ? S.bareRear + S.bareStop * brake : S.rear[1] + S.rearStop[1] * brake) * q, ring, 0.4 + 0.12 * brake, bare ? Math.min(1, q) : 0); return; }
    const m = smooth(8, 45, d), red = (S.rear[0] + (S.rear[1] - S.rear[0]) * m) * q, stop = (S.rearStop[0] + (S.rearStop[1] - S.rearStop[0]) * m) * q * brake;
    for (let i = 0; i < L.tail.length; i++) pair(ox, oy, oz, L.tail[i], zb, edge, lat, db, TAIL, red, i ? 0 : ring, 0.36, 0);
    if (brake > 0.02) for (let i = 0; i < L.stop.length; i++) pair(ox, oy, oz, L.stop[i], zb, edge, lat, db, STOP, stop, 0, 0.1, 0);
    if (back > 0.02) pair(ox, oy, oz, L.back, zb, edge, lat, db, BACK, S.white * back * q, S.whiteGlow * back * q, 0.22, 0);
  }
  // A model's own lamps in the dark: its red ones as bright as lamps are there, its head lamps electric (`night` of applyLights in src/cars/models/kit.js). Said once a car, and again
  // when the dark or the slider changes
  const nights = new Map();
  let darks = 1;
  function dress(model, id, L) {
    if (!model?.setLights || model.darks === darks) return;
    let N = nights.get(id);
    if (!N) nights.set(id, N = { k: 0, tail: S.own, stop: S.ownStop, red: L.red, head: LED, scan: LED_SCAN, hue: HUE });
    N.k = Math.min(1, k * dark); model.night = N; model.darks = darks; model.setLights();
  }
  function dusk(d) { if (d !== dark) { dark = d; darks++; } }
  function note(id, spec, L, x, y, z, yaw, hw, hl, d, on, by) {
    if (!beams || nears >= 24) return;
    const e = near[nears] || (near[nears] = entry());
    nears++;
    e.id = id; e.spec = spec; e.L = L; e.x = x; e.y = y; e.z = z; e.s = Math.sin(yaw); e.c = Math.cos(yaw); e.hw = hw; e.hl = hl; e.d = d; e.on = on; e.by = by;
  }
  return {
    mesh,
    // the look's `clights` (CAR LIGHTS; 0 none)
    get k() { return k; }, set k(v) { k = Math.min(2, Math.max(0, v)); darks++; },
    // the look's `clrays` (CAR LIGHT GLOW; 0 none): how much of their light shows in thick air
    get rays() { return rays; }, set rays(v) { rays = Math.min(3, Math.max(0, v)); },
    // how dark the sky's style is, by its haze: all of it under the northern lights, about a third before a bright evening, where a lamp hardly shows
    night(h) { if (!night) dusk(1 - 0.65 * smooth(0.56, 0.70, 0.3 * h[0] + 0.59 * h[1] + 0.11 * h[2])); },
    get dark() { return dark; },
    // how many cars beside ours light the road, those nearest the camera: two, one on a computer's middle rungs and a phone, none on the bottom ones (nor any glow in the air there)
    detail(v) { most = v < 0.6 ? 0 : v < 1 || phone ? 1 : 2; airy = v >= 0.6; },
    get most() { return most; },
    // each frame, once the cars are placed: our car (null: not drawn) with its model, the others (src/net/multiplayer.js bodies(); `whole` gives the model of one that has it), the
    // camera, how high the picture is
    update(dt, car, model, others, whole, camera, high) {
      n = nears = 0;
      if (night) dusk(night());
      const on = k * dark;
      step = dt; clock += dt; air.value = 0;      // (`beam` below says where there is some)
      if (!(on > 0)) {
        geo.instanceCount = 0; mesh.visible = false;
        if (car && model) dress(model, car.spec.id, lampsOf(car.spec, car.halfWid, car.halfLen));
        for (let i = 0; i < others.length; i++) { const r = others[i]; if (r.wheels) dress(whole(r.id)?.model, r.spec.id, lampsOf(r.spec, r.hw, r.hl)); }
        return;
      }
      const cam = camera.position, ease = Math.min(1, dt * 16);
      if (car && model) {
        own.lampB += ((car.brake > 0 ? 1 : 0) - own.lampB) * ease; own.lampR += ((car.reversing ? 1 : 0) - own.lampR) * ease;
        const group = model.group, s = car.spec, L = lampsOf(s, car.halfWid, car.halfLen), p = group.position, dry = car.inWater ? 0 : 1;
        dress(model, s.id, L);
        const d = Math.sqrt((p.x - cam.x) ** 2 + (p.z - cam.z) ** 2);
        waysOf(group.quaternion);
        if (dry) lamps(L, p.x, p.y, p.z, cam, d, on, own.lampB, own.lampR, false);
        note('', s, L, p.x, p.y, p.z, car.yaw, car.halfWid, car.halfLen, d, on * dry, own);
      }
      // (the near ones first, should there be more than there is room for)
      for (let far = 0; far < 2; far++) for (let i = 0; i < others.length; i++) {
        const r = others[i], dx = r.x - cam.x, dz = r.z - cam.z, d2 = dx * dx + dz * dz;
        if (far ? d2 < 14400 || d2 > REACH * REACH : d2 >= 14400) continue;
        const d = Math.sqrt(d2), o = r.wheels ? whole(r.id) : null, g = o?.near ? o.model?.group : null, off = r.a - r.spec.wheelbase / 2, L = lampsOf(r.spec, r.hw, r.hl);
        r.lampB = (r.lampB || 0) + ((r.brake ? 1 : 0) - (r.lampB || 0)) * ease; r.lampR = (r.lampR || 0) + ((r.reversing ? 1 : 0) - (r.lampR || 0)) * ease;
        const x = g ? g.position.x : r.x + Math.sin(r.yaw) * off, y = g ? g.position.y : r.y, z = g ? g.position.z : r.z - Math.cos(r.yaw) * off;
        const lit = on * (r.fa ?? 1) * (r.inWater ? 0 : 1) * (1 - smooth(REACH * 0.8, REACH, d));
        if (o) dress(o.model, r.spec.id, L);
        if (g) waysOf(g.quaternion); else waysBy(r.yaw);
        if (lit > 0.01) lamps(L, x, y, z, cam, d, lit, r.lampB, r.lampR, !g);
        if (d < NEAR + 25) note(r.id, r.spec, L, x, y, z, r.yaw, r.hw, r.hl, d, lit, r);
      }
      geo.instanceCount = n;
      mesh.visible = n > 0;
      if (!n) return;
      mat.uniforms.uPx.value = 2 * Math.tan(camera.fov * Math.PI / 360) / Math.max(200, high);
      for (let i = 0; i < attrs.length; i++) { const a = attrs[i]; a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
    },
    // the light one of them throws, for src/temporal.js (`id` '' ours; `share` 0 to 1: a car about to lose its place among the nearest fades out before it does)
    beam(id, share = 1) {
      let e = null;
      for (let i = 0; i < nears; i++) if (near[i].id === id) { e = near[i]; break; }
      if (!e) return null;
      const f = e.beam, L = e.L, h = e.by, on = e.on * share * (id === '' ? 1 : 1 - smooth(NEAR * 0.72, NEAR, e.d));
      if (on < 0.01) return null;
      f[4] = -L.ends[0]; f[5] = L.ends[1]; f[6] = L.head[1]; f[7] = L.head[0];
      // (the street lamps are looked over some five times a second for each car)
      const a = f[4] + 12, b = f[4] + 2.6, c = f[5] + 0.7;
      if (heads && !(Math.abs(clock - h.lampAsk) < 0.2)) { h.lampT = lampsAbout(e.x + e.s * a, e.z - e.c * a); h.lampAsk = clock; }
      h.lampN = eased(h.lampN, h.lampT || 0, 2.5, 2.5);
      f[0] = S.head * on * (1 - S.lampsBy * h.lampN); f[1] = (S.tail + S.stop * h.lampB) * on; f[2] = S.back * h.lampR * on;
      // (how thick the air is: in within a quarter of a second, out within one; and a thin veil shows more of the light than its share)
      const glows = airy && rays > 0;
      h.airF = glows ? eased(h.airF, thickAt(e.x + e.s * b, e.y + 0.7, e.z - e.c * b), 6, 1.8) : 0;
      h.airT = glows ? eased(h.airT, thickAt(e.x - e.s * c, e.y + 0.7, e.z + e.c * c), 6, 1.8) : 0;
      f[3] = h.airF * (1.6 - 0.6 * h.airF); f[16] = h.airT * (1.6 - 0.6 * h.airT);
      if (f[3] + f[16] > 0.004) air.value = rays * dark;      // (and before a sky that is bright itself a glow in the air shows less than a lamp does on the road)
      f[8] = f[9] = f[10] = f[11] = 0;
      // (another's as far as ours only close by: what lies furthest from it lies right before the camera, where it is most of the picture and least of its light)
      f[12] = id === '' ? 58 : 58 - 22 * smooth(12, 26, e.d);
      f[13] = L.tail[0][0]; f[14] = L.tail[0][1]; f[15] = L.at[1];
      // what stands in it: the nearest car ahead, as wide as it stands across the way
      let best = 32;
      for (let i = 0; i < nears; i++) {
        const o = near[i];
        if (o === e) continue;
        const dx = o.x - e.x, dz = o.z - e.z, ahead = dx * e.s - dz * e.c, out = dx * e.c + dz * e.s, turn = Math.abs(o.s * e.s + o.c * e.c), cross = Math.abs(o.s * e.c - o.c * e.s);
        const deep = o.hl * turn + o.hw * cross, broad = o.hw * turn + o.hl * cross, D = ahead - deep - f[4];
        if (D < 0.4 || D >= best || Math.abs(out) - broad > 1.2 + 0.5 * D) continue;
        best = D;
        const m = D + deep * 0.6;
        f[8] = out / m; f[9] = broad / m; f[10] = D; f[11] = 1 - smooth(20, 32, D);
      }
      return f;
    },
    get count() { return n; },
  };
}
