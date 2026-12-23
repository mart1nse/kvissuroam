// The ground's mask of a map square: the passes over its 1 m grid that say where the paving, the walls, the water's banks and
// things' feet are (terrain.js maskSteps, which has what each channel is). Plain functions of numbers, a band of rows at a time,
// so that the page can stop between bands (jobs.late) and the background worker (groundworker.js) can run the very same ones.
export const BAND = 64;
export function pavingRows(S, hard, sn, a, j0, j1) {
  for (let j = j0; j < j1; j++) for (let i = 0; i < sn; i++) a[j * sn + i] = S[j * sn + i] === 1 && !hard(i, j) ? 1 : 0;
}
export function erodeRows(sn, a, b, j0, j1) {
  for (let j = Math.max(1, j0); j < Math.min(sn - 1, j1); j++) {
    for (let i = 1; i < sn - 1; i++) {
      const k = j * sn + i;
      b[k] = a[k] & a[k - 1] & a[k + 1] & a[k - sn] & a[k + sn];
    }
  }
}
export function dilateRows(sn, a, b, j0, j1) {
  for (let j = Math.max(1, j0); j < Math.min(sn - 1, j1); j++) {
    for (let i = 1; i < sn - 1; i++) {
      const k = j * sn + i;
      a[k] = b[k] | b[k - 1] | b[k + 1] | b[k - sn] | b[k + sn];
    }
  }
}
export function pixelRows(D, sdf, a, sn, px, j0, j1) {
  const dn = sdf.n, step = (dn - 1) / sn;
  const dmin = sdf.min, dspan = sdf.max - sdf.min;
  for (let j = j0; j < j1; j++) {
    for (let i = 0; i < sn; i++) {
      const k = j * sn + i;
      const d = dmin + (D[Math.round((j + 0.5) * step) * dn + Math.round((i + 0.5) * step)] / 255) * dspan;
      px[k * 4] = a[k] ? 255 : 0;
      px[k * 4 + 1] = Math.max(0, Math.min(255, Math.round((d / 2.2) * 255)));
      px[k * 4 + 3] = 255;
    }
  }
}
// soften the 1 m steps of the surface grid
export function softenRows(sn, px, src, j0, j1) {
  for (let j = Math.max(1, j0); j < Math.min(sn - 1, j1); j++) {
    for (let i = 1; i < sn - 1; i++) {
      const k = j * sn + i;
      px[k * 4] = (src[k] * 4 + (src[k - 1] + src[k + 1] + src[k - sn] + src[k + sn]) * 2
        + src[k - sn - 1] + src[k - sn + 1] + src[k + sn - 1] + src[k + sn + 1]) >> 4;
    }
  }
}
export function firstOf4(px, to) { for (let k = 0, q = 0; k < to.length; k++, q += 4) to[k] = px[q]; return to; }       // (a function of its own: in the generator it ran slow, 15 ms)

// (the banks' distances: a chamfer pass down the grid and one back up, in thirds of a metre, 255 at most; dO how far
// a dry metre is from the water, dI how far a wet one is from the bank)
export function hasWater(S) { for (let k = 0; k < S.length; k++) if (S[k] === 4) return true; return false; }
export function shoreInit(S, dO, dI) { for (let k = 0; k < S.length; k++) { const w = S[k] === 4; dO[k] = w ? 0 : 255; dI[k] = w ? 255 : 0; } }
export function chamferDown(sn, dO, dI, j0, j1) {
  for (let j = Math.max(1, j0); j < j1; j++) {
    for (let i = 0; i < sn; i++) {
      const k = j * sn + i, u = k - sn;
      let o = dO[k], n = dI[k];
      if (o) { o = Math.min(o, dO[u] + 3, i > 0 ? dO[k - 1] + 3 : 255, i > 0 ? dO[u - 1] + 4 : 255, i < sn - 1 ? dO[u + 1] + 4 : 255); dO[k] = o > 255 ? 255 : o; }
      if (n) { n = Math.min(n, dI[u] + 3, i > 0 ? dI[k - 1] + 3 : 255, i > 0 ? dI[u - 1] + 4 : 255, i < sn - 1 ? dI[u + 1] + 4 : 255); dI[k] = n > 255 ? 255 : n; }
    }
  }
}
export function chamferUp(sn, dO, dI, j0, j1) {
  for (let j = Math.min(sn - 2, j1 - 1); j >= j0; j--) {
    for (let i = sn - 1; i >= 0; i--) {
      const k = j * sn + i, d = k + sn;
      let o = dO[k], n = dI[k];
      if (o) { o = Math.min(o, dO[d] + 3, i < sn - 1 ? dO[k + 1] + 3 : 255, i < sn - 1 ? dO[d + 1] + 4 : 255, i > 0 ? dO[d - 1] + 4 : 255); dO[k] = o > 255 ? 255 : o; }
      if (n) { n = Math.min(n, dI[d] + 3, i < sn - 1 ? dI[k + 1] + 3 : 255, i < sn - 1 ? dI[d + 1] + 4 : 255, i > 0 ? dI[d - 1] + 4 : 255); dI[k] = n > 255 ? 255 : n; }
    }
  }
}
// (into the blue: 0.5 at the line between a wet metre and a dry one, 8 m to a unit)
export function shoreRows(sn, dO, dI, px) {
  for (let k = 0; k < sn * sn; k++) {
    const m = dO[k] === 0 ? dI[k] / 3 - 0.5 : 0.5 - dO[k] / 3;
    const v = Math.round((0.5 + m / 8) * 255);
    px[k * 4 + 2] = v < 0 ? 0 : v > 255 ? 255 : v;
  }
}

