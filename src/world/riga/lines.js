// Riga's trams and trains, driving, and its boats, sailing (Martin, 26 Dec 2026, picked from twenty ideas for the city: "1 2 3 4 ...": trams that drive on
// their own rails with headlights and lit windows, trains over the railway bridge, slow boats on the canal and the river with lanterns and a wake).
// `&lines=0` without. Where each of them is at any second follows from the clock all players share (timetable.js; lines.json by tools/riga/lines.py, boats.json
// by tools/riga/boats.py), so everybody looks at the same tram and nothing is sent.
//
// - They are made by the section (bake/lines.bin, tools/riga/blender/lines.py) and each section stands on two points of its line, its bogies or its joints, so
//   a tram bends round a corner as a real one does. All sections of a kind are one piece of copies near the camera and one of a simple form past that; what a
//   section is of (paint, a window, a lamp, the sign) is told by its corners, so all of them are one material and one program.
// - Behind each window its lit room is worked out in the pixel, by where the eye looks through the glass: ceiling with its strips of light, seats, poles,
//   the windows of the other side. Nobody sits there. The front sign writes the line's number.
// - A car does not stop them (they go by the clock, and everybody has to see the same tram): it is a wall that moves, and shoves whoever stands in its way
//   along and off its rails, see `tick`. Each page does that for its own car.
// - A boat is a section like any other, rocking a little; its wake is laid along the way it came and grows with its speed, and its lanterns' light lies on the
//   water beside it.
// Only what is within the haze is worked out each frame, some ten of them; which those are is looked for twice a second. No lists or objects made in a frame.
import * as THREE from 'three';
import { DATA, RIGA_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { fogBlack } from '../../fogblack.js';
import { MOVING } from '../../shadowcache.js';
import { LAMPS, lampMat, rayMaterial } from '../lightrays.js';
import { keepWet } from '../wettop.js';
import { bakedModels } from '../tln/bake.js';
import { Line } from './timetable.js';

const ON = RIGA_PREVIEW && typeof location !== 'undefined' && !/[?&]lines=0/.test(location.search);

// The sections: how far each reaches along and across its own way and up, where its middle is, its room (floor, ceiling, half width) and its sign's foot.
const UNITS = {
  thead: { hl: 5.2, mid: 5.2, hw: 1.24, h: 3.6, room: [0.36, 2.86, 1.2], sign: 2.62, nose: 10.55, lamp: [0.82, 0.72] },
  tmid: { hl: 5.2, mid: 0, hw: 1.24, h: 3.6, room: [0.36, 2.86, 1.2] },
  tatra: { hl: 7, mid: 0, hw: 1.25, h: 3.1, room: [0.86, 2.62, 1.2], sign: 2.46, nose: 7.05, lamp: [1.02, 0.62], red: [1.02, 0.72] },
  vend: { hl: 14.1, mid: 0, hw: 1.42, h: 4.1, room: [0.95, 3.2, 1.36], sign: 3.12, nose: 14.15, lamp: [1.5, 0.72] },
  vmid: { hl: 13, mid: 0, hw: 1.42, h: 4.1, room: [0.95, 3.2, 1.36] },
  eend: { hl: 9.8, mid: 0, hw: 1.72, h: 4.2, room: [1.2, 3.25, 1.66], nose: 9.85, lamp: [1.44, 0.78] },
  emid: { hl: 9.8, mid: 0, hw: 1.72, h: 4.2, room: [1.2, 3.25, 1.66] },
  // (a boat: how it rises and rolls; its wake's length at `v` metres a second and how strongly it opens; where its lanterns glow; how far their light reaches)
  launch: { hl: 4.9, mid: 0.1, hw: 1.25, h: 1.7, room: [0.3, 1.6, 1.05], boat: true, rise: 0.02, roll: 0.02, wake: [24, 2, 0.26], lights: [[-3, 1.55, 0.3], [-0.9, 1.55, 0.34], [1.2, 1.55, 0.3]], pool: 4.2 },
  cruiser: { hl: 18.6, mid: 0, hw: 3.2, h: 8.8, room: [1.55, 3.8, 2.7], boat: true, rise: 0.03, roll: 0.008, wake: [85, 2.8, 0.24], lights: [[-14, 6.1, 0.4], [-8, 6.1, 0.4], [-1, 6.8, 0.36], [3.7, 8.3, 0.4], [11, 4.6, 0.36]], pool: 9 },
  motor: { hl: 3.9, mid: -0.1, hw: 1.3, h: 2.95, room: [0.3, 1.9, 1], boat: true, rise: 0.05, roll: 0.03, wake: [55, 5, 0.3], lights: [[-0.45, 2.82, 0.34]], pool: 0 },
};
const NAMES = Object.keys(UNITS);
// What goes on the line together: each section's kind, and two points of it by how far they are behind the front and where they lie in its own shape; 1 it
// shows its white lamps, -1 those lamps red, -0.25 red ones of its own at its other end, 0 none
const train = (end, mid, n, H, h, e, m) => {
  const L = [[end, H - e[1], e[1], H - e[0], e[0], 1]];
  let s = 2 * H;
  for (let i = 0; i < n; i++, s += 2 * h) L.push([mid, s + h - m, m, s + h + m, -m, 0]);
  L.push([end, s + H + e[1], e[1], s + H + e[0], e[0], -1]);
  return L;
};
const SETS = {
  low: [['thead', 3.1, 7.4, 10.5, 0, 1], ['tmid', 10.5, 5.2, 20.9, -5.2, 0], ['thead', 28.3, 7.4, 20.9, 0, -1]],
  old: [['tatra', 3.8, 3.2, 10.2, -3.2, 1], ['tatra', 18.6, 3.2, 25, -3.2, -0.25]],
  new: train('vend', 'vmid', 2, 14.1, 13, [-12.2, 11.45], 11.1),
  er2: train('eend', 'emid', 3, 10.05, 10.05, [-6.65, 6.65], 6.65),
  launch: [['launch', 1.3, 3.5, 8.3, -3.5, 2]], cruiser: [['cruiser', 6.5, 12, 30.5, -12, 2]], motorboat: [['motor', 1.2, 2.5, 6.2, -2.5, 2]],
};
const LONG = { low: 32, old: 30, new: 110, er2: 101, launch: 10, cruiser: 37, motorboat: 8 };
// (the old four axle trams go on the 10 and, every other one, on the 11 to Mežaparks; of the trains every third is an old one)
const setOf = (ref, tram, k) => (UNITS[ref] || ref === 'motorboat' ? ref : !tram ? (k % 3 === 1 ? 'er2' : 'new') : ref === '10' || (ref === '11' && k % 2) ? 'old' : 'low');

// ---------------------------------------------------------------- what they are made of
const DIGIT = ['0110 1001 1001 1001 1001 1001 0110', '0010 0110 0010 0010 0010 0010 0111', '0110 1001 0001 0010 0100 1000 1111', '1110 0001 0001 0110 0001 0001 1110', '0001 0011 0101 1001 1111 0001 0001',
  '1111 1000 1110 0001 0001 1001 0110', '0110 1000 1110 1001 1001 1001 0110', '1111 0001 0010 0010 0100 0100 0100', '0110 1001 1001 0110 1001 1001 0110', '0110 1001 1001 0111 0001 0001 0110'].map((s) => parseInt(s.replace(/ /g, ''), 2));
const KIND = { paint: 0, glass: 1, lamp: 2, red: 3, sign: 4 };
const VERT = /* glsl */ `
attribute vec4 aKind;      // what this is of; its room's floor, ceiling and half width, or its sign's foot (2 cm a step)
attribute vec2 aLive;      // 1 white lamps, -1 red ones, 2 a boat's; the line's number
varying vec3 vLoc, vLook;
flat varying vec4 vKind;
flat varying vec2 vLive;
`;
const FRAG = /* glsl */ `
uniform float uLamps;
varying vec3 vLoc, vLook;
flat varying vec4 vKind;
flat varying vec2 vLive;
const int DIGIT[10] = int[10](${DIGIT.join(', ')});
// what the eye sees through the glass at p looking along d: the lit room between floor y0 and ceiling y1, w to each side
vec3 lineRoom(vec3 p, vec3 d, float y0, float y1, float w, float px) {
  vec3 far = vec3(0.60, 0.50, 0.37);
  if (px > 0.22) return far;
  p.z = clamp(p.z, -w, w);
  float t = min(d.z > 0.0 ? (w - p.z) / max(d.z, 1e-3) : (w + p.z) / max(-d.z, 1e-3), d.y > 0.0 ? (y1 - p.y) / max(d.y, 1e-3) : (p.y - y0) / max(-d.y, 1e-3));
  t = clamp(t, 0.0, 14.0);
  // (the seats: a row every 0.85 m, two and two with the way between them)
  float su = d.x > 0.0 ? 1.0 : -1.0, n = floor(p.x * su / 0.85) + 1.0, seat = 0.0;
  for (int i = 0; i < 4; i++) {
    float q = (n * 0.85 - p.x * su) / max(abs(d.x), 1e-3);
    if (q >= t) break;
    vec3 h = p + d * q;
    if (h.y < y0 + 1.12 && abs(abs(h.z) - 0.62 * w) < 0.3 * w) { t = q; seat = 1.0; break; }
    n += 1.0;
  }
  vec3 h = p + d * t, c;
  float up = clamp((h.y - y0) / (y1 - y0), 0.0, 1.0);
  if (seat > 0.5) c = mix(vec3(0.16, 0.24, 0.33), vec3(0.30, 0.40, 0.47), smoothstep(0.6, 1.0, (h.y - y0) / 1.12)) * 0.8;
  else if (h.y > y1 - 0.02) c = vec3(0.62, 0.58, 0.50) + vec3(2.0, 1.85, 1.55) * smoothstep(0.10, 0.06, abs(abs(h.z) - 0.42 * w));
  else if (h.y < y0 + 0.02) c = vec3(0.17, 0.155, 0.15);
  else {
    // (the other side: its wall, and its windows with the dusk behind them)
    float u = abs(fract(h.x / 1.5) - 0.5), win = smoothstep(0.30, 0.33, up) * smoothstep(0.92, 0.89, up) * smoothstep(0.46, 0.44, u);
    c = mix(vec3(0.66, 0.60, 0.50) * (0.55 + 0.45 * up), vec3(0.13, 0.14, 0.20), win);
  }
  // (the poles beside the way)
  float zp = d.z > 0.0 ? 0.3 * w : -0.3 * w;
  if (vLive.x < 1.5) for (int i = 0; i < 2; i++) {
    float q = (zp - p.z) / (abs(d.z) < 1e-3 ? 1e-3 : d.z);
    if (q > 0.0 && q < t) {
      vec3 g = p + d * q;
      float a = abs(fract(g.x / 1.7 + 0.25) - 0.5) * 1.7;
      if (g.y > y0 && g.y < y1) c = mix(c, vec3(0.95, 0.66, 0.14), 0.85 * smoothstep(0.02 + px, 0.012, a));
    }
    zp = -zp;
  }
  c *= 0.86 + 0.14 * smoothstep(9.0, 2.0, t);
  return mix(c, far, smoothstep(0.05, 0.22, px));
}
// the sign: the line's number in amber dots
float lineSign(vec2 q, float px) {
  q /= 0.0245;
  int n = int(vLive.y + 0.5), a = n / 10, b = n - a * 10;
  float wide = a > 0 ? 9.0 : 4.0;
  vec2 g = floor(vec2(q.x + wide * 0.5, q.y));
  if (n < 1 || g.x < 0.0 || g.x >= wide || g.y < 0.0 || g.y > 6.0) return 0.0;
  int k = b, x = int(g.x), y = int(g.y);
  if (a > 0) { if (x == 4) return 0.0; if (x < 4) k = a; else x -= 5; }
  float on = float((DIGIT[k] >> (y * 4 + 3 - x)) & 1);
  vec2 f = fract(vec2(q.x + wide * 0.5, q.y)) - 0.5;
  return on * mix(smoothstep(0.5, 0.3, length(f)) * 1.35, 0.8, smoothstep(0.008, 0.02, px));
}
`;
const PAINT = /* glsl */ `#include <color_fragment>
  float lnPx = length(fwidth(vLoc));
  vec3 lnLit = vec3(0.0);
  if (vKind.x > 0.5) {
    float lnK = 0.35 + 0.65 * min(uLamps, 1.6);
    if (vKind.x < 1.5) lnLit = lineRoom(vLoc, normalize(vLoc - vLook), vKind.y * 0.02, vKind.z * 0.02, vKind.w * 0.02, lnPx) * (vLive.x > 1.5 ? vec3(1.0, 0.70, 0.36) : vec3(1.0, 0.88, 0.70)) * lnK;
    else if (vKind.x < 2.5) lnLit = vLive.x > 1.5 ? vec3(2.1, 0.98, 0.26) : vLive.x > 0.5 ? vec3(3.2, 3.0, 2.6) : vLive.x < -0.5 ? vec3(2.2, 0.10, 0.07) : vec3(0.0);
    else if (vKind.x < 3.5) lnLit = vLive.x > 1.5 ? (vLoc.z > 0.0 ? vec3(0.03, 0.95, 0.34) : vec3(1.3, 0.05, 0.04)) : vLive.x > 0.5 ? vec3(0.0) : vec3(2.2, 0.10, 0.07);
    else lnLit = vLive.y > 0.5 ? vec3(2.6, 1.15, 0.22) * lineSign(vec2(vKind.w > 0.5 ? vLoc.z : -vLoc.z, vLoc.y - vKind.y * 0.02 - 0.014), lnPx) : vec3(0.55, 0.36, 0.14);
    if (vKind.x > 1.5) diffuseColor.rgb = vKind.x > 3.5 ? vec3(0.012) : diffuseColor.rgb * 0.45;
  }
`;
// (a lit room and a lamp come through the haze as lights do: a train on the far bridge is a string of them)
const PIERCE = /* glsl */ `#include <fog_fragment>
#ifdef USE_FOG
  gl_FragColor.rgb += min(lnLit, vec3(1.6)) * 0.42 * smoothstep(50.0, 260.0, vFogDepth);
#endif`;
function lineMaterial() {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true }), base = m.onBeforeCompile;
  Object.assign(m.userData, { shared: true, pastel: true, glassWin: true });
  m.onBeforeCompile = function (s, r) {
    base.call(this, s, r);                                    // (the windows' mirror: src/glass.js)
    s.uniforms.uLamps = LAMPS;
    s.vertexShader = VERT + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
  vLoc = position; vKind = aKind; vLive = aLive;
  vLook = (cameraPosition - modelMatrix[3].xyz - instanceMatrix[3].xyz) * mat3(instanceMatrix);`);
    s.fragmentShader = FRAG + s.fragmentShader.replace('#include <color_fragment>', PAINT).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += lnLit;\n#include <emissivemap_fragment>')
      .replace('#include <fog_fragment>', PIERCE);
  };
  m.customProgramCacheKey = () => 'riga lines';
  return m;
}
// a section's parts as one shape
function whole(parts, unit) {
  let n = 0, t = 0;
  for (const { geo } of parts) { n += geo.attributes.position.count; t += geo.index.count; }
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), kind = new Uint8Array(n * 4), idx = new Uint16Array(t);
  let o = 0, i = 0;
  for (const { part, geo } of parts) {
    const p = geo.attributes.position, k = KIND[part] ?? 0, A = geo.attributes.normal, r = unit.room;
    pos.set(p.array, o * 3); nor.set(A.data.array, o * 4); col.set(geo.attributes.color.data.array, o * 4);
    for (let j = 0, q = o * 4; j < p.count; j++, q += 4) {
      kind[q] = k;
      if (k === 1) { kind[q + 1] = Math.round(r[0] * 50); kind[q + 2] = Math.round(r[1] * 50); kind[q + 3] = Math.round(r[2] * 50); }
      else if (k === 4) { kind[q + 1] = Math.round(unit.sign * 50); kind[q + 3] = A.data.array[j * 4] < 0 ? 1 : 0; }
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
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); g.boundingBox = new THREE.Box3(new THREE.Vector3(-1e6, -1e6, -1e6), new THREE.Vector3(1e6, 1e6, 1e6)); g.userData.boxed = true;
  return g;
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
const CELL = 64, GLOWS = 48, BEAMS = 24, WAKES = 6, ROWS = 12;
export function createRigaLines(scene, { phone = false, shadows = true, send = () => {} } = {}) {
  if (!ON) return null;
  const NEAR = phone ? 55 : 95, LOOK = 0.5;
  let lines = null, units = null, casts = null, glows = null, beams = null, wakes = null, started = false, ready = false, clock = 0, wait = 0, now = 0;
  const all = [], live = [], P = new Float64Array(6), O = new THREE.Vector3();
  const close = [], CLOSE = 8;                 // the sections nearest the camera: the shade under them, the kept picture's boxes (src/temporal.js)

  function* build() {
    const get = (name) => fetch(`${DATA}${name}.json`).then((r) => (r.ok ? r.json() : null));
    Promise.all([get('lines'), get('boats')]).then(([a, b]) => { lines = a && b ? [...a, ...b] : false; }, () => { lines = false; });
    const models = yield* bakedModels('lines');
    while (lines === null) yield 'wait';
    if (!models || !lines) { console.warn('Riga: the trams, trains and boats could not be loaded'); return; }
    const L = [];
    for (const d of lines) { L.push(new Line(d)); yield; }
    lines = L;
    for (const line of L) for (let k = 0; k < line.count; k++) {
      const set = setOf(line.ref, line.tram, k);
      all.push({ line, k, set, long: LONG[set], num: Number(line.ref) || 0, s: -1, was: -1, v: 0, live: false, secs: null });
    }
    const group = new THREE.Group(), mat = lineMaterial();
    group.name = 'trams and trains'; group.matrixAutoUpdate = false;
    const list = {};
    for (const name of NAMES) {
      const u = UNITS[name], cap = u.boat ? [6, 10] : name[0] === 't' ? [phone ? 14 : 24, phone ? 26 : 44] : [8, 14];
      const make = (key, room) => {
        const geo = whole(models[key], u), im = new THREE.InstancedMesh(geo, mat, room), on = new THREE.InstancedBufferAttribute(new Float32Array(room * 2), 2);
        im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); on.setUsage(THREE.DynamicDrawUsage);
        geo.setAttribute('aLive', on);
        im.count = 0; im.boundingSphere = ANYWHERE; im.matrixAutoUpdate = false; im.receiveShadow = shadows; im.name = `line ${key}`;
        if (phone) haze.inAside(im, false);                  // (a computer's paint and water mirror them)
        group.add(im);
        return { im, m: im.instanceMatrix.array, on: on.array, live: on, n: 0, room };
      };
      list[name] = { ...u, fine: make(name, cap[0]), far: make(`${name}far`, cap[1]) };
      yield;
    }
    // what throws their shadow: a plain box a section, in the shadow pass alone
    if (shadows) {
      const g = new THREE.BoxGeometry(1, 1, 1), im = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ vertexColors: false }), 24);
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      im.count = 0; im.boundingSphere = ANYWHERE; im.matrixAutoUpdate = false; im.castShadow = true; im.userData.shadowOnly = true; im.name = 'line shadows';
      haze.inAside(im, false); group.add(im); MOVING.add(im);
      casts = { im, m: im.instanceMatrix.array, n: 0, room: 24 };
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

  // which of them are near enough to be asked after in every frame
  function look(cx, cz, reach) {
    live.length = 0;
    for (let i = 0; i < all.length; i++) {
      const a = all[i], s = a.line.along(a.k, now);
      let is = false;
      if (s >= 0) { a.line.place(s - a.long / 2, P, 0); const dx = P[0] - cx, dz = P[2] - cz, r = reach + a.long / 2 + 15; is = dx * dx + dz * dz < r * r; }
      if (is) {
        if (!a.live) { a.live = true; a.was = -1; a.v = 0; a.secs ||= SETS[a.set].map((q) => ({ a, q, u: null, x: 0, y: 0, z: 0, dx: 1, dy: 0, dz: 0, on: false, d: 0, met: 0, thru: false, m: new THREE.Matrix4(), g: new THREE.Matrix4(), matrixWorld: null, road: new Float64Array(5) })); for (const c of a.secs) c.matrixWorld = c.m; }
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
    const e = c.m.elements, x0 = e[12] - ax + e[0] * u + e[4] * y + e[8] * v, y0 = e[13] + e[1] * u + e[5] * y, z0 = e[14] - az + e[2] * u + e[6] * y + e[10] * v, i = glows.n++ * 6;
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
    // as a place: builds itself in the queue the first time it is asked
    update() { if (!started) { started = true; jobs.add(build, 'trams and trains'); } },
    // every frame, before the drawing: `second` of the clock the players share, the camera, how far the haze lets see
    frame(second, dt, camera, reach) {
      if (!ready) return;
      // (that clock comes in whole milliseconds and is set right now and then: followed evenly, or a tram would twitch by a hand's breadth)
      const off = second - clock - dt;
      clock = Math.abs(off) > 1 ? second : clock + dt + off * Math.min(1, dt * 0.6);
      now = api.at ?? clock;
      const e = camera.matrixWorld.elements, cx = e[12], cy = e[13], cz = e[14], fx = -e[8], fy = -e[9], fz = -e[10];
      reach = Math.min(reach, 1400);
      wait -= dt;
      if (wait <= 0 || (cx - O.x) * (cx - O.x) + (cz - O.z) * (cz - O.z) > 900) { wait = LOOK; O.set(cx, cy, cz); look(cx, cz, reach); }
      const ax = Math.round(cx / CELL) * CELL, az = Math.round(cz / CELL) * CELL;
      for (let i = 0; i < NAMES.length; i++) { const u = units[NAMES[i]]; u.fine.n = u.far.n = 0; }
      glows.n = beams.n = wakes.n = 0; if (casts) casts.n = 0;
      close.length = 0;
      for (let i = 0; i < live.length; i++) {
        const a = live[i], s = a.line.along(a.k, now);
        if (s < 0) { a.was = -1; for (let j = 0; j < a.secs.length; j++) a.secs[j].on = false; continue; }
        a.v = a.was >= 0 && dt > 0 && s >= a.was && s - a.was < 60 * dt + 0.5 ? (s - a.was) / dt : a.v;
        a.was = a.s = s;
        for (let j = 0; j < a.secs.length; j++) {
          const c = a.secs[j];
          c.on = stand(c, s);
          if (!c.on) continue;
          const u = c.u, x = c.x + c.dx * u.mid - cx, y = c.y + 1.5 - cy, z = c.z + c.dz * u.mid - cz, d = c.d = Math.sqrt(x * x + y * y + z * z);
          if (d > reach + u.hl) continue;
          if (casts && d < 95 && !u.boat) cast(c, ax, az);
          if (d < 70) nearest(c);
          const lamp = c.q[5];
          if (u.boat && d < 240) { wake(c, s, ax, az); if (u.pool && d < 160) pool(c, ax, az); }
          if (x * fx + y * fy + z * fz < -u.hl - 4) { if (lamp === 1 && d < 60) beam(c, s, ax, az); continue; }
          const t = d < NEAR && u.fine.n < u.fine.room ? u.fine : u.far;
          if (t.n >= t.room) continue;
          const o = t.n++;
          lay(t.m, o * 16, c.m.elements, ax, az);
          t.on[o * 2] = lamp; t.on[o * 2 + 1] = a.num;
          if (!lamp) continue;
          if (u.boat) {
            if (d < 170) for (let i = 0; i < u.lights.length; i++) { const l = u.lights[i]; glow(c, l[0], l[1], 0, 1, 0.62, 0.26, l[2], ax, az); } else glow(c, u.lights[0][0], u.lights[0][1], 0, 1, 0.62, 0.26, 0.7, ax, az);
            continue;
          }
          // (its lamps as they look towards the eye; a pair near by, one glow far off)
          const own = lamp > -0.5 && lamp < 0, to = -(x * c.dx + y * c.dy + z * c.dz) / d * (own ? -1 : 1), k = Math.min(1, Math.max(0, (to + 0.05) * 1.6));
          if (k > 0) {
            const l = own ? u.red : u.lamp, at = own ? -u.nose : u.nose, w = lamp > 0;
            if (d < 110) { glow(c, at, l[0], l[1], 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 0.95 : 0.5), ax, az); glow(c, at, l[0], -l[1], 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 0.95 : 0.5), ax, az); }
            else glow(c, at, l[0], 0, 1, w ? 0.9 : 0.16, w ? 0.74 : 0.12, k * (w ? 1.5 : 0.8), ax, az);
          }
          if (lamp > 0 && d < 170) beam(c, s, ax, az);
        }
      }
      for (let i = 0; i < NAMES.length; i++) { const u = units[NAMES[i]]; put(u.fine, ax, az); put(u.far, ax, az); }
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
    close, box(c, lo, hi) { const u = c.u; lo.set(u.mid - u.hl - 0.15, -0.2, -u.hw - 0.25); hi.set(u.mid + u.hl + 0.15, u.h + 0.15, u.hw + 0.25); const r = c.road; r[0] = c.x; r[1] = c.y; r[2] = c.z; const h = c.dx * c.dx + c.dz * c.dz || 1; r[3] = c.dy * c.dx / h; r[4] = c.dy * c.dz / h; return r; },
    info: () => ({ ready, all: all.length, live: live.length, near: close.length, clock: now, list: live.map((a) => ({ ref: a.line.ref, k: a.k, s: Math.round(a.s), v: +a.v.toFixed(1), x: Math.round(a.secs[0].x), z: Math.round(a.secs[0].z), y: +a.secs[0].y.toFixed(2) })) }),
    all, at: null,         // (`at`: a second of a test's own, held)
  };
  function put(t, ax, az) { const im = t.im; im.count = t.n; if (t.n) { sent(im.instanceMatrix, t.n); sent(t.live, t.n); } moveTo(im, ax, az); }
  function moveTo(o, ax, az) { const e = o.matrixWorld.elements, f = o.matrix.elements; e[12] = f[12] = ax; e[14] = f[14] = az; }
  function nearest(c) {
    let i = Math.min(close.length, CLOSE);
    if (i === CLOSE && close[i - 1].d <= c.d) return;
    if (i < CLOSE) close.push(c); else i--;
    for (; i > 0 && close[i - 1].d > c.d; i--) close[i] = close[i - 1];
    close[i] = c;
    // (the same with its middle for its origin: src/corner.js)
    const e = c.g.elements, u = c.u.mid; c.g.copy(c.m); e[12] += e[0] * u; e[13] += e[1] * u; e[14] += e[2] * u;
  }
  return api;
}
