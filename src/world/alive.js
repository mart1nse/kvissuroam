// What is lit in the streets of Helsinki and Hämeenlinna, and of Estonia's cities where they have what came later (EE_MORE) (26 Dec 2026, Martin, of the northern lights look of both: "warm windows and
// lanterns definitely, not too dramatic with the gold and red", "shop signs and neon"). `?alive=0` without.
//  - the light that falls out of what is lit: before a shop's window, a home's on the ground floor, a stair's glass door, under a lantern,
//    a shop's sign and a neon sign, on the setts and on the wall round it. One list of sheets laid on the ground, those near the car alone,
//    written again in the work queue as it goes. Where a window is, and which, is told by the houses' own parts (GLOW in
//    src/world/rooms.js), and by the landmarks' glass (src/world/landrooms.js); whether it is lit now is asked in the program by the rule the window itself is drawn by.
//    It is drawn twice (a phone once): the ground made brighter by it, so the stones and joints it falls on stand out in it, and a little
//    light added, which alone would lie over them like a mist.
//  - neon and old painted signs (src/world/../../tools/hel/blender/neon.py) on the walls that have shops: upright ones at a wall's end, a
//    word over the windows, a round one on an arm. Which word goes by the shops that are there. The light is in the picture; one sign in
//    three has a tube that is not quite well, and never by much.
//  - only for the eye: a car meets nothing of it.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { GLOW, LAMP, LIT_GLSL, ROOM, ROOMS, askRooms, hash, roomClock } from './rooms.js';
import { LIT_PLACES, shopRooms } from './landrooms.js';
import { SIGNS, signLight } from './signs.js';
import { canvasPage } from './packfront.js';
import { fogBlack } from '../fogblack.js';
import { haze, roundPlaces } from '../still.js';
import { EE_MORE, RIGA } from '../city.js';

const STEP = 7;                                // m the car goes before the lists are written again
const N = 11;                                  // (figures of a part: src/world/partkit.js)
// (as the screen shows them, not as light adds up)
const WARM = [1, 0.58, 0.2], HALL = [1, 0.66, 0.32], SHOP = [1, 0.64, 0.28], LANTERN = [1, 0.56, 0.18];

// the signs of the picture, in its order (tools/hel/blender/neon.py), each with the light it throws; where: 'x y w h' in 1024ths
const RED = [1, 0.16, 0.08], PINK = [1, 0.28, 0.5], GREEN = [0.2, 1, 0.45], AMBER = [1, 0.55, 0.16], ICE = [0.45, 0.8, 1], BLUE = [0.25, 0.4, 1], TURQ = [0.2, 0.95, 0.85], LAMPLIT = [1, 0.66, 0.36];
const BLADE = [ICE, GREEN, AMBER, PINK, RED, TURQ, PINK, ICE], ARM = [AMBER, RED, ICE, AMBER, PINK, AMBER, GREEN, BLUE], WORD = [AMBER, PINK, GREEN, AMBER, ICE, TURQ, RED, PINK];
// what a shop's own sign says -> its upright sign, its sign on an arm, its word on the wall (-1: it has none)
// (Riga has its own neon and iron signs, src/world/riga/oldtown.js: the light on its pavements alone comes from here)
const TRADES = RIGA ? [] : EE_MORE ? [
  [/hotell?\b|hostel|külaliste/i, 0, -1, -1], [/(?<!auto|vet.*)apteek|benu/i, 1, -1, -1], [/kohvik|\bcaf|coffee|caff|gelato/i, 2, 1, 0], [/\bkino|teater|cinamon|apollo/i, 3, -1, 7],
  [/pagar|leiva|saia|kondiiter/i, 2, 0, 3], [/pizz|resto|grill|kebab|sushi|burger|kitchen|bistro|söögi|kõrts/i, 4, -1, 6], [/\b(baar|bar|pub|pubi)\b|baar$|õlle|beer/i, 5, -1, 1], [/\blill|floris/i, 6, -1, 2],
  [/juuks|ilusalong|barber(?!i)|\bhair/i, -1, 4, 4], [/raamat(?!ukogu)|\bbook/i, -1, -1, 5], [/optik|prilli|silmaj|instrumentar/i, -1, 2, -1], [/\bkell|kuldm|\behte|juveel|goldtime/i, -1, 3, -1], [/kingsep|\bking[aia]|jalats|võtme/i, -1, 5, -1], [/muusik|plaadi/i, 7, 7, -1],
] : [
  [/hotel|scandic|radisson|sokos|forenom/i, 0, -1, -1], [/apteek|pharma/i, 1, -1, -1], [/kahvi|caf|coffee|espresso|konditor/i, 2, 1, 0], [/elokuv|kino|cinema|teatter|theatre/i, 3, -1, 7],
  [/leipom|bakery|pulla/i, 2, 0, 3], [/pizz|ravintol|restaurant|ristorante|grill|kebab|sushi|burger|kitchen|bistro|picnic/i, 4, -1, 6], [/\b(bar|pub)\b|baari|beer|olut|kapakka/i, 5, -1, 1], [/kukka|flower|floris/i, 6, -1, 2],
  [/parturi|kampaam|hair|barber|hius|m room/i, -1, 4, 4], [/kirja|book/i, -1, -1, 5], [/optik|instrumentar|silm|näkö|specsav/i, -1, 2, -1], [/kello|kulta|jewel|watch/i, -1, 3, -1], [/suutari|kenkä|shoe|avain/i, -1, 5, -1], [/musiik|music|levy|record|soitin/i, 7, 7, -1],
];

