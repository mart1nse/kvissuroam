// The street lamps' light through the trees (Martin, 26 Dec 2026, of ten ideas for Helsinki and Hämeenlinna under the northern lights: "Street
// lamp light through the trees", leaf shadows that move slowly over road and walls; "Start building, use blender"). A lamp's light was a soft
// round spot laid on the road, whatever stood in its way. Now the lamps nearest the eye light what is there: the road, the kerb, the wall
// behind, the leaves round the lamp itself, a car that goes by.
//
// - Nothing is drawn again and no surface's program knows of it: the frame's own depths say where each pixel stands and which way it faces,
//   and the light is worked out over them at half the frame each way, then laid on as the frame goes into the picture kept over several
//   (`lamplit` in src/temporal.js): what is there, as much brighter as the light makes it, so stone stays stone and paint paint.
// - Between a lamp and a pixel stand at most three trees, the nearest to that lamp: a round crown and a stem. How many metres of leaves the way goes
//   through says how much of it is stopped, and one small picture of Blender's lime sprays (tools/north/leafshade.py, 34 KB) says where: read twice, by the
//   way the light leaves the lamp, so it throws leaves on the road and the same leaves up the wall, and moved by the wind. The stem throws its
//   long shadow, and so do the cars that drive (three at most), which turns round them as they pass a lamp.
// - One small pass, its program made with the finish's (`look.warm`), and no drawing for laying it on; nothing at all while no lamp is near. A computer's rungs with the effects; a phone and
//   the lower rungs keep the round spots on the road (src/world/props.js), which draw back where this light has their place (POOLS_NEAR).
// - And what stands by the road throws its shadow too (Finland's two; Martin, the same day, of nine ways to "play more with the light and shade": "do
//   all 1-9"; `stand`, `?lampshade=0` without): of each lamp the four nearest posts, signs, bins and bollards (its own post first of all) as uprights,
//   and three boxes, the nearest stretches of a track's barrier (a solid of the world's that says `high`) and parked cars. Sharp at the foot, soft further
//   off. Looked for once as a lamp comes near and again every few seconds, one lamp in some frames: a post that is knocked over throws none.
// A city says yes by exporting `createLampLight` in its src/cities/<city>.js; the look's `leafy` LAMP LIGHT THROUGH TREES is how much of it. `?lamplight=0` without.
import { sizeTo } from './sized.js';
import * as THREE from 'three';
import { pattern, turned, still } from './pattern.js';
import { jobs } from './jobs.js';
import { LAMPS } from './world/lightrays.js';
import { LAMP_MAX } from './temporal.js';

