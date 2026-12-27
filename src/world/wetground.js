// What rain leaves on the ground, the same lines for the ground's own program (RAIN in src/world/terrain.js) and for what lies on it as a
// piece of its own (src/world/wettop.js): Riga's AFTER RAIN (Martin, 25 Dec 2026: "review the wet look and tarmac and other pavement
// to make it more a stunning effect ... Which natural elements would pop more with this after rain look?").
// - Water stands where the broad noise is highest, and it fills the joints first: a puddle's edge runs round the stones that still stand
//   out of it (`top`: 0 a joint, 1 a proud stone or grain).
// - Leaves of the limes, stuck to the wet stones: one or none in a cell of some 30 cm, heart-shaped, gold, green and rust, drawn while a leaf
//   is over a pixel or two; no picture, no piece.
// - Where it has dried a little (`dry`, 0 to 1: dryHere, src/wetalpha.js; Martin, 27 Dec 2026) a thin film that still mirrors, wet patches where the
//   noise is highest, and hardly anything where the cars run (`line`, 1 on it).
// - On a lap that has dried (Biķernieki) the road is Rapla's KART's instead (Martin, 27 Dec 2026: "introduce Rapla style solution here for the
//   dry main line, then damp patches and other mirroring stone and patches effects. Only to the racetrack, the streets are already nice"): dry, but for
//   patches off the driven line, water in their deepest, broken by the stones (`lap...`; KART's own rule, tools/race/rapla-damp.py, out of the noise sheet).
// `noise`: the name of the ground's noise sheet in the program.
import { DRY_GLSL } from '../wetalpha.js';
const FILM = 0.62, PATCH = [0.5, 0.64], RUN = 0.95;
// (dry out to so many metres from the middle of the worn line, damp from so many: a pale dry strip with the rubber down its middle)
export const RUN_M = [2.7, 5.8];
const step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// (the page's own of `dampAt` and `poolLess` below, for the spray and the drops on the car)
export const dampAt = (dry, hollow, line) => 1 + dry * ((FILM + (1 - FILM) * step(PATCH[0], PATCH[1], hollow)) * (1 - RUN * line) - 1);
export const poolLess = (dry, line) => dry * (0.07 + 0.2 * line);
// (the lap's own road: from so many metres off its driven line it goes over into the roads round it; `off` 0 on the line, 1 beside it; `patch` where the
// damp stays, in patches of 10 to 40 m; the page's own of the lines below)
export const LAP_M = [13, 15.8];
const LAP_P = [0.46, 0.55], LAP_K = 0.5;
export const lapOff = (way, hollow) => step(RUN_M[0], RUN_M[1], way + 6 * (hollow - 0.5));
export const lapWet = (read, x, z, off, hollow) => {
  if (!(off > 0)) return 0;
  const u = 0.8 * x - 0.6 * z, v = 0.6 * x + 0.8 * z;
  const m = 0.5 * (read(u * 0.0009 + 0.1, v * 0.0009 + 0.7) * 2 - 1) + 0.3 * (read(v * 0.0026 + 0.3, u * 0.0026 + 0.5) * 2 - 1) + 0.2 * hollow;
  return off * (0.22 + 0.78 * step(LAP_P[0], LAP_P[1], m)) * LAP_K;
};
export const lapDamp = (wet, hollow) => step(0.1, 0.5, wet * (0.6 + 0.8 * hollow));
export const lapPool = (wet, hollow) => step(0.5, 0.56, wet * (0.45 + 1.1 * hollow));
export const wetGround = (noise) => /* glsl */ `
${DRY_GLSL}uniform float uLeaves;
float dampAt(float dry, float hollow, float line) { return mix(1.0, mix(${FILM.toFixed(2)}, 1.0, smoothstep(${PATCH[0].toFixed(2)}, ${PATCH[1].toFixed(2)}, hollow)) * (1.0 - ${RUN.toFixed(2)} * line), dry); }
float poolLess(float dry, float line) { return dry * (0.07 + 0.2 * line); }
float lapOff(float way, float hollow) { return smoothstep(${RUN_M[0].toFixed(1)}, ${RUN_M[1].toFixed(1)}, way + 6.0 * (hollow - 0.5)); }
float lapWet(vec2 p, float off, float hollow, float px) {
  if (off <= 0.0) return 0.0;
  vec2 q = vec2(0.8 * p.x - 0.6 * p.y, 0.6 * p.x + 0.8 * p.y);
  float m = 0.5 * (textureLod(${noise}, q * 0.0009 + vec2(0.1, 0.7), max(0.0, log2(px * 0.23))).r * 2.0 - 1.0) + 0.3 * (textureLod(${noise}, q.yx * 0.0026 + vec2(0.3, 0.5), max(0.0, log2(px * 0.67))).r * 2.0 - 1.0) + 0.2 * hollow;
  return off * (0.22 + 0.78 * smoothstep(${LAP_P[0].toFixed(2)}, ${LAP_P[1].toFixed(2)}, m)) * ${LAP_K.toFixed(2)};
}
float lapDamp(float wet, float hollow) { return smoothstep(0.1, 0.5, wet * (0.6 + 0.8 * hollow)); }
float lapPool(float wet, float hollow, float stones) { return smoothstep(0.5, 0.56, wet * (0.45 + 1.1 * hollow) - 0.25 * stones); }
float wetHollow(vec2 p) { return 0.45 * (texture2D(${noise}, p * 0.0035 + 0.4).r * 2.0 - 1.0) + 0.55 * (texture2D(${noise}, p.yx * 0.017 + 0.2).r * 2.0 - 1.0); }
float wetPool(float hollow, float top, float rough) { return smoothstep(0.0, 0.045, hollow - 0.605 - rough * top); }
// (a cell's own four numbers without a sine: a phone's knows only a handful of them some kilometres from the map's middle, and the leaves
// lay in rows; the cell's number goes round in 1024)
vec4 wetHash(vec2 p) { p = mod(p, 1024.0); vec4 q = fract(p.xyxy * vec4(0.1031, 0.1030, 0.0973, 0.1099)); q += dot(q, q.wzxy + 33.33); return fract((q.xxyz + q.yzzw) * q.zywx); }
// (colour and how much of a leaf is there; many: 0 to 1, px: a pixel in metres here. Three nets of cells, each turned its own way)
vec4 wetLeaves(vec2 p, float many, float px) {
  vec4 got = vec4(0.0);
  for (int i = 0; i < 3; i++) {
    vec3 net = i == 0 ? vec3(2.004, 1.129, 2.3) : i == 1 ? vec3(1.027, 2.925, 3.1) : vec3(-2.493, 2.999, 3.9);
    vec2 q = vec2(net.x * p.x + net.y * p.y, net.x * p.y - net.y * p.x), c = floor(q);
    vec4 h = wetHash(c + float(i) * vec2(57.0, 131.0));
    if (h.x > many) continue;
    // (small and large ones, 3 to 6 cm to a side, anywhere in its cell)
    float a = h.y * 6.2831853, fat = fract(h.y * 17.0), big = (0.03 + 0.032 * fat * fat + 0.006 * fat) * net.z;
    q = q - c - 0.5 - (1.0 - 2.3 * big) * (h.zw - 0.5);
    q = vec2(cos(a) * q.x + sin(a) * q.y, cos(a) * q.y - sin(a) * q.x) / big;
    // (heart-shaped, a point at one end, a paler vein down its middle and its stalk at the other)
    float w = sqrt(max(0.0, 1.0 - q.y * q.y)) * (0.86 + 0.34 * q.y) * (1.0 - 0.45 * smoothstep(-0.55, -1.0, q.y)), e = max(0.04, px * net.z / big);
    float m = (1.0 - smoothstep(-e, e, abs(q.x) - w)) * step(abs(q.y), 1.0);
    m = max(m, (1.0 - smoothstep(0.03, 0.05 + e, abs(q.x - 0.1 * (q.y - 0.8)))) * step(0.8, q.y) * step(q.y, 1.6) * step(e, 0.5));
    if (m <= got.a) continue;
    float hue = fract(h.z * 31.0);
    vec3 col = hue < 0.5 ? vec3(0.30, 0.175, 0.022) : hue < 0.68 ? vec3(0.115, 0.13, 0.026) : vec3(0.165, 0.062, 0.022);
    col *= (0.7 + 0.5 * h.y) * (1.0 + 0.3 * (1.0 - smoothstep(0.0, 0.09, abs(q.x)))) * (0.86 + 0.14 * sin(q.y * 14.0 + abs(q.x) * 12.0));
    got = vec4(col, m);
  }
  return got;
}
float wetDrift(vec2 p, float hollow) { return uLeaves * (0.012 + 0.30 * smoothstep(0.36, 0.66, 0.5 * hollow + 0.5 * (texture2D(${noise}, p * 0.031 + 0.7).r * 2.0 - 1.0))); }
`;
