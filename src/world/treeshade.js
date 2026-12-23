// The long shadows of the trees round a clearing as one picture (Martin, 23 Dec 2026, his pick of ten ideas for Rapla:
// "fixed tree shadows for the whole clearing, made once as one picture"; ?treepic=0 without). A phone and the lower
// graphics levels have no sun's shadow, so the track lay in full sun under an evening sky with woods all round; and
// where a computer has the shadow, its box ends 70 m from the car and the trees past it threw nothing. The picture is
// made once by src/world/rpl/clearshade.js, looking along the sun's way: a point's shade is read where the sun's line
// through it goes through the picture, so it is right whatever the ground's height is and needs no depth.
// Here is what the programs read it by: the ground (terrain.js), the tall grass (tallgrass.js) and the cars' paint
// (reflect.js). Inside the shadow's box, where the shadow is on, the shadow speaks and the picture is silent.
import * as THREE from 'three';
import { RAPLA, HML, RICH_LOOK } from '../city.js';

export const TREE_PIC = (RAPLA || HML) && RICH_LOOK && !(typeof location !== 'undefined' && /[?&]treepic=0/.test(location.search));

// tex the picture; at its corner x, z, 1 / its size in metres, its strength (0 while there is none); sun: metres a point
// moves on the map for each metre of height towards the sun (x, z), the height the picture is taken at, and
// how strong the lit flecks are (the look's SUN DAPPLE and SUN RAYS, dapplePut in main.js); cast: 1 where
// the trees throw their shadows into the sun's own shadow (a phone's never do: its shadow is the car's and a few things')
export const TREE_SHADE = { tex: { value: null }, at: { value: new THREE.Vector4(0, 0, 0, 0) }, sun: { value: new THREE.Vector4() }, cast: { value: 1 } };

export const TREE_SHADE_DECL = `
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
export const treeShadeGround = (at) => `
{
  ${TREE_SHADE_OPEN}
  vec3 tpQ = treePicPlace(${at});
  if (tpQ.z > 0.0) {
    float tpS = tpQ.z * texture2D(uTreePic, tpQ.xy).r;
    float tpA = textureLod(uTreePic, tpQ.xy, log2(5.0 * uTreePicAt.z * float(textureSize(uTreePic, 0).x))).r;
    float tpK = uTreePicSun.w * max(tpOpen, smoothstep(28.0, 58.0, length(vViewPosition))) * smoothstep(0.05, 0.5, tpA) * min(1.0, tpQ.z * 2.0);
    float tpF = (1.0 - tpS) * tpK;
    reflectedLight.directDiffuse *= (1.0 - tpOpen * tpS) * (1.0 + 0.9 * tpF) * mix(vec3(1.0), vec3(1.06, 0.98, 0.86), min(1.0, tpF));
    reflectedLight.indirectDiffuse *= 1.0 - 0.32 * tpS * tpK;
  }
}
`;
export function treeShadeUniforms(shader) {
  shader.uniforms.uTreePic = TREE_SHADE.tex; shader.uniforms.uTreePicAt = TREE_SHADE.at; shader.uniforms.uTreePicSun = TREE_SHADE.sun; shader.uniforms.uTreePicCast = TREE_SHADE.cast;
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
