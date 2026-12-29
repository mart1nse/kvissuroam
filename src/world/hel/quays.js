// Helsinki's quays (Martin, 23 Dec 2026: "Build a realistic city in blender, real kerbs, pavement types ... barriers"): 40 km of the shore is
// built up in a wall, and the map's 2 m ground fell from its paving into the sea over the last 4 m. tools/hel/quays.py measures where, a file a
// map square, asked for with the square (world.onSectorAsk) and let go with it:
// - the ground goes on level to the edge: a bump of the ground's own (`top`: the ground's program draws it with the setts or tarmac that is there;
//   `at`: the wheels stand on the very same triangles);
// - the wall below it, a coping of granite blocks along the edge, and within 130 m of the car timber fenders and ladders on some of the old
//   granite ones, rubber fenders on the harbours' concrete. A square's wall and coping are a piece each, their materials shared by all, nothing of it worked at in a frame.
// `&quays=0` without them.
import { wetPaving } from '../wettop.js';
import * as THREE from 'three';
import { DATA as CITY_DATA, NEW_PREVIEW, RIGA } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { TILES, askTiles, tiled, tilesReady } from '../tiles.js';
import { unpacked } from '../tln/greenfile.js';
import { cardOnly } from '../cardonly.js';

const DATA = `${CITY_DATA}quays/`, S = 640, G0 = -800;
const C = 4, N = S / C;                                                      // (m: the cells its triangles are looked up by)
export const QUAYS = NEW_PREVIEW && typeof location !== 'undefined' && !/[?&]quays=0/.test(location.search);
const HANG = 160, NEAR = 130;
const KINDS = ['ashlar', 'slabs', 'kerb', 'boards'], SEA = 0.2, FOOT = -0.9;

const squares = new Map();                                                    // 'sx_sz' -> a square's file, read

function read(buf, x0, z0) {
  const h = new Uint16Array(buf, 0, 4), [nt, nv, nl] = h, v = new Uint16Array(buf, 8, nv * 4), index = new Uint16Array(buf, 8 + nv * 8, nt * 3);
  const x = new Float32Array(nv), z = new Float32Array(nv), y = new Float32Array(nv);
  for (let i = 0; i < nv; i++) { x[i] = v[i * 4] / 100; z[i] = v[i * 4 + 1] / 100; y[i] = ((v[i * 4 + 3] << 16) >> 16) / 100; }
  // the triangles by the cell they lie in (each lies in one: they are cut on the ground's 2 m squares)
  const cell = new Uint16Array(nt), heads = new Uint16Array(N * N + 1), order = new Uint16Array(nt);
  for (let t = 0; t < nt; t++) {
    const a = index[t * 3], b = index[t * 3 + 1], c = index[t * 3 + 2];
    cell[t] = Math.min(N - 1, Math.floor((z[a] + z[b] + z[c]) / 3 / C)) * N + Math.min(N - 1, Math.floor((x[a] + x[b] + x[c]) / 3 / C));
    heads[cell[t] + 1]++;
  }
  for (let i = 0; i < N * N; i++) heads[i + 1] += heads[i];
  const at = heads.slice();
  for (let t = 0; t < nt; t++) order[at[cell[t]]++] = t;
  const dv = new DataView(buf), lines = [];
  let o = 8 + nv * 8 + nt * 6;
  for (let i = 0; i < nl; i++) {
    const kind = dv.getUint8(o), ends = dv.getUint8(o + 1), n = dv.getUint16(o + 2, true), p = new Float32Array(n * 3);
    o += 4;
    for (let k = 0; k < n; k++, o += 6) { p[k * 3] = dv.getInt16(o, true) / 50; p[k * 3 + 1] = dv.getInt16(o + 2, true) / 50; p[k * 3 + 2] = dv.getInt16(o + 4, true) / 100; }
    lines.push({ kind, ends, n, p });
  }
  return { x0, z0, x, z, y, index, heads, order, lines };
}

