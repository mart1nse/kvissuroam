// A race weekend at Ahvenisto (Martin, 22 Dec 2026: "list the 10 things that would make the whole track experience more
// life-like, with still including a bit of artsy film like look ... once you have finished the top 10 things, implement
// them"; his photos: a paddock full of pop-up tents, vans, trailers and old saloons, people along the blue pipe railing on
// the bank and on the grandstand, flags along the fence, a food stall; boulders and dead stems in the wood). The things and
// people are made in Blender (tools/fin/blender/life.py, one file of 0.3 MB, their shade in the corners' own colours, no
// picture) and laid here by rule: rows of pitches in the paddock, each one of five layouts in its own colours; spectators in
// clumps; marshals at their posts; flags; stones; swans on the pond and a flock over the wood.
//   - One merged piece for each square of ground, copies' colours written into it, 16 bytes a corner; one program for all of
//     it, still things and moving ones: the graphics card sways a person, waves a flag, turns the flock (`aLife`: what kind
//     of move, how much, whose clock), from the clock and where the car is. Nothing is worked out on the page in a frame.
//   - A person is 600 triangles within 45 m (a phone 22) and 65 beyond, a simple shape with the same place and colours.
//   - Things a car would hit are solid (vans, tents, trailers, the stall); a person steps out of its way.
//   - Built in the garage's work queue. No name, sponsor or person of a photo is in it.
// `?finLife=0` without all of it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { SURFACE } from '../data.js';
import { paintScale } from '../paintscale.js';
import { DATA } from '../../city.js';
import { bankRail } from './bank.js';

export const LIFE = !/[?&]finLife=0/.test(location.search);

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const LIN = new Uint16Array(256).map((_, i) => { const c = i / 255; return Math.round(65535 * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)); });

// ---- the file: name -> { n, at (Int16 x 4), nor (Int8 x 4), col (Uint8 x 4), idx }
let asked = null;
export const askLife = () => (asked ||= fetch(`${DATA}bake/life.bin`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(`life.bin ${r.status}`)))).then((buf) => {
  const dv = new DataView(buf), units = new Map(), text = new TextDecoder();
  let o = 4;
  for (let k = dv.getUint32(0, true); k > 0; k--) {
    const l = dv.getUint8(o), name = text.decode(new Uint8Array(buf, o + 1, l)); o += 1 + l;
    const n = dv.getUint32(o, true), m = dv.getUint32(o + 4, true); o += 8;
    const raw = buf.slice(o, o + n * 16); o += n * 16;
    units.set(name, { n, at: new Int16Array(raw), nor: new Int8Array(raw), col: new Uint8Array(raw), idx: new Uint16Array(buf.slice(o, o + m * 2)) }); o += m * 2;
  }
  return units;
}).catch((err) => { console.warn('life', err); return null; }));

// ---- the one program: three.js's Lambert with a few lines before the corner is placed
const U = { uLife: { value: new THREE.Vector4(1e6, 1e6, 0, 0) } };        // (the car's x, z and speed, the clock)
const MOVE = /* glsl */ `#include <begin_vertex>
  {
    // (the piece is in centimetres; aLife: x the kind of move, y how much of it this corner takes, z whose clock, w a spare)
    float kind = floor(aLife.x * 255.0 + 0.5), w = aLife.y, ph = aLife.z * 40.0, t = uLife.w;
    if (kind > 0.5) {
      if (kind < 2.5) {
        // a person: shifts their weight; the arm that is up waves; whoever a fast car passes stirs, and nobody stays in its way
        vec2 at = (modelMatrix * vec4(aFoot.x, 0.0, aFoot.y, 1.0)).xz, away = at - uLife.xy;
        float d = length(away), near = smoothstep(42.0, 10.0, d) * smoothstep(7.0, 20.0, uLife.z);
        transformed.xz += vec2(sin(t * 0.7 + ph), cos(t * 0.53 + ph * 1.7)) * 3.2 * w * w;
        transformed.y += near * w * 5.0 * abs(sin(t * 6.3 + ph * 3.0));
        if (kind > 1.5) transformed.xz += vec2(sin(t * (3.0 + 4.0 * near) + ph), 0.4 * cos(t * 3.7 + ph)) * (6.0 + 9.0 * near);
        transformed.xz += away / max(d, 0.05) * 100.0 * max(0.0, 3.2 - d);
      } else if (kind < 3.5) {
        // a flag: runs of waves from the pole out, larger towards its free edge
        float a = aLife.w * 9.0;
        transformed += normal * w * (13.0 * sin(a - t * 5.2 + ph) + 5.0 * sin(a * 2.3 - t * 8.1 + ph * 2.0));
        transformed.y -= w * w * (9.0 + 4.0 * sin(t * 1.3 + ph));
      } else if (kind < 4.5) {
        // a swan: drifts a few metres to and fro, rocking a little
        transformed.x += 260.0 * sin(t * 0.045 + ph); transformed.z += 180.0 * cos(t * 0.037 + ph);
        transformed.y += 1.2 * sin(t * 1.1 + ph);
      } else {
        // a bird of the flock: the flock turns round its middle, each its own way in it, the wings beating in bursts
        float c = cos(t * 0.11), s = sin(t * 0.11);
        transformed.x += 260.0 * sin(t * 0.31 + ph); transformed.z += 230.0 * cos(t * 0.27 + ph * 1.3); transformed.y += 170.0 * sin(t * 0.23 + ph * 0.7);
        transformed.xz = vec2(transformed.x * c - transformed.z * s, transformed.x * s + transformed.z * c);
        transformed.y += w * 26.0 * sin(t * 11.0 + ph * 5.0) * (0.35 + 0.65 * smoothstep(-0.2, 0.4, sin(t * 0.8 + ph)));
      }
    }
  }`;
