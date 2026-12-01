// The physics of the Laagri kart centre (src/world/tln/laagrikart.js draws it): the kart track is on the roof of a
// supermarket, 7 m over its car park, and the roof was a car park before it was a track, so the old ramp still runs
// up to it: in under the north tower, up along the north-west wall, onto the deck by the office block. Here: the deck
// and the ramp as slabs a car stands on, the map's block out of their way, the walls along their edges, the tyre
// stacks of the track, the lamp posts and the karts. Kept apart from the drawing so that the test in node
// (tools/laagri-test.mjs) has it without three.js.
//
// The building's own frame: u along its north-east wall from the north tower's corner (to the east-south-east), v
// along the ramp's side (to the south-south-west). The block is 73.4 m by 72 m; sizes from the map's own model of it
// (block 4003: the deck at 49.4 m over the sea, the ramp's lane 7.9 m wide), the track from the air photo.
import { addTyreStacks } from '../../cars/tyrestacks.js';
import { LG_TYRES } from './laagridata.js';

export const DECK = 49.4;
export const SEC = '-20_22', SX0 = -13600, SZ0 = 13280, BASE = 4003;
export const O = [-12987.0, 13418.8], U = [0.7727336, 0.6347305], V = [-U[1], U[0]];
export const at = (u, v) => [O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v];
export const uvOf = (x, z) => [(x - O[0]) * U[0] + (z - O[1]) * U[1], (x - O[0]) * V[0] + (z - O[1]) * V[1]];
export const YAW = Math.atan2(V[0], V[1]);                 // a box turned so that its own x runs along u
export const BW = 73.4, BD = 72.0;                         // the block along u and along v
export const NOTCH = [68.2, 55.1];                         // its south corner is cut out: no block past this u beyond this v
export const MID = at(36, 36);

// the ramp: its lane between the walls, where it leaves the ground and where it is up, the level end by the deck
export const RAMP = { u0: 0.5, u1: 7.4, v0: 1.5, v1: 55.5, end: 62.2, wall: 7.9 };
// the way from the ramp's top onto the deck (along v): past the end of the wall between them, and all along the
// corner of the deck behind the ramp's top (stores stand in that corner today; a car turns there)
export const GATE = [56.4, 71.5];
// the height of the ramp at v: from the ground at its foot up to the deck, eased at both ends
export function rampY(v, foot) {
  const t = Math.max(0, Math.min(1, (v - RAMP.v0) / (RAMP.v1 - RAMP.v0))), a = 0.1;
  const e = t < a ? (t * t) / (2 * a * (1 - a)) : t > 1 - a ? 1 - ((1 - t) * (1 - t)) / (2 * a * (1 - a)) : (t - a / 2) / (1 - a);
  return foot + (DECK - foot) * e;
}

// what stands on the block higher than the deck: [u0, v0, u1, v1, top over the sea]
export const TOWERS = {
  north: [[0, 0, 14.1, 10, 54.3], [0, 10, 8.6, 19.4, 54.3]],
  frame: [[65.1, -0.3, 73.4, 2.2, 54.4]],
  pit: [[66, 37.9, 73.4, 52.2, 51.85], [69.9, 32, 72.4, 37.9, 51.8]],
  south: [[61.5, 63.7, 68.2, 72, 53.4]],
  west: [[-21.4, 58, 0.6, 72.1, 51.2]],
};
// the corner of the deck behind the ramp's top, and what is kept there: a store and a covered heap, [u0, v0, u1, v1, height]
export const CORNER = [0.4, 62.2, 7.9, 72];
export const STORES = [[1.0, 63.2, 3.5, 69.2, 2.6], [4.1, 69.0, 7.2, 71.3, 1.3]];
// the deck's free floor, [u0, v0, u1, v1] pieces: all of it but the towers and a hand's width at the walls
const FREE = [[14.6, 0.5, 64.6, 10.5], [64.6, 2.7, 72.9, 10.5], [9.1, 10.5, 72.9, 19.9], [8.4, 19.9, 72.9, 31.5], [8.4, 31.5, 65.5, 52.7], [8.4, 52.7, 72.9, 54.6],
  [8.4, 54.6, 67.7, 63.2], [8.4, 63.2, 61.0, 71.5],
  [RAMP.u0 + 0.2, -3, RAMP.u1 - 0.2, RAMP.end - 0.2],            // the ramp's lane, from outside the door
  [RAMP.u1 - 0.5, GATE[0], 8.6, GATE[1]], [0.9, RAMP.end - 0.4, RAMP.u1, GATE[1]]];   // the way onto the deck, the corner behind the ramp's top
