// The other white lines the real Ahvenisto has on its ground (Martin, 23 Dec 2026, of the 35 things found in his two
// recordings of the lap: "do all except for 18 , 23, 33, 34"; this is the 35th), read off the National Land Survey's air
// photo of 2026: the paddock's rows of parking bays with the lines round them, and beside the lap the flat white dashes
// outside the climb's left hander and the strip outside the last hairpin. Painted by ahvenisto.js with the edges' own paint, in the
// one mesh of lines; the lines of the drift layout, the boxes and the bars across the stadium's tarmac are drift.js's.
import { jobs } from '../../jobs.js';

// the paddock's rows all lie one way, along the main straight; a bay is 3.5 m wide
const UX = 0.556, UZ = 0.831, BAY = 3.5;
// [x, z] where a row's line begins, how long it is (m), and how deep its bays are to its left (0: a line with no bays of its own)
const ROWS = [[33.2, 50.7, 173, 5.5],
  [48.9, 87.9, 133, 0], [43.9, 91.4, 133, 6.1], [38.6, 95, 133, 6.4],
  [50.4, 124.9, 101, 0], [44.9, 128.8, 104, 6.7], [47.3, 144, 90, 6.3],
  [52.4, 164.9, 60, 0], [47.3, 168.7, 55, 6.3], [43.3, 175.5, 45, 7],
  [42.7, 186.7, 30, 0]];
const OPEN = [[[134.9, 212], [110.9, 225.3], [104, 246.7]], [[10.2, 66.2], [19, 60.6]], [[12.6, 60], [13.6, 57], [16, 55.7], [21, 55.8]], [[19, 60.6], [21, 63.6], [22.6, 67.4]], [[20.9, 49], [21.4, 56], [23, 67.4]]];
// [from m, to m, side, past the edge, width, dash and gap (0: one strip)]
const BESIDE = [[1256, 1300, 1, 0.75, 0.4, 2.2, 2], [2196, 2227, -1, 0.35, 0.45, 0, 0]];

/** Lay them with the lines' own `strip(pts, w)`; `edgeAt(s, side)`: the tarmac's edge at a station, NORM the way off to the right. */
export function* placeMarks(strip, P, NORM, edgeAt) {
  const near = (x, z) => { let bi = 0, bd = 1e9; for (let i = 0; i < P.length; i += 4) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  const OLD = 0.62;                                                    // (how old the paint is: tarmac.js oldPaint)
  const lay = (ax, az, bx, bz, w) => {
    const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 2)), pts = [], i = near((ax + bx) / 2, (az + bz) / 2);
    for (let k = 0; k <= n; k++) pts.push([ax + (bx - ax) * k / n, az + (bz - az) * k / n, i, OLD]);
    strip(pts, w);
  };
  for (const [x, z, long, deep] of ROWS) {
    // (in pieces, so that each lies in few squares of ground)
    for (let t = 0; t < long; t += 30) { const e = Math.min(long, t + 30); lay(x + UX * t, z + UZ * t, x + UX * e, z + UZ * e, 0.11); }
    if (deep) for (let t = 0; t <= long; t += BAY) lay(x + UX * t, z + UZ * t, x + UX * t + UZ * deep, z + UZ * t - UX * deep, 0.1);
    if (jobs.late()) yield;
  }
  for (const pts of OPEN) for (let k = 0; k + 1 < pts.length; k++) lay(...pts[k], ...pts[k + 1], 0.11);
  for (const [m0, m1, side, off, w, dash, gap] of BESIDE) {
    for (let m = m0; m < m1; m += dash ? dash + gap : m1 - m0) {
      const pts = [];
      for (let q = m, end = Math.min(m1, m + (dash || m1 - m0)); q <= end + 1e-6; q += Math.min(1, end - m || 1)) { const i = Math.floor(q / 2), e = edgeAt(q / 2, side); pts.push([e[0] + NORM[i][0] * side * off, e[1] + NORM[i][1] * side * off, i, 0.35]); }
      strip(pts, w);
    }
  }
}
