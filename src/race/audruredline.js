// Martin's red line at Audru (Pärnu; 9 Dec 2026, a screenshot with a red line drawn on it: "2s penalty for crossing this
// line from either side both in circuit and cross"): on the grass between the circuit and the old asphalt road beside it,
// on the circuit's right as a lap goes, from where that road straightens out of its bend (lap point ~1106) to where it
// comes in to meet the circuit (~1154). The road's near edge is 14 to 15.5 m from the lap's line; the line 13.6 m from it,
// just short of the road (14.4 m at its first point, where the road comes in from its bend).
//
// Crossing it either way costs RED_PEN seconds, once a lap, on the circuit's laps and races (race.js; the server's count of
// a lap or a race, audrucuts.js cutPenIn) and on the rallycross's laps (rxrules.js judgeStep, page and server). The
// server's count takes the car `ease` metres past it on the far side before it counts (its places are 0.1 s apart and a
// little in the car's favour), so it never charges what the page did not.
export const RED_PEN = 2;
export const RED_LINE = [[54.16, -107.54], [48.51, -101.82], [42.31, -96.7], [36.1, -91.52], [29.99, -86.4], [23.88, -81.31], [17.71, -76.19], [11.59, -71.1], [5.41, -65.97], [-0.75, -60.86], [-6.89, -55.77], [-13.03, -50.71], [-19.18, -45.67]];
const L = RED_LINE, n = L.length;
let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
for (const [x, z] of L) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
const PAD = 25;
const nearBox = (x, z) => x > x0 - PAD && x < x1 + PAD && z > z0 - PAD && z < z1 + PAD;

// a move from a to b over the line: true
export function redCross(ax, az, bx, bz) {
  if (!nearBox(ax, az) && !nearBox(bx, bz)) return false;
  const ex = bx - ax, ez = bz - az;
  for (let k = 0; k + 1 < n; k++) {
    const [cx, cz] = L[k], fx = L[k + 1][0] - cx, fz = L[k + 1][1] - cz, den = ex * fz - ez * fx;
    if (Math.abs(den) < 1e-12) continue;
    const t = ((cx - ax) * fz - (cz - az) * fx) / den, u = ((cx - ax) * ez - (cz - az) * ex) / den;
    if (t >= 0 && t <= 1 && u >= 0 && u <= 1) return true;
  }
  return false;
}
// how far from the line a place is, signed (+ on the road's side), against the nearest of its pieces; 0 far from it
export function redSide(x, z) {
  if (!nearBox(x, z)) return 0;
  let best = Infinity, s = 0;
  for (let k = 0; k + 1 < n; k++) {
    const [cx, cz] = L[k], fx = L[k + 1][0] - cx, fz = L[k + 1][1] - cz, l2 = fx * fx + fz * fz;
    const t = Math.max(0, Math.min(1, ((x - cx) * fx + (z - cz) * fz) / l2)), dx = x - cx - fx * t, dz = z - cz - fz * t, d = Math.hypot(dx, dz);
    if (d < best) { best = d; s = fx * dz - fz * dx >= 0 ? 1 : -1; }
  }
  return best * s;
}
// one step of a lap: st ({} at the lap's start) keeps the last place, a crossing waiting to count and whether it has.
// True on the step the crossing counts (once a lap): over the line, and `ease` m past it on the far side
export function redStep(st, x, z, ease = 0) {
  let now = false;
  if (!st.done) {
    if (st.x != null && redCross(st.x, st.z, x, z)) st.pend = Math.sign(redSide(x, z)) || 0;
    if (st.pend) {
      const d = redSide(x, z);
      if (Math.sign(d) !== st.pend) st.pend = 0;
      else if (Math.abs(d) > ease) { st.done = true; st.pend = 0; now = true; }
    }
  }
  st.x = x; st.z = z;
  return now;
}
// over a lap's places: RED_PEN or 0
export function redPenIn(xs, zs, ease = 0) {
  const st = {};
  for (let i = 0; i < xs.length; i++) {
    if (i && Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > 40) { st.x = null; st.pend = 0; }
    if (redStep(st, xs[i], zs[i], ease)) return RED_PEN;
  }
  return 0;
}
