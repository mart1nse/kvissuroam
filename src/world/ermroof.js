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
// A Rocket's flight on THRUST or FLIP is longer (Martin 2 Dec 2026, "let erm jump use thrust and jump aswell"): room
// for the longest flight the rules take with thrusters too, up to the end of air < JUMP_AIR_MAX, about 15 KB at most
// (560 for air < 30 s until 20 Dec 2026)
export const JUMP_AIR_MAX = 60;      // s in the air at most (30 until Martin 20 Dec 2026: "make the height part even more higher")
export const JUMP_SAMPLES = 900;
export const JUMP_TOP = 20;          // players on the board (one line each, their longest)
export const G = 9.81;
// the fastest a car goes, for the board's rules: its top speed, a Rocket's with THRUST held
export const jumpTopSpeed = (spec) => Math.max(spec?.ref?.top || 330, spec?.thrusters ? spec.thrustTopNoFans || spec.thrustTop || 0 : 0);
// the longest jump the figures take: 400 m for a car on its wheels (the best real ones are under 90), and far more for
// a Rocket (Martin 5 Dec 2026, "Somebody said they got over 400m and record is 399. Allow for Tesla physics": a FLIP
// off the roof's edge at 400 km/h flies on at that speed through the lift, the fall and the let-down, 700 m and more;
// the server refused dozens of them, 400 to 713 m, on 5 Dec alone). What holds a Rocket's distance is the rest of the rules: no
// step faster than its THRUST top speed, the distance no longer than the line between the samples either side, nor
// than that speed for the time in the air
// (a Rocket's 2500 until 20 Dec 2026, when the board's top was 2432 m and he asked "is there a length limit?")
const JUMP_MAX = 400, JUMP_MAX_THR = 6000;

