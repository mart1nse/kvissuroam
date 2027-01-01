// The hidden gates of the Toomemägi lap (Martin, 24 Nov 2026: a player went up Kroonuaia from the Jakobi
// crossing, touched the river checkpoint, turned round and came back down, skipping Lai and the river loop;
// another drove the river loop backwards). Four checkpoints said nothing about the way between them, so the lap
// now has a gate about every 50 m along it as well, and they must be passed in order: a gate reached while two
// or more earlier ones are still missing is a short cut (or the wrong way round). One missed gate is forgiven
// when the next one is passed.
//
// A gate is a line across the road (the checkpoints too), crossed on the way the car moved since the last frame,
// so a slow frame cannot jump one. Going wide must not cost the lap (Martin, 24 Nov: "if you go off onto the grass
// without gaining an advantage"), so a gate reaches WIDE metres beyond the road; on the inside of a bend only
// INSIDE metres, where leaving the road would be a short cut over the corner. Neither end comes nearer than CLEAR
// to another part of the lap, and where the lap passes too close to itself (the Jakobi crossing it drives twice,
// the start line) there is no gate.
//
// Touching a gate too early cancels the lap at once where the gate lies well away from any other part of the lap
// (only a short cut gets there); one nearer (going on up Kroonuaia past the Jakobi crossing that the lap turns at
// the first time) is only not counted, so overshooting a corner and coming back stays free. Either way the finish
// reached with gates missing does not count.
//
// Shared by the game (race.js) and the server's replay check (worker/index.js), so both judge the same way.
import { KOSE_IN, MERI_IN, meriIn, RUMMU_IN } from './piritaedge.js';
import { raplaGatesSteps } from './raplagates.js';
import { ahvLimits } from './ahvlimits.js';
import { thunderLimits } from './thunderlimits.js';
import { bikLimits } from './biklimits.js';
import { trackLimits } from './raplalimits.js';
const CROSS_CLEAR = 16;    // m: no Ahvenisto gate this near the other road where the lap crosses itself
// Biķernieki's and Ahvenisto's circuits: metres past the limit a gate reaches on a bend's inside too (Martin, 1 Jan 2027, of laps cancelled for running a little wide: ".5s alreayd is
// quite a hefty fine", and the same day of 8 m: "the 8m change on bikernieki circuit and ahvenisto circuit. the others are short ones anyway"). Of 65 laps players lost so at Ahvenisto
// 49 count with it, and none of those had won more than its seconds. Further in is a short cut still.
const WIDE_IN = 8;
const AHV_OWN = 1.5;       // m past the ground Martin gave each part (ahvrelax.js, bikrelax.js) its gates always reach

