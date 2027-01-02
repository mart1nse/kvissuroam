// The damp air of a narrow street (Martin, 26 Dec 2026, of his picture of Kalēju iela after rain: "my initial pic now with the added
// warmoth and reflections could benefit from some kind of a dampness, mist flowing or haning around? Think of 5 ways it would increase
// immerison this way"). His five, each a slider of its own in ?tune=1:
//
//   creep    CREEPING MIST          ankle-deep over the stones, in long tongues that flow down the lane with the wind; what the stones mirror
//                                   comes and goes in it
//   airdeep  STREET FADES IN LAYERS the damp that hangs between houses close together: each one farther off paler and softer
//   airlight LIGHT IN THE DAMP AIR  the air round every lamp in sight, and before the car's own, lit by it
//   carmist  CAR CUTS THE MIST      it parts before the car, closes behind it in two rolls, red round the tail lamps
//   roofmist SCARVES OVER THE ROOFS thin banks that slide over the ridges, sink into the gaps and cross a spire
//
// How: one small pass out of the frame's depths (as src/wetmirror.js and src/corner.js), half the frame each way: from the eye along
// each pixel's way to what stands there. The street's air is asked at a few spots on that way, the creeping mist at a few in the last
// stretch where the way runs under its top, the scarves where it crosses four level sheets over the roofs, the lamps worked out whole (the
// light of a point in even air along a line is an arc's length). Other spots each frame, laid into what is kept of the frames before, so
// ten frames make sixty of them. A second pass lays it over the frame, each pixel from those of the small picture that saw as far as it.
// - Where the ground is, how far the nearest wall and how narrow the street, the page tells by a small picture of the 240 m round the eye
//   (96 x 96 spots, a few hundred asked a frame only while the eye moves on): GRID.
// - Nothing of it writes the frame's alpha, which is how wet the street is (src/wetalpha.js).
// Three small pictures' worth of a quarter of the frame's pixels, two programs, made with the finish's (look.warm). Computers' rungs with the
// effects, Riga alone; phones and lower rungs have the mist's sheets (src/world/groundmist.js, src/world/hangmist.js). `?air=0` without.
import { sizeTo } from './sized.js';
import * as THREE from 'three';
import { MIST_NOISE } from './mistnoise.js';
import { WIND, gustAt } from './world/wind.js';
import { dried } from './wetalpha.js';
import { FLOOD_GLSL, FLOOD_LAY_GLSL, floodUniforms } from './floodlight.js';

