// The sky of a page with the new look (src/city.js NEW_SKY: every city's since 25 Dec 2026; Martin, 24 Dec 2026, for Helsinki:
// "more photorealistic and stunning, actually cloudy like real clouds ... in addition to the low clouds add medium clouds based on
// actual cloud type and heigths they are seen. Also high clouds can be revamped", and of the whole look "somthign between tartu and
// rapla ... exepctional pohtorealistc immersion, but still keepin a bit of an artsy-film like touch").
//
// The air first: a low sun's sky as film sees it, gold and peach towards the sun, rose and lilac away from it, a clear blue lilac
// overhead (`skyTone`, which the clouds of realclouds.js fade into by distance too). Over it two layers at the heights the WMO's
// atlas gives them, each a picture that repeats, seen in its true perspective from the ground on a round earth: cirrus 8.5 km up,
// threads of falling ice, and altocumulus 3.6 km up, flocks of small rounded heads, their light walked through their water for a
// sun at this height (tools/sky/layers.py). Five picture reads for a pixel of the sky and no noise worked out in it: less than the
// sky before took. The sun is the game's own big low one, its slits now thin bars of cloud lying across it.
//
// The uniforms have sky.js's names, so main.js sets both alike.
//
// In Estonia's cities (SKY_KEPT in src/city.js; Martin, the same day: "replace the clouds with the new clouds", "sky color remains the
// same in estonia") the clouds stand before the sky those cities have: its own lines for its colours, its stars and its sun
// (src/world/sky.js), and `skyTone`, which a far cloud fades into, is that sky's too.
import * as THREE from 'three';
import { DOF } from '../look.js';
import { SKY_KEPT } from '../city.js';
import { sunDirection, SKY_RAYS_GLSL, SKY_GRADIENT, SKY_SUN, SKY_STARS } from '../world/sky.js';
import { LOW, LOW_AT, LOW_SAT } from '../lowcloud.js';
import { TONES, TONES_GLSL } from './styles.js';
import { CURTAINS } from '../north/curtains.js';
import { STARS } from '../north/stars.js';
import { STAR_CLOUDS, STAR_PICS, STAR_GLSL, STAR_SKY_GLSL } from './starclouds.js';

// what the air looks like that way (d: a way out of the eye, s: the way to the sun), as the screen has it; warm: the look's amber
// (the colours are the style's, src/sky/styles.js: every material that has these lines takes `uTone: TONES`)
export const SKY_TONE = SKY_KEPT ? /* glsl */ `
${TONES_GLSL}
vec3 skyTone(vec3 d, vec3 uSun, float uAmber) {
  float h = d.y;
${SKY_GRADIENT}
  return col;
}` : /* glsl */ `
${TONES_GLSL}
vec3 skyTone(vec3 d, vec3 s, float warm) {
  float h = max(d.y, 0.0), mu = max(dot(d, s), 0.0);
  float c = 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(s.xz)), sunny = c * c;
  vec3 mid = mix(T_midA, T_midS, sunny), low = mix(T_lowA, T_lowS, sunny), hor = mix(T_horA, T_horS, sunny);
  warm *= T_fxB.x;
  low = mix(low, low * vec3(1.04, 1.0, 0.86), warm); hor = mix(hor, hor * vec3(1.03, 1.0, 0.84), warm);
  vec3 col = mix(hor, low, smoothstep(0.0, 0.13, h));
  col = mix(col, mid, smoothstep(0.05, 0.42, h));
  col = mix(col, T_zen, smoothstep(0.32, 1.0, h));
  float m2 = mu * mu, m8 = m2 * m2 * m2 * m2;
  return col + T_glow * (0.16 * m8 + 0.26 * m8 * m8 * m8 * m8);
}`;

// What a style may do to a cloud's painted colour (c; a: how solid it is there, mu: how near the sun it is seen): mother of pearl,
// the pastel bands of light bent in a thin cloud's droplets, strongest in its thin parts
export const CLOUD_ART = /* glsl */ `
vec3 cloudArt(vec3 c, float a, float mu) {
  if (T_fxB.y > 0.0) {
    vec3 bow = 0.5 + 0.5 * cos(6.2832 * (0.85 * a + 2.1 * mu * mu + vec3(0.02, 0.36, 0.64)));
    float m2 = mu * mu;
    c = mix(c, c * (0.80 + 0.46 * bow), T_fxB.y * (0.10 + 0.90 * a * (1.0 - 0.72 * a) * m2 * m2 * 2.0));
  }
  return c;
}`;

