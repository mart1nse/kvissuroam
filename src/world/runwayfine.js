// The runway the drag strip at Ülenurme is laid on, made anew in Blender (Martin, 28 Dec 2026: "perhaps revamp ülenurma drag strip tarmac its lines
// and other items with blender and make it a notch nicer"): crushed stone rolled into tar, the paver's lanes with their poured joints, cracks and stains,
// the rubber of the launches, and white paint that has worn off the stones' tops. All of it is three pictures (tools/tartu/blender/runway.py) read by one
// text of a program, for the tarmac and, with PAINT, for whatever is painted on it: so a stone, a crack and the rubber go on from the tarmac over a line.
//
//   const fine = yield* runwaySteps()  in a queued build: waits for the pictures, false if they did not come
//   runwayTarmac(), paintMesh(pos, ink) the material, and painted strips whose corners know how far they are from their sides (`ink`), so the edges are
//                                      chipped, and smooth far off
//
// Everything goes by the place on the map, so shapes need no picture places. Tartu's new look alone (TOOME_PREVIEW; `?runway=0` as before); the plain one is
// what stands there with ?blender=0, on a weak computer, or should a picture not come. Only for the eye: heights, surfaces and grip are the old ones'.
import * as THREE from 'three';
import { TOOME_PREVIEW, DATA } from '../city.js';
import { TOUCH } from '../touch.js';
import { jobs } from '../jobs.js';
import { SHEEN, SHEEN_RICH, DAMP } from './terrain.js';
import { ENV_FADE } from '../reflect.js';

export const RUNWAY_FINE = TOOME_PREVIEW && !(typeof location !== 'undefined' && /[?&]runway=0/.test(location.search));
// (as tools/tartu/blender/runway.py has them: m a picture is wide, where the rubber's begins)
const TILE = 1.5, ACROSS = 32, LONG = 64, RD0 = -28, RLONG = 384, RWIDE = 20;
const PICS = [[TOUCH ? 'runway-stones-s' : 'runway-stones', THREE.RGBAFormat, true], ['runway-wear', THREE.RGBAFormat, true], ['runway-rubber', THREE.RedFormat, false]];
let asked = null, mats = null;

export function askRunway() {
  if (asked) return;
  asked = { left: PICS.length, bad: false, tex: [] };
  PICS.forEach(([name, format, tiles], i) => fetch(`${DATA}tartu/${name}.webp`)
    .then((r) => { if (!r.ok) throw new Error(`${name} ${r.status}`); return r.blob(); })
    .then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))
    .then((bmp) => {
      const t = new THREE.Texture(bmp);
      t.name = name; t.format = format; t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.premultiplyAlpha = false; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = TOUCH ? 4 : 8;
      t.wrapS = t.wrapT = tiles ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.needsUpdate = true;
      asked.tex[i] = t;
    }).catch((err) => { asked.bad = true; console.warn('the runway stays plain:', err); }).finally(() => { asked.left--; }));
}
export const runwayReady = () => { askRunway(); return !asked.left; };
export const runwayPictures = () => (asked && !asked.left && !asked.bad ? asked.tex : null);

// at: the runway's west end on the map, U: its way east; line: m from there to the drag strip's start line, whose cars go west
let where = null;
export const placeRunway = (at, U, line) => { where = { value: new THREE.Vector4(at[0], at[1], U[0], U[1]) }; where.line = line; };

const DECL = /* glsl */`
uniform sampler2D uStones; uniform sampler2D uWear; uniform sampler2D uRubber;
uniform float uGloss; uniform float uStreak; uniform float uFilm; uniform samplerCube uPoolEnv; uniform samplerCube uPoolPrev; uniform float uPoolFade; uniform float uPoolGain;
varying vec2 vRw; varying vec3 vRp; varying vec3 vRu;
#ifdef PAINT
  varying vec3 vInk;
#endif
float rwRub, rwTop, rwSeal, rwPaint; vec2 rwLean;`;

