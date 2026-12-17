// The glowing lap edges' heights along a line of points (src/race/race.js createEdges, src/world/prn/rxhalo.js; Martin,
// 17 Dec 2026, of Toomemägi's: "some rectangles in it ... check if it some elevation changes that cause it"). The ground
// under a band's line is read at `pad(sm)` points more past each end of its stretch, the same whichever stretch asks, so
// two stretches meet at one height: smoothed over its own points alone, the next began up to 0.2 m higher, a step in the
// band and its fence at most joins. Smoothed as the ground's trend along the line (a mean of a mean, which keeps an even
// slope as it is) and over it how far the ground stands above that trend near each point (a max, then a mean), so a
// kerb's step, a bump or a bank's foot is passed in a ramp, and the band does not float up a slope as a plain max over
// the points either side lifted it (0.2 m on a climb). Built once, in the work queue: nothing a frame.

// points past each end a stretch reads for a smoothing of `sm` points either side
export const pad = (sm) => 4 * sm;

// raw: the ground's height at pad(sm) points before the stretch, its own points, and pad(sm) after; out: its own points'
export function edgeLevel(raw, sm) {
  const P = pad(sm), n = raw.length;
  const mean = (a, j) => { let s = 0, w = 0; for (let q = Math.max(0, j - sm); q <= Math.min(n - 1, j + sm); q++) { s += a[q]; w++; } return s / w; };
  const m1 = raw.map((_, j) => mean(raw, j)), base = m1.map((_, j) => mean(m1, j));
  const over = raw.map((r, j) => Math.min(0.5, Math.max(0, r - base[j])));
  const mx = over.map((_, j) => { let m = 0; for (let q = Math.max(0, j - sm); q <= Math.min(n - 1, j + sm); q++) m = Math.max(m, over[q]); return m; });
  const y = [];
  for (let j = P; j < n - P; j++) y.push(Math.max(raw[j] - 0.03, base[j] + mean(mx, j)));
  return y;
}
