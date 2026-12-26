// The long shadows of the trees round a clearing as one picture (Martin, 23 Dec 2026, his pick of ten ideas for Rapla:
// "fixed tree shadows for the whole clearing, made once as one picture"; ?treepic=0 without). A phone and the lower
// graphics levels have no sun's shadow, so the track lay in full sun under an evening sky with woods all round; and
// where a computer has the shadow, its box ends 70 m from the car and the trees past it threw nothing. The picture is
// made once by src/world/rpl/clearshade.js, looking along the sun's way: a point's shade is read where the sun's line
// through it goes through the picture, so it is right whatever the ground's height is and needs no depth.
// Here is what the programs read it by: the ground (terrain.js), the tall grass (tallgrass.js) and the cars' paint
// (reflect.js). Inside the shadow's box, where the shadow is on, the shadow speaks and the picture is silent.
//
// Where the rays are made anew (NEW_RAYS, 24 Dec 2026) the picture is another one and goes along with the car, all over the city
// (src/rays/canopy.js): the crowns with the gaps the sun comes through, how high they stand, and the houses. The rays in the air are read from it
// too, so a ray ends on its patch of sun, and a phone's streets have their houses' shade. The same names here, with their own lines.
import * as THREE from 'three';
import { RAPLA, HML, RICH_LOOK, NEW_RAYS } from '../city.js';

export const TREE_PIC = (NEW_RAYS || ((RAPLA || HML) && RICH_LOOK)) && !(typeof location !== 'undefined' && /[?&]treepic=0/.test(location.search));
export const MOVING_PIC = TREE_PIC && NEW_RAYS;

// tex the picture; at its corner x, z, 1 / its size in metres, its strength (0 while there is none); sun: metres a point
// moves on the map for each metre of height towards the sun (x, z), the height the picture is taken at, and
// how strong the lit flecks are (the look's SUN DAPPLE and SUN RAYS, dapplePut in main.js); cast: 1 where
// the trees throw their shadows into the sun's own shadow (a phone's never do: its shadow is the car's and a few things')
// (the moving picture's, set by src/rays/canopy.js: u, v a point's place in it, h its height in the picture's figures, the picture's strength
// and the level of its smaller copies whose texels are a metre wide, box the part of it that is filled, its middle and 1 / half its size)
export const TREE_SHADE = { tex: { value: null }, at: { value: new THREE.Vector4(0, 0, 0, 0) }, sun: { value: new THREE.Vector4() }, cast: { value: 1 },
  ...(NEW_RAYS ? { u: { value: new THREE.Vector4() }, v: { value: new THREE.Vector4() }, h: { value: new THREE.Vector4() }, box: { value: new THREE.Vector4(0, 0, 1, 1) } } : {}) };      // (?treepic=0 as well: the rays go on, nothing else reads it)

