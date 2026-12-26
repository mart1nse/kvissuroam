// What hangs and shines along an old town's lanes: Riga's (src/world/riga/oldtown.js), and Tartu's, Tallinn's and Pärnu's since the same day (src/world/ee/lanes.js). (26 Dec 2026, Martin, of twenty ideas for the city's ambience: "Do, 1 2 3 4 5 8 9 10 11 12 ..."): iron signs
// on scrolled brackets, small neon, window boxes, lines of lights from house to house, and gateways that stand open on lit courtyards. tools/riga/oldtown.py says where
// (its list, `lanesPlan`: a sign or a neon only at a cafe, a bar or a shop, between two windows); the parts are Blender's (tools/riga/blender/oldtownparts.py), set as copies near the
// car by src/world/partkit.js. The cane chairs, the slates and the barrels of geraniums are props (props.js 78 to 80, streetforms.js), and give way to a car as those do.
//
// A courtyard is no place: a flat arch a hand before nothing, on the house's own wall, whose program looks into a passage and a yard made of nine pictures
// (tools/riga/blender/courtyard.py): the ray from the eye is followed to the passage's wall, its vault or its floor, or out into the yard, past a tree or a table. All
// gateways are one drawing of 17 triangles each, one picture (a phone's half as fine), one program. Nothing here is met by a car, and none of it stands on a street.
import * as THREE from 'three';
import { createPartCopies } from './partkit.js';
import { squareHouses } from './tartu/houseparts.js';
import { DORMER, EDGE, FIREWALL, LOOK, WINDOWLESS } from './tartu/houses.js';
import { frontAt, frontsCount } from './houseskin.js';
import { GATES, IRON, PIECE, coversOf, covered } from './riga/dress.js';
import { haze } from '../still.js';
import { jobs } from '../jobs.js';
import { cardOnly } from './cardonly.js';
import { createCreeper } from './fin/creeper.js';

// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone, whether it casts
const sign = (n) => [n, 62, 12, 40, 6, false, null, 'hung'], neon = (n) => [n, 85, 8, 55, 5, false];
const UNITS = [
  ...['mug', 'pretzel', 'key', 'cat', 'boot', 'fish', 'grapes', 'cup', 'book', 'rooster', 'ship', 'sun', 'mortar', 'clock', 'lampsign'].map(sign),
  ...['nBars', 'nKafe', 'nVins', 'nAlus', 'nGlass', 'nCup', 'nMoon', 'nHeart', 'nNote'].map(neon),
  ['boxRed', 62, 90, 32, 24, false], ['boxPink', 62, 70, 32, 20, false], ['boxWhite', 62, 60, 32, 16, false],
  ['gateway', 130, 18, 80, 8, false], ['grille', 60, 10, 38, 5, false], ['archlamp', 75, 10, 45, 5, false],
];
const U = Object.fromEntries(UNITS.map(([n], k) => [n, k]));
const NEON = [0xff3f8a, 0x35c8ff, 0xff9430, 0xa861ff, 0xff4a3c, 0x46f0a0];          // (pink, cyan, amber, violet, coral, mint)
const BOXES = ['boxRed', 'boxRed', 'boxPink', 'boxWhite'], STONE = [0xcfc3b2, 0xc4b3a0, 0xb9aea6, 0xd8cbb8];
const WALLS = [], C = [], SC = 80, MID = 320, CELL = 40;
const frac = (v) => v - Math.floor(v);

const within = (x, z) => {
  const P = PLAN.town;
  let odd = false;
  for (let i = 0, j = P.length - 2; i < P.length; j = i, i += 2) if ((P[i + 1] > z) !== (P[j + 1] > z) && x < (P[j] - P[i]) * (z - P[i + 1]) / (P[j + 1] - P[i + 1]) + P[i]) odd = !odd;
  return odd;
};
// a page has one old town: its list { town: its outline, signs, neon, strings, gates, ivy }, before the houses' parts are set (src/world/riga/dress.js, `ungated`)
let PLAN = null, B = null;
export function lanesPlan(plan) {
  PLAN = plan;
  const xs = plan.town.filter((_, i) => i % 2 === 0), zs = plan.town.filter((_, i) => i % 2);
  B = [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)];
  for (const q of plan.signs) IRON.push(q);
  for (const g of plan.gates) GATES.push([...g.slice(0, 5), 1e9]);      // (the last figure: the ground there, once it is known)
}

