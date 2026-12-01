// The inside of the left turn from Kloostrimetsa tee onto Merivälja tee on the Pirita-Kose lap (Martin, 28 Nov 2026,
// a yellow line on a picture of the game: "make the apex nice and round and also move the white line near to it.
// sidewalk after the kerb. and halo also to go with a nice smooth round corner following the kerb"). The lap's own
// line turns there in a few metres, so its inner edge was a sharp corner 9 m out from the real one. The inside is
// now one smooth curve from the edge of Kloostrimetsa tee to the edge of Merivälja tee, tangent to both: the kerb
// stands on it (src/world/tln/piritakeskus.js), the white edge line runs along it (src/world/tln/pirita.js) and the
// lap's glowing edge follows it (race.js).
export const MERI_IN = {
  i0: 2184, i1: 2214,                                   // the lap points where the curve leaves and rejoins the lap's left edge
  A: [-681.83, -568.5], V: [-701.27, -565.97], B: [-708.14, -535.55],
};
// the curve at t (0..1), `off` metres out into the road from it: [x, z, tx, tz]
export function meriIn(t, off = 0) {
  const { A, V, B } = MERI_IN, u = 1 - t;
  const x = u * u * A[0] + 2 * u * t * V[0] + t * t * B[0], z = u * u * A[1] + 2 * u * t * V[1] + t * t * B[1];
  let tx = u * (V[0] - A[0]) + t * (B[0] - V[0]), tz = u * (V[1] - A[1]) + t * (B[1] - V[1]);
  const l = Math.hypot(tx, tz) || 1;
  tx /= l; tz /= l;
  return [x - tz * off, z + tx * off, tx, tz];
}

// Where the lap line jogs as it comes off Lükati's link road onto Kloostrimetsa tee (lap points 1336 to 1348: the map's
// two roads meet a metre and a half apart, and the road narrows from 10 to 8 m), its glowing edges had a kink in them
// both sides (Martin, 29 Nov 2026: "make the blu and pink halos go smoothly"). Between these lap points each edge is one
// smooth curve from where it was before to where it is after, leaving in the lap's direction there and arriving in it
// (race.js). Only the glow: the lap line, its judging and the road paint stay as they were.
export const HALO_SMOOTH = [[1322, 1366]];
// the curve for one edge: from point a (direction ta) to point b (direction tb), at t (0..1)
export function haloCurve(a, ta, b, tb, t) {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const t2 = t * t, t3 = t2 * t, h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
  return [h00 * a[0] + h10 * l * ta[0] + h01 * b[0] + h11 * l * tb[0], h00 * a[1] + h10 * l * ta[1] + h01 * b[1] + h11 * l * tb[1]];
}

// The left corner from Pirita tee onto Rummu tee, the lap's last sharp corner (Martin, 29 Nov 2026: "make the last sharp
// corner pink halo follow the kerb line"). The kerb goes round the slip road's inner edge (src/world/tln/rummukurv.js),
// up to 8 m inside the corner of the lap's own edge, so the glow cut across the junction. Now both follow one curve:
// the kerb stands on it and the glow runs along it 0.3 m out in the road (race.js), as at the turn onto Merivälja.
// arc: the corner's inner kerb on the air photo, from where it leaves the carriageway's edge to Rummu tee's;
// lap points: where the kerb leaves the carriageway's edge (from), Rummu tee (rummu) and where it is back on it (end)
export const RUMMU_IN = {
  arc: [[-1092.6, -2.6], [-1093.0, 0.0], [-1092.7, 2.3], [-1091.7, 5.0], [-1090.0, 7.5], [-1087.5, 9.5], [-1084.0, 11.5], [-1080.0, 13.2]],
  from: 2561, rummu: 2587, end: 2600,
};
// a line's bends rounded twice (each piece cut in quarters)
export function roundTwice(line) {
  for (let k = 0; k < 2; k++) {
    const out = [line[0]];
    for (let j = 0; j < line.length - 1; j++) { const a = line[j], b = line[j + 1]; out.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); }
    out.push(line[line.length - 1]);
    line = out;
  }
  return line;
}
// the corner's kerb line: two points of the edge before it, the arc, the edge of Rummu tee after it, its bends rounded twice
export const rummuBend = (before, after) => roundTwice([...before, ...RUMMU_IN.arc, ...after]);

// Kose kurv, the left from Kose tee onto Lükati tee (Martin, 29 Nov 2026: "make the pink halo follow the asphalt line
// in the inside"). Its inside is asphalt up to the edge traced on the air photo (src/world/tln/kosekurv.js paints and
// paves it, with a strip of gravel beyond), far rounder and up to 6 m further in than the lap's own edge. The glow
// follows that edge now, 0.3 m in on the asphalt (race.js), from lap point i0 to i1.
// edge: the asphalt's inside edge, from Lükati tee (north) round to Kose tee (west), against the lap's direction
export const KOSE_IN = {
  edge: [[309.6, 470], [309.0, 473], [308.2, 476], [307.3, 479], [306.3, 481.5], [305.0, 483.8], [303.6, 485.6],
    [302.0, 487.0], [300.0, 488.2], [297.5, 489.0], [294.5, 489.5], [291, 489.9], [288, 490.2]],
  i0: 366, i1: 397,
};

// Pirita tee, from where the lap comes onto its carriageway to the Rummu corner (Martin, 1 Dec 2026: "the neon track
// borders currently change according to the tyre wall (the one before rummu corner). make the halo lines even according
// to the asphalt lines and straight"). The tyre wall stands on the right white edge line there, and the glow, which ran
// 0.9 m beyond that line, was slid aside round the wall (race.js `fit`), in by up to 2.5 m and back out. Now the right
// glow runs just inside the white edge line all along this carriageway past the bridge (`inset` metres in from the
// line's middle), easing in from the lap's own edge and back out to it over `ease` lap points at either end, and nothing
// here is slid aside. The left glow stays on the lap's edge, which the left edge line follows (0.9 m inside it).
export const PT_HALO = { i0: 2312, i1: 2586, ease: 14, inset: 0.2 };
// the right white edge line's distance from the lap line at a lap point, as pirita.js paints it (it sets `at` then), and
// the first lap point past the Pirita bridge's own straight lines (`from`: the glow there stays as it is)
export const lapEdgeLine = { at: null, from: 0 };