const VERT = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  vec4 p = modelViewMatrix * vec4(position, 0.0);
  gl_Position = projectionMatrix * vec4(p.xyz, 1.0);
  gl_Position.z = gl_Position.w;
}`;

// (the old sky's band of evening light over the tree line, peach and gold towards the sun, violet away from it: a good part of that sky's
// colour. Its two colours, its height and its amount as there (the look's `cloud`), its long streaks one read of the cirrus's threads where
// three steps of noise were. The way round is taken from the side where it does not jump, or a line would stand in the picture there)
const EVENING_BAND = /* glsl */ `  if (uCloud > 0.0 && uLay.z > 0.0 && h > 0.02 && h < 0.46) {
    float a = atan(d.z, d.x) * 0.15915494, b = fract(a), round = fwidth(a) <= fwidth(b) + 1e-6 ? a : b;
    float thread = texture2D(tM, vec2(2.0 * round + uTime * 0.00055, 2.3 * h - 0.05 * d.x), 1.0).r;
    float ts = max(dot(normalize(d.xz + 1e-5), sw), 0.0);
    float cover = (0.10 + 0.90 * smoothstep(0.10, 0.52, thread)) * smoothstep(0.02, 0.075, h) * (1.0 - smoothstep(0.2, 0.46, h)) * uCloud * uLay.z;
    vec3 lit = mix(mix(vec3(0.46, 0.27, 0.62), vec3(0.62, 0.34, 0.46), uAmber), mix(vec3(1.0, 0.6, 0.47), vec3(1.0, 0.66, 0.34), uAmber), ts * ts) + vec3(0.3, 0.2, 0.05) * pow(ts, 10.0);
    col = mix(col, lit, min(1.0, cover) * 0.8);
  }
`;

// (Riga's clouds of stars stand behind everything else of the night, dimmer round the sun)
const STAR_NIGHT = STAR_CLOUDS ? `  if (T_fxA.x > 2.0 && uStars > 0.0 && h > 0.02) col += starsOn() * starClouds(d, h) * (1.0 - 0.80 * smoothstep(0.86, 0.985, mu));
` : '';
const NIGHT = /* glsl */ `  // (northern lights and stars, behind every cloud: nothing of either is worked out for a style without them)
  vec3 north = vec3(0.0);
  if (T_fxA.z > 0.0 && h > 0.0) { vec3 l = northernLights(d) * T_fxA.z; north = 0.80 * (1.0 - exp(-1.05 * l)); col = col * (1.0 - 0.35 * min(l.g, 1.0)) + north; }
  if (T_fxA.x > 0.0 && (T_fxA.z > 0.5 || T_fxA.x > 1.5) && uEnv < 0.5 && h > 0.04) {
    // (under northern lights, and where a style has twice the stars, 2, a sky's whole night: src/north/stars.js. Fewer near the horizon's haze, before a bright curtain and round the moon)
    col += northStars(d) * min(T_fxA.x, 1.0) * smoothstep(0.04, 0.34, h) * (1.0 - 0.8 * smoothstep(0.10, 0.60, col.g)) * (1.0 - 0.75 * smoothstep(0.90, 0.99, mu));
  } else if (T_fxA.x > 0.0 && uEnv < 0.5 && h > 0.10) {
    vec2 uv = vec2(atan(d.z, d.x) * 60.0, asin(h) * 60.0), cell = floor(uv);
    float r = hash(cell);
    if (r > 0.93) {
      vec2 o = vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5, q = fract(uv) - 0.5 - o * 0.6;
      q.x *= sqrt(1.0 - h * h);
      col += vec3(0.9, 0.88, 1.0) * smoothstep(0.085, 0.0, length(q)) * smoothstep(0.10, 0.45, h) * (0.45 + 0.55 * fract(r * 91.7)) * (0.75 + 0.25 * sin(uTime * 1.6 + r * 400.0)) * T_fxA.x;
    }
  }