function lines(sh) {
  const t = runwayPictures();
  Object.assign(sh.uniforms, {
    uRunway: where, uStones: { value: t[0] }, uWear: { value: t[1] }, uRubber: { value: t[2] },
    uGloss: SHEEN.gloss, uStreak: SHEEN.streak, uFilm: DAMP.film, uPoolEnv: DAMP.env, uPoolPrev: ENV_FADE.prev, uPoolFade: ENV_FADE.k, uPoolGain: DAMP.gain,
  });
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', `#include <common>
uniform vec4 uRunway; varying vec2 vRw; varying vec3 vRp; varying vec3 vRu;
#ifdef PAINT
  attribute vec3 ink; varying vec3 vInk;
#endif`)
    .replace('#include <project_vertex>', `#include <project_vertex>
  vRp = (modelMatrix * vec4(transformed, 1.0)).xyz;
  // (x: m across the runway, + south; y: m along it from its west end; vRu: its way east as the eye has it)
  { vec2 q = vRp.xz - uRunway.xy; vRw = vec2(dot(q, vec2(-uRunway.w, uRunway.z)), dot(q, uRunway.zw)); }
  vRu = (viewMatrix * vec4(uRunway.z, 0.0, uRunway.w, 0.0)).xyz;
  #ifdef PAINT
    vInk = ink;
  #endif`);
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', `#include <common>${DECL}`)
    .replace('#include <map_fragment>', `#include <map_fragment>
  {
    vec4 st = texture2D(uStones, vRw / ${TILE.toFixed(3)});
    vec3 we = texture2D(uWear, vec2(vRw.x / ${ACROSS.toFixed(1)} + 0.5, vRw.y / ${LONG.toFixed(1)})).rgb;
    rwTop = st.a; rwLean = st.xy * 2.0 - 1.0; rwSeal = we.g;
    // the rubber lies on the stones' tops first and fills the tar between them where it is thick
    vec2 ru = vec2((${where.line.toFixed(1)} - vRw.y - ${RD0.toFixed(1)}) / ${RLONG.toFixed(1)}, 0.5 - vRw.x / ${RWIDE.toFixed(1)});
    float r = abs(ru.y - 0.5) < 0.5 && ru.x > 0.0 && ru.x < 1.0 ? texture2D(uRubber, ru).r : 0.0;
    rwRub = clamp(r * mix(0.62 + 0.9 * rwTop, 1.0, r), 0.0, 1.0);
    float stone = st.b * 2.09;
    vec3 tar = vec3(0.140, 0.139, 0.150) * (0.12 + 0.88 * stone * stone);
    tar *= mix(vec3(0.97, 0.98, 1.03), vec3(1.05, 1.0, 0.94), clamp(stone - 0.5, 0.0, 1.0));      // (the paler stones are the warmer ones)
    tar *= 0.44 + 1.12 * we.r;
    tar = mix(tar, vec3(0.034, 0.033, 0.036), rwSeal * 0.5);
    #ifdef PAINT
      // paint: worn off the stones' tops first, whole patches gone where cars and snow ploughs went, chipped along its sides, gone in a joint
      float gone = smoothstep(0.46, 1.0, we.b * 0.50 + 0.46 * rwTop + 0.30 * r);
      float side = vInk.y - abs(vInk.x), fine = max(fwidth(vInk.x), 0.004);
      float edge = smoothstep(-0.5 * fine, 0.5 * fine + 0.012, side - 0.028 * (0.35 * rwTop + we.b) * min(1.0, vInk.y * 8.0));
      rwPaint = edge * (1.0 - 0.80 * gone) * (1.0 - 0.45 * rwSeal);
      diffuseColor.a = rwPaint;
      vec3 coat = mix(vec3(0.016, 0.016, 0.018), vec3(0.66, 0.66, 0.63), vInk.z) * (0.62 + 0.38 * stone) * (0.86 + 0.28 * we.r);
      diffuseColor.rgb = coat;
      rwLean *= 0.6;
    #else
      diffuseColor.rgb = tar;
    #endif
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.021, 0.021, 0.024), rwRub * 0.9);
    rwLean *= (1.0 - 0.55 * rwRub) * (1.0 - 0.8 * rwSeal);
  }`)
    // each stone leans its own way under the low sun
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  vec3 rwFlat = normal;
  { vec3 along = normalize(vRu), across = normalize(cross(along, normal)); normal = normalize(normal + 0.85 * (rwLean.x * across - rwLean.y * along)); }`)
    .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  {
    // what a dry road throws back seen flat along it: the sky, and the sun's own streak on the tops of its stones, where the sun's light arrives
    float flat1 = 1.0 - clamp(dot(geometryViewDir, rwFlat), 0.0, 1.0), f5 = flat1 * flat1 * flat1 * flat1 * flat1;
    float shine = (0.5 + 1.1 * rwTop) * (1.0 - 0.7 * rwRub) * (1.0 - 0.45 * rwSeal);
    vec3 wR = inverseTransformDirection(reflect(-geometryViewDir, rwFlat), viewMatrix);
    totalEmissiveRadiance += vec3(0.80, 0.47, 0.58) * (0.10 * uGloss * f5 * shine);
    #ifdef MIRROR
      float mir = uFilm * shine * 0.7 * (0.04 + 0.96 * f5);
      if (mir > 0.0) {
        vec4 pe = textureLod(uPoolEnv, wR, 2.0);
        if (uPoolFade < 0.999) pe = mix(textureLod(uPoolPrev, wR, 2.0), pe, uPoolFade);
        totalEmissiveRadiance += pe.rgb * uPoolGain * mir;
      }
    #endif
    #if NUM_DIR_LIGHTS > 0
      vec3 toSun = directionalLights[0].direction, hv = normalize(geometryViewDir + toSun);
      float full = saturate(dot(normal, toSun)) * directionalLights[0].color.g * RECIPROCAL_PI * diffuseColor.g;
      float sunIn = full > 0.0001 ? clamp(reflectedLight.directDiffuse.g / full, 0.0, 1.0) : 0.0;
      float fr = 0.04 + 0.96 * pow(1.0 - max(dot(geometryViewDir, hv), 0.0), 5.0);
      totalEmissiveRadiance += vec3(1.0, 0.66, 0.44) * (uStreak * sunIn * sunIn * fr * pow(max(dot(hv, normal), 0.0), 60.0) * 1.5 * shine);
    #endif
  }`);
}