// how much higher than the map's ground the paving goes on, at a point: the triangle as it is drawn less the ground there. (The file's own rise is
// right at a triangle's corners alone: between them the map's ground bends, metres where it falls into the sea, and the wheels met ridges of up
// to 0.7 m on a street's bridge beside a quay, the tram's stones drawn over them. Martin, 26 Dec 2026: "some bumps/jumps in helsinki")
let ground = null;
function riseAt(x, z) {
  const sx = Math.floor((x - G0) / S), sz = Math.floor((z - G0) / S), q = squares.get(sx * 1000 + sz);
  if (q === undefined) return 0;
  const px = x - q.x0, pz = z - q.z0, c = Math.floor(pz / C) * N + Math.floor(px / C), { index: I, x: X, z: Z, y } = q;
  for (let i = q.heads[c]; i < q.heads[c + 1]; i++) {
    const t = q.order[i] * 3, a = I[t], b = I[t + 1], d = I[t + 2], ux = X[b] - X[a], uz = Z[b] - Z[a], wx = X[d] - X[a], wz = Z[d] - Z[a], rx = px - X[a], rz = pz - Z[a], det = ux * wz - uz * wx;
    const f = (rx * wz - rz * wx) / det, g = (ux * rz - uz * rx) / det;
    if (f < -1e-3 || g < -1e-3 || f + g > 1.001) continue;
    return Math.max(0, y[a] + (y[b] - y[a]) * f + (y[d] - y[a]) * g - ground.rawAt(x, z));
  }
  return 0;
}
// (the squares a box touches that have quays)
const over = (x0, z0, size) => { const q = squares.get(Math.floor((x0 + size / 2 - G0) / S) * 1000 + Math.floor((z0 + size / 2 - G0) / S)); return q === undefined ? null : q; };
function cellsOf(q, x0, z0, size, f) {
  const a = Math.max(0, Math.floor((x0 - q.x0) / C)), b = Math.max(0, Math.floor((z0 - q.z0) / C)), c = Math.min(N, Math.ceil((x0 + size - q.x0) / C)), d = Math.min(N, Math.ceil((z0 + size - q.z0) / C));
  for (let j = b; j < d; j++) { const from = q.heads[j * N + a], to = q.heads[(j - 1) * N + N + c]; if (to > from) f(from, to); }
}
function top(x0, z0, size, out) {
  const q = over(x0, z0, size);
  if (q) cellsOf(q, x0, z0, size, (from, to) => { for (let i = from; i < to; i++) for (let k = 0; k < 3; k++) { const v = q.index[q.order[i] * 3 + k]; out.push(q.x0 + q.x[v], q.y[v], q.z0 + q.z[v]); } });
}
// (whether a box has none of it: the pavements over the rest are made of the map's ground alone, by the worker)
function clearOf(x0, z0, size) {
  const q = over(x0, z0, size);
  let n = 0;
  if (q) cellsOf(q, x0, z0, size, (from, to) => { n += to - from; });
  return n === 0;
}

let list = null;
const has = new Set();
async function ask(s) {
  const key = `${s.sx}_${s.sz}`;
  await list;
  if (!has.has(key)) return null;
  return fetch(`${DATA}${key}.bin`).then(async (r) => {
    if (!r.ok) throw new Error(r.status);
    squares.set(s.sx * 1000 + s.sz, read(await unpacked(await r.arrayBuffer()), G0 + s.sx * S, G0 + s.sz * S));
  }).catch((e) => console.warn(`quays ${key}: ${e.message}`));
}

export function quaysWorld(world) {
  if (!QUAYS) return;
  list = fetch(`${DATA}list.json`).then((r) => r.json()).then((l) => { for (const k of l) has.add(k); }).catch((e) => console.warn(`quays: ${e.message}`));
  ground = world;
  world.onSectorAsk(ask);
  world.onSectorUnload((s) => { squares.delete(s.sx * 1000 + s.sz); });
  world.addBump({ x0: -1e6, z0: -1e6, x1: 1e6, z1: 1e6, noKerb: true, at: riseAt, top, clearOf });
}

