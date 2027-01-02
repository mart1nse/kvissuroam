// Corner shade and sun shafts in one small pass (Martin, 22 Dec 2026, of the review of Strada Passo Sera: "Do 1 2 5 6 7 8
// ... under fin=1"; the fifth of its ideas). Half the frame each way, out of what the frame leaves behind anyway: its
// depths (kept for src/temporal.js) and the sun's shadow picture.
//
// - Corner shade (red): where a wall meets the pavement, under eaves, sills and parked cars, inside a hedge, less of
//   the sky reaches a surface (a car that drives shades only itself: see `uGoers`). For each pixel six points round it (five on a phone), within `REACH` metres, are asked whether they stand over
//   its surface (Alchemy's way, McGuire and others 2011). The frame's own depths say it; nothing is baked.
// - Sun shafts (green; computers with the sun's shadow): the way from the eye to each pixel is walked in a few steps
//   through the shadow picture. How much of it is lit, and only where shade lies along it too, so an open road's haze
//   stays as it is and a wood's gaps stand as light in the air. The finish adds it towards the sun (src/look.js).
// - Few points a frame, other ones each time, laid into a picture kept from the frames before (the same moving back as
//   the picture's own, and thrown away where another surface stood): some sixty points a pixel after ten frames for the
//   price of six. Blue and alpha keep how far the surface stood.
// The shade goes into the picture as src/temporal.js lays the frame in (four of these pixels, those at the surface's
// own distance), so the glow and the grade see a shaded picture. One program, made ready with the finish's. Two pictures of a quarter of
// the frame's pixels.
// Where no shade is drawn (the lower graphics levels) the pass still marks the cars that drive (`uMark`), a depth and no points round it, for the
// road that comes out from behind them (`carThere`): left out there, each frame left a thin line of the car's outline on the road, a "ghost car" beside
// and behind the wheels (Martin, 31 Dec 2026). `?corner=0` without all of it; the look's `corner` CORNER SHADE and `airsun` LIGHT BETWEEN TREES.
//
// And deeper under the northern lights (Helsinki and Hämeenlinna; Martin, 26 Dec 2026: "play more with the light and shade too? like more shady on
// edges where road meets wall etc?", then of a trial "reduce the dirtyness effect by a bit. also reduce the bottom ogf the houses going that dark";
// `deep`, `?deep=0` without). Out of the same points, every other of which looks `WIDE` metres round:
// - a broad soft shade where a street's floor meets its houses, a barrier or a flight of steps (the look's `deep` WIDE SHADE), half as much on a wall
//   as on the ground before it, so a house's foot is not black;
// - no halo round what stands out of a wall by a few centimetres (a casing, a sill, a joint): that was what read as dirt;
// - edges that stand out, a kerb's, a step's, a barrier's top, a house's corner, worn lighter (`edges` WORN EDGES): one more point close by, asked
//   whether the surface falls away there. It is said in the same channel, over 1.
import { sizeTo } from './sized.js';
import { shadowRead } from './shadowread.js';
import * as THREE from 'three';
import { pattern, turned, still } from './pattern.js';

const REACH = 1.1;                // m round a point that shade it
const WIDE = 4.2;                 // and of every other point where the shade is deep
export const SHADE_1 = 0.75;      // (what red says where a surface has no shade and no worn edge, of a deep picture)
const GOERS = 8;                  // cars that drive, at most (the player's first, then the nearest)
const SPAN = 70;                  // m the shafts are walked at most: the shadow's box round the car
// how far a surface is, in two bytes: finer near the eye. The last bit: whether it was a driving car's
const FAR_GLSL = /* glsl */ `
vec2 farPut(float d, float car) { float x = clamp(log2(1.0 + d) / 12.0, 0.0, 1.0) * 255.0, a = floor(x); return vec2(a, floor((x - a) * 127.0) * 2.0 + car) / 255.0; }
float farGet(vec2 q) { q = floor(q * 255.0 + 0.5); return exp2((q.x + floor(q.y * 0.5) / 127.0) / 255.0 * 12.0) - 1.0; }
float carGet(vec2 q) { return mod(floor(q.y * 255.0 + 0.5), 2.0); }
`;