// On a wall somebody has painted by hand after a photograph its windows stand elsewhere than the list thinks: how far along it a thing `half` wide moves to hang clear of them, or null
const SHIFT = [0, 0.5, -0.5, 1, -1, 1.5, -1.5, 2, -2];
function aside(x, z, nx, nz, half) {
  if (!frontAt(x, z, nx, nz)) return 0;
  for (const d of SHIFT) {
    let free = true;
    for (const e of [-half, 0, half]) { const X = x + nz * (d + e), Z = z - nx * (d + e); if (!frontAt(X, Z, nx, nz) || frontAt(X, Z, nx, nz, true)) free = false; }
    if (free) return d;
  }
  return null;
}

// the window boxes of a house: one house in three has some, under all windows of its first floor and every other one over it
function boxes(world, s, D, rows, row0, H, out) {
  const { h, w0, w1, p0 } = H, o = (row0 + D.h32[h * 3 + 2]) * 32, rec = rows[o + 3], seed = rows[o + 19] / 255, X = s.x0 + MID, Z = s.z0 + MID;
  if (rec < 1 || rec > 5 || frac(seed * 17.3 + 0.21) > 0.36 || !within(H.x, H.z)) return;
  const unit = U[BOXES[Math.floor(frac(seed * 9.7) * 4)]], col = [0x6f4a34, 0x3d5a4a, 0x4a4440, (rows[o + 4] << 16) | (rows[o + 5] << 8) | rows[o + 6]][Math.floor(frac(seed * 5.3) * 4)], y0 = D.h16[h * 4] * 0.01;
  WALLS.length = 0;
  for (let w = w0, p = p0; w < w1; p += D.w8[w * 5 + 4], w++) {
    const a = w * 7, b = w * 5, ax = X + D.w16[a] / SC, az = Z + D.w16[a + 1] / SC, dx = (D.w16[a + 2] - D.w16[a]) / SC, dz = (D.w16[a + 3] - D.w16[a + 1]) / SC, l = Math.sqrt(dx * dx + dz * dz) || 1;
    WALLS.push({ ax, az, L: l, ux: dx / l, uz: dz / l, top: D.w16[a + 4] * 0.01, foot: D.w16[a + 6] * 0.01, nc: D.w8[b], nf: Math.max(1, D.w8[b + 1]), style: D.w8[b + 3] });
  }
  for (const w of WALLS) {
    const kind = w.style & 3, nx = -w.uz, nz = w.ux;
    if (!w.nc || w.style & DORMER || kind === FIREWALL || kind === WINDOWLESS || kind === 2 || (w.style & PIECE) === PIECE || w.L <= 2 * EDGE + 0.5 || w.nf < 2) continue;
    if (frontAt(w.ax + w.ux * w.L / 2, w.az + w.uz * w.L / 2, nx, nz)) continue;
    coversOf(WALLS, w, C);
    const cw = (w.L - 2 * EDGE) / w.nc, sh = w.top / w.nf, wide = Math.min(LOOK.w[rec], cw - 0.46);
    if (wide < 0.6) continue;
    for (let i = 0; i < w.nc; i++) for (let j = 1; j < Math.min(3, w.nf); j++) {
      const u = EDGE + (i + 0.5) * cw, y = j * sh + LOOK.sill[rec];
      if ((j === 2 && (i + (seed > 0.5 ? 1 : 0)) % 2) || covered(C, u, 0.6, y - 0.4, y + 0.6)) continue;
      out.push(unit, w.ax + w.ux * u + nx * 0.03, y0 + y - 0.09, w.az + w.uz * u + nz * 0.03, Math.atan2(nx, nz), 0, wide / 1.12, 1, 1, col, 0);
    }
  }
}

