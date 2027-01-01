// The street mirrored in its own wet stones (Martin, 25 Dec 2026, of Riga's AFTER RAIN in a narrow street: "review the wet look and
// tarmac and other pavement to make it more a stunning effect"). The mirror the ground had was one picture taken round the car, so
// a street of lit windows and lamps lay on its wet setts as a pale even sheen. Now the frame itself is read: for each wet pixel the
// way the eye's look goes on from the ground is walked through the frame's own depths, and what stands there is the picture.
//
// - How wet a pixel is the ground says itself, in the frame's alpha, which nothing else uses while the lens blur is off: 1 as every
//   surface writes it, less where water lies (`WETA`; the ground in src/world/terrain.js, what lies on it by src/world/wettop.js). So
//   each stone's top mirrors and its joints do not, at the frame's own sharpness; a car, a kerb's face, a leaf before the ground
//   covers the mirror by itself, and what is blended over the ground (mist, smoke, a car's soft shade) takes its share off it.
// - The walk is done at half the frame each way (a quarter of its pixels), only where something is wet. What it does not
//   meet, over the frame's top or behind a car, is read from the picture round the car the paint mirrors.
// - Wet stones are no pane of glass: their tops lean a little every way, which draws what they mirror out along the way
//   to the eye, the longer the further it stands behind them: a lamp becomes a long streak, a wall's foot stays where it is. Two
//   small passes do that (seven reads each); standing water keeps the walk's clear picture.
// - It is laid over the frame by the card's own blending, by what the alpha says, before the picture is built up over the frames,
//   so the glow, the grade and the kept picture all have it.
// Four small passes, two pictures of a quarter of the frame's pixels; the programs are made with the finish's (`look.warm`). On a computer's
// rungs with the effects; a phone and the lower rungs keep the picture round the car (WETA.y 0). `?wetmirror=0` the same everywhere.
import { sizeTo } from './sized.js';
import * as THREE from 'three';
import { pattern, turned, still } from './pattern.js';

