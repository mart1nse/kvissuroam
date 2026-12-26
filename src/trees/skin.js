// The material of a tree near the car: its leaves' pictures (cover, light, tone, tilt: tools/trees/sprays.py) coloured by its kind
// and lit by light.js. Sways in the wind, turns into its far views over a few metres (src/world/treefade.js), and a spruce deep in a
// wood has no green below (its `wood` marks, src/world/realtrees.js WOOD_GROWN).
//   lod 1 near trees of the map (gone past their distance)   0 drawn at every distance (a tree or bush set by hand)
import * as THREE from 'three';
import { TIER_NEAR } from '../world/realtrees.js';
import { DIS_VERT, DIS_FRAG_NEAR } from '../world/treefade.js';
import { LIGHT_VERT, lightFrag, LIGHT_FN, LIGHT_END, LIGHT_FOG, uniformsOf } from './light.js';
import { WINDY, WIND, WIND_GLSL } from '../world/wind.js';
import { OLD_TREES } from './kinds.js';

const WOOD_CUT = 0.36;
export const CUT = 112 / 255;
// (a spray is a flat sheet: seen from its edge it would be a hard streak across the crown, so its leaves shrink away as it turns there)
export const EDGE_ON = 'uniform float uEdge; float edgeOn(vec3 n, vec3 to) { return smoothstep(0.02, uEdge, abs(dot(normalize(n), to))); }';
export const TIER_GLSL = `float tierNear = tier < 0.5 ? 1.0 : tier < 1.5 ? ${TIER_NEAR[1].toFixed(3)} : tier < 2.5 ? ${TIER_NEAR[2].toFixed(3)} : ${TIER_NEAR[3].toFixed(3)};`;
export const TIER_VERT = `#include <color_vertex>
  float tier = 0.0;
  #ifdef USE_INSTANCING_COLOR
    tier = floor(instanceColor.r * 0.25);
    vColor.r *= (instanceColor.r - tier * 4.0) / max(instanceColor.r, 0.001);
  #endif`;

// How the wind takes a tree: where one wind blows over the whole page (src/world/wind.js), it bows in the very gust that lays the grass and lifts the leaves there,
// and stands up again behind it, swinging a little; its leaves flutter as the gust is strong. Its far form bows as much (views.js), its shadow stands (it is
// drawn anew every two seconds only). Elsewhere gusts roll across the map, each tree picks them up a little differently.
export const BOW = `vec2 bowAt(vec2 root, float hi, float sway) {
    float g = gustAt(root), at = root.x * 0.31 + root.y * 0.17;      // (its clock begins again after 83.8 s: 1.875 and 5.1 go round whole in that)
    return hi * hi * sway * uWind.xy * (0.35 + 3.2 * g + (0.25 + 0.55 * g) * sin(uWind.z * 1.875 + at) + 0.12 * sin(uWind.z * 5.1 + at * 2.7));
  }`;
const SWAY = WINDY ? `  float hi = transformed.y, gust = gustAt(root.xz), leafy = step(0.5, lb.z);
  wp.xz += bowAt(root.xz, hi, uSway) + leafy * hi * (0.018 + 0.05 * gust) * vec2(sin(uTime * 3.1 + wp.y * 1.7 + root.x), cos(uTime * 2.7 + wp.x * 1.3 + root.z));
  wp.y += leafy * (0.010 + 0.030 * gust) * sin(uTime * 4.3 + wp.x * 2.9 + wp.z * 2.3);` : `  // gusts roll across the map, each tree picks them up a little differently; the leaves flutter on their twigs
  float hi = transformed.y, ph = uTime * 1.15 + root.x * 0.06 + root.z * 0.045, gust = sin(ph) + 0.5 * sin(ph * 2.3 + 1.7);
  wp.xz += hi * hi * uSway * (vec2(0.8, 0.55) * gust + 0.35 * vec2(sin(uTime * 3.1 + wp.y * 1.7 + root.x), cos(uTime * 2.7 + wp.x * 1.3 + root.z)));
  wp.y += lb.z * 0.018 * sin(uTime * 4.3 + wp.x * 2.9 + wp.z * 2.3) * (0.6 + 0.4 * gust);`;
// Old wood wears moss and lichen (tools/trees/oldwood.py says where: a wood corner's `leaf or wood` figure, 0 to 0.4 of it): lichen first, pale spots on the
// ridges, then moss that fills the cracks and closes over them. Colours for a light with little red in it (the northern lights): a fresh green would stand emerald.
const GROWN = OLD_TREES ? `
    if (vShare.w > 0.01 && vShare.w < 0.5) {
      float m = vShare.w * 2.5, r = pb.x / 0.12, spot = 0.5 + 0.5 * sin(vPic.y * 57.0 + sin(vPic.x * 47.0) * 1.7) * sin(vPic.x * 91.0 + vPic.y * 19.0);
      float moss = smoothstep(0.30, 0.62, m + 0.22 * (spot - 0.5) - 0.12 * r), lich = smoothstep(0.42, 0.62, m * 1.3 + 0.55 * (spot - 0.5) + 0.25 * r - 0.05);
      c = mix(c, vec3(0.215, 0.225, 0.175) * (0.72 + 0.5 * r), lich * 0.75); c = mix(c, vec3(0.085, 0.098, 0.042) * (0.65 + 0.7 * r), moss * 0.88);
    }` : '';

