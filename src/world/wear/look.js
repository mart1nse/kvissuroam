// How a street's wear is drawn (Martin, 26 Dec 2026: "some heavy used street lanes have more of a double track look, also a bit perhaps worn into lower than the
// other part of the street ... creating some 'waviness'"; src/world/roadwear.js lays the pieces, src/world/wear/shape.js makes them).
//   trackMaterial()     the lanes' two tracks, the stopping zones, the oil and the strips over laid pipes: it multiplies the road that is there, so its stones, its
//                       shade and its own colour stay. The tracks are sunk: one side of each leans to the sun and one away, their depth goes up and down in a soft
//                       wave, and seen flat along the road what is polished throws the light back. No picture of its own: the tarmac's wear (src/world/asphalt.js)
//                       drawn out along the lane
//   waterMaterial()     the same ribbons with water standing in the tracks (Riga after rain): it says how wet they are in the frame's alpha, by which the wet
//                       street's mirror and the lamps' streaks lie on it (src/wetalpha.js), and mirrors the sky by itself where that pass is not (a phone)
//   markMaterial(pics)  cracks sealed with tar and broken edges, out of one picture made in Blender (tools/bake/blender/roadwear.py; markPictures fetches it)
// The road's paint, rubbed thin where the wheels pass, is src/world/wear/paint.js's.
import * as THREE from 'three';
import { sunDirection } from '../sky.js';
import { DAMP, gravelPile } from '../terrain.js';
import { slopeLift } from '../tln/multiply.js';
import { ENV_FADE } from '../../reflect.js';
import { DRY, DRY_GLSL, WETA } from '../../wetalpha.js';
import { WEAR_M } from '../asphalt.js';
import { HALF, RIPPLE, WAVE } from './shape.js';

// the sliders' figures (src/tune.js: ROAD WEAR, WORN PAINT): how strongly the tracks show, how much of the paint is gone; and how far off the tracks and the marks go, m
export const WEAR = { road: { value: 1 }, paint: { value: 1 }, far: { value: new THREE.Vector2(85, 135) }, near: { value: new THREE.Vector2(45, 75) }, water: { value: 0.85 } };
const SUN = { value: sunDirection() }, PILE = { value: null };
const f = (v) => v.toFixed(4), TURN = (m) => f(Math.PI * 2 / m);
// a lane's sections, the same as the wheels feel (feelAt in shape.js): how deep across (x) and how it changes along (y)
const LANE = /* glsl */ `
float wvAt(float s) { return 0.6 * sin(s * ${TURN(WAVE[0])}) + 0.4 * sin(s * ${TURN(WAVE[1])} + 1.0); }
float trackAt(float x, float wide) { float e = (abs(x) - ${f(HALF)}) / wide; return exp(-e * e); }
// water stands where a track is deepest, in lengths of some metres, and fills the stones' gaps first (top: how proud a stone stands); rain: how much has fallen
float waterAt(float deep, float a, float b, float top, float rain) { return smoothstep(0.0, 0.05, deep + 0.75 * (a - 0.5) + 0.3 * (b - 0.5) - 0.12 * top - 0.67 + 0.2 * min(rain, 1.5)); }
`;