const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
const HEAD = /* glsl */ `
precision highp float;
precision highp int;
in vec2 vUv;
out vec4 outColor;
// (what is mirrored is kept as the root of an eighth of its light: a lamp is brighter than the screen's white)
vec3 lit(vec3 c) { return c * c * 8.0; }
vec3 put(vec3 c) { return sqrt(clamp(c * 0.125, 0.0, 1.0)); }
`;
const STEPS = 20, CARS = 2;
const WALK = HEAD + /* glsl */ `
uniform sampler2D tNow, tNoise;
uniform highp sampler2D tDepth;
uniform samplerCube tRound, tRoundWas;
uniform float uFade, uGain, uTurn, uTime;
uniform sampler2D tWorld;             // the cars' lamps' light on what the frame shows (src/cars/worldlamps.js), and whether there is any
uniform float uWorld;
uniform vec2 uSize, uHalf;
uniform mat4 uInv, uProj, uEye;       // the screen to the camera's space, that to the screen, that to the world
uniform int uCars;                    // the cars near the camera: the camera's space to each one's own, and its box there
uniform mat4 uCarIn[${CARS}];
uniform vec3 uCarLo[${CARS}], uCarHi[${CARS}];
vec3 spotAt(vec2 uv, float z) { vec4 e = uInv * vec4(uv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0); return e.xyz / e.w; }
float farAt(vec2 uv) { return -spotAt(uv, textureLod(tDepth, uv, 0.0).r).z; }
// the frame's own values back to light, what is near the screen's white far over it: a lamp, a lit window, the sun's edge of a cloud
vec3 light(vec3 c) { c = pow(c, vec3(2.2)); return c / max(1.0 - 0.84 * max(c.r, max(c.g, c.b)), 0.14); }
// (how far over the mirroring spot stands what is seen at uv: seen nearly flat one dot further on the same ground is half a metre further off, so the way took
// the paving itself for what it met, now and then, and the foot of every wall far off flickered; 30 Dec 2026, Martin, by Riga's Opera: "some flickering")
float over(vec2 uv, vec3 c) { return dot(vec3(uEye[0].y, uEye[1].y, uEye[2].y), spotAt(uv, textureLod(tDepth, uv, 0.0).r) - c); }
void main() {
  float wet = 1.0 - textureLod(tNow, vUv, 0.0).a;
  if (wet < 0.004) { outColor = vec4(0.0); return; }
  float z = textureLod(tDepth, vUv, 0.0).r;
  vec3 c = spotAt(vUv, z);
  float d = length(c), n1 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  if (z > 0.99999 || d > 260.0) { outColor = vec4(0.0); return; }
  vec3 w = (uEye * vec4(c, 1.0)).xyz, v = mat3(uEye) * (c / d);
  if (v.y > -0.004) { outColor = vec4(0.0); return; }
  // the water's surface: each stone leans its own way (texels of some 0.2 m), standing water hardly at all
  float pool = smoothstep(0.72, 0.92, wet);
  vec2 lean = vec2(textureLod(tNoise, w.xz * 0.0197, 0.0).r, textureLod(tNoise, w.zx * 0.0223 + 0.31, 0.0).r) - 0.75;
  vec3 n = vec3(lean.x, 0.0, lean.y) * mix(0.10, 0.012, pool) * (1.0 - smoothstep(18.0, 60.0, d));
  // the last drops off the eaves: a ring now and then on standing water (one place in a square of 0.8 m, each at its own time)
  if (pool > 0.0 && d < 12.0) {
    vec2 g = w.xz / 0.8, id = floor(g);
    vec2 h = fract(sin(vec2(dot(id, vec2(127.1, 311.7)), dot(id, vec2(269.5, 183.3)))) * 43758.5453);
    float t = fract(uTime * (0.16 + 0.12 * h.x) + h.y), r = length(fract(g) - 0.3 - 0.4 * h) * 0.8, x = (r - 0.36 * t * 1.6) * 34.0;
    if (h.x > 0.45 && t < 0.62) n.xz += normalize(fract(g) - 0.3 - 0.4 * h + 1e-4) * cos(x) * exp(-0.12 * x * x) * 0.16 * (1.0 - t / 0.62) * pool * (1.0 - smoothstep(5.0, 12.0, d));
  }
  n = normalize(vec3(n.x, 1.0, n.z));
  vec3 rw = reflect(v, n);
  rw.y = max(rw.y, 0.004);
  vec3 r = normalize(rw * mat3(uEye));       // (the world's way in the camera's space)
  // where the way goes through a car's box: a step of a metre there went in at a sloped rear window and out over the roof, and the lamps under it stood
  // on the road by themselves, cut off in a straight line (27 Dec 2026)
  vec2 car = vec2(1e4, -1.0);
  for (int i = 0; i < uCars; i++) {
    vec3 a = (uCarIn[i] * vec4(c, 1.0)).xyz, b = mat3(uCarIn[i]) * r, q = (uCarLo[i] - a) / b, p = (uCarHi[i] - a) / b, lo = min(q, p), hi = max(q, p);
    float t2 = min(hi.x, min(hi.y, hi.z)), t3 = max(0.0, max(lo.x, max(lo.y, lo.z)));
    if (t2 > t3 && t3 < car.x) car = vec2(t3, t2);
  }
  // the walk: each step a third longer than the one before
  float t0 = 0.0, t1 = (0.06 + 0.006 * d) * (0.7 + 0.6 * n1), hit = -1.0, gone = 0.0;
  float low = 0.03 + 0.003 * d;
  vec2 at = vUv, back = vec2(-1.0);      // (back: where it first went behind something: what is shown if it meets nothing at all)
  for (int i = 0; i < ${STEPS}; i++) {
    vec3 p = c + r * t1;
    if (p.z > -0.3) { gone = 1.0; break; }
    vec4 s = uProj * vec4(p, 1.0);
    vec2 uv = s.xy / s.w * 0.5 + 0.5;
    if (uv.y > 1.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0) { gone = 1.0; break; }
    float dz = -p.z - farAt(uv);
    if (dz > 0.0 && over(uv, c) > low) {
      // (behind what is seen there: where between this step and the last did it go in? Twice as fine four times over)
      float a = t0, b = t1;
      vec2 u2 = uv;
      float dm = dz;
      for (int k = 0; k < 5; k++) {
        float m = 0.5 * (a + b);
        vec3 q = c + r * m;
        vec4 e = uProj * vec4(q, 1.0);
        vec2 um = e.xy / e.w * 0.5 + 0.5;
        float dk = -q.z - farAt(um);
        if (dk > 0.0 && over(um, c) > low) { b = m; u2 = um; dm = dk; } else a = m;
      }
      // (behind a car or a post and not in it: go on)
      if (dm < 0.12 + 0.02 * -p.z + 0.3 * (b - a) + low / rw.y) { hit = b; at = u2; break; }
      if (back.x < 0.0) back = u2;
    }
    at = uv;
    t0 = t1; t1 = t1 * 1.36 + 0.04;
    if (t0 < car.y && t1 > car.x) t1 = min(t1, max(t0, car.x) + 0.24);
  }
  if (hit < 0.0 && gone < 0.5 && back.x >= 0.0) at = back;
  vec3 roundC = vec3(0.0);
  float seen = 0.0;
  if (hit > 0.0 || gone < 0.5) seen = smoothstep(0.0, 0.05, at.x) * smoothstep(0.0, 0.05, 1.0 - at.x) * smoothstep(0.0, 0.10, 1.0 - at.y);
  if (seen < 0.999) {
    roundC = textureLod(tRound, rw, 1.0).rgb;
    if (uFade < 0.999) roundC = mix(textureLod(tRoundWas, rw, 1.0).rgb, roundC, uFade);
    roundC *= uGain;
  }
  vec3 col = roundC;
  if (seen > 0.001) {
    vec3 l = light(textureLod(tNow, at, 0.0).rgb);
    // (the frame has the cars' light only once it is built up, after this: what they light stands in the road as they light it)
    if (uWorld > 0.0) { vec3 e = textureLod(tWorld, at, 0.0).rgb, t = l + e * (l / (1.0 + 9.0 * l) + 0.006); l = t / (1.0 + t * 0.5 * e.r / (1.0 + e.r)); }
    col = mix(roundC, l, seen);
  }
  float hd = hit > 0.0 ? hit : 400.0;
  outColor = vec4(put(col), max(0.09, hd / (hd + d)));
}
`;
// along the screen's height: `uStep` 1/7 of the smear first, then all of it. The last one works out what is to be laid over the frame.
const SMEAR = (last) => HEAD + /* glsl */ `
uniform sampler2D tMap;
uniform vec2 uHalf;
uniform float uLong;                  // the smear's half length for what is far behind, in this picture's pixels
${last ? `uniform sampler2D tClear, tNow;
uniform highp sampler2D tDepth;
uniform mat4 uInv, uEye;
uniform float uK;
uniform vec3 uPat;
uniform vec2 uNear;` : ''}
void main() {
  vec4 m = textureLod(tMap, vUv, 0.0);
  ${last ? /* glsl */ `float wet = 1.0 - textureLod(tNow, vUv, 0.0).a, z = textureLod(tDepth, vUv, 0.0).r, near = 1.0;
  vec4 e = uInv * vec4(vUv * 2.0 - 1.0, z * 2.0 - 1.0, 1.0);
  // (how near what is there stands, for the lens blur: \`near\` of draw below)
  if (uNear.x > 0.0) near = min(1.0, uNear.x / (length(e.xyz / e.w) + uNear.x) + uNear.y);
  if (z >= 1.0) near = max(near, 0.85);      // (the sky, in focus but for a breath: Martin, 30 Dec 2026, "make all it (so basically hole sky) sharper")
  if (wet < 0.004 || m.a <= 0.0) { outColor = vec4(0.0, 0.0, 0.0, near); return; }` : 'if (m.a <= 0.0) { outColor = vec4(0.0); return; }'}
  float R = uLong * m.a * ${last ? '1.0' : '0.143'};
  vec3 s = lit(m.rgb) * 1.0;
  float ws = 1.0, far = m.a;
  for (int i = 1; i <= 3; i++) {
    float o = float(i) / 3.0, g = exp(-1.6 * o * o);
    for (int k = -1; k <= 1; k += 2) {
      vec4 q = textureLod(tMap, vUv + vec2(0.0, float(k) * o * R / uHalf.y), 0.0);
      float w = q.a > 0.0 ? g : 0.0;
      s += lit(q.rgb) * w; far += q.a * w; ws += w;
    }
  }
  s /= ws; far /= ws;
  ${last ? /* glsl */ `
  // (standing water keeps the clear picture)
  float pool = smoothstep(0.72, 0.92, wet);
  // (four of its dots: by itself one was a wall in one frame and the night beside it in the next)
  vec3 calm = vec3(0.0);
  float cw = 0.0;
  for (int i = 0; i < 4; i++) { vec4 q = textureLod(tClear, vUv + (vec2(i & 1, i >> 1) * 2.0 - 1.0) * 1.2 / uHalf, 0.0); float o = q.a > 0.0 ? 1.0 : 0.0; calm += lit(q.rgb) * o; cw += o; }
  vec3 col = cw > 0.0 ? mix(s, calm / cw, pool) : s;
  vec3 v = mat3(uEye) * normalize(e.xyz / e.w);
  // as water gives light back: hardly any seen from above, nearly all seen flat
  float f = 1.0 - clamp(-v.y, 0.0, 1.0);
  f = 0.05 + 0.95 * f * f * f * f;
  col *= f * uK;
  col = col / (1.0 + 0.22 * col);
  // (what is there in light, the mirror's added, and how much brighter that is on the screen)
  vec3 was = textureLod(tNow, vUv, 0.0).rgb;
  vec3 add = pow(min(pow(was, vec3(2.2)) + col, 1.0), vec3(1.0 / 2.2)) - was;
  add += (${pattern('uPat')} - 0.5) / 255.0;
  outColor = vec4(max(add, 0.0), near);` : 'outColor = vec4(put(s), far);'}
}
`;
const LAY = /* glsl */ `precision highp float; uniform sampler2D tMap; in vec2 vUv; out vec4 outColor; void main() { outColor = textureLod(tMap, vUv, 0.0); }`;