// ---------------------------------------------------------------------------------------------- the lines of lights
// one merged piece a square of 64 m: a wire of three sides and its small lamps, unlit, so the picture's finish lets them glow
function* strings(scene, cell, lines, phone) {
  const pos = [], col = [], idx = [], ox = lines[0][0], oz = lines[0][1], every = phone ? 0.9 : 0.6, oy = lines[0][2];
  const put = (x, y, z, c) => { pos.push(x - ox, y - oy, z - oz); col.push(c[0], c[1], c[2]); return pos.length / 3 - 1; };
  const wire = [0.018, 0.016, 0.02], warm = [[1, 0.52, 0.17], [1, 0.6, 0.24], [1, 0.46, 0.13]];
  for (let q = 0; q < lines.length; q++) {
    const [ax, az, ay, bx, bz, by] = lines[q], l = Math.hypot(bx - ax, bz - az), sag = 0.05 * l + 0.12, nx = -(bz - az) / l, nz = (bx - ax) / l, n = 8;
    const at = (t) => [ax + (bx - ax) * t, ay + (by - ay) * t - sag * 4 * t * (1 - t), az + (bz - az) * t];
    let was = 0;
    for (let i = 0; i <= n; i++) {
      const [x, y, z] = at(i / n), r = 0.007, k = put(x + nx * r, y + r, z + nz * r, wire);
      put(x - nx * r, y + r, z - nz * r, wire); put(x, y - r, z, wire);
      if (i) for (let e = 0; e < 3; e++) { const f = (e + 1) % 3; idx.push(was + e, was + f, k + f, was + e, k + f, k + e); }
      was = k;
    }
    for (let m = Math.floor(l / every), i = 0; i < m; i++) {
      const [x, y, z] = at((i + 0.5) / m), r = phone ? 0.062 : 0.05, c = warm[(i * 7 + q) % 3], Y = y - 0.06, t = put(x, Y + r * 1.2, z, c), b = put(x, Y - r * 1.3, z, c);
      const ring = [[r, 0], [0, r], [-r, 0], [0, -r]].map(([a, d]) => put(x + a, Y, z + d, c));
      for (let e = 0; e < 4; e++) { const f = (e + 1) % 4; idx.push(t, ring[f], ring[e], b, ring[e], ring[f]); }
    }
    if (jobs.late()) yield;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeBoundingSphere();
  const m = new THREE.Mesh(phone ? cardOnly(g) ?? g : g, strings.mat ??= Object.assign(new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(2.1, 2.1, 2.1) }), { name: 'old town lights' }));
  m.position.set(ox, oy, oz); m.updateMatrix(); m.matrixAutoUpdate = false;
  m.name = 'old town lights'; m.userData.within = phone ? 60 : 130;
  haze.inAside(m, false);
  scene.add(m);
  cell.mesh = m;
}

// ---------------------------------------------------------------------------------------------- the gateways
// the pictures of courtyard.webp: x, y, width, height in its 1024 dots (SPOTS in tools/riga/blender/courtyard.py)
const GLSL = `
  varying vec3 vGateAt, vGateEye; flat varying vec4 vGate; varying float vGateFar;`;