// What the picture's own laying in reads of it (src/temporal.js): of the four pixels round this point those that stand
// at its distance (dist), so a car's shade stays off the road behind it
export const CORNER_READ = /* glsl */ `
uniform sampler2D tCorner;
uniform float uCorner;
${FAR_GLSL}
float cornerAt(vec2 uv, float dist) {
  vec2 s = vec2(textureSize(tCorner, 0)), t = uv * s - 0.5, f = fract(t);
  ivec2 b = ivec2(floor(t)), e = ivec2(s) - 1;
  float sum = 0.0, ws = 0.0;
  for (int k = 0; k < 4; k++) {
    ivec2 o = ivec2(k & 1, k >> 1);
    vec4 q = texelFetch(tCorner, clamp(b + o, ivec2(0), e), 0);
    float w = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y) + 0.02;
    w *= exp(-24.0 * abs(farGet(q.ba) - dist) / (dist + 0.5)) + 0.0001;
    sum += q.r * w; ws += w;
  }
  #ifdef DEEP
  return sum / ws / ${SHADE_1};
  #else
  return sum / ws;
  #endif
}
// Whether a driving car stood before this place of the screen in the frame before (the picture of that frame, its four
// pixels round the place): what is kept there is the car's then, not the road's that has come out from behind it
uniform sampler2D tCarWas;
uniform vec4 uCarWasIn;         // (the part of the screen the cars were in then: nothing is read outside it)
bool carThere(vec2 uv, vec2 now) {
  if (any(lessThan(uv, uCarWasIn.xy)) || any(greaterThan(uv, uCarWasIn.zw))) return false;
  vec2 s = vec2(textureSize(tCarWas, 0));
  ivec2 b = ivec2(floor(uv * s - 0.5)), e = ivec2(s) - 1;
  float n = 0.0;
  for (int k = 0; k < 4; k++) n += carGet(texelFetch(tCarWas, clamp(b + ivec2(k & 1, k >> 1), ivec2(0), e), 0).ba);
  return n > 0.5 && carGet(texelFetch(tCorner, clamp(ivec2(now * s), ivec2(0), e), 0).ba) < 0.5;      // (and none stands there now)
}
`;

