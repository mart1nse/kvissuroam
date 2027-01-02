// The car's paint and glass show the place it drives through (Martin, 14 Dec 2026, of the browser demo whose look went
// to Rapla: "noticed also that the car has reflections too. however they are made to update with lower fps than the
// actual world"). Until now every car mirrored the sky alone: one picture of it all round, made once at start
// (createEnvironment in src/world/sky.js) with a dark floor under it. Here that picture is kept up as the car goes: the
// trees, the track and what stands along it, the other cars, as they are seen from the car, a few times a second.
//
// How, and what keeps it light:
//  - A look round from the car: five square pictures of 512 pixels a side (right, left, up, behind, ahead; straight
//    down is the car's own shade, the old dark floor), ONE of them a frame, drawn after the frame itself. Each is the
//    scene drawn once more, small and thinned out (`round` in main.js: every tree as its flat far picture, only the
//    sharp ground near the car, nothing that is only worth drawing from near, no shadow pass of its own), so a look
//    is a few dozen pieces and well under a tenth of the frame's triangles.
//  - Those pictures are marked as the frame's own is in src/look.js (isXRRenderTarget): three.js draws into them with
//    the very programs made ready for the screen. A plain picture would give every material a second program at its
//    first drawing there, a hitch each while somebody drives.
//  - So what is in them is what the screen would show: tone mapped, in the screen's steps. Two more frames turn the
//    five back into light (the screen's curve undone, exactly: three.js's own figures run backwards) and write it
//    into the levels of the environment the materials read, sharp for glass and clear coat, blurred for duller
//    paint: the look round's own smaller copies and a ring of nine reads, where three.js's own way of blurring an
//    environment (hundreds of reads a pixel) is for once at start, not for every sixth frame.
//  - The sky is not drawn in a look round: where nothing was drawn the sky's own picture shows through, with its sun
//    as bright as it was (a sky drawn for the screen has no more light in it than white).
//  - The environment the scene is given never changes hands: it is the one picture `texture` from start to end, of
//    the kind, size and levels three.js makes itself, so no material's program knows the difference; with the
//    reflections off it simply holds the sky's again. Its last level, the one all the scene's soft light comes from
//    (every material's, the ground's and the houses' too), is the sky's own and is never written again.
//  - A round is a quarter of a second (a sixth on a phone) and the paint fades from one to the next (ENV_FADE below).
//  - No frame of the round is heavier than the others: each does ONE small thing, a look, or a look turned to light, or a few
//    of the blurred levels (`STEPS` below, 26 Dec 2026), written into a hidden picture that then takes the environment's
//    place (`stage`, 15 Dec: no frame writes into the picture the frame reads). ?mirrorapart=0 the round of 15 Dec, six
//    heavier frames; ?mirrorspread=0 every level written in the sixth frame, into the environment itself.
//    The look is taken from where the car will be when it shows.
// Desktops on the graphics levels with the full shadow only (`applyFx` in main.js); ?reflect=0 without.
import { shadowRead } from './shadowread.js';
import * as THREE from 'three';
import { TREE_PIC, TREE_SHADE_DECL, TREE_SHADE_OPEN, treeShadeUniforms } from './world/treeshade.js';
import { createTurn } from './buildroom.js';
import { noDepths } from './nodepths.js';
import { LIVE_SKY, LIVE_SKY_GLSL } from './north/shared.js';

const FACES = [0, 1, 2, 4, 5];          // three.js's order: +x, -x, +y, -y, +z, -z; not the one straight down
const ALL = [0, 1, 2, 3, 4, 5];
// For each level written (0 the sharpest; the last is never written): the look round's copy read for it, and the ring
// of reads round each direction (radians). A level stands for the roughness three.js reads it at (1 - sqrt(1 - level /
// last)), whose spread of light is about 0.7 x roughness squared either way, and the copy read is the one whose pixels
// are about that wide. The first two levels are the look round and its half-size copy as they are, no ring: a car's
// clear coat (roughness 0.05) reads between those two, and it is to be as sharp as the picture is (Martin, 14 Dec
// 2026, of the first reflections: "i feel perhaps that there is a matte/blurred element currently to it ... increase
// the clearness of the mirroring to look like more pristine surface").
function levelsFor(size, last) {
  const read = [], ring = [];
  for (let lod = 0; lod < last; lod++) {
    const r = 1 - Math.sqrt(1 - lod / last), spread = lod < 2 ? 0 : 0.7 * r * r;
    ring.push(spread);
    read.push(lod < 2 ? lod : Math.max(lod, Math.min(Math.log2(size), Math.round(Math.log2(spread * 0.8 / (Math.PI / 2 / size))))));
  }
  return { read, ring };
}

