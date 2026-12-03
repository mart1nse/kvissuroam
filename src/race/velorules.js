// The Pirita velodrome's timed lap (Martin, 1 Dec 2026): its rules, shared by the page (src/race/velolap.js) and the
// server (worker/velocheck.js), as the Majoraadi stage's are (raadirules.js).
//
// "blue line is still ok in the inside, but going 1m into the track over the blue line is +2s and going more than that
// is +5. and you should not drive outside of the non penalized area for a very long time to make sure no cutting.
// going over the wall in corners is not penalized but going over the outside line on the straights is penalized
// similarly as inside."
//
//   the line      the wide white finish line on the home straight, in front of the main building (the Maa-amet 10 cm
//                 air photo: 13.45 m past the straight's middle, the way the riders go, anticlockwise). A lap starts
//                 when the car crosses it forwards and ends when it crosses it again with the whole oval driven.
//   inside        the pale blue band is the track: the car's middle over its inner edge (the turf's, the cyan halo)
//                 costs 2 s, more than a metre over it 5 s. One charge an excursion, the deepest it went (a +2 that
//                 goes deeper becomes +5); an excursion ends when the car has been back on the track REARM seconds.
//   outside       the same over the outer edge (the top of the banking, the pink halo) on the straights; over the
//                 top in the bends is free, however far down the bank behind it (FAR_OUT: off the velodrome).
//   too long off  an excursion longer than OFF_LONG seconds cancels the lap (across the turf is no way round).
//   the way round the oval in SECTORS, each touched in turn (not from SECT_DEEP or more into the turf): one missed is a
//                 short cut, two back the wrong way.
// The server judges a record's drive by the same steps, ten places a second, every measure EASE metres in the car's
// favour (a straight line between two places cuts a bend), and the end of an excursion by the same strict measure the
// page has: it never counts more seconds than the page did.

export const VELO_TRACK = 'velo';
// ---- the oval (src/world/tln/velodroom.js draws it from the same figures): u along its long axis, v across, towards
// the main building; the track's inside edge and outside edge (the wall's top) as superellipses (half axes, power)
export const C = [-849.67, -9.96];
export const CS = 0.6917, SN = -0.7222;
export const IN = [58.7, 30.6, 3.26];
export const OUT = [71.8, 40.8, 2.86];
export const toXZ = (u, v) => [C[0] + u * CS - v * SN, C[1] + u * SN + v * CS];
export const toUV = (x, z) => { const dx = x - C[0], dz = z - C[1]; return [dx * CS + dz * SN, -dx * SN + dz * CS]; };
export const se = (t, [a, b, n]) => (Math.abs(Math.cos(t) / a) ** n + Math.abs(Math.sin(t) / b) ** n) ** (-1 / n);

export const FIN_U = 13.45;          // the finish line across the home straight (v > 0); the cars go +u along it
export const STRAIGHT_U = 34;        // |u| under this the outer edge is a straight's (the banking rises past 26 m)
// the inside line: half a metre onto the track from the turf's edge (Martin 1 Dec 2026: "move the penalty for cutting
// the inside velodroom lap start 50cm more from the outside (so more strict in general)"): +2 s from it, +5 s a metre
// further in
export const IN_LINE = 0.5;
export const NEAR_M = 1;             // m over a line that costs PEN_NEAR, past it PEN_FAR
export const PEN_NEAR = 2, PEN_FAR = 5;
export const REARM = 0.5;            // s back on the track before the next excursion is a new one
export const OFF_LONG = 3;           // s off the track (in an excursion) before the lap is cancelled
export const FAR_OUT = 25;           // m past the outer edge: off the velodrome, the lap is cancelled
export const SECTORS = 24;
export const LAP_MIN_MS = 6000;      // the least lap believed (the server; ~11 s is about the best a car can do)
export const SECT_DEEP = 4;          // m into the turf: deeper, a place does not count towards the way round
export const OVAL_R = 6;             // m past the outer edge still "on the velodrome" (invisible to others, hotlap)

// the two edges as rings of points (u, v), driving order irrelevant
const NR = 720;
const ring = (E) => { const a = new Float64Array(NR * 2); for (let k = 0; k < NR; k++) { const t = (k / NR) * Math.PI * 2, r = se(t, E); a[k * 2] = r * Math.cos(t); a[k * 2 + 1] = r * Math.sin(t); } return a; };
const RIN = ring(IN), ROUT = ring(OUT);
function distRing(R, u, v) {
  let best = Infinity;
  for (let k = 0; k < NR; k++) {
    const ax = R[k * 2], ay = R[k * 2 + 1], j = ((k + 1) % NR) * 2, dx = R[j] - ax, dy = R[j + 1] - ay;
    const f = Math.max(0, Math.min(1, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)));
    const ex = u - ax - dx * f, ey = v - ay - dy * f, d = ex * ex + ey * ey;
    if (d < best) best = d;
  }
  return Math.sqrt(best);
}
// the line's ends on the track (v at u = FIN_U on either edge) and the angle the sectors start from
const vAt = (E, u) => E[1] * Math.max(0, 1 - Math.abs(u / E[0]) ** E[2]) ** (1 / E[2]);
export const FIN_V0 = vAt(IN, FIN_U), FIN_V1 = vAt(OUT, FIN_U);
const T_FIN = Math.atan2((FIN_V0 + FIN_V1) / 2, FIN_U);

