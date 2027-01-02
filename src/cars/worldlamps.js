// Head lamps that light the world, tried in Riga first, in Helsinki, Hämeenlinna and Rapla since the day after (Martin, 29 Dec 2026: "turn them on for riga, but in riga lets try a new sort of front lights. the pattern they throw and the angles can
// remain roughly the same, but i am looking more for lghts that interact with the world, create mirrorings on other places etc. think of some real ways how front lights should interact with
// the surroundings and the road"). The beams are those of src/cars/carlights.js; what is new is where their light goes once it has left the lamp:
// - A wet road throws most of it on, not back: the road under the beam is dimmer than a dry one, and the light goes up again onto whatever stands ahead (a wall, a crown, the underside of a
//   gateway), broken up by the wet and dry patches it came off, so it swims there as the car drives.
// - What it lights is lit by the way it faces, a trunk's side and a kerb's face, and posts, trunks and parked cars throw a shadow from each lamp, two that part and swing past.
// - A street's windows throw it back: pale patches as large as the panes on the road and on the houses opposite, and the lamps themselves stand as two points in dark glass.
// - A wall one drives up to is a lamp of its own: the road and the car's nose have its warm light.
// - Signs and parked cars' reflectors send it straight back to where it came from, from far beyond the beam.
// - And all of that stands in the wet road again, since the road's mirror (src/wetmirror.js) reads the same light.
// It is one small pass at half the frame each way, before the wet road's mirror; the light goes into a picture, and the pass that builds the picture up over the frames (CARLIT of
// src/temporal.js) reads this frame's and the last one's where the beams were worked out before, so nothing trails behind a car. No lamp in the scene, no list made a frame.
// `?worldlamps=0`: the beams alone. The look's `clworld` (LAMPS ON THE WORLD): all of it but the beams, 0 to 2.
import { sizeTo } from '../sized.js';
import * as THREE from 'three';
import { CAR_BEAMS as BASE } from './carlights.js';
import { dried } from '../wetalpha.js';

// (how strong all of it is, one base for every city and the few figures that are a city's own: src/cars/lampbase.js)
const CARS = 4, STANDS = 8, BACKS = 8, WALLS = 3;
const cut = BASE.glsl.indexOf('#ifdef STONY'), end = BASE.glsl.indexOf('void beamsAt'), BEAM = BASE.glsl.slice(0, cut), STONES = BASE.glsl.slice(cut, end);
// (what the two passes and the wet mirror share: this frame's light and the last one's, how deep into the frame it reaches)
const now = { pic: null, was: null, at: new THREE.Vector4(), have: 0, deep: 0 };

