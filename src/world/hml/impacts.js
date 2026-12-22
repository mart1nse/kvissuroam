// Where cars leave the Ahvenisto lap and hit its barriers (Martin, 22 Dec 2026: "find a few places where the barriers might
// also have some more wear and perhaps some impact stripes"). Plain sums, no three.js, so the page (src/world/hml/ahvenisto.js,
// wear.js: the scrapes and the bent rail) and the bake of the tyre marks that lead there (tools/fin/ahvenisto-line.py, through
// `node tools/fin/ahvenisto-hits.mjs`) agree on the places.

// how sharply the road turns ahead of each lap point: radians between its next 10 m and the 10 m after them
export function turnAhead(P) {
  const N = P.length, turn = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[i], b = P[(i + 5) % N], c = P[(i + 10) % N];
    const h1 = Math.atan2(b[0] - a[0], b[1] - a[1]), h2 = Math.atan2(c[0] - b[0], c[1] - b[1]);
    let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    turn[i] = Math.abs(d);
  }
  return turn;
}

// At each sharp bend, a car that never turned in goes straight on from its braking point, and one that turned too late
// runs wide after the apex; the first barrier on either way is where it is hit. P the lap's points, turn as above, runs
// the barriers' { pts }. At most `most`, the sharpest bends first, no two within 22 m along one barrier; and two old ones
// along the pit wall, where cars come out of the last bend: [{ run, at (m along it), hard 0..1, flip, s, from (the lap
// point the car left the road by) }]
export function impactPlaces(P, turn, runs, most = 10) {
  const N = P.length, peaks = [], out = [];
  for (let i = 0; i < N; i++) {
    if (turn[i] < 0.13) continue;
    let top = true;
    for (let k = 1; k <= 14 && top; k++) if (turn[(i + k) % N] > turn[i] || turn[(i + N - k) % N] >= turn[i]) top = false;
    if (top) peaks.push(i);
  }
  peaks.sort((a, b) => turn[b] - turn[a]);
  const ray = (i, j, far) => {
    const o = P[(i + N) % N], q = P[(j + N) % N], l = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, dx = (q[0] - o[0]) / l, dz = (q[1] - o[1]) / l;
    let best = null, bt = far;
    for (const run of runs) {
      let along = 0;
      for (let k = 0; k + 1 < run.pts.length; k++) {
        const a = run.pts[k], b = run.pts[k + 1], ex = b[0] - a[0], ez = b[1] - a[1], el = Math.hypot(ex, ez), det = dx * -ez + dz * ex;
        if (Math.abs(det) > 1e-6) {
          const rx = a[0] - o[0], rz = a[1] - o[1], t = (rx * -ez + rz * ex) / det, u = (dx * rz - dz * rx) / det;
          if (t > 4 && t < bt && u >= 0 && u <= 1) { bt = t; best = { run, at: along + u * el, flip: dx * ex + dz * ez < 0 }; }
        }
        along += el;
      }
    }
    return best;
  };
  for (const i of peaks) {
    for (const [a, b, far] of [[i - 8, i - 5, 70], [i + 3, i + 5, 60]]) {
      const h = ray(a, b, far);
      if (!h || out.length >= most || out.some((o) => o.run === h.run && Math.abs(o.at - h.at) < 22)) continue;
      out.push({ ...h, hard: Math.min(1, 0.62 + turn[i] * 0.9), s: i, from: (b + N) % N });
    }
  }
  const pit = runs.find((r) => r.kind === 'wall' && r.from > N / 2);
  if (pit) out.push({ run: pit, at: 26, hard: 0.7, flip: false, s: pit.from, from: (pit.from + 4) % N }, { run: pit, at: 122, hard: 0.55, flip: true, s: pit.from, from: (pit.from + 48) % N });
  return out;
}
