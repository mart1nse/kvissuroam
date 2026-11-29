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

// The outer carriageway of Merivälja tee and Pirita tee (Martin, 29 Nov 2026: "add a tire wall to the outside of the
// entrance to merivälja and make being on the outside line illegal", and that evening: "give +5s penalty if you go over
// the grass diveder during the whole part of merivälja/pirita"). From Kloostrimetsa tee to the Rummu corner the lap runs
// on the inner carriageway of the divided road; a car whose middle is past the median's middle (on the outer
// carriageway or beyond it, up to MERI_DEEP metres) has the same CUT_PEN seconds, once a lap, as a corner cut. The line
// runs the way the lap does, the penalty to its right: from just before the median's nose, 0.6 m past the inner
// carriageway's edge there, then along the median's middle (halfway between the inner carriageway's edge and the
// outer's on the map, traced every 6 lap points, lap points 2212 to 2558) over the Pirita bridge to the Rummu corner.
// The tyre wall on the median at the way in: src/world/tln/merivaljatyres.js.
export const MERI_OUT_LINE = [
  [-715.9, -559.1], [-715.9, -556.4], [-716.4, -552.4], [-717.2, -549.1], [-718.3, -545.7], [-719.1, -541.9],
  [-721.7, -530.8], [-724.3, -519.5], [-726.9, -508.4], [-729.4, -497.1], [-732.0, -485.9], [-734.6, -474.7],
  [-737.2, -463.5], [-739.8, -452.3], [-742.4, -441.1], [-745.2, -430.2], [-748.3, -419.4], [-751.8, -408.8],
  [-755.7, -398.7], [-760.3, -388.7], [-765.4, -378.5], [-770.8, -369.0], [-777.1, -360.5], [-784.5, -352.2],
  [-792.4, -344.0], [-800.3, -335.7], [-808.2, -327.5], [-816.2, -319.3], [-824.3, -311.2], [-832.4, -303.0],
  [-840.5, -294.8], [-848.6, -286.7], [-856.7, -278.5], [-864.8, -270.3], [-872.9, -262.0], [-880.9, -253.8],
  [-888.9, -245.6], [-897.0, -237.4], [-905.0, -229.2], [-913.1, -221.0], [-921.1, -212.8], [-929.2, -204.5],
  [-937.3, -196.2], [-945.4, -187.7], [-953.2, -179.4], [-961.1, -171.0], [-969.1, -162.6], [-977.1, -154.1],
  [-984.9, -145.7], [-992.7, -137.2], [-1000.5, -128.7], [-1008.3, -120.2], [-1016.0, -111.7], [-1023.7, -103.3],
  [-1031.2, -95.1], [-1039.0, -86.8], [-1047.0, -78.7], [-1055.0, -70.5], [-1062.8, -62.0], [-1070.5, -53.5],
  [-1078.4, -45.1], [-1086.6, -36.6], [-1094.6, -28.2]];
const MERI_DEEP = 26;          // (the median's far half, up to 7 m, and the outer carriageway, up to 13.6 m, and some)

// { pts, north } a line west to east with the penalty north of it (z at x); { pts, deep } a line with the penalty to its
// right, up to deep metres
const LINES = [{ pts: RAIDURI_LINE, north: true, name: 'CORNER CUT' }, { pts: MERI_OUT_LINE, deep: MERI_DEEP, name: 'OUTER CARRIAGEWAY' }];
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
    const { pts: l, north, deep } = LINES[k];
    if (!north) {
      const d = rightOf(l, x, z);
      if (d > margin && d < deep) return k;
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
