// The great clouds: the formations people stop the car for, each at its true height and as far off as it stands in life (Martin, 24 Dec
// 2026: "research some of the most beautiful and stunning kinds of clouds and cloud formations and try to put them into the game (low
// medium high etc)"). What each is: tools/sky/wonders.py, which grows them as volumes and walks the light through them, as the heaped
// clouds of realclouds.js were made; here they are sheets of the same kind with a picture of their own (great.bin).
//
//   low      ROLLS (volutus, half a km up), STORM and SUPERCELL (from 1 km to the top of the weather, 12 km)
//   medium   BREAKING WAVES (fluctus, 3 km), JELLYFISH (floccus virga, 5 km)
//   high     MARES' TAILS (cirrus uncinus, 9 km), MOTHER OF PEARL (polar stratospheric cloud, 20 km)
//
// (Lens clouds, smooth saucers standing one over another, were among them for a day: Martin, 24 Dec 2026, with a picture of a pile of
// them: "lets remove this kind of clouds in general". None come back, nor another cloud of smooth plates.)
//
// Which of them a sky has is its style's (styles.js `great`, a figure each from 0 to 1 in the order of KINDS), and each has a slider. A
// storm and its anvil are 43 km across and stand 36 km off: they do not move as one drives, a wave 15 km away hardly. One mesh of
// 28 sheets, one program, three picture reads a pixel; behind the heaped clouds and over the sky.
import * as THREE from 'three';
import { haze } from '../still.js';
import { sunDirection } from '../world/sky.js';
import { SKY_TONE, CLOUD_ART } from './realsky.js';
import { TONES } from './styles.js';
import { STAR_CLOUDS, STAR_PICS, STAR_GLSL } from './starclouds.js';

export const KINDS = ['storm', 'mother', 'wave', 'roll', 'jelly', 'mares', 'nacre'];
const K = KINDS.length;
// how frayed its edges are, how fine that is (times over its sheet), mother of pearl, how far it goes to and fro with the wind (m), how
// much more light it gives back (the thin ones are brighter in life than their few drops say), how much taller than its picture
const HOW = [[0.55, 5, 0, 0, 1], [0.40, 4, 0, 0, 1], [0.6, 2.6, 0, 900, 0.9], [0.45, 3, 0, 700, 1.15], [0.10, 1, 0, 900, 1.4], [0, 1, 0, 1500, 1], [0, 1, 1, 0, 1, 2.6]];

// each cloud: its picture, degrees round from the sun (to the right over nothing), km off, its picture's foot over the ground (km),
// how wide (km), its own number: seen once its kind's figure is over it (under nothing: turned over)
const LIST = [
  ['storm0', -92, 36, -1.4, 43, 0.3], ['storm1', 78, 48, -1.4, 43, -0.75],
  ['mother0', -140, 31, -1.3, 31, 0.3],
  ['wave0', -11, 16, 1.7, 10.5, 0.3], ['wave0', 146, 14.5, 2.0, 9.5, -0.6],
  ['roll0', -128, 12, 0.10, 13, 0.15], ['roll0', -138, 16.5, 0.05, 16, -0.3], ['roll0', -122, 23, 0.0, 20, 0.45], ['roll0', 62, 14, 0.1, 14, -0.65], ['roll0', 55, 20, 0.0, 19, 0.8],
  ...[[84, 12.5, 3.4], [97, 11, 3.8], [106, 14, 3.0], [115, 11.8, 3.5], [91, 17, 3.6], [-62, 12, 3.5], [-71, 14.5, 3.8], [-54, 16, 3.3], [-79, 11.4, 3.0]].map((v, i) => [`jelly${i % 2}`, v[0], v[1], 3.1 + 0.3 * (i % 3), v[2], (i % 4 > 1 ? -1 : 1) * (0.1 + 0.09 * i)]),
  ['mares0', 62, 31, 6.4, 22, 0.2], ['mares0', -78, 35, 6.6, 24, -0.4], ['mares1', 25, 29, 7.8, 19, 0.6], ['mares0', 168, 30, 6.4, 21, 0.75], ['mares1', -165, 36, 7.4, 24, -0.9],
  ['nacre0', 34, 66, 15, 52, 0.15], ['nacre0', -38, 56, 15, 44, -0.35], ['nacre0', 88, 74, 15.5, 54, -0.55], ['nacre0', -104, 66, 15.5, 46, 0.75],
];

