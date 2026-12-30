// A race weekend at Ahvenisto (Martin, 22 Dec 2026: "list the 10 things that would make the whole track experience more
// life-like, with still including a bit of artsy film like look ... once you have finished the top 10 things, implement
// them"; his photos: a paddock full of pop-up tents, vans, trailers and old saloons, the blue pipe railing on the bank, flags
// along the fence, a food stall; boulders and dead stems in the wood). The things are made in Blender
// (tools/fin/blender/life.py, one file, their shade in the corners' own colours, no picture) and laid here by rule: rows of
// pitches in the paddock, each one of five layouts in its own colours; flags; stones; swans on the pond and a flock over the wood.
// No people (Martin, 23 Dec 2026: "remove people over all ahvenisto"): the spectators, teams, marshals and photographers of the
// first evening are gone, and none are to come back.
//   - One merged piece for each square of ground, copies' colours written into it, 16 bytes a corner; one program for all of
//     it, still things and moving ones: the graphics card waves a flag, turns the flock (`aLife`: what kind of move, how much,
//     whose clock), from the clock. Nothing is worked out on the page in a frame.
//   - Things a car would hit are solid (vans, tents, trailers, the stall).
//   - Built in the garage's work queue. No name or sponsor of a photo is in it.
// `?finLife=0` without all of it.
import { WIND, WINDY, WIND_GLSL } from '../wind.js';
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { SURFACE } from '../data.js';
import { paintScale } from '../paintscale.js';
import { DATA } from '../../city.js';
import { bankRail } from './bank.js';
import { laySeen } from './seen.js';
import { inOpen } from './rxground.js';
import { DRIFT_DAY, DAY_PIC, daySolids, layDay, dayPicture } from './driftday.js';
import { layBlocks } from './drift.js';
import BRIDGE from './ahvenisto-bridge.json';

export const LIFE = !/[?&]finLife=0/.test(location.search);

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const LIN = new Uint16Array(256).map((_, i) => { const c = i / 255; return Math.round(65535 * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)); });

// ---- the file: name -> { n, at (Int16 x 4), nor (Int8 x 4), col (Uint8 x 4), idx }
let asked = null;
const unitsOf = (file) => fetch(`${DATA}bake/${file}.bin`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(`${file}.bin ${r.status}`)))).then((buf) => {
  const dv = new DataView(buf), units = new Map(), text = new TextDecoder();
  let o = 4;
  for (let k = dv.getUint32(0, true); k > 0; k--) {
    const l = dv.getUint8(o), name = text.decode(new Uint8Array(buf, o + 1, l)); o += 1 + l;
    const n = dv.getUint32(o, true), m = dv.getUint32(o + 4, true); o += 8;
    const raw = buf.slice(o, o + n * 16); o += n * 16;
    units.set(name, { n, at: new Int16Array(raw), nor: new Int8Array(raw), col: new Uint8Array(raw), idx: new Uint16Array(buf.slice(o, o + m * 2)) }); o += m * 2;
  }
  return units;
}).catch((err) => { console.warn('life', err); return null; });
// (the drift day's units beside the weekend's own, driftday.js; `day`: that file came; and the rallycross's, rxside.js)
export const askLife = () => (asked ||= Promise.all([unitsOf('life'), DRIFT_DAY ? unitsOf('driftday') : null, unitsOf('rallycross')]).then(([units, day, rx]) => {
  if (!units) return units;
  for (const more of [day, rx]) if (more) for (const [name, g] of more) units.set(name, g);
  units.day = !!day;
  return units;
}));