const FILTER = /* glsl */ `
varying vec3 vWorldDirection;
uniform samplerCube tWorld;   // the look round as drawn for the screen, with its smaller copies
uniform samplerCube tSky;     // the sky's own environment, its levels blurred already
uniform float uLod;           // the level written
uniform float uRead;          // the look round's copy to read
uniform float uRing;          // the ring of reads (radians; 0: one read)
uniform float uGain;          // light for one of the screen's curve undone (0.6 / exposure, as three.js scales it)
uniform float uOn;            // 0: the sky alone
uniform float uMirror;        // how much of it all the paint is given (1: as much light as is there)
uniform float uRidge;         // the mirror off: a made-up line of woods along the horizon, how much of it (0 none)
#ifdef LIVE
// (the sky as it stands now, under Finland's northern lights: src/north/shared.js. Its curtains move over the car's paint, where the sky's own
// environment holds the second the page began)
uniform float uLive;          // the copy of it read for this level
${LIVE_SKY_GLSL}
#endif
#ifdef EVEN
uniform float uEven;          // 1: the look itself written again with its stepped edges evened (calmed, below)
#endif
// What was drawn for the screen, back to light. Drawn over nothing, so a colour comes times its own cover; in the
// screen's steps (sRGB); through three.js's tone curve (ACESFilmicToneMapping: its two matrices turned round, its fit
// solved for what went in). A full white would be endless light: held at 0.97, five times a white wall in the sun.
vec3 light(vec4 t) {
  vec3 c = clamp(t.rgb / max(t.a, 0.004), 0.0, 1.0);
  c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
  const mat3 OUT_INV = mat3(0.643038, 0.059269, 0.005962, 0.311187, 0.931436, 0.063929, 0.045775, 0.009295, 0.930118);
  const mat3 IN_INV = mat3(1.764741, -0.147028, -0.036337, -0.675778, 1.160252, -0.162436, -0.088963, -0.013224, 1.198773);
  vec3 y = clamp(OUT_INV * c, 0.0, 0.97);
  vec3 A = 0.983729 * y - 1.0, B = 0.432951 * y - 0.0245786, C = 0.238081 * y + 0.000090537;
  vec3 v = (-B - sqrt(max(B * B - 4.0 * A * C, 0.0))) / (2.0 * A);
  return max(IN_INV * v, 0.0) * uGain;
}
#ifdef EVEN
// A look is drawn with no edge smoothing, and a flat boot lid or rear window shows one of its pixels some ten of the screen's
// wide: a straight thing that crosses the picture aslant (the start gantry's light tubes over a car at the line) came out
// as a saw's teeth (Martin, 23 Dec 2026, of the Murcielago's lid: "anything to be doen with this sawtooth ligth mirror?").
// So a pixel with an edge by it is averaged ALONG that edge, four pixels each way: the steps run into one line. Hardly
// across it (0.4 of a pixel, the reads taken to one side and the other in turn, and none where the edge runs with the pixels
// and has no steps), so the mirror stays as sharp as it was. Which way the edge runs comes from the eight reads round the
// pixel (their differences squared and added up, so a thin line's two sides do not cancel), of the brightness and of the
// cover (the sky is not in the picture, only a hole). Where the first four reads differ by nothing it stops there, and
// where no one way leads, the leaves of a crown, the picture stays as drawn. The average is of the squares: the screen's own
// figures left a bright tube beaded, light itself (five times a white wall) left the teeth in its faint outer edge. All of it
// in the round's own small writes: the paint's program, which every pixel of a car runs, is what it was.
// And a pixel counts by its cover (2 Jan 2027, Martin, of the clouds in a boot lid: "check also the edges of the clouds, they seem a bit off"):
// the picture's colour comes times its cover, and squared without regard to that, an edge before the sky, half of it a hole, came
// out 1.4 times too bright, which the tone curve turned round makes a white: white crumbs along every cloud and crown.
vec4 squared(vec4 t) { return vec4(t.rgb * t.rgb / max(t.a, 0.004), t.a); }
vec2 mark(vec4 t) { return vec2(dot(t.rgb, vec3(0.3, 0.59, 0.11)), t.a); }
vec4 evened(vec3 d) {
  vec4 t = textureLod(tWorld, d, uRead);
  vec3 m = abs(d);
  float k = max(m.x, max(m.y, m.z)), px = 2.0 / float(textureSize(tWorld, 0).x);
  vec3 p = d / k, a = m.x >= k ? vec3(0.0, px, 0.0) : vec3(px, 0.0, 0.0), b = m.z >= k ? vec3(0.0, px, 0.0) : vec3(0.0, 0.0, px);
  vec2 c = mark(t);
  vec2 c00 = mark(textureLod(tWorld, p - (a + b) * 1.25, uRead)), c22 = mark(textureLod(tWorld, p + (a + b) * 1.25, uRead));
  vec2 c20 = mark(textureLod(tWorld, p + (a - b) * 1.25, uRead)), c02 = mark(textureLod(tWorld, p - (a - b) * 1.25, uRead));
  vec2 span = max(max(max(c00, c22), max(c20, c02)), c) - min(min(min(c00, c22), min(c20, c02)), c);
  float there = smoothstep(0.03, 0.1, max(span.x, span.y));
  if (there <= 0.0) return t;
  vec2 c10 = mark(textureLod(tWorld, p - b * 1.25, uRead)), c12 = mark(textureLod(tWorld, p + b * 1.25, uRead));
  vec2 c01 = mark(textureLod(tWorld, p - a * 1.25, uRead)), c21 = mark(textureLod(tWorld, p + a * 1.25, uRead));
  // (the four squares of 2 x 2 reads: each one's slope along a and along b)
  vec2 u0 = c10 + c - c00 - c01, u1 = c20 + c21 - c10 - c, u2 = c + c12 - c01 - c02, u3 = c21 + c22 - c - c12;
  vec2 v0 = c01 + c - c00 - c10, v1 = c + c21 - c10 - c20, v2 = c02 + c12 - c01 - c, v3 = c12 + c22 - c - c21;
  float uu = dot(u0, u0) + dot(u1, u1) + dot(u2, u2) + dot(u3, u3), vv = dot(v0, v0) + dot(v1, v1) + dot(v2, v2) + dot(v3, v3);
  float uv2 = 2.0 * (dot(u0, v0) + dot(u1, v1) + dot(u2, v2) + dot(u3, v3));
  float lean = length(vec2(uu - vv, uv2)), sure = there * smoothstep(0.25, 0.6, lean / max(uu + vv, 1e-5));
  if (sure <= 0.0) return t;
  float turn = 0.5 * atan(uv2, uu - vv);
  float cs = cos(turn), sn = sin(turn);
  vec3 way = b * cs - a * sn, over = (a * cs + b * sn) * 0.4 * min(1.0, 4.0 * abs(cs * sn));
  vec4 sum = squared(t);
  for (int i = 1; i <= 4; i++) {
    float r = float(i), w = exp(-r * r * 0.125);
    vec3 to = way * r + ((i & 1) == 1 ? over : -over);
    sum += (squared(textureLod(tWorld, p + to, uRead)) + squared(textureLod(tWorld, p - to, uRead))) * w;
  }
  sum /= 4.898;
  return mix(t, vec4(sqrt(sum.rgb * sum.a), sum.a), sure);
}
#endif
#ifdef SKYLINE
uniform vec4 uLine[24];
vec2 lineAt(int k) { vec4 v = uLine[k >> 1]; return (k & 1) == 0 ? v.xy : v.zw; }
#endif
void main() {
  vec3 d = normalize(vWorldDirection);
  #ifdef EVEN
  if (uEven > 0.5) { gl_FragColor = evened(d); return; }
  #endif
  vec4 sum = vec4(0.0);
  float lamp = 0.0;
  if (uOn > 0.5) {
    vec4 t = textureLod(tWorld, d, uRead);
    if (uRing > 0.0) {
      vec3 a = normalize(cross(d, abs(d.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))), b = cross(d, a);
      sum = vec4(light(t) * t.a, t.a) * 0.2;
      for (int i = 0; i < 8; i++) {
        float f = float(i) * 0.7853982 + 0.39;
        vec4 q = textureLod(tWorld, d + (a * cos(f) + b * sin(f)) * uRing, uRead);
        sum += vec4(light(q) * q.a, q.a) * 0.1;
      }
    } else if (t.a > 0.0) sum = vec4(light(t) * t.a, t.a);
    // (what is a light of its own in the look round, a neon tube or a glowing arrow: brighter than anything
    // lit by an evening sun is, a tube with its halo near white. The picture's cover says so, 0 there and 1 elsewhere, for the standing water,
    // which is to mirror the place without its lamps, src/world/terrain.js; the paint reads the colour alone.)
    vec3 c = clamp(t.rgb / max(t.a, 0.004), 0.0, 1.0);
    float top = max(c.r, max(c.g, c.b)), low = min(c.r, min(c.g, c.b));
    lamp = t.a * smoothstep(0.74, 0.9, top) * smoothstep(0.3, 0.5, low + (top - low) * 1.5);
  }
  // (the sky only where it shows: a look's lower half is covered whole)
  vec3 sky = vec3(0.0);
  if (sum.a < 0.998) {
    sky = textureLod(tSky, d, uLod).rgb;
    #ifdef LIVE
    float edge = 0.01 * exp2(uLod);
    if (d.y > -edge) sky = mix(sky, textureLod(tLiveSky, skyAt(d), uLive).rgb, smoothstep(-edge, edge, d.y));
    #endif
  }
  // (the mirror off: what a look round would mostly hold, made up. A ragged dark line of crowns and roofs from the
  // horizon to some 3 to 12 degrees up and under it the lit ground, both from the sky's own colour at the horizon,
  // softer in each blurred level: what makes paint read as glossy is a sharp edge of light and dark in it, and the
  // sky alone over its dark floor gave the flanks one smooth gradient and the lower doors nothing)
  if (uRidge > 0.0) {
    float az = atan(d.z, d.x);
    float h = 0.105 + 0.045 * sin(az * 3.0 + 1.3) + 0.03 * sin(az * 7.0 + 0.4) + 0.018 * sin(az * 17.0 + 2.1) + 0.01 * sin(az * 41.0 + 0.7);
    float soft = 0.004 * exp2(uLod);
    vec3 hz = textureLod(tSky, normalize(vec3(d.x, 0.15, d.z) + vec3(0.0, 0.0, 1e-4)), 20.0).rgb;      // (the sky's softest level: its light round about, not the sun's glow)
    float wood = 1.0 - smoothstep(h - soft, h + soft, d.y);
    float ground = 1.0 - smoothstep(-0.03 - soft, -0.03 + soft, d.y);
    #ifdef SKYLINE
    // (and where the page says what stands round the car, src/skyline.js: crowns, and roofs with some lit windows, as high as they are there)
    float w = (az / 6.2831853 + 0.5) * SKYLINE, wi = floor(w), wf = w - wi;
    int k0 = int(mod(wi, SKYLINE)), k1 = int(mod(wi + (wf < 0.5 ? -1.0 : 1.0), SKYLINE));
    vec2 one = lineAt(k0), two = lineAt(k1);
    float rag = (h - 0.105) / 0.103;                              // (-1 to 1, the crowns' ragged edge)
    float ht = mix(one.x, two.x, abs(wf - 0.5)) * (0.9 + 0.12 * rag), far = 0.03 + 0.012 * rag;
    float line = 1.0 - smoothstep(far - soft, far + soft, d.y);
    float roof = one.y > 0.0 ? 1.0 - smoothstep(one.y - soft, one.y + soft, d.y) : 0.0;
    float crown = ht > 0.02 ? 1.0 - smoothstep(ht - soft, ht + soft, d.y) : 0.0;
    vec2 pane = vec2(w * 2.0, d.y / 0.075), at = floor(pane), q = abs(fract(pane) - 0.5);
    float lit = step(0.72, fract(sin(at.x * 12.9 + at.y * 78.2) * 437.6)) * step(d.y, one.y - 0.03) * step(0.02, d.y) * (1.0 - smoothstep(0.2, 0.2 + soft * 9.0, q.x)) * (1.0 - smoothstep(0.24, 0.24 + soft * 9.0, q.y));
    vec3 wall = mix(hz * (0.2 + 0.08 * fract(wi * 0.37)), vec3(0.85, 0.55, 0.28), lit * exp2(-uLod));
    vec3 made = mix(hz * 0.45, wall, roof);
    made = mix(made, hz * vec3(0.06, 0.075, 0.05), crown);
    made = mix(made, hz * 0.2, ground);
    sky = mix(sky, made, max(max(line, ground), max(roof, crown)) * uRidge);
    #else
    vec3 made = mix(hz * 0.06, hz * 0.2, ground);
    sky = mix(sky, made, wood * uRidge);
    #endif
  }
  gl_FragColor = vec4((sum.rgb + sky * (1.0 - sum.a)) * uMirror, 1.0 - lamp);
}`;

