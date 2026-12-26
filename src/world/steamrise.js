// The steam out of Finland's covers, drains and chimneys (Martin, 26 Dec 2026, of the first one: "a bit perhaps copy paste and repeating some
// elementss? make moreof a prgression perhaps or fade or transition to some parts of the steam when it is going up and a bit more milky parts and
// longer flowing lines? you can go nuts and think freely of some 2-3 alternatives to use"). What repeated: a column read the mist's small noise in a
// straight line up, and that picture comes round every metre or so, so one tuft stood over itself three to six times. Here each read goes askew through it, so
// what comes round is another slice, and the lines and the body are bent by a slower read first, as smoke is.
//
// Three things are worked out in each pixel: fine jets out of the lid's holes, a soft milky body, and long lines drawn out along the flow. A form is how much of each
// there is at the foot, half way and at the head, so all three are one program:
//   0 RISE   jets, that join into milk, that is drawn out into long lines and gone
//   1 SILK   long lines from the lid to the head, that wind round each other, a little milk between them
//   2 MILK   a soft low body that wells over the rim and stands, its head let go in a few lines
// Used by src/world/steam.js in the place of its own two (`rise`): the same copies, the same figures. Four reads of the noise a pixel, a phone's two.
//
// How much, and which (he, the same day: "it looks god, could you reduce the intensity of tis. so lets say every 10th manhole cover has the current amount and
// all others less with varied degrees", then "you can add all three types of steam with almost similar frequncey. but keep the varied amount of it"): `share`
// below, by where the cover lies, so each is the same one every time. Chimneys and vents are RISE at the strength they had.
import { WIND_GLSL } from './wind.js';

export const STEAM_FORMS = ['RISE', 'SILK', 'MILK'];
//            jets, milk at the foot, half way, the head;  lines at the foot, half way, the head, how fine;   height, width, how far it leans and winds, the skirt on the ground
const FORM = [
  [[1.0, 0.30, 1.05, 0.22], [0.12, 0.40, 1.60, 1.0], [1.55, 1.10, 1.45, 0.0]],
  [[0.25, 0.10, 0.16, 0.10], [1.0, 1.0, 1.0, 1.25], [1.60, 0.95, 1.35, 0.0]],
  [[0.0, 1.15, 0.95, 0.30], [0.0, 0.12, 0.55, 0.8], [1.10, 1.45, 0.90, 0.55]],
];
const forms = (i) => `vec4[3](${FORM.map((f) => `vec4(${f[i].map((v) => v.toFixed(2)).join(', ')})`).join(', ')})`;
const hash = (x, z) => { const h = Math.sin(x * 41.3 + z * 289.1) * 24634.6345; return h - Math.floor(h); };
export const STEAM_RISE = {
  rows: 14,
  // a cover's or a drain's own share: one in ten as strong as they all were at first, the rest anything from a breath to half, whichever its form is; the three
  // forms nearly as often. out: [how strongly, which form]
  share(x, z, k, out) {
    const r = hash(x, z), q = hash(z, x);
    out[0] = r < 0.1 ? 0.75 + 0.25 * k : 0.07 + 0.43 * q * q;
    const f = (r * 97.3) % 1;
    out[1] = f < 0.36 ? 0 : f < 0.68 ? 1 : 2;
  },
};