// env: DAMP.env, prev, fade: the picture round the car and the one before it (ENV_FADE of src/reflect.js), gain: DAMP.gain, noise: the
// ground's noise sheet ({ value })
const NONE = [];
export function createWetMirror({ env, prev, fade, gain, noise }) {
  const v2 = () => ({ value: new THREE.Vector2() }), m4 = () => ({ value: new THREE.Matrix4() }), t = () => ({ value: null });
  const U = { tNow: t(), tDepth: t(), uSize: v2(), uHalf: v2(), uInv: m4(), uProj: m4(), uEye: m4(), uTurn: { value: 0 }, uPat: { value: still() } };
  const mat = (fragmentShader, uniforms, more = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, fog: false, ...more });
  const long = { value: 40 };
  const each = (f) => Array.from({ length: CARS }, f), carIn = each(() => new THREE.Matrix4()), carLo = each(() => new THREE.Vector3()), carHi = each(() => new THREE.Vector3());
  const walk = mat(WALK, { ...U, tNoise: noise, tRound: env, tRoundWas: prev, uFade: fade, uGain: gain, tWorld: t(), uWorld: { value: 0 }, uTime: { value: 0 }, uCars: { value: 0 }, uCarIn: { value: carIn }, uCarLo: { value: carLo }, uCarHi: { value: carHi } });
  const first = mat(SMEAR(false), { tMap: t(), uHalf: U.uHalf, uLong: long });
  const second = mat(SMEAR(true), { ...U, tMap: t(), tClear: t(), uLong: long, uK: { value: 1 }, uNear: v2() });
  // (laid over the frame by how wet it says it is: what it has, and this by one less its alpha; the alpha stays)
  const lay = mat(LAY, { tMap: t() }, { transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneMinusDstAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  const pics = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  let no = 0;
  const api = {
    on: true,                          // this page and rung have it (applyFx)
    rain: 0,                           // how wet it is: none, and nothing is drawn
    strength: 1, streak: 1,            // the look's `wetk` WET MIRROR and `wets` WET STREAKS
    get active() { return api.on && api.rain > 0 && api.strength > 0; },
    pics,
    // blur: the lens blur's distances wanted ({ y, road }, src/look.js; null: the slider at 0). The frame's alpha says how wet the
    // ground is, so the blur, which reads distances there, used to take the wet mirror and the darker road away as soon as its slider left 0 (Martin,
    // 27 Dec 2026: "lens blu 0.00 and 0.05 have two ttoally different tarmac mirroring colors"). Now the distances are put into the alpha
    // as the mirror is laid, which is the last that asks it for the wet: what stands at a depth z gets y / (z + y), and the wet
    // ground a little more (ROAD KEPT SHARPER). The same drawings: only how that last one's alpha is blended.
    draw(frame, camera, pass, w, h, now, blur = null, cars = NONE, world = null) {
      const a = Math.max(2, w >> 1), b = Math.max(2, h >> 1);
      if (pics[0].width !== a || pics[0].height !== b) for (const p of pics) sizeTo(p, a, b);
      no = (no + 1) % 64;
      U.tNow.value = frame.texture; U.tDepth.value = frame.depthTexture;
      U.uSize.value.set(w, h); U.uHalf.value.set(a, b);
      U.uProj.value.copy(camera.projectionMatrix); U.uInv.value.copy(camera.projectionMatrixInverse); U.uEye.value.copy(camera.matrixWorld);
      U.uTurn.value = (no * 0.618034) % 1; turned(U.uPat.value, no);
      walk.uniforms.uTime.value = (now / 1000) % 1000; walk.uniforms.tWorld.value = world; walk.uniforms.uWorld.value = world ? 1 : 0;
      // (`cars`: temporal's movers, five things a car, ours first)
      const n = Math.min(CARS, cars.length / 5);
      for (let i = 0; i < n; i++) { carIn[i].copy(cars[i * 5].matrixWorld).invert().multiply(camera.matrixWorld); carLo[i].copy(cars[i * 5 + 1]); carHi[i].copy(cars[i * 5 + 2]); }
      walk.uniforms.uCars.value = n;
      // (as far as the stones lean: some 5 degrees to each side, in this picture's pixels)
      long.value = 0.5 * b * camera.projectionMatrix.elements[5] * 0.17 * api.streak;
      second.uniforms.uK.value = api.strength; second.uniforms.uNear.value.set(blur ? blur.y : 0, blur ? blur.road : 0);
      pass(walk, pics[0]);
      first.uniforms.tMap.value = pics[0].texture; pass(first, pics[1]);
      second.uniforms.tMap.value = pics[1].texture; second.uniforms.tClear.value = pics[0].texture; pass(second, pics[2]);
      lay.uniforms.tMap.value = pics[2].texture;
      lay.blendSrcAlpha = blur ? THREE.OneFactor : THREE.ZeroFactor; lay.blendDstAlpha = blur ? THREE.ConstantAlphaFactor : THREE.OneFactor;
      lay.blendEquationAlpha = blur ? THREE.SubtractEquation : THREE.AddEquation; lay.blendAlpha = blur ? blur.road : 0;
      pass(lay, frame, true);
    },
  };
  return api;
}
