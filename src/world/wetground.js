// What rain leaves on the ground, the same lines for the ground's own program (RAIN in src/world/terrain.js) and for what lies on it as a
// piece of its own (src/world/wettop.js): Riga's AFTER RAIN (Martin, 25 Dec 2026: "review the wet look and tarmac and other pavement
// to make it more a stunning effect ... Which natural elements would pop more with this after rain look?").
// - Water stands where the broad noise is highest, and it fills the joints first: a puddle's edge runs round the stones that still stand
//   out of it (`top`: 0 a joint, 1 a proud stone or grain).
// - Leaves of the limes, stuck to the wet stones: one or none in a cell of some 30 cm, heart-shaped, gold, green and rust, drawn while a leaf
//   is over a pixel or two; no picture, no piece.
// - Where it has dried a little (`dry`, 0 to 1: dryHere, src/wetalpha.js; Martin, 27 Dec 2026) a thin film that still mirrors, wet patches where the
//   noise is highest, and hardly anything where the cars run (`line`, 1 on it).
// `noise`: the name of the ground's noise sheet in the program.
import { DRY_GLSL } from '../wetalpha.js';
const FILM = 0.62, PATCH = [0.5, 0.64], RUN = 0.95;
// (dry out to so many metres from the middle of the worn line, damp from so many: a pale dry strip with the rubber down its middle)
export const RUN_M = [2.7, 5.8];
const step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// (the page's own of `dampAt` and `poolLess` below, for the spray and the drops on the car)
export const dampAt = (dry, hollow, line) => 1 + dry * ((FILM + (1 - FILM) * step(PATCH[0], PATCH[1], hollow)) * (1 - RUN * line) - 1);
export const poolLess = (dry, line) => dry * (0.07 + 0.2 * line);
export const wetGround = (noise) => /* glsl */ `
${DRY_GLSL}uniform float uLeaves;
float dampAt(float dry, float hollow, float line) { return mix(1.0, mix(${FILM.toFixed(2)}, 1.0, smoothstep(${PATCH[0].toFixed(2)}, ${PATCH[1].toFixed(2)}, hollow)) * (1.0 - ${RUN.toFixed(2)} * line), dry); }
float poolLess(float dry, float line) { return dry * (0.07 + 0.2 * line); }
float wetHollow(vec2 p) { return 0.45 * (texture2D(${noise}, p * 0.0035 + 0.4).r * 2.0 - 1.0) + 0.55 * (texture2D(${noise}, p.yx * 0.017 + 0.2).r * 2.0 - 1.0); }
float wetPool(float hollow, float top, float rough) { return smoothstep(0.0, 0.045, hollow - 0.605 - rough * top); }
// (colour and how much of a leaf is there; many: 0 to 1, px: a pixel in metres here)
vec4 wetLeaves(vec2 p, float many, float px) {
  vec4 got = vec4(0.0);
  for (int i = 0; i < 2; i++) {
    float cells = i == 0 ? 3.1 : 4.3;
    vec2 q = p * cells + float(i) * 0.37, c = floor(q);
    vec4 h = fract(sin(vec4(dot(c, vec2(127.1, 311.7)), dot(c, vec2(269.5, 183.3)), dot(c, vec2(419.2, 371.9)), dot(c, vec2(73.1, 157.7))) + float(i) * 9.1) * 43758.5453);
    if (h.x > many) continue;
    float a = h.y * 6.2831853, big = 0.13 + 0.09 * h.w;
    q = q - c - 0.5 - 0.42 * (h.zw - 0.5);
    q = vec2(cos(a) * q.x + sin(a) * q.y, cos(a) * q.y - sin(a) * q.x) / big;
    // (heart-shaped, a point at one end, a paler vein down its middle and its stalk at the other)
    float w = sqrt(max(0.0, 1.0 - q.y * q.y)) * (0.86 + 0.34 * q.y) * (1.0 - 0.45 * smoothstep(-0.55, -1.0, q.y)), e = max(0.04, px * cells / big);
    float m = (1.0 - smoothstep(-e, e, abs(q.x) - w)) * step(abs(q.y), 1.0);
    m = max(m, (1.0 - smoothstep(0.03, 0.05 + e, abs(q.x - 0.1 * (q.y - 0.8)))) * step(0.8, q.y) * step(q.y, 1.6) * step(e, 0.5));
    if (m <= got.a) continue;
    vec3 col = h.z < 0.5 ? vec3(0.30, 0.175, 0.022) : h.z < 0.68 ? vec3(0.115, 0.13, 0.026) : vec3(0.165, 0.062, 0.022);
    col *= (0.7 + 0.5 * h.y) * (1.0 + 0.3 * (1.0 - smoothstep(0.0, 0.09, abs(q.x)))) * (0.86 + 0.14 * sin(q.y * 14.0 + abs(q.x) * 12.0));
    got = vec4(col, m);
  }
  return got;
}
float wetDrift(vec2 p, float hollow) { return uLeaves * (0.012 + 0.30 * smoothstep(0.36, 0.66, 0.5 * hollow + 0.5 * (texture2D(${noise}, p * 0.031 + 0.7).r * 2.0 - 1.0))); }
`;
