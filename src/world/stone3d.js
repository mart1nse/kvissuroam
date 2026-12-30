// Paving with depth (Martin, 26 Dec 2026, of a picture of a Helsinki avenue: "perhaps the tiled pavement, to be also a bit 3d so the top of
// the tiles are just a touch higher than in between etc?"). Setts, slabs, blocks and flagstones were flat pictures with dark lines between
// them. Now every stone near the eye stands up out of its joints by some 1 to 2 cm: the eye's way is followed down to the first stone it meets, so a
// stone hides the joint behind it and shows the side it turns to the eye, it moves against its neighbours as one drives past, and its worn round
// edges take the light of whatever shines there: the moon, the sun, the sky.
//
// Nothing of it is a shape, and a wheel feels nothing of it: a few lines in the programs that lay the stones, with none more to make.
// - The streets' setts are worked out in the ground's own program (terrain.js), and so is how high they stand: no picture read.
// - The pavements' stones were modelled in Blender for their pictures (tools/tln/blender/tiles.py); how high the same stones stand is
//   taken from the same models (`tiles.py heights`, 36 KB for all four) and lies in the pictures' fourth channel, which nothing used.
// - The painted pavements (hml/walks.js) and the trams' track (hel/rails.js) note it down as they paint.
// Only within REACH metres of the eye, and only while a joint is wider than a pixel: past that all of it is as it was, and the way there
// is let out to nothing, so nothing jumps. A phone takes fewer steps and stops sooner.
// How deep: the look's `stone` STONE DEPTH (1; 0 flat, and then nothing is asked), less from 45 km/h on and none from 85 or on the bottom graphics levels (`stoneAt`). Hämeenlinna, Helsinki, Riga, and Estonia's cities with the rest of `EE_MORE`
// (Martin, 26 Dec 2026: "could this be added to trt and tln and pärnu too? also to tartu racetrack after first corner"); `?stone3d=0` without, `=1` in any city.
import { EE_MORE, HEL, HML, RIGA, RICH_LOOK, RICH_TOWN, NEW_LOOK } from '../city.js';
import { TOUCH } from '../touch.js';

const q = typeof location === 'undefined' ? null : /[?&]stone3d=(\d)/.exec(location.search)?.[1];
export const STONE_3D = (RICH_LOOK || RICH_TOWN) && NEW_LOOK && (HML || HEL || RIGA || EE_MORE ? q !== '0' : q === '1');
export const STONE = { value: 1 };                   // (what the programs read)
// what it follows: `k` the slider, `on` the graphics level, and the speed the camera goes at (m/s). From some 45 km/h on it is let out, and at 85 the stones
// are flat: they stream by then, nobody sees their edges, and that is where a frame has the least time to spare
export const stoneDepth = { k: 1, on: true };
export function stoneAt(v) {
  const s = stoneDepth.on ? Math.min(1, Math.max(0, (24 - v) / 12)) : 0;
  STONE.value = s < 0.05 ? 0 : stoneDepth.k * s;
}
export const REACH = TOUCH ? [4, 10] : [7, 17];      // m from the eye: whole, gone
const STEPS = TOUCH ? 3 : 6, RUN = 3.2;              // (looked at flatter than one down in 3.2 along, a way goes no further: there the stones hide their joints anyway)
const NEAR = 0.3;                                    // (dots of the picture: this near the stone the way has met it)
const f = (v) => (Number.isInteger(v) ? v.toFixed(1) : String(v));