// ------------------------------------------------------------------ what is seen of the wall
class Soup {
  constructor() { this.pos = []; this.nor = []; this.col = []; this.uv = []; this.index = []; }
  // four corners [x, y, z] in order round the face, seen from the side its normal points to; k: a figure for each corner's shade
  quad(a, b, c, d, nx, ny, nz, col, k0, k1, u0, u1, v0, v1) {
    const n = this.pos.length / 3;
    this.pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], d[0], d[1], d[2]);
    for (let i = 0; i < 4; i++) { const k = i === 0 || i === 1 ? k0 : k1; this.nor.push(nx, ny, nz); this.col.push(col[0] * k, col[1] * k, col[2] * k); }
    this.uv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    // (whichever way round the corners came, the face looks along its normal)
    const ex = b[0] - a[0], ey = b[1] - a[1], ez = b[2] - a[2], fx = d[0] - a[0], fy = d[1] - a[1], fz = d[2] - a[2];
    if ((ey * fz - ez * fy) * nx + (ez * fx - ex * fz) * ny + (ex * fy - ey * fx) * nz > 0) this.index.push(n, n + 1, n + 2, n, n + 2, n + 3); else this.index.push(n, n + 2, n + 1, n, n + 3, n + 2);
  }
  // a box along (dx, dz) from (x, z), l long, reaching from s0 to s1 out to the side (its left is the land)
  box(x, z, dx, dz, l, s0, s1, y0, y1, col, m, u = 0) {
    const ox = -dz, oz = dx, P = (a, s, y) => [x + dx * a + ox * s, y, z + dz * a + oz * s], h = (y1 - y0) / m, w = (s1 - s0) / m, q = l / m;
    this.quad(P(0, s1, y0), P(l, s1, y0), P(l, s1, y1), P(0, s1, y1), ox, 0, oz, col, 0.7, 1, u, u + q, 0, h);
    this.quad(P(0, s0, y1), P(l, s0, y1), P(l, s1, y1), P(0, s1, y1), 0, 1, 0, col, 1, 1, u, u + q, 0, w);
    this.quad(P(0, s0, y0), P(0, s1, y0), P(0, s1, y1), P(0, s0, y1), -dx, 0, -dz, col, 0.7, 1, u, u + w, 0, h);
    this.quad(P(l, s0, y0), P(l, s1, y0), P(l, s1, y1), P(l, s0, y1), dx, 0, dz, col, 0.7, 1, u, u + w, 0, h);
  }
  // an upright post of n sides
  post(x, z, r, y0, y1, col, n = 8, cap = true) {
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, b = ((i + 1) / n) * Math.PI * 2, m = (a + b) / 2, p = [x + Math.cos(a) * r, z + Math.sin(a) * r], q = [x + Math.cos(b) * r, z + Math.sin(b) * r];
      this.quad([p[0], y0, p[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [p[0], y1, p[1]], Math.cos(m), 0, Math.sin(m), col, 0.7, 1, i / n, (i + 1) / n, 0, (y1 - y0) / 2);
      if (cap && i < n / 2) { const c = ((i + 0.5) / n) * Math.PI * 2, t = (e) => [x + Math.cos(c + e) * r, y1, z + Math.sin(c + e) * r], w = Math.PI / n; this.quad(t(-w), t(w), t(Math.PI - w), t(Math.PI + w), 0, 1, 0, col, 1, 1, 0, 0.1, 0, 0.1); }
    }
  }
  // a tyre hung on the wall: a ring of n pieces standing in the wall's plane
  tyre(x, y, z, dx, dz, r, t, col, n = 10) {
    const ox = -dz, oz = dx;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, b = ((i + 1) / n) * Math.PI * 2, P = (w, q, s) => [x + dx * Math.cos(w) * q + ox * s, y + Math.sin(w) * q, z + dz * Math.cos(w) * q + oz * s], m = (a + b) / 2;
      this.quad(P(a, r - 0.17, t), P(b, r - 0.17, t), P(b, r, t * 0.75), P(a, r, t * 0.75), ox, 0, oz, col, 0.9, 1, 0, 0.2, 0, 0.1);
      this.quad(P(a, r, 0), P(b, r, 0), P(b, r, t * 0.75), P(a, r, t * 0.75), dx * Math.cos(m), Math.sin(m), dz * Math.cos(m), col, 0.8, 1, 0, 0.2, 0, 0.1);
      this.quad(P(a, r - 0.17, 0), P(b, r - 0.17, 0), P(b, r - 0.17, t), P(a, r - 0.17, t), -dx * Math.cos(m), -Math.sin(m), -dz * Math.cos(m), col, 0.5, 0.8, 0, 0.2, 0, 0.1);
    }
  }
  mesh(mat) {
    const g = new THREE.BufferGeometry(), n = this.pos.length / 3, N8 = new Int8Array(n * 4), C8 = new Uint8Array(n * 4);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { N8[i * 4 + k] = Math.round(this.nor[i * 3 + k] * 127); C8[i * 4 + k] = Math.min(255, Math.round(this.col[i * 3 + k] * 255)); }
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.pos), 3));
    g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(N8, 4), 3, 0, true));
    g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(C8, 4), 3, 0, true));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.uv), 2));
    g.setIndex(n > 65535 ? this.index : new THREE.BufferAttribute(new Uint16Array(this.index), 1));
    g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
    const m = new THREE.Mesh(cardOnly(g), mat);
    m.receiveShadow = true;
    return m;
  }
}
const rgb = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
const hash = (x, z) => { const s = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return s - Math.floor(s); };
const WALL = [rgb(0x9c8f88), rgb(0xa5a39e)], COPE = [rgb(0xb7aba3), rgb(0xb2b0ab)], WOOD = rgb(0x6d6156), RUBBER = rgb(0x26262a), IRON = rgb(0x3b3f44), SIGNAL = rgb(0xc9a13a), STONE = rgb(0xa8a19a);