const GREAT = { KINDS, HOW, LIST };

// What the second set of Riga's skies has over the clouds' own light (dreamclouds.js VISION; no other set's program holds a line of it): a storm lit
// from inside by lightning nobody sees, which swells and goes over some seconds (never a hard flash, never twice in quick succession); a bolt, there for a second
// in every ten or so
const VISION_GLSL = /* glsl */ `#ifdef VISION
varying float vKind;
float vHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float swell(float t, float a, float b) { float s = 0.5 + 0.5 * sin(t * a + b) * sin(t * a * 0.43 + b * 2.7); return s * s * s; }
vec3 heartLight(vec2 p, float t, float own, float front, float over, float back, float a) {
  float o = own * 40.0;
  vec3 g = vec3(0.03, 0.60, 1.05) * exp(-dot(p - vec2(-0.20, 0.06), p - vec2(-0.20, 0.06)) * 38.0) * (0.45 + 2.0 * swell(t, 1.1, o));
  g += vec3(0.46, 0.07, 1.10) * exp(-dot(p - vec2(0.02, 0.30), p - vec2(0.02, 0.30)) * 26.0) * (0.45 + 1.9 * swell(t, 0.83, o + 2.1));
  g += vec3(1.7, 0.36, 0.02) * exp(-dot(p - vec2(0.19, -0.16), p - vec2(0.19, -0.16)) * 30.0) * (0.55 + 2.0 * swell(t, 0.97, o + 4.4));
  return g * (0.06 + 1.7 * front * front + 0.8 * over) * smoothstep(0.1, 0.8, a);
}
float boltNow(float t, float own) { float T = 9.0 + 9.0 * own, s = mod(t + own * 57.0, T); return smoothstep(0.0, 0.10, s) * exp(-3.2 * max(s - 0.15, 0.0)); }
#endif`;

// And the third set's, the galaxy skies (GALAXY; tools/sky/galaxies.py). Their clouds move in themselves (Martin, 30 Dec 2026: "have some movement within
// the cloud formations, let them do cloudy stuff"): what a pixel shows is carried along for some forty seconds, a heap's billows up and round one another, silk
// along its own threads (its picture says which way they run), and goes over into the same begun anew, each spot at a time of its own, so nowhere does
// it start again before one's eyes. Six reads for three. The heaps' "above" is the light from under them (the glow along the horizon), Blender's.
// And the dust of stars before the Milky Way, each at least a pixel wide, so none blinks as the car goes
const GALAXY_GLSL = /* glsl */ `#ifdef GALAXY
varying float vKind;
varying vec4 vCell;
float vHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 dustStars(vec2 p, float thick) {
  vec3 c = vec3(0.0);
  for (int i = 0; i < 2; i++) {
    vec2 q = p * (i == 0 ? 95.0 : 210.0), n = floor(q); float w = max(length(vec2(dFdx(p.x), dFdy(p.x))) * (i == 0 ? 95.0 : 210.0), 1e-4), h = vHash(n + float(i) * 37.0);
    if (h > 0.55 * thick) continue;
    float g = vHash(n.yx + 11.0), r = max(0.10, 0.85 * w), d = length(fract(q) - 0.5 - 0.5 * (vec2(g, vHash(n + 5.0)) - 0.5));
    c += mix(vec3(1.0, 0.86, 0.70), vec3(0.80, 0.88, 1.0), step(0.6, fract(g * 7.0))) * smoothstep(r, 0.2 * r, d) * (0.25 + 0.95 * g * g * g) * (0.8 + 0.2 * sin(uTime * (0.7 + 1.9 * g) + h * 900.0)) * min(1.0, 0.012 / (r * r)) * smoothstep(0.6, 0.35, w);
  }
  return c;
}
vec2 heapWay(vec2 p, float t) {
  return vec2(0.0, -0.50) + 0.85 * vec2(cos(13.0 * p.y + 0.05 * t + 2.6 * sin(9.0 * p.x + 1.3)), sin(14.0 * p.x - 0.04 * t + 2.4 * sin(8.0 * p.y + 0.7)));
}
vec2 inCell(vec2 u) { return clamp(u, vCell.xy, vCell.zw); }
#endif`;

