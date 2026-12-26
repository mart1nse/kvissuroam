// The northern lights over Finland's two cities (NORTH in src/city.js; Martin, 26 Dec 2026, of the first of ten elements: "Start builing,
// use blender"): one set of lines for what hangs in the sky (src/sky/realsky.js), and the same figures on the page for the light the
// curtains throw on the town (glow.js), so a roof pales in the very second the curtain over it does.
//
// Three curtains hung round the sky, each one's foot wandering up and down it. A real one is sharp at its foot, where the air stops the
// falling light, bright green there with a thin rose hem under the strongest parts, and goes up through teal and blue into violet in fine
// upright rays. It breathes: each curtain comes and goes in half a minute, and a brighter stretch runs along it. The folds and the rays are
// two reads of the cirrus's own picture for each curtain, as before; everything else is a few sines.
const TAU = 6.2832;
const BREATH = [[TAU / 41, 0], [TAU / 29, 2.1], [TAU / 53, 4]];      // (each curtain: a breath in 41, 29 and 53 s, and where in it it begins)

export const CURTAINS = /* glsl */ `
const vec2 BREATH[3] = vec2[3](${BREATH.map(([w, p]) => `vec2(${w.toFixed(5)}, ${p.toFixed(2)})`).join(', ')});
vec4 northVeil = vec4(0.0);       // (what of the curtains is seen before the moon: their colour, and how much)
vec3 northernLights(vec3 d) {
  float a = atan(d.z, d.x) * 0.15915494, h = d.y;
  vec3 sum = vec3(0.0);
  for (int i = 0; i < 3; i++) {
    float n = float(i), go = uTime * (0.0011 + 0.0006 * n);
    float w = sin(6.2832 * (2.0 * a + 0.27 * n + go)) * 0.5 + sin(6.2832 * (5.0 * a + 0.61 * n - 1.7 * go)) * 0.3 + sin(6.2832 * (11.0 * a + 0.13 * n + 2.3 * go)) * 0.12;
    float foot = 0.13 + 0.14 * n + 0.09 * w, tall = 0.27 + 0.10 * n, up = (h - foot) / tall;
    if (up < -0.2 || up > 2.4) continue;
    // (how the curtain is folded: seen along a fold there is more of it before one. The rays lean a little as they go up)
    float fold = textureLod(tM, vec2(3.0 * a + 0.10 * w + go, 0.17 + 0.31 * n), 4.0).r, ray = textureLod(tM, vec2(7.0 * a + 0.22 * w - go, 0.43 + 0.23 * n + 0.012 * up), 0.8).r;
    float some = smoothstep(-0.55, 0.55, sin(6.2832 * (a + 0.37 * n + 0.4 * go)) + 0.35);
    // (the hem: up and down a little from ray to ray, sharp under it)
    float hem = up + 0.16 * (ray - 0.35), run = sin(6.2832 * (3.0 * a + 0.31 * n) - uTime * (0.13 + 0.05 * n));
    float k = 0.78 + 0.22 * sin(uTime * BREATH[i].x + BREATH[i].y) + 0.34 * run * run * run;
    float band = smoothstep(-0.05, 0.055, hem) * (0.62 * exp(-1.35 * max(hem, 0.0)) + 0.60 * exp(-9.0 * abs(hem - 0.05)));
    vec3 hue = mix(vec3(0.13, 0.95, 0.53), mix(vec3(0.20, 0.56, 0.94), vec3(0.78, 0.26, 0.92), smoothstep(0.42, 1.15, hem)), smoothstep(0.10, 0.72, hem));
    hue = mix(vec3(0.95, 0.34, 0.62), hue, smoothstep(-0.03, 0.035, hem + 0.05 * (1.0 - k)));
    float lit = some * k * (0.26 + 0.75 * fold + 1.75 * ray * ray) * (1.0 - 0.20 * n);
    sum += hue * band * lit;
    // (before the moon its light goes out from the top down to nothing at the foot, over a third of the curtain and more: the foot's own
    // edge, soft enough on the dark sky, was a hard line on so bright a disc)
    float veil = band * lit * smoothstep(-0.05, 0.45, hem);
    northVeil += vec4(hue, 1.0) * veil;
  }
  return sum;
}
`;

// The same on the page, without the folds and the rays (their mean): how bright it is and how high up for a way round the sky (a: turns, 0 at
// +x going to +z, as atan(d.z, d.x)), at a height (h: the way's y). Into out: red, green, blue.
const mix = (x, y, t) => x + (y - x) * t, step = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
export function curtainsAt(a, h, t, out) {
  out[0] = out[1] = out[2] = 0;
  for (let n = 0; n < 3; n++) {
    const go = t * (0.0011 + 0.0006 * n);
    const w = Math.sin(TAU * (2 * a + 0.27 * n + go)) * 0.5 + Math.sin(TAU * (5 * a + 0.61 * n - 1.7 * go)) * 0.3 + Math.sin(TAU * (11 * a + 0.13 * n + 2.3 * go)) * 0.12;
    const up = (h - (0.13 + 0.14 * n + 0.09 * w)) / (0.27 + 0.10 * n);
    if (up < -0.1 || up > 2.4) continue;
    const some = step(-0.55, 0.55, Math.sin(TAU * (a + 0.37 * n + 0.4 * go)) + 0.35);
    const run = Math.sin(TAU * (3 * a + 0.31 * n) - t * (0.13 + 0.05 * n)), k = 0.78 + 0.22 * Math.sin(t * BREATH[n][0] + BREATH[n][1]) + 0.34 * run * run * run;
    const band = step(-0.05, 0.055, up) * (0.62 * Math.exp(-1.35 * Math.max(up, 0)) + 0.6 * Math.exp(-9 * Math.abs(up - 0.05)));
    const v = step(0.42, 1.15, up), m = step(0.10, 0.72, up), l = band * some * k * 0.72 * (1 - 0.2 * n);
    out[0] += mix(0.13, mix(0.20, 0.78, v), m) * l; out[1] += mix(0.95, mix(0.56, 0.26, v), m) * l; out[2] += mix(0.53, mix(0.94, 0.92, v), m) * l;
  }
  return out;
}
