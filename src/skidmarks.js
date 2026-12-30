// Tyre marks: a ring buffer of flat quads laid on the ground behind each wheel while its axle is sliding.
// A mark fades in as the slide builds and trails off when the tyre grips again, is darker the harder the
// tread rubs, and is as wide as the tyre is across its path: a tyre's width when it spins or locks in a
// straight line, broader when it is dragged sideways. The oldest marks are overwritten by the newest.
//
// What a mark looks like follows the ground under the wheel (Martin, 22 Nov 2026): black rubber on tarmac and
// concrete, the same broken up by the joints on setts and block paving, laid and torn turf on grass (turfOf, turfMark),
// a band swept through the loose stones on gravel and dirt (below). The look changes over half a metre or so
// where the ground does, and a tyre that has been churning grass or dirt carries mud onto the tarmac: brown
// prints of its tread, even rolling, fading out over the next 15 m or so.
//
// The hand-built places lay their paving and lawns a few centimetres over the map's ground (streetKit 5 to 9 cm),
// which used to hide the marks under them. A mark is now drawn where it lies, but tested for depth as if it were
// LIFT_DEPTH higher: its points are moved towards the camera along the line of sight (the picture does not move),
// so it lies on top of any layer laid by hand and behind anything taller.
import * as THREE from 'three';
import { groundLook, LOOK } from './world/groundlook.js';
import { haze } from './still.js';
import { jobs } from './jobs.js';
import { CLAY, RIGA } from './city.js';

const MAX_HERE = RIGA ? 14000 : 5000, MAX_PHONE = RIGA ? 5000 : 3000;     // quads kept (a computer about 1250 m of marks; more where tyres only roll over grass; in Riga some three laps of the speedway)
const STEP = 0.25;         // metres between ribbon points
const STEP_ROLL = 0.42;    // and where a tyre only rolls over grass
const TYRE = 0.2;          // tyre width, unless the car's spec gives its own (spec.tyreWidth: [front, rear])
const PATCH_SOFT = 0.31;   // and in turf, where the tyre sinks in
const PATCH = 0.15;        // length of the contact patch: the width of a mark laid fully sideways
const LIFT = 0.025;        // above the ground, with polygon offset on top
const LIFT_DEPTH = 0.1;    // how much higher it is for the depth test (over the hand-laid ground, see above)
const TILE = 1.4;          // metres of mark per repeat of the texture

// The map's surface classes (data.js SURFACE: grass, paved, gravel, dirt, water) as looks
const GRID = [LOOK.GRASS, LOOK.PAVED, LOOK.GRAVEL, LOOK.DIRT, 0];
// per look: the pattern weights [setts, turf, groove, print] (rubber is what is left), colour, strength, width
const LOOKS = [];
// (the colour is what the ground under the mark is multiplied by where the mark is full: see the shader)
const RUBBER = [0.07, 0.07, 0.08];
LOOKS[LOOK.PAVED] = { w: [0, 0, 0, 0], c: RUBBER, s: 0.74, k: 1 };
LOOKS[LOOK.SETTS] = { w: [1, 0, 0, 0], c: RUBBER, s: 0.72, k: 1 };
// (a grass mark is drawn TK times as wide as the tyre: the clods and the dry grass beside it lie in the rest)
const TK = 2.7;
const TURF_L = 5.2;                    // m of a mark in the picture of turf
LOOKS[LOOK.GRASS] = { w: [0, 1, 0, 0], c: [0.42, 0.3, 0.19], s: 0.9, k: TK };
// (gravel and dirt marks are as wide as the stones thrown out beside them: the swept band is the middle 64 %, GK below)
const GK = 2.8;
LOOKS[LOOK.GRAVEL] = { w: [0, 0, 1, 0], c: [0.6, 0.52, 0.42], s: 0.85, k: GK };
LOOKS[LOOK.DIRT] = { w: [0, 0, 1, 0], c: [0.5, 0.4, 0.3], s: 0.85, k: GK * 1.7 / 1.8 };
// (a bed of crushed stone and cement, laid by a paver: Biķernieki's rallycross, whose world says `firmBed`. Martin, 29 Dec 2026: "a combination of
// fain black rubber tire marks + then some tracks": nothing to sweep aside there, so the tread rubs off on it in broken stripes, in a track scuffed
// pale. Its weight is the third one under nought, and it is the FK times as wide as the tyre)
const FK = 1.8;
LOOKS[LOOK.FIRM] = { w: [0, 0, -1, 0], c: RUBBER, s: 0.62, k: FK };
// (the speedway's shale, whose world says `shaleAt`: a track of the kind that is worn in there already, shaleMark below. Its weight is the fourth one under nought, and it is
// SK times as wide as the tyre: what is pushed up beside it lies in the rest)
const SK = 2.7, SHALE_STEP = [0.6, 0.4];                          // (m between its points: rolling, sliding)
LOOKS[LOOK.SHALE] = { w: [0, 0, 0, -1], c: RUBBER, s: 1, k: SK };
// Its colour goes with the rubber (Martin, the same evening: "move the color also to darker perhaps? ... some nice way to combine"): a tyre that only scuffs
// leaves the bed's own brown dust ground into it, one that slides hard leaves black, and where the races have worn rubber in (world.rubberAt,
// src/world/riga/bikrxmarks.js) it is black and heavier, and the tyre takes some of that along for GUM m, so one kind runs over into the other
const FIRM_DUST = [0.27, 0.2, 0.145], FIRM_BLACK = [0.035, 0.035, 0.05], GUM = 5;
const SLAB = 1.7;                      // m of rubber a tyre leaves there as it comes down from a jump
const MUD = [0.45, 0.34, 0.24];        // mud carried onto hard ground
const soft = (l) => l === LOOK.GRASS || l === LOOK.DIRT;

// What a tyre did to the grass, by what really happens to it. Soft noise, 0 to 1: along a wheel's own way, and over the ground (so the same hollow is soft
// for every car that comes by)
const bit = (a, b) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const along = (v, k) => { const i = Math.floor(v), f = v - i, t = f * f * (3 - 2 * f), a = bit(i, k); return a + (bit(i + 1, k) - a) * t; };
const over = (x, z, m, k) => {
  const u = x / m, v = z / m, i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, s = f * f * (3 - 2 * f), t = g * g * (3 - 2 * g);
  const n = j * 57 + k, a = bit(i, n), b = bit(i, n + 57), p = a + (bit(i + 1, n) - a) * s;
  return p + (b + (bit(i + 1, n + 57) - b) * s - p) * t;
};
const lim = (v) => (v > 1 ? 1 : v > 0 ? v : 0);
const hard = (l) => l === LOOK.PAVED || l === LOOK.SETTS;

