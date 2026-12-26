// The wear of the Helsinki Thunder circuit, laid (thunderwear.js says where, tools/hel/thunder/blender/marks.py what it looks like): iron lids and drain grates in the
// road, tyre rubber, car paint and broken edges on the wall, leaves and litter along its foot, a few old markings rolled over with dark paint.
//
// All of it is one picture of 25 flat things with their relief, taken in Blender, so it is one material and one merged piece for each 60 m of the course, drawn near the
// car only. A computer's has the relief, the gloss and which of it is bare metal: the low sun finds a lid's ribs, a worn frame mirrors the sky and the houses as the cars'
// paint does, old markings shine otherwise than the road. A phone's is the colours alone at half the size (0.7 MB on its card).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { ktx2Ready } from '../../ktx2.js';
import { DATA } from '../../city.js';
import MARKS from './thunder-marks.json';
import { wall } from './thunderplan.js';
import { BLACKED, BLACKED_LINES, across, drifts, iron, own, rubs, width } from './thunderwear.js';

const W = 2048, H = 1024, CUT = 60, TOP = 1.078, EDGE = 3;                  // (the picture; m a piece; m: the wall's face; px kept clear round a tile)

export async function marksPictures(phone) {
  const k = ktx2Ready();
  if (!k || /[?&]ktx2=0/.test(location.search)) return null;               // (no plain picture beside them: a page without packed ones goes without the wear)
  const [map, relief] = await Promise.all([k.loadAsync(`${DATA}bake/thunder-marks${phone ? '-s' : ''}.ktx2`), phone ? null : k.loadAsync(`${DATA}bake/thunder-marks-n.ktx2`)]);
  map.name = 'thunder marks'; map.anisotropy = phone ? 4 : 8;
  if (relief) { relief.name = 'thunder marks relief'; relief.anisotropy = 4; }
  return { map, relief };
}

// (relief: across and up in red and green, blue how rough, alpha how much bare metal)
const RELIEF = [
  ['#include <roughnessmap_fragment>', 'vec4 mk = texture2D( normalMap, vNormalMapUv );\n  float roughnessFactor = roughness * mk.b;'],
  ['#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * mk.a;'],
  ['#include <normal_fragment_maps>', 'vec3 mapN = vec3( ( mk.xy * 2.0 - 1.0 ) * normalScale, 0.0 );\n  mapN.z = sqrt( max( 0.04, 1.0 - dot( mapN.xy, mapN.xy ) ) );\n  normal = normalize( tbn * mapN );'],
];
function reliefHook(shader, r) {
  THREE.MeshStandardMaterial.prototype.onBeforeCompile?.call(this, shader, r);
  for (const [a, b] of RELIEF) { if (!shader.fragmentShader.includes(a)) console.warn('thunder marks: no', a); shader.fragmentShader = shader.fragmentShader.replace(a, b); }
}
export function marksMaterial({ map, relief }) {
  const o = { map, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 };
  const m = relief ? new THREE.MeshStandardMaterial({ ...o, normalMap: relief, roughness: 1, metalness: 1 }) : new THREE.MeshLambertMaterial(o);
  if (relief) { m.onBeforeCompile = reliefHook; m.customProgramCacheKey = () => 'thunder marks'; }
  m.userData.notCar = true; m.userData.shared = true; m.userData.pastel = true;
  return m;
}

// one piece: corners with their way up, their place in the picture and their tint (its fourth: how strong the mark is)
class Piece {
  constructor() { this.pos = []; this.nor = []; this.uv = []; this.col = []; this.idx = []; }
  // four corners a, b, c, d going round against the clock as they are seen, [x, y, z, u, v] each
  quad(a, b, c, d, n, tint, s) {
    const o = this.pos.length / 3;
    for (const q of [a, b, c, d]) { this.pos.push(q[0], q[1], q[2]); this.nor.push(n[0] * 127, n[1] * 127, n[2] * 127, 0); this.uv.push(q[3], q[4]); this.col.push(tint.r * 255, tint.g * 255, tint.b * 255, (q[5] ?? s) * 255); }
    this.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  mesh(mat, within) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(this.nor), 4, true));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(this.col), 4, true));
    g.setIndex(this.idx); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData.boxed = true;
    const m = new THREE.Mesh(g, mat);
    m.name = 'thunder wear'; m.renderOrder = 1.2; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = within;
    return m;
  }
}
// a tile's place in the picture (v up from its foot)
const rect = (name) => { const [x, y, w, h, mw, mh] = MARKS[name]; return { u0: (x + EDGE - 1) / W, u1: (x + w - EDGE + 1) / W, v0: 1 - (y + h - EDGE + 1) / H, v1: 1 - (y + EDGE - 1) / H, mw, mh }; };
const WHITE = new THREE.Color(1, 1, 1);