const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
const FRAG = (was) => /* glsl */ `
precision highp float;
precision highp int;
precision highp sampler2DShadow;
uniform highp sampler2D tDepth;
uniform sampler2D tOld;
uniform sampler2DShadow tSun;
uniform vec2 uSize, uJit;
uniform float uKeep, uTurn, uPxM;       // uPxM: the frame's pixels a metre at one metre off
uniform vec4 uSunOn;                    // x: 1 while the shadow picture is read, y: a metre in its units, z: its depths' lean
uniform mat4 uSunMat, uInv;             // the camera's space to the shadow picture; the screen to the camera's space
uniform int uGoers;                     // the cars that drive: how many, the camera's space to each one's own,
uniform mat4 uGoIn[${GOERS}];
uniform vec4 uGoBox[${GOERS}], uGoAt[${GOERS}];      // its half width, height and half length and how far its corners are from its middle, and that middle as the camera sees it (w, on stairs: how far out its tyres reach)
uniform vec3 uPat;                      // (src/pattern.js)
uniform float uMark;                    // 1: no shade, only where a driving car stands
uniform vec2 uDeep;                     // how strong the wide shade is, and how light a worn edge
in vec2 vUv;
out vec4 outColor;
#ifdef DEEP
#define CLEAR ${SHADE_1}
#else
#define CLEAR 1.0
#endif
${was}
${FAR_GLSL}
bool inCar(int i, vec3 p, float low) {
  vec3 q = (uGoIn[i] * vec4(p, 1.0)).xyz;
  if (besideCar(q, uGoAt[i].w, uGoBox[i].z)) return false;      // (a step beside the car is no part of it: src/temporal.js)
  return abs(q.x) < uGoBox[i].x && abs(q.z) < uGoBox[i].z && q.y > low && q.y < uGoBox[i].y;
}
bool onGoer(int a, int b, vec3 p) { return (a >= 0 && inCar(a, p, -0.4)) || (b >= 0 && inCar(b, p, -0.4)); }
void main() {
  ivec2 at = ivec2(gl_FragCoord.xy) * 2 + ivec2(int(uTurn * 64.0) & 1, (int(uTurn * 64.0) >> 1) & 1);
  at = min(at, ivec2(uSize) - 1);
  float z = texelFetch(tDepth, at, 0).r;
  vec3 c = spot(at);
  if (uMark > 0.5) { wasAt(c, z, at); outColor = vec4(CLEAR, 0.0, farPut(z >= 0.99999 ? 4000.0 : -c.z, onCar)); return; }
  float d = -c.z, n1 = ${pattern('uPat')};
  float shade = 1.0, air = 0.0, car = 0.0;
  bool under = false;
  if (d < 90.0 && d > 1.2 && z < 0.99999) {
    vec3 n = faceAt(at, c);
    float R = ${REACH.toFixed(2)} + 0.035 * d, px = min(uPxM * R / d, 0.22 * uSize.y), sum = 0.0, lean = 0.02 + 0.002 * d;
    // (a car that drives shades nothing but itself here: what is kept lies on the road and would go on behind the car as a
    // trail of dots, and the car has its own soft shade under it, src/cars/carshade.js. The two nearest whose box is in reach)
    int ga = -1, gb = -1;
    for (int i = 0; i < ${GOERS}; i++) {
      if (i >= uGoers) break;
      if (distance(c, uGoAt[i].xyz) > uGoBox[i].w + R) continue;
      // (a tyre's foot is the car's too: what stands on the road there and does not lie as it does. The road under the car,
      // and the edges where that cannot be told, keep the shade they had)
      if (inCar(i, c, 0.3) || (inCar(i, c, -0.15) && dot(n, uGround.xyz) < 0.7)) car = 1.0;
      else if (inCar(i, c, -0.15)) under = true;
      if (!inCar(i, c, 0.12)) { if (ga < 0) ga = i; else { gb = i; break; } }
    }
    // (stairs are in shade all over, by their own steps: a look that lands on a car there is taken the other way instead, or the steps beside it are paler than the rest)
    bool stairs = (ga >= 0 && uGoAt[ga].w > 0.0) || (gb >= 0 && uGoAt[gb].w > 0.0);
    #ifdef DEEP
    // (n's share of the upright: a wall 0, the ground 1)
    float flat01 = abs(dot(n, uGround.xyz)), wide = 0.0, pxW = min(uPxM * ${WIDE.toFixed(1)} / d, 0.36 * uSize.y), trim = lean + 0.07 * (1.0 - flat01);
    if (px > 2.0) {
      for (int i = 0; i < POINTS; i++) {
        bool far = (i & 1) == 1;
        float a = (float(i >> 1) + fract(n1 * 7.31 + uTurn)) / float(far ? POINTS / 2 : (POINTS + 1) / 2), w = 6.2831853 * (n1 + float(i) * 0.618034);
        ivec2 o = ivec2(vec2(cos(w), sin(w)) * (1.5 + a * (far ? pxW : px)));
        vec3 v = spot(at + o);
        if (onGoer(ga, gb, v)) {
          if (!stairs) continue;
          v = spot(at - o);
          if (onGoer(ga, gb, v)) continue;
        }
        v -= c;
        float vv = dot(v, v), up = dot(v, n);
        if (far) wide += min(max(1.0 - vv / ${(WIDE * WIDE).toFixed(2)}, 0.0) * max(up - 0.1 - lean, 0.0) / (vv + 0.35) * ${WIDE.toFixed(1)}, 1.0) * (0.4 + a);
        else sum += min(max(1.0 - vv / (R * R), 0.0) * max(up - trim, 0.0) / (vv + 0.02) * R, 1.2) * (0.4 + a);
      }
      shade = clamp(1.0 - sum * 4.4 / float((POINTS + 1) / 2), 0.2, 1.0) * clamp(1.0 - uDeep.x * wide * mix(0.55, 1.0, flat01) / float(POINTS / 2), 0.42, 1.0);
      shade = mix(shade, 1.0, smoothstep(40.0, 90.0, d));
      // (an edge that stands out: within some 7 cm of the point the surface falls away. Only on what stands upright or lies level, so no leaf has one,
      // and only where such an edge is over a pixel of the frame)
      if (uDeep.y > 0.0 && d < 24.0 && car < 0.5 && (flat01 > 0.93 || flat01 < 0.12)) {
        float a = fract(n1 * 3.11 + uTurn * 5.0), w = 6.2831853 * fract(n1 * 5.17 + uTurn * 2.0);
        vec3 v = spot(at + ivec2(round(vec2(cos(w), sin(w)) * max(1.5, uPxM * (0.02 + 0.05 * a) / d)))) - c;
        float vv = dot(v, v);
        if (vv < 0.03 + 0.0002 * d * d && -dot(v, n) > 0.35 * sqrt(vv) + 0.0006 * d) shade += uDeep.y * (1.0 - smoothstep(10.0, 24.0, d));
      }
    }
    #else
    if (px > 2.0) {
      for (int i = 0; i < POINTS; i++) {
        float a = (float(i) + fract(n1 * 7.31 + uTurn)) / float(POINTS), w = 6.2831853 * (n1 + float(i) * 0.618034);
        ivec2 o = ivec2(vec2(cos(w), sin(w)) * (1.5 + a * px));
        vec3 v = spot(at + o);
        if (onGoer(ga, gb, v)) {
          if (!stairs) continue;
          v = spot(at - o);
          if (onGoer(ga, gb, v)) continue;
        }
        v -= c;
        float vv = dot(v, v), f = max(1.0 - vv / (R * R), 0.0);
        sum += min(f * max(dot(v, n) - lean, 0.0) / (vv + 0.02) * R, 1.2) * (0.4 + a);
      }
      shade = clamp(1.0 - sum * 3.0 / float(POINTS), 0.15, 1.0);
      shade = mix(shade, 1.0, smoothstep(40.0, 90.0, d));
    }
    #endif
  }
  #ifdef SHAFTS
  if (uSunOn.x > 0.5) {
    // (each read set off to the side across the sun's way by up to a metre, another way each: a crown's dapple of
    // leaves averages out, and what is left is the gap between two crowns)
    float len = length(c), T = min(len, ${SPAN.toFixed(1)}), lit = 0.0, seen = 0.0;
    vec4 p0 = uSunMat * vec4(0.0, 0.0, 0.0, 1.0), dp = uSunMat * vec4(c / len, 0.0);
    for (int i = 0; i < 8; i++) {
      float w = 6.2831853 * fract(n1 * 3.7 + float(i) * 0.618034);
      vec3 q = p0.xyz + dp.xyz * (T * (float(i) + n1) / 8.0);
      q.xy += vec2(cos(w), sin(w)) * uSunOn.y * sqrt(fract(n1 * 5.3 + float(i) * 0.37));
      if (q.x < 0.01 || q.y < 0.01 || q.x > 0.99 || q.y > 0.99 || q.z > 1.0) continue;
      seen += 1.0;
      lit += ${shadowRead('tSun', 'vec3(q.xy, q.z - uSunOn.z)')};
    }
    if (seen > 0.5) { lit /= seen; air = lit * smoothstep(0.02, 0.5, 1.0 - lit) * (seen / 8.0) * T / ${SPAN.toFixed(1)}; }
  }
  #endif
  if (under) shade = 1.0;
  shade *= CLEAR;
  // laid into what is kept, if the same surface stood there
  vec4 was = wasAt(c, z, at);
  car = max(car, onCar);
  shade = mix(shade, CLEAR, 0.5 * onCar);      // (the player's car has its corners' shade worked out already: src/cars/carao.js)
  vec2 uv = was.xy / was.w * 0.5 + 0.5;
  // (nothing kept: a start, a jump, another view. One frame's few looks laid in whole stood as slanted rows of dark dots over a car's panels for a second and more, until the
  // frames after had evened them out. So the shade comes by and by there too)
  float add = 0.2 - 0.15 * onCar, addAir = 1.0;
  vec2 old = vec2(CLEAR, 0.0);
  if (uKeep > 0.5 && was.w > 0.0 && all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)))) {
    // (of the four pixels round the place those of this surface: at its distance, and the road takes nothing a car left:
    // a tyre stands on the road, so its foot is as far as the road that comes out from behind it, and the foot's own
    // shade stayed on the road as two rows of dark squares)
    vec2 t = uv * vec2(textureSize(tOld, 0)) - 0.5, f = fract(t);
    ivec2 b = ivec2(floor(t)), e = textureSize(tOld, 0) - 1;
    float sum = 0.0, ws = 0.0, left = 0.0;
    old = vec2(0.0);
    for (int k = 0; k < 4; k++) {
      ivec2 o = ivec2(k & 1, k >> 1);
      vec4 h = texelFetch(tOld, clamp(b + o, ivec2(0), e), 0);
      float w = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y);
      old.g += h.g * w;
      left += w * carGet(h.ba);
      if (abs(carGet(h.ba) - car) < 0.5 && (z >= 0.99999 || abs(farGet(h.ba) - was.w) < 0.08 * was.w + 0.1)) { sum += h.r * w; ws += w; }
    }
    addAir = 0.08;
    if (ws > 0.1) { old.r = sum / ws; add = under ? 0.0 : 0.09 - 0.04 * onCar; }
    else if (car < 0.5 && left > 0.1) { old.r = CLEAR; add = 0.09; }      // (come out from behind a car: its shade comes by and by)
    else { old.r = CLEAR; add = 0.2; }      // (come into view behind anything else: one frame's few looks, shown whole, stood as black specks round every leaf and post)
  }
  vec2 k = mix(old, vec2(shade, sqrt(air)), vec2(add, addAir));
  k += (n1 - 0.5) / 255.0;
  outColor = vec4(k, farPut(z >= 0.99999 ? 4000.0 : d, car));
}
`;