const MOVING_DECL = `
uniform sampler2D uTreePic;
uniform vec4 uTreePicU, uTreePicV, uTreePicH, uTreePicBox;
uniform vec4 uTreePicSun;
uniform float uTreePicCast;
// where in the picture a point's shade is read, and (z) how strong the picture is there, 0 past what is filled
vec3 treePicPlace(vec3 p) {
  vec2 q = vec2(dot(p, uTreePicU.xyz) + uTreePicU.w, dot(p, uTreePicV.xyz) + uTreePicV.w), e = abs(q - uTreePicBox.xy) * uTreePicBox.zw;
  return vec3(q, uTreePicH.z * smoothstep(1.0, 0.86, max(e.x, e.y)));
}
// how much of the sun the trees (x) and the houses (y) of that texel take from a point y metres high: only what stands higher on the sun's line
vec2 treePicOf(vec4 t, float y) {
  y = max(y * uTreePicH.x + uTreePicH.y, 0.0);
  return vec2(t.r * smoothstep(-0.03, 0.0, t.g / max(t.r, 0.004) - y), smoothstep(0.0, 0.008, t.b - y));
}
float treePicShade(vec3 p) {
  vec3 q = treePicPlace(p);
  if (q.z <= 0.0) return 0.0;
  vec2 s = treePicOf(texture2D(uTreePic, q.xy), p.y);
  return q.z * max(s.x, s.y);
}
`;
export const TREE_SHADE_DECL = MOVING_PIC ? MOVING_DECL : `
uniform sampler2D uTreePic;
uniform vec4 uTreePicAt;
uniform vec4 uTreePicSun;
uniform float uTreePicCast;
// where in the picture a point's shade is read, and (z) how strong the picture is there, 0 past its edge
vec3 treePicPlace(vec3 p) {
  vec2 q = (p.xz - uTreePicSun.xy * (p.y - uTreePicSun.z) - uTreePicAt.xy) * uTreePicAt.z;
  return vec3(q, uTreePicAt.w * smoothstep(0.0, 0.06, min(min(q.x, 1.0 - q.x), min(q.y, 1.0 - q.y))));
}
// how much of the sun the woods take from a point: 0 none
float treePicShade(vec3 p) {
  vec3 q = treePicPlace(p);
  return q.z > 0.0 ? q.z * texture2D(uTreePic, q.xy).r : 0.0;
}
`;
// The ground's part: the sun taken out in the shade, and the evening's contrast that a computer's shadow gives the ground
// near the car (DAPPLE in terrain.js: under this sky the shade alone hardly shows), here for all the clearing: a lit
// fleck with shade round it (the picture's own copy of 5 m a texel) takes more of the sun, warmer, the shade less of the
// sky. In the shadow's box only from where the shadow's own dapple fades out. `at`: the point, a vec3.
// (the moving picture's wide look comes first: where no crown and no house stands within some 10 m on the sun's line there
// is no shade, and the fine look, twice as heavy, is not taken: open roads, squares and fields)
export const treeShadeGround = (at) => `
{
  ${TREE_SHADE_OPEN}
  vec3 tpQ = treePicPlace(${at});
  ${MOVING_PIC ? `vec4 tpW = tpQ.z > 0.0 ? textureLod(uTreePic, tpQ.xy, uTreePicH.w + 2.3) : vec4(0.0);
  if (tpW.r + tpW.b > 0.0) {
    vec2 tpT = tpQ.z * treePicOf(texture2D(uTreePic, tpQ.xy), (${at}).y);
    float tpS = max(tpT.x, tpT.y), tpA = tpW.r;` : `if (tpQ.z > 0.0) {
    float tpS = tpQ.z * texture2D(uTreePic, tpQ.xy).r;
    float tpA = textureLod(uTreePic, tpQ.xy, log2(5.0 * uTreePicAt.z * float(textureSize(uTreePic, 0).x))).r;`}
    float tpK = uTreePicSun.w * max(tpOpen, smoothstep(28.0, 58.0, length(vViewPosition))) * smoothstep(0.05, 0.5, tpA) * min(1.0, tpQ.z * 2.0);
    float tpF = (1.0 - tpS) * tpK;
    reflectedLight.directDiffuse *= (1.0 - tpOpen * tpS) * (1.0 + 0.9 * tpF) * mix(vec3(1.0), vec3(1.06, 0.98, 0.86), min(1.0, tpF));
    reflectedLight.indirectDiffuse *= 1.0 - 0.32 * tpS * tpK;
  }
}
`;
export function treeShadeUniforms(shader) {
  shader.uniforms.uTreePic = TREE_SHADE.tex; shader.uniforms.uTreePicSun = TREE_SHADE.sun; shader.uniforms.uTreePicCast = TREE_SHADE.cast;
  if (MOVING_PIC) { shader.uniforms.uTreePicU = TREE_SHADE.u; shader.uniforms.uTreePicV = TREE_SHADE.v; shader.uniforms.uTreePicH = TREE_SHADE.h; shader.uniforms.uTreePicBox = TREE_SHADE.box; }
  else shader.uniforms.uTreePicAt = TREE_SHADE.at;
}
// how much of the picture shows at a pixel (0 inside the shadow's box while the shadow is on, 1 without a shadow), for a
// fragment program with three.js's shadow lines
export const TREE_SHADE_OPEN = `
  float tpOpen = 1.0;
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  {
    vec3 tpc = vDirectionalShadowCoord[0].xyz / vDirectionalShadowCoord[0].w;
    tpOpen = 1.0 - uTreePicCast * directionalLightShadows[0].shadowIntensity * smoothstep(0.0, 0.1, min(min(tpc.x, 1.0 - tpc.x), min(tpc.y, 1.0 - tpc.y)));
  }
  #endif
`;
