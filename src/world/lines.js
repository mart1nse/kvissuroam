// Trams, trains, metro trains and boats, driving and standing: what draws and moves them, for every city that has some. Which kinds a city has, how each is made up,
// its colours and where its files are is that city's own list (`K`): src/world/riga/lines.js (Martin, 26 Dec 2026, picked from twenty ideas for the city: "1 2 3 4
// ...": trams that drive on their own rails with headlights and lit windows, trains over the railway bridge, slow boats with lanterns and a wake) and
// src/world/hel/lines.js (the same day: "can all the trams etc be revamped in finland aswell?"). `&lines=0` without.
//
// - Where one that drives is at any second follows from the clock all players share (riga/timetable.js, hel/metro.js), so everybody looks at the same tram and
//   nothing is sent.
// - They are made by the section in Blender (tools/riga/blender/{lines,trams}.py, tools/hel/blender/railcars.py) and each section stands on two points of its
//   line, its bogies or its joints, so a tram bends round a corner as a real one does, its bellows and the covers over the wheels between two sections with it.
//   All sections of a kind are one piece of copies close to the camera, one of a simpler form past that and one from afar; what a section is of (lacquer,
//   rubber, a window, a lamp, the sign) is told by its corners, so all of them are one material and one program.
// - A city's liveries with their joints, frames, dirt and the shade where shapes meet, baked in Blender, are one picture for all kinds (Martin, 26 Dec 2026:
//   "trams could use perhaps some more detail and blendered look? with shades etc"), packed for the card.
// - Lacquer and glass mirror what the car's paint mirrors, the more the flatter they are seen. Behind each window its lit room is worked out in the pixel, by
//   where the eye looks through the glass: ceiling with its strips of light, seats, poles, the windows of the other side; behind the windscreen the dark cab,
//   the lit saloon through the door at its back. Nobody sits there. The sign writes the line's number, or its letter.
// - A car does not stop them (they go by the clock, and everybody has to see the same tram): one that drives is a wall that moves, and shoves whoever stands in
//   its way along and off its rails, see `tick`. Each page does that for its own car. One that stands is a wall of the city's own (src/world/hel/stations.js).
// - A boat is a section like any other, rocking a little; its wake is laid along the way it came and grows with its speed, and its lanterns' light lies on the
//   water beside it.
// Only what is within the haze is worked out each frame, some ten of them; which those are is looked for twice a second. No lists or objects made in a frame.
import * as THREE from 'three';
import { DATA } from '../city.js';
import { jobs } from '../jobs.js';
import { haze } from '../still.js';
import { fogBlack } from '../fogblack.js';
import { MOVING } from '../shadowcache.js';
import { LAMPS, lampMat, rayMaterial } from './lightrays.js';
import { keepWet } from './wettop.js';
import { bakedModels } from './tln/bake.js';
import { canvasPage } from './packfront.js';
import { cardOnly } from './cardonly.js';
import { DAMP } from './terrain.js';
import { ENV_FADE } from '../reflect.js';
import { PARKED } from './hel/stations.js';

/** Whether a page has them: not with `&lines=0`. */
export const LINES_ON = !(typeof location !== 'undefined' && /[?&]lines=0/.test(location.search));

/**
 * What goes on the line together, a list: each section's kind, and two points of it by how far they are behind the front and where they lie in its own shape; then
 * its lamps: 1 white ones, -1 the same ones red, -0.25 red ones of its own, 0 none, 2 a boat's lanterns. Here a train's: an end, `n` middles, an end turned round;
 * `H`, `h` half the length of each, `e` where the end stands on its wheels, `m` where a middle does, `tail` the last one's lamps.
 */
export const train = (end, mid, n, H, h, e, m, tail = -1) => {
  const L = [[end, H - e[1], e[1], H - e[0], e[0], 1]];
  let s = 2 * H;
  for (let i = 0; i < n; i++, s += 2 * h) L.push([mid, s + h - m, m, s + h + m, -m, 0]);
  L.push([end, s + H + e[1], e[1], s + H + e[0], e[0], tail]);
  return L;
};

// ---------------------------------------------------------------- what they are made of
// (the signs' letters, four dots wide and seven high)
const GLYPHS = { 0: '0110 1001 1001 1001 1001 1001 0110', 1: '0010 0110 0010 0010 0010 0010 0111', 2: '0110 1001 0001 0010 0100 1000 1111', 3: '1110 0001 0001 0110 0001 0001 1110', 4: '0001 0011 0101 1001 1111 0001 0001',
  5: '1111 1000 1110 0001 0001 1001 0110', 6: '0110 1000 1110 1001 1001 1001 0110', 7: '1111 0001 0010 0010 0100 0100 0100', 8: '0110 1001 1001 0110 1001 1001 0110', 9: '0110 1001 1001 0111 0001 0001 0110',
  A: '0110 1001 1001 1111 1001 1001 1001', E: '1111 1000 1000 1110 1000 1000 1111', I: '0111 0010 0010 0010 0010 0010 0111', K: '1001 1010 1100 1000 1100 1010 1001', L: '1000 1000 1000 1000 1000 1000 1111',
  M: '1001 1111 1111 1001 1001 1001 1001', P: '1110 1001 1001 1110 1000 1000 1000', U: '1001 1001 1001 1001 1001 1001 0110' };
