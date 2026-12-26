// The cars' lamps, lit (Martin, 26 Dec 2026, of Finland's two cities under the northern lights: "perhaps for finland darkness build also back and
// front lights to be working on all cars? nothing dramatic"). Every car that is driven has them, ours, the other players' and a replay's: head lamps on,
// tail lamps on and brighter on the brakes, white behind in reverse. A parked car's are off, as in life.
//
// Two parts, and neither is a light of three.js's, a picture or a second drawing of anything:
// - What the lamps light (CAR_BEAMS): some lines in the pass that builds the picture up over several frames anyway (src/temporal.js, CARLIT there). A pixel's
//   depth says where it stands, so where it stands before each of the four cars there; the light there is worked out from that alone and lies on what the
//   frame has there, road, kerb, wall, tree or the car ahead alike, as much brighter as the light makes it. Low beams: a soft pool ahead that is gone by 55 m,
//   cut off at the lamps' own height, and a car that stands in it throws its shadow. A breath of red on the road behind, more of it on the brakes.
//   Our car and the two others nearest the camera (one on a phone and the middle rungs, on the bottom ones ours alone). Alone it is nothing the card would notice.
// - The lamps themselves: one small piece of quads for all cars together, two a car: the glass lit, as wide and high as that car's own lamp is, and a faint
//   round glow about it. Far off, where a car is a plain stand-in without lamps, that is what is seen of it: two white points or two red ones.
// How strong it all is goes by how dark the sky's style is (`night`), and by the look's `clights` CAR LIGHTS. `?carlights=0` without. A city has it by the
// line of its own in src/cities/<city>.js. A new car wants its line in LAMPS, measured square on from the front and from behind.
import * as THREE from 'three';
import { CARS } from '../temporal.js';
import { haze } from '../still.js';
import { keepAlpha } from '../fogblack.js';