export const WIDE = 50;             // metres beyond the road a gate reaches
export const INSIDE = 14;           // ... on the inside of a bend
export const GATE_STEP = 25;        // points between gates (about 51 m)
const BEND = 4;                     // metres the lap bows over 50 m either side before a gate counts as on a bend
const CLEAR = 18;                   // metres between a gate's end and any other part of the lap, beyond its road
const STRICT = 60;                  // ... and from this far on, touching it out of order cancels the lap at once
const APART = 150;                  // metres along the lap before a point counts as another part of it
const NEAR_CP = 12;                 // points: no hidden gate this close to a checkpoint
const NEAR_START = 25;              // points: nor this close to the start/finish line
const MIN_REACH = 4;                // metres beyond the road a gate reaches at the least (else there is none)
// Pirita-Kose (Martin, 29 Nov 2026: "make sure you complete the lap in the correct order without skipping some parts"):
// the lap never comes near itself, so its only short cuts are over the inside of its corners, and with a gate only every
// 50 m, one of them forgiven, a car could leave out a corner's whole inside (the turn onto Merivälja tee by about 40 m,
// Rummu kurv by 30, Kose kurv by 20). On its bends a gate stands every BEND_STEP points (about 10 m) instead, so a car
// more than INSIDE metres over a corner's inside misses several in a row. A few metres off the inside stay free ("takin
// 10m from inside a corner is fine"). Toomemägi keeps its gates as they were.
const BEND_STEP = { 'Pirita-Kose': 5 };
const BEND_D = 1.5;                 // there BEND is this (a long gentle bend: 50 m over its inside cut 10 m off it)
const BEND2 = 1;                    // ... and bowing this much over 20 m either side is a bend too (the two bends of an S)
// Its three sharp corners: the lap's own line turns in a few metres there, so gates square to it would meet a few metres
// inside, where the real corner is still asphalt (its inside edges, piritaedge.js). There the inside of the corner is
// free up to INSIDE metres past that edge: up to a line that keeps INSIDE metres from the road it comes from, then from
// the road it goes on to, the two meeting behind the corner. Over such a corner a gate runs from the lap's line through the
// nearest point of the edge to that line, and each ends on it no nearer the start of the corner than the one before, so no
// two of them cross: a car anywhere inside the line crosses them all in turn, and one beyond it misses several.
const NEAR_CORNER = 10;             // lap points
const CORNERS = {
  'Pirita-Kose': () => [
    { i0: KOSE_IN.i0, i1: KOSE_IN.i1, edge: KOSE_IN.edge.slice().reverse() },
    { i0: MERI_IN.i0, i1: MERI_IN.i1, edge: Array.from({ length: 21 }, (_, k) => meriIn(k / 20).slice(0, 2)) },
    { i0: RUMMU_IN.from, i1: RUMMU_IN.end, edge: RUMMU_IN.arc },
  ],
};
// the point of a line (polyline) nearest (x, z): [x, z, distance]
function nearestOn(line, x, z) {
  let best = null;
  for (let j = 0; j + 1 < line.length; j++) {
    const a = line[j], b = line[j + 1], dx = b[0] - a[0], dz = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
    const px = a[0] + dx * t, pz = a[1] + dz * t, d = Math.hypot(px - x, pz - z);
    if (!best || d < best[2]) best = [px, pz, d];
  }
  return best;
}
// a corner's limit line in the lap's direction, with the distance along it of each point: INSIDE metres past the lap's own
// inside edge up to the corner, then past its real edge's first piece, run on until it meets the same past the last piece,
// then past the lap's edge again
function limitOf(c, P, HW) {
  const e = c.edge, n = e.length, N = P.length;
  // (each piece moved away from the lap where it runs beside it: the first from the corner's first lap point, the last
  // from its last)
  const off = (a, b, p) => {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
    let nx = -dz / l, nz = dx / l;
    if ((a[0] - p[0]) * nx + (a[1] - p[1]) * nz < 0) { nx = -nx; nz = -nz; }
    return { x: a[0] + nx * INSIDE, z: a[1] + nz * INSIDE, dx: dx / l, dz: dz / l };
  };
  const A = off(e[0], e[1], P[c.i0]), B = off(e[n - 2], e[n - 1], P[c.i1]);
  const den = A.dx * B.dz - A.dz * B.dx;
  const t = ((B.x - A.x) * B.dz - (B.z - A.z) * B.dx) / den;
  const Q = [A.x + A.dx * t, A.z + A.dz * t];
  // the lap's inside edge moved INSIDE metres on, at lap point i (the inside: the side of the corner's edge)
  const lapOff = (i, ref) => {
    const p = P[i], q = P[Math.min(N - 1, i + 2)], o = P[Math.max(0, i - 2)];
    let nx = -(q[1] - o[1]), nz = q[0] - o[0];
    const l = Math.hypot(nx, nz);
    nx /= l; nz /= l;
    if ((ref[0] - p[0]) * nx + (ref[1] - p[1]) * nz < 0) { nx = -nx; nz = -nz; }
    return [p[0] + nx * (HW[i] + INSIDE), p[1] + nz * (HW[i] + INSIDE)];
  };
  const before = [], after = [];
  for (let i = Math.max(0, c.i0 - 3 * NEAR_CORNER); i < c.i0; i += 2) before.push(lapOff(i, e[0]));
  for (let i = c.i1 + 2; i <= Math.min(N - 1, c.i1 + 3 * NEAR_CORNER); i += 2) after.push(lapOff(i, e[n - 1]));
  const line = [...before, [A.x, A.z], Q, [B.x, B.z], ...after];
  const at = [0];
  for (let j = 1; j < line.length; j++) at.push(at[j - 1] + Math.hypot(line[j][0] - line[j - 1][0], line[j][1] - line[j - 1][1]));
  return { line, at };
}
// where the ray from (x, z) through (ex, ez) first meets the limit line, as distance along it (null if it never does)
function onLimit(L, x, z, ex, ez) {
  const dx = ex - x, dz = ez - z;
  let best = null;
  for (let j = 0; j + 1 < L.line.length; j++) {
    const a = L.line[j], b = L.line[j + 1], sx = b[0] - a[0], sz = b[1] - a[1];
    const den = dx * sz - dz * sx;
    if (Math.abs(den) < 1e-9) continue;
    const t = ((a[0] - x) * sz - (a[1] - z) * sx) / den, u = ((a[0] - x) * dz - (a[1] - z) * dx) / den;
    if (t > 0 && u >= 0 && u <= 1 && (!best || t < best.t)) best = { t, s: L.at[j] + u * (L.at[j + 1] - L.at[j]) };
  }
  return best && best.s;
}
// the point of the limit line at distance s along it
function limitAt(L, s) {
  let j = 0;
  while (j + 2 < L.line.length && s > L.at[j + 1]) j++;
  const f = (s - L.at[j]) / (L.at[j + 1] - L.at[j]), a = L.line[j], b = L.line[j + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
}

// [{ i, x, z, ax, az, bx, bz, cp, strict }] in lap order: a..b the line across the road (a on the right),
// cp the checkpoint's number (0..), or -1 for a hidden gate
export function lapGates(track) {
  const out = [];
  for (const _ of lapGatesSteps(track, out));      // eslint-disable-line no-unused-vars
  return out;
}

// the same as a job for the work queue (about 40 ms in all, 75 for Pirita-Kose): fills out, yielding after each gate
export function* lapGatesSteps(track, gates) {
  // (Rapla's kart track has its own, a gate every 10 m: raplagates.js)
  // (and the Ahvenisto circuit, Martin 21 Dec 2026: "the usual gates", with its own limits and its crossing left alone)
  if (track.name === 'Rapla') { yield* raplaGatesSteps(track, gates); return; }
  if (track.name === 'Ahvenisto') { yield* raplaGatesSteps(track, gates, ahvLimits(track), CROSS_CLEAR, AHV_OWN, undefined, WIDE_IN); return; }
  if (track.name === 'Helsinki Thunder') { yield* raplaGatesSteps(track, gates, thunderLimits(track)); return; }
  // (Biķernieki's rallycross, where Riga's races are: as far out as its own lap allows before it is lost, rxrules.js FAR_OUT)
  if (track.name === 'Bikernieki RX') { yield* raplaGatesSteps(track, gates, trackLimits(track, { free: 0.5 }), 0, -Infinity, 20); return; }
  if (track.name === 'Bikernieki') { yield* raplaGatesSteps(track, gates, bikLimits(track), 0, AHV_OWN, undefined, WIDE_IN); return; }
  const P = track.pts, HW = track.hw, N = P.length, CP = track.checkpoints;
  const bendStep = BEND_STEP[track.name] || GATE_STEP, dense = bendStep < GATE_STEP;
  const corners = (CORNERS[track.name]?.() || []).map((c) => ({ ...c, L: limitOf(c, P, HW), s: -Infinity }));
  const s = [0];
  for (let i = 1; i < N; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const L = track.length;
  const along = (a, b) => { const d = Math.abs(s[a] - s[b]); return Math.min(d, L - d); };
  const at = (i) => P[(i % N + N) % N];
  for (let i = 0; i < N; i++) {
    const k = CP.indexOf(i);
    if (k < 0 && (i % bendStep || i < NEAR_START || i > N - NEAR_START || CP.some((c) => Math.abs(c - i) < NEAR_CP))) continue;
    // (square to the lap over 6 points, or over 16 on a circuit with more gates: there a jog in the lap's line, where two of
    // the map's roads meet off line, would turn them across each other)
    const p = P[i], q = at(i + (dense ? 8 : 3)), o = at(i - (dense ? 8 : 3));
    let tx = q[0] - o[0], tz = q[1] - o[1];
    const tl = Math.hypot(tx, tz) || 1;
    tx /= tl; tz /= tl;
    const nx = -tz, nz = tx;                     // to the right of the way the lap goes
    // the bend: the chord 25 points either side bows to its inside
    const a = at(i - 25), b = at(i + 25);
    const bow = ((a[0] + b[0]) / 2 - p[0]) * nx + ((a[1] + b[1]) / 2 - p[1]) * nz;   // > 0: the inside is right
    // (and over 20 m: the bends of an S, where the long chord hardly bows; on a circuit with more gates on its bends)
    const a2 = at(i - 10), b2 = at(i + 10);
    const bow2 = dense ? ((a2[0] + b2[0]) / 2 - p[0]) * nx + ((a2[1] + b2[1]) / 2 - p[1]) * nz : 0;
    const inside = Math.abs(bow) > (dense ? BEND_D : BEND) ? Math.sign(bow) : Math.abs(bow2) > BEND2 ? Math.sign(bow2) : 0;
    // (the gates in between, on such a circuit: only where it bends)
    if (k < 0 && i % GATE_STEP && !inside) continue;
    // the other parts of the lap near this one
    const far = [];
    for (let j = 0; j < N; j++) if (along(i, j) >= APART && Math.hypot(P[j][0] - p[0], P[j][1] - p[1]) < HW[i] + WIDE + 60) far.push(j);
    const roomAt = (x, z) => { let m = Infinity; for (const j of far) m = Math.min(m, Math.hypot(P[j][0] - x, P[j][1] - z) - HW[j]); return m; };
    // how far out the gate can reach on one side (sg 1 right, -1 left), beyond the road
    const reach = (sg) => {
      const want = inside === sg ? INSIDE : WIDE;
      let r = -1;
      for (let d = 0; d <= want; d += 2) {
        if (roomAt(p[0] + nx * sg * (HW[i] + d), p[1] + nz * sg * (HW[i] + d)) < CLEAR) break;
        r = d;
      }
      return r;
    };
    const rr = reach(1), rl = reach(-1);
    if (k < 0 && (rr < MIN_REACH || rl < MIN_REACH)) continue;
    const er = HW[i] + Math.max(rr, 0), el = HW[i] + Math.max(rl, 0);
    const g = { i, x: p[0], z: p[1], ax: p[0] + nx * er, az: p[1] + nz * er, bx: p[0] - nx * el, bz: p[1] - nz * el, cp: k };
    // the nearest other road to any point of the gate
    let room = Infinity;
    for (let d = -el; d <= er; d += 2) room = Math.min(room, roomAt(p[0] + nx * d, p[1] + nz * d));
    g.strict = k >= 0 || room >= STRICT;
    // over a sharp corner the inside end is on the corner's limit line, no nearer its start than the gate before's: on
    // the line from the lap through the nearest point of the corner's edge, and a few gates either side of the corner
    // (whose lines would cross those of its first and last) straight across the lap as the others
    const c = corners.find((c) => i >= c.i0 - NEAR_CORNER && i <= c.i1 + NEAR_CORNER);
    if (c) {
      const [ex, ez] = nearestOn(c.edge, p[0], p[1]);
      const sg = (ex - p[0]) * nx + (ez - p[1]) * nz > 0 ? 1 : -1;
      const on = i >= c.i0 && i <= c.i1 ? onLimit(c.L, p[0], p[1], ex, ez) : onLimit(c.L, p[0], p[1], p[0] + nx * sg, p[1] + nz * sg);
      if (on != null || c.s > -Infinity) {
        c.s = Math.max(c.s, on ?? c.s);
        const [x, z] = limitAt(c.L, c.s);
        if (sg > 0) { g.ax = x; g.az = z; } else { g.bx = x; g.bz = z; }
      }
    }
    gates.push(g);
    yield;
  }
}

// Two gates and more left out for good: the car, at lap point i, is LATE points (50 m) and more past the second one it has not been through. So a short cut is told where it was made, not
// at the next checkpoint or the finish (Biķernieki, 1 Jan 2027). Not over 300 m on, which is another part of the lap.
const LATE = 25, FAR = 150;
export const leftOut = (G, gate, i) => gate + 1 < G.length && i - G[gate + 1].i >= LATE && i - G[gate + 1].i <= FAR;

// does the move from (ax, az) to (bx, bz) cross the gate's line?
export function throughGate(g, ax, az, bx, bz) {
  const cr = (px, pz, qx, qz, rx, rz) => (qx - px) * (rz - pz) - (qz - pz) * (rx - px);
  const d1 = cr(g.ax, g.az, g.bx, g.bz, ax, az), d2 = cr(g.ax, g.az, g.bx, g.bz, bx, bz);
  if ((d1 > 0 && d2 > 0) || (d1 < 0 && d2 < 0)) return false;
  const d3 = cr(ax, az, bx, bz, g.ax, g.az), d4 = cr(ax, az, bx, bz, g.bx, g.bz);
  return !((d3 > 0 && d4 > 0) || (d3 < 0 && d4 < 0)) && !(d1 === 0 && d2 === 0);
}