// One small picture with a pattern in each channel (64 across the mark, 256 along it, wrapping along):
//  R rubber laid by a tyre: soft edges, heavier under the shoulders, faint tread lines, streaky along its length;
//  G soil where turf is torn up: soft clods and crumbs (the shape of the tear is worked out in the shader);
//  B a groove pressed into loose stones: speckled;
//  A the stones pushed up either side of it.
function markTexture() {
  const W = 64, H = 256, d = new Uint8Array(W * H * 4);
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const rows = new Float32Array(H), cols = new Float32Array(W);
  for (let y = 0; y < H; y++) rows[y] = rnd();
  for (let x = 0; x < W; x++) cols[x] = rnd();
  const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  // smooth noise on a lattice that wraps (nx across, ny along)
  const lattice = (nx, ny) => { const g = new Float32Array(nx * ny); for (let i = 0; i < g.length; i++) g[i] = rnd(); return { g, nx, ny }; };
  const noise = ({ g, nx, ny }, u, v) => {
    const fx = u * nx, fy = v * ny, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0;
    const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
    const at = (x, y) => g[((y % ny) + ny) % ny * nx + ((x % nx) + nx) % nx];
    return (at(x0, y0) * (1 - sx) + at(x0 + 1, y0) * sx) * (1 - sy) + (at(x0, y0 + 1) * (1 - sx) + at(x0 + 1, y0 + 1) * sx) * sy;
  };
  const edgeL = lattice(1, 24), clods = lattice(6, 40), fine = lattice(16, 96), stones = lattice(24, 120);
  for (let y = 0; y < H; y++) {
    const v = (y + 0.5) / H;
    // slow variation along the mark (wraps, so the tile repeats without a seam)
    const along = 0.84 + 0.1 * Math.sin(v * Math.PI * 2) + 0.06 * Math.sin(v * Math.PI * 6 + 1.3) + 0.05 * (rows[y] - 0.5);
    for (let x = 0; x < W; x++) {
      const u = (x + 0.5) / W, o = (y * W + x) * 4;
      // rubber
      const edge = ss(0, 0.16, u) * ss(0, 0.16, 1 - u);
      const shoulder = 0.78 + 0.22 * Math.max(Math.exp(-(((u - 0.17) / 0.09) ** 2)), Math.exp(-(((u - 0.83) / 0.09) ** 2)));
      const groove = 1 - 0.16 * Math.max(Math.exp(-(((u - 0.37) / 0.022) ** 2)), Math.exp(-(((u - 0.5) / 0.022) ** 2)), Math.exp(-(((u - 0.63) / 0.022) ** 2)));
      const streak = 0.9 + 0.1 * cols[x];
      d[o] = Math.round(255 * Math.min(1, edge * shoulder * groove * streak * along * (0.94 + 0.06 * rnd())));
      // soil: clods and finer crumbs, soft
      const clod = noise(clods, u, v), grain = noise(fine, u, v);
      d[o + 1] = Math.round(255 * Math.min(1, 0.55 * clod + 0.45 * grain));
      // gravel: the groove under the tyre, speckled with stones, and the ridges pushed up beside it
      const st = noise(stones, u, v), sp = rnd();
      // (a broad trough, deepest under the tyre's middle, its edges wandering a little; the ridges outside it)
      const wob = 0.03 * (noise(edgeL, 0, v) - 0.5);
      const gr = ss(0.13 + wob, 0.32 + wob, u) * ss(0.13 - wob, 0.32 - wob, 1 - u) * (0.75 + 0.25 * Math.exp(-(((u - 0.5) / 0.2) ** 2)));
      d[o + 2] = Math.round(255 * Math.min(1, gr * (0.45 + 0.4 * st + 0.25 * sp) * (0.9 + 0.1 * along)));
      const ridge = Math.max(Math.exp(-(((u - 0.1 - wob) / 0.055) ** 2)), Math.exp(-(((u - 0.9 + wob) / 0.055) ** 2)));
      d[o + 3] = Math.round(255 * Math.min(1, ridge * (0.45 + 0.8 * st) * (sp > 0.2 ? 1 : 0.35) * (0.7 + 0.3 * noise(clods, u, v + 0.5))));
    }
  }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat);
  t.wrapS = THREE.ClampToEdgeWrapping; t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