// ---- the one program: three.js's Lambert with a few lines before the corner is placed
const U = { uLife: { value: 0 } };        // (the clock)
const MOVE = /* glsl */ `#include <begin_vertex>
  {
    // (the piece is in centimetres; aLife: x the kind of move, y how much of it this corner takes, z whose clock, w a spare)
    float kind = floor(aLife.x * 255.0 + 0.5), w = aLife.y, ph = aLife.z * 40.0, t = uLife;
    if (kind > 0.5) {
      if (kind < 3.5) {
        // a flag: runs of waves from the pole out, larger towards its free edge
        float a = aLife.w * 9.0;
        ${WINDY ? 'float blow = 0.3 + 1.1 * gustAt((modelMatrix * vec4(position, 1.0)).xz);' : 'float blow = 1.0;'}      // (a gust that goes over the map takes them one after another: src/world/wind.js)
        transformed += normal * w * blow * (13.0 * sin(a - t * 5.2 + ph) + 5.0 * sin(a * 2.3 - t * 8.1 + ph * 2.0));
        transformed.y -= w * w * (9.0 + 4.0 * sin(t * 1.3 + ph)${WINDY ? ' + 46.0 * max(0.0, 0.9 - blow)' : ''});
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
    s.uniforms.uLife = U.uLife; if (WINDY) s.uniforms.uWind = WIND;
    s.vertexShader = (WINDY ? WIND_GLSL : '') + 'attribute vec4 aLife;\nuniform float uLife;\nvarying vec3 vLifeAt;\n' + s.vertexShader.replace('#include <begin_vertex>', MOVE).replace('#include <project_vertex>', '#include <project_vertex>\n  vLifeAt = position * 0.01;');
    // (no flat colour: road dust and wear in soft blotches of a hand's and an arm's size; and on what is stone, root or timber, told
    //  by its warm colour, a grain of a centimetre or two, only where it is more than a pixel; the flags have a picture and no
    //  colours at their corners)
    s.fragmentShader = `varying vec3 vLifeAt;
