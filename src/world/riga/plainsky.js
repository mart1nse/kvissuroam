// Riga's sky on a page without the new look (Martin, 27 Dec 2026: "riga an dbikernieki. something can be added to the plain look there for old
// phones like iphone 13? rainbow for instance or something"). A phone whose browser has thrown the game out three times in a day opens without the
// newest parts, four times as the plain page (src/lighter.js), and there Riga had the other cities' pink and violet sky with nothing in it.
//
// Now it has AFTER RAIN's own colours (src/sky/styles.js, the sky its whole pages open with), heaps of cloud going off with their sunny side
// lit, the rainbow across from the sun (src/sky/rainbow.js), and the light and the haze of that sky. For the page's memory it is nothing:
// the sky is the one sphere it was with other lines in its program, no picture, and the rainbow 194 points. `?plainsky=0` as it was.
import { createSky, SKY_GRADIENT, SKY_STARS } from '../sky.js';
import { STYLES } from '../../sky/styles.js';

const S = STYLES.find((s) => s.name === 'AFTER RAIN');
const v = (c, k = 1) => `vec3(${c.map((x) => (x * k).toFixed(3)).join(', ')})`;
const mean = (a, b) => a.map((x, i) => (x + b[i]) / 2);

const AIR = /* glsl */ `  float toSun = max(dot(normalize(d.xz + 1e-5), normalize(uSun.xz)), 0.0), up = max(h, 0.0);
  float side = 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(uSun.xz)), sunny = side * side;
  vec3 col = mix(mix(${v(S.horA)}, ${v(S.horS)}, sunny), mix(${v(S.lowA)}, ${v(S.lowS)}, sunny), smoothstep(0.0, 0.13, up));
  col = mix(col, mix(${v(S.midA)}, ${v(S.midS)}, sunny), smoothstep(0.05, 0.42, up));
  col = mix(col, ${v(S.zen)}, smoothstep(0.32, 1.0, up));
  col += ${v(S.glow, 0.42)} * pow(max(dot(d, uSun), 0.0), 9.0);
`;
// (two rows of heaps: flat below, round above, the far ones small and low. A heap's light is how much less of it lies a little further towards the
// sun; what a pixel of them costs is six steps of noise, half of it only inside a cloud, and nothing above them)
const HEAPS = /* glsl */ `  if (uCloud > 0.0 && h > 0.015 && h < 0.62) {
    float round = atan(d.z, d.x) * 0.15915494 + uTime * 0.00012;
    float turn = d.x * uSun.z - d.z * uSun.x;              // (which side of a heap the sun is on)
    vec2 p = vec2(round * 26.0, h * 6.4 + 3.0);
    float big = cloudNoise(p, 26.0), body = big * 0.62 + cloudNoise(p * vec2(3.0, 3.3) + 5.3, 78.0) * 0.26 + cloudNoise(p * vec2(8.0, 8.6) + 9.1, 208.0) * 0.12;
    float cover = smoothstep(0.50, 0.60, body) * smoothstep(0.015, 0.06, h) * (1.0 - smoothstep(0.36, 0.62, h)) * uCloud;
    if (cover > 0.0) {
      vec2 q = p + vec2(turn > 0.0 ? 0.16 : -0.16, 0.20);
      float less = body - cloudNoise(q, 26.0) * 0.62 - cloudNoise(q * vec2(3.0, 3.3) + 5.3, 78.0) * 0.26 - 0.06;
      float lit = smoothstep(-0.10, 0.20, less);
      vec3 shade = mix(${v(mean(S.midA, S.lowA), 0.92)}, ${v(S.lowS, 0.74)}, sunny), light = mix(vec3(0.93, 0.80, 0.86), vec3(1.0, 0.80, 0.68), sunny);
      vec3 c = mix(shade, light, lit) + (1.0 - smoothstep(0.50, 0.68, body)) * 0.05;
      col = mix(col, mix(c, col, 0.55 * (1.0 - smoothstep(0.02, 0.22, h))), cover * 0.92);
    }
  }
`;

// sky.js's own sky (its sun with the slits, its rays and low clouds on a page that has them) before another air
export function createRainSky(opts = {}) {
  const sky = createSky({ ...opts, clouds: true, cloud: 1 }), m = sky.material, was = m.fragmentShader;
  const band = was.slice(was.indexOf('  // A band of long thin evening clouds'), was.indexOf('  #endif\n  // retro sun'));
  m.name = 'rain sky';
  m.fragmentShader = was.replace(SKY_GRADIENT, AIR).replace(band, HEAPS).replace(SKY_STARS, '').replace('vec3(0.30, 0.13, 0.36), smoothstep(0.0, -0.08, h)', `${v(S.under)}, smoothstep(0.0, -0.08, h)`);
  if (!was.includes(SKY_GRADIENT) || !band.includes('uCloud')) console.warn('Riga\'s plain sky: a line of sky.js was not found');
  return sky;
}
// The haze and the lights under it, as src/main.js's skyTonePut takes a style's. (a little lighter than after the rain on the whole page, where lamps, lit rooms and
// wet stones bring the light back)
export const RAIN_TONE = { haze: mean(S.hazeA, S.hazeS), warm: S.warm, rose: S.rose, sun: S.sun, sunK: 0.95, hemi: S.hemi, ground: S.ground, hemiK: 1.08, air: S.air };