const N = 12, TREES = 3, CARS = 3, POSTS = 4, BOXES = 3;
const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
const HEAD = /* glsl */ `
precision highp float;
precision highp int;
in vec2 vUv;
out vec4 outColor;
uniform highp sampler2D tDepth;
uniform mat4 uInv;                    // the screen to the camera's space
uniform vec2 uDot;                    // which of its four dots of the frame each looks at this time (0 or 1 each way)
`;
const LIGHT = HEAD + /* glsl */ `
uniform sampler2D tLeaf;
uniform mat3 uEye;                    // the camera's space to the map's ways; all places here are from the eye
uniform int uN, uCars;
uniform vec3 uPat;            // (src/pattern.js)
uniform float uReach, uPix;    // how far off a lamp still counts; a pixel's width a metre off
uniform vec4 uL[${N}], uM[${N}];              // each lamp: its place, how much of it; its strength, how far it lights, its own number, where its leaves are now
uniform vec4 uT[${N * TREES}], uS[${N * TREES}];  // its trees: the crown's middle and half width; half its height, the stem's half width, the stem's foot, leaves a metre
uniform mat4 uCar[${CARS}];
uniform vec3 uCarBox[${CARS}];
#ifdef STAND
uniform vec4 uP[${N * POSTS}];                // what stands upright by each lamp: its place, half its width (under 0: a sign, a plate over a thin post), its top
uniform vec4 uB[${N * BOXES}], uQ[${N * BOXES}];      // and boxes: the middle, half the length and width (the length under 0: a parked car); the way the length goes, foot, top
#endif
// (by the frame's own dots, never by shares of the screen, or a line lies across the picture's middle where its height is odd: src/cars/worldlamps.js)
vec3 spot(ivec2 q) {
  ivec2 size = textureSize(tDepth, 0);
  vec4 e = uInv * vec4((vec2(q) + 0.5) / vec2(size) * 2.0 - 1.0, texelFetch(tDepth, clamp(q, ivec2(0), size - 1), 0).r * 2.0 - 1.0, 1.0); return uEye * (e.xyz / e.w);
}
float leaf(vec2 uv, float lod) { float t = textureLod(tLeaf, uv, lod).r; return max(t * t, 0.004); }
// how many metres of a box the way from o along w goes through before d
float through(vec3 o, vec3 w, float d, vec3 lo, vec3 hi) {
  vec3 k = 1.0 / (w + vec3(1e-5)), a = (lo - o) * k, b = (hi - o) * k, s = min(a, b), l = max(a, b);
  return max(0.0, min(min(l.x, min(l.y, l.z)), d) - max(max(s.x, max(s.y, s.z)), 0.0));
}
void main() {
  outColor = vec4(0.0);
  ivec2 at = min(ivec2(gl_FragCoord.xy) * 2 + ivec2(uDot), textureSize(tDepth, 0) - 1);
  if (texelFetch(tDepth, at, 0).r > 0.99999) return;
  vec3 p = spot(at);
  float far = length(p);
  if (far > uReach + 24.0) return;
  // which way it faces, by its neighbours: on each side the nearer one in depth, or an edge would read as a slope
  vec3 a = spot(at + ivec2(1, 0)) - p, b = p - spot(at - ivec2(1, 0)), c = spot(at + ivec2(0, 1)) - p, e = p - spot(at - ivec2(0, 1));
  vec3 n = cross(dot(a, a) < dot(b, b) ? a : b, dot(c, c) < dot(e, e) ? c : e);
  n /= length(n) + 1e-12;
  float sum = 0.0;
  for (int i = 0; i < ${N}; i++) {
    if (i >= uN) break;
    vec3 q = p - uL[i].xyz;
    float d2 = dot(q, q), R = uM[i].y;
    if (d2 > R * R) continue;
    float d = sqrt(d2) + 1e-4;
    vec3 w = q / d;
    // (a little round the corner too: leaves are let through, and a wall's plaster is not smooth)
    float k = clamp((dot(n, -w) + 0.14) / 1.14, 0.0, 1.0);
    if (k <= 0.0) continue;
    float edge = d2 / (R * R);
    // (a street lamp throws its light down, the most of it close round its foot; its own leaves over it have what is left)
    k *= mix(mix(0.20, 0.55, smoothstep(-0.15, 0.35, -w.y)), 1.0, smoothstep(0.42, 0.92, -w.y)) * (1.0 - edge) * (1.0 - edge) * uM[i].x / (d2 + 1.2) * uL[i].w;
    if (k < 0.004) continue;
    // the trees in its way
    float metres = 0.0, open = 1.0;
    for (int j = i * ${TREES}; j < i * ${TREES} + ${TREES}; j++) {
      vec4 T = uT[j], S = uS[j];
      if (T.w <= 0.0) break;
      vec3 s = 1.0 / vec3(T.w, S.x, T.w), o = (uL[i].xyz - T.xyz) * s, v = w * s;
      float A = dot(v, v), B = dot(o, v), D = B * B - A * (dot(o, o) - 1.0);
      if (D > 0.0) { D = sqrt(D); metres += max(0.0, min((D - B) / A, d) - max((-B - D) / A, 0.0)) * S.w; }
      vec2 to = T.xz - uL[i].xz;
      float l = dot(w.xz, w.xz), t = dot(to, w.xz) / max(l, 1e-4), y = uL[i].y + w.y * t;
      if (t > 0.25 && t < d - 0.3 && y > S.z - 0.2 && y < T.y) {
        float soft = 0.02 + 0.16 * (d - t) / d;
        open *= smoothstep(S.y - soft, S.y + soft, length(w.xz * t - to));
      }
    }
    if (metres > 0.05 && open > 0.01) {
      vec3 g = abs(w);
      vec2 uv = g.y > max(g.x, g.z) ? w.xz / g.y : g.x > g.z ? w.zy / g.x : w.xy / g.z;
      float lod = max(0.0, log2(290.0 * uPix * far / (d * max(0.12, k > 0.0 ? abs(dot(n, w)) : 1.0))) - 0.5), own = uM[i].z, m = min(metres, 5.0);
      vec2 sway = vec2(sin(uM[i].w + own), cos(uM[i].w * 0.73 + own * 1.7));
      open *= pow(leaf(uv * 0.56 + own * 0.37 + sway * 0.011, lod), min(0.85, m * 0.34)) * pow(leaf(uv.yx * 0.33 + own * 0.71 - sway.yx * 0.017, lod - 0.7), min(0.6, m * 0.16));
    }
    #ifdef STAND
    for (int j = i * ${POSTS}; j < i * ${POSTS} + ${POSTS}; j++) {
      vec4 T = uP[j];
      if (T.z == 0.0 || open <= 0.01) break;
      vec2 to = T.xy - uL[i].xz;
      float l = dot(w.xz, w.xz), t = dot(to, w.xz) / max(l, 1e-4), y = uL[i].y + w.y * t;
      if (t < 0.1 || t > d - 0.06 || y > T.w) continue;
      float wide = T.z < 0.0 ? (y > T.w - 0.72 ? -T.z : 0.035) : T.z, soft = 0.012 + 0.11 * (d - t) / d;
      open *= mix(1.0 - 0.9 * min(1.0, wide / soft), 1.0, smoothstep(wide - soft * 0.7, wide + soft, length(w.xz * t - to)));
    }
    for (int j = i * ${BOXES}; j < i * ${BOXES} + ${BOXES}; j++) {
      vec4 B = uB[j], Q = uQ[j];
      if (B.w <= 0.0 || open <= 0.01) break;
      float hx = abs(B.z), foot = Q.z, high = Q.w - Q.z;
      vec2 a = uL[i].xz - B.xy;
      vec3 o = vec3(dot(a, Q.xy), uL[i].y - foot, a.y * Q.x - a.x * Q.y), v = vec3(dot(w.xz, Q.xy), w.y, w.z * Q.x - w.x * Q.y), t = o + v * d;
      if (abs(t.x) < hx + 0.05 && abs(t.z) < B.w + 0.05 && t.y > 0.14) continue;      // (itself)
      float in0 = B.z < 0.0 ? through(o, v, d, vec3(-hx, 0.22, -B.w), vec3(hx, high * 0.62, B.w)) + through(o, v, d, vec3(-hx * 0.55, high * 0.6, -B.w * 0.8), vec3(hx * 0.3, high, B.w * 0.8)) : through(o, v, d, vec3(-hx, 0.0, -B.w), vec3(hx, high, B.w));
      open *= 1.0 - smoothstep(0.0, min(0.1 + 0.05 * d, 1.5 * B.w), in0);
    }
    #endif
    // the cars that drive
    for (int j = 0; j < uCars; j++) {
      vec3 h = uCarBox[j], o = (uCar[j] * vec4(uL[i].xyz, 1.0)).xyz, v = mat3(uCar[j]) * w, t = o + v * d;
      if (all(lessThan(abs(t.xz), h.xz + 0.06)) && t.y > 0.12) continue;      // (the car itself)
      float soft = 0.10 + 0.05 * d;
      open *= 1.0 - smoothstep(0.0, soft, through(o, v, d, vec3(-h.x, 0.22, -h.z), vec3(h.x, h.y * 0.62, h.z)) + through(o, v, d, vec3(-h.x * 0.8, h.y * 0.6, -h.z * 0.55), vec3(h.x * 0.8, h.y, h.z * 0.3)));
    }
    sum += k * open;
  }
  if (sum <= 0.0) return;
  sum *= 1.0 - smoothstep(uReach * 0.7, uReach + 20.0, far);
  float l = sqrt(sum / (1.0 + sum / ${LAMP_MAX.toFixed(1)}) / ${LAMP_MAX.toFixed(1)});
  outColor = vec4(l + (${pattern('uPat')} - 0.5) / 255.0);
}
`;
let leafTex = null, leafIn = false;
function leafPicture(url) {
  if (leafTex) return leafTex;
  leafTex = new THREE.Texture();
  leafTex.name = 'leaves before a lamp'; leafTex.format = THREE.RedFormat; leafTex.colorSpace = THREE.NoColorSpace; leafTex.flipY = false; leafTex.unpackAlignment = 1;
  leafTex.wrapS = leafTex.wrapT = THREE.RepeatWrapping; leafTex.minFilter = THREE.LinearMipmapLinearFilter; leafTex.magFilter = THREE.LinearFilter;
  // (sent in the work queue, not in the drawing that first reads it; no lamp lights anything before that)
  fetch(url).then((r) => r.blob()).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none' })).then((im) => { leafTex.image = im; leafTex.needsUpdate = true; jobs.add(function* () { jobs.sendNow(leafTex); leafIn = true; }, "the lamps' leaves"); }).catch((err) => console.warn('lamp light:', err));
  return leafTex;
}