// Riga's city canal: the low edging of stones along its grass banks (tools/riga/quays.py), its outer side in the water
function edging(p, n, cope) {
  const mk = TILES.kerb.m;
  let u = 0;
  for (let i = 0; i + 1 < n; i++) {
    const x0 = p[i * 3], z0 = p[i * 3 + 1], x1 = p[i * 3 + 3], z1 = p[i * 3 + 4], l = Math.hypot(x1 - x0, z1 - z0);
    if (l < 0.05) continue;
    const dx = (x1 - x0) / l, dz = (z1 - z0) / l, P = (e, s, y) => (e ? [x1 - dz * s, y, z1 + dx * s] : [x0 - dz * s, y, z0 + dx * s]), t = p[i * 3 + 2], e = p[i * 3 + 5], u0 = u / mk, u1 = (u += l) / mk, c = STONE;
    // (the land is to the left of the way, its side minus here as the coping's)
    cope.quad(P(0, 0.12, -0.5), P(1, 0.12, -0.5), P(1, 0.12, e), P(0, 0.12, t), -dz, 0, dx, c, 0.4, 0.86, u0, u1, 0.1, 0.35);
    cope.quad(P(0, 0.12, t), P(1, 0.12, e), P(1, -0.3, e), P(0, -0.3, t), 0, 1, 0, c, 1, 0.98, u0, u1, 0.35, 0.5);
    cope.quad(P(0, -0.3, t), P(1, -0.3, e), P(1, -0.3, e - 0.35), P(0, -0.3, t - 0.35), dz, 0, -dx, c, 0.8, 0.6, u0, u1, 0.5, 0.62);
  }
}