const VERT = /* glsl */ `
attribute vec4 aPlace;      // where it stands (x, z from where the page began, m), its foot over the ground (m), its kind + its own number
attribute vec4 aSize;       // its width and height (m), how near it may come and how far go (m)
attribute vec4 aCell;       // its cell in the picture (left, top, width, height; a width under nothing: turned over)
uniform float uTime, uGround, uIn;
uniform vec2 uFrom;
uniform vec3 uSun;
uniform vec4 uKind[${K}];      // how much of each kind, how frayed, how fine that is, mother of pearl
uniform vec2 uGo[${K}];        // how far it goes to and fro, how much light it gives back
varying vec2 vUv, vIn;
varying vec4 vShow;         // how much of it shows, its number, how frayed, mother of pearl
varying vec3 vFine;         // how fine it is frayed, its light, whether nothing but the night lights it (the jellyfish)
varying vec3 vW, vDir, vSide;
#if defined(VISION) || defined(GALAXY)
varying float vKind;
#endif
#ifdef GALAXY
varying vec4 vCell;         // its cell's left, top, right and bottom, what is carried along stays inside
#endif
void main() {
  int kind = int(aPlace.w); float own = fract(aPlace.w);
  vec4 K = uKind[kind];
  vec2 rel = aPlace.xy + uFrom - cameraPosition.xz + vec2(0.95, 0.31) * uGo[kind].x * sin(uTime * 0.004 + own * 40.0);
  float far2 = dot(rel, rel), way = sqrt(far2);
  float show = uIn * smoothstep(own - 0.08, own + 0.08, K.x) * smoothstep(aSize.z, aSize.z * 1.35, way) * (1.0 - smoothstep(aSize.w * 0.85, aSize.w, way));
  vShow = vec4(show, own, K.y, K.w); vFine = vec3(K.z, uGo[kind].y, kind == 4 ? 1.0 : 0.0);
  vec2 at = position.xy * aSize.xy;
#ifdef VISION
  vKind = aPlace.w; vFine.z = 0.0;
#endif
#ifdef GALAXY
  vKind = aPlace.w; vFine.z = 0.0; vCell = vec4(aCell.xy + 0.002, aCell.x + abs(aCell.z) - 0.002, aCell.y + aCell.w - 0.002);
  if (kind == 4) { float w = sign(aCell.z); at = mat2(0.643, 0.766 * w, -0.766 * w, 0.643) * at; }      // (the Milky Way stands up from the horizon)
#endif
  if (show <= 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float y = uGround + aPlace.z - cameraPosition.y - far2 / 1.2742e7;       // (the earth is round: 12742 km across)
  vec3 c = vec3(rel.x, y + aSize.y * 0.5, rel.y), dir = normalize(c), right = normalize(vec3(-dir.z, 0.0, dir.x)), up = cross(right, dir);
  float turned = sign(aCell.z);
  vUv = vec2(aCell.x + abs(aCell.z) * (0.5 + turned * position.x), aCell.y + aCell.w * (0.5 - position.y));
  vIn = position.xy * vec2(1.0, aSize.y / aSize.x);
  vec3 s = vec3(dot(uSun, right) * turned, dot(uSun, up), dot(uSun, dir));
  vW = s * s; vSide = step(vec3(0.0), s);
  float z2 = vW.z * vW.z; if (s.z > 0.0) vW.z *= mix(0.10, 0.60, z2 * z2);
  vec3 p = c + right * at.x + up * at.y;
  vDir = p;
  gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * p, 1.0);
  gl_Position.z = gl_Position.w;
}`;

