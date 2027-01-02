// The picture built up over several frames (Martin, 22 Dec 2026, of the review of Strada Passo Sera: "Do 1 2 5 6 7 8 ...
// under fin=1"; the first of its ideas). Each frame is drawn a different fraction of a pixel to the side (`begin`, a set
// row of places), and a pass over the screen (`resolve`) lays its samples into a picture kept from the frame before, moved
// to where each point stands now. So every pixel of the kept picture is the mean of some ten places inside it: edges,
// leaves, wires and lines at a distance are smooth and stand still, and a frame drawn with fewer pixels than the screen
// (a phone's, or any while the card is at its limit) fills in the finer ones between over a few frames.
//
// - Where a point stood in the frame before is worked out from its depth (the frame keeps a depth picture for it) and
//   the camera's two places; what stands on a car (the player's, the nearest others': a box each) by the car's own; the sky
//   by the camera's turn alone; the far ground, whose depth is one value (src/world/backdrop.js), by a level plane.
// - What is kept is held inside the range of what the nine pixels round it show now (their mean and spread), so what has
//   come out from behind something, or has changed, does not trail.
// - The kept pictures (two, taken in turn) are the canvas's size whatever the frame's, so a frame drawn less sharp for a
//   while (src/dynres.js, src/hold.js, a graphics level) loses nothing of them. Eight bits a colour: what a frame adds is
//   under a step of eight bits where little changes, so it is rounded by chance, as often up as its share says.
// - Four samples of edge smoothing on a computer (16 bytes a pixel and more, all read back each frame) go for it.
// The idea and the order of the steps are as in games' temporal smoothing generally; Strada (MIT, Leonxlnx) showed it runs
// on phones. No line of its code is here. `?taa=0` the frame as before; `__game.look.taa` to compare in place.
import * as THREE from 'three';
import { pattern, turned, still } from './pattern.js';
import { createCorner, CORNER_READ } from './corner.js';
import { RIGA } from './city.js';