const LETTERS = Object.keys(GLYPHS), DOTS = LETTERS.map((k) => parseInt(GLYPHS[k].replace(/ /g, ''), 2));
/** One or two letters or figures as the number the sign's program reads them from; 0 for none of them. */
export const signOf = (text) => { const l = [...String(text)], a = l.map((k) => LETTERS.indexOf(k)); return !l.length || l.length > 2 || a.includes(-1) ? 0 : l.length > 1 ? (a[0] + 1) * 64 + a[1] + 1 : a[0] + 1; };
const KIND = { paint: 0, glass: 1, lamp: 2, red: 3, sign: 4, screen: 5, matt: 6, folds: 6, truck: 0, truckmatt: 6 };
const VERT = /* glsl */ `
attribute vec4 aKind;      // what this is of (and 8 times whose colours it has); its room's floor, ceiling and half width (2 cm a step), its sign's foot, middle and way, or how far it turns with which joint, and where that is (5 cm a step)
attribute vec4 aLive;      // 1 white lamps, -1 red ones, 2 a boat's; what its sign says (signOf); how far the sections before and behind it are turned
attribute vec2 aSheet;     // its place in the trams' picture
varying vec4 vLoc, vLook;
flat varying vec4 vKind, vLive;
vec2 lnTurn(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(p.x * c - p.y * s, p.x * s + p.y * c); }
`;
const rgb = (v) => `vec3(${v.map((x) => x.toFixed(4)).join(', ')})`;
const listed = (type, name, v) => `const ${type} ${name}[${v.length}] = ${type}[${v.length}](${v.join(', ')});`;
const frag = (looks) => /* glsl */ `
uniform float uLamps, uLnFade, uLnGain, uLnRain;
uniform sampler2D uLnSheet;
uniform samplerCube uLnEnv, uLnWas;
varying vec4 vLoc, vLook;
flat varying vec4 vKind, vLive;            // (vLive: its lamps, its line's number, its own way along the ground)
#define lnWay vLive.zw
${listed('int', 'DIGIT', DOTS)}
// (each kind's own: what is pale on its glass, its livery's first and second colour there, its seats' cloth in the shade and in the light, how high its saloon's
// floor lies behind the cab and how much higher than a low tram's the cab is)
${listed('vec3', 'LN_PALE', looks.map((l) => rgb(l.pale)))}
${listed('vec3', 'LN_FIRST', looks.map((l) => rgb(l.first)))}
${listed('vec3', 'LN_SECOND', looks.map((l) => rgb(l.second)))}
${listed('vec3', 'LN_SHADE', looks.map((l) => rgb(l.seat[0])))}
${listed('vec3', 'LN_CLOTH', looks.map((l) => rgb(l.seat[1])))}
${listed('vec2', 'LN_CAB', looks.map((l) => `vec2(${l.cab.map((x) => x.toFixed(3)).join(', ')})`))}
int lnWho;
// what the eye sees through the glass at p looking along d: the lit room between floor y0 and ceiling y1, w to each side (away, look: how far the glass is,
// how wide a pixel looks: what is finer than one goes to its mean)
vec3 lineRoom(vec3 p, vec3 d, float y0, float y1, float w, float away, float look) {
  const vec3 far = vec3(0.40, 0.345, 0.265);
  if (away * look > 0.22) return far;
  p.z = clamp(p.z, -w, w);
  float t = min(d.z > 0.0 ? (w - p.z) / max(d.z, 1e-3) : (w + p.z) / max(-d.z, 1e-3), d.y > 0.0 ? (y1 - p.y) / max(d.y, 1e-3) : (p.y - y0) / max(-d.y, 1e-3));
  t = clamp(t, 0.0, 14.0);
  // (the seats: a row every 0.85 m, two and two with the way between them)
  float su = d.x > 0.0 ? 1.0 : -1.0, n = floor(p.x * su / 0.85) + 1.0, seat = 0.0;
  for (int i = 0; i < 4; i++) {
    float q = (n * 0.85 - p.x * su) / max(abs(d.x), 1e-3);
    if (q >= t) break;
    vec3 h = p + d * q;
    float a = abs(abs(abs(h.z) - 0.62 * w) / (0.15 * w) - 1.0);           // (0 the middle of one seat, 1 where it ends)
    if (a < 0.95 && h.y < y0 + 1.06 - 0.12 * a * a * a * a) { t = q; seat = 1.0 - a; break; }
    n += 1.0;
  }
  vec3 h = p + d * t, c;
  float up = clamp((h.y - y0) / (y1 - y0), 0.0, 1.0), px = (away + t) * look;
  // (how much of the ceiling's light comes down to there: less behind the seats and in the corners)
  float lit = (0.42 + 0.58 * smoothstep(0.0, 0.75, up)) * (0.72 + 0.28 * smoothstep(0.0, 0.35, w - abs(h.z)));
  if (seat > 0.0) {
    // (their cloth, lit from above, darker down between them; a steel handle along the top)
    float s = (h.y - y0) / 1.06, a = 1.0 - seat;
    c = mix(LN_SHADE[lnWho], LN_CLOTH[lnWho], smoothstep(0.42, 0.97, s)) * (1.0 - 0.6 * a * a * a);
    c = mix(c, vec3(0.17, 0.155, 0.13), smoothstep(0.013 + px, 0.008, abs(s - 0.982 + 0.113 * a * a * a * a)) * min(1.0, 0.012 / max(px, 1e-4)));
  } else if (h.y > y1 - 0.02) c = vec3(0.27, 0.25, 0.215) + vec3(2.5, 2.3, 1.95) * smoothstep(0.075 + px, 0.05, abs(abs(h.z) - 0.42 * w));
  else if (h.y < y0 + 0.02) c = vec3(0.10, 0.092, 0.088) * (0.7 + 0.6 * smoothstep(0.5, 0.0, abs(h.z)));
  else {
    // (the other side: its wall, and through its windows the street beyond, as the picture round the car has it)
    float u = abs(fract(h.x / 1.5) - 0.5), win = smoothstep(0.30 - 0.3 * px, 0.32, up) * smoothstep(0.90 + 0.3 * px, 0.88, up) * smoothstep(0.465 + 0.5 * px, 0.445, u);
    c = vec3(0.42, 0.375, 0.31) * lit * (up > 0.89 ? 1.35 : 1.0);
    if (win > 0.0) {
      vec3 e = textureLod(uLnEnv, vec3(d.x * lnWay.x - d.z * lnWay.y, d.y, d.x * lnWay.y + d.z * lnWay.x), 1.0).rgb * uLnGain * 0.4;
      c = mix(c, vec3(0.018) * lit + e / (1.0 + max(e.r, max(e.g, e.b))), win);
    }
  }
  // (the poles beside the way, and the rails they hold under the ceiling)
  float zp = d.z > 0.0 ? 0.3 * w : -0.3 * w;
  if (vLive.x < 1.5) for (int i = 0; i < 2; i++) {
    float q = (zp - p.z) / (abs(d.z) < 1e-3 ? 1e-3 : d.z);
    if (q > 0.0 && q < t) {
      vec3 g = p + d * q;
      float a = min(abs(fract(g.x / 1.7 + 0.25) - 0.5) * 1.7, abs(g.y - y1 + 0.42)), r = (away + q) * look;
      if (g.y > y0 && g.y < y1) c = mix(c, vec3(0.62, 0.36, 0.05) * (0.5 + 0.6 * clamp((g.y - y0) / (y1 - y0), 0.0, 1.0)), 0.9 * smoothstep(0.015 + r, 0.010, a) * min(1.0, 0.025 / max(r, 1e-4)));
    }
    zp = -zp;
  }
  c *= 0.84 + 0.16 * smoothstep(9.0, 2.0, t);
  return mix(c, far, smoothstep(0.06, 0.22, px));
}
// through the windscreen: the dark cab with its desk, the wall behind the driver's empty seat at x, the lit saloon through the glass in that wall
vec3 lineCab(vec3 p, vec3 d, float x, float y1, float w, float away, float look) {
  float lift = LN_CAB[lnWho].y, front = p.x > 0.0 ? 1.0 : -1.0, back = d.x * front < -1e-3 ? (p.x * front - x) / (-d.x * front) : 30.0, desk = d.y < -1e-3 ? (p.y - 1.17 - lift) / -d.y : 30.0;
  float roof = d.y > 1e-3 ? (y1 - p.y) / d.y : 30.0, side = d.z > 0.0 ? (w - p.z) / max(d.z, 1e-3) : (w + p.z) / max(-d.z, 1e-3);
  vec3 seat = p + d * back * 0.62, h;
  float t = min(min(back, desk), min(roof, max(side, 0.0))), px = (away + t) * look;
  h = p + d * t;
  float hy = h.y - lift;
  if (t == back) {
    vec3 c = vec3(0.030, 0.029, 0.032);
    float e = 0.02 + px, door = smoothstep(0.34 + e, 0.34, abs(h.z)) * smoothstep(2.28 + e, 2.28, hy), pane = smoothstep(0.24 + e, 0.24, abs(abs(h.z) - 0.70)) * smoothstep(1.55 - e, 1.55, hy) * smoothstep(2.28 + e, 2.28, hy);
    door = max(door, 0.7 * pane);
    if (door > 0.01) c = mix(c, lineRoom(h, d, LN_CAB[lnWho].x, y1, w, away + t, look), door);
    float s = smoothstep(0.27 + e, 0.27, abs(seat.z)) * smoothstep(1.66 + e, 1.66, seat.y - lift);
    return mix(c, vec3(0.018, 0.019, 0.026), s);
  }
  if (t == desk) return vec3(0.026, 0.026, 0.030) + vec3(0.05, 0.42, 0.36) * 0.5 * smoothstep(0.03 + px, 0.0, abs(h.x * front - x - 1.35)) * smoothstep(0.22, 0.16, abs(h.z)) * step(0.35, fract(h.z * 9.0));
  if (t == roof) return vec3(0.040, 0.038, 0.040);
  return hy > 1.3 && hy < 2.35 ? vec3(0.035, 0.042, 0.066) : vec3(0.030, 0.029, 0.032);
}
// the sign: the line's number or its letter in amber dots
float lineSign(vec2 q, float px) {
  q /= 0.0245;
  int n = int(vLive.y + 0.5), a = n / 64 - 1, b = n % 64 - 1;
  float wide = a >= 0 ? 9.0 : 4.0;
  vec2 g = floor(vec2(q.x + wide * 0.5, q.y));
  if (n < 1 || g.x < 0.0 || g.x >= wide || g.y < 0.0 || g.y > 6.0) return 0.0;
  int k = b, x = int(g.x), y = int(g.y);
  if (a >= 0) { if (x == 4) return 0.0; if (x < 4) k = a; else x -= 5; }
  float on = float((DIGIT[k] >> (y * 4 + 3 - x)) & 1);
  vec2 f = fract(vec2(q.x + wide * 0.5, q.y)) - 0.5;
  return on * mix(smoothstep(0.5, 0.3, length(f)) * 1.35, 0.8, smoothstep(0.008, 0.02, px));
}
`;
const PAINT = /* glsl */ `#include <color_fragment>
  vec3 lnLit = vec3(0.0), lnTo = vLoc.xyz - vLook.xyz, lnSheet = texture2D(uLnSheet, vec2(vLoc.w, 1.0 - vLook.w)).rgb;
  float lnAway = length(lnTo), lnGlass = 0.0, lnKind = mod(vKind.x, 8.0);
  lnWho = int(vKind.x * 0.125);
  lnTo /= lnAway;
  float lnEye = length(fwidth(lnTo)), lnK = 0.35 + 0.65 * min(uLamps, 1.6);
  if (lnKind < 0.5 || lnKind > 5.5) diffuseColor.rgb *= lnSheet * 0.90;
  else if (lnKind < 1.5 || lnKind > 4.5) {
    // (the picture says of a pane how clear it is, how pale what stands on it is, and whether that is the livery's first colour, or half as much its second)
    vec3 g = pow(lnSheet, vec3(0.4545));
    float lnClear = clamp(g.r * 1.14 - 0.14, 0.0, 1.0);      // (packed for the card, a painted part beside a pane is never quite 0: the lamps inside showed through it)
    vec3 on = mix(vec3(0.010, 0.010, 0.013), mix(mix(LN_PALE[lnWho], LN_SECOND[lnWho], min(1.0, g.b * 2.0)), LN_FIRST[lnWho], max(0.0, g.b * 2.0 - 1.0)), g.g * g.g);
    diffuseColor.rgb *= on * (1.0 - lnClear);
    lnGlass = 1.0 - g.g * g.g;                      // (what is painted beside the panes is lacquer)
    vec3 warm = vLive.x > 1.5 ? vec3(1.35, 0.92, 0.46) : vec3(1.0, 0.89, 0.73);
    if (lnClear > 0.0) lnLit = (lnKind < 1.5 ? lineRoom(vLoc.xyz, lnTo, vKind.y * 0.02, vKind.z * 0.02, vKind.w * 0.02, lnAway, lnEye) : lineCab(vLoc.xyz, lnTo, vKind.y * 0.05, vKind.z * 0.02, vKind.w * 0.02, lnAway, lnEye)) * warm * (lnK * lnClear);
  } else {
    if (lnKind < 2.5) lnLit = vLive.x > 1.5 ? vec3(2.1, 0.98, 0.26) : vLive.x > 0.5 ? vec3(3.2, 3.0, 2.6) : vLive.x < -0.5 ? vec3(1.55, 0.045, 0.030) : vec3(0.0);
    else if (lnKind < 3.5) lnLit = vLive.x > 1.5 ? (vLoc.z > 0.0 ? vec3(0.03, 0.95, 0.34) : vec3(1.3, 0.05, 0.04)) : vLive.x > 0.5 ? vec3(0.0) : vec3(1.55, 0.045, 0.030);
    else { lnGlass = 1.0; lnLit = vLive.y > 0.5 ? vec3(2.6, 1.15, 0.22) * lineSign(vec2((vKind.w < 1.5 ? vLoc.z : vLoc.x) - (vKind.z * 0.1 - 12.8), vLoc.y - vKind.y * 0.02 - 0.014) * vec2(vKind.w > 0.5 && vKind.w < 2.5 ? 1.0 : -1.0, 1.0), lnAway * lnEye) : vec3(0.0); }
    diffuseColor.rgb = lnKind > 3.5 ? vec3(0.012) : diffuseColor.rgb * 0.45;
  }
`;
// (what lacquer and glass give back of the picture round the car, the wetter the street the more; rubber, wood and steel nothing)
const MIRROR = /* glsl */ `if (lnKind < 5.5) {
    vec3 lnV = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz), lnN = normalize((vec4(normal, 0.0) * viewMatrix).xyz);
    float lnC = 1.0 - clamp(dot(lnN, lnV), 0.0, 1.0), lnF = lnC * lnC; lnF *= lnF * lnC;
    float lnM = mix((0.030 + 0.52 * lnF) * (1.0 + 0.5 * min(1.0, uLnRain)), 0.075 + 0.86 * lnF, lnGlass), lnR = 1.2 - 1.2 * lnGlass;
    vec3 lnW = reflect(-lnV, lnN), lnE = textureLod(uLnEnv, lnW, lnR).rgb;
    if (uLnFade < 0.999) lnE = mix(textureLod(uLnWas, lnW, lnR).rgb, lnE, uLnFade);
    outgoingLight = mix(outgoingLight, min(lnE * uLnGain, vec3(5.0)), lnM);
  }
  #include <opaque_fragment>`;
