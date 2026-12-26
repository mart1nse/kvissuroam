// The shapes of a street's wear, worked out from a map square's file (tools/bake/roadwear.py writes it, its head says what is in it) for one tile of 160 m:
// a ribbon along each lane for its two wheel tracks, strips where a pipe was laid, ribbons for sealed cracks and for edges without a kerb, what the
// wheels feel of it, and where broken pieces lie. No three.js in here: the shape worker makes them (src/world/shapes.worker.js), or the page itself.
export const S = 640, G0 = -800, TILE = 160, CELL = 2, G = 80;
// how a lane is worn: its two tracks HALF m to each side of its middle; every length below a share of 720 m, where the way along starts anew
export const HALF = 0.76, ROUND = 720, WAVE = [7.2, 5.625, 11.25], RIPPLE = 0.75;
// how deep, m: the tracks, the ripples before a light, a pipe's strip
const RUT = 0.012, BUMP = 0.0045, SUNK = 0.007;
// the picture of cracks and edges: rows along it, 4 m long each (tools/bake/blender/roadwear.py): [first, last] of its 1024 lines, m wide
export const LONG = 4;
export const ROWS = { edgeA: [0, 307, 1.2], edgeB: [307, 614, 1.2], seal: [614, 742, 0.5], seam: [742, 870, 0.5], fine: [870, 972, 0.4], joint: [972, 1024, 0.2] };
const INSIDE = 0.62;                                                       // (how much of an edge's 1.2 m lies on the road)

/** The tiles in a square's file. */
export function tilesOf(buf) {
  const v = new DataView(buf), n = v.getUint16(0, true), out = [];
  let o = 2;
  for (let i = 0; i < n; i++) { const at = o; o += 16 + v.getUint32(at + 12, true); out.push({ tx: v.getUint8(at), tz: v.getUint8(at + 1), at, end: o }); }
  return out;
}
/** A tile's lists, in metres from its own corner. */
export function readTile(buf, at = 0) {
  const v = new DataView(buf), u = (o) => v.getUint16(o, true), b = (o) => v.getUint8(o), xz = (o) => v.getInt16(o, true) / 100;
  let o = at + 16;
  const many = (k, f) => { const out = []; for (let n = u(at + 2 + k * 2); n > 0; n--) out.push(f()); return out; };
  const line = (n) => { const p = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++, o += 2) p[i] = xz(o); return p; };
  const lanes = many(0, () => {
    const n = u(o), along = (u(o + 2) * 2) % ROUND, p = new Float32Array(n * 2), w = new Uint8Array(n * 3);
    o += 4;
    for (let i = 0; i < n; i++, o += 7) { p[i * 2] = xz(o); p[i * 2 + 1] = xz(o + 2); w[i * 3] = b(o + 4); w[i * 3 + 1] = b(o + 5); w[i * 3 + 2] = b(o + 6); }
    o += n & 1;
    return { along, p, w };
  });
  const cracks = many(1, () => { const n = u(o), kind = b(o + 2), seed = b(o + 3); o += 4; return { kind, seed, p: line(n) }; });
  const across = many(2, () => { const q = { x: xz(o), z: xz(o + 2), way: b(o + 4) / 256 * Math.PI, half: b(o + 5) / 20, seed: b(o + 6), kind: b(o + 7) }; o += 8; return q; });
  const strips = many(3, () => { const half = b(o) / 100, tone = b(o + 1), n = u(o + 2); o += 4; return { half, tone, p: line(n) }; });
  // (the file has the road on the line's right hand, walked over the map; turned about here, so everything across it runs from the road out)
  const about = (p) => { const n = p.length, r = new Float32Array(n); for (let i = 0; i < n; i += 2) { r[i] = p[n - 2 - i]; r[i + 1] = p[n - 1 - i]; } return r; };
  const edges = many(4, () => { const n = u(o), much = b(o + 2) / 255, seed = b(o + 3); o += 4; return { much, seed, p: about(line(n)) }; });
  return { lanes, cracks, across, strips, edges };
}