// The fade between two rounds (Martin, 15 Dec 2026, of the paint's picture stepping ten times a second: "a transfer
// blur" between the old picture and the new; then "I think implement all" of four ideas to make the mirror lighter):
// with three pictures in turn (`rest` below) the one shown before the last change is still on the card, untouched for
// a whole round. The cars' paint and the standing water read both and go from the old to the new over the round, so
// the mirror glides where it stepped, and half as many rounds look as smooth (five a second on a computer, `rate`).
// `prev` is that picture and `k` how far the fade has gone (1: the new one alone); both read by the programs as
// they draw, nothing written. `envFade()` puts the lines into three.js's chunks before any program is made.
export const ENV_FADE = { prev: { value: null }, k: { value: 1 } };
export function envFade() {
  const READ_IRR = 'vec4 envMapColor = textureLod( envMap, envMapRotation * worldNormal, ENVMAP_MAX_LOD );';
  const C = THREE.ShaderChunk, READ_ENV = 'vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );';
  C.envmap_physical_pars_fragment = C.envmap_physical_pars_fragment
    .replace('#ifdef USE_ENVMAP', `#ifdef USE_ENVMAP
#ifdef ENV_FADE
uniform samplerCube envMapPrev;
uniform float envMapFade;
#ifndef ENV_FADE_ROUGH
#define ENV_FADE_ROUGH 2.0
#endif
#ifndef ENV_PREV_DIR
#define ENV_PREV_DIR reflectVec
#endif
#endif`)
    .replace(READ_ENV, `${READ_ENV}
			#ifdef ENV_FADE
			if ( envMapFade < 0.999 && roughness < ENV_FADE_ROUGH ) envMapColor = mix( textureLod( envMapPrev, envMapRotation * ENV_PREV_DIR, roughnessToMip( roughness ) ), envMapColor, envMapFade );
			#endif`)
    // (and the soft light every surface takes from the environment's last level: it steps with the round too)
    .replace(READ_IRR, `${READ_IRR}
			#ifdef ENV_FADE
			if ( envMapFade < 0.999 ) envMapColor = mix( textureLod( envMapPrev, envMapRotation * worldNormal, ENVMAP_MAX_LOD ), envMapColor, envMapFade );
			#endif`);
  if (!C.envmap_physical_pars_fragment.includes('ENVMAP_MAX_LOD ), envMapColor')) console.warn('envFade: the irradiance line was not found');
  // every physical material (the cars' paint, glass, lamps) gets the two figures, the same objects for all; one with
  // a hook of its own keeps it and simply has no fade (its program never sees ENV_FADE). A car fades however rough the
  // surface (Martin, 16 Dec 2026, a recording of the Enyaq: "some parts of the car mirror (in enyaq case the front part
  // of the roof) does not have the fade": the rough parts, dirt and matt trim over 0.5, stepped), the soft light too.
  HOOK.fade = true;
  physHook();
  // And every standard material too (Martin, 17 Dec 2026, a recording of the bZ4X at speed in the Pirita woods: "it feels
  // as if the roof mirror does not have the fade between frames"): a kit car's black roof, pillars, trim and lamps are
  // the shared palette material (`pal` in src/cars/models/kit.js), a standard one, whose `darkglass` is a mirror, and only
  // the physical hook had the fade, so the bZ4X's whole black roof stepped four times a second. The same function for
  // all, so one program stays one; a material with a hook of its own keeps it. The world's few standard materials (the
  // parked cars, Rapla's posts and wraps, Audru's rails) fade with them, as they should.
  THREE.MeshStandardMaterial.prototype.onBeforeCompile = function standardFade(shader) {
    shader.uniforms.envMapPrev = ENV_FADE.prev; shader.uniforms.envMapFade = ENV_FADE.k;
    shader.fragmentShader = '#define ENV_FADE\n' + shader.fragmentShader;
  };
}

// The fade for a material with a hook of its own that reads the environment (the map's buildings, whose glass
// mirrors it: Martin, 15 Dec 2026, "saw that windows have reflections as well, they update i think in this 4fps speed,
// any downside of adding the transition"): its hook calls this with the shader. Nothing where the fade is off. Only
// a glossy surface reads the second picture (`roughness` under 0.5: a rough one's blurred light barely steps).
// rough: the roughness up to which the sharp read fades (2: all, as a car's; the soft light fades everywhere).
export function fadeInto(shader, rough = 0.5) {
  if (!HOOK.fade) return;
  shader.uniforms.envMapPrev = ENV_FADE.prev; shader.uniforms.envMapFade = ENV_FADE.k;
  shader.fragmentShader = `#define ENV_FADE\n#define ENV_FADE_ROUGH ${rough.toFixed(2)}\n` + shader.fragmentShader;
}

// The one hook every physical material shares (the same function for all, so all keep one program as before): the
// fade's two figures (envFade) and the car's own share of the mirror on its back (carFacing's `back`).
const HOOK = { fade: false, back: false, lift: false, road: 0, roadCut: false, dapple: false };
// The road in the car's back (Martin, 18 Dec 2026, of the boot lid and the bumper: "it reflects a bit but perhaps somethig
// can be done to bring the reflection of the actual tarmac or grass or gravel from the road more prominent?", picking
// three of five ideas: "1 2 4"). Three things, all in the paint's own lines (carFacing below), no program, picture or
// drawing more:
//  - at: the road where it really is. The look round is taken a metre over the road and read as if all it shows stood
//    infinitely far, so the road right behind the bumper came out small, in the wrong place, and hardly moved. A ray
//    from a car's surface that goes down is followed to the ground under the car (`at.w`, the car's own height, set each
//    frame) and the picture read the way from where it was taken (`at.xyz`) to that spot; the fade's older picture from
//    its own (`was`), as the clear water reads it. Only within some 20 m of the camera (other cars near the player's
//    too), and only while the picture is the look round, not the sky (w 1e5 then). `?roadpar=0` without.
//  - k: the mirror of the road a surface on the back sees (a ray going down from the boot lid, the tail lamps, the
//    bumper), that many times what it was, over the `rear` share (the look's `rroad`, REAR ROAD MIRROR; 1 as before).
//  - cut: what the coat gives back above what it gave before is taken from the paint's own colour under it, as the clear
//    coat's own share is in three.js: the road then reads as a picture in the paint, not as a grey veil over it (on a
//    real car a mirror is never paint plus picture). `?rroadcut=0` without.
// `?carroad=0` none of it.
// k is four gains since the same day (Martin, of the back: "whoa looks really good ... what would it take to broaden
// this to othe rbody parts?", then "lets do it yes. howeever the rear boot lid and othe parts that ar not vertical but
// move from a slight angle to fully horizontal (like the boot lid and roof and sloping rear window) - any ideas how to
// make trees and sky and whatever is then mirrord from there a bit stronger?"):
//  x the back's road (`rroad`, REAR ROAD MIRROR), y the sides' road below the waist, doors, sills and skirts (`sroad`,
//  SIDE ROAD MIRROR), z the front's road, bumper and nose (`froad`, FRONT ROAD MIRROR), each over a ray going down;
//  w the trees and sky a surface that faces up sees (the boot lid, the roof, a sloping rear window, the bonnet), over a
//  ray going up (`topsky`, TOP SKY MIRROR). The cut takes each from the paint under it, so a brighter sky on the roof
//  reads as the picture standing in the coat, not as a paler roof. 1 is as before for each.
export const CAR_ROAD = { k: { value: new THREE.Vector4(2.5, 2, 2, 1.6) }, at: { value: new THREE.Vector4(0, 1e5, 0, 1e5) }, was: { value: new THREE.Vector4(0, 1e5, 0, 1e5) } };
// The clear coat's lift where the sun's shadow is off (Martin, 17 Dec 2026, of the paint on the lower graphics levels:
// "yep, the boost would help"): with no shadow the car stands in the sun's full light everywhere, which lights the dark
// paint and drowns what it mirrors; on the rungs with the shadow it is often in a tree's shade. 1 as before; applyFx
// in main.js sets it from the rung's shadow (`?carlift=0` 1 always). Read in carFacing's lines, one shared uniform.
export const CAR_LIFT = { value: 1 };
// The sun's dapple on the cars' paint (Martin, 18 Dec 2026: "separate sun dapple on the car and everywhere else with two
// separate sliders?"): the ground's dapple (DAPPLE in src/world/terrain.js) given to the paint, a lit fleck with tree shade
// round it more of the sun, warmer, and the shade there less of the sky; x its strength (the look's `cdapple`, CAR SUN
// DAPPLE, 0 as the paint has been), y the shadow picture's 1/width in metres, z 2 m of the shadow's depth: the four reads
// round a point count only what stands over 2 m above it towards the sun, so the car's own body is no shade round
// itself. Set by dapplePut in main.js; a computer's alone (carFacing's `dapple`), one shared uniform, no program more.
export const CAR_DAPPLE = { value: new THREE.Vector4() };
function physHook() {
  THREE.MeshPhysicalMaterial.prototype.onBeforeCompile = function (shader) {
    if (HOOK.fade) {
      shader.uniforms.envMapPrev = ENV_FADE.prev; shader.uniforms.envMapFade = ENV_FADE.k;
      shader.fragmentShader = '#define ENV_FADE\n' + shader.fragmentShader;
    }
    if (HOOK.tree) { treeShadeUniforms(shader); shader.vertexShader = '#define TREE_PIC\n' + shader.vertexShader; shader.fragmentShader = '#define TREE_PIC\n' + shader.fragmentShader; }
    if (HOOK.lift) { shader.uniforms.carLift = CAR_LIFT; shader.fragmentShader = '#define CAR_LIFT\n' + shader.fragmentShader; }
    if (HOOK.road && !this.userData.notCar) {
      shader.uniforms.carRoad = CAR_ROAD.k; shader.uniforms.carRoadAt = CAR_ROAD.at; shader.uniforms.carRoadWas = CAR_ROAD.was;
      shader.fragmentShader = `#define CAR_ROAD\n${HOOK.road > 1 ? '#define CAR_ROAD_AT\n#define ENV_PREV_DIR carRoadWasDir\n' : ''}${HOOK.roadCut ? '#define CAR_ROAD_CUT\n' : ''}` + shader.fragmentShader;
    }
    if (HOOK.dapple && !this.userData.notCar) { shader.uniforms.carDapple = CAR_DAPPLE; shader.fragmentShader = '#define CAR_DAPPLE\n' + shader.fragmentShader; }
    if (HOOK.back) {
      shader.uniforms.carBack = { value: this.userData.carBack ?? 1 };
      shader.fragmentShader = '#define CAR_BACK\n' + shader.fragmentShader;
    }
  };
}