const VERT = (water) => /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute vec4 aW, aD;
varying vec2 vS;
varying vec4 vW;
varying vec3 vK, vP;
void main() {
  vS = uv; vW = aW; vK = aD.xyz;
  vec4 at = modelMatrix * vec4(position, 1.0);
  vP = at.xyz;
  vec4 mvPosition = viewMatrix * at;
  #include <fog_vertex>
${slopeLift(water ? 0.07 : 0.06)}  gl_Position = projectionMatrix * mvPosition;
}`;

const FRAG = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
precision highp sampler2DArray;
uniform sampler2DArray uPile;
uniform vec3 uSunDir;
uniform vec2 uThin, uFar;
uniform float uAmount, uRain;
varying vec2 vS;
varying vec4 vW;
varying vec3 vK, vP;
${LANE}
${DRY_GLSL}
void main() {
  vec3 look = cameraPosition - vP;
  float far = length(look), fc = 1.0;
  look /= far;
  float there = 1.0 - smoothstep(uFar.x, uFar.y, far);
  if (there <= 0.0) discard;
  vec2 way = normalize(vK.xy);
  vec3 warm = vec3(0.0);
  if (vK.z < 0.5) {
    float x = vS.x, s = vS.y, w = vW.x, foot = max(length(dFdx(vS)), length(dFdy(vS)));
    // (drawn out along the lane: streaks a hand wide and metres long, and spots at their own size)
    vec4 long1 = texture(uPile, vec3(x / 1.9, s / 24.0, 2.0)), long2 = texture(uPile, vec3(x / 2.4 + 0.37, s / 72.0 + 0.2, 2.0));
    vec4 spots = texture(uPile, vec3((vP.xz) / ${f(WEAR_M * 0.34)}, 2.0));
    x += 0.045 * sin(s * ${TURN(WAVE[2])});
    float wide = 0.2 + 0.05 * w, p = trackAt(x, wide), wv = wvAt(s);
    float streak = clamp(0.5 + 1.5 * (long1.a - 0.5) + 1.3 * (long2.a - 0.5), 0.0, 1.0);
    float deep = w * p * (1.0 + 0.42 * wv);
    // (rubbed dark and closed; the crown between the tracks keeps its stones and its dust, a touch paler)
    fc -= deep * (0.085 + 0.2 * streak + 0.22 * (spots.a - 0.5)) + 0.04 * w * p * long1.g;
    fc += 0.045 * w * exp(-x * x * 9.0) * (0.4 + streak);
    // which way the track's sides lean, and its wave (as if some three times as deep as it is, or the low sun alone would show it)
    float e = (abs(x) - ${f(HALF)}) / (wide * wide), lean = 2.0 * e * p * sign(x) * w * 0.036, tilt = -w * p * 0.036 * 0.42 * (0.6 * ${TURN(WAVE[0])} * cos(s * ${TURN(WAVE[0])}) + 0.4 * ${TURN(WAVE[1])} * cos(s * ${TURN(WAVE[1])} + 1.0));
    // the stopping zone: rubber laid down, the stones closed, ripples pushed up by the braking
    float st = vW.y;
    if (st > 0.004) {
      float band = 1.0 - smoothstep(0.95, 1.4, abs(x)), r = s * ${TURN(RIPPLE)} + 1.6 * (long1.a - 0.5) + 0.5 * sin(x * 2.1), fine = 1.0 - smoothstep(0.12, 0.34, foot);
      float rub = clamp(0.35 + 1.9 * (long1.a - 0.5) + 1.1 * (long2.g - 0.35), 0.0, 1.0);
      fc -= st * band * (0.05 + 0.05 * streak) + st * p * 0.18 * rub;
      fc *= 1.0 + st * band * fine * 0.075 * sin(r);
      tilt += st * band * fine * 0.05 * cos(r);
      deep = max(deep, st * band * 0.75);
    }
    if (uRain > 0.0 && deep > 0.1) { float rk = uRain * (1.0 - 0.8 * dryHere(vP.xz)); fc -= 0.3 * min(1.0, rk) * waterAt(deep, long2.a, long1.a, spots.a, rk); }
    vec3 sun = uSunDir;
    vec2 to = vec2(dot(sun.xz, vec2(-way.y, way.x)), dot(sun.xz, way));
    fc *= clamp(1.0 + 1.35 * (lean * to.x + tilt * to.y) / max(0.25, sun.y), 0.8, 1.26);
    // the oil that drips between them: a stripe, and drops
    float o = vW.z;
    if (o > 0.004) {
      float mid = exp(-x * x * 13.0), drop = smoothstep(0.6, 1.0, spots.g * long1.a * 1.7) * exp(-x * x * 7.0);
      fc *= 1.0 - o * (0.27 * mid * (0.55 + 0.9 * long1.a) + 0.2 * drop);
    }
    // polished: seen flat it gives the sky and the low sun back
    float flat_ = 1.0 - max(look.y, 0.0), low = flat_ * flat_ * flat_, face = max(0.0, dot(normalize(look.xz + 1e-4), -normalize(sun.xz)));
    fc += deep * low * (0.05 + 0.34 * face * face * face * face) * (0.75 + 0.5 * streak);
    fc = 1.0 + (fc - 1.0) * uAmount;
  } else {
    // a strip laid anew: darker or paler than the road beside it, a joint of tar along both sides
    float half_ = vW.x * 2.55, tone = vW.y, end = smoothstep(0.0, 0.12, vW.z), in_ = half_ - abs(vS.x), px = max(0.006, 0.8 * fwidth(vS.x));
    vec4 a = texture(uPile, vec3(vP.xz / ${f(WEAR_M * 1.3)}, 2.0));
    float body = smoothstep(-px, px, in_), joint = (1.0 - smoothstep(0.012, 0.03 + px, abs(in_ + 0.012 * (a.r - 0.5)))) * (1.0 - smoothstep(uThin.x, uThin.y, far));
    fc = mix(1.0, 0.66 + 0.26 * tone + 0.22 * (a.a - 0.5), body * end);
    fc *= 1.0 - 0.5 * joint * end * (0.6 + 0.6 * a.a);
    fc = 1.0 + (fc - 1.0) * min(1.0, uAmount);
  }
  fc = mix(1.0, fc, there);
  #ifdef USE_FOG
    fc = mix(fc, 1.0, smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  // (out = src * dst + dst * (1 - src alpha): src/world/tln/multiply.js)
  float al = clamp(1.0 - fc, 0.0, 1.0);
  gl_FragColor = vec4(vec3(clamp(fc - 1.0 + al, 0.0, 1.0)), al);
}`;
const FLAT = { fog: true, transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 };
const KEEP_ALPHA = { blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
let track = null, water = null;
export function trackMaterial(thin) {
  if (track) return track;
  PILE.value = gravelPile();
  return (track = new THREE.ShaderMaterial({
    name: 'road wear', vertexShader: VERT(false), fragmentShader: FRAG, ...FLAT,
    uniforms: Object.assign(THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), { uPile: PILE, uSunDir: SUN, uThin: thin, uFar: WEAR.far, uAmount: WEAR.road, uRain: DAMP.rain, uDry: DRY }),
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor, ...KEEP_ALPHA,
  }));
}

