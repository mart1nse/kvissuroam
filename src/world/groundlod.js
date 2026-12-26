// The sharp ground drawn in as few triangles as the eye can tell apart (Martin, 22 Dec 2026: "a thorough performance ...
// optimization in each city"). A tile of it was drawn whole, a triangle a metre and a half across, out to some 420 m
// from its middle: 51 thousand triangles a tile, 350 to 550 thousand of a frame's triangles in every city, most of
// them a flat street or a lawn far off. Now a tile is squares of 16 m, each in blocks of 1, 2, 4 or 8 cells: the
// largest whose surface stays within about a pixel of the picture from the full one, seen from where the camera is
// (each square's error at each block size is measured once, as the tile is built). Near the car all is as it was.
// What is changed is only a tile's list of triangles: the points stay on the card, and a block by a finer neighbour
// takes that one's points along their side (a fan round its middle), so no crack opens. A square is looked at again
// when the camera has gone some 45 m (further for the far ones), a tile or a few written a frame, the nearest first.
// What lies on the ground (painted lines, tyre marks) was made for the full surface: `pushBack` sets the ground's depth
// back by what a pixel's error can bring it forward. `?groundlod=0` the way of before, `?groundpx=` the picture's height
// to count its pixels by.
import * as THREE from 'three';

const Q = typeof location === 'undefined' ? '' : location.search;
export const GROUND_LOD = !/[?&]groundlod=(0|old)\b/.test(Q);
const PX = +(/[?&]groundpx=(\d+)/.exec(Q)?.[1] || 0);
const CELL = 16;                   // m, a square's side
// How far (m) the camera goes before a tile is looked at again: each square is as fine as from that much nearer, so its blocks are good all that way. It was
// 10 until 26 Dec 2026 (Martin, of driving round Helsinki: "perhaps a bit of stutteriness"): a tile's list goes to the card whole, a map square there is one
// tile of 640 m, and one frame in five of the Thunder lap wrote 0.6 to 2 MB of triangles again, 14 MB a second. 45 m is 2.5 MB a second, one frame
// in twelve, with a fourteenth more of the ground's triangles, near the car, where they are few.
const AHEAD = 45;
const A_FRAME = 3e5;               // bytes of lists: no other is written in a frame that has written that much
const SIZES = [1024, 2048, 4096, 8192, 16384, 28672, 51200, 102400, 204800, 212992];       // triangles a list has room for

// How far (m) a square's surface in blocks of 2, 4, ... C cells lies from the full one at most: q x q squares, L sizes each
function errorsOf(H, hn, scale, c0, r0, st, seg, C, L) {
  const q = seg / C, out = new Float32Array(q * q * L);
  for (let l = 0, B = 2; l < L; l++, B *= 2) {
    for (let j0 = 0; j0 < seg; j0 += B) {
      for (let i0 = 0; i0 < seg; i0 += B) {
        const p = (r0 + j0 * st) * hn + c0 + i0 * st, s = B * st;
        const a = H[p], b = H[p + s], c = H[p + s * hn], d = H[p + s * hn + s];
        let m = 0;
        for (let j = 0; j <= B; j++) {
          for (let i = 0; i <= B; i++) {
            const want = i + j <= B ? a + ((b - a) * i + (c - a) * j) / B : d + ((c - d) * (B - i) + (b - d) * (B - j)) / B;
            const e = want - H[p + j * st * hn + i * st];
            if (e > m) m = e; else if (-e > m) m = -e;
          }
        }
        const k = (((j0 / C) | 0) * q + ((i0 / C) | 0)) * L + l;
        if (m * scale > out[k]) out[k] = m * scale;
      }
    }
  }
  // (a larger block is never taken for truer than a smaller one)
  for (let k = 0; k < out.length; k += L) for (let l = 1; l < L; l++) if (out[k + l] < out[k + l - 1]) out[k + l] = out[k + l - 1];
  return out;
}