function made(paint) {
  if (!runwayPictures() || !where) return null;
  const m = new THREE.MeshLambertMaterial({ polygonOffset: true, polygonOffsetFactor: paint ? -7 : -4, polygonOffsetUnits: paint ? -7 : -4, ...(paint ? { transparent: true, depthWrite: false } : {}) });
  m.name = paint ? 'runway paint' : 'runway';
  m.defines = { ...(paint ? { PAINT: 1 } : {}), ...(SHEEN_RICH && !TOUCH ? { MIRROR: 1 } : {}) };
  m.onBeforeCompile = lines;
  m.customProgramCacheKey = () => (paint ? 'runway fine paint' : 'runway fine');
  return m;
}
export const runwayTarmac = () => ((mats ||= {}).tar ||= made(false));
export const runwayPaint = () => ((mats ||= {}).paint ||= made(true));

// in a queued job: the pictures are waited for and go to the card, a step each. True: the fine runway is there
export function* runwaySteps() {
  if (!RUNWAY_FINE) return false;
  while (!runwayReady()) yield 'wait';
  const t = runwayPictures();
  if (!t) return false;
  for (const p of t) if (!p.userData.sent) { p.userData.sent = true; jobs.upload(p); yield; }
  return true;
}

// what six corners of a painted strip's quad know: [m off its middle, half its width, 1 white 0 black]. a strip is laid a
// little wider than it is (BLEED), so its sides may be ragged and smooth
export const BLEED = 0.03;
// a mesh of painted strips; each takes its place over what is there already, see-through
export function paintMesh(pos, ink) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('ink', new THREE.Float32BufferAttribute(ink, 3));
  const nor = new Int8Array(pos.length / 3 * 4); for (let k = 1; k < nor.length; k += 4) nor[k] = 127;
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
  const m = new THREE.Mesh(g, runwayPaint());
  m.receiveShadow = true; m.renderOrder = 1; m.name = 'runway paint';
  return m;
}