const FRAG = /* glsl */ `
uniform sampler2D tA, tB, tC;      // as realclouds.js has them
uniform vec3 uSun;
uniform float uAmber, uTime;
varying vec2 vUv, vIn;
varying vec4 vShow;
varying vec3 vFine;
varying vec3 vW, vDir, vSide;
${SKY_TONE}
${CLOUD_ART}
${VISION_GLSL}
${GALAXY_GLSL}
${STAR_CLOUDS ? `#ifdef STARLIT
uniform vec3 uBand[4];      // the two Milky Ways: what each one's plane stands square on, and its middle
${STAR_GLSL}#endif` : ''}
void main() {
#ifdef GALAXY
  int kind = int(vKind); vec2 u0 = vUv, u1 = vUv; float over1 = 0.0, high = (vCell.w - vUv.y) / (vCell.w - vCell.y);
  if (kind != 4) {
    vec2 way; float T, far;
    if (kind < 2) { way = heapWay(vIn, uTime + vShow.y * 90.0) * smoothstep(0.02, 0.35, high); T = 30.0; far = 0.042; }
    else { vec2 f = texture2D(tC, vUv).rg; f *= f; way = vec2(2.0 * f.x - 1.0, 1.0 - 6.0 * f.y); T = 30.0; far = 0.095; }
    float at = uTime / T + vShow.y * 7.0 + 0.22 * sin(11.0 * vIn.x + 3.0 * sin(6.0 * vIn.y)) + 0.20 * sin(13.0 * vIn.y + 1.7), p = fract(at), q = fract(at + 0.5);
    way *= far * (vCell.w - vCell.y); over1 = smoothstep(0.36, 0.64, abs(2.0 * p - 1.0));
    u0 = inCell(vUv - way * (p - 0.5)); u1 = inCell(vUv - way * (q - 0.5));
  }
#define SEEN_AT(t) mix(texture2D(t, u0).rg, texture2D(t, u1).rg, over1)
#else
#define SEEN_AT(t) texture2D(t, vUv).rg
#endif
#ifdef STARLIT
  // (torn wisps, finer than any picture of the cloud: a heap's own picture is read askew through them, so its edge, its heads and its folds break up as fine as the
  // screen is, curl and move)
  vec2 wisp = vec2(0.0), wisp2 = vec2(0.0); float fast = 0.008 * uTime;
  if (kind < 4) {
    vec2 w = vIn * (kind < 2 ? 2.6 : 1.7);
    wisp = texture2D(tT, w + vec2(fast, 0.4 * fast) + vShow.y).rg; wisp2 = texture2D(tT, w.yx * 2.9 + vec2(-0.7 * fast, fast)).rg;
    if (kind < 2) { vec2 off = ((wisp - vec2(0.30, 0.5)) * 0.017 + (wisp2 - vec2(0.30, 0.5)) * 0.011) * (vCell.zw - vCell.xy) * uStars; u0 = inCell(u0 + off); u1 = inCell(u1 + off); }
  }
#endif
  vec2 a = SEEN_AT(tA);
#ifdef STARLIT
  // (the edge: frayed by torn wisps that drift through one another, finer than its picture, so it feathers out, grows here and goes there. Martin, 30 Dec
  // 2026: "the clouds have fairly rough white edges")
  float lie = 0.0, deep = 1.0, soft = 0.0;
  if (kind < 4) {
    lie = (0.62 * wisp.g + 0.38 * wisp2.g - 0.5) * uStars;
    float rim = 4.0 * a.x * (1.0 - a.x);
    if (kind < 2) {
      // (how deep inside the cloud: its cover read wide)
      float lod = textureSize(tA, 0).x > 3000 ? 4.0 : 3.0, near = textureLod(tA, u0, lod).r, wide = 0.5 * (textureLod(tA, u0, lod + 2.0).r + textureLod(tA, u1, lod + 2.0).r);
      // (here a firm head, there a long way of thinning veil)
      soft = smoothstep(0.35, 0.65, 0.5 + 0.5 * sin(7.0 * vIn.x + 4.0 * sin(5.0 * vIn.y + vShow.y * 20.0) + vShow.y * 40.0));
      deep = mix(near, wide, 0.35 + 0.55 * soft);
      a.x = clamp(a.x + 0.5 * lie * rim, 0.0, 1.0) * smoothstep(0.14, 0.90, deep + 0.06 * (1.0 - soft) + 0.75 * lie) * smoothstep(0.06, 0.34, high + 0.30 * lie);
    } else a.x *= clamp(1.0 + 0.9 * lie, 0.0, 1.4);
  }
#endif
  float thick = a.x, torn = 0.5;
  if (vShow.z > 0.0) {
    vec2 p = abs(fract(vIn * vFine.x * vec2(1.3, 1.6) + vShow.y * 5.0) * 2.0 - 1.0) * 0.94 + 0.03, q = abs(fract(vIn * vFine.x * vec2(5.3, 6.8) + vShow.y * 11.0) * 2.0 - 1.0) * 0.94 + 0.03;
    torn = texture2D(tA, vec2(0.25 * floor(fract(vShow.y * 7.0) * 4.0) + 0.25 * p.x, 0.875 + 0.125 * p.y)).r;
    float tuft = texture2D(tA, vec2(0.25 * floor(fract(vShow.y * 13.0) * 4.0) + 0.25 * q.x, 0.875 + 0.125 * q.y)).r, thin = (1.0 - a.x) * vShow.z;
    a.x = clamp(a.x - (0.62 - 0.75 * torn) * thin - (0.55 - 1.1 * tuft) * thin * smoothstep(0.02, 0.4, a.x), 0.0, 1.0);
  }
#ifdef VISION
  if (int(vKind) == 2) a.x = min(1.0, a.x * 1.55);      // (threads: thin in their picture, so they keep their steps)
#endif
  float gone = 0.45 * (1.0 - vShow.x), cover = clamp((a.x - gone) / (1.0 - gone), 0.0, 1.0) * vShow.x;
  if (cover < 0.004) discard;
  vec2 b = SEEN_AT(tB), e = SEEN_AT(tC);
#ifdef STARLIT
  // (its folds drawn out against what lies round them: the light inside a cloud is soft, its billows are not)
  float fold = 0.0; if (kind < 2) { vec2 round1 = textureLod(tB, u0, textureSize(tB, 0).x > 3000 ? 6.0 : 5.0).rg; fold = clamp((b.x - round1.x + b.y - round1.y) * smoothstep(0.4, 1.0, deep), -0.35, 0.35); }
#endif
  a *= a; b *= b; e *= e;
  float way = length(vDir); vec3 dir = vDir / way;
  float mu = max(dot(dir, uSun), 0.0), over = a.y * 1.2, right = b.x * 1.2, left = b.y * 1.2, front = e.x, back = e.y * (1.1 + 1.9 * torn);
  float sun = vW.x * mix(left, right, vSide.x) + vW.y * mix(0.15 * front, over, vSide.y) + vW.z * mix(front, back, vSide.z);
  float f = mu * mu * mu * mu; f *= f;
  sun *= 1.0 + 0.25 * f * (1.0 - a.x);
  float side = (right + left + front) * 0.3333;
  vec3 c = T_cSun * mix(vec3(1.0), vec3(1.0, 0.947, 0.787), uAmber * T_fxB.x) * sun + T_cOver * over + T_cSide * side + T_cBase;
  // (the jellyfish stand away from the moon, a kilometre or two of thick cloud: before northern lights they are pale as the scraps are, scud.js)
  c += vFine.z * T_fxD.z * (0.30 + 0.9 * over) * mix(T_ciA, T_ciS, 0.6);
#ifdef VISION
  int kind = int(vKind);
  if (kind == 5) c += heartLight(vIn, uTime, vShow.y, front, over, back, a.x);
#endif
#ifdef GALAXY
  // (galaxy light: a sun behind them that gives a rim of silver, an ember along the horizon under them, starlight for the rest; tw: how near the sun they stand)
  float tw = 0.5 + 0.5 * dot(normalize(dir.xz), normalize(uSun.xz));
  if (kind < 2) {
    float wander = 0.85 + 0.30 * sin(0.21 * uTime + 7.0 * vIn.x + vShow.y * 30.0) * sin(0.13 * uTime - 9.0 * vIn.y);
#ifdef STARLIT
    // (silver only where the sun is behind them, here strong and there gone; elsewhere an edge has no more than the stars' light)
    float t2 = tw * tw; wander *= 0.45 + 1.3 * smoothstep(-0.25, 0.30, lie);
    c = T_cSun * 7.0 * e.y * (0.05 + 0.95 * t2 * t2) * wander + T_ciA * (0.55 * e.y + 0.30 * front + 0.35 * over * smoothstep(0.1, 0.8, high)) +
#else
    c = T_cSun * 7.5 * e.y * (0.30 + 0.70 * tw) * wander +
#endif
      T_cSide * mix(left, right, vSide.x) * (0.45 + 0.55 * tw) + T_acSun * over * (0.08 + 1.3 * smoothstep(0.75, 0.10, high)) * (0.35 + 0.65 * tw) + T_cBase * front;
  } else {
    // (silk: right how folded it is there, left how much lies round it; mother of pearl by that, more where it is thick)
    vec3 bow = 0.5 + 0.5 * cos(6.2832 * (1.10 * left + 0.9 * vIn.y + 0.5 * vIn.x + vShow.y + vec3(0.02, 0.36, 0.64)));
    c = (T_ciA + T_ciS * right * (0.75 + 0.5 * tw) + T_fxB.y * 0.34 * bow * smoothstep(0.12, 0.65, left)) * (0.55 + 0.45 * tw);
  }
#endif
#ifdef STARLIT
  // (the stars behind a cloud shine through it where it is thin, and come and go with them)
  if (kind != 4 && starsOn() > 0.0) {
    if (kind < 2) {
      c *= vec3(0.90, 0.88, 1.14) * (1.0 + 0.9 * lie) * (1.0 + 2.0 * fold);      // (and its heads are as torn as its edges)
      // (the Milky Way behind it: its rose light comes through where a cloud is thin, and lies on what is turned to it)
      float by0 = dot(dir, uBand[0]), by1 = dot(dir, uBand[1]), band = exp(-22.0 * by0 * by0) * smoothstep(-0.1, 0.3, dot(dir, uBand[2])) + exp(-22.0 * by1 * by1) * smoothstep(-0.1, 0.3, dot(dir, uBand[3]));
      c += vec3(0.62, 0.30, 0.24) * band * uStars * (0.10 + 0.55 * over + 2.2 * (1.0 - smoothstep(0.3, 1.0, deep)));
    }
    vec2 st = starGlow(starAt(dir), 3.0); float lit = st.x * (0.45 + 1.0 * st.y) * starsOn();
    c += kind < 2 ? starHue(st.x) * lit * (0.16 + 1.3 * e.y + 0.35 * over) : starHue(st.x) * lit * (0.50 + 1.7 * right + 0.5 * (1.0 - a.x));
  }
#endif
  // (a thread or an edge is light all through: little stands before it, and its neighbours shine into it)
  c = pow(1.0 - exp(-1.15 * vFine.y * (1.0 + 0.7 * (1.0 - thick)) * c), vec3(0.4545));
  // (mother of pearl: which colour a thin cloud of even crystals throws on goes by how thick it is there)
  if (vShow.w > 0.0) {
    vec3 bow = 0.5 + 0.5 * cos(6.2832 * (1.25 * thick + 0.6 * vIn.y + vec3(0.02, 0.36, 0.64)));
    c = mix(c, max(c.r, max(c.g, c.b)) * (0.64 + 0.42 * bow), 0.80 * vShow.w);
  }
#ifdef GALAXY
  c = mix(c, cloudArt(c, a.x, mu), kind < 2 ? 0.45 : 1.0);
#else
  else c = cloudArt(c, a.x, mu);
#endif
  // (the air between, thinner the higher the cloud stands over it: a storm's foot is lost in the haze where its anvil is clear)
  float k = max(vDir.y, 60.0) / 2600.0, air = 1.0 - exp(-way * (1.0 - exp(-k)) / k / 45000.0);
#ifdef GALAXY
  c = mix(c, skyTone(dir, uSun, uAmber), max(0.04, air));      // (silver stays silver: a night's air is clear)
#else
  c = mix(c, skyTone(dir, uSun, uAmber), max(0.12 + 0.16 * vW.z / (0.2 + vW.z), air));
#endif
#ifdef VISION
  if (kind == 4) { c = vec3(1.0, 0.93, 0.98); cover *= boltNow(uTime, vShow.y); }
#endif
#ifdef GALAXY
  if (kind == 4) {        // (the Milky Way's three lights are colours, not ways of the sun; its dust gives none)
    float up = smoothstep(0.02, 0.16, dir.y);
    
#ifdef STARLIT
    // (drawn finer than its pictures are: threads and torn dust at the screen's own size)
    float grain = 0.62 * texture2D(tT, vIn * 3.1 + 0.17).r + 0.38 * texture2D(tT, vIn.yx * 7.7 + 0.61).g; a.y *= mix(1.0, 0.55 + 0.95 * grain, uStars); left *= mix(1.0, 0.70 + 0.62 * grain, uStars);
#endif
    c = vec3(1.36, 0.76, 0.384) * a.y * 1.2 + vec3(0.162, 0.216, 0.45) * left + vec3(0.54, 0.279, 0.279) * right + vec3(0.60, 0.10, 0.44) * a.y * b.x * 3.0 + vec3(0.022, 0.016, 0.050);
    c = max(mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 1.45), 0.0); c = pow(1.0 - exp(-1.75 * c), vec3(0.4545)) * up; c += dustStars(vIn, 0.35 + 1.6 * (b.x + a.y)) * up;
    gl_FragColor = vec4(c * cover, 0.72 * cover * up); return;
  }