// One square's triangles into `out` from place n: blocks of B cells, its four sides met in steps of N, S, W, E cells
function writeSquare(out, n, nv, i0, j0, C, B, N, S, W, E) {
  const i1 = i0 + C, j1 = j0 + C;
  for (let j = j0; j < j1; j += B) {
    for (let i = i0; i < i1; i += B) {
      const p = j * nv + i, dn = B * nv;
      const top = j === j0 ? N : B, bot = j + B === j1 ? S : B, left = i === i0 ? W : B, right = i + B === i1 ? E : B;
      if (top === B && bot === B && left === B && right === B) {
        out[n++] = p; out[n++] = p + dn; out[n++] = p + B;
        out[n++] = p + B; out[n++] = p + dn; out[n++] = p + dn + B;
        continue;
      }
      // round the block: down its left side, along its foot, up its right side, back along its top
      const m = p + (B >> 1) * nv + (B >> 1);
      let was = p;
      for (let k = left; k <= B; k += left) { const v = p + k * nv; out[n++] = m; out[n++] = was; out[n++] = v; was = v; }
      for (let k = bot; k <= B; k += bot) { const v = p + dn + k; out[n++] = m; out[n++] = was; out[n++] = v; was = v; }
      for (let k = B - right; k >= 0; k -= right) { const v = p + k * nv + B; out[n++] = m; out[n++] = was; out[n++] = v; was = v; }
      for (let k = B - top; k >= 0; k -= top) { const v = p + k; out[n++] = m; out[n++] = was; out[n++] = v; was = v; }
    }
  }
  return n;
}