// Each kind's lamps in its model's own space (m; the front is -z, the middle of the wheelbase on the road is 0): the head lamps' and the tail lamps' [out from the
// middle, height, width, height of the glass, where the glass stands]; the body's two ends; how much the lit glass adds to the lamp the model has (1: a grey
// glass, less where the model's own is lit already); how warm the light is (1 a bulb, 0 an electric car's)
const LAMPS = {
  w201: [[0.60, 0.61, 0.34, 0.18, -1.875], [0.52, 0.655, 0.48, 0.11, 2.205], -2.12, 2.34, 1, 1],
  audi200: [[0.575, 0.645, 0.34, 0.13, -2.219], [0.57, 0.71, 0.52, 0.13, 2.313], -2.38, 2.45, 1, 1],
  passat: [[0.62, 0.68, 0.28, 0.14, -2.001], [0.72, 0.80, 0.17, 0.24, 2.157], -2.28, 2.53, 1, 0.9],
  crv: [[0.69, 0.94, 0.34, 0.13, -2.048], [0.77, 1.09, 0.21, 0.18, 2.179], -2.22, 2.32, 0.4, 0.9],
  enyaq: [[0.68, 0.85, 0.33, 0.07, -2.096], [0.63, 1.03, 0.52, 0.07, 2.346], -2.26, 2.42, 0.4, 0],
  rav4: [[0.74, 0.95, 0.27, 0.09, -2.121], [0.66, 1.09, 0.50, 0.07, 2.221], -2.29, 2.33, 0.4, 0.2],
  mazda6: [[0.70, 0.72, 0.34, 0.08, -2.134], [0.67, 0.935, 0.44, 0.09, 2.37], -2.35, 2.47, 0.4, 0.5],
  bz4x: [[0.79, 0.885, 0.22, 0.08, -2.126], [0.60, 1.085, 0.60, 0.05, 2.374], -2.36, 2.49, 0.4, 0],
  m3: [[0.63, 0.63, 0.26, 0.11, -1.907], [0.60, 0.81, 0.29, 0.15, 2.191], -2.20, 2.43, 1, 0.3],
  impreza: [[0.55, 0.615, 0.30, 0.12, -1.879], [0.62, 0.76, 0.32, 0.11, 2.004], -2.14, 2.16, 1, 1],
  focus: [[0.59, 0.61, 0.24, 0.13, -1.828], [0.57, 1.04, 0.11, 0.22, 1.665], -2.21, 2.10, 1, 1],
  f40: [[0.61, 0.50, 0.11, 0.10, -1.946], [0.565, 0.635, 0.15, 0.15, 2.049], -2.27, 2.16, 1, 1],
  cgt: [[0.69, 0.59, 0.22, 0.16, -1.933], [0.72, 0.72, 0.33, 0.14, 1.914], -2.40, 2.24, 1, 0.4],
  lfa: [[0.70, 0.655, 0.17, 0.13, -1.803], [0.65, 0.83, 0.39, 0.09, 2.084], -2.22, 2.32, 1, 0.2],
  murcielago: [[0.72, 0.565, 0.20, 0.12, -1.897], [0.68, 0.71, 0.33, 0.13, 2.148], -2.29, 2.32, 1, 0.4],
  gt3rs: [[0.70, 0.70, 0.20, 0.20, -1.753], [0.71, 0.805, 0.31, 0.06, 1.973], -2.24, 2.30, 1, 0],
  e61: [[0.64, 0.65, 0.22, 0.10, -2.05], [0.66, 0.785, 0.38, 0.10, 2.362], -2.32, 2.57, 0.4, 0.7],
  rocket: [[0.62, 0.57, 0.14, 0.08, -1.894], [0.42, 0.865, 0.80, 0.03, 2.09], -2.15, 2.21, 1, 0],
  bus: [[0.96, 0.81, 0.22, 0.11, -5.674], [1.12, 0.93, 0.11, 0.25, 6.328], -6.10, 6.34, 0.4, 0.6],
};
const guess = new Map();      // (a car without its line: about where any car has them)
function lampsOf(spec, hw, hl) {
  const own = LAMPS[spec.id];
  if (own) return own;
  let g = guess.get(spec.id);
  if (!g) guess.set(spec.id, g = [[hw * 0.7, 0.66, 0.24, 0.12, 0.25 - hl], [hw * 0.68, 0.82, 0.3, 0.1, hl - 0.12], -hl, hl, 0.7, 0.5]);
  return g;
}