// what all of them ask: which way and how far the eye's way runs level for a metre down (v: to the eye), and how much of it is left at a distance
const RUN_GLSL = /* glsl */ `
uniform float uStone;
vec2 stoneRun(vec3 v) { vec2 r = -v.xz / max(v.y, 1e-3); return r * min(1.0, ${f(RUN)} / max(length(r), 1e-3)); }
float stoneNear(float d) { return uStone * (1.0 - smoothstep(${f(REACH[0])}, ${f(REACH[1])}, d)); }
// How many of the frame's own dots a way over the ground is long (a, b: the map's metres from one dot to the next, across and up). All that is looked for goes by
// that: a stone's top is met at the first or second look, as most of a street is, and only what shows of a joint gets the steps (Martin, 26 Dec 2026, of
// what the stones cost: "anything to be done perhaps with the 2-10% uptick of heaviness?": a third of it went on slabs, six tenths on streets, the same picture to the eye).
float stoneDots(vec2 r, vec2 a, vec2 b) { return length(vec2(b.y * r.x - b.x * r.y, a.x * r.y - a.y * r.x)) / max(abs(a.x * b.y - a.y * b.x), 1e-9); }
float stoneSteps(float dots) { return clamp(dots, 2.5, ${f(STEPS)}); }      // (no whole number: where it went from three to four the stones flickered)
float gDots = 0.0;      // (the way through the stones' whole depth here, in dots)
`;

// ---------------------------------------------------------------- the streets' setts: how high a point of them stands, 0 to 1
// (each the same stones as the lines of terrain.js that colour them: a change there is a change here)
// p: metres, in the street's own way for the laid rows, the map's for the plain ones
const HIGH = {
  rows: /* glsl */ `
float settHigh(vec2 p) {
  float r = floor(p.y * 6.6), h = fract(sin(r * 91.7) * 4375.85), l = 5.4 * (0.78 + 0.5 * fract(h * 7.7));
  vec2 q = vec2(p.x * l + h, p.y * 6.6), i = floor(q), b = 0.5 / vec2(l, 6.6);
  float h1 = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453), t = (fract(h1 * 17.13 + 0.31) - 0.5) * 0.14, h3 = fract(h1 * 61.7 + 0.73);
  vec2 m = (fract(q) - 0.5) * 2.0 * b;
  m = vec2(m.x - t * m.y, m.y + t * m.x);
  float d = length(max(abs(m) - b * (0.95 + 0.05 * h3) + 0.034, 0.0)) - 0.028, e = clamp(1.0 + d / 0.030, 0.0, 1.0);
  m /= b;
  gEdge = e;
  return (1.0 - e * e) * (0.86 + 0.14 * h3 - 0.10 * dot(m, m));
}`,
  plain: /* glsl */ `
float settHigh(vec2 p) {
  const vec2 S = vec2(4.6, 7.2);
  vec2 c = p * S;
  float r = floor(c.y);
  c.x += 0.5 * mod(r, 2.0) + 0.16 * (fract(sin(r * 91.7) * 4375.85) - 0.5);
  vec2 i = floor(c), m = (fract(c) - 0.5) / S;
  float h = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453), h2 = fract(h * 17.13 + 0.31), h3 = fract(h * 61.7 + 0.73), t = step(0.86, h2) * (h3 - 0.5) * 0.2;
  m = vec2(m.x - t * m.y, m.y + t * m.x);
  float d = length(max(abs(m) - 0.5 / S + 0.036, 0.0)) - 0.030, e = clamp(1.0 + d / 0.030, 0.0, 1.0);
  m *= 2.0 * S;
  gEdge = e;
  return (1.0 - e * e) * (0.86 + 0.14 * h3 - 0.10 * dot(m, m));
}`,
};
// `settLaid(p, run, k)` (k: how much of them stands up; a street's own lines, setts.js, know their slope and take none): where the eye's way meets the stones, from p on their top plane (run: level metres for all of their depth); in gSt.xy
// the slope of the stone there, in gSt.z how high it is
export const SETT_DEEP = 0.03;
const laid = (name, high, args, call, own) => /* glsl */ `
vec2 ${name}(vec2 p${args}, vec2 run${own ? '' : ', float k'}, bool fine) {
  float c = 1.0 - ${high}(p${call}), t = 0.0, n = fine ? stoneSteps(gDots) : min(3.0, stoneSteps(gDots));
  for (int i = 0; i < ${STEPS}; i++) {
    if (c * gDots < ${f(NEAR)} || float(i) >= n) break;
    float s = min(c, 1.0 / n), b;
    t += s;
    b = 1.0 - t - ${high}(p + run * t${call});
    if (b < 0.0) { t += s * b / (c - b); break; }
    c = b;
  }
  p += run * t;${own ? '' : `
  gSt = vec3(0.0, 0.0, ${high}(p${call}));
  // (less of it down at a stone's foot, which stands in its neighbour's shade: lit whole, the joints showed as pale slashes)
  if (gEdge > 0.0) gSt.xy = (vec2(${high}(p + vec2(0.006, 0.0)${call}), ${high}(p + vec2(0.0, 0.006)${call})) - gSt.z) * ${f(SETT_DEEP)} / 0.006 * k * gSt.z;`}
  return p;
}`;
// (what a street's stones need before their own lines: setts.js, whose streets are no two alike, brings its own `settHigh`)
export const settMarch = (name, high) => laid(name, high, '', '', true);
export const SETT_HEAD = `${RUN_GLSL}
float gEdge = 0.0;      // (over 0 on a stone's round edge and in the joint)
vec3 gSt = vec3(0.0, 0.0, 1.0);`;
// what the ground's program works out before it asks for either (w: the point on the map, y: its height; sGa, sGb: the map's metres from a dot to the next)
export const SETT_SEE = (w, y, when = 'true') => `vec3 sEye = cameraPosition - vec3(${w}.x, ${y}, ${w}.y);
  float s3 = ${when} ? stoneNear(length(sEye)) * (1.0 - smoothstep(0.012, 0.03, min(length(sGa), length(sGb)))) : 0.0;
  vec2 sRun = vec2(0.0);
  if (s3 > 0.0) { sRun = stoneRun(normalize(sEye)) * ${SETT_DEEP} * s3; gDots = stoneDots(sRun, sGa, sGb); float show = smoothstep(0.4, 1.0, gDots); s3 *= show; sRun *= show; }`;
