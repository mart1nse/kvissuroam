// Corner cuts on the Pirita-Kose lap that cost time, shared by the page (race.js) and the server (worker/index.js).
//
// Raiduri (Martin, 28 Nov 2026, a yellow line on the air photo of the left bend on Kloostrimetsa tee before the
// Raiduri tee crossing: "there is some room for outside going wide ... 5 sec cutting penalty for the yellow line
// crossing"). The outside of that bend's way out is a grass strip, a pavement and the mouth of the clinic's drive;
// a car whose middle goes beyond the yellow line there (2.5 m past the kerb along the strip, then slanting up to the
// far corner of the drive's mouth) has CUT_PEN seconds on its lap, once a lap. The seconds go the way a hard crash's
// do (race.js st.pen, the lap's `pen`), and the server counts the cut again from the replay.
export const CUT_PEN = 5;

// Kloostrimetsa tee's north kerb there on the air photo (z at x)
export const raiduriEdge = (x) => -623.3 - 0.1267 * (x + 334);
// the yellow line, west to east: the penalty is north of it (smaller z), up to DEEP metres
export const RAIDURI_LINE = [[-346, raiduriEdge(-346) - 2.5], [-316, raiduriEdge(-316) - 2.5], [-300.5, -632.8]];
const DEEP = 14;

// The outer carriageway of Merivälja tee (Martin, 29 Nov 2026: "add a tire wall to the outside of the entrance to
// merivälja and make being on the outside line illegal"). The lap comes out of the left turn from Kloostrimetsa tee onto
// the inner carriageway; a tyre wall stands on the median (src/world/tln/merivaljatyres.js), and a car whose middle is
// past the median's middle (on the outer carriageway or the pavement beyond it, up to DEEP metres) has the same
// CUT_PEN seconds, once a lap, as a corner cut: going round the wall's open end at the crossing to take the corner
// wider is no faster than staying inside. The line runs the way the lap does (north to south), the penalty to its
// right (west): from just before the median's nose, 0.6 m past the inner carriageway's edge there, then along the
// median's middle to where the two carriageways part before the Pirita bridge.
export const MERI_OUT_LINE = [[-715.9, -559.1], [-715.9, -556.4], [-716.4, -552.4], [-717.2, -549.1], [-718.3, -545.7],
  [-719.3, -542.0], [-723.5, -523.3], [-731.2, -489.7], [-746.8, -422.8]];

// { pts, north } a line west to east with the penalty north of it (z at x); { pts } a line with the penalty to its right
const LINES = [{ pts: RAIDURI_LINE, north: true, name: 'CORNER CUT' }, { pts: MERI_OUT_LINE, name: 'OUTER CARRIAGEWAY' }];
// what the page's notice calls each one
export const CUT_NAMES = LINES.map((l) => l.name);

// metres the point (x, z) is to the right of the polyline l, or NaN where its nearest point on l is one of l's ends
// (a point before the line begins or after it ends)
function rightOf(l, x, z) {
  let best = Infinity, d = NaN;
  for (let j = 0; j + 1 < l.length; j++) {
    const a = l[j], b = l[j + 1], dx = b[0] - a[0], dz = b[1] - a[1];
    const t0 = ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), t = Math.max(0, Math.min(1, t0));
    const px = a[0] + dx * t, pz = a[1] + dz * t, dd = Math.hypot(x - px, z - pz);
    if (dd >= best) continue;
    best = dd;
    // (x east, z south: to the right of the way the line runs is -dz, dx)
    d = (j === 0 && t0 < 0) || (j === l.length - 2 && t0 > 1) ? NaN : Math.sign((x - px) * -dz + (z - pz) * dx) * dd;
  }
  return d;
}

// which cut the point (x, z) is in (0, 1, ...), or -1; margin: metres past the line before it counts
export function cutAt(x, z, margin = 0) {
  for (let k = 0; k < LINES.length; k++) {
    const { pts: l, north } = LINES[k];
    if (!north) {
      const d = rightOf(l, x, z);
      if (d > margin && d < DEEP) return k;
      continue;
    }
    if (x < l[0][0] || x > l[l.length - 1][0]) continue;
    for (let j = 0; j + 1 < l.length; j++) {
      const a = l[j], b = l[j + 1];
      if (x < a[0] || x > b[0]) continue;
      const d = a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]) - z;
      if (d > margin && d < DEEP) return k;
    }
  }
  return -1;
}

// how many cuts a drive has (its places xs, zs): each corner's once
export function cutsIn(xs, zs, margin = 0) {
  let seen = 0, n = 0;
  for (let i = 0; i < xs.length; i++) {
    const k = cutAt(xs[i], zs[i], margin);
    if (k >= 0 && !(seen & (1 << k))) { seen |= 1 << k; n++; }
  }
  return n;
}
