// The outlines of the map's areas (squares, yards, streets drawn as shapes: vectors.json `areas`) kept as one list of
// numbers each, [x0, z0, x1, z1, ...], instead of a small list a point (22 Dec 2026, Martin's round of optimizations).
// A script engine holds a point's own list in 44 to 56 bytes, the two numbers in 8: Hämeenlinna's 437 thousand points
// were 20 MB of a phone's page for as long as it is open, Tallinn's 13, and 3.5 and 2.3 so. What a hand-made place adds
// may still be lists of points: what reads an outline goes through ringBox, ringPath or ringPoints, which take both kinds.
export const isFlat = (r) => ArrayBuffer.isView(r);

export function packRing(pts) {
  if (isFlat(pts)) return pts;
  const out = new Float32Array(pts.length * 2);
  for (let i = 0; i < pts.length; i++) { out[i * 2] = pts[i][0]; out[i * 2 + 1] = pts[i][1]; }
  return out;
}

export function packAreas(areas) {
  for (let i = 0; i < areas.length; i++) {
    const a = areas[i];
    a.outer = packRing(a.outer);
    if (a.holes) for (let k = 0; k < a.holes.length; k++) a.holes[k] = packRing(a.holes[k]);
  }
  return areas;
}

// as a list of points again, for a place that changes one by hand
export function ringPoints(r) {
  if (!isFlat(r)) return r;
  const out = [];
  for (let i = 0; i < r.length; i += 2) out.push([r[i], r[i + 1]]);
  return out;
}

// [x0, z0, x1, z1] round a ring or a road's line, of either kind
export function ringBox(r) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  if (isFlat(r)) {
    for (let i = 0; i < r.length; i += 2) {
      const x = r[i], z = r[i + 1];
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z;
    }
  } else {
    for (let i = 0; i < r.length; i++) {
      const x = r[i][0], z = r[i][1];
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z;
    }
  }
  return [x0, z0, x1, z1];
}

// a ring put on a canvas, closed
export function ringPath(ctx, r) {
  if (isFlat(r)) {
    ctx.moveTo(r[0], r[1]);
    for (let i = 2; i < r.length; i += 2) ctx.lineTo(r[i], r[i + 1]);
  } else {
    ctx.moveTo(r[0][0], r[0][1]);
    for (let i = 1; i < r.length; i++) ctx.lineTo(r[i][0], r[i][1]);
  }
  ctx.closePath();
}
