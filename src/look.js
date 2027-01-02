// The picture's finish: a soft bloom and a colour grade laid over the drawn frame (Martin, 14 Dec 2026, after a browser
// demo of a foggy mountain road that ran smoothly on his iPhone 13: "some parts perhaps worth trying in rapla": colour
// grading and soft bloom as one screen pass). A trial in Rapla only (`place` in main.js; ?look=0 off, ?look=1 on in
// any city).
//
// How: the frame is drawn as it always was, but into a picture of its own instead of the screen, and one pass over the
// whole screen puts it there with the glow added and the colours graded. The glow is that picture's bright parts
// shrunk to a quarter, an eighth and a sixteenth of its size and blurred on the way back up: five passes over pictures
// of a sixteenth of the screen's pixels and less. So a frame costs one more pass over the screen's pixels and about a
// tenth of one beside it, whatever is in the scene; nothing in the scene changes, no material gets a new shader.
//
// The frame's own picture is marked as three.js marks a headset's (isXRRenderTarget), which makes three.js draw into
// it exactly what it draws to the screen: tone mapped, in the screen's colours, with the very programs made ready for
// the screen. Without the mark every material would be given a second program for it (no tone mapping, linear
// colours) at its first drawing, a hitch for each while somebody drives, and the materials that write their colours
// straight (the sky, the glows) would come out wrong.
//
// Phones (Martin the same day: "The phone probably renders at lower resolution and upscales. Grading and bloom hide the
// softness ... perhaps to try this out also in rapla?"). The game does draw phones small already: the graphics level's
// sharpness is 0.5 to 1.5 of the page's pixels where an iPhone 13's screen has 3, and the browser stretches the picture.
// With `up` over 1 the canvas is that much sharper than the frame drawn into the picture, and this pass does the
// stretching itself: each screen pixel from the frame's four nearest with a little sharpening, the glow smooth by
// its nature, and the fine grain at the screen's own sharpness, which is what hides the softness.
import { sizeTo, unsize } from './sized.js';
import * as THREE from 'three';
import { WETA } from './wetalpha.js';
import { ALPHA } from './firstdraw.js';
import { stepPut } from './world/footstep.js';

const VERT = /* glsl */ `
precision highp float;
attribute vec3 position;
attribute vec2 uv;
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

// the bright parts, a quarter of the size: each pixel the mean of the 4 x 4 under it (four taps between pixels), so a
// thin bright line does not flicker as it moves. Kept as square roots: 8 bits hold the dim end of a glow that way.
const BRIGHT = /* glsl */ `
precision highp float;
uniform sampler2D tMap;
uniform vec2 uPx;          // one pixel of the frame
uniform float uKnee;       // brightness (0..1, as shown) where the glow begins
varying vec2 vUv;
vec3 lit(vec2 uv) {
  vec3 c = texture2D(tMap, uv).rgb;
  c *= c;                                       // (about linear light)
  float l = max(c.r, max(c.g, c.b)), k = uKnee * uKnee;
  return c * smoothstep(k, k + 0.35, l);
}
void main() {
  vec3 s = lit(vUv + uPx * vec2(-1.0, -1.0)) + lit(vUv + uPx * vec2(1.0, -1.0)) + lit(vUv + uPx * vec2(-1.0, 1.0)) + lit(vUv + uPx * vec2(1.0, 1.0));
  gl_FragColor = vec4(sqrt(s * 0.25), 1.0);
}`;
// half the size again, 13 taps' worth in 5 (the middle and four between pixels)
const DOWN = /* glsl */ `
precision highp float;
uniform sampler2D tMap;
uniform vec2 uPx;
varying vec2 vUv;
vec3 at(vec2 uv) { vec3 c = texture2D(tMap, uv).rgb; return c * c; }
void main() {
  vec3 s = at(vUv) * 4.0 + at(vUv + uPx * vec2(-1.0, -1.0)) + at(vUv + uPx * vec2(1.0, -1.0)) + at(vUv + uPx * vec2(-1.0, 1.0)) + at(vUv + uPx * vec2(1.0, 1.0));
  gl_FragColor = vec4(sqrt(s * 0.125), 1.0);
}`;
// back up: the smaller picture spread wide (a tent of 9, in 4 taps at half pixels) laid over the bigger one
const UP = /* glsl */ `
precision highp float;
uniform sampler2D tMap;    // the smaller, blurred
uniform sampler2D tBase;   // this size's own
uniform vec2 uPx;          // one pixel of the smaller
uniform float uSpread;     // how much of the wide glow joins the tight one
varying vec2 vUv;
vec3 at(sampler2D t, vec2 uv) { vec3 c = texture2D(t, uv).rgb; return c * c; }
void main() {
  vec3 s = at(tMap, vUv + uPx * vec2(-0.5, -0.5)) + at(tMap, vUv + uPx * vec2(0.5, -0.5)) + at(tMap, vUv + uPx * vec2(-0.5, 0.5)) + at(tMap, vUv + uPx * vec2(0.5, 0.5));
  gl_FragColor = vec4(sqrt(mix(at(tBase, vUv), s * 0.25, uSpread)), 1.0);
}`;
// The lens shutting down for an open sun (Martin, 15 Dec 2026: "when the sun is fully in front then the through the
// woods effect is awesome. however if there is no obstruction, perhaps try to tone it down", and minutes later: "in some
// sort of a transition as well like a camera lens would react. once it comes into the picture then there is a
// transition where less light is being let in"). Two things, kept in one pixel and moved towards their aim at an even
// pace each frame (in bytes, so by whole steps: easing by a share would stop short): shut in a second and a half, open
// again in two and a half.
// - How open the sun's disc stands (blue): the mean of the bright parts' picture at five places in a ring round it,
//   near none with crowns before it, 0.4 and more over an open horizon. The shafts go by this: through the crowns whole.
// - How far the lens is shut (red; green its aim, for the moment of too much light before it has shut): by how much
//   light the camera takes in, as a camera's exposure goes: the shafts the finish will add from what is bright round
//   the sun (a ring of eight reads), as strong as the look's `shaft` makes them and as little as the open disc cuts
//   them, and a little of what is bright over the whole frame (Martin, that afternoon: "when
//   full on and sides have forest, then the sun is still very bright. however in the start of rapla, it feel it somehow
//   darkens it too much as the sun is not that bright there": it went by the open disc alone, so a small sun over the
//   treeline shut it all the way and a sun flooding a street through the crowns not at all). An open disc by itself
//   does not darken the frame now: it takes the glow and the fog's light round it down (the finish, by the blue).
const LENS = /* glsl */ `
precision highp float;
uniform sampler2D tBright, tPrev;
uniform vec3 uSun;
uniform vec3 uPace;        // the screen's width over its height, this frame's step shutting, and opening
uniform float uShaft;      // the shafts' strength as the finish has it (with the fog's share)
uniform float uLone;       // 1: only the sun's light reads these pictures, which are not drawn while the camera looks away from it (GLOW_REST)
float lum(vec2 p) { vec3 q = texture2D(tBright, clamp(p, vec2(0.02), vec2(0.98))).rgb; return max(q.r, max(q.g, q.b)); }
float toward(float was, float aim) { return was + clamp(aim - was, -uPace.z, uPace.y); }
void main() {
  float op = 0.0, near = 0.0, all = 0.0;
  for (int i = 0; i < 5; i++) {
    float an = float(i) * 1.2566 + 0.3;
    op += lum(uSun.xy + vec2(cos(an) / uPace.x, sin(an)) * 0.07) * 0.2;
  }
  for (int i = 0; i < 8; i++) {
    float an = float(i) * 0.7854 + 0.2;
    near += lum(uSun.xy + vec2(cos(an) / uPace.x, sin(an)) * 0.17) * 0.125;
  }
  for (int i = 0; i < 4; i++) for (int k = 0; k < 3; k++) all += lum(vec2(0.125 + float(i) * 0.25, 0.2 + float(k) * 0.3)) / 12.0;
  // (the sky's band across the top of the frame, four reads more: bright all across only where nothing stands before
  // an open sky, the Audru straight's 0.53 against 0.39 at Rapla's grid under its gantry and 0.33 at its hairpin)
  float sky = 0.0;
  for (int i = 0; i < 4; i++) sky += lum(vec2(0.125 + float(i) * 0.25, 0.8)) * 0.25;
  float facing = uSun.z > 0.0 ? smoothstep(0.0, 0.5, uSun.z) : 0.0;
  float disc = smoothstep(0.14, 0.38, op) * facing;
  float light = 0.2 * near * facing * uShaft * (1.0 - 0.8 * disc) + 0.3 * all * mix(1.0, facing, uLone);
  // (and an open sun low in the frame, down in the haze over a street's end, a third of the way: Martin, that evening,
  // of the town's streets towards the sun, "seems still fairly light ... just a tad darker", while the start straight's
  // sun, high over the trees, was right as it was)
  // (and an open sun over a frame that is bright all over, open ground and sky with nothing before them, shuts it most
  // of the way: Martin, 15 Dec 2026, on the Audru start straight, "if so much is seen as on audru straight, then come
  // down with the shutter a bit more? let it not affect all the lower areas", then "this change should be general";
  // the lens stood a fifth shut there, as for a sun over trees. Kept in the alpha, eased as the disc is, for the finish
  // to take the glare off the frame under the sun. Not by the whole frame's mean: Rapla's grid, with the gantry's neon
  // and the tyres in the frame, read near Audru's and shut a third, where he wants it no darker)
  float flood = disc * smoothstep(0.44, 0.52, sky);
  float want = max(max(smoothstep(0.08, 0.4, light), 0.35 * disc * smoothstep(0.85, 0.6, uSun.y)), 0.8 * flood);
  vec4 was = texture2D(tPrev, vec2(0.5));
  gl_FragColor = vec4(toward(was.r, want), want, toward(was.b, disc), toward(was.a, flood));
}`;
// The lens blur's soft copies of the frame (the look's `dof`, LENS BLUR; Martin, 15 Dec 2026: "car in focus (perhaps
// just slightly getting blurry reaching the front of the car), and then more farther away out of focus and on edges
// etc ... perhaps also a slider?"): a quarter of the frame's size, each pixel the mean of the 4 x 4 under it, and an
// eighth from that. The frame's alpha holds how far each pixel's surface is (`DOF` below), and a far tap counts for
// more than a near one, so a sharp near thing does not bleed its colour into the soft far ground round it.
const SOFT = /* glsl */ `
precision highp float;
uniform sampler2D tMap;
uniform vec2 uPx;
varying vec2 vUv;
float n;
vec4 at(vec2 uv) { vec4 c = texture2D(tMap, uv); n += c.a; float w = 1.08 - c.a; return vec4(c.rgb * w, w); }
void main() {
  n = 0.0;
  vec4 s = at(vUv + uPx * vec2(-1.0, -1.0)) + at(vUv + uPx * vec2(1.0, -1.0)) + at(vUv + uPx * vec2(-1.0, 1.0)) + at(vUv + uPx * vec2(1.0, 1.0));
  gl_FragColor = vec4(s.rgb / s.a, n * 0.25);
}`;
// How near a surface is, written into the frame's alpha by three.js's own fog lines in every material that is not
// see-through (main.js, on a page with a place's haze), only while the frame itself is drawn and only with the lens
// blur on: x 1 then, y the metres that come out at a half (y / (d + y): 1 at the camera, fine steps near the car, 8 bits
// enough). Near is the high end so that whatever is not told (a see-through thing blended over what is behind it adds
// to the alpha, a material with no fog writes 1) only ever comes out nearer, so sharper, never blurred wrongly. The sky
// writes 0 (src/world/sky.js), and the frame is cleared to 0. No picture, no program, no second drawing of the scene.
// (A plain object, not a THREE.Vector2: three.js copies a vector given to a built-in material, so the materials would
// each keep the value they were made with; a plain object is shared, as the patchy fog's FOG_PATCH is.)
// z: how much nearer the ground reads than it is (the look's droad, ROAD KEPT SHARPER, 1 + it): the road ahead is where
// the track and its line are read, so it stays sharper than the trees at its distance (he, 16 Dec 2026: "the road in
// front or some logical part of the view should get less blur, as it indeed hinders the track and ideal line look").
// Only past the car (w, the metres in focus): the ground between the camera and the car reads as far as it is.
export const DOF = { x: 0, y: 40, z: 1, w: 14 };
// (the light round the sun, which these passes add, in the colour of the page's own sky: Finland's styles, src/sky/styles.js, `air`;
// every other page has it warm, as it is written)
const SUN_LIT = /* glsl */ `#ifdef SUN_TINT
uniform vec3 uSunTint;
#define SUN_LIT(c) ((c) * uSunTint)
#else
#define SUN_LIT(c) (c)
#endif`;
// The light the sun's shafts, a lens's streak and the fog round the sun add to the frame, worked out once at a quarter
// of the frame's width and height (an outside review, 20 Dec 2026: the shafts read the bright parts' picture ten times
// at every pixel facing the sun, the streak the glow's picture ten times at every pixel of the frame, while what they
// read is itself a picture of a quarter and an eighth of the frame; Martin: "and lets then do all you suggestions").
// The finish reads the result alone (LIGHT_SMALL), a sixteenth of the pixels for the same light; its colour is kept as
// the square root of a quarter of the light, so the faint light in the dark keeps its steps in eight bits.
// Where a pixel's reads begin along their line was set off by a pattern with no end to it, right for a pass at the
// frame's own size and a lattice of dark spots four pixels wide once stretched (Martin, 23 Dec 2026: "it has this
// honeycomb or fish skin features/look", on a dark arch and in the haze, most on a big screen). Now four beginnings over
// 2 x 2 pixels, which the finish's reads bring together whole: 64 reads' worth of light for 16, and no pattern.
// `?lightpass=0` the old way, all of it in the finish.
const LIGHT = /* glsl */ `
precision highp float;
#define SHAFT_READS 10      // (looks along the line to the sun, times the four beginnings below; sixteen until 28 Dec 2026)
uniform sampler2D tGlow, tBright, tLens;
uniform vec4 uFlow;
uniform vec4 uKeep;
uniform vec3 uSun;
uniform float uShaft, uLens, uMist;
${SUN_LIT}
varying vec2 vUv;
void main() {
  vec3 more = vec3(0.0);
  vec2 cell = mod(floor(gl_FragCoord.xy), 2.0);
  float j = cell.x * 0.5 + cell.y * 0.25 + 0.125;   // (0 to 1 in four steps over 2 x 2 pixels: see above)
  vec4 lensNow = texture2D(tLens, vec2(0.5));
  if (uSun.z * uShaft > 0.0) {
    vec2 a = vec2(uFlow.w, 1.0), to = uSun.xy - vUv;
    float far = length(to * a);
    vec2 kq = (vUv - uKeep.xy) / max(uKeep.zw, vec2(0.0001));
    float k = uSun.z * uShaft * (1.0 + 4.0 * uMist) * smoothstep(1.4, 0.1, far) * (0.55 + 0.45 * smoothstep(0.4, 2.6, length(kq)));
    if (k > 0.002) {
      // (the line's nearer part gives nothing where the sun is far: the reads begin where it starts to)
      float f0 = max(0.0, 1.0 - 0.75 / max(far, 0.001)), st = (0.97 - f0) / float(SHAFT_READS);
      vec3 s = vec3(0.0);
      for (int i = 0; i < SHAFT_READS; i++) {
        float f = f0 + (float(i) + j) * st;
        vec3 q = texture2D(tBright, vUv + to * f).rgb;
        s += q * q * smoothstep(0.75, 0.05, far * (1.0 - f));
      }
      more += s * (k * st / 0.97) * (1.0 - 0.8 * lensNow.b) * SUN_LIT(vec3(1.0, 0.84, 0.7));
    }
  }
  if (uSun.z * uMist > 0.0) {
    vec3 at = texture2D(tGlow, clamp(uSun.xy, vec2(0.03), vec2(0.97))).rgb;
    float open = smoothstep(0.3, 0.8, max(at.r, max(at.g, at.b)));
    float far = length((uSun.xy - vUv) * vec2(uFlow.w, 1.0));
    more += SUN_LIT(vec3(1.0, 0.74, 0.52)) * (uSun.z * uMist * open * (2.0 - 1.3 * max(lensNow.r, 0.7 * lensNow.b)) * (0.45 * exp(-far * far * 1.8) + 0.4 * exp(-far * 1.1)));
  }
  if (uLens > 0.0) {
    vec3 s = vec3(0.0);
    for (int i = 1; i <= 5; i++) {
      float o = (float(i) + j - 0.5) * 0.05 / uFlow.w, w = 0.36 - float(i) * 0.06;
      vec3 l = texture2D(tGlow, vUv + vec2(o, 0.0)).rgb, r = texture2D(tGlow, vUv - vec2(o, 0.0)).rgb;
      s += (max(l * l - 0.55, 0.0) + max(r * r - 0.55, 0.0)) * w;
    }
    more += s * uLens * SUN_LIT(vec3(1.0, 0.72, 0.95));
  }
  // (and the eight bits' own steps set off the same way, so a wide soft light has no rings)
  gl_FragColor = vec4(sqrt(clamp(more * 0.25, 0.0, 1.0)) + (fract(j + 0.5) - 0.5) / 255.0, 1.0);
}
`;
// (the same pass with the sun's rays through the crowns in it, `rays` of createLook: src/rays/light.js, Finland's cities and Riga. They are written
// in the newer GLSL, which reads a picture at a size it is told, so the pass is turned into it whole. That light is kept over the frames, so there
// the four beginnings change places from frame to frame: `uRayStart`. And with it what shows in the air of the light of the cars' own lamps, `carAir`:
// CAR_AIR of src/cars/carlights.js, Finland's cities)
const NEWER = (text) => text.replace(/\btexture2D\b/g, 'texture').replace(/\bgl_FragColor\b/g, 'outLight');
const lightWith = (rays, carAir) => NEWER(LIGHT.replace('precision highp float;', 'precision highp float;\nout vec4 outLight;').replace('varying vec2', 'in vec2').replace('void main() {', () => `${rays.decl}${carAir ? carAir.glsl : ''}\nvoid main() {`)
  .replace('float j = cell.x * 0.5 + cell.y * 0.25 + 0.125;', 'float j = fract(cell.x * 0.5 + cell.y * 0.25 + 0.125 + uRayStart);')
  .replace("  // (and the eight bits'", `  if (uRayK.x > 0.0) more += sunRays(vUv, j);\n${carAir ? '  if (uLampAir > 0.0) lampAir(vUv, more, rayFar);\n' : ''}  // (and the eight bits'`).replace('/ 255.0, 1.0);', '/ 255.0, rayFar);'));