float lfh(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float lfn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(lfh(i), lfh(i + vec2(1.0, 0.0)), f.x), mix(lfh(i + vec2(0.0, 1.0)), lfh(i + 1.0), f.x), f.y); }
` + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  { vec2 q = vec2(vLifeAt.x + 0.7 * vLifeAt.y, vLifeAt.z - 0.6 * vLifeAt.y); diffuseColor.rgb *= 0.84 + 0.2 * lfn(q * 1.9) + 0.12 * lfn(q * 9.0);\n#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )\n    float e = smoothstep(0.2, 0.35, 1.0 - vColor.b / max(vColor.r, 0.01)) * (1.0 - smoothstep(0.004, 0.016, length(fwidth(q))));\n    if (e > 0.0) diffuseColor.rgb *= 1.0 + e * (0.5 * lfn(q * 34.0) + 0.34 * lfn(q * 83.0) - 0.42);\n#endif\n  }');
  };
  m.customProgramCacheKey = () => 'hml-life' + key;
  return m;
}

// a unit's corners' life, three bytes each: life(u, y, v) -> [kind, weight, w]
function weights(g, life) {
  const out = new Uint8Array(g.n * 3);
  for (let i = 0; i < g.n; i++) { const L = life(g.at[i * 8] / 200, g.at[i * 8 + 1] / 200, g.at[i * 8 + 2] / 200); out[i * 3] = L[0]; out[i * 3 + 1] = Math.min(255, Math.max(0, L[1] * 255)); out[i * 3 + 2] = (L[2] || 0) * 255; }
  return out;
}

// ---- one merged piece: units laid into it with their own colours
class Piece {
  constructor(x, z, y, moving) {
    this.x = x; this.z = z; this.y = y; this.n = 0; this.m = 0; this.moving = moving;
    this.at = new Int16Array(4096); this.nor = new Int8Array(4096); this.col = new Uint16Array(4096); this.idx = new Uint32Array(6144);
    if (moving) this.life = new Uint8Array(4096);
  }
  room(n, m) {
    const grow = (a, need) => { if (a.length >= need) return a; const b = new a.constructor(Math.max(need, a.length * 2)); b.set(a); return b; };
    this.at = grow(this.at, (this.n + n) * 4); this.nor = grow(this.nor, (this.n + n) * 4); this.col = grow(this.col, (this.n + n) * 4); this.idx = grow(this.idx, this.m + m);
    if (this.moving) this.life = grow(this.life, (this.n + n) * 4);
  }
  // g: a unit; at (x, y, z) turned so its front looks along yaw; c1, c2 its colours (0xrrggbb); s its size; tip: leant
  // along with the ground (its slope along x and z), lean: metres aside in x and z for each one up; on: the ground's
  // height at (x, z), each corner over its own piece of it (loose stones down an uneven bank); life: (u, y, v) -> [kind, weight, w] for each corner, clock its phase
  // (23 Dec 2026, his "save the circuit ready-built": the colours are a table of a unit's few, and the loop's lists are its
  // own names)
  lay(g, x, y, z, yaw, c1 = 0xffffff, c2 = 0x2c2f3a, { s = 1, long = 1, high = 1, tip = null, lean = null, life = null, clock = 0, on = null } = {}) {
    this.room(g.n, g.idx.length);
    const cs = Math.cos(yaw), sn = Math.sin(yaw), ox = (x - this.x) * 100, oy = (y - this.y) * 100, oz = (z - this.z) * 100, n0 = this.n, k5 = s * 0.5, ku = k5 * long, ky = k5 * high, n = g.n;
    const { at, nor, col, idx } = this, G = g.at, GN = g.nor, GC = g.col, tx = tip ? tip[0] : 0, tz = tip ? tip[1] : 0, lx = lean ? lean[0] : 0, lz = lean ? lean[1] : 0;
    const R = [1, c1 >> 16 & 255, c2 >> 16 & 255], V = [1, c1 >> 8 & 255, c2 >> 8 & 255], B = [1, c1 & 255, c2 & 255];
    for (let i = 0, a = 0, q = 0, o = n0 * 4; i < n; i++, a += 8, q += 16, o += 4) {
      const u = G[a] * ku, h = G[a + 1] * ky, v = G[a + 2] * k5, wx = u * cs + v * sn, wz = v * cs - u * sn;
      at[o] = ox + wx + h * lx; at[o + 1] = on ? h + (on(x + wx * 0.01, z + wz * 0.01) - this.y) * 100 : oy + h + wx * tx + wz * tz; at[o + 2] = oz + wz + h * lz;
      const nx = GN[q + 8], nz = GN[q + 10], slot = GC[q + 15];
      nor[o] = nx * cs + nz * sn; nor[o + 1] = GN[q + 9]; nor[o + 2] = nz * cs - nx * sn;
      // (0 the first colour, 128 the second, anything else the unit's own)
      const p = slot === 0 ? 1 : slot === 128 ? 2 : 0, r = GC[q + 12], gr = GC[q + 13], b = GC[q + 14];
      col[o] = LIN[p ? r * R[p] / 255 | 0 : r]; col[o + 1] = LIN[p ? gr * V[p] / 255 | 0 : gr]; col[o + 2] = LIN[p ? b * B[p] / 255 | 0 : b];
    }
    if (this.moving) {
      const L = life && weights(g, life), out = this.life, c = clock * 255;
      for (let i = 0, o = n0 * 4, l = 0; i < n; i++, o += 4, l += 3) {
        if (L) { out[o] = L[l]; out[o + 1] = L[l + 1]; out[o + 3] = L[l + 2]; } else out[o] = out[o + 1] = out[o + 3] = 0;
        out[o + 2] = c;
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
    if (this.moving) g.setAttribute('aLife', new THREE.BufferAttribute(this.life.slice(0, this.n * 4), 4, true));
    g.setIndex(new THREE.BufferAttribute(this.n > 65535 ? this.idx.slice(0, this.m) : Uint16Array.from(this.idx.subarray(0, this.m)), 1));
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.position.set(this.x, this.y, this.z); m.scale.setScalar(0.01); m.updateMatrix(); m.matrixAutoUpdate = false; m.name = name; m.receiveShadow = true;
    return m;
  }
}

// ---- cloth and boards with a picture on them, one piece: sheets that wave (feathers, flags) and still ones (a banner on a wall, the
// drift day's screen), all by the '-flag' program. A `rect` is the picture's box in its own pixels, from its upper left
const ROD = [[0, 0.08], [0, 2.6], [0.02, 3.5], [0.12, 4.2], [0.36, 4.72], [0.7, 4.92]];              // (the feather's rod, life.py)
const rodU = (y) => { for (let k = 0; k + 1 < ROD.length; k++) if (y <= ROD[k + 1][1]) return ROD[k][0] + (ROD[k + 1][0] - ROD[k][0]) * (y - ROD[k][1]) / (ROD[k + 1][1] - ROD[k][1]); return 0.7; };
class Cloth {
  constructor(x, z, y, put) { this.x = x; this.z = z; this.y = y; this.put = put; this.pos = []; this.nor = []; this.uv = []; this.life = []; this.idx = []; }
  // nu by nv cells, point(f across, g along) -> [u, y] in the sheet's own plane, turned to yaw; clock: its phase, null for a still one
  sheet(x, y, z, yaw, nu, nv, point, rect, clock, along = false) {
    const { pos, nor, uv, life, idx } = this, o = pos.length / 4, c = Math.cos(yaw), s = Math.sin(yaw), still = clock === null;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const f = i / nu, g = j / nv, [u, h] = point(f, g);
      pos.push((x + c * u - this.x) * 100, (y + h - this.y) * 100, (z - s * u - this.z) * 100, 0); nor.push(s * 127, 0, c * 127, 0);
      uv.push(rect[0] + (rect[2] - rect[0]) * f, rect[3] + (rect[1] - rect[3]) * g);
      if (still) life.push(0, 0, 0, 0); else life.push(3, Math.min(255, f * (along ? 90 : 255)), clock * 255, (along ? g * 0.6 + f * 0.3 : f) * 255);
      if (i < nu && j < nv) { const a = o + j * (nu + 1) + i; idx.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); }
    }
  }
  // four corners [x, y, z]: lower left, lower right, upper right, upper left as one looks at it
  quad(a, b, c, d, rect) {
    const { pos, nor, uv, life, idx } = this, o = pos.length / 4, l = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, nx = -(b[2] - a[2]) / l, nz = (b[0] - a[0]) / l;
    for (const q of [a, b, c, d]) { pos.push((q[0] - this.x) * 100, (q[1] - this.y) * 100, (q[2] - this.z) * 100, 0); nor.push(nx * 127, 0, nz * 127, 0); life.push(0, 0, 0, 0); }
    uv.push(rect[0], rect[3], rect[2], rect[3], rect[2], rect[1], rect[0], rect[1]); idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  feather(x, y, z, yaw, rect, clock) {
    this.put('feather', x, z, yaw, 0xffffff, 0, y);
    this.sheet(x, y, z, yaw, 3, 12, (f, g) => { const h = 1.0 + 3.9 * g, a = rodU(h); return [a + (0.74 - a) * f, h - 0.1 * f * (1 - g)]; }, rect, clock, true);
  }
  mesh(map, [w, h], name, far) {
    const g = new THREE.BufferGeometry(), uv = Float32Array.from(this.uv);
    for (let i = 0; i < uv.length; i += 2) { uv[i] /= w; uv[i + 1] = 1 - uv[i + 1] / h; }
    g.setAttribute('position', new THREE.BufferAttribute(Int16Array.from(this.pos), 4)); g.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(this.nor), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setAttribute('aLife', new THREE.BufferAttribute(Uint8Array.from(this.life), 4, true)); g.setIndex(this.idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, alive(new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: 0.12 }), '-flag'));
    m.position.set(this.x, this.y, this.z); m.scale.setScalar(0.01); m.updateMatrix(); m.matrixAutoUpdate = false; m.receiveShadow = true;
    m.name = name; m.userData.within = far; haze.inAside(m, false);
    return m;
  }
}

// ---- colours: worn paint and cloth, none loud
const TENTS = [0xdfe3e8, 0x41618f, 0x9c4a45, 0xe4e2dc, 0x3f6b66, 0x35394a, 0xc9a45c], VANS = [0xe3e2de, 0xb9bec6, 0x54688c, 0xe3e2de, 0x7d4a48, 0x4c5557, 0xd8d3c4];
const CARS = [0x9e3f3a, 0x3f5f8f, 0xd8c79a, 0x3e6b52, 0xd9d6cf, 0xc27a3e, 0x6c86a5, 0x2f3540];

// ---- the paddock's five pitches: [unit, u, v, yaw, y] with +v to the aisle; `solid`: [u, v, half u, half v]
const HALF = Math.PI / 2;
const PITCH = [
  { w: 8.6, units: [['van', -2.8, -0.9, Math.PI], ['tent6', 1.1, 0.7, HALF], ['saloon', 1.1, 0.9, 0.03], ['kitpile', 3.6, -1.7, 0.2], ['table', 3.5, 1.1, HALF], ['chair', 3.4, 2.8, -0.7], ['chair', 4.0, -0.4, 2.2]],
    solid: [[-2.8, -0.9, 1.05, 2.8], [1.1, 0.7, 1.55, 3.05], [3.5, -0.4, 0.6, 1.9]] },
  { w: 9.4, units: [['camper', -3.2, -0.6, 0], ['tent3', 0.5, 2.3, 0], ['boxtrailer', 3.3, -0.9, Math.PI], ['saloon', 0.3, -2.4, 0.08], ['kitpile', -0.6, 3.0, 1.4], ['table', 0.9, 1.6, 0], ['chair', 0.1, 2.4, 0.5], ['chair', 1.4, 2.6, -0.4]],
    solid: [[-3.2, -0.6, 1.15, 3.2], [0.5, 2.3, 1.55, 1.55], [3.3, -0.9, 1.15, 2.75], [0.3, -2.4, 0.85, 2.15]] },
  { w: 9.2, units: [['tent8', 0, 1.1, 0], ['saloon', -2.3, 1.2, 0.05], ['saloon', 0.7, 1.0, Math.PI - 0.04], ['kitpile', 3.0, 0.2, -0.3], ['van', -1.4, -3.2, HALF], ['table', 2.9, 2.5, 0]],
    solid: [[0, 1.1, 4.05, 2.55], [-1.4, -3.2, 2.8, 1.05]] },
  { w: 7.2, units: [['flattrailer', -1.6, 0.6, 0], ['saloon', -1.6, 0.3, Math.PI, 0.57], ['van', 1.7, -0.6, 0], ['kitpile', 0.2, 3.1, 0.9], ['chair', 2.0, 3.0, 0.3]],
    solid: [[-1.6, 0.3, 1.4, 2.6], [1.7, -0.6, 1.05, 2.8]] },
  { w: 7.4, units: [['van', -1.9, -0.7, Math.PI], ['tent3', 1.4, 1.2, 0], ['saloon', 1.4, 0.9, 0.0], ['kitpile', -0.3, 3.2, 2.6], ['table', 2.9, -1.7, HALF]],
    solid: [[-1.9, -0.7, 1.05, 2.8], [1.4, 1.1, 1.55, 2.2]] },
];
// the rows they stand in: their middle line's two ends (game metres) and which way its aisle lies (+1 east, -1 west)
const ROWS = [[[59, 109], [111, 189], -1], [[44, 118], [93, 193], 1], [[37.5, 124], [84, 195], -1]];

// d: { world, group, P, HW, NORM, pit (the pit wall's run), posts (the marshals' places), boxes (the buildings'), phone, shadows, side (rxside.js) }
export function* buildLife({ world, group, P, HW, NORM, pit, posts, boxes, phone, shadows, side, covers }) {
  let units; askLife().then((u) => { units = u; });
  const t0 = performance.now();
  while (units === undefined && performance.now() - t0 < 120000) yield 'wait';
  if (!units) return null;
  const N = P.length, S = 48, K = phone ? 0.5 : 1, H = (x, z) => world.heightAt(x, z);
  const still = new Map(), solid = [];
  const cell = (map, size, x, z, moving) => { const a = Math.floor(x / size), b = Math.floor(z / size), k = a * 4096 + b; let p = map.get(k); if (!p) map.set(k, (p = new Piece((a + 0.5) * size, (b + 0.5) * size, H((a + 0.5) * size, (b + 0.5) * size), moving))); return p; };
  const pick = (list, r) => list[Math.floor(r * 0.9999 * list.length)];
  const set = (name, x, z, yaw, c1, c2, y = H(x, z), opt) => cell(still, S, x, z, false).lay(units.get(name), x, y, z, yaw, c1, c2, opt);
  // (nothing of the weekend's own stands on the rallycross: rxground.js; what is beside that comes from rxside.js)
  const put = (name, x, z, ...more) => { if (!inOpen(x, z)) set(name, x, z, ...more); };
  const tip = (x, z) => [(H(x + 1, z) - H(x - 1, z)) / 2, (H(x, z + 1) - H(x, z - 1)) / 2];
  const paved = (x, z) => world.surfaceAt(x, z) === SURFACE.PAVED;
  const free = (x, z, pad = 0.6) => boxes.every((b) => { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.yaw), s = Math.sin(b.yaw); return Math.abs(dx * c - dz * s) > b.hx + pad || Math.abs(dx * s + dz * c) > b.hz + pad; });

  // ---- the paddock: rows of teams, a gap now and then, each row's pitches in turn of their own
  // (on a drift day the teams' coaches have the two rows by the straight: driftday.js)
  for (let r = units.day ? 2 : 0; r < ROWS.length; r++) {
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
      if (jobs.late()) yield;
    }
  }
  // the food stall by the paddock's south end with two toilets beside it, the loudspeakers' posts
  {
    const yaw = Math.atan2(-0.83, 0.55), x = 118, z = 203;
    if (paved(x, z) && free(x, z, 2)) {
      put('stall', x, z, yaw); solid.push({ x, z, yaw, hx: 2.2, hz: 1.15 });
      const at = (u, v) => [x + Math.cos(yaw) * u + Math.sin(yaw) * v, z - Math.sin(yaw) * u + Math.cos(yaw) * v];
      for (const u of [5.2, 6.5]) { const [tx, tz] = at(u, -0.4); put('toilet', tx, tz, yaw + 0.05 * u); solid.push({ x: tx, z: tz, yaw, hx: 0.6, hz: 0.6 }); }
    }
    for (const [mx, mz] of units.day ? [[69.2, 119.8], [99, 165.6], [52, 168]] : [[72, 118], [100, 160], [52, 168]]) if (free(mx, mz)) { put('mast', mx, mz, 0.6); solid.push({ x: mx, z: mz, yaw: 0, hx: 0.12, hz: 0.12 }); }
  }
  yield;
  // ---- the blue pipe railing on the bank outside the wide bend (bank.js)
  {
    const walk = bankRail();
    for (let k = 0; k + 1 < walk.length; k++) {
      const [x, z] = walk[k], [x1, z1] = walk[k + 1], y = H(x, z), y1 = H(x1, z1);
      if (world.surfaceAt(x, z) === SURFACE.PAVED) continue;
      const yaw = Math.atan2(x1 - x, z1 - z) - HALF;
      put('piperail', x, z, yaw, 0x4c78b8, 0, y, { tip: [(y1 - y) * (x1 - x) / 4, (y1 - y) * (z1 - z) / 4] });
      if (jobs.late()) yield;
    }
  }
  yield;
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
  // ---- what else stands round the lap: marshals' frames, tyre walls, fences, poles, board walls, stones (seen.js)
  yield* laySeen({ world, put, posts, phone, late: () => jobs.late() });
  // ---- the drift day beside the course (driftday.js)
  if (units.day) {
    const day = new Cloth(60, 150, H(60, 150), put);
    yield* layDay({ world, put, cloth: day, phone, late: () => jobs.late() });
    solid.push(...daySolids());
    layBlocks(world, put);
    yield 'frame';
    const map = dayPicture(); jobs.upload(map); yield;
    group.add(day.mesh(map, DAY_PIC, 'ahvenisto drift day cloths', phone ? 200 : 420));
    yield;
  }
  if (side) yield* side.lay({ units, put: set, tip, solid, group: group.real || group, shadows, phone });
  // ---- into the scene
  const mat = alive(new THREE.MeshLambertMaterial({ vertexColors: true }), '');
  const reach = phone ? 200 : 420;
  // (the tyre walls under cloth, which give: each a piece of its own, softcovers.js)
  if (covers) yield* covers.lay({ units, piece: (x, z, y) => new Piece(x, z, y, false), group: group.real || group, mat, shadows, reach, phone });
  for (const p of still.values()) { const m = p.mesh(mat, 'ahvenisto life'); m.castShadow = shadows; m.userData.within = reach; haze.inAside(m, false); group.add(m); yield; }
  // (the bridge over the lower road, whole and seen from as far as its deck: src/world/decks.js draws only its top)
  if (units.has('bridge')) { const [x, z, y] = BRIDGE.at, p = new Piece(x, z, y, false); p.lay(units.get('bridge'), x, y, z, 0); const m = p.mesh(mat, 'ahvenisto bridge'); m.castShadow = shadows; group.add(m); yield; }
  yield* world.addSolidsSteps(solid);
  yield* buildFlags({ world, group, units, pit, P, mat, put: null, phone, far: reach });
  yield* buildWater({ world, group, units, mat });
  return { solids: solid.length, pieces: still.size, tents: solid.length, blocks: !!units.day };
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
  const cloths = new Cloth(ref[0], ref[1], rods.y, (name, x, z, yaw, c1, c2, y) => rods.lay(units.get(name), x, y, z, yaw));
  let n = 0;
  for (let s = 34; s < L - 8; s += phone ? 24 : 12, n++) {
    const [x, z, yaw] = at(s, 2.3), y = H(x, z);
    if (world.roofAt(x, z) > y + 0.5) continue;
    cloths.feather(x, y, z, yaw, [n % 3 * 64 + 2, 1, n % 3 * 64 + 62, 255], hash(n, 3));
    if (jobs.late()) yield;
  }
  for (let k = 0; k < 4; k++) {
    const [x, z] = at(13 + k * 3.2, 3.6), y = H(x, z), yaw = -0.42;
    rods.lay(units.get('pole'), x, y, z, 0);
    cloths.sheet(x + 0.05, y, z, yaw, 8, 4, (f, g) => [f * 2.35, 7.35 + 1.45 * g], k % 2 ? [194, 129, 510, 255] : [194, 1, 510, 127], hash(k, 9));
  }
  const rod = rods.mesh(mat, 'ahvenisto flag rods'); rod.userData.within = far; haze.inAside(rod, false); group.add(rod);
  yield 'frame';
  const map = flagPicture(); jobs.upload(map);
  group.add(cloths.mesh(map, [512, 256], 'ahvenisto flags', far));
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

// once a frame: the clock
export function lifeTick(now) { U.uLife.value = (now / 1000) % 3600; }