function alive(m, key) {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uLife = U.uLife;
    s.vertexShader = 'attribute vec4 aLife;\nattribute vec2 aFoot;\nuniform vec4 uLife;\nvarying vec3 vLifeAt;\n' + s.vertexShader.replace('#include <begin_vertex>', MOVE).replace('#include <project_vertex>', '#include <project_vertex>\n  vLifeAt = position * 0.01;');
    // (no flat colour: road dust and wear in soft blotches of a hand's and an arm's size)
    s.fragmentShader = `varying vec3 vLifeAt;
float lfh(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float lfn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(lfh(i), lfh(i + vec2(1.0, 0.0)), f.x), mix(lfh(i + vec2(0.0, 1.0)), lfh(i + 1.0), f.x), f.y); }
` + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  { vec2 q = vec2(vLifeAt.x + 0.7 * vLifeAt.y, vLifeAt.z - 0.6 * vLifeAt.y); diffuseColor.rgb *= 0.84 + 0.2 * lfn(q * 1.9) + 0.12 * lfn(q * 9.0); }');
  };
  m.customProgramCacheKey = () => 'hml-life' + key;
  return m;
}

// a unit's corners' life, three bytes each: life(u, y, v) -> [kind, weight, w], kept under `key` for the next one like it
function weights(g, life, key) {
  const kept = key && (g.lives ||= new Map()).get(key);
  if (kept) return kept;
  const out = new Uint8Array(g.n * 3);
  for (let i = 0; i < g.n; i++) { const L = life(g.at[i * 8] / 200, g.at[i * 8 + 1] / 200, g.at[i * 8 + 2] / 200); out[i * 3] = L[0]; out[i * 3 + 1] = Math.min(255, Math.max(0, L[1] * 255)); out[i * 3 + 2] = (L[2] || 0) * 255; }
  if (key) g.lives.set(key, out);
  return out;
}

// ---- one merged piece: units laid into it with their own colours
class Piece {
  constructor(x, z, y, moving) {
    this.x = x; this.z = z; this.y = y; this.n = 0; this.m = 0; this.moving = moving;
    this.at = new Int16Array(4096); this.nor = new Int8Array(4096); this.col = new Uint16Array(4096); this.idx = new Uint32Array(6144);
    if (moving) { this.life = new Uint8Array(4096); this.foot = new Int16Array(2048); }
  }
  room(n, m) {
    const grow = (a, need) => { if (a.length >= need) return a; const b = new a.constructor(Math.max(need, a.length * 2)); b.set(a); return b; };
    this.at = grow(this.at, (this.n + n) * 4); this.nor = grow(this.nor, (this.n + n) * 4); this.col = grow(this.col, (this.n + n) * 4); this.idx = grow(this.idx, this.m + m);
    if (this.moving) { this.life = grow(this.life, (this.n + n) * 4); this.foot = grow(this.foot, (this.n + n) * 2); }
  }
  // g: a unit; at (x, y, z) turned so its front looks along yaw; c1, c2 its colours (0xrrggbb); s its size; tip: leant
  // along with the ground (its slope along x and z); life: (u, y, v) -> [kind, weight, w] for each corner, clock its phase
  // (23 Dec 2026, his "save the circuit ready-built": 230 people of some 900 corners each went through a call and a small
  // array a corner. The weights are the same for everyone of a kind, `key`, so they are worked out once a kind; the colours
  // too, a table of a unit's few; and the loop's lists are its own names)
  lay(g, x, y, z, yaw, c1 = 0xffffff, c2 = 0x2c2f3a, { s = 1, tip = null, life = null, key = null, clock = 0 } = {}) {
    this.room(g.n, g.idx.length);
    const cs = Math.cos(yaw), sn = Math.sin(yaw), ox = (x - this.x) * 100, oy = (y - this.y) * 100, oz = (z - this.z) * 100, n0 = this.n, k5 = s * 0.5, n = g.n;
    const { at, nor, col, idx } = this, G = g.at, GN = g.nor, GC = g.col, tx = tip ? tip[0] : 0, tz = tip ? tip[1] : 0;
    const R = [1, c1 >> 16 & 255, c2 >> 16 & 255], V = [1, c1 >> 8 & 255, c2 >> 8 & 255], B = [1, c1 & 255, c2 & 255];
    for (let i = 0, a = 0, q = 0, o = n0 * 4; i < n; i++, a += 8, q += 16, o += 4) {
      const u = G[a] * k5, h = G[a + 1] * k5, v = G[a + 2] * k5, wx = u * cs + v * sn, wz = v * cs - u * sn;
      at[o] = ox + wx; at[o + 1] = oy + h + wx * tx + wz * tz; at[o + 2] = oz + wz;
      const nx = GN[q + 8], nz = GN[q + 10], slot = GC[q + 15];
      nor[o] = nx * cs + nz * sn; nor[o + 1] = GN[q + 9]; nor[o + 2] = nz * cs - nx * sn;
      // (0 the first colour, 128 the second, anything else the unit's own)
      const p = slot === 0 ? 1 : slot === 128 ? 2 : 0, r = GC[q + 12], gr = GC[q + 13], b = GC[q + 14];
      col[o] = LIN[p ? r * R[p] / 255 | 0 : r]; col[o + 1] = LIN[p ? gr * V[p] / 255 | 0 : gr]; col[o + 2] = LIN[p ? b * B[p] / 255 | 0 : b];
    }
    if (this.moving) {
      const L = life && weights(g, life, key), out = this.life, foot = this.foot, c = clock * 255;
      for (let i = 0, o = n0 * 4, l = 0; i < n; i++, o += 4, l += 3) {
        if (L) { out[o] = L[l]; out[o + 1] = L[l + 1]; out[o + 3] = L[l + 2]; } else out[o] = out[o + 1] = out[o + 3] = 0;
        out[o + 2] = c; foot[(n0 + i) * 2] = ox; foot[(n0 + i) * 2 + 1] = oz;
      }
    }
    for (let i = 0, m = this.m, I = g.idx, k = I.length; i < k; i++) idx[m + i] = I[i] + n0;
    this.n += n; this.m += g.idx.length;
  }
  mesh(mat, name) {
    const g = new THREE.BufferGeometry(), four = (a, norm) => new THREE.BufferAttribute(a.slice(0, this.n * 4), 4, norm);
    // (four figures a corner each, so they stand on whole words on the card, and plain lists: the warmer sends those ahead)
    for (let i = 3; i < this.n * 4; i += 4) this.col[i] = 65535;
    g.setAttribute('position', four(this.at, false)); g.setAttribute('normal', four(this.nor, true)); g.setAttribute('color', four(this.col, true));
    g.attributes.color.userData = { pastel: true };         // (its colours are chosen here, src/world/pastel.js leaves them)
    if (this.moving) { g.setAttribute('aLife', new THREE.BufferAttribute(this.life.slice(0, this.n * 4), 4, true)); g.setAttribute('aFoot', new THREE.BufferAttribute(this.foot.slice(0, this.n * 2), 2)); }
    g.setIndex(new THREE.BufferAttribute(this.n > 65535 ? this.idx.slice(0, this.m) : Uint16Array.from(this.idx.subarray(0, this.m)), 1));
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.position.set(this.x, this.y, this.z); m.scale.setScalar(0.01); m.updateMatrix(); m.matrixAutoUpdate = false; m.name = name; m.receiveShadow = true;
    return m;
  }
}