// (a lit room and a lamp come through the haze as lights do: a train on the far bridge is a string of them)
const PIERCE = /* glsl */ `#include <fog_fragment>
#ifdef USE_FOG
  gl_FragColor.rgb += min(lnLit, vec3(1.6)) * 0.42 * smoothstep(50.0, 260.0, vFogDepth);
#endif`;
function lineMaterial(sheet, K) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  Object.assign(m.userData, { shared: true, pastel: true });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uLamps: LAMPS, uLnSheet: { value: sheet }, uLnEnv: DAMP.env, uLnWas: ENV_FADE.prev, uLnFade: ENV_FADE.k, uLnGain: DAMP.gain, uLnRain: DAMP.rain });
    s.vertexShader = VERT + s.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
  float lnOf = mod(aKind.x, 8.0), lnJoint = aKind.w * (aKind.z < 1.5 ? 0.05 : -0.05), lnBend = aKind.z > 0.5 && (lnOf < 0.5 || lnOf > 5.5) ? (aKind.z < 1.5 ? aLive.z : aLive.w) * aKind.y * 0.005 : 0.0;
  if (lnBend != 0.0) objectNormal.xz = lnTurn(objectNormal.xz, lnBend);`).replace('#include <begin_vertex>', `#include <begin_vertex>
  if (lnBend != 0.0) { transformed.x -= lnJoint; transformed.xz = lnTurn(transformed.xz, lnBend); transformed.x += lnJoint; }`).replace('#include <project_vertex>', `#include <project_vertex>
  vLoc = vec4(position, aSheet.x); vLive = vec4(aLive.xy, normalize(instanceMatrix[0].xz));
  vKind = lnOf < 0.5 || lnOf > 5.5 ? vec4(aKind.x, 0.0, 0.0, 0.0) : aKind;      // (how far a corner turns is its own: a flat value is the same at all three)
  vLook = vec4((cameraPosition - modelMatrix[3].xyz - instanceMatrix[3].xyz) * mat3(instanceMatrix), aSheet.y);`);
    s.fragmentShader = frag(K.looks) + s.fragmentShader.replace('#include <color_fragment>', PAINT).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += lnLit;\n#include <emissivemap_fragment>')
      .replace('#include <opaque_fragment>', MIRROR).replace('#include <fog_fragment>', PIERCE);
  };
  m.customProgramCacheKey = () => `${K.name} lines`;
  return m;
}
// the liveries' picture, as sharp as the device wants it (a phone has files of its own half as wide, tools/bake/leaf-small.py: an iPhone's browser unpacks the whole
// of a picture first when it is asked for a smaller one, 29 MB in the middle of a jump into Riga's Old Town, 2 Jan 2027), packed for the card
function* picture(K, k) {
  const files = K.pictures || [[K.picture, K.size[1]]];
  let bits;
  Promise.all(files.map(([name]) => fetch(`${DATA}bake/${name}${k < 1 ? '-s' : ''}.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${r.status}`)))).then((b) => createImageBitmap(b)))).then((b) => { bits = b; }, (e) => { bits = null; console.warn(`${K.name}: the trams' picture could not be loaded (${e.message})`); });
  while (bits === undefined) yield 'wait';
  if (!bits) return white();
  yield 'frame';
  const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: true });
  cv.width = K.size[0] * k; cv.height = K.size[1] * k;
  c.imageSmoothingQuality = 'high';
  for (let i = 0, y = 0; i < files.length; i++) {
    c.drawImage(bits[i], 0, y, cv.width, files[i][1] * k);
    bits[i].close();
    y += files[i][1] * k;
    yield 'frame';
  }
  return yield* canvasPage(cv);
}
function white() { const t = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); t.needsUpdate = true; return t; }
// a section's parts as one shape
function whole(parts, unit) {
  let n = 0, t = 0;
  for (const { geo } of parts) { n += geo.attributes.position.count; t += geo.index.count; }
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), kind = new Uint8Array(n * 4), at = new Uint16Array(n * 2), idx = new Uint16Array(t);
  let o = 0, i = 0;
  for (const { part, geo } of parts) {
    const p = geo.attributes.position, X = p.array, k = KIND[part] ?? 0, look = 8 * (unit.look || 0), A = geo.attributes.normal.data.array, r = unit.room, folds = part === 'folds', turns = folds || part.startsWith('truck');
    pos.set(X, o * 3); nor.set(A, o * 4); col.set(geo.attributes.color.data.array, o * 4); at.set(geo.attributes.uv.array, o * 2);
    for (let j = 0, q = o * 4; j < p.count; j++, q += 4) {
      kind[q] = k + look;
      if (k === 1) { kind[q + 1] = Math.round(r[0] * 50); kind[q + 2] = Math.round(r[1] * 50); kind[q + 3] = Math.round(r[2] * 50); }
      else if (k === 5) { kind[q + 1] = Math.round(r[3] * 20); kind[q + 2] = Math.round((r[4] ?? r[1]) * 50); kind[q + 3] = Math.round(r[2] * 50); }
      else if (k === 4) {
        // (at its front or its side: how high it writes, where its middle is, 10 cm a step, and which way it is read)
        const on = Math.abs(A[j * 4]) > Math.abs(A[j * 4 + 2]), [foot, at] = (on ? unit.sign : unit.side) || [0, 0];
        kind[q + 1] = Math.round(foot * 50); kind[q + 2] = Math.round(at * 10 + 128); kind[q + 3] = on ? (A[j * 4] < 0 ? 1 : 0) : A[j * 4 + 2] < 0 ? 3 : 2;
      }
      // (a joint's bellows turn with the next section, fold by fold from none to all of its way; the wheels and their cover under it half)
      else if (turns) { const x = X[j * 3]; kind[q + 1] = folds ? Math.round(200 * Math.min(1, Math.max(0, 0.5 + (Math.abs(x) - unit.joint) / (2 * unit.gap)))) : 100; kind[q + 2] = x > 0 ? 1 : 2; kind[q + 3] = Math.round(unit.joint * 20); }
    }
    const I = geo.index.array;
    for (let j = 0; j < I.length; j++) idx[i++] = I[j] + o;
    o += p.count;
    geo.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
  g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
  g.setAttribute('aKind', new THREE.BufferAttribute(kind, 4));
  g.setAttribute('aSheet', new THREE.BufferAttribute(at, 2, true));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); g.boundingBox = new THREE.Box3(new THREE.Vector3(-1e6, -1e6, -1e6), new THREE.Vector3(1e6, 1e6, 1e6)); g.userData.boxed = true;
  return cardOnly(g);
}

