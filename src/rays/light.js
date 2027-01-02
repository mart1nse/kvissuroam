// The sun's rays in the air (NEW_RAYS in src/city.js), worked out with the light the picture's finish adds, at a quarter of its width and height (LIGHT in
// src/look.js). From the eye along each pixel's way to what stands there: every few metres the picture of the crowns (canopy.js) is asked
// whether the sun comes through a gap to that spot. Where it does and there is a crown on that line of the sun, the air shines; in the crown's
// shade, over the crowns and out in the open, where all the air is lit alike, nothing is added. So a ray begins under its crown, comes down
// along the light that casts the shadows and ends on the ground on its own patch of sun, and towards the sun they all run together in the sun
// that stands in the sky (one sun: sunDirection in src/world/sky.js). A house's shade cuts them.
//
// What each line of it is for:
// - A look across a wood goes through many rays and as many shades between, which would add up to one even veil. So a spot counts by what comes
//   through there less what comes through all round it (a smaller copy of the picture) and a little more: single rays stand out, dark between.
//   Round it is a third as wide as the spot lies across the sun's way from the eye's own line to the sun, 5 m at most: so a ray is never wider
//   than some twenty degrees of the fan it stands in. With 5 m everywhere an opening by a near tree was one pale blade over half the picture.
// - Places differ ten times in how much light comes through. The sum goes through a root and a soft ceiling: one ray in a street shows, a
//   park full of openings is not smoke.
// - The sun is no point: a ray is sharp under its crown and softer the farther down it comes.
// - A gap close beside the eye's own line to the sun is a blade as wide as the picture and sweeps over it at speed: it fades by how far across the
//   sun's way it lies, farther out the quicker the eye goes across it (`uDepth.w`).
// - Farther out than that a ray still went over a dark tree from end to end several times a second, the tree light and dark in turn, at 20 km/h
//   already (Martin, 26 Dec 2026, with a recording of Toomemägi: "perhaps the sunrays a touch flickering"). So what goes by quicker than the eye
//   follows it is given as what it comes to on the whole, an even light as strong as those rays are together (`uRaySweep`): the picture is as
//   light as with them, the farther rays stand in it as before, and with the car standing every ray does.
import * as THREE from 'three';
import { pattern, turned, still } from '../pattern.js';
import { CANOPY } from './canopy.js';