// a square's lines as two soups: the wall with its coping, and what hangs on it
function* walls(q, wall, cope, hang) {
  for (const L of q.lines) {
    const { p, n, kind } = L, len = new Float32Array(n), out = [];
    if (kind === 3) { edging(p, n, cope); if (jobs.late()) yield; continue; }
    for (let i = 1; i < n; i++) len[i] = len[i - 1] + Math.hypot(p[i * 3] - p[i * 3 - 3], p[i * 3 + 1] - p[i * 3 - 2]);
    const way = (i) => { const l = len[i + 1] - len[i] || 1; return [(p[i * 3 + 3] - p[i * 3]) / l, (p[i * 3 + 4] - p[i * 3 + 1]) / l]; };
    for (let i = 0; i < n; i++) {                                              // (out over the water, the corners mitred)
      const a = way(Math.max(0, i - 1)), b = way(Math.min(n - 2, i)), sx = -a[1] - b[1], sz = a[0] + b[0], l = Math.hypot(sx, sz) || 1, k = Math.max(0.45, (sx * -a[1] + sz * a[0]) / l);
      out.push([sx / l / k, sz / l / k]);
    }
    const P = (i, d, y) => [p[i * 3] + out[i][0] * d, y, p[i * 3 + 1] + out[i][1] * d], tile = TILES[kind ? 'slabs' : 'ashlar'].m, mk = TILES.kerb.m, wc = WALL[kind], cc = COPE[kind];
    for (let i = 0; i + 1 < n; i++) {
      const [dx, dz] = way(i), l = len[i + 1] - len[i], j = i + 1, a = p[i * 3 + 2], b = p[j * 3 + 2], u0 = len[i] / tile, u1 = len[j] / tile, tone = 0.93 + 0.12 * hash(q.x0 + p[i * 3], p[i * 3 + 1]), c = wc.map((v) => v * tone);
      if (l < 0.05) continue;
      // the wall: green and dark at the water, paler over it
      const Y = [FOOT, SEA + 0.12, SEA + 0.55], K = [0.3, 0.36, 0.72], G = [c[0] * 0.92, c[1], c[2] * 0.84];
      for (let r = 0; r < 3; r++) {
        const y0a = Math.min(Y[r], a - 0.3), y0b = Math.min(Y[r], b - 0.3), y1a = r === 2 ? a - 0.28 : Math.min(Y[r + 1], a - 0.28), y1b = r === 2 ? b - 0.28 : Math.min(Y[r + 1], b - 0.28);
        if (y1a > y0a) wall.quad(P(i, 0, y0a), P(j, 0, y0b), P(j, 0, y1b), P(i, 0, y1a), -dz, 0, dx, r < 2 ? G : c, K[r], r === 2 ? 1 : K[r + 1], u0, u1, y0a / tile, y1a / tile);
      }
      // the coping: a course of blocks a hand over the wall, half a metre deep
      const v = 0.125 + 0.25 * (Math.floor(len[i] / 8) % 4), w0 = len[i] / mk, w1 = len[j] / mk;
      cope.quad(P(i, 0.07, a - 0.3), P(j, 0.07, b - 0.3), P(j, 0.07, b - 0.01), P(i, 0.07, a - 0.01), -dz, 0, dx, cc, 0.72, 0.95, w0, w1, v - 0.1, v);
      cope.quad(P(i, 0.07, a - 0.01), P(j, 0.07, b - 0.01), P(j, 0.045, b + 0.02), P(i, 0.045, a + 0.02), -dz * 0.7, 0.7, dx * 0.7, cc, 1.05, 1.1, w0, w1, v, v + 0.01);
      cope.quad(P(i, 0.045, a + 0.02), P(j, 0.045, b + 0.02), P(j, -0.55, b + 0.02), P(i, -0.55, a + 0.02), 0, 1, 0, cc, tone, tone * 0.96, w0, w1, v, v + 0.1);
      cope.quad(P(i, -0.55, a + 0.02), P(j, -0.55, b + 0.02), P(j, -0.55, b - 0.1), P(i, -0.55, a - 0.1), dz, 0, -dx, cc, 0.8, 0.8, w0, w1, v, v + 0.02);
    }
    if (jobs.late()) yield;
    // what hangs on it: timber on the old ones where boats lie (half of them), rubber on the new, a ladder now and then
    const seed = hash(q.x0 + p[0], q.z0 + p[1]), timber = kind === 0 && seed < 0.55 && !RIGA;     // (Riga's granite embankment is bare)
    for (let i = 0; i + 1 < n; i++) {
      const [dx, dz] = way(i), l = len[i + 1] - len[i], t = Math.min(p[i * 3 + 2], p[i * 3 + 5]);
      if (l < 3.5 || t < 1.15) continue;
      const x = p[i * 3], z = p[i * 3 + 1], near = hang(x, z), lad = Math.floor(len[i] / 48) !== Math.floor(len[i + 1] / 48);
      if (timber) {
        for (const y of [t - 0.38, t - 0.95]) near.box(x + dx * 0.2, z + dz * 0.2, dx, dz, l - 0.4, 0.07, 0.3, y - 0.13, y + 0.13, WOOD, 2.24, seed * 3);
        const k = Math.max(1, Math.round(l / 2.8));
        for (let a = 0; a < k; a++) {
          const s = (l * (a + 0.5)) / k, big = (a + i) % 3 === 0;
          near.box(x + dx * (s - 0.14), z + dz * (s - 0.14), dx, dz, 0.28, 0.3, 0.56, FOOT, t + (big ? 0.12 : -0.1), WOOD.map((c) => c * (big ? 0.8 : 1)), 2.24, a * 0.3);
          if (big && !lad) near.tyre(x + dx * (s + 0.95) - dz * 0.31, t - 0.62, z + dz * (s + 0.95) + dx * 0.31, dx, dz, 0.4, 0.2, RUBBER);
        }
      } else if (kind === 1) {
        const k = Math.floor(l / 7) + (l > 5 ? 1 : 0);
        for (let a = 0; a < k; a++) { const s = (l * (a + 0.5)) / k; near.box(x + dx * (s - 0.22), z + dz * (s - 0.22), dx, dz, 0.44, 0.05, 0.42, 0.35, Math.max(1, t - 0.45), RUBBER, 2.24); }
      }
      if (lad) {
        const s = l * 0.5, X = x + dx * s, Z = z + dz * s, o = timber ? 0.6 : 0.16;
        for (const e of [-0.24, 0.2]) near.box(X + dx * e, Z + dz * e, dx, dz, 0.05, o, o + 0.06, -0.5, t + 0.02, SIGNAL, 2.24);
        for (let y = 0; y < t - 0.1; y += 0.3) near.box(X - dx * 0.2, Z - dz * 0.2, dx, dz, 0.4, o + 0.01, o + 0.045, y, y + 0.035, SIGNAL, 2.24);
      }
      // the iron the ropes go round
      const m = Math.floor(l / 15);
      for (let a = 0; a < m; a++) { const s = (l * (a + 0.5)) / m, bx = x + dx * s + dz * 0.3, bz = z + dz * s - dx * 0.3; near.post(bx, bz, 0.11, t, t + 0.3, IRON); near.post(bx, bz, 0.16, t + 0.3, t + 0.4, IRON); }
    }
    if (jobs.late()) yield;
  }
}

