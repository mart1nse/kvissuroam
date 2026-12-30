// A world's own sky on its light pages (Martin, 30 Dec 2026, of a plain page in Helsinki that stood under Estonia's pink evening: "is it possible that on all devices you
// have the basic elements of the world shown on all graphics levels, also on the lower ones ... in finland have the rough same color of the ambieance, have the moon
// and the northern lights? and to make it just as ligth as currently, if possible even lighter ... no world should revert pack to the simple look").
//
// Every page without the new look's sky (src/sky/: weak computers, GRAPHICS LOW, a card that was lost once, a phone that stepped down: src/city.js PLAIN_WHY, LEAN,
// src/lighter.js) had src/world/sky.js's, whatever the city. That one is Estonia's own; a city whose pages open with another style (SKY_FIRST in its src/cities/<city>.js)
// gets that style here: its colours, its moon or its sun, its northern lights, its stars, and the haze and the lights that go with them (`tone`). No picture and nothing
// more to hold: the same one sphere with other lines in its program, worked out from the style's own figures, so a style that is changed is changed here too, and a new
// city needs one export line (`plainSky`). `?plainsky=0` Estonia's sky there, as it was.
//
// (Riga had this first, by its AFTER RAIN: Martin, 27 Dec 2026, "something can be added to the plain look there for old phones like iphone 13?")
import * as THREE from 'three';
import { createSky, SKY_GRADIENT, SKY_STARS, SKY_SUN } from '../world/sky.js';
import { STYLES } from './styles.js';

const v = (c, k = 1) => `vec3(${c.map((x) => (x * k).toFixed(3)).join(', ')})`, f = (x) => x.toFixed(4);
const mean = (a, b) => a.map((x, i) => (x + b[i]) / 2);