// Where a place is: depth inside the inside edge (m, > 0 on the turf), past the outer edge (m, > 0 over the top),
// whether that outside is a straight's, u and v, and the sector (0 just past the line, the way the cars go)
export function where(x, z) {
  const [u, v] = toUV(x, z), t = Math.atan2(v, u), r = Math.hypot(u, v);
  const rin = se(t, IN), rout = se(t, OUT);
  const din = r < rin ? distRing(RIN, u, v) : -Math.min(distRing(RIN, u, v), r - rin);
  const dout = r > rout ? distRing(ROUT, u, v) : -Math.min(distRing(ROUT, u, v), rout - r);
  let a = (T_FIN - t) % (Math.PI * 2);
  if (a < 0) a += Math.PI * 2;
  return { u, v, din, dout, straight: Math.abs(u) < STRAIGHT_U, sec: Math.floor((a / (Math.PI * 2)) * SECTORS) % SECTORS };
}
// on the velodrome (the track, the turf inside it, the top of the banking): a car there is a hotlapper to the others
export function onOval(x, z) {
  const [u, v] = toUV(x, z), t = Math.atan2(v, u);
  return Math.hypot(u, v) < se(t, OUT) + OVAL_R;
}
// In front of the two grandstands the outside border lies STAND_ROOM further out (Martin 3 Dec 2026: "be more lax on
// the penalty border on the outside of the track near the spectator stools. add 0,5 m allowed track width in front of
// both grandstands", then "totally 1m, so 0.5 more"): the stands' stretches along u, the side they are on (sign of v), as src/world/tln/velodroom.js
// STANDS has them. The lap's and the race's judges, page and server, all go by depth.
export const STAND_ROOM = 1;
export const STAND_U = [[-1, -38, 41], [1, -26, 31]];
const byStand = (w) => STAND_U.some(([sv, u0, u1]) => Math.sign(w.v) === sv && w.u > u0 && w.u < u1);
// how deep in a penalty zone (m; <= 0 on the track or over the top in a bend)
const depth = (w) => Math.max(w.din + IN_LINE, w.straight ? w.dout - (byStand(w) ? STAND_ROOM : 0) : -Infinity);

export function newLap(ease = 0) {
  return { ease, sec: 0, secs: 1, pen: 0, exc: 0, off: 0, clean: REARM, back: 0 };
}
// One step of a lap: the car now at (x, z), dt seconds after the step before. What happened, or null:
// { pen: seconds just added, total: the lap's penalty seconds } or { cancel: why }.
// (the line itself is looked at by the caller, crossed: the move across u = FIN_U)
export function judgeStep(st, x, z, dt) {
  const w = where(x, z), e = st.ease, d = depth(w);
  if (w.dout > FAR_OUT + e) return { cancel: 'OFF THE VELODROME' };
  let ev = null;
  // the excursion: entered by the eased depth, left only by the strict one (back on the track)
  if (d > e) {
    const zone = d - e > NEAR_M ? 2 : 1;
    if (zone > st.exc) {
      const add = zone === 2 ? (st.exc === 1 ? PEN_FAR - PEN_NEAR : PEN_FAR) : PEN_NEAR;
      st.pen += add; st.exc = zone;
      ev = { pen: add, total: st.pen, zone };
    }
  }
  if (d > 0) {
    st.clean = 0;
    if (st.exc) { st.off += dt; if (st.off > OFF_LONG + (e ? 0.5 : 0)) return { cancel: 'TOO LONG OFF THE TRACK' }; }
  } else {
    st.clean += dt;
    if (st.clean >= REARM) { st.exc = 0; st.off = 0; }
  }
  // the way round: sectors touched on the track, over the top or a little off it, not from deep in the turf
  if (w.din - e <= SECT_DEEP) {
    const k = (w.sec - st.sec + SECTORS) % SECTORS;
    if (k === 1) { st.sec = w.sec; st.secs++; st.back = 0; }
    else if (k >= 2 && k <= SECTORS / 2) return { cancel: 'SHORT CUT' };
    else if (k > SECTORS / 2) { if (SECTORS - k >= 2) return { cancel: 'WRONG WAY' }; }
  }
  return ev;
}
// a move from (ax, az) to (bx, bz) across the line forwards: the share of the move where it crossed, or -1
export function crossed(ax, az, bx, bz, ease = 0) {
  const [ua, va] = toUV(ax, az), [ub, vb] = toUV(bx, bz);
  if (!(ua < FIN_U && ub >= FIN_U)) return -1;
  const f = (FIN_U - ua) / (ub - ua), v = va + (vb - va) * f;
  return v > FIN_V0 - NEAR_M - 1 - ease && v < FIN_V1 + 3 + ease ? f : -1;
}
// The split at half the lap (Martin 1 Dec 2026: "create one split to the velodrome, to exactly to half distance of the
// lap"): the oval is the same turned half round (its edges are), so the point half way round any line round it from
// the finish line is the line's own mirror through the middle: across the back straight at u = -FIN_U, the cars going
// -u there. Its time goes with a lap as `splits: [ms]` under the key SPLIT_KEY.
export const SPLIT_U = -FIN_U, SPLIT_KEY = '50';                 // (the server takes digits and commas: half, 50 %)
export function crossedSplit(ax, az, bx, bz) {
  const [ua, va] = toUV(ax, az), [ub, vb] = toUV(bx, bz);
  if (!(ua > SPLIT_U && ub <= SPLIT_U)) return -1;
  const f = (ua - SPLIT_U) / (ua - ub), v = va + (vb - va) * f;
  return v < -FIN_V0 + NEAR_M + 1 && v > -FIN_V1 - 3 ? f : -1;
}
// the whole oval driven (every sector in turn since the line)
export const lapDone = (st) => st.secs >= SECTORS;
