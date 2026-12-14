// The exact edge of a track's tarmac, for what each wheel feels (Martin, 14 Dec 2026, of Rapla's kart track, when told
// that a wheel found grass about 0.8 m past the white line: "if you couod make it exact indeed on the edge of the track").
// The map's grid of surfaces is 1 m squares, so a track trimmed to its painted lines there (surfaceArea) keeps a margin
// past each line that no square under a line may be grass: the tarmac's feel ends anywhere from the line to 1.4 m past
// it. This answers from the track's own shapes instead, to the centimetre:
//  - tarmac between the two edges and `edge` metres past each (the painted line's outer side);
//  - tarmac on a kerb, from the track's edge to the kerb's far side, and no further;
//  - grass from there out to `out` metres past the edge, where the grid's margins end;
//  - where the track is open on a side (a pit lane, a paddock joining: `keep`) the map's own answer, but for the areas
//    given as grass there (`grass`).
// Positions only: a few thousand numbers made once, nothing drawn. A place wraps world.surfaceAt with it
// (src/world/rpl/kart.js), so the physics, the tyre marks and the dust all read the same edge.
import { quadLookup } from './rattle.js';

const CELL = 6, REACH = 10;      // m: the lap points within REACH of anywhere in a cell are listed in it

// lap: { P: [[x, z]], HW: [half width], NORM: [[nx, nz]] right of the lap's way }
// edgeAt(s, side) -> [x, z]: the edge at lap position s (a point's number with a fraction), side 1 right, -1 left
// places: the lap positions the edge is drawn through, rising, from 0 to under P.length (more of them in a bend)
// kerbs: runs of stations [x, z, nx, nz, begins, ends] (the way out from the track; m out where the kerb ends)
// keep(i, side): the track is open there, the map answers; grass: polygons that are grass all the same
export function trackEdge({ P, HW, NORM }, edgeAt, places, kerbs, { edge = 0.15, out = 3.6, keep = () => false, grass = [] } = {}) {
  const N = P.length;
  // ---- each side's edge as a fine line, and where each lap point's piece of it begins
  const side = {};
  for (const s of [1, -1]) {
    const X = new Float64Array(places.length), Z = new Float64Array(places.length), first = new Int32Array(N + 1);
    let i = 0;
    places.forEach((at, k) => { const e = edgeAt(at, s); X[k] = e[0]; Z[k] = e[1]; while (i < N && i <= at) first[i++] = k; });
    while (i <= N) first[i++] = places.length;
    side[s] = { X, Z, first, n: places.length };
  }
  // ---- the lap points near each cell
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, wide = 0;
  for (let i = 0; i < N; i++) { x0 = Math.min(x0, P[i][0]); x1 = Math.max(x1, P[i][0]); z0 = Math.min(z0, P[i][1]); z1 = Math.max(z1, P[i][1]); wide = Math.max(wide, HW[i]); }
  const far = wide + out + 0.5;
  x0 -= far; z0 -= far; x1 += far; z1 += far;
  const nx = Math.ceil((x1 - x0) / CELL), nz = Math.ceil((z1 - z0) / CELL), cells = new Array(nx * nz).fill(null);
  for (let i = 0; i < N; i++) {
    const c0 = Math.max(0, Math.floor((P[i][0] - REACH - x0) / CELL)), c1 = Math.min(nx - 1, Math.floor((P[i][0] + REACH - x0) / CELL));
    const r0 = Math.max(0, Math.floor((P[i][1] - REACH - z0) / CELL)), r1 = Math.min(nz - 1, Math.floor((P[i][1] + REACH - z0) / CELL));
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) (cells[r * nx + c] ||= []).push(i);
  }
  for (let k = 0; k < cells.length; k++) if (cells[k]) cells[k] = Int32Array.from(cells[k]);
  // ---- the kerbs: from a little inside the edge to their far side (each piece 5 mm over its neighbours along the kerb:
  // a point right on the line between two pieces is in one of them whatever the rounding)
  const hard = quadLookup(), o = (q, d, ax, az) => [q[0] + q[2] * d + ax, q[1] + q[3] * d + az];
  for (const run of kerbs) for (let j = 0; j + 1 < run.length; j++) {
    const a = run[j], b = run[j + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ax = (b[0] - a[0]) / l * 0.005, az = (b[1] - a[1]) / l * 0.005;
    hard.add([o(a, -0.3, -ax, -az), o(a, a[5], -ax, -az), o(b, b[5], ax, az), o(b, -0.3, ax, az)], 1);
  }
  const lawns = grass.map((q) => ({ q, x0: Math.min(...q.map((c) => c[0])), x1: Math.max(...q.map((c) => c[0])), z0: Math.min(...q.map((c) => c[1])), z1: Math.max(...q.map((c) => c[1])) }));
  const within = (q, x, z) => {
    let c = false;
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > z) !== (q[j][1] > z) && x < ((q[j][0] - q[i][0]) * (z - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) c = !c;
    return c;
  };
  // m past a side's edge (under 0: between the edges), looked for along the pieces of it two lap points either way
  function past(s, i, x, z) {
    const { X, Z, first, n } = side[s];
    const from = first[(i - 2 + N) % N], pieces = (first[(i + 2) % N] - from + n) % n || n;
    let best = Infinity, sign = 1;
    for (let p = 0, k = from; p < pieces; p++, k = k + 1 === n ? 0 : k + 1) {
      const m = k + 1 === n ? 0 : k + 1, ax = X[k], az = Z[k], bx = X[m] - ax, bz = Z[m] - az, px = x - ax, pz = z - az;
      const l2 = bx * bx + bz * bz || 1, t = Math.max(0, Math.min(1, (px * bx + pz * bz) / l2)), qx = px - bx * t, qz = pz - bz * t, d = qx * qx + qz * qz;
      if (d < best) { best = d; sign = (bx * pz - bz * px) * s >= 0 ? 1 : -1; }      // (right of the lap's way is out on the right side)
    }
    return Math.sqrt(best) * sign;
  }
  // what is under (x, z): 1 tarmac, 0 grass, -1 where it is not the track's to say
  function at(x, z) {
    if (x < x0 || x >= x1 || z < z0 || z >= z1) return -1;
    const l = cells[Math.floor((z - z0) / CELL) * nx + Math.floor((x - x0) / CELL)];
    if (l === null) return -1;
    let i = -1, near = Infinity;
    for (let k = 0; k < l.length; k++) { const p = P[l[k]], d = (p[0] - x) * (p[0] - x) + (p[1] - z) * (p[1] - z); if (d < near) { near = d; i = l[k]; } }
    const lat = (x - P[i][0]) * NORM[i][0] + (z - P[i][1]) * NORM[i][1];
    if (Math.abs(lat) < HW[i] - 0.8 && near < HW[i] * HW[i]) return 1;        // (well between the edges, as nearly always)
    const s = lat >= 0 ? 1 : -1, d = past(s, i, x, z);
    if (d <= edge) return 1;
    if (d > out) return -1;
    if (hard.at(x, z) === 1) return 1;
    for (let k = 0; k < lawns.length; k++) { const g = lawns[k]; if (x >= g.x0 && x <= g.x1 && z >= g.z0 && z <= g.z1 && within(g.q, x, z)) return 0; }
    return keep(i, s) ? -1 : 0;
  }
  return { at, past: (x, z, s, i) => past(s, i, x, z) };
}
