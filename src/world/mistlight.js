// The low mist, the medium mist and the low clouds lit by the sun's rays (Martin, 17 Dec 2026: "the new low clouds and
// the medium haze/fog - do they react somewhat with the new sun rays aswell? if not then should they perhaps in some
// smooth and non-heavy way?"). Where a sheet of mist stands, the sun's shadow picture the frame already has is read
// (four reads round the point, some 0.6 m apart, so a crown's dapple of leaves is a soft patch, not a grain): in a
// tree's shade the mist is darker and cooler, where light comes through a gap between the crowns it glows warm, most
// towards the sun. So a ray through the wood lights the mist it passes, as the placed rays (src/world/sunrays.js) and the
// fog shadows show it in the air. All by the look's `srays` (SUN RAYS): 0 is the mist as before. Outside the shadow's box
// (70 m to each side of the car), on a phone (no tree shadows there) and with the shadows off, the mist is lit as if
// open: only the warm glow towards the sun. Uniforms shared by the three pieces (no program more, nothing drawn);
// main.js sets them each frame (`mistLightPut`).
// Where the rays are made anew (MOVING_PIC, 24 Dec 2026) the mists read the crowns' picture in its place, once, phones too (src/rays/canopy.js): a ray
// that comes down through a gap lights the very mist it passes, and a house's shade lies in it.
import { shadowRead } from '../shadowread.js';
import * as THREE from 'three';
import { MOVING_PIC, TREE_SHADE } from './treeshade.js';

// x: how much the shade darkens (0 none), y: the light added where it is lit (srays), z: 1 when the shadow picture is
// read, w: 0.6 m in the shadow picture's units (the reads' spread)
// (mlBack: the clouds and medium mist seen against the light, mistBack below; off since Martin, 17 Dec 2026 18:01 Tallinn:
// "lets try how it looks without the rim lightness and mid darkening"; `?mistback=1` brings it back)
const BACK = Number(new URLSearchParams(globalThis.location?.search || '').get('mistback')) || 0;
export const MIST_LIGHT = { mlOn: { value: new THREE.Vector4() }, mlBack: { value: BACK },
  ...(MOVING_PIC ? { mlPic: TREE_SHADE.tex, mlU: TREE_SHADE.u, mlV: TREE_SHADE.v, mlH: TREE_SHADE.h, mlBox: TREE_SHADE.box } : { mlMap: { value: null }, mlMat: { value: new THREE.Matrix4() } }) };

export const MIST_LIGHT_VERT = MOVING_PIC ? `
uniform vec4 mlU, mlV, mlH;
varying vec3 vML;
` : /* glsl */ `
uniform mat4 mlMat;
varying vec3 vML;
`;
// (call with the sheet's point in the world)
export const mistLightAt = (w) => (MOVING_PIC ? `vML = vec3(dot(${w}, mlU.xyz) + mlU.w, dot(${w}, mlV.xyz) + mlV.w, (${w}).y * mlH.x + mlH.y);` : `vML = (mlMat * vec4(${w}, 1.0)).xyz;`);

const PIC_LIT = /* glsl */ `uniform sampler2D mlPic;
uniform vec4 mlH, mlBox;
varying vec3 vML;
// how lit the point is: 1 open, 0 in a crown's or a house's shade (and 1 past the picture), in patches of half a metre
float mistLit() {
  vec2 e = abs(vML.xy - mlBox.xy) * mlBox.zw;
  float in_ = mlH.z * smoothstep(1.0, 0.86, max(e.x, e.y));
  if (in_ <= 0.0) return 1.0;
  vec4 t = textureLod(mlPic, vML.xy, mlH.w - 1.0);
  return 1.0 - in_ * max(t.r * smoothstep(-0.03, 0.0, t.g / max(t.r, 0.004) - vML.z), smoothstep(0.0, 0.008, t.b - vML.z));
}
`;
const SHADOW_LIT = /* glsl */ `uniform sampler2DShadow mlMap;
varying vec3 vML;
// how lit the point is: 1 open, 0 in a tree's shade (and 1 where nothing is known)
float mistLit() {
  if (mlOn.z < 0.5) return 1.0;
  vec3 c = vML;
  #ifdef USE_REVERSED_DEPTH_BUFFER
  c.z += 0.0015;
  #else
  c.z -= 0.0015;
  #endif
  // (soft towards the box's sides, so no edge shows where the reads stop)
  float inBox = smoothstep(0.0, 0.08, min(min(c.x, 1.0 - c.x), min(c.y, 1.0 - c.y))) * step(c.z, 1.0);
  if (inBox <= 0.0) return 1.0;
  float o = mlOn.w;
  float l = 0.25 * (${shadowRead('mlMap', 'c + vec3(o, 0.3 * o, 0.0)')} + ${shadowRead('mlMap', 'c + vec3(-o, -0.3 * o, 0.0)')}
    + ${shadowRead('mlMap', 'c + vec3(-0.3 * o, o, 0.0)')} + ${shadowRead('mlMap', 'c + vec3(0.3 * o, -o, 0.0)')});
  return mix(1.0, l, inBox);
}
`;
export const MIST_LIGHT_FRAG = /* glsl */ `
uniform vec4 mlOn;
uniform float mlBack;
${MOVING_PIC ? PIC_LIT : SHADOW_LIT}// the mist's colour lit by the rays: darker and a touch cooler in the shade, warm light added where lit, most towards
// the sun (sunF: how much the camera looks along the sun's way past the point, 0 to 1)
vec3 mistRays(vec3 col, float sunF, float thick) {
  if (mlOn.y <= 0.0) return col;
  float l = mistLit();
  float shade = mlOn.x * (1.0 - l);
  col *= mix(vec3(1.0), vec3(0.62, 0.64, 0.74), shade);
  float s2 = sunF * sunF;
  vec3 add = col * vec3(1.0, 0.82, 0.6) * mlOn.y * l * (0.08 + 0.55 * s2 * s2) * (0.6 + 0.4 * thick);
  return col + 0.5 * (1.0 - exp(- add / 0.5));
}
// Seen against the light (Martin, 17 Dec 2026, a Rapla still with clouds before the sun: "opportunity for the sun rays
// to work on clouds in the same way as it works on trees? ... clouds in the way the sun comes, but no rays", then "also
// medium mist could get it"): a cloud or a patch between the camera and the sun has its thick body darker and more solid
// and its thin edges a silver rim, so the finish's shafts, which read what is bright along the line to the sun, throw
// rays from the gaps between them as from the gaps between the crowns. By SUN RAYS (mlOn.y); nothing away from the sun.
// thick: how thick the body is here (0 to 1); edge: how much of a rim the thin part may have.
vec4 mistBack(vec3 col, float a, float sunF, float thick, float edge, vec3 rim) {
  float bk = smoothstep(0.88, 0.998, sunF) * min(1.2, mlOn.y * 1.23) * mlBack;
  if (bk <= 0.0) return vec4(col, a);
  col *= 1.0 - 0.26 * bk * thick;
  col += (0.2 * rim + vec3(0.3, 0.24, 0.17)) * bk * (1.0 - thick) * edge;
  return vec4(col, min(0.97, a * (1.0 + 0.3 * bk * thick)));
}
`;