`;
// (the great white sun of Riga's galaxy skies, told by its size: rose at its foot, over a pale blush into a white that cools a little at its top, and
// a touch darker towards its rim, as a real one is. Martin, 30 Dec 2026, out of four drafts: "White to rose")
const WHITE_SUN = STAR_CLOUDS ? `    if (T_fxA.y > 1.0) {
      vec3 w = mix(vec3(0.84, 0.54, 0.72), vec3(0.86, 0.70, 0.80), smoothstep(-0.95, -0.30, y));
      w = mix(mix(w, vec3(0.86, 0.84, 0.84), smoothstep(-0.30, 0.45, y)), vec3(0.84, 0.87, 0.88), smoothstep(0.45, 0.95, y));
      sunCol = mix(sunCol, w * (1.0 - 0.08 * smoothstep(0.55, 1.0, ang / R)), min(1.0, 4.0 * (T_fxA.y - 1.0)));
    }
` : '';
// (and its rim and slits are as sharp as the picture is, one dot wide whatever its size; the slits run straight across the disc, not round the sky
// at one height. Martin, 2 Jan 2027: "a more sharper vaporave moon". Riga's alone: elsewhere the rim is 8 % of the disc, a soft evening sun's)
const SHARP = STAR_CLOUDS ? {
  dot: '  float sunPx = clamp(0.75 * length(vec2(dFdx(ang), dFdy(ang))) / R, 0.001, 0.05);\n',
  y: '(d.y * sqrt(1.0 - uSun.y * uSun.y) - dot(d.xz, sw) * uSun.y) / R',
  rim: 'smoothstep(R * (1.0 - 2.0 * sunPx), R, ang)',
  slit: 'smoothstep(w - 5.2 * sunPx, w + 5.2 * sunPx, b) * (1.0 - smoothstep(1.0 - 10.4 * sunPx, 1.0, b))',
} : { dot: '', y: '(d.y - uSun.y) / R', rim: 'smoothstep(R * 0.93, R * 1.01, ang)', slit: 'smoothstep(w - 0.05, w + 0.05, b) * (1.0 - smoothstep(0.95, 1.0, b))' };
const SUN = /* glsl */ `  float ang = acos(clamp(dot(d, uSun), -1.0, 1.0)), R = 0.088 * max(1.0, T_fxA.y);      // (slits over 1: a sun that much larger)
${SHARP.dot}  if (ang < R * 3.2) {
    float y = ${SHARP.y};
    vec3 sunCol = mix(T_discL, T_discH, smoothstep(-0.95, 0.55, y));
${WHITE_SUN}    float disc = (1.0 - ${SHARP.rim}) * (1.0 + min(T_fxC.x, 0.0)), bar = 1.0;
    if (y < 0.25 && uLay.w < 0.5 && T_fxC.x + T_fxB.z < 0.5) {
      float k = (0.25 - y) / 1.25, wob = texture2D(tM, vec2(dot(d.xz, vec2(-sw.y, sw.x)) * 1.7, y * 0.09)).r;
      bar = 1.0 - 0.85 * smoothstep(0.42, 0.62 + 0.2 * (1.0 - k), abs(fract(k * 4.6 + 0.35 * wob) - 0.5) + 0.30 * k) * smoothstep(0.0, 0.25, k);
    }
    // (the old sky's: straight slits, wider towards its foot)
    if (T_fxA.y > 0.0 && uEnv < 0.5) {
      float k = max(0.15 - y, 0.0) / 1.15, b = fract(k * 6.0 - 0.15), w = 0.18 + 0.38 * k;
      bar = mix(bar, y < 0.15 ? ${SHARP.slit} : 1.0, min(T_fxA.y, 1.0));
    }
    // (the moon: its own face, the seas, the highlands and the hills as they are, tools/sky/moon.py: how light its ground is and how warm
    // that grey. Even until the picture is there. The light ground stands a little under what the picture can show, or its craters burn out)
    if (T_fxC.x > 0.0) {
      vec2 q = vec2(dot(d.xz, vec2(-sw.y, sw.x)), dot(d.xz, sw) * uSun.y - d.y * sqrt(1.0 - uSun.y * uSun.y)) * (0.4825 / R);
      vec2 f = texture2D(tN, q + 0.5).rg;
      sunCol *= max(vec3(0.0), 1.0 + T_fxC.x * uFace.x * uFace.y * (1.13 * f.r * (1.0 + (f.g - 0.5) * vec3(0.8, 0.1, -0.8)) - 1.0));
    }
    disc *= bar * (1.0 - 0.8 * veil); sunCol *= 1.22;
    // (the northern lights hang before the moon, 100 km up and more. Their light simply added makes so bright a disc pale and no more, so
    // the disc takes a curtain's colour where one is, its folds and rays with it, fading out towards its foot: northVeil in curtains.js)
    if (northVeil.a > 0.001) {
      vec3 hue = northVeil.rgb / northVeil.a; hue /= max(hue.r, max(hue.g, hue.b));
      float much = 1.0 - exp(-7.0 * northVeil.a * T_fxA.z);
      sunCol = sunCol * mix(vec3(1.0), mix(hue, vec3(0.30, 0.90, 0.86), 0.5), min(1.0, 0.58 * uFace.z * much)) + 0.10 * uFace.z * much * hue;
    }
    col = mix(col, sunCol, disc);
    float r = ang / R, halo = exp(-1.6 * max(r - 0.9, 0.0));
    col += T_halo * 0.34 * halo * (1.0 - disc) * (1.0 - 0.5 * veil);
  }
  // (the moon under northern lights: its light in the air reaches further than a sun's glow does here, the ring of ice round it stands in it)
  if (T_fxA.z > 0.5) col += T_halo * 0.15 * exp(-3.4 * ang) * smoothstep(R, R * 1.6, ang) * (1.0 - 0.5 * veil);
