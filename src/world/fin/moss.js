// Moss in the joints of the pavements of Hämeenlinna and Helsinki (Martin, 25 Dec 2026, of the ideas for the northern lights look: moss and
// grass in the cracks). `?moss=0` without. In stretches of some metres the joints between slabs and setts are filled with it, and in the
// middle of a stretch it creeps over the stones' edges. A few lines in the pavements' own programs (src/world/tln/pave.js, hml/walks.js): the
// joint is where the paving's own picture is dark, and a joint finer than a pixel goes to its mean share of the stone.
// What stands up out of the joints (cushions, blades of grass) is src/world/fin/fallen.js.
// GREEN is a warm olive: before northern lights there is little red, and a fresh green stands emerald there.
import { EE_MORE, HEL, HML, FIN_LOOK, NEW_LOOK } from '../../city.js';

export const MOSSY = (HML || HEL || EE_MORE) && FIN_LOOK && NEW_LOOK && (typeof location === 'undefined' || !/[?&]moss=0/.test(location.search));

// mossy(c, t, w): the paving's colour c, its picture's own light t (some 0.5 on a stone, under 0.2 in a joint), at w on the map
export const MOSS_GLSL = /* glsl */ `
varying vec2 vMoss;
float mossN(vec2 p) {
  vec2 i = mod(floor(p), 289.0), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7)), dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7)), dot(i + 1.0, vec2(127.1, 311.7)))) * 43758.5453);
  return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
vec3 mossy(vec3 c, float t, vec2 w) {
  float px = length(fwidth(w)), n = 0.62 * mossN(w * 0.19) + 0.38 * mossN(w * 0.83 + 7.3), here = smoothstep(0.46, 0.7, n);
  if (here <= 0.0) return c;
  float fine = mossN(w * 23.0), edge = t - 0.1 * here - 0.09 * (fine - 0.5), on = mix(1.0 - smoothstep(0.16, 0.34, edge), 0.24, smoothstep(0.02, 0.09, px));
  vec3 green = mix(vec3(0.1, 0.105, 0.03), vec3(0.2, 0.2, 0.055), fine) * (0.7 + 0.6 * n);
  return mix(c, green, on * here * 0.92);
}
`;
