// Tyre stacks that a car can clip (Martin, 30 Nov 2026, of the FK kart track's red and white rows: "Allow for the car
// to bump over the tire stacks up to 20cm just like a kerbstone and if more is cut, then more like a barier that
// throws the car very much in to a tilt").
//
// A stack is a circle on the ground, [x, z, r] (addTyreStacks); stacks no further apart than LINK stand in a row.
// Two things of the car meet them:
//  - the wheels. A row's edge is a kerbstone: TYRE_KERB high, rising over the last few centimetres of the rubber, a
//    tyre's sidewall reaching onto it a little before its middle does. It goes into the ground heights as a bump
//    (world.addBump), so the physics' own kerb rules ride it: the wheel climbs it, the body knocks, a wheel meeting
//    it at a glancing angle is turned back off it. (Filled in FILL apart between the stacks of a row, so the edge
//    is one smooth kerb, not a washboard of a knock every stack.)
//  - the body's outline. TYRE_CUT into the stacks the row is a barrier: each link of a row is a capsule TYRE_CUT
//    narrower than the stacks, met by the body rectangle (tyreContacts), so a car sliding along a row meets one
//    smooth face, not a line of posts. How fast it went in throws the side or the end that met it up (tyreThrow):
//    the body rocks over on its springs as far as a stone's knock rocks it, and a hard hit hops the car off the
//    ground as well, leaning.
// Nothing here runs unless the world has stacks (world.tyreStacks), and then only for those within a few metres.
import { stoneKnock } from './stones.js';

export const TYRE_KERB = 0.14;          // m: a stack's edge under a wheel, as a kerbstone
export const TYRE_CUT = 0.2;            // m: how far into the stacks the car rides before they are a barrier
const REACH = 0.1;                      // m: a tyre's sidewall meets the stack this far before its contact patch does
const RISE = 0.12;                      // m: over which the edge rises to its full height (a rounded rubber edge)
const PILE_H = 0.4;                     // m: a pile of two tyres; a car whose wheels are higher passes over it
const LINK = 0.8, FILL = 0.15;          // m: stacks this close stand in a row; the kerb filled in this often between
const CELL = 1, SEG_CELL = 4;           // m: the grids the ground heights and the body look them up in
const key = (c, r) => (c + 32768) * 65536 + (r + 32768);
// the throw: from THROW_V m/s into the barrier, full at THROW_V + THROW_SPAN (rising as the root of the speed)
const THROW_V = 1.5, THROW_SPAN = 8;
const ROCK_R = 5.5, ROCK_P = 3.2;       // rad/s of the body's rocking on its springs at full (stones.js caps the lean)
const AIR_R = 1.1, AIR_P = 0.8;         // ...and of its turning when it is in the air already
const HOP_V = 6, HOP_K = 0.3, HOP_MAX = 1.6;   // a hit harder than HOP_V m/s lifts the car, HOP_K of the rest, up to HOP_MAX m/s

