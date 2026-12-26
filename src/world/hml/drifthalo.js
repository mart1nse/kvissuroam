// The drift course's glowing edges (Martin, 26 Dec 2026: "ahvenisto drift, perhaps show the halo edges for drift track too"): the bands of the
// circuit and of the rallycross (src/world/prn/rxhalo.js), in colours of their own, so that three tracks from one start line stay three to the eye:
// coral on the left, gold on the right. When they show is the drift run's to say (src/race/ahvdriftlap.js): round the paddock's loop whenever no
// lap has gone another way, and all round once a run has the track to itself.
//
// Its borders are the ones a run is judged by (`edge` in ahvenisto-drift.json), 1 m apart. Over the top of the loop the road is an open field of tarmac with nothing
// painted on its outside: a line eased from the wall's end to the circuit's edge leads over it there, fainter, and nobody is judged by it.
import * as THREE from 'three';
import { createRxHalo } from '../prn/rxhalo.js';
import DRIFT from './ahvenisto-drift.json';

const COLOURS = [new THREE.Color(0xff6c3a), new THREE.Color(0xffcf45)];
// where nothing is painted: the border's way from the course's middle (m) at some metres of the course, left and right
const GUIDE = [[[700, 3.6], [714, 5.1], [732, 6.3], [750, 7.3], [766, 8.5]], [[699, 7.3], [720, 8.3], [738, 10.4], [752, 9.2], [774, 10.1]]];
const SHY = 0.55;                          // how strong it is there

export function driftHalo(scene, world, circuit) {
  const M = DRIFT.mid, S = [0], n = M.length;
  for (let i = 1; i < n; i++) S.push(S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]));
  const len = Math.floor(S[n - 1]), pts = [], L = [], R = [], shy = [new Float32Array(len), new Float32Array(len)];
  const at = (s, out) => { let i = 0; while (i < n - 2 && S[i + 1] < s) i++; const t = (s - S[i]) / (S[i + 1] - S[i]); out[0] = M[i][0] + (M[i + 1][0] - M[i][0]) * t; out[1] = M[i][1] + (M[i + 1][1] - M[i][1]) * t; return i; };
  const guide = (G, s) => { for (let q = 0; q + 1 < G.length; q++) if (s >= G[q][0] && s <= G[q + 1][0]) return G[q][1] + (G[q + 1][1] - G[q][1]) * (s - G[q][0]) / (G[q + 1][0] - G[q][0]); return 0; };
  // (from the top of the loop the way home to the line is the circuit's straight: the circuit's own edges, as `home` has them for the judging)
  const straight = (x, z, nx, nz, k) => {
    let bi = 0, bd = 1e9; circuit.pts.forEach((p, i) => { const d = (p[0] - x) ** 2 + (p[1] - z) ** 2; if (d < bd) { bd = d; bi = i; } });
    const o = (circuit.pts[bi][0] - x) * nx + (circuit.pts[bi][1] - z) * nz;
    return k ? circuit.hw[bi] + o : circuit.hw[bi] - o;
  };
  const c = [0, 0], a = [0, 0], b = [0, 0], last = [0, 0];
  for (let s = 0; s < len; s++) {
    const i = at(s, c); at(Math.max(0, s - 3), a); at(Math.min(S[n - 1], s + 3), b);
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    pts.push([c[0], c[1]]);
    for (const k of [0, 1]) {
      const E = DRIFT.edge, t = (s - S[i]) / (S[i + 1] - S[i]), g = guide(GUIDE[k], s);
      let w = i + 1 < E.length ? (E[i][k] === 9 || E[i + 1][k] === 9 ? 0 : E[i][k] + (E[i + 1][k] - E[i][k]) * t) : straight(c[0], c[1], nx, nz, k);
      if (g) { w = g; shy[k][s] = 1; } else if (!w) w = last[k];
      last[k] = w;
      (k ? R : L).push(k ? [c[0] + nx * w, c[1] + nz * w] : [c[0] - nx * w, c[1] - nz * w]);
    }
  }
  return createRxHalo(scene, world, { course: { pts, L, R }, circuit, keep: (i, k) => 1 - (1 - SHY) * shy[k][i], colours: COLOURS, name: 'ahvenisto drift halo', band: 0.9, fence: 0.6, lift: 0.04, spread: 0.3, bandA: 0.5, smooth: 1, edge: 1.5, deck: 1 });
}