// What changes slowly over the sky is worked out at the sphere's corners, not in each pixel: its colours, and where each curtain's foot hangs and how bright it stands
const SPHERE = [120, 32];
const WAVE = 'vec3 wave(vec3 x) { x = fract(x) - 0.5; return x * (16.0 * abs(x) - 8.0); }      // (sin of so many turns, near enough)\n';
const cornerAir = (S) => /* glsl */ `  vec3 d = normalize(position);
  float h = d.y, up = max(h, 0.0), side = 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(uSun.xz)), sunny = side * side;
  vec3 col = mix(mix(${v(S.horA)}, ${v(S.horS)}, sunny), mix(${v(S.lowA)}, ${v(S.lowS)}, sunny), smoothstep(0.0, 0.13, up));
  col = mix(col, mix(${v(S.midA)}, ${v(S.midS)}, sunny), smoothstep(0.05, 0.42, up));
  vAir = mix(col, ${v(S.zen)}, smoothstep(0.32, 1.0, up));
`;
const CORNER_CURTAINS = /* glsl */ `  float a = atan(d.z, d.x) * 0.15915494;
  vec3 n = vec3(0.0, 1.0, 2.0), go = uTime * (0.0011 + 0.0006 * n);
  vec3 run = wave(3.0 * a + 0.31 * n - uTime * (0.0207 + 0.008 * n));
  vFoot = 0.13 + 0.14 * n + 0.09 * (wave(2.0 * a + 0.27 * n + go) * 0.5 + wave(5.0 * a + 0.61 * n - 1.7 * go) * 0.3 + wave(11.0 * a + 0.13 * n + 2.3 * go) * 0.12);
  vMuch = smoothstep(-0.55, 0.55, wave(a + 0.37 * n + 0.4 * go) + 0.35) * (0.78 + 0.22 * wave(uTime * (0.0239 + 0.0048 * n) + 0.334 * n) + 0.34 * run * run * run) * (1.0 - 0.20 * n);
`;
const air = (S) => /* glsl */ `  float way = dot(normalize(d.xz + 1e-5), normalize(uSun.xz)), toSun = max(way, 0.0), sunny = (0.5 + 0.5 * way) * (0.5 + 0.5 * way), mu = max(dot(d, uSun), 0.0), around = atan(d.z, d.x) * 0.15915494;
  vec3 col = vAir, north = vec3(0.0);
  float m2 = mu * mu, m8 = m2 * m2 * m2 * m2;
  col += ${v(S.glow)} * (m8 * (0.16 + 0.26 * m8 * m8 * m8));
`;
// (smooth noise along a line that comes round again after `per` cells, without a sine: a phone's knows few values)
const LINE = /* glsl */ `float line1(float p) { p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }
float along(float x, float per) { float i = floor(x), t = x - i; t = t * t * (3.0 - 2.0 * t); return mix(line1(mod(i, per)), line1(mod(i + 1.0, per)), t); }
`;
const CURTAIN = /* glsl */ `vec3 curtain(float h, float n, float foot, float much, float around, float ray) {
  float up = (h - foot) / (0.27 + 0.10 * n);
  if (up < -0.12 || up > 1.7 || much <= 0.0) return vec3(0.0);
  float fold = along(around * 61.0 + 9.0 * n + uTime * (0.044 + 0.024 * n) + 60.0 * foot, 61.0);
  float hem = up + 0.13 * (ray - 0.5), high = max(hem, 0.0), low = max(0.0, 1.0 - 3.6 * abs(hem - 0.05)), thin = max(0.0, 1.0 - 0.56 * high);
  float band = smoothstep(-0.05, 0.055, hem) * (0.62 * thin * thin + 0.60 * low * low * low);
  vec3 hue = mix(vec3(0.13, 0.95, 0.53), mix(vec3(0.20, 0.56, 0.94), vec3(0.78, 0.26, 0.92), smoothstep(0.42, 1.15, hem)), smoothstep(0.10, 0.72, hem));
  hue = mix(vec3(0.95, 0.34, 0.62), hue, smoothstep(-0.03, 0.035, hem));
  return hue * (band * much * (0.22 + 0.72 * fold * fold + 0.70 * ray * ray));
}
`;
// The three curtains of src/north/curtains.js: the same feet, breath and colours at the same places, their folds and rays from that noise where the
// whole sky reads its cirrus's picture.
const CURTAINS = /* glsl */ `  if (h > 0.01 && h < 0.99) {
    // (the rays stand along the same lines in all three, as they do in life, so they are worked out once)
    float bend = around + 0.02 * vFoot.x, ray = 0.7 * along(bend * 433.0 + h * 3.0 - uTime * 0.1, 433.0) + 0.15;
    vec3 sum = curtain(h, 0.0, vFoot.x, vMuch.x, around, ray) + curtain(h, 1.0, vFoot.y, vMuch.y, around, ray) + curtain(h, 2.0, vFoot.z, vMuch.z, around, ray);
    north = 0.80 * (1.0 - exp(-1.05 * AMOUNT * sum));
    col = col * (1.0 - 0.35 * min(sum.g, 1.0)) + north;
  }
`;
// (a few hundred stars of their own size and colour, dimmer near the horizon, before a curtain and round the moon or the sun)
const stars = (many) => /* glsl */ `  if (uEnv < 0.5 && h > 0.06 && north.g < 0.25) {
    float high = h * (60.0 + 12.0 * h * h), row = floor(high), cells = floor(377.0 * sqrt(1.0 - h * h));
    vec2 uv = vec2((around + 0.5) * cells, high), q = fract(uv) - 0.5;
    float r = line1(floor(uv.x) + 389.0 * row);
    if (r > ${f(1 - many)}) {
      float k = line1(r * 913.0 + 3.0);
      q -= 0.5 * (vec2(k, line1(r * 577.0 + 1.0)) - 0.5);
      col += mix(vec3(0.74, 0.85, 1.0), vec3(1.0, 0.88, 0.74), k * k) * smoothstep(0.05 + 0.05 * k * k * k, 0.0, length(q)) * (0.35 + 0.75 * k * k) * (0.8 + 0.2 * sin(uTime * 1.7 + k * 400.0))
        * smoothstep(0.06, 0.36, h) * (1.0 - 0.8 * smoothstep(0.10, 0.60, col.g)) * (1.0 - smoothstep(0.90, 0.99, mu));
    }
  }
`;
// (Riga's sky of stars: their light gathered in long bright threads, two steps of the evening band's own noise)
const SILK = /* glsl */ `  if (h > 0.05) {
    vec2 p = vec2(around * 14.0, h * 5.0 + 1.6 * sin(6.2832 * around) + 7.0);
    float wide = cloudNoise(p, 14.0), fine = cloudNoise(p * vec2(4.0, 5.0) + 3.7 * wide, 56.0), thread = 1.0 - abs(2.0 * fine - 1.0);
    float much = smoothstep(0.38, 0.85, wide) * (0.30 + 0.70 * thread * thread) * smoothstep(0.05, 0.30, h) * (1.0 - 0.8 * smoothstep(0.86, 0.985, mu));
    col += mix(vec3(0.10, 0.20, 0.38), vec3(0.34, 0.24, 0.40), fine) * much;
  }
`;
// (two rows of heaps: flat below, round above, the far ones small and low. A heap's light is how much less of it lies a little further towards the
// sun; what a pixel of them costs is six steps of noise, half of it only inside a cloud, and nothing above them)
const heaps = (S) => /* glsl */ `  if (uCloud > 0.0 && h > 0.015 && h < 0.62) {
    float turn = d.x * uSun.z - d.z * uSun.x;              // (which side of a heap the sun is on)
    vec2 p = vec2((around + uTime * 0.00012) * 26.0, h * 6.4 + 3.0);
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
// The moon's seas as the eye knows them: where each lies on the disc, how wide it is and how dark, its north leaning 28 degrees to the right as it stands there
// (tools/sky/moon.py, whose picture the whole sky reads), and the bright rays round Tycho
const SEAS = [[-0.60, 0.18, 0.34, 0.8], [-0.25, 0.52, 0.29, 1], [0.28, 0.45, 0.19, 1], [0.50, 0.13, 0.22, 1], [0.80, 0.28, 0.10, 1], [0.73, -0.10, 0.15, 0.9], [0.53, -0.25, 0.10, 0.8], [-0.24, -0.33, 0.21, 0.8], [-0.60, -0.40, 0.11, 0.9], [-0.33, -0.02, 0.16, 0.7]];
const LEAN = 28.4 * Math.PI / 180, turned = (x, y) => [x * Math.cos(LEAN) + y * Math.sin(LEAN), y * Math.cos(LEAN) - x * Math.sin(LEAN)];
const FACE = /* glsl */ `      vec2 sw = normalize(uSun.xz), q = vec2(dot(d.xz, vec2(-sw.y, sw.x)), d.y * sqrt(1.0 - uSun.y * uSun.y) - dot(d.xz, sw) * uSun.y) / R;
      vec2 b = q + 0.035 * sin(q.yx * 9.0 + 1.0) + 0.02 * sin(q.yx * 21.0);
      float sea = 1.0;