const LOOKIN = `
  uniform sampler2D tYard; uniform float uYardPx;
  const vec4 yBack0 = vec4(0.0, 0.0, 512.0, 384.0), yBack1 = vec4(512.0, 0.0, 512.0, 384.0), yLeft = vec4(0.0, 384.0, 384.0, 320.0), yRight = vec4(384.0, 384.0, 384.0, 320.0), yVault = vec4(768.0, 384.0, 256.0, 320.0),
    yFloor = vec4(0.0, 704.0, 384.0, 320.0), yTree = vec4(384.0, 704.0, 224.0, 320.0), yTable = vec4(608.0, 704.0, 224.0, 320.0), yBike = vec4(832.0, 704.0, 192.0, 320.0);
  vec4 yardAt(vec4 s, vec2 uv, float lod) {
    float pad = 0.5 * exp2(lod) + 0.5;
    return textureLod(tYard, (s.xy + clamp(vec2(uv.x, 1.0 - uv.y) * s.zw, vec2(pad), s.zw - pad)) / 1024.0, max(0.0, lod - log2(1024.0 / uYardPx)));
  }
  void yardThing(inout vec4 c, vec4 s, vec2 size, float x, float deep, vec3 o, vec3 r, float lodK, float hit) {
    float t = (deep - o.z) / r.z;
    if (t <= 0.0 || t >= hit) return;
    vec2 p = vec2(o.x + r.x * t - x, o.y + r.y * t) / size + vec2(0.5, 0.0);
    if (p.x <= 0.0 || p.x >= 1.0 || p.y <= 0.0 || p.y >= 1.0) return;
    vec4 q = yardAt(s, p, lodK + log2(t + 1.0));
    float bulb = smoothstep(0.55, 0.9, min(q.r, min(q.g, q.b)));
    c = mix(c, vec4(q.rgb * 1.25, 0.2 + 0.24 + bulb), q.a);         // (its alpha as the walls': what the lamps give)
  }
  // rgb: under the sky; a: the lamps' share, 0 to 1 and more
  vec4 lookIn(vec3 at, vec3 eye, vec4 g) {
    float turned = fract(g.z * 7.13) > 0.5 ? -1.0 : 1.0, hw = g.x, sp = g.y * 2.0 / 3.3, up = g.y * 1.3 / 3.3, deep = 3.2 + 1.8 * fract(g.z * 3.7);
    vec3 r = at - eye; float d0 = length(r); r /= d0;
    float ang = length(fwidth(r));
    r = vec3(r.x * turned, r.y, max(-r.z, 0.02));
    vec3 o = vec3(at.x * turned, at.y, 0.0);
    float lodK = log2(max(ang * 57.0, 1e-5));
    #define LOD(t) (lodK + log2(d0 + (t)))
    // ---- the passage: a wall, the vault over it, or the floor
    float ax = r.x / hw, ay = r.y / up, bx = o.x / hw, by = (o.y - sp) / up;
    float A = ax * ax + ay * ay, B = ax * bx + ay * by, D = B * B - A * (bx * bx + by * by - 1.0);
    float te = (-B + sqrt(max(D, 0.0))) / max(A, 1e-6), tw = abs(r.x) < 1e-4 ? 1e4 : ((r.x > 0.0 ? hw : -hw) - o.x) / r.x, tf = r.y < -1e-4 ? -o.y / r.y : 1e4;
    float ts = o.y + r.y * te > sp ? te : tw, tp = deep / r.z, t = min(ts, tf);
    if (t < tp) {
      vec3 h = o + r * t; vec4 c;
      if (tf < ts) c = yardAt(yFloor, vec2(h.x / 9.0 + 0.5, 0.3 + h.z / 9.0), LOD(t));
      else c = yardAt(yVault, vec2(h.z / deep, (h.y < sp ? h.y / sp * 2.0 : 2.0 + 1.4 * atan((h.y - sp) / up, max(abs(h.x) / hw, 1e-4))) / 5.0), LOD(t));
      return vec4(c.rgb * (0.22 + 0.7 * exp(-h.z * 1.1) + 0.45 * exp((h.z - deep) * 1.3)), (c.a - 0.2) * 1.25);
    }
    // ---- the yard: 9 m wide, 8 deep
    float side = (fract(g.z * 5.9) - 0.5) * 2.4;
    vec3 q = o + r * tp; q.x -= side; q.z = 0.0;
    float tb = 8.0 / r.z, tx = abs(r.x) < 1e-4 ? 1e4 : ((r.x > 0.0 ? 4.5 : -4.5) - q.x) / r.x, tg = r.y < -1e-4 ? -q.y / r.y : 1e4, th = r.y > 1e-4 ? (6.75 - q.y) / r.y : 1e4, hit = min(min(tb, tx), min(tg, th));
    vec3 h = q + r * hit; vec4 c; float lod = LOD(tp + hit);
    if (hit == tb) c = yardAt(fract(g.z * 2.3) > 0.5 ? yBack1 : yBack0, vec2(h.x / 9.0 + 0.5, h.y / 6.75), lod);
    else if (hit == tx) c = r.x > 0.0 ? yardAt(yRight, vec2(1.0 - h.z / 8.0, h.y / 6.75), lod) : yardAt(yLeft, vec2(h.z / 8.0, h.y / 6.75), lod);
    else if (hit == tg) c = yardAt(yFloor, vec2(h.x / 9.0 + 0.5, h.z / 8.0), lod);
    else c = vec4(0.62, 0.66, 0.78, 0.2);
    vec3 far = r; float lk = lodK + log2(max(1.0, (d0 + tp + hit) / (hit + 1.0)));
    float kind = fract(g.z * 11.7), s1 = -side + (fract(g.z * 4.1) - 0.5) * 1.2;
    if (kind < 0.62) yardThing(c, yTree, vec2(3.5, 5.0), s1 + 1.0, 5.6, q, far, lk, hit);
    if (kind > 0.38) yardThing(c, yTable, vec2(3.5, 5.0), s1 - 0.7, 3.4, q, far, lk, hit);
    if (fract(g.z * 13.9) > 0.45) yardThing(c, yBike, vec2(3.0, 5.0), s1 + 1.5, kind > 0.5 ? 6.6 : 2.0, q, far, lk, hit);
    return vec4(c.rgb, (c.a - 0.2) * 1.25);
  }`;
