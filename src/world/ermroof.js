// The ERM's roof as a shape on the map, and the rules a jump off it is judged by (Martin, 30 Nov 2026: the jump's
// distance after a launch off the roof, then its own board of the longest, with a replay of each). Shared by the
// hall (src/world/erm.js), the page's jump meter (src/world/ermjump.js) and the server (worker/index.js), so all
// three see the same roof. Plain sums, no imports: the server takes it as it is.

// the hall: s along it from its middle (east), v across (+ = south side)
const O = [2738.89, 1050.59], L = Math.hypot(0.9007143, -0.43441195);
export const ERM_U = [0.9007143 / L, -0.43441195 / L];
export const ERM_V = [-ERM_U[1], ERM_U[0]];
export const ermAt = (s, v) => [O[0] + ERM_U[0] * s + ERM_V[0] * v, O[1] + ERM_U[1] * s + ERM_V[1] * v];
export const ermSv = (x, z) => [(x - O[0]) * ERM_U[0] + (z - O[1]) * ERM_U[1], (x - O[0]) * ERM_V[0] + (z - O[1]) * ERM_V[1]];
export const ERM_O = O;

export const S0 = -169, SM = 170, SE = 250, V0 = -38.6, V1 = 39.4;   // roof: west edge, end of the main roof, the plates' foot
export const SLOT = { s: 124, v0: -11, v1: 13 };                       // the open court between the east wings
export const ROOF = (s) => 37.3 - 0.0309 * (s + 165);                  // the main roof's top, metres above the map's zero

// (s, v) over the roof (the main roof or the plates down to the runway), not over the court between the wings
export const overRoof = (s, v) => s >= S0 && s <= SE && v >= V0 && v <= V1 && !(s > SLOT.s && v > SLOT.v0 && v < SLOT.v1);

// ---- the board of jumps (worker/index.js `jumps`; the page's panel by the roof and the ERM JUMP tab on LAP TIMES)
export const JUMP_TRACK = 'ermjump';
export const JUMP_DROP = 4;          // m: a jump comes down at least this far below where it left the roof
export const JUMP_AIR = 0.4;         // s: and is in the air at least this long
export const JUMP_BEFORE = 3;        // s of the run-up kept in a jump's replay
// s after the landing kept in it (Martin 30 Nov 2026: "the erm jump replays can go on for 20 seconds from the current
// end. usually there is some jumping and flying right after"; it was 1.5 s). The page ends it sooner when the car has
// stood still a while, is put somewhere else or a frame came late (src/world/ermjump.js)
export const JUMP_AFTER = 21.5;
// the most samples a jump's replay may have (10 a second): the run-up, the longest flight the rules take and the
// time after (3 + 5.1 + 21.5 s), with room; about 5 KB packed (a real one of 185 samples: 2.5 KB)
export const JUMP_SAMPLES = 320;
export const JUMP_TOP = 20;          // players on the board (one line each, their longest)
export const G = 9.81;

// Why a jump is not taken ('' when it is), from its replay's places, 10 a second (xs, zs, ys: the car's middle at
// its wheels' bottom, src/net/multiplayer.js poseNow) and what the page says of it: m (metres along the ground),
// air (s), drop (m), the car's top speed (km/h), and which samples are the take-off (i0: the last on the roof) and
// the landing (i1: the first down). The replay holds the run-up on the roof, the flight and the landing.
// fl: each sample's flags (src/net/multiplayer.js poseNow), when the car has thrusters: a Rocket's BOOST (128) from the
// take-off to the landing is refused (Martin 1 Dec 2026, "enable tesla here": on the board by its motors and its leap)
export function jumpRefused({ m, air, drop, top, i0, i1 }, xs, zs, ys, fl = null) {
  const n = xs.length;
  if (!(m > 0 && m < 400 && air > 0 && air < 30 && drop > 0 && drop < 60)) return 'figures';
  if (!(n >= 6 && n <= JUMP_SAMPLES && Number.isInteger(i0) && Number.isInteger(i1) && i0 >= 0 && i1 > i0 && i1 < n)) return 'samples';
  if (air < JUMP_AIR || drop < JUMP_DROP) return 'small';
  // nothing moves faster than the car can go (with room for the slope's pull and a sample's rounding)
  const vmax = (top || 330) / 3.6 * 1.15 + 6;
  const step = (i) => (i > 0 ? Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) : 0);
  for (let i = 1; i < n; i++) if (step(i) > vmax * 0.1 + 1) return 'speed';
  // the take-off: over the roof, at its height (the plates down to the runway: over them)
  const [s0, v0] = ermSv(xs[i0], zs[i0]);
  if (!overRoof(s0, v0) || (s0 <= SM && Math.abs(ys[i0] - ROOF(s0)) > 2)) return 'roof';
  // the landing: the drop it says, the time it says
  if (Math.abs(ys[i0] - ys[i1] - drop) > 2) return 'landing';
  if (Math.abs((i1 - i0) * 0.1 - air) > 0.3) return 'air';
  const tFall = Math.sqrt(2 * drop / G);
  if (air < tFall * 0.85 - 0.15 || air > tFall + 1.6) return 'air';
  // in the air: nothing pushes it on (no thrusters: the samples are at their exact moments, so a steady flight's
  // steps along the ground only shrink, with the air's drag), and it rises no more than a kick off a skylight gives
  for (let i = i0 + 3; i < i1; i++) if (step(i) > step(i - 1) + 0.06) return 'push';
  for (let i = i0 + 1; i < i1; i++) if (ys[i] > ys[i0] + 3) return 'rise';
  if (fl) for (let i = i0; i <= i1; i++) if (fl[i] & 128) return 'thrust';
  // the distance
  // (the take-off is after sample i0 and the landing before i1, so the jump is no longer than the line between them)
  if (m > Math.hypot(xs[i1] - xs[i0], zs[i1] - zs[i0]) + 1.5) return 'distance';
  if (m / air > vmax) return 'speed';
  return '';
}