export const WORLD_BEAMS = {
  defines: { ...BASE.defines, WORLDLIT: '' }, size: BASE.size,
  uniforms: () => { const b = BASE.uniforms(), u = { uBeams: b.uBeams, tWorld: { value: null }, tWorldWas: { value: null }, uWorldAt: { value: new THREE.Vector4() }, uWorldHave: { value: 0 } }; for (const k of ['tStones', 'uMapX', 'uMapZ', 'uStony']) if (b[k]) u[k] = b[k]; return u; },
  glsl: /* glsl */ `
uniform float uBeams, uWorldHave;
uniform sampler2D tWorld, tWorldWas;  // the cars' light on what this frame shows, at half its size, and the last frame's
uniform vec4 uWorldAt;                // its size, which of its four dots of the frame each looked at (0 or 1 each way)
${STONES}
float farW(float d) { return -(uInv[2][2] * (d * 2.0 - 1.0) + uInv[3][2]) / (uInv[2][3] * (d * 2.0 - 1.0) + uInv[3][3]); }
void beamsAt(vec3 v, float d, out vec3 now, out vec3 was) {
  now = was = vec3(0.0);
  vec2 g = (vUv * uSize - uJit) * 0.5 - 0.5, i = floor(g), f = g - i;
  ivec2 end = ivec2(uSize) - 1, last = ivec2(uWorldAt.xy) - 1;
  float z = farW(d), ws = 1e-5, lo = 1e3, hi = 0.0;
  for (int k = 0; k < 4; k++) {
    vec2 q = vec2(k & 1, k >> 1); ivec2 m = clamp(ivec2(i + q), ivec2(0), last);
    float w = (abs(1.0 - q.x - f.x) + 0.02) * (abs(1.0 - q.y - f.y) + 0.02) / (0.004 * z + abs(farW(texelFetch(tDepth, min(m * 2 + ivec2(uWorldAt.zw), end), 0).r) - z));
    vec3 one = texelFetch(tWorld, m, 0).rgb;
    now += one * w; ws += w; lo = min(lo, one.g); hi = max(hi, one.g);
  }
  now /= ws; was = now;
  if (uWorldHave > 0.0) { vec4 s = uWas * vec4(v, 1.0); vec2 u = s.xy / s.w * 0.5 + 0.5; if (s.w > 0.0 && all(greaterThan(u, vec2(0.0))) && all(lessThan(u, vec2(1.0)))) was = textureLod(tWorldWas, u * uSize / (2.0 * uWorldAt.xy), 0.0).rgb; }
  // (where the light differs from one dot to the next, the last frame's looked at other leaves: its difference to this one's says nothing of how the beams went on, and what is kept is left as it is)
  was = mix(was, now, smoothstep(0.15, 0.45, (hi - lo) / (hi + 0.02)));
}
// The same light for each of two surfaces that meet here: on the one that c lies on (it faces n), and on what stands out of it (src/temporal.js, where a wall meets the pavement)
void beamsApart(ivec2 at, vec3 c, vec3 n, float off, out vec3 own, out vec3 far) {
  own = far = vec3(0.0);
  float a = 1e-6, b = 1e-6;
  ivec2 end = ivec2(uSize) - 1, last = ivec2(uWorldAt.xy) - 1, mid = at >> 1;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    ivec2 m = clamp(mid + ivec2(i, j), ivec2(0), last), q = min(m * 2 + ivec2(uWorldAt.zw), end);
    vec2 d = vec2(q - at);
    float w = exp(-0.5 * dot(d, d)), e = abs(dot(n, spot(q) - c));
    vec3 one = texelFetch(tWorld, m, 0).rgb;
    if (e < off) { own += one * w; a += w; } else { w /= 1.0 + e * e * 100.0; far += one * w; b += w; }
  }
  own /= a; far /= b;
  if (a < 1e-5) own = far; else if (b < 1e-5) far = own;
}
`,
  // (the same call as the plain lamps': where the picture lies, and which stones this frame shows)
  put(u, n, f, then, stands, view) {
    if (n) return 0;
    if (u.tStones) {
      const v = view.elements;
      if (!u.tStones.value) u.tStones.value = BASE.stones();
      u.uMapX.value.set(v[0], v[1], v[2], -(v[0] * v[12] + v[1] * v[13] + v[2] * v[14])); u.uMapZ.value.set(v[8], v[9], v[10], -(v[8] * v[12] + v[9] * v[13] + v[10] * v[14]));
    }
    u.tWorld.value = now.pic; u.tWorldWas.value = now.was; u.uWorldAt.value.copy(now.at); u.uWorldHave.value = now.have > 1 ? 1 : 0;
    return now.pic ? now.deep : 0;
  },
};