// renderer; sky: the sky's environment as three.js made it at start (createEnvironment); mirror: { value } how strongly
// the paint shows it all (the look's `mirror`, main.js: a car's clear coat gives back a twenty-fifth of what is before
// it, and a wood under an evening sky is not much before it; over 1 the sharp levels are written that much brighter,
// the blurred ones less and less, down to the soft light's own level, which stays as it is). Returns null where the
// sky's picture is not of the kind this builds on (then the scene keeps the sky's).
// pace: rounds a second, whatever the screen's refresh and however many frames a round has (a device that draws too few frames for
// it does a step each frame, no more).
// spread: the round written into a hidden picture that is then put in place (below; 3: three pictures in turn, 2: two);
// 0 or false: every level written into the environment itself in the round's sixth frame.
// apart: no frame both looks and writes, and the blurred levels a few a frame (STEPS below); phone: a phone's shorter round of these.
// fade: the paint fades from the round before to the new one (ENV_FADE above; needs the three pictures of spread 3).
// lazyUp: the look straight up (sky and the crowns over the road, the least changing) drawn every third round only;
// the other two write the picture of it drawn last.
// smallAt: m/s over which a round's looks are drawn at half size (a quarter of the pixels), the paint's sharp levels
// magnified from them: at speed the mirror smears anyway and the fade hides the change (Martin, 15 Dec 2026: "on some
// machines it might be beneficial to do this too?"); 0 never. `small = true` asks for it whatever the speed (the hold).
export function createReflect(renderer, sky, mirror = { value: 1 }, { pace = 4, spread = 3, apart = true, phone = false, test = '', fade = false, lazyUp = false, smallAt = 0, lag = 2, offGloss = true, even = true, live = false, skyline = null, still = false } = {}) {
  let offKey = NaN;      // (the `mirror` the sky's picture was last written with, the mirror off)
  // (how strong the pictures are written: a round keeps the figure it began with, and what reads the environment at its true
  // strength, the wet road, the pools, the windows, divides by the figure of what is SHOWN (`strength` below, poolGain in main.js).
  // Until 27 Dec 2026 it divided by the slider's new figure at once, up to some seconds before a picture was written with it,
  // and the road beside the car changed as the paint's slider moved: Martin, "i think car mirroring also changed some parts of
  // the orad mirrors")
  let mRound = mirror.value, mShown = mirror.value, mWas = mirror.value;
  const levels = sky?.mipmaps?.length || 0, size = levels ? sky.mipmaps[0].width : 0;
  if (!sky?.isPMREMTexture || levels < 3 || !size) return null;
  const last = levels - 1;
  const { read: READ, ring: RING } = levelsFor(size, last);

  // the environment the scene reads: made as three.js makes its own (PMREMGenerator: half floats, linear light, its
  // levels listed and filled by hand), so a material's program is the same for it as for the sky's
  const env = new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false });
  for (let lod = 0; lod <= last; lod++) env.texture.mipmaps.push({ width: size >> lod, height: size >> lod });
  env.texture.name = 'PMREM';
  env.texture.isPMREMTexture = true;

  // the look round: drawn into as the screen is (see the top; its format said outright, or three.js gives the picture
  // one format and writes it in another, src/look.js), its smaller copies made when the last of the five is drawn
  // (`still`: a page that never looks round, whose paint holds the sky and the skyline alone)
  const world = new THREE.WebGLCubeRenderTarget(still ? 4 : size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true });
  world.isXRRenderTarget = true;
  world.texture.colorSpace = renderer.outputColorSpace;
  world.texture.internalFormat = 'RGBA8';
  world.texture.mipmapsAutoUpdate = false;
  world.texture.name = 'look round';
  // (the half-size look round, made at start where it may be used: about 3.5 MB on the card)
  const half = smallAt > 0 ? new THREE.WebGLCubeRenderTarget(size >> 1, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true }) : null;
  if (half) {
    half.isXRRenderTarget = true;
    half.texture.colorSpace = renderer.outputColorSpace;
    half.texture.internalFormat = 'RGBA8';
    half.texture.mipmapsAutoUpdate = false;
    half.texture.name = 'look round, half size';
    renderer.initRenderTarget(half);
  }
  // (the half-size look with its edges evened, `evened` above: worked out once a face at the look's own 256 pixels, not at each
  // of the 512 and the 256 pixels of the two levels it is then read for, a fifth of the work; 1.5 MB on the card. Computers
  // alone: a phone's sharp levels are half as fine, its teeth are those pixels themselves, and evening them bought nothing there)
  const calmed = half && even ? new THREE.WebGLCubeRenderTarget(size >> 1, { generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }) : null;
  if (calmed) { calmed.texture.name = 'look round, its edges evened'; renderer.initRenderTarget(calmed); }
  let cur = world, shift = 0, upIn = null, small = false;
  // The round's light before it shows (Martin's Mac, 15 Dec 2026, the options window's line after each of three laps:
  // "the mirror's six frames 10.7 10.9 10.1 11.2 10.9 25.9 ms", 38.7 by the third lap: the frame that wrote every level
  // of the environment took the graphics card two refreshes and more, every sixth frame, and the screen showed the
  // frame before it twice. Shared out over the round it read "17.7 17.9 16.9 17.3 11.9 18.1": every frame that wrote
  // anything into the environment, one small level or a copy, cost the card six milliseconds, and the one frame that
  // wrote only into a picture no material reads cost nothing. So what is dear is writing into the picture the frame
  // itself reads, not how much is written). A second picture of the environment's kind, which no frame reads: the
  // whole round is written into it, a look's face at a time, and at the round's end the two change places on the
  // graphics card (the one texture the scene has keeps its name and takes the other's picture), so nothing is ever
  // written into what is being read, nothing is copied, and the paint changes from round to round all at once.
  const stage = spread ? new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false }) : null;
  if (stage) {
    for (let lod = 0; lod <= last; lod++) stage.texture.mipmaps.push({ width: size >> lod, height: size >> lod });
    stage.texture.name = 'PMREM, the round being written';
  }
  // And a third, which rests (his Mac again, an hour on: "the mirror's six frames 10.5 16.7 16.7 17.2 16.9 22.9": with
  // two pictures the round's first frame, which only looks, was free, and every frame that wrote into the hidden one
  // still cost six milliseconds. The hidden one had been the shown one two frames before, and the card works a frame or
  // two behind the page: it was still being read. A look's own picture, written five frames after its last reading,
  // has always been free). With three the one written was last shown a whole round ago.
  const rest = stage && spread === 3 ? new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false }) : null;
  if (rest) {
    for (let lod = 0; lod <= last; lod++) rest.texture.mipmaps.push({ width: size >> lod, height: size >> lod });
    rest.texture.name = 'PMREM, the round before';
  }
  // (all made on the graphics card now, nobody driving, not at the first look. But a phone makes what only the looks need, the look round
  // and the third picture, when its level first has looks, and lets them go once it has had none for 20 s: its lower levels, where an older
  // iPhone is, held 6 MB for nothing, 28 Dec 2026. The skyline goes over between the two that stay; where there is none, one is enough)
  const OFF_FOR = 20, three = [env, stage, rest].filter(Boolean), looksOnly = [world, skyline ? null : stage, rest].filter(Boolean);
  let there = !phone, idle = 0;
  const own = new Map(), make = (t) => { renderer.initRenderTarget(t); own.set(t, renderer.properties.get(t.texture).__webglTexture); };
  const kept = () => three.filter((t) => there || !looksOnly.includes(t));
  for (const t of there ? [world, ...three] : kept()) make(t);
  const FADE = !!rest && fade;
  const fadeFrom = () => { ENV_FADE.prev.value = (there ? rest : skyline ? stage : env).texture; ENV_FADE.k.value = 1; };
  if (FADE) fadeFrom();
  let sinceChange = 1e9;

  // the six ways to look, as three.js turns them for a picture of this kind; `rig` goes with the car, `eye` stays
  // inside the box the levels are written with
  const ways = (near, far) => {
    const c = new THREE.CubeCamera(near, far, null);
    c.coordinateSystem = renderer.coordinateSystem;
    c.updateCoordinateSystem();
    c.matrixAutoUpdate = false;
    return c;
  };
  const rig = ways(0.3, 600), eye = ways(1, 10);
  // where the round being written was taken from, the one written last, and the one shown (the clear water reads the
  // picture as seen from there: createWater's `envAt` in src/world/scenery.js)
  const nextAt = new THREE.Vector3(), doneAt = new THREE.Vector3(), shownAt = new THREE.Vector3(), wasAt = new THREE.Vector3();
  eye.updateMatrixWorld(true);
  const U = {
    tWorld: { value: world.texture }, tSky: { value: sky }, uLod: { value: 0 }, uRead: { value: 0 }, uRing: { value: 0 },
    uGain: { value: 0.6 / renderer.toneMappingExposure }, uOn: { value: 0 }, uMirror: { value: 1 }, uRidge: { value: 0 }, uEven: { value: 0 }, uLive: { value: 0 }, tLiveSky: LIVE_SKY, ...(skyline ? { uLine: { value: skyline.list } } : {}),
  };
  const box = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 5), new THREE.ShaderMaterial({
    name: 'reflect', defines: { ...(calmed ? { EVEN: 1 } : {}), ...(live ? { LIVE: 1 } : {}), ...(skyline ? { SKYLINE: '48.0' } : {}) }, uniforms: U, vertexShader: THREE.ShaderChunk.cube_vert, fragmentShader: FILTER,
    side: THREE.BackSide, blending: THREE.NoBlending, depthTest: false, depthWrite: false, toneMapped: false, fog: false,
  }));
  box.frustumCulled = false;

  const clearWas = new THREE.Color();
  // (whatever is drawn here: counted with the frame's own pieces, no shadow pass, the renderer left as it was found)
  function aside(fn) {
    const was = renderer.getRenderTarget(), wasFace = renderer.getActiveCubeFace(), wasMip = renderer.getActiveMipmapLevel();
    const info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate, clear = renderer.autoClear;
    const alphaWas = renderer.getClearAlpha();
    renderer.getClearColor(clearWas);
    info.autoReset = false; renderer.shadowMap.autoUpdate = false;
    try { fn(); } finally {
      info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.autoClear = clear;
      renderer.setClearColor(clearWas, alphaWas);
      renderer.setRenderTarget(was, wasFace, wasMip);
    }
  }
  // one level of the environment written: from the look round over the sky (on), or the sky's own copied. The way
  // straight down is never looked (nothing was ever drawn there, so the sky's dark floor shows through).
  // faces: which of the six; into: the environment itself or the picture kept beside it; read: the look round's copy
  // read (the half-size level beside the environment is made from the look itself, four of its pixels to one: the
  // look round's own smaller copies are only made with its last look).
  function level(lod, on, faces = ALL, into = env, read = READ[lod] ?? 0) {
    const s = size >> lod;
    into.viewport.set(0, 0, s, s); into.scissor.set(0, 0, s, s);
    U.uLod.value = lod; U.uOn.value = on ? 1 : 0;
    U.uRead.value = Math.max(0, read - shift); U.uRing.value = RING[lod] ?? 0;
    U.uGain.value = 0.6 / renderer.toneMappingExposure;
    if (live) U.uLive.value = Math.max(0, Math.log2(Math.max(Math.PI / 2 / s, 1.6 * (RING[lod] ?? 0)) * 0.47 * (LIVE_SKY.value.image.width || 1)));
    // (all of the look's `mirror` in the two sharp levels, the clear coat's; under half of it in the blurred ones,
    // the paint's own under the coat, or the whole car has a dull shine over it)
    // (the mirror off, as on: the sky's picture given the same `mirror` in the same levels, with the made-up woods
    // over its horizon, so a lower graphics level keeps the clear coat's gloss; the last level, all the scene's soft
    // light, stays the sky's own. Martin, 17 Dec 2026: "is it possible to at least give full glossy look on all
    // levels? ... as soon as it goes of it is somewhat matte again"; offGloss false, ?offgloss=0, the sky alone at 1.)
    U.uMirror.value = on || offGloss ? 1 + ((on ? mRound : mirror.value) - 1) * (lod < 2 ? 1 : 0.4 * (1 - lod / last)) : 1;
    U.uRidge.value = on || !offGloss ? 0 : 1 - lod / last;
    if (!on) offKey = mirror.value;
    renderer.autoClear = false;
    for (const f of faces) { renderer.setRenderTarget(into, f, lod); renderer.render(box, eye.children[f]); }
    into.viewport.set(0, 0, size, size); into.scissor.set(0, 0, size, size);
  }
  // The two pictures change places: three.js keeps for a texture the graphics card's own, and binds and attaches by
  // it each time, so the scene's one texture is given the other's and the hidden one this one's. No material, no
  // program and no uniform knows.
  function change() {
    wasAt.copy(shownAt); shownAt.copy(doneAt); roadAt();
    mWas = mShown; mShown = mRound;
    const a = renderer.properties.get(env.texture), b = renderer.properties.get(stage.texture);
    const t = a.__webglTexture, k = floorShown;
    a.__webglTexture = b.__webglTexture; floorShown = floorHidden;
    if (rest && there) {
      // (the one shown till now rests for a round; the one that rested is written next)
      const c = renderer.properties.get(rest.texture);
      b.__webglTexture = c.__webglTexture; floorHidden = floorRest;
      c.__webglTexture = t; floorRest = k;
      // (and the fade starts from the old picture in the very next frame: the fade's figure was worked out before
      // this change in the same call, so the next frame showed the new picture whole, then the old one again, then
      // the fade; one frame's flash at each change on his Mac's recording, 15 Dec 2026)
      sinceChange = 0; if (FADE) ENV_FADE.k.value = 0;
    } else { b.__webglTexture = t; floorHidden = k; if (FADE) { sinceChange = 0; ENV_FADE.k.value = 0; } }
  }
  // The way straight down is the sky's dark floor times the look's `mirror`, the same in every round: written into
  // each of the two pictures when that figure changes, not ten times a second.
  const ONE = ALL.map((f) => [f]), DOWN = [3];
  let floorShown = NaN, floorHidden = NaN, floorRest = NaN;
  function floorLevels() {
    const key = mRound * 1000 + renderer.toneMappingExposure;
    if (key === floorHidden) return;
    floorHidden = key;
    for (let lod = 0; lod < last; lod++) level(lod, true, DOWN, stage);
  }
  // one of the five pictures of the look round: the scene from the rig, over nothing
  function look(scene, f, copies) {
    const walk = scene.matrixWorldAutoUpdate;
    scene.matrixWorldAutoUpdate = false;          // (everything stands where the frame just drawn put it)
    renderer.autoClear = true;
    renderer.setClearColor(0x000000, 0);
    cur.texture.mipmapsAutoUpdate = copies;
    try {
      renderer.setRenderTarget(cur, f, 0);
      renderer.render(scene, rig.children[f]);
      noDepths(renderer);
    } finally { cur.texture.mipmapsAutoUpdate = false; scene.matrixWorldAutoUpdate = walk; }
  }

  // at start: the sky's own in every level (and the levels' program made ready, nobody driving)
  let ok = true;
  const skyInto = (list) => aside(() => { for (const t of list) for (let lod = 0; lod <= last; lod++) level(lod, false, ALL, t); });
  try { skyInto(kept()); } catch (err) { console.warn('reflections off:', err); ok = false; }
  if (!ok) { env.dispose(); world.dispose(); half?.dispose(); calmed?.dispose(); stage?.dispose(); rest?.dispose(); return null; }

  // The round, a frame each: { look: which of FACES is looked at (-1 none), sharp: which looks are turned to light in the two
  // sharp levels, soft: which blurred levels are written from the look round's smaller copies }.
  //
  // Each frame does one of the three (Martin, 26 Dec 2026, driving round Helsinki: "perhaps a bit of stutteriness aswell", his options
  // line beside it "the mirror's six frames 17.0 19.9 20.7 20.1 20.9 27.9 ms" of the 16.7 there are). The round of 15 Dec had
  // six frames, 2.5 apart: a look, four that looked AND wrote the look before's face, and a sixth that wrote the last face
  // and all the blurred levels, 38 small drawings. His Mac had told the two apart that evening, a test switch at a time: looks alone "11.5
  // 11.6 11.0 11.7 11.7 11.0", with the writing "11.3 18.8 18.4 19.1 20.1 11.0", so a frame that only looks or only writes is free there and one that does both
  // costs eight milliseconds: the writing reads the very picture the frame is still drawing into. On a card with little room those are the
  // frames that come late, five of them four times a second, whatever the page does. So the same work goes over all of the
  // round's frames: a look, its face the frame after, and the blurred levels five to ten small drawings at a time; the last frame of a
  // computer's round rests, so the change (LAG) is through before the next face is written into the picture it hides.
  // A phone's faces are a quarter of the size and go two in a frame, for a round of ten.
  const STEP = (look, sharp = [], soft = []) => ({ look, sharp, soft });
  const SOFT = Array.from({ length: Math.max(0, last - 2) }, (_, i) => i + 2);
  const APART = !!stage && apart;
  //
  // Together again where the card has no room even for one of them (27 Dec 2026, Martin's race on the Thunder circuit, his line: "none 14.7, a
  // look 20.9, a look written 21.1, blurred levels 23.3 ms" of 16.7): there each of the three costs some seven milliseconds however small it is,
  // so fifteen frames of a round came late where six do. The same looks as often, the same picture; src/hold.js asks for it (`packed`)
  // and gives it back if it bought nothing. Taken up where a round begins.
  const TOGETHER = [STEP(0), STEP(1, [0]), STEP(2, [1]), STEP(3, [2]), STEP(4, [3]), STEP(-1, [4], SOFT)];
  const SPREAD = !APART ? TOGETHER
    : phone ? [STEP(0), STEP(1), STEP(-1, [0, 1]), STEP(2), STEP(3), STEP(-1, [2, 3]), STEP(4), STEP(-1, [4], SOFT.slice(0, 1)), STEP(-1, [], SOFT.slice(1, 3)), STEP(-1, [], SOFT.slice(3))]
      : [...FACES.flatMap((_, i) => [STEP(i), STEP(-1, [i])]), STEP(-1, [], SOFT.slice(0, 1)), STEP(-1, [], SOFT.slice(1, 3)), STEP(-1, [], SOFT.slice(3, 5)), STEP(-1, [], SOFT.slice(5)), STEP(-1)];
  let STEPS = SPREAD, packed = false;
  const lastStep = () => (APART && !phone && STEPS === SPREAD ? STEPS.length - 2 : STEPS.length - 1);      // (the round's last writing; a rest may follow)
  // The change waits LAG frames after the picture's last writing (his Mac in fullscreen, 18:26 on 15 Dec 2026: the
  // frames shown twice in a recording fell at two places of the round's 15 frames, 80 of 232 over what an even
  // spread gives: the frame after the change read, for the first time, the picture the frame before had just
  // written, and the card waits for that writing to be done before it can draw). The next round's first frame only
  // looks, so the change is in before anything is written into the picture it hides. `?mirrorlag=0` the old way.
  const LAG = rest && !test ? lag : 0;
  let changeIn = 0;
  const STILL_EVERY = 2;
  // Under 30 km/h, or while the frame shows none of the car (the BUMPER view: only the ground's pools and film read the
  // picture then), a round begins at most every SLOW_EVERY s (17 Dec 2026, Martin's pick of the night's ideas: "fewer
  // mirror updates below 30 km/h"): what is round the car moves a metre or two in that time, and the fade (`took`)
  // stretches with it, so the paint changes as smoothly at half the drawings.
  const SLOW_EVERY = 0.5, SLOW_V2 = 8.34 * 8.34;
  let calm = false, slowed = 0;
  const begunAt = new THREE.Vector3();
  let stood = 0;
  let due = 0, on = false, holds = false, step = 0, took = 0.12, since = 0, far = 600, rounds = 0, placed = false, waited = 0, did = -1;
  // (a look and the writing down each wait for a frame with room for them, 20 at the longest: on the lower rungs, which have a step every five to ten frames, the
  // round takes no longer for it but where no frame has room)
  const turns = [createTurn(20), createTurn(20)];
  const was = new THREE.Vector3(), vel = new THREE.Vector3(), now = new THREE.Vector3();
  // (where the paint's picture and the fade's older one were taken, and the ground the car stands on: CAR_ROAD above;
  // read as the frame is drawn, so the change and the sky's return are seen in the next frame)
  let roadY = 0;
  function roadAt(y = roadY) {
    roadY = y;
    const g = holds ? y : 1e5;
    CAR_ROAD.at.value.set(shownAt.x, shownAt.y, shownAt.z, g);
    CAR_ROAD.was.value.set(wasAt.x, wasAt.y, wasAt.z, g);
  }
  const skyAgain = () => { aside(() => { for (let lod = 0; lod < last; lod++) level(lod, false); }); holds = false; roadAt(); floorShown = NaN; mWas = mShown = mirror.value; if (FADE) { sinceChange = 1e9; ENV_FADE.k.value = 1; } };
  // What stands round the car, written into the hidden picture a level a frame, then the two change places and the paint fades over
  // to it (the mirror off alone; the smallest level, all the scene's soft light, stays the sky's)
  let lineK = -1;
  function lineFrame(at, dt, busy) {
    if (FADE) { sinceChange += dt; ENV_FADE.k.value = Math.min(1, sinceChange / 0.7); }
    if (lineK < 0) { if (skyline.look(at, dt)) lineK = 0; return; }
    if (busy || (!there && ENV_FADE.k.value < 1)) return;      // (of two pictures the hidden one is the one faded from)
    if (lineK < last) { const lod = lineK; aside(() => level(lod, false, ALL, stage)); lineK++; return; }
    if (lineK++ < last + LAG) return;
    lineK = -1; floorHidden = NaN; mRound = mirror.value; change();
  }
  // another sky (its environment, as createEnvironment makes it: src/sky/styles.js, a page whose sky changes its colours): its
  // softest level, all the scene's soft light, goes into every picture kept; the rest at the next round, or now while the paint
  // holds the sky alone
  function skyFrom(tex) {
    U.tSky.value = tex; floorHidden = floorRest = NaN;
    aside(() => { for (const t of kept()) level(last, false, ALL, t); });
    if (!on || !holds) skyAgain();
  }
  // (a phone's: what only the looks need made, with the sky in it as at the start, or let go. Each target takes the picture it was made with
  // back first: three.js writes a picture's levels through what it made with it, and what holds a picture keeps it on the card however it is let go)
  function keep(yes) {
    if (!yes) for (const t of three) renderer.properties.get(t.texture).__webglTexture = own.get(t);
    there = yes; upIn = null; lineK = -1; floorHidden = floorRest = NaN;
    for (const t of looksOnly) if (yes) make(t); else t.dispose();
    skyInto(yes ? looksOnly.filter((t) => t !== world) : kept());
    if (!yes) skyAgain();
    if (FADE) { fadeFrom(); sinceChange = 1e9; }
  }
  // a look's face turned to light in the hidden picture's two sharp levels (the half-size level is made from the look itself, four
  // pixels to one: its own smaller copies are only made with the last look)
  function sharp(f) {
    const once = even && calmed && cur === half;
    if (once) {
      U.uEven.value = 1; U.uRead.value = 0;
      renderer.autoClear = false;
      renderer.setRenderTarget(calmed, f); renderer.render(box, eye.children[f]);
      U.tWorld.value = calmed.texture; U.uEven.value = 0;
    }
    level(0, true, ONE[f], stage, 0); level(1, true, ONE[f], stage, 0);
    U.tWorld.value = cur.texture;
  }
  // (straight up: drawn every third round; the look round keeps the face it drew last, which is written as ever)
  // (and drawn whenever the round's look round is not the one it was last drawn into)
  const upKept = (i) => lazyUp && FACES[i] === 2 && rounds % 3 !== 0 && upIn === cur;
  function lookStep(scene, i, round) {
    const f = FACES[i];
    round(rig.children[f], () => look(scene, f, i === FACES.length - 1));
    if (f === 2) upIn = cur;
  }
  // (`test` 'looks', ?mirrortest=looks on a page: the looks drawn and nothing written down, the paint keeps the sky: what the looks alone cost
  // a real card, read in the options window's line)
  function writeStep(s) {
    if (test === 'looks') return;
    for (const i of s.sharp) sharp(FACES[i]);
    for (const lod of s.soft) level(lod, true, FACES, stage);
  }
  // the round's last writing: the floor if it is due, and the change to come
  function lastly() {
    if (!stage) { for (let lod = 0; lod < last; lod++) level(lod, true); shownAt.copy(nextAt); roadAt(); mWas = mShown = mRound; return; }
    if (test === 'looks') return;
    doneAt.copy(nextAt);
    floorLevels();
    if (LAG && rest) changeIn = LAG; else change();
  }
  // the round begins: where its looks are taken from
  function begin(at, view, floor) {
    // (the round's look round, full or half size, chosen as it begins and kept to its end)
    const want = half && (small || (smallAt > 0 && Math.hypot(vel.x, vel.z) > smallAt)) ? half : world;
    if (want !== cur) { cur = want; shift = cur === half ? 1 : 0; U.tWorld.value = cur.texture; }
    // (the round begins: it shows from its end to the next one's end, so the look is taken from where the car
    // will be in the middle of that, a round and a half on; a metre over the road, where the doors are)
    const lead = Math.min(0.5, took * 1.5);
    const x = at.x + vel.x * lead, z = at.z + vel.z * lead;
    let y = at.y + 0.9 + vel.y * lead;
    // (not from under a rise ahead; a deck high overhead is not the ground the car is on)
    const g = floor ? floor(x, z) : NaN;
    if (g > y - 0.5 && g < y + 3) y = g + 0.5;
    rig.position.set(x, y, z); nextAt.set(x, y, z);
    begunAt.set(at.x, at.y, at.z); mRound = mirror.value;
    rig.updateMatrix(); rig.updateMatrixWorld(true);
    if (Math.abs(view - far) > 1) { far = view; for (const c of rig.children) { c.far = far; c.updateProjectionMatrix(); } }
    since = 0;
  }
  return {
    texture: env.texture,
    skyFrom,
    // wanted (the graphics level's rungs, applyFx in main.js; not while another's car is watched)
    get on() { return on; }, set on(v) { on = !!v; if (on) { idle = 0; if (!there) keep(true); } },
    // does the environment hold something of the place now (not the sky alone)? and the rounds finished
    get holds() { return holds; },
    // the `mirror` the paint's picture holds just now, between two rounds' while one fades into the next
    get strength() { return mWas + (mShown - mWas) * (FADE ? ENV_FADE.k.value : 1); },
    get rounds() { return rounds; },
    // where the picture shown was taken from (meaningful while `holds`)
    get at() { return shownAt; },
    // where the picture the fade comes from was taken (the water's banks are read from it as from there)
    get wasAt() { return wasAt; },
    // the round's step to come, and how many it has
    get step() { return step; },
    get steps() { return STEPS.length; },
    // the round's work in few frames, not one small thing in each (from the next round on)
    get packed() { return packed; }, set packed(v) { packed = !!v; },
    // what the last frame did of the round: 0 a look, 1 a look's face written, 2 blurred levels, -1 nothing (src/cardframes.js)
    get did() { return did; },
    // frames a round was not begun because the car stood still (for the tests)
    get stood() { return stood; },
    // frames a round was put off for a slow car or a view without the car (for the tests)
    get slowed() { return slowed; },
    // a look's and the writing down's turn: what each takes (ms) and the frames that had no room for it (for the tests)
    get turns() { return turns; },
    // the frame shows none of the car (main.js: the BUMPER view)
    set calm(v) { calm = !!v; },
    get fade() { return FADE; },
    get half() { return cur === half; },
    get small() { return small; }, set small(v) { small = !!v; },
    // rounds a second (halved by src/hold.js for a card at its limit, and on a computer's lower rungs)
    get pace() { return pace; }, set pace(v) { pace = v > 0 ? v : 4; },
    // the look round's edges evened as it is written down (`evened` in FILTER; to compare in place)
    get even() { return even; }, set even(v) { even = !!v; },
    // the look round being drawn into, full or half size (for the tests)
    get look() { return cur; },
    world, env, stage, rest,
    // Once a frame, after the frame is drawn. at: the car (x, y, z); dt: the frame's seconds; view: how far the frame's
    // camera sees (m); round(camera, draw): the scene made ready for a look from `camera`, draw() called, and put back
    // (main.js's lookRound: the sky's dome and our own car out, the trees flat, the thinning); floor(x, z): the
    // ground's height there, if known (the look is not taken from under it).
    // busy: this frame sent a picture or a model to the graphics card already (the look then waits for the next frame,
    // two at most: a frame's one long thing, as the work queue has it; nobody sees a mirror a frame late).
    // left: the ms this frame still has before the next picture is asked for (createTurn in src/buildroom.js: a look waits for a frame with room).
    frame(scene, at, dt, view, round, floor = null, busy = false, left = Infinity) {
      did = -1;
      roadAt(at.y);
      if (!on) {
        if (phone && there && (idle += dt) > OFF_FOR) keep(false);
        if (holds || (offGloss && offKey !== mirror.value)) skyAgain();
        step = 0; due = 0; changeIn = 0; placed = false;
        if (skyline && stage) lineFrame(at, dt, busy);
        return;
      }
      lineK = -1;
      // (how fast the car goes over the ground, for where it will be; a car put elsewhere stands still for a frame)
      if (placed && dt > 0.001) {
        const dx = at.x - was.x, dy = at.y - was.y, dz = at.z - was.z;
        if (dx * dx + dy * dy + dz * dz > 30 * 30) vel.set(0, 0, 0); else vel.lerp(now.set(dx / dt, dy / dt, dz / dt), 0.3);
      }
      was.set(at.x, at.y, at.z); placed = true;
      since += dt;
      // (the fade over about one round's time, as the rounds have lately taken)
      if (FADE) { sinceChange += dt; ENV_FADE.k.value = Math.min(1, sinceChange / Math.max(0.05, took)); }
      if (changeIn > 0 && --changeIn === 0) change();
      if (step === 0) STEPS = packed ? TOGETHER : SPREAD;
      // (the round's steps come evenly over its time, one a frame at the most; what has had to wait comes the sooner)
      due = Math.min(2, due + dt * pace * STEPS.length);
      if (due < 1) return;
      if (busy && waited < 2) { waited++; return; }
      waited = 0;
      // A car that stands still sees the same place round it (16 Dec 2026, the night's optimizations): a new round is
      // begun only once it has gone 0.3 m from where the last one was taken, or every STILL_EVERY s for what moves round
      // it (another car going by). At the grid, the garage's door, a stop: the round's 14 drawings and writes go to
      // about one in eight.
      if (step === 0 && holds && !test && since < STILL_EVERY && mRound === mirror.value) {
        const dx = at.x - begunAt.x, dz = at.z - begunAt.z, dy = at.y - begunAt.y;
        if (dx * dx + dz * dz < 0.09 && Math.abs(dy) < 0.5 && Math.abs(view - far) <= 1) { stood++; return; }
      }
      if (step === 0 && holds && !test && since < SLOW_EVERY && mRound === mirror.value && (calm || vel.x * vel.x + vel.z * vel.z < SLOW_V2)) { slowed++; return; }
      const todo = STEPS[step], looks = todo.look >= 0 && !upKept(todo.look), writes = todo.sharp.length > 0 || todo.soft.length > 0;
      const turn = turns[looks ? 0 : 1];
      if ((looks || writes) && turn.waits(left)) return;      // (still due in the next frame)
      due -= 1;
      const t0 = performance.now();
      if (step === 0) begin(at, view, floor);
      if (looks) aside(() => lookStep(scene, todo.look, round));
      if (stage && writes) aside(() => writeStep(todo));
      if (step === lastStep()) {
        aside(lastly);
        holds = true;
        rounds++;
        took += (Math.min(0.5, since) - took) * 0.3;
      }
      if (looks || writes) {
        turn.took(performance.now() - t0);
        did = looks ? 0 : todo.sharp.length ? 1 : 2;
      }
      step = (step + 1) % STEPS.length;
    },
    dispose() { env.dispose(); world.dispose(); half?.dispose(); calmed?.dispose(); stage?.dispose(); rest?.dispose(); box.geometry.dispose(); box.material.dispose(); },
  };
}