export const settGLSL = (rows) => `${SETT_HEAD}${HIGH[rows ? 'rows' : 'plain']}${laid('settLaid', 'settHigh', '', '')}`;
// a yard's blocks and slabs (`pavers` in terrain.js), u: a stone's length and width. Flat on top, with a narrow round edge and half a sett's depth
export const PAVER_LAID = /* glsl */ `
vec2 gRun = vec2(0.0);
float gNear = 0.0;
float paverHigh(vec2 p, vec2 u) {
  vec2 q = p / u;
  q.x += 0.5 * mod(floor(q.y), 2.0);
  vec2 g = (0.5 - abs(fract(q) - 0.5)) * u;
  float k = clamp(1.0 - (min(g.x, g.y) - 0.002) / 0.012, 0.0, 1.0);
  gEdge = k;
  return 0.5 + 0.5 * (1.0 - k * k);
}${laid('paverLaid', 'paverHigh', ', vec2 u', ', u')}`;

// ---------------------------------------------------------------- a touch of mirror on dry paving
// Martin, 29 Dec 2026: "in the towns where there is tarmac mirrorin, just lsightly without wetness, like tartu etc. perhaps add the same mirroring to the new nice
// pavement aswell? just a touvh of mirror". The road's thin film (`film`, terrain.js) on what is laid beside it: the same picture round the car, by the same sliders
// (TARMAC MIRROR and its broad patches, which go on from the road onto the pavement), on the stones' tops and not in their joints, and by one of its own over both the
// pavements and the streets' setts (the look's `pfilm` PAVING MIRROR; `?set=pfilm:0` none). A surface that takes a stone's depth has it by itself: no program, picture or
// drawing more, and one read of the picture round the car where the paving is seen flat enough to show it, two while a round of it fades into the next.
// terrain.js, whose uniforms these are, hands them over as it loads (it reads this file, not the other way round); none in Riga, whose paving is wet (wettop.js).
export const PAVE_FILM = { value: 1 };
let film = null;
export function paveFilm(uniforms) { film = uniforms; }
const PAVE_K = 0.42;                                 // (of a mirror, seen flat along it: the tarmac's, broken by its stones, comes to some 0.15; paving is paler, and at that it hardly showed)
const FILM_HEAD = `uniform samplerCube uPvEnv, uPvWas;
uniform sampler2D uPvNoise;
uniform float uPvFade, uPvGain, uPvFilm, uPvPatch, uPvFine, uPave;
float stTop = 1.0;
`;
// (a stone's top from its joint by the picture's own light and dark: no read more)
const FILM_TOP = 'stTop = smoothstep(0.02, 0.2, dot(stT.rgb, vec3(0.3, 0.59, 0.11)));';
const FILM_LINES = `#include <emissivemap_fragment>
      if (uPvFilm * uPave > 0.0) {
        vec3 pvE = (vec4(vViewPosition, 0.0) * viewMatrix).xyz, pvV = normalize(pvE), pvN = (vec4(normal, 0.0) * viewMatrix).xyz;
        float pvF = 1.0 - clamp(pvV.y, 0.0, 1.0);
        pvF *= pvF;
        float pvM = ${PAVE_K} * uPvFilm * uPave * stTop * smoothstep(0.75, 0.95, (vec4(normalize(vNormal), 0.0) * viewMatrix).y) * (0.04 + 0.96 * pvF * pvF);
        if (pvM > 0.004) {
          vec2 pvP = cameraPosition.xz - pvE.xz;
          pvM *= mix(1.0, 1.5 * smoothstep(-0.08, 0.11, textureLod(uPvNoise, pvP * 0.0031 + 0.37, 0.0).r - 0.75), uPvPatch);
          // (each stone's edge a little its own way, the rest as the road beside it)
          vec3 pvR = reflect(-pvV, normalize(vec3(0.25 * pvN.x, 1.0, 0.25 * pvN.z)));
          float pvL = uPvFine > 0.5 ? 1.6 : 2.0;                    // (softer than the car's paint: the sharp picture read as wet stone)
          vec3 pvC = textureLod(uPvEnv, pvR, pvL).rgb;
          if (uPvFade < 0.999 && uPvFine > 0.5) pvC = mix(textureLod(uPvWas, pvR, pvL).rgb, pvC, uPvFade);
          totalEmissiveRadiance += pvC * uPvGain * pvM;
        }
      }`;

