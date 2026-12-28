// The torn low cloud at the treetops in the new sky's own cloud pictures (src/sky/realclouds.js): stratus fractus, the scraps that hang
// under the real clouds after rain and over a warm wet wood in the evening. Where the sheets stand, how they drift, the rays under
// them and their shadows are src/world/skyclouds.js's; only what is painted on a sheet is another here: four scraps grown as
// volumes with the light walked through them (tools/sky/clouds.py `shred`), for a sun anywhere, and one finer read of the same
// picture for the ragged edge near by. Four picture reads a pixel; the sheets before worked out eleven noises.
import { MIST_LIGHT_FRAG } from '../world/mistlight.js';
import { SKY_TONE } from './realsky.js';
import { TONES } from './styles.js';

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
  if (a.x < 0.003) discard;      // (nothing of it here, and nothing more is read for it)
  // (nearer than its picture is fine: the same picture again, three times as small, says where the edge is ragged)
  vec2 f = abs(fract(p * vec2(1.7, 1.45) + vShape.z * 7.0 + vec2(uTime * 0.0016, 0.0)) * 2.0 - 1.0) * 0.94 + 0.03;
  float fine = texture2D(tA, vec2(0.25 * floor(mod(own + 2.0, 4.0)), 0.875) + of * f).r;
  float cover = clamp(a.x * (0.62 + 0.9 * fine) - 0.10 * (1.0 - fine), 0.0, 1.0);
  // (one that stands high overhead is so near that its picture is drawn out wide: hardly there, and the clouds over it are seen;
  // and one a car on a jump looks down on is a thin veil with the town through it, whole, it lay there like torn paper)
  vec3 dir = normalize(vView);
  float k = min(0.94, 1.05 * cover * vA) * (1.0 - 0.85 * smoothstep(0.20, 0.42, dir.y)) * (1.0 - 0.6 * smoothstep(0.06, 0.42, -dir.y));
  if (k < 0.004) discard;
  vec2 b = texture2D(tB, uv).rg, e = texture2D(tC, uv).rg;
  a *= a; b *= b; e *= e;
  float sd = dot(dir, uSun), mu = max(sd, 0.0), front = e.x, back = e.y * 1.5;
  float x = vSunUv.x * turned, sun = x * x * 1.2 * (x > 0.0 ? b.x : b.y) + vSunUv.y * vSunUv.y * (vSunUv.y > 0.0 ? 1.2 * a.y : 0.15 * front) + sd * sd * (sd > 0.0 ? back : front);
  float m4 = mu * mu * mu * mu;
  sun *= 1.0 + 0.3 * m4 * m4 * (1.0 - a.x);
  float side = (1.2 * (b.x + b.y) + front) * 0.3333;
  // (lit by the same sun and sky as the clouds over them, in the style's colours; and by night pale all through, as thin cloud under a
  // moon is, more see-through with it: unlit, it stood as a black blot before the northern lights, T_fxD.z)
  vec3 col = 0.9 * T_cSun * sun + T_cOver * 1.2 * a.y + T_cSide * side + T_cBase + T_fxD.z * (0.7 + 1.6 * a.y) * mix(T_ciA, T_ciS, 0.7);
  k *= 1.0 - 0.4 * T_fxD.z;
  col = pow(mistRays(1.0 - exp(-1.05 * col), vSun, cover), vec3(0.4545));
  gl_FragColor = vec4(mix(col, skyTone(dir, uSun, 0.35), max(0.22, vFog)) * k, k);
}`;

// (the skin for createSkyClouds: its program, the pictures it reads, no heaps (those stand high now), and fewer of them)
export const scud = (pics) => ({ frag: FRAG, uniforms: { ...pics, uTone: TONES }, kind: (k) => (k < 0.5 ? 1 : 2), count: 0.32 });