// A grid of the items' boxes (flat x0, z0, x1, z1 per item), packed: the items of cell k are
// items[start[k] .. start[k + 1]].
function pack(box, n, cell) {
  let gx0 = Infinity, gz0 = Infinity, gx1 = -Infinity, gz1 = -Infinity;
  for (let i = 0; i < n; i++) { gx0 = Math.min(gx0, box[i * 4]); gz0 = Math.min(gz0, box[i * 4 + 1]); gx1 = Math.max(gx1, box[i * 4 + 2]); gz1 = Math.max(gz1, box[i * 4 + 3]); }
  const G = { x0: Math.floor(gx0 / cell) * cell, z0: Math.floor(gz0 / cell) * cell, cell, nx: 0, nz: 0, start: null, items: null };
  G.nx = Math.floor((gx1 - G.x0) / cell) + 1; G.nz = Math.floor((gz1 - G.z0) / cell) + 1;
  const start = new Int32Array(G.nx * G.nz + 1);
  const each = (i, fn) => {
    const c0 = Math.floor((box[i * 4] - G.x0) / cell), c1 = Math.floor((box[i * 4 + 2] - G.x0) / cell);
    const r0 = Math.floor((box[i * 4 + 1] - G.z0) / cell), r1 = Math.floor((box[i * 4 + 3] - G.z0) / cell);
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) fn(r * G.nx + c);
  };
  for (let i = 0; i < n; i++) each(i, (k) => { start[k + 1]++; });
  for (let k = 0; k < G.nx * G.nz; k++) start[k + 1] += start[k];
  const fill = start.slice(0, -1), items = new Int32Array(start[G.nx * G.nz]);
  for (let i = 0; i < n; i++) each(i, (k) => { items[fill[k]++] = i; });
  G.start = start; G.items = items;
  return G;
}
// the cell of (x, z), or -1 off the grid
function cellAt(G, x, z) {
  const c = Math.floor((x - G.x0) / G.cell), r = Math.floor((z - G.z0) / G.cell);
  return c < 0 || r < 0 || c >= G.nx || r >= G.nz ? -1 : r * G.nx + c;
}

// The stacks a car meets: list of [x, z, r]. Their edges go into the ground heights at once.
// Each call is a set of its own (world.tyreStacks is the list of them), with its own grids: two places kilometres
// apart in one grid would be millions of empty cells. `deck`: the stacks stand on a slab that high (a roof, the
// Laagri kart track: src/world/tln/laagrideck.js) and not on the ground under it: only a car up at that height meets
// them, and the slab adds the set's `bump.at(x, z)` to its own height for the wheels.
export function addTyreStacks(world, list, { deck = null } = {}) {
  const T = { pts: [], segs: [], grid: null, sgrid: null, stamp: 0, seen: null, x0: 0, z0: 0, x1: 0, z1: 0, deck };
  T.bump = { x0: 0, z0: 0, x1: 0, z1: 0, at: (x, z) => edgeAt(T, x, z) };
  (world.tyreStacks ||= []).push(T);
  const P = T.pts;
  // the barrier: a capsule from (ax, az) to (bx, bz), r wide (a stack on its own: both ends the same)
  const seg = (ax, az, bx, bz, r) => T.segs.push({ ax, az, bx, bz, r });
  // (neighbours: by the metre square each is in)
  const near = new Map();
  list.forEach(([x, z], i) => { const k = key(Math.floor(x), Math.floor(z)); let a = near.get(k); if (!a) near.set(k, (a = [])); a.push(i); });
  list.forEach(([x, z, r], i) => {
    P.push(x, z, r);
    let linked = false;
    const c = Math.floor(x), q = Math.floor(z);
    for (let dc = -1; dc <= 1; dc++) for (let dq = -1; dq <= 1; dq++) {
      const a = near.get(key(c + dc, q + dq));
      if (a === undefined) continue;
      for (const j of a) {
        if (j === i) continue;
        const [x2, z2, r2] = list[j], d = Math.hypot(x2 - x, z2 - z);
        if (d > LINK) continue;
        linked = true;
        if (j < i || d < 1e-3) continue;
        const rr = Math.min(r, r2), n = Math.ceil(d / FILL);
        for (let m = 1; m < n; m++) P.push(x + (x2 - x) * m / n, z + (z2 - z) * m / n, rr);
        seg(x, z, x2, z2, rr - TYRE_CUT);
      }
    }
    if (!linked) seg(x, z, x, z, r - TYRE_CUT);
  });
  // the grids: the stacks' edges as far as a wheel feels them, the barrier's capsules
  const n = P.length / 3, box = new Float64Array(n * 4);
  for (let i = 0; i < n; i++) { const R = P[i * 3 + 2] + REACH; box[i * 4] = P[i * 3] - R; box[i * 4 + 1] = P[i * 3 + 1] - R; box[i * 4 + 2] = P[i * 3] + R; box[i * 4 + 3] = P[i * 3 + 1] + R; }
  T.grid = pack(box, n, CELL);
  T.x0 = T.grid.x0; T.z0 = T.grid.z0; T.x1 = T.x0 + T.grid.nx * CELL; T.z1 = T.z0 + T.grid.nz * CELL;
  const m = T.segs.length, sbox = new Float64Array(m * 4);
  T.segs.forEach((g, i) => { sbox[i * 4] = Math.min(g.ax, g.bx) - g.r; sbox[i * 4 + 1] = Math.min(g.az, g.bz) - g.r; sbox[i * 4 + 2] = Math.max(g.ax, g.bx) + g.r; sbox[i * 4 + 3] = Math.max(g.az, g.bz) + g.r; });
  T.sgrid = pack(sbox, m, SEG_CELL);
  T.seen = new Int32Array(m);
  Object.assign(T.bump, { x0: T.x0, z0: T.z0, x1: T.x1, z1: T.z1 });
  world.addBump(T.bump);                    // (once its box is known: data.js looks up the shapes over a place by their boxes)
  return T;
}