// ---- colours: worn paint and cloth, none loud
const TENTS = [0xdfe3e8, 0x41618f, 0x9c4a45, 0xe4e2dc, 0x3f6b66, 0x35394a, 0xc9a45c], VANS = [0xe3e2de, 0xb9bec6, 0x54688c, 0xe3e2de, 0x7d4a48, 0x4c5557, 0xd8d3c4];
const CARS = [0x9e3f3a, 0x3f5f8f, 0xd8c79a, 0x3e6b52, 0xd9d6cf, 0xc27a3e, 0x6c86a5, 0x2f3540], COATS = [0x3b4a66, 0x8c4840, 0x48695f, 0xc49a52, 0xcfcac0, 0x5c5f69, 0x7a5a72, 0x2e3138, 0xa9674a, 0x6d88a0, 0xb4b8bd, 0x51613f];
const LEGS = [0x2f3a52, 0x3a3b40, 0x5d5648, 0x26282d, 0x46546c, 0x6b6257];

// ---- the paddock's five pitches: [unit, u, v, yaw, y] with +v to the aisle; `solid`: [u, v, half u, half v]; people [u, v, yaw]
const HALF = Math.PI / 2;
const PITCH = [
  { w: 8.6, units: [['van', -2.8, -0.9, Math.PI], ['tent6', 1.1, 0.7, HALF], ['saloon', 1.1, 0.9, 0.03], ['kitpile', 3.6, -1.7, 0.2], ['table', 3.5, 1.1, HALF], ['chair', 3.4, 2.8, -0.7], ['chair', 4.0, -0.4, 2.2]],
    solid: [[-2.8, -0.9, 1.05, 2.8], [1.1, 0.7, 1.55, 3.05], [3.5, -0.4, 0.6, 1.9]], people: [[-0.9, 2.6, 2.2], [2.9, 3.6, -2.4], [-1.2, 3.6, 1.2]] },
  { w: 9.4, units: [['camper', -3.2, -0.6, 0], ['tent3', 0.5, 2.3, 0], ['boxtrailer', 3.3, -0.9, Math.PI], ['saloon', 0.3, -2.4, 0.08], ['kitpile', -0.6, 3.0, 1.4], ['table', 0.9, 1.6, 0], ['chair', 0.1, 2.4, 0.5], ['chair', 1.4, 2.6, -0.4]],
    solid: [[-3.2, -0.6, 1.15, 3.2], [0.5, 2.3, 1.55, 1.55], [3.3, -0.9, 1.15, 2.75], [0.3, -2.4, 0.85, 2.15]], people: [[-1.7, 1.4, 1.5], [2.4, 3.4, -2.8]] },
  { w: 9.2, units: [['tent8', 0, 1.1, 0], ['saloon', -2.3, 1.2, 0.05], ['saloon', 0.7, 1.0, Math.PI - 0.04], ['kitpile', 3.0, 0.2, -0.3], ['van', -1.4, -3.2, HALF], ['table', 2.9, 2.5, 0]],
    solid: [[0, 1.1, 4.05, 2.55], [-1.4, -3.2, 2.8, 1.05]], people: [[-0.8, 4.4, 3.0], [1.4, 4.6, 2.6], [4.7, 2.4, -1.7]] },
  { w: 7.2, units: [['flattrailer', -1.6, 0.6, 0], ['saloon', -1.6, 0.3, Math.PI, 0.57], ['van', 1.7, -0.6, 0], ['kitpile', 0.2, 3.1, 0.9], ['chair', 2.0, 3.0, 0.3]],
    solid: [[-1.6, 0.3, 1.4, 2.6], [1.7, -0.6, 1.05, 2.8]], people: [[0.1, 1.7, -1.6], [2.9, 3.4, -0.9]] },
  { w: 7.4, units: [['van', -1.9, -0.7, Math.PI], ['tent3', 1.4, 1.2, 0], ['saloon', 1.4, 0.9, 0.0], ['kitpile', -0.3, 3.2, 2.6], ['table', 2.9, -1.7, HALF]],
    solid: [[-1.9, -0.7, 1.05, 2.8], [1.4, 1.1, 1.55, 2.2]], people: [[0.0, 2.2, 1.1], [3.4, 2.9, -2.2]] },
];
// the rows they stand in: their middle line's two ends (game metres) and which way its aisle lies (+1 east, -1 west)
const ROWS = [[[59, 109], [111, 189], -1], [[44, 118], [93, 193], 1], [[37.5, 124], [84, 195], -1]];