STEAM_RISE.vert = (kinds) => /* glsl */ `
attribute vec4 aAt;       // where its foot is; how strongly
attribute vec4 aLook;     // how high, how wide at the foot and the head (m), how far it leans
attribute vec4 aOwn;      // its own number, how thick, how much lamplight falls on it, its kind and 8 times its form
attribute float aTorn;    // how much a car has just torn it
uniform vec3 uCam, uSun;
uniform float uTime, uReach[${kinds}], uAmt;
uniform vec2 uCarWay;
const vec4 MILK[3] = ${forms(0)}, LINES[3] = ${forms(1)}, SHAPE[3] = ${forms(2)};
vec4 shape;
varying vec4 vMilk, vLines;
varying vec3 vP;          // across (m from its middle: handed over so, or each row of the strip put a kink in the lines), up (0 to 1), how wide here (m)
varying vec4 vK;          // how much of it, its number, its lamplight, towards the sun
varying float vH, vFar;   // metres up, how far off
varying float vS;         // how many times a cover's it is: a chimney's plume is that one, larger and slower, not the same small tufts on a big sheet
${WIND_GLSL}
// where the middle of it is at a share y of its way: it leans the more the higher, and winds as it goes: two slow bends that travel up it
vec3 middle(float y, float H, float w, float s, float gust) {
  float h = y * H, up = pow(h, 1.1), turn = uTime * 0.9;
  vec2 lean = uWind.xy * aLook.w * shape.z * gust * pow(y, 1.7) * 1.25;
  float bend = (0.10 * sin(up * 1.5 - turn + s) + 0.16 * sin(up * 0.72 - turn * 0.62 + s * 2.3)) * smoothstep(0.0, 1.8, h) * w * 1.3;
  lean += vec2(-uWind.y, uWind.x) * bend + uCarWay * aTorn * (0.6 + 1.6 * y);
  return aAt.xyz + vec3(lean.x, h * (1.0 - 0.16 * gust * y * step(4.0, aLook.w)), lean.y);
}
void main() {
  float y = position.y, far = distance(uCam, aAt.xyz), s = aOwn.x * 6.283;
  int own = int(aOwn.w), form = own / 8;
  vMilk = MILK[form]; vLines = LINES[form]; shape = SHAPE[form];
  // (thick for some twenty seconds, then thin, each in its own time)
  float breath = 0.45 + 0.55 * smoothstep(-0.5, 0.55, sin(uTime * (0.20 + 0.11 * aOwn.x) + s * 5.0) + 0.35 * sin(uTime * 0.61 + s * 3.0));
  float k = uAmt * aAt.w * breath * aOwn.y * (1.0 - smoothstep(0.6, 1.0, far / (uReach[own - 8 * form]))) * smoothstep(1.2, 5.0, far) * (1.0 - 0.75 * aTorn);
  float H = aLook.x * mix(1.0, shape.x, step(aLook.x, 9.0)) * (0.86 + 0.28 * fract(aOwn.x * 7.3)), h = y * H;
  vS = max(1.0, aLook.z / 1.5);
  vK = vec4(k, aOwn.x, aOwn.z, 0.0); vH = h; vFar = far; vP = vec3(position.x, y, 1.0);
  if (k < 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float gust = 0.45 + 0.75 * gustAt(aAt.xz);
  float w = mix(aLook.y * 1.25, aLook.z * 1.35, pow(y, 0.75)) * shape.y * (1.0 + 0.5 * aTorn) + shape.w * exp(-h * 5.0);
  vec3 p = middle(y, H, w, s, gust), to = p - uCam, way = vec3(uWind.xy * aLook.w * shape.z * gust * 1.5 * pow(y, 0.7), H).xzy;
  // (spread square to its own way as the eye sees it, its bends left out: spread level, one that lies down the wind was a line with a hard upper edge)
  vec3 side = cross(normalize(way), normalize(to)) + 0.08 * normalize(cross(vec3(0.0, 1.0, 0.0), to));
  p += normalize(side) * position.x * w;
  vP.x = position.x * w; vP.z = w;
  float a = max(dot(normalize(p - uCam), uSun), 0.0);
  vK.w = a * a * a;
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;

STEAM_RISE.frag = /* glsl */ `
precision highp sampler3D;
uniform sampler3D tNoise;
uniform vec3 uCol, uLamp, uSunCol;
uniform float uTime;
uniform vec2 uHaze;
varying vec4 vMilk, vLines;
varying vec3 vP;
varying vec4 vK;
varying float vH, vFar, vS;
// (the noise's points eased between: read plainly, a line bent by it has a corner at each)
vec2 body(vec3 p) { p = p * 32.0 - 0.5; vec3 i = floor(p), f = p - i; return texture(tNoise, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 32.0).rg; }
float atHeight(vec3 k, float y) { return y < 0.42 ? mix(k.x, k.y, smoothstep(0.04, 0.42, y)) : mix(k.y, k.z, smoothstep(0.42, 0.95, y)); }
void main() {
  float y = vP.y, w = vP.z / vS, s = vP.x / vS, up = vH / vS, seed = vK.y;
  float side = 1.0 - smoothstep(0.72, 1.0, abs(s) / w);
  // (seconds since it left the lid: quick at the foot, slower the higher)
  float go = pow(up, 1.22) * 0.86 - uTime / (0.5 + 0.5 * vS);
  // the slow read that bends all the rest, askew through the noise so that no slice of it comes twice up a column
  vec2 a = body(vec3(s * 0.20 + seed * 3.7, go * 0.135 + seed * 5.1, seed * 7.0 + go * 0.043)) - vec2(0.5, 0.42);
  if (fract(seed * 13.7) > 0.5) a.x = -a.x;
  float grow = smoothstep(0.05, 2.4, up), yy = clamp(y + a.y * 0.30 * smoothstep(0.0, 0.3, y), 0.0, 1.0);
  float X = s + a.x * w * (0.25 + 0.95 * grow), e = X / (0.46 * w), env = exp(-e * e * 1.7) * side;
  if (env < 0.01) discard;
  // the milky body: soft billows, never an edge in them, thinner by patches the higher
  vec2 b = body(vec3(X * 0.42 / (0.55 + 0.35 * w) + seed * 2.0, go * 0.31 + a.y * 0.35, seed * 5.0 + go * 0.087));
  float n = 0.62 * b.r + 0.38 * b.g, milk = env * smoothstep(0.12 + 0.30 * y, 0.95, 0.50 * env + 0.78 * n);
  // the long lines: where a noise drawn out ten times along the flow passes its middle
  float lx = X * vLines.w / (0.30 + 0.42 * w) + (b.r - 0.5) * 0.42 * grow;
#ifdef STEAM_LITE
  float r1 = 1.0 - abs(2.0 * fract(lx * 1.6 + a.x * 1.4 + seed) - 1.0), lines = env * r1 * r1 * r1 * (0.45 + 0.9 * b.g);
#else
  float c1 = texture(tNoise, vec3(lx * 0.95 + seed, go * 0.055 + 0.3, seed * 9.0 + go * 0.021)).r;
  float c2 = texture(tNoise, vec3(lx * 1.7 - a.y * 0.5 + seed * 4.0, go * 0.083 + 0.7, seed * 3.0 - go * 0.031)).r;
  float r1 = max(0.0, 1.0 - abs(c1 - 0.52) * 6.5), r2 = max(0.0, 1.0 - abs(c2 - 0.5) * 7.0);
  float lines = env * (r1 * r1 * smoothstep(0.25, 0.65, b.r) + r2 * r2 * 0.8 * smoothstep(0.62, 0.25, b.r) + 0.12 * c1);
#endif
  // the jets out of the lid's holes: fine and quick, gone where they join
  float jet = 0.5 + 0.34 * cos(s * 41.0 + a.x * 6.0 + seed * 19.0) + 0.26 * cos(s * 23.0 - a.y * 7.0 + seed * 31.0);
  jet = jet * jet * exp(-up * 2.6) * exp(-s * s * 22.0) * (0.35 + 0.95 * b.r) * vMilk.x;
  float o = milk * atHeight(vMilk.yzw, yy) + lines * atHeight(vLines.xyz, yy) + jet;
  // (it is let go bit by bit: the thick of it last)
  float head = 1.0 - yy;
  o *= vK.x / (0.6 + 0.4 * vS) * smoothstep(0.0, 0.14, up - 0.12 * s * s / (w * w)) * smoothstep(0.0, 0.75, head) * (0.55 + 0.45 * head) * (1.0 - 0.94 * smoothstep(uHaze.x, uHaze.y, vFar));
  o = 0.82 * (1.0 - exp(-3.6 * o));
  if (o < 0.004) discard;
  // (white at its foot, the sky's own colour in its head, so it ends in the air and not at an edge)
  vec3 c = mix(uCol * (0.80 + 0.55 * n), uCol * vec3(0.80, 0.96, 1.0), smoothstep(0.35, 1.0, yy)) + uSunCol * vK.w * (1.0 - 0.5 * o) + uLamp * vK.z * (0.60 + 0.45 * n) * (1.0 - 0.60 * y);
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * o, o);
}`;