`;

const FRAG = /* glsl */ `
precision highp float;
varying vec3 vDir;
uniform vec3 uSun;
uniform float uTime, uEnv, uAmber, uCloud${SKY_KEPT ? '' : ', uStarPx'};
uniform vec2 uDof;
uniform sampler2D tL, tM;      // the layers: how solid the altocumulus and the sun's light on it; the cirrus and the sky's light on the altocumulus
uniform sampler2D tN;          // the moon's face (0 until it is wanted and there: uFace.x), how strongly it shows (y), and the northern lights before it (z)
uniform vec3 uFace;
uniform vec4 uLay;             // how much altocumulus, how much cirrus, how far both have come in (0 until the pictures are there), a phone's 1
${SKY_TONE}
${CLOUD_ART}
${SKY_RAYS_GLSL}
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
${STAR_CLOUDS ? STAR_GLSL + STAR_SKY_GLSL + CURTAINS + STARS.replace('return pale +', 'return pale * (1.0 - starsOn()) +') : SKY_KEPT ? '' : CURTAINS + STARS}// how far a way that climbs by y goes to a layer h km up over a round earth (km)
float sizeOf(float w) { return max(0.0, log2(w * float(textureSize(tL, 0).x))); }      // (which smaller copy of a picture has a dot as wide as w of it)
float reach(float y, float h) { float b = 6371.0 * y; return sqrt(b * b + 12742.0 * h + h * h) - b; }

