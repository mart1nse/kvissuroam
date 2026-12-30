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
// the sky's own part: the gas, thousands of stars crowding where it glows, now and then a falling one
export const STAR_SKY_GLSL = /* glsl */ `
vec3 starClouds(vec3 d, float h) {
  vec2 q = starAt(d), s = starGlow(q, uEnv > 0.5 ? 2.0 : 0.0);
  float g = s.x, up = smoothstep(0.03, 0.22, h);
  vec3 c = starHue(g) * g * (0.13 + 0.42 * g) * (0.30 + 1.25 * s.y) + vec3(0.20, 0.07, 0.24) * g * (1.0 - g) * (1.2 - s.y);
  if (uEnv > 0.5) return c * up;
  // (two readings of the one tile, turned and of another size: nobody finds the same star twice)
  float a = texture2D(tT, q * 2.10 + 0.13).r, b = texture2D(tT, mat2(0.8, 0.6, -0.6, 0.8) * q * 3.30 + 0.57).r;
  a *= a; b *= b;
  float tint = texture2D(tT, q * 0.9 + 0.3).g, flick = 0.86 + 0.14 * sin(uTime * 2.3 + 90.0 * q.x + 70.0 * q.y + 25.0 * tint);
  vec3 hue = mix(vec3(0.70, 0.84, 1.0), vec3(1.0, 0.88, 0.72), smoothstep(0.62, 0.92, tint));
  c += hue * (a * (0.40 + 1.5 * g * (0.2 + 1.3 * s.y)) + b * (0.16 + 2.1 * g * (0.2 + 1.3 * s.y))) * flick;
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