// How a mark is drawn. It does not paint a colour over the ground: it multiplies what is already there (the
// blending below), so a rut keeps the grass photo's own light, shade and texture under it, and the ground darkens
// or browns rather than being covered. The factor per look, at full strength:
//  - rubber (tarmac, setts, a muddy print): towards the tint where the pattern is;
//  - turf: grass laid flat, torn off and dug up, each as much as the wheel did there (turfMark);
//  - gravel and dirt (Martin 9 Dec 2026, look E of four he was shown): the tyre sweeps the loose stones off the firmer,
//    darker ground under them, a soft flat band with feathered edges; the stones it pushed aside lie a shade lighter
//    beside it, more on the side the tyre slid to (the attribute slip); a hard slide throws some further out.
// Factors over 1 lighten. The blend is out = src * dst + dst * (1 - srcAlpha), so a factor f is sent as
// alpha = largest of 1 - f, and colour = f - 1 + alpha.
const VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute vec4 tint;
attribute vec4 look;
attribute vec4 slip;
attribute vec4 torn;
varying vec4 vSlip;
varying vec4 vTurf;
varying vec2 vUv;
varying vec4 vTint;
varying vec4 vLook;
varying vec3 vW;
void main() {
  vUv = uv; vTint = tint; vLook = look; vW = position; vSlip = slip; vTurf = torn;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  #include <fog_vertex>
  vec3 ray = normalize(mvPosition.xyz);
  float s = max(abs(dot(ray, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz))), 0.04);
  mvPosition.xyz -= ray * (${LIFT_DEPTH.toFixed(3)} / s);      // ${LIFT_DEPTH} m higher, as far as depth goes
  gl_Position = projectionMatrix * mvPosition;
}`;
const FRAG = /* glsl */ `
#define TILE ${TILE.toFixed(2)}
#define GK ${GK.toFixed(2)}
#include <common>
#include <fog_pars_fragment>
uniform sampler2D map;
uniform vec3 sunDir;
varying vec4 vSlip;
varying vec4 vTurf;
varying vec2 vUv;
varying vec4 vTint;
varying vec4 vLook;
varying vec3 vW;
float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }
float n1(float x) { float i = floor(x), f = fract(x); return mix(h1(i), h1(i + 1.0), f * f * (3.0 - 2.0 * f)); }
// Turf (Martin, 29 Dec 2026, with photographs: "rethink tracks on grass. have a lot of variety which is natural if the car is a bit more light, if it
// bounces down, if it is sideways, if it is straight. make it different avery x meters, fade them together"). One picture of turf (tools/race/turfmarks.py)
// says in which order its blades go, how the bare soil stands and how each blade lies; what the tyre did there, point by point, is the page's to say
// (turfOf below): press, how flat the grass is laid; T.x how much of the turf is torn off, T.y how deep, T.z how much of it lies there dry and
// pulled loose, T.w how dry the soil is. So a mark goes from two faint lines of laid grass to a rut and back without a seam.
// S: which way across the mark the tyre slid, and 1 m of ground towards the sun in the mark's own u and v
uniform sampler2D turf;
#define TH ${(1 / TK).toFixed(3)}
float bare(float x, float g, float tear, float w) { float e = abs(x) / (TH * 1.12); return smoothstep(-w, w, tear * 1.2 - 0.08 - 0.86 * g - 0.42 * e * e * e); }
vec3 turfMark(float press, vec4 T, vec3 S, float grey) {
  float x = vUv.x * 2.0 - 1.0, ax = abs(x), side = S.x * sign(x);
  float far = clamp(fwidth(vUv.x) * 9.0 - 0.12, 0.0, 1.0), w = mix(0.07, 0.45, far);
  vec2 p = vec2(vUv.x, vUv.y * ${(TILE / TURF_L).toFixed(4)}), to = S.yz * (0.014 + 0.036 * T.y);
  vec3 t = texture2D(turf, p).rgb;
  vec2 lit = textureLod(turf, p + to * vec2(1.0, ${(TILE / TURF_L).toFixed(4)}), log2(1.0 + fwidth(vUv.x) * 256.0)).rg;      // the same a little way towards the sun
  float xc = x - 0.1 * S.x * T.x;
  float soil = bare(xc, t.g, T.x, w), there = bare(xc + 2.0 * to.x, lit.g, T.x, w);
  // the grass: laid along the way the tyre went, a shade darker, its blades told apart; and what was torn loose, dry, lying over it
  float band = 1.0 - smoothstep(TH * 0.7, TH * 1.3, ax + (t.g - 0.5) * 0.24);
  vec3 f = mix(vec3(1.0), mix(vec3(0.64, 0.68, 0.55), vec3(0.74, 0.72, 0.7), grey) + (t.b - 0.42) * vec3(0.75, 0.72, 0.5), press * band);
  float loose = T.z * smoothstep(0.38, 0.72, t.b + 0.3 * (0.5 - t.g)) * (1.0 - smoothstep(TH * 1.1, TH * (2.0 + 0.6 * side), ax));
  f *= mix(vec3(1.0), vec3(1.42, 1.16, 0.95), loose);
  // earth rubbed into the blades that still stand by it
  f *= mix(vec3(1.0), vec3(0.66, 0.6, 0.52), (0.85 - 0.7 * grey) * bare(xc, t.g * 0.6 + 0.2, T.x, 0.38));
  f *= 1.0 + 0.16 * (1.0 - soil) * there * (1.0 - far);                 // (the turf's edge that the sun meets)
  // the soil: crumbs and clods lit from the sun's side, in the shade of the turf's edge where it lies deep
  vec3 earth = mix(vec3(0.58, 0.47, 0.38), vec3(1.24, 1.0, 0.8), T.w) * (0.6 + 0.78 * t.r);
  // (grey, dry ground has no fresh earth to show: its own dust, scuffed pale and a little uneven)
  earth = mix(earth, vec3(1.13, 1.08, 1.02) * (0.68 + 0.62 * t.r), 0.88 * grey);
  float rise = clamp((t.r - lit.r) * 2.4, -0.5, 0.6) * (1.0 - far);
  vec3 dug = earth * (1.0 + rise) * (1.0 - 0.14 * T.y) * (1.0 - (0.2 + 0.35 * T.y) * (1.0 - there));
  // (and grass torn off lies on it, dry)
  dug = mix(dug, vec3(1.45, 1.27, 0.98) * (0.6 + 0.6 * t.b), 0.8 * T.z * smoothstep(0.56, 0.78, t.b + 0.12 * T.z));
  f = mix(f, dug, soil);
  // clods thrown out beside it, most to the side the tyre slid to, each with its shade
  float throwK = clamp(T.x * 0.9 + T.y * 0.6 - 0.3, 0.0, 1.0) * (0.55 + 0.45 * side) * (1.0 - smoothstep(0.55, 1.0, ax)) * (1.0 - soil);
  float cut = 1.0 - 0.78 * throwK, lump = smoothstep(cut, cut + 0.12, t.r) * step(0.02, throwK), shade = smoothstep(cut, cut + 0.12, lit.r) * step(0.02, throwK);
  f = mix(f * (1.0 - 0.4 * shade * (1.0 - lump)), earth * (1.0 + rise), lump);
  return f;
}
#ifdef FIRM_BED
uniform sampler2D firmMap;
// a firm bed: firmMap (tools/riga/bikernieki/rx/markpaint.py) has the tread's rubber in stripes (r), loose grit lying on the bed (g, 0.5 none) and where
// a mark has gone and where it has stayed (b). a: how much rubber; tint: its colour; slip: which way the tyre slid, and what is over 1 how much
// grit is torn up, all over the mark (the bed's own marks alone: src/world/riga/bikrxmarks.js)
vec3 firmMark(float a, vec3 tint, float slip) {
  float x = vUv.x * 2.0 - 1.0, ax = abs(x), y = vUv.y * TILE;
  float worn = 0.6 * texture2D(firmMap, vec2(vUv.x * 0.31 + 0.17, y * 0.113)).b + 0.4 * texture2D(firmMap, vec2(vUv.x * 0.5, y * 0.47 + 0.3)).b;
  float tread = texture2D(firmMap, vec2(clamp(x * ${(FK / 2).toFixed(2)} + 0.5, 0.0, 1.0), y * 0.42)).r;
  tread = mix(tread, 0.55 * worn + 0.2, 0.3);
  float d = clamp(a / 0.8, 0.0, 1.0);
  float rub = tread * smoothstep(0.62 - 0.45 * d, 0.95 - 0.45 * d, worn) * (0.35 + 0.65 * d);
  // (the scuffed track: a shade paler, whole in the middle and gone at its edges, with crumbs of the bed along the side the tyre slid to)
  float band = (1.0 - smoothstep(0.55, 1.0, ax + 0.3 * (worn - 0.5))) * smoothstep(0.0, 0.25, a);
  float torn = clamp(abs(slip) - 1.0, 0.0, 1.0);
  float grit = texture2D(firmMap, vW.xz * 0.83).g - 0.5;
  float side = smoothstep(0.45, 0.75, ax) * (1.0 - smoothstep(0.8, 1.0, ax)) * clamp(slip * sign(x), 0.0, 1.0) * d;
  float loose = max(0.7 * side, torn * a * (1.0 - smoothstep(0.35, 1.0, ax)) * smoothstep(0.3, 0.6, worn));
  return mix(vec3(1.0), tint, rub * (1.0 - torn)) * (1.0 + 0.09 * band * (1.0 - torn)) * (1.0 + 1.5 * grit * loose);
}
#endif
#if defined(FIRM_BED) || defined(CLAY)
// The speedway's shale (Martin, 29 Dec 2026: "perhaps the car shoudl leave the exact same deep tracks that look liek the ones there are now?"): the same rut with the same soft
// sides and the same heap beside it as tools/riga/speedway/blender/worn.py presses into its field (track there), in metres, lit by the same sum and coloured by the same figures as
// the worn ones (wornShale in src/world/riga/speedway.js). T: how deep (3 cm), how high the heap (4 cm), half the mark's width (m), how packed. The picture of turf's soil is its clods.
// (height; how much of it is the rut's floor; how much the heap)
vec3 shaleField(vec2 m, float w, vec4 T, float slip, float px) {
  float n = texture2D(turf, vec2(m.x * 0.9 + 0.5, m.y * 0.31)).r;
  float e = abs(m.x) - 0.5 * w + 0.07 * (n - 0.5), so = max(0.05, px), rw = 0.075 + 0.5 * px;
  float inn = 1.0 - smoothstep(-so, so, e), x = (e - 0.07) / rw;
  float rim = exp(-x * x) * (0.075 / rw) * clamp(1.0 + 1.1 * slip * clamp(m.x / 0.1, -1.0, 1.0), 0.0, 1.7) * (0.75 + 0.5 * n);
  return vec3(-0.03 * T.x * inn + 0.04 * T.y * rim + 0.006 * n * rim * step(0.01, T.y), inn, rim);
}
#ifdef CLAY
// Tapa's damp clay keeps the print of the tread itself (Martin, 30 Dec 2026, of a draft whose print had long bars at a slant: "screenshot has more tractor-y ones"): a gravel tyre's, five rows
// of small blocks over the width, each row a little on from the next, some 4 cm along with thin walls of clay between them. (how high the clay stands between the blocks, 0 to 1)
float treadOf(vec2 m, float w) {
  float u = (m.x / w + 0.5) * 5.0, c = floor(u), s = m.y / 0.043 + 0.5 * mod(c, 2.0) + 0.22 * (u - 2.5) * (c < 2.0 ? -1.0 : 1.0), r = floor(s);
  vec2 q = abs(vec2(u - c, s - r) - 0.5);
  float wall = max(smoothstep(0.36, 0.47, q.x), smoothstep(0.30, 0.44, q.y));
  // (the middle blocks have a fine slit across them)
  float slit = 0.45 * (1.0 - smoothstep(0.02, 0.07, q.y)) * step(0.5, c) * step(c, 3.5);
  return max(wall, slit) * step(0.0, u) * step(u, 5.0);
}
#endif
vec3 shaleMark(float a, vec4 T, vec3 S) {
  float hw = max(T.z, 0.12), w = 2.0 * hw / ${SK.toFixed(2)};
  vec2 m = vec2((vUv.x * 2.0 - 1.0) * hw, vUv.y * TILE), sun = normalize(vec2(S.y * 2.0 * hw, S.z * TILE) + 1e-5);
  float px = fwidth(m.x), d = max(0.03, 0.6 * px);
  vec3 h = shaleField(m, w, T, S.x, px), up = shaleField(m + sun * d, w, T, S.x, px);
  float lie = clamp(1.0 - 0.8 * a * (up.x - h.x) / d, 0.6, 1.17);
  float edge = 1.0 - smoothstep(0.86, 1.0, abs(vUv.x * 2.0 - 1.0));
  float lo = edge * a * smoothstep(0.24, 0.75, h.z * T.y * 1.6), pk = a * T.w * h.y * (1.0 - lo) * (0.45 + 0.7 * texture2D(turf, vec2(vUv.x * 0.6 + 0.2, m.y * 0.045)).b);
  #ifdef CLAY
  // (the print is there where the tyre rolled, rubbed out as it slides; here and there the ground was too dry to take it)
  float take = a * h.y * (1.0 - smoothstep(0.008, 0.03, px)) * (1.0 - smoothstep(0.25, 0.7, abs(S.x))) * (1.0 - smoothstep(0.75, 1.0, T.x)) * smoothstep(0.3, 0.55, texture2D(turf, vec2(vUv.x * 0.2 + 0.4, m.y * 0.071)).r + 0.2);
  if (take > 0.01) {
    float e = max(0.005, 0.7 * px), t = treadOf(m, w);
    lie *= clamp(1.0 - 0.6 * take * (treadOf(m + sun * e, w) - t), 0.55, 1.35) * (1.0 + 0.24 * take * (t - 0.4));
  }
  return pow(lie, 1.45) * mix(vec3(1.0), vec3(0.60, 0.565, 0.53), pk) * mix(vec3(1.0), vec3(1.05, 1.0, 0.95), lo);
  #else
  return pow(lie, 1.45) * mix(vec3(1.0), vec3(0.65, 0.585, 0.52), pk) * mix(vec3(1.0), vec3(1.13, 1.105, 1.065), lo);
  #endif
}
#endif
// gravel and dirt: q.x across the swept band's share of the mark (the band to about +-0.64, stones thrown out beyond),
// slip: which way across the mark the tyre slid (+ towards u = 1); a: the mark's strength (low where it fades in or out)
vec3 gravelMark(float a, vec4 sk, vec2 gu, vec2 gv, float slip) {
  vec3 one = vec3(1.0);
  float d = clamp(a / 0.85, 0.0, 1.0);
  float roll = 1.0 - smoothstep(0.2, 0.34, a);
  float sc = 1.8 / GK, tH = 0.55 * sc;
  vec2 q = vec2(vUv.x * 2.0 - 1.0, vUv.y * TILE);
  float sx = q.x >= 0.0 ? 1.0 : -1.0, ax = abs(q.x);
  float hs = clamp(1.0 + 0.95 * slip * sx, 0.12, 1.95) * (1.0 - 0.6 * roll);
  // the band: the firm ground under the loose stones, darker and browner, its edges feathered and wandering a little
  float wob = (n1(q.y * 4.0 + step(0.0, q.x) * 17.0) - 0.5) * 0.07 * sc;
  float band = 1.0 - smoothstep(tH - 0.5 * sc, tH + 0.2 * sc, ax + wob);
  vec3 f = mix(one, vec3(0.76, 0.7, 0.63) * (0.92 + 0.16 * sk.g), band * mix(0.45 + 0.5 * d, 0.35, roll));
  // the stones pushed aside: a soft heap beside it, a shade lighter, a few darker stones in it
  float bw = 0.09 * sc * (0.7 + 0.5 * hs);
  float heap = exp(-pow((ax + wob - tH - 0.06 * sc - bw) / bw, 2.0)) * min(hs, 1.4);
  vec2 si = floor(vec2(q.x * 0.1 * GK, q.y) * 38.0);
  float sh = fract(sin(dot(si, vec2(12.9898, 78.233))) * 43758.5453);
  f *= 1.0 + 0.1 * heap * (0.7 + 0.6 * sk.g) - 0.25 * heap * step(0.8, sh);
  // stones thrown out of a hard slide, lying on the gravel beyond the heap, mostly on the side it slid to; each lit on
  // the sun's side, with its shadow
  vec2 cg = vec2(q.x * 0.1 * GK, q.y) * 16.0, ci = floor(cg), cf = fract(cg) - 0.5;
  float ha = fract(sin(dot(ci, vec2(41.3, 289.1))) * 43758.5453), hb = fract(sin(dot(ci, vec2(17.7, 113.9))) * 23421.631);
  float beyond = smoothstep(tH + 0.1 * sc, tH + 0.22 * sc, ax);
  float outSide = clamp(0.25 + 0.75 * slip * sx, 0.0, 1.0);
  float p = 0.55 * smoothstep(0.35, 0.9, d) * beyond * mix(0.35, 1.0, outSide) * (1.0 - smoothstep(0.75, 1.0, ax) * 0.6);
  if (hb < p) {
    vec2 cq = (cf - (vec2(ha, hb) - 0.5) * 0.5) * 8.0;
    float r = 0.9 + 1.6 * fract(ha * 7.13);
    vec2 du = gu / max(length(gu), 1e-6), dv = gv / max(length(gv), 1e-6);
    vec2 sm = vec2(dot(sunDir.xz, du), dot(sunDir.xz, dv));
    float shadow = 1.0 - smoothstep(r * 0.5, r, length(cq + sm * r * 1.1));
    float body = 1.0 - smoothstep(r * 0.7, r, length(cq));
    vec2 l = cq / r;
    vec3 nc = normalize(vec3(l.x * du.x + l.y * dv.x, 0.8, l.x * du.y + l.y * dv.y));
    float cl = (0.5 + max(dot(nc, sunDir), 0.0)) / (0.5 + max(sunDir.y, 0.05));
    f *= 1.0 - 0.4 * shadow * (1.0 - body);
    f = mix(f, vec3(fract(hb * 13.7) > 0.45 ? 1.15 : 0.7) * cl, body);
  }
  return f;
}
void main() {
  // how the mark's u (across) and v (along) change per metre on the ground, from how they and the ground position
  // change across the screen (worked out here, before any branch, where screen derivatives are well defined)
  vec2 px = dFdx(vW.xz), py = dFdy(vW.xz);
  float det = px.x * py.y - px.y * py.x;
  det = abs(det) < 1e-12 ? 1e-12 : det;
  vec2 ux = vec2(dFdx(vUv.x), dFdy(vUv.x)), vx = vec2(dFdx(vUv.y), dFdy(vUv.y));
  vec2 gu = vec2(py.y * ux.x - px.y * ux.y, px.x * ux.y - py.x * ux.x) / det;
  vec2 gv = vec2(py.y * vx.x - px.y * vx.y, px.x * vx.y - py.x * vx.x) / det;
  vec4 sk = texture2D(map, vUv);
  vec3 tint = vTint.rgb;
  float a = vTint.a;
  float wR = max(0.0, 1.0 - vLook.x - vLook.y - vLook.z - vLook.w);
  vec3 one = vec3(1.0);
  #ifdef FIRM_BED
  float firm = max(0.0, -vLook.z);
  float shale = max(0.0, -vLook.w);
  wR = max(0.0, wR - 2.0 * (firm + shale));
  vec3 f = one * (wR + vLook.y + abs(vLook.z) + vLook.x + abs(vLook.w));
  if (shale > 0.001) f -= shale * (one - shaleMark(a, vTurf, vSlip.xyz));
  if (firm > 0.001) f -= firm * (one - firmMark(a, tint, vSlip.x));
  #elif defined(CLAY)
  float shale = max(0.0, -vLook.w);
  wR = max(0.0, wR - 2.0 * shale);
  vec3 f = one * (wR + vLook.y + vLook.z + vLook.x + abs(vLook.w));
  if (shale > 0.001) f -= shale * (one - shaleMark(a, vTurf, vSlip.xyz));
  #else
  vec3 f = one * (wR + vLook.y + vLook.z + vLook.x + vLook.w);
  #endif
  // rubber
  f -= wR * (one - mix(one, tint, a * sk.r));
  // setts and block paving: rubber on the stones' tops, none in the joints, each stone its own share
  if (vLook.x > 0.001) {
    vec2 g = vec2(vUv.x * 2.6, vUv.y * 13.0);
    g.y += 0.5 * mod(floor(g.x), 2.0);
    vec2 q = fract(g), id = floor(g);
    float joint = smoothstep(0.0, 0.16, q.x) * smoothstep(0.0, 0.16, 1.0 - q.x) * smoothstep(0.0, 0.12, q.y) * smoothstep(0.0, 0.12, 1.0 - q.y);
    float stone = 0.55 + 0.45 * fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
    f -= vLook.x * (one - mix(one, tint, a * sk.r * joint * stone));
  }
  // turf
  if (vLook.y > 0.001) f -= vLook.y * (one - turfMark(a, vTurf, vSlip.xyz, vSlip.w));
  // gravel and dirt: a band swept through the loose stones
  if (vLook.z > 0.001) f -= vLook.z * (one - gravelMark(a, sk, gu, gv, vSlip.x));
  // a muddy tread: lugs across the tyre, angled out from its middle
  if (vLook.w > 0.001) {
    float t = fract(vUv.y * 36.0 + abs(vUv.x - 0.5) * 1.6);
    float lug = smoothstep(0.35, 0.5, t) * smoothstep(0.95, 0.8, t);
    f -= vLook.w * (one - mix(one, tint, a * sk.r * (0.35 + 0.65 * lug)));
  }
  #ifdef USE_FOG
    f = mix(f, one, smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  float al = clamp(max(max(1.0 - f.r, 1.0 - f.g), 1.0 - f.b), 0.0, 1.0);
  gl_FragColor = vec4(max(f - 1.0 + al, 0.0), al);
}`;

// the picture of turf, once the page is up; until it is there a grass mark is the same in plain tones
function turfPicture(uniform, phone) {
  uniform.value = new THREE.DataTexture(new Uint8Array([90, 128, 108, 255]), 1, 1);
  uniform.value.needsUpdate = true;
  fetch(`${import.meta.env.BASE_URL}data/litter/turf${phone ? '-s' : ''}.webp`, { priority: 'low' })
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); })
    .then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))
    .then((pic) => jobs.add(function* () {
      const t = new THREE.Texture(pic);
      t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = phone ? 2 : 4; t.needsUpdate = true;
      yield 'frame';
      jobs.sendNow(t);
      const was = uniform.value;
      uniform.value = t; was.dispose();
    }, 'tyre marks: turf'), (e) => console.warn(`the picture of turf did not come (${e.message})`));
}

export function createSkidMarks(world, { phone = false } = {}) {
  const MAX = phone ? MAX_PHONE : MAX_HERE;
  const pos = new Float32Array(MAX * 4 * 3);
  const col = new Uint8Array(MAX * 4 * 4);
  const uv = new Float32Array(MAX * 4 * 2);
  const lk = new Int8Array(MAX * 4 * 4);
  const sl = new Float32Array(MAX * 4 * 4);
  const tn = new Uint8Array(MAX * 4 * 4);
  const idx = new Uint16Array(MAX * 6);
  for (let q = 0; q < MAX; q++) idx.set([q * 4, q * 4 + 1, q * 4 + 2, q * 4 + 2, q * 4 + 1, q * 4 + 3], q * 6);
  const geo = new THREE.BufferGeometry();
  const aPos = new THREE.BufferAttribute(pos, 3), aCol = new THREE.BufferAttribute(col, 4, true), aUv = new THREE.BufferAttribute(uv, 2), aLook = new THREE.BufferAttribute(lk, 4, true), aSlip = new THREE.BufferAttribute(sl, 4), aTorn = new THREE.BufferAttribute(tn, 4, true);
  const attrs = [aPos, aCol, aUv, aLook, aSlip, aTorn];
  for (const a of attrs) a.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', aPos);
  geo.setAttribute('tint', aCol);
  geo.setAttribute('uv', aUv);
  geo.setAttribute('look', aLook);
  geo.setAttribute('slip', aSlip);
  geo.setAttribute('torn', aTorn);
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const mat = new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, fog: true, defines: RIGA ? { FIRM_BED: 1 } : CLAY ? { CLAY: 1 } : {},
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { map: { value: null }, turf: { value: null }, sunDir: { value: new THREE.Vector3(0.5, 0.44, -0.75).normalize() } }]),
    transparent: true, depthWrite: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
    blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    // (pulled nearer by the slope at least as much as any ground layer is: streetKit's go to -6, groundLayer's -4 and
    // down by half a step per texture)
    polygonOffset: true, polygonOffsetFactor: -7, polygonOffsetUnits: -8,
  });
  mat.uniforms.map.value = markTexture();
  turfPicture(mat.uniforms.turf, phone);
  if (RIGA) { mat.uniforms.firmMap = { value: null }; world.markPaint = mat; }     // (the marks worn into that bed are drawn with it too: src/world/riga/bikrxmarks.js)
  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  haze.inAside(mesh, false);       // (not in the small looks round the car that its paint mirrors, src/reflect.js)

  let next = 0, laidN = 0, wheelN = 0;
  geo.setDrawRange(0, 0);
  // per wheel: the last ribbon point (centre, its two edges, strength, distance along the mark, heading), the
  // look there (pattern weights L, colour C), and the mud the tyre carries
  // (a colour list of its own for each wheel: C is written into, and shared it turned every city's black rubber brown after a drive over grass)
  const wheelSet = () => [0, 1, 2, 3].map(() => ({ on: false, x: 0, z: 0, lx: 0, ly: 0, lz: 0, rx: 0, ry: 0, rz: 0, a: 0, v: 0, tx: 0, tz: 0, hw: TYRE / 2,
    L: [0, 0, 0, 0], C: [...RUBBER], gum: 0, mud: 0, mx: 0, mz: 0, look: LOOK.PAVED, s: 0, slab: 0,
    id: ++wheelN, T: [0, 0, 0, 0], su: 0, sv: 0, grey: 0, greyAt: 0, run: bit(wheelN, 3) * 900, kap: 0, air: false, bump: 0, since: 9 }));
  const mine = wheelSet(), theirs = new Map();

  // the look under a point: what a hand-built place laid there, else the map's surface (0 on water). With y (the
  // car's height), a roof or bridge deck it stands on (ERM roof, world.addSlab / decks) is tarmac, not the grass below
  // Where the world lays gravel of its own over the map (the Majoraadi stage, the Audru rallycross: world.gravelAt), it is
  // gravel as the physics has it (src/cars/physics.js), not the grass or tarmac of the map's grid under it.
  const deck = (x, z, y) => y !== undefined && world.groundAt(x, z, y + 0.4) > world.heightAt(x, z) + 0.3;
  const laid = (x, z) => {
    if (world.shaleAt !== undefined && world.shaleAt(x, z)) return LOOK.SHALE;
    const s = world.surfaceAt(x, z);
    return world.gravelAt && (s !== 1 || world.gravelOverPaved) && s !== 4 && world.gravelAt(x, z) > 0.5 ? (world.firmBed ? LOOK.FIRM : LOOK.GRAVEL) : GRID[s];
  };
  // (a deck the place says is gravel, Rapla's supermoto bridge, is gravel here too: Martin, "convert the bridge gravel to act as gravel")
  // (none in a tunnel under a hill: they lie on the map's ground, src/world/hel/tunnels.js)
  const lookAt = (x, z, y) => (world.inTunnel !== undefined && y !== undefined && world.inTunnel(x, y + 0.4, z) ? 0 : deck(x, z, y) ? (world.surfaceAt(x, z, y) === 2 ? LOOK.GRAVEL : LOOK.PAVED) : 0) || groundLook(x, z) || laid(x, z) || 0;

  // one quad from the wheel's last point to a new one (its look L, colour C)
  function quad(w, lx, ly, lz, rx, ry, rz, a, v, L, C, s, T, su, sv, grey) {
    const o = next * 12, c = next * 16, t = next * 8;
    pos[o] = w.lx; pos[o + 1] = w.ly; pos[o + 2] = w.lz;
    pos[o + 3] = w.rx; pos[o + 4] = w.ry; pos[o + 5] = w.rz;
    pos[o + 6] = lx; pos[o + 7] = ly; pos[o + 8] = lz;
    pos[o + 9] = rx; pos[o + 10] = ry; pos[o + 11] = rz;
    for (let k = 0; k < 4; k++) {
      const old = k < 2, P = old ? w.C : C, Q = old ? w.L : L, U = old ? w.T : T, e = c + k * 4;
      col[c + k * 4 + 3] = (old ? w.a : a) * 255 + 0.5;
      sl[e] = old ? w.s : s; sl[e + 1] = old ? w.su : su; sl[e + 2] = old ? w.sv : sv; sl[e + 3] = old ? w.grey : grey;
      for (let j = 0; j < 4; j++) {
        if (j < 3) col[c + k * 4 + j] = P[j] * 255 + 0.5;
        lk[c + k * 4 + j] = Math.round(Q[j] * 127); tn[c + k * 4 + j] = U[j] * 255 + 0.5;
      }
    }
    uv[t] = 0; uv[t + 1] = w.v; uv[t + 2] = 1; uv[t + 3] = w.v; uv[t + 4] = 0; uv[t + 5] = v; uv[t + 6] = 1; uv[t + 7] = v;
    // only this quad goes to the graphics card again (three.js joins neighbouring ranges), not all 3000
    aPos.addUpdateRange(o, 12); aCol.addUpdateRange(c, 16); aUv.addUpdateRange(t, 8); aLook.addUpdateRange(c, 16); aSlip.addUpdateRange(c, 16); aTorn.addUpdateRange(c, 16);
    next = (next + 1) % MAX; laidN++;
    if (laidN <= MAX) geo.setDrawRange(0, laidN * 6);
    for (const at of attrs) at.needsUpdate = true;
  }

  // the tyre grips again: the mark thins out over a short tail instead of stopping dead
  function close(w) {
    if (w.on && w.a > 0.01 && (w.tx || w.tz)) {
      const L = STEP * 2.2, x = w.x + w.tx * L, z = w.z + w.tz * L, hw = w.hw * 0.8;
      const y = world.groundAt(x, z, w.ly + 0.4) + LIFT;
      quad(w, x + w.tz * hw, y, z - w.tx * hw, x - w.tz * hw, y, z + w.tx * hw, 0, w.v + L / TILE, w.L, w.C, w.s, w.T, w.su, w.sv, w.grey);
    }
    w.on = false;
  }

  // other players' cars (multiplayer.js remotes()) lay marks too, while they are near enough to be seen
  function updateOthers(list, me) {
    for (const o of list) {
      if (!o.tyres || (me && (o.x - me.x) ** 2 + (o.z - me.z) ** 2 > 350 * 350)) continue;
      let set = theirs.get(o.id);
      if (!set) theirs.set(o.id, set = wheelSet());
      update(o, set, !me || (o.x - me.x) ** 2 + (o.z - me.z) ** 2 < 70 * 70);
    }
    if (theirs.size > list.length) for (const [id, set] of [...theirs]) if (!list.some((o) => o.id === id)) { set.forEach(close); theirs.delete(id); }
  }

  // Where turf is torn or laid already (squares of 0.2 m, by a number made of their place; which quad did it, which wheel, how much): a mark over another
  // has little left to tear. The marks multiply the ground, so two whole ones over one another would be a black cross
  const CELLS = 65536, by = new Int32Array(CELLS).fill(-1e9), who = new Uint16Array(CELLS), had = new Uint8Array(CELLS), flat = new Uint8Array(CELLS);
  const cellAt = (x, z) => (Math.imul(Math.floor(x * 5), 73856093) ^ Math.imul(Math.floor(z * 5), 19349663)) & (CELLS - 1);

  // What wheel w does to the grass here, into tT (torn, how deep, dry and loose, how dry the soil) and as its answer how flat the grass is laid.
  // d: m since its last point; v: m/s; k1: how far over its limit the tyre is, rub: how fast its tread slides (m/s); sb: how far across its own way it stands
  // (0 straight, 1 broadside); lean: this wheel's side, -1 or 1; front: that axle
  const tT = [0, 0, 0, 0];
  function turfOf(w, car, x, z, d, v, k1, rub, sb, lean, front) {
    w.run += d; w.since += d;
    const soft = 0.62 * over(x, z, 8, 1) + 0.38 * over(x, z, 2.1, 2), dry = 0.55 * over(x, z, 29, 3) + 0.45 * over(x, z, 4.5, 4);
    // the weight on this wheel, 1 its share standing: a bend leans on the outer pair, brakes on the front, a crest lifts all of them, and a wheel hops over
    // rough ground some seven times a second, further apart the faster it goes
    const g = Math.max(-0.75, Math.min(0.75, v * v * w.kap / 14)), ax = car.ax === undefined ? 0 : Math.max(-0.4, Math.min(0.4, car.ax / 22));
    let W = Math.min(1.8, car.load ?? 1) * (1 - lean * g) * (1 + (front ? -ax : ax));
    W *= 1 + Math.min(0.85, v / 26) * (2 * along(w.run / (0.8 + v * 0.085), w.id) - 1) * (0.6 + 0.6 * soft);
    // down from the air: it digs in, comes up again, and settles
    const b = w.bump, s = w.since;
    let dig = 0;
    if (b > 0) {
      const at = Math.max(0.9, v * 0.14), h = Math.exp(-s / (0.35 * at)) + 0.55 * Math.exp(-(((s - 2.1 * at) / (0.4 * at)) ** 2)), up = Math.exp(-(((s - 1.15 * at) / (0.45 * at)) ** 2));
      W *= (1 + 1.5 * b * h) * (1 - 0.92 * b * up); dig = b * h * (0.6 + 0.6 * soft);
      if (s > 5 * at) w.bump = 0;
    }
    W = Math.max(0, W);
    // how much of it goes on over the next metres: shorter and longer stretches, let into one another
    const near = along(w.run / 1.3, w.id + 71), wide = along(w.run / 6.5, w.id + 133);
    const work = k1 * (0.35 + 0.65 * Math.min(1, rub / 9)) * Math.min(1.7, 0.25 + 0.75 * W);
    const spin = lim(1 - 1.15 * sb) * Math.min(1, rub / Math.max(2, v));        // (a wheel that spins on the spot digs; one dragged across scrapes)
    let torn = lim(work * (0.42 + 0.6 * soft) * (0.4 + 0.6 * near + 0.55 * wide) * (0.92 + 0.2 * sb) + 1.35 * dig);
    let deep = lim(work * (0.25 + 0.95 * spin) * (0.45 + 0.8 * soft) * (0.6 + 0.7 * near) + 1.0 * dig);
    let loose = lim(work * (0.45 + 0.75 * sb) * (1.35 - 0.8 * soft) * (0.45 + 1.1 * (1 - wide)) + 0.3 * dry * (1 - soft) * lim(W));
    let press = lim((0.12 + 0.5 * Math.min(1.5, W)) * (0.62 + 0.6 * soft) * (0.72 + 0.5 * wide) * lim(4 * W) + 0.45 * work);
    // hard grey ground: a wheel scuffs it, opens little of it, and there is hardly any grass to lay flat
    const green = world.greenAt ? world.greenAt(x, z) : -1, grey = green < 0 ? 0 : 1 - lim((green - 0.18) / 0.55);
    w.greyAt += (grey - w.greyAt) * Math.min(1, d * 1.6);
    torn *= 1 - 0.5 * grey; deep *= 1 - 0.85 * grey; loose *= 1 - 0.6 * grey; press *= 1 - 0.6 * grey;
    const c = cellAt(x, z), ago = laidN - by[c], other = ago < MAX && !(who[c] === (w.id & 65535) && ago < 60);
    if (other) { const q = had[c] / 255; torn *= 1 - 0.72 * q; deep *= 1 - 0.5 * q; loose *= 1 - 0.6 * q; press *= 1 - 0.75 * flat[c] / 255; }
    if (!other || torn * 255 > had[c]) had[c] = torn * 255;
    if (!other || press * 255 > flat[c]) flat[c] = press * 255;
    by[c] = laidN; who[c] = w.id;
    tT[0] = torn; tT[1] = deep; tT[2] = loose; tT[3] = lim(0.05 + 0.75 * dry + 0.4 * (along(w.run / 2.6, w.id + 201) - 0.3) - 0.35 * deep + 0.4 * grey);
    return press;
  }

  // And on the speedway's shale, into tT as shaleMark reads it (all but the width): even a rolling tyre sinks in, more in some stretches; one that slides or spins digs deeper and throws
  // out more. Where a track lies already the ground is packed: its colour is not laid on a second time, only what it stands up
  function shaleOf(w, x, z, d, k1, sb) {
    w.run += d;
    const some = 0.45 + 0.75 * along(w.run / 7, w.id) * (0.6 + 0.5 * over(x, z, 5, 5)), dig = k1 * (0.5 + 0.6 * along(w.run / 2.2, w.id + 71));
    const c = cellAt(x, z), old = laidN - by[c] < MAX && !(who[c] === (w.id & 65535) && laidN - by[c] < 60);
    if (!old) had[c] = 0;
    const q = had[c] / 255;
    tT[0] = lim((0.012 * some + 0.011 * dig) / 0.03); tT[1] = lim((0.011 * some + (0.010 + 0.012 * sb) * dig) / 0.04); tT[3] = lim(0.5 + 0.35 * some + 0.2 * dig) * (1 - 0.75 * Math.max(q, world.wornAt !== undefined ? 0.8 * world.wornAt(x, z) : 0));
    had[c] = Math.max(had[c], 255 * lim(0.6 + tT[3])); by[c] = laidN; who[c] = w.id;
  }

  // The rubber wheel w lays on a firm bed here, its colour into tC and as its answer how much of it. hard: how far over its limit the tyre is, 0 to 1
  function firmOf(w, x, z, d, hard) {
    w.gum = Math.max(world.rubberAt ? world.rubberAt(x, z) : 0, w.gum * Math.exp(-d / GUM));
    const g = lim(0.8 * hard * hard + 0.9 * w.gum + 0.7 * (over(x, z, 6, 41) - 0.62));
    for (let j = 0; j < 3; j++) tC[j] = FIRM_DUST[j] + (FIRM_BLACK[j] - FIRM_DUST[j]) * g;
    return 0.56 + 0.28 * g;
  }

  const tL = [0, 0, 0, 0], tC = [0, 0, 0], nL = [0, 0, 0, 0], nC = [0, 0, 0], nT = [0, 0, 0, 0];
  // how far the front tyre's way lies from the rear one's behind it, 0 the same track, 1 one of its own (tx, tz: its way; fx, fz: the car's)
  const apart = (car, tx, tz, fx, fz) => lim(((car.spec.wheelbase || car.a + car.b) * Math.abs(tx * fz - tz * fx) - 0.12) / 0.16);
  let sunX = 0.5, sunZ = -0.75;                        // (the way to the sun over the ground: how long its shade is with it)
  // rolls: whether its wheels lay the grass flat where they only roll (another player's far off do not)
  function update(car, wheels = mine, rolls = true) {
    const live = !car.inWater, v0 = Math.sqrt(car.vx * car.vx + car.vy * car.vy) || 0;
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
    const sx = Math.cos(car.yaw), sz = Math.sin(car.yaw);
    const ht = car.spec.track / 2;
    for (let i = 0; i < 4; i++) {
      const w = wheels[i];
      const front = i < 2;
      const along = front ? car.a : -car.b, side = i % 2 ? ht : -ht;
      const x = car.x + fx * along + sx * side, z = car.z + fz * along + sz * side;
      // mud: picked up on grass and dirt, worn off on hard ground (and quicker on gravel), washed off in water
      if (!live) w.mud = 0;
      else if (!car.airborne) {
        const dm = Math.hypot(x - w.mx, z - w.mz);
        if (dm > 3) { w.mx = x; w.mz = z; }
        else if (dm >= STEP) {
          w.look = lookAt(x, z, car.y);
          w.mud = soft(w.look) ? Math.min(1, w.mud + dm * 0.6) : w.mud * Math.exp(-dm / (hard(w.look) ? 5 : 2.5));
          w.mx = x; w.mz = z;
        }
      }
      // (down from a jump onto a firm bed: a slab of rubber under each tyre)
      if (world.firmBed) {
        if (!live) w.slab = 0;
        else if (car.airborne) { if (car.airTime > 0.25) w.slab = SLAB; }
        else if (w.slab > 0 && lookAt(x, z, car.y) !== LOOK.FIRM) w.slab = 0;
      }
      const down = w.slab > 0 && !car.airborne;
      const k = live ? Math.max((front ? car.skidF : car.skidR) || 0, down ? 0.62 : 0) : 0;
      const print = w.mud > 0.05 && hard(w.look) && !car.airborne;      // a muddy tyre rolling on tarmac
      const grass = live && rolls && w.look === LOOK.GRASS;
      const shale = live && rolls && w.look === LOOK.SHALE;
      // (another player's browser does not say that the car is in the air: its height does)
      const up = (grass || shale) && (car.airborne === undefined ? car.y - world.groundAt(x, z, car.y + 0.4) > 0.35 : car.airborne);
      if (up) { if (car.airTime === undefined || car.airTime > 0.12) w.air = true; }
      else if (w.air) { w.air = false; w.bump = grass ? Math.min(1, 0.35 + (car.landed || 2) / 7) : 0; w.since = 0; }
      const roll = (grass || shale) && !up;
      if (k < 0.08 && !print && !roll) { close(w); continue; }
      const dx = x - w.x, dz = z - w.z, d = Math.hypot(dx, dz);
      if (w.on && d > 3) w.on = false;              // the car was moved: not one mark
      if (w.on && d < (shale ? SHALE_STEP[k < 0.08 ? 0 : 1] : roll && k < 0.08 && w.bump === 0 && w.T[0] < 0.05 ? STEP_ROLL : STEP)) continue;
      const look = lookAt(x, z, car.y);
      if (!look) { w.on = false; continue; }
      // what is laid here: the ground's own look, with mud over it from a tyre that carries some
      const G = LOOKS[look], m = hard(look) ? w.mud : 0;
      const skid = k >= 0.08;
      for (let j = 0; j < 4; j++) tL[j] = G.w[j];
      if (m > 0) { const p = skid ? m * 0.6 : 1; for (let j = 0; j < 4; j++) tL[j] *= 1 - p; tL[3] += p; }
      for (let j = 0; j < 3; j++) tC[j] = G.c[j] + (MUD[j] - G.c[j]) * Math.min(1, m * 1.4);
      const y = world.groundAt(x, z, car.y + 0.4) + LIFT;
      const tyre = car.spec.tyreWidth ? car.spec.tyreWidth[front ? 0 : 1] : TYRE;
      if (!w.on) {
        // a new mark starts from nothing and builds over the next points
        const hw = tyre / 2 * G.k;
        w.T.fill(0); w.kap = 0; w.gum = 0; w.grey = w.greyAt;
        if (look === LOOK.FIRM) firmOf(w, x, z, 0, down ? 1 : 0);
        Object.assign(w, { on: true, x, z, a: down ? 0.55 : 0, v: Math.random() * 64, tx: 0, tz: 0, hw, s: 0,
          lx: x - sx * hw, ly: y, lz: z - sz * hw, rx: x + sx * hw, ry: y, rz: z + sz * hw });
        if (look === LOOK.SHALE) w.T[2] = hw;
        for (let j = 0; j < 4; j++) { w.L[j] = tL[j]; if (j < 3) w.C[j] = tC[j]; }
        continue;
      }
      // strength: how far over the limit the tyre is, and how fast the tread is rubbing; a print: how muddy it is
      let want = 0;
      if (skid) {
        const rub = (front ? car.rubF : car.rubR) ?? 6;
        const k1 = Math.min(1, (k - 0.08) / 0.55);
        const over1 = k1 * k1 * (3 - 2 * k1) * (0.5 + 0.5 * Math.min(1, rub / 7));
        want = (look === LOOK.FIRM ? firmOf(w, x, z, d, down ? 1 : over1) : G.s) * over1;
      }
      if (m > 0) want = Math.max(want, 0.65 * Math.min(1, m * 1.2));
      if (down) { w.slab -= d; want = Math.max(want, 0.72 * Math.min(1, Math.max(0, w.slab) + 0.3)); }
      // the look turns into the next one over about half a metre
      for (let j = 0; j < 4; j++) { nL[j] = w.L[j] + (tL[j] - w.L[j]) * 0.5; if (j < 3) nC[j] = w.C[j] + (tC[j] - w.C[j]) * 0.5; }
      // width: the tyre seen across its path (wider in loose ground: what it throws up beside it)
      const tx = dx / d, tz = dz / d;
      const yawW = car.yaw + (front ? car.steer || 0 : 0);
      const cb = Math.abs(tx * Math.sin(yawW) - tz * Math.cos(yawW)), sb = Math.sqrt(Math.max(0, 1 - cb * cb));
      const onTurf = look === LOOK.GRASS, onShale = look === LOOK.SHALE;
      let wide = Math.max(0.1, tyre * cb + (onTurf || onShale ? PATCH_SOFT : PATCH) * sb), ease = 0.45;
      if (onTurf) {
        const bend = w.tx || w.tz ? (w.tx * tz - w.tz * tx) / d : 0;                    // (1/m, + to the right)
        w.kap += (Math.max(-0.2, Math.min(0.2, bend)) - w.kap) * 0.25;
        const rub = (front ? car.rubF : car.rubR) ?? 6, k1 = lim((k - 0.08) / 0.55);
        want = turfOf(w, car, x, z, d, v0, k1 * k1 * (3 - 2 * k1), rub, sb, i % 2 ? 1 : -1, front);
        // (going straight the rear tyre rolls where the front one did: one track, not two)
        if (front) { const off = apart(car, tx, tz, fx, fz); want *= off + (1 - off) * k1; }
        if (want < 0.02 && w.a < 0.02 && tT[0] < 0.02) { w.x = x; w.z = z; w.tx = w.tz = 0; w.on = false; continue; }
        wide *= 0.8 + 0.22 * Math.min(1, want * 1.5) + 0.2 * tT[1];                      // (a light wheel stands on the middle of its tread, a heavy one sinks in)
        ease = 0.5;
      } else if (onShale) {
        const k1 = lim((k - 0.08) / 0.55);
        want = front ? apart(car, tx, tz, fx, fz) : 1;
        if (want < 0.02 && w.a < 0.02) { w.x = x; w.z = z; w.tx = w.tz = 0; w.on = false; continue; }
        shaleOf(w, x, z, d, k1, sb);
        ease = 0.5;
      } else tT[0] = tT[1] = tT[2] = tT[3] = 0;
      const a = w.a + (want - w.a) * (want > w.a && !onTurf && !onShale ? 0.3 : ease);
      for (let j = 0; j < 4; j++) nT[j] = w.T[j] + (tT[j] - w.T[j]) * (tT[j] > w.T[j] ? 0.48 : 0.4);
      const hw = (w.hw + (wide / 2 * G.k - w.hw) * 0.5);
      const px = -tz, pz = tx;
      if (onShale) nT[2] = hw;
      const lx = x - px * hw, lz = z - pz * hw, rx = x + px * hw, rz = z + pz * hw;
      const v = w.v + d / TILE;
      if (!w.tx && !w.tz) {
        // the first point was laid across the car: turn it across the path now that there is one
        const h0 = w.hw; w.lx = w.x - px * h0; w.lz = w.z - pz * h0; w.rx = w.x + px * h0; w.rz = w.z + pz * h0;
      }
      // which way across the mark the tyre slid over the ground (+ towards its right edge): where the stones went
      const hx = Math.sin(yawW), hz = -Math.cos(yawW), th = tx * hx + tz * hz, hp = hx * px + hz * pz;
      const s = w.s + (Math.max(-1, Math.min(1, -2.2 * th * hp)) - w.s) * 0.4;
      const su = (sunX * px + sunZ * pz) / (2 * hw), sv = (sunX * tx + sunZ * tz) / TILE;
      // (over ruts and a banked bend each edge as high as the ground is there)
      const yl = onShale ? world.groundAt(lx, lz, y + 0.4) + LIFT : y, yr = onShale ? world.groundAt(rx, rz, y + 0.4) + LIFT : y;
      quad(w, lx, yl, lz, rx, yr, rz, a, v, nL, nC, s, nT, su, sv, w.greyAt);
      w.grey = w.greyAt;
      w.s = s; w.su = su; w.sv = sv;
      w.x = x; w.z = z; w.a = a; w.v = v; w.tx = tx; w.tz = tz; w.hw = hw; 
      for (let j = 0; j < 4; j++) { w.L[j] = nL[j]; w.T[j] = nT[j]; if (j < 3) w.C[j] = nC[j]; }
      w.lx = lx; w.ly = yl; w.lz = lz; w.rx = rx; w.ry = yr; w.rz = rz;
    }
  }

  // the way to the sun (sky.js createLights' sunOffset)
  const setSun = (v) => { const S = mat.uniforms.sunDir.value.copy(v).normalize(), h = Math.sqrt(S.x * S.x + S.z * S.z) || 1, k = Math.min(1.6, 0.9 * h / Math.max(0.1, S.y)) / h; sunX = S.x * k; sunZ = S.z * k; };
  return { mesh, update: (car) => update(car), updateOthers, get count() { return next; }, get laid() { return laidN; }, lookAt, setSun };
}