// the deck's edges that get walls, [[u, v], [u, v]] going round with the deck on the right: the building's outer
// walls (a car on the ground kept out, a car on the deck kept on) and the wall between the ramp and the deck beside it
const EDGES = [[[14.3, 0], [65.1, 0]], [[BW, 2.4], [BW, 37.9]], [[BW, 52.2], [BW, NOTCH[1]]], [[BW, NOTCH[1]], [NOTCH[0], NOTCH[1]]],
  [[NOTCH[0], NOTCH[1]], [NOTCH[0], 63.7]], [[61.5, BD], [0.8, BD]], [[RAMP.wall, 56.2], [RAMP.wall, 19.6]]];

// the lamp posts of the old car park, three rows of three; the footbridge over the track; the karts waiting in the pit
// lane, [u, v, heading as (du, dv)]
export const LAMPS = [25.3, 42.4, 58.9].flatMap((u) => [13.1, 38.4, 63.8].map((v) => [u, v]));
export const BRIDGE = { a: [49.4, 39.6], b: [60.5, 45.0], w: 1.8, y: 2.7, stair: 2.6 };
export const KARTS = [];
for (let j = 0; j < 9; j++) KARTS.push([57.4, 48.6 + j * 1.5, 0, -1]);
for (let j = 0; j < 7; j++) KARTS.push([60.7, 51.4 + j * 1.5, 0, -1]);

const inRect = (r, u, v) => u >= r[0] && u <= r[2] && v >= r[1] && v <= r[3];
// is the deck's floor under (u, v)? (the towers' feet too: a car never gets there, and the wheels at a tower's wall
// have the deck under them)
export const onDeck = (u, v) => (u >= RAMP.wall && u <= BW && v >= 0 && v <= BD && !(u > NOTCH[0] && v > NOTCH[1])) || inRect(CORNER, u, v);
const boxOf = (r, m = 0) => {
  const c = [at(r[0], r[1]), at(r[2], r[1]), at(r[2], r[3]), at(r[0], r[3])];
  return { x0: Math.min(...c.map((p) => p[0])) - m, x1: Math.max(...c.map((p) => p[0])) + m, z0: Math.min(...c.map((p) => p[1])) - m, z1: Math.max(...c.map((p) => p[1])) + m };
};

// the stacks in the map's metres: [x, z, colour]
export const TYRES = [];
for (let k = 0; k < LG_TYRES.length; k += 3) { const [x, z] = at(LG_TYRES[k] / 100, LG_TYRES[k + 1] / 100); TYRES.push([x, z, LG_TYRES[k + 2]]); }
export const PILE_R = 0.31;

