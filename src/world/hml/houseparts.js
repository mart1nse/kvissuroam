// The parts Hämeenlinna's houses share, made once in Blender (tools/fin/blender/houseparts.py) and set on the houses near
// the car (22 Dec 2026, Martin: "go all in on the city aswell and start doing the whole city, use blender for immersion"):
// porches and canopies over the doors, a block's entrance and its balconies, the boards round a wooden house's windows,
// gutters and downpipes, the ladder up to the chimney, the chimney's cap, awnings over some of the centre's shops.
// Nothing is kept a house: where a door, a window or an eave is comes from the same square's file and the same rules the
// walls are drawn by (houses.js `columnsOf`, `cellOf`), worked out when the car comes near, and all parts of a kind are
// one piece of copies filled again every STEP metres driven, in the work queue. A part fades out by a screen pattern at
// its own reach, and the walls' painted balconies give way to the real ones over the same metres (PARTS in houses.js).
import { WALLS, wallsOf } from '../housewalls.js';
import { createPartCopies } from '../partkit.js';
import { NEAR_REACH } from '../nearreach.js';
import { GLOW, LAMP, ROOMS } from '../rooms.js';
import { hollowIn } from '../tartu/hollow.js';
import { HOUSE, EDGE, REC, PARTS, columnsOf, cellOf, footOf, storeysOf } from './houses.js';

export const HOUSEPARTS = !/[?&]houseparts=0/.test(typeof location === 'undefined' ? '' : location.search);
// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone (0: none there), whether it casts
const UNITS = [
  ['porch', 150, 70, 90, 24, true], ['canopy', 130, 90, 80, 30, true], ['stairdoor', 150, 60, 90, 20, true],
  ['balcSolid', 210, 420, 120, 150, true], ['balcRail', 170, 220, 100, 80, true], ['balcGlass', 210, 420, 120, 150, true],
  ['gutter', 90, 260, 0, 0, false], ['pipe', 90, 300, 0, 0, false], ['pipetop', 60, 200, 0, 0, false], ['pipeshoe', 45, 140, 0, 0, false],
  ['ladder', 110, 220, 0, 0, false], ['cap', 130, 160, 0, 0, false], ['casing', 60, 420, 0, 0, false], ['awning', 140, 60, 80, 24, true], ['boxes', 70, 16, 0, 0, true],
  ['step', 80, 220, 0, 0, false],
];
const U = Object.fromEntries(UNITS.map(([n], k) => [n, k]));

// ------------------------------------------------------------------ what one house has
// (hot over a street of houses, so plain lists filled again, nothing kept but the items)
const W = [], B = [];                            // walls and eaves' boards of the house at hand
const LEAF = [0xe4e1d8, 0x5b544c, 0x8d9195, 0xe4e1d8];
const AWN = [0xb06a72, 0x6c7fa0, 0x7f9a82, 0xb58b5a, 0x8a6f96];
const frac = (v) => v - Math.floor(v);
const hex = (r, g, b) => (Math.min(255, Math.round(r)) << 16) | (Math.min(255, Math.round(g)) << 8) | Math.min(255, Math.round(b));

