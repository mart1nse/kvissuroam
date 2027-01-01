// Blocks that stand 10 cm out of a wall where riding it round a bend could win time (Martin, 30 Dec 2026: "reduce the potential cheating places stickyness by
// quite a lot, but try to solve it by spinning the car in these areas", "take like 10cm of the wall out abruptly so it is like hitting a wall with 10cm of
// your car which should spin you"). The wall itself hardly holds a car now (`scrub` in physics.js); one that slides along it meets the next block with the
// 10 cm of its corner that lie at the wall: that corner is stopped, the rest of the car goes on round it, its tail out into the road.
//
// addSnags(world, list): [{ x, z, nx, nz }], a block's foot on the wall's face and the way out into the road. Only numbers, a car meets nothing else of them:
// (a post of rubber says how much more it takes and how much less it turns the car, `take` and `spin`, and reads `hit`, the last blow along the wall in m/s, to bend by it)
// it rolls past one at a walking pace, and whoever stays a hand off the wall never knows of them. The look: src/world/snagblocks.js.
import { tyreThrow } from './tyrestacks.js';

export const SNAG_OUT = 0.1;            // m a block stands out of the wall
// what a block takes of the speed along the wall, how much of that turns the car round its caught corner (1: what the lever alone gives), how it throws the
// car off the wall (a share of that speed), none of it under SLOW m/s and all of it SPAN over that; and no quicker round than TURN rad/s
const TAKE = 0.13, SPIN = 1.7, OFF = 0.045, SLOW = 5, SPAN = 10, TURN = 3.6;
const CELL = 8, key = (c, r) => c * 65536 + r;

export function addSnags(world, list) {
  const S = world.snags || (world.snags = { grid: new Map(), list: [] });
  for (const s of list) {
    const x = s.x + s.nx * SNAG_OUT, z = s.z + s.nz * SNAG_OUT, k = key(Math.floor(x / CELL), Math.floor(z / CELL)), q = { x, z, nx: s.nx, nz: s.nz, take: s.take || TAKE, spin: s.spin || SPIN, hit: 0, off: false };
    S.list.push(q); s.snag = q;
    if (S.grid.has(k)) S.grid.get(k).push(q); else S.grid.set(k, [q]);
  }
}
// places for them along a line of wall boxes, `gap` m apart as one goes: boxes of one wall after another, each with ox, oz, the way out into the road
export function snagsAlong(boxes, gap, first = gap / 2) {
  const out = [];
  let left = first, was = null;
  for (const b of boxes) {
    const ux = Math.cos(b.yaw), uz = -Math.sin(b.yaw);
    // (which of its ends is the last one's; a wall that begins somewhere else begins its count anew)
    const back = was !== null && (b.x + ux * b.hx - was[0]) ** 2 + (b.z + uz * b.hx - was[1]) ** 2 < (b.x - ux * b.hx - was[0]) ** 2 + (b.z - uz * b.hx - was[1]) ** 2, s = back ? -1 : 1;
    if (was === null || (b.x - ux * b.hx * s - was[0]) ** 2 + (b.z - uz * b.hx * s - was[1]) ** 2 > 4) left = first;
    for (; left <= b.hx * 2; left += gap) { const u = (left - b.hx) * s; out.push({ x: b.x + ux * u + b.ox * b.hz, z: b.z + uz * u + b.oz * b.hz, nx: b.ox, nz: b.oz, high: b.high || 0 }); }
    left -= b.hx * 2;
    was = [b.x + ux * b.hx * s, b.z + uz * b.hx * s];
  }
  return out;
}

// once a step, after the walls have pushed the car out: the block one of its sides is on, if it was not on it before
export function snagStep(car, world, fx, fz, rx, rz, hl, hw) {
  const S = world.snags, c0 = Math.floor((car.x - 3) / CELL), c1 = Math.floor((car.x + 3) / CELL), r0 = Math.floor((car.z - 3) / CELL), r1 = Math.floor((car.z + 3) / CELL);
  let hit = null, u = 0, v = 0;
  for (let c = c0; c <= c1; c++) for (let r = r0; r <= r1; r++) {
    const a = S.grid.get(key(c, r));
    if (a === undefined) continue;
    for (let i = 0; i < a.length; i++) {
      const q = a[i], dx = q.x - car.x, dz = q.z - car.z, pu = dx * fx + dz * fz, pv = dx * rx + dz * rz;
      if (Math.abs(pu) < hl && Math.abs(pv) < hw && !q.off) { hit = q; u = pu; v = pv; }
    }
  }
  if (hit === null) { car.snag = null; return; }
  if (car.snag === hit) return;
  car.snag = hit;
  // (up on a bridge over it, or flying past: no)
  if (car.y - world.heightAt(hit.x, hit.z) < 0.8) snagHit(car, hit, u, v, fx, fz, rx, rz, hl, hw);
}
function snagHit(car, q, u, v, fx, fz, rx, rz, hl, hw) {
  const tx = -q.nz, tz = q.nx, wx = car.vx * fx + car.vy * rx, wz = car.vx * fz + car.vy * rz, vt = wx * tx + wz * tz, sp = Math.abs(vt), k = Math.min(1, (sp - SLOW) / SPAN);
  if (k <= 0) return;
  q.hit = vt * k;
  const ox = fx * u + rx * v, oz = fz * u + rz * v, dv = -vt * q.take * k, off = sp * OFF * k;
  const ax = wx + tx * dv + q.nx * off, az = wz + tz * dv + q.nz * off;
  car.vx = ax * fx + az * fz; car.vy = ax * rx + az * rz;
  car.yawRate = Math.max(-TURN, Math.min(TURN, car.yawRate + ((ox * tz - oz * tx) * dv * q.spin * car.spec.mass) / car.iz));
  tyreThrow(car, 0.8 + sp * 0.12 * k, u, v, hl, hw);
  car.hit = Math.max(car.hit, sp * 0.18 * k);
}