// ------------------------------------------------------------------ what they light
// For the pass of src/temporal.js: `beamsAt` gives the light on a place of the camera's space, now and as it was a frame ago (the beams go along with the car, so
// what the picture has kept of a place is brought from the one to the other, or the light would trail behind the car by some frames).
export const CAR_BEAMS = {
  // (a car's figures for a frame: how strong ahead, behind and in reverse, how warm; its nose and its tail, the lamps' height, how far out they stand; what stands in
  // its light: which way (m to the side a metre ahead), how wide, from how far on, how much of it; how far ahead its light reaches)
  size: 13,
  uniforms: () => {
    const v4 = () => Array.from({ length: CARS }, () => new THREE.Vector4());
    return { uBeams: { value: 0 }, uBeam: { value: v4() }, uBeamAt: { value: v4() }, uBeamBy: { value: v4() }, uBeamTo: { value: new Float32Array(CARS) },
      uBeamZ: { value: Array.from({ length: CARS }, () => new THREE.Vector2()) }, uCarThen: { value: Array.from({ length: CARS }, () => new THREE.Matrix4()) } };
  },
  glsl: /* glsl */ `
uniform float uBeams;                 // how deep into the frame their light reaches at the most (as the depth picture has it; 0: no car's lamps shine here)
uniform vec2 uBeamZ[${CARS}];              // from where to where each car's does
uniform vec4 uBeam[${CARS}], uBeamAt[${CARS}], uBeamBy[${CARS}];
uniform float uBeamTo[${CARS}];
uniform mat4 uCarThen[${CARS}];              // a car's own space to what it was a frame ago
// (their colours against the blue of that night, as the street lamps' is: what is lit has the night's colour in it)
const vec3 BULB = vec3(1.75, 1.0, 0.42), WHITE = vec3(1.5, 1.0, 0.66), RED = vec3(2.3, 0.10, 0.07);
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
    return mix(WHITE, BULB, K.w) * (K.x * k);
  }
  float b = c.z - A.y;
  if (b <= 0.0 || b > 6.5) return vec3(0.0);
  float s = 0.55 + 0.4 * b, g = 0.6 * (hump((x - A.w) / s) + hump((x + A.w) / s)) * smoothstep(0.0, 0.9, b) * smoothstep(6.5, 3.0, b) * mix(1.0, 0.3, smoothstep(0.0, 1.2, y)) * smoothstep(-3.0, -1.2, c.y);
  return RED * (K.y * g * exp(-0.6 * b)) + WHITE * (K.z * g * exp(-0.3 * b));
}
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
    const Z = u.uBeamZ.value[n];
    if (!f) { Z.set(2, -1); return 0; }
    u.uBeam.value[n].fromArray(f, 0); u.uBeamAt.value[n].fromArray(f, 4); u.uBeamBy.value[n].fromArray(f, 8); u.uBeamTo.value[n] = f[12];
    u.uCarThen.value[n].copy(then).invert().multiply(now);
    // how far off the car stands along the camera's way, how much of a metre ahead of it and of one to its side goes that way, and so between which two depths all of its light lies
    const e = now.elements, v = view.elements, p = proj.elements, at = -(v[2] * e[12] + v[6] * e[13] + v[10] * e[14] + v[14]);
    const on = v[2] * e[8] + v[6] * e[9] + v[10] * e[10], side = Math.abs(v[2] * e[0] + v[6] * e[1] + v[10] * e[2]), a = f[4] + f[12], b = f[5] + 6.5;
    const aw = side * (3 + 1.6 * a) + 2, bw = side * (3 + 1.6 * b) + 2, lo = Math.min(at + on * a - aw, at - on * b - bw), hi = Math.max(at + on * a + aw, at - on * b + bw);
    const deep = 0.5 - 0.5 * p[10];
    Z.set(lo > 0.5 ? deep + 0.5 * p[14] / lo : 0, hi > 0.5 ? deep + 0.5 * p[14] / hi : -1);
    return Math.max(0, Z.y);
  },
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
  gl_FragColor = vec4(vTint.rgb * (vTint.a * glass + vGlow.x * r * r * r), vGlow.y * glass);
}`;
const QUAD = new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]);
// (as the screen shows them: the frame adds them up there)
const TINT = [[0.86, 0.94, 1.0], [1.0, 0.86, 0.62]], TAIL = [1.0, 0.085, 0.055];
// How strong each part is. The light on the road: head lamps, tail lamps, more on the brakes, in reverse. The glass and the round glow of a head lamp (more of it far off), of a
// tail lamp (more on the brakes, more far off; hardly any near by, where it would lie pink on a white car), of the white lamp of the reverse. `bare`: on a plain stand-in, which has no
// lamp of its own there: the lit glass covers its paint, or red added to a white box would be a pale pink
const S = { head: 5.0, tail: 0.55, brake: 1.5, back: 1.2, front: 0.72, frontGlow: 0.08, frontFar: 0.37, rear: 0.26, rearBrake: 0.42, bare: 0.85, bareRear: 0.82, bareBrake: 0.25, rearGlow: 0.03, rearGlowBrake: 0.10, rearFar: 0.24, white: 0.7, whiteGlow: 0.11 };
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export function createCarLights(scene, { phone = false } = {}) {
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

  let n = 0, k = 1, dark = 0.35, most = phone ? 1 : 2;
  // the cars near enough for their light to matter, used again each frame: [0] ours, if it is drawn
  const near = [], entry = () => ({ id: null, spec: null, L: null, x: 0, z: 0, s: 0, c: 1, hw: 1, hl: 2, d: 0, on: 1, brake: 0, back: 0, beam: new Float32Array(CAR_BEAMS.size) });
  let nears = 0;
  const own = { brake: 0, back: 0 };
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
  // The two lamps at one end of a car, the eye `lat` m to the right of its middle and `b` m before that end. A car's corners are round and the lit glass is a flat
  // sheet: of the lamp seen from across the car the outer end lies round the corner, and would stand out past the car's own outline
  const bend = (l, b, w) => (l > 0 && b > 0 ? Math.min(0.5 * w, 0.25 * ((l + b) / Math.sqrt(l * l + b * b) - 1)) : 0);
  function pair(ox, oy, oz, P, lat, b, r, g, bl, glass, ring, size, cover) {
    const c = bend(P[0] - lat, b, P[2]), e = bend(P[0] + lat, b, P[2]);
    quad(ox, oy, oz, P[0] - c / 2, P[1], P[4], P[2] - c, P[3], r, g, bl, glass, ring, size, cover); quad(ox, oy, oz, e / 2 - P[0], P[1], P[4], P[2] - e, P[3], r, g, bl, glass, ring, size, cover);
  }
  // one car's lamps that face the eye: its place on the map, how solid it is drawn, how far on the brakes and in reverse it is; `bare`: a plain stand-in
  function lamps(L, ox, oy, oz, cam, d, on, brake, back, bare) {
    const ex = cam.x - ox, ey = cam.y - oy - 0.7, ez = cam.z - oz;
    // (how much the eye stands before its nose, or behind its tail: from the lamps, not from the car's middle)
    const f = -(R[6] * ex + R[7] * ey + R[8] * ez), H = L[0], T = L[1], lat = R[0] * ex + R[1] * ey + R[2] * ez, side = Math.abs(lat), far = smooth(20, 90, d);
    const df = f + H[4], db = -f - T[4], kf = smooth(-0.12, 0.5, df / Math.sqrt(df * df + side * side + ey * ey + 0.01)), kb = smooth(-0.12, 0.5, db / Math.sqrt(db * db + side * side + ey * ey + 0.01));
    if (kf > 0.02) {
      const w = L[5], r = TINT[0][0] + (TINT[1][0] - TINT[0][0]) * w, g = TINT[0][1] + (TINT[1][1] - TINT[0][1]) * w, b = TINT[0][2] + (TINT[1][2] - TINT[0][2]) * w;
      const glass = (bare ? S.bare : S.front * L[4]) * kf * on, ring = (S.frontGlow + S.frontFar * far) * kf * kf * on;
      pair(ox, oy, oz, H, lat, df, r, g, b, glass, ring, 0.5, bare ? Math.min(1, kf * on) : 0);
    }
    if (kb > 0.02) {
      const glass = (bare ? S.bareRear + S.bareBrake * brake : S.rear + S.rearBrake * brake) * kb * on, ring = (S.rearGlow + S.rearGlowBrake * brake + S.rearFar * far) * kb * on, size = 0.4 + 0.12 * brake;
      pair(ox, oy, oz, T, lat, db, TAIL[0], TAIL[1], TAIL[2], glass, ring, size, bare ? Math.min(1, kb * on) : 0);
      if (back > 0.02 && d < NEAR) { const x = T[0] * 0.86, w = Math.min(0.12, T[2] * 0.4), h = Math.min(0.07, T[3] * 0.8), q = back * kb * on, a = S.white * q, b = S.whiteGlow * q; quad(ox, oy, oz, x, T[1], T[4], w, h, 1, 0.96, 0.9, a, b, 0.26, 0); quad(ox, oy, oz, -x, T[1], T[4], w, h, 1, 0.96, 0.9, a, b, 0.26, 0); }
    }
  }
  function note(id, spec, L, x, z, yaw, hw, hl, d, on, brake, back) {
    if (nears >= 24) return;
    const e = near[nears] || (near[nears] = entry());
    nears++;
    e.id = id; e.spec = spec; e.L = L; e.x = x; e.z = z; e.s = Math.sin(yaw); e.c = Math.cos(yaw); e.hw = hw; e.hl = hl; e.d = d; e.on = on; e.brake = brake; e.back = back;
  }
  return {
    mesh,
    // the look's `clights` (CAR LIGHTS; 0 none)
    get k() { return k; }, set k(v) { k = Math.min(2, Math.max(0, v)); },
    // how dark the sky's style is, by its haze: all of it under the northern lights, about a third before a bright evening, where a lamp hardly shows
    night(h) { dark = 1 - 0.65 * smooth(0.56, 0.70, 0.3 * h[0] + 0.59 * h[1] + 0.11 * h[2]); },
    get dark() { return dark; },
    // how many cars beside ours light the road, those nearest the camera: two, one on a computer's middle rungs and a phone, none on the bottom ones
    detail(v) { most = v < 0.6 ? 0 : v < 1 || phone ? 1 : 2; },
    get most() { return most; },
    // each frame, once the cars are placed: our car (null: not drawn) with its model's group, the others (src/net/multiplayer.js bodies(); `whole` gives the model of one that has it), the
    // camera, how high the picture is
    update(dt, car, group, others, whole, camera, high) {
      n = nears = 0;
      const on = k * dark;
      if (!(on > 0)) { geo.instanceCount = 0; mesh.visible = false; return; }
      const cam = camera.position, ease = Math.min(1, dt * 16);
      if (car && group) {
        own.brake += ((car.brake > 0 ? 1 : 0) - own.brake) * ease; own.back += ((car.reversing ? 1 : 0) - own.back) * ease;
        const s = car.spec, L = lampsOf(s, car.halfWid, car.halfLen), p = group.position, dry = car.inWater ? 0 : 1;
        const d = Math.sqrt((p.x - cam.x) ** 2 + (p.z - cam.z) ** 2);
        waysOf(group.quaternion);
        if (dry) lamps(L, p.x, p.y, p.z, cam, d, on, own.brake, own.back, false);
        note('', s, L, p.x, p.z, car.yaw, car.halfWid, car.halfLen, d, on * dry, own.brake, own.back);
      }
      // (the near ones first, should there be more than there is room for)
      for (let far = 0; far < 2; far++) for (let i = 0; i < others.length; i++) {
        const r = others[i], dx = r.x - cam.x, dz = r.z - cam.z, d2 = dx * dx + dz * dz;
        if (far ? d2 < 14400 || d2 > REACH * REACH : d2 >= 14400) continue;
        const d = Math.sqrt(d2), o = r.wheels ? whole(r.id) : null, g = o?.near ? o.model?.group : null, off = r.a - r.spec.wheelbase / 2, L = lampsOf(r.spec, r.hw, r.hl);
        r.lampB = (r.lampB || 0) + ((r.brake ? 1 : 0) - (r.lampB || 0)) * ease; r.lampR = (r.lampR || 0) + ((r.reversing ? 1 : 0) - (r.lampR || 0)) * ease;
        const x = g ? g.position.x : r.x + Math.sin(r.yaw) * off, y = g ? g.position.y : r.y, z = g ? g.position.z : r.z - Math.cos(r.yaw) * off;
        const lit = on * (r.fa ?? 1) * (r.inWater ? 0 : 1) * (1 - smooth(REACH * 0.8, REACH, d));
        if (g) waysOf(g.quaternion); else waysBy(r.yaw);
        if (lit > 0.01) lamps(L, x, y, z, cam, d, lit, r.lampB, r.lampR, !g);
        if (d < NEAR + 25) note(r.id, r.spec, L, x, z, r.yaw, r.hw, r.hl, d, lit, r.lampB, r.lampR);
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
      const f = e.beam, L = e.L, on = e.on * share * (id === '' ? 1 : 1 - smooth(NEAR * 0.72, NEAR, e.d));
      if (on < 0.01) return null;
      f[0] = S.head * on; f[1] = (S.tail + S.brake * e.brake) * on; f[2] = S.back * e.back * on; f[3] = L[5];
      f[4] = -L[2]; f[5] = L[3]; f[6] = L[0][1]; f[7] = L[0][0];
      f[8] = f[9] = f[10] = f[11] = 0;
      // (another's as far as ours only close by: what lies furthest from it lies right before the camera, where it is most of the picture and least of its light)
      f[12] = id === '' ? 58 : 58 - 22 * smooth(12, 26, e.d);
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