${SEAS.map(([x, y, r, k]) => { const [a, b] = turned(x, y); return `      sea *= 1.0 - ${f(k * 0.85)} * smoothstep(${f(r * 1.45)}, ${f(r * 0.35)}, length(b - vec2(${f(a)}, ${f(b)})));`; }).join('\n')}
      sunCol *= 1.03 - 0.36 * (1.0 - sea) + 0.10 * smoothstep(0.16, 0.0, length(b - vec2(${turned(-0.14, -0.68).map(f).join(', ')})));
`;
const disc = (S) => {
  const moon = S.fxC?.[0] > 0, slits = S.fxA?.[1] || 0, white = slits > 1;
  return /* glsl */ `  float R = ${f(0.088 * Math.max(1, slits))}, ang = acos(clamp(dot(d, uSun), -1.0, 1.0));
  if (ang < R * 3.2) {
    float y = (d.y - uSun.y) / R, r = ang / R, disc = 1.0 - smoothstep(0.97, 1.01, r);
    vec3 sunCol = mix(${v(S.discL)}, ${v(S.discH)}, smoothstep(-0.95, 0.55, y));
${white ? '    sunCol = mix(vec3(0.84, 0.56, 0.72), vec3(0.87, 0.85, 0.86), smoothstep(-0.95, 0.35, y)) * (1.0 - 0.08 * smoothstep(0.55, 1.0, r));\n' : ''}${slits > 0 ? `    if (uEnv < 0.5 && y < 0.15) { float t = (0.15 - y) / 1.15; disc *= step(0.18 + 0.38 * t, fract(t * 6.0 - 0.15)); }\n` : ''}${moon ? `    if (uEnv < 0.5 && r < 1.02) {\n${FACE}    }\n` : ''}    sunCol *= 1.22;
    // (what hangs before it takes a little of its light and gives its own: the northern lights are 100 km up)
    col = mix(col, sunCol * (1.0 - 0.35 * min(1.0, 1.6 * north.g)) + 0.45 * north, disc);
    col += ${v(S.halo, 0.34)} * exp(-1.6 * max(r - 0.9, 0.0)) * (1.0 - disc);
  }