void main() {
  vec3 d = normalize(vDir);
  float h = d.y, mu = max(dot(d, uSun), 0.0);
  vec3 col = skyTone(d, uSun, uAmber);
  vec2 sw = normalize(uSun.xz);
${SKY_KEPT ? SKY_STARS + EVENING_BAND : NIGHT + STAR_NIGHT}  float veil = 0.0;            // (how much stands before the sun)
  if (h > 0.012 && uLay.z > 0.0) {
    // (what is read blurred on purpose is read at a size worked out here, by how wide a pixel is up there, not by the card's own way of reading along a
    // slant: that took up to eight looks for each of these, and they were half of what the sky costs, itself a tenth of a frame. 28 Dec 2026)
    float px = length(dFdx(d));
    // cirrus: 8.5 km up, a square of 24 km, read twice at sizes that never fall together, so no square is seen again
    float t = reach(h, 8.5);
    vec2 p = d.xz * t + vec2(uTime * 0.012, uTime * 0.004);
    float ice = texture2D(tM, p * 0.0417).r * (0.25 + 1.5 * textureLod(tM, p * 0.0113 + 0.37, sizeOf(t * px * 0.0113) + 4.0).r);      // (a blurred second read: where there is more of it)
    ice = clamp(ice * ice * 0.80, 0.0, 1.0) * T_fxC.z * uLay.y * uLay.z * smoothstep(0.012, 0.10, h);
    float fw = mu * mu * mu; fw *= fw;
    vec3 lit = mix(T_ciA, T_ciS, 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), sw));
    col = mix(col, lit + T_ciG * fw, min(0.72, ice * (0.60 + 0.5 * fw)));
    // altocumulus: 3.6 km up, a square of 5 km turned so that its light comes from where the sun stands; in flocks: a broad
    // slow read of its own cover says where they are
    t = reach(h, 3.6);
    p = d.xz * t + vec2(uTime * 0.009, uTime * 0.002);
    vec2 q = vec2(dot(p, sw), dot(p, vec2(-sw.y, sw.x))) * 0.2;
    float flock = textureLod(tL, q * 0.105 + 0.21, sizeOf(t * px * 0.021) + 3.0).r;
    float some = smoothstep(0.86 - 0.62 * uLay.x, 1.30 - 0.62 * uLay.x, flock + 0.16), hole = 9.0;
    // (a fallstreak hole, cavum: where the layer's drops froze and fell out of it, 6 km off to the sun's right; the layer is whole round it)
    vec2 in0 = vec2(0.0);
    if (T_fxD.y > 0.0) {
      vec2 to = sw * 0.36 + vec2(-sw.y, sw.x) * 0.93;
      in0 = d.xz * t - 6.2 * to; in0 = vec2(dot(in0, vec2(-to.y, to.x)) / 1.9, dot(in0, to) / 2.3);
      hole = length(in0) + 9.0 * (1.0 - T_fxD.y);
      some = max(some, 0.9 * smoothstep(3.4, 1.5, hole));
    }
    if (some > 0.0) {
      vec2 a = texture2D(tL, q).rg;
      // (a thin milk between the heads, more of it high up where each is seen large, and light from one to the next)
      vec2 wide = textureLod(tL, q, sizeOf(t * px * 0.2) + 3.0).rg;
      a = mix(a, wide, 0.50 + 0.20 * smoothstep(0.15, 0.55, h));
      a.x = 1.0 - (1.0 - a.x) * (1.0 - 0.55 * wide.x * wide.x);
      // (a thin sheet of it all round the hole, so that it is seen as one)
      if (hole < 3.6) a = mix(a, vec2(1.0 - 0.40 * (1.0 - a.x), mix(0.74, a.y, min(1.0, 2.0 * a.x))), 0.85 * smoothstep(3.6, 1.7, hole));
      if (hole < 1.6) a *= smoothstep(0.86, 1.06, hole + 0.22 * (a.x - 0.5));
      float sky = textureLod(tM, q, sizeOf(t * px * 0.2) + 1.0).g, solid = a.x * some * uLay.z * T_fxC.y * smoothstep(0.02, 0.09, h);
      float thin = 1.0 - a.x * a.x, f4 = mu * mu * mu * mu;
      vec3 c = T_acSun * a.y * a.y * (0.75 + 2.4 * f4 * thin) + mix(T_acA, T_acS, 0.25 + 0.5 * f4) * sky * sky + T_acB;
      c = cloudArt(pow(1.0 - exp(-1.3 * c), vec3(0.4545)), wide.x, mu);
      c = mix(c, col, 1.0 - exp(-t * 0.022));          // (the air between)
      col = mix(col, c, 0.78 * solid);
      veil = solid;
      // (and the ice that fell out of it, a wisp hanging in its middle, drawn out along the wind)
      if (hole < 1.0) {
        float up = in0.y - 0.22 * in0.x * in0.x + 0.05, fall = texture2D(tM, vec2(in0.x * 0.045 + 0.31, up * 0.16 + 0.12)).r, body = exp(-3.0 * in0.x * in0.x - 9.0 * up * up * (1.0 + 1.2 * in0.x)) * (0.15 + 1.5 * fall);
        col = mix(col, mix(T_ciA, T_ciS, 0.5) + T_ciG * 0.4, min(0.62, body) * smoothstep(1.0, 0.7, hole) * uLay.z);
      }
    }
  }
  // (what thin ice before the sun makes of its light: the ring 22 degrees round it, red inside, and the two false suns on it as high as the sun)
  if (T_fxD.x > 0.0 && mu > 0.80) {
    float at = acos(min(mu, 1.0)), lvl = (d.y - uSun.y) / 0.026;
    vec3 k = (at - vec3(0.383, 0.390, 0.397)) / 0.019, ring = exp(-k * k) + 0.18 * exp(-max(at - 0.39, 0.0) * 14.0) * step(0.39, at);
    vec3 j = (at - vec3(0.394, 0.401, 0.410)) / 0.020, dog = (exp(-j * j) + 0.40 * exp(-max(at - 0.41, 0.0) * 22.0) * smoothstep(0.38, 0.43, at)) * exp(-lvl * lvl);
    col += T_fxD.x * (0.055 * ring * T_ciS + 0.42 * dog * T_discH) * (1.0 - 0.85 * veil) * smoothstep(0.0, 0.08, h);
  }
  // the sun: big and low, as a long lens has it, gold above and rose below, with thin bars of cloud across its lower half
