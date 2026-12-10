// Corner cuts on the Audru circuit (Pärnu) that cost time, shared by the page (race.js) and the server (worker/index.js).
//
// Martin, 6 Dec 2026: "add cutting penalty when going more than 2m inside the apex with center of car", then "reduce the
// inside apex cutting by 1m": 1 m, then (11:44) "change the inside cut at audru 0.5 more lax. also the first meter if going
// over the inside cut line will be +2s and then will change to +5s": free to 1.5 m, +2 s to 2.5 m, +5 s past that. Each corner of the
// lap has its inside: a car whose middle goes more than APEX_OVER metres past the inside white line (the lap's edge on the
// corner's inside, HW from the lap's line), up to APEX_DEEP metres past it, has CUT_LIGHT seconds on its lap, or CUT_PEN
// when it went over APEX_OVER + APEX_STEP, once a lap for each corner (the bigger of the two) (as Pirita's cuts, src/race/piritacuts.js: race.js st.pen and the lap's `pen`; the server counts them
// again from the replay). Deeper than that the lap's hidden gates (src/race/lapgates.js, a gate every 10 m on the bends of
// this lap) do it: the lap is not counted.
//
// Where the car is: the nearest point of the lap's line, and how far to its side. Which side is a bend's inside comes from
// the lap's own line: at each lap point, how far the middle of the chord between the points 25 either side (about 50 m
// each way) lies to its side. Where that is BOW metres or more, that side is the inside: the corners (from the hairpin's
// 33 m to the start/finish bend's 6 m) and the gentle bends between them too (the long west side bows 3 m over 100 m; a
// straight line down it across the grass saved 11 m before the gentle bends counted). The sides as the lap's normal
// (t.z, -t.x) counts them: 1 left, -1 right (tools/race/build-audru.py, src/world/prn/audru.js).
import { redPenIn } from './audruredline.js';

export const CUT_PEN = 5, CUT_LIGHT = 2;
export const APEX_OVER = 1.5;          // m past the inside line before it counts (2, then 1 from 6 Dec 10:47, 1.5 from 11:44)
export const APEX_STEP = 1;            // m past APEX_OVER that cost CUT_LIGHT; further, CUT_PEN
export const APEX_DEEP = 30;           // m past it, and no further (a car out there is on another part of the lap's ground)
const W = 25;                          // lap points either side for the chord
const BOW = 1;                         // m the chord's middle lies to one side before that side is a bend's inside
const PAD = 4;                         // lap points either side of a bend that count with it
const MIN_RUN = 3;                     // lap points: a shorter run is no bend
// the bends: [first, last, side] in lap order (first > last: over the line)
export function bendsOf(P) {
  const N = P.length, side = new Int8Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i - W + N) % N], b = P[(i + W) % N], q = P[(i + 1) % N], o = P[(i - 1 + N) % N];
    const tx = q[0] - o[0], tz = q[1] - o[1], l = Math.hypot(tx, tz) || 1;
    const bow = ((a[0] + b[0]) / 2 - P[i][0]) * (tz / l) + ((a[1] + b[1]) / 2 - P[i][1]) * (-tx / l);
    side[i] = Math.abs(bow) >= BOW ? Math.sign(bow) : 0;
  }
  // (runs of one side, starting where the side changes so a run over the line is one)
  let s0 = 0;
  while (s0 < N && side[s0] === side[(s0 - 1 + N) % N]) s0++;
  const out = [];
  for (let k = 0; k < N;) {
    const i0 = (s0 + k) % N, sd = side[i0];
    let n = 1;
    while (n < N - k && side[(i0 + n) % N] === sd) n++;
    if (sd && n >= MIN_RUN) out.push([i0, (i0 + n - 1) % N, sd]);
    k += n;
  }
  return out;
}
// Bends shorter than their lap line says (Martin 10 Dec 2026, his pins on the penalty map: "shorten the end of this area to
// this point", "shorten the start of this area to this point"): the lap point a bend ends at (BEND_ENDS) or starts at
// (BEND_STARTS); past it, on to where the bend and its PAD ended (or before it, back to where they began), the inside is
// free. Ends: the long left after the bottom of the lap (508-655) at 640 (just past checkpoint 1), the north-east hairpin
// (996-1082) at 1061, the left by the pond (1142-1231) at 1208, the right-hander after it (1307-1382) at 1360. Starts:
// the north-east hairpin at 1011, the left by the pond at 1163, the left before the pit lane's way in (1261-1303) at 1279.
export const BEND_ENDS = [640, 1061, 1208, 1360];
export const BEND_STARTS = [1011, 1163, 1279];
const JUMP = 40;                       // m: a step longer than this (a car put somewhere else) starts the search anew