function gateMaterial(tex, px) {
  const m = new THREE.MeshLambertMaterial({ polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  m.name = 'courtyards';
  m.onBeforeCompile = (sh) => {
    sh.uniforms.tYard = { value: tex }; sh.uniforms.uYardPx = { value: px };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 aGate;${GLSL}`)
      .replace('#include <begin_vertex>', `vec3 transformed = vec3(position.x * aGate.x, position.y * aGate.y, 0.0);
        vGate = aGate; vGateAt = transformed; vGateEye = transpose(mat3(instanceMatrix)) * (cameraPosition - instanceMatrix[3].xyz);
        vGateFar = smoothstep(108.0, 130.0, length(vGateEye)); if (vGateFar >= 1.0) transformed *= 0.0;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>${GLSL}${LOOKIN}`)
      .replace('#include <color_fragment>', `
        if (vGateFar > 0.0 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) < vGateFar) discard;
        vec4 yard = lookIn(vGateAt, vGateEye, vGate);
        diffuseColor.rgb = yard.rgb;`)
      // (no sun falls into a yard: the sky's light alone, as the pictures were taken, and the lamps' own)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n        reflectedLight.directDiffuse = vec3(0.0); reflectedLight.indirectDiffuse *= 1.15;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += (yard.rgb * 0.95 + 0.02) * yard.a * vec3(1.5, 0.92, 0.5) * (0.85 + 0.3 * fract(vGate.z * 9.1));`);
  };
  m.customProgramCacheKey = () => 'courtyards';
  return m;
}
function gates(scene, world, tex, px) {
  const P = PLAN.gates, n = 16, pos = [-1, 0, 0, 1, 0, 0], idx = [], g = new THREE.BufferGeometry();
  // (the arch gateway() in oldtownparts.py stands round: upright to 2 of its 3.3 m, then half an ellipse)
  for (let i = 0; i <= n; i++) pos.push(Math.cos(Math.PI * i / n), (2 + 1.3 * Math.sin(Math.PI * i / n)) / 3.3, 0);
  for (let i = 1; i < pos.length / 3 - 1; i++) idx.push(0, i, i + 1);
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 2 ? 1 : 0)), 3));
  g.setIndex(idx);
  const A = new Float32Array(P.length * 4), m = new THREE.InstancedMesh(g, gateMaterial(tex, px), P.length), M = new THREE.Matrix4();
  P.forEach(([x, z, yaw, hw, hh, seed], i) => {
    A.set([hw, hh, seed / 1000], i * 4);
    M.makeRotationY(yaw).setPosition(x + Math.sin(yaw) * 0.03, -900, z + Math.cos(yaw) * 0.03);      // (under the ground until its square has come)
    m.setMatrixAt(i, M);
  });
  g.setAttribute('aGate', new THREE.InstancedBufferAttribute(A, 4));
  m.boundingSphere = g.boundingSphere = new THREE.Sphere(new THREE.Vector3((B[0] + B[2]) / 2, 25, (B[1] + B[3]) / 2), Math.hypot(B[2] - B[0], B[3] - B[1]) / 2 + 60);
  m.name = 'courtyards'; m.matrixAutoUpdate = false; m.receiveShadow = false; m.castShadow = false;
  m.userData.within = 60;
  haze.inAside(m, false);
  scene.add(m);
  return m;
}

