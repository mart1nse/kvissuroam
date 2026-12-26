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
import { TOUCH } from '../touch.js';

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
// Old wood has a bark of its own (Martin, 26 Dec 2026, with a photograph of one from close by: "some inspiration for a few perhaps larger and older trees?"; tools/trees/oldbark.py):
// deep furrows the eye's way is followed down into, a pale crust and sage-green lichen on the ridges, cushions of moss. Its two pictures say how high and how bright, and in which order lichen and
// moss come; how much of them a spot has is a wood corner's `leaf or wood` figure (0.03 to 0.4 of it, tools/trees/oldwood.py) and slow patches of the stem's own. A picture is 1.15 m round and 2.3 m up.
// Colours for a light with little red in it (the northern lights): a fresh green would stand emerald there. Past some 25 m, where a furrow is under a pixel, it is the mean of all of it.
const BARK_FN = OLD_TREES ? `
  uniform sampler2D tOa; uniform sampler2D tOb; uniform float uOpx;
  vec3 oldDip = vec3(0.0);                         // (how the bark's face leans there, laid on the normal after three.js has made its own)
  vec3 oldBark(vec3 plain, vec3 dx, vec3 dy, vec2 px_, vec2 py_) {
    const vec2 M = vec2(1.15, 2.30), S = vec2(1024.0 / 248.0, 1.0); vec2 at = vec2((vPic.x * 1024.0 - 772.0) / 248.0, vPic.y), ux = px_ * S * M, uy = py_ * S * M;
    vec3 e = vViewPosition, N = normalize(vNormal);
    float far = length(e), lod = max(0.0, log2(max(length(ux), length(uy)) * uOpx / M.y)), m = clamp((vShare.w - 0.03) * 2.7, 0.0, 1.0); e /= far;
    vec3 r1 = cross(dy, N), r2 = cross(N, dx); float det = dot(dx, r1); det = det < 0.0 ? min(det, -1e-9) : max(det, 1e-9);
    vec3 U = (r1 * ux.x + r2 * uy.x) / det, V = (r1 * ux.y + r2 * uy.y) / det;           // (the way round and the way up: how many metres of bark a metre of the tree's face is)
    float near = 1.0 - smoothstep(OLD_REACH * 0.55, OLD_REACH, far);
    if (near > 0.0) {
      vec2 go = -vec2(dot(U, e), dot(V, e)) / max(dot(N, e), 0.30) * 0.052 * near / M; float hi = 1.0, was = 1.0, h = 0.0, hw = 0.0; vec2 q = at;
      for (int i = 1; i <= OLD_STEPS; i++) {
        hi = 0.86 - 0.86 * float(i) / float(OLD_STEPS); h = textureLod(tOa, at + go * (0.86 - hi), lod).r;
        if (h >= hi) break; was = hi; hw = h;
      }
      float a = h - hi, b = was - hw; at += go * (0.86 - mix(hi, was, clamp(a / max(a + b, 1e-4), 0.0, 1.0)));
    }
    vec2 a = textureLod(tOa, at, lod).rg, g = textureLod(tOb, at, lod).rg;
    float px = exp2(lod) * 1.4 / uOpx, hu = textureLod(tOa, at + vec2(px * 2.0, 0.0), lod).r - a.r, hv = textureLod(tOa, at + vec2(0.0, px), lod).r - a.r;
    oldDip = (U * hu + V * hv) * 0.060 / (px * M.y) * 0.85;
    // slow patches over the stem, each tree's its own
    vec3 o = vObj * vec3(15.0, 21.0, 15.0) + vShare.z * 47.0; float p1 = sin(o.x * 1.3 + 1.7 * sin(o.y * 0.7 + o.z)) * sin(o.y * 0.9 + 1.3 * sin(o.z * 1.1)), p2 = sin(o.z * 1.7 + 1.5 * sin(o.y * 0.6)) * sin(o.y * 0.5 + 2.0 + 1.4 * sin(o.x * 0.9));
    float gone = smoothstep(2.6, 5.0, lod), soft = 0.10 + 0.05 * lod;
    float mossy = clamp(0.10 + 1.05 * m + 0.10 * p1, 0.0, 1.0), crust = clamp(0.62 + 0.40 * p2 - 0.30 * m, 0.0, 0.95), green = clamp(0.66 + 0.34 * p1 + 0.12 * m, 0.0, 1.0);
    float A = smoothstep(1.0 - crust, 1.0 - crust + soft, (g.r - 0.5) * 2.0) * step(0.51, g.r), B = smoothstep(1.0 - green, 1.0 - green + soft, (0.5 - g.r) * 2.0) * step(g.r, 0.49), C = smoothstep(1.0 - mossy, 1.0 - mossy + soft, g.g) * step(0.01, g.g);
    A = mix(A, 0.16 * crust, gone); B = mix(B, 0.30 * green, gone); C = mix(C, 0.10 * mossy + 0.5 * m * m, gone);
    float t = mix(a.g, 0.36, gone);
    vec3 c = mix(vec3(0.024, 0.021, 0.016), mix(vec3(0.255, 0.222, 0.168), plain * 1.05, 0.35), t);
    c = mix(c, mix(vec3(0.05, 0.05, 0.045), vec3(0.52, 0.51, 0.47), t), A);
    vec3 sage = mix(vec3(0.30, 0.345, 0.245), vec3(0.31, 0.35, 0.325), smoothstep(-0.2, 0.7, p2)); c = mix(c, sage * (0.09 + t), B);
    // a film of green on what is always wet, and the cushions
    c = mix(c, vec3(0.105, 0.120, 0.058) * (0.30 + 1.5 * t), clamp(m * 1.5 - 0.35, 0.0, 0.72)); return mix(c, mix(vec3(0.030, 0.038, 0.014), vec3(0.330, 0.370, 0.130), t), C);
  }` : '';
