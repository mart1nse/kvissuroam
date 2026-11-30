// Bushes that throw a car up (Martin, 30 Nov 2026, of the bushes on the inside of Kose kurv on the Pirita lap,
// the prime place to cut the corner: "if you touch those bushes make the car jump up somewhat"). Not a wall: the car
// goes on through, hops as it meets one, nose or side first as the body met it, and loses a little speed.
//
// world.hopBushes = { list: [{ x, z, r, h }], x0, z0, x1, z1 }: a circle in plan (r, m) and how tall it stands (h, m;
// a car whose underside is higher than most of it passes over). Only the places that add bushes have any, and
// nothing runs unless the car is within a few metres of one.
import { stoneKnock } from './stones.js';

const V0 = 3, SPAN = 17;                 // m/s: no throw slower than V0, full at V0 + SPAN (72 km/h), rising as the root
const HOP0 = 0.6, HOP = 2.2;             // m/s up: HOP0 + HOP at full (about 40 cm up and half a second in the air)
const ROCK_P = 2.6, ROCK_R = 3.6;        // rad/s of the body's rocking on its springs at full, the end or side that met it up
const AIR_P = 0.45, AIR_R = 0.6;         // ...and of its turning when it meets the next bush in the air (rad/s)
const SCRUB = 0.06;                      // of its speed: what pushing into one takes, at full
const OUT = 0.4;                         // m: how far clear of a bush the car must be before the next touch counts

// Add bushes: [[x, z, r, h], ...] (the same world may get more from another place later)
export function addHopBushes(world, list) {
  const B = (world.hopBushes ||= { list: [], x0: Infinity, z0: Infinity, x1: -Infinity, z1: -Infinity });
  for (const [x, z, r, h] of list) {
    B.list.push({ x, z, r, h, gy: null });
    B.x0 = Math.min(B.x0, x - r); B.z0 = Math.min(B.z0, z - r); B.x1 = Math.max(B.x1, x + r); B.z1 = Math.max(B.z1, z + r);
  }
}

// One step of the car among the bushes: throws it on meeting one. Returns the share of its speed it keeps (1: none
// met). fx, fz: forward; rx, rz: right; hl, hwid: the body's half length and width.
export function hopBushHits(world, car, fx, fz, rx, rz, hl, hwid) {
  const B = world.hopBushes, reach = hl + hwid + 2;
  if (car.x < B.x0 - reach || car.x > B.x1 + reach || car.z < B.z0 - reach || car.z > B.z1 + reach) return 1;
  const IN = (car.bushIn ||= []);
  let keep = 1;
  for (let i = 0; i < B.list.length; i++) {
    const b = B.list[i];
    const dx = b.x - car.x, dz = b.z - car.z;
    if (Math.abs(dx) > reach || Math.abs(dz) > reach) { IN[i] = false; continue; }
    // the body rectangle's point nearest the bush's middle, in the car's own frame (px forward, py to the right)
    const lx = dx * fx + dz * fz, ly = dx * rx + dz * rz;
    const px = Math.max(-hl, Math.min(hl, lx)), py = Math.max(-hwid, Math.min(hwid, ly));
    const d = Math.hypot(lx - px, ly - py);
    if (d > b.r + OUT) { IN[i] = false; continue; }
    if (d > b.r || IN[i]) continue;
    IN[i] = true;
    if (car.crash || car.tip) continue;
    // (flying over it: the car's underside above most of the bush)
    if (car.airborne) {
      if (b.gy === null || !world.ready || world.ready(b.x, b.z)) b.gy = world.heightAt(b.x, b.z);
      if (car.hy - b.gy > b.h * 0.6) continue;
    }
    const v = Math.hypot(car.vx, car.vy);
    if (v < V0) continue;
    const k = Math.sqrt(Math.min(1, (v - V0) / SPAN));
    const sp = px / hl, sr = py / hwid;
    // (roll is positive with the left side up, pitch with the nose up)
    if (car.airborne) {
      car.pitchRate = Math.max(-1, Math.min(1, (car.pitchRate || 0) + AIR_P * k * sp));
      car.rollRate = Math.max(-1, Math.min(1, (car.rollRate || 0) - AIR_R * k * sr));
    } else {
      stoneKnock(car, ROCK_P * k * sp, -ROCK_R * k * sr);
      car.vyUp = Math.max(car.vyUp, HOP0 + HOP * k);
    }
    keep *= 1 - SCRUB * k;
    car.jolt = Math.max(car.jolt || 0, 0.4 + 0.5 * k);
    car.kerbHit = Math.max(car.kerbHit || 0, 0.25 + 0.35 * k);
    car.bushHit = (car.bushHit || 0) + 1;      // (for the tests: how many bushes have thrown it)
  }
  return keep;
}