// ---------------------------------------------------------------------------------------------- all of it
// houses: what houses.js's builder keeps of the squares (`houses` of createTartuHouses)
export function createLanes(scene, world, houses, { phone = false, shadows = true, send = null } = {}) {
  const S = world.meta.sector.size, by = [], at = (x, z) => world.heightAt(x, z);
  // (what hangs by the list, some metres of street together: a thing of the parts' kit as a house is)
  const things = [...PLAN.signs.map((q) => [q[1], q[2], 0, q]), ...PLAN.neon.map((q) => [q[1], q[2], 1, q]), ...PLAN.gates.map((q, i) => [q[0], q[1], 2, q, i])];
  const cells = new Map();
  for (const t of things) { const k = `${Math.floor(t[0] / CELL)}_${Math.floor(t[1] / CELL)}`; if (!cells.has(k)) cells.set(k, []); cells.get(k).push(t); }
  for (const l of cells.values()) {
    const x = l.reduce((a, t) => a + t[0], 0) / l.length, z = l.reduce((a, t) => a + t[1], 0) / l.length, h = { x, z, r: Math.max(...l.map((t) => Math.hypot(t[0] - x, t[1] - z))), l };
    by.push(h);
  }
  const listed = (h, out) => {
    for (const [x, z, kind, q, i] of h.l) {
      if (kind < 2) {
        const yaw = q[3], nx = Math.sin(yaw), nz = Math.cos(yaw), d = aside(x, z, nx, nz, kind ? 0.35 : 0.2);
        if (d === null) continue;
        const X = x + nz * d, Z = z - nx * d, y = at(X + nx * 0.6, Z + nz * 0.6) + q[4];
        out.push(U[q[0]], X + nx * 0.02, y, Z + nz * 0.02, yaw, 0, 1, 1, 1, kind ? NEON[q[5]] : -1, 0);
        continue;
      }
      const [, , yaw, hw, hh, seed] = q, nx = Math.sin(yaw), nz = Math.cos(yaw), y = at(x + nx * 0.5, z + nz * 0.5), sx = hw / 1.4, sy = hh / 3.3, painted = frontAt(x, z, nx, nz);
      if (yards) { const M = yards.instanceMatrix; M.array[i * 16 + 13] = painted ? -900 : y - 0.03; M.needsUpdate = true; } else feet.set(i, painted ? -900 : y - 0.03);
      if (painted) continue;                                     // (a wall painted by hand has a gate of its own where there is one)
      out.push(U.gateway, x + nx * 0.02, y, z + nz * 0.02, yaw, 0, sx, sy, 1, STONE[seed % 4], 0);
      if (seed % 5) out.push(U.grille, x + nx * 0.05, y, z + nz * 0.05, yaw, 0, sx, Math.min(1, sy + 0.05), 1, -1, 0);
      out.push(U.archlamp, x + nx * 0.06, y + hh + 0.05, z + nz * 0.06, yaw, 0, 1, 1, 1, -1, 0);
      GATES[i][5] = y;
    }
  };
  let yards = null, state = 0, tex = null, fronts = 0;
  const feet = new Map(), lights = new Map();
  for (const q of PLAN.strings) { const k = `${Math.floor(q[0] / 64)}_${Math.floor(q[1] / 64)}`; if (!lights.has(k)) lights.set(k, { x: q[0], z: q[1], lines: [], mesh: null, built: false }); lights.get(k).lines.push(q); }
  const squares = [...lights.values()];
  const parts = createPartCopies(scene, world, {
    units: UNITS, url: '/data/riga/bake/oldtown', name: 'old town lanes', phone, shadows, send, neon: true,
    index(s) {
      const I = squareHouses(houses, s);
      if (!I) return null;
      const l = I.l.filter((h) => within(h.x, h.z));
      for (const h of by) if (h.x >= s.x0 && h.x < s.x0 + S && h.z >= s.z0 && h.z < s.z0 + S) l.push({ x: h.x, z: h.z, r: h.r, listed: h });
      return { l, D: I.D, row0: I.row0 };
    },
    items(I, h, s, out) { if (h.listed) listed(h.listed, out); else boxes(world, s, I.D, houses.rows(), I.row0, h, out); },
  });
  // (the ivy of Hämeenlinna and Helsinki, src/world/fin/creeper.js, in the green of a town whose geraniums are out: the walls of 48 m of town one piece)
  const ivy = PLAN.ivy.length ? createCreeper(scene, world, { phone, send }) : null, IVY = [0.72, 0.8, 0.6];
  if (ivy) {
    const green = new Map();
    for (const [x, z, yaw, L, top, y0, holes] of PLAN.ivy) {
      const k = `old ${Math.floor(x / 48)}_${Math.floor(z / 48)}`, nx = Math.sin(yaw), nz = Math.cos(yaw), seed = frac(x * 0.137 + z * 0.291);
      if (!green.has(k)) green.set(k, []);
      green.get(k).push({ x: x - nz * L / 2, z: z + nx * L / 2, ux: nz, uz: -nx, nx, nz, L, top, y0, holes, seed, kind: 'ivy', full: 0.5 + 0.5 * frac(seed * 7.7), tone: IVY });
    }
    for (const [k, walls] of green) ivy.say(k, walls);
  }
  function* yardJob() {
    const t0 = performance.now(), px = phone ? 512 : 1024;
    let got;
    fetch('/data/riga/bake/courtyard.webp').then((r) => r.blob()).then((b) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(phone ? { resizeWidth: px, resizeHeight: px, resizeQuality: 'high' } : {}) })).then((b) => { got = b; }, () => { got = null; });
    while (got === undefined && performance.now() - t0 < 60000) yield 'wait';
    if (!got) return;
    tex = new THREE.Texture(got);
    tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.needsUpdate = true;
    send?.(tex); yield 'frame';
    yards = gates(scene, world, tex, px);
    for (const [i, y] of feet) yards.instanceMatrix.array[i * 16 + 13] = y;
    feet.clear();
  }
  return {
    info: () => ({ parts: parts.info(), yards: yards?.count ?? 0, lights: squares.filter((c) => c.mesh).length, ivy: ivy?.info() }),
    update(car) {
      if (!car) return;
      const far = Math.max(B[0] - car.x, car.x - B[2], B[1] - car.z, car.z - B[3]);
      if (far > 700) return;                                     // (nothing of it is asked for out of the town)
      if (fronts !== frontsCount()) { fronts = frontsCount(); parts.again(); }      // (a front painted by hand has come: what hangs there moves clear of its windows)
      parts.update(car); ivy?.update(car);
      if (state === 0) { state = 1; jobs.add(yardJob, 'old town courtyards'); }
      for (let k = 0; k < squares.length; k++) {
        const c = squares[k];
        if (c.built || Math.abs(c.x - car.x) > 260 || Math.abs(c.z - car.z) > 260) continue;
        c.built = true;
        jobs.add(function* () { yield* strings(scene, c, c.lines, phone); }, 'old town lights');
      }
    },
  };
}