// Which way a stone leans where the eye meets it (g: metres up for a metre along the map). On dry paving that is there for the sun's light alone, and a flat stone's
// light goes by how it leans towards the sun and hardly by anything else: so one look at the picture that way in place of two along its sides. A wet stone's
// mirror (Riga) wants both. And the picture's smaller copies are read one at a time (`lod` is whole), not two and the mean of them. With the look saved
// where the way meets a stone, a fifth off all that Helsinki's paving costs (30 Dec 2026, Martin, standing in the Senate Square: "some hitches in helsinki square"; `node tools/program-cost.cjs`).
const LEAN = (o) => (RIGA ? `vec2 e = 1.2 / stP, g = vec2(${o.read('stU + vec2(e.x, 0.0)', 'lod')}, ${o.read('stU + vec2(0.0, e.y)', 'lod')}) - (1.0 - t - c);
            g = (g / e) * stM * stZ * stK * show;`
  : `#if NUM_DIR_LIGHTS > 0
              vec2 sd = (vec4(directionalLights[0].direction, 0.0) * viewMatrix).xz;
              sd = length(sd) > 1e-3 ? normalize(sd) : vec2(1.0, 0.0);
            #else
              vec2 sd = vec2(1.0, 0.0);
            #endif
            vec2 se = stM * sd;
            float sl = 1.2 / max(length(se * stP), 1e-6);              // (m along the map for a little over a dot of the picture)
            vec2 g = sd * ((${o.read('stU + se * sl', 'lod')} - (1.0 - t - c)) / sl * stZ * stK * show);`);