// the light a headlight lays on the road ahead: strongest some metres before the tram, going out to the sides and ahead
function beamPicture() {
  const W = 32, H = 64, px = new Uint8Array(W * H * 4);
  for (let y = 0, o = 0; y < H; y++) for (let x = 0; x < W; x++, o += 4) {
    const a = (y + 0.5) / H, u = Math.abs((x + 0.5) / W * 2 - 1), side = Math.max(0, 1 - u * u * (1.25 - 0.25 * a)), k = Math.min(1, a / 0.16) * Math.pow(1 - a, 1.5) * side * side;
    px[o] = 255; px[o + 1] = 236; px[o + 2] = 200; px[o + 3] = Math.round(190 * k);
  }
  const t = new THREE.DataTexture(px, W, H);
  t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}

// a boat's wake seen from above, from its bow back: the two arms of short crests that part from the bow, fainter waves across between them, and the churned
// water behind the screw, broken up by a noise
function wakePicture() {
  const W = 64, H = 256, px = new Uint8Array(W * H * 4), N = new Float32Array(32 * 128);
  let r = 7;
  for (let i = 0; i < N.length; i++) { r = (r * 16807) % 2147483647; N[i] = r / 2147483647; }
  const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, g = (a, b) => N[(a & 31) + (b & 127) * 32], s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v); return (g(i, j) * (1 - s) + g(i + 1, j) * s) * (1 - t) + (g(i, j + 1) * (1 - s) + g(i + 1, j + 1) * s) * t; };
  const bump = (x, w) => Math.exp(-(x * x) / (w * w));
  for (let y = 0, o = 0; y < H; y++) for (let x = 0; x < W; x++, o += 4) {
    const a = (y + 0.5) / H, q = (x + 0.5) / W * 2 - 1, u = Math.abs(q), n = 0.6 * noise(q * 7 + 9, a * 60) + 0.4 * noise(q * 15 + 9, a * 127);
    const arm = bump(u - 0.84, 0.05 + 0.05 * a) * (0.55 + 0.45 * Math.sin((a * 30 - u * 9) * 6.283)) + 0.35 * bump(u - 0.62, 0.12) * Math.max(0, Math.sin((a * 24 + u * 3) * 6.283));
    const over = u < 0.8 ? 0.16 * Math.max(0, Math.sin((a * 17 + u * u * 1.1) * 6.283)) : 0, wash = bump(u, 0.3 / (1 + 5 * a)) * (0.35 + 0.9 * n) * 0.8;
    const k = Math.min(1, a / 0.03) * Math.pow(1 - a, 1.1) * Math.min(1, (1 - u) / 0.06) * Math.min(1, 1.5 * arm * (0.55 + 0.6 * n) + over + 1.3 * wash);
    px[o] = 226; px[o + 1] = 234; px[o + 2] = 238; px[o + 3] = Math.round(235 * Math.max(0, k));
  }
  const t = new THREE.DataTexture(px, W, H);
  t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}