// d: { world, group, P, HW, NORM, posts (the marshals'), pit (the pit wall's run), stand, solids (the buildings' boxes), phone, shadows }
export function* buildLife({ world, group, P, HW, NORM, posts, pit, stand, boxes, phone, shadows }) {
  let units; askLife().then((u) => { units = u; });
  const t0 = performance.now();
  while (units === undefined && performance.now() - t0 < 120000) yield 'wait';
  if (!units) return null;
  const N = P.length, S = 48, SP = 24, K = phone ? 0.5 : 1, H = (x, z) => world.heightAt(x, z);
  const still = new Map(), folk = new Map(), low = new Map(), flags = [], solid = [];
  const cell = (map, size, x, z, moving) => { const a = Math.floor(x / size), b = Math.floor(z / size), k = a * 4096 + b; let p = map.get(k); if (!p) map.set(k, (p = new Piece((a + 0.5) * size, (b + 0.5) * size, H((a + 0.5) * size, (b + 0.5) * size), moving))); return p; };
  const pick = (list, r) => list[Math.floor(r * 0.9999 * list.length)];
  const put = (name, x, z, yaw, c1, c2, y = H(x, z), opt) => cell(still, S, x, z, false).lay(units.get(name), x, y, z, yaw, c1, c2, opt);
  const tip = (x, z) => [(H(x + 1, z) - H(x - 1, z)) / 2, (H(x, z + 1) - H(x, z - 1)) / 2];
  let people = 0;
  // a person: near the whole one, from far a simple one with the same coat; `who` 1..9 (8 sits)
  const person = (who, x, z, yaw, { y = H(x, z), coat = null, sit = false } = {}) => {
    const r = hash(x * 3.1, z * 1.7), r2 = hash(z * 2.3, x * 5.1), c1 = coat ?? pick(COATS, r), c2 = pick(LEGS, r2), s = who === 9 ? 0.92 + 0.2 * r : 0.95 + 0.09 * r;
    const hand = who === 5 || who === 9;
    cell(folk, SP, x, z, true).lay(units.get('person' + who), x, y, z, yaw, c1, c2, { s, clock: r2, key: sit ? 'sits' : 'stands', life: (u, h, v) => (hand && h > (who === 9 ? 1.15 : 1.5) && Math.abs(u) > 0.16 ? [2, Math.min(1, h / 1.9), 0] : [1, sit ? h * 0.35 : h / 1.9, 0]) });
    cell(low, SP, x, z, true).lay(units.get(sit ? 'far2' : 'far1'), x, y, z, yaw, c1, c2, { s: s * (who === 9 ? 0.7 : 1), clock: r2, key: 'far', life: (u, h) => [1, h / 1.9, 0] });
    people++;
  };
  const paved = (x, z) => world.surfaceAt(x, z) === SURFACE.PAVED;
  const free = (x, z, pad = 0.6) => boxes.every((b) => { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.yaw), s = Math.sin(b.yaw); return Math.abs(dx * c - dz * s) > b.hx + pad || Math.abs(dx * s + dz * c) > b.hz + pad; });

  // ---- the paddock: rows of teams, a gap now and then, each row's pitches in turn of their own
  for (let r = 0; r < ROWS.length; r++) {
    const [a, b, side] = ROWS[r], len = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / len, dz = (b[1] - a[1]) / len;
    const fx = side * dz * -1, fz = side * dx, yaw = Math.atan2(fx, fz);             // (+v: to the aisle)
    for (let s = 1, n = 0; s < len; n++) {
      const roll = hash(r * 7.7 + n, 3.3), Q = PITCH[Math.floor(hash(n * 1.9 + r, r * 5.1) * 0.999 * 5)], mir = hash(n, r + 9) < 0.5 ? -1 : 1;
      if (roll < 0.12 + (phone ? 0.35 : 0)) { s += 5 + 6 * roll; continue; }
      if (s + Q.w > len) break;
      const cu = s + Q.w / 2, ox = a[0] + dx * cu, oz = a[1] + dz * cu; s += Q.w + 0.6 + hash(n, 4 + r) * 1.6;
      // (local u to the right of +v)
      const at = (u, v) => [ox + Math.cos(yaw) * u * mir + fx * v, oz - Math.sin(yaw) * u * mir + fz * v];
      if (![[-Q.w / 2, -4], [Q.w / 2, -4], [-Q.w / 2, 3.6], [Q.w / 2, 3.6], [0, 0]].every(([u, v]) => { const p = at(u, v); return paved(p[0], p[1]) && free(p[0], p[1], 1.2); })) continue;
      const tent = pick(TENTS, hash(ox, oz)), van = pick(VANS, hash(oz, ox)), kit = pick(CARS, hash(ox * 2.2, oz));
      let cars = 0;
      for (const [name, u, v, turn, up = 0] of Q.units) {
        if (phone && (name === 'chair' || name === 'kitpile')) continue;
        const [x, z] = at(u, v), j = (hash(x, z) - 0.5) * 0.09;
        put(name, x, z, yaw + turn * mir + j, name.startsWith('tent') || name === 'chair' ? tent : name === 'saloon' ? pick(CARS, hash(x * 1.3, z + cars++)) : name === 'kitpile' ? kit : van, 0x2c2f3a, H(x, z) + up);
      }
      for (const [u, v, hu, hv] of Q.solid) { const [x, z] = at(u, v); solid.push({ x, z, yaw, hx: hu, hz: hv }); }
      for (const [u, v, turn] of Q.people) if (hash(u + ox, v + oz) < 0.8 * K + 0.1) { const [x, z] = at(u, v), w = hash(x * 7.1, z); person(w < 0.3 ? 1 : w < 0.6 ? 2 : w < 0.8 ? 6 : w < 0.9 ? 4 : 9, x, z, yaw + turn * mir); }
      if (jobs.late()) yield;
    }
  }
  // the food stall by the paddock's south end with its queue, two toilets, the loudspeakers' posts
  {
    const yaw = Math.atan2(-0.83, 0.55), x = 118, z = 203;
    if (paved(x, z) && free(x, z, 2)) {
      put('stall', x, z, yaw); solid.push({ x, z, yaw, hx: 2.2, hz: 1.15 });
      const at = (u, v) => [x + Math.cos(yaw) * u + Math.sin(yaw) * v, z - Math.sin(yaw) * u + Math.cos(yaw) * v];
      person(6, ...at(0.2, -0.2), yaw, { y: H(x, z) + 0.5, coat: 0xd9d4c8 });
      for (const [u, v, w, turn] of [[-0.4, 2.2, 2, Math.PI], [0.1, 3.1, 1, Math.PI + 0.3], [0.7, 4.1, 9, Math.PI - 0.2], [1.3, 4.3, 6, Math.PI - 0.5], [-2.6, 3.0, 4, 1.4], [-1.8, 3.4, 1, -1.9]]) person(w, ...at(u, v), yaw + turn);
      for (const u of [5.2, 6.5]) { const [tx, tz] = at(u, -0.4); put('toilet', tx, tz, yaw + 0.05 * u); solid.push({ x: tx, z: tz, yaw, hx: 0.6, hz: 0.6 }); }
    }
    for (const [mx, mz] of [[72, 118], [100, 160], [52, 168]]) if (free(mx, mz)) { put('mast', mx, mz, 0.6); solid.push({ x: mx, z: mz, yaw: 0, hx: 0.12, hz: 0.12 }); }
  }
  yield;
  // ---- the blue pipe railing on the bank outside the wide bend (bank.js), and who stands along it
  {
    const walk = bankRail();
    let next = 2;
    for (let k = 0; k + 1 < walk.length; k++) {
      const [x, z] = walk[k], [x1, z1] = walk[k + 1], y = H(x, z), y1 = H(x1, z1);
      if (world.surfaceAt(x, z) === SURFACE.PAVED) continue;
      const yaw = Math.atan2(x1 - x, z1 - z) - HALF;
      put('piperail', x, z, yaw, 0x4c78b8, 0, y, { tip: [(y1 - y) * (x1 - x) / 4, (y1 - y) * (z1 - z) / 4] });
      // people in clumps, their faces to the track, on the railing's far side from it
      if (k < next) continue;
      const clump = Math.floor(1.5 + hash(k, 2.2) * 5.6 * (phone ? 0.6 : 1)), px = (z1 - z) / 2, pz = -(x1 - x) / 2, out = (x + px - 95) ** 2 + (z + pz - 215) ** 2 > (x - 95) ** 2 + (z - 215) ** 2 ? 1 : -1;
      for (let q = 0; q < clump; q++) {
        const u = (q + 0.3 + 0.5 * hash(q, k)) * 0.72, back = 0.34 + (hash(k, q + 5) < 0.25 ? 0.9 : 0.12 * hash(q, k + 3)), qx = x + (x1 - x) / 2 * u + px * out * back, qz = z + (z1 - z) / 2 * u + pz * out * back, w = hash(qx * 3.3, qz);
        person(back < 0.6 && w < 0.42 ? 3 : w < 0.52 ? 1 : w < 0.62 ? 2 : w < 0.72 ? 4 : w < 0.8 ? 5 : w < 0.88 ? 6 : w < 0.93 ? 7 : 9, qx, qz, Math.atan2(-px * out, -pz * out) + (hash(qz, qx) - 0.5) * 0.7);
      }
      next = k + Math.ceil(clump * 0.36) + Math.floor(hash(k, 8.8) ** 2 * (phone ? 9 : 5));
      if (jobs.late()) yield;
    }
  }
  yield;
  // ---- the grandstand (paddock.js STAND: ten rows of 0.9 m, 0.42 m up each, bays of some 3 m on their own ground)
  {
    const [a, b] = stand, len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len, bays = Math.round(len / 3), bw = len / bays, yaw = Math.atan2(-uz, ux);
    for (let r = 0; r < 10; r++) for (let u = 0.6; u < len - 0.6; u += 0.62) {
      const x0 = a[0] + ux * u, z0 = a[1] + uz * u, full = 0.62 * hash(Math.floor(u / 4.3) + 11, Math.floor(r / 2.5)) ** 1.6 * (r > 1 ? 1 : 0.4);
      if (hash(u * 3.7, r + 0.5) > full * K) continue;
      const v = -(0.6 + r * 0.9 + 0.45) - 0.12, bay = (Math.floor(u / bw) + 0.5) * bw, y = H(a[0] + ux * bay - uz * -0.5, a[1] + uz * bay + ux * -0.5) + 0.7 + r * 0.42 + 0.08;
      person(8, x0 - uz * v, z0 + ux * v, yaw + (hash(r, u) - 0.5) * 0.5, { y, sit: true });
      if (jobs.late()) yield;
    }
  }
  // ---- the marshals at their posts, in orange; a photographer at every fourth
  (posts || []).forEach((p, k) => {
    const yaw = Math.atan2(p.fx, p.fz), by = (u, v) => [p.x + p.fz * u + p.fx * v, p.z - p.fx * u + p.fz * v];
    person(k % 3 === 1 ? 2 : 1, ...by(1.3, -0.4), yaw, { coat: 0xd87a3a });
    if (k % 4 === 0) person(7, ...by(-1.7, -0.3), yaw);
  });
  yield;
  // ---- red and white water blocks where the paddock opens onto the lap
  for (let i = 303, n = 0; i < 316; i += 0.68, n++) {
    const k = Math.floor(i), o = HW[k] + 2.6, sgn = (52 - P[k][0]) * NORM[k][0] + (90 - P[k][1]) * NORM[k][1] > 0 ? 1 : -1, x = P[k][0] + (P[k + 1][0] - P[k][0]) * (i - k) + sgn * NORM[k][0] * o, z = P[k][1] + (P[k + 1][1] - P[k][1]) * (i - k) + sgn * NORM[k][1] * o;
    if (!paved(x, z) || !free(x, z)) continue;
    const yaw = Math.atan2(sgn * NORM[k][0], sgn * NORM[k][1]) + (hash(n, 1) - 0.5) * 0.12;
    put('plastic', x, z, yaw, n % 2 ? 0xe6e3dd : 0xa8473f); solid.push({ x, z, yaw, hx: 0.6, hz: 0.24 });
  }
  // ---- boulders the ice left and dead pines, in the wood off the road: where three trees and more stand within 9 m
  {
    let stones = 0, dead = 0;
    for (let n = 0; n < 900 && stones < 110 * K; n++) {
      const i = Math.floor(hash(n, 1.1) * N), side = hash(n, 2.2) < 0.5 ? 1 : -1, o = HW[i] + 8 + 26 * hash(n, 3.3) ** 1.5, x = P[i][0] + side * NORM[i][0] * o, z = P[i][1] + side * NORM[i][1] * o;
      if (world.surfaceAt(x, z) !== SURFACE.GRASS || world.roofAt(x, z) > H(x, z) + 0.5) continue;
      let trees = 0; world.treesNear(x, z, 9, () => { trees++; });
      if (trees < 3 && hash(n, 4.4) > 0.08) continue;
      // (not on the road where the lap comes by again)
      let road = false; for (let q = 0; q < N && !road; q += 3) if ((P[q][0] - x) ** 2 + (P[q][1] - z) ** 2 < 81) road = true;
      if (road) continue;
      const w = hash(n, 5.5);
      if (w > 0.8) { if (dead++ < 30 * K) put('snag', x, z, w * 40, 0xffffff, 0, H(x, z) - 0.05, { s: 0.75 + 0.5 * hash(n, 6.6) }); continue; }
      const T = tip(x, z);
      put(w < 0.1 ? 'rock3' : w < 0.34 ? 'rock1' : 'rock2', x, z, w * 60, 0xffffff, 0, H(x, z) - 0.12, { s: 0.6 + 0.6 * hash(n, 7.7), tip: T }); stones++;
      // (a stone is seldom alone)
      if (w < 0.5) for (let q = 0; q < 2; q++) { const a = 6.28 * hash(n, q + 8), d = 1.7 + 1.4 * hash(q, n), sx = x + Math.cos(a) * d, sz = z + Math.sin(a) * d; put('rock2', sx, sz, a * 3, 0xffffff, 0, H(sx, sz) - 0.1, { s: 0.45 + 0.5 * hash(n, q + 11), tip: tip(sx, sz) }); }
      if (jobs.late()) yield;
    }
  }
  yield;
  // ---- into the scene
  const mat = alive(new THREE.MeshLambertMaterial({ vertexColors: true }), '');
  const reach = phone ? 200 : 420, near = phone ? 22 : 45, far = phone ? 130 : 260;
  for (const p of still.values()) { const m = p.mesh(mat, 'ahvenisto life'); m.castShadow = shadows; m.userData.within = reach; haze.inAside(m, false); group.add(m); yield; }
  for (const [k, p] of folk) {
    const a = p.mesh(mat, 'ahvenisto people'), b = low.get(k).mesh(mat, 'ahvenisto people far');
    b.geometry.boundingSphere.copy(a.geometry.boundingSphere);
    a.userData.within = near; b.userData.beyond = near; b.userData.within = far; a.castShadow = shadows;
    haze.inAside(a, false); haze.inAside(b, false); group.add(a, b); yield;
  }
  world.addSolids(solid);
  yield* buildFlags({ world, group, units, pit, P, mat, put: null, phone, far: reach });
  yield* buildWater({ world, group, units, mat });
  return { people, solids: solid.length, pieces: still.size, tents: solid.length };
}