export function skin(kind, pics, shared, { lod = 1, wood = false, big = 1, size = 1024 } = {}) {
  const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, alphaTest: CUT });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniformsOf(kind), { tA: pics.a, tB: pics.b, uTime: shared.uTime, uLod: shared.uLod, uBig: { value: big }, uSway: { value: kind.sway }, uPx: { value: size }, uEdge: { value: kind.edge } });
    if (WINDY) sh.uniforms.uWind = WIND;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
  attribute vec4 la; attribute vec4 lb;
  uniform float uTime, uLod, uBig, uSway;
  varying vec2 vPic; varying vec4 vShare; varying vec3 vOwn; varying vec3 vObj; ${lod ? 'varying vec2 vDis;' : ''}
  ${LIGHT_VERT}${WINDY ? WIND_GLSL + BOW : ''}`)
      .replace('#include <color_vertex>', TIER_VERT)
      .replace('#include <begin_vertex>', 'vec3 transformed = position * uBig;')
      .replace('#include <project_vertex>', `
  mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = M * instanceMatrix;
  #endif
  vec4 wp = M * vec4(transformed, 1.0);
  vec3 root = M[3].xyz;
${SWAY}
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  vPic = vec2(uv.x, 1.0 - uv.y * 8.0);
  vObj = transformed;
  float own = ownOf(root); vOwn = castOf(own);
  vShare = vec4(sunShare(la, lb.x, sunIn(M)), lb.y * lb.y, own, lb.z);
  ${lod ? `float dCam = distance(root.xz, cameraPosition.xz);${TIER_GLSL}${DIS_VERT}
  if (dCam > tL + tB) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);` : ''}
  ${wood ? `{ // two in five of the edge rows green to the ground, the rest from a fifth of their height, deeper ones from ${WOOD_CUT}; under it dry stubs
    float mark = floor(lb.w * 255.0 + 0.5) - 128.0, q = fract(sin(dot(floor(root.xz * 4.0), vec2(63.7, 157.3))) * 43758.5453);
    float cut = tier > 0.5 ? ${WOOD_CUT.toFixed(2)} : q < 0.4 ? 0.0 : 0.13 + 0.12 * q; mark /= 127.0;
    if (mark != 0.0 && (mark > 0.0 ? mark < cut : -mark > cut)) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
  }` : ''}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
  uniform sampler2D tA; uniform sampler2D tB; uniform float uPx;
  varying vec2 vPic; varying vec4 vShare; varying vec3 vOwn; varying vec3 vObj; ${lod ? 'varying vec2 vDis;' : ''}
  ${lightFrag()}
  ${EDGE_ON}`)
      .replace('#include <map_fragment>', `
  vec2 pa = texture2D(tA, vPic).rg;
  diffuseColor.a = vShare.w > 0.5 ? pa.x * edgeOn(cross(dFdx(vViewPosition), dFdy(vViewPosition)), normalize(vViewPosition)) : 1.0;`)
      // (what the cut throws away asks for nothing more)
      .replace('#include <color_fragment>', '')
      .replace('#include <alphatest_fragment>', `${lod ? DIS_FRAG_NEAR : ''}#include <alphatest_fragment>
  {
    vec2 pb = texture2D(tB, vPic).rg, tx = vPic * uPx, gx = dFdx(tx), gy = dFdy(tx);
    float soft = clamp(0.5 * log2(max(dot(gx, gx), dot(gy, gy))) / 3.5, 0.0, 1.0), wood = step(vShare.w, 0.5);
    float n = sin(vObj.x * 9.0 + vShare.z * 40.0) * sin(vObj.y * 11.0 + vShare.z * 17.0) + 0.5 * sin(vObj.z * 14.0 + vObj.y * 6.0);
    vec3 c = treeColour(pb.x, vObj.y, vShare.z, n * 0.67);${GROWN}
    #ifdef USE_COLOR_ALPHA
      c *= vColor.rgb;
    #elif defined(USE_COLOR) || defined(USE_INSTANCING_COLOR)
      c *= vColor.rgb;
    #endif
    float l = pa.y * pa.y * mix(1.42, 1.15, wood);
    diffuseColor.rgb = c * mix(vec3(1.0), vOwn, tLeaf) * mix(l, 1.0, 0.18);
    treeLit(vShare.x, vShare.y, pb.y, soft);
    if (wood > 0.5) { tLit = 1.0 + (pb.y - 0.5) * 1.1; }
  }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n  normal = normalize(vNormal);')
      .replace('#include <lights_lambert_pars_fragment>', LIGHT_FN).replace('#include <lights_fragment_end>', LIGHT_END).replace('#include <fog_fragment>', LIGHT_FOG);
  };
  mat.customProgramCacheKey = () => `leaftree:${lod}:${wood ? 1 : 0}`;
  return mat;
}
// what such leaves draw into the sun's shadow: their own cover (a bush, a hedge; a tree throws its picture: shade.js). The cover is a
// uniform of its own: three.js gives a depth material the `map` of what it draws each time, and these leaves have none, so with
// `map` the program did not compile and a bush by the track cast no shadow
// (big: how many metres its shape's 1 is, as in `skin`)
export function skinDepth(cover, big = 1) {
  const mat = new THREE.MeshDepthMaterial({ alphaTest: CUT, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.tCover = { value: cover }; sh.uniforms.uBig = { value: big };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uBig; varying vec2 vCover;').replace('#include <begin_vertex>', 'vec3 transformed = position * uBig;').replace('#include <uv_vertex>', 'vCover = vec2(uv.x, 1.0 - uv.y * 8.0);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tCover; varying vec2 vCover;').replace('#include <map_fragment>', 'diffuseColor.a = texture2D(tCover, vCover).r;');
  };
  mat.customProgramCacheKey = () => 'leaftree-cover';
  return mat;
}
