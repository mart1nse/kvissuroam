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
import { RAPLA, HML, RICH_LOOK, NEW_RAYS, LEAF_EDGE } from '../city.js';
import { TOUCH } from '../touch.js';
import { shadowRead } from '../shadowread.js';
import { LEAF_M, LEAF_LAYER, LEAF_DOTS, LEAF_FLAT } from './leafedge.js';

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
// (and the shade ends in leaves, LEAF_EDGE, src/world/leafedge.js: how much of the sun the crowns take is held against the leaves that lie there on the sun's line, more
// than a leaf asks for is its shade, less is sun. From the crowns' picture that is read as it stands. The sun's own shadow has it in the dots of its picture, 7 cm each: half by the
// leaves themselves, blurred to such a dot (tpLb), half by a pattern of 4 x 4 dots (LEAF_DOTS), so what four reads over 4 x 4 dots find is how much there is, and the leaf is cut anew at its
// own fineness. Where all of them are dark something solid stands there, a car, a wall, and stays as it is. Only where a crown is near on the sun's line, so whatever else
// throws a shadow keeps its edge, and only as far off as a leaf is more than a pixel, and not on a
// bank the sun only grazes, where a leaf would be drawn out to a line of metres)
//
// What it costs the card (the same day, Martin: "any optimization can be done to decrease the cost on graphics card?"): this stands before the lights (leafLights below),
// and where a leaf has the whole word its four reads of the sun's shadow stand in the place of three.js's own five to seven, which are left out. The leaves' picture is read only where there is an
// edge to cut: in full sun not at all, in full shade once and blurred, for the little that still comes through. And every read in here says its own level, none leaves it to the card to
// find out from the pixels beside it: such a read Windows takes out of any `if` and does for the whole road (src/shadowread.js).
const LEAVES_LIGHTS = (at) => `
#ifdef LEAF_GROUND
  float tpL = 0.0, tpOwn = 0.0, tpSun = 1.0;
  vec4 tpW = vec4(0.0), tpN = vec4(0.0), tpKind = vec4(0.0);
  ${TREE_SHADE_OPEN}
  vec3 tpQ = treePicPlace(${at});
  vec3 tpU = vec3(tpQ.xy * vec2(textureSize(uTreePic, 0)) * exp2(-uTreePicH.w) * vec2(${(1 / LEAF_M).toFixed(4)}, ${(LEAF_FLAT / LEAF_M).toFixed(4)}), ${LEAF_LAYER}.0);
  vec2 tpX = dFdx(tpU.xy), tpY = dFdy(tpU.xy);
  heldStep(tpX, tpY, FOOT_STEP * ${(LEAF_FLAT / LEAF_M).toFixed(4)}, FOOT_FLAT);
  if (tpQ.z > 0.0) tpW = textureLod(uTreePic, tpQ.xy, uTreePicH.w + 2.3);
  if (tpW.r > 0.0) tpL = farFade(${LEAF_FAR}) * smoothstep(0.0, 0.3, tpQ.z);
  #if NUM_DIR_LIGHTS > 0
  tpL *= smoothstep(0.08, 0.3, dot(normal, directionalLights[0].direction));
  #endif
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0 && defined( SHADOWMAP_TYPE_PCF ) && NUM_DIR_LIGHTS > 0
  if (tpOpen < 0.99) {
    leafNear(tpQ.xy, tpL, tpN, tpKind);
    if (tpL > 0.0) {
      vec2 tpPx = directionalLightShadows[0].shadowMapSize;
      vec3 tpS3 = vDirectionalShadowCoord[0].xyz / vDirectionalShadowCoord[0].w;
      #ifdef USE_REVERSED_DEPTH_BUFFER
        tpS3.z -= directionalLightShadows[0].shadowBias;
      #else
        tpS3.z += directionalLightShadows[0].shadowBias;
      #endif
      // (four reads of the card's own, each between two dots each way: a tent four dots wide, in which every dot of the pattern counts alike)
      vec2 tpA = tpS3.xy * tpPx - 0.5, tpF = fract(tpA), tpB = (floor(tpA) + 0.5) / tpPx;
      vec2 tpW0 = (3.0 - 2.0 * tpF) * 0.25, tpW1 = 1.0 - tpW0, tpO0 = tpB + ((2.0 - tpF) / (3.0 - 2.0 * tpF) - 1.0) / tpPx, tpO1 = tpB + (tpF / (1.0 + 2.0 * tpF) + 1.0) / tpPx;
      float tpD = 1.0 - tpW0.x * (tpW0.y * ${shadowRead('directionalShadowMap[0]', 'vec3(tpO0, tpS3.z)')} + tpW1.y * ${shadowRead('directionalShadowMap[0]', 'vec3(tpO0.x, tpO1.y, tpS3.z)')})
        - tpW1.x * (tpW0.y * ${shadowRead('directionalShadowMap[0]', 'vec3(tpO1.x, tpO0.y, tpS3.z)')} + tpW1.y * ${shadowRead('directionalShadowMap[0]', 'vec3(tpO1, tpS3.z)')});
      if (tpD > 0.005) {
        float tpLb = dot(textureLod(uGravel, tpU, log2(float(textureSize(uGravel, 0).x) * ${(1 / LEAF_M).toFixed(4)} / (uDapple.y * tpPx.x))), tpKind);
        tpD = tpD > 0.995 ? 1.0 : leafEdge(mix(tpLb, tpD, ${LEAF_DOTS.toFixed(2)}), leafRead(tpU, tpX, tpY, tpKind));
        tpD -= leafFaint(tpLb) * tpD;
      } else tpD = 0.0;
      tpSun = 1.0 - (1.0 - tpOpen) * tpD;
      tpOwn = tpL;
    }
  }
  #endif
#endif
`;
const LEAVES_GROUND = (at) => LEAF_EDGE ? `
    // (none where a house has the sun anyway)
    if (tpOpen <= 0.01 || tpT.y > 0.999) tpL = 0.0;
    else if (tpN.r <= 0.0) leafNear(tpQ.xy, tpL, tpN, tpKind);          // (not asked yet)
    if (tpL > 0.0) {
      float tpC = treePicOf(mix(mix(tpP, tpN, 0.5), tpW, 0.35), (${at}).y).x, tpLeaf = tpC > 0.001 ? leafRead(tpU, tpX, tpY, tpKind) : 0.0;
      tpT.x = mix(tpT.x, leafEdge(tpC, tpLeaf) * (1.0 - leafFaint(tpLeaf)), tpL);
    }` : '';