// sheets of the picture laid on the ground, merged by squares of `cut` metres (another place that wants these lids: marksPictures, marksMaterial, then this, and cells' own mesh())
export function sheets(h, cut = CUT) {
  const cells = new Map();
  const piece = (x, z) => { const k = `${Math.floor(x / cut)} ${Math.floor(z / cut)}`; let p = cells.get(k); if (!p) cells.set(k, (p = new Piece())); return p; };
  // a tile flat on the ground, its middle at x, z and its right along (rx, rz); nx by nz fields so it lies as the road does; strong(u, v): how strong at a corner
  const flat = (tile, x, z, rx, rz, { long = 1, deep = 1, nx = 2, nz = 2, lift = 0.02, colour = WHITE, a = 1, from = 0, to = 1, strong = null } = {}) => {
    const T = rect(tile), p = piece(x, z), L = T.mw * long, D = T.mh * deep, at = (i, j) => { const u = i / nx, v = j / nz, e = (u - 0.5) * L, f = (v - 0.5) * D, px = x + rx * e + rz * f, pz = z + rz * e - rx * f; return [px, h(px, pz) + lift, pz, T.u0 + (T.u1 - T.u0) * (from + (to - from) * u), T.v0 + (T.v1 - T.v0) * v, strong ? a * strong(u, v) : a]; };
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const A = at(i, j), B = at(i + 1, j), C = at(i + 1, j + 1), E = at(i, j + 1), ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = E[0] - A[0], vy = E[1] - A[1], vz = E[2] - A[2], n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], l = Math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) || 1;
      p.quad(A, B, C, E, [n[0] / l, n[1] / l, n[2] / l], colour, a);
    }
  };
  return { cells, piece, flat };
}