export const FOOT_M = 2.2;                       // metres that 255 stands for in the walls' channel and in the feet's
// the nearest distance to a stretch from a to b, `half` thick, written into the mask's fourth channel where it is the smaller
export function stretch(px, n, x0, z0, ax, az, bx, bz, half) {
  const R = FOOT_M + half, dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz;
  const i0 = Math.max(0, Math.ceil(Math.min(ax, bx) - R - x0 - 0.5)), i1 = Math.min(n - 1, Math.floor(Math.max(ax, bx) + R - x0 - 0.5));
  const j0 = Math.max(0, Math.ceil(Math.min(az, bz) - R - z0 - 0.5)), j1 = Math.min(n - 1, Math.floor(Math.max(az, bz) + R - z0 - 0.5));
  for (let j = j0; j <= j1; j++) {
    for (let i = i0; i <= i1; i++) {
      const x = x0 + i + 0.5 - ax, z = z0 + j + 0.5 - az;
      let t = L2 > 0 ? (x * dx + z * dz) / L2 : 0;
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      const ox = x - dx * t, oz = z - dz * t, d = Math.sqrt(ox * ox + oz * oz) - half;
      const v = d <= 0 ? 0 : d >= FOOT_M ? 255 : (d * 255 / FOOT_M) | 0, k = (j * n + i) * 4 + 3;
      if (v < px[k]) px[k] = v;
    }
  }
}
// the square's trees (six numbers each: x, y, z, height ...), those from `from` to `to`
export function stems(T, px, n, x0, z0, from, to) {
  for (let o = from * 6; o < to * 6; o += 6) stretch(px, n, x0, z0, T[o], T[o + 2], T[o], T[o + 2], Math.min(0.5, T[o + 3] * 0.016));
}
// its hedges and bushes, and its fences: cells of the laser scan (`res` m), a place each
export const BUSH = 0.45, FENCE = 0.1;           // half their thickness (m)
export function cells(list, px, n, x0, z0, res, half, from, to) {
  for (let o = from * 3; o < to * 3; o += 3) { const x = x0 + (list[o] + 0.5) * res, z = z0 + (list[o + 1] + 0.5) * res; stretch(px, n, x0, z0, x, z, x, z, half); }
}

// The whole of it in one go, for the worker: q { sn, grid (the surfaces), field (the distances), sdf, shore, feet, x0, z0 } and
// `hard(i, j)`: is that metre on a painted road. In the order of terrain.js maskSteps.
export function wholeMask(q, hard) {
  const { sn, grid, field, sdf, x0, z0, feet } = q, N = sn * sn;
  const a = new Uint8Array(N), b = new Uint8Array(N), px = new Uint8Array(N * 4);
  pavingRows(grid, hard, sn, a, 0, sn); erodeRows(sn, a, b, 0, sn); dilateRows(sn, a, b, 0, sn);
  pixelRows(field, sdf, a, sn, px, 0, sn);
  softenRows(sn, px, firstOf4(px, new Uint8Array(N)), 0, sn);
  if (q.shore && hasWater(grid)) {
    const dO = new Uint8Array(N), dI = new Uint8Array(N);
    shoreInit(grid, dO, dI); chamferDown(sn, dO, dI, 0, sn); chamferUp(sn, dO, dI, 0, sn); shoreRows(sn, dO, dI, px);
  }
  if (feet) {
    if (feet.trees) stems(feet.trees, px, sn, x0, z0, 0, feet.trees.length / 6);
    if (feet.bushes) cells(feet.bushes, px, sn, x0, z0, feet.res, BUSH, 0, feet.bushes.length / 3);
    if (feet.fences) cells(feet.fences, px, sn, x0, z0, feet.res, FENCE, 0, feet.fences.length / 3);
    const l = feet.lines;
    for (let i = 0; i < l.length; i += 5) stretch(px, sn, x0, z0, l[i], l[i + 1], l[i + 2], l[i + 3], l[i + 4]);
  }
  return px;
}
