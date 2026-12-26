// The stars over Finland's two cities (Martin, 25 Dec 2026, of the ten: "3 (use the same moon location though)"): the lines the sky's program
// (src/sky/realsky.js) draws them with while a style has northern lights. What was there before were a few dots of one size and one
// colour. A night away from a city's lamps has a handful of bright ones with a colour each, several hundred plain ones, and a pale river of
// those too small to be told apart. No picture of their own: two grids of cells laid in rows round the sky (as many cells in a row as
// there is room for, so they crowd nowhere), a star in some of them, and one read of the cirrus's picture for the river's clouds.
//
// A star is drawn no smaller than a pixel, or it would blink as the camera turns; what it lacks in size it gives up in brightness.
export const STARS = /* glsl */ `
// (one grid: s rows a radian, how many of its cells hold a star, the smallest a star is drawn in cells, how far its glow goes)
vec3 starRow(vec2 at, float s, float full, float least, float glow) {
  float row = floor(at.y * s), n = floor(6.2832 * s * cos((row + 0.5) / s)), u = at.x * n, px = 1.15 * s * uStarPx;
  vec2 cell = vec2(floor(u), row), q = vec2(fract(u), fract(at.y * s)) - 0.5;
  float r = hash(cell + s);
  if (r > full) return vec3(0.0);
  float k = r / full, k2 = fract(k * 57.3), big = k2 * k2; big *= big;            // (many small ones, a few big)
  vec2 o = (vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5) * 0.5;
  float size = least * (1.0 + 0.9 * big), wide = max(size, px), l = length(q - o);
  float lit = smoothstep(wide, 0.25 * wide, l) * (size * size) / (wide * wide) + glow * big * exp(-l * 9.0) * smoothstep(0.5, 0.3, l);
  vec3 hue = mix(mix(vec3(0.72, 0.84, 1.0), vec3(1.0, 0.97, 0.92), smoothstep(0.15, 0.5, k)), vec3(1.0, 0.76, 0.54), smoothstep(0.80, 0.97, k));
  return hue * lit * (0.55 + 2.2 * big) * (0.80 + 0.20 * sin(uTime * (1.1 + 2.0 * k) + k * 400.0));
}
vec3 northStars(vec3 d) {
  vec2 at = vec2(atan(d.z, d.x) * 0.15915494 + 0.5, asin(d.y));
  // (the river: across the sky from the north-east over the head to the south-west, a dark rift along its middle)
  float off = dot(d, vec3(0.574, 0.387, 0.722)), along = dot(d, vec3(-0.783, 0.0, 0.622));
  float river = exp(-off * off * 22.0), dust = textureLod(tM, vec2(along * 0.45 + 0.21, off * 0.8 + 0.4), 2.6).r, rift = smoothstep(0.10, 0.02, abs(off + 0.05 * sin(along * 5.0) - 0.02)) * smoothstep(0.15, 0.55, dust);
  vec3 pale = mix(vec3(0.075, 0.095, 0.150), vec3(0.135, 0.115, 0.140), river * river) * river * (0.45 + 1.3 * dust) * (1.0 - 0.62 * rift);
  return pale + starRow(at, 58.0, 0.42 + 0.35 * river, 0.055, 0.0) + 1.25 * starRow(at, 13.0, 0.40, 0.022, 0.10);
}
`;