// (asked after like every other thing, with bounds that hold the whole map: left out while it is empty, the shadows' boxes in the frame itself: src/still.js)
const ANYWHERE = new THREE.Sphere(new THREE.Vector3(), 1e7);
const CELL = 64, GLOWS = 64, BEAMS = 24, WAKES = 6, ROWS = 12;
/**
 * `K`, the city's list: `name`; `units` (hl, mid, hw, h: how far a section reaches along and across its own way and up, and where its middle is; `room`: its room's
 * floor, ceiling and half width, where the wall behind its driver stands, the ceiling over the driver if another; `sign`, `side`: how high the sign at its front and at its side writes, and where its middle
 * is; `lamp`, `red`: its lamps, up, out to the side, along; `half`: has a form between the near and the far one; `look`: which of `looks`; `joint`, `gap`: where the
 * joints with bellows of its own are and half a bellows; a boat's own, see Riga's), `sets` (train), `long` (how long each is), `looks` (the colours: frag), `models`, `picture`,
 * `size` (the files in the city's bake, the picture's sides; `pictures` instead: several, [name, dots high] each, laid one under the other), `cast` (sections with a shadow at once), and what there is: `lines` (a generator that hands back
 * [{ line, set, sign }, ...]) and `parked` ([x, y, z, yaw, climb, kind], its number in the list -> { set, half, sign }: src/world/hel/stations.js).
 * A line says how many it has at once (`count`) and where: `along(k, now)`, m along it, -1 for not there just now; `place(s, into, at)`; `closed`, `metres`.
 */