function partsOf(world, s, hg, D, i0, i1, out) {
  const { pq, nq, cq, kq } = D, rec = kq[i0] >> 3, X = s.x0, Z = s.z0;
  if (rec === REC.shed || rec === REC.church) return;
  const hol = hollowIn(s), gone = (x, z) => hol !== null && hol(D.bq[i0], x, z);        // (none on a house that a place stands in for)
  const { y0, seed } = footOf(D, s, hg, i0, i1), sd = seed / 127, s7 = frac(sd * 7.31), s3 = frac(sd * 3.77);
  const block = rec >= REC.oldblock && rec <= REC.newblock, slim = rec >= REC.boardd && rec !== REC.rend, wood = rec === REC.villa || rec === REC.rinta || rec === REC.modern || rec === REC.board || rec === REC.batten;       // (wood: with casings)
  const small = wood || rec === REC.brick || rec === REC.mbrick || rec >= REC.board;
  W.length = 0; B.length = 0;
  let roofK = 0, ridge = -1e9, cap = null, base = 0xffffff;
  const add = (u, x, y, z, yaw, pitch, sx, sy, sz, col, solid = 0) => { if (!gone(x, z)) out.push(U[u], x, y, z, yaw, pitch, sx, sy, sz, col, solid); };
  for (let i = i0; i < i1;) {
    const part = kq[i] & 7, quad = part !== 1 && part !== 3 && part !== 4, a = i * 3;
    if (quad) {
      const ax = X + pq[a] * 0.05, az = Z + pq[a + 2] * 0.05, bx = X + pq[a + 3] * 0.05, bz = Z + pq[a + 5] * 0.05, L = Math.hypot(bx - ax, bz - az) || 1;
      const top = pq[a + 7] * 0.01 - y0, foot = pq[a + 1] * 0.01 - y0;
      if (part) base = hex(cq[a], cq[a + 1], cq[a + 2]);
      if (foot < 0.6) W.push({ part, ax, az, L, Lc: Math.min(32000, Math.round(L * 100)), ux: (bx - ax) / L, uz: (bz - az) / L, top, nf: storeysOf(rec, nq[a + 1], top), pipe: 0 });
      i += 6;
    } else if (part === 4) {
      // an attic's window in the gable, as the walls' program has it
      const ax = X + pq[a] * 0.05, az = Z + pq[a + 2] * 0.05, dx = (pq[a + 3] - pq[a]) * 0.05, dz = (pq[a + 5] - pq[a + 2]) * 0.05, L = Math.hypot(dx, dz) || 1, ux = dx / L, uz = dz / L;
      const top = pq[a + 1] * 0.01 - y0, rise = pq[a + 7] * 0.01 - y0 - top, ap = ((pq[a + 6] - pq[a]) * 0.05 * ux + (pq[a + 8] - pq[a + 2]) * 0.05 * uz) / L;
      if (wood && Math.abs(ap - 0.5) < 0.12 && rise > 1.9 && nq[a + 1] > 0) {
        const n = L > 9 && rise > 3 ? 2 : 1, hw = rec === REC.villa ? 0.42 : 0.55, yaw = Math.atan2(-uz, ux);
        for (let k = 0; k < n; k++) { const u = L * 0.5 + (n === 1 ? 0 : k ? 1.15 : -1.15); add('casing', ax + ux * u, y0 + top + 0.5, az + uz * u, yaw, 0, hw * 2, 1.1, 1, -1); }
      }
      i += 3;
    } else {
      if (part === 1) {
        const ny = nq[a + 1] / 127;
        if (ny < 0.985 && ny > 0.1) roofK = Math.max(roofK, Math.sqrt(1 - ny * ny) / ny);
        ridge = Math.max(ridge, pq[a + 1] * 0.01, pq[a + 4] * 0.01, pq[a + 7] * 0.01);
        i += 3;
        continue;
      }
      // an upright board is two triangles of one normal; a chimney four such, over 0.9 m high, and its head
      const up = Math.abs(nq[a + 1]) < 3 && i + 6 <= i1 && pq[a] === pq[a + 9] && pq[a + 2] === pq[a + 11] && Math.abs(pq[a + 1] - pq[a + 4]) < 3;
      if (!up) { i += 3; continue; }
      const ax = X + pq[a] * 0.05, az = Z + pq[a + 2] * 0.05, bx = X + pq[a + 3] * 0.05, bz = Z + pq[a + 5] * 0.05, L = Math.hypot(bx - ax, bz - az) || 1, h = (pq[a + 7] - pq[a + 1]) * 0.01;
      if (h > 0.9 && L < 1.9 && i + 24 <= i1) {
        const c = a + 18, o = a + 36, L2 = Math.hypot(pq[c + 3] - pq[c], pq[c + 5] - pq[c + 2]) * 0.05;       // (the next side, the one across)
        const x = (ax + bx) / 2 + (X + (pq[o] + pq[o + 3]) * 0.025 - (ax + bx) / 2) / 2, z = (az + bz) / 2 + (Z + (pq[o + 2] + pq[o + 5]) * 0.025 - (az + bz) / 2) / 2, y = pq[a + 7] * 0.01;
        if (rec !== REC.modern || s7 > 0.4) add('cap', x, y, z, Math.atan2(-(bz - az) / L, (bx - ax) / L), 0, L / 0.8, 1, L2 / 0.6, 0xffffff);
        cap ||= [x, z];
        i += 24;
        continue;
      }
      if (h < 0.7 && L > 1.5) B.push({ ax, az, L, ux: (bx - ax) / L, uz: (bz - az) / L, y: pq[a + 7] * 0.01 });
      i += 6;
    }
  }
  const trim = slim ? 0x4a4d52 : rec === REC.rend ? 0xeae8e2 : !wood ? base : rec === REC.rinta && s3 > 0.7 ? base : rec < REC.board && (base >> 8 & 255) > 208 && s7 >= 0.72 ? 0x948d87 : rec >= REC.board ? 0xeeede8 : 0xe3e0d8;
  const pipeCol = slim ? 0x4a4d52 : LEAF[seed & 3], awn = AWN[seed % AWN.length];

  // ---- doors, windows, balconies, awnings
  for (const w of W) {
    if (!w.part || w.top < 1.9) continue;
    const [n, every, off] = columnsOf(rec, w.part, w.Lc, seed);
    w.n = n; w.door = -1;
    if (!n) continue;
    const yaw = Math.atan2(-w.uz, w.ux), sh = w.top / w.nf, hy = Math.min(HOUSE.h[rec], sh - HOUSE.sill[rec] - 0.4);
    const at = (u, y, unit, sx, sy, sz, col, solid) => add(unit, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, 0, sx, sy, sz, col, solid);
    // (a light in this wall, for the pavement before it: src/world/alive.js)
    const lit = (u, y, win, wide, lamp) => { if (ROOMS && !gone(w.ax + w.ux * u, w.az + w.uz * u)) out.push(GLOW, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, win, seed * 977 + rec, wide, lamp, 0, -w.Lc); };
    if (w.part === 7 && w.nf > 1 && w.L > 4) lit(w.L / 2, sh, w.nf, w.L, LAMP.wall);
    // the steps from a landing `d` deep down to the ground before it, `k` times a step's width
    const stairs = (u, d, k) => {
      const nx = -w.uz, nz = w.ux, x = w.ax + w.ux * u, z = w.az + w.uz * u;
      let v = d, y = y0 - 0.19;
      for (let q = 0; q < 14 && y > world.heightAt(x + nx * (v + 0.3), z + nz * (v + 0.3)) + 0.05; q++) { add('step', x + nx * v, y, z + nz * v, yaw, 0, k, 1, 1, 0xffffff); v += 0.31; y -= 0.16; }
    };
    for (let i = 0; i < n; i++) {
      const c = cellOf(rec, w.part, w.Lc, seed, n, every, off, i);
      if (c.t === 2) {
        w.door = c.x;
        if (block) lit(c.x, 0, 0, 1.5, LAMP.stairs); else if (rec !== REC.hall && s7 > 0.45) lit(c.x, 2.3, 0, 0, LAMP.lantern);
        if (block) { if (c.x > 1.7 && c.x < w.L - 1.7) { at(c.x, 0, 'stairdoor', 1, Math.min(1, sh / 2.95), 1, trim, 1.6); stairs(c.x, 1.7, 1.9); } } else if (c.x > 0.9 && c.x < w.L - 0.9) {
          if (rec !== REC.hall && rec !== REC.public && wood && w.top > 3.2 && !(rec === REC.modern && s3 > 0.5)) { at(c.x, 0, 'porch', 1, 1, 1, trim, 1.45); stairs(c.x, 1.35, 1); }
          else if (rec !== REC.hall && w.top > 2.3) { at(c.x, 0, 'canopy', 1, Math.min(1, (w.top - 0.06) / 2.58), 1, small ? trim : 0x6f7379, 1.15); stairs(c.x, 1.15, 1); }
        }
      } else if (c.t === 1 && w.part !== 7) lit(c.x, HOUSE.sill[rec], i, c.w, rec === REC.office ? LAMP.office : LAMP.home);
      if (c.t && c.t !== 2 && w.part === 7 && rec !== REC.office) lit(c.x, 0.3, i, c.cw - 0.32, LAMP.shop);
      if (c.t === 1 && wood) for (let j = 0; j < w.nf; j++) at(c.x, j * sh + HOUSE.sill[rec], 'casing', c.w, hy, 1, trim);
      if (w.part === 6 && block && c.t && ((i + (seed & 1)) % 2 === 0 || rec === REC.newblock)) {
        const bw = c.cw * 0.5 - 0.12, unit = rec === REC.element ? 'balcSolid' : rec === REC.fifties ? 'balcRail' : 'balcGlass';
        const col = rec === REC.element ? (s7 > 0.75 ? 0xa06d55 : 0xccc9c2) : rec === REC.newblock ? 0x959ca2 : base;
        for (let j = 1; j < w.nf; j++) at(c.x, j * sh, unit, bw * 2 / 3, rec === REC.fifties ? 1 : sh / 2.8, 1, col);
        if (rec !== REC.fifties && w.nf > 1) at(c.x, w.top - 0.16, unit, bw * 2 / 3, 0.05, 1, 0xb8b5af);          // (the roof over the top one: the same unit pressed flat)
      }
      if (w.part === 7 && c.t !== 2 && rec !== REC.office && (i * 7 + seed) % 11 < 3) at(c.x, Math.min(sh - 0.75, 2.75) + 0.1 - 2.95, 'awning', (c.cw - 0.1) / 3, 1, 1, awn);
    }
  }

  // ---- which of its walls something climbs: old brick and stone, the bare gables most (never the shop fronts)
  if (WALLS.grown && rec !== REC.hall) wallsOf(X + pq[i0 * 3] * 0.05, Z + pq[i0 * 3 + 2] * 0.05, y0, W, (w) => (w.part === 7 || w.nf < 2 && rec !== REC.brick && rec !== REC.villa ? 0 : (rec === REC.brick ? 0.3 : rec === REC.public || rec === REC.oldblock ? 0.16 : rec === REC.villa ? 0.16 : rec === REC.mbrick || rec === REC.fifties ? 0.08 : 0) * (w.part && w.n ? 0.6 : 1.6)), (w, h) => {
    if (!w.part || !w.n) return;
    const [n, every, first] = columnsOf(rec, w.part, w.Lc, seed), sh = w.top / w.nf, hy = Math.min(HOUSE.h[rec], sh - HOUSE.sill[rec] - 0.4);
    for (let i = 0; i < n; i++) {
      const c = cellOf(rec, w.part, w.Lc, seed, n, every, first, i), a = c.x - c.w / 2, b = c.x + c.w / 2;
      if (c.t > 1) h.push(c.x - 1, c.x + 1, -2, c.t === 3 ? w.top : 2.8);
      if (c.t === 1 || c.t === 2) for (let j = c.t - 1; j < w.nf; j++) h.push(a, b, j * sh + HOUSE.sill[rec], j * sh + HOUSE.sill[rec] + hy);
    }
  });

  // ---- the eaves: gutters, downpipes, the ladder
  if (roofK < 0.08 || (!small && rec !== REC.oldblock && rec !== REC.fifties)) return;
  let climbed = !cap || rec === REC.fifties || rec === REC.oldblock;
  for (const b of B) {
    // the wall under this board: along it, up to 1.6 m in, and no higher part's
    const nx = -b.uz, nz = b.ux;
    let best = null, bd = 0, reach = 0;
    for (const w of W) {
      if (w.ux * b.ux + w.uz * b.uz < 0.98 || b.y > y0 + w.top + 0.35 || b.y < y0 + w.top - 1.6) continue;
      const d = (b.ax - w.ax) * nx + (b.az - w.az) * nz, t = (w.ax - b.ax) * b.ux + (w.az - b.az) * b.uz, over = Math.min(b.L, t + w.L) - Math.max(0, t);
      if (d > -0.1 && d < 1.6 && over > bd) { bd = over; best = w; reach = Math.max(0, d); }
    }
    if (!best || bd < 1.2) continue;
    const yaw = Math.atan2(nx, nz), y = b.y - 0.03, col = pipeCol;
    add('gutter', b.ax + b.ux * b.L * 0.5, y, b.az + b.uz * b.L * 0.5, yaw, 0, b.L, 1, 1, col);
    for (let e = 0; e < 2; e++) {
      if (b.L < 14 && e === (seed >> 2 & 1)) continue;
      // the wall that ends under this end of it
      const q = e ? b.L - reach - 0.3 : reach + 0.3, px = b.ax + b.ux * q, pz = b.az + b.uz * q;
      for (const w of W) {
        if (w.ux * b.ux + w.uz * b.uz < 0.98) continue;
        const d = (px - w.ax) * nx + (pz - w.az) * nz, u = (px - w.ax) * w.ux + (pz - w.az) * w.uz;
        if (d < -0.1 || d > 1.6 || u < 0 || u > w.L) continue;
        const v = e ? Math.min(u + 0.2, w.L - 0.16) : Math.max(u - 0.2, 0.16), x = w.ax + w.ux * v, z = w.az + w.uz * v, g = world.heightAt(x + nx * 0.2, z + nz * 0.2), k = (Math.max(0, d) - 0.03) / 0.9, len = y - 0.56 - g - 0.5;
        if (len < 0.8) break;
        add('pipetop', x + nx * 0.1 * (1 - k), y - 0.06, z + nz * 0.1 * (1 - k), yaw, 0, 1, 1, k, col);
        add('pipe', x, g + 0.5, z, yaw, 0, 1, len, 1, col);
        add('pipeshoe', x, g, z, yaw, 0, 1, 1, 1, col);
        break;
      }
    }
    if (!climbed && best.n > 0 && best.L > 4) {
      // the ladder: between two windows by the chimney, clear of the door, up past the gutter and on over the roof
      const u0 = (cap[0] - best.ax) * best.ux + (cap[1] - best.az) * best.uz, cw = (best.L - 2 * EDGE) / best.n;
      let u = -1;
      for (let i = 1, d = 1e9; i < best.n; i++) { const t = EDGE + i * cw; if (Math.abs(t - u0) < d && (best.door < 0 || Math.abs(t - best.door) > 1.5)) { d = Math.abs(t - u0); u = t; } }
      if (u < 0 || (best.door >= 0 && seed & 1)) continue;
      climbed = true;
      const x = best.ax + best.ux * u, z = best.az + best.uz * u, g = world.heightAt(x + nx, z + nz), h = b.y + 0.15 - g - 0.6, n = Math.max(1, Math.round(h / 2.4));
      if (h > 1) for (let k = 0; k < n; k++) add('ladder', x + nx * (reach + 0.02), g + 0.6 + k * h / n, z + nz * (reach + 0.02), yaw, 0, 1, h / n / 2.4, 1, 0xffffff);
      const lean = Math.atan(1 / roofK), run = (ridge - b.y) / Math.sin(Math.atan(roofK)), m = Math.max(1, Math.round((run - 0.3) / 2.4)), dl = (run - 0.3) / m;
      if (run > 1.2 && run < 14) for (let k = 0; k < m; k++) {
        const t = k * dl, cx = Math.cos(Math.atan(roofK)) * t, cy = Math.sin(Math.atan(roofK)) * t;
        add('ladder', x + nx * (reach - cx), b.y + cy, z + nz * (reach - cx), yaw, -lean, 1, dl / 2.4, 1, 0xffffff);
      }
    }
  }
}

