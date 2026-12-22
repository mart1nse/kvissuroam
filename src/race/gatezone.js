// The stretch before every lap's start line, where a standing car is no obstacle (Martin 22 Dec 2026: "any bus that is
// parked before and lap start gate, shoudl be drivable through. currently in rapla for instance you can park the bus before
// the supermoto gantry and you catn start a lap"). A car put on a spawn passes through everybody on its way to the line
// (src/race/startlane.js); this is for whoever drives round to the gate from elsewhere. Both pages work it out by
// themselves from where the car stands and how fast it goes (collide in src/net/multiplayer.js), so nothing is sent:
// under STILL m/s for STILL_S seconds in a zone, the car and the others pass through each other. One that drives bumps
// there as anywhere.
//
// createStartGates(zones)(x, z, hl): is a car with its middle at (x, z), hl metres from there to its ends, in the way in one of
// the zones? A zone is points [x, z] with one radius, or its own such question: a handful of distances, asked only of a car
// that stands still.
export const STILL = 1.5, STILL_S = 1;
const BEFORE = 80, PAST = 8, STEP = 4;      // metres before the line and over it, and between the zone's points

// the zone before the line at point `line` of a lap's points P (a closed lap), w metres to each side; before: metres
export function beforeLine(P, line, w, before = BEFORE) {
  const N = P.length, pts = [];
  for (const [dir, far] of [[-1, before], [1, PAST]]) {
    let s = 0, last = -STEP;
    for (let k = 0, i = line; s <= far && k < N; k++) {
      if (s - last >= STEP) { pts.push([P[i][0], P[i][1]]); last = s; }
      const j = (i + dir + N) % N;
      s += Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]); i = j;
    }
  }
  return { pts, r: w + 1 };
}

export function createStartGates(zones) {
  const own = zones.filter((q) => typeof q === 'function'), Z = zones.filter((q) => q.pts).map(({ pts, r }) => {
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    return { x0: x0 - r, x1: x1 + r, z0: z0 - r, z1: z1 + r, r, xs: Float64Array.from(pts, (p) => p[0]), zs: Float64Array.from(pts, (p) => p[1]) };
  });
  return (x, z, hl = 2.3) => {
    for (let k = 0; k < Z.length; k++) {
      const q = Z[k];
      if (x < q.x0 - hl || x > q.x1 + hl || z < q.z0 - hl || z > q.z1 + hl) continue;
      const r2 = (q.r + hl) ** 2;
      for (let i = 0; i < q.xs.length; i++) { const dx = x - q.xs[i], dz = z - q.zs[i]; if (dx * dx + dz * dz < r2) return true; }
    }
    for (let k = 0; k < own.length; k++) if (own[k](x, z, hl)) return true;
    return false;
  };
}