// how high the stacks' edges lift a wheel at (x, z)
function edgeAt(T, x, z) {
  const G = T.grid, k = cellAt(G, x, z);
  if (k < 0) return 0;
  const P = T.pts;
  let best = 0;
  for (let j = G.start[k], e = G.start[k + 1]; j < e; j++) {
    const i = G.items[j] * 3, dx = x - P[i], dz = z - P[i + 1], R = P[i + 2] + REACH;
    const d2 = dx * dx + dz * dz;
    if (d2 >= R * R) continue;
    const s = Math.min(1, (R - Math.sqrt(d2)) / RISE);
    if (s > best) best = s;
  }
  return best === 0 ? 0 : TYRE_KERB * best * best * (3 - 2 * best);
}

// closest point of the segment (ax, ay)-(bx, by) to (px, py), as its share t along it
function along(ax, ay, bx, by, px, py) {
  const ux = bx - ax, uy = by - ay, l2 = ux * ux + uy * uy;
  return l2 < 1e-9 ? 0 : Math.max(0, Math.min(1, ((px - ax) * ux + (py - ay) * uy) / l2));
}
const E = [[1, -1, 1, 1], [-1, -1, -1, 1], [-1, 1, 1, 1], [-1, -1, 1, -1]];     // the rectangle's sides, in half sizes
const hit = { nx: 0, ny: 0, px: 0, py: 0, pen: 0 };
// The body rectangle (half sizes hl along, hw across, in its own frame: x forward, y right) against a capsule from A
// to B, r wide; (vx, vy) the car's velocity in that frame. True when they overlap, with hit = the way out for the car
// (nx, ny), the point of its outline that met it, the depth.
function boxCapsule(hl, hw, ax, ay, bx, by, r, vx, vy) {
  const ins = (x, y) => Math.abs(x) < hl && Math.abs(y) < hw;
  // (the capsule's core in the rectangle or across it: a hit fast and deep, or a car over a row's end)
  let deep = ins(ax, ay) || ins(bx, by);
  for (let k = 0; k < 4 && !deep; k++) {
    const x1 = E[k][0] * hl, y1 = E[k][1] * hw, x2 = E[k][2] * hl, y2 = E[k][3] * hw;
    const d = (bx - ax) * (y2 - y1) - (by - ay) * (x2 - x1);
    if (Math.abs(d) < 1e-12) continue;
    const t = ((x1 - ax) * (y2 - y1) - (y1 - ay) * (x2 - x1)) / d, u = ((x1 - ax) * (by - ay) - (y1 - ay) * (bx - ax)) / d;
    if (t >= 0 && t <= 1 && u >= 0 && u <= 1) deep = true;
  }
  if (!deep) {
    // the nearest pair: the core's ends against the rectangle, the rectangle's corners against the core
    let best = Infinity, cx = 0, cy = 0, sx = 0, sy = 0;
    for (let e = 0; e < 2; e++) {
      const x = e ? bx : ax, y = e ? by : ay, qx = Math.max(-hl, Math.min(hl, x)), qy = Math.max(-hw, Math.min(hw, y));
      const d = Math.hypot(x - qx, y - qy);
      if (d < best) { best = d; cx = qx; cy = qy; sx = x; sy = y; }
    }
    for (let k = 0; k < 4; k++) {
      const qx = k & 1 ? hl : -hl, qy = k & 2 ? hw : -hw, t = along(ax, ay, bx, by, qx, qy);
      const x = ax + (bx - ax) * t, y = ay + (by - ay) * t, d = Math.hypot(x - qx, y - qy);
      if (d < best) { best = d; cx = qx; cy = qy; sx = x; sy = y; }
    }
    if (best >= r || best < 1e-6) return false;
    hit.nx = (cx - sx) / best; hit.ny = (cy - sy) / best; hit.px = cx; hit.py = cy; hit.pen = r - best;
    return true;
  }
  let nx = -(by - ay), ny = bx - ax;
  const nl = Math.hypot(nx, ny);
  if (nl < 1e-6) {
    // (a stack on its own inside the outline: out through the side it came in by, traced back along the car's
    // motion, or the nearest side when slow, as a tree trunk)
    let face;
    if (Math.hypot(vx, vy) > 0.5) {
      const tX = vx > 0 ? (hl - ax) / vx : vx < 0 ? (-hl - ax) / vx : Infinity, tY = vy > 0 ? (hw - ay) / vy : vy < 0 ? (-hw - ay) / vy : Infinity;
      face = tX < tY ? (vx > 0 ? 0 : 1) : (vy > 0 ? 2 : 3);
    } else { const ds = [hl - ax, ax + hl, hw - ay, ay + hw]; face = ds.indexOf(Math.min(...ds)); }
    if (face === 0) { hit.nx = -1; hit.ny = 0; hit.pen = hl - ax + r; hit.px = hl; hit.py = ay; }
    else if (face === 1) { hit.nx = 1; hit.ny = 0; hit.pen = ax + hl + r; hit.px = -hl; hit.py = ay; }
    else if (face === 2) { hit.nx = 0; hit.ny = -1; hit.pen = hw - ay + r; hit.px = ax; hit.py = hw; }
    else { hit.nx = 0; hit.ny = 1; hit.pen = ay + hw + r; hit.px = ax; hit.py = -hw; }
    return true;
  }
  // a link of a row: out across its line to the side the car came from (the side its middle is on when it is slow
  // or moving along the line), as far as its deepest corner is past the line
  nx /= nl; ny /= nl;
  const cross = vx * nx + vy * ny, side = -(ax * nx + ay * ny);
  if (Math.abs(cross) > 0.5 ? cross > 0 : side < 0) { nx = -nx; ny = -ny; }
  let low = Infinity;
  for (let k = 0; k < 4; k++) {
    const qx = k & 1 ? hl : -hl, qy = k & 2 ? hw : -hw, s = (qx - ax) * nx + (qy - ay) * ny;
    if (s < low) { low = s; hit.px = qx; hit.py = qy; }
  }
  hit.nx = nx; hit.ny = ny; hit.pen = r - low;
  return true;
}