export const RAYS = {
  tDepth: { value: null }, tCanopy: { value: null },
  uDepth: { value: new THREE.Vector4() },          // (what turns a depth into metres ahead; w: from how many metres across the sun's way on a gap counts whole)
  uRayAt: { value: new THREE.Vector3() }, uRayF: { value: new THREE.Vector3() }, uRayR: { value: new THREE.Vector3() }, uRayU: { value: new THREE.Vector3() },   // the eye's place in the picture (and its height there), and what a metre ahead, right and up is in it
  uRayBox: { value: new THREE.Vector4(0, 0, 1, 1) },
  uRayTan: { value: new THREE.Vector4() },         // the view's half width and height a metre ahead; the ground's height at the car in the picture's figures; how quickly the air thins with height, to a third each 7 m
  uRaySoft: { value: 1 },                          // how many of the picture's pixels a ray's edge is wide, a figure of height under its crown
  uRaySun: { value: new THREE.Vector3(0, 1, 0) },  // the way to the sun in the camera's axes
  uRayCol: { value: new THREE.Vector3(1.04, 0.71, 0.43) },      // their colour (a sky style's `ray`), before the light the air throws round the sun (SUN_LIT)
  uRaySweep: { value: 6 },                         // from how many metres across the sun's way on a gap is a ray of its own and not a part of the even light (uDepth.w: every one is)
  uRayTurn: { value: 0 },                          // which four of the 16 pixels of the frame under one of this pass are asked in this frame (0 to 3)
  uRayStart: { value: 0 },                         // where along their steps the looks of this frame begin, in fourths (0 to 0.75; see RAYS_KEPT)
  uRayK: { value: new THREE.Vector4(0, 100, 28, 4) },   // how strong (0: none), how far (m), in how many steps at most, the picture's pixels a metre
};
export const RAYS_DECL = /* glsl */ `
uniform highp sampler2D tDepth, tCanopy;
uniform vec4 uDepth, uRayBox, uRayTan, uRayK;
uniform vec3 uRayAt, uRayF, uRayR, uRayU, uRaySun, uRayCol;
uniform float uRaySoft, uRayStart, uRaySweep;
uniform int uRayTurn;
float rayFar = 1.0;      // how far off the rays of this pixel are on the whole: the root of their metres over 128 (none, or the shafts' light alone: far)
vec3 sunRays(vec2 uv, float j) {
  vec2 e = (uv * 2.0 - 1.0) * uRayTan.xy;
  float len = length(vec3(e, 1.0));
  // (four of the 16 pixels of the frame under this one, each row and column of them once, the next four in the next frame: a step counts by how
  // many of them lie farther, so an edge is soft)
  ivec2 size = textureSize(tDepth, 0), p = ivec2(uv * vec2(size)) - 2;
  vec4 d = vec4(texelFetch(tDepth, clamp(p + ivec2(0, (1 + uRayTurn) & 3), ivec2(0), size - 1), 0).r, texelFetch(tDepth, clamp(p + ivec2(2, uRayTurn), ivec2(0), size - 1), 0).r,
    texelFetch(tDepth, clamp(p + ivec2(3, (2 + uRayTurn) & 3), ivec2(0), size - 1), 0).r, texelFetch(tDepth, clamp(p + ivec2(1, (3 + uRayTurn) & 3), ivec2(0), size - 1), 0).r);
  d = uDepth.x / (uDepth.z - uDepth.y * d) * len;
  float end = min(max(max(d.x, d.y), max(d.z, d.w)), uRayK.y);
  vec3 dq = (uRayF + e.x * uRayR + e.y * uRayU) / len;
  // (how many metres across the sun's way a metre of this look goes; how many of the picture's pixels one pixel of this pass is wide a metre off)
  float over = length(dq.xy * vec2(textureSize(tCanopy, 0))) / uRayK.w, wide = 8.0 * uRayTan.x / float(size.x) * uRayK.w, sum = 0.0, way = 0.0, all = 0.0;
  // (from where a gap begins to count, uDepth.w; and a way's looks go by the root of its length: most of a picture is the road and the trees
  // near by, whose short ways add little light. Half the reads of as many looks on each way, and as near to the light of many more. How wide a
  // look is goes by the most there are, whatever there are here: fewer, wider ones were a haze between the rays)
  float t0 = max(1.5, 0.1 * uDepth.w / max(over, 0.0001)), go = end - t0;
  if (go < 1.0) return vec3(0.0);
  int n = int(clamp(ceil(uRayK.z * sqrt(go / uRayK.y)), 5.0, uRayK.z));
  for (int i = 0; i < 40; i++) {
    if (i >= n) break;
    float s = (float(i) + j) / float(n), t = t0 + go * s * (0.3 + 0.7 * s), m = go * (0.3 + 1.4 * s), dt = m / float(n);
    vec3 q = uRayAt + dq * t;
    vec2 b = abs(q.xy - uRayBox.xy) * uRayBox.zw;
    float in_ = smoothstep(1.0, 0.84, max(b.x, b.y));
    if (in_ <= 0.0) continue;
    // (how much of a gap here counts at all, and how much of it as a ray; the even light goes by the crowns 5 m round, or it would sweep too)
    float aside = t * over, part = smoothstep(0.1, 1.0, aside / uDepth.w), keen = smoothstep(0.1, 1.0, aside / uRaySweep);
    // (is there a crown over this spot on the sun's line, how high over it, and more of them round it: a gap in a crown, not the edge of its shade)
    vec4 soft = textureLod(tCanopy, q.xy, log2(clamp(max(aside * 0.35, 5.0 - 5.0 * keen / max(part, 0.001)), 1.3, 5.0) * uRayK.w));
    float up = soft.g / max(soft.r, 0.01) - q.z, crown = smoothstep(0.5, 0.85, soft.r) * smoothstep(-0.01, 0.03, up);
    if (crown <= 0.0) continue;
    vec4 fine = textureLod(tCanopy, q.xy, log2(max(max(over * uRayK.w * m * 0.3 / uRayK.z, wide * t), max(up * uRaySoft, 1.0))));
    float open = 1.0 - smoothstep(0.0, 0.01, fine.b - q.z), veil = smoothstep(0.9, 0.0, soft.r) + 0.04;
    float lit = keen * (smoothstep(0.9, 0.2, fine.r) * open - veil), even = 0.4 * (part - keen) * open * max(1.0 - soft.r - veil, 0.0);
    float low = exp(-max(q.z - uRayTan.z, 0.0) * uRayTan.w);      // (the air is thicker over the ground, where the mists drift)
    float air = crown * in_ * (0.1 + 1.2 * low) * exp(-t * 0.018) * dt * dot(step(vec4(t), d), vec4(0.25));
    lit *= air; sum += lit + even * air; way += abs(lit) * t; all += abs(lit);
  }
  if (all > 0.0) rayFar = sqrt(min(way / all, 128.0) / 128.0);
  if (sum <= 0.0) return vec3(0.0);
  float to = dot(vec3(e, 1.0), uRaySun) / len;      // (1: looking into the sun; the air throws most of its light onwards)
  float sky = dot(step(vec4(uDepth.z * 0.9), d), vec4(0.25));      // (a ray is seen before what is dark: before the open sky over the trees there is little of it)
  return (1.0 - 0.6 * sky) * SUN_LIT(uRayCol) * ((0.22 + 0.23 * smoothstep(-0.3, 0.8, to) + 0.56 * pow(max(to, 0.0), 8.0)) * uRayK.x * (1.0 - exp(sqrt(0.1) - sqrt(sum + 0.1))));
}
`;

