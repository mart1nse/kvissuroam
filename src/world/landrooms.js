// The rooms behind the windows (src/world/rooms.js) in what Blender made of Helsinki and Hämeenlinna: the landmarks, the houses beside
// Helsinki Thunder, the ferries (26 Dec 2026, Martin: "warm windows", "life behind windows", "add also to the racetracks"). Their glass is
// faces of a baked model (parts `glass` and `panes`, src/world/tln/bake.js) and says nothing of windows, so as such a model comes its faces that
// touch one another in one plane are taken together: a window, whose middle and size go to its corners, and the program draws a room for it as the
// houses' does. A long one is as many rooms side by side as fit. What is no window (a railing, a lantern's side, a roof light) stays glass.
// No picture and no piece more; one program a kind of glass in place of the plain one.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { LIT_GLSL, ROOM, ROOM_GLSL, ROOMS, hash } from './rooms.js';

export const STEPS = 250;                                        // (a corner's figures: 4 mm)
export const SPLIT = 1.55, SHOP = 3;                             // (half as wide as a room, a shop: a wide window is several)
// homes on the upper floors (a ship's cabins); elsewhere offices
const HOMES = /aleksi|kaivokatu|kauppatori|asematori|asemaaukio|^tori|kappeli|thunder|star$|silja|viking|vabafronts|oldtown|trisbrali|kalnciema|^tapa-(lai|pikk|valve|pollu|linn|meie|yleviste)|^(wasa|alberta\d|elizabetes|kuuni7|veski5|kuperjanovi5|tyymian|lai34|aksi.*|pargi.*|pollu.*|vahe|pilli|keskus|viljandi)$/;
// trains, trams and what stands at a fair have no rooms
const NONE = /^(rolling|railcars|metro|life|linnanmaki|vantaa|army|harbour|lennusadam|maarja|jaani|katoliku|kirik|linnus|kallio|temppeli|uspenski|hmlkirkko|vanaja|lava|kevili|laulu|laululava|things|fkthings|pit|paddock|tapa(cross|paddock|-train|-vedur|-wagons|-perroon|-oigeusu|-jakobi)|tv.*|doms|petera|linnahall|nevski|oleviste|jana|gertrude|katedrale|bastejkalns|brivibas|zviedruvarti|river|ships|lines|(vansu|salu|akmens|dienvidu|dzelzcels|kruunu)\d|bik.*|velodrome|start|elva35b|elis|muur-.*|sild|.*in)$/;

// (a house whose lamps are mostly on: Vantaa's race control; the Wasa's restaurant: a café's rooms on its ground floor)
const OWN = { vantaahouses: 12, wasa: 6 };

export const hasRooms = (part, name) => ROOMS && (part === 'glass' || part === 'panes') && !NONE.test(name.slice(name.lastIndexOf('/') + 1));      // (`tartu/bake/laululava`: any city's)