// lists that grow
class Rows {
  constructor(n) { this.n = 0; this.pos = new Float32Array(n * 3); this.uv = new Float32Array(n * 2); this.w = new Uint8Array(n * 4); this.d = new Int8Array(n * 4); this.ni = 0; this.idx = new Uint32Array(n * 6); }
  room(k, i) {
    const more = (a, need) => { if (need <= a.length) return a; const b = new a.constructor(Math.max(need, a.length * 2)); b.set(a); return b; };
    const n = this.n + k;
    this.pos = more(this.pos, n * 3); this.uv = more(this.uv, n * 2); this.w = more(this.w, n * 4); this.d = more(this.d, n * 4); this.idx = more(this.idx, this.ni + i);
  }
  put(x, y, z, u, v, w0, w1, w2, w3, d0, d1, d2, d3) {
    const n = this.n++, a = n * 3, b = n * 2, c = n * 4;
    this.pos[a] = x; this.pos[a + 1] = y; this.pos[a + 2] = z; this.uv[b] = u; this.uv[b + 1] = v;
    this.w[c] = w0; this.w[c + 1] = w1; this.w[c + 2] = w2; this.w[c + 3] = w3; this.d[c] = d0; this.d[c + 1] = d1; this.d[c + 2] = d2; this.d[c + 3] = d3;
  }
  // (two rows of m corners, the last ones, sewn together; seen from above)
  sew(m) {
    const b = this.n - m, a = b - m;
    for (let k = 0; k < m - 1; k++) { const i = this.ni, I = this.idx; I[i] = a + k; I[i + 1] = a + k + 1; I[i + 2] = b + k; I[i + 3] = b + k; I[i + 4] = a + k + 1; I[i + 5] = b + k + 1; this.ni += 6; }
  }
  done() {
    if (!this.ni) return null;
    const P = this.pos, box = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    for (let i = 0; i < this.n * 3; i++) { const k = i % 3; if (P[i] < box[k]) box[k] = P[i]; if (P[i] > box[k + 3]) box[k + 3] = P[i]; }
    return { pos: P.slice(0, this.n * 3), uv: this.uv.slice(0, this.n * 2), w: this.w.slice(0, this.n * 4), d: this.d.slice(0, this.n * 4), idx: this.n < 65536 ? Uint16Array.from(this.idx.subarray(0, this.ni)) : this.idx.slice(0, this.ni), box };
  }
}
// (even chances for a piece of road, the same each time)
export function chance(a, b, c) {
  let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1103515245); h = Math.imul(h ^ (h >>> 16), 2246822519);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}
const soft = (t) => t * t * (3 - 2 * t);
const noise = (s, m, seed) => { const x = s / m, i = Math.floor(x), f = soft(x - i); return chance(i, seed, 7) * (1 - f) + chance(i + 1, seed, 7) * f; };

// a line walked in steps of `step` m at most: f(x, z, the way it goes, m along it, the segment, the share of it)
function walk(p, step, f) {
  const n = p.length / 2;
  let along = 0;
  for (let i = 0; i < n - 1; i++) {
    const x0 = p[i * 2], z0 = p[i * 2 + 1], x1 = p[i * 2 + 2], z1 = p[i * 2 + 3], l = Math.sqrt((x1 - x0) * (x1 - x0) + (z1 - z0) * (z1 - z0));
    if (l < 1e-3) continue;
    const ux = (x1 - x0) / l, uz = (z1 - z0) / l;
    // (at a corner the way between both sides of it)
    let ax = ux, az = uz, bx = ux, bz = uz;
    if (i > 0) { const dx = x0 - p[i * 2 - 2], dz = z0 - p[i * 2 - 1], q = Math.sqrt(dx * dx + dz * dz) || 1; ax += dx / q; az += dz / q; }
    if (i < n - 2) { const dx = p[i * 2 + 4] - x1, dz = p[i * 2 + 5] - z1, q = Math.sqrt(dx * dx + dz * dz) || 1; bx += dx / q; bz += dz / q; }
    const la = Math.sqrt(ax * ax + az * az) || 1, lb = Math.sqrt(bx * bx + bz * bz) || 1, m = Math.max(1, Math.ceil(l / step - 0.05));
    for (let k = i === 0 ? 0 : 1; k <= m; k++) {
      const t = k / m, vx = ax / la * (1 - t) + bx / lb * t, vz = az / la * (1 - t) + bz / lb * t, q = Math.sqrt(vx * vx + vz * vz) || 1;
      f(x0 + ux * l * t, z0 + uz * l * t, vx / q, vz / q, along + l * t, i, t);
    }
    along += l;
  }
  return along;
}