// (a crown by its tree's kind, src/trees/kinds.js: where its middle stands and half its height, in the tree's; leaves a metre against a lime's)
const CROWN = { 4: [0.46, 0.46, 1.3, 0.62], 16: [0.46, 0.46, 1.4, 0.62], 5: [0.74, 0.24, 0.8, 0.9], 15: [0.66, 0.32, 0.9, 0.9], 11: [0.62, 0.37, 0.6, 0.95], 12: [0.62, 0.37, 0.5, 0.95], 13: [0.62, 0.37, 0.6, 0.95], 14: [0.62, 0.37, 0.6, 0.95], 1: [0.60, 0.39, 0.7, 0.9] }, LEAFY = [0.60, 0.39, 1, 0.95];

export function createLampLight(renderer, { dir = '/data/', stand = false } = {}) {
  const v4 = (n) => Array.from({ length: n }, () => new THREE.Vector4());
  const shared = { tDepth: { value: null }, uInv: { value: new THREE.Matrix4() }, uDot: { value: new THREE.Vector2() } };
  const mat = (fragmentShader, uniforms, more = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader, uniforms: { ...shared, ...uniforms }, depthTest: false, depthWrite: false, toneMapped: false, fog: false, ...more });
  const light = mat(LIGHT, {
    tLeaf: { value: leafPicture(dir + 'north/leafshade.webp') }, uEye: { value: new THREE.Matrix3() }, uN: { value: 0 }, uCars: { value: 0 }, uReach: { value: 70 }, uPat: { value: still() }, uPix: { value: 0.001 },
    uL: { value: v4(N) }, uM: { value: v4(N) }, uT: { value: v4(N * TREES) }, uS: { value: v4(N * TREES) },
    uCar: { value: Array.from({ length: CARS }, () => new THREE.Matrix4()) }, uCarBox: { value: Array.from({ length: CARS }, () => new THREE.Vector3(1, 1.4, 2.2)) },
    ...(stand ? { uP: { value: v4(N * POSTS) }, uB: { value: v4(N * BOXES) }, uQ: { value: v4(N * BOXES) } } : {}),
  }, stand ? { defines: { STAND: '' } } : {});
  light.name = "lamps' light through the trees";
  const pic = new THREE.WebGLRenderTarget(4, 4, { format: THREE.RedFormat, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const U = light.uniforms, colour = new THREE.Vector4(4.6, 2.6, 1.05, 0.006), at = new THREE.Vector4();

  // ---- the lamps picked: where each hangs and what stands round it (the map's metres)
  const REACH = 70, X = new Float64Array(N), Y = new Float64Array(N), Z = new Float64Array(N), high = new Float64Array(N), used = new Uint8Array(N), known = new Uint8Array(N), shown = new Float32Array(N), kept = new Uint8Array(N);
  const tree = new Float64Array(N * TREES * 8), nx = new Float64Array(N), ny = new Float64Array(N), nz = new Float64Array(N), nd = new Float64Array(N);
  let gx = 1e9, gz = 1e9, wait = 0, no = 0, wind = 0, live = 0, warming = 0;
  function pick(c, lists) {
    let n = 0, worst = REACH * REACH;
    for (const l of lists) for (let i = 0; i < l.length; i += 3) {
      const dx = l[i] - c.x, dz = l[i + 2] - c.z, d = dx * dx + dz * dz;
      if (d >= worst || l[i + 1] < -900) continue;
      let j = n < N ? n++ : N - 1;
      for (; j > 0 && nd[j - 1] > d; j--) { nd[j] = nd[j - 1]; nx[j] = nx[j - 1]; ny[j] = ny[j - 1]; nz[j] = nz[j - 1]; }
      nd[j] = d; nx[j] = l[i]; ny[j] = l[i + 1]; nz[j] = l[i + 2];
      if (n === N) worst = nd[N - 1];
    }
    kept.fill(0);
    for (let j = 0; j < n; j++) for (let i = 0; i < N; i++) if (used[i] && !kept[i] && X[i] === nx[j] && Z[i] === nz[j] && Y[i] === ny[j]) { kept[i] = 1; nd[j] = -1; break; }
    for (let i = 0; i < N; i++) if (!kept[i]) { used[i] = 0; if (shown[i] > 0.02) kept[i] = 2; }      // (one that goes is let go out first)
    for (let j = 0, i = 0; j < n; j++) {
      if (nd[j] < 0) continue;
      while (i < N && kept[i]) i++;
      if (i >= N) break;
      kept[i] = 1; used[i] = 1; known[i] = 0; X[i] = nx[j]; Y[i] = ny[j]; Z[i] = nz[j]; shown[i] = 0;
    }
  }
  // the three trees that stand most in lamp i's way: the ones whose crowns' edges are nearest to it
  const best = new Float64Array(TREES), who = new Int32Array(TREES), whose = new Array(TREES).fill(null);
  function look(i, world) {
    const x = X[i], z = Z[i];
    best.fill(9); whose.fill(null);
    for (const s of world.sectors.values()) {
      if (!s.trees || !s.treeKind || x < s.x0 - 14 || x > s.x1 + 14 || z < s.z0 - 14 || z > s.z1 + 14) continue;
      nearest(s, x, z);
    }
    high[i] = Math.min(12, Math.max(2.4, Y[i] - world.heightAt(x, z)));
    for (let k = 0; k < TREES; k++) {
      const o = (i * TREES + k) * 8, s = whose[k];
      if (!s) { tree[o + 3] = 0; continue; }
      const r = s.trees, q = who[k] * 6, H = r[q + 3], c = CROWN[s.treeKind[who[k]]] || LEAFY;
      tree[o] = r[q]; tree[o + 1] = r[q + 1] + H * c[0]; tree[o + 2] = r[q + 2]; tree[o + 3] = Math.max(0.6, r[q + 4] * 0.5 * c[3]);
      tree[o + 4] = H * c[1]; tree[o + 5] = Math.min(0.34, 0.05 + H * 0.0125); tree[o + 6] = r[q + 1]; tree[o + 7] = c[2];
    }
    round(i);
    known[i] = 1;
  }
  // what else stands by lamp i. things: { posts(x, z, r, fn(x, y, z, half, high)), boxes(x, z, r, fn(x, z, hx, hz, yaw, foot, high)) } (src/main.js)
  const post = stand ? new Float64Array(N * POSTS * 4) : null, boxed = stand ? new Float64Array(N * BOXES * 8) : null, pd = new Float64Array(POSTS), bd = new Float64Array(BOXES);
  let things = null, li = 0, lx = 0, lz = 0, turn = 0, soon = 0;
  const onPost = (x, y, z, half, high) => {
    const d = (x - lx) * (x - lx) + (z - lz) * (z - lz);
    if (d >= pd[POSTS - 1] || d < 0.04) return;      // (a lamp right over its own post: the post is its shadow)
    let j = POSTS - 1;
    const o = li * POSTS * 4;
    for (; j > 0 && pd[j - 1] > d; j--) { pd[j] = pd[j - 1]; for (let k = 0; k < 4; k++) post[o + j * 4 + k] = post[o + j * 4 - 4 + k]; }
    pd[j] = d; const q = o + j * 4; post[q] = x; post[q + 1] = z; post[q + 2] = half; post[q + 3] = y + high;
  };
  const onBox = (x, z, hx, hz, yaw, foot, high) => {
    const c = Math.cos(yaw), s = -Math.sin(yaw), dx = lx - x, dz = lz - z, a = Math.max(0, Math.abs(dx * c + dz * s) - Math.abs(hx)), b = Math.max(0, Math.abs(dz * c - dx * s) - hz), d = a * a + b * b;
    if (d >= bd[BOXES - 1]) return;
    let j = BOXES - 1;
    const o = li * BOXES * 8;
    for (; j > 0 && bd[j - 1] > d; j--) { bd[j] = bd[j - 1]; for (let k = 0; k < 8; k++) boxed[o + j * 8 + k] = boxed[o + j * 8 - 8 + k]; }
    bd[j] = d; const q = o + j * 8; boxed[q] = x; boxed[q + 1] = z; boxed[q + 2] = hx; boxed[q + 3] = hz; boxed[q + 4] = c; boxed[q + 5] = s; boxed[q + 6] = foot; boxed[q + 7] = foot + high;
  };
  function round(i) {
    if (!stand || !things) return;
    li = i; lx = X[i]; lz = Z[i];
    pd.fill(12 * 12); bd.fill(15 * 15);
    for (let k = 0; k < POSTS; k++) post[(i * POSTS + k) * 4 + 2] = 0;
    for (let k = 0; k < BOXES; k++) boxed[(i * BOXES + k) * 8 + 3] = 0;
    things.posts(lx, lz, 12, onPost); things.boxes(lx, lz, 15, onBox);
  }
  function nearest(s, x, z) {
    const r = s.trees, n = (r.length / 6) | 0;
    for (let t = 0, q = 0; t < n; t++, q += 6) {
      const dx = r[q] - x, dz = r[q + 2] - z;
      if (dx > 15 || dx < -15 || dz > 15 || dz < -15) continue;
      const d = Math.sqrt(dx * dx + dz * dz) - r[q + 4] * 0.5;
      if (d >= best[TREES - 1]) continue;
      let j = TREES - 1;
      for (; j > 0 && best[j - 1] > d; j--) { best[j] = best[j - 1]; who[j] = who[j - 1]; whose[j] = whose[j - 1]; }
      best[j] = d; who[j] = t; whose[j] = s;
    }
  }
  const api = {
    on: true, strength: 1, uniforms: U, pic, colour,      // (on: this page and rung have it, applyFx; strength: the look's `leafy`)
    get active() { return warming > 0 || (leafIn && api.on && api.strength > 0 && live > 0); },
    set warm(v) { warming = v ? 1 : 0; },
    // (what stands by the road, for the shadows it throws: main.js hands it over once the world is there)
    stands: stand, set stand(v) { things = v; known.fill(0); },
    near: { N, X, Y, Z },      // (the lamps near the eye, for what stands in their light without being lit by it: src/world/steam.js)
    info: () => ({ lamps: live, used: used.reduce((a, b) => a + b, 0), at: [...X].map((x, i) => [Math.round(x), Math.round(Z[i]), +high[i].toFixed(1), +shown[i].toFixed(2), tree[i * 24 + 3] > 0]) }),
    // c: the eye; lists: () => the lamps' places near it (src/world/props.js `heads`); gust: how hard the wind blows there (1 a breath)
    update(c, world, lists, dt, gust = 1) {
      if (!api.on || !(api.strength > 0) || !world) { live = 0; return; }
      wait -= dt; wind += Math.min(dt, 0.1) * (0.55 + 0.75 * gust);
      if (wait <= 0 || (c.x - gx) * (c.x - gx) + (c.z - gz) * (c.z - gz) > 64) { wait = 0.7; gx = c.x; gz = c.z; pick(c, lists()); }
      for (let i = 0, left = 2; i < N && left > 0; i++) if (used[i] && !known[i]) { look(i, world); left--; }
      if (stand && (soon -= dt) < 0) { soon = 0.25; turn = (turn + 1) % N; if (used[turn] && known[turn]) round(turn); }
      const ease = Math.min(1, dt * 3);
      live = 0;
      for (let i = 0; i < N; i++) {
        shown[i] += ((used[i] && known[i] ? 1 : 0) - shown[i]) * ease;
        if (shown[i] < 0.01) { if (!used[i]) shown[i] = 0; continue; }
        const dx = X[i] - c.x, dz = Z[i] - c.z, near = Math.min(1, Math.max(0, (REACH - Math.sqrt(dx * dx + dz * dz)) / 16)), k = shown[i] * near;
        if (k <= 0.004) continue;
        const h = high[i], j = live++;
        U.uL.value[j].set(X[i] - c.x, Y[i] - 0.12 - c.y, Z[i] - c.z, k * api.strength * LAMPS.value);
        U.uM.value[j].set(4.4 * h * h, Math.min(24, 5 + 2.3 * h), ((X[i] * 0.731 + Z[i] * 0.417) % 7 + 7) % 7, wind);
        for (let t = 0; t < TREES; t++) {
          const o = (i * TREES + t) * 8, q = j * TREES + t;
          U.uT.value[q].set(tree[o] - c.x, tree[o + 1] - c.y, tree[o + 2] - c.z, tree[o + 3]);
          U.uS.value[q].set(tree[o + 4], tree[o + 5], tree[o + 6] - c.y, tree[o + 7]);
        }
        if (stand) {
          for (let t = 0; t < POSTS; t++) { const o = (i * POSTS + t) * 4; U.uP.value[j * POSTS + t].set(post[o] - c.x, post[o + 1] - c.z, post[o + 2], post[o + 3] - c.y); }
          for (let t = 0; t < BOXES; t++) { const o = (i * BOXES + t) * 8, q = j * BOXES + t; U.uB.value[q].set(boxed[o] - c.x, boxed[o + 1] - c.z, boxed[o + 2], boxed[o + 3]); U.uQ.value[q].set(boxed[o + 4], boxed[o + 5], boxed[o + 6] - c.y, boxed[o + 7] - c.y); }
        }
      }
      U.uN.value = live;
    },
    // the cars that drive this frame, each by its own place (`matrixWorld`), half its width, half its length, its height
    clear() { U.uCars.value = 0; },
    car(o, hw, hl, tall = 1.35) {
      const n = U.uCars.value;
      if (n >= CARS || !o) return;
      goes[n] = o; U.uCarBox.value[n].set(hw, tall, hl); U.uCars.value = n + 1;
    },
    draw(frame, camera, pass, w, h, temporal) {
      const a = Math.max(2, w >> 1), b = Math.max(2, h >> 1);
      if (pic.width !== a || pic.height !== b) sizeTo(pic, a, b);
      no = (no + 1) % 64;
      shared.tDepth.value = frame.depthTexture; shared.uInv.value.copy(camera.projectionMatrixInverse);
      shared.uDot.value.set(no & 1, (no >> 1) & 1);
      U.uEye.value.setFromMatrix4(camera.matrixWorld); turned(U.uPat.value, no); U.uPix.value = 2 / (camera.projectionMatrix.elements[5] * h);
      const e = camera.matrixWorld.elements;
      for (let i = 0; i < U.uCars.value; i++) U.uCar.value[i].copy(goes[i].matrixWorld || goes[i]).invert().multiply(from.makeTranslation(e[12], e[13], e[14]));
      pass(light, pic);
      temporal.lamplight(pic.texture, colour, at.set(a, b, shared.uDot.value.x, shared.uDot.value.y));
    },
  };
  const goes = new Array(CARS).fill(null), from = new THREE.Matrix4();
  return api;
}
