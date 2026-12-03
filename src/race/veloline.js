// The Pirita velodrome as a race course (Martin 3 Dec 2026: "pivot to velodrome racing in tallinn ... the cars would be
// put onto the start line and it would be a 5 lap race"). Shared by the page (src/race/racemode.js, the grid and the
// live order) and the server (worker/velofollow.js, which follows each racer round it).
//
// The course's middle line: half way across the track (between its inside edge and the top of the banking, the two
// superellipses of src/race/velorules.js) all round, in the way the cars go, starting at the finish line. s is the
// distance along it from the line (0 .. LEN), lat the distance to the right of it, looking the way the cars go.
import { C, CS, SN, IN, OUT, se, toUV, FIN_U, FIN_V0, FIN_V1 } from './velorules.js';

// What a velodrome race is (Martin 3 Dec 2026: "5 laps", "max race time needs to come down from 7min to 3 min")
export const VELO_RACE = {
  trk: 'velo',
  laps: 5,
  maxMs: 3 * 60000,        // the race closes this long after the lights
  lateMs: 20000,           // a late joiner may come in up to this long after the lights (a lap is 14 to 20 s)
  stillMs: 20000,          // standing still this long after one's lights: out
  idleMs: 30000,           // getting on with nothing this long once the winner is through: out
  minMs: 35000,            // no race of five laps is quicker (the best lap is about 11 s, from a standing start)
};

const M = 1440;
const T_FIN = Math.atan2((FIN_V0 + FIN_V1) / 2, FIN_U);
// the middle line's points (x, z), in the way the cars go (the angle falls), and the distance along it to each
const PX = new Float64Array(M), PZ = new Float64Array(M), PS = new Float64Array(M + 1), HW = new Float64Array(M);
for (let k = 0; k < M; k++) {
  const t = T_FIN - (k / M) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT), r = (ri + ro) / 2;
  const u = r * Math.cos(t), v = r * Math.sin(t);
  PX[k] = C[0] + u * CS - v * SN; PZ[k] = C[1] + u * SN + v * CS;
  HW[k] = (ro - ri) / 2;
}
for (let k = 0; k < M; k++) { const j = (k + 1) % M; PS[k + 1] = PS[k] + Math.hypot(PX[j] - PX[k], PZ[j] - PZ[k]); }
export const LEN = PS[M];

// The place s metres along the middle line (any s: it wraps), lat to the right of it: { x, z, yaw, hw }
// (yaw as the game's: forward = (sin yaw, -cos yaw))
export function at(s, lat = 0) {
  let q = s % LEN;
  if (q < 0) q += LEN;
  let lo = 0, hi = M;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (PS[m] <= q) lo = m; else hi = m; }
  const k = lo, j = (k + 1) % M, f = (q - PS[k]) / (PS[k + 1] - PS[k] || 1);
  const dx = PX[j] - PX[k], dz = PZ[j] - PZ[k], L = Math.hypot(dx, dz) || 1, fx = dx / L, fz = dz / L;
  // (right of the way: forward (fx, fz) turned a quarter, as the car's own right is)
  const rx = -fz, rz = fx;
  return { x: PX[k] + dx * f + rx * lat, z: PZ[k] + dz * f + rz * lat, yaw: Math.atan2(fx, -fz), hw: HW[k] + (HW[j] - HW[k]) * f };
}

// Where (x, z) is on the course: s along the middle line (0 .. LEN), lat right of it
export function nearest(x, z) {
  const [u, v] = toUV(x, z);
  let a = (T_FIN - Math.atan2(v, u)) % (Math.PI * 2);
  if (a < 0) a += Math.PI * 2;
  const k0 = Math.round((a / (Math.PI * 2)) * M);
  let best = Infinity, bk = 0, bf = 0;
  for (let d = -24; d <= 24; d++) {
    const k = (((k0 + d) % M) + M) % M, j = (k + 1) % M;
    const dx = PX[j] - PX[k], dz = PZ[j] - PZ[k], L2 = dx * dx + dz * dz || 1;
    const f = Math.max(0, Math.min(1, ((x - PX[k]) * dx + (z - PZ[k]) * dz) / L2));
    const ex = x - PX[k] - dx * f, ez = z - PZ[k] - dz * f, e = ex * ex + ez * ez;
    if (e < best) { best = e; bk = k; bf = f; }
  }
  const j = (bk + 1) % M, dx = PX[j] - PX[bk], dz = PZ[j] - PZ[bk], L = Math.hypot(dx, dz) || 1;
  const s = PS[bk] + (PS[bk + 1] - PS[bk]) * bf;
  const lat = ((x - PX[bk]) * -dz + (z - PZ[bk]) * dx) / L;
  return { s, lat };
}

// the way along the course from s0 to s1, the short way round (m, + forwards)
export const ahead = (s0, s1) => { let d = (s1 - s0) % LEN; if (d > LEN / 2) d -= LEN; if (d < -LEN / 2) d += LEN; return d; };