// ---- flags: tall feather flags along the paddock's side of the pit wall and four on poles, their faces one small picture
function flagPicture() {
  const k = paintScale(), c = document.createElement('canvas'); c.width = Math.round(512 * k); c.height = Math.round(256 * k);
  const g = c.getContext('2d'); g.scale(k, k);
  // three feathers 64 wide, standing: a ground, two slanting bands at the foot, the name up the middle
  const feather = (x, ground, band, ink, text) => {
    g.fillStyle = ground; g.fillRect(x, 0, 64, 256);
    g.fillStyle = band; g.beginPath(); g.moveTo(x, 256); g.lineTo(x + 64, 256); g.lineTo(x + 64, 206); g.lineTo(x, 226); g.fill();
    g.globalAlpha = 0.55; g.beginPath(); g.moveTo(x, 214); g.lineTo(x + 64, 194); g.lineTo(x + 64, 186); g.lineTo(x, 206); g.fill(); g.globalAlpha = 1;
    g.save(); g.translate(x + 35, 112); g.rotate(-Math.PI / 2); g.fillStyle = ink; g.font = '700 30px Rajdhani, "Arial Narrow", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 0, 158); g.restore();
    // (the cloth's folds)
    for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,255,0.07)' : 'rgba(20,20,50,0.09)'; g.fillRect(x + i * 7.3, 0, 3.4, 256); }
  };
  feather(0, '#e9e8ea', '#3f63a4', '#33518c', 'AHVENISTO'); feather(64, '#3f63a4', '#e9e8ea', '#f1f0ee', 'HÄMEENLINNA'); feather(128, '#4a3468', '#4fb6bd', '#f0b6d8', 'LINNARING');
  // two flags lying: the Finnish one, a chequered one
  g.fillStyle = '#f0f0f1'; g.fillRect(192, 0, 320, 128); g.fillStyle = '#2f4f8a'; g.fillRect(192, 47, 320, 35); g.fillRect(192 + 89, 0, 53, 128);
  for (let y = 0; y < 6; y++) for (let x = 0; x < 10; x++) { g.fillStyle = (x + y) % 2 ? '#2b2a31' : '#e9e8e6'; g.fillRect(192 + x * 32, 128 + y * 21.4, 32.5, 22); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
function* buildFlags({ world, group, units, pit, P, mat, phone, far }) {
  if (!pit) return;
  const H = (x, z) => world.heightAt(x, z), q = pit.pts, S = [0];
  for (let k = 1; k < q.length; k++) S.push(S[k - 1] + Math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]));
  // (a point s metres along the wall, o metres off it on the paddock's side)
  const mid = [60, 130], at = (s, o) => { let k = 0; while (k + 2 < S.length && S[k + 1] < s) k++; const a = q[k], b = q[k + 1], l = S[k + 1] - S[k] || 1, f = (s - S[k]) / l, x = a[0] + (b[0] - a[0]) * f, z = a[1] + (b[1] - a[1]) * f; let nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l; if ((mid[0] - x) * nx + (mid[1] - z) * nz < 0) { nx = -nx; nz = -nz; } return [x + nx * o, z + nz * o, Math.atan2(-nx, -nz)]; };
  const L = S[S.length - 1], ref = at(L / 2, 3), rods = new Piece(ref[0], ref[1], H(ref[0], ref[1]), false);
  const pos = [], nor = [], uv = [], life = [], idx = [];
  // a sheet of cloth: nu by nv cells, point(f across, g along) -> [u, y] in the flag's own plane, turned to yaw
  const cloth = (x, y, z, yaw, nu, nv, point, rect, along, clock) => {
    const o = pos.length / 4, c = Math.cos(yaw), s = Math.sin(yaw);
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const f = i / nu, g = j / nv, [u, h] = point(f, g);
      pos.push((x + c * u - ref[0]) * 100, (y + h - rods.y) * 100, (z - s * u - ref[1]) * 100, 0); nor.push(s * 127, 0, c * 127, 0);
      uv.push(rect[0] + (rect[2] - rect[0]) * f, rect[1] + (rect[3] - rect[1]) * g); life.push(3, Math.min(255, f * (along ? 90 : 255)), clock * 255, (along ? g * 0.6 + f * 0.3 : f) * 255);
      if (i < nu && j < nv) { const a = o + j * (nu + 1) + i; idx.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); }
    }
  };
  // (the rod's bend, life.py feather)
  const ROD = [[0, 0.08], [0, 2.6], [0.02, 3.5], [0.12, 4.2], [0.36, 4.72], [0.7, 4.92]], rodU = (y) => { for (let k = 0; k + 1 < ROD.length; k++) if (y <= ROD[k + 1][1]) return ROD[k][0] + (ROD[k + 1][0] - ROD[k][0]) * (y - ROD[k][1]) / (ROD[k + 1][1] - ROD[k][1]); return 0.7; };
  let n = 0;
  for (let s = 34; s < L - 8; s += phone ? 24 : 12, n++) {
    const [x, z, yaw] = at(s, 2.3), y = H(x, z);
    if (world.roofAt(x, z) > y + 0.5) continue;
    rods.lay(units.get('feather'), x, y, z, yaw);
    const cell = n % 3, r = [cell / 8 + 0.004, 0.004, (cell + 1) / 8 - 0.004, 0.996];
    cloth(x, y, z, yaw, 3, 12, (f, g) => { const h = 1.0 + 3.9 * g, a = rodU(h); return [a + (0.74 - a) * f, h - 0.1 * f * (1 - g)]; }, r, true, hash(n, 3));
    if (jobs.late()) yield;
  }
  for (let k = 0; k < 4; k++) {
    const [x, z] = at(13 + k * 3.2, 3.6), y = H(x, z), yaw = -0.42;
    rods.lay(units.get('pole'), x, y, z, 0);
    cloth(x + 0.05, y, z, yaw, 8, 4, (f, g) => [f * 2.35, 7.35 + 1.45 * g], k % 2 ? [0.379, 0.004, 0.996, 0.496] : [0.379, 0.504, 0.996, 0.996], false, hash(k, 9));
  }
  const rod = rods.mesh(mat, 'ahvenisto flag rods'); rod.userData.within = far; haze.inAside(rod, false); group.add(rod);
  yield 'frame';
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(Int16Array.from(pos), 4)); g.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(nor), 4, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('aLife', new THREE.BufferAttribute(Uint8Array.from(life), 4, true)); g.setIndex(idx); g.computeBoundingSphere();
  const map = flagPicture(); jobs.upload(map);
  const cloths = new THREE.Mesh(g, alive(new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 0.12 }), '-flag'));
  cloths.position.set(ref[0], rods.y, ref[1]); cloths.scale.setScalar(0.01); cloths.updateMatrix(); cloths.matrixAutoUpdate = false; cloths.receiveShadow = true;
  cloths.name = 'ahvenisto flags'; cloths.userData.within = far; haze.inAside(cloths, false); group.add(cloths);
}