const ACROSS = [-1.45, -0.72, 0, 0.72, 1.45];
/** q: { bytes: the tile's part of the file, H: its 81 x 81 heights, hs, hoff, ox, oz: its corner on the map, step: m between two rows, crumbs: whether pieces lie at its edges } */
export function wholeWear(q) {
  const { H, hs, hoff, ox, oz } = q, n = G + 1, T = readTile(q.bytes), step = q.step || 2.4;
  const high = (x, z) => {
    const fx = Math.min(TILE - 0.001, Math.max(0, x)) / CELL, fz = Math.min(TILE - 0.001, Math.max(0, z)) / CELL, c = Math.floor(fx), r = Math.floor(fz), a = fx - c, b = fz - r, i = r * n + c;
    return ((H[i] * (1 - a) + H[i + 1] * a) * (1 - b) + (H[i + n] * (1 - a) + H[i + n + 1] * a) * b) * hs + hoff;
  };
  // the lanes (d: the way, then 0) and the strips (d: the way, then 1)
  const road = new Rows(2048);
  for (const L of T.lanes) {
    const seed = Math.floor(chance(Math.round(ox + L.p[0]), Math.round(oz + L.p[1]), 1) * 255);
    let first = true;
    walk(L.p, step, (x, z, ux, uz, s, i, t) => {
      const w = (k) => L.w[i * 3 + k] + (L.w[i * 3 + 3 + k] - L.w[i * 3 + k]) * t, a = w(0), b = w(1), c = w(2);
      road.room(5, 24);
      for (let k = 0; k < 5; k++) { const e = ACROSS[k], X = x - uz * e, Z = z + ux * e; road.put(X, high(X, Z), Z, e, L.along + s, a, b, c, 0, ux * 127, uz * 127, 0, 0); }
      if (!first) road.sew(5);
      first = false;
    });
    L.seed = seed;
  }
  for (const L of T.strips) {
    const e0 = L.half + 0.06, long = walk(L.p, 1e9, () => {});
    let first = true;
    walk(L.p, step, (x, z, ux, uz, s) => {
      road.room(3, 12);
      for (let k = -1; k <= 1; k++) { const e = k * e0, X = x - uz * e, Z = z + ux * e; road.put(X, high(X, Z), Z, e, s, L.half * 100, L.tone, Math.min(255, Math.min(s, long - s) * 100), 0, ux * 127, uz * 127, 127, 0); }
      if (!first) road.sew(3);
      first = false;
    });
  }
  // cracks and edges, out of the picture (w: a tint, how much of it shows; d: which way the ground faces)
  const mark = new Rows(2048), bits = [];
  const facing = (x, z) => { const a = high(x - 1, z) - high(x + 1, z), b = high(x, z - 1) - high(x, z + 1), l = Math.sqrt(a * a + b * b + 4); return [a / l * 127, 2 / l * 127, b / l * 127]; };
  const band = (row, x, z, ux, uz, e0, e1, m, u, tint, much) => {
    const [r0, r1] = ROWS[row], [a, b, c] = facing(x, z);
    mark.room(m, (m - 1) * 6);
    for (let k = 0; k < m; k++) { const t = k / (m - 1), e = e0 + (e1 - e0) * t, X = x - uz * e, Z = z + ux * e; mark.put(X, high(X, Z), Z, u, (r0 + 2 + (r1 - r0 - 4) * t) / 1024, tint, tint, tint, much, a, b, c, 0); }
  };
  for (const L of T.cracks) {
    const row = L.kind === 1 ? 'joint' : L.seed % 3 === 0 ? 'fine' : L.seed % 2 ? 'seal' : 'seam', w = ROWS[row][2] / 2, off = L.seed / 255, long = walk(L.p, 1e9, () => {});
    let first = true;
    walk(L.p, step, (x, z, ux, uz, s) => {
      band(row, x, z, ux, uz, -w, w, 2, off + s / LONG, 215 + 40 * off, 255 * Math.min(1, 0.05 + Math.min(s, long - s) / 1.2));
      if (!first) mark.sew(2);
      first = false;
    });
  }
  for (const L of T.across) {
    const row = L.kind === 1 ? 'joint' : L.seed % 4 === 0 ? 'fine' : L.seed % 2 ? 'seal' : 'seam', w = ROWS[row][2] / 2, ux = Math.cos(L.way), uz = Math.sin(L.way), m = Math.max(1, Math.ceil(L.half * 2 / step)), off = L.seed / 255;
    for (let k = 0; k <= m; k++) {
      const s = (k / m * 2 - 1) * L.half;
      band(row, L.x + ux * s, L.z + uz * s, ux, uz, -w, w, 2, off + s / LONG, 215 + 40 * off, k === 0 || k === m ? 20 : 255);
      if (k) mark.sew(2);
    }
  }
  for (const L of T.edges) {
    const row = L.much > 0.5 || L.seed % 3 === 0 ? 'edgeB' : 'edgeA', off = L.seed / 255, w = ROWS[row][2], long = walk(L.p, 1e9, () => {});
    // (broken in stretches: a third to a half of the way, more where the road is bad)
    const strong = (s) => Math.min(1, Math.max(0, (noise(s, 6.5, L.seed) * 0.62 + noise(s, 2.3, L.seed + 300) * 0.38 - (0.62 - 0.34 * L.much)) / 0.24)) * Math.min(1, Math.min(s, long - s) / 1.5 + 0.02);
    let first = true;
    walk(L.p, 1.6, (x, z, ux, uz, s) => {
      // (the road on its left: across runs from out on the road to the ground beside it)
      band(row, x, z, ux, uz, -INSIDE, w - INSIDE, 3, off + s / LONG, 200 + 55 * chance(L.seed, Math.floor(s / 9), 3), 255 * strong(s));
      if (!first) mark.sew(3);
      first = false;
    });
    if (q.crumbs) for (let s = 0.4; s < long; s += 0.33) {
      const much = strong(s), c = chance(L.seed, Math.round(s * 100), 11);
      if (c < much * 0.5) bits.push(L, s, c / (much * 0.5));
    }
  }
  // the pieces that lie at the broken edges: x, y, z, a turn, a size, which kind
  const lie = new Float32Array(bits.length * 2);
  let nb = 0;
  for (let i = 0; i < bits.length; i += 3) {
    const L = bits[i], s = bits[i + 1], c = bits[i + 2], k = Math.round(s * 100);
    let x = 0, z = 0, ux = 1, uz = 0, a = 0;
    for (let j = 0; j + 3 < L.p.length; j += 2) {
      const dx = L.p[j + 2] - L.p[j], dz = L.p[j + 3] - L.p[j + 1], l = Math.sqrt(dx * dx + dz * dz);
      if (s <= a + l || j + 5 >= L.p.length) { const t = l > 0 ? Math.min(1, (s - a) / l) : 0; ux = dx / (l || 1); uz = dz / (l || 1); x = L.p[j] + dx * t; z = L.p[j + 1] + dz * t; break; }
      a += l;
    }
    // (most of them just past the edge, some dragged onto the road)
    const e = chance(L.seed, k, 12), out = e < 0.3 ? -0.5 * chance(L.seed, k, 13) : 0.02 + 0.5 * chance(L.seed, k, 13) * chance(L.seed, k, 14);
    const X = x - uz * out, Z = z + ux * out;
    if (X < 0 || Z < 0 || X >= TILE || Z >= TILE) continue;
    lie[nb++] = X + ox; lie[nb++] = high(X, Z); lie[nb++] = Z + oz; lie[nb++] = 6.2832 * chance(L.seed, k, 15); lie[nb++] = 0.6 + 0.8 * chance(L.seed, k, 16); lie[nb++] = c < 0.16 ? 0 : c < 0.55 ? 1 : 2;
  }
  return { road: road.done(), mark: mark.done(), feel: feelOf(T), bits: lie.slice(0, nb) };
}