const N = 96, CELL = 2.5, LAMPS = 10, TRAIL = 14, SHEETS = 4;
const FAR_GLSL = /* glsl */ `
vec2 farPut(float d) { float x = clamp(log2(1.0 + d) / 12.0, 0.0, 1.0) * 255.0, a = floor(x); return vec2(a / 255.0, x - a); }
float farGet(vec2 q) { return exp2((floor(q.x * 255.0 + 0.5) + q.y) / 255.0 * 12.0) - 1.0; }
`;
const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
export const AIR_FRAG = /* glsl */ `
precision highp float;
precision highp int;
precision highp sampler3D;
uniform highp sampler2D tDepth, tGrid;
uniform sampler3D tNoise;
uniform sampler2D tOld, tOldFar;
uniform ivec2 uDiv;                   // the frame's pixels to one of this picture's; how many the frame has high, less one
uniform vec2 uSize;
uniform mat4 uInv, uEye, uWas;        // the screen to the camera's space, that to the world, that to the screen of the frame before
uniform vec4 uAmt, uAmt2;             // creep, airdeep, airlight, carmist; roofmist, how much is kept (0: nothing), turn, the haze's end
uniform vec4 uWay;                    // xy: the way the wind blows; z: the clock (s)
uniform vec3 uFlow;                   // how far it has blown (m), xy; z: the roofs' height round here (m)
uniform vec3 uCol, uSunCol, uSunWay;  // the air's own colour, what the low sun adds to it, the way to that
uniform int uLamps;
uniform vec4 uLamp[${LAMPS}];         // where each lamp hangs, how much of it shows
uniform vec3 uLampCol;
uniform mat4 uCarIn;                  // the world to the car's own space (x right, z back)
uniform mat4 uWasCar;                 // the camera's space to the screen of the frame before, for what goes along with the car
uniform vec4 uCarBox;                 // its half width, height, half length; 1 while there is a car
uniform vec4 uTailK;                  // the tail lamps' light, the headlights', how fast it goes (0 to 1)
uniform vec4 uTrail[${TRAIL}];        // where the car has gone: xz, how long ago (0 now, 1 forgotten), how strongly
uniform vec4 uTrailBox;               // and the box round them all
in vec2 vUv;
layout(location = 0) out vec4 outAir;
layout(location = 1) out vec4 outFar;
${FAR_GLSL}
vec4 grid(vec2 xz) { return textureLod(tGrid, xz * ${(1 / (N * CELL)).toFixed(6)}, 0.0); }
float n3(vec3 p) { return textureLod(tNoise, p, 0.0).r; }
float clot(vec3 p) { return textureLod(tNoise, p, 0.0).g; }
// what the car leaves of the mist at a spot: x: how much of it stands (0 none), y: how much it is thrown up beside the wheels
vec2 parted(vec3 p, float h) {
  vec2 r = vec2(1.0, 0.0);
  if (uCarBox.w < 0.5 || any(lessThan(p.xz, uTrailBox.xy)) || any(greaterThan(p.xz, uTrailBox.zw))) return r;
  vec3 c = (uCarIn * vec4(p, 1.0)).xyz;
  // (the car's own body, and the bow it pushes before it)
  vec2 q = abs(c.xz) - vec2(uCarBox.x - 0.2, uCarBox.z - 0.2);
  float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.2;
  r.x = smoothstep(0.02, 0.75, d);
  r.y = smoothstep(0.3, 0.8, d) * (1.0 - smoothstep(0.8, 1.7, d)) * uTailK.z * smoothstep(${'-'}2.5, 1.0, c.z + uCarBox.z) ;
  float best = 9.0, open = 0.0, up = 0.0;
  for (int i = 1; i < ${TRAIL}; i++) {
    vec4 a = uTrail[i - 1], b = uTrail[i];
    if (b.w <= 0.0) break;
    vec2 ab = b.xy - a.xy, ap = p.xz - a.xy;
    float t = clamp(dot(ap, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0), age = mix(a.z, b.z, t), w = length(ap - ab * t);
    float k = (1.0 - age) * (1.0 - age) * b.w, wide = 1.0 + 0.9 * age;
    open = max(open, k * (1.0 - smoothstep(0.35 * wide, 1.05 * wide, w)));
    float e = (w - 1.25 * wide) / (0.55 * wide);
    up = max(up, k * exp(-e * e) * smoothstep(0.0, 0.12, age));
  }
  r.x *= 1.0 - 0.92 * open;
  r.y = max(r.y, up);
  return mix(vec2(1.0, 0.0), r, uAmt.w);
}
// the light of the lamps at a spot
vec3 lampsAt(vec3 p) {
  float s = 0.0;
  for (int i = 0; i < ${LAMPS}; i++) { if (i >= uLamps) break; vec3 l = uLamp[i].xyz - p; s += uLamp[i].w / (3.0 + dot(l, l)); }
  return uLampCol * s;
}
void main() {
  ivec2 at = min(ivec2(gl_FragCoord.xy) * uDiv.x + (uDiv.x >> 1), ivec2(uSize) - 1);
  float z = texelFetch(tDepth, at, 0).r;
  vec4 e = uInv * vec4((vec2(at) + 0.5) / uSize * 2.0 - 1.0, min(z, 0.99999) * 2.0 - 1.0, 1.0);
  vec3 c = e.xyz / e.w;
  float len = length(c), d = z > 0.99998 ? 4000.0 : len;
  vec3 v = mat3(uEye) * (c / len), eye = uEye[3].xyz;
  // (where a pixel's spots begin: four beginnings over 2 x 2 pixels, whose mean the frame gets, LAY_FRAG, turned on in each frame. The even pattern of the other small passes ran in streaks
  // up to the right, and at speed those stood still on the road: fine diagonal lines in the edge of the mist beside the car, Martin, 27 Dec 2026)
  float four = 0.5 * mod(floor(gl_FragCoord.x), 2.0) + 0.75 * mod(floor(gl_FragCoord.y), 2.0), j = fract(four + uAmt2.z), j2 = fract(four + uAmt2.z * 1.7);
  float to = max(dot(v, uSunWay), 0.0);
  vec3 col = uCol + uSunCol * (0.25 + 0.75 * to * to * to);
  vec3 light = vec3(0.0);
  float through = 1.0, way = 0.0, whole = 1e-4;
  vec2 W = uWay.xy, P = vec2(-W.y, W.x);

  // the street's own air: near spots close together, far ones apart
  float T = min(d, 230.0), seen = 0.0;
  if (uAmt.y + uAmt.z > 0.0) {
    float s0 = 0.0;
    for (int i = 0; i < STEPS; i++) {
      float a = (float(i) + j) / float(STEPS), s = T * a * (0.35 + 0.65 * a), a1 = float(i + 1) / float(STEPS), s1 = T * a1 * (0.35 + 0.65 * a1), ds = s1 - s0;
      s0 = s1;
      vec3 p = eye + v * s;
      vec2 b = abs(p.xz - eye.xz) / ${(N * CELL / 2).toFixed(1)};
      vec4 g = grid(p.xz);
      float in_ = 1.0 - smoothstep(0.8, 1.0, max(b.x, b.y)), h = p.y - g.r;
      // (it hangs where the houses stand close: how close, the picture round the eye says; past it all is a town's mean)
      float tight = mix(0.35, g.a, in_), high = exp(-max(h, 0.0) / mix(8.0, 13.0, tight)) * step(${'-'}2.0, h);
      vec3 q = vec3((p.xz - uFlow.xy * 0.8) * 0.031, p.y * 0.045).xzy;
      float n = n3(q + vec3(0.0, uWay.z * 0.006, 0.0)) * 0.7 + 0.3 * n3(q * 2.7 + vec3(0.3, uWay.z * 0.013, 0.1));
      float dens = (0.0045 + 0.0165 * tight) * high * (0.25 + 1.5 * smoothstep(0.32, 0.72, n)) * smoothstep(2.0, 9.0, s);
      float o = 1.0 - exp(-dens * ds * uAmt.y);
      vec3 lit = col * (0.86 + 0.2 * smoothstep(0.0, 9.0, h));
      light += through * o * lit; way += through * o * s; whole += through * o; through *= 1.0 - o;
      seen += dens * ds;
      // the car's own light in it
      if (uTailK.y > 0.0 && s < 45.0) {
        vec3 k = (uCarIn * vec4(p, 1.0)).xyz + vec3(0.0, ${'-'}0.62, uCarBox.z);
        // (two cones in the white of the lamps themselves, a dark gap between them close to the car: src/cars/carlights.js; one warm cone until 29 Dec 2026)
        float side = uCarBox.x * 0.72, r = length(k), a2 = length(vec3(k.x - side, k.yz)), b2 = length(vec3(k.x + side, k.yz));
        vec2 f = max(-k.z / max(vec2(a2, b2), 0.01), 0.0);
        f *= f; f *= f; f *= f; f *= f; f *= f; f *= f;      // (its 64th power: some 9 degrees to each side)
        light += through * vec3(0.84, 0.90, 1.08) * ((f.x + f.y) * 0.62 * uTailK.y * uAmt.z * 0.05 * ds / (1.0 + 0.02 * r * r) * (0.35 + 1.1 * n) * step(k.z, 0.0) * smoothstep(0.2, 1.5, r));
      }
    }
  }

  // the creeping mist: the last stretch of the way, under the height it reaches (more spots the nearer the ground)
  if (uAmt.x > 0.0 && d < 400.0) {
    float end = min(d, 150.0), g1 = grid((eye + v * end).xz).r, top = uCarBox.w > 0.5 && d < 25.0 ? 1.9 : 1.1;
    float from = v.y < -1e-3 ? clamp((g1 + top - eye.y) / v.y, max(0.0, end - 60.0), end) : max(0.0, end - 25.0);
    if (eye.y + v.y * end - g1 < 2.4) {
      float sum = 0.0;
      vec3 low = mix(vec3(dot(col, vec3(0.3, 0.59, 0.11))) * vec3(0.98, 1.0, 1.07), col, 0.55);
      vec3 warm = lampsAt(eye + v * mix(from, end, 0.8)) * 1.6;
      for (int i = 0; i < LOW; i++) {
        float u = (float(i) + j2) / float(LOW), s = end - (end - from) * u * u, ds = (end - from) * (2.0 * u + 0.04) / float(LOW);
        vec3 p = eye + v * s;
        vec4 g = grid(p.xz);
        float h = p.y - g.r;
        if (h > 2.4 || h < -0.6) continue;
        h = max(h, 0.0);
        vec2 cut = parted(p, h);
        // (long tongues drawn out along the wind, torn into strands; a lane's own mist, an open square has less)
        vec2 f = p.xz - uFlow.xy;
        float al = dot(f, W), ac = dot(f, P);
        ac += 0.8 * sin(al * 0.21 + uWay.z * 0.10) + cut.y * 0.7 * sin(uWay.z * 2.3 + al);
        float a = n3(vec3(al * 0.030, h * 0.10 - uWay.z * 0.008, ac * 0.085));
        float r = n3(vec3(al * 0.083 + 0.2, h * 0.55 - uWay.z * 0.020 + 0.3, ac * 0.31));
        r = 1.0 - abs(2.0 * r - 1.0);
        float cover = smoothstep(0.47, 0.74, a + 0.12 * (g.a - 0.6) + 0.3 * cut.y);      // (about half of the wet stones stay clear between the tongues)
        float H = (0.10 + 0.60 * cover * (0.35 + 0.65 * r)) * (1.0 + 2.0 * cut.y);
        float dens = cover * (0.04 + 0.96 * smoothstep(0.40, 0.95, r)) * exp(-h * h / (H * H)) * (0.45 + 0.55 * g.a) * cut.x * (1.0 + 0.9 * cut.y);
        dens *= 1.25 / (1.0 + s * 0.08);
        float o = 1.0 - exp(-dens * ds * uAmt.x * g.b);      // (g.b: less on a dried lap's driven line, more over its puddles: src/world/riga/dry.js)
        vec3 lit = low * (0.88 + 0.26 * r) + warm;
        light += through * o * lit; way += through * o * s; whole += through * o; through *= 1.0 - o;
        sum += o;
      }
      seen += sum * 0.3;
    }
  }

  // the scarves over the roofs: level sheets, each at its own height, seen where the way crosses it
  if (uAmt2.x > 0.0 && abs(v.y) > 0.004) {
    for (int i = 0; i < ${SHEETS}; i++) {
      float k = float(i), y = uFlow.z + (i == 0 ? ${'-'}2.5 : i == 1 ? 3.5 : i == 2 ? 11.0 : 24.0) + (j - 0.5) * (2.0 + 2.0 * k);
      float s = (y - eye.y) / v.y;
      if (s < 1.0 || s > min(d, 900.0)) continue;
      vec3 p = eye + v * s;
      vec2 f = p.xz - uFlow.xy * (1.0 + 0.35 * k) + k * 171.0;
      vec3 q = vec3(dot(f, W) * 0.0042, k * 0.37 + uWay.z * 0.0024, dot(f, P) * 0.0125);
      float a = n3(q), b = n3(q * vec3(3.1, 1.0, 3.7) + vec3(0.2, uWay.z * 0.004, 0.6)), w = clot(q * vec3(6.3, 1.0, 5.1));
      float cover = smoothstep(0.50, 0.80, a * 0.66 + b * 0.26 + w * 0.12 - 0.015 * k);
      // (thin as it is, it is thicker the flatter it is looked along)
      float o = 1.0 - exp(-cover * uAmt2.x * 0.34 / (0.30 + abs(v.y)));
      o *= smoothstep(0.0, 7.0, d - s) * smoothstep(8.0, 30.0, s) * (1.0 - smoothstep(0.45, 1.0, s / uAmt2.w));
      vec3 lit = col * (0.98 + 0.12 * b) + uSunCol * 0.35 * to;
      light += through * o * lit; way += through * o * s; whole += through * o; through *= 1.0 - o;
    }
  }

  // the lamps: how much of each one's light the air on this way throws to the eye (an arc's length over how near the way passes it)
  if (uAmt.z > 0.0) {
    float s = 0.0, damp = 0.016 + 0.045 * min(seen, 1.0);
    for (int i = 0; i < ${LAMPS}; i++) {
      if (i >= uLamps) break;
      vec3 l = uLamp[i].xyz - eye;
      float t = dot(l, v), h = sqrt(max(dot(l, l) - t * t, 0.0) + 0.05);
      float arc = (atan((min(d, 200.0) - t) / h) + atan(t / h)) / h;
      s += uLamp[i].w * max(arc - 0.16, 0.0) / (1.0 + max(t, 0.0) * 0.045) * (0.55 + 0.45 * n3(vec3((eye.xz + v.xz * t - uFlow.xy) * 0.11, uWay.z * 0.02))) * (1.0 - smoothstep(40.0, 100.0, t));
    }
    light += uLampCol * (s * damp * uAmt.z);
    if (uTailK.x > 0.0) {
      // (the two tail lamps: from the lamp to the ground behind it, the car itself before them from every other side)
      for (int i = 0; i < 2; i++) {
        vec3 o = (uCarIn * vec4(eye, 1.0)).xyz, w = mat3(uCarIn) * v, l = vec3(float(i * 2 - 1) * (uCarBox.x - 0.22), 0.62, uCarBox.z + 0.12) - o;
        float t = dot(l, w), h = sqrt(max(dot(l, l) - t * t, 0.0) + 0.012), a1 = min(d, t + 6.0);
        float arc = (atan((a1 - t) / h) + atan(min(t, 6.0) / h)) / h;
        light += vec3(1.0, 0.10, 0.07) * (max(arc - 0.55, 0.0) * uTailK.x * uAmt.w * 0.020 * smoothstep(${'-'}0.4, 0.6, dot(normalize(o - l * 0.0 - vec3(0.0, 0.0, uCarBox.z)), vec3(0.0, 0.0, 1.0))));
      }
    }
  }

  vec4 now = vec4(sqrt(clamp(light * 0.5, 0.0, 1.0)), 1.0 - through);
  // laid into what is kept: read where the mist of this way stood on the screen before, of the four pixels round it those that saw as far
  float m = clamp(way / whole, 2.0, 300.0);
  if (uAmt2.y > 0.5) {
    vec4 at_ = vec4(c / len * min(m, d), 1.0), was = uWas * at_, there = uWas * vec4(c, z > 0.99998 ? 0.0 : 1.0);
    // (round the car, and some metres behind it, what the car parts and its lamps light goes along with it: read where it stood by the car, or its
    // edge stays behind on the road once a frame, dark and red stripes across the lane at speed: Martin, 27 Dec 2026)
    if (uCarBox.w > 0.5) {
      vec3 k = (uCarIn * (uEye * at_)).xyz, q = max(vec3(abs(k.x) - uCarBox.x, k.y - uCarBox.y, max(-k.z - uCarBox.z, 0.4 * (k.z - uCarBox.z))), 0.0);
      float by = 1.0 - smoothstep(1.2, 3.2, length(q));
      if (by > 0.0) { was = mix(was, uWasCar * at_, by); there = mix(there, uWasCar * vec4(c, z > 0.99998 ? 0.0 : 1.0), by); }
    }
    vec2 uv = was.xy / was.w * 0.5 + 0.5;
    if (was.w > 0.0 && all(greaterThan(uv, vec2(0.0))) && all(lessThan(uv, vec2(1.0)))) {
      vec2 t = uv * vec2(textureSize(tOld, 0)) - 0.5, f = fract(t);
      ivec2 b = ivec2(floor(t)), en = textureSize(tOld, 0) - 1;
      vec4 sum = vec4(0.0);
      float ws = 0.0, far = z > 0.99998 ? 4000.0 : there.w;
      for (int k = 0; k < 4; k++) {
        ivec2 o = ivec2(k & 1, k >> 1), q = clamp(b + o, ivec2(0), en);
        float dq = farGet(texelFetch(tOldFar, q, 0).rg), w = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y);
        w *= abs(dq - far) < 0.12 * far + 0.25 ? 1.0 : 0.0;
        sum += texelFetch(tOld, q, 0) * w; ws += w;
      }
      if (ws > 0.05) now = mix(sum / ws, now, max(0.10, 1.0 - ws * 1.6));
    }
  }
  now += (j - 0.5) / 255.0 * ROUGH;
  outAir = now;
  outFar = vec4(farPut(z > 0.99998 ? 4000.0 : -c.z), 0.0, 1.0);
}
`;
// the frame with it: the mean over two small pixels each way round this one, so that each of the four beginnings has its whole share, of those that saw as far as it (none of them: the nearest in distance)
export const LAY_FRAG = /* glsl */ `
precision highp float;
precision highp int;
uniform sampler2D tAir, tFar, tNow;
uniform highp sampler2D tDepth;
uniform mat4 uInv;
uniform float uTurn, uMist;
uniform mat4 uEye;
uniform vec2 uHaze, uPix;      // where the haze begins and ends (m); a pixel's share of the picture
in vec2 vUv;
out vec4 outColor;
${FAR_GLSL}
${FLOOD_GLSL}
${FLOOD_LAY_GLSL}
void main() {
  ivec2 s = textureSize(tAir, 0);
  float z = texelFetch(tDepth, ivec2(gl_FragCoord.xy), 0).r;
  vec4 e = uInv * vec4(0.0, 0.0, z * 2.0 - 1.0, 1.0);
  float d = z > 0.99998 ? 4000.0 : -e.z / e.w;
  vec4 c = texelFetch(tNow, ivec2(gl_FragCoord.xy), 0);
  if (uFloods > 0 && d < 3900.0) c.rgb = flood(c.rgb, d);
  if (uMist < 0.5) { outColor = c; return; }
  vec2 t = vUv * vec2(s), f = fract(t) - 0.5;
  ivec2 b = ivec2(t);
  vec4 sum = vec4(0.0);
  float ws = 0.0;
  for (int k = 0; k < 9; k++) {
    ivec2 o = ivec2(k % 3, k / 3) - 1, q = clamp(b + o, ivec2(0), s - 1);
    float w = (o.x == 0 ? 1.0 : 0.5 + float(o.x) * f.x) * (o.y == 0 ? 1.0 : 0.5 + float(o.y) * f.y);
    w *= exp(-14.0 * abs(farGet(texelFetch(tFar, q, 0).rg) - d) / (d + 0.5)) + 1e-5;
    sum += texelFetch(tAir, q, 0) * w; ws += w;
  }
  sum /= ws;
  vec3 l = sum.rgb * sum.rgb * 2.0;
  l += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uTurn) - 0.5) / 255.0;
  outColor = vec4(c.rgb * (1.0 - clamp(sum.a, 0.0, 1.0)) + max(l, 0.0), c.a);
}
`;

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// The picture of the ground round the eye: a square of N x N spots that goes round itself (a spot's place in it is its place on the map, over
// and over), so moving on writes only the rows come in.
function createGrid() {
  const data = new Uint16Array(N * N * 4), at = new Int32Array(N * N * 2).fill(0x7fffffff), half = THREE.DataUtils.toHalfFloat;
  // (three pictures of the one list, taken in turn: some ten times a second one is written, and never the one the card may still be reading
  // for the frame before: on Martin's Mac a write into a picture just read held a frame up by 6 ms, CLAUDE.md "Never write into a picture the frame reads")
  const three = [0, 1, 2].map(() => {
    const tex = new THREE.DataTexture(data, N, N, THREE.RGBAFormat, THREE.HalfFloatType);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false; tex.needsUpdate = true;
    return tex;
  });
  let cur = 0, old = 0, dirty = 0, shown = 0;
  const round = [[8, 0], [-8, 0], [0, 8], [0, -8], [5.5, 5.5], [-5.5, 5.5], [5.5, -5.5], [-5.5, -5.5]];
  function ask(k, i, j, world) {
    const x = (i + 0.5) * CELL, z = (j + 0.5) * CELL, d = world.sdfAt(x, z);
    let wide = d;
    for (let r = 0; r < 8; r++) { const q = world.sdfAt(x + round[r][0], z + round[r][1]); if (q > wide) wide = q; }
    const o = k * 4;
    data[o] = half(world.heightAt(x, z)); data[o + 1] = half(Math.max(-4, Math.min(12, d))); data[o + 2] = half(dried.mist(x, z, world)); data[o + 3] = half(1 - smooth(4.5, 11, wide));
    at[k * 2] = i; at[k * 2 + 1] = j;
  }
  return {
    get tex() { return three[shown]; },
    // `most` spots asked at most, those the eye has come to first, some of the old ones over again
    step(cx, cz, world, most) {
      const i0 = Math.floor(cx / CELL) - N / 2, j0 = Math.floor(cz / CELL) - N / 2;
      let left = most;
      for (let n = 0; n < N * N && left > 0; n++) {
        const k = cur; cur = (cur + 1) % (N * N);
        const a = k % N, b = (k / N) | 0, i = i0 + (((a - i0) % N) + N) % N, j = j0 + (((b - j0) % N) + N) % N;
        if (at[k * 2] === i && at[k * 2 + 1] === j) continue;
        ask(k, i, j, world); left--; dirty++;
      }
      for (let n = Math.min(left, 24); n > 0; n--) { const k = old; old = (old + 1) % (N * N); if (at[k * 2] !== 0x7fffffff) { ask(k, at[k * 2], at[k * 2 + 1], world); dirty += 0.02; } }
      if (dirty >= 1 && (left > 0 || dirty > 1500)) { shown = (shown + 1) % 3; three[shown].needsUpdate = true; dirty = 0; return true; }
      return false;
    },
    // where a spot's middle is its texel's middle
  };
}