// ------------------------------------------------------------------ the sheets of light
// (before Estonia's bright evening two thirds of what a northern night has: three red shops in a row had the whole of Viru red)
const EASY = EE_MORE || RIGA ? ' * 0.65' : '';
const spillMat = (mul, phone) => {
  const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });
  fogBlack(m);
  if (mul) m.blendSrc = THREE.DstColorFactor;
  const fog = m.onBeforeCompile;
  m.onBeforeCompile = (s) => {
    fog?.(s);
    s.uniforms.uRooms = ROOM.uRooms;
    s.vertexShader = `attribute vec4 aS; attribute vec4 aC; in ivec3 aI; varying vec4 vS; varying vec3 vC;\n${LIT_GLSL}${FLICKER}\n` + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      float lit = aI.z < 4 ? roomLit(aI.x, aI.y, aI.z) : aI.z == 9 ? flicker(aI.x) : 1.0;
      vS = aS; vC = aC.rgb * lit;
      // (its few corners cut through a pavement that falls two ways: drawn 3 % nearer to the eye along its own way, so at the same place on the screen but
      // before stones up to a hand's breadth over it; one sheet in ten had a hard edge where it went under)
      gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - min(0.03, 1.2 / length(mvPosition.xyz))), 1.0);
      if (lit < 0.02) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);`);
    // aS: along the wall and out from it (m), half the window's width, under 0 a lamp's reach
    s.fragmentShader = 'varying vec4 vS; varying vec3 vC;\n' + s.fragmentShader.replace('#include <color_fragment>', `
      float e;
      if (vS.z < 0.0) { float r = dot(vS.xy, vS.xy) / (vS.z * vS.z); e = max(0.0, 1.0 - r); e = e * e / (1.0 + 7.0 * r); }
      else {
        // a window's: as wide as it at the wall, wider and softer out from it
        float v = max(vS.y, 0.0), s = 0.22 + 0.42 * v;
        e = smoothstep(vS.z + s, vS.z - s, abs(vS.x) + 0.06 * v) * exp(-v * 0.55) * smoothstep(vS.w * 1.0, vS.w * 1.0 + 0.5, v + 0.45) * smoothstep(5.2, 3.6, v);
        // the window's own bars in it: the lamp stands some way into the room, so they fan out from the wall, wider and softer the further; one across where the
        // window's middle bar lands (a home's in halves or thirds, a shop's one every 1.3 m or so)
        float wide = 1.0 + v * 0.3, n = max(floor(2.0 * vS.z / (vS.w > 0.0 ? 0.72 : 1.35) + 0.5), 1.0), pane = 2.0 * vS.z / n, soft = 0.02 + 0.045 * v;
        float at = (vS.x / wide + vS.z) / pane, near = abs(at - floor(at + 0.5)) * pane, inner = step(0.5, at) * step(at, n - 0.5);
        float bar = inner * (1.0 - smoothstep(0.035, 0.045 + soft, near)) / (1.0 + 3.0 * soft);
        if (vS.w > 0.0) bar = max(bar, (1.0 - smoothstep(0.06, 0.3, abs(v - 2.1))) * 0.62);
        e *= 1.0 - 0.8 * bar;
      }
      diffuseColor = vec4(pow(vC * ${mul ? '1.0' : phone ? '0.48' : '0.4'}, vec3(2.2)) * e${EASY}, 1.0);`);
  };
  m.customProgramCacheKey = () => `spill${mul ? 1 : 0}`;
  return m;
};
// a tube that is not quite well: one in three trembles a little, one in twelve goes half down now and then
const FLICKER = `
  float flicker(int seed) {
    float t = uRooms.y, r = float(rH(seed, 17)) / 1024.0;
    if (r > 0.33) return 1.0;
    float a = floor(t * 11.0), n = mix(float(rH(int(a) & 1023, seed)), float(rH((int(a) + 1) & 1023, seed)), fract(t * 11.0)) / 1024.0;
    float spell = smoothstep(0.55, 0.7, sin(t * 0.37 + r * 90.0) * 0.5 + 0.5);
    return 1.0 - 0.13 * n * spell - (r < 0.085 ? 0.42 * spell * smoothstep(0.62, 0.8, n) : 0.0);
  }`;

const VROWS = [0.02, 0.8, 1.7, 2.8, 4.0, 5.4];

export function createAlive(scene, world, { phone = false, send = null, parts = () => null } = {}) {
  if (!ROOMS) return null;
  askRooms(phone);
  if (typeof location !== 'undefined' && /[?&]alive=0\b/.test(location.search)) return { detail() {}, update() { roomClock(performance.now()); } };
  const REACH = phone ? 38 : 62, MAX_V = phone ? 1800 : 5200, MAX_I = MAX_V * 5;
  const P = new Float32Array(MAX_V * 3), S = new Float32Array(MAX_V * 4), C = new Uint8Array(MAX_V * 4), K = new Int32Array(MAX_V * 3), I = new Uint16Array(MAX_I);
  const geo = new THREE.BufferGeometry();
  const ints = new THREE.BufferAttribute(K, 3);
  ints.gpuType = THREE.IntType;
  for (const [n, a] of [['position', new THREE.BufferAttribute(P, 3)], ['aS', new THREE.BufferAttribute(S, 4)], ['aC', new THREE.BufferAttribute(C, 4, true)], ['aI', ints]]) { a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, a); }
  geo.setIndex(new THREE.BufferAttribute(I, 1).setUsage(THREE.DynamicDrawUsage));
  geo.setDrawRange(0, 0);
  roundPlaces(geo, P, 3, 0);
  const sheets = (phone ? [false] : [true, false]).map((mul, k) => {
    const m = new THREE.Mesh(geo, spillMat(mul, phone));
    m.name = `light on the ground ${k}`; m.renderOrder = -3 + k; m.matrixAutoUpdate = false;
    haze.inAside(m, false);
    return m;
  });
  const neon = RIGA ? { begin() {}, put() {}, end() {}, info: () => ({}), told: true, mesh: null } : createNeon(phone, send);

  let nv = 0, ni = 0, lx = 1e9, lz = 1e9, busy = false, there = false, seen = -1, last = 0, late = 0;
  const made = new WeakMap(), marks = new Map();                  // (what one house's list came to; a square's shop signs)

  // ---- one thing's sheets, as plain figures: corners of 14 (place, aS, colour, the three whole numbers), then its triangles
  const put = (o, x, y, z, u, v, hw, w, c, k, win, house, kind) => { o.push(x, y, z, u, v, hw, w, Math.min(255, c[0] * k * 255), Math.min(255, c[1] * k * 255), Math.min(255, c[2] * k * 255), win, house, kind); };
  // (as high as the highest within r of it: a sheet is drawn in few corners, and between two of them it may not sink into a kerb)
  const ground = (x, z, r) => Math.max(world.topAt(x, z), world.topAt(x + r, z), world.topAt(x - r, z), world.topAt(x, z + r), world.topAt(x, z - r)) + 0.035;
  function windowSheet(o, x, z, yaw, hw, low, c, k, win, house, kind) {
    const nx = Math.sin(yaw), nz = Math.cos(yaw), ux = nz, uz = -nx, W = hw + 1.5;
    for (const v of VROWS) for (let i = 0; i < 4; i++) {
      const u = (i / 1.5 - 1) * W, px = x + ux * u + nx * v, pz = z + uz * u + nz * v;
      put(o, px, ground(px, pz, 0.6), pz, u, v, hw, low, c, k, win, house, kind);
    }
    return 6;
  }
  function pool(o, x, z, R, c, k, win, kind) {
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const u = (i / 1.5 - 1) * R, v = (j / 1.5 - 1) * R; put(o, x + u, ground(x + u, z + v, R * 0.3), z + v, u, v, -R, 0, c, k, win, 0, kind); }
    return 4;
  }
  // (on a wall, round what hangs there)
  function halo(o, x, y, z, yaw, R, c, k, win, kind) {
    const nx = Math.sin(yaw), nz = Math.cos(yaw);
    for (let j = 0; j < 2; j++) for (let i = 0; i < 4; i++) { const u = (i / 1.5 - 1) * R, v = (j * 2 - 1) * R; put(o, x + nz * u + nx * 0.05, y + v, z - nx * u + nz * 0.05, u, v, -R, 0, c, k, win, 0, kind); }
    return 2;
  }

  // ---- a square's shop signs: place, wall's way, size, colour, words
  function signsOf(s) {
    if (!SIGNS.data) return null;
    const key = `${s.sx}_${s.sz}`;
    let l = marks.get(key);
    if (l) return l;
    marks.set(key, l = []);
    const own = s.vec && s.vec.signs, D = SIGNS.data, a = own ? own.list : D.sectors[key], texts = own ? own.texts : D.texts;
    if (a) for (let i = 0; i < a.length; i += D.stride) if (a[i] === 0 && !world.signSkip?.(a[i + 1], a[i + 3])) l.push({ x: a[i + 1], y: a[i + 2], z: a[i + 3], yaw: a[i + 4] * Math.PI / 180, w: a[i + 5], h: a[i + 6], text: texts[a[i + 7]], style: a[i + 8], sheet: null });
    return l;
  }
  // (in Estonia's narrow lanes by a shop on that very wall: one watchmaker hung a clock on both sides of Pärnu's Rüütli)
  const trade = (l, x, z, yaw) => {
    let best = null, d0 = EE_MORE ? 200 : 400;
    for (const q of l) { const d = (q.x - x) ** 2 + (q.z - z) ** 2; if (d < d0 && (!EE_MORE || Math.cos(q.yaw - yaw) > 0.6)) { const t = TRADES.find((r) => r[0].test(q.text)); if (t) { best = t; d0 = d; } } }
    return best;
  };

  // ---- one house's (in steps: a window's light asks the ground's height at 120 places, a long house has dozens of them, some 20 ms on a busy computer)
  function* houseLights(items, s) {
    const o = [], rows = [], signs = [], l = signsOf(s) || [];
    for (let i = 0; i < items.length; i += N) {
      if (items[i] !== GLOW) continue;
      if (jobs.late()) yield;
      const x = items[i + 1], y = items[i + 2], z = items[i + 3], yaw = items[i + 4], win = items[i + 5] - items[i + 10] * 1024, house = items[i + 6], w = items[i + 7], lamp = items[i + 8];
      const h = hash(win & 0xffff, house), nx = Math.sin(yaw), nz = Math.cos(yaw), g = world.topAt(x + nx, z + nz);
      if (lamp === LAMP.shop) rows.push(windowSheet(o, x, z, yaw, w / 2, 0, SHOP, 0.95, win, house, 3), 4);
      else if (lamp <= LAMP.office) { if (y - g > 0.2 && y - g < 2.4) rows.push(windowSheet(o, x, z, yaw, w / 2, 0.9, WARM, 0.6, win, house, lamp), 4); }
      else if (lamp === LAMP.stairs) rows.push(windowSheet(o, x, z, yaw, w / 2, 0, HALL, 0.62, 0, 0, 4), 4);
      else if (lamp === LAMP.lantern) rows.push(pool(o, x + nx * 0.7, z + nz * 0.7, 3.4, LANTERN, 0.85, 0, 4), 4, halo(o, x, y, z, yaw, 1.7, LANTERN, 0.8, 0, 4), 4);
      else if (lamp === LAMP.wall) {
        // a wall with shops in it: L m long, its first floor at y
        const L = w, nf = items[i + 5], ux = nz, uz = -nx, t = trade(l, x, z, yaw), r = h / 1024, end = r > 0.5 ? 1 : -1;
        const say = (kind, n, sx, sy, sz, c, k, R) => { signs.push(kind, n, sx, sy, sz, yaw, house + n); rows.push(halo(o, sx - nx * (kind > 1 ? 0.1 : 0), sy, sz - nz * (kind > 1 ? 0.1 : 0), yaw, R, c, k, house + n, 9), 4, pool(o, sx + nx, sz + nz, R * 2.0, c, k * 0.72, house + n, 9), 4); };
        let blade = t ? t[1] : -1;
        if (blade < 0 && L > 9 && nf > 2 && h % 5 === 0) blade = [2, 4, 5, 7][h & 3];
        if (blade >= 0 && nf > 2) { const u = end * (L / 2 - 0.42); say(0, blade, x + ux * u, y + 0.35 + 1.24, z + uz * u, BLADE[blade], 0.75, 2.3); }
        const arm = t && t[2] >= 0 ? t[2] : L > 5 && (h >> 2) % 3 === 0 ? [0, 1, 3, 4, 5, 6, 7, 1][h >> 5 & 7] : -1;
        if (arm >= 0) { const u = -end * (L / 2 - 0.5); say(1, arm, x + ux * u, Math.min(y - 0.2, g + 3.6), z + uz * u, ARM[arm], 0.6, 1.6); }
        // (a word or an old board over the windows where no shop has its own sign)
        if (L > 6) {
          const u = -end * L * (0.12 + 0.16 * r), px = x + ux * u, pz = z + uz * u;
          const free = !l.some((q) => (q.x - px) ** 2 + (q.z - pz) ** 2 < 14 + q.w * q.w * 0.3 && Math.abs(q.y - y) < 2.2), n = t && t[3] >= 0 ? t[3] : -1;
          if (free && n >= 0) say(2, n, px, y + 0.12, pz, WORD[n], 0.7, 2.1); else if (free && h % 3 === 0) say(3, h >> 3 & 7, px, y + 0.1, pz, LAMPLIT, 0.6, 1.9);
        }
      }
    }
    return { o: Float64Array.from(o), rows, signs, g: footOf(o) };
  }
  // (a sheet's own ground, asked again before it is laid once more: the pavement may have come after it was worked out)
  // (asked some way out from the wall: right at its foot no pavement lies, and a sheet stayed 5 cm under the stones that had come over it)
  function footOf(o) {
    for (let i = 0; i < o.length; i += 13) if (o[i + 5] > 0 && o[i + 4] > 1.5) return [o[i], o[i + 2], world.topAt(o[i], o[i + 2])];
    return null;
  }
  const sunk = (m) => m.g !== null && Math.abs(world.topAt(m.g[0], m.g[1]) - m.g[2]) > 0.02;
  function signLights(q) {
    const o = [], c = signLight(q.style), nx = Math.sin(q.yaw), nz = Math.cos(q.yaw), R = Math.min(3.4, 1.1 + q.w * 0.55), rows = [halo(o, q.x - nx * 0.06, q.y, q.z - nz * 0.06, q.yaw, R, c, 0.5, 0, 4), 4];
    if (q.y - world.topAt(q.x + nx, q.z + nz) < 7) rows.push(pool(o, q.x + nx * 1.3, q.z + nz * 1.3, Math.min(5, R * 1.7), c, 0.42, 0, 4), 4);
    return { o: Float64Array.from(o), rows, signs: [], g: [q.x + nx * 1.3, q.z + nz * 1.3, world.topAt(q.x + nx * 1.3, q.z + nz * 1.3)] };
  }
  // (a landmark's ground floor: a long window is shops side by side, each lit or not by itself)
  function placeLights(q) {
    const o = [], rows = [], nx = Math.sin(q.yaw), nz = Math.cos(q.yaw), n = shopRooms(q.w), w = q.w / n, g = world.topAt(q.x + nx * 1.2, q.z + nz * 1.2);
    if (q.y - g < 1.7 && q.y - g > -1.5) for (let i = 0; i < n; i++) { const u = (i + 0.5) * w - q.w / 2; rows.push(windowSheet(o, q.x + nz * u, q.z - nx * u, q.yaw, w / 2, Math.max(0, q.y - g), SHOP, 0.9, q.win + i * 37, q.house, 3), 4); }
    return { o: Float64Array.from(o), rows, signs: [], g: [q.x + nx * 1.2, q.z + nz * 1.2, g] };
  }
  // (a lamp on a wall beside a track, src/world/walllamps.js: its light on the wall and in a wide pool under it)
  function lampLights(q) {
    const o = [], nx = Math.sin(q.yaw), nz = Math.cos(q.yaw), g = world.topAt(q.x + nx, q.z + nz), h = Math.max(1, q.y - g), R = Math.min(6, 1.6 + h * 1.15);
    const rows = [halo(o, q.x, q.y - 0.1, q.z, q.yaw, 1.6, LANTERN, 0.8, 0, 4), 4, pool(o, q.x + nx * (q.out + R * 0.3), q.z + nz * (q.out + R * 0.3), R, LANTERN, 0.9, 0, 4), 4];
    return { o: Float64Array.from(o), rows, signs: [], g: [q.x + nx, q.z + nz, g] };
  }
  function squareOf(x, z) {
    for (const s of world.sectors.values()) if (x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1) return s.state === 'ready' ? s : null;
    return null;
  }
  function lay(m) {
    const o = m.o, n = o.length / 13;
    if (nv + n > MAX_V || ni + n * 5 > MAX_I) return false;
    let q = nv;
    for (let r = 0; r < m.rows.length; r += 2) {
      const a = m.rows[r], b = m.rows[r + 1];
      for (let j = 0; j < a - 1; j++) for (let i = 0; i < b - 1; i++) { const v = q + j * b + i; I[ni++] = v; I[ni++] = v + b; I[ni++] = v + 1; I[ni++] = v + 1; I[ni++] = v + b; I[ni++] = v + b + 1; }
      q += a * b;
    }
    for (let i = 0, p = 0; i < n; i++, nv++) {
      P[nv * 3] = o[p]; P[nv * 3 + 1] = o[p + 1]; P[nv * 3 + 2] = o[p + 2];
      S[nv * 4] = o[p + 3]; S[nv * 4 + 1] = o[p + 4]; S[nv * 4 + 2] = o[p + 5]; S[nv * 4 + 3] = o[p + 6];
      C[nv * 4] = o[p + 7]; C[nv * 4 + 1] = o[p + 8]; C[nv * 4 + 2] = o[p + 9]; C[nv * 4 + 3] = 255;
      K[nv * 3] = o[p + 10]; K[nv * 3 + 1] = o[p + 11]; K[nv * 3 + 2] = o[p + 12];
      p += 13;
    }
    return true;
  }

  function* fill(x, z) {
    const near = [], kit = parts();
    nv = ni = 0; neon.begin();
    if (kit) for (let i = 0; i < kit.near.length; i++) { const h = kit.near[i], d = Math.sqrt((h.x - x) ** 2 + (h.z - z) ** 2) - h.r; if (d < (phone ? 80 : 130)) near.push({ d, h, q: null }); }
    const size = world.meta.sector.size;
    for (const s of world.sectors.values()) {
      if (s.state !== 'ready') { marks.delete(`${s.sx}_${s.sz}`); continue; }
      if (Math.max(s.x0 - x, x - s.x0 - size, s.z0 - z, z - s.z0 - size) > REACH) continue;
      for (const q of signsOf(s) || []) { const d = Math.sqrt((q.x - x) ** 2 + (q.z - z) ** 2); if (d < REACH) near.push({ d, h: null, q }); }
      if (jobs.late()) yield;                                       // (a square's signs are told the first time it comes near)
    }
    for (const l of LIT_PLACES.values()) for (let i = 0; i < l.length; i++) { const q = l[i], d = Math.sqrt((q.x - x) ** 2 + (q.z - z) ** 2); if (d - q.w / 2 < REACH) near.push({ d, h: null, q }); }
    near.sort((a, b) => a.d - b.d);
    yield;
    for (const e of near) {
      let m = null;
      if (e.q) m = e.q.sheet !== null && !sunk(e.q.sheet) ? e.q.sheet : e.q.sheet = e.q.lamp ? lampLights(e.q) : e.q.win === undefined ? signLights(e.q) : placeLights(e.q);
      else {
        const items = e.h.items;
        if (!items) continue;
        m = made.get(items);
        if (!m || sunk(m)) {
          const s = squareOf(e.h.x, e.h.z);
          if (!s) continue;
          made.set(items, m = yield* houseLights(items, s));
        }
      }
      if (e.d < REACH) lay(m);
      for (let i = 0; i < m.signs.length; i += 7) neon.put(m.signs, i);
      if (jobs.late()) yield;
    }
    geo.setDrawRange(0, ni); roundPlaces(geo, P, 3, ni ? nv : 0);
    for (const [n, k] of [['position', 3], ['aS', 4], ['aC', 4], ['aI', 3]]) { const a = geo.attributes[n]; a.clearUpdateRanges(); a.addUpdateRange(0, nv * k); a.needsUpdate = true; }
    geo.index.clearUpdateRanges(); geo.index.addUpdateRange(0, ni); geo.index.needsUpdate = true;
    neon.end();
    if (!there) { there = true; for (const m of sheets) scene.add(m); }
    if (neon.mesh && !neon.mesh.parent) scene.add(neon.mesh);
    busy = false;
  }

  return {
    // (on a computer's bottom rungs the light is added alone, not laid over the ground's own colour first: one drawing of the sheets, not two)
    detail(k) { if (sheets.length > 1) sheets[0].visible = k >= 0.6; },
    info: () => ({ sheets: nv, triangles: ni / 3, ...neon.info() }), sheets, neon,
    // (how many of each kind of LAMP the houses near the car told of)
    lamps() { const n = {}; for (const h of parts()?.near || []) for (let i = 0; h.items && i < h.items.length; i += N) if (h.items[i] === GLOW) n[h.items[i + 8]] = (n[h.items[i + 8]] || 0) + 1; return n; },
    update(car) {
      const now = performance.now();
      roomClock(now);
      if (!car || busy) return;
      // (again where the car has gone on, where the houses' parts have been told anew, or where a landmark has told of its shops: those come last)
      const n = (parts()?.near.length ?? 0) + LIT_PLACES.size * 4096, gone = Math.max(Math.abs(car.x - lx), Math.abs(car.z - lz));
      // (and twice more where it has been put down: the pavement comes after the houses)
      if (gone > 60) late = 2;
      if (gone < STEP && !((n !== seen || !neon.told) && now - last > 1200) && !(late > 0 && now - last > 3500)) return;
      if (gone < STEP && late > 0) late--;
      if (neon.mesh) neon.told = true;
      seen = n; last = now; lx = car.x; lz = car.z; busy = true;
      const x = car.x, z = car.z;
      jobs.add(function* () { yield* fill(x, z); }, 'light on the pavement');
    },
  };
}

// ------------------------------------------------------------------ neon and painted signs
// (kind: 0 upright on a wall's end, both sides; 1 round, on an arm, both sides; 2 a word, 3 a board, flat on the wall)
function createNeon(phone, send) {
  // (room for as many as there may be of the round ones, which want most: 80 corners and 336 places in the list. A list a little too short sends
  // nothing at all, and the old one then joins the new corners: long beams across the street)
  const MAX = phone ? 26 : 70, V = MAX * 80, P = new Float32Array(V * 3), U = new Float32Array(V * 4), I = new Uint16Array(MAX * 336);
  const geo = new THREE.BufferGeometry();
  for (const [n, a] of [['position', new THREE.BufferAttribute(P, 3)], ['aU', new THREE.BufferAttribute(U, 4)]]) { a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, a); }
  geo.setIndex(new THREE.BufferAttribute(I, 1).setUsage(THREE.DynamicDrawUsage));
  geo.setDrawRange(0, 0);
  roundPlaces(geo, P, 3, 0);
  let nv = 0, ni = 0, n = 0;
  const laid = [];
  const self = { mesh: null, laid, told: false, begin, put, end, info: () => ({ signs: n, neon: !!self.mesh }) };
  let bmp;
  fetch(`${import.meta.env.BASE_URL}data/${EE_MORE ? 'ee' : 'hel'}/neon${phone ? '-s' : ''}.webp`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.blob(); }).then((b) => createImageBitmap(b)).then((b) => { bmp = b; }, () => { bmp = null; });
  jobs.add(function* () {
    while (bmp === undefined) yield 'wait';
    if (!bmp) return;
    const cv = document.createElement('canvas');
    cv.width = bmp.width; cv.height = bmp.height;
    cv.getContext('2d', { willReadFrequently: true }).drawImage(bmp, 0, 0); bmp.close();
    const tex = yield* canvasPage(cv);
    tex.anisotropy = phone ? 2 : 4;
    const mat = new THREE.MeshBasicMaterial({ map: tex });
    mat.onBeforeCompile = (s) => {
      s.uniforms.uRooms = ROOM.uRooms;
      // (aU: the picture's place, how bright, the sign's own number: its tubes tremble by it, a side or an arm says under 0)
      s.vertexShader = `attribute vec4 aU; varying float vOn;\n${LIT_GLSL}${FLICKER}\n` + s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n vMapUv = aU.xy; vOn = aU.z * (aU.w < 0.0 ? 1.0 : flicker(int(aU.w + 0.5)));');
      s.fragmentShader = 'varying float vOn;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.rgb *= vOn * 1.35;');
    };
    mat.customProgramCacheKey = () => 'neon sign';
    geo.setAttribute('uv', new THREE.BufferAttribute(new Uint8Array(V * 2), 2));      // (three.js wants one where there is a picture; the place read is aU's)
    const m = new THREE.Mesh(geo, mat);
    m.name = 'neon signs'; m.matrixAutoUpdate = false; m.userData.shadowStill = true;
    send?.(tex); yield;
    self.mesh = m;
  }, 'neon signs');

  function begin() { nv = ni = n = laid.length = 0; }
  const at = (x, y, z, u, v, on, k) => { P[nv * 3] = x; P[nv * 3 + 1] = y; P[nv * 3 + 2] = z; U[nv * 4] = u; U[nv * 4 + 1] = v; U[nv * 4 + 2] = on; U[nv * 4 + 3] = k; return nv++; };
  const quad = (a, b, c, d) => { I[ni++] = a; I[ni++] = b; I[ni++] = c; I[ni++] = a; I[ni++] = c; I[ni++] = d; };
  // a list of signs of seven: kind, which, place, the wall's way, its number
  function put(a, i) {
    if (n >= MAX) return;
    const kind = a[i], k = a[i + 1], x = a[i + 2], y = a[i + 3], z = a[i + 4], yaw = a[i + 5], id = a[i + 6] & 1023, nx = Math.sin(yaw), nz = Math.cos(yaw);
    n++; laid.push(kind, k, x, y, z, yaw);
    const x0 = (kind === 0 || kind === 1 ? k * 128 : (k & 3) * 256) / 1024, y0 = (kind === 0 ? 0 : kind === 1 ? 512 : kind === 2 ? 640 + (k >> 2) * 96 : 832 + (k >> 2) * 96) / 1024, w = (kind < 2 ? 128 : 256) / 1024, h = (kind === 0 ? 512 : kind === 1 ? 128 : 96) / 1024;
    const W = kind === 0 ? 0.62 : kind === 1 ? 0.8 : 2.4, H = kind === 0 ? 2.48 : kind === 1 ? 0.8 : 0.9, T = kind === 0 ? 0.1 : 0.05;
    const dark = [x0 + w * (kind === 1 ? 0.5 : 0.03), 1 - y0 - h * (kind === 1 ? 0.03 : 0.3)];
    if (kind > 1) {
      // flat on the wall, 12 cm off it
      const cx = x + nx * 0.14, cz = z + nz * 0.14, e = 0.004, q = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
      const f = q.map(([s, t]) => at(cx + nz * s * W / 2, y + t * H / 2, cz - nx * s * W / 2, x0 + w * (0.5 + s * (0.5 - e)), 1 - y0 - h * (0.5 - t * (0.5 - e)), 1, id));
      quad(...f);
      for (let j = 0; j < 4; j++) { const [s, t] = q[j], [s2, t2] = q[(j + 1) & 3], b = [[s, t, 0.14], [s2, t2, 0.14], [s2, t2, 0.02], [s, t, 0.02]].map(([a1, b1, o]) => at(x + nx * o + nz * a1 * W / 2, y + b1 * H / 2, z + nz * o - nx * a1 * W / 2, dark[0], dark[1], 0.55, -1)); quad(b[1], b[0], b[3], b[2]); }
      return;
    }
    // out from the wall on two arms: its faces look along the street
    const m = kind === 1 ? 18 : 4, out = 0.16 + W / 2, cx = x + nx * out, cz = z + nz * out, R = kind === 1 ? W * 0.482 : 0;
    const rim = (j) => (kind === 1 ? [Math.sin(j / m * Math.PI * 2) * R, Math.cos(j / m * Math.PI * 2) * R] : [[-W / 2, -H / 2], [W / 2, -H / 2], [W / 2, H / 2], [-W / 2, H / 2]][j]);
    for (const side of [1, -1]) {
      // (read from either side: the picture runs away from the wall on one, towards it on the other)
      const f = [];
      for (let j = 0; j < m; j++) { const [s, t] = rim(j); f.push(at(cx + nx * s + nz * T * side, y + t, cz + nz * s - nx * T * side, x0 + w * (0.5 + side * -s / W * 0.992), 1 - y0 - h * (0.5 - t / H * 0.992), 1, id)); }
      for (let j = 1; j < m - 1; j++) { const turn = (kind === 1) === (side > 0); I[ni++] = f[0]; I[ni++] = f[turn ? j : j + 1]; I[ni++] = f[turn ? j + 1 : j]; }
    }
    const r0 = nv;
    for (let j = 0; j < m; j++) { const [s, t] = rim(j); for (const side of [1, -1]) at(cx + nx * s + nz * T * side, y + t, cz + nz * s - nx * T * side, dark[0], dark[1], 0.6, -1); }
    for (let j = 0; j < m; j++) { const a1 = r0 + j * 2, b1 = r0 + ((j + 1) % m) * 2; quad(a1, a1 + 1, b1 + 1, b1); quad(b1, b1 + 1, a1 + 1, a1); }
    for (const t of kind === 0 ? [-H * 0.36, H * 0.36] : [H * 0.5]) {
      const l = kind === 0 ? 0.17 : 0.16 + W * 0.75, b = [];
      for (const s of [0, 1]) for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) b.push(at(x + nx * l * s + nz * p * 0.018, y + t + q * 0.018, z + nz * l * s - nx * p * 0.018, dark[0], dark[1], 0.4, -1));
      for (let j = 0; j < 4; j++) quad(b[(j + 1) & 3], b[j], b[4 + j], b[4 + ((j + 1) & 3)]);
    }
  }
  function end() {
    geo.setDrawRange(0, ni); roundPlaces(geo, P, 3, ni ? nv : 0);
    for (const [k, w] of [['position', 3], ['aU', 4]]) { const a = geo.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, nv * w); a.needsUpdate = true; }
    geo.index.clearUpdateRanges(); geo.index.addUpdateRange(0, ni); geo.index.needsUpdate = true;
  }
  return self;
}