// How much a car mirrors by which way its surface faces (Martin, 14 Dec 2026, with the look round on his computer: "a
// few cars have their side windows not in the perfect shape. perhaps reduce the side windows mirroring to around 75%
// of the roof? also the boot lid on the back is very dull even if light is right from the back of it and lights it
// up. perhaps more mirroring to the backside as this is what is shown the most. still keep one slider to conf the
// overall"). The look's `mirror` stays the one slider; these are shares of it, by the way a surface faces on the car
// itself (its model's own normal: front is -z, up +y, so it goes with the car whichever way it turns):
//  - side: the flanks above the waist that lean in, the side windows (a scan's glass is in its body's picture, so it
//    is told by its lean, not its material): `side` of what the roof gets. A door, upright, keeps all of it.
//  - rear: what faces backwards, the boot lid's face, the tail lamps, the bumper: `rear` times as much, and the rear
//    deck that slopes back half way to it. Light from behind the car then shows on it as it does on the roof from
//    the front (head on, a clear coat gives back a twenty-fifth; at a glance along it, as the roof is seen, most).
// Every MeshPhysicalMaterial reads it (the cars' paint, glass, scans and lamps; the only other is the ponds' water,
// flat, so untouched): lines in three.js's own chunks behind its PHYSICAL define, made before any program is, so
// no material gets a program it would not have had. On pages with the look round only (main.js).
export const CAR_FACING = { side: 0.75, rear: 3, rglass: 1.667, low: 0.3 };
// back: each car kind's own share of all that on its whole back end (`carBack` in a material's userData, from
// src/cars/carback.js; Martin, 15 Dec 2026: "a 0.5x rear boot and lid and trunk (so the whole back end) mirror
// multiplier to some of the cars for which it makes the situation a bit worse"). A uniform of the material's own, so no
// program more; false: every car alike.
// road: CAR_ROAD above, 0 none of it, 1 the back's road mirror and the cut, 2 and the road where it really is; cut: the
// cut (false: the paint's colour stays under the mirror as before).
export function carFacing({ side, rear, rglass, low, back = true, road = 2, cut = true, dapple = false } = CAR_FACING) {
  const C = THREE.ShaderChunk, f = (v) => v.toFixed(3);
  HOOK.lift = true;
  HOOK.tree = TREE_PIC;
  if (back) HOOK.back = true;
  HOOK.road = road | 0; HOOK.roadCut = road > 0 && cut; HOOK.dapple = dapple;
  physHook();
  C.common += '\n#ifdef PHYSICAL\nvarying vec4 vCarNY;\n#endif\n#ifdef CAR_LIFT\nuniform float carLift;\n#endif\n#ifdef CAR_BACK\nuniform float carBack;\n#endif\n#ifdef CAR_ROAD\nuniform vec4 carRoad;\nuniform vec4 carRoadAt;\nuniform vec4 carRoadWas;\n#endif\n';
  if (road > 1) {
    // (the way the picture is read for a ray that goes down: from where it was taken to where the ray meets the ground)
    const TURN = 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );';
    const P = C.envmap_physical_pars_fragment;
    if (!P.includes(TURN) || !P.includes('vec3 getIBLRadiance(')) console.warn('carFacing: the road\'s lines were not found');
    C.envmap_physical_pars_fragment = P.replace('vec3 getIBLRadiance(', `#ifdef CAR_ROAD_AT
	vec3 carRoadDir( const in vec3 r, const in vec4 at ) {
		vec3 p = cameraPosition + ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz;
		float near = 1.0 - smoothstep( 14.0, 22.0, length( vViewPosition ) );
		if ( r.y > - 0.005 || near <= 0.0 || p.y < at.w + 0.02 ) return r;
		vec3 q = p + r * min( ( at.w - p.y ) / r.y, 400.0 ) - at.xyz;
		return normalize( mix( r, normalize( q ), near ) );
	}
#endif
	vec3 getIBLRadiance(`).replace(TURN, `${TURN}
			#ifdef CAR_ROAD_AT
			vec3 carRoadWasDir = carRoadDir( reflectVec, carRoadWas );
			reflectVec = carRoadDir( reflectVec, carRoadAt );
			#endif`);
  }
  C.lights_fragment_end += /* glsl */ `
#if defined( PHYSICAL ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular ) && defined( CAR_ROAD_CUT )
	reflectedLight.directDiffuse *= carRoadDim;
	reflectedLight.indirectDiffuse *= carRoadDim;
#endif
`;
  // (the sun's dapple on the paint: CAR_DAPPLE; a computer's lines alone, so a phone's programs go without them)
  if (dapple) {
    C.common += '\n#ifdef CAR_DAPPLE\nuniform vec4 carDapple;\n#endif\n';
    C.lights_fragment_end += /* glsl */ `
#if defined( PHYSICAL ) && defined( CAR_DAPPLE ) && defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0 && NUM_DIR_LIGHTS > 0
	if ( carDapple.x > 0.0 ) {
		vec4 cdSc = vDirectionalShadowCoord[ 0 ];
		cdSc.xyz /= cdSc.w;
		#ifdef USE_REVERSED_DEPTH_BUFFER
			cdSc.z += carDapple.z;
		#else
			cdSc.z -= carDapple.z;
		#endif
		float cdEd = sunWinIn( cdSc.xy );      // (how far inside what shows of the shadow's box: src/sunbox.js)
		if ( cdEd > 0.014 ) {
			float cdFull = saturate( dot( normal, directionalLights[ 0 ].direction ) ) * directionalLights[ 0 ].color.g * RECIPROCAL_PI * max( material.diffuseColor.g, 0.02 );
			float cdSun = cdFull > 0.0001 ? clamp( reflectedLight.directDiffuse.g / cdFull, 0.0, 1.0 ) : 1.0;
			float cdR = carDapple.y * 2.5, cdAr = 0.0;
			cdAr += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( cdSc.xy + vec2( cdR, 0.3 * cdR ), cdSc.z )')};
			cdAr += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( cdSc.xy - vec2( cdR, 0.3 * cdR ), cdSc.z )')};
			cdAr += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( cdSc.xy + vec2( -0.3 * cdR, cdR ), cdSc.z )')};
			cdAr += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( cdSc.xy - vec2( -0.3 * cdR, cdR ), cdSc.z )')};
			float cdK = carDapple.x * smoothstep( 0.9, 0.35, cdAr * 0.25 ) * smoothstep( 0.014, 0.171, cdEd );
			float cdFl = cdSun * cdK, cdSh = ( 1.0 - cdSun ) * cdK;
			vec3 cdWarm = ( 1.0 + 0.9 * cdFl ) * mix( vec3( 1.0 ), vec3( 1.06, 0.98, 0.86 ), min( 1.0, cdFl ) );
			reflectedLight.directDiffuse *= cdWarm;
			reflectedLight.directSpecular *= cdWarm;
			reflectedLight.indirectDiffuse *= 1.0 - 0.32 * cdSh;
		}
	}
#endif
`;
  }
  C.beginnormal_vertex += '\n#ifdef PHYSICAL\nvCarNY = vec4( objectNormal, position.y );\n#endif\n';
  // (Rapla: the woods' long shadows on a car where the sun's own shadow does not reach, read a corner at a time from their
  // one picture, src/world/treeshade.js: a phone's car stood in full sun under the trees)
  if (TREE_PIC) {
    C.common += `\n#if defined( PHYSICAL ) && defined( TREE_PIC )\n${TREE_SHADE_DECL}varying float vTreeShade;\n#endif\n`;
    C.project_vertex += '\n#if defined( PHYSICAL ) && defined( TREE_PIC )\nvTreeShade = treePicShade( ( modelMatrix * vec4( transformed, 1.0 ) ).xyz );\n#endif\n';
    C.lights_fragment_end += `
#if defined( PHYSICAL ) && defined( TREE_PIC )
{
	${TREE_SHADE_OPEN}
	float tpSun = 1.0 - tpOpen * vTreeShade;
	reflectedLight.directDiffuse *= tpSun;
	reflectedLight.directSpecular *= tpSun;
	#ifdef USE_CLEARCOAT
		clearcoatSpecularDirect *= tpSun;
	#endif
}
#endif
`;
  }
  C.lights_fragment_maps += /* glsl */ `
#if defined( PHYSICAL ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	float carRoadDim = 1.0;
	{
		vec3 carN = normalize( vCarNY.xyz );
		float carSide = smoothstep( 0.55, 0.85, abs( carN.x ) ) * smoothstep( 0.04, 0.22, carN.y );
		float carRear = max( smoothstep( 0.15, 0.7, carN.z ), 0.5 * smoothstep( 0.12, 0.4, carN.z ) * step( 0.5, carN.y ) );
		float carGlass = smoothstep( 0.3, 0.5, carN.y ) * smoothstep( 0.22, 0.4, carN.z );
		float carK = mix( 1.0, ${f(side)}, carSide ) * ( 1.0 + ${f(rear - 1)} * carRear ) * ( 1.0 + ${f(rglass - 1)} * carGlass );
		// (the back's bottom 30 cm, the bumper's lower half and the diffuser, much less, fading to all of it above)
		carK *= 1.0 - ${f(1 - low)} * smoothstep( 0.1, 0.5, carN.z ) * ( 1.0 - smoothstep( 0.12, 0.4, vCarNY.w ) );
		#ifdef CAR_BACK
			carK *= mix( 1.0, carBack, max( carRear, carGlass ) );
		#endif
		#ifdef CAR_LIFT
			float carL = carLift;
		#else
			float carL = 1.0;
		#endif
		// (the road a surface on the back sees, a ray from it going down, carRoad times: CAR_ROAD)
		#ifdef CAR_ROAD
			vec3 carRw = transformDirectionByInverseViewMatrix( reflect( - geometryViewDir, geometryNormal ), viewMatrix );
			float carDn = smoothstep( 0.0, 0.12, - carRw.y );
			// (the sides below the waist: upright or leaning out at the foot; the front: what faces forward; the top:
			// what faces up, from a slight slope to flat, seeing the trees and the sky)
			float carLowSide = smoothstep( 0.5, 0.8, abs( carN.x ) ) * ( 1.0 - smoothstep( 0.1, 0.3, carN.y ) );
			float carFront = smoothstep( 0.15, 0.7, - carN.z );
			float carTop = smoothstep( 0.22, 0.55, carN.y ) * smoothstep( 0.0, 0.12, carRw.y );
			float carG = 1.0 + ( ( carRoad.x - 1.0 ) * carRear + ( carRoad.y - 1.0 ) * carLowSide + ( carRoad.z - 1.0 ) * carFront ) * carDn + ( carRoad.w - 1.0 ) * carTop;
		#else
			float carG = 1.0;
		#endif
		radiance *= carK * carG * mix( 1.0, carL, 0.5 );
		#ifdef USE_CLEARCOAT
			clearcoatRadiance *= carK * carL * carG;
			// (what the coat now gives back over its own share, taken from the paint's colour under it: a picture in the
			// paint, not a veil over it. Not the lift's: the lift already takes the sun's light off itself)
			#ifdef CAR_ROAD_CUT
				float carF = 1.0 - saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
				carF = 0.04 + 0.96 * carF * carF * carF * carF * carF;
				carRoadDim = 1.0 - clamp( carF * max( carK * carG - 1.0, 0.0 ) * material.clearcoat, 0.0, 0.6 );
			#endif
			// (and the sun's own light on the coated paint a third less there, as the shade of the rungs with the shadow
			// takes it: a dark car under a full sun read warm brown over its mirror)
			reflectedLight.directDiffuse *= 1.0 - ( carL - 1.0 ) * 0.5 * clamp( material.clearcoat * 2.0, 0.0, 1.0 );
		#endif
	}
#endif
`;
}