// The frame onto the screen: glow, then the grade. The grade keeps the game's pastel evening: a gentle curve for depth,
// shadows leaning to violet and lights to peach, the leaves' raw green calmed, the corners a little darker, a fine grain.
const FINISH = /* glsl */ `
precision highp float;
uniform sampler2D tMap;    // the frame, as it would have gone to the screen
uniform sampler2D tGlow;
uniform sampler2D tBright; // the glow's second step: the bright parts at an eighth of the size, not spread
uniform sampler2D tSoft, tSoft2; // the lens blur's soft copies: a quarter and an eighth (see SOFT)
uniform float uDof, uFocus, uLenstype, uBtone, uBgrain, uBgsize; // the lens blur: how much (the look's dof; 0 none), and the car's distance as the alpha holds it
uniform float uDahead, uDside; // the lens blur less in an arc ahead of the car, more out to its sides and behind (see kBlur)
uniform sampler2D tLight;  // the light added, at a quarter of the size (LIGHT_SMALL; see LIGHT)
uniform vec2 uLightPx;     // one pixel of it
#ifdef SUN_RAYS
uniform float uLit;        // 1: that pass has drawn something in this frame
#endif
uniform sampler2D tLens;   // one pixel: how far the lens is shut down for an open sun (0: not, 1: all the way)
uniform vec2 uPx;          // one pixel of the frame
uniform float uSharp;      // sharpening of a frame stretched to a sharper screen (0: none)
uniform float uAA;         // the edges smoothed (see smoothEdge; 0: not)
#ifdef BUILT_UP
uniform float uCrisp, uAir;
uniform sampler2D tCorner;
#endif
#ifdef OWN_CRISP
uniform highp sampler2D tOwn;      // the frame's depths
uniform float uOwn;                // the own car's sharpening on top of uCrisp (0: none)
uniform vec2 uOwnPx;               // a pixel and a half of the frame
uniform vec4 uOwnIn;               // the part of the screen it is in: from (xy), to (zw)
uniform highp mat4 uOwnTo;         // the screen and its depth to the car's own space
uniform highp vec3 uOwnLo, uOwnHi; // its box there,
uniform highp vec4 uOwnRoad;       // and the road under it
float ownAt(vec2 uv) {
  highp vec4 c = uOwnTo * vec4(vec3(uv, texture2D(tOwn, uv).r) * 2.0 - 1.0, 1.0);
  highp vec3 p = c.xyz / c.w;
  return all(greaterThan(p, uOwnLo)) && all(lessThan(p, uOwnHi)) && dot(uOwnRoad, vec4(p, 1.0)) > 0.1 ? 1.0 : 0.0;
}
#endif
uniform float uGlow, uCurve, uSat, uGreen, uVig, uGrain, uTime;
uniform float uHalo, uPrint;     // (light bleeding warm round what is bright, and a cinema print's colours: the looks' halo, print; 0 as before)
uniform float uFilm, uFringe;   // (film grain's shape and a lens's colour fringe at the frame's edges: the looks' film, fringe; 0 as before)
uniform vec3 uDark, uLight;
uniform vec4 uFlow;        // the streaks of speed: the point the picture streams out of (xy, across the frame), their
                           // half length at the screen's edge in screen heights (z; 0: none), the screen's width over its height (w)
uniform float uFlowSide;   // the streaks' extra at the screen's left and right edges (1: none more; see the streaks)
uniform vec4 uKeep;        // the car in the frame, its middle (xy) and half sizes (zw): it stays sharp
uniform vec3 uSun;         // the sun in the frame (xy; it may be off the frame's edge) and how much the camera faces it (z; 0: not)
uniform float uShaft, uLens, uMist, uFogGrain;
${SUN_LIT}
uniform vec3 uFogCol;    // the fog's colour as the screen shows it
varying vec2 vUv;
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
// (a read along a streak: nothing of the car is drawn out into the road beside it)
// The edges smoothed where the frame's own edge smoothing leaves steps (Martin, 17 Dec 2026, of the cars' edges against
// the ground: "is it possible for it to be a bit less stepped ... also the broader edges like roof and side going into
// the background"): a phone draws the frame with none, a big frame with two samples, and a frame drawn less sharp and
// stretched has its steps stretched too. As FXAA 3.11 does it: where the brightness round a pixel jumps (most of a frame
// is left at the first five reads), which way the edge runs, then along it both ways to where it ends (eight steps of
// growing length each way), and the pixel read again moved across the edge by how far along the step it stands, so a
// long, nearly level edge (a roof against the ground) becomes a smooth ramp; a thin line (a mirror's stalk, a roof rail)
// is softened a little by the pixel's difference from the eight round it. All in the frame's pixels, so it works on a
// stretched frame too. uAA 0: none (?fxaa=0).
float lu(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
float luAt(vec2 uv) { return lu(texture2D(tMap, uv).rgb); }
vec4 smoothEdge(vec2 uv, vec3 cM) {
  float lM = lu(cM);
  // (north is a pixel down the picture's v, as FXAA has it with its y down)
  float lN = luAt(uv - vec2(0.0, uPx.y)), lS = luAt(uv + vec2(0.0, uPx.y));
  float lE = luAt(uv + vec2(uPx.x, 0.0)), lW = luAt(uv - vec2(uPx.x, 0.0));
  float hi = max(max(max(lN, lS), max(lE, lW)), lM), lo = min(min(min(lN, lS), min(lE, lW)), lM);
  float range = hi - lo;
  if (range < max(0.0625, hi * 0.15)) return vec4(cM, 0.0);
  float lNW = luAt(uv - uPx), lNE = luAt(uv + vec2(uPx.x, -uPx.y)), lSW = luAt(uv + vec2(-uPx.x, uPx.y)), lSE = luAt(uv + uPx);
  float lNS = lN + lS, lWE = lW + lE, lNWSW = lNW + lSW, lNESE = lNE + lSE, lNWNE = lNW + lNE, lSWSE = lSW + lSE;
  float eH = abs(-2.0 * lW + lNWSW) + abs(-2.0 * lM + lNS) * 2.0 + abs(-2.0 * lE + lNESE);
  float eV = abs(-2.0 * lS + lSWSE) + abs(-2.0 * lM + lWE) * 2.0 + abs(-2.0 * lN + lNWNE);
  bool horz = eH >= eV;
  float sgn = horz ? uPx.y : uPx.x;
  if (!horz) { lN = lW; lS = lE; }
  float gN = lN - lM, gS = lS - lM;
  bool pairN = abs(gN) >= abs(gS);
  float grad = max(abs(gN), abs(gS));
  if (pairN) sgn = -sgn;
  float lNN = pairN ? lN + lM : lS + lM;
  float sub = clamp(abs(((lNS + lWE) * 2.0 + lNWSW + lNESE) / 12.0 - lM) / range, 0.0, 1.0);
  sub = sub * sub * (3.0 - 2.0 * sub); sub = sub * sub * 0.5;
  vec2 pB = uv, dir = horz ? vec2(uPx.x, 0.0) : vec2(0.0, uPx.y);
  if (horz) pB.y += sgn * 0.5; else pB.x += sgn * 0.5;
  vec2 pN = pB - dir, pP = pB + dir;
  float mid = lNN * 0.5, gq = grad * 0.25;
  float eN = luAt(pN) - mid, eP = luAt(pP) - mid;
  bool dN = abs(eN) >= gq, dP = abs(eP) >= gq;
  for (int i = 1; i < 8; i++) {
    if (dN && dP) break;
    float k = i < 2 ? 1.5 : i < 6 ? 2.0 : 4.0;
    if (!dN) { pN -= dir * k; eN = luAt(pN) - mid; dN = abs(eN) >= gq; }
    if (!dP) { pP += dir * k; eP = luAt(pP) - mid; dP = abs(eP) >= gq; }
  }
  float toN = horz ? uv.x - pN.x : uv.y - pN.y, toP = horz ? pP.x - uv.x : pP.y - uv.y;
  bool below = lM - mid < 0.0;
  bool nearN = toN < toP;
  bool good = nearN ? (eN < 0.0) != below : (eP < 0.0) != below;
  float off = max(good ? 0.5 - min(toN, toP) / (toN + toP) : 0.0, sub);
  if (horz) uv.y += off * sgn; else uv.x += off * sgn;
  return vec4(texture2D(tMap, uv).rgb, off > 0.0 ? 1.0 : 0.0);
}
vec4 along(vec2 uv) {
  vec2 q = (uv - uKeep.xy) / max(uKeep.zw, vec2(0.0001));
  float w = step(1.0, dot(q, q));
  return vec4(texture2D(tMap, uv).rgb * w, w);
}
void main() {
  vec4 c0 = texture2D(tMap, vUv);
  vec3 c = c0.rgb;
  // (a lens's colour fringe towards the frame's edges, the look's fringe: red read a touch outward and blue a touch inward
  // of the pixel, nothing in the middle third; two reads more only where it shows, Finland's look since 21 Dec 2026, the
  // realism run's "film quality" ideas)
#ifndef LEAN
  if (uFringe > 0.0) {
    vec2 fo = (vUv - 0.5) * smoothstep(0.12, 0.5, length(vUv - 0.5)) * uFringe * 0.006;
    if (dot(fo, fo) > 1e-9) { c.r = texture2D(tMap, vUv + fo).r; c.b = texture2D(tMap, vUv - fo).b; }
  }
#endif
  vec4 ae = uAA > 0.0 ? smoothEdge(vUv, c) : vec4(c, 0.0);
  c = ae.rgb;
  // A frame drawn less sharp than the screen is stretched sharply (Martin, 15 Dec 2026, the fifth general win: "75 %
  // should look nearly full"): a Catmull-Rom curve through the 4 x 4 frame pixels round the point, read in five
  // filtered taps, kept within the four nearest pixels' range so an edge gets no bright or dark rim (as FSR 1's
  // stretch keeps its own), then a touch of sharpening by uSharp. Nine reads, and only where the frame is stretched.
  // (none where an edge was smoothed: there the smoothed read stands, for sharpening an edge brings its steps back)
  if (uSharp > 0.0 && ae.a <= 0.0) {
    vec2 tc = vUv / uPx, p = floor(tc - 0.5) + 0.5, f = tc - p;
    vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
    vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f);
    vec2 w12 = w1 + w2, t0 = (p - 1.0) * uPx, t3 = (p + 2.0) * uPx, t12 = (p + w2 / w12) * uPx;
    float k0 = w12.x * w0.y, k1 = w0.x * w12.y, k2 = w12.x * w12.y, k3 = w3.x * w12.y, k4 = w12.x * w3.y;
    vec3 r = (texture2D(tMap, vec2(t12.x, t0.y)).rgb * k0 + texture2D(tMap, vec2(t0.x, t12.y)).rgb * k1 + texture2D(tMap, t12).rgb * k2
      + texture2D(tMap, vec2(t3.x, t12.y)).rgb * k3 + texture2D(tMap, vec2(t12.x, t3.y)).rgb * k4) / (k0 + k1 + k2 + k3 + k4);
    vec3 a = texture2D(tMap, p * uPx).rgb, b = texture2D(tMap, (p + vec2(1.0, 0.0)) * uPx).rgb;
    vec3 d = texture2D(tMap, (p + vec2(0.0, 1.0)) * uPx).rgb, e = texture2D(tMap, (p + 1.0) * uPx).rgb;
    vec3 lo = min(min(a, b), min(d, e)), hi = max(max(a, b), max(d, e));
    r = clamp(r, lo, hi);
    // (the sharpening is weaker where the neighbourhood is already bright or dark to its limit, as AMD's CAS does)
    vec3 amp = clamp(min(lo, 1.0 - hi) / max(hi, vec3(0.001)), 0.0, 1.0);
    c = clamp(r + (r - (a + b + d + e) * 0.25) * uSharp * sqrt(amp), lo, hi);
  }
#ifdef BUILT_UP
  // (a picture built up over several frames, src/temporal.js, is a touch soft: a little back from the four pixels round it)
  if (uCrisp > 0.0) {
    vec3 a = texture2D(tMap, vUv - vec2(uPx.x, 0.0)).rgb, b = texture2D(tMap, vUv + vec2(uPx.x, 0.0)).rgb;
    vec3 d = texture2D(tMap, vUv - vec2(0.0, uPx.y)).rgb, e = texture2D(tMap, vUv + vec2(0.0, uPx.y)).rgb;
    vec3 lo = min(c, min(min(a, b), min(d, e))), hi = max(c, max(max(a, b), max(d, e)));
    vec3 amp = clamp(min(lo, 1.0 - hi) / max(hi, vec3(0.001)), 0.0, 1.0);
    float crisp = uCrisp;
#ifdef OWN_CRISP
    // (the player's own car sharper, for the detail a big screen's smaller frame takes off it: OWN_CRISP below. Only where four points a pixel and a half of
    // the frame off are the car's as well: its outline is another pixel in every frame, and would blink between the two)
    if (uOwn > 0.0 && all(greaterThan(vUv, uOwnIn.xy)) && all(lessThan(vUv, uOwnIn.zw))) {
      vec2 o = uOwnPx;
      crisp += uOwn * ownAt(vUv + o) * ownAt(vUv - o) * ownAt(vUv + vec2(o.x, -o.y)) * ownAt(vUv + vec2(-o.x, o.y));
    }
#endif
    c = clamp(c + (c - (a + b + d + e) * 0.25) * crisp * sqrt(amp), lo, hi);
  }
#endif
#ifndef LEAN
  // The streaks of speed: what is near the screen's edges is drawn out along the line it moves on, away from the point
  // the whole picture streams out of; the middle (the road ahead, what is far) and the car stay sharp. Six more reads
  // of the frame where there is a streak, none where there is not, and none at all standing still. The reads are
  // set off by a different part of their spacing in each pixel, so a white line becomes a smooth streak and not
  // seven copies of itself.
  if (uFlow.z > 0.0) {
    vec2 a = vec2(uFlow.w, 1.0);
    vec2 d = (vUv - uFlow.xy) * a;
    float r = length(d);
    vec2 q = (vUv - uKeep.xy) / max(uKeep.zw, vec2(0.0001));
    // (what lies level with that point is the far end of the ground and the tree line behind it: a quarter of the streak
    // there, all of it from two fifths of the screen's height below or above, the near ground and the crowns overhead)
    // At the left and right edges what passes is mostly near (the trees and bushes beside the road, a wall, a parked
    // car), so there the level of that point streaks too (seven tenths of it at least) and the streak grows with speed
    // by uFlowSide (Martin, 19 Dec 2026, two lines drawn a quarter in from each side: "increase the effect on the near
    // objects on the left and right that pass by quickly at higher speed. a general change").
    float side = smoothstep(0.3, 0.7, abs(d.x));
    float level = mix(0.25 + 0.75 * smoothstep(0.02, 0.4, abs(d.y)), 0.7 + 0.3 * smoothstep(0.02, 0.3, abs(d.y)), side);
    float len = uFlow.z * smoothstep(0.3, 1.25, r) * smoothstep(1.0, 1.7, length(q)) * level * mix(1.0, uFlowSide, side);
    if (len > 0.0015) {
      vec2 s = d / max(r, 0.0001) * len / a / 3.0;
      float j = hash(gl_FragCoord.xy + fract(uTime) * 17.0) - 0.5;
      vec4 acc = vec4(c, 1.0);
      acc += along(vUv + s * (1.0 + j)) + along(vUv - s * (1.0 - j));
      acc += along(vUv + s * (2.0 + j)) + along(vUv - s * (2.0 - j));
      acc += along(vUv + s * (3.0 + j)) + along(vUv - s * (3.0 - j));
      c = acc.rgb / acc.a;
    }
  }
  // The lens blur: in focus at the car (uFocus, as far as the car's middle is), softer the farther a surface stands
  // behind it, so the car's front a touch, the road ahead more and the far trees most, and a little at the screen's
  // edges, more where what is there is far. A wall right beside the car is near and stays sharp. What stands before
  // the car blurs a little too, as before a real lens. Five reads where it blurs, none at all with the slider at 0.
  float kBlur = 0.0;
  if (uDof > 0.0) {
    float dist = 1.0 - c0.a, far = max(dist - uFocus, 0.0), near = max(uFocus - dist, 0.0);
    float edge = smoothstep(0.45, 1.05, length((vUv - 0.5) * vec2(uFlow.w, 1.0)));
    float k = clamp(uDof * (1.3 * far + 0.8 * near + 0.5 * edge * (0.35 + 0.65 * smoothstep(0.0, 0.25, far))), 0.0, 1.0);
    // Shaped round the car (Martin, 19 Dec 2026, with LENS BLUR at 2 at Rapla: "a fairly strong horizontal line in the
    // horizon where it changes ... remove the effect abit from ahead of the car (with a very sublte arc type transition)
    // ... on left and right and a bit behind ... emphasize it more"): the road is kept sharper than the trees at its
    // distance (ROAD KEPT SHARPER), so where they meet the blur stepped in a level line across the frame. An arch over
    // the car and the road ahead (an ellipse of the frame, up to some three quarters of its height in the middle and
    // down to the bottom's thirds at its feet) takes the look's dahead (AHEAD KEPT SHARPER) off the blur, fading out over
    // a wide edge, so the line softens where the eye is; outside it, below the horizon (the road's edges beside and
    // behind the car, the corners) the look's dside (SIDES BLURRED MORE) adds blur. No read more.
    float arch = length((vUv - vec2(0.5, 0.3)) / vec2(0.28, 0.42));
    k *= 1.0 - uDahead * (1.0 - smoothstep(0.7, 1.3, arch));
    k = clamp(k + uDof * uDside * 0.5 * smoothstep(0.95, 1.6, arch) * (1.0 - smoothstep(0.42, 0.7, vUv.y)), 0.0, 1.0);
    kBlur = k;
    if (k > 0.004) {
      // The lens's character (the look's lenstype; Martin, 16 Dec 2026, of famous lenses' blur "is it possible that
      // they do the blur in a special way, which is with its own character"): 0 creamy, as a modern fast lens; 1 the
      // Helios 44's swirl, the blur drawn out round the frame's middle more the further out it is, so the background
      // turns about the car; 2 the Trioplan's soap bubbles, each bright spot out of focus a disc with a bright rim.
      vec2 a = vec2(uFlow.w, 1.0), rv = (vUv - 0.5) * a;
      float rr = length(rv);
      vec2 tg = rr > 0.001 ? vec2(-rv.y, rv.x) / rr / a : vec2(0.0);
      float sw = uLenstype > 0.5 && uLenstype < 1.5 ? smoothstep(0.15, 0.95, rr) * k : 0.0;
      vec2 t1 = tg * sw * 0.006;
      vec3 s1 = sw > 0.0 ? 0.5 * (texture2D(tSoft, vUv + t1).rgb + texture2D(tSoft, vUv - t1).rgb) : texture2D(tSoft, vUv).rgb;
      c = mix(c, s1, smoothstep(0.0, 0.5, k));
      // (the eighth read four times round, half its pixel apart: its own pixels' steps would show as blocks; with the
      // swirl the four lie along the circle round the middle instead, a little squeezed across it; only where it counts,
      // which with a towns' blur is hardly anywhere)
      float w2 = smoothstep(0.45, 1.0, k);
      if (w2 > 0.0) {
        vec2 e = uPx * 4.0;
        vec3 s2;
        if (sw > 0.0) {
          vec2 t = tg * (0.004 + sw * 0.022), r = (rr > 0.001 ? rv / rr / a : vec2(0.0)) * 0.002;
          s2 = texture2D(tSoft2, vUv + t * 1.5).rgb + texture2D(tSoft2, vUv + t * 0.5 + r).rgb + texture2D(tSoft2, vUv - t * 0.5 - r).rgb + texture2D(tSoft2, vUv - t * 1.5).rgb;
        } else s2 = texture2D(tSoft2, vUv + vec2(e.x, e.y)).rgb + texture2D(tSoft2, vUv + vec2(-e.x, e.y)).rgb + texture2D(tSoft2, vUv + vec2(e.x, -e.y)).rgb + texture2D(tSoft2, vUv - e).rgb;
        c = mix(c, s2 * 0.25, w2);
      }
      // The bubbles: the bright parts' small picture (the glow's second step) read on a ring as wide as the blur here,
      // eight reads; what is bright on that ring lights this pixel as the rim of its disc, the disc's middle less.
      if (uLenstype > 1.5 && k > 0.2) {
        float R = 0.028 * k;
        vec3 ring = vec3(0.0);
        for (int i = 0; i < 8; i++) {
          float an = float(i) * 0.7853982 + 0.39;
          vec3 q = texture2D(tBright, vUv + vec2(cos(an), sin(an)) * R / a).rgb;
          ring += q * q;
        }
        vec3 mid = texture2D(tBright, vUv).rgb;
        c = sqrt(c * c + max(ring * 0.125 - 0.4 * mid * mid, 0.0) * 1.6 * smoothstep(0.2, 0.6, k));
      }
      // How dark and dense the blur is (the look's btone, BLUR DARKER; as an apodization lens, the Sony STF's and
      // Fuji's APD, or a fast lens wide open: he, "milky and lifted perhaps not needed"): darker and a touch richer
      // as it is more out of focus, the car in focus as it was.
      if (uBtone > 0.0) {
        float dk = uBtone * k;
        c *= 1.0 - 0.38 * dk;
        c = mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, 1.0 + 0.18 * dk);
      }
    }
  }
#else
  float kBlur = 0.0;
#endif
#ifdef DOF_SHOW
  gl_FragColor = vec4(vec3(1.0 - c0.a), 1.0); return;
#endif
#ifdef LEAN
  vec3 g = vec3(0.0);
#else
  vec3 g = uGlow + uHalo > 0.0 ? texture2D(tGlow, vUv).rgb : vec3(0.0);
#endif
  vec3 more = vec3(0.0);
#ifdef LIGHT_SMALL
  // (worked out at a quarter of the size: LIGHT)
  // (four reads half a pixel of it apart: together they take each of the four beginnings of its reads alike, wherever
  // between its pixels this one stands, so nothing of that pattern is left)
#ifdef SUN_RAYS
  if (uLit > 0.0) {
#else
  if (uShaft + uLens + uMist > 0.0) {
#endif
    vec2 o = uLightPx * 0.5;
    vec3 lq = 0.25 * (texture2D(tLight, vUv + o).rgb + texture2D(tLight, vUv - o).rgb + texture2D(tLight, vUv + vec2(o.x, -o.y)).rgb + texture2D(tLight, vUv + vec2(-o.x, o.y)).rgb);
    more = 4.0 * lq * lq;
  }
#else
  // The sun's shafts through the trees: the bright parts' own small picture (the sky round the sun, dark where a crown
  // stands before it: the glow's second step, an eighth of the frame's size, not yet spread) read ten times along the line from here to the sun, so
  // each gap between the trees throws its light out and each crown its shade. Only what is near the sun in the frame
  // gives light, only for a camera that faces it, and the reads begin at a different part of their spacing in each
  // pixel, as the streaks of speed do.
  if (uSun.z * uShaft > 0.0) {
    vec2 a = vec2(uFlow.w, 1.0), to = uSun.xy - vUv;
    float far = length(to * a);
    // (not over the car: it stands before the trees the light comes through)
    vec2 kq = (vUv - uKeep.xy) / max(uKeep.zw, vec2(0.0001));
    // (in a fog that is all round, the look's mist, the shafts are plainer: there is more in the air to light)
    float k = uSun.z * uShaft * (1.0 + 4.0 * uMist) * smoothstep(1.4, 0.1, far) * (0.55 + 0.45 * smoothstep(0.4, 2.6, length(kq)));
    if (k > 0.002) {
      // (an even pattern from pixel to pixel, the same in every frame: no sparkle)
      float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
      vec3 s = vec3(0.0);
      for (int i = 0; i < 10; i++) {
        float f = (float(i) + j) * 0.097;
        vec3 q = texture2D(tBright, vUv + to * f).rgb;
        s += q * q * smoothstep(0.75, 0.05, far * (1.0 - f));
      }
      // (a fifth of them while the sun's disc stands open, eased: tLens's blue, see LENS; through crowns whole)
      more += s * (k / 10.0) * (1.0 - 0.8 * texture2D(tLens, vec2(0.5)).b) * SUN_LIT(vec3(1.0, 0.84, 0.7));
    }
  }
  // The fog lit by the sun (the look's mist; Martin, 14 Dec 2026: "the fog is cool, make sure that when light is coming
  // onto it, it is shown in the fog too. so if you go behind a tree or a building then the light effect drops"): a wide
  // soft light round the sun in the frame, as much as the sun is open to the camera, which the glow's picture at the
  // sun's own place tells: bright with the disc in view, dark with a crown or a wall before it. One read more.
  if (uSun.z * uMist > 0.0) {
    vec3 at = texture2D(tGlow, clamp(uSun.xy, vec2(0.03), vec2(0.97))).rgb;
    float open = smoothstep(0.3, 0.8, max(at.r, max(at.g, at.b)));
    float far = length((uSun.xy - vUv) * vec2(uFlow.w, 1.0));
    more += SUN_LIT(vec3(1.0, 0.74, 0.52)) * (uSun.z * uMist * open * (2.0 - 1.3 * max(texture2D(tLens, vec2(0.5)).r, 0.7 * texture2D(tLens, vec2(0.5)).b)) * (0.45 * exp(-far * far * 1.8) + 0.4 * exp(-far * 1.1)));
  }
  // A lens's streak across the brightest lights: the glow's picture read to both sides, only what is far over the
  // glow's beginning (the sun, a lamp, a brake light near by), a little towards pink as such glass gives it.
  if (uLens > 0.0) {
    vec3 s = vec3(0.0);
    float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.00583715, 0.06711056)))) - 0.5;
    for (int i = 1; i <= 5; i++) {
      float o = (float(i) + j) * 0.05 / uFlow.w, w = 0.36 - float(i) * 0.06;
      vec3 l = texture2D(tGlow, vUv + vec2(o, 0.0)).rgb, r = texture2D(tGlow, vUv - vec2(o, 0.0)).rgb;
      s += (max(l * l - 0.55, 0.0) + max(r * r - 0.55, 0.0)) * w;
    }
    more += s * uLens * SUN_LIT(vec3(1.0, 0.72, 0.95));
  }
#endif
#ifdef BUILT_UP
  // The light in the air between the trees (src/corner.js, the green; the look's air): towards the sun, warm, a soft
  // light added as the shafts' is. Kept as its root, so faint light has its steps.
  if (uAir * uSun.z > 0.0) {
    float s = texture2D(tCorner, vUv).g, far = length((uSun.xy - vUv) * vec2(uFlow.w, 1.0));
    more += SUN_LIT(vec3(1.0, 0.62, 0.42)) * (s * s * uAir * uSun.z * (0.5 * exp(-far * far * 1.6) + 0.35 * exp(-far * 0.9)));
  }
#endif
#ifndef LEAN
  // (the glow is light added: in about linear light, so it does not grey what it lies over)
  // (and the glow itself a third less while the lens is shut down: less light let in)
  // (and both the glow and the fog's light round the sun less for an open disc too, without the frame darker: the
  // disc's roundness tamed, Martin of Audru that morning, "the roundness is fairly pronounced")
  vec4 lensNow = texture2D(tLens, vec2(0.5));
  float shut = lensNow.r;
  // (a frame flooded by an open sun keeps its glare up round the sun: under it, the road, the car, the walls, the glow
  // and the light added are taken down to a third, from a little under the sun to a third of the frame lower)
  float under = 1.0 - 0.65 * lensNow.a * smoothstep(uSun.y - 0.08, uSun.y - 0.4, vUv.y);
  more *= under;
  // (film's halation, the look's halo: light goes through the film, comes back off its base and lights the red layer round
  // what is bright, wide and faint, with a tighter orange rim; Martin, 22 Dec 2026, of Ahvenisto: "a bit of artsy film like look")
  more += (g * g * vec3(1.0, 0.26, 0.1) + g * g * g * vec3(0.5, 0.3, 0.12)) * uHalo * under;
  c = sqrt(c * c + g * g * (uGlow * (1.0 - 0.45 * max(shut, 0.7 * lensNow.b)) * under) + more);
  // (the whole frame with it, as a camera's exposure goes: a little too bright while the open sun is in the frame and
  // the lens has not yet shut, a fifth darker once it has shut all the way for a frame full of light; Martin, 15 Dec 2026: "it can light up as it would like a real
  // camera shutter and then transition to darker ... darken a bit more to accommodate the full on sun")
  c *= (1.0 + 0.2 * max(lensNow.g - shut, 0.0)) * (1.0 - 0.2 * shut);
#else
  c = sqrt(c * c + more);
#endif
  c = c / (1.0 + max(max(c.r, max(c.g, c.b)) - 1.0, 0.0));               // (over white: down, colour kept)
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(c, c * c * (3.0 - 2.0 * c), uCurve);
  // the leaves' green: what green has over red and blue, part of it taken off and a little given to blue
  float over = max(c.g - max(c.r, c.b), 0.0);
  c.g -= over * uGreen; c.b += over * uGreen * 0.3;
  c = mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, uSat);
  c += uDark * (1.0 - l) * (1.0 - l);
  c *= mix(vec3(1.0), uLight, l * l);
  // (a cinema print, the look's print: the deep shade lifted a touch towards teal, skin and sky's light side towards cream,
  // the strongest colours held together as dyes do, and white coming in on a soft shoulder)
  if (uPrint > 0.0) {
    float pl = dot(c, vec3(0.299, 0.587, 0.114)), dark = (1.0 - pl) * (1.0 - pl), hi = smoothstep(0.35, 0.9, pl), mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b));
    vec3 q = mix(vec3(pl), c, 1.0 - 0.3 * smoothstep(0.25, 0.75, (mx - mn) / max(mx, 0.05)));
    q = q * mix(vec3(1.0), vec3(0.94, 1.03, 1.01), dark) + vec3(0.004, 0.017, 0.021) * dark;
    q *= mix(vec3(1.0), vec3(1.06, 1.01, 0.9), hi);
    q = q * 1.1 / (1.0 + 0.13 * q * q);
    c = mix(c, q, uPrint);
  }
  vec2 p = vUv - 0.5;
  c *= 1.0 - uVig * dot(p, p);
  if (uFogGrain > 0.0) {
    // (a coarse grain in the fog, the look's fgrain: where the frame is near the fog's own colour, in cells of three
    // pixels and blotches of nine)
    float fw = 1.0 - smoothstep(0.08, 0.34, distance(c0.rgb, uFogCol));
    float fg = 0.65 * hash(floor(gl_FragCoord.xy / 3.0) + fract(uTime) * 37.0) + 0.35 * hash(floor(gl_FragCoord.xy / 9.0) + fract(uTime) * 11.0) - 0.5;
    c += fg * fw * uFogGrain * 0.3;
  }
  // (more grain where the lens blur is, the look's bgrain: a lens's blur keeps the film's grain, a worked out one is
  // smooth and reads as made; he, 16 Dec 2026: "after the lens has done its blurring ... add a bit of sharpening or
  // grain back to it". Grain only: sharpening a stretched small copy brings its steps back)
  // In cells of three pixels with blotches of seven, coarser than the film's own (he: "can the grain be a bit coarser?
  // instead of fine")
  // The cells' size is the look's bgsize, BLUR GRAIN SIZE (1: three and seven pixels; he, 17 Dec 2026: "perhaps grain
  // size adjustment, would like to check how enlarging it works")
#ifdef LEAN
  float bg = 0.0;
#else
  float bg = 0.7 * hash(floor(gl_FragCoord.xy / (3.0 * uBgsize)) + fract(uTime) * 53.0) + 0.3 * hash(floor(gl_FragCoord.xy / (7.0 * uBgsize)) + fract(uTime) * 19.0) - 0.5;
#endif
  // (film's grain, the look's film: strongest in the middle tones and least in deep shade and bright light, each colour's
  // grain a little apart, as a negative's three layers; 0 the even grain as before)
  float gl = dot(c, vec3(0.299, 0.587, 0.114)), gk = mix(1.0, 0.35 + 2.6 * gl * (1.0 - gl), uFilm);
  vec3 gr = vec3(hash(gl_FragCoord.xy + fract(uTime) * 61.0)) - 0.5;
  if (uFilm > 0.0) gr = mix(gr, vec3(gr.r, hash(gl_FragCoord.yx + fract(uTime) * 43.0) - 0.5, hash(gl_FragCoord.xy * 1.37 + fract(uTime) * 29.0) - 0.5), 0.35 * uFilm);
  c += gr * uGrain * gk + bg * uBgrain * 0.09 * kBlur;
  gl_FragColor = vec4(c, 1.0);
}`;