// The light kept over the frames, as the picture is (src/temporal.js): a pass of the same quarter of the size right after the one above, whose
// result the finish reads. What stands at the edge of a leaf is near in one frame and far in the next, for each frame is drawn a fraction of a
// pixel aside, and the light over the wood behind it came and went with that: soft spots that blinked all over the trees, the car standing
// (Martin, 24 Dec 2026, with a recording of Ahvenisto on a phone: "perhaps a touch flickery"). So a frame gives a tenth, and the rest is the light
// of the frames before, moved to where it stands now by how far off it is on the whole (`rayFar`), three tenths where it moves quickly. What is
// kept is held inside what the nine pixels round it show now, with some room while the picture stands still.
// And each frame looks at other spots along its ways than the one before (`uRayStart`). The steps far off are up to 6 m long and a ray there is
// narrower: one pixel's way met it, its neighbour's stepped over it, and as every frame began at the same spot the frames had nothing to even
// out: small squares of light in the rays before a wood (25 Dec 2026, the Pirita-Kose lap). Four frames look at every fourth of a step now, each
// with other pixels of the depths each time round: standing, the light is ten times nearer to that of four times the steps. It costs nothing.
const RAYS_KEEP = /* glsl */ `
precision highp float;
precision highp int;
uniform highp sampler2D tRaw, tWas;
uniform mat4 uRayWas;          // the camera's space now to the screen of the frame before
uniform vec4 uRayTan;
uniform vec4 uRayKeep;         // x: 1 while the light of the frame before may be used, y, z: how much of a frame goes in standing and moving, w: 1 where a picture has eight bits a colour: rounded by chance, or slow changes stick on its steps
uniform vec3 uRayPat;          // (src/pattern.js)
in vec2 vUv;
out vec4 outLight;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy), e = textureSize(tRaw, 0) - 1;
  vec4 c = texelFetch(tRaw, p, 0);
  outLight = vec4(c.rgb, 1.0);
  if (uRayKeep.x < 0.5) return;
  vec3 lo = c.rgb, hi = c.rgb;
  float way = 0.0, all = 0.0;
  for (int k = 0; k < 9; k++) {
    vec4 q = texelFetch(tRaw, clamp(p + ivec2(k % 3 - 1, k / 3 - 1), ivec2(0), e), 0);
    lo = min(lo, q.rgb); hi = max(hi, q.rgb);
    way += q.a * (q.r + 0.01); all += q.r + 0.01;
  }
  way /= all;
  vec3 v = vec3((vUv * 2.0 - 1.0) * uRayTan.xy, -1.0);
  vec4 at = vec4(v * (way * way * 128.0 / length(v)), 1.0), was = uRayWas * at;
  vec2 uv = was.xy / was.w * 0.5 + 0.5;
  if (was.w <= 0.0 || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) return;
  float go = clamp(length((uv - vUv) * vec2(e + 1)) * 0.5, 0.0, 1.0), room = 0.05 * (1.0 - go);
  vec3 h = clamp(texture(tWas, uv).rgb, lo - room, hi + room);
  // (the picture is the root of the light: what is mixed is the light)
  outLight.rgb = sqrt(mix(h * h, c.rgb * c.rgb, mix(uRayKeep.y, uRayKeep.z, go)));
  outLight.rgb += uRayKeep.w * (${pattern('uRayPat')} - 0.5) / 255.0;
}
`;
const projWas = new THREE.Matrix4(), viewWas = new THREE.Matrix4(), eyeWas = new THREE.Vector3(), eye = new THREE.Vector3();
let had = false, shone = false, no = 0;
export const RAYS_KEPT = {
  frag: RAYS_KEEP,
  uniforms: { tRaw: { value: null }, tWas: { value: null }, uRayWas: { value: new THREE.Matrix4() }, uRayTan: RAYS.uRayTan, uRayKeep: { value: new THREE.Vector4(0, 0.1, 0.3, 0) }, uRayPat: { value: still() } },
  // nothing of what is kept is used in the next frame
  cut() { had = false; },
  // before the light of a frame is worked out: the camera it was drawn with (aside: each frame is drawn a fraction of a pixel aside; rough: the kept
  // pictures have eight bits a colour)
  next(camera, aside, rough) {
    const u = RAYS_KEPT.uniforms, shines = RAYS.uRayK.value.x > 0;
    if (shines !== shone) had = false;      // (the rays switched on or off are so at once)
    shone = shines; no = (no + 1) % 4096;
    eye.setFromMatrixPosition(camera.matrixWorld);
    // (multiplied out here in full numbers, thousands of metres from the map's middle)
    u.uRayWas.value.multiplyMatrices(viewWas, camera.matrixWorld).premultiply(projWas);
    u.uRayKeep.value.x = had && eye.distanceToSquared(eyeWas) < 40 * 40 ? 1 : 0; u.uRayKeep.value.w = rough ? 1 : 0;
    turned(u.uRayPat.value, no); RAYS.uRayTurn.value = aside ? no & 3 : 0;
    RAYS.uRayStart.value = ((no + (no >> 2)) & 3) * 0.25;
    projWas.copy(camera.projectionMatrix); viewWas.copy(camera.matrixWorldInverse); eyeWas.copy(eye);
    had = true;
  },
};