// The rows' barriers against the body rectangle: each overlap goes to contact(nx, nz, ox, oz, pen), the physics' own
// as for a wall (the car put clear, its speed into it taken, the knock), and the hardest hit of the step throws the
// car. (fx, fz) the car's forward, (rx, rz) its right.
export function tyreContacts(world, car, fx, fz, rx, rz, hl, hwid, contact) {
  const sets = world.tyreStacks;
  for (let k = 0; k < sets.length; k++) setContacts(sets[k], world, car, fx, fz, rx, rz, hl, hwid, contact);
}
function setContacts(T, world, car, fx, fz, rx, rz, hl, hwid, contact) {
  const reach = hl + hwid + 0.6;
  if (car.x < T.x0 - reach || car.x > T.x1 + reach || car.z < T.z0 - reach || car.z > T.z1 + reach) return;
  // (stacks up on a slab: not for a car on the ground under it, nor for one flying well over them)
  if (T.deck !== null && (car.hy < T.deck - 1 || car.hy - 0.11 > T.deck + PILE_H)) return;
  const G = T.sgrid, seen = T.seen, stamp = ++T.stamp;
  const c0 = Math.max(0, Math.floor((car.x - reach - G.x0) / SEG_CELL)), c1 = Math.min(G.nx - 1, Math.floor((car.x + reach - G.x0) / SEG_CELL));
  const r0 = Math.max(0, Math.floor((car.z - reach - G.z0) / SEG_CELL)), r1 = Math.min(G.nz - 1, Math.floor((car.z + reach - G.z0) / SEG_CELL));
  let vBest = 0, xBest = 0, yBest = 0;
  for (let q = r0; q <= r1; q++) for (let c = c0; c <= c1; c++) {
    const cell = q * G.nx + c;
    for (let k = G.start[cell], e = G.start[cell + 1]; k < e; k++) {
      const i = G.items[k];
      if (seen[i] === stamp) continue;
      seen[i] = stamp;
      const s = T.segs[i];
      const ax = s.ax - car.x, az = s.az - car.z, bx = s.bx - car.x, bz = s.bz - car.z;
      if ((ax > reach && bx > reach) || (ax < -reach && bx < -reach) || (az > reach && bz > reach) || (az < -reach && bz < -reach)) continue;
      // (a car in the air with its wheels above the stacks passes over them)
      if (T.deck === null && car.airborne && car.hy - 0.11 > world.heightAt(s.ax, s.az) - TYRE_KERB + PILE_H) continue;
      if (!boxCapsule(hl, hwid, ax * fx + az * fz, ax * rx + az * rz, bx * fx + bz * fz, bx * rx + bz * rz, s.r, car.vx, car.vy)) continue;
      const nx = fx * hit.nx + rx * hit.ny, nz = fz * hit.nx + rz * hit.ny, ox = fx * hit.px + rx * hit.py, oz = fz * hit.px + rz * hit.py;
      const wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz;
      const vn = -((wvx - car.yawRate * oz) * nx + (wvz + car.yawRate * ox) * nz);
      if (vn > vBest) { vBest = vn; xBest = hit.px; yBest = hit.py; }
      contact(nx, nz, ox, oz, hit.pen);
    }
  }
  if (vBest > 0) tyreThrow(car, vBest, xBest, yBest, hl, hwid);
}