// The looks: a place's own grade. (Rapla's: the kart track in the woods on a low sun.)
export const LOOKS = {
  // (stronger since the afternoon of 14 Dec 2026, Martin after an hour with the first: "yes it already looks nicer! ...
  // can the effects be even made stronger?": the glow from 0.55 to 0.9 and beginning lower, 0.72 for 0.82, the curve
  // 0.4 for 0.3, the corners 0.6 for 0.42)
  rapla: { knee: 0.72, fogGrain: 0, fogCol: [0.88, 0.56, 0.71], glow: 0.9, spread: 0.7, curve: 0.4, sat: 1.08, green: 0.34, vig: 0.6, grain: 0.026, dark: [0.018, 0.006, 0.04], light: [1.03, 0.995, 0.955], sharp: 0.5, blur: 0.6, shaft: 0.8, lens: 0.5, mist: 0, dof: 0, lenstype: 0, btone: 0, bgrain: 0, bgsize: 1, droad: 2, dahead: 0.6, dside: 0.5 },
};

// renderer; samples: the picture's edge smoothing (the screen's own, 0 on phones); stretch: the canvas may be sharper
// than the frame drawn (phones; by how much is `up`, set as the graphics level changes, 1: the same)
// A picture built up over several frames (src/temporal.js) is as sharp as its canvas however large each frame of it is drawn: every frame sees other
// points between the pixels. So on a computer's canvas of more than this many megapixels a frame is drawn smaller than it (`builtK`), and what
// a pixel costs, most of a card's time everywhere, goes down by a fifth at 1080p and two fifths at 1440p (27 Dec 2026, Martin, now that Finland is
// live: "Make any change worth doing up to a 5% cost to the visual look"). `?framemp=N` another figure, 0 every frame as large as the canvas.
const FRAME_MP = +((typeof location !== 'undefined' && new URLSearchParams(location.search).get('framemp')) ?? 1.6);
// how many of the canvas's pixels across there are to one of the frame's: 1.11 at 1920 x 1080, 1.35 at 2560 x 1440, 1.5 at 4K. Held against the frame drawn whole, standing and moving, 1.25
// differs hardly more than two runs of the same view do, and 4 % of the finest detail goes.
export const builtK = (px, mp = FRAME_MP) => (mp > 0 && px > mp * 1e6 ? Math.min(px > 5e6 ? 1.5 : 1.35, (px / (mp * 1e6)) ** 0.4) : 1);
const BIG_FRAME = 2.6e6;          // pixels of the frame over which its edge smoothing is two samples (see fit)
// ?dofshow=1: the frame's distances as grey (white far), to see what the lens blur goes by
// The player's own car sharper where the frame is drawn smaller than the canvas (`builtK`): since that came it had a seventh less fine detail at 2560 x 1440 (Martin, 1 Jan
// 2027: "have perhaps any changes in the past week or so reduced car sharpness? ... i mean my own car"). More of the finish's sharpening on the car alone, all of it at 1.35 times
// smaller, none where the frame is whole; no pixel more is drawn. Not a phone. `?owncrisp=0` without, another figure to try one.
const OWN_CRISP = +((typeof location !== 'undefined' && new URLSearchParams(location.search).get('owncrisp')) || 0.5) * (typeof location !== 'undefined' && /[?&]owncrisp=0(&|$)/.test(location.search) ? 0 : 1);
const DOF_SHOW = typeof location !== 'undefined' && /[?&]dofshow=1/.test(location.search);
// ?fxaa=0: the finish smooths no edges (smoothEdge)
const FXAA = !(typeof location !== 'undefined' && /[?&]fxaa=0/.test(location.search));
const AA4 = typeof location !== 'undefined' && /[?&]aa4=1/.test(location.search);
// (?glowrest=0: the small pictures of what is bright drawn in every frame, whoever reads them)
const GLOW_REST = !(typeof location !== 'undefined' && /[?&]glowrest=0/.test(location.search));
const LIGHT_PASS = !(typeof location !== 'undefined' && /[?&]lightpass=0/.test(location.search));
export function createLook(renderer, { samples = 0, stretch = false, temporal = null, look: given = LOOKS.rapla, sunTint = null, rays = null, carAir = null, wet = null, lamps = null, carsLight = null, air = null, lean = false } = {}) {
  const look = { film: 0, fringe: 0, halo: 0, print: 0, ...given };
  let up = 1, shrink = 1, scale = 1, crispUp = 0;
  // Light passes the lens blur through: what is blended over the frame (the lamps' rays, the glows, haze sheets,
  // a decal) leaves the frame's alpha as the surface behind it wrote it, so the wood behind a lamp's ray blurs as the
  // wood beside it (he, 16 Dec 2026: "if light is falling, then it blocks the blur of the background"). Blending is
  // state, not a program: while the frame is drawn with the blur on, a blended material's own colour sum is given
  // with the alpha's factors 0 and 1, for that call only.
  // And with the blur off as well, but over a wet street, whose own alpha that is: nothing reads the alpha then, and a Mac's and an iPhone's card
  // makes each program anew for every way of blending. Since the blur goes with the speed (`blurAt`) every see-through thing in sight, fences, clouds,
  // mist, litter and painted lines, was made ready again in one frame as a car passed 110 km/h (29 Dec 2026, Martin's Mac on Ahvenisto's
  // rallycross: "abit hitchy"; 7 kinds at once in a flown lap).
  let kept = false;
  const st = renderer.state, setMat = st.setMaterial;
  st.setMaterial = function (m, cw) {
    if (ALPHA.own) return setMat.call(this, m, cw);      // (a stand-in for the car's look round, which draws without all this: src/firstdraw.js)
    if (WETA.value.x > 0 && m.blending === THREE.AdditiveBlending) {
      // (light laid over a wet street takes nothing of its mirror: the same alpha's factors, src/wetmirror.js)
      const s = m.blendSrc, d = m.blendDst, sa = m.blendSrcAlpha, da = m.blendDstAlpha, e = m.blendEquation, ea = m.blendEquationAlpha;
      m.blending = THREE.CustomBlending; m.blendEquation = m.blendEquationAlpha = THREE.AddEquation;
      m.blendSrc = m.premultipliedAlpha ? THREE.OneFactor : THREE.SrcAlphaFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
      try { return setMat.call(this, m, cw); } finally { m.blending = THREE.AdditiveBlending; m.blendSrc = s; m.blendDst = d; m.blendSrcAlpha = sa; m.blendDstAlpha = da; m.blendEquation = e; m.blendEquationAlpha = ea; }
    }
    if (!kept || !(m.transparent || m.blending === THREE.AdditiveBlending) || (m.blending !== THREE.NormalBlending && m.blending !== THREE.AdditiveBlending)) return setMat.call(this, m, cw);
    const b = m.blending, s = m.blendSrc, d = m.blendDst, sa = m.blendSrcAlpha, da = m.blendDstAlpha, e = m.blendEquation, ea = m.blendEquationAlpha;
    m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendEquationAlpha = THREE.AddEquation;
    m.blendSrc = m.premultipliedAlpha ? THREE.OneFactor : THREE.SrcAlphaFactor;
    m.blendDst = b === THREE.AdditiveBlending ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor;
    m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    // (a sign meant to be read, the track pills over a spawn, `userData.dofSharp`: it writes the car's own distance
    // where it covers, so it stands in focus whatever is behind it; Martin, 19 Dec 2026, of Rapla's KART and SUPERMOTO
    // pills blurred as the woods behind them: "Track pills take them out of the blur earlier". The blend's constant
    // alpha, state as the rest: no program)
    const ka = m.blendAlpha, sharp = m.userData.dofSharp;
    if (sharp) { m.blendSrcAlpha = THREE.ConstantAlphaFactor; m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor; m.blendAlpha = 1 - fin.uniforms.uFocus.value; }
    try { return setMat.call(this, m, cw); } finally { m.blending = b; m.blendSrc = s; m.blendDst = d; m.blendSrcAlpha = sa; m.blendDstAlpha = da; m.blendEquation = e; m.blendEquationAlpha = ea; if (sharp) m.blendAlpha = ka; }
  };
  const tri = new THREE.BufferGeometry();
  tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, 3, 0, -1, -1, 0, 3, -1, 0], 3));
  tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 2, 0, 0, 2, 0], 2));
  const cam = new THREE.Camera();
  const mat = (frag, uniforms, defines = {}) => new THREE.RawShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, defines, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  const mesh = new THREE.Mesh(tri, null);
  mesh.frustumCulled = false;
  const v2 = () => ({ value: new THREE.Vector2() });
  const bright = mat(BRIGHT, { tMap: { value: null }, uPx: v2(), uKnee: { value: look.knee } });
  const down = mat(DOWN, { tMap: { value: null }, uPx: v2() });
  const upM = mat(UP, { tMap: { value: null }, tBase: { value: null }, uPx: v2(), uSpread: { value: look.spread } });
  const lensM = mat(LENS, { tBright: { value: null }, tPrev: { value: null }, uSun: { value: new THREE.Vector3(0.5, 0.5, 0) }, uPace: { value: new THREE.Vector3(1, 0, 0) }, uShaft: { value: 0 }, uLone: { value: 0 } });
  const softM = mat(SOFT, { tMap: { value: null }, uPx: v2() });
  const lightM = LIGHT_PASS ? mat(LIGHT, { tGlow: { value: null }, tBright: { value: null }, tLens: { value: null }, uFlow: { value: new THREE.Vector4(0.5, 0.5, 0, 1) }, uKeep: { value: new THREE.Vector4(0.5, 0.5, 0, 0) }, uSun: { value: new THREE.Vector3(0.5, 0.5, 0) }, uShaft: { value: 0 }, uLens: { value: 0 }, uMist: { value: 0 }, ...(sunTint ? { uSunTint: { value: sunTint } } : {}) }, sunTint ? { SUN_TINT: '' } : {}) : null;
  let keepM = null, lightK = null, lightAt = 0;      // (that light kept over the frames: `kept` of src/rays/light.js)
  if (lightM && rays) {
    const newer = { glslVersion: THREE.GLSL3, vertexShader: VERT.replace(/\battribute\b/g, 'in').replace(/\bvarying\b/g, 'out') };
    if (!temporal) carAir = null;      // (their light on the road is that pass's, src/temporal.js: no beams over a dark road)
    Object.assign(lightM, { ...newer, fragmentShader: lightWith(rays, carAir) });
    Object.assign(lightM.uniforms, rays.uniforms);
    if (rays.kept) {
      keepM = mat(carAir ? rays.kept.frag.replace('void main() {', () => `${carAir.kept}void main() {`).replace('uRayWas * at;', 'lampWas(at, uRayWas * at);') : rays.kept.frag, rays.kept.uniforms);
      Object.assign(keepM, newer);
    }
    if (carAir) for (const m of [lightM, keepM]) if (m) Object.assign(m.uniforms, carAir.uniforms);
  }
  const fin = mat(FINISH, {
    tSoft: { value: null }, tSoft2: { value: null }, uDof: { value: 0 }, uFocus: { value: 0.1 }, uLenstype: { value: 0 }, uBtone: { value: 0 }, uBgrain: { value: 0 }, uBgsize: { value: 1 }, uDahead: { value: look.dahead ?? 0 }, uDside: { value: look.dside ?? 0 },
    tMap: { value: null }, tGlow: { value: null }, tBright: { value: null }, tLens: { value: null }, tLight: { value: null }, uLightPx: v2(), uPx: v2(),
    uSharp: { value: 0 }, uAA: { value: FXAA ? 1 : 0 }, uCrisp: { value: 0 }, uAir: { value: 0 }, tCorner: { value: null }, uTime: { value: 0 },
    uHalo: { value: look.halo }, uPrint: { value: look.print }, uFilm: { value: look.film }, uFringe: { value: look.fringe }, uGlow: { value: look.glow }, uCurve: { value: look.curve }, uSat: { value: look.sat }, uGreen: { value: look.green }, uVig: { value: look.vig }, uGrain: { value: look.grain },
    uDark: { value: new THREE.Vector3(...look.dark) }, uLight: { value: new THREE.Vector3(...look.light) },
    uFlow: { value: new THREE.Vector4(0.5, 0.5, 0, 1) }, uFlowSide: { value: 1 }, uKeep: { value: new THREE.Vector4(0.5, 0.5, 0, 0) },
    uSun: { value: new THREE.Vector3(0.5, 0.5, 0) }, uShaft: { value: 0 }, uLens: { value: 0 }, uMist: { value: 0 }, uFogGrain: { value: look.fogGrain || 0 }, uFogCol: { value: new THREE.Vector3(0.88, 0.56, 0.71) }, ...(sunTint ? { uSunTint: { value: sunTint } } : {}),
  }, { ...(DOF_SHOW ? { DOF_SHOW: '' } : {}), ...(LIGHT_PASS ? { LIGHT_SMALL: '' } : {}), ...(temporal ? { BUILT_UP: '' } : {}), ...(temporal && !stretch && OWN_CRISP > 0 ? { OWN_CRISP: '' } : {}), ...(sunTint ? { SUN_TINT: '' } : {}), ...(rays ? { SUN_RAYS: '' } : {}) });
  if (temporal && !stretch) Object.assign(fin.uniforms, { tOwn: { value: null }, uOwn: { value: 0 }, uOwnPx: { value: new THREE.Vector2() }, uOwnIn: { value: temporal.own.at }, uOwnTo: { value: temporal.own.to }, uOwnLo: { value: temporal.own.lo }, uOwnHi: { value: temporal.own.hi }, uOwnRoad: { value: temporal.own.road } });
  let ownCrisp = OWN_CRISP, whole = 0;
  if (rays) fin.uniforms.uLit = { value: 0 };
  // The finish of the bottom rungs, where nothing of the glow is drawn: the grade, the light added and the stretch alone, the rest left out of the program (28 Dec 2026, "a light rich
  // page for office laptops"). The same values, the same picture: what it leaves out is at 0 there. Made with the others, behind the first bar
  const leanM = lean ? mat(FINISH, fin.uniforms, { ...fin.defines, LEAN: '' }) : null;

  // the frame's own picture (see the top: marked so that three.js draws into it as to the screen)
  // (its depths are of no use once the frame is drawn: not kept, see `spent` below)
  const frame = new THREE.WebGLRenderTarget(4, 4, { samples, depthBuffer: true, stencilBuffer: false, resolveDepthBuffer: false, storeMultisampledDepthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  frame.isXRRenderTarget = true;
  frame.texture.colorSpace = renderer.outputColorSpace;
  // (its bytes are the screen's own values, kept as they are. Said outright, because three.js would otherwise make the
  // picture an sRGB one and its smoothed buffer a plain one, and the graphics card refuses to resolve the one into the
  // other: with edge smoothing on, which every desktop with a graphics card has, the frame stayed black. Martin, 14 Dec
  // 2026: "whoopsie, black screen". The test machine draws in software and has no edge smoothing: ?aatest gives it some.)
  frame.texture.internalFormat = 'RGBA8';
  // (built up over several frames, src/temporal.js: the frame's depths are kept, in a picture, to say where each point stood)
  // (and the sun's rays stop at what stands there)
  if (temporal || rays || wet) { frame.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); frame.resolveDepthBuffer = true; }
  const small = (n) => Array.from({ length: n }, () => new THREE.WebGLRenderTarget(2, 2, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  const dn = small(3), upT = small(2), soft = small(2), lightT = small(1)[0];   // (soft: the lens blur's quarter and eighth)          // a quarter, an eighth, a sixteenth; and the way back to a quarter
  // (the kept light: two pictures taken in turn, in half floats where the card can draw into them, for a tenth of a frame is under a step of eight bits)
  const half = !!keepM && (renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float'));
  if (keepM) lightK = [0, 1].map(() => new THREE.WebGLRenderTarget(2, 2, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, type: half ? THREE.HalfFloatType : THREE.UnsignedByteType }));
  // (the lens's one pixel, written from the one into the other in turn)
  const lensT = [0, 1].map(() => new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }));
  let lensAt = 0, lensWhen = 0, lensOn = true;
  const buf = new THREE.Vector2();
  let w = 0, h = 0;
  function fit() {
    renderer.getDrawingBufferSize(buf);
    temporal?.size(buf.x, buf.y);
    // (a phone's canvas is stretched already, `up`; what the steps of the sharpness take off comes on top, half the canvas's width at the least by the two)
    const s = up * shrink / scale, k = temporal?.on && !stretch ? Math.max(s, Math.min(2, s * (1 + (builtK(buf.x * buf.y) - 1) * (1 - whole)))) : s, fw = Math.max(4, Math.round(buf.x / k)), fh = Math.max(4, Math.round(buf.y / k));
    if (fw === w && fh === h) return;
    w = fw; h = fh;
    // (a big frame takes two samples of edge smoothing, not four: at 2560 x 1440 the four held 117 MB on the card and
    // every frame read all of it back to bring them together, for edges whose steps are a pixel of a fine screen;
    // ?aa4=1 keeps four. Set before setSize, which makes the buffers anew when the size changes)
    const want = w * h > BIG_FRAME && !AA4 ? Math.min(2, samples) : samples;
    if (frame.samples !== want) { frame.samples = want; unsize(frame); }
    sizeTo(frame, w, h);
    dn.forEach((t, i) => sizeTo(t, Math.max(2, w >> (i + 2)), Math.max(2, h >> (i + 2))));
    upT.forEach((t, i) => sizeTo(t, dn[i].width, dn[i].height));
    soft.forEach((t, i) => sizeTo(t, dn[i].width, dn[i].height));
    sizeTo(lightT, dn[0].width, dn[0].height);
    if (lightK) { for (const k of lightK) sizeTo(k, dn[0].width, dn[0].height); rays.kept.cut(); }
  }
  // The scene as it is, where the finish could not be made or is switched off: the canvas has no depths of its own under the finish, so the scene goes into the frame's picture, copied whole
  function bare(scene, camera) {
    if (renderer.getRenderTarget() || gl.getContextAttributes()?.depth) { renderer.render(scene, camera); return; }
    fit();
    try { renderer.setRenderTarget(frame); renderer.render(scene, camera); } finally { renderer.setRenderTarget(null); }
    const st = renderer.state;
    st.bindFramebuffer(gl.READ_FRAMEBUFFER, renderer.properties.get(frame).__webglFramebuffer); st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, buf.x, buf.y, gl.COLOR_BUFFER_BIT, gl.LINEAR);
    st.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
  }
  function pass(m, target, over = false) {      // (over: laid on what the picture has, not in its place)
    mesh.material = m;
    renderer.setRenderTarget(target);
    const clears = renderer.autoClear;
    if (over) renderer.autoClear = false;
    try { renderer.render(mesh, cam); } finally { renderer.autoClear = clears; }
  }
  // The frame's depths are thrown away when the frame is drawn. A phone's card draws a picture in tiles and writes each
  // tile's colours and depths back to memory when another picture is drawn into next: said so, the depths are not
  // written. (Without edge smoothing only: with it three.js says the same as it brings the samples together.)
  const gl = renderer.getContext(), DEPTH = [gl.DEPTH_ATTACHMENT];
  // (the clouds' pass, src/cloudvol.js, given by the page with `clouds`: drawn before the scene, which has its sheet)
  let clouds = null;
  const spent = () => { if (!samples && !temporal && !rays && !wet && gl.invalidateFramebuffer) try { gl.invalidateFramebuffer(gl.FRAMEBUFFER, DEPTH); } catch { /* the depths are kept: no harm */ } };
  let on = true, glow = true, t = 0, aa = FXAA;
  // Is the lens blur on? With the glow's rungs; and not on a wet street that has no mirror of its own (a phone, the lower rungs): the frame's
  // alpha says there how wet the stones are, by which the lamps' streaks are laid, and only that mirror's last pass can put the distances
  // in its place (src/wetmirror.js). The lamps on the stones stay, the blur gives way (28 Dec 2026, Riga's look with a little of it).
  let warming = false;
  // (how much of the lens blur there is at this speed, `blurAt`; when the camera last had the sun before it, ms)
  let dofK = 1, sunWhen = 0;
  let tele = 0;                    // (a long lens's own blur, in the look's place while it is over 0: the drone's, src/drone.js)
  const blurs = () => glow && (look.dof * dofK > 0.01 || tele > 0.01) && (warming || !wet || !(wet.rain > 0) || (wet.active && !!temporal?.on));
  const api = {
    get on() { return on; }, set on(v) { on = !!v; },
    // the glow follows the graphics level (applyFx in main.js): without it the finish is its one pass over the screen
    get glow() { return glow; }, set glow(v) { glow = !!v; },
    // the look's own values as they stand (the trial's sliders read them: src/tune.js)
    get values() { return look; },
    // The streaks of speed for this frame: (ex, ey) the point the picture streams out of and (kx, ky, kw, kh) the car's
    // middle and half sizes, all across the frame from 0 to 1 (y up); len how fast, 0 to about 2 (1: 100 km/h);
    // aspect the screen's width over its height. Their strength is the look's `blur`, and they follow the glow's rungs.
    get flowing() { return fin.uniforms.uFlow.value.z; },
    get rays() { return rays ? rays.uniforms.uRayK.value.x : 0; },      // (how strong the sun's rays through the crowns are in the light pass now; 0: none)
    get carAir() { return rays && carAir ? carAir.uniforms.uLampAir.value : 0; },      // (and the light of the cars' lamps in the air)
    flow(ex, ey, len, aspect, kx, ky, kw, kh) {
      fin.uniforms.uFlow.value.set(ex, ey, glow ? len * (look.blur || 0) * 0.034 : 0, aspect);
      // (the sides' extra: none to some 50 km/h, 1.9 times at 100 and 2.4 from about 130)
      fin.uniforms.uFlowSide.value = 1 + 1.4 * Math.min(1, Math.max(0, (len - 0.35) / 1.0));
      fin.uniforms.uKeep.value.set(kx, ky, kw, kh);
    },
    // The sun for this frame: where it is across the frame (0 to 1, y up; it may lie outside) and how much the camera
    // faces it (0: not at all, no shafts). The shafts' strength is the look's `shaft`, the lens's streak `lens`; both
    // are read from the glow's picture and go with it.
    // The lens blur's focus for this frame: how far the car's middle is from the camera (m, along its view)
    // tele: a long lens's blur (0 none, about 1): then everything before and behind that distance is soft by how many times nearer or farther it
    // stands, the ground as the rest, and nothing is kept sharper for being road or before the car
    focus(d, t = 0) { tele = t; DOF.y = t > 0.01 ? Math.max(8, d) : 40; fin.uniforms.uFocus.value = d / (d + DOF.y); DOF.w = d; },
    sun(x, y, facing) { fin.uniforms.uSun.value.set(x, y, facing); lensM.uniforms.uSun.value.set(x, y, facing); },
    get facing() { return fin.uniforms.uSun.value.z; },
    // the share of the look's lens blur that is drawn (1: all of it): none at speed, where everything at the edges streaks already, and with none its two small pictures and every read of them go (fastPut in src/main.js)
    get blurAt() { return dofK; }, set blurAt(v) { dofK = v; },
    // the lens's pixel as it stands: [shut, its aim, the disc's openness], 0 to 255 (tests only: reads back from the card)
    lensRead() { const px = new Uint8Array(4); renderer.readRenderTargetPixels(lensT[lensAt], 0, 0, 1, 1, px); return [px[0], px[1], px[2], px[3]]; },
    // the edges smoothed in the finish (smoothEdge; ?fxaa=0 starts without): __game.look.aa = false to compare
    get aa() { return aa; }, set aa(v) { aa = !!v; },
    // the picture built up over several frames (null: not on this page), and it off and on again to compare
    temporal, get taa() { return !!temporal?.on; }, set taa(v) { if (temporal) temporal.on = v; },
    get up() { return up; }, set up(v) { up = stretch && v > 1 ? v : 1; },
    // more of the built-up picture's sharpening where the canvas itself is smaller than the screen and the browser stretches it (a computer's
    // low rungs, `canvasDpr` in src/main.js): the four reads it takes are paid for already
    get crispUp() { return crispUp; }, set crispUp(v) { crispUp = v > 0 ? Math.min(2, v) : 0; },
    // how much of the way the frame is drawn from `builtK`'s size to the canvas's own (src/wholeframe.js; 1: whole)
    get whole() { return whole; }, set whole(v) { whole = Math.min(1, Math.max(0, v || 0)); },
    // the own car's sharpening, to compare (OWN_CRISP; 0: none)
    get ownCrisp() { return ownCrisp; }, set ownCrisp(v) { ownCrisp = v > 0 ? Math.min(2, v) : 0; },
    // the frame drawn that much less sharp than the canvas on any device, the finish stretching it: what holds the
    // screen's refresh on a card at its limit (src/hold.js; 1: as sharp as the canvas, 1.5 at most). The frame's
    // picture and the glow's are made anew at the next frame, so this changes seldom.
    get shrink() { return shrink; }, set shrink(v) { shrink = v > 1 ? Math.min(1.5, v) : 1; },
    // the frame's sharpness in small steps beside that (src/dynres.js: 0.7 to 1 of the width, where the card's pixels are
    // the limit), as the hold's, stretched by the finish
    get scale() { return scale; }, set scale(v) { scale = v < 1 ? Math.max(0.5, v) : 1; },
    // how many rows of pixels the last frame was drawn with (0: none yet)
    get rows() { return h; },
    // how much the frame is stretched to the screen now (1: not)
    get stretched() { return up * shrink / scale; },
    frame,
    // the light added (tests): as this frame has it, and as it is kept (null: not on this page)
    light: { now: lightT, get kept() { return keepM ? lightK[lightAt] : null; } },
    // The clouds' pass (src/cloudvol.js), given once
    get clouds() { return clouds; },
    set clouds(c) { if (!clouds && c) clouds = c; },
    // what the scene's own drawing is drawn into this frame (the smoke's point sizes go by its height)
    get height() { return h; },
    // the uniforms by name, for trying a grade in the console: __game.look.set({ glow: 0.8 })
    set(o) {
      for (const [k, v] of Object.entries(o)) {
        if (!(k in look)) continue;
        look[k] = v;
        const u = k === 'knee' ? bright.uniforms.uKnee : k === 'spread' ? upM.uniforms.uSpread : fin.uniforms['u' + k[0].toUpperCase() + k.slice(1)];
        if (!u) continue;
        if (Array.isArray(v)) u.value.fromArray(v); else u.value = v;
      }
    },
    // one frame: the scene into the picture, the picture onto the screen
    render(scene, camera) {
      if (!on) { bare(scene, camera); return; }
      fit();
      const was = renderer.getRenderTarget(), info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate;
      // (the lens blur: on with the glow's rungs, as the streaks are; the distances are written while the frame is drawn)
      // (over a wet street the frame's alpha is the water's until its mirror is laid, which then puts the distances there: src/wetmirror.js)
      const dof = blurs(), soaked = dof && !!wet && wet.active && !!temporal?.on;
      DOF.x = dof && !soaked ? 1 : 0; DOF.z = tele > 0.01 ? 1 : 1 + Math.max(0, look.droad ?? 2);
      const clearA = renderer.getClearAlpha(), clear0 = DOF.x > 0;
      if (clear0) renderer.setClearAlpha(0);
      // (the clouds' small picture first: the scene's own sheet lays it in, shown for this drawing alone)
      const cl = clouds && clouds.on && clouds.ready;
      if (cl) {
        info.autoReset = false; renderer.shadowMap.autoUpdate = false;
        try { camera.updateMatrixWorld(); clouds.frame(camera, scene.fog); clouds.draw(w, h, pass); clouds.sheet.visible = true; }
        finally { info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; }
      }
      const built = temporal?.on;
      renderer.setRenderTarget(frame);
      if (built) temporal.begin(camera, w, h);
      // (a wet street: the ground writes how wet it is into the frame's alpha, src/wetmirror.js; where no such mirror is, the lens blur has that alpha for itself)
      const damp = !!wet && !DOF.x && wet.rain > 0, mirror = damp && wet.active;
      WETA.value.set(damp ? 1 : 0, mirror ? 1 : 0); kept = !damp;
      stepPut(camera, h);
      try { renderer.render(scene, camera); } finally { stepPut(); WETA.value.set(0, 0); kept = false; if (built) temporal.end(camera); DOF.x = 0; if (clear0) renderer.setClearAlpha(clearA); if (clouds) clouds.sheet.visible = false; }
      spent();
      // (the passes: counted with the frame's own pieces, and no shadow pass of their own)
      info.autoReset = false; renderer.shadowMap.autoUpdate = false;
      try {
        if (lamps && built) { if (lamps.active) lamps.draw(frame, camera, pass, w, h, temporal); else temporal.lamplight(null); }      // (the street lamps' light through the trees: src/lamplight.js)
        if (carsLight && built) carsLight.draw(frame, camera, pass, w, h, temporal);      // (what the cars' lamps light, where it goes on from there: src/cars/worldlamps.js)
        if (mirror) wet.draw(frame, camera, pass, w, h, performance.now(), soaked ? { y: DOF.y, road: Math.min(0.15, 0.04 * (DOF.z - 1)) } : null, temporal?.movers, carsLight?.light);
        const seen = air?.active ? air.draw(frame, camera, pass, w, h) : frame;      // (with the damp air of a street over all of it: src/streetair.js)
        if (built) temporal.soak = mirror ? 0.17 * wet.streak : 0;
        const done = built ? temporal.resolve(seen, camera, pass) : seen.texture;
        let from = dn[dn.length - 1];
        // (the glow's passes only while something reads them: the glow, the sun's shafts, the lens's streak, the fog's
        // light round the sun and the lens's shutting all read their pictures; with all of those at 0 the passes are
        // left out, not only their light; Martin, 20 Dec 2026: "which are the sliders for glow? let me try perhaps
        // with them off")
        // (and where only the sun's light reads them, the shafts and the fog round it, as in Estonia's cities and Riga: not while the camera looks away from
        // the sun, 28 Dec 2026, once the lens has had the 3 s to open again: seven small passes a frame for nothing on most of a round; `?glowrest=0`)
        const others = (look.glow || 0) > 0 || (look.lens || 0) > 0 || (look.halo || 0) > 0, sunny = fin.uniforms.uSun.value.z > 0, tNow = performance.now();
        if (sunny || warming) sunWhen = tNow;
        const passes = glow && (others || (((look.shaft || 0) > 0 || (look.mist || 0) > 0) && (!GLOW_REST || tNow - sunWhen < 3000)));
        lensM.uniforms.uLone.value = others || !GLOW_REST ? 0 : 1;
        if (passes) {
          bright.uniforms.tMap.value = done; bright.uniforms.uPx.value.set(1 / w, 1 / h);
          pass(bright, dn[0]);
          for (let i = 1; i < dn.length; i++) { down.uniforms.tMap.value = dn[i - 1].texture; down.uniforms.uPx.value.set(1 / dn[i - 1].width, 1 / dn[i - 1].height); pass(down, dn[i]); }
          for (let i = upT.length - 1; i >= 0; i--) {
            upM.uniforms.tMap.value = from.texture; upM.uniforms.tBase.value = dn[i].texture; upM.uniforms.uPx.value.set(1 / from.width, 1 / from.height);
            pass(upM, upT[i]); from = upT[i];
          }
        }
        if (!passes && lensOn) {
          // (the lens's pixel set back to open, nothing shut, once: it stays as it stood while nothing writes it)
          const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
          renderer.setClearColor(0x000000, 0);
          for (const t of lensT) { renderer.setRenderTarget(t); renderer.clear(true, false, false); }
          renderer.setClearColor(cc, ca);
        }
        lensOn = passes;
        if (passes) {
          const now = performance.now(), dt = Math.min(0.1, Math.max(0.004, (now - lensWhen) / 1000));
          lensWhen = now;
          lensM.uniforms.tBright.value = dn[1].texture; lensM.uniforms.tPrev.value = lensT[lensAt].texture;
          lensM.uniforms.uPace.value.set(fin.uniforms.uFlow.value.w, Math.max(1.2 / 255, dt / 1.6), Math.max(1.2 / 255, dt / 2.5));
          lensM.uniforms.uShaft.value = (look.shaft || 0) * (1 + 4 * (look.mist || 0));
          lensAt = 1 - lensAt;
          pass(lensM, lensT[lensAt]);
        }
        if (dof) {
          softM.uniforms.tMap.value = done; softM.uniforms.uPx.value.set(1 / w, 1 / h);
          pass(softM, soft[0]);
          softM.uniforms.tMap.value = soft[0].texture; softM.uniforms.uPx.value.set(1 / soft[0].width, 1 / soft[0].height);
          pass(softM, soft[1]);
        }
        fin.uniforms.tSoft.value = soft[0].texture; fin.uniforms.tSoft2.value = soft[1].texture;
        fin.uniforms.uDof.value = dof || DOF_SHOW ? tele > 0.01 ? tele : (look.dof || 0) * dofK : 0;
        // (the blur's grain is as strong as the blur, and a long lens blurs several times as much as a look does: the grain stays what the look's own blur has;
        // Martin, 30 Dec 2026, of the drone's: "when i zoom in the grsain of the blur gets really big, can this perhaps be kept similar")
        fin.uniforms.uBgrain.value = (look.bgrain || 0) * (tele > 0.01 ? Math.min(1, (look.dof || 0) / tele) : 1);
        fin.uniforms.uDahead.value = tele > 0.01 ? 0 : look.dahead ?? 0; fin.uniforms.uDside.value = tele > 0.01 ? 0 : look.dside ?? 0;
        fin.uniforms.tLens.value = lensT[lensAt].texture;
        fin.uniforms.tMap.value = done; fin.uniforms.tGlow.value = from.texture; fin.uniforms.tBright.value = dn[1].texture;
        if (built) fin.uniforms.uPx.value.set(1 / buf.x, 1 / buf.y); else fin.uniforms.uPx.value.set(1 / w, 1 / h);
        fin.uniforms.uAA.value = aa && !built && !(leanM && !glow) ? 1 : 0; fin.uniforms.uCrisp.value = built ? (look.crisp ?? 0.35) + crispUp : 0;
        if (fin.uniforms.uOwn) { fin.uniforms.tOwn.value = built ? frame.depthTexture : null; fin.uniforms.uOwnPx.value.set(1.5 / w, 1.5 / h); fin.uniforms.uOwn.value = built && temporal.own.seen ? ownCrisp * Math.min(1, Math.max(0, (buf.x / w - 1) / 0.35)) : 0; }
        fin.uniforms.uAir.value = built && glow ? temporal.air : 0; fin.uniforms.tCorner.value = built && temporal.air > 0 ? temporal.corner.texture : null;
        fin.uniforms.uGlow.value = passes ? look.glow : 0;
        fin.uniforms.uShaft.value = passes ? look.shaft || 0 : 0; fin.uniforms.uLens.value = glow ? look.lens || 0 : 0; fin.uniforms.uMist.value = passes ? look.mist || 0 : 0;
        // (the light added, worked out small: only while there is some to add)
        // (the rays through the crowns on every level: they read nothing of the glow's. The cars' lamps in a picture built up, as their light on the road is)
        const cars = built && api.carAir > 0;
        if (rays) { rays.uniforms.tDepth.value = frame.depthTexture; if (cars) { rays.eye(camera); carAir.put(camera); } else if (carAir) carAir.uniforms.uLampAir.value = 0; }
        const lit = !!lightM && ((glow && fin.uniforms.uShaft.value + fin.uniforms.uLens.value + fin.uniforms.uMist.value > 0) || rays?.uniforms.uRayK.value.x > 0 || cars);
        if (rays) fin.uniforms.uLit.value = lit ? 1 : 0;
        if (lit) {
          const L = lightM.uniforms, F = fin.uniforms;
          L.tGlow.value = from.texture; L.tBright.value = dn[1].texture; L.tLens.value = lensT[lensAt].texture;
          L.uFlow.value.copy(F.uFlow.value); L.uKeep.value.copy(F.uKeep.value); L.uSun.value.copy(F.uSun.value);
          L.uShaft.value = F.uShaft.value; L.uLens.value = F.uLens.value; L.uMist.value = F.uMist.value;
          if (keepM) rays.kept.next(camera, built, !half);
          pass(lightM, lightT);
          if (keepM) { const K = keepM.uniforms; K.tRaw.value = lightT.texture; K.tWas.value = lightK[lightAt].texture; lightAt = 1 - lightAt; pass(keepM, lightK[lightAt]); }
        } else if (keepM) rays.kept.cut();
        fin.uniforms.tLight.value = (keepM ? lightK[lightAt] : lightT).texture; fin.uniforms.uLightPx.value.set(1 / lightT.width, 1 / lightT.height);
        fin.uniforms.uSharp.value = !built && up * shrink / scale > 1.001 ? Math.max(0.001, look.sharp ?? 0.5) : 0;
        fin.uniforms.uTime.value = (t = (t + 0.618) % 64);
        pass(leanM && !glow ? leanM : fin, was);
      } finally { info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.setRenderTarget(was); }
    },
    // The scene as another camera sees it, into the canvas's bottom left corner, `cw` by `ch` of its pixels (the drag strip's photo at the line, which copies it out before the frame is drawn over it):
    // through the frame's picture too, for the canvas has no depths of its own
    corner(scene, camera, cw, ch) {
      fit();
      const k = Math.min(1, w / cw, h / ch), fw = Math.max(1, Math.round(cw * k)), fh = Math.max(1, Math.round(ch * k)), st = renderer.state;
      frame.viewport.set(0, 0, fw, fh); frame.scissor.set(0, 0, fw, fh); frame.scissorTest = true;
      try { renderer.setRenderTarget(frame); renderer.render(scene, camera); } finally {
        frame.viewport.set(0, 0, w, h); frame.scissor.set(0, 0, w, h); frame.scissorTest = false;
        renderer.setRenderTarget(null);
      }
      st.bindFramebuffer(gl.READ_FRAMEBUFFER, renderer.properties.get(frame).__webglFramebuffer); st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
      gl.blitFramebuffer(0, 0, fw, fh, 0, 0, cw, ch, gl.COLOR_BUFFER_BIT, gl.LINEAR);
      st.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
    },
    // the scene drawn into the frame's own picture by another camera, no passes after it (main.js drawRound)
    drawOnly(scene, camera) {
      if (!on) { bare(scene, camera); return; }
      fit();
      const was = renderer.getRenderTarget(), dof = blurs();
      DOF.x = dof ? 1 : 0;
      const clearA = renderer.getClearAlpha();
      if (dof) renderer.setClearAlpha(0);
      renderer.setRenderTarget(frame);
      kept = dof || !(wet && wet.rain > 0);
      try { renderer.render(scene, camera); } finally { DOF.x = 0; kept = false; if (dof) renderer.setClearAlpha(clearA); renderer.setRenderTarget(was); }
    },
    // the passes' programs made ready ahead (at start-up, nobody driving): a frame of nothing through all of them
    warm() {
      const s = new THREE.Scene(), was = on, glowed = glow;
      const dof = look.dof, lens = look.lens, shade = temporal?.shade, blurK = dofK;
      dofK = 1;
      if (temporal) temporal.shade = 1;
      on = glow = warming = true; look.dof = 1; look.lens = lens || 1;
      const cOn = clouds ? clouds.on : false, wOn = wet?.on, rain = wet?.rain;
      if (wet) { wet.on = true; wet.rain = 1; }
      if (air) air.warming = true;
      if (lamps) lamps.warm = true;
      if (carsLight) carsLight.warm = true;
      if (clouds) { clouds.on = true; clouds.warming = true; }
      try { api.render(s, cam); if (wet) { look.dof = 0; api.render(s, cam); } if (leanM) { glow = false; api.render(s, cam); } } catch (err) { console.warn(err); on = false; return false; } finally { warming = false; dofK = blurK; look.dof = dof; look.lens = lens; if (temporal) temporal.shade = shade; if (wet) { wet.on = wOn; wet.rain = rain; } if (air) air.warming = false; if (lamps) lamps.warm = false; if (carsLight) carsLight.warm = false; if (clouds) { clouds.on = cOn; clouds.warming = false; } }
      on = was; glow = glowed;
      return true;
    },
  };
  return api;
}