#endif
  gl_FragColor = vec4(c * cover, cover);
}`;

// set: which clouds (greatclouds.js's own; Riga's dream ones, dreamclouds.js): the same mesh and the very same program with another list and pictures
export function createGreatClouds(scene, { name = 'great clouds', KINDS, HOW, LIST, more = null } = GREAT) {
  const sun = sunDirection(), az = Math.atan2(sun.x, -sun.z), list = LIST.map(([cell, off, km, foot, wide, own, as]) => {
    const a = az + off * Math.PI / 180, kind = KINDS.indexOf(as || cell.slice(0, -1));
    return { cell, kind, km, x: Math.sin(a) * km * 1000, z: -Math.cos(a) * km * 1000, foot: foot * 1000, w: wide * 1000, own: Math.abs(own), turn: own < 0 ? -1 : 1 };
  }).sort((a, b) => b.km - a.km), N = list.length;
  const place = new Float32Array(N * 4), size = new Float32Array(N * 4), cell = new Float32Array(N * 4), kinds = new Float32Array(K * 4);
  // (where the Milky Ways stand, as VERT tips them: their light lies on the clouds before them)
  const bands = [0, 1, 2, 3].map(() => new THREE.Vector3(0, -1, 0));
  if (more?.STARLIT) list.filter((o) => o.kind === 4).slice(0, 2).forEach((o, i) => {
    const mid = new THREE.Vector3(o.x, o.foot + o.w * 0.21, o.z).normalize(), right = new THREE.Vector3(-mid.z, 0, mid.x).normalize(), up = new THREE.Vector3().crossVectors(right, mid);
    bands[i].crossVectors(mid, right.multiplyScalar(0.643).addScaledVector(up, 0.766 * o.turn)).normalize(); bands[i + 2].copy(mid);
  });
  HOW.forEach((h, i) => kinds.set([0, h[0], h[1], h[2]], i * 4));
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = [place, size, cell].map((v, i) => { const at = new THREE.InstancedBufferAttribute(v, 4); g.setAttribute(['aPlace', 'aSize', 'aCell'][i], at); return at; });
  g.instanceCount = N;
  const U = { tA: { value: null }, tB: { value: null }, tC: { value: null }, uSun: { value: sun }, uTime: { value: 0 }, uGround: { value: 0 }, uIn: { value: 0 }, uFrom: { value: new THREE.Vector2() }, uKind: { value: kinds }, uGo: { value: new Float32Array(HOW.flatMap((h) => [h[3], h[4]])) }, uAmber: { value: 0.35 }, uTone: TONES, ...(STAR_CLOUDS && more?.STARLIT ? { ...STAR_PICS, uBand: { value: bands } } : {}) };
  const mat = new THREE.ShaderMaterial({ name, uniforms: U, defines: more || {}, vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false, toneMapped: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = name;
  mesh.frustumCulled = false;
  mesh.renderOrder = -101;                    // (behind the heaped clouds, over the sky)
  mesh.visible = false;
  mesh.userData.noOcc = true;
  haze.inAside(mesh, true);
  scene.add(mesh);
  let there = false, stood = false, was = 0;
  return {
    mesh, uniforms: U, count: N,
    get: (i) => kinds[i * 4], put(i, v) { kinds[i * 4] = Math.min(1, Math.max(0, v)); },
    // (the pictures are in: info says where each stands in them)
    ready(info) {
      list.forEach((o, i) => {
        const c = info.cells[o.cell], S = info.size, h = o.w * c[3] / c[2] * (HOW[o.kind][5] || 1);
        place.set([o.x, o.z, o.foot, o.kind + o.own], i * 4); size.set([o.w, h, o.km * 450, o.km * 1700], i * 4);
        cell.set([c[0] / S, c[1] / S, o.turn * c[2] / S, c[3] / S], i * 4);
      });
      for (const at of A) at.needsUpdate = true;
      there = true;
    },
    update(camera, elapsed, world) {
      let some = false; for (let i = 0; i < K; i++) if (kinds[i * 4] > 0.02) some = true;
      mesh.visible = there && some;
      const c = camera.position, dt = Math.min(0.1, Math.max(0, elapsed - was)); was = elapsed;
      if (!mesh.visible) return;
      // (they stand round where the page began: the city's middle, or near it)
      if (!stood && world?.ready?.(c.x, c.z)) { const h = world.heightAt(c.x, c.z); if (Number.isFinite(h)) { stood = true; U.uGround.value = h; U.uFrom.value.set(c.x, c.z); } }
      if (stood && U.uIn.value < 1) U.uIn.value = Math.min(1, U.uIn.value + dt / 5);      // (they come in over five seconds)
      U.uTime.value = elapsed % 40000;
    },
  };
}