// ---- a pair of swans on the pond and a flock over the wood
function* buildWater({ world, group, units, mat }) {
  const cx = -350, cz = 297, level = world.vectors?.water?.find((w) => w.polys.some((p) => p.outer.some(([a, b]) => Math.hypot(a + 372, b - 285) < 60)))?.level, y = level ?? world.heightAt(-372, 285) + 0.8, pond = new Piece(cx, cz, y, true), g = units.get('swan');
  // (a pair out from the lap's bend by the water, another by the far shore, each on open water, moving as pairs do)
  for (const [x, z, yaw, s, clock] of [[-373, 283, 0.8, 1.05, 0.2], [-370.4, 285.6, 1.2, 0.98, 0.2], [-321, 311, 2.6, 1.05, 0.63], [-318.6, 309, 2.2, 0.97, 0.63]]) if (world.surfaceAt(x, z) === SURFACE.WATER) pond.lay(g, x, y, z, yaw, 0xffffff, 0, { s, clock, life: () => [4, 1, 0] });
  if (!pond.n) return;
  const m = pond.mesh(mat, 'ahvenisto swans'); m.geometry.boundingSphere.radius += 400; m.userData.within = 260; haze.inAside(m, false); group.add(m);
  yield;
  const fx = -250, fz = 175, fy = world.heightAt(fx, fz) + 46, flock = new Piece(fx, fz, fy, true);
  // a bird: a body of two triangles and two wings, each two triangles bent at the elbow
  const at = [], nor = [], idx = [], life = [];
  const v = (u, h, f, w) => { at.push(u * 200, h * 200, f * 200, 0); nor.push(w); return at.length / 4 - 1; };
  const nose = v(0, 0, 0.3, 0), tail = v(0, 0.01, -0.32, 0), l0 = v(-0.06, 0.03, 0.05, 0), r0 = v(0.06, 0.03, 0.05, 0), le = v(-0.34, 0.05, 0.12, 0.45), re = v(0.34, 0.05, 0.12, 0.45), lt = v(-0.72, 0.03, -0.06, 1), rt = v(0.72, 0.03, -0.06, 1), lb = v(-0.3, 0.04, -0.08, 0.4), rb = v(0.3, 0.04, -0.08, 0.4);
  idx.push(nose, r0, tail, nose, tail, l0, l0, tail, lb, l0, lb, le, le, lb, lt, r0, rb, tail, r0, re, rb, re, rt, rb);
  const two = idx.concat(idx.map((_, i) => idx[i - (i % 3) + 2 - (i % 3)])), raw = new ArrayBuffer(nor.length * 16), bird = { n: nor.length, at: new Int16Array(raw), nor: new Int8Array(raw), col: new Uint8Array(raw), idx: Uint16Array.from(two) };
  for (let i = 0; i < bird.n; i++) { for (let k = 0; k < 3; k++) bird.at[i * 8 + k] = at[i * 4 + k]; bird.nor[i * 16 + 9] = 127; bird.col.set([70, 66, 78, 255], i * 16 + 12); }
  let lay = 0; const weight = () => [5, nor[lay++ % bird.n], 0];
  for (let k = 0; k < 17; k++) { const r = 5 + 17 * hash(k, 1), a = 6.28 * hash(k, 2); lay = 0; flock.lay(bird, fx + Math.cos(a) * r + 14, fy + (hash(k, 3) - 0.5) * 7, fz + Math.sin(a) * r, 0.2 + 0.5 * hash(k, 4), 0, 0, { s: 0.9 + 0.3 * hash(k, 5), clock: hash(k, 6), life: weight }); }
  const f = flock.mesh(mat, 'ahvenisto flock'); f.geometry.boundingSphere.radius += 5000; f.receiveShadow = false; f.userData.within = 420; haze.inAside(f, false); group.add(f);
}

// once a frame: where the car is and the clock
export function lifeTick(car, now) { const v = U.uLife.value; v.x = car.x; v.y = car.z; v.z = Math.abs(car.vx || 0); v.w = (now / 1000) % 3600; }