// `give({ mist, sunCol, sunWay })` before the first frame: the mists' colour (THREE.Color, linear), what the low sun adds to it, the way to the sun in the sky
export function createStreetAir(renderer) {
  let mist = null, sunCol = null, sunWay = null;
  const grid = createGrid(), v4 = (...a) => ({ value: new THREE.Vector4(...a) }), v3 = (...a) => ({ value: new THREE.Vector3(...a) }), m4 = () => ({ value: new THREE.Matrix4() });
  const half = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
  const U = {
    tDepth: { value: null }, tGrid: { value: grid.tex }, tNoise: MIST_NOISE, tOld: { value: null }, tOldFar: { value: null }, uDiv: { value: new Int32Array([2, 0]) }, uSize: { value: new THREE.Vector2() },
    uInv: m4(), uEye: m4(), uWas: m4(), uAmt: v4(), uAmt2: v4(), uWay: v4(0.824, 0.566, 0, 0), uFlow: v3(), uCol: v3(), uSunCol: v3(), uSunWay: v3(0, 0, -1),
    uLamps: { value: 0 }, uLamp: { value: Array.from({ length: LAMPS }, () => new THREE.Vector4()) }, uLampCol: v3(1, 0.70, 0.38),
    uCarIn: m4(), uWasCar: m4(), uCarBox: v4(0.9, 1.4, 2.2, 0), uTailK: v4(), uTrail: { value: Array.from({ length: TRAIL }, () => new THREE.Vector4()) }, uTrailBox: v4(1, 1, -1, -1),
  };
  const mat = (fragmentShader, uniforms, more = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, fog: false, ...more });
  const air = mat(AIR_FRAG, U, { defines: { STEPS: 7, LOW: 5, ROUGH: half ? '0.0' : '1.0' } });
  // (what the mist hides goes, its own light comes; the frame's alpha stays. Into a picture of its own, which stands for the frame from there on:
  // the frame's depths are read here, and a card may not read what hangs on the picture it draws into)
  const lay = mat(LAY_FRAG, { tNow: { value: null }, tAir: { value: null }, tFar: { value: null }, tDepth: U.tDepth, uInv: U.uInv, uEye: U.uEye, uTurn: { value: 0 }, uMist: { value: 1 }, uHaze: { value: new THREE.Vector2(80, 400) }, uPix: { value: new THREE.Vector2() }, ...floodUniforms });
  const out = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const seen = { texture: out.texture, depthTexture: null, width: 4, height: 4 };
  const kept = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { count: 2, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }));
  if (half) for (const k of kept) k.textures[0].type = THREE.HalfFloatType;
  let now = 0, no = 0, have = false, flowX = 0, flowZ = 0, roof = 14, roofWait = 0;
  const carWas = new THREE.Matrix4(), carNow = new THREE.Matrix4(), viewWas = new THREE.Matrix4(), projWas = new THREE.Matrix4(), eyeWas = new THREE.Vector3(), eye = new THREE.Vector3(), c = new THREE.Color();
  // where the car has gone: a point every 1.1 m or fifth of a second, let go after 5 s
  const px = new Float64Array(TRAIL), pz = new Float64Array(TRAIL), pt = new Float64Array(TRAIL).fill(-99), ps = new Float64Array(TRAIL);
  const LAST = 5;
  function trail(car, t) {
    const T = U.uTrail.value, B = U.uTrailBox.value;
    if (!car) { U.uCarBox.value.w = 0; return; }
    const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy), dx = car.x - px[1], dz = car.z - pz[1], d2 = dx * dx + dz * dz;
    if (d2 > 900) { pt.fill(-99); px.fill(car.x); pz.fill(car.z); }      // (put somewhere else)
    if (d2 > Math.max(1.2, Math.pow(v * LAST / TRAIL, 2)) || t - pt[1] > LAST / 4) {
      for (let i = TRAIL - 1; i > 1; i--) { px[i] = px[i - 1]; pz[i] = pz[i - 1]; pt[i] = pt[i - 1]; ps[i] = ps[i - 1]; }
      px[1] = car.x; pz[1] = car.z; pt[1] = t; ps[1] = Math.min(1, v / 4);
    }
    px[0] = car.x; pz[0] = car.z; pt[0] = t; ps[0] = Math.min(1, v / 4);
    B.set(car.x - 5, car.z - 5, car.x + 5, car.z + 5);
    for (let i = 0; i < TRAIL; i++) {
      const age = Math.min(1, (t - pt[i]) / LAST);
      T[i].set(px[i], pz[i], age, age < 1 ? ps[i] : 0);
      if (age < 1) { B.x = Math.min(B.x, px[i] - 3.2); B.y = Math.min(B.y, pz[i] - 3.2); B.z = Math.max(B.z, px[i] + 3.2); B.w = Math.max(B.w, pz[i] + 3.2); }
    }
  }
  const api = {
    warming: false,                       // (its programs made with the finish's: look.warm, src/look.js)
    give(o) { mist = o.mist; sunCol = o.sunCol; sunWay = o.sunWay; },
    on: true, div: 2,                     // this page and rung have it; the frame's pixels to one of its own (applyFx)
    values: { creep: 0, airdeep: 0, airlight: 0, carmist: 1, roofmist: 0 },
    uniforms: U, air, lay, kept, grid, out,
    floods: null,                         // the landmarks' light (src/floodlight.js), laid on in the same pass
    get some() { const v = api.values; return v.creep > 0 || v.airdeep > 0 || v.airlight > 0 || v.roofmist > 0; },
    get misty() { return api.warming || (api.some && !!MIST_NOISE.value); },
    get active() { return api.warming || (api.on && !!mist && (api.misty || !!api.floods?.lit)); },
    cut() { have = false; },
    // once a frame before it is drawn. t: the page's clock (s), lamps: the wet streaks' picked ones ({ N, X, Y, Z, shown }), car: ours or null, m: its drawn
    // group, half: [half width, height, half length], brake: its brakes on, reach: the haze's end (m), k: how strongly the lamps shine
    update(t, dt, camera, world, { lamps, shops = null, car, group, box, brake, head = 1, reach, near = 80, k = 1 }) {
      if (!api.active || !world) return;
      lay.uniforms.uHaze.value.set(Math.min(near, reach - 1), reach);
      if (!api.misty) return;
      const x = camera.position.x, z = camera.position.z;
      grid.step(x, z, world, have ? 260 : 1200);
      U.tGrid.value = grid.tex;
      const w = WIND.value, g = gustAt(x, z);
      const v = 0.35 + 0.95 * g;
      flowX += w.x * v * dt; flowZ += w.y * v * dt;
      U.uWay.value.set(w.x, w.y, t % 4000, 0);
      roofWait -= dt;
      if (roofWait <= 0) {      // (the roofs' height hereabouts: some spots round the eye, the mean of those with a house)
        roofWait = 0.5;
        let s = 0, n = 0;
        for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 12 + 5 * i, y = world.roofSoon(x + Math.cos(a) * r, z + Math.sin(a) * r); if (y !== undefined && y > -1e3) { s += y; n++; } }
        const want = n > 3 ? s / n : world.heightAt(x, z) + 14;
        roof += (want - roof) * (Math.abs(want - roof) > 25 ? 1 : 0.12);
      }
      U.uFlow.value.set(flowX, flowZ, roof);
      c.copy(mist).convertLinearToSRGB(); U.uCol.value.set(c.r, c.g, c.b);
      if (sunCol) U.uSunCol.value.set(sunCol[0], sunCol[1], sunCol[2]);
      if (sunWay) U.uSunWay.value.copy(sunWay);
      let n = 0;
      const most = shops ? LAMPS - 3 : LAMPS;
      if (lamps) {
        const L = U.uLamp.value;
        for (let i = 0; i < lamps.N; i++) {
          if (lamps.shown[i] < 0.01) continue;
          const dx = lamps.X[i] - x, dy = lamps.Y[i] - camera.position.y, dz = lamps.Z[i] - z, d = Math.sqrt(dx * dx + dy * dy + dz * dz), q = lamps.shown[i] * (1 - smooth(75, 100, d)) * k;
          // (the nearest ten, or seven and three shops; farther than those: left out)
          if (n < most) L[n++].set(lamps.X[i], lamps.Y[i], lamps.Z[i], q);
          else { let far = -1, fd = d; for (let j = 0; j < most; j++) { const u = L[j], a = u.x - x, b = u.y - camera.position.y, f = u.z - z, h = Math.sqrt(a * a + b * b + f * f); if (h > fd) { fd = h; far = j; } } if (far >= 0) L[far].set(lamps.X[i], lamps.Y[i], lamps.Z[i], q); }
        }
      }
      // (a shop's window throws its light out over the pavement, softer than a lamp)
      if (shops) for (let k = 0; k < 3; k++) if (shops[k * 4 + 3] > 0.01) U.uLamp.value[n++].set(shops[k * 4], shops[k * 4 + 1], shops[k * 4 + 2], shops[k * 4 + 3] * 0.42);
      U.uLamps.value = n;
      trail(car, t);
      if (car && group) {
        U.uCarIn.value.copy(carNow.copy(group.matrixWorld)).invert();
        U.uCarBox.value.set(box[0], box[1], box[2], 1);
        const s = Math.min(1, Math.sqrt(car.vx * car.vx + car.vy * car.vy) / 9);
        U.uTailK.value.x += ((brake ? 1.5 : 0.5) - U.uTailK.value.x) * Math.min(1, dt * 14); U.uTailK.value.y = head; U.uTailK.value.z = s;
      } else U.uTailK.value.set(0, 0, 0, 0);
      U.uAmt2.value.w = Math.max(60, reach);
    },
    // the frame with the air in it: a picture to read in the frame's place, with its size and its depths
    draw(frame, camera, pass, w, h) {
      const D = api.div, a = Math.max(2, Math.ceil(w / D)), b = Math.max(2, Math.ceil(h / D)), v = api.values;
      if (out.width !== w || out.height !== h) sizeTo(out, w, h);
      if (kept[0].width !== a || kept[0].height !== b) { for (const k of kept) sizeTo(k, a, b); have = false; }
      no = (no + 1) % 64;
      eye.setFromMatrixPosition(camera.matrixWorld);
      if (eye.distanceToSquared(eyeWas) > 900) have = false;
      U.tDepth.value = frame.depthTexture;
      U.uDiv.value[0] = D; U.uSize.value.set(w, h);
      U.uInv.value.copy(camera.projectionMatrixInverse); U.uEye.value.copy(camera.matrixWorld);
      U.uWas.value.multiplyMatrices(viewWas, camera.matrixWorld).premultiply(projWas);
      if (!have) carWas.copy(carNow);
      U.uWasCar.value.copy(U.uCarIn.value).multiply(camera.matrixWorld).premultiply(carWas).premultiply(viewWas).premultiply(projWas);
      U.uAmt.value.set(v.creep, v.airdeep, v.airlight, v.carmist);
      U.uAmt2.value.x = v.roofmist; U.uAmt2.value.y = have ? 1 : 0; U.uAmt2.value.z = (no * 0.618034) % 1;
      U.tOld.value = kept[now].textures[0]; U.tOldFar.value = kept[now].textures[1];
      const misty = api.misty;
      lay.uniforms.uMist.value = misty ? 1 : 0; lay.uniforms.uPix.value.set(1 / w, 1 / h);
      if (misty) { now = 1 - now; pass(air, kept[now]); }
      lay.uniforms.tAir.value = kept[now].textures[0]; lay.uniforms.tFar.value = kept[now].textures[1]; lay.uniforms.uTurn.value = U.uAmt2.value.z;
      lay.uniforms.tNow.value = frame.texture;
      pass(lay, out);
      carWas.copy(carNow); viewWas.copy(camera.matrixWorldInverse); projWas.copy(camera.projectionMatrix); eyeWas.copy(eye);
      have = misty;
      seen.depthTexture = frame.depthTexture; seen.width = w; seen.height = h;
      return seen;
    },
  };
  return api;
}
