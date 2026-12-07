// The Audru rallycross lap's rules (Pärnu, ?audru=1; Martin 7 Dec 2026: "red is then the timing / finish line"). The
// course is src/race/audrurx.json (tools/race/audru-rx.py: his painted borders): a middle line 1 m a point in driving
// order, point 0 on the finish line, and the left and right borders beside each point.
// A lap runs from the line round to the line; its way round is counted in SECTORS, each reached in turn on the course
// or a little off it. Off the course (the car's middle past a border by more than OUT_ROOM) for OFF_LONG seconds, or
// FAR_OUT metres away, or a sector skipped, and the lap is cancelled. No penalty seconds.
import RX from './audrurx.json';

export const RX_TRACK = 'rx';
export const P = RX.pts, N = P.length;
export const LEN = N;                      // m (1 m a point)
export const SECTORS = Math.round(N / 25);
export const OUT_ROOM = 1.0;               // m past a border still on the course
export const OFF_LONG = 3;                 // s off the course before the lap is cancelled
export const FAR_OUT = 20;                 // m past a border: away from the course, the lap is cancelled
export const LAP_MIN_MS = 30000;           // the least lap believed (~1060 m; about 45 s is quick)
export const SPLIT_KEY = '50';
const wrap = (i) => ((i % N) + N) % N;
// each point's way to the left (NX, NZ) and its borders' distances (WL to the left, WR to the right)
export const NX = new Float32Array(N), NZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
for (let i = 0; i < N; i++) {
  const a = P[wrap(i - 1)], b = P[wrap(i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l;
  WL[i] = Math.hypot(RX.L[i][0] - P[i][0], RX.L[i][1] - P[i][1]);
  WR[i] = Math.hypot(RX.R[i][0] - P[i][0], RX.R[i][1] - P[i][1]);
}
// the course's box (with room): nothing to look at outside it
let bx0 = Infinity, bz0 = Infinity, bx1 = -Infinity, bz1 = -Infinity;
for (const q of [...RX.L, ...RX.R]) { bx0 = Math.min(bx0, q[0]); bx1 = Math.max(bx1, q[0]); bz0 = Math.min(bz0, q[1]); bz1 = Math.max(bz1, q[1]); }
export const BOX = [bx0 - 60, bz0 - 60, bx1 + 60, bz1 + 60];
export const inBox = (x, z, m = 0) => x > BOX[0] - m && x < BOX[2] + m && z > BOX[1] - m && z < BOX[3] + m;

// Where a place is on the course: the nearest middle point (near `hint` when given, its last), how far to the left
// of it (off, m), how far past the nearer border (out, m; <= 0 inside) and the sector
export function where(x, z, hint = -1) {
  let best = Infinity, bi = 0;
  const look = (i) => { const dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } };
  if (hint >= 0) for (let k = -40; k <= 40; k++) look(wrap(hint + k));
  if (hint < 0 || best > 30 * 30) for (let i = 0; i < N; i++) look(i);
  const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
  const out = off >= 0 ? off - WL[bi] : -off - WR[bi];
  return { i: bi, off, out, d: Math.sqrt(best), sec: Math.floor((bi / N) * SECTORS) % SECTORS };
}
// on the course or just beside it (the panel shows, the others pass through)
export function onCourse(x, z, hint = -1) {
  if (!inBox(x, z)) return false;
  return where(x, z, hint).out < 6;
}
// on the start corridor (from the paddock to where it opens onto the circuit; its left side ends sooner, at that mouth):
// the panel shows there too, and the circuit's cones stay off it
const CP = [...RX.corridor.L, ...RX.corridor.R.slice().reverse()];
export function inCorridor(x, z) {
  let inside = false;
  for (let i = 0, j = CP.length - 1; i < CP.length; j = i++) {
    const [xi, zi] = CP[i], [xj, zj] = CP[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}
export function newLap() { return { i: -1, sec: 0, secs: 1, pen: 0, exc: 0, off: 0 }; }
// one step of a lap: the car now at (x, z), dt s after the step before; null or { cancel: why }
export function judgeStep(st, x, z, dt) {
  const w = where(x, z, st.i);
  st.i = w.i;
  if (w.out > FAR_OUT) return { cancel: 'OFF THE TRACK' };
  if (w.out > OUT_ROOM) { st.exc = 1; st.off += dt; if (st.off > OFF_LONG) return { cancel: 'TOO LONG OFF THE TRACK' }; }
  else { st.exc = 0; st.off = 0; }
  if (w.out < 6) {
    const k = (w.sec - st.sec + SECTORS) % SECTORS;
    if (k === 1) { st.sec = w.sec; st.secs++; }
    else if (k >= 2 && k <= SECTORS / 2) return { cancel: 'SHORT CUT' };
    else if (k > SECTORS / 2 && SECTORS - k >= 2) return { cancel: 'WRONG WAY' };
  }
  return null;
}
// a line across the course at point i, from the left border to the right (a little past each)
function across(i, room = 1) {
  return [P[i][0] + NX[i] * (WL[i] + room), P[i][1] + NZ[i] * (WL[i] + room), P[i][0] - NX[i] * (WR[i] + room), P[i][1] - NZ[i] * (WR[i] + room)];
}
// a move from a to b over the segment c-d with c-d's left (its normal) towards a: the share of a-b where it crossed, or -1
function cross(ax, az, bx, bz, [cx, cz, dx, dz], tx, tz) {
  const ex = bx - ax, ez = bz - az, fx = dx - cx, fz = dz - cz, den = ex * fz - ez * fx;
  if (Math.abs(den) < 1e-9) return -1;
  const t = ((cx - ax) * fz - (cz - az) * fx) / den, u = ((cx - ax) * ez - (cz - az) * ex) / den;
  if (t < 0 || t > 1 || u < 0 || u > 1) return -1;
  return ex * tx + ez * tz > 0 ? t : -1;          // (forwards only)
}
const FIN = across(0), TX0 = -NZ[0], TZ0 = NX[0];     // (the way the course goes at the line: the left turned back)
const HALF = Math.round(N / 2), MID = across(HALF), TXM = -NZ[HALF], TZM = NX[HALF];
export const FINISH = FIN;
export function crossed(ax, az, bx, bz) { return cross(ax, az, bx, bz, FIN, TX0, TZ0); }
export function crossedSplit(ax, az, bx, bz) { return cross(ax, az, bx, bz, MID, TXM, TZM); }
export const lapDone = (st) => st.secs >= SECTORS - 1;
// the start corridor's spawn: on its painted line, facing along it (the corridor runs east to the circuit)
export function spawnPose() {
  const C = RX.corridor.pts, i = RX.corridor.spawn, a = C[i], b = C[Math.min(i + 3, C.length - 1)];
  return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };      // (yaw as main.js has it: atan2(forward x, -forward z))
}