const LEAF_FAINT = 0.2;       // (and what of the sun still comes through a thick crown, in the same leaves: a wood's floor is no flat dark)
const LEAF_FAR = TOUCH ? '0.08' : '0.05';       // (how large a pixel may be, m, before the leaves go into a plain edge: a phone's are larger, and its picture of the crowns is all it has)
const LEAF_W = 0.2;          // (how soft a leaf's outline is, in shares of the sun)
export const LEAF_DECL = LEAF_EDGE ? `float leafEdge(float s, float leaf) { return smoothstep(${(-LEAF_W).toFixed(2)}, ${LEAF_W}, s * ${(1 + 2 * LEAF_W).toFixed(2)} - ${LEAF_W} - leaf); }
// (the crowns near by, a read of their own, asked for only where a leaf may show: how thick they stand, which leaves they have, and l goes to none where there is none)
void leafNear(vec2 at, inout float l, inout vec4 n, inout vec4 kind) {
  if (l <= 0.0) return;
  n = textureLod(uTreePic, at, 2.0); l *= smoothstep(0.0, 0.1, n.r);
  if (l <= 0.0) return;
  kind = max(1.0 - abs(n.a / n.r - vec4(1.0, 0.75, 0.5, 0.25)) * 4.0, 0.0);
  kind /= max(dot(kind, vec4(1.0)), 0.01);
}
float leafFaint(float leaf) { return ${LEAF_FAINT} * smoothstep(0.35, 0.8, leaf); }
// (the leaves at their own fineness: two reads along the way the road slants off, where the card's own way of it takes up to eight; x, y how a pixel lies on them)
float leafRead(vec3 u, vec2 x, vec2 y, vec4 kind) {
  float a = dot(x, x), b = dot(y, y), far = sqrt(max(a, b)), near = abs(x.x * y.y - x.y * y.x) / max(far, 1e-6), lod = log2(float(textureSize(uGravel, 0).x) * max(near, 0.5 * far)) - 0.7;
  vec3 o = vec3(0.25 * (a > b ? x : y), 0.0);
  return 0.5 * dot(textureLod(uGravel, u + o, lod) + textureLod(uGravel, u - o, lod), kind);
}
` : '';
// the ground's program: the leaves before the lights, and their word in the place of three.js's own reads of the sun's shadow
export function leafLights(text, at) {
  if (!LEAF_EDGE) return text;
  const was = THREE.ShaderChunk.lights_fragment_begin, line = 'directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ]';
  if (!was.includes(line)) { console.warn('the leaves in the sun\'s shadow: three\'s own line not found'); return text; }
  const i = was.indexOf(line), end = was.indexOf(': 1.0;', i) + 6;
  const now = `${was.slice(0, i)}{
			float lit = 1.0;
			#ifdef LEAF_GROUND
			if ( tpOwn < 0.995 )
			#endif
			lit ${was.slice(i + 'directLight.color *'.length, end)}
			#ifdef LEAF_GROUND
			lit = mix( lit, tpSun, tpOwn );
			#endif
			directLight.color *= lit;
		}${was.slice(end)}`;
  return text.replace('#include <lights_fragment_begin>', () => LEAVES_LIGHTS(at) + now);
}
export const treeShadeGround = (at) => `
{
  ${LEAF_EDGE ? '' : `${TREE_SHADE_OPEN}
  vec3 tpQ = treePicPlace(${at});`}
  ${MOVING_PIC ? `${LEAF_EDGE ? '' : 'vec4 tpW = tpQ.z > 0.0 ? textureLod(uTreePic, tpQ.xy, uTreePicH.w + 2.3) : vec4(0.0);'}
  ${LEAF_EDGE ? '' : 'float tpM = log2(max(length(dFdx(tpQ.xy) * vec2(textureSize(uTreePic, 0))), length(dFdy(tpQ.xy) * vec2(textureSize(uTreePic, 0)))));'}
  // (right by the car, where the sun's own shadow has the whole word, nothing of the rest is asked)
  float tpFar = max(tpOpen, smoothstep(28.0, 58.0, length(vViewPosition)));
  // (tpK: the evening's contrast. In the box, where that is all this has to say, nothing is asked where only houses stand)
  float tpK = uTreePicSun.w * tpFar * smoothstep(0.05, 0.5, tpW.r) * min(1.0, tpQ.z * 2.0);
  if (tpK > 0.0 || (tpOpen > 0.0 && tpW.r + tpW.b > 0.0)) {
    ${LEAF_EDGE ? `vec2 tpX1 = tpX * vec2(1.0, ${(1 / LEAF_FLAT).toFixed(4)}), tpY1 = tpY * vec2(1.0, ${(1 / LEAF_FLAT).toFixed(4)});
    float tpM = 0.5 * log2(max(dot(tpX1, tpX1), dot(tpY1, tpY1))) + uTreePicH.w + ${Math.log2(LEAF_M).toFixed(4)};` : ''}
    vec4 tpP = textureLod(uTreePic, tpQ.xy, tpM); vec2 tpT = treePicOf(tpP, (${at}).y);${LEAVES_GROUND(at)}
    tpT *= tpQ.z;
    float tpS = max(tpT.x, tpT.y);` : `float tpFar = max(tpOpen, smoothstep(28.0, 58.0, length(vViewPosition)));
  if (tpQ.z > 0.0) {
    float tpS = tpQ.z * texture2D(uTreePic, tpQ.xy).r;
    float tpA = textureLod(uTreePic, tpQ.xy, log2(5.0 * uTreePicAt.z * float(textureSize(uTreePic, 0).x))).r;
    float tpK = uTreePicSun.w * tpFar * smoothstep(0.05, 0.5, tpA) * min(1.0, tpQ.z * 2.0);`}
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
// how much of the picture shows at a pixel (0 inside what shows of the shadow's box, src/sunbox.js, while the shadow is on, 1 without a
// shadow), for a fragment program with three.js's shadow lines
export const TREE_SHADE_OPEN = `
  float tpOpen = 1.0;
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  {
    vec3 tpc = vDirectionalShadowCoord[0].xyz / vDirectionalShadowCoord[0].w;
    tpOpen = 1.0 - uTreePicCast * directionalLightShadows[0].shadowIntensity * smoothstep(0.0, uSunWin.w, sunWinIn(tpc.xy));
  }
  #endif
`;