const GROWN = OLD_TREES ? `
    vec3 ex = -dFdx(vViewPosition), ey = -dFdy(vViewPosition); bool old = vShare.w > 0.01 && vShare.w < 0.5; if (old) c = oldBark(mix(uBarkA, uBarkB, 0.8), ex, ey, gx / uPx, gy / uPx);` : '';

export function skin(kind, pics, shared, { lod = 1, wood = false, big = 1, size = 1024, bark = null } = {}) {
  const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, alphaTest: CUT });
  if (OLD_TREES) mat.defines = { OLD_STEPS: TOUCH ? 5 : 9, OLD_REACH: TOUCH ? '9.0' : '16.0' };
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniformsOf(kind), { tA: pics.a, tB: pics.b, uTime: shared.uTime, uLod: shared.uLod, uBig: { value: big }, uSway: { value: kind.sway }, uPx: { value: size }, uEdge: { value: kind.edge } });
    if (WINDY) sh.uniforms.uWind = WIND;
    if (OLD_TREES) Object.assign(sh.uniforms, { tOa: bark.a, tOb: bark.b, uOpx: { value: bark.size } });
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
    diffuseColor.rgb = c * mix(vec3(1.0), vOwn, tLeaf) * ${OLD_TREES ? '(old ? 1.0 : mix(l, 1.0, 0.18))' : 'mix(l, 1.0, 0.18)'};
    treeLit(vShare.x, vShare.y, pb.y, soft);
    if (wood > 0.5) { tLit = ${OLD_TREES ? 'old ? 1.0 : ' : ''}1.0 + (pb.y - 0.5) * 1.1; }
  }`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\n  normal = normalize(vNormal${OLD_TREES ? ' - oldDip' : ''});`)
      .replace('#include <lights_lambert_pars_fragment>', LIGHT_FN + BARK_FN).replace('#include <lights_fragment_end>', LIGHT_END).replace('#include <fog_fragment>', LIGHT_FOG);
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