// ------------------------------------------------------------------ water in the tracks (Riga)
// (how wet a point is, in the frame's alpha, the lesser of what is there and this: standing water is a clear mirror, src/wetmirror.js. Where that pass is not
// drawn, on a phone and the lower levels, the picture round the car lies on it here)
const WATER = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
precision highp sampler2DArray;
uniform sampler2DArray uPile;
uniform samplerCube uEnv, uEnvWas;
uniform vec2 uFar, uWetA;
uniform float uAmount, uRain, uFade, uGain;
varying vec2 vS;
varying vec4 vW;
varying vec3 vK, vP;
${LANE}
${DRY_GLSL}
void main() {
  if (vK.z > 0.5 || vW.x < 0.1 || uRain <= 0.0) discard;
  vec3 look = cameraPosition - vP;
  float far = length(look), x = vS.x, s = vS.y, there = 1.0 - smoothstep(uFar.x, uFar.y, far);
  if (there <= 0.0) discard;
  look /= far;
  float b = texture(uPile, vec3(x / 1.9, s / 24.0, 2.0)).a, a = texture(uPile, vec3(x / 2.4 + 0.37, s / 72.0 + 0.2, 2.0)).a, top = texture(uPile, vec3(vP.xz / ${f(WEAR_M * 0.34)}, 2.0)).a;
  x += 0.045 * sin(s * ${TURN(WAVE[2])});
  float deep = vW.x * trackAt(x, 0.2 + 0.05 * vW.x) * (1.0 + 0.42 * wvAt(s));
  float wet = waterAt(deep, a, b, top, uRain * (1.0 - 0.8 * dryHere(vP.xz))) * min(1.0, uAmount) * there;
  if (wet < 0.01) discard;
  vec3 c = vec3(0.0);
  if (uWetA.y < 0.5) {
    float e = 1.0 - clamp(look.y, 0.0, 1.0);
    vec3 r = reflect(-look, vec3(0.0, 1.0, 0.0));
    c = textureLod(uEnv, r, 1.0).rgb;
    if (uFade < 0.999) c = mix(textureLod(uEnvWas, r, 1.0).rgb, c, uFade);
    c *= uGain * wet * (0.03 + 0.72 * e * e * e * e);
  }
  float air = 1.0;
  #ifdef USE_FOG
    air = 1.0 - min(1.0, 1.15 * smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  gl_FragColor = vec4(c * air, 1.0);
  #include <colorspace_fragment>
  gl_FragColor.a = uWetA.x > 0.0 ? 1.0 - 0.96 * wet * air : 1.0;
}`;
export function waterMaterial() {
  if (water) return water;
  PILE.value = gravelPile();
  return (water = new THREE.ShaderMaterial({
    name: 'road wear, water', vertexShader: VERT(true), fragmentShader: WATER, ...FLAT, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    uniforms: Object.assign(THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), { uPile: PILE, uFar: WEAR.far, uAmount: WEAR.water, uRain: DAMP.rain, uDry: DRY, uWetA: WETA, uEnv: DAMP.env, uEnvWas: ENV_FADE.prev, uFade: ENV_FADE.k, uGain: DAMP.gain }),
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquationAlpha: THREE.MinEquation, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor,
  }));
}

// ------------------------------------------------------------------ cracks and broken edges
const DIR = `${import.meta.env.BASE_URL}data/roads/wear`;
let asked = null;
/** The picture (colour and rank; computers its relief and gloss too): { map, relief }, or null. */
export function markPictures(phone) {
  const get = (end, srgb) => fetch(DIR + end).then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then((b) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).then((im) => {
    const t = new THREE.Texture(im);
    t.name = `road wear${end}`; t.flipY = false; t.wrapS = THREE.RepeatWrapping; t.anisotropy = phone ? 4 : 8; t.needsUpdate = true;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
  return (asked ||= Promise.all([get(phone ? '-s.webp' : '.webp', true), phone ? null : get('-n.webp', false)]).then(([map, relief]) => ({ map, relief })).catch((e) => { console.warn(`road wear's picture: ${e.message}`); return null; }));
}
// (relief: how it leans along and across the row in red and green, how rough in blue)
const MARK = [
  ['#include <common>', '#include <common>\nuniform vec2 uMarkFar;\nuniform float uMarkWet, uMarkOn;'],
  // (the picture's cover is how surely a point shows: a stretch that is a little broken has the widest cracks and the nearest stones alone)
  ['#include <color_fragment>', `{ float s = vColor.a * min(1.0, uMarkOn); diffuseColor.rgb *= vColor.rgb * (1.0 - 0.42 * min(1.0, uMarkWet));
    diffuseColor.a = smoothstep(1.0 - s, 1.25 - 0.85 * s, diffuseColor.a) * (1.0 - smoothstep(uMarkFar.x, uMarkFar.y, length(vViewPosition))); }`],
];
const RELIEF = [
  ['#include <roughnessmap_fragment>', 'vec4 mk = texture2D(normalMap, vNormalMapUv);\n  float roughnessFactor = roughness * mk.b * (1.0 - 0.45 * min(1.0, uMarkWet));'],
  ['#include <normal_fragment_maps>', 'vec3 mapN = vec3((mk.xy * 2.0 - 1.0) * normalScale, 0.0);\n  mapN.z = sqrt(max(0.04, 1.0 - dot(mapN.xy, mapN.xy)));\n  normal = normalize(tbn * mapN);'],
];
let mark = null;
export function markMaterial({ map, relief }) {
  if (mark) return mark;
  const o = { map, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, ...KEEP_ALPHA };
  mark = relief ? new THREE.MeshStandardMaterial({ ...o, normalMap: relief, roughness: 1, metalness: 0 }) : new THREE.MeshLambertMaterial(o);
  mark.name = 'road marks';
  mark.onBeforeCompile = function (sh, r) {
    Object.getPrototypeOf(this).onBeforeCompile?.call(this, sh, r);
    sh.uniforms.uMarkFar = WEAR.near; sh.uniforms.uMarkWet = DAMP.rain; sh.uniforms.uMarkOn = WEAR.road;
    for (const [a, b] of relief ? [...MARK, ...RELIEF] : MARK) { if (!sh.fragmentShader.includes(a)) console.warn('road marks: no', a); sh.fragmentShader = sh.fragmentShader.replace(a, b); }
  };
  mark.customProgramCacheKey = () => 'road marks';
  mark.userData.notCar = true; mark.userData.shared = true; mark.userData.pastel = true;
  return mark;
}
