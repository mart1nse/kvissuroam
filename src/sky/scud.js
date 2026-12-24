// The torn low cloud at the treetops in the new sky's own cloud pictures (src/sky/realclouds.js): stratus fractus, the scraps that hang
// under the real clouds after rain and over a warm wet wood in the evening. Where the sheets stand, how they drift, the rays under
// them and their shadows are src/world/skyclouds.js's; only what is painted on a sheet is another here: four scraps grown as
// volumes with the light walked through them (tools/sky/clouds.py `shred`), for a sun anywhere, and one finer read of the same
// picture for the ragged edge near by. Four picture reads a pixel; the sheets before worked out eleven noises.
import { MIST_LIGHT_FRAG } from '../world/mistlight.js';
import { SKY_TONE } from './realsky.js';

const FRAG = /* glsl */ `
${MIST_LIGHT_FRAG}
${SKY_TONE}
uniform sampler2D tA, tB, tC;
uniform vec3 uSun, uCol;
uniform float uTime;
varying vec2 vUv;
varying vec4 vShape;
varying float vA, vSun, vFog;
varying vec2 vSunUv;
varying vec3 vView;
void main() {
  // (its scrap in the picture: one of four, one in two turned over; the lowest row of it, y down)
  float own = vShape.z * 8.0, turned = own < 4.0 ? 1.0 : -1.0;
  vec2 p = vec2(0.5 + turned * vUv.x, 0.5 - vUv.y), at = vec2(0.25 * floor(mod(own, 4.0)), 0.875), of = vec2(0.25, 0.125);
  vec2 uv = at + of * p;
  vec2 a = texture2D(tA, uv).rg;
  // (nearer than its picture is fine: the same picture again, three times as small, says where the edge is ragged)
  vec2 f = abs(fract(p * vec2(1.7, 1.45) + vShape.z * 7.0 + vec2(uTime * 0.0016, 0.0)) * 2.0 - 1.0) * 0.94 + 0.03;
  float fine = texture2D(tA, vec2(0.25 * floor(mod(own + 2.0, 4.0)), 0.875) + of * f).r;
  float cover = clamp(a.x * (0.62 + 0.9 * fine) - 0.10 * (1.0 - fine), 0.0, 1.0);
  float k = min(0.94, 1.05 * cover * vA);
  if (k < 0.004) discard;
  vec2 b = texture2D(tB, uv).rg, e = texture2D(tC, uv).rg;
  a *= a; b *= b; e *= e;
  vec3 dir = normalize(vView);
  float sd = dot(dir, uSun), mu = max(sd, 0.0), front = e.x, back = e.y * 3.0;
  float x = vSunUv.x * turned, sun = x * x * 1.2 * (x > 0.0 ? b.x : b.y) + vSunUv.y * vSunUv.y * (vSunUv.y > 0.0 ? 1.2 * a.y : 0.15 * front) + sd * sd * (sd > 0.0 ? back : front);
  float m4 = mu * mu * mu * mu;
  sun *= 1.0 + 1.2 * m4 * m4 * (1.0 - a.x);
  float side = (1.2 * (b.x + b.y) + front) * 0.3333;
  // (its own colour is the sky's and the sun's, the haze's rose only a breath of it: a scrap of cloud is white that is lit by both)
  vec3 air = mix(vec3(dot(uCol, vec3(0.30, 0.55, 0.15))), uCol, 0.42);
  vec3 col = air * vec3(0.98, 0.99, 1.06) * (0.50 + 1.0 * side + 0.75 * a.y * 1.2) + air * vec3(1.40, 1.08, 0.80) * sun * 2.1;
  col = mistRays(col, vSun, cover);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(mix(gl_FragColor.rgb, skyTone(dir, uSun, 0.35), vFog) * k, k);
}`;

// (the skin for createSkyClouds: its program, the pictures it reads, no heaps (those stand high now), and fewer of them)
export const scud = (pics) => ({ frag: FRAG, uniforms: pics, kind: (k) => (k < 0.5 ? 1 : 2), count: 0.5 });