const find = (up, i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
// triangles `from` to `to`: corners in one place and one plane belong together (`at`: the first corner of each place), and a triangle's three
function join(P, A, I, from, to, up, at) {
  for (let t = from; t < to; t++) {
    const i = I[t], first = I[t - t % 3];
    if (Math.abs(A[i * 4 + 1]) > 38) { up[find(up, i)] = find(up, first); continue; }           // (a slope or a roof)
    const way = Math.round((Math.atan2(A[i * 4], A[i * 4 + 2]) / Math.PI + 1) * 15.5);
    const key = ((Math.round(P[i * 3] * 100) + 32768) * 65536 + Math.round(P[i * 3 + 2] * 100) + 32768) * 2097152 + (Math.round(P[i * 3 + 1] * 100) + 32768) * 32 + way;
    let o = at.get(key);
    if (o === undefined) at.set(key, o = i);
    const a = find(up, i), b = find(up, o), c = find(up, first);
    up[a] = b; up[c] = b;
  }
}
// corner i into its window's box: along the wall, up it, and the plane it is in
function grow(P, A, i, r, box) {
  const l = Math.sqrt(A[i * 4] ** 2 + A[i * 4 + 2] ** 2) || 1, u = (P[i * 3] * A[i * 4 + 2] - P[i * 3 + 2] * A[i * 4]) / l, y = P[i * 3 + 1], q = r * 4;
  if (u < box[q]) box[q] = u; if (u > box[q + 1]) box[q + 1] = u;
  if (y < box[q + 2]) box[q + 2] = y; if (y > box[q + 3]) box[q + 3] = y;
}

// a glass shape's windows, for a queued job, before it goes to the card. Its own list `userData.shops`: the ground floor's wide ones as
// [middle x, foot y, z, the wall's way, width, number, house], for the light they throw on the pavement (src/world/alive.js).
// `shopsToo` false: no window of it is a shop's, however wide; `own`: its house's number (which says what shop it is, how many windows are lit)
export function* roomSteps(geo, name, shopsToo = true, own = 0) {
  const P = geo.attributes.position.array, A = (geo.attributes.normal.data || geo.attributes.normal).array, I = geo.index.array, n = P.length / 3;
  const up = new Int32Array(n), at = new Map(), box = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { up[i] = i; box[i * 4] = box[i * 4 + 2] = 1e6; box[i * 4 + 1] = box[i * 4 + 3] = -1e6; }
  for (let t = 0; t < I.length; t += 900) { join(P, A, I, t, Math.min(I.length, t + 900), up, at); if (jobs.late()) yield; }
  // (glass that bends over from upright is no window, all of it: a pane with a room behind some of its corners alone)
  for (let i = 0; i < n; i++) { const r = find(up, i); if (Math.abs(A[i * 4 + 1]) <= 38) grow(P, A, i, r, box); else box[r * 4 + 1] = 1e6; }
  if (jobs.late()) yield;
  const house = own || OWN[name] || [...name].reduce((h, c) => hash(h, c.charCodeAt(0)), 7) & 1023, home = HOMES.test(name);
  const pane = new Int16Array(n * 4), room = new Uint16Array(n * 2), shops = [];
  let low = 1e6;
  for (let r = 0; r < n; r++) if (up[r] === r && box[r * 4 + 3] - box[r * 4 + 2] > 1.6 && box[r * 4 + 2] < low) low = box[r * 4 + 2];
  for (let i = 0; i < n; i++) {
    const r = find(up, i), q = r * 4, w = box[q + 1] - box[q], h = box[q + 3] - box[q + 2];
    if (!(w > 0.7 && h > 0.95 && w < 120 && h < 60)) continue;
    const l = Math.sqrt(A[i * 4] ** 2 + A[i * 4 + 2] ** 2), nx = A[i * 4] / l, nz = A[i * 4 + 2] / l, um = (box[q] + box[q + 1]) / 2, ym = (box[q + 2] + box[q + 3]) / 2;
    const kind = shopsToo && box[q + 2] < low + 1.5 && (w > 1.7 && h > 1.7 || w > 1 && h > 2.2) ? 3 : home ? 0 : 1, win = hash(Math.round(um * 7) + 900, Math.round(ym * 5) + 400);
    pane[i * 4] = (P[i * 3] * nz - P[i * 3 + 2] * nx - um) * STEPS; pane[i * 4 + 1] = (P[i * 3 + 1] - ym) * STEPS;
    pane[i * 4 + 2] = w / 2 * STEPS; pane[i * 4 + 3] = h / 2 * STEPS;
    room[i * 2] = win; room[i * 2 + 1] = house * 4 + kind;
    if (kind === 3 && i === r) { const d = P[i * 3] * nx + P[i * 3 + 2] * nz; shops.push([um * nz + d * nx, box[q + 2], d * nz - um * nx, Math.atan2(nx, nz), w, win, house]); }
    if ((i & 1023) === 1023 && jobs.late()) yield;
  }
  geo.setAttribute('aPane', new THREE.BufferAttribute(pane, 4)); geo.setAttribute('aRoom', new THREE.BufferAttribute(room, 2));
  geo.userData.shops = shops;
}

// the panes of a shape whose glass is only a colour (Ahvenisto's buildings, src/world/hml/paddock.js: `rgb` its three bytes, `to` the
// colour they get): taken out of it, whose lists are written shorter, into a shape of their own as roomSteps wants it; null where it has none
export function takeGlass(geo, rgb, to = rgb) {
  const L = ['position', 'normal', 'color', 'uv', 'uv1'].map((n) => geo.attributes[n]).filter(Boolean), c = geo.attributes.color.array, n = c.length / 3, out = [];
  const glass = (i) => { for (let k = 0; k < 3; k++) if (Math.abs(c[i * 3 + k] * 255 - rgb[k]) > 0.6) return false; return true; };
  let keep = 0;
  const from = [];
  for (let i = 0; i < n; i += 3) if (glass(i)) out.push(i); else from.push(i);
  if (!out.length) return null;
  const P = geo.attributes.position.array, N = geo.attributes.normal.array, m = out.length * 3, g = new THREE.BufferGeometry();
  const pos = new Float32Array(m * 3), nor = new Int8Array(m * 4), col = new Uint8Array(m * 4), idx = new Uint16Array(m);
  for (let i = 0; i < m; i++) {
    const o = out[(i / 3) | 0] + i % 3;
    for (let k = 0; k < 3; k++) { pos[i * 3 + k] = P[o * 3 + k]; nor[i * 4 + k] = N[o * 3 + k] * 127; col[i * 4 + k] = to[k]; }
    col[i * 4 + 3] = 255; idx[i] = i;
  }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
  g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  for (const i of from) { for (const a of L) { const z = a.itemSize; a.array.copyWithin(keep * z, i * z, (i + 3) * z); } keep += 3; }
  for (const a of L) { a.array = a.array.slice(0, keep * a.itemSize); a.count = keep; }
  return g;
}

// how many shops side by side a long window is (the program says the same)
export const shopRooms = (w) => Math.max(1, Math.floor(w / 6 + 0.5));
// the shapes that stand in the world now with such windows, each with where it was put: shape -> { x, z, cos, sin, shops }
export const LIT_PLACES = new Map();
export function placeRooms(geo, x, y, z, yaw) {
  if (!geo.userData.shops?.length || LIT_PLACES.has(geo)) return;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  LIT_PLACES.set(geo, geo.userData.shops.map(([u, h, v, way, w, win, house]) => ({ x: x + u * c + v * s, y: y + h, z: z - u * s + v * c, yaw: way + yaw, w, win, house, sheet: null })));
  geo.addEventListener('dispose', () => LIT_PLACES.delete(geo));
}

// the glass drawn with them. A shape without windows (a copy, a lot) has no such corners, and nothing of it is a room
// `lone` (src/world/frontrooms.js): each pane stands by itself before a front that has its windows already, so an unlit one is not drawn at all,
// one numbered 4096 and more is always lit, and all of them fade out by `far` m
export function roomGlass(m, part, { lone = false, far = 0 } = {}) {
  const plain = THREE.MeshLambertMaterial.prototype.onBeforeCompile;
  m.onBeforeCompile = (sh) => {
    plain?.call(m, sh);
    Object.assign(sh.uniforms, ROOM);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aPane; attribute vec2 aRoom; varying vec4 vPane; flat varying vec2 vRoom; varying vec3 vInto;${lone ? ` flat varying float vLit; varying float vNear;
        ${LIT_GLSL}` : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
        {
          mat4 at = modelMatrix;
          #ifdef USE_INSTANCING
          at = modelMatrix * instanceMatrix;
          #endif
          vec3 n = normalize(mat3(at) * vec3(normal.x, 0.0, normal.z) + vec3(0.0, 0.0, 1e-6)), e = (at * vec4(transformed, 1.0)).xyz - cameraPosition;
          vPane = aPane.z > 1.5 ? aPane / ${STEPS}.0 : vec4(0.0); vRoom = aRoom; vInto = vec3(e.x * n.z - e.z * n.x, e.y, -dot(e, n));
          ${lone ? `int about = int(aRoom.y + 0.5);
          vLit = (about >= 4096 ? 1.0 : roomLit(int(aRoom.x + 0.5), (about >> 2) & 1023, (about & 3) == 3 ? 3 : 0));
          vNear = 1.0 - smoothstep(${(far * 0.75).toFixed(1)}, ${far.toFixed(1)}, length(e));
          if (vLit < 0.004) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);` : ''}
        }`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec4 vPane; flat varying vec2 vRoom; varying vec3 vInto; vec3 roomGlow = vec3(0.0);${lone ? ' flat varying float vLit; varying float vNear;' : ''}
        ${ROOM_GLSL}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        {
          float px = max(length(dFdx(vPane.xy)), length(dFdy(vPane.xy)));
          if (vPane.z > 0.3 && vInto.z > 0.01) {
            int about = int(vRoom.y + 0.5);
            kKind = about & 3; kHouse = (about >> 2) & 1023;
            vec2 q = vPane.xy, hf = vPane.zw, n = max(vec2(1.0), floor(vec2(hf.x / (kKind == 3 ? ${SHOP}.0 : ${SPLIT}), hf.y > 2.6 ? hf.y / 1.8 : 1.0) + 0.5)), c = hf * 2.0 / n, k = clamp(floor((q + hf) / c), vec2(0.0), n - 1.0);
            q += hf - (k + 0.5) * c; hf = c * 0.5;
            kWin = int(vRoom.x + 0.5) + int(k.x) * 37 + int(k.y) * 101;
            kLit = ${lone ? 'vLit * vNear' : 'roomLit(kWin, kHouse, kKind == 3 ? 3 : 0)'};
            vec3 face;
            roomGlow = roomBehind(q, hf, vInto.xy / vInto.z, max(px, 0.0005), face);
            diffuseColor.rgb = mix(diffuseColor.rgb, face, 0.8 * kLit);
          }
        }`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n        totalEmissiveRadiance += roomGlow;');
  };
  m.customProgramCacheKey = () => `rooms in ${part}`;
  return m;
}

// the Estonian landmarks' glass (src/world/tartu/landmarks.js), one material for all of them
let land = null;
export function landGlass() {
  if (!land) { land = new THREE.MeshLambertMaterial({ vertexColors: true }); land.userData.glassWin = true; roomGlass(land, 'glass'); }
  return land;
}