export function createQuays(scene, world, { phone = false } = {}) {
  if (!QUAYS) return null;
  const group = still(new THREE.Group()), live = new Map(), mats = new Map();
  group.name = 'quays';
  scene.add(group);
  askTiles(KINDS);
  const mat = (kind) => { let m = mats.get(kind); if (!m) { mats.set(kind, (m = wetPaving(tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), kind), true))); m.name = `quays ${kind}`; m.userData.shared = true; } return m; };
  const build = (key) => {
    const e = { meshes: [] };
    live.set(key, e);
    jobs.add(function* () {
      while (!tilesReady(KINDS)) yield 'wait';
      const q = squares.get(key);
      if (!q || live.get(key) !== e) return;
      const soups = [new Soup(), new Soup()], cells = new Map(), stone = q.lines.filter((l) => l.kind === 0).length * 2 >= q.lines.filter((l) => l.kind < 3).length;
      // (what hangs on it by squares of 160 m, each drawn from near alone)
      yield* walls(q, ...soups, (x, z) => { const k = Math.floor(x / HANG) * 8 + Math.floor(z / HANG); let c = cells.get(k); if (!c) { cells.set(k, (c = new Soup())); soups.push(c); } return c; });
      for (let i = 0; i < soups.length; i++) {
        if (!soups[i].index.length) continue;
        yield;
        const m = soups[i].mesh(mat(i === 0 ? (stone ? 'ashlar' : 'slabs') : i === 1 ? 'kerb' : 'boards'));
        if (live.get(key) !== e) { m.geometry.dispose(); return; }
        m.name = i === 0 ? 'quay walls' : i === 1 ? 'quay coping' : 'quay fenders'; m.position.set(q.x0, 0, q.z0); m.userData.ahead = true;
        if (i > 1) { m.userData.within = NEAR; haze.inAside(m, false); }
        group.add(m); e.meshes.push(m);
      }
    }, 'quays');
  };
  return {
    info: () => [...live].map(([k, e]) => [k, e.meshes.map((m) => m.geometry.index.count / 3)]),
    update() {
      for (const key of squares.keys()) if (!live.has(key)) build(key);
      for (const [key, e] of live) if (!squares.has(key)) { live.delete(key); for (const m of e.meshes) { group.remove(m); m.geometry.dispose(); } }
    },
  };
}