const VERT = /* glsl */ `in vec3 position; in vec2 uv; out vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position, 1.0); }`;
// Places here are metres from the camera along the map's own ways, but for a car's own space (p) where its beam is worked out
const FRAG = /* glsl */ `
precision highp float;
precision highp int;
in vec2 vUv;
out vec4 outColor;
uniform sampler2D tNow, tNoise;
uniform highp sampler2D tDepth;
uniform mat4 uInv;
uniform mat3 uEye;
uniform vec3 uCam;
uniform vec2 uDot;                    // which of its four dots of the frame each looks at this time (0 or 1 each way)
uniform float uRain, uK, uGain, uRed;  // how wet the streets are here; how strong all but the beams is; and everything (gain)
uniform vec2 uGlass;
uniform vec3 uTint;
uniform int uCars, uOwn, uStands, uBacks, uWalls;
uniform mat4 uCarIn[${CARS}];
uniform vec4 uLampW[${CARS}];         // the middle between a car's two lamps; how bright they are whoever looks
uniform vec4 uAhead;                  // our car's way (x, z), how far out its lamps stand
uniform vec4 uStand[${STANDS}];       // what stands in our beams: where (x, z), half as wide, its top
uniform float uStandK[${STANDS}];
uniform vec4 uBack[${BACKS}];         // what sends the light straight back: where, how large
uniform vec4 uBackK[${BACKS}];        // (in which colour, how strong)
uniform vec4 uWall[${WALLS}], uWallK[${WALLS}], uWallAt[${WALLS}];      // a wall before us: a point of it, the way it faces; how much of it there is, along it and up to where its windows are counted from, how far off; where the beam meets it
${BEAM}
// (by the frame's own dots, never by shares of the screen: where the frame's height is odd, this picture's middle row looked right between two rows of dots, a real card
// took one row for both, the road there faced the eye and a bright line lay across it before the car, on in one frame and off in the next; 30 Dec 2026, Martin, in Rapla)
float deepAt(ivec2 q) { return texelFetch(tDepth, clamp(q, ivec2(0), textureSize(tDepth, 0) - 1), 0).r; }
vec3 spotAt(ivec2 q) {
  ivec2 size = textureSize(tDepth, 0);
  vec4 e = uInv * vec4((vec2(q) + 0.5) / vec2(size) * 2.0 - 1.0, min(texelFetch(tDepth, clamp(q, ivec2(0), size - 1), 0).r, 0.99999) * 2.0 - 1.0, 1.0); return e.xyz / e.w;
}
const vec3 LED = vec3(1.16, 1.06, 1.06), COLD = vec3(0.90, 0.96, 1.30);
// a street's windows on a wall: s metres along it, h over the ground; soft at the panes' edges by e
float panes(float s, float h, float e) {
  float a = abs(fract(s / 2.5) - 0.5) * 2.5, f = floor(h / 3.4), b = abs(h - f * 3.4 - 1.85);
  return smoothstep(0.62 + e, 0.62 - e, a) * smoothstep(0.85 + e, 0.85 - e, b) * smoothstep(0.02, 0.05 + 0.5 * e, a) * smoothstep(-0.2, 0.4, h);
}
void main() {
  ivec2 at = min(ivec2(gl_FragCoord.xy) * 2 + ivec2(uDot), textureSize(tDepth, 0) - 1);
  float z = texelFetch(tDepth, at, 0).r;
  if (z >= uBeams) { outColor = vec4(0.0); return; }
  vec3 c = spotAt(at);
  vec3 r = spotAt(at + ivec2(1, 0)) - c, l = c - spotAt(at - ivec2(1, 0)), u = spotAt(at + ivec2(0, 1)) - c, o = c - spotAt(at - ivec2(0, 1));
  // (to which side the surface goes on as a plane, by two dots each way: what the depth picture holds runs straight along one. By the nearer of two neighbours alone the
  // pavement's last row before a wall faced half the lamps, as the wall does)
  vec4 k1 = vec4(deepAt(at + ivec2(1, 0)), deepAt(at - ivec2(1, 0)), deepAt(at + ivec2(0, 1)), deepAt(at - ivec2(0, 1)));
  vec4 k2 = abs(vec4(deepAt(at + ivec2(2, 0)), deepAt(at - ivec2(2, 0)), deepAt(at + ivec2(0, 2)), deepAt(at - ivec2(0, 2))) - 2.0 * k1 + z);
  vec3 n = cross(k2.x < k2.y ? r : l, k2.z < k2.w ? u : o); n /= max(length(n), 1e-9);
  vec4 here = texelFetch(tNow, at, 0);
  #ifdef WET
  float wet = 1.0 - here.a;
  #else
  const float wet = 0.0;      // (the frame's alpha says something else there)
  #endif
  vec3 w = uEye * c, nw = uEye * n, E = vec3(0.0);
  float lies = smoothstep(0.55, 0.9, nw.y);
  // (leaves, twigs, grass, wire: where both neighbours stand off each their own way there is no surface to face anywhere, and what was worked out of them was another way each frame: such a place
  // is lit as a crown is on the whole)
  vec2 da = min(abs(vec2(r.z, u.z)), abs(vec2(l.z, o.z))), db = abs(vec2(r.z - l.z, u.z - o.z)) / (abs(vec2(r.z, u.z)) + abs(vec2(l.z, o.z)) + 1e-5);
  vec2 dc = smoothstep(vec2(0.002), vec2(0.006), da / -c.z) * smoothstep(vec2(0.2), vec2(0.5), db);
  float rough = max(dc.x, dc.y);
  for (int i = 0; i < ${CARS}; i++) {
    if (i >= uCars) break;
    if (z < uBeamZ[i].x || z > uBeamZ[i].y) continue;
    vec3 p = (uCarIn[i] * vec4(c, 1.0)).xyz;
    if (abs(p.x) > 3.0 + 1.6 * abs(p.z) || p.z < -7.0 - uBeamTo[i] || p.z > 13.0 || abs(p.y) > 12.0) continue;
    vec3 b = beam(i, p) * uTint, nc = mat3(uCarIn[i]) * n;
    vec4 A = uBeamAt[i];
    float d = -p.z - A.x, full = uLampW[i].w;
    b *= mix(uRed, 1.0, smoothstep(-1.2, 0.2, d));      // (the red behind is hardly brighter than elsewhere)
    if (d > 0.0) {
      // (what stands up is lit by the way it faces; the wet road keeps half of what falls on it, the rest goes on)
      vec3 lamp = vec3(clamp(p.x, -A.w, A.w), A.z, -A.x) - p;
      // (and beside the beam a lamp spills some of its light low and wide: a rail, a kerb, the stems along the road)
      if (lies < 0.95) { float g = p.x / (1.6 + 0.8 * d); b += LED * (0.20 * full * min(uK, 1.6) * (1.0 - lies) * exp(-1.4 * g * g) * smoothstep(3.0, 0.7, p.y) * smoothstep(0.2, 2.0, d) * smoothstep(46.0, 20.0, d) / (1.0 + 0.004 * d * d)); }
      b *= mix(mix(0.10 + 1.15 * max(dot(nc, normalize(lamp)), 0.0), 1.0, lies), 0.7, rough);
      if (i == uOwn) {
        // each lamp's shadow of what stands in its way: how near the way from the lamp to here goes by it, and whether over its top
        float dark = 0.0;
        for (int j = 0; j < uStands; j++) {
          vec4 S = uStand[j];
          for (int k = 0; k < 2; k++) {
            vec2 side = vec2(-uAhead.y, uAhead.x) * uAhead.z * float(k * 2 - 1), a = uLampW[i].xz + side, m = w.xz - a, q = S.xy - a;
            float L = dot(m, m), t = dot(q, m) / L;
            if (t < 0.02 || t * sqrt(L) > sqrt(L) - S.z - 0.12) continue;
            float off = abs(q.x * m.y - q.y * m.x) / sqrt(L), soft = 0.03 + 0.05 * (1.0 / t - 1.0), top = uLampW[i].y + (w.y - uLampW[i].y) * t;
            dark += 0.46 * uStandK[j] * smoothstep(S.z + soft, max(S.z - soft, 0.0), off) * min(1.0, S.z / soft) * smoothstep(S.w + 0.08, S.w - 0.08, top);
          }
        }
        b *= 1.0 - min(dark, 0.92);
      }
      b *= mix(1.0, 0.5, wet * lies * min(uK, 1.0));
      // Up again off the wet road: from the lamp's own picture under it, by the stones it came off
      float y = p.y;
      if (uRain > 0.0 && y > 0.04 && d > 0.6 && lies < 0.98) {
        float t = (A.z + y) / d, k = A.z / (A.z + y), f = 1.0 - min(t * 1.2, 1.0);
        float give = (0.05 + 0.95 * f * f * f * f) * smoothstep(0.42, 0.04, t) * hump(p.x / (0.9 + 0.36 * d)) * smoothstep(46.0, 18.0, d) / (1.0 + 0.0025 * d * d) * smoothstep(0.04, 0.4, y);
        if (give > 0.002) {
          vec2 road = uLampW[i].xz + (w.xz - uLampW[i].xz) * k + uCam.xz;
          // (a metre of wall stands for up to some 30 m of road low down, so the noise's fine grain stood in streaks that raced up the wall as the car drove: read as coarse as a
          // patch is there, 3 m of road at least. 2 Jan 2027, Martin: "the headlights mirror from a wet road to the houses isflickering")
          float broad = log2(max(3.0, 1.5 * d * A.z / ((A.z + y) * (A.z + y))));
          float a = textureLod(tNoise, road * 0.043, min(2.46 + broad, 8.0)).r + textureLod(tNoise, road.yx * 0.0131 + 0.37, min(0.75 + broad, 8.0)).r - 1.5;
          give *= 0.25 + 1.5 * smoothstep(-0.16, 0.20, a);
          give *= max(dot(nc, normalize(vec3(clamp(p.x, -A.w, A.w), -A.z, -A.x) - p)), 0.0);
          E += LED * (0.62 * uK * uRain * full * give);
        }
      }
    }
    E += b;
    #ifdef STREAKS
    // (another car's lamps along the wet road towards the eye, where no mirror of the street is drawn)
    if (i != uOwn && wet > 0.02 && lies > 0.5) {
      vec3 L = uLampW[i].xyz - w; float dl = length(L);
      vec3 h = normalize(L / dl - normalize(w)); float a = max(h.y, 0.0), s = dot(mat3(uCarIn[i]) * transpose(uEye) * (-w), vec3(0.0, 0.0, -1.0));
      if (s > 0.0) E += LED * (uK * full * wet * 1.4 * pow(a, 90.0) * smoothstep(60.0, 20.0, dl));
    }
    #endif
  }
  if (uOwn >= 0 && uK > 0.0) {
    vec3 lamp = uLampW[uOwn].xyz; float full = uLampW[uOwn].w * uK;
    for (int j = 0; j < uWalls; j++) {
      vec4 W = uWall[j], K = uWallK[j];
      if (K.x < 0.01) continue;
      float a = dot(w.xz - W.xy, W.zw), la = dot(lamp.xz - W.xy, W.zw);
      if (la < 0.3) continue;
      vec2 T = vec2(-W.w, W.z);
      vec3 V = lamp - vec3(W.z, 0.0, W.w) * (2.0 * la);      // (the lamps as they stand behind the glass)
      if (a > 0.3) {
        // the wall's own light, soft and warm, from round where the beam meets it
        vec3 q = uWallAt[j].xyz - w; float qd = dot(q, q); q /= sqrt(qd + 1e-4);
        E += vec3(1.12, 1.0, 0.84) * (0.55 * full * K.x * uWallAt[j].w * max(dot(nw, q), 0.0) * max(-dot(q.xz, W.zw), 0.0) / (1.0 + 0.22 * qd));
        // and its windows' patches: the pane this place is lit through
        vec3 g = V + (w - V) * (la / (la + a)), m = g - lamp;
        float D = length(m.xz), on = dot(m.xz, uAhead.xy), side = (m.x * uAhead.y - m.z * uAhead.x) / max(on, 0.1), D2 = length(w - V);
        if (on > 0.2 && D2 < 46.0) {
          float s = dot(g.xz - W.xy, T) + K.y, h = g.y - K.z, cosw = la / D, f = 1.0 - cosw;
          vec2 bow = vec2(textureLod(tNoise, vec2(s, h) * 0.021, 1.0).r, textureLod(tNoise, vec2(h, s) * 0.019 + 0.4, 1.0).r) - 0.75;      // (old panes are not flat)
          float up = (g.y - lamp.y) / D, p = panes(s + bow.x * a * 0.22, h + bow.y * a * 0.22, 0.07 + 0.02 * a) * hump(side / 0.55) * smoothstep(0.30, 0.0, up) * (0.10 + 0.9 * f * f * f);
          E += COLD * (1.5 * full * K.x * p * max(dot(nw, normalize(V - w)), 0.0) * (0.6 + 1.6 * textureLod(tNoise, w.xz * 0.05 + uCam.xz * 0.05, 1.0).r - 0.6) * smoothstep(46.0, 25.0, D2) / (1.0 + 0.004 * D2 * D2));
        }
      } else if (a > -0.45 && dot(W.xy, W.zw) < 0.0) {
        // the two lamps in its dark panes, as the eye sees them there
        float glass = smoothstep(uGlass.y, uGlass.x, dot(here.rgb, vec3(0.3, 0.55, 0.15))) * (1.0 - lies);
        if (glass > 0.0) {
          vec3 way = normalize(w), off = vec3(-uAhead.y, 0.0, uAhead.x) * uAhead.z;
          off -= vec3(W.z, 0.0, W.w) * (2.0 * dot(off.xz, W.zw));
          float s = 0.0;
          for (int k = -1; k <= 1; k += 2) { vec3 v = V + off * float(k); float dv = length(v), e = length(way - v / dv) / (0.10 / dv + 0.0022); s += exp(-e * e) + 0.05 * exp(-0.06 * e * e); }
          E += vec3(0.92, 0.98, 1.2) * (30.0 * glass * s * min(full, 2.0) * K.x);
        }
      }
    }
    for (int j = 0; j < uBacks; j++) {
      vec3 q = w - uBack[j].xyz; float R = uBack[j].w, k = dot(q, q) / (R * R);
      if (k < 1.0) E += uBackK[j].rgb * (uBackK[j].w * full * smoothstep(1.0, 0.55, k) * smoothstep(0.15, 0.6, dot(nw, normalize(lamp - w))));
    }
  }
  // (never a white hole: the brighter, the less more of it adds)
  E *= uGain; outColor = vec4(E / (1.0 + 0.10 * max(E.r, max(E.g, E.b))), 1.0);
}
`;