export const CARS = RIGA ? 8 : 4;       // boxes of cars at most (the player's first; Riga's trams go by in sections, src/world/lines.js)
const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
export const LAMP_MAX = 14;       // the most light the picture of the street lamps' light can say (src/lamplight.js; kept as a square root)
const ROAD = 0.04, KERB = 0.2;    // m over the road under a car: what is lower is the road, and up to the second what lies flat is ground too
// Where a point of the camera's space (v, its depth in the depth picture z) stood on the screen in the frame before, and
// which car it belongs to, if any. A car leans in a bend, dips under brakes and squats: its box leans with it, and the
// road on the side it leans to came to lie inside. That strip of road was then moved along with the car, frame by frame,
// and stayed behind on the road as a darker, smoother patch with straight edges, one a frame's way long: "stepped shadows
// on higher speeds" (Martin, 24 Dec 2026). So the road under each car is said as a plane of its own (uCarRoad, in the
// car's space), and what lies on it is never the car's, however the car leans.
//
// And on stairs (Martin, 30 Dec 2026, of the great steps before Helsinki's cathedral: "shade when driving up stairs"): each step stands out of
// that plane and its front faces the car, so the steps inside the box, a hand's breadth round the body, passed for the car's own, went along
// with it and had no shade: a pale frame round the car. So where the ground under the car is as steep as stairs are (no street is), what is
// low and stands outside the body and its tyres is the ground's (`besideCar`, the corner shade's too; `uCarWide`: how far out those reach, 0 off stairs).
export const BESIDE = /* glsl */ `
bool besideCar(vec3 c, float wide, float hl) { return wide > 0.0 && c.y < 0.3 && (abs(c.x) > wide || abs(c.z) > hl - 0.1); }      // (0.1: a bumper reaches some 0.33 m past the length, the box 0.45)
`;
const WAS = /* glsl */ `
uniform mat4 uWas;            // the camera's space to the screen of the frame before
uniform vec4 uGround;         // the level plane under the camera, in the camera's space
uniform int uCars;
uniform mat4 uCarIn[${CARS}], uCarWas[${CARS}];
uniform vec3 uCarLo[${CARS}], uCarHi[${CARS}];
uniform vec4 uCarRoad[${CARS}];
uniform float uCarWide[${CARS}];
${BESIDE}
float onCar = 0.0;            // (1 where the point last asked for is a car's)
vec3 spot(ivec2 q) {          // the place, in the camera's space, a texel of the frame shows
  float z = texelFetch(tDepth, clamp(q, ivec2(0), ivec2(uSize) - 1), 0).r;
  vec4 e = uInv * vec4((vec2(q) + 0.5 + uJit) / uSize * 2.0 - 1.0, min(z, 0.99999) * 2.0 - 1.0, 1.0);
  return e.xyz / e.w;
}
vec3 faceAt(ivec2 q, vec3 c) {      // the way the surface there (c, its place) faces: from the nearer neighbour of each two, so an edge does not bend it
  vec3 r = spot(q + ivec2(1, 0)) - c, l = c - spot(q - ivec2(1, 0)), u = spot(q + ivec2(0, 1)) - c, o = c - spot(q - ivec2(0, 1));
  vec3 n = cross(abs(r.z) < abs(l.z) ? r : l, abs(u.z) < abs(o.z) ? u : o);
  return n / max(length(n), 1e-9);
}
vec4 wasAt(vec3 v, float z, ivec2 q) {      // (q: the texel v was read from)
  if (z > 0.999999) {
    float down = dot(uGround.xyz, v);
    return down < -0.001 * length(v) ? uWas * vec4(v * (-uGround.w / down), 1.0) : uWas * vec4(v, 0.0);
  }
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    vec3 c = (uCarIn[i] * vec4(v, 1.0)).xyz;
    if (any(lessThan(c, uCarLo[i])) || any(greaterThan(c, uCarHi[i]))) continue;
    float up = dot(uCarRoad[i], vec4(c, 1.0));
    if (up < ${ROAD.toFixed(2)} || (up < ${KERB.toFixed(2)} && dot(faceAt(q, spot(q)), uGround.xyz) > 0.8)) continue;
    if (besideCar(c, uCarWide[i], uCarHi[i].z)) continue;
    onCar = 1.0;
    return uCarWas[i] * vec4(c, 1.0);
  }
  return uWas * vec4(v, 1.0);
}
`;
const FRAG = /* glsl */ `
precision highp float;
precision highp int;
uniform sampler2D tNow, tPast;
uniform highp sampler2D tDepth;
uniform vec2 uSize, uOut;     // the frame's pixels, the kept picture's
uniform vec2 uJit;            // how far to the side this frame was drawn, in its own pixels
uniform float uFine;          // the kept picture's pixels to one of the frame's, squared
uniform float uKeep;          // 0: nothing kept (the first frame, a cut)
uniform float uAdd;           // how much of a frame goes in where a sample lies right on the pixel
uniform vec3 uPat;            // (src/pattern.js)
uniform mat4 uInv;            // the screen to the camera's space
in vec2 vUv;
out vec4 outColor;
${WAS}
uniform float uCarGo[${CARS}];      // how far each car has gone since the frame before (m)
#ifdef CORNERS
${CORNER_READ}
#endif
// Whether a car that drives may have shaded this place a frame ago, or does now: its soft shade and the sun's reach about
// as far as it is high. 0 to 1, by how fast it goes
float shadeBy(vec3 v) {
  float k = 0.0;
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    vec3 c = (uCarIn[i] * vec4(v, 1.0)).xyz, m = vec3(uCarHi[i].y * 1.2 + uCarGo[i], 0.5, uCarHi[i].y * 1.2 + uCarGo[i]);
    if (all(greaterThan(c, uCarLo[i] - m)) && all(lessThan(c, uCarHi[i] + m))) k = max(k, smoothstep(0.02, 0.15, uCarGo[i]));
  }
  return k;
}
#ifdef SOAKED
// Whether a car that drives stands mirrored in the wet road here, or did a frame ago (src/wetmirror.js; 0 to 1 by how fast it goes). What a wet
// road shows of a car goes with the car and not with the stones it lies on: left to the kept picture, the mirrored rear stayed behind on the road,
// a dark stripe for each frame's way (Martin, 27 Dec 2026, of Bikernieki at speed). The way the eye's look goes on from
// here against each car's box, made as much larger as the wet stones draw out what stands that far behind them.
uniform float uSoak;
float mirrored(vec3 v) {
  float k = 0.0, l = length(v);
  vec3 way = v / l - 2.0 * dot(v / l, uGround.xyz) * uGround.xyz;
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    if (uCarGo[i] < 0.02) continue;
    vec3 c = (uCarIn[i] * vec4(v, 1.0)).xyz, w = mat3(uCarIn[i]) * way, mid = 0.5 * (uCarLo[i] + uCarHi[i]), h = 0.5 * (uCarHi[i] - uCarLo[i]);
    float t = max(0.0, length(c - mid) - h.z);
    h += vec3(0.25 + 0.06 * t, 0.25 + uSoak * t, 0.25 + uCarGo[i]);
    vec3 r = 1.0 / (w + vec3(1e-5)), a = (mid - h - c) * r, b = (mid + h - c) * r, lo = min(a, b), hi = max(a, b);
    if (max(max(lo.x, lo.y), lo.z) < min(hi.x, min(hi.y, hi.z)) && min(hi.x, min(hi.y, hi.z)) > 0.0) k = max(k, smoothstep(0.02, 0.15, uCarGo[i]));
  }
  return k;
}
#endif
#ifdef LAMPLIT
// The street lamps' light (src/lamplight.js): worked out at half the frame, laid on here at the frame's own sharpness, of the four light pixels
// round this one the ones that stand as far off as it does. uLamp: the lamps' colour against the evening's (what is lit has the evening's colour in it).
uniform sampler2D tLamp;
uniform vec4 uLamp;       // w: a little of the light whatever is under it: what is black under the trees is not black under a lamp
uniform vec4 uLampAt;     // the light picture's size, which of its four dots of the frame each looked at (0 or 1 each way)
float lampLo = 0.0, lampHi = 0.0;      // (the least and the most light of the four last asked for)
float farOf(float d) { return -(uInv[2][2] * (d * 2.0 - 1.0) + uInv[3][2]) / (uInv[2][3] * (d * 2.0 - 1.0) + uInv[3][3]); }
float lampAt(vec2 p, float d) {      // (p: in the frame's dots)
  if (textureLod(tLamp, p * 0.5 / uLampAt.xy, 0.0).r <= 0.0) return 0.0;      // (one smooth read goes over the same four: the most of a frame has no lamp's light)
  vec2 g = p * 0.5 - 0.5, i = floor(g), f = g - i;
  ivec2 end = ivec2(uSize) - 1, last = ivec2(uLampAt.xy) - 1;
  float z = farOf(d), ws = 1e-5, s = 0.0;
  lampLo = 9.0;
  for (int k = 0; k < 4; k++) {
    vec2 q = vec2(k & 1, k >> 1); ivec2 m = clamp(ivec2(i + q), ivec2(0), last);
    float w = (abs(1.0 - q.x - f.x) + 0.02) * (abs(1.0 - q.y - f.y) + 0.02) / (0.004 * z + abs(farOf(texelFetch(tDepth, min(m * 2 + ivec2(uLampAt.zw), end), 0).r) - z)), v = texelFetch(tLamp, m, 0).r;
    s += v * v * w; ws += w; lampLo = min(lampLo, v); lampHi = max(lampHi, v);
  }
  lampLo *= lampLo * ${LAMP_MAX.toFixed(1)}; lampHi *= lampHi * ${LAMP_MAX.toFixed(1)};
  return ${LAMP_MAX.toFixed(1)} * s / ws;
}
// How much brighter each colour gets, from what stands there (the mean of the nine). What is dark is taken as dark paint in the evening's light, what is
// bright already as a shine, of which a lamp adds little: a road under a lamp is lit, not white, and the moon's path on it stays the moon's
vec3 lampGain(vec3 c, float k) {
  vec3 l = pow(max(c, 0.004), vec3(2.2)), t = l + k * uLamp.rgb * (l / (1.0 + 9.0 * l) + uLamp.w);
  return min(pow(t / (1.0 + t * 0.5 * k / (1.0 + k)) / l, vec3(1.0 / 2.2)), 7.0);
}
#endif
#ifdef CARLIT
//BEAMS
// The same for the cars' lamps, as light and by squares, not powers: a pixel in their light asks it up to four times (l: what stands there; s: the light that comes,
// k: how strong it is in all, w: a little of it whatever is under it)
vec3 litBy(vec3 l, vec3 s, float k, float w) { vec3 t = l + s * (l / (1.0 + 9.0 * l) + w); return t / (1.0 + t * 0.5 * k / (1.0 + k)); }
// (and how much of a car's light a spot takes, the less the brighter it is already, by a street lamp, a lit window, the sky it mirrors: Martin, 26 Dec 2026, "a bit of less intensity
// wehn other light mirroring or strong light is available around". b: what it is without the car's lamps)
float shyOf(vec3 b) { float s = dot(b, vec3(0.3, 0.55, 0.15)); return (1.0 + 9.0 * s) / (1.0 + 9.0 * s + 25.0 * s * s); }
// (what stands right before a car's lamps keeps its colour in their light: held back above by how bright it is altogether, for the most part, not channel by channel)
vec3 ownLight(vec3 l) { return mix(vec3(1.0), (1.0 + 9.0 * l) / (1.0 + 9.0 * dot(l, vec3(0.3, 0.55, 0.15))), 0.6); }
#endif
vec3 toY(vec3 c) { return vec3(dot(c, vec3(0.25, 0.5, 0.25)), 0.5 * (c.r - c.b), dot(c, vec3(-0.25, 0.5, -0.25))); }
vec3 toC(vec3 y) { float t = y.x - y.z; return vec3(t + y.y, y.x + y.z, t - y.y); }
#if defined(CARLIT) || defined(LAMPLIT)
void boxIn(vec3 mid, vec3 h, vec3 g, inout vec3 a, inout vec3 b) {      // the box a..b widened by the box round mid, h to each side, in the light g
  vec3 m = toY(toC(mid) * g), s = abs(toY(toC(vec3(h.x, 0.0, 0.0)) * g)) + abs(toY(toC(vec3(0.0, h.y, 0.0)) * g)) + abs(toY(toC(vec3(0.0, 0.0, h.z)) * g));
  a = min(a, m - s); b = max(b, m + s);
}
#endif
void main() {
  // (a texel's middle saw what lies uJit further on, so among the texels this point lies that much back)
  vec2 p = vUv * uSize - uJit;
  ivec2 at = ivec2(floor(p)), end = ivec2(uSize) - 1;
  vec2 o = floor(p) + 0.5 - p;
  vec4 fine = vec4(0.0), wide = vec4(0.0), m1 = vec4(0.0), m2 = vec4(0.0), lo = vec4(9.0), hi = vec4(-9.0);
  float wf = 0.0, ww = 0.0, z = 1.0, zc = 1.0, zf = 0.0;
  ivec2 near = at;
  #ifdef CARLIT
  // (what stands as far off as the pixel's middle, apart from what stands before or behind it: at a leaf's edge the lamps light the one and not the other)
  float own1 = 1.0 - texelFetch(tDepth, clamp(at, ivec2(0), end), 0).r, wo = 0.0;
  vec3 fineOwn = vec3(0.0), wideOwn = vec3(0.0);
  #ifdef WORLDLIT
  float shaded = 1.0;
  vec2 bent = vec2(-2.0 * own1);      // (how far the depth is from running straight on here, along the picture and up it)
  #endif
  #endif
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    #ifdef FIVE
      if (i != 0 && j != 0) continue;
    #endif
    ivec2 q = clamp(at + ivec2(i, j), ivec2(0), end);
    vec4 c = texelFetch(tNow, q, 0);
    vec2 d = o + vec2(float(i), float(j));
    float dd = dot(d, d), w = exp(-2.3 * uFine * dd), v = exp(-1.7 * dd);
    fine += c * w; wf += w; wide += c * v; ww += v;
    vec4 y = vec4(toY(c.rgb), c.a);
    m1 += y; m2 += y * y; lo = min(lo, y); hi = max(hi, y);
    float zq = texelFetch(tDepth, q, 0).r;
    if (zq < z) { z = zq; near = q; }
    zf = max(zf, zq);
    #ifdef CARLIT
    if (1.0 - zq < 1.12 * own1 && own1 < 1.12 * (1.0 - zq)) { fineOwn += c.rgb * w; wideOwn += c.rgb * v; wo += v; }
    #endif
    if (i == 0 && j == 0) zc = zq;
    #ifdef WORLDLIT
    if (j == 0 && i != 0) bent.x += 1.0 - zq;
    if (i == 0 && j != 0) bent.y += 1.0 - zq;
    #endif
  }
  wide /= ww;
  #ifdef CARLIT
  wideOwn /= ww; wo /= ww;
  #endif
  #ifdef CORNERS
  // The corner shade (src/corner.js) goes on the frame's own part before it is laid in, and on what bounds the kept part:
  // by the surface at the pixel's middle, less where it is lit (the shade is the sky's light missing, not the sun's)
  if (uCorner > 0.0 && zc < 0.99999) {
    vec4 ce = uInv * vec4(0.0, 0.0, zc * 2.0 - 1.0, 1.0);
    float dc = -ce.z / ce.w;
    if (dc < 90.0) {
      float sh = cornerAt(vUv, dc), k = 1.0 - uCorner * max(1.0 - sh, 0.0) * (1.0 - 0.45 * dot(wide.rgb, vec3(0.299, 0.587, 0.114)));
      #ifdef DEEP
      k += max(sh - 1.0, 0.0);      // (a worn edge: lighter)
      #endif
      fine.rgb *= k; wide.rgb *= k;
      #ifdef CARLIT
      fineOwn *= k; wideOwn *= k;
      #ifdef WORLDLIT
      shaded = k;
      #endif
      #endif
      m1.xyz *= k; m2.xyz *= k * k; lo.xyz *= k; hi.xyz *= k;
    }
  }
  #endif
  #ifdef LAMPLIT
  // (it goes on the frame's own part and on what bounds the kept part. Until 27 Dec 2026 it was laid on whole at the end, by the one point this frame looked at: a
  // fallen leaf or a kerb's edge, lit another way than the road beside it, then hopped between the two lights from frame to frame. Martin: "a touch of flickering
  // still happening, mainly leaves but for instance the kerb aswell")
  float lamp = uLampAt.x > 0.0 && zc < 0.99999 ? lampAt(p, zc) : 0.0;
  vec3 dark = wide.rgb, gain = lamp > 0.0 ? lampGain(dark, lamp) : vec3(1.0);
  #endif
  #ifdef CARLIT
  // The cars' lamps (src/cars/carlights.js), over the street's. Their light goes along with the cars, so it is laid on the frame's own part and on what bounds
  // the kept part, and the kept part is brought from the light it was kept in to the light of now (turned): the beams trail nothing behind them, and
  // a car's outline before the road it lights is as smooth as any (laid on at the end, it would hop from the one light to the other as the frame is set off)
  vec3 lit = vec3(0.0), litWas = vec3(0.0), glow = vec3(1.0), glowFar = vec3(1.0), turned = vec3(1.0);
  // An edge (rim): what stands here and what lies before or behind it are lit each their own way, and so is what of each is in this pixel (30 Dec 2026, Martin: "a lot of
  // flickering in riga and finland ... when they shine on for insgtance rtrees"): lit all alike, the pale sky beside a leaf was as bright as if it hung there, a white rim
  // round every leaf and trunk that came and went with the place the frame looked at.
  bool rim = 1.0 - z >= 1.12 * (1.0 - zf) && wo < 0.999;
  vec3 edgeLo = vec3(9.0), edgeHi = vec3(-9.0);      // (at an edge: the two as they are lit)
  float stone = 1.0, stoneWas = 1.0;            // (how much of their light this very stone of the road throws back, now and as it is in what is kept)
  if (zc < uBeams) {
    #ifdef LAMPLIT
      vec3 lampS = lamp * uLamp.rgb; float lampK = lamp, dim = uLamp.w;
    #else
      const vec3 lampS = vec3(0.0); const float lampK = 0.0, dim = 0.006;
    #endif
    vec2 at2 = (vec2(at) + 0.5 + uJit) / uSize * 2.0 - 1.0;
    vec4 ec = uInv * vec4(at2, zc * 2.0 - 1.0, 1.0);
    vec3 far = vec3(0.0), farWas;
    beamsAt(ec.xyz / ec.w, zc, lit, litWas);
    float zo = own1 * 1.12 > 1.0 - z ? zf : z;      // (the other side's depth: behind, or before)
    if (rim && zo < uBeams) { vec4 eo = uInv * vec4(at2, zo * 2.0 - 1.0, 1.0); beamsAt(eo.xyz / eo.w, zo, far, farWas); }
    #ifdef WORLDLIT
    // Where a wall meets the pavement there is no step in depth, but the one faces the lamps and the other lies flat. The point a frame looks at is the one's or the other's by turns, all
    // nine were lit as that point, and what is kept was held to it: light and dark dashes changed places along the foot of every wall. So the nine are told apart by the plane
    // the point lies on, and each part has its own light, as at an edge (2 Jan 2027, Martin: "just a otuch remaining on the transomation form wall to pavement")
    bool meets = !rim && max(lit.r, litWas.r) > 0.01 && max(abs(bent.x), abs(bent.y)) > 0.001 * own1;
    if (meets) {
      vec3 c = spot(at), r = spot(at + ivec2(1, 0)) - c, l = c - spot(at - ivec2(1, 0)), u = spot(at + ivec2(0, 1)) - c, d = c - spot(at - ivec2(0, 1));
      vec4 k1 = vec4(texelFetch(tDepth, min(at + ivec2(1, 0), end), 0).r, texelFetch(tDepth, max(at - ivec2(1, 0), ivec2(0)), 0).r, texelFetch(tDepth, min(at + ivec2(0, 1), end), 0).r, texelFetch(tDepth, max(at - ivec2(0, 1), ivec2(0)), 0).r);
      vec4 k2 = abs(vec4(texelFetch(tDepth, min(at + ivec2(2, 0), end), 0).r, texelFetch(tDepth, max(at - ivec2(2, 0), ivec2(0)), 0).r, texelFetch(tDepth, min(at + ivec2(0, 2), end), 0).r, texelFetch(tDepth, max(at - ivec2(0, 2), ivec2(0)), 0).r) - 2.0 * k1 + zc);
      vec3 n = cross(k2.x < k2.y ? r : l, k2.z < k2.w ? u : d); n /= max(length(n), 1e-9);
      float off = 0.0004 * -c.z, w1 = 0.0;
      vec3 f1 = vec3(0.0), v1 = vec3(0.0);
      for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        #ifdef FIVE
          if (i != 0 && j != 0) continue;
        #endif
        ivec2 q = clamp(at + ivec2(i, j), ivec2(0), end);
        if (abs(dot(n, spot(q) - c)) > off) continue;
        vec2 d = o + vec2(float(i), float(j));
        float dd = dot(d, d), v = exp(-1.7 * dd);
        vec3 one = texelFetch(tNow, q, 0).rgb;
        f1 += one * exp(-2.3 * uFine * dd); v1 += one * v; w1 += v;
      }
      w1 /= ww;
      if (w1 < 0.999) { rim = true; wo = w1; fineOwn = f1 * shaded; wideOwn = v1 * shaded / ww; beamsApart(at, c, n, off, lit, far); litWas = lit; } else meets = false;
    }
    #endif
    if (max(max(lit.r, litWas.r), far.r) > 0.01) {      // (less is under half a step of eight bits)
      vec3 mine = rim ? wideOwn / wo : wide.rgb;
      vec3 l = max(mine * mine, 1e-5), bare = litBy(l, lampS, lampK, dim), own = ownLight(l) * shyOf(bare), now3 = litBy(l, lampS + lit * own, lampK + lit.r, dim), was3 = litBy(l, lampS + litWas * own, lampK + litWas.r, dim);
      glow = min(sqrt(now3 / bare), 7.0); turned = sqrt(now3 / was3);
      if (rim) {
        vec3 theirs = max((wide.rgb - wideOwn) / (1.0 - wo), 0.0), lo2 = max(theirs * theirs, 1e-5), bareO = litBy(lo2, lampS, lampK, dim), ownO = ownLight(lo2) * shyOf(bareO);
        glowFar = min(sqrt(litBy(lo2, lampS + far * ownO, lampK + far.r, dim) / bareO), 7.0);
        fine.rgb = fineOwn * glow + (fine.rgb - fineOwn) * glowFar; wide.rgb = wideOwn * glow + (wide.rgb - wideOwn) * glowFar;
        edgeLo = min(toY(mine * glow), toY(theirs * glowFar)); edgeHi = max(toY(mine * glow), toY(theirs * glowFar));
        turned = vec3(1.0);
      } else { fine.rgb *= glow; wide.rgb *= glow; }
      #ifdef STONY
      // (ground lies flat, and the stones are this pixel's: taken off what is kept and laid on again at the end, they stay as sharp as they are)
      // Where the light is too faint for them to show they are not asked for
      float lies = mix(uStony.x, uStony.y, smoothstep(6.0, 22.0, -ec.z / ec.w)) * smoothstep(0.02, 0.06, max(lit.r, litWas.r));
      #ifdef WORLDLIT
      if (meets) lies = 0.0;
      #endif
      if (lies > 0.0) {
        vec3 here = ec.xyz / ec.w, n = faceAt(at, here);
        lies *= smoothstep(0.86, 0.96, dot(n, uGround.xyz));
        if (lies > 0.0) {
          float s = mix(1.0, stoneAt(here, n), lies);
          const vec3 G = vec3(0.3, 0.55, 0.15);
          stone = sqrt(dot(litBy(l, lampS + lit * own * s, lampK + lit.r, dim), G) / dot(now3, G));
          stoneWas = sqrt(dot(litBy(l, lampS + litWas * own * s, lampK + litWas.r, dim), G) / dot(was3, G));
        }
      }
      #endif
    } else lit = vec3(0.0);
  }
  #endif
  #ifdef LAMPLIT
  wide.rgb *= gain; fine.rgb *= gain;
  #endif
  // Where the point stood in the frame before (the nearest depth of the nine: an edge moves with what stands before)
  vec4 e = uInv * vec4(vUv * 2.0 - 1.0, min(z, 0.99999) * 2.0 - 1.0, 1.0);
  vec3 v = e.xyz / e.w;
  vec4 was = wasAt(v, z, near);
  vec2 uv = was.xy / was.w * 0.5 + 0.5;
  #ifdef CARLIT
  if (onCar > 0.5) stone = stoneWas = 1.0;
  wide.rgb *= stone;
  #endif
  if (uKeep < 0.5 || was.w <= 0.0 || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) { outColor = wide; return; }
  #ifdef CORNERS
  // (the road that has just come out from behind a driving car: what is kept there is the car, whose outline stayed on it, faint)
  if (onCar < 0.5 && carThere(uv, vUv)) { outColor = wide; return; }
  #endif
  // The kept picture there, by a Catmull-Rom curve in five filtered reads (a plain read would soften it a little each frame)
  vec2 tc = uv * uOut, tp = floor(tc - 0.5) + 0.5, f = tc - tp;
  vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
  vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f), w12 = w1 + w2;
  vec2 t0 = (tp - 1.0) / uOut, t3 = (tp + 2.0) / uOut, t12 = (tp + w2 / w12) / uOut;
  float k0 = w12.x * w0.y, k1 = w0.x * w12.y, k2 = w12.x * w12.y, k3 = w3.x * w12.y, k4 = w12.x * w3.y;
  vec4 h = (textureLod(tPast, vec2(t12.x, t0.y), 0.0) * k0 + textureLod(tPast, vec2(t0.x, t12.y), 0.0) * k1 + textureLod(tPast, t12, 0.0) * k2
    + textureLod(tPast, vec2(t3.x, t12.y), 0.0) * k3 + textureLod(tPast, vec2(t12.x, t3.y), 0.0) * k4) / (k0 + k1 + k2 + k3 + k4);
  #ifdef CARLIT
  if (onCar > 0.5) turned = vec3(1.0);
  h.rgb *= turned / stoneWas;
  #endif
  float go = length((uv - vUv) * uOut), move = clamp(go * 0.5, 0.0, 1.0);
  #ifdef FIVE
    m1 *= 0.2; m2 *= 0.2;
  #else
    m1 /= 9.0; m2 /= 9.0;
  #endif
  // The road round a car that drives, brought to the light it has now: the car's own shade goes with the car, and on tarmac,
  // whose stones differ as much as a soft shade does, the bounds below let it stay behind for some frames, a step for each.
  // (its mean round here, by four filtered reads; not across an edge, 1 - z being one over the distance. The four stand half a pixel
  // of the kept picture off: a wider four takes the finest stripes for their opposite, the correction then sharpens them a little more each
  // frame, and the road was a shimmering weave. And a small difference is a stone's, not a shade's: left alone, or the stones go soft.
  // How small goes by how much the nine pixels here differ (rel): under the moon a car's whole shadow is less than a gritty road's stones
  // by day, and by one fixed bound its old edges lay across Malmi's runway behind the car, a slanted step for each frame)
  if (onCar < 0.5 && 1.0 - z < 1.12 * (1.0 - zf)) {
    float rel = sqrt(max(m2.x - m1.x * m1.x, 0.0)) / max(m1.x, 0.02);
    float k = shadeBy(v), least = min(0.15, 0.01 + 0.4 * rel), whole = min(0.4, 0.03 + rel);
    #ifdef SOAKED
    float m = uSoak > 0.0 ? mirrored(v) : 0.0;
    // (how small a difference is left alone goes by the stones here too: since 2 Jan 2027, byW below)
    if (m > 0.0) { k = max(k, m); least = min(0.15, 0.03 + 0.3 * rel); whole = min(0.4, 0.12 + rel); }
    #endif
    if (k > 0.0) {
      vec2 g = 0.5 / uOut;
      vec3 was9 = 0.25 * (textureLod(tPast, uv + g, 0.0).rgb + textureLod(tPast, uv - g, 0.0).rgb + textureLod(tPast, uv + vec2(g.x, -g.y), 0.0).rgb + textureLod(tPast, uv + vec2(-g.x, g.y), 0.0).rgb);
      vec3 is9 = toC(m1.xyz);
      #ifdef LAMPLIT
      is9 *= gain;
      #endif
      #ifdef CARLIT
      was9 *= turned; is9 *= glow;
      #endif
      vec3 by = clamp((is9 + 0.002) / (was9 + 0.002), 0.2, 5.0);
      // And only as far as the kept picture's mean over the frame's own pixels says the same (byW). A bright line of a pixel or two, a tram's rail or a wet stone's shine, is far
      // brighter than the nine pixels round it: taken for an old shade it was darkened, its neighbours made lighter, the next frame the other way round, and behind every tram that
      // drove the rails were a weave of dots and the setts full of short white strokes (2 Jan 2027, Martin: "flickering in riga")
      vec2 gw = 0.75 / uSize;
      vec3 wasW = 0.25 * (textureLod(tPast, uv + gw, 0.0).rgb + textureLod(tPast, uv - gw, 0.0).rgb + textureLod(tPast, uv + vec2(gw.x, -gw.y), 0.0).rgb + textureLod(tPast, uv + vec2(-gw.x, gw.y), 0.0).rgb);
      #ifdef CARLIT
      wasW *= turned;
      #endif
      vec3 byW = clamp((is9 + 0.002) / (wasW + 0.002), 0.2, 5.0);
      by = mix(max(by, min(byW, 1.0)), min(by, max(byW, 1.0)), step(1.0, by));
      h.rgb *= mix(vec3(1.0), by, k * smoothstep(least, whole, abs(log2(dot(by, vec3(0.3333))))));
    }
  }
  // held inside what is there now
  vec4 s = sqrt(max(m2 - m1 * m1, 0.0)) * mix(2.2, 1.35, move) + 0.004;
  vec4 y = vec4(toY(h.rgb), h.a), a = max(lo - 0.004, m1 - s), b = min(hi + 0.004, m1 + s), mid = 0.5 * (a + b), half4 = max(0.5 * (b - a), 0.0005);
  #ifdef CARLIT
  if (lit.r > 0.0 || glowFar.r > 1.0) {
    vec3 la = vec3(9.0), lb = vec3(-9.0);
    if (rim) { la = edgeLo - 0.5 * half4.xyz; lb = edgeHi + 0.5 * half4.xyz; } else boxIn(mid.xyz, half4.xyz, glow, la, lb);
    mid.xyz = 0.5 * (la + lb); half4.xyz = 0.5 * (lb - la);
  }
  #endif
  #ifdef LAMPLIT
  if (lampHi > 0.0) {      // (as wide as the light differs right round here: on an even road not at all)
    vec3 la = vec3(9.0), lb = vec3(-9.0);
    boxIn(mid.xyz, half4.xyz, lampGain(dark, lampLo), la, lb);
    boxIn(mid.xyz, half4.xyz, lampGain(dark, lampHi), la, lb);
    mid.xyz = 0.5 * (la + lb); half4.xyz = 0.5 * (lb - la);
  }
  #endif
  // What stands still (2 Jan 2027, Martin, of a Mac at Biķernieki, the car not moving: "a bit of desktop flickering too. greass, marbles mainly"). A blade or a bit of rubber
  // smaller than a pixel is hit by some frames and missed by others, and a frame that missed it held the kept picture to the bare ground round it: the bit went in one jump and came
  // back slowly, over and over. Where the kept picture's mean round here is still the frame's, nothing has changed but what this frame happened to hit, so what is kept stays, and a
  // frame goes in half as strongly. Where the two differ (a tram went by, a light came on) all is as before: with a wider bound alone such things trailed behind themselves
  float calm = 0.0;
  #ifdef CALM
  if (go < 0.25) {
    vec2 g = 0.75 / uSize;
    vec3 past = 0.25 * (textureLod(tPast, uv + g, 0.0).rgb + textureLod(tPast, uv - g, 0.0).rgb + textureLod(tPast, uv + vec2(g.x, -g.y), 0.0).rgb + textureLod(tPast, uv + vec2(-g.x, g.y), 0.0).rgb);
    vec3 apart = abs(toY(past) - toY(wide.rgb));
    calm = (1.0 - 4.0 * go) * (1.0 - smoothstep(0.03, 0.1, max(apart.x, max(apart.y, apart.z))));
  }
  #endif
  vec4 off = y - mid;
  vec3 r = abs(off.xyz) / half4.xyz;
  y.xyz = mid.xyz + off.xyz * mix(1.0 / max(1.0, max(r.x, max(r.y, r.z))), 1.0, 0.9 * calm);
  h = vec4(toC(y.xyz), clamp(y.a, a.a, b.a));
  // (a sample right on the pixel goes in whole, one a frame pixel's corner away hardly at all)
  float add = uAdd * exp(-2.3 * uFine * dot(o, o)) * (1.0 + 0.8 * move) * (1.0 - 0.5 * calm);
  vec4 c = mix(h, fine / wf, add);
  #ifdef CARLIT
  c.rgb *= stone;
  #endif
  c.rgb += (${pattern('uPat')} - 0.5) / 255.0;
  outColor = c;
}
`;