// ------------------------------------------------------------------ what the game asks for
// A square's chimneys, for the steam that rises out of them (src/world/steamplaces.js): put(x, y, z), y the head of each. The same reading of the same
// file as `partsOf`: a chimney is four upright boards of a house's list, over 0.9 m high and narrow, and its head
export function* chimneyTops(s, put) {
  if (!s.buildings) return;
  const { nv, buf, offset } = s.buildings, pq = new Int16Array(buf.slice(offset, offset + nv * 6)), nq = new Int8Array(buf, offset + nv * 6, nv * 3), kq = new Uint8Array(buf, offset + nv * 12, nv), D = { pq, nq, kq, at: 0 };
  while (D.at < nv) { chimneysIn(D, nv, s, put); yield; }
}
// (a few thousand corners at a go)
function chimneysIn(D, nv, s, put) {
  const { pq, nq, kq } = D, end = Math.min(nv, D.at + 12000);
  let i = D.at;
  while (i < end) {
    const part = kq[i] & 7, a = i * 3;
    if (part === 1 || part === 4) { i += 3; continue; }
    if (part !== 3) { i += 6; continue; }
    if (!(Math.abs(nq[a + 1]) < 3 && i + 24 <= nv && pq[a] === pq[a + 9] && pq[a + 2] === pq[a + 11] && Math.abs(pq[a + 1] - pq[a + 4]) < 3)) { i += 3; continue; }
    const dx = (pq[a + 3] - pq[a]) * 0.05, dz = (pq[a + 5] - pq[a + 2]) * 0.05;
    if ((pq[a + 7] - pq[a + 1]) * 0.01 <= 0.9 || dx * dx + dz * dz >= 3.61) { i += 6; continue; }
    const o = a + 36;      // (the side across)
    put(s.x0 + (pq[a] + pq[a + 3] + pq[o] + pq[o + 3]) * 0.0125, pq[a + 7] * 0.01, s.z0 + (pq[a + 2] + pq[a + 5] + pq[o + 2] + pq[o + 5]) * 0.0125);
    i += 24;
  }
  D.at = i;
}