// ------------------------------------------------------------------ what the wheels meet
const FC = 5, FN = TILE / FC, REACH = 1.15;                                 // (m a cell; how far from a lane's middle it is felt)
// a piece: x0, z0, the way (2), its length, how far along it begins; both ends' tracks and stopping zone, a phase | a strip: its half width, how much it is sunk
const ONE = 11;
function feelOf(T) {
  const seg = [];
  for (const L of T.lanes) {
    let along = L.along;
    for (let i = 0; i + 3 < L.p.length; i += 2) {
      const dx = L.p[i + 2] - L.p[i], dz = L.p[i + 3] - L.p[i + 1], l = Math.sqrt(dx * dx + dz * dz), k = i / 2 * 3;
      if (l > 1e-3) seg.push(L.p[i], L.p[i + 1], dx / l, dz / l, l, along, L.w[k] / 255, L.w[k + 3] / 255, L.w[k + 1] / 255, L.w[k + 4] / 255, 0);
      along += l;
    }
  }
  for (const L of T.strips) for (let i = 0; i + 3 < L.p.length; i += 2) {
    const dx = L.p[i + 2] - L.p[i], dz = L.p[i + 3] - L.p[i + 1], l = Math.sqrt(dx * dx + dz * dz);
    if (l > 1e-3) seg.push(L.p[i], L.p[i + 1], dx / l, dz / l, l, 0, 0, 0, 0, 0, L.tone % 3 === 0 ? -L.half : L.half);       // (one in three was filled a little too high)
  }
  const n = seg.length / ONE, heads = new Uint16Array(FN * FN + 1), at = [];
  const put = (f) => {
    for (let i = 0; i < n; i++) {
      const o = i * ONE, x0 = seg[o], z0 = seg[o + 1], x1 = x0 + seg[o + 2] * seg[o + 4], z1 = z0 + seg[o + 3] * seg[o + 4], r = seg[o + 10] ? Math.abs(seg[o + 10]) + 0.1 : REACH;
      const a = Math.max(0, Math.floor((Math.min(x0, x1) - r) / FC)), b = Math.min(FN - 1, Math.floor((Math.max(x0, x1) + r) / FC)), c = Math.max(0, Math.floor((Math.min(z0, z1) - r) / FC)), d = Math.min(FN - 1, Math.floor((Math.max(z0, z1) + r) / FC));
      for (let j = c; j <= d; j++) for (let k = a; k <= b; k++) {
        // (only the squares the piece comes near)
        const mx = (k + 0.5) * FC - x0, mz = (j + 0.5) * FC - z0, off = Math.abs(mx * seg[o + 3] - mz * seg[o + 2]);
        if (off < r + FC * 0.71) f(j * FN + k, i);
      }
    }
  };
  put((c) => { heads[c + 1]++; });
  for (let c = 0; c < FN * FN; c++) heads[c + 1] += heads[c];
  const item = new Uint16Array(heads[FN * FN]), fill = heads.slice();
  put((c, i) => { item[fill[c]++] = i; });
  return { heads, item, seg: Float32Array.from(seg), k: 0 };
}
const TURN = Math.PI * 2;
/** How much lower (under 0) the road is at a point of a tile, by what drives there: called for every wheel in every step of the physics. */
export function feelAt(F, x, z) {
  const c = Math.min(FN - 1, Math.floor(z / FC)) * FN + Math.min(FN - 1, Math.floor(x / FC)), A = F.seg;
  let low = 0, up = 0;
  for (let i = F.heads[c]; i < F.heads[c + 1]; i++) {
    const o = F.item[i] * ONE, px = x - A[o], pz = z - A[o + 1], s = px * A[o + 2] + pz * A[o + 3], l = A[o + 4];
    if (s < 0 || s > l) continue;
    const d = pz * A[o + 2] - px * A[o + 3], half = A[o + 10];
    if (half !== 0) {
      const e = (Math.abs(half) + 0.02 - Math.abs(d)) / 0.04;
      if (e <= 0) continue;
      const h = (e < 1 ? e : 1) * SUNK;
      if (half > 0) { if (-h < low) low = -h; } else if (h * 0.7 > up) up = h * 0.7;
      continue;
    }
    const e = ((d < 0 ? -d : d) - HALF) / 0.36;
    if (e > 1) continue;
    const t = s / l, tr = A[o + 6] + (A[o + 7] - A[o + 6]) * t, st = A[o + 8] + (A[o + 9] - A[o + 8]) * t, a = A[o + 5] + s;
    const p = e < -1 ? 0 : (1 - e * e) * (1 - e * e);
    let h = -RUT * tr * p * (1 + 0.42 * (0.6 * Math.sin(a * (TURN / WAVE[0])) + 0.4 * Math.sin(a * (TURN / WAVE[1]) + 1)));
    if (st > 0.02) h += BUMP * st * (e < -1 ? 0.6 : 0.6 + 0.4 * p) * (Math.sin(a * (TURN / RIPPLE)) - 1);
    if (h < low) low = h;
  }
  return low + up;
}