const CALM = !/[?&]calmstill=0/.test(typeof location !== 'undefined' ? location.search : '');      // (what stands still keeps what it knows: FRAG, `calm`)
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

// The pictures on things read a step sharper than the frame's own pixels ask for (three.js's one line that reads a
// material's picture): a frame drawn with fewer pixels picks a smaller copy of each picture, and what the frames together
// could show of it, a number plate's letters, would never be drawn. Said once, before the first material is made ready.
export function sharperPictures(steps) {
  const c = THREE.ShaderChunk, read = 'texture2D( map, vMapUv )';
  if (!c.map_fragment.includes(read)) { console.warn('temporal: no picture read found'); return; }
  c.map_fragment = c.map_fragment.replace(read, `texture2D( map, vMapUv, ${(-steps).toFixed(2)} )`);
}

// five: the pixel and its four neighbours are read, not all nine (phones)
// corners: with the corner shade and the sun shafts' small pass (src/corner.js), deep: its wide shade and worn edges too; lamps: with the street lamps' light (src/lamplight.js); beams: with the
// cars' (CAR_BEAMS of src/cars/carlights.js; null: without); soaked: with a wet street's mirror (src/wetmirror.js)
export function createTemporal({ five = false, corners = false, deep = false, lamps = false, beams = null, soaked = false } = {}) {
  const m4 = () => Array.from({ length: CARS }, () => new THREE.Matrix4()), v3 = () => Array.from({ length: CARS }, () => new THREE.Vector3());
  const u = {
    tNow: { value: null }, tPast: { value: null }, tDepth: { value: null }, uSize: { value: new THREE.Vector2() }, uOut: { value: new THREE.Vector2() },
    uJit: { value: new THREE.Vector2() }, uFine: { value: 1 }, uKeep: { value: 0 }, uAdd: { value: 0.12 }, uPat: { value: still() },
    uInv: { value: new THREE.Matrix4() }, uWas: { value: new THREE.Matrix4() }, uGround: { value: new THREE.Vector4(0, 1, 0, 2) },
    tLamp: { value: null }, uLamp: { value: new THREE.Vector4() }, uLampAt: { value: new THREE.Vector4() },
    tCorner: { value: null }, uCorner: { value: 0 }, tCarWas: { value: null }, uCarWasIn: { value: new THREE.Vector4(2, 2, -2, -2) }, uCars: { value: 0 }, uCarIn: { value: m4() }, uCarWas: { value: m4() }, uCarLo: { value: v3() }, uCarHi: { value: v3() }, uSoak: { value: 0 }, uCarRoad: { value: Array.from({ length: CARS }, () => new THREE.Vector4()) }, uCarGo: { value: new Float32Array(CARS) }, uCarWide: { value: new Float32Array(CARS) },
    ...(beams ? beams.uniforms() : {}),
  };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: beams ? FRAG.replace('//BEAMS', () => beams.glsl) : FRAG, uniforms: u, defines: { ...(CALM ? { CALM: '' } : {}), ...(five ? { FIVE: '' } : {}), ...(corners ? { CORNERS: '', ...(deep ? { DEEP: '' } : {}) } : {}), ...(lamps ? { LAMPLIT: '' } : {}), ...(soaked ? { SOAKED: '' } : {}), ...(beams ? { CARLIT: '', ...beams.defines } : {}) }, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  const kept = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  const corner = corners ? createCorner({ phone: five, deep, was: WAS, shared: { tDepth: u.tDepth, uSize: u.uSize, uJit: u.uJit, uInv: u.uInv, uWas: u.uWas, uGround: u.uGround, uCars: u.uCars, uCarIn: u.uCarIn, uCarWas: u.uCarWas, uCarLo: u.uCarLo, uCarHi: u.uCarHi, uCarRoad: u.uCarRoad, uCarWide: u.uCarWide } }) : null;
  let now = 0, step = 0, have = false, on = true, frameNo = 0;
  let e8 = 0, e9 = 0, W = 4, H = 4;
  const proj = new THREE.Matrix4(), projWas = new THREE.Matrix4(), viewWas = new THREE.Matrix4(), placeWas = new THREE.Vector3(), place = new THREE.Vector3();
  // what moves on its own: the object, its box in its own space (lo, hi) and the road under it (a point of it and how much it
  // rises a metre to the east and to the south: five figures; and on stairs how far out its tyres reach), what its lamps throw (src/cars/carlights.js `beam`; none: nothing), and each one's place in the last frame
  const movers = [], stood = new WeakMap(), ball = new THREE.Vector4();
  // the part of the screen the first n cars were in in the frame before, each as a ball round its box (none: nowhere)
  function wasIn(n) {
    const r = u.uCarWasIn.value.set(2, 2, -2, -2), p = projWas.elements;
    for (let i = 0; i < n; i++) {
      const lo = u.uCarLo.value[i], hi = u.uCarHi.value[i], R = 0.5 * Math.sqrt((hi.x - lo.x) ** 2 + (hi.y - lo.y) ** 2 + (hi.z - lo.z) ** 2);
      ball.set((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2, 1).applyMatrix4(u.uCarWas.value[i]);
      if (ball.w < R * 1.2) { if (ball.w > -R) r.set(0, 0, 1, 1); continue; }
      const k = 0.5 / ball.w, d = 0.6 * R / (ball.w - R);      // (a ball beside the middle shows a little wider)
      r.x = Math.min(r.x, 0.5 + ball.x * k - d * p[0]); r.y = Math.min(r.y, 0.5 + ball.y * k - d * p[5]);
      r.z = Math.max(r.z, 0.5 + ball.x * k + d * p[0]); r.w = Math.max(r.w, 0.5 + ball.y * k + d * p[5]);
    }
  }
  // The player's own car in this frame, for the finish (OWN_CRISP in src/look.js): whether it is there, its box and road as above, from the screen straight to its space, and where on the screen
  const own = { o: null, seen: false, to: new THREE.Matrix4(), lo: new THREE.Vector3(), hi: new THREE.Vector3(), road: new THREE.Vector4(), at: new THREE.Vector4() };
  function ownPut(n, w, view) {
    own.seen = true; own.to.multiplyMatrices(u.uCarIn.value[n], u.uInv.value);
    own.lo.copy(u.uCarLo.value[n]); own.hi.copy(u.uCarHi.value[n]); own.road.copy(u.uCarRoad.value[n]);
    const { lo, hi } = own, R = 0.5 * Math.sqrt((hi.x - lo.x) ** 2 + (hi.y - lo.y) ** 2 + (hi.z - lo.z) ** 2), p = proj.elements;
    ball.set((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2, 1).applyMatrix4(w).applyMatrix4(view);
    const d = -ball.z;
    if (d < R * 1.2) { own.at.set(0, 0, 1, 1); own.seen = d > -R; return; }
    const r = 0.6 * R / (d - R), x = 0.5 + 0.5 * (ball.x * p[0] / d - p[8]), y = 0.5 + 0.5 * (ball.y * p[5] / d - p[9]);
    own.at.set(x - r * p[0], y - r * p[5], x + r * p[0], y + r * p[5]);
  }
  const api = {
    own,
    get on() { return on; }, set on(v) { if (!!v !== on) { on = !!v; have = false; } },
    // the kept picture as it stands
    get texture() { return kept[now].texture; },
    // nothing of what is kept is used in the next frame (the camera put somewhere else)
    cut() { have = false; },
    // how much of a frame goes in (tests)
    get add() { return u.uAdd.value; }, set add(v) { u.uAdd.value = v; },
    get mat() { return mat; },
    // the corner shade and the sun shafts (src/corner.js; null: not on this page), and how strong the shade is (0: the pass is left out unless the shafts want it)
    corner, shade: 0, air: 0,
    // the street lamps' light of this frame (null: none is near): its picture, its colour, where its pixels looked
    lamplight(tex, colour, at) { u.tLamp.value = tex; if (tex) { u.uLamp.value.copy(colour); u.uLampAt.value.copy(at); } else u.uLampAt.value.x = 0; },
    // the canvas's size and how high the camera stands over the ground (for the far ground, one depth)
    size(w, h) { if (w === W && h === H) return; W = w; H = h; for (const k of kept) k.setSize(w, h); have = false; },
    ground: 2,
    // how far a wet road draws out what it mirrors, of its distance behind it (0: no such mirror lies in the frame)
    set soak(v) { u.uSoak.value = v; },
    // the cars whose own movement counts in this frame: called before the drawing, nearest first
    movers,
    clear() { movers.length = 0; own.o = null; },
    mover(o, lo, hi, road, beam = null) { if (o && movers.length < CARS * 5) movers.push(o, lo, hi, road, beam); },
    // the camera set off by a part of a pixel for the drawing of a frame of w x h, and set back after it
    begin(camera, w, h) {
      const e = camera.projectionMatrix.elements, fine = (W * H) / (w * h), n = Math.min(32, Math.max(8, Math.ceil(8 * fine)));
      step = (step + 1) % n;
      const jx = halton(step + 1, 2) - 0.5, jy = halton(step + 1, 3) - 0.5;
      proj.copy(camera.projectionMatrix); e8 = e[8]; e9 = e[9];
      e[8] += (2 * jx) / w; e[9] += (2 * jy) / h;
      u.uJit.value.set(jx, jy); u.uSize.value.set(w, h); u.uFine.value = Math.max(1, fine);
    },
    end(camera) { const e = camera.projectionMatrix.elements; e[8] = e8; e[9] = e9; },
    // the frame laid into what is kept: `pass(material, target)` draws it
    resolve(frame, camera, pass) {
      frameNo++;
      place.setFromMatrixPosition(camera.matrixWorld);
      const far = place.distanceToSquared(placeWas) > 40 * 40;
      u.tNow.value = frame.texture; u.tDepth.value = frame.depthTexture; u.tPast.value = kept[now].texture;
      u.uOut.value.set(W, H); u.uKeep.value = have && !far ? 1 : 0; turned(u.uPat.value, frameNo % 64);
      u.uInv.value.copy(proj).invert();
      // (the camera's space now to the frame before's: multiplied out here in full numbers, thousands of metres from the map's middle)
      u.uWas.value.multiplyMatrices(viewWas, camera.matrixWorld).premultiply(projWas);
      // the level plane `ground` metres under the camera, as the camera sees it: its upright is the world's up in the camera's space
      const c = camera.matrixWorld.elements;
      u.uGround.value.set(c[1], c[5], c[9], Math.max(0.5, api.ground));
      let n = 0, deep = 0;
      own.seen = false;
      for (let i = 0; i < movers.length; i += 5) {
        const o = movers[i], w = o.matrixWorld;
        let s = stood.get(o);
        if (!s) stood.set(o, s = { m: new THREE.Matrix4(), at: -9 });
        if (s.at === frameNo - 1) {
          u.uCarIn.value[n].copy(w).invert().multiply(camera.matrixWorld);
          u.uCarWas.value[n].multiplyMatrices(viewWas, s.m).premultiply(projWas);
          u.uCarLo.value[n].copy(movers[i + 1]); u.uCarHi.value[n].copy(movers[i + 2]);
          const e = w.elements, f = s.m.elements, x = e[12] - f[12], y = e[13] - f[13], z = e[14] - f[14];
          u.uCarGo.value[n] = Math.sqrt(x * x + y * y + z * z);
          // (how high a point of the car's space stands over that road, as a plane)
          const r = movers[i + 3], a = -r[3], b = -r[4];
          u.uCarRoad.value[n].set(a * e[0] + e[1] + b * e[2], a * e[4] + e[5] + b * e[6], a * e[8] + e[9] + b * e[10], a * (e[12] - r[0]) + e[13] - r[1] + b * (e[14] - r[2]));
          u.uCarWide.value[n] = r[5] || 0;
          if (o === own.o) ownPut(n, w, camera.matrixWorldInverse);
          if (beams) deep = Math.max(deep, beams.put(u, n, movers[i + 4], s.m, w, camera.matrixWorldInverse, proj));
          n++;
        }
        s.m.copy(w); s.at = frameNo;
      }
      u.uCars.value = n;
      if (beams) u.uBeams.value = deep;      // (a pixel that stands deeper than any car's lamps reach asks no further)
      const small = corner && corner.on && (api.shade > 0 || api.air > 0);
      const marks = small || !!(corner && corner.on && n > 0);      // (no shade on this level: only where the cars stood, so that none leaves its outline on the road)
      if (marks) { corner.draw(frame.width, frame.height, camera, pass, frameNo, u.uKeep.value > 0, !small); u.tCorner.value = corner.texture; u.tCarWas.value = corner.before; }
      u.uCorner.value = small ? api.shade : 0;
      wasIn(marks && corner.follows ? n : 0);
      now = 1 - now;
      pass(mat, kept[now]);
      projWas.copy(proj); viewWas.copy(camera.matrixWorldInverse); placeWas.copy(place);
      have = true;
      return kept[now].texture;
    },
  };
  return api;
}
