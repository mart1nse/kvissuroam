// A hall under a hill that stays as it is (the Gunpowder Cellar in Tartu's Toomemägi: tools/tartu/blender/pyssihall.py, over halls.js): the map's
// ground stays the hill over it, and whoever is in the hall, or on the yard right before its front, asks the hall's own floor instead, as in
// Helsinki's road tunnels (src/world/hel/tunnels.js). PLAN.hill, in the plan's frame with its front along v = 0 and the hill behind it (v over 0):
// { y: the floor, lip: the hill's height right behind the front's top, u0, u1: how far along the front the yard is set level, out m
// before it; b0, b1: how far along it the hill behind is; lean: [y, m] where a buttress stands outside of u0 or u1, its sheet from y at the wall down to
// the yard m before it: the hill stays under that }.
import { SURFACE } from '../data.js';

const BACK = 4;                   // (m behind the front in which the hill goes over from the lip into the map's own ground)
const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

export function hillHall(world, { X, Z, over }, hill, inside, top) {
  const { y: FLOOR, lip, u0, u1, b0, b1, out, lean } = hill, raw = (x, z) => world.rawAt(x, z);
  // ---- the ground at its front, for the eye and for the wheels alike: the yard level right up to the wall, the hill beginning on top of it
  const set = (before) => over((u, v, y) => (before ? FLOOR + (y - FLOOR) * ease((-v - out / 2) / (out / 2)) : lip + (y - lip) * ease(v / BACK)));
  const near = set(true), behind = set(false), strips = [[-out, 0, near, u0, u1], [0, BACK, behind, b0, b1]];
  const foot = lean && over((u, v, y) => Math.min(y, Math.max(FLOOR - 0.3, lean[0] - 0.35 + ((lean[0] - FLOOR) * v) / lean[1])));
  if (lean) strips.push([-lean[1], 0, foot, b0, u0], [-lean[1], 0, foot, u1, b1]);
  const mine = strips.map(([v0, v1, f, a, b]) => ({ q: [[a, v0], [b, v0], [b, v1], [a, v1]].map(([u, v]) => [X(u, v), Z(u, v)]), y: (x, z) => f(x, z, raw(x, z)) })), cuts = world.groundCuts;
  world.groundCuts = (step) => (cuts ? [...cuts(step), ...mine] : mine);
  const side = over((u, v) => (v < 0 ? (v > -out && u > u0 && u < u1 ? 1 : lean && v > -lean[1] && u > b0 && u < b1 ? 3 : 0) : v < BACK && u > b0 && u < b1 ? 2 : 0)), px = mine.flatMap((m) => m.q.map((p) => p[0])), pz = mine.flatMap((m) => m.q.map((p) => p[1]));
  const x0 = Math.min(...px), x1 = Math.max(...px), z0 = Math.min(...pz), z1 = Math.max(...pz);
  world.addBump({ x0, x1, z0, z1, noKerb: true, clearOf: () => true, at(x, z) {
    const k = side(x, z);
    if (k === 0) return 0;
    const y = raw(x, z);
    return (k === 1 ? near : k === 2 ? behind : foot)(x, z, y) - y;
  } });

  const fence = over((u, v) => (u > b0 && u < b1 && v > -out && v < BACK + 1 ? 1 : 0)), gone = world.fenceGone;      // (the survey's fence along the front's top: the place has its own)
  world.fenceGone = (x, z) => fence(x, z) === 1 || (gone ? gone(x, z) : false);

  // ---- whoever is under the hill
  const hall = over((u, v) => (inside(u, v) ? 1 : 0)), isIn = (x, z) => hall(x, z) === 1, yard = over((u, v) => (v < 1 && v > -out && u > u0 && u < u1 ? 1 : 0));
  const reach = 45, mx = X((u0 + u1) / 2, 6), mz = Z((u0 + u1) / 2, 6), far = (x, z) => Math.abs(x - mx) > reach || Math.abs(z - mz) > reach;
  const low = (x, y, z) => !far(x, z) && y < top && isIn(x, z);
  const b = { groundAt: world.groundAt, floorAt: world.floorAt, surfaceAt: world.surfaceAt, at: world.at, inTunnel: world.inTunnel };
  let under = null;
  const make = () => {
    const W = Object.create(world), own = { ...world }, lie = (k, v) => { if (typeof world[k] === 'function') W[k] = function (x, z, ...a) { return isIn(x, z) ? v : own[k].call(world, x, z, ...a); }; };
    W.onRoof = false; W.topHit = null;
    lie('heightAt', FLOOR); lie('floorAt', FLOOR); lie('groundAt', FLOOR); lie('topAt', FLOOR); lie('surfaceAt', SURFACE.PAVED);
    lie('sdfAt', 50); lie('wallTop', -1e9); lie('roofAt', -1e9); lie('kerbAt', 0); lie('gravelAt', 0); lie('waterLevelAt', -1e3); lie('deckUnder', null);
    W.roofTop = () => -1e9;
    // (the trees and walls on the hill are not down here)
    W.trunksNear = (x, z, r, list, tops) => { if (!isIn(x, z)) return own.trunksNear.call(world, x, z, r, list, tops); if (list) list.length = 0; if (tops) tops.length = 0; return list || []; };
    W.solidsNear = (x, z, r, list) => { if (!isIn(x, z)) return own.solidsNear.call(world, x, z, r, list); if (list) list.length = 0; return list || []; };
    return W;
  };
  world.groundAt = function (x, z, y, yAsk) { return y !== undefined && low(x, y, z) ? FLOOR : b.groundAt.call(this, x, z, y, yAsk); };
  world.floorAt = function (x, z, y) { return y !== undefined && low(x, y, z) ? FLOOR : b.floorAt.call(this, x, z, y); };
  world.surfaceAt = function (x, z, y) { return y !== undefined && low(x, y, z) ? SURFACE.PAVED : b.surfaceAt.call(this, x, z, y); };
  world.at = (x, y, z) => (!far(x, z) && y < top && (isIn(x, z) || yard(x, z) === 1) ? (under ||= make()) : b.at ? b.at(x, y, z) : world);
  world.inTunnel = (x, y, z) => low(x, y, z) || (b.inTunnel ? b.inTunnel(x, y, z) : false);
}