const NEAR = 6;            // m
const M = new THREE.Vector3(), R = new THREE.Vector3(), UP = new THREE.Vector3(), F = new THREE.Vector3();
let wasA = 0, wasB = 0, wasT = 0, fast = 0;      // (where the eye was in the picture's metres, when, and how quick it goes across the sun's way, m/s)
const into = (out, v, W, H, h) => out.set(v.dot(CANOPY.U) / W, v.dot(CANOPY.V) / H, v.y * h);      // (a way over the map in the picture's figures)
// the camera's own figures for the pass: how wide and high the view is a metre ahead, what turns a depth into metres ahead. The rays' own and the cars' lamps' (`lampAir` in src/cars/carlights.js), which shine without them too
export function raysEye(camera) {
  const pr = camera.projectionMatrix.elements, n = camera.near, f = camera.far, t = RAYS.uRayTan.value, d = RAYS.uDepth.value;
  t.x = 1 / pr[0]; t.y = 1 / pr[5]; d.x = n * f; d.y = f - n; d.z = f;
}
// each frame before it is drawn; k: how strong (0: none), reach (m), steps. True while there are any
export function raysPut(camera, k, reach, steps) {
  const u = RAYS, c = CANOPY, on = k > 0 && c.strength > 0;
  u.uRayK.value.set(on ? k * c.strength : 0, reach, steps, 1 / c.texel);
  if (!on) return false;
  camera.updateMatrixWorld();
  const e = camera.matrixWorld.elements, W = c.wide, H = c.high, h = 1 / c.SPAN;
  R.set(e[0], e[1], e[2]); UP.set(e[4], e[5], e[6]); F.set(-e[8], -e[9], -e[10]); M.set(e[12], e[13], e[14]);
  const a = M.dot(c.U), b = M.dot(c.V), now = performance.now(), dt = (now - wasT) / 1000;
  if (dt > 0) { const v = Math.sqrt((a - wasA) * (a - wasA) + (b - wasB) * (b - wasB)) / dt; if (v < 120) fast += (Math.min(v, 30) - fast) * Math.min(1, dt * 1.5); }
  wasA = a; wasB = b; wasT = now;
  into(u.uRayAt.value, M, W, H, h); u.uRayAt.value.x += c.offU; u.uRayAt.value.y += c.offV; u.uRayAt.value.z += (c.UNDER - c.base) * h;
  into(u.uRayR.value, R, W, H, h); into(u.uRayU.value, UP, W, H, h); into(u.uRayF.value, F, W, H, h);
  raysEye(camera);
  u.uRayTan.value.z = (c.ground + c.UNDER - c.base) * h; u.uRayTan.value.w = c.SPAN / 7;
  u.uRaySun.value.set(c.S.dot(R), c.S.dot(UP), c.S.dot(F));
  u.uRayBox.value.copy(c.box);
  u.uDepth.value.w = NEAR + 0.35 * fast; u.uRaySweep.value = NEAR + Math.min(3 * fast, 40);      // (no farther: at speed too there are rays)
  u.uRaySoft.value = 0.006 * c.SPAN / (c.S.y * c.texel);      // (the sun's own disc would make it 0.009)
  u.tCanopy.value = c.tex;
  return true;
}