// `was`: the lines that say where a point stood in the frame before (src/temporal.js, wasAt), and `shared` their uniforms
export function createCorner({ phone = false, deep = false, was, shared }) {
  const u = {
    ...shared, uMark: { value: 0 }, uDeep: { value: new THREE.Vector2(1, 0.3) }, uKeep: { value: 0 }, tOld: { value: null }, tSun: { value: null }, uTurn: { value: 0 }, uPat: { value: still() }, uPxM: { value: 1 }, uSunOn: { value: new THREE.Vector4() }, uSunMat: { value: new THREE.Matrix4() },
    uGoers: { value: 0 }, uGoIn: { value: Array.from({ length: GOERS }, () => new THREE.Matrix4()) }, uGoBox: { value: Array.from({ length: GOERS }, () => new THREE.Vector4()) }, uGoAt: { value: Array.from({ length: GOERS }, () => new THREE.Vector4()) },
  };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG(was), uniforms: u, defines: { POINTS: phone ? 5 : 6, ...(phone ? {} : { SHAFTS: '' }), ...(deep ? { DEEP: '' } : {}) }, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  const kept = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  let now = 0, no = 0, last = -9, goers = 0;
  const goer = new Array(GOERS).fill(null), wide = new Float32Array(GOERS);
  const api = {
    on: true, mat, follows: false,
    // (how strong the wide shade is and how light a worn edge; null: a page without them)
    deep: deep ? u.uDeep.value : null,
    get texture() { return kept[now].texture; }, get before() { return kept[1 - now].texture; }, get target() { return kept[now]; },
    // the sun's shadow for this frame (null: none, no shafts): its picture of depths, the world to it, a metre in its units, the lean of its depths
    sun(map, matrix, metre, lean, camera) {
      const read = !phone && !!map;
      u.uSunOn.value.set(read ? 1 : 0, metre, lean, 0);
      if (read) { u.tSun.value = map; u.uSunMat.value.multiplyMatrices(matrix, camera.matrixWorld); }
    },
    // the cars that drive, said anew each frame before it is drawn, nearest first: each one's place (a matrix read as the
    // frame is laid in), its half width, height and half length, and on stairs how far out its tyres reach
    clear() { goers = 0; },
    goes(m, hw, h, hl, stairs = 0) { if (goers < GOERS) { goer[goers] = m; wide[goers] = stairs; u.uGoBox.value[goers++].set(hw, h, hl, Math.hypot(hw, h / 2, hl)); } },
    // (frameNo, keep: the frame's number and whether what is kept may be used in it, src/temporal.js; a frame left out, and
    // it begins anew; mark: no shade, only where the cars are)
    draw(w, h, camera, pass, frameNo, keep, mark = false) {
      u.uMark.value = mark ? 1 : 0;
      const a = Math.max(2, w >> 1), b = Math.max(2, h >> 1);
      u.uKeep.value = keep && last === frameNo - 1 ? 1 : 0;
      api.follows = u.uKeep.value > 0;      // (`before` is the frame before's)
      last = frameNo;
      no = (no + 1) % 64;
      u.uTurn.value = (no * 0.618034) % 1; turned(u.uPat.value, no);
      u.uPxM.value = 0.5 * h * camera.projectionMatrix.elements[5];
      u.tOld.value = kept[now].texture;
      u.uGoers.value = goers;
      for (let i = 0; i < goers; i++) {
        const w = goer[i], at = u.uGoAt.value[i];
        u.uGoIn.value[i].copy(w).invert().multiply(camera.matrixWorld);
        const e = w.elements, h = u.uGoBox.value[i].y / 2;
        at.set(e[12] + e[4] * h, e[13] + e[5] * h, e[14] + e[6] * h, 1).applyMatrix4(camera.matrixWorldInverse);
        at.w = wide[i];
      }
      now = 1 - now;
      // (another size, a step of the sharpness: only the one that is written now takes it. The frame before's is read as it stands, by shares of the screen. Begun
      // anew at each step, nobody knew for that frame where the car had stood, and its whole outline stayed on the road, one for each step)
      sizeTo(kept[now], a, b);
      pass(mat, kept[now]);
    },
  };
  return api;
}
