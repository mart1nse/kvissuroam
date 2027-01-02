// The glowing edges of Biķernieki's drift course (src/world/prn/rxhalo.js draws them as every track's there, thin and low), in the drift courses' own two colours (Ahvenisto's):
// coral on the left, gold on the right. Down to the fork they are the circuit's painted edges; round the loop the outside is its wall and the inside the line the stacks and
// cones leave open. When they show is the run's to say (src/race/driftlap.js).
import * as THREE from 'three';
import { createRxHalo } from '../prn/rxhalo.js';
import DRIFT from './bikernieki-drift.json';

const COLOURS = [new THREE.Color(0xff6c3a), new THREE.Color(0xffcf45)];
const GAP = 0.15, LEAD = 8;                                    // m a zone's outline stands inside its border (drift/course.py); m over which the band comes onto a zone's own edge
const FACE = 0.9, OPEN = 6.2, MOST = 11, LOOSE = 7.7;           // m the band stands off the loop's wall, past the rubber at its foot; half the road where nothing bounds it; no border further off than this; past this far inside the loop it is the apron's corner, no edge

// where a line across the course from its middle meets a border: m, 0 none
function across(line, x, z, nx, nz) {
  let best = 0;
  for (let i = 1; i < line.length; i++) {
    const [ax, az] = line[i - 1], bx = line[i][0] - ax, bz = line[i][1] - az, det = bx * nz - bz * nx;
    if (Math.abs(det) < 1e-6) continue;
    const px = ax - x, pz = az - z, w = (bx * pz - bz * px) / det, t = (nx * pz - nz * px) / det;
    if (t >= 0 && t <= 1 && w > 0 && w < MOST && (!best || w < best)) best = w;
  }
  return best;
}
export function driftEdges(circuit) {
  const M = DRIFT.mid, E = DRIFT.edge, S = [0], n = M.length;
  for (let i = 1; i < n; i++) S.push(S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]));
  const len = Math.floor(DRIFT.marks[3]), pts = [], W = [new Float64Array(len), new Float64Array(len)], shy = [new Float32Array(len), new Float32Array(len)], N = [];
  let i = 0;
  const hw = circuit.hw, near = (x, z) => { let bi = 0, bd = 1e9; circuit.pts.forEach((p, k) => { const d = (p[0] - x) ** 2 + (p[1] - z) ** 2; if (d < bd) { bd = d; bi = k; } }); return hw[bi] + Math.sqrt(bd); };
  for (let s = 0; s < len; s++) {
    while (i < n - 2 && S[i + 1] < s) i++;
    const t = (s - S[i]) / (S[i + 1] - S[i]), a = M[Math.max(0, i - 1)], b = M[Math.min(n - 1, i + 2)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    const x = M[i][0] + (M[i + 1][0] - M[i][0]) * t, z = M[i][1] + (M[i + 1][1] - M[i][1]) * t;
    pts.push([x, z]); N.push([nx, nz]);
    for (const k of [0, 1]) {
      const e = E[i], f = E[Math.min(E.length - 1, i + 1)];
      let w = 0;
      if (k && s > DRIFT.fork) w = Math.max(0, across(DRIFT.loop, x, z, nx, nz) - FACE);
      if (!w && e[k] !== 9 && f[k] !== 9 && (k || s < DRIFT.fork + 20 || Math.max(e[k], f[k]) < LOOSE)) w = Math.min(MOST, e[k] + (f[k] - e[k]) * t);
      if (!w && s < DRIFT.fork) w = near(x, z);
      W[k][s] = w;
    }
  }
  // (nothing there: eased from the last border to the next, fainter)
  for (const k of [0, 1]) {
    const Q = W[k];
    for (let s = 0; s < len; s++) if (!Q[s]) {
      let e = s; while (e < len && !Q[e]) e++;
      const a = s ? Q[s - 1] : OPEN, b = e < len ? Q[e] : OPEN;
      for (let j = s; j < e; j++) { const u = (j - s + 1) / (e - s + 1), far = Math.min(j - s, e - 1 - j), o = Math.min(1, far / 12); Q[j] = (a + (b - a) * u) * (1 - o) + OPEN * o; shy[k][j] = 1; }
      s = e;
    }
    // (a step between two borders is led over some metres)
    for (let r = 0; r < 14; r++) for (let s = 1, p = Q[0]; s < len - 1; s++) { const v = (p + Q[s] * 2 + Q[s + 1]) / 4; p = Q[s]; Q[s] = v; }
  }
  // Beside the long zone on the straight the band goes along that zone's own outer side, one even curve where the painted border has a corner (Martin, 2 Jan 2027: "align the
  // right yellow line also w the blue edge"; `even_strip` in tools/riga/bikernieki/drift/course.py), and comes onto it over some metres from both ends.
  const Z = DRIFT.zones.find(([n]) => n === 4)[1], rim = Z.slice(0, Z.length / 2), add = new Float64Array(len);
  let first = -1, last = -1;
  for (let s = 0; s < len; s++) {
    const w = Math.hypot(rim[0][0] - pts[s][0], rim[0][1] - pts[s][1]) < 80 ? across(rim, pts[s][0], pts[s][1], N[s][0], N[s][1]) : 0;
    if (w) { if (first < 0) first = s; last = s; add[s] = w + GAP - W[1][s]; }
  }
  for (let j = 1; j < LEAD; j++) { const u = j / LEAD, k = 1 - u * u * (3 - 2 * u); add[first - j] = add[first] * k; add[last + j] = add[last] * k; }
  for (let s = 0; s < len; s++) W[1][s] += add[s];
  const side = (k) => pts.map(([x, z], s) => [x + N[s][0] * W[k][s] * (k ? 1 : -1), z + N[s][1] * W[k][s] * (k ? 1 : -1)]), L = side(0), R = side(1);
  // Nothing of it lies across the circuit's road, neither where the course leaves it nor where it comes back to it: a border ends at the road's edge (Martin, 2 Jan 2027: "drift
  // track halos extend to the main track and go over it to the grass"). Down to the fork it is the road's own edge.
  const fork = pts[Math.round(DRIFT.fork)], far = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]), road = [];
  circuit.pts.forEach((p, k) => { if (Math.min(far(p, fork), far(p, pts[len - 1])) < 60) road.push([p[0], p[1], hw[k]]); });
  const into = (q) => { let v = -9; for (const p of road) v = Math.max(v, p[2] - far(p, q)); return v; };          // m inside the road's edge
  const keep = [L, R].map((B, k) => {
    const on = B.map((q, s) => (s < DRIFT.fork - 17 ? 1 : Math.min(1, Math.max(0, 1.5 - into(q)))));
    return on.map((_, s) => { let a = 0; for (let j = -3; j <= 3; j++) a += on[Math.min(len - 1, Math.max(0, s + j))]; return (a / 7) * (1 - 0.5 * shy[k][s]) * Math.min(1, s / 6, (len - 1 - s) / 6); });      // (and eased in and out over its first and last metres)
  });
  return { pts, L, R, keep };
}
export function createBikDriftHalo(scene, world, circuit, small) {
  const { pts, L, R, keep } = driftEdges(circuit);
  return createRxHalo(scene, world, { course: { pts, L, R }, circuit, open: true, keep: (i, k) => keep[k][i], colours: COLOURS, name: 'bikernieki drift halo', ...(small || {}) });
}