// lap: { pts, hw } (src/race/audru.json). Returns { cutsAt(x, z, margin, hint), cutsIn(xs, zs, margin), cutPenIn(xs, zs,
// margin), last, deep } where last is the lap point the last call found nearest (a hint for the next) and deep the bit of
// the corner the last call found cut past APEX_OVER + APEX_STEP (0 when none)
export function audruCuts(lap) {
  const P = lap.pts, HW = lap.hw, N = P.length;
  const NX = new Float64Array(N), NZ = new Float64Array(N), K = new Int8Array(N).fill(-1), S = new Int8Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], tx = b[0] - a[0], tz = b[1] - a[1], l = Math.hypot(tx, tz) || 1;
    NX[i] = tz / l; NZ[i] = -tx / l;
  }
  const bends = bendsOf(P);
  // (padded at both ends; where two bends' pads meet, the nearer bend's own points win: each bend's own points last)
  bends.forEach(([a, b, s], k) => { const n = (b - a + N) % N; for (let d = -PAD; d <= n + PAD; d++) { const i = (a + d + N) % N; if (K[i] < 0) { K[i] = k; S[i] = s; } } });
  bends.forEach(([a, b, s], k) => { const n = (b - a + N) % N; for (let d = 0; d <= n; d++) { const i = (a + d) % N; K[i] = k; S[i] = s; } });
  for (const e of BEND_ENDS) { const k = K[e]; if (k < 0) continue; for (let i = (e + 1) % N; K[i] === k; i = (i + 1) % N) K[i] = -1; }
  for (const e of BEND_STARTS) { const k = K[e]; if (k < 0) continue; for (let i = (e - 1 + N) % N; K[i] === k; i = (i - 1 + N) % N) K[i] = -1; }
  let last = -1, deep = 0;
  // the nearest lap point: all of them, or (a hint) the ones within 60 points of the last, which is enough while the car
  // moves less than JUMP between calls
  function nearest(x, z, hint) {
    let best = -1, bd = Infinity;
    const from = hint >= 0 ? hint - 60 : 0, to = hint >= 0 ? hint + 60 : N - 1;
    for (let j = from; j <= to; j++) {
      const i = (j + N) % N, d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }
  // how far the car at (x, z) is past corner k's inside line, or -1 when it is not over a corner's inside: [k, metres]
  function over(x, z, hint) {
    let i = nearest(x, z, hint);
    // (a hinted search that ended at its edge: the car has gone on further, or is elsewhere; look at all)
    if (hint >= 0 && Math.abs(((i - hint + N + N / 2) % N) - N / 2) >= 58) i = nearest(x, z, -1);
    last = i;
    if (K[i] < 0) return null;
    // (between the two lap points either side of it: the side of the nearer segment)
    const lat = ((x - P[i][0]) * NX[i] + (z - P[i][1]) * NZ[i]) * S[i] - HW[i];
    return [K[i], lat];
  }
  // the corners the car at (x, z) has cut, a bit each (margin: metres more before it counts)
  function cutsAt(x, z, margin = 0, hint = -1) {
    const o = over(x, z, hint);
    const m = o && o[1] > APEX_OVER + margin && o[1] < APEX_DEEP ? 1 << o[0] : 0;
    deep = m && o[1] > APEX_OVER + APEX_STEP + margin ? m : 0;
    return m;
  }
  // [corners cut, of them cut deep] (bits)
  function cutBits(xs, zs, margin) {
    let seen = 0, deeps = 0, h = -1;
    for (let i = 0; i < xs.length; i++) {
      if (i && Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > JUMP) h = -1;
      seen |= cutsAt(xs[i], zs[i], margin, h);
      deeps |= deep;
      h = last;
    }
    return [seen, deeps];
  }
  function cutsIn(xs, zs, margin = 0) {
    let n = 0;
    for (let b = cutBits(xs, zs, margin)[0]; b; b >>= 1) if (b & 1) n++;
    return n;
  }
  // (with Martin's red line beside the circuit, audruredline.js: its seconds once a lap, the car margin m past it)
  function cutPenIn(xs, zs, margin = 0) {
    let s = redPenIn(xs, zs, margin);
    const [b, d] = cutBits(xs, zs, margin);
    for (let k = 0; b >> k; k++) if (b & (1 << k)) s += d & (1 << k) ? CUT_PEN : CUT_LIGHT;
    return s;
  }
  return { cutsAt, cutsIn, cutPenIn, over, bends, get last() { return last; }, get deep() { return deep; } };
}
