// Is a point inside a ring of map points ([[x, z], ...])? Asked over and over of one ring (a lake's shore under the car
// on every physics step), so the ring's edges are kept as numbers in one typed list, sorted into bands of z, and only
// the edges that reach the point's band are looked at. The same edges and the same sum as going round the whole ring.
//
// Martin, 22 Dec 2026 ("a thorough performance, hitch, smoothness, memory etc optimization in each city"): in
// Hämeenlinna the lake Vanajavesi's shore was walked whole, a list of two made for each of its points, twice a frame: 209 KB of
// new memory a frame, more than all the rest of the game together.
export function ringIndex(ring) {
  const n = ring.length;
  let z0 = Infinity, z1 = -Infinity;
  for (let i = 0; i < n; i++) { const z = ring[i][1]; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  const B = Math.max(1, Math.min(256, n >> 3)), k = z1 > z0 ? B / (z1 - z0) : 0;
  const band = (z) => Math.min(B - 1, Math.max(0, Math.floor((z - z0) * k)));
  const at = new Uint32Array(B + 1);
  const span = (i, f) => {
    const a = ring[i][1], b = ring[i ? i - 1 : n - 1][1];
    if (a === b) return;                 // (a level edge is never crossed: see `has`)
    for (let q = band(Math.min(a, b)), e = band(Math.max(a, b)); q <= e; q++) f(q);
  };
  for (let i = 0; i < n; i++) span(i, (q) => { at[q + 1]++; });
  for (let q = 0; q < B; q++) at[q + 1] += at[q];
  const E = new Float64Array(at[B] * 4), put = at.slice();
  for (let i = 0; i < n; i++) span(i, (q) => {
    const j = i ? i - 1 : n - 1, o = put[q]++ * 4;
    E[o] = ring[i][0]; E[o + 1] = ring[i][1]; E[o + 2] = ring[j][0]; E[o + 3] = ring[j][1];
  });
  return (x, z) => {
    if (!(z >= z0 && z <= z1)) return false;
    const q = band(z);
    let hit = false;
    for (let o = at[q] * 4, e = at[q + 1] * 4; o < e; o += 4) {
      const xi = E[o], zi = E[o + 1], xj = E[o + 2], zj = E[o + 3];
      if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) hit = !hit;
    }
    return hit;
  };
}