// ---------------------------------------------------------------- a surface with a picture of stones: lines for a plain (Lambert) material
// o.read(uv, lod): GLSL for how high the picture stands there (0 to 1); o.uv: the picture's place;
// o.deep: GLSL for its depth in m, 0 where nothing stands up; o.px: how many dots the picture has along uv's 1 (two figures); o.hold: GLSL that keeps `stU` where
// it belongs; o.plain: GLSL for the colour as it was, further off
// Afterwards `stT` is the picture's colour (vec4) at `stU`.
export function stoneTop(sh, o) {
  sh.uniforms.uStone = STONE;
  if (film) { Object.assign(sh.uniforms, film); sh.uniforms.uPave = PAVE_FILM; }
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', `#include <common>\n${RUN_GLSL}vec3 stN = vec3(0.0);\nvec2 stU = vec2(0.0);\nvec4 stT = vec4(1.0);\n${film ? FILM_HEAD : ''}${o.head || ''}`)
    .replace('#include <map_fragment>', `
      {
        ${o.first || ''}
        stU = ${o.uv};
        vec2 stX = dFdx(stU), stY = dFdy(stU);
        vec3 stE = (vec4(vViewPosition, 0.0) * viewMatrix).xyz;
        vec2 stA = -dFdx(stE.xz), stB = -dFdy(stE.xz);                 // (the map's metres a pixel)
        float stD = length(stE), stK = stoneNear(stD), stZ = stK > 0.0 ? ${o.deep} : 0.0, stQ = stA.x * stB.y - stA.y * stB.x;
        stK *= 1.0 - smoothstep(0.012, 0.03, min(length(stA), length(stB)));      // (a joint under a pixel: nothing of this shows)
        if (stK > 0.0 && stZ > 0.0 && abs(stQ) > 1e-12 && (vec4(normalize(vNormal), 0.0) * viewMatrix).y > 0.8) {
          vec2 run = stoneRun(stE / stD) * stZ * stK;
          gDots = stoneDots(run, stA, stB);
          float show = smoothstep(0.4, 1.0, gDots);                    // (nothing moves by half a dot: flat)
          if (show > 0.0) {
            mat2 stM = mat2(stX, stY) * (mat2(stB.y, -stA.y, -stB.x, stA.x) / stQ);      // (the picture's uv a metre of the map)
            vec2 stP = vec2(${f(o.px[0])}, ${f(o.px[1])}), u0 = stU;
            float lod = floor(0.5 + max(0.0, log2(max(1e-6, min(length(stX * stP), length(stY * stP)))))), n = ${o.steps ? `min(${f(o.steps)}, stoneSteps(gDots))` : 'stoneSteps(gDots)'}, t = 0.0, c = 1.0 - (${o.read('stU', 'lod')});
            run = stM * run * show;
            for (int i = 0; i < ${STEPS}; i++) {
              if (c * gDots < ${f(NEAR)} || float(i) >= n) break;
              float s = min(c, 1.0 / n), b;
              t += s;
              stU = u0 + run * t; ${o.hold || ''}
              b = 1.0 - t - (${o.read('stU', 'lod')});
              if (b < 0.0) { t += s * b / (c - b); stU = u0 + run * t; ${o.hold || ''} c = 0.0; break; }      // (the way meets the stone here: it is as high as the way)
              c = b;
            }
            // (which way it leans there: the height itself is known, 1 - t - c)
            ${LEAN(o)}
            stN = -vec3(g.x, 0.0, g.y) * 0.8 * min(1.0, 1.5 / max(length(g), 1e-3));
          }
        }
        stT = ${o.plain};                                              // (one plain read for all, the card's own measure of a pixel: by explicit slopes it was half the weight of all this)
        ${film ? FILM_TOP : ''}
      }
      #ifdef USE_MAP
      vec4 sampledDiffuseColor = stT;                                  // (three.js's own name for it, which a material's other lines may read: the windows' mirror, src/glass.js; without it Tallinn's tram tracks were not drawn)
      #endif
      ${o.use}`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if (stN.x != 0.0 || stN.z != 0.0) normal = normalize(normal + (viewMatrix * vec4(stN, 0.0)).xyz);`);
  if (film) sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', FILM_LINES);
}

// ---------------------------------------------------------------- paving laid by hand (Martin, 26 Dec 2026, of the Estonian cities: "tiled stone parts ... make sure it
// does not cost much"): a small painted or Blender picture of stones on a flat strip of the ground. How high its stones stand lies in the picture's own
// alpha, 128 the joint's bottom to 255 a stone's top, which nothing reads (these surfaces are solid): no picture more. And all of them, whatever their picture, are drawn by one and the same text.
//
// noteHigh(map, joint): works the heights out of a painted canvas itself. joint: [r, g, b] it was filled with before the stones; what differs from
// it is stone, a dot in from its edge it is at its full height, and a lighter stone stands a hair higher than its neighbour. from: another canvas
// as big that says so, where the picture's own colours do not.
export function noteHigh(map, joint, from = null) {
  if (!STONE_3D) return map;
  const cv = map.image, w = cv.width, h = cv.height, g = cv.getContext('2d'), im = g.getImageData(0, 0, w, h);
  heights(from ? from.getContext('2d').getImageData(0, 0, w, h).data : im.data, im.data, w, h, joint[0], joint[1], joint[2]);
  g.putImageData(im, 0, 0);
  map.userData.high = true;
  return map;
}
function heights(d, out, w, h, r, gr, b) {
  const up = new Uint8Array(w * h);
  for (let i = 0, k = 0; k < up.length; i += 4, k++) {
    const dr = Math.abs(d[i] - r), dg = Math.abs(d[i + 1] - gr), db = Math.abs(d[i + 2] - b), m = dr > dg ? (dr > db ? dr : db) : dg > db ? dg : db;
    up[k] = m <= 4 ? 0 : m >= 14 ? 104 + (d[i + 1] * 23 >> 8) : (m - 4) * 10;
  }
  for (let y = 0, k = 0; y < h; y++) {
    const a = (y ? y - 1 : h - 1) * w, c = (y + 1 < h ? y + 1 : 0) * w;
    for (let x = 0; x < w; x++, k++) {
      const p = up[k - x + (x ? x - 1 : w - 1)], q = up[k - x + (x + 1 < w ? x + 1 : 0)], s = up[a + x], t = up[c + x], u = p < q ? p : q, v = s < t ? s : t, m = u < v ? u : v;
      out[k * 4 + 3] = 128 + (up[k] + (m < up[k] ? m : up[k]) >> 1);
    }
  }
}
// standUp(material, deep): a plain material whose picture says so gets its stones' depth, deep m from the joint's bottom to a stone's top
export function standUp(material, deep = 0.014) {
  if (!STONE_3D || !material.map?.userData.high) return material;
  const uDeep = { value: deep };
  material.onBeforeCompile = (sh) => {
    sh.uniforms.uDeep = uDeep;
    stoneTop(sh, {
      px: ['float(textureSize(map, 0).x)', 'float(textureSize(map, 0).y)'], uv: 'vMapUv', head: 'uniform float uDeep;', deep: 'uDeep',
      read: (uv, lod) => `(textureLod(map, ${uv}, ${lod}).a * 2.0 - 1.0)`, plain: 'texture2D(map, stU)', use: 'diffuseColor.rgb *= stT.rgb;', steps: 4,
    });
  };
  material.customProgramCacheKey = () => 'laid by hand, with depth';
  return material;
}