// h(x, z): the road's height; slabs: wall()'s numbers with a board before them. Added to `group`; what lies loose under the marks is handed back
export function* thunderWear({ group, h, boards, phone }) {
  let got;
  marksPictures(phone).then((t) => { got = t; }, (e) => { got = null; console.warn('thunder marks', e?.message || e); });
  while (got === undefined) yield 'wait';
  if (!got) return null;
  yield 'frame';
  jobs.upload(got.map); yield 'frame';
  if (got.relief) { jobs.upload(got.relief); yield 'frame'; }
  const mat = marksMaterial(got), S = wall(), tint = new THREE.Color(), few = phone ? 0.55 : 1, { cells, piece, flat } = sheets(h);
  // ---- 4 first (a lid lies over it): bars and dashes in dark paint
  for (const [st, k0, k1, m] of BLACKED) {
    const w = width(st), n = Math.floor((k1 - k0) * w / 1.15), a = across(st - 0.5, 0.5), b = across(st + 0.5, 0.5), l = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), fx = (b[0] - a[0]) / l, fz = (b[1] - a[1]) / l;
    for (let i = 0; i < n; i++) { const [x, z] = across(st + 0.06 * (own(st, i) - 0.5), k0 + ((i + 0.5) * 1.15) / w); flat('bar', x, z, i % 2 ? fx : -fx, i % 2 ? fz : -fz, { long: m / 3.6, nx: 3, nz: 1, lift: 0.012, a: 0.82 + 0.18 * own(i, st) }); }
    if (jobs.late()) yield;
  }
  for (const [from, to, k, on, off] of BLACKED_LINES) for (let s = from, i = 0; s < to; s += (on + off) / 2, i++) {
    const a = across(s, k), b = across(s + on / 2, k), l = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2);
    flat(`strip${i % 2}`, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[0] - a[0]) / l, (b[1] - a[1]) / l, { long: (l + 0.12) / 4, nx: 2, nz: 1, lift: 0.012, a: 0.85 });
  }
  yield;
  // ---- 2: leaves and litter, their heap against the wall
  for (const d of drifts((i) => !boards.has(i))) {
    if (jobs.late()) yield;
    if (d.t < 0.16 + 0.5 * (1 - few) * own(d.i, 5)) continue;
    const s = S[d.i], c = Math.cos(s.yaw), q = Math.sin(s.yaw), j = own(d.i, 7), deep = 0.7 + 0.75 * d.t, half = 0.253 * deep, x = s.x - q * (half + d.out + 0.004) + c * (j - 0.5) * 0.5, z = s.z - c * (half + d.out + 0.004) - q * (j - 0.5) * 0.5;
    const e = Math.min(1, 0.25 + 1.1 * d.t);
    // (thicker or thinner along the wall as the next slab has it; one tile or the other, either way about. Its top to the wall)
    flat(d.t > 0.45 || j > 0.6 ? 'drift0' : 'drift1', x, z, -c, q, { long: 1.02, deep, nx: 2, nz: 1, a: e, from: j > 0.5 ? 1 : 0, to: j > 0.5 ? 0 : 1 });
  }
  yield;
  // ---- 1: lids and grates
  for (const q of iron()) { const big = MARKS[q.tile][4] > 0.6; flat(q.tile, q.x, q.z, q.rx, q.rz, { nx: big ? 2 : 1, nz: big ? 2 : 1, lift: 0.024 }); if (jobs.late()) yield; }
  yield;
  // ---- 3: on the wall. A mark goes on over the slabs' joints as far as it is long; it lies the way the cars go (a slab's a is where they come from)
  const { marks, bits } = rubs((i) => !boards.has(i)), len = (s) => Math.sqrt((s.b[0] - s.a[0]) ** 2 + (s.b[1] - s.a[1]) ** 2);
  for (const m of marks) {
    if (jobs.late()) yield;
    if (own(m.slab * 7.7 + m.at, 3) > few) continue;
    const T = rect(m.tile), L = T.mw * m.long, D = T.mh * m.tall;
    tint.setHex(m.tint);
    let y0 = Math.max(0.03, m.y - D / 2), y1 = m.y + D / 2;
    if (y1 > TOP) { y0 -= y1 - TOP; y1 = TOP; }
    for (let i = m.slab, start = -m.at, k = 0; k < 4 && start < L; k++, i++) {
      const s = S[i], l = s ? len(s) : 0;
      if (!s || s.run !== S[m.slab].run || boards.has(i)) break;
      const t0 = Math.max(0.013, -start), t1 = Math.min(l - 0.013, L - start);       // (m along this slab; `start`: where on the mark it begins)
      if (t1 - t0 > 0.02) {
        const nx = -Math.sin(s.yaw), nz = -Math.cos(s.yaw), ha = h(s.a[0], s.a[1]) - 0.02, hb = h(s.b[0], s.b[1]) - 0.02;
        const at = (t, y, v) => { const f = t / l; return [s.a[0] + (s.b[0] - s.a[0]) * f + nx * 0.005, ha + (hb - ha) * f + y, s.a[1] + (s.b[1] - s.a[1]) * f + nz * 0.005, T.u0 + (T.u1 - T.u0) * ((start + t) / L), v]; };
        const A = at(t0, y0, T.v0), B = at(t1, y0, T.v0), C = at(t1, y1, T.v1), E = at(t0, y1, T.v1), p = piece(s.x, s.z);
        if (s.side > 0) p.quad(A, B, C, E, [nx, 0, nz], tint, m.a); else p.quad(B, A, E, C, [nx, 0, nz], tint, m.a);
      }
      start += l;
    }
  }
  yield;
  const pieces = [];
  for (const p of cells.values()) { const m = p.mesh(mat, phone ? 75 : 170); group.add(m); pieces.push(m); if (jobs.late()) yield; }
  return { bits, pieces, marks: marks.length };
}
