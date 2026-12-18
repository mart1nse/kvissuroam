// The tarmac's grip by how far a wheel is from the racing line (Martin, 18 Dec 2026, of Rapla's KART track: "make the ideal
// line part as a 4-5m wide strip which is with 100% grip and then make it fade away 1m = 1% until 90% and never go below
// it"). The line is a list of points along the lap (src/race/raplaline.json, `node tools/race/rapla-line-grip.mjs` from the
// baked worn line); a wheel within STRIP / 2 of it has the tarmac's whole grip, past that a hundredth less a metre, never
// under FLOOR. Read for each wheel every physics step (world.verge in src/world/rpl/kart.js): the points near each cell of
// a grid listed once, a few segments looked at per read, nothing made.
const CELL = 4;

export function lineGrip(pts, { strip = 4.5, perM = 0.01, floor = 0.9 } = {}) {
  const N = pts.length, X = new Float64Array(N), Z = new Float64Array(N);
  for (let i = 0; i < N; i++) { X[i] = pts[i][0]; Z[i] = pts[i][1]; }
  const half = strip / 2, reach = half + (1 - floor) / perM;     // (past reach the grip is the floor whatever the distance)
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (let i = 0; i < N; i++) { x0 = Math.min(x0, X[i]); x1 = Math.max(x1, X[i]); z0 = Math.min(z0, Z[i]); z1 = Math.max(z1, Z[i]); }
  x0 -= reach + CELL; z0 -= reach + CELL; x1 += reach + CELL; z1 += reach + CELL;
  const nx = Math.ceil((x1 - x0) / CELL), nz = Math.ceil((z1 - z0) / CELL);
  // each cell: the segments (i to i + 1) that come within reach of it
  const lists = Array.from({ length: nx * nz }, () => []);
  const r = reach + CELL * 0.75;
  for (let i = 0; i < N; i++) {
    const j = (i + 1) % N;
    const c0 = Math.max(0, Math.floor((Math.min(X[i], X[j]) - r - x0) / CELL)), c1 = Math.min(nx - 1, Math.floor((Math.max(X[i], X[j]) + r - x0) / CELL));
    const q0 = Math.max(0, Math.floor((Math.min(Z[i], Z[j]) - r - z0) / CELL)), q1 = Math.min(nz - 1, Math.floor((Math.max(Z[i], Z[j]) + r - z0) / CELL));
    for (let q = q0; q <= q1; q++) for (let c = c0; c <= c1; c++) {
      const cx = x0 + (c + 0.5) * CELL, cz = z0 + (q + 0.5) * CELL;
      if (segDist2(X[i], Z[i], X[j], Z[j], cx, cz) <= r * r) lists[q * nx + c].push(i);
    }
  }
  const start = new Int32Array(nx * nz + 1);
  for (let k = 0; k < lists.length; k++) start[k + 1] = start[k] + lists[k].length;
  const seg = new Int32Array(start[nx * nz]);
  for (let k = 0; k < lists.length; k++) seg.set(lists[k], start[k]);

  // m from (x, z) to the line, reach and more where it is further
  function dist(x, z) {
    if (x < x0 || x >= x1 || z < z0 || z >= z1) return Infinity;
    const k = Math.floor((z - z0) / CELL) * nx + Math.floor((x - x0) / CELL);
    let best = Infinity;
    for (let n = start[k]; n < start[k + 1]; n++) {
      const i = seg[n], j = i + 1 === N ? 0 : i + 1;
      const d = segDist2(X[i], Z[i], X[j], Z[j], x, z);
      if (d < best) best = d;
    }
    return Math.sqrt(best);
  }
  // the share of the tarmac's grip at (x, z)
  function grip(x, z) {
    const d = dist(x, z);
    return d <= half ? 1 : Math.max(floor, 1 - (d - half) * perM);
  }
  return { dist, grip };
}

function segDist2(ax, az, bx, bz, x, z) {
  const ux = bx - ax, uz = bz - az, px = x - ax, pz = z - az, l2 = ux * ux + uz * uz;
  const t = l2 > 0 ? Math.max(0, Math.min(1, (px * ux + pz * uz) / l2)) : 0;
  const dx = px - ux * t, dz = pz - uz * t;
  return dx * dx + dz * dz;
}