${SKY_KEPT ? SKY_SUN.replace('sunCol * 1.25, disc * slit)', 'sunCol * 1.25, disc * slit * (1.0 - 0.8 * veil))').replace('0.6) * 0.35', '0.6) * 0.35 * (1.0 - 0.5 * veil)') : SUN}  // below the horizon: dark haze so the edge of the world never shows
  col = mix(col, T_under, smoothstep(0.0, -0.08, h));
  #ifdef FSKY
  if (fsSky.x > 0.0 && uEnv < 0.5) col = skyRays(col, d);
  #endif
  // (the alpha: how near, for the lens blur while the frame is drawn with it, src/look.js's DOF; 1 otherwise)
  // (0.45 and not 0: a sky and its clouds a little out of focus, not half gone in the lens blur and its grain)
  gl_FragColor = vec4(col, 1.0 - 0.55 * uDof.x);
}`;

const CLEAR = (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })();
// (one set for every sky of the page: the frame's and the one the cars' paint begins with)
export const LAYERS = { tL: { value: CLEAR }, tM: { value: CLEAR }, tN: { value: CLEAR }, uFace: { value: new THREE.Vector3(0, 1, 1) }, uLay: { value: SKY_KEPT ? new THREE.Vector4(0.86, 1.0, 0, 0) : new THREE.Vector4(0.62, 0.75, 0, 0) } };

// (how many radians one of the frame's pixels is, for the stars: src/main.js says it, src/north/index.js)
export const STAR_PX = { value: 0.0011 };
// (Estonia's evening band by itself, with no line of a look: the old sky's own share of it, src/world/sky.js)
export function createRealSky({ amber = 0, rays = false, clouds = false, cloud = SKY_KEPT ? 0.7 : 1 } = {}) {
  const mat = new THREE.ShaderMaterial({
    name: 'real sky', vertexShader: VERT, fragmentShader: FRAG, defines: rays ? { FSKY: '' } : {},
    uniforms: { uSun: { value: sunDirection() }, uTime: { value: 0 }, uEnv: { value: 0 }, uStarPx: STAR_PX, uCloud: { value: clouds ? cloud : 0 }, uAmber: { value: amber }, uDof: { value: DOF }, lowCloud: { value: LOW }, lowAt: { value: LOW_AT }, lowSat: LOW_SAT, fsSky: { value: new THREE.Vector4() }, fsCol: { value: new THREE.Color() }, fsPatch: { value: { x: 0, y: 0, z: 0 } }, fsMat: { value: new THREE.Matrix4() }, fsMap: { value: null }, uTone: TONES, ...LAYERS, ...(STAR_CLOUDS ? STAR_PICS : {}) },
    side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false, toneMapped: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;
  return mesh;
}