${moon ? `  col += ${v(S.halo, 0.15)} * exp(-3.4 * ang) * smoothstep(R, R * 1.6, ang);\n` : ''}`;
};

// name: the style a city's pages open with. make: the sky (sky.js's own sphere, with its rays and low clouds on a page that has them) before another air;
// tone: what main.js's skyTonePut takes; bow: whether a rainbow stands in it
export function plainSky(name) {
  const S = STYLES.find((s) => s.name === name), lights = S.fxA?.[2] || 0, starry = !!S.galaxy, night = lights > 0 || starry;
  function make(opts = {}) {
    // (the noise of the evening's clouds is there only where something is made of it)
    const sky = createSky({ ...opts, clouds: true, cloud: 1 }), m = sky.material, was = m.fragmentShader;
    const band = was.slice(was.indexOf('  // A band of long thin evening clouds'), was.indexOf('  #endif\n  // retro sun'));
    const says = `varying vec3 vAir;\n${lights > 0 ? 'varying vec3 vFoot, vMuch;\n' : ''}`;
    const put = [[SKY_GRADIENT, air(S)], [band, (lights > 0 ? CURTAINS.replace('AMOUNT', f(lights)) : '') + (starry ? SILK : night ? '' : heaps(S))], [SKY_STARS, ''], [SKY_SUN, (night ? stars(starry ? 0.26 : 0.18) : '') + disc(S)],
      ['vec3(0.30, 0.13, 0.36), smoothstep(0.0, -0.08, h)', `${v(S.under)}, smoothstep(0.0, -0.08, h)`], ['\nvoid main() {', `\n${says}${LINE}${lights > 0 ? CURTAIN : ''}\nvoid main() {`]];
    const corner = m.vertexShader;
    m.vertexShader = corner.replace('void main() {', () => `uniform vec3 uSun;\nuniform float uTime;\n${says}${WAVE}void main() {\n${cornerAir(S)}${lights > 0 ? CORNER_CURTAINS : ''}`);
    if (m.vertexShader === corner) console.warn('the plain sky: the corners of sky.js have changed');
    sky.geometry.dispose(); sky.geometry = new THREE.SphereGeometry(1, ...SPHERE);
    m.name = `plain sky, ${name.toLowerCase()}`;
    m.fragmentShader = put.reduce((text, [a, b]) => { if (!a || !text.includes(a)) console.warn(`the plain sky: a line of sky.js was not found: ${a.slice(0, 60)}`); return text.replace(a, () => b); }, was);
    return sky;
  }
  // (a little lighter than on the whole page, where lamps, lit rooms and wet stones bring the light back)
  const k = night ? 1 : 0.95, tone = { haze: mean(S.hazeA, S.hazeS), warm: S.warm, rose: S.rose, sun: S.sun, sunK: S.sunK * k, hemi: S.hemi, ground: S.ground, hemiK: S.hemiK, air: S.air };
  return { make, tone, night, bow: !!S.look?.bow };
}