// C: lampsHere(a city's CAR_LAMPS)
export function createWorldLamps({ noise, phone = false, light: C }) {
  const v4 = (n) => ({ value: Array.from({ length: n }, () => new THREE.Vector4()) }), v2 = () => ({ value: new THREE.Vector2() });
  const { tStones, uMapX, uMapZ, uCarThen, ...beams } = BASE.uniforms();
  const U = {
    ...beams, tNow: { value: null }, tDepth: { value: null }, tNoise: noise, uInv: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Matrix3() }, uCam: { value: new THREE.Vector3() }, uDot: v2(),
    uRain: { value: 0 }, uK: { value: 1 }, uGain: { value: 1 }, uRed: { value: C.red }, uGlass: { value: new THREE.Vector2(C.glass[0], C.glass[1]) }, uTint: { value: new THREE.Vector3(...C.tint) }, uCars: { value: 0 }, uOwn: { value: -1 }, uStands: { value: 0 }, uBacks: { value: 0 }, uWalls: { value: 0 }, uCarIn: { value: Array.from({ length: CARS }, () => new THREE.Matrix4()) },
    uLampW: v4(CARS), uAhead: { value: new THREE.Vector4() }, uStand: v4(STANDS), uStandK: { value: new Float32Array(STANDS) }, uBack: v4(BACKS), uBackK: v4(BACKS), uWall: v4(WALLS), uWallK: v4(WALLS), uWallAt: v4(WALLS),
  };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...U, uCarThen }, defines: { ...(C.wet ? { WET: '' } : {}), ...(C.wet && phone ? { STREAKS: '' } : {}) }, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  mat.name = "the cars' light on the world";
  const pics = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  let which = 0, no = 0, warming = false, wait = 0, clock = 0, fx = true, things = null;
  // What our lamps meet, looked for some seven times a second in the map's metres; how much each counts goes to nothing where the next one would take its place, so none comes or goes at once
  const stand = new Float64Array(STANDS * 4), sd = new Float64Array(STANDS + 1), back = new Float64Array(BACKS * 5), bd = new Float64Array(BACKS + 1);
  const wall = Array.from({ length: WALLS }, () => ({ k: 0, on: false, x: 0, z: 0, nx: 0, nz: 1, y: 0, hx: 0, hz: 0, d: 0 }));
  const TURN = [0, -0.5, 0.5], trunks = [], tops = [], N = [0, 0];
  let stands = 0, backs = 0, cx = 0, cz = 0, s = 0, c = 1, lx = 0, ly = 0, lz = 0, out = 0.6, own = null;
  const smooth = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  function keep(list, ds, size, many, n, d, a, b, e, f, g) {      // one more into a list of the nearest; how many there are now
    let j = Math.min(n, many);
    if (n >= many && d >= ds[many]) return n;
    for (; j > 0 && ds[j - 1] > d; j--) { ds[j] = ds[j - 1]; if (j < many) for (let k = 0; k < size; k++) list[j * size + k] = list[(j - 1) * size + k]; }
    ds[j] = d;
    if (j < many) { const o = j * size; list[o] = a; list[o + 1] = b; list[o + 2] = e; list[o + 3] = f; if (size > 4) list[o + 4] = g; }
    return Math.min(n + 1, many + 1);
  }
  // (how far ahead of the lamps a place is, if it stands in their light at all)
  const ahead = (x, z, most, wide) => { const dx = x - lx, dz = z - lz, d = dx * s - dz * c, e = dx * c + dz * s; return d > 0.4 && d < most && Math.abs(e) < 1.6 + wide * d ? d : -1; };
  const onStand = (x, y, z, half, high) => {
    const a = ahead(x, z, 26, 0.55);
    if (half > 0 && a > 0) stands = keep(stand, sd, 4, STANDS, stands, a, x, z, half, y + high, 0);
    if (half < 0) { const b = ahead(x, z, 75, 0.5); if (b > 3) backs = keep(back, bd, 5, BACKS, backs, b, x, y + high - 0.34, z, 0.62, 0); }
  };
  function gather(world) {
    stands = backs = 0; sd.fill(26); bd.fill(75);
    const mx = lx + s * 13, mz = lz - c * 13;
    things.props()?.standing(lx + s * 36, lz - c * 36, 42, onStand);
    world.trunksNear(mx, mz, 14, trunks, tops);
    for (let i = 0, k = 0; i < trunks.length; i += 3, k++) onStand(trunks[i], tops[k], trunks[i + 1], trunks[i + 2], 0);
    const l = things.parked();
    if (l) for (let i = 0; i < l.length; i++) {
      const b = l[i], a = ahead(b.x, b.z, 45, 0.6);
      if (a < 0) continue;
      if (a < 24) stands = keep(stand, sd, 4, STANDS, stands, a, b.x, b.z, 0.92, b.y + 1.15, 0);
      // (its two red reflectors, where its tail is to us, one ball over both ends of the bumper would light the lid: two small ones)
      const bs = Math.sin(b.yaw), bc = Math.cos(b.yaw), turned = bs * s + bc * c;
      if (turned > 0.35) for (let k = -1; k <= 1; k += 2) { const o = (b.hw - 0.2) * k; backs = keep(back, bd, 5, BACKS, backs, a + 4, b.x - bs * (b.hl - 0.08) + bc * o, b.y + 0.72, b.z + bc * (b.hl - 0.08) + bs * o, 0.24, 1); }
    }
  }
  // The wall one of three ways meets: gone along by how far off the nearest house is, and the way it faces there from a metre and a half to each side
  function meet(i, world) {
    const w = wall[i], a = TURN[i], ds = s * Math.cos(a) + c * Math.sin(a), dc = c * Math.cos(a) - s * Math.sin(a), most = i ? 24 : 34;
    let t = 0.4, hit = false;
    for (let k = 0; k < 22 && t < most; k++) { const d = world.sdfAt(lx + ds * t, lz - dc * t); if (d < 0.12) { hit = true; break; } t += Math.max(0.25, d * 0.95); }
    const x = lx + ds * t, z = lz - dc * t;
    let nx = 0, nz = 0;
    if (hit) {
      nx = world.sdfAt(x + 1.2, z) - world.sdfAt(x - 1.2, z); nz = world.sdfAt(x, z + 1.2) - world.sdfAt(x, z - 1.2);
      const l = Math.sqrt(nx * nx + nz * nz);
      if (l < 0.4) hit = false; else { nx /= l; nz /= l; const g = world.groundAt(x + nx, z + nz, ly); w.g = g; if (!(world.wallTop(x, z, ly) - g > 2.6)) hit = false; }
    }
    if (!hit) { w.on = false; return; }
    const same = w.k > 0.01 && nx * w.nx + nz * w.nz > 0.96 && Math.abs((x - w.x) * w.nx + (z - w.z) * w.nz) < 0.7;
    if (!same && w.k > 0.02) { w.on = false; return; }      // (another wall: this one is let go first)
    const e = same ? 0.3 : 1;
    w.nx += (nx - w.nx) * e; w.nz += (nz - w.nz) * e;
    const l = Math.sqrt(w.nx * w.nx + w.nz * w.nz); w.nx /= l; w.nz /= l;
    // (its point slides along with the beam)
    if (same) { const off = (x - w.x) * w.nx + (z - w.z) * w.nz; w.x += w.nx * off * 0.3; w.z += w.nz * off * 0.3; w.y += (w.g - w.y) * 0.3; } else { w.x = x; w.z = z; w.y = w.g; w.hx = x; w.hz = z; w.d = t; }
    w.tx = x; w.tz = z; w.td = t; w.on = true;
  }
  let turn = 0;
  const api = {
    gain: C.gain, more: C.more, behind: C.behind,
    k: 1,                              // the look's `clworld`
    rain: C.damp,                      // how wet the city is
    set warm(v) { warming = v; },
    detail(v) { fx = v >= 0.6; },
    // things: { props: () => src/world/props.js's, parked: () => the parked cars' bodies }
    set things(v) { things = v; },
    get light() { return now.pic; },
    get mat() { return mat; },
    info: () => ({ stands: Math.min(stands, STANDS), backs: Math.min(backs, BACKS), walls: wall.map((w) => [+w.k.toFixed(2), +w.d.toFixed(1), +w.nx.toFixed(2), +w.nz.toFixed(2)]), cars: U.uCars.value, deep: now.deep }),
    // our car's lamps for this frame: group, the car, its lamps' place (head height, how far out, how far before the middle)
    update(dt, group, car, L, world) {
      own = group && car && L && world ? group : null;
      clock += dt;
      if (!own || !things) { for (const w of wall) w.k = 0; stands = backs = 0; return; }
      s = Math.sin(car.yaw); c = Math.cos(car.yaw); out = L.head[0];
      const nose = -L.at[0], p = group.position;
      lx = p.x + s * nose; lz = p.z - c * nose; ly = p.y + L.head[1];
      if ((lx - cx) * (lx - cx) + (lz - cz) * (lz - cz) > 900) { wait = 0; for (const w of wall) w.k = 0; }
      cx = lx; cz = lz;
      if (!fx || !(api.k > 0)) { stands = backs = 0; for (const w of wall) w.k = 0; return; }
      if ((wait -= dt) <= 0) { wait = 0.14; gather(world); }
      turn = (turn + 1) % 6;
      if (turn < WALLS) meet(turn, world);
      for (const w of wall) {
        w.k += ((w.on ? 1 : 0) - w.k) * Math.min(1, dt * (w.on ? 5 : 9));
        if (w.k < 0.01 && !w.on) w.k = 0;
        if (w.on) { const e = Math.min(1, dt * 8); w.hx += (w.tx - w.hx) * e; w.hz += (w.tz - w.hz) * e; w.d += (w.td - w.d) * e; }
      }
    },
    // (before the wet road's mirror, which reads it: src/look.js)
    draw(frame, camera, pass, w, h, temporal) {
      const m = temporal.movers, a = Math.max(2, w >> 1), b = Math.max(2, h >> 1), view = camera.matrixWorldInverse, proj = camera.projectionMatrix, e = camera.matrixWorld.elements;
      let n = 0, deep = 0;
      U.uOwn.value = -1;
      for (let i = 0; i < m.length && n < CARS; i += 5) {
        const o = m[i], f = m[i + 4], q = o.matrixWorld?.elements;
        if (!f || !q) continue;
        const seen = f[0];
        f[0] = seen + (f[13] - seen) * api.behind;
        deep = Math.max(deep, BASE.put(mat.uniforms, n, f, o.matrixWorld, o.matrixWorld, view, proj));
        f[0] = seen;
        U.uCarIn.value[n].copy(o.matrixWorld).invert().multiply(camera.matrixWorld);
        const y = f[6], z = -f[4];
        U.uLampW.value[n].set(q[4] * y + q[8] * z + q[12] - e[12], q[5] * y + q[9] * z + q[13] - e[13], q[6] * y + q[10] * z + q[14] - e[14], f[13]);
        if (o === own) { U.uOwn.value = n; U.uAhead.value.set(s, -c, out, 0); }
        n++;
      }
      U.uCars.value = n;
      if (!n && !warming) { now.pic = null; now.have = 0; now.deep = 0; return; }
      const mine = U.uOwn.value >= 0;
      // (signs far beyond the beam still answer it)
      if (mine && backs) { const p = proj.elements, far = Math.min(90, 12 + bd[Math.min(backs, BACKS) - 1]); deep = Math.max(deep, 0.5 - 0.5 * p[10] + 0.5 * p[14] / far); }
      U.uBeams.value = deep; now.deep = deep;
      U.uRain.value = api.rain * (1 - 0.8 * dried.at(lx + s * 10, lz - c * 10)); U.uK.value = api.k * api.more; U.uGain.value = api.gain;
      let k = mine ? Math.min(stands, STANDS) : 0, last = sd[STANDS];
      U.uStands.value = k;
      while (k-- > 0) { const o = k * 4, d = Math.max(0, (stand[o] - lx) * s - (stand[o + 1] - lz) * c); U.uStand.value[k].set(stand[o] - e[12], stand[o + 1] - e[14], stand[o + 2], stand[o + 3] - e[13]); U.uStandK.value[k] = 1 - smooth(0.7 * last, last, d); }
      k = mine ? Math.min(backs, BACKS) : 0; last = bd[BACKS];
      U.uBacks.value = k;
      while (k-- > 0) {
        const o = k * 5, x = back[o], y = back[o + 1], z = back[o + 2], dx = lx - x, dy = ly - y, dz = lz - z, ex = e[12] - x, ey = e[13] - y, ez = e[14] - z, d = Math.sqrt(dx * dx + dy * dy + dz * dz), r = Math.sqrt(ex * ex + ey * ey + ez * ez);
        // (straight back to the lamp, and less and less beside it: how far the eye stands from that way, seen from the sign)
        const cos = Math.min(1, (dx * ex + dy * ey + dz * ez) / (d * r + 1e-6)), off = Math.acos(cos), red = back[o + 4] > 0, g = Math.exp(-(off * off) / 0.035) * (1 - smooth(0.72 * last, last, d + (red ? 4 : 0))) * smooth(2, 7, d) / (1 + 0.0009 * d * d);
        U.uBack.value[k].set(x - e[12], y - e[13], z - e[14], back[o + 3]);
        if (red) U.uBackK.value[k].set(1, 0.05, 0.04, 9 * g); else U.uBackK.value[k].set(0.98, 1.0, 1.12, 1.5 * g);
      }
      let many = 0;
      if (mine) for (const q of wall) {
        if (q.k < 0.01) continue;
        U.uWall.value[many].set(q.x - e[12], q.z - e[14], q.nx, q.nz);
        // (its windows are counted from its own point, which moves only as the wall is measured nearer or further: nothing slides along it)
        U.uWallK.value[many].set(q.k, 0, q.y - e[13], q.d);
        U.uWallAt.value[many++].set(q.hx + q.nx * 0.2 - e[12], q.y + 0.75 - e[13], q.hz + q.nz * 0.2 - e[14], 1 / (1 + 0.012 * q.d * q.d));
      }
      U.uWalls.value = many;
      which = 1 - which; no = (no + 1) % 64;
      const pic = pics[which];
      if (pic.width !== a || pic.height !== b) { for (const q of pics) sizeTo(q, a, b); now.have = 0; }
      U.tNow.value = frame.texture; U.tDepth.value = frame.depthTexture; U.uInv.value.copy(camera.projectionMatrixInverse); U.uEye.value.setFromMatrix4(camera.matrixWorld); U.uCam.value.set(e[12], e[13], e[14]);
      U.uDot.value.set(no & 1, (no >> 1) & 1);
      pass(mat, pic);
      now.pic = pic.texture; now.was = pics[1 - which].texture; now.at.set(a, b, U.uDot.value.x, U.uDot.value.y); now.have++;
    },
  };
  return api;
}