// res, hn, scale: the heights' grid (m between points, points a side of a map square, m a step); stride: every how many
// of its points the ground is drawn with; S: a map square's side; whole(seg): the list of a tile drawn whole
export function createGroundLod({ res, hn, scale, stride, S, grid0, whole }) {
  const C = CELL / (res * stride), L = Math.log2(C);
  const fits = GROUND_LOD && Number.isInteger(L) && L > 0 && S % CELL === 0;
  const tiles = new Set(), squares = new Map();                  // every tile; the map squares they are in, by place
  const key = (sx, sz) => (sx + 2048) * 4096 + sz + 2048;
  // lists of triangles, used again from tile to tile (three.js lets the card's copy of one go only with its model): one
  // let go rests a few frames before it is written again, so nothing is written the card may still read
  // (a tile of over 65 thousand points counts them in 32 bits: `wide`, lists of its own)
  const free = [SIZES.map(() => []), SIZES.map(() => [])];
  let scratch = null, tau = 0.0011, held = 0, atX = null, atZ = 0, tick = 0;
  function take(n, wide) {
    let c = 0; while (SIZES[c] * 3 < n) c++;
    const l = free[wide][c];
    if (l.length && tick - l[0].t > 5) return l.shift();
    const a = new THREE.BufferAttribute(new (wide ? Uint32Array : Uint16Array)(SIZES[c] * 3), 1);
    a.setUsage(THREE.DynamicDrawUsage);
    held += a.array.byteLength;
    return { a, c, wide, t: 0 };
  }
  function letGo(list) { if (list) { list.t = tick; free[list.wide][list.c].push(list); } }

  // a tile just built (its place in its map square's list of tiles taken already); c0, r0: its corner in the heights
  // (cut: squares with triangles of their own, by number: a tunnel's mouth, groundcut.js. They are always drawn by those, their neighbours meet them cell by cell)
  function add(ch, H, c0, r0, cut = null) {
    const seg = ch.seg, q = seg / C, s = ch.sector;
    if (!fits || !Number.isInteger(q)) return;
    ch.lod = {
      ch, q, seg, x0: ch.cx - S / s.div / 2, z0: ch.cz - S / s.div / 2, size: S / s.div,
      err: errorsOf(H, hn, scale, c0, r0, stride, seg, C, L), lv: new Uint8Array(q * q), rx: 1e9, rz: 1e9, slack: 0, d: 0,
      dirty: true, list: null, n: 0, plain: false, own: cut && cut.squares, pts: cut ? cut.pos.length / 3 : (seg + 1) * (seg + 1),
    };
    if (cut) for (const k of cut.squares.keys()) ch.lod.err.fill(Infinity, k * L, k * L + L);
    tiles.add(ch.lod);
    squares.set(key(s.sx, s.sz), s);
    if (atX !== null) look(ch.lod, atX, atZ);
    if (atX !== null || cut) write(ch.lod);
    round(ch.lod, 15);
  }
  function remove(ch) {
    const t = ch.lod;
    if (!t) return;
    tiles.delete(t); letGo(t.list);
    if (squares.get(key(ch.sector.sx, ch.sector.sz)) === ch.sector) squares.delete(key(ch.sector.sx, ch.sector.sz));
    ch.lod = null;
  }
  // the size step (0: a cell) of the square at a place, -1 where no tile stands
  function stepAt(x, z) {
    const sx = Math.floor((x - grid0) / S), sz = Math.floor((z - grid0) / S), s = squares.get(key(sx, sz));
    if (!s || !s.chunks) return -1;
    const side = S / s.div, tx = Math.floor((x - s.x0) / side), tz = Math.floor((z - s.z0) / side), t = s.chunks[tz * s.div + tx]?.lod;
    if (!t) return -1;
    if (t.plain) return 0;
    return t.lv[Math.min(t.q - 1, Math.floor((z - t.z0) / CELL)) * t.q + Math.min(t.q - 1, Math.floor((x - t.x0) / CELL))];
  }
  // the tiles beside one are written again: its squares along their side changed (sides: 1 north, 2 south, 4 west, 8 east)
  function round(t, sides) {
    const x1 = t.x0 + t.size, z1 = t.z0 + t.size;
    for (const o of tiles) {
      if (o === t || o.dirty) continue;
      const ox = o.x0 < x1 && o.x0 + o.size > t.x0, oz = o.z0 < z1 && o.z0 + o.size > t.z0;
      if ((ox && ((sides & 1 && o.z0 + o.size === t.z0) || (sides & 2 && o.z0 === z1))) || (oz && ((sides & 4 && o.x0 + o.size === t.x0) || (sides & 8 && o.x0 === x1)))) o.dirty = true;
    }
  }
  const reach = (t, x, z) => { const dx = Math.max(t.x0 - x, x - t.x0 - t.size, 0), dz = Math.max(t.z0 - z, z - t.z0 - t.size, 0); return Math.sqrt(dx * dx + dz * dz); };
  // each square's block size as seen from x, z. Until the camera has gone `slack` from there it is good
  function look(t, x, z) {
    const { q, err, lv } = t;
    t.rx = x; t.rz = z; t.slack = Math.max(AHEAD, reach(t, x, z) * 0.06);
    let changed = false, sides = 0;
    for (let j = 0; j < q; j++) {
      const z0 = t.z0 + j * CELL, dz = Math.max(z0 - z, z - z0 - CELL, 0);
      for (let i = 0; i < q; i++) {
        const x0 = t.x0 + i * CELL, dx = Math.max(x0 - x, x - x0 - CELL, 0);
        const lim = tau * Math.max(0, Math.sqrt(dx * dx + dz * dz) - t.slack), k = j * q + i, was = lv[k];
        let n = 0;
        // (coarser only with room to spare, so a square at the limit does not go to and fro)
        while (n < L && err[k * L + n] <= (n < was ? lim : lim * 0.85)) n++;
        if (n === was) continue;
        lv[k] = n; changed = true;
        sides |= (j === 0 ? 1 : 0) | (j === q - 1 ? 2 : 0) | (i === 0 ? 4 : 0) | (i === q - 1 ? 8 : 0);
      }
    }
    if (changed) t.dirty = true;
    if (sides) round(t, sides);
  }
  function write(t) {
    const { q, lv, seg, ch } = t, nv = seg + 1;
    t.dirty = false;
    const need = seg * seg * 6, was = t.list;
    let room = need;
    if (t.own) for (const l of t.own.values()) room += l.length;
    if (!scratch || scratch.length < room) scratch = new Uint32Array(room);
    let n = 0;
    for (let j = 0; j < q; j++) {
      for (let i = 0; i < q; i++) {
        const l = lv[j * q + i], B = 1 << l, own = t.own ? t.own.get(j * q + i) : undefined;
        if (own !== undefined) { scratch.set(own, n); n += own.length; continue; }
        let N = B, So = B, W = B, E = B;
        if (l) {
          const x = t.x0 + (i + 0.5) * CELL, z = t.z0 + (j + 0.5) * CELL;
          const a = j ? lv[(j - 1) * q + i] : stepAt(x, z - CELL), b = j < q - 1 ? lv[(j + 1) * q + i] : stepAt(x, z + CELL);
          const c = i ? lv[j * q + i - 1] : stepAt(x - CELL, z), d = i < q - 1 ? lv[j * q + i + 1] : stepAt(x + CELL, z);
          if (a >= 0 && a < l) N = 1 << a;
          if (b >= 0 && b < l) So = 1 << b;
          if (c >= 0 && c < l) W = 1 << c;
          if (d >= 0 && d < l) E = 1 << d;
        }
        n = writeSquare(scratch, n, nv, i * C, j * C, C, B, N, So, W, E);
      }
    }
    const g = ch.mesh.geometry;
    if (n === need && !t.own) { g.setIndex(whole(seg)); g.setDrawRange(0, Infinity); t.list = null; letGo(was); return; }
    const list = take(n, t.pts > 65535 ? 1 : 0);
    list.a.array.set(scratch.subarray(0, n));
    list.a.clearUpdateRanges(); list.a.addUpdateRange(0, n); list.a.needsUpdate = true;
    g.setIndex(list.a); g.setDrawRange(0, n);
    t.list = list; t.n = n;
    letGo(was);
  }
  // each frame: the squares looked at again where the camera has gone far enough, and the tiles that changed written, the
  // nearest first, for some 0.8 ms or A_FRAME (one at least)
  function update(x, z, height) {
    atX = x; atZ = z; tick++;
    if (!tiles.size) return;
    // a pixel of the picture as the angle it takes, at a view of some 62 degrees up and down
    tau = Math.min(0.0024, Math.max(0.0008, 1.15 / (PX || height || 1080)));
    for (const t of tiles) {
      if (t.plain) continue;
      const dx = x - t.rx, dz = z - t.rz;
      if (dx * dx + dz * dz > t.slack * t.slack) look(t, x, z);
      if (t.dirty) t.d = reach(t, x, z);
    }
    const t0 = performance.now();
    let sent = 0;
    do {
      let best = null;
      for (const t of tiles) if (t.dirty && !t.plain && (!best || t.d < best.d)) best = t;
      if (!best) return;
      write(best);
      if (best.list) sent += best.n * best.list.a.array.BYTES_PER_ELEMENT;
    } while (sent < A_FRAME && performance.now() - t0 < 0.8);
  }
  // a tile another place cuts holes in (the velodrome's tunnel ramps) is drawn whole again, its list left to that place
  function plain(ch) { const t = ch.lod; if (!t || t.plain) return; t.plain = true; letGo(t.list); t.list = null; ch.mesh.geometry.setDrawRange(0, Infinity); round(t, 15); }
  return {
    on: fits,
    // the cells to a side of a tile's squares (the whole tile where it is drawn as one)
    cells: (seg) => (fits && seg % C === 0 ? C : seg),
    add, remove, update, plain,
    info: () => ({ tiles: tiles.size, triangles: [...tiles].reduce((a, t) => a + (t.list ? t.n / 3 : t.seg * t.seg * 2), 0), dirty: [...tiles].filter((t) => t.dirty).length, listsMB: +(held / 1048576).toFixed(2), tau }),
  };
}

// The ground a little back in depth, by the slope of a pixel and a half: what lies on it stays on it where a coarser
// block stands up to a pixel over the full surface. (State of the card's, no program of its own.)
export function pushBack(material) {
  if (GROUND_LOD) { material.polygonOffset = true; material.polygonOffsetFactor = 1.5; material.polygonOffsetUnits = 1; }
  return material;
}