export function createLines(scene, K, { phone = false, shadows = true, send = () => {}, when = null } = {}) {
  if (!LINES_ON) return null;
  const NAMES = Object.keys(K.units);
  const NEAR = phone ? 55 : 95, CLOSE_BY = phone ? 22 : 36, LOOK = 0.5;       // (how far off the simplest form begins, and a tram's middle one)
  let units = null, casts = null, glows = null, beams = null, wakes = null, started = false, ready = false, clock = 0, wait = 0, now = 0, stood = 0;
  const all = [], live = [], P = new Float64Array(6), eye = new Float64Array(3), O = new THREE.Vector3();
  const CLOSE = 8, close = [], under = [];                 // the sections nearest the camera that drive (the kept picture's boxes, src/temporal.js) and those and the standing ones (the shade under them)

  function* build() {
    const models = yield* bakedModels(K.models), sheet = yield* picture(K, phone ? 0.5 : 1), L = yield* K.lines();
    if (!models || !L) { console.warn(`${K.name}: the trams, trains and boats could not be loaded`); return; }
    for (const { line, k, set, sign } of L) all.push({ line, k, set, long: K.long[set], num: sign, s: -1, was: -1, v: 0, live: false, secs: null });
    const group = new THREE.Group(), mat = lineMaterial(sheet, K);
    group.name = 'trams and trains'; group.matrixAutoUpdate = false;
    const list = {};
    for (const name of NAMES) {
      const u = K.units[name], cap = u.boat ? [6, 10] : u.half ? K.caps?.[phone ? 1 : 0] || [phone ? 5 : 8, phone ? 26 : 44, phone ? 12 : 20] : [8, 14];
      const make = (key, room) => {
        const geo = whole(models[key], u), im = new THREE.InstancedMesh(geo, mat, room), on = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4);
        im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); on.setUsage(THREE.DynamicDrawUsage);
        geo.setAttribute('aLive', on);
        im.count = 0; im.boundingSphere = ANYWHERE; im.matrixAutoUpdate = false; im.receiveShadow = shadows; im.name = `line ${key}`;
        if (phone) haze.inAside(im, false);                  // (a computer's paint and water mirror them)
        group.add(im);
        return { im, m: im.instanceMatrix.array, on: on.array, live: on, n: 0, room };
      };
      const fine = make(name, cap[0]);
      yield;
      list[name] = { ...u, fine, half: u.half ? make(`${name}mid`, cap[2]) : fine, far: make(`${name}far`, cap[1]), by: u.half ? CLOSE_BY : NEAR };
      yield;
    }
    // what throws their shadow: a plain box a section, in the shadow pass alone
    if (shadows) {
      const g = new THREE.BoxGeometry(1, 1, 1), im = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ vertexColors: false }), K.cast || 40);
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      im.count = 0; im.boundingSphere = ANYWHERE; im.matrixAutoUpdate = false; im.castShadow = true; im.userData.shadowOnly = true; im.name = 'line shadows';
      haze.inAside(im, false); group.add(im); MOVING.add(im);
      casts = { im, m: im.instanceMatrix.array, n: 0, room: K.cast || 40 };
    }
    glows = glowPiece(); beams = beamPiece();
    yield;
    wakes = wakePiece();
    group.add(glows.mesh, beams.mesh, wakes.mesh);
    scene.add(group);
    units = list; ready = true;
  }
  // the glow round each lamp: the street lamps' own program (lightrays.js), its corners' places written as the lamps go
  function glowPiece() {
    const n = GLOWS * 6, g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), cor = new Float32Array(n * 4), tint = new Float32Array(n * 4), Q = [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1];
    for (let i = 0; i < n; i++) { cor[i * 4] = Q[(i % 6) * 2]; cor[i * 4 + 1] = Q[(i % 6) * 2 + 1]; cor[i * 4 + 3] = 0.2; }
    const A = (name, a, k) => { const b = new THREE.BufferAttribute(a, k); if (name !== 'corner' && name !== 'crowd') b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(name, b); return b; };
    const at = A('position', pos, 3), col = A('tint', tint, 4);
    A('corner', cor, 4); A('crowd', new Float32Array(n), 1);
    g.setDrawRange(0, 0);
    const mesh = new THREE.Mesh(g, rayMaterial());
    mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 3; mesh.name = 'line lamps';
    haze.inAside(mesh, false);
    return { mesh, g, pos, tint, at, col, n: 0 };
  }
  function beamPiece() {
    const n = BEAMS * 4, g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), uv = new Float32Array(n * 2), I = [];
    for (let i = 0; i < BEAMS; i++) { uv.set([0, 0, 1, 0, 1, 1, 0, 1], i * 8); I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }
    const at = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage), tint = new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('position', at); g.setAttribute('color', tint); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(I); g.setDrawRange(0, 0);
    const map = beamPicture();
    send(map);
    const mat = lampMat(fogBlack(new THREE.MeshBasicMaterial({ map, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })));
    const mesh = new THREE.Mesh(g, mat);
    mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 2.5; mesh.name = 'line headlights';
    haze.inAside(mesh, false);
    return { mesh, g, pos, at, col, tint, n: 0 };
  }
  // (how strong a light on the ground is, and its colour)
  const tinted = (i, r, g, b) => { const F = beams.col; for (let o = i * 12, k = 0; k < 4; k++) { F[o++] = r; F[o++] = g; F[o++] = b; } };
  function wakePiece() {
    const n = WAKES * ROWS * 2, g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), I = [];
    for (let i = 0; i < n; i++) { nor[i * 3 + 1] = 1; uv[i * 2] = i % 2; uv[i * 2 + 1] = Math.floor((i % (ROWS * 2)) / 2) / (ROWS - 1); }
    for (let w = 0; w < WAKES; w++) for (let i = 0; i < ROWS - 1; i++) { const a = w * ROWS * 2 + i * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); }
    const at = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('position', at); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(I); g.setDrawRange(0, 0);
    const map = wakePicture();
    send(map);
    const mesh = new THREE.Mesh(g, keepWet(new THREE.MeshLambertMaterial({ map, color: new THREE.Color(1.7, 1.75, 1.85), transparent: true, alphaTest: 0.01, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
    mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.receiveShadow = shadows; mesh.renderOrder = 2.4; mesh.name = 'boat wakes';
    haze.inAside(mesh, false);
    return { mesh, g, pos, at, n: 0 };
  }

  // a parked one: a line of its own with one place on it, the front of what stands there, whose middle is at (x, y, z)
  function parked(p, i) {
    const [x, y, z, yaw, climb] = p, { set, half, sign = 0 } = K.parked(p, i), dx = Math.cos(yaw), dz = -Math.sin(yaw);
    const line = { closed: true, along: () => half, place(s, P, o) { P[o] = x + dx * s; P[o + 1] = y + climb * s; P[o + 2] = z + dz * s; } };
    all.push({ line, k: 0, set, long: K.long[set], num: sign, s: -1, was: -1, v: 0, live: false, secs: null, still: true, stood: false });
  }

  // which of them are near enough to be asked after in every frame
  function look(cx, cz, reach) {
    live.length = 0;
    while (stood < PARKED.length) parked(PARKED[stood], stood++);
    for (let i = 0; i < all.length; i++) {
      const a = all[i], s = a.line.along(a.k, now);
      let is = false;
      if (s >= 0) { a.line.place(s - a.long / 2, P, 0); const dx = P[0] - cx, dz = P[2] - cz, r = reach + a.long / 2 + 15; is = dx * dx + dz * dz < r * r; }
      if (is) {
        if (!a.live) { a.live = true; a.was = -1; a.v = 0; a.secs ||= K.sets[a.set].map((q) => ({ a, q, u: null, x: 0, y: 0, z: 0, dx: 1, dy: 0, dz: 0, on: false, d: 0, met: 0, thru: false, m: new THREE.Matrix4(), g: new THREE.Matrix4(), matrixWorld: null, road: new Float64Array(5), a0: 0, a1: 0 })); for (const c of a.secs) c.matrixWorld = c.m; }
        live.push(a);
      } else a.live = false;
    }
  }

  // one section stood on its two points: its place, its way, its matrix
  function stand(c, s) {
    const q = c.q, line = c.a.line, sa = s - q[1], sb = s - q[3];
    if (!line.closed && (Math.min(sa, sb) < 0 || Math.max(sa, sb) > line.metres)) return false;
    line.place(sa, P, 0); line.place(sb, P, 3);
    let dx = P[0] - P[3], dy = P[1] - P[4], dz = P[2] - P[5];
    const l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    dx /= l; dy /= l; dz /= l;
    c.u ||= units[q[0]];
    c.x = P[3] - dx * q[4]; c.y = P[4] - dy * q[4]; c.z = P[5] - dz * q[4]; c.dx = dx; c.dy = dy; c.dz = dz;
    // (its own way, upright to it as the road leans along, level across)
    const h = Math.sqrt(dx * dx + dz * dz) || 1, rx = -dz / h, rz = dx / h, e = c.m.elements;
    e[0] = dx; e[1] = dy; e[2] = dz; e[4] = -dx * dy / h; e[5] = h; e[6] = -dz * dy / h; e[8] = rx; e[9] = 0; e[10] = rz; e[12] = c.x; e[13] = c.y; e[14] = c.z;
    if (c.u.boat) {                                                 // (on the water: up and down, and from side to side)
      const f = now % 6283 + c.a.k * 1.7, w = c.u.roll * (0.7 * Math.sin(f * 1.1) + 0.3 * Math.sin(f * 1.9)), k = Math.sqrt(1 - w * w);
      e[4] = -rx * w; e[5] = k; e[6] = -rz * w; e[8] = rx * k; e[9] = w; e[10] = rz * k; e[13] += c.u.rise * Math.sin(f * 0.8);
    }
    return true;
  }
  // how far the sections before and behind one with joints are turned against it, for its bellows and its wheels (a last one stands turned round)
  const turned = (c, p) => { if (!p || !p.on) return 0; const f = p.q[1] > p.q[3] ? -1 : 1; return Math.atan2(f * (p.dz * c.dx - p.dx * c.dz), f * (p.dx * c.dx + p.dz * c.dz)); };
  function bend(secs) { for (let j = 0; j < secs.length; j++) { const c = secs[j]; if (c.u !== null && c.u.joint) { c.a0 = turned(c, secs[j - 1]); c.a1 = turned(c, secs[j + 1]); } } }
  const lay = (F, o, e, ax, az) => { F[o] = e[0]; F[o + 1] = e[1]; F[o + 2] = e[2]; F[o + 3] = 0; F[o + 4] = e[4]; F[o + 5] = e[5]; F[o + 6] = e[6]; F[o + 7] = 0; F[o + 8] = e[8]; F[o + 9] = e[9]; F[o + 10] = e[10]; F[o + 11] = 0; F[o + 12] = e[12] - ax; F[o + 13] = e[13]; F[o + 14] = e[14] - az; F[o + 15] = 1; };
  function cast(c, ax, az) {
    if (casts.n >= casts.room) return;
    const F = casts.m, o = casts.n++ * 16, e = c.m.elements, u = c.u, L = 2 * u.hl, H = u.h - 0.35, W = 2 * u.hw, y = 0.35 + H / 2;
    for (let i = 0; i < 3; i++) { F[o + i] = e[i] * L; F[o + 4 + i] = e[4 + i] * H; F[o + 8 + i] = e[8 + i] * W; }
    F[o + 3] = F[o + 7] = F[o + 11] = 0; F[o + 15] = 1;
    F[o + 12] = e[12] - ax + e[0] * u.mid + e[4] * y; F[o + 13] = e[13] + e[1] * u.mid + e[5] * y; F[o + 14] = e[14] - az + e[2] * u.mid + e[6] * y;
  }
  function glow(c, u, y, v, r, g, b, k, ax, az) {
    if (glows.n >= GLOWS || k <= 0.01) return;
    const e = c.m.elements, i = glows.n++ * 6;
    let x0 = e[12] - ax + e[0] * u + e[4] * y + e[8] * v, y0 = e[13] + e[1] * u + e[5] * y, z0 = e[14] - az + e[2] * u + e[6] * y + e[10] * v;
    // (brought a little nearer to the eye, or the bulge of the nose beside a lamp would cut its glow off)
    const X = eye[0] - ax - x0, Y = eye[1] - y0, Z = eye[2] - az - z0, near = Math.min(0.5, 0.8 / (Math.sqrt(X * X + Y * Y + Z * Z) || 1));
    x0 += X * near; y0 += Y * near; z0 += Z * near;
    for (let j = i; j < i + 6; j++) { const p = j * 3, t = j * 4; glows.pos[p] = x0; glows.pos[p + 1] = y0; glows.pos[p + 2] = z0; glows.tint[t] = r; glows.tint[t + 1] = g; glows.tint[t + 2] = b; glows.tint[t + 3] = k; }
  }
  // the light on the road before a tram: from its nose on along its own way
  function beam(c, s, ax, az) {
    if (beams.n >= BEAMS) return;
    const line = c.a.line, F = beams.pos;
    tinted(beams.n, 1, 1, 1);
    let o = beams.n++ * 12;
    line.place(s + 0.6, P, 0); line.place(s + 17, P, 3);
    let dx = P[3] - P[0], dz = P[5] - P[2];
    const l = Math.sqrt(dx * dx + dz * dz) || 1;
    dx /= l; dz /= l;
    for (let i = 0; i < 4; i++) {
      const j = i > 1 ? 3 : 0, w = (i > 1 ? 4.6 : 1.7) * (i === 0 || i === 3 ? -1 : 1);
      F[o++] = P[j] - dz * w - ax; F[o++] = P[j + 1] + 0.07; F[o++] = P[j + 2] + dx * w - az;
    }
  }
  // the lanterns' light on the water beside a boat, out to both sides
  function pool(c, ax, az) {
    const u = c.u, F = beams.pos, rx = -c.dz, rz = c.dx;
    for (let g = -1; g < 2 && beams.n < BEAMS; g += 2) {
      tinted(beams.n, 0.42, 0.27, 0.13);
      let o = beams.n++ * 12;
      for (let i = 0; i < 4; i++) {
        const v = g * (i > 1 ? u.hw + u.pool : u.hw * 0.8), w = u.hl * (i > 1 ? 0.95 : 0.7) * (i === 0 || i === 3 ? g : -g);
        F[o++] = c.x + c.dx * w + rx * v - ax; F[o++] = c.y + 0.05; F[o++] = c.z + c.dz * w + rz * v - az;
      }
    }
  }
  // a boat's wake, along the way it came
  function wake(c, s, ax, az) {
    const q = c.u.wake, far = q[0] * Math.min(1.2, c.a.v / q[1]);
    if (wakes.n >= WAKES || far < 1.5) return;
    const line = c.a.line, F = wakes.pos;
    let o = wakes.n++ * ROWS * 6, x = 0, z = 0;
    line.place(s + 0.5, P, 0); x = P[0]; z = P[2];
    for (let i = 0; i < ROWS; i++) {
      const d = far * i / (ROWS - 1);
      line.place(s - 0.3 - d, P, 0);
      const dx = x - P[0], dz = z - P[2], l = Math.sqrt(dx * dx + dz * dz) || 1, w = c.u.hw * 0.55 + d * q[2], rx = -dz / l * w, rz = dx / l * w;
      x = P[0]; z = P[2];
      F[o++] = x - rx - ax; F[o++] = P[1] + 0.03; F[o++] = z - rz - az; F[o++] = x + rx - ax; F[o++] = P[1] + 0.03; F[o++] = z + rz - az;
    }
  }
  const sent = (a, n) => { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; };

  const api = {
    // as a place: builds itself in the queue the first time it is asked (when: not before the car is somewhere near them)
    update(car) { if (!started && (!when || (car && when(car.x, car.z)))) { started = true; jobs.add(build, 'trams and trains'); } },
    // every frame, before the drawing: `second` of the clock the players share, the camera, how far the haze lets see
    frame(second, dt, camera, reach) {
      if (!ready) return;
      // (that clock comes in whole milliseconds and is set right now and then: followed evenly, or a tram would twitch by a hand's breadth)
      const off = second - clock - dt;
      clock = Math.abs(off) > 1 ? second : clock + dt + off * Math.min(1, dt * 0.6);
      now = api.at ?? clock;
      const e = camera.matrixWorld.elements, cx = e[12], cy = e[13], cz = e[14], fx = -e[8], fy = -e[9], fz = -e[10];
      eye[0] = cx; eye[1] = cy; eye[2] = cz;
      reach = Math.min(reach, 1400);
      wait -= dt;
      if (wait <= 0 || (cx - O.x) * (cx - O.x) + (cz - O.z) * (cz - O.z) > 900) { wait = LOOK; O.set(cx, cy, cz); look(cx, cz, reach); }
      const ax = Math.round(cx / CELL) * CELL, az = Math.round(cz / CELL) * CELL;
      for (let i = 0; i < NAMES.length; i++) { const u = units[NAMES[i]]; u.fine.n = u.half.n = u.far.n = 0; }
      glows.n = beams.n = wakes.n = 0; if (casts) casts.n = 0;
      close.length = under.length = 0;
      for (let i = 0; i < live.length; i++) {
        const a = live[i], s = a.line.along(a.k, now);
        if (s < 0) { a.was = -1; for (let j = 0; j < a.secs.length; j++) a.secs[j].on = false; continue; }
        a.v = a.was >= 0 && dt > 0 && s >= a.was && s - a.was < 60 * dt + 0.5 ? (s - a.was) / dt : a.v;
        a.was = a.s = s;
        // (one that stands is stood once)
        if (!a.stood) {
          for (let j = 0; j < a.secs.length; j++) a.secs[j].on = stand(a.secs[j], s);
          bend(a.secs);
          a.stood = a.still;
        }
        for (let j = 0; j < a.secs.length; j++) {
          const c = a.secs[j];
          if (!c.on) continue;
          const u = c.u, x = c.x + c.dx * u.mid - cx, y = c.y + 1.5 - cy, z = c.z + c.dz * u.mid - cz, d = c.d = Math.sqrt(x * x + y * y + z * z);
          if (d > reach + u.hl) continue;
          if (casts && d < 95 && !u.boat) cast(c, ax, az);
          if (d < 70) { nearest(c, under); if (!a.still) nearest(c, close); }
          const lamp = c.q[5];
          if (u.boat && d < 240) { wake(c, s, ax, az); if (u.pool && d < 160) pool(c, ax, az); }
          if (x * fx + y * fy + z * fz < -u.hl - 4) { if (lamp === 1 && d < 60) beam(c, s, ax, az); continue; }
          const t = d < u.by && u.fine.n < u.fine.room ? u.fine : d < NEAR && u.half.n < u.half.room ? u.half : u.far;
          if (t.n >= t.room) continue;
          const o = t.n++, w = o * 4;
          lay(t.m, o * 16, c.m.elements, ax, az);
          t.on[w] = lamp; t.on[w + 1] = a.num; t.on[w + 2] = c.a0; t.on[w + 3] = c.a1;
          if (!lamp) continue;
          if (u.boat) {
            if (d < 170) for (let i = 0; i < u.lights.length; i++) { const l = u.lights[i]; glow(c, l[0], l[1], 0, 1, 0.62, 0.26, l[2], ax, az); } else glow(c, u.lights[0][0], u.lights[0][1], 0, 1, 0.62, 0.26, 0.7, ax, az);
            continue;
          }
          // (its lamps as they look towards the eye; a pair near by, one glow far off)
          const l = lamp > -0.5 && lamp < 0 ? u.red : u.lamp, at = l[2], to = Math.min(1, Math.max(0, ((x * c.dx + y * c.dy + z * c.dz) / d * (at < 0 ? 1 : -1) + 0.05) * 1.6));
          if (to > 0) {
            const w = lamp > 0, k = to * (0.4 + 0.6 * Math.min(1, d / 80));          // (close by the lamps themselves are to be seen in it)
            if (d < 110) { glow(c, at, l[0], l[1], 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 0.95 : 0.5), ax, az); glow(c, at, l[0], -l[1], 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 0.95 : 0.5), ax, az); }
            else glow(c, at, l[0], 0, 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 1.5 : 0.8), ax, az);
          }
          if (lamp > 0 && d < 170) beam(c, s, ax, az);
        }
      }
      for (let i = 0; i < NAMES.length; i++) { const u = units[NAMES[i]]; put(u.fine, ax, az); if (u.half !== u.fine) put(u.half, ax, az); put(u.far, ax, az); }
      if (casts) { const im = casts.im; im.count = casts.n; if (casts.n) sent(im.instanceMatrix, casts.n); moveTo(im, ax, az); }
      glows.g.setDrawRange(0, glows.n * 6); glows.mesh.visible = glows.n > 0;
      if (glows.n) { sent(glows.at, glows.n * 6); sent(glows.col, glows.n * 6); moveTo(glows.mesh, ax, az); }
      beams.g.setDrawRange(0, beams.n * 6); beams.mesh.visible = beams.n > 0;
      if (beams.n) { sent(beams.at, beams.n * 4); sent(beams.tint, beams.n * 4); moveTo(beams.mesh, ax, az); }
      wakes.g.setDrawRange(0, wakes.n * (ROWS - 1) * 6); wakes.mesh.visible = wakes.n > 0;
      if (wakes.n) { sent(wakes.at, wakes.n * ROWS * 2); moveTo(wakes.mesh, ax, az); }
    },
    // Our own car against them, every frame while driving. Each section is a box on its way that nothing slows: the car is put out of it by the shortest way,
    // takes on its speed that way, and before its nose is pushed aside as well, or it would ride along in front of it. A car it has pinned against a house for a
    // third of a second, or that was put down where one stands, it goes through, until the two are clear of one another.
    tick(car, dt) {
      if (!ready || !close.length) return;
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = -fz, rz = fx, hl = car.halfLen, hw = car.halfWid;
      for (let i = 0; i < close.length; i++) {
        const c = close[i], u = c.u;
        if (u.boat) continue;
        const h = Math.sqrt(c.dx * c.dx + c.dz * c.dz) || 1, tx = c.dx / h, tz = c.dz / h;
        const dx = car.x - c.x - c.dx * u.mid, dz = car.z - c.z - c.dz * u.mid, r = u.hl + u.hw + hl + hw;
        if (dx * dx + dz * dz > r * r) { c.met = 0; c.thru = false; continue; }
        const along = dx * tx + dz * tz, up = car.y - c.y - c.dy * (u.mid + along);
        if (up > u.h - 0.3 || up < -2.2) { c.met = 0; c.thru = false; continue; }
        // (how deep they stand in one another along the tram's way, across it, along the car's, across it: the least is the way out)
        const across = dz * tx - dx * tz, ff = Math.abs(fx * tx + fz * tz), fr = Math.abs(rx * tx + rz * tz), cf = dx * fx + dz * fz, cr = dx * rx + dz * rz;
        const p0 = u.hl + hl * ff + hw * fr - Math.abs(along), p1 = u.hw + hl * fr + hw * ff - Math.abs(across), p2 = hl + u.hl * ff + u.hw * fr - Math.abs(cf), p3 = hw + u.hl * fr + u.hw * ff - Math.abs(cr);
        const deep = Math.min(p0, p1, p2, p3);
        if (deep <= 0) { c.met = Math.max(0, c.met - dt); c.thru = false; continue; }
        if (c.thru) continue;
        let nx, nz;
        if (deep === p0) { const g = along >= 0 ? 1 : -1; nx = tx * g; nz = tz * g; } else if (deep === p1) { const g = across >= 0 ? 1 : -1; nx = -tz * g; nz = tx * g; }
        else if (deep === p2) { const g = cf >= 0 ? 1 : -1; nx = fx * g; nz = fz * g; } else { const g = cr >= 0 ? 1 : -1; nx = rx * g; nz = rz * g; }
        const vx = car.vx * fx + car.vy * rx, vz = car.vx * fz + car.vy * rz, V = c.a.v, into = -((vx - tx * V) * nx + (vz - tz * V) * nz), step = (Math.abs(into) + V) * dt * 1.5 + 0.3;
        if (!c.met && deep > 1 + step) { c.thru = true; continue; }
        c.met += deep > step - 0.05 ? dt : dt * 0.02;
        if (c.met > 0.35) { c.thru = true; continue; }
        car.x += nx * (deep + 0.01); car.z += nz * (deep + 0.01);
        if (into <= 0) continue;
        const j = Math.min(30, into * 1.15);
        let wx = vx + nx * j, wz = vz + nz * j;
        // (met by its front: off to the side the car stands on)
        if (V > 0.5 && nx * tx + nz * tz > 0.6) {
          const g = across >= 0 ? 1 : -1, need = Math.min(4, 1.5 + V * 0.3) - (wz * tx - wx * tz) * g;
          if (need > 0) { wx -= tz * g * need; wz += tx * g * need; }
        }
        car.vx = wx * fx + wz * fz; car.vy = wx * rx + wz * rz;
        // (and turned by where it is hit: at the middle of the nose, or by its own corner along the side)
        const nf = nx * fx + nz * fz, nr = nx * rx + nz * rz, g = along >= 0 ? u.hl : -u.hl, end = Math.abs(nx * tx + nz * tz) > 0.6;
        const lf = end ? Math.max(-hl, Math.min(hl, g * (tx * fx + tz * fz) - cf)) : -hl * Math.max(-1, Math.min(1, nf * 5)), lr = end ? Math.max(-hw, Math.min(hw, g * (tx * rx + tz * rz) - cr)) : -hw * Math.max(-1, Math.min(1, nr * 5));
        car.yawRate += Math.max(-1.5, Math.min(1.5, (lf * nr - lr * nf) * j * 0.15));
        car.hit = Math.max(car.hit, j);
      }
    },
    // whether a tram or a train goes by within r metres of a place (a flock of pigeons beside the rails asks: src/world/birds.js)
    passing(x, z, r) {
      for (let i = 0; i < close.length; i++) {
        const c = close[i], u = c.u, dx = x - c.x, dz = z - c.z, along = dx * c.dx + dz * c.dz, over = Math.max(0, Math.abs(along - u.mid) - u.hl), side = Math.max(0, Math.abs(dz * c.dx - dx * c.dz) - u.hw);
        if (!u.boat && c.a.v > 0.5 && over * over + side * side < r * r) return true;
      }
      return false;
    },
    // The boxes the kept picture and the corner shade go by (src/temporal.js, src/corner.js), nearest first: `mover(section, lo, hi, road)`
    close, under, box(c, lo, hi) { const u = c.u; lo.set(u.mid - u.hl - 0.15, -0.2, -u.hw - 0.25); hi.set(u.mid + u.hl + 0.15, u.h + 0.15, u.hw + 0.25); const r = c.road; r[0] = c.x; r[1] = c.y; r[2] = c.z; const h = c.dx * c.dx + c.dz * c.dz || 1; r[3] = c.dy * c.dx / h; r[4] = c.dy * c.dz / h; return r; },
    info: () => ({ ready, all: all.length, live: live.length, near: close.length, clock: now, list: live.map((a) => ({ ref: a.line.ref, k: a.k, s: Math.round(a.s), v: +a.v.toFixed(1), x: Math.round(a.secs[0].x), z: Math.round(a.secs[0].z), y: +a.secs[0].y.toFixed(2) })) }),
    all, at: null,         // (`at`: a second of a test's own, held)
  };
  function put(t, ax, az) { const im = t.im; im.count = t.n; if (t.n) { sent(im.instanceMatrix, t.n); sent(t.live, t.n); } moveTo(im, ax, az); }
  function moveTo(o, ax, az) { const e = o.matrixWorld.elements, f = o.matrix.elements; e[12] = f[12] = ax; e[14] = f[14] = az; }
  function nearest(c, list) {
    let i = Math.min(list.length, CLOSE);
    if (i === CLOSE && list[i - 1].d <= c.d) return;
    if (i < CLOSE) list.push(c); else i--;
    for (; i > 0 && list[i - 1].d > c.d; i--) list[i] = list[i - 1];
    list[i] = c;
    if (list !== close) return;
    // (the same with its middle for its origin: src/corner.js)
    const e = c.g.elements, u = c.u.mid; c.g.copy(c.m); e[12] += e[0] * u; e[13] += e[1] * u; e[14] += e[2] * u;
  }
  return api;
}