// Why a jump is not taken ('' when it is), from its replay's places, 10 a second (xs, zs, ys: the car's middle at
// its wheels' bottom, src/net/multiplayer.js poseNow) and what the page says of it: m (metres along the ground),
// air (s), drop (m), the car's top speed (km/h), and which samples are the take-off (i0: the last on the roof) and
// the landing (i1: the first down). The replay holds the run-up on the roof, the flight and the landing.
// thr: the car has thrusters (a Rocket): its BOOST and its FLIP in the air are taken (Martin 2 Dec 2026, "let erm jump use
// thrust and jump aswell"; from 1 Dec until then they were refused), so its flight may be pushed on, rise, and last
// longer than a fall; what is held is the car's top speed with THRUST, the roof, the drop and the distance.
// lx, lz: where it came down (the first touch, between samples i1 - 1 and i1), when the page says so.
// bn: how often it bounced on the way (Martin 10 Dec 2026, "lets add bounce option": a car thrown up again by the ground,
// the bank west of Raadi, flies on, src/world/ermjump.js; and since 12 Dec one that only brushed a lip and flew on over
// the drop behind it): such a flight rises again and lasts longer than a fall, so the plain fall's checks (no push,
// the time, the rise) are not held to it; its speed, the roof, the drop and the distance are
export const RISE_BOUNCE = 1000;     // m: the highest a bounced flight is taken to go over its take-off
// (450 for an hour on 20 Dec 2026, then Martin: "can you perhaps make the height part even more higher?")
// (300 until 20 Dec 2026: Zuzapuza's 2370.6 m and pedepie's 1473.2 m that day were refused 'rise' at 323 and 303 m. Both
// a Rocket at some 100 m/s meeting the bank west of Raadi square on, thrown up at 80 m/s with its speed along the ground
// kept, then a plain fall; the board's top ten are the same throw, up 95 to 273 m. At the Rocket's top, 405 km/h, the
// same throw is some 90 m/s up from the pit 25 m under the roof: about 390 m over the take-off)
// A Rocket thrown up by a skylight on the roof (Martin 13 Dec 2026, "Count them from now on"): flat out up the plates
// from the runway, 290 to 380 km/h, it meets a skylight's step on the roof's east part (src/world/erm.js SKY) and is
// thrown 25 to 155 m up with its speed kept, flies the whole roof and comes down 400 to 1100 m on; the take-off is the
// skylight. Until then a Rocket that had not bounced was taken to rise 15 m (a FLIP's lift is 8 m and more) and such
// a jump was refused 'rise', 36 of them in three days, while the same jump that touched and flew on was taken as
// bounced. A Rocket's flight is held to the bounced one's height whether it bounced or not; a car without thrusters
// to 3 m as before
// Where a jump may begin to climb (Martin 15 Dec 2026, of HaisuloomOnTop's 2125 m, thrown up by the skylight at s 117
// halfway along the roof: "you can still drive as slowly and from whatever point you want, but you need to start upward
// momentum no earlier than lets say 75m"): over the roof more than JUMP_LAUNCH metres before its west edge, a flight
// stays within JUMP_LIFT of the roof's top (a skylight's step and a hop off it, a nose brushing up); higher there, it was
// launched too early and does not count ('early'). Off the roof's last 75 m, or past its edge, it may climb as before
export const JUMP_LAUNCH = 75, JUMP_LIFT = 4;
export const launchedEarly = (s, v, y) => overRoof(s, v) && s > S0 + JUMP_LAUNCH && y > ROOF(s) + JUMP_LIFT;
export function jumpRefused({ m, air, drop, top, i0, i1, lx = null, lz = null, bn = 0 }, xs, zs, ys, thr = false) {
  if (!(Number.isInteger(bn) && bn >= 0 && bn <= 50)) return 'figures';
  const n = xs.length;
  if (!(m > 0 && m < (thr ? JUMP_MAX_THR : JUMP_MAX) && air > 0 && air < JUMP_AIR_MAX && drop > 0 && drop < 60)) return 'figures';
  if (!(n >= 6 && n <= JUMP_SAMPLES && Number.isInteger(i0) && Number.isInteger(i1) && i0 >= 0 && i1 > i0 && i1 < n)) return 'samples';
  if (air < JUMP_AIR || drop < JUMP_DROP) return 'small';
  // nothing moves faster than the car can go (with room for the slope's pull and a sample's rounding)
  const vmax = (top || 330) / 3.6 * 1.15 + 6;
  const step = (i) => (i > 0 ? Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) : 0);
  for (let i = 1; i < n; i++) if (step(i) > vmax * 0.1 + 1) return 'speed';
  // the take-off: over the roof, at its height (the plates down to the runway: over them)
  const [s0, v0] = ermSv(xs[i0], zs[i0]);
  if (!overRoof(s0, v0) || (s0 <= SM && Math.abs(ys[i0] - ROOF(s0)) > 2)) return 'roof';
  // the landing: the drop it says, the time it says. The touch is between samples i1 - 1 and i1, so the height it came
  // down at is between theirs, give or take 2 m (Martin 6 Dec 2026, "why elvajonn 650m erm jump did not appear on
  // board": a Rocket skimming low at 380 km/h touches the foot of the bank west of Raadi and is 3 m up it by the next
  // sample; held to sample i1 alone, ten Rocket jumps of 620 to 655 m were refused 'landing' that day)
  const yl = ys[i0] - drop;
  if (yl < Math.min(ys[i1 - 1], ys[i1]) - 2 || yl > Math.max(ys[i1 - 1], ys[i1]) + 2) return 'landing';
  if (Math.abs((i1 - i0) * 0.1 - air) > 0.3) return 'air';
  const tFall = Math.sqrt(2 * drop / G);
  if (air < tFall * 0.85 - 0.15 || (!thr && !bn && air > tFall + 1.6)) return 'air';
  // in the air: nothing pushes it on (no thrusters: the samples are at their exact moments, so a steady flight's
  // steps along the ground only shrink, with the air's drag), and it rises no more than a kick off a skylight gives
  // a car on its wheels (a Rocket: see RISE_BOUNCE)
  if (!thr && !bn) for (let i = i0 + 3; i < i1; i++) if (step(i) > step(i - 1) + 0.06) return 'push';
  for (let i = i0 + 1; i < i1; i++) if (ys[i] > ys[i0] + (bn || thr ? RISE_BOUNCE : 3)) return 'rise';
  for (let i = i0 + 1; i < i1; i++) { const [s, v] = ermSv(xs[i], zs[i]); if (launchedEarly(s, v, ys[i])) return 'early'; }
  // (the spot it came down on: between the sample before the touch and the one after, so no further from either than
  // the car goes in a sample there. Until 12 Dec 2026 it had to lie on the line between the two, give or take 2 m: a
  // car that came down into a tree or a wall is stopped there and lies a metre or two back from it by the next sample,
  // the spot beyond both, and such jumps were refused, 760 and 374 m on 11 and 12 Dec)
  const reach = Math.max(step(i1 - 1), step(i1)) + 2;
  if (lx !== null || lz !== null) {
    if (!(Number.isFinite(lx) && Number.isFinite(lz))) return 'spot';
    if (Math.hypot(lx - xs[i1 - 1], lz - zs[i1 - 1]) > reach || Math.hypot(lx - xs[i1], lz - zs[i1]) > reach) return 'spot';
  }
  // the distance
  // (the take-off is after sample i0 and the landing before i1, so the jump is no longer than the line between them;
  // or, stopped dead where it came down, than the line to the sample before and what the car went in a sample then)
  if (m > Math.max(Math.hypot(xs[i1] - xs[i0], zs[i1] - zs[i0]), Math.hypot(xs[i1 - 1] - xs[i0], zs[i1 - 1] - zs[i0]) + step(i1 - 1)) + 1.5) return 'distance';
  if (m / air > vmax) return 'speed';
  return '';
}

// Where a jump kept before its spot was sent came down (the board's longest gets a mark on the ground there, Martin
// 2 Dec 2026): the take-off is the last sample on the roof before the car is JUMP_DROP below it, the landing air
// seconds after it (half a sample on: the take-off is between two). Null when the replay shows no such take-off.
export function jumpSpotGuess(xs, zs, ys, air) {
  let on = -1, i0 = -1;
  for (let i = 0; i < xs.length && i0 < 0; i++) {
    const [s, v] = ermSv(xs[i], zs[i]);
    if (overRoof(s, v) && (s > SM || Math.abs(ys[i] - ROOF(s)) <= 2)) on = i;
    else if (on >= 0 && ys[i] < ys[on] - JUMP_DROP) i0 = on;
  }
  if (i0 < 0) return null;
  const f = Math.min(xs.length - 1, i0 + air * 10 + 0.5), a = Math.floor(f), b = Math.min(xs.length - 1, a + 1), u = f - a;
  return [xs[a] + (xs[b] - xs[a]) * u, zs[a] + (zs[b] - zs[a]) * u];
}