export function createHouseParts(scene, world, hg, { phone = false, shadows = true, skip = null, send = null, nearer = null } = {}) {
  if (!HOUSEPARTS) return null;
  // a square's houses: where each stands and which corners are its own
  function index(s) {
    const { nv, buf, offset } = s.buildings;
    const D = { pq: new Int16Array(buf.slice(offset, offset + nv * 6)), nq: new Int8Array(buf, offset + nv * 6, nv * 3), cq: new Uint8Array(buf, offset + nv * 9, nv * 3), kq: new Uint8Array(buf, offset + nv * 12, nv), bq: new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15)) };
    const l = [];
    for (let i = 0; i < nv;) {
      let e = i, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
      const b = D.bq[i];
      while (e < nv && D.bq[e] === b) { const x = D.pq[e * 3], z = D.pq[e * 3 + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; e++; }
      if (D.kq[i] >> 3) l.push({ x: s.x0 + (x0 + x1) * 0.025, z: s.z0 + (z0 + z1) * 0.025, r: Math.hypot(x1 - x0, z1 - z0) * 0.025, i0: i, i1: e, b });
      i = e;
    }
    return { D, l, key: `${Math.round((s.x0 - world.meta.sector.grid0) / world.meta.sector.size)}_${Math.round((s.z0 - world.meta.sector.grid0) / world.meta.sector.size)}` };
  }
  const parts = createPartCopies(scene, world, {
    units: UNITS, fars: true, url: '/data/hml/bake/houseparts', name: 'hml', phone, shadows, index, send,
    items(I, h, s, out) { if (!skip?.(I.key, h.b)) partsOf(world, s, hg, I.D, h.i0, h.i1, out); },
    ready() { PARTS.value = (phone ? 100 : 170) * NEAR_REACH; },
  });
  return { ...parts, update(car) { if (car) nearer?.(car.x, car.z); parts.update(car); } };
}
