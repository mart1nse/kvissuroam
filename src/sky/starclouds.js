// The clouds of stars of Riga's STAR SILK (Martin, 30 Dec 2026: "enhance the stars a bit ... some brighter around them when they gather more to one
// place and perhaps even more stars. let the silky clouds also come more into light if stars a lot right behind it ... star formations brightening and
// dimming"): Blender's two pictures (tools/sky/stars.py), read by the sky and by the galaxy's clouds alike, so a veil is lit by the very stars that
// stand behind it. Riga's pages alone have the lines, and only a style whose stars (fxA) go past 2 reads anything.
import * as THREE from 'three';
import { RIGA } from '../city.js';

export const STAR_CLOUDS = RIGA;
const CLEAR = (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })();
// (one set for both programs; uStars: how far they have come in, 0 until the pictures are there)
export const STAR_PICS = { tD: { value: CLEAR }, tT: { value: CLEAR }, uStars: { value: 0 } };

// (the dome laid flat so that a circle stays one: no star is drawn out, wherever it stands. RIM: tools/sky/stars.py's)
export const STAR_GLSL = /* glsl */ `
uniform sampler2D tD, tT;
uniform float uStars;
float starsOn() { return clamp(T_fxA.x - 2.0, 0.0, 1.0) * uStars; }
vec2 starAt(vec3 d) { return d.xz / (1.0 + max(d.y, -0.2)); }
// how brightly the stars' gas glows there, and how that place breathes just now: a wave of some 15 s and a slower one go through the formations
vec2 starGlow(vec2 q, float blur) {
  vec2 g = textureLod(tD, q * 0.45 + 0.5, blur).rg;
  float breath = 0.5 + 0.34 * sin(0.42 * uTime + 23.0 * g.y) + 0.16 * sin(0.19 * uTime - 41.0 * g.y + 1.3);
  return vec2(g.r * g.r, breath);
}
vec3 starHue(float g) { return mix(vec3(0.20, 0.36, 0.86), vec3(0.74, 0.86, 1.0), g); }
`;
// (a gathering drawn finer than its picture is: Blender's glowing threads, read at the screen's own size and drifting very slowly through one another)
const FINE = `float starThreads(vec2 q) {
  float t = 0.0012 * uTime; vec2 a = texture2D(tT, q * 0.85 + vec2(t, 0.6 * t)).rg, b = texture2D(tT, mat2(0.8, 0.6, -0.6, 0.8) * q * 2.3 + vec2(0.57 - t, 0.21)).rg;
  return (0.45 * a.x * a.x + 0.35 * b.x * b.x + 0.20 * a.y) * 1.55;
}
`;
// the sky's own part: the gas, thousands of stars crowding where it glows, now and then a falling one.
// The stars were read out of a tile, each some dots wide and soft: "make all it (so basically hole sky) sharper, with better reso" (Martin, 30 Dec 2026).
// Now each is worked out in the pixel, as fine as the screen is: cells laid over the dome, a star anywhere in some of them, never drawn smaller
// than a dot (what it lacks in size it gives up in brightness, or it blinks as the camera turns), and a grid whose cells are but two dots wide fades out.
export const STAR_SKY_GLSL = /* glsl */ `
${FINE}
float starHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// (one scatter: how many cells to the dome's half, how many of them hold a star, a dot's size on the dome and from the dome to the
// screen's dots, so that a star is round at the picture's sides too, how far its light goes out round it, and which way the cells lie: each
// scatter askew to the others and to the screen. A star stands anywhere in its cell, right up to the edge, so the four cells nearest a point are
// asked: kept near the middles, as they were for a morning, the thick ones stood in rows like a woven mesh. Martin, 30 Dec 2026: "need a bit of randomness".
// And only those of the four its light can reach from: most dots ask one. A big star is a small disc with an edge of half a dot and a faint glow close
// round it: each was a wide soft blot, its middle burnt out. Martin, 1 Jan 2027: "the larger stars especialy are a bit soft ... should not be heavier")
vec3 starGrid(vec2 q, float n, float full, float px, mat2 dots, float halo, vec2 way) {
  float w = px * n; if (w > 0.5) return vec3(0.0);
  mat2 turn = mat2(way.x, way.y, -way.y, way.x);
  vec2 p = turn * q * n, reach = vec2(min(0.5, w * (halo > 0.0 ? 5.5 : 2.3))), first = floor(p - reach), last = floor(p + reach); vec3 all = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 cell = first + vec2(i & 1, i >> 1); if (cell.x > last.x || cell.y > last.y) continue;
    float r = starHash(cell + n);
    if (r > full) continue;
    vec2 to = p - cell - vec2(starHash(cell.yx + 11.0 + n), starHash(cell + 5.0 + n)); float far = dot(to, to);
    if (far > reach.x * reach.x) continue;
    float k = r / full, own = fract(k * 57.31), big = own * own; big *= big;
    float d = length(dots * (to * turn)) / n, core = 0.74 + (0.16 + 0.34 * halo) * big * clamp(6e-4 / px, 0.35, 1.0), e = d * d / (core * core);      // (in dots of the screen)
    float lit = exp(-mix(e, e * e, min(1.0, 2.5 * big))) * (0.16 + 0.40 * own * own + 1.7 * big) + halo * big * 0.34 / (1.0 + 0.9 * d * d) * smoothstep(1.0, 0.3, far / (reach.x * reach.x));
    vec3 hue = mix(mix(vec3(0.66, 0.82, 1.0), vec3(1.0), smoothstep(0.35, 0.7, k)), vec3(1.0, 0.80, 0.60), smoothstep(0.80, 0.97, k));
    all += hue * lit * (0.80 + 0.20 * sin(uTime * (1.3 + 2.4 * own) + r * 900.0));
  }
  return all * smoothstep(0.5, 0.24, w);
}
vec3 starClouds(vec3 d, float h) {
  vec2 q = starAt(d), s = starGlow(q, uEnv > 0.5 ? 2.0 : 0.0);
  float g = s.x, up = smoothstep(0.03, 0.22, h);
  if (uEnv < 0.5 && g > 0.004) { float t = starThreads(q); g *= mix(1.0, 0.30 + 1.45 * t, 0.85 * uStars); g = 1.05 * (1.0 - exp(-1.25 * g)); }
  vec3 c = starHue(g) * g * (0.17 + 0.46 * g) * (0.30 + 1.25 * s.y) + vec3(0.20, 0.07, 0.24) * g * max(1.0 - g, 0.0) * (1.2 - s.y);
  if (uEnv > 0.5) return c * up;
  vec2 jx = dFdx(q), jy = dFdy(q); float px = max(length(jx), length(jy)), area = jx.x * jy.y - jx.y * jy.x, breath = 0.35 + 1.1 * s.y;
  mat2 dots = mat2(jy.y, -jx.y, -jy.x, jx.x) / (abs(area) > 1e-12 ? area : 1e-12);
  // (dust of stars where they gather, plain ones everywhere, a few bright ones)
  if (g > 0.03) c += starGrid(q, 330.0, min(0.80, 1.5 * g), px, dots, 0.0, vec2(0.8192, 0.5736)) * (0.35 + 0.9 * g) * breath;
  c += starGrid(q, 150.0, 0.10 + min(0.62, 0.95 * g), px, dots, 0.0, vec2(0.3746, 0.9272)) * (0.62 + 0.9 * g * breath);
  c += starGrid(q, 61.0, 0.15 + 0.55 * g, px, dots, 0.8, vec2(0.9613, 0.2756)) * (1.0 + 1.2 * g * breath);
  c += starGrid(q, 17.0, 0.24 + 0.60 * g, px, dots, 1.3, vec2(0.6428, 0.7660)) * (1.5 + 1.1 * g * breath);
  // (a falling star every ten seconds or so, somewhere: half a second's streak)
  float n = floor(uTime / 9.0), t = (fract(uTime / 9.0) * 9.0 - 4.0 * hash(vec2(n, 3.0))) * 1.6;
  if (t > 0.0 && t < 1.0) {
    float r = 6.2832 * hash(vec2(n, 7.0)), w = r + 1.2 + 1.5 * hash(vec2(n, 9.0));
    vec2 way = vec2(cos(w), sin(w)), p = q - vec2(cos(r), sin(r)) * (0.45 + 0.2 * hash(vec2(n, 5.0))) - way * 0.30 * t;
    float back = -dot(p, way), off = abs(dot(p, vec2(-way.y, way.x))), fine = max(length(dFdx(q)), 6e-4);
    if (back > 0.0 && back < 0.13) c += vec3(0.85, 0.93, 1.0) * smoothstep(1.4 * fine, 0.3 * fine, off) * pow(1.0 - back / 0.13, 2.0) * sin(3.1416 * t);
  }
  return c * up;
}
`;