// The car met the barrier at (px, py) of its own outline (px forward, py to the right) going vn m/s into it: the end
// or side that met it is thrown up.
export function tyreThrow(car, vn, px, py, hl, hwid) {
  if (vn < THROW_V || car.crash) return;
  const k = Math.sqrt(Math.min(1, (vn - THROW_V) / THROW_SPAN));     // (a middling hit already throws it well over)
  const sp = Math.max(-1, Math.min(1, px / hl)), sr = Math.max(-1, Math.min(1, py / hwid));
  // (the side that met it rises: roll is positive with the left side up, pitch with the nose up)
  if (car.airborne) {
    car.rollRate = Math.max(-AIR_R, Math.min(AIR_R, (car.rollRate || 0) - AIR_R * k * sr));
    car.pitchRate = Math.max(-AIR_P, Math.min(AIR_P, (car.pitchRate || 0) + AIR_P * k * sp));
  } else {
    stoneKnock(car, ROCK_P * k * sp, -ROCK_R * k * sr);
    if (vn > HOP_V) car.vyUp = Math.max(car.vyUp, Math.min(HOP_MAX, (vn - HOP_V) * HOP_K));
  }
  car.jolt = Math.max(car.jolt || 0, 0.5 + 0.5 * k);
  car.kerbHit = Math.max(car.kerbHit || 0, 0.5 + 0.7 * k);
}