export function laagriDeck(world) {
  // ---- the tyres: on the deck, their edges under the wheels through the deck's own height
  const stacks = addTyreStacks(world, TYRES.map(([x, z]) => [x, z, PILE_R]), { deck: DECK });
  // ---- the slabs: the deck, the ramp, the towers' tops
  world.addSlab({ ...boxOf([0, 0, BW, BD], 1), at: (x, z) => { const [u, v] = uvOf(x, z); return onDeck(u, v) ? DECK + stacks.bump.at(x, z) : -Infinity; } });
  let foot = null;
  const footY = () => {
    if (foot === null) { const [x, z] = at((RAMP.u0 + RAMP.u1) / 2, RAMP.v0); if (!world.ready(x, z)) return null; foot = world.heightAt(x, z); }
    return foot;
  };
  world.addSlab({
    ...boxOf([RAMP.u0 - 0.4, RAMP.v0, RAMP.wall + 0.6, RAMP.end + 0.3], 1),
    at(x, z) {
      const [u, v] = uvOf(x, z);
      if (u < RAMP.u0 - 0.4 || v < RAMP.v0 || v > RAMP.end + 0.3 || u > (v > GATE[0] - 0.4 && v < GATE[1] + 0.4 ? RAMP.wall + 0.6 : RAMP.u1 + 0.4)) return -Infinity;
      const f = footY();
      return f === null ? -Infinity : rampY(v, f);
    },
  });
  for (const list of Object.values(TOWERS)) for (const r of list) world.addSlab({ ...boxOf(r, 1), at: (x, z) => { const [u, v] = uvOf(x, z); return inRect(r, u, v) ? r[4] : -Infinity; } });
  // ---- the map's own block out of the way: its walls freed over the deck and the ramp, its roofs dropped, so that
  // the slabs and the walls laid here are what a car meets
  world.addFree(FREE.map(([u0, v0, u1, v1]) => { const [x, z] = at((u0 + u1) / 2, (v0 + v1) / 2); return { x, z, yaw: YAW, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }; }));
  world.dropRoofs?.([{ base: BASE, ...boxOf([-22, -1, BW + 1, BD + 1], 2) }]);
  // ---- what stands on the deck: the lamp posts, the bridge's legs, the karts
  const solids = LAMPS.map(([u, v]) => { const [x, z] = at(u, v); return { x, z, yaw: 0, hx: 0.14, hz: 0.14 }; });
  for (const b of bridgeStairs()) solids.push(b);
  for (const [u, v] of KARTS) { const [x, z] = at(u, v); solids.push({ x, z, yaw: YAW, hx: 0.6, hz: 0.8 }); }
  for (const [u0, v0, u1, v1] of STORES) { const [x, z] = at((u0 + u1) / 2, (v0 + v1) / 2); solids.push({ x, z, yaw: YAW, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }); }
  world.addSolids(solids);

  // ---- the walls along the edges, laid once the ground at the ramp's foot is known
  let ledged = false;
  function ledges() {
    const f = footY();
    if (f === null) return;
    ledged = true;
    const keepOut = [], keepOn = [];
    // one-sided walls (src/world/data.js ledgePush: a car is put back out along n), the box's back face on the line
    // a..b and the box on n's side of it: a car behind the line is never pushed by it
    const wall = (to, a, b, n, top, low = -Infinity) => {
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 0.2) return;
      to.push({ x: (a[0] + b[0]) / 2 + n[0] * 0.3, z: (a[1] + b[1]) / 2 + n[1] * 0.3, yaw: Math.atan2(-n[0], -n[1]), hx: len / 2, hz: 0.3, top, low });
    };
    // (a direction of the building's frame in the map's)
    const mapN = (n) => [U[0] * n[0] + V[0] * n[1], U[1] * n[0] + V[1] * n[1]];
    const cut = (a, b, fn) => {
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(len / 6));
      for (let k = 0; k < n; k++) fn([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n], [a[0] + ((b[0] - a[0]) * (k + 1)) / n, a[1] + ((b[1] - a[1]) * (k + 1)) / n]);
    };
    for (const [a, b] of EDGES) {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), inn = mapN([-(b[1] - a[1]) / l, (b[0] - a[0]) / l]), out = [-inn[0], -inn[1]];
      cut(a, b, (p, q) => {
        const P = at(p[0], p[1]), Q = at(q[0], q[1]);
        wall(keepOut, P, Q, out, DECK + 1.1);
        wall(keepOn, P, Q, inn, DECK + 1.1, DECK - 1.2);
      });
    }
    // the ramp's outer side: a car beside the building kept out of it, a car on the ramp kept on it
    cut([RAMP.u0 - 0.3, -0.2], [RAMP.u0 - 0.3, 58], (p, q) => {
      const P = at(p[0], p[1]), Q = at(q[0], q[1]), y0 = rampY(p[1], f), y1 = rampY(q[1], f);
      wall(keepOut, P, Q, mapN([-1, 0]), Math.max(y0, y1) + 1.1);
      wall(keepOn, P, Q, mapN([1, 0]), Math.max(y0, y1) + 1.2, Math.min(y0, y1) - 0.6);
    });
    // (the first wall that touches a car is the one it feels: the ones keeping cars out come first)
    world.addLedges(keepOut.concat(keepOn));
  }

  return {
    stacks,
    footY,
    get ledged() { return ledged; },
    update(car) { if (!ledged && car && Math.hypot(car.x - MID[0], car.z - MID[1]) < 900) ledges(); },
  };
}

// the footbridge's stairs, one at each end of its span: boxes a car does not get through (the span itself is over the cars)
export function bridgeStairs() {
  const { a, b, w, stair } = BRIDGE, l = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
  const A = at(a[0], a[1]), B = at(b[0], b[1]), yaw = Math.atan2(-(B[1] - A[1]), B[0] - A[0]);
  return [stair / 2, l - stair / 2].map((s) => { const [x, z] = at(a[0] + d[0] * s, a[1] + d[1] * s); return { x, z, yaw, hx: stair / 2, hz: w / 2 }; });
}
