// The Pirita velodrome and the left side of Rummu tee from the lap's start up to it (Martin, 30 Nov 2026, with Street
// View shots of June 2024 and March 2023, and the Maa-amet / Tallinna Strateegiakeskus oblique air photos: "detail the
// pirita track spawning area up to the velodroom, main focus on left hand side", then "detail the velodrome aswell,
// with the texture on the bankings, the viewing area with chairs and the football field in the middle").
//
// Measured on the Maa-amet 10 cm air photo (the oval fitted as two superellipses, the pitch's lines by profiles):
//   - the track: concrete, banked about 4.6 m on the curves and 1.9 m on the straights, 9 to 12.5 m across in plan,
//     a pale blue band along its inside with white kerb stones, the black, red and blue lines, joints across it every
//     few metres; its outside a green boarded wall. The cars feel the banking (world.addBump over the map's own
//     coarser ground).
//   - the field: artificial turf, a 90 x 49 m pitch with its lines, two full goals and small ones, benches; the grass
//     at the north-east end with its little asphalt loop, and the ramp down to the tunnel under the track.
//   - the stands: the open one on the west straight (white, blue, blue, blue, white blocks of plastic seats on
//     concrete steps, a walkway along the wall), the one on the east straight in front of the main building (blue and
//     white blocks). Floodlight masts at the four corners (their places guessed; the one by the main building is in
//     a shot).
//   - the main building's south end, Pirita Spordikeskus: white, the pine and swoosh logo, the big window, the
//     Rattapood shop's door and sign, the stair up its side.
// The start area (left of the road as the lap runs), from the shots:
//   - the kiosk shelter: a long flat concrete roof on square pillars, the limestone kiosk at its north end with its
//     counter, posters and the orange SB sign on the roof, the limestone end wall; picnic tables, a bench, a bin and
//     two boulders under and by it; the curved limestone wall from its end towards the road; the hedges along the
//     road; boulders and a notice board among the pines towards the velodrome, boulders along the path round it.
// Nothing on the road or the lap's line; no parked cars. Built in steps through the work queue when the car comes
// within 480 m, the small things hidden again beyond 420 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { paintPill, sharpSign, signOver } from '../neonpill.js';
import { setHouseColours, addHouseColours, leafyPlants, lawnTex } from '../streetkit.js';
import { painterFor, wallQuads, flatPaint, instanced } from './culture.js';
import { thinFade, THIN_ON, THIN_W } from '../thinfade.js';
import LAP from '../../race/pirita.json';
import { TALLINN, TLN_PREVIEW } from '../../city.js';
import { askBake, bakedModels } from './bake.js';
import { startModels, veloModels } from './veloblend.js';
import { surfaceStrip, surfaceArea, SURFACE } from '../data.js';
import { haloLines } from './velohalo.js';
import { createVeloLine } from './veloline.js';
import { veloSheen, VELO_SHEEN } from './velosheen.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { RICH_TALLINN } from '../../city.js';
import { fieldLitterOn, lawnFloorOn } from '../terrain.js';
import { TRACK_WOODS } from '../trackwoods.js';
// the laid lawns round the velodrome take the lap's floor as the ground under them would (lawnFloorOn in terrain.js)
const laidLawn = (m) => (RICH_TALLINN && TRACK_WOODS ? lawnFloorOn(m) : m);
// (Rapla's tall grass on the field: the richer look only)
const VELO_GRASS = RICH_TALLINN && typeof location !== 'undefined' && !/[?&]tallgrass=0/.test(location.search);
import { buildArch } from '../../race/arch.js';
import { FIN_U, FIN_V0, FIN_V1 } from '../../race/velorules.js';

// ---------------------------------------------------------------- the oval, in its own frame (u along, v across)
const C = [-849.67, -9.96];                          // the middle of the oval
const CS = 0.6917, SN = -0.7222;                      // the long axis (u) on the map: (CS, SN); v: (-SN, CS), towards the main building
const IN = [58.7, 30.6, 3.26];                        // the track's inside edge (the turf's edge): superellipse half axes and power
const OUT = [71.8, 40.8, 2.86];                       // its outside edge (the wall)
const toXZ = (u, v) => [C[0] + u * CS - v * SN, C[1] + u * SN + v * CS];
const toUV = (x, z) => { const dx = x - C[0], dz = z - C[1]; return [dx * CS + dz * SN, -dx * SN + dz * CS]; };
const se = (t, [a, b, n]) => (Math.abs(Math.cos(t) / a) ** n + Math.abs(Math.sin(t) / b) ** n) ** (-1 / n);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// how high the banking rises at the wall, by the way round (t: the angle in the u, v frame)
const rise = (t) => 1.9 + 2.7 * smooth(0.45, 0.92, Math.abs(Math.cos(t)) * se(t, IN) / IN[0]);
// the track's surface over the field's level, s from 0 (inside) to 1 (the wall)
const bank = (s, t) => { s = Math.max(0, s); return 0.06 + rise(t) * (0.12 * s + 0.88 * s ** 1.4); };
// its slope at the top (m a metre outwards; w: the track's width there)
const topSlope = (t, w) => (rise(t) * (0.12 + 0.88 * 1.4)) / w;
// the pitch: its middle, half length and half width (the goal lines 90 m apart, the touchlines 49 m)
// (85 m long, its east goal line where it was: 2.5 m shorter at the west end, for the wide tunnel's ramp beside it)
const PITCH = { u: -1.65, v: -0.25, hl: 42.5, hw: 24.45 };
const BOX = [-1.0, -42, 196, 196];                    // (the oval's box round its middle, for the bump: u0.., size; with the bank behind the top)
// the access tunnel (Martin 30 Nov 2026: "build the access tunnel under the velodrome"): down a ramp in the field at
// the north-east end, under the banking and the path round the oval, up a curved ramp east of the main building (the
// 2024 air photo, the map's 2 m ground, which shows both ramps as dips, and the outer ramp's walls in the map's own
// wall lines). pts: its middle line in (u, v), the ramp's top in the field first; bottom, in, out: which of them is the
// inner ramp's foot and the two mouths. hw, wall: half its clear width and its walls' thickness, in the field's ramp
// and in the outer one (from one to the other along the passage); DEPTH: its floor under the field; CLEAR: floor to
// ceiling; hole: the field's grass left out over the ramp (a polygon in (u, v)).
const TUN = {
  pts: [[46.5, 8], [46.5, 15], [46.5, 21.5], [46.5, 24.8], [47.9, 30.5], [50.6, 39.5], [53, 45], [53.75, 47.6], [53.7, 50.8], [52.5, 55], [50.3, 59.6], [44, 62.2], [36, 64.9], [33.5, 65.5]],
  bottom: 2, in: 3, out: 7, hw: [2.5, 2.25], wall: [0.5, 0.3], DEPTH: 2.65, CLEAR: 2.6, hole: [[43.5, 8], [49.5, 8], [49.5, 99], [43.5, 99]],
  verge: 'grass',
};
// the wide tunnel under the west end (Martin 1 Dec 2026: from the start "turn slightly left to the velodrome ... drive
// under the shorter side of the track via a bit wider tunnel"): 7 m clear, from beside the west goal (the field's ramp
// along the end, v 8..16, clear of the goal; its mouth in the field, so no open ramp reaches under the track's inside
// edge: Martin 1 Dec), under the banking and the bank outside the wall, up through the forecourt,
// its top end turned towards the start to meet a car leaving Rummu tee half left (the drive on to the road: DRIVE)
const TUN2 = {
  pts: [[-44.5, 12], [-48, 12], [-52, 12], [-56.3, 12], [-66, 12], [-76.5, 11.5], [-82, 10], [-88, 7], [-94, 3.5]],
  bottom: 3, in: 3, out: 5, hw: [3.5, 3.5], wall: [0.5, 0.5], DEPTH: 2.5, CLEAR: 2.45,
  // (the field's ramp flared out towards +v, 6 m wider at its top, tapering to nothing at the mouth: up it a car can
  // head off half left over the grass to the banking, Martin 1 Dec 2026; and 4 m towards -v too, "a bit less turning
  // on grass" the other way; hole: the grass left out, a convex polygon in (u, v)); widenR: the passage itself 2 m wider
  // on that side (the right going in to the field) from 2 to 10 m in from the outer mouth on, the flare growing from
  // it (Martin 1 Dec: "widen the right hand side of the main new tunnel to velodroom")
  flare: 6, flareR: 4, widenR: 2, hole: [[-56.5, 6.07], [-44.5, 4], [-44.5, 22], [-56.3, 16], [-56.5, 15.9]],
  verge: 'paving', sign: true,
};

// ---------------------------------------------------------------- the way from the start to the wide tunnel
// The start (Martin 1 Dec 2026, his screenshot: "make it spawn where the subaru is"): on the paving left of Rummu tee,
// short of the kiosk shelter's end, facing along the drive to the wide tunnel ("extend the road that comes from under
// the velodrome right up to or under the car"). Two lanes from there, starting together and drifting apart, each a
// see-through halo with a chevron now and then: the drive half left past the shelter's curved wall to the tunnel's top
// (pink), and a link on to the road, the Pirita hotlap (blue), widening to it and ending at its two edges.
const LP = LAP.pts, LHW = LAP.hw, SPAWN_I = LAP.spawn;
const roadDist = (x, z) => {                          // from the lap's middle line near the start, and its half width there
  let best = Infinity, hw = 4, at = 0;
  for (let i = SPAWN_I - 40; i < SPAWN_I + 80; i++) {
    const a = LP[i], b = LP[i + 1], dx = b[0] - a[0], dz = b[1] - a[1];
    const k = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz)));
    const d = Math.hypot(x - a[0] - dx * k, z - a[1] - dz * k);
    if (d < best) { best = d; hw = LHW[i]; at = i; }
  }
  return [best, hw, at];
};
// a cubic from p0 to p3 sampled every half metre: [{ x, z, tx, tz, s }]
function laneOf(p0, p1, p2, p3) {
  const raw = [];
  for (let i = 0; i <= 400; i++) {
    const t = i / 400, a = (1 - t) ** 3, b = 3 * (1 - t) ** 2 * t, c = 3 * (1 - t) * t * t, d = t ** 3;
    raw.push([a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]]);
  }
  const out = [{ x: raw[0][0], z: raw[0][1], s: 0 }];
  let s = 0, last = raw[0];
  for (const q of raw) { const l = Math.hypot(q[0] - last[0], q[1] - last[1]); if (l < 0.5) continue; s += l; last = q; out.push({ x: q[0], z: q[1], s }); }
  for (let i = 0; i < out.length; i++) {
    const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z);
    out[i].tx = (b.x - a.x) / l; out[i].tz = (b.z - a.z) / l;
  }
  return out;
}
// (10 m further back than at first, Martin 1 Dec: "make the car spawn 10m to the back"; facing the same way)
const PAD = [-962.0, 52.5], PAD_AIM = [-936.0, 61.0];
export const START = (() => {
  const l = Math.hypot(PAD_AIM[0] - PAD[0], PAD_AIM[1] - PAD[1]), fx = (PAD_AIM[0] - PAD[0]) / l, fz = (PAD_AIM[1] - PAD[1]) / l;
  return { x: PAD[0], z: PAD[1], fx, fz, yaw: Math.atan2(fx, -fz) };
})();
const DRIVE = (() => {
  const n = TUN2.pts.length, E = toXZ(...TUN2.pts[n - 1]), E0 = toXZ(...TUN2.pts[n - 2]);
  const l = Math.hypot(E[0] - E0[0], E[1] - E0[1]), ox = (E[0] - E0[0]) / l, oz = (E[1] - E0[1]) / l;   // out of the tunnel
  const pts = laneOf(PAD, [PAD[0] + START.fx * 18, PAD[1] + START.fz * 18], [E[0] + ox * 12, E[1] + oz * 12], E);
  return { E, pts, hw: 3.5 };
})();
// (the drive off the pad as points [x, z], for tools/drawn-lap.cjs route=velo: a Tallinn page's first seconds)
export const START_DRIVE = DRIVE.pts.map((q) => [q.x, q.z]);
const LINK = (() => {
  // straight on from the pad together with the drive, then one arc right on to the road, widening to it: it ends 45 m
  // on with its edges on the road's two edges (Martin 1 Dec: "make the both roads start together and then slowly drift
  // apart", then "let the right side of the spawn road end at the right side of the actual track border and the same
  // with the left hand side ... it does not need to cross over into the track"). Each point's half width: q.hw
  const [, , i0] = roadDist(PAD[0], PAD[1]);
  let i = i0, run = 0;
  while (run < 45) { run += Math.hypot(LP[i + 1][0] - LP[i][0], LP[i + 1][1] - LP[i][1]); i++; }
  const tl = Math.hypot(LP[i + 1][0] - LP[i - 1][0], LP[i + 1][1] - LP[i - 1][1]), tx = (LP[i + 1][0] - LP[i - 1][0]) / tl, tz = (LP[i + 1][1] - LP[i - 1][1]) / tl;
  // drawn by its two edges (Martin 1 Dec, his green lines: "the blue arc should be fairly straight actually on the left
  // hand side and reversed on the right hand side"): the left edge one straight line from the pad's left on to the
  // road's far edge 45 m on; the right edge leaves the pad straight ahead and bends in on to the road's near edge, an
  // arc bulging away from the road (its end turned as far past the chord as its start is short of it). Each point
  // keeps both edges (q.L, q.R) for the halo, its middle and half width for the rest
  const Q = LP[i], wE = LHW[i], RW = 3.0;
  const L0 = [PAD[0] + START.fz * RW, PAD[1] - START.fx * RW], L1 = [Q[0] + tz * wE, Q[1] - tx * wE];
  const R0 = [PAD[0] - START.fz * RW, PAD[1] + START.fx * RW], R1 = [Q[0] - tz * wE, Q[1] + tx * wE];
  const ch = Math.hypot(R1[0] - R0[0], R1[1] - R0[1]), cA = Math.atan2(R1[1] - R0[1], R1[0] - R0[0]), sA = Math.atan2(START.fz, START.fx);
  let dA = cA - sA; dA = Math.atan2(Math.sin(dA), Math.cos(dA));
  const eA = cA + dA, hl = ch * 0.36;
  const R = laneOf(R0, [R0[0] + START.fx * hl, R0[1] + START.fz * hl], [R1[0] - Math.cos(eA) * hl, R1[1] - Math.sin(eA) * hl], R1);
  const RS = R[R.length - 1].s, N = Math.ceil(Math.max(RS, Math.hypot(L1[0] - L0[0], L1[1] - L0[1])) / 0.5);
  const pts = [];
  for (let k = 0, j = 0; k <= N; k++) {
    const t = k / N, Lq = [L0[0] + (L1[0] - L0[0]) * t, L0[1] + (L1[1] - L0[1]) * t];
    while (j < R.length - 2 && R[j + 1].s < t * RS) j++;
    const a = R[j], b = R[j + 1], f = Math.min(1, Math.max(0, (t * RS - a.s) / (b.s - a.s || 1))), Rq = [a.x + (b.x - a.x) * f, a.z + (b.z - a.z) * f];
    pts.push({ x: (Lq[0] + Rq[0]) / 2, z: (Lq[1] + Rq[1]) / 2, L: Lq, R: Rq, hw: Math.hypot(Rq[0] - Lq[0], Rq[1] - Lq[1]) / 2 });
  }
  let s = 0;
  for (let k = 0; k < pts.length; k++) {
    if (k) s += Math.hypot(pts[k].x - pts[k - 1].x, pts[k].z - pts[k - 1].z);
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b.x - a.x, b.z - a.z);
    Object.assign(pts[k], { s, tx: (b.x - a.x) / l, tz: (b.z - a.z) / l });
  }
  return { pts, hw: 3.0, endI: i };
})();
// the blue neon bend on to the hotlap (Martin 1 Dec, his light blue lines on an overhead shot: "lets give a shot once
// more for the pirita kose track neon bend"), drawn by its two edges in the lap's own terms (index along LP, metres
// across it, + to the far side): the near edge leaves the pad's road side and runs one straight line across the road
// to its far edge ~100 m on; the outer edge leaves the pad's far side, sweeps in to the road's near edge and follows
// it. Only drawn (the halo); LINK keeps the paving, tape and pills.
const BEND = (() => {
  const at = (i, d) => {
    const k = Math.floor(i), f = i - k, a = LP[k], b = LP[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
    return [a[0] + dx * f - dz / l * d, a[1] + dz * f + dx / l * d];
  };
  // (points measured off his drawing: the pad at i 2648.6, d -7.4)
  const A = [[2648.6, -4.4], [2655.5, -3.9], [2701.2, 3.7]];
  const B = [[2648.6, -10.4], [2658, -10.0], [2668.2, -8.9], [2676, -6.9], [2685.8, -4.7], [2693, -4.05], [2701.2, -4.0]];
  const lin = (P, i) => { let j = 0; while (j < P.length - 2 && P[j + 1][0] < i) j++; const [i0, d0] = P[j], [i1, d1] = P[j + 1]; return d0 + (d1 - d0) * Math.min(1, Math.max(0, (i - i0) / (i1 - i0))); };
  // B through a Catmull-Rom so the sweep has no corners
  const cr = (i) => {
    let j = 0; while (j < B.length - 2 && B[j + 1][0] < i) j++;
    const p0 = B[Math.max(0, j - 1)][1], p1 = B[j][1], p2 = B[j + 1][1], p3 = B[Math.min(B.length - 1, j + 2)][1];
    const t = Math.min(1, Math.max(0, (i - B[j][0]) / (B[j + 1][0] - B[j][0])));
    return 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
  };
  const pts = [];
  for (let i = 2648.6; i <= 2701.2 + 1e-6; i += 0.25) {
    const Lq = at(i, cr(i)), Rq = at(i, lin(A, i));
    pts.push({ x: (Lq[0] + Rq[0]) / 2, z: (Lq[1] + Rq[1]) / 2, L: Lq, R: Rq });
  }
  let s = 0;
  pts.forEach((q, k) => { if (k) s += Math.hypot(q.x - pts[k - 1].x, q.z - pts[k - 1].z); q.s = s; });
  return { pts, len: s };
})();
function nearLane(L, x, z, m) {
  for (let i = 0; i < L.pts.length; i += 2) { const q = L.pts[i]; if (Math.abs(x - q.x) < L.hw + m + 1 && Math.abs(z - q.z) < L.hw + m + 1 && Math.hypot(x - q.x, z - q.z) < L.hw + m) return true; }
  return false;
}
// (also for the lap's spectators' tape, src/world/tln/pirita.js: none across the two lanes)
export const nearDrive = (x, z, m) => nearLane(DRIVE, x, z, m) || nearLane(LINK, x, z, m);
// (on the link from the start pad onto the lap, within m of its edges: the start lane's apron, src/race/startlane.js)
export const onLink = (x, z, m) => nearLane(LINK, x, z, m);
// (on the drive from the start pad to the velodrome, its tunnel under the bank included, up to the field: the way to that
// lap's line, src/race/startlane.js way)
const TUN2_WAY = { hw: TUN2.hw[0], pts: [] };
for (let k = 1; k < TUN2.pts.length; k++) {
  const [u0, v0] = TUN2.pts[k - 1], [u1, v1] = TUN2.pts[k], n = Math.ceil(Math.hypot(u1 - u0, v1 - v0));
  for (let j = 0; j < n; j++) { const [x, z] = toXZ(u0 + (u1 - u0) * j / n, v0 + (v1 - v0) * j / n); TUN2_WAY.pts.push({ x, z }); }
}
export const onDrive = (x, z, m) => nearLane(DRIVE, x, z, m) || nearLane(TUN2_WAY, x, z, m);
if (TALLINN) {
  for (const T of [TUN, TUN2]) surfaceStrip(T.pts.map(([u, v]) => toXZ(u, v)), Math.max(...T.hw) + (T.widenR || 0) + 0.3, SURFACE.PAVED);
  surfaceArea(TUN2.hole.map(([u, v]) => toXZ(u, v)), SURFACE.PAVED);
  for (const L of [DRIVE, LINK]) surfaceStrip(L.pts.filter((q, i) => i % 4 === 0).map((q) => [q.x, q.z]), L.hw, SURFACE.PAVED);
}

// No wall round the top any more (Martin 1 Dec 2026: "lose the hard border / barrier and make it so that the car goes
// over the edge. however the transition needs to be logical like an actual edge / smoothe edge"): past the top the
// concrete rounds over (a lip of APRON.R m radius) into a grass bank at APRON.grade down to the ground, which the cars
// drive down and back up. In front of the stands the lip rounds down to their walkway (1.05 m under the top) and the
// stands are solid; over a tunnel the bank is left out (its path and ceiling are the tunnel's own).
// The lip goes on at the banking's own slope at the top (g0, rising) and bends over at radius R until the bank's grade
// (falling): no kink anywhere, the crest a few centimetres to 0.4 m over the top's line, a metre or two past it.
const APRON = { riseTo: 3, R: 3.5, grade: 0.25, max: 24, walk: 1.3, drop: 1.05 };
const crestE = (g0) => (g0 + APRON.grade) * APRON.R;          // where the lip's concrete gives way to the grass
const apronY = (top, e, g0) => {
  const eA = crestE(g0);
  return e < eA ? top + g0 * e - (e * e) / (2 * APRON.R) : top + g0 * eA - (eA * eA) / (2 * APRON.R) - APRON.grade * (e - eA);
};
// the stands' stretches of the outside edge: [side of v, u from, u to] (stand() below)
// (and their rows; their back: past the top)
const STANDS = [[-1, -38, 41, 9], [1, -26, 31, 7]];
const standOf = (u, v) => STANDS.find(([sv, u0, u1]) => Math.sign(v) === sv && u > u0 && u < u1);
const standAt = (u, v) => !!standOf(u, v);
const standBack = (S) => APRON.walk + S[3] * 0.8;
// (Blender's main stand has a level landing from its last row to its glass, v out to here, velodrome.py GF: the car stands on it
// too, where it dropped 3 m behind what is drawn before the house's own wall stopped it. Seven metres out past the track's top)
const LANDING = 49.6;
// The stands are a slope a car drives up (Martin 1 Dec: "make it so that the car can drive up it so like an angled
// slope"): from the walkway at the rows' rise (0.42 m a 0.8 m row), along the seats' backs
const standY = (top, g0, e) => apronY(top, APRON.walk, g0) + 0.525 * (e - APRON.walk) - 0.3 * smooth(APRON.walk, APRON.walk + 0.8, e);
// Beside the stands' ends (WING m along) the map's own ground there, banks the real stands stand on, stood up in lumps
// over the lip and the seats (Martin 1 Dec, "clean that part up"): the run-off bank goes on there, drawn to WING_E[1]
// + 2 m, and blends into the map's ground only from WING_E[0] to WING_E[1] m past the top
const WING = 14, WING_E = [6, 18];
const nearStand = (u, v) => STANDS.some(([sv, u0, u1]) => Math.sign(v) === sv && u > u0 - WING && u < u1 + WING);
// (u, v) within m of a tunnel's passage or ramps (its middle line and half width)
function tunNearUV(u, v, m) {
  if (nearDrive(...toXZ(u, v), m)) return true;
  for (const T of [TUN, TUN2]) {
    const P = T.pts, hw = Math.max(...T.hw) + (T.widenR || 0) + Math.max(...T.wall) + m;
    for (let i = 0; i + 1 < P.length; i++) {
      const [au, av] = P[i], du = P[i + 1][0] - au, dv = P[i + 1][1] - av;
      const f = Math.max(0, Math.min(1, ((u - au) * du + (v - av) * dv) / (du * du + dv * dv)));
      if (Math.hypot(u - au - du * f, v - av - dv * f) < hw) return true;
    }
  }
  return false;
}
// the same for the tunnels' OPEN ramps only (and the drive): the bank behind the top runs on over a tunnel's covered
// part, whose roof then is the bank itself (dig() lowers the floor to its own level whatever the ground above, and the
// slab over the passage is the ground as it was), so the top stays one unbroken oval (Martin 1 Dec 2026: "the edge
// needs to be oval like the track without any cuts")
function openNearUV(u, v, m) {
  if (nearDrive(...toXZ(u, v), m)) return true;
  for (const T of [TUN, TUN2]) {
    const P = T.pts, hw = Math.max(...T.hw) + Math.max(...T.wall) + m;   // (open ramps only: no widenR there)
    for (let i = 0; i + 1 < P.length; i++) {
      if (i >= T.in && i + 1 <= T.out) continue;          // (covered)
      const [au, av] = P[i], du = P[i + 1][0] - au, dv = P[i + 1][1] - av;
      const f0 = ((u - au) * du + (v - av) * dv) / (du * du + dv * dv);
      if ((i === T.out && f0 <= 0) || (i + 1 === T.in && f0 >= 1)) continue;   // (past the mouth, over the covered part)
      const f = Math.max(0, Math.min(1, f0));
      if (Math.hypot(u - au - du * f, v - av - dv * f) < hw) return true;
    }
  }
  return false;
}

// ---------------------------------------------------------------- the start area, on the map
const SH0 = [-951.5, 26.0], SH1 = [-942.8, 49.0];      // the shelter's roof, north end to south end (its middle line)
const SHL = Math.hypot(SH1[0] - SH0[0], SH1[1] - SH0[1]);
const SD = [(SH1[0] - SH0[0]) / SHL, (SH1[1] - SH0[1]) / SHL], SN2 = [SD[1], -SD[0]];   // along it; across, to the east
const sh = (a, c) => [SH0[0] + SD[0] * a + SN2[0] * c, SH0[1] + SD[1] * a + SN2[1] * c];
const SHYAW = Math.atan2(-SD[1], SD[0]);              // a box's yaw along the shelter
const ARC = { c: [-936.5, 49.5], r: 6.0, a0: Math.PI, a1: Math.PI / 2 };    // the curved wall: round from the shelter's end towards the road
const HEDGES = [[[-936.5, 55.2], [-894, 61.2], 1.2, 'patchy'], [[-936.0, 58.6], [-890, 66.0], 1.0, 'hedge']];
const STONES = [                                      // boulders: [x, z, size]
  [...sh(19.6, -1.2), 0.42], [...sh(23.2, -1.0), 0.38],                 // under the shelter's roof, between the pillars
  [-866.2, 81.4, 0.35], [-857.0, 77.2, 0.75], [-861.0, 75.0, 0.4],      // by the notice board among the pines
  ...[0, 1, 2, 3, 4, 5, 6].map((k) => [-893 + k * 7.6 + (k % 2) * 0.8, 61.0 - k * 1.25 + (k % 3) * 0.3, 0.38 + (k % 3) * 0.08]),   // along the path round the oval
];
const BOARD = [-862.0, 79.4, -0.75];                  // the notice board: x, z, the way its face looks (radians, 0 = +z)
const SPORT = { a: [-831.8, 48.05], b: [-826.75, 52.85], y0: 4.53, y1: 13.0 };   // the main building's south end wall (LOD base 653)
const KEY = '-1_1', X0 = -1440, Z0 = -160;            // the map square of the shelter's LOD block

// the map's own wall round the old tunnel's outer ramp: with the Blender one its limestone wall and rail stand there
// (src/world/walls.js; what stops a car is the same)
export const oldRampWall = (p) => TLN_PREVIEW && Math.hypot(p[0] + 780.24, p[1] - 8.76) < 1.5;
export function velodroomWalls(walls) {
  // the bank behind the top drives as firm as the track: on the map's grass a car that went over the top in a bend
  // could not climb back (Tallinn only: called before the map loads). Eight short strips round, each over its own patch.
  for (let q = 0; q < 8; q++) {
    const pts = [];
    for (let k = q * 12; k <= q * 12 + 12; k++) { const t = (k / 96) * Math.PI * 2, r = se(t, OUT) + 10.5; pts.push(toXZ(r * Math.cos(t), r * Math.sin(t))); }
    surfaceStrip(pts, 11, SURFACE.PAVED);
  }
  // and the track itself all concrete (the map has grass under its inside metre in places: a car on the blue band
  // gripped as on grass and left brown marks and mud on the banking, Martin 1 Dec 2026): 48 short strips along its
  // middle, each as wide as the track there (the narrowest point of its piece), so none reaches into the turf
  for (let q = 0; q < 48; q++) {
    const pts = [];
    let hw = Infinity;
    for (let k = q * 4; k <= q * 4 + 4; k++) {
      const t = (k / 192) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT), r = (ri + ro) / 2;
      hw = Math.min(hw, (ro - ri) / 2 + 0.05);
      pts.push(toXZ(r * Math.cos(t), r * Math.sin(t)));
    }
    surfaceStrip(pts, hw, SURFACE.PAVED);
  }
  // the map's block for the kiosk shelter (a flat box 2.7 m up): drawn here instead
  // and the kiosk's own (base 526 there, with a 10 m slab standing on it); the main building white, as it is
  // (with TLN_PREVIEW the building is the Blender one, src/world/tln/veloblend.js: the map's is hidden, its walls still stop a car)
  setHouseColours(walls, KEY, X0, Z0, [{ base: 780, x: -945, z: 41, hide: true }]);
  addHouseColours(walls, KEY, X0, Z0, [{ base: 526, x: -950.5, z: 29, hide: true, reach: 9 }, TLN_PREVIEW ? { base: 653, x: -808, z: 28, hide: true, reach: 40 } : { base: 653, x: -808, z: 28, wall: 0xe6e5df, roof: 0x6b6e70, reach: 40, plain: true }]);
}

// ---------------------------------------------------------------- pictures
function concreteTexture() {
  const k = paintScale(), N = Math.max(64, Math.round(256 * k));
  const cv = document.createElement('canvas'); cv.width = cv.height = N;
  const g = cv.getContext('2d'), img = g.createImageData(N, N), d = img.data;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  // speckled concrete; a joint across at the tile's edge (u = 0), a fainter one along it halfway
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = rnd(), fine = 0.92 + 0.12 * n - (n > 0.985 ? 0.25 : 0);
    const joint = x < Math.max(1, N / 128) ? 0.55 : Math.abs(y - N / 2) < Math.max(0.6, N / 256) ? 0.85 : 1;
    const v = 255 * fine * joint, o = (y * N + x) * 4;
    d[o] = v * 0.98; d[o + 1] = v * 0.96; d[o + 2] = v * 0.91; d[o + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  // stains and run-off streaks, soft
  for (let i = 0; i < 14; i++) {
    const x = rnd() * N, y = rnd() * N, r = (0.05 + rnd() * 0.16) * N, gr = g.createRadialGradient(x, y, 0, x, y, r);
    const a = 0.05 + rnd() * 0.1;
    gr.addColorStop(0, `rgba(60,58,52,${a})`); gr.addColorStop(1, 'rgba(60,58,52,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 10; i++) { g.fillStyle = `rgba(70,66,60,${0.04 + rnd() * 0.05})`; g.fillRect(rnd() * N, 0, 1 + rnd() * 3 * k, N); }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  return t;
}
// limestone: courses of grey-beige slabs, 1.6 m square a tile
function limestoneTexture() {
  const k = paintScale(), N = Math.max(64, Math.round(160 * k));
  const cv = document.createElement('canvas'); cv.width = cv.height = N;
  const g = cv.getContext('2d'), m = N / 1.6;
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  g.fillStyle = '#8f8c84'; g.fillRect(0, 0, N, N);
  for (let y = 0; y < 1.6 - 1e-6;) {
    const h = [0.08, 0.1, 0.12, 0.15][Math.floor(rnd() * 4)], hh = Math.min(h, 1.6 - y);
    for (let x = -rnd() * 0.5; x < 1.6;) {
      const w = 0.35 + rnd() * 0.6, l = 168 + Math.floor(rnd() * 34), c = `rgb(${l},${l - 4 - Math.floor(rnd() * 6)},${l - 14 - Math.floor(rnd() * 8)})`;
      g.fillStyle = c; g.fillRect(x * m + 0.6, y * m + 0.6, w * m - 1.2, hh * m - 1.2);
      if (x + w > 1.6) { g.fillRect((x - 1.6) * m + 0.6, y * m + 0.6, w * m - 1.2, hh * m - 1.2); }
      x += w;
    }
    y += hh;
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
// the signs and the main building's end wall, one picture: 16 x 8 m at 32 pixels a metre
const AW = 16, AH = 8, PPM = 32;
const R = {
  face: { x: 0, y: 0, w: 7, h: 8.47 - 0.47 },       // the main building's south end (its 8 m above the ground)
  sb: { x: 7.2, y: 0, w: 1.6, h: 1.0 },
  cup: { x: 9.0, y: 0, w: 0.9, h: 1.4 },
  kebab: { x: 10.1, y: 0, w: 0.7, h: 1.4 },
  ratta: { x: 7.2, y: 1.2, w: 1.6, h: 0.42 },
  hours: { x: 11.0, y: 0, w: 2.2, h: 0.3 },
};
function paintAtlas() {
  const k = paintScale(), cv = document.createElement('canvas');
  cv.width = Math.round(AW * PPM * k); cv.height = Math.round(AH * PPM * k);
  const g = cv.getContext('2d');
  g.fillStyle = '#d8d6d0'; g.fillRect(0, 0, cv.width, cv.height);
  // ---- Pirita Spordikeskus: the white end wall
  {
    const P = painterFor(g, R.face, PPM, k);
    P.r(0, 0, 7, 8, '#ecebe6');
    P.grad(0, 0, 7, 1.2, [[0, 'rgba(150,146,136,0)'], [1, 'rgba(150,146,136,0.35)']]);
    P.r(0, 7.75, 7, 8, '#5f8a6c');                                          // the green roof edge
    // the big window, upper left
    P.r(0.45, 4.45, 3.35, 7.45, '#d0d2cf');
    P.grad(0.55, 4.55, 3.25, 7.35, [[0, '#a8c2cf'], [0.5, '#6a8796'], [1, '#33454f']]);
    for (const s of [1.5, 2.35]) P.r(s - 0.04, 4.55, s + 0.04, 7.35, '#c9ccc8');
    P.r(0.55, 5.9, 3.25, 5.97, '#c9ccc8');
    // the shop's door and its window, the yellow sign over them
    P.r(2.55, 0, 3.55, 2.25, '#2a2f33'); P.r(2.62, 0.05, 3.48, 2.18, '#3e4a52');
    P.r(3.75, 0.45, 4.55, 2.0, '#2e3a42'); P.r(3.8, 0.5, 4.5, 1.95, '#566a76');
    P.r(2.3, 2.42, 4.4, 2.92, '#dcc47a');
    P.text('RATTAPOOD', 3.35, 2.67, 0.34, '#26221c', '800', 0, '"Arial Black", Arial, sans-serif');
    // the logo: a pine over a curve of road, the name in green
    const G = '#4d7d5d';
    P.g.fillStyle = G; P.g.beginPath();
    const tree = [[4.6, 5.25], [5.35, 6.35], [5.0, 6.3], [5.55, 6.95], [5.25, 6.95], [5.75, 7.45], [6.25, 6.95], [5.95, 6.95], [6.5, 6.3], [6.15, 6.35], [6.9, 5.25]];
    tree.forEach(([s, y], i) => P.g[i ? 'lineTo' : 'moveTo'](P.X(s), P.Y(y))); P.g.fill();
    P.r(5.68, 4.95, 5.82, 5.3, '#5b4330');
    P.g.strokeStyle = G; P.g.lineWidth = 0.09 * P.px; P.g.beginPath();
    P.g.moveTo(P.X(4.0), P.Y(4.5)); P.g.quadraticCurveTo(P.X(5.4), P.Y(5.25), P.X(6.85), P.Y(4.95)); P.g.stroke();
    P.g.save(); P.g.translate(P.X(4.55), P.Y(4.35)); P.g.transform(1, 0, -0.22, 1, 0, 0);
    P.g.fillStyle = G; P.g.textAlign = 'left'; P.g.textBaseline = 'middle';
    P.g.font = `800 ${0.34 * P.px}px "Times New Roman", serif`; P.g.fillText('PIRITA', 0, -0.05 * P.px);
    P.g.font = `800 ${0.3 * P.px}px "Times New Roman", serif`; P.g.fillText('SPORDIKESKUS', -0.25 * P.px, 0.32 * P.px);
    P.g.restore();
    // the address plate
    P.r(5.6, 3.15, 6.6, 3.42, '#f4f4f2'); P.r(6.25, 3.15, 6.6, 3.42, '#c27f78');
    P.text('Rummu tee', 5.92, 3.285, 0.12, '#30343a', '600');
    // drain pipe at the left edge, a little grime under the window
    P.r(0.08, 0, 0.18, 7.75, '#cfd0cc');
    P.grad(0.45, 3.6, 3.35, 4.45, [[0, 'rgba(120,118,110,0.18)'], [1, 'rgba(120,118,110,0)']]);
  }
  // ---- the SB kebab sign on the kiosk's roof: orange, a white ring and the letters
  {
    const P = painterFor(g, R.sb, PPM, k);
    P.r(0, 0, 1.6, 1.0, '#e8a66a'); P.r(0, 0, 1.6, 0.18, '#d99464');
    P.disc(0.8, 0.58, 0.34, '#fff4e6'); P.disc(0.8, 0.58, 0.29, '#c9706a');
    P.text('SB', 0.8, 0.58, 0.32, '#ffe9a8', '900', 0, '"Arial Black", Arial, sans-serif');
    P.text('KEBAB POINT', 0.8, 0.1, 0.09, '#fff', '700');
  }
  // ---- the posters on the kiosk's front: a drink in a yellow frame, a red kebab one
  {
    const P = painterFor(g, R.cup, PPM, k);
    P.r(0, 0, 0.9, 1.4, '#e3cc78'); P.r(0.08, 0.08, 0.82, 1.32, '#3a2a18');
    P.g.fillStyle = '#f2efe6'; P.g.beginPath();
    P.g.moveTo(P.X(0.25), P.Y(1.08)); P.g.lineTo(P.X(0.65), P.Y(1.08)); P.g.lineTo(P.X(0.58), P.Y(0.32)); P.g.lineTo(P.X(0.32), P.Y(0.32)); P.g.fill();
    P.r(0.25, 1.02, 0.65, 1.12, '#1f1a14'); P.r(0.33, 0.55, 0.57, 0.8, '#c8a046');
  }
  {
    const P = painterFor(g, R.kebab, PPM, k);
    P.r(0, 0, 0.7, 1.4, '#c27a72'); P.disc(0.35, 0.72, 0.27, '#e8d9b5'); P.disc(0.35, 0.72, 0.2, '#8a4a22');
    P.text('KEBAB', 0.35, 0.22, 0.1, '#ffe9a8', '800'); P.text('BEACH', 0.35, 1.2, 0.09, '#ffe9a8', '800');
  }
  {
    const P = painterFor(g, R.hours, PPM, k);
    P.r(0, 0, 2.2, 0.3, '#f2f0ea'); P.text('AVATUD 10 - 21', 1.1, 0.15, 0.15, '#3a3d42', '700');
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// a textured box collector: faces carry uv in metres (u along the face, v up) for a repeating picture
function texBoxes() {
  const pos = [], uv = [], nor = [], idx = [];
  const quad = (a, b, c, d, n, uvs) => {
    const o = pos.length / 3;
    for (const p of [a, b, c, d]) pos.push(...p);
    for (let i = 0; i < 4; i++) nor.push(...n);
    uv.push(...uvs);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  // an upright wall face from a to b (map points, viewed with a on the left) between y0 and y1; along: metres at a
  const face = (a, b, y0, y1, along = 0) => {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, n = [dz / l, 0, -dx / l];
    quad([a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]], n, [along, y0, along + l, y0, along + l, y1, along, y1]);
  };
  const top = (a, b, c, d, y) => quad([a[0], y, a[1]], [b[0], y, b[1]], [c[0], y, c[1]], [d[0], y, d[1]], [0, 1, 0], [a[0], a[1], b[0], b[1], c[0], c[1], d[0], d[1]]);
  // a box from its middle (x, z), half sizes along (dir) and across, y0..y1
  const box = (x, z, dir, hl, hw, y0, y1) => {
    const ax = dir[0] * hl, az = dir[1] * hl, cx = dir[1] * hw, cz = -dir[0] * hw;
    const p1 = [x - ax - cx, z - az - cz], p2 = [x + ax - cx, z + az - cz], p3 = [x + ax + cx, z + az + cz], p4 = [x - ax + cx, z - az + cz];
    // (corners counter-clockwise seen from above with +y up: each face from its left corner to its right, seen from outside)
    face(p2, p1, y0, y1); face(p3, p2, y0, y1); face(p4, p3, y0, y1); face(p1, p4, y0, y1);
    top(p1, p4, p3, p2, y1);
  };
  const mesh = (mat, scale) => {
    if (!pos.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv.map((v) => v / scale), 2));
    g.setIndex(idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.matrixAutoUpdate = false; m.receiveShadow = true;
    return m;
  };
  return { face, top, box, quad, mesh };
}

// one boulder, about a metre across before scaling: a jittered ball, flat below
function rockGeometry() {
  const g = new THREE.IcosahedronGeometry(1, 1), pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), s = Math.sin(Math.round(x * 100) * 12.9898 + Math.round(y * 100) * 78.233 + Math.round(z * 100) * 37.719) * 43758.5453;
    const k = 0.82 + 0.3 * (s - Math.floor(s));
    pos.setXYZ(i, x * k * 1.15, Math.max(-0.3, y * k * 0.78), z * k);
  }
  g.computeVertexNormals();
  return g;
}

// a plastic seat, the sitter looking along +z: the pan and the back, 4 triangles (drawn from both sides)
function seatGeometry() {
  const w = 0.21, P = [
    -w, 0.40, -0.17, w, 0.40, -0.17, w, 0.43, 0.2, -w, 0.43, 0.2,           // the pan, a little up at the front
    -w, 0.42, -0.2, w, 0.42, -0.2, w, 0.8, -0.26, -w, 0.8, -0.26,           // the back
  ];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setIndex([0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7]);
  g.computeVertexNormals();
  return g;
}

// the neon (Martin 1 Dec: "clear neon signage", then "let it halo above the road ... a nice vaporwave minimalistic
// design", then "make the two tracks signs just hover in the air ... convert them to borderless pills"): two pills,
// the velodrome's (top row, 1024 wide, also on the tunnel's headwall) and the Pirita lap's (bottom row, 1536 wide):
// a dark translucent pill, a striped sun, the name, HOTLAP smaller under it, an arrow
const NEON_W = 1536;
function neonTexture() {
  const k = paintScale(), cv = document.createElement('canvas');
  cv.width = Math.round(NEON_W * k); cv.height = Math.round(512 * k);
  const g = cv.getContext('2d');
  g.scale(k, k);
  const pill = (y0, W, col, name, turn, sunEnd) => paintPill(g, y0, W, col, name, turn, sunEnd);
  g.clearRect(0, 0, NEON_W, 512);
  pill(0, 1024, '#ff5fd6', 'VELODROME', -Math.PI / 4, 'L');      // (the velodrome is off to the left)
  pill(256, NEON_W, '#53e6ff', 'PIRITA-KOSE-KLOOSTRIMETSA', 0.3, 'R');
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// The laps to go on the line's arch, on the beam's face the cars come up to (Martin 3 Dec 2026: "if a race is going on,
// show on the gantry as a text how many laps to go when you are approaching it"): white letters with the pink neon
// shadow, all the lines painted once into one picture, a line shown by moving the picture (never painted again).
export const SIGN_ROWS = ['5 LAPS', '4 LAPS TO GO', '3 LAPS TO GO', '2 LAPS TO GO', 'LAST LAP', 'FINISH'];
function signFor(arch, half, clear) {
  const k = paintScale(), W = Math.round(768 * k), RH = Math.round(104 * k), n = SIGN_ROWS.length;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = RH * n;
  const c = cv.getContext('2d');
  c.textAlign = 'center'; c.textBaseline = 'middle';
  // (as big as the longest line lets the letters be)
  let fs = Math.round(RH * 0.86);
  c.font = `${fs}px 'Russo One', 'Arial Black', sans-serif`;
  const wide = Math.max(...SIGN_ROWS.map((t) => c.measureText(t).width));
  if (wide > W * 0.94) { fs = Math.floor(fs * W * 0.94 / wide); c.font = `${fs}px 'Russo One', 'Arial Black', sans-serif`; }
  SIGN_ROWS.forEach((t, i) => {
    const y = RH * (i + 0.53);
    c.shadowColor = 'rgba(255, 43, 214, 0.9)'; c.shadowBlur = RH * 0.18;
    c.fillStyle = '#ff2bd6'; c.fillText(t, W / 2 + RH * 0.05, y + RH * 0.05);
    c.shadowBlur = 0; c.fillStyle = '#fff'; c.fillText(t, W / 2, y);
  });
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.repeat.set(1, 1 / n);
  const BH = 1.6, w = Math.min(2 * half * 0.8, 11), h = w * RH / W;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }));
  // (the beam's face toward the cars coming up to the line: the arch's -z side)
  mesh.position.set(0, clear + BH / 2, -0.9 / 2 - 0.04);
  mesh.rotation.y = Math.PI;
  mesh.visible = false;
  mesh.renderOrder = 2;
  arch.add(mesh);
  mesh.updateMatrix(); mesh.updateMatrixWorld(true);
  const sign = { mesh, tex, row: -1, show(row) {
    if (row === sign.row) return;
    sign.row = row;
    mesh.visible = row >= 0;
    if (row >= 0) tex.offset.y = (n - 1 - row) / n;
  } };
  return sign;
}

export function createVelodroom(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group()), near = still(new THREE.Group());
  let archNeon = null;                                  // (the line's arch: its neon lines move while near)
  let lapSign = null;                                   // (and the laps to go on its beam in a race: signFor)
  let veloLine = null;                                  // (the worn line and tyre marks: veloline.js, made in the build)
  scene.add(group); group.add(near);
  if (TLN_PREVIEW) for (const name of ['velodrome', 'start', 'things']) askBake(name);
  // the map's "Snack Point" (OpenStreetMap) sign: the kiosk has its own SB sign here
  const prevSkip = world.signSkip;
  world.signSkip = (x, z) => Math.hypot(x + 952.2, z - 29.7) < 3 || (prevSkip ? prevSkip(x, z) : false);
  const owned = [];
  let fieldY = 5.05;
  let tunNear = () => false;                             // (near a tunnel or the drive: no hedge, tree or stone there)
  const tunShapes = [];                                 // (the two tunnels, for their Blender recipe)
  const tunAts = [];                                    // what the tunnels take off the ground (their own bumps, no kerb)
  const tunAt = (x, z) => { let a = 0; for (const f of tunAts) a += f(x, z); return a; };
  let ownAt = () => 0;                                  // and what the banking and the field add (the same)
  const holes = { box: null, tri: null, tests: [], every: 0 };
  // the cells (1 m) of the map's ground left out on and round the track (worked out in the build, after the bank)
  const DROP = { n: Math.ceil(2 * (OUT[0] + APRON.max + 2)), x0: 0, z0: 0, m: null };
  DROP.x0 = C[0] - DROP.n / 2; DROP.z0 = C[1] - DROP.n / 2; DROP.m = new Uint8Array(DROP.n * DROP.n);
  const dropAt = (x, z) => {
    const c = Math.floor(x - DROP.x0), r = Math.floor(z - DROP.z0);
    return c >= 0 && r >= 0 && c < DROP.n && r < DROP.n && DROP.m[r * DROP.n + c] === 1;
  };     // the map's ground left out over the tunnels' open ramps

  // the lap's middle line here, to keep everything off the road
  const P = LAP.pts, roadNear = (x, z, m) => { for (let i = 2600; i < 2760; i++) if (Math.hypot(P[i][0] - x, P[i][1] - z) < m) return true; return false; };

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    fieldY = gy(C[0], C[1]);
    // the map's own ground (no raised shapes), and its highest point round (x, z): the drawn ground is the 2 m grid's
    // nodes joined by triangles, so the track and the field go over every node within a metre (none pokes through)
    const raw = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z) - ownAt(x, z) - tunAt(x, z);
    const rawTop = (x, z) => {
      let m = -1e9;
      for (let gx = Math.floor((x - 1) / 2) * 2; gx <= x + 1 + 2; gx += 2) {
        if (gx > Math.ceil((x + 1) / 2) * 2) break;
        for (let gz = Math.floor((z - 1) / 2) * 2; gz <= Math.ceil((z + 1) / 2) * 2; gz += 2) m = Math.max(m, raw(gx, gz));
      }
      return m;
    };
    // the field's ground: the map's (its highest node round), flat at the track's foot for the last EDGE_FLAT m before
    // the inside edge, blending in over the metre before that (Martin 1 Dec 2026: "make sure the grass is flat all around
    // the edges (2m inside the blue line) so there is a smooth transition to the blue line and pavement, without
    // waviness"); not by a tunnel's ramp, which digs its own
    const EDGE_FLAT = 2;
    const fieldTop = (x, z) => {
      const base = rawTop(x, z), [u, v] = toUV(x, z), d = Math.hypot(u, v);
      if (d < IN[1] - EDGE_FLAT - 1.5) return base;
      const ri = se(Math.atan2(v, u), IN), w = smooth(ri - EDGE_FLAT - 1, ri - EDGE_FLAT, d);
      // (flat over a tunnel's covered passage too: the map's lumps left there stood over the track's inside metre and hid
      // the blue line by the wide tunnel's field mouth, Martin 1 Dec)
      return w > 0 && !openNearUV(u, v, 0) ? base + (fieldY + 0.06 - base) * w : base;
    };
    // ---------------- the banking for the cars: a grid of what to add to the map's ground, 0.5 m apart
    const STEP = 0.5, [, , SZ] = BOX, NG = Math.round(SZ / STEP) + 1;
    const corr = new Float32Array(NG * NG), bx0 = C[0] - SZ / 2, bz0 = C[1] - SZ / 2;
    for (let r = 0; r < NG; r++) {
      for (let c = 0; c < NG; c++) {
        const x = bx0 + c * STEP, z = bz0 + r * STEP, [u, v] = toUV(x, z), t = Math.atan2(v, u), d = Math.hypot(u, v);
        const ri = se(t, IN), ro = se(t, OUT), s = (d - ri) / (ro - ri), e = d - ro;
        if (e > 0) {
          // past the top: the lip and the bank behind it (APRON), down to the ground; the walkway before a stand
          // (up to the open ramps' own walls: the bank stands against them, the walls rise to it)
          if (e > APRON.max || openNearUV(u, v, 0)) continue;
          const top = fieldY + bank(1, t), g = gy(x, z), st = standOf(u, v), g0 = topSlope(t, ro - ri);
          if (st && e > APRON.walk) {                          // (a stand: its slope, then the map's ground behind it)
            if (e <= standBack(st) || (TLN_PREVIEW && st[0] === 1 && v < LANDING)) corr[r * NG + c] = standY(top, g0, Math.min(e, standBack(st))) - g;
            continue;
          }
          const h = apronY(top, e, g0);                         // (before a stand too: it stands behind the lip)
          if (!st && nearStand(u, v)) { corr[r * NG + c] = h + (g - h) * smooth(WING_E[0], WING_E[1], e) - g; continue; }
          // (where the map's ground behind the top stands higher than the bank, the far straight's stand side, the bank
          // rises to it over APRON.riseTo metres instead of meeting it in a step)
          corr[r * NG + c] = h + Math.max(0, g - h) * smooth(0, APRON.riseTo, e) - g;
          continue;
        }
        const g = gy(x, z);
        // the field: level with the highest ground node near (so the field's paint and the car agree); the track: its
        // banking alone, a smooth surface (the map's coarser ground under it is lowered or raised to it, and not drawn:
        // holes), and as high again half a metre past the wall, so a wheel at the wall stands on the top of it
        // (Martin 30 Nov: the car fell through or jerked and jumped near the upper edges, where the map's ground stood
        // over the banking in steps)
        corr[r * NG + c] = s < 0 ? (d > se(t, IN) - EDGE_FLAT - 1 ? fieldTop(x, z) - g : Math.max(0, rawTop(x, z) - g)) : fieldY + bank(Math.min(1, s), t) - g;
      }
      if (jobs.late()) yield;
    }
    // (no kerb: the banking is a smooth slope, steeper than the kerb check takes for level; with it a car going up
    // the banking or along it was knocked as if at a kerb)
    const bankAt = (x, z) => {
      let fx = (x - bx0) / STEP, fz = (z - bz0) / STEP, c = Math.floor(fx), r = Math.floor(fz);
      if (c < 0 || r < 0 || c >= NG - 1 || r >= NG - 1) return 0;
      fx -= c; fz -= r;
      const i = r * NG + c;
      return (corr[i] * (1 - fx) + corr[i + 1] * fx) * (1 - fz) + (corr[i + NG] * (1 - fx) + corr[i + NG + 1] * fx) * fz;
    };
    world.addBump({ x0: bx0, z0: bz0, x1: bx0 + SZ, z1: bz0 + SZ, noKerb: true, at: bankAt });
    ownAt = bankAt;
    const surf = (x, z) => world.heightAt(x, z);            // (with the banking now)
    const fieldAt = (x, z) => fieldTop(x, z);               // the field's ground: never the banking's slope
    const inField = (u, v, m) => Math.hypot(u, v) < se(Math.atan2(v, u), IN) - m;
    yield;

    // ---------------- the track: a ring of 480 pieces round, 10 across
    const NT = 480, NA = 10;
    let trackMat = null;
    const tex = concreteTexture(); owned.push(tex);
    const pos = [], uvs = [], col = [], idx = [];
    let along = 0, prev = null;
    const shade = (i, j) => {                          // weathering: darker low on the curves, lighter streaks
      const t = (i / NT) * Math.PI * 2, n = Math.sin(i * 0.37) * 0.5 + Math.sin(i * 0.11 + 2) * 0.5;
      const low = (1 - j / NA) * 0.08 * (1 - Math.abs(Math.sin(t)));
      return 0.93 + 0.05 * n - low;
    };
    for (let i = 0; i <= NT; i++) {
      const t = (i / NT) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT);
      const mid = toXZ(((ri + ro) / 2) * Math.cos(t), ((ri + ro) / 2) * Math.sin(t));
      if (prev) along += Math.hypot(mid[0] - prev[0], mid[1] - prev[1]);
      prev = mid;
      for (let j = 0; j <= NA; j++) {
        const s = j / NA, d = ri + (ro - ri) * s, [x, z] = toXZ(d * Math.cos(t), d * Math.sin(t));
        pos.push(x, Math.max(fieldY + bank(s, t), gy(x, z) + 0.03), z);
        uvs.push(along / 5.2, (s * (ro - ri)) / 5.2);
        const v = shade(i, j); col.push(v, v * 0.99, v * 0.97);
      }
      if (i) for (let j = 0; j < NA; j++) { const a = (i - 1) * (NA + 1) + j, b = a + NA + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
    }
    {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      // (with ?rich=1 the dry road's gloss, its thin mirror and the racing line's less of both, as the ground has them:
      // src/world/tln/velosheen.js)
      const plain = new THREE.MeshLambertMaterial({ map: tex, vertexColors: true, color: 0xb9b4a8 });
      const shone = VELO_SHEEN ? veloSheen(plain.clone()) : plain;
      const m = new THREE.Mesh(g, shone);
      trackMat = plain;                // (the tunnels' floors under their roofs keep the plain one)
      if (shone !== plain) owned.push(plain);
      m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome track';
      group.add(m); owned.push(g, m.material);
    }
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---------------- the track's paint: the blue band, the black, red and blue lines, lines across
    {
      // (the lines under THIN_W wide in lists of their own, drawn by a mesh that fades out with distance: thinfade.js)
      const wide = [[], [], []], thin = [[], [], []], c3 = new THREE.Color();
      let lp, lc, li;
      const use = (w) => { [lp, lc, li] = w < THIN_W && THIN_ON ? thin : wide; };
      const ribbon = (m0, m1, hex, lift = 0.012) => {        // metres from the inside edge, all round
        c3.setHex(hex); use(m1 - m0);
        const o = lp.length / 3;
        for (let i = 0; i <= NT; i++) {
          const t = (i / NT) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT), w = ro - ri;
          for (const m of [m0, m1]) {
            const s = Math.min(1, Math.max(0, m / w)), d = ri + w * (m / w), [x, z] = toXZ(d * Math.cos(t), d * Math.sin(t));
            lp.push(x, Math.max(fieldY + bank(s, t), gy(x, z) + 0.03) + lift, z); lc.push(c3.r, c3.g, c3.b);
          }
          if (i) { const a = o + (i - 1) * 2; li.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
        }
      };
      const across = (t0, wd, hex) => {                       // a line across the track at angle t0, wd wide (along)
        c3.setHex(hex); use(wd);
        const ri = se(t0, IN), dt = wd / ri, o = lp.length / 3;
        for (let j = 0; j <= 6; j++) {
          for (const t of [t0 - dt / 2, t0 + dt / 2]) {
            const r0 = se(t, IN), r1 = se(t, OUT), s = j / 6, d = r0 + (r1 - r0) * s, [x, z] = toXZ(d * Math.cos(t), d * Math.sin(t));
            lp.push(x, Math.max(fieldY + bank(s, t), gy(x, z) + 0.03) + 0.016, z); lc.push(c3.r, c3.g, c3.b);
          }
          if (j) { const a = o + (j - 1) * 2; li.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
        }
      };
      ribbon(0, 1.0, 0xa3bbd0);                // the côte d'azur, faded blue
      ribbon(1.2, 1.26, 0x55555c);             // the measuring line
      ribbon(1.85, 1.91, 0xc98a86);            // the sprinters' line
      ribbon(3.4, 3.47, 0x8ba3c4);             // the stayers' line
      // the finish line on the home straight (white, a black one in it), the 200 m line, the pursuit lines (red)
      // (the finish line straight across the home straight at u = FIN_U, as the air photo has it: src/race/velorules.js)
      const acrossU = (u0, wd, hex) => {
        c3.setHex(hex); use(wd);
        const o = lp.length / 3, J = 8;
        for (let j = 0; j <= J; j++) {
          const v = FIN_V0 + ((FIN_V1 - FIN_V0) * j) / J;
          for (const u of [u0 - wd / 2, u0 + wd / 2]) {
            const t = Math.atan2(v, u), r0 = se(t, IN), r1 = se(t, OUT), s = Math.max(0, Math.min(1, (Math.hypot(u, v) - r0) / (r1 - r0)));
            const [x, z] = toXZ(u, v);
            lp.push(x, Math.max(fieldY + bank(s, t), gy(x, z) + 0.03) + 0.016, z); lc.push(c3.r, c3.g, c3.b);
          }
          if (j) { const a = o + (j - 1) * 2; li.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
        }
      };
      acrossU(FIN_U, 0.5, 0xf2f0ea); acrossU(FIN_U, 0.06, 0x55555c);
      across(Math.PI / 2, 0.08, 0xc98a86); across(-Math.PI / 2, 0.08, 0xc98a86); across(-0.35, 0.06, 0xf2f0ea);
      for (const [P, Cl, I] of [wide, thin]) {
        if (!I.length) continue;
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
        g.setAttribute('color', new THREE.Float32BufferAttribute(Cl, 3));
        g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
        if (I === thin[2]) { thinFade(m.material); m.name = 'velodrome thin lines'; }
        m.receiveShadow = true; m.matrixAutoUpdate = false;
        near.add(m); owned.push(g, m.material);
      }
    }
    yield;

    // ---------------- past the top: the concrete lip rounding over and the grass bank behind it (APRON; no wall since
    // Martin's 1 Dec 2026 "lose the hard border"), drawn on the ground the cars feel, out to where the bank meets the
    // map's ground and a little past it (the map's own triangles there are left out: patchHoles). Before a stand the
    // lip runs down to its walkway; over a tunnel the bank stops short of it. And the kerb stones inside.
    const p = new Parts();
    const bankQuads = [];                                   // (the lip's and the bank's quads, x z round: what they cover, fillGaps)
    const meet = new Float32Array(NT + 1);                  // how far past the top the bank is drawn, by the way round
    {
      // (the first LIPN rows share out the lip, the concrete, up to its crest, whatever its width at that angle; the rest
      // are metres past the crest: the concrete's edge is then one smooth line, not steps from row to row: Martin 1 Dec)
      const LIPN = 5, PAST = [0.4, 0.8, 1.3, 1.8, 2.4, 3.1, 3.9, 4.8, 5.8, 6.9, 8.1, 9.6, 11.1, 12.6, 14.6, 16.6, 18.6, 20.6, 22.6];
      const NROWS = LIPN + 1 + PAST.length;
      const lp = [], luv = [], li = [], gp = [], guv = [], gcol = [], gi = [];
      const cL = new THREE.Color(), WORN = new THREE.Color(0xd9d2c4);
      // per angle: the rows (e) drawn, each a point and a height
      const cols = [];
      for (let i = 0; i <= NT; i++) {
        const t = (i / NT) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT), w = ro - ri, top = fieldY + bank(1, t), g0 = topSlope(t, w);
        const [u1, v1] = [ro * Math.cos(t), ro * Math.sin(t)];
        const stnd = standAt(u1, v1), lipE = stnd ? APRON.walk : crestE(g0), wing = !stnd && nearStand(u1, v1);
        const col = [];
        let met = -1;                                       // where the bank met the map's ground (e)
        for (let k = 0; k < NROWS; k++) {
          const e = k <= LIPN ? (lipE * k) / LIPN : lipE + PAST[k - LIPN - 1], d = ro + e, u = d * Math.cos(t), v = d * Math.sin(t);
          if (k && openNearUV(u, v, 0)) break;
          if (stnd && e > APRON.walk) break;
          const [x, z] = toXZ(u, v), h = world.heightAt(x, z);
          const want = apronY(top, e, g0);
          col.push([x, z, h + 0.03, e]);
          if (met < 0 && want < h - 0.05) met = e;
          if (met >= 0 && e >= met + 2.5 && !(wing && e < WING_E[1] + 2)) break;   // (and on over the map's ground, over the holes left in it)
        }
        meet[i] = col.length > 1 ? col[col.length - 1][3] : 0;
        cols.push({ col, lipE });
        if ((i & 31) === 31 && jobs.late()) yield;
      }
      // where the map's own ground is left out (patchHoles): on the track, and on the bank behind its top where its mesh
      // is drawn (meet), not over a tunnel. Worked out once on a 1 m grid: per triangle it was a frame's work of powers
      // and tunnel tests each time a square of the map's ground came again at another detail (40 to 53 ms on the lap)
      for (let r = 0; r < DROP.n; r++) {
        for (let c = 0; c < DROP.n; c++) {
          const [u, v] = toUV(DROP.x0 + c + 0.5, DROP.z0 + r + 0.5), d = Math.hypot(u, v);
          if (d < IN[1] - 1) continue;
          const t = Math.atan2(v, u), ri = se(t, IN), ro = se(t, OUT);
          if (d < ri - EDGE_FLAT - 1) continue;
          if (d < ri) { DROP.m[r * DROP.n + c] = 1; continue; }   // (the flat band: the field's grass covers it, round the ramps' holes too)
          let on = d <= ro;
          if (!on && d - ro <= APRON.max) {
            const i = Math.round((((t % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)) / (2 * Math.PI) * NT);
            on = d - ro < meet[i] - 2.9 && !openNearUV(u, v, 0.5);
            // (under a stand: its boxes go down into the ground, the map's lumps over its seats gone)
            const st = standOf(u, v);
            if (st && d - ro > APRON.walk && d - ro < standBack(st) + 0.3) on = true;
          }
          if (on) DROP.m[r * DROP.n + c] = 1;
        }
        if (jobs.late()) yield;
      }
      // the lip: concrete (the track's own picture), the grass: the shared lawn, the two meeting at the crest
      const strip = (A, B, into, uvs, idx, colr, from, to) => {
        // the quads between columns A and B over rows [from, to)
        const n = Math.min(A.length, B.length);
        for (let k = from; k + 1 < Math.min(n, to + 1); k++) {
          const o = into.length / 3;
          for (const q of [A[k], B[k], A[k + 1], B[k + 1]]) { into.push(q[0], q[2], q[1]); uvs.push(q[0] / 4, q[1] / 4); if (colr) colr.push(...colr.c(q)); }   // (q: [x, z, y, e])
          idx.push(o, o + 2, o + 1, o + 1, o + 2, o + 3);
          bankQuads.push(A[k][0], A[k][1], B[k][0], B[k][1], B[k + 1][0], B[k + 1][1], A[k + 1][0], A[k + 1][1]);
        }
      };
      const gcolr = gcol; gcolr.c = (q) => { const f = Math.min(1, q[3] / 6); cL.setRGB(1.02 - 0.06 * f, 1.0 - 0.03 * f, 0.92 - 0.04 * f); return [cL.r, cL.g, cL.b]; };
      for (let i = 0; i < NT; i++) {
        const A = cols[i], B = cols[i + 1];
        const lipK = (c) => { let k = 0; while (k + 1 < c.col.length && c.col[k + 1][3] <= c.lipE + 1e-6) k++; return k; };
        const kA = Math.min(lipK(A), lipK(B));
        strip(A.col, B.col, lp, luv, li, null, 0, kA + (A.col[kA + 1] ? 1 : 0));
        strip(A.col, B.col, gp, guv, gi, gcolr, kA + 1, 99);
      }
      delete gcol.c;
      if (li.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(luv.map((v) => v * (4 / 5.2)), 2));
        g.setIndex(li); g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: tex, color: 0xb2ada1, side: THREE.DoubleSide }));
        m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome lip';
        group.add(m); owned.push(g, m.material);
      }
      if (gi.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(guv, 2));
        g.setAttribute('color', new THREE.Float32BufferAttribute(gcol, 3));
        g.setIndex(gi); g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, laidLawn(new THREE.MeshLambertMaterial({ map: lawnTex(), vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })));
        m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome bank';
        group.add(m); owned.push(g, m.material);               // (the grass picture is shared: not ours to free)
      }
      if (jobs.late()) yield;
      // (no white kerb stones along the inside, nor a white line at its edge: the cyan halo is the edge, Martin 1 Dec 2026
      // on the bend's picture: "the white part seems odd here, perhaps we can remove the white line then totally")
    }
    yield;

    // ---------------- the field: its grass, the grass at the north-east end, the loop, the lines
    const paint = flatPaint(fieldAt, 0.06);
    {
      // the game's shared grass picture (lawnTex, src/world/streetkit.js: pastel, as the air photo round it), mown in
      // stripes along the pitch, worn pale in the goal mouths and the middle, warmer and patchier at the north-east end
      // (Martin 30 Nov: "add some texture to the ground"). In 2 m squares on lines that leave the tunnel's ramp out,
      // those along the track's edge pulled in to it.
      const gp = [], guv = [], gc = [], gi = [], cT = new THREE.Color(), WORN = new THREE.Color(0xd8cfbd);
      const clampIn = (u, v) => { const t = Math.atan2(v, u), r = Math.hypot(u, v), m = se(t, IN) - EDGE_FLAT - 0.4; return r > m ? [(u * m) / r, (v * m) / r] : [u, v]; };
      const tint = (u, v) => {
        const pu = u - PITCH.u, pv = v - PITCH.v;
        const blot = 0.04 * Math.sin(u * 0.13 + 1.3) * Math.sin(v * 0.19 + 0.4) + 0.03 * Math.sin(u * 0.41 + v * 0.23) * Math.sin(v * 0.37 - u * 0.11);
        if (u > 44 && !(Math.abs(v) > 20 && u < 50)) return cT.setRGB(1.05 + blot * 1.5, 1.0 + blot * 1.5, 0.9 + blot);
        const onPitch = Math.abs(pu) < PITCH.hl && Math.abs(pv) < PITCH.hw;
        const stripe = onPitch ? (Math.floor((pu + PITCH.hl) / (PITCH.hl / 8)) % 2 ? 0.05 : -0.03) : -0.04;     // 16 mown stripes
        let wear = 0.55 * Math.max(0, 1 - Math.hypot(pu / 5, pv / 3.5));
        for (const e of [-1, 1]) wear = Math.max(wear, Math.max(0, 1 - Math.hypot((pu - e * (PITCH.hl - 3.5)) / 6.5, pv / 4.5)));
        const k = 1 + stripe + blot;
        return cT.setRGB(k, k * 1.01, k * 0.97).lerp(WORN, wear * 0.45);
      };
      const G2 = 2, U0 = -60.5, V0 = -32;
      // (the squares the ramps' holes cross are cut to the hole's edge: the part of each outside it, edge by edge)
      const ccw = (P) => { let a = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1]; } return a > 0 ? P : [...P].reverse(); };
      const HOLES = [TUN.hole, TUN2.hole].map(ccw);
      const clip = (poly, a, b, keepIn) => {               // poly against the line a -> b: the inside (left) or the outside
        const out = [], side = (p) => ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) * (keepIn ? 1 : -1);
        for (let i = 0; i < poly.length; i++) {
          const p = poly[i], q = poly[(i + 1) % poly.length], sp = side(p), sq = side(q);
          if (sp >= 0) out.push(p);
          if ((sp >= 0) !== (sq >= 0)) { const t = sp / (sp - sq); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); }
        }
        return out;
      };
      const minus = (sq) => {
        let pieces = [sq];
        for (const H of HOLES) {
          const next = [];
          for (let rest of pieces) {
            for (let i = 0; i < H.length && rest.length > 2; i++) {
              const a = H[i], b = H[(i + 1) % H.length], o = clip(rest, a, b, false);
              if (o.length > 2) next.push(o);
              rest = clip(rest, a, b, true);
            }
          }
          pieces = next;
        }
        return pieces;
      };
      for (let iu = 0; iu < 60; iu++) {
        for (let iv = 0; iv < 32; iv++) {
          const u0 = U0 + iu * G2, v0 = V0 + iv * G2, u1 = u0 + G2, v1 = v0 + G2;
          const cs = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
          if (!cs.some(([u, v]) => inField(u, v, 0)) && !inField((u0 + u1) / 2, (v0 + v1) / 2, 0)) continue;
          for (const piece of minus(cs)) {
            const o = gp.length / 3;
            for (const [u, v] of piece) {
              const [cu, cv] = clampIn(u, v), [x, z] = toXZ(cu, cv);
              gp.push(x, fieldAt(x, z) + 0.03, z); guv.push(x / 4, z / 4);
              const c = tint(cu, cv); gc.push(c.r, c.g, c.b);
            }
            for (let k = 1; k + 1 < piece.length; k++) gi.push(o, o + k, o + k + 1);
          }
        }
        if (jobs.late()) yield;
      }
      // and a ring round the edge, from the squares' end through the flat band to under the blue band (half a metre onto
      // the track, under its paint), so no ground shows between the grass and the track anywhere; left out over the
      // ramps' holes
      {
        const inHole = (u, v) => HOLES.some((H) => { let c = false; for (let i = 0, j = H.length - 1; i < H.length; j = i++) if ((H[i][1] > v) !== (H[j][1] > v) && u < ((H[j][0] - H[i][0]) * (v - H[i][1])) / (H[j][1] - H[i][1]) + H[i][0]) c = !c; return c; });
        const RO = [-EDGE_FLAT - 0.4, -EDGE_FLAT, -1, 0, 0.5], NR = 480, rows = [];
        for (let i = 0; i <= NR; i++) {
          const t = (i / NR) * Math.PI * 2, ri = se(t, IN), row = [];
          for (const o of RO) {
            const d = ri + o, u = d * Math.cos(t), v = d * Math.sin(t), [x, z] = toXZ(u, v);
            const y = o <= 0 ? fieldAt(x, z) + 0.03 : fieldY + 0.02;
            row.push([x, y, z, u, v]);
          }
          rows.push(row);
          if ((i & 63) === 63 && jobs.late()) yield;
        }
        for (let i = 0; i < NR; i++) {
          for (let k = 0; k + 1 < RO.length; k++) {
            const q = [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]];
            if (q.some((p) => inHole(p[3], p[4]))) {
              // (cut to the hole's edge, not left out whole: a ragged band of the map's ground showed between the field
              // ramp's mouth and the track, Martin 1 Dec)
              for (const piece of minus(q.map((p) => [p[3], p[4]]))) {
                const o = gp.length / 3;
                for (const [u, v] of piece) {
                  const [x, z] = toXZ(u, v), d = Math.hypot(u, v) - se(Math.atan2(v, u), IN);
                  gp.push(x, d <= 0 ? fieldAt(x, z) + 0.03 : fieldY + 0.02, z); guv.push(x / 4, z / 4);
                  const c = tint(u, v); gc.push(c.r, c.g, c.b);
                }
                for (let m = 1; m + 1 < piece.length; m++) gi.push(o, o + m, o + m + 1);
              }
              continue;
            }
            const o = gp.length / 3;
            for (const p of q) { gp.push(p[0], p[1], p[2]); guv.push(p[0] / 4, p[2] / 4); const c = tint(p[3], p[4]); gc.push(c.r, c.g, c.b); }
            gi.push(o, o + 1, o + 2, o, o + 2, o + 3);
          }
        }
        // a flat lid of grass over the wide tunnel's passage between its field mouth and the track (its edge under the
        // blue band), so no crack between the pieces shows the ramp below (Martin 1 Dec)
        {
          const [hu] = TUN2.hole[0], NV = 24, v0 = 5.6, v1 = 16.4, lid = [];
          for (let k = 0; k <= NV; k++) {
            const v = v0 + ((v1 - v0) * k) / NV, ro = (() => { let lo = 40, hi = 70; for (let it = 0; it < 30; it++) { const m = (lo + hi) / 2; if (Math.hypot(m, v) < se(Math.atan2(v, -m), IN)) lo = m; else hi = m; } return lo; })();
            lid.push([[hu + 0.05, v], [-(ro + 0.3), v]]);
          }
          for (let k = 0; k < NV; k++) {
            const o = gp.length / 3;
            for (const [u, v] of [lid[k][0], lid[k][1], lid[k + 1][1], lid[k + 1][0]]) {
              const [x, z] = toXZ(u, v);
              gp.push(x, fieldY + 0.04, z); guv.push(x / 4, z / 4); const c = tint(u, v); gc.push(c.r, c.g, c.b);
            }
            gi.push(o, o + 1, o + 2, o, o + 2, o + 3);
          }
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(guv, 2));
      g.setAttribute('color', new THREE.Float32BufferAttribute(gc, 3));
      // (every piece turned to face up and drawn from above only, and the slivers left out: where the squares are cut to
      // the field ramp's curved hole, pieces a hair wide with corners a centimetre apart in height tilted steeply, and from
      // the ramp coming up out of the underpass, a metre or two away and above the eye, one hung across the view as a
      // thin dark line, Martin 3 Dec 2026)
      const gi2 = [];
      for (let t = 0; t + 2 < gi.length; t += 3) {
        const a = gi[t] * 3, b = gi[t + 1] * 3, c = gi[t + 2] * 3;
        const ux = gp[b] - gp[a], uy = gp[b + 1] - gp[a + 1], uz = gp[b + 2] - gp[a + 2];
        const vx = gp[c] - gp[a], vy = gp[c + 1] - gp[a + 1], vz = gp[c + 2] - gp[a + 2];
        const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        const n = Math.hypot(nx, ny, nz), e = Math.max(Math.hypot(ux, uy, uz), Math.hypot(vx, vy, vz), Math.hypot(vx - ux, vy - uy, vz - uz));
        if (Math.abs(ny) < 0.5 * n || n < 0.05 * e) continue;    // (on edge, or under 5 cm wide)
        if (ny < 0) gi2.push(gi[t], gi[t + 2], gi[t + 1]); else gi2.push(gi[t], gi[t + 1], gi[t + 2]);
      }
      g.setIndex(gi2); g.computeVertexNormals(); g.computeBoundingSphere();
      const fmat = new THREE.MeshLambertMaterial({ map: lawnTex(), vertexColors: true, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
      if (RICH_TALLINN && TRACK_WOODS) {
        // (the open field's litter on the grass round the pitch: Martin, 17 Dec 2026, "you can add them also to velodrom
        // inside"; and on the pitch itself a kept field's, a little over half, no bare earth, molehills or flowers: "does
        // it cost much to extend more out, for intance t more the inside of the velodrome"; terrain.js FIELD_GLSL, the
        // picture made with the wood floor's)
        const fw = new Float32Array(gp.length / 3);
        for (let i = 0; i < fw.length; i++) {
          const [u, v] = toUV(gp[i * 3], gp[i * 3 + 2]), out = Math.max(Math.abs(u - PITCH.u) - PITCH.hl, Math.abs(v - PITCH.v) - PITCH.hw);
          fw[i] = out >= 1.5 ? Math.min(1, (out - 1.5) / 3) : -0.55 * Math.min(1, (1.5 - out) / 3);
        }
        g.setAttribute('aField', new THREE.BufferAttribute(fw, 1));
        fieldLitterOn(fmat);
      }
      const m = new THREE.Mesh(g, fmat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome field';
      group.add(m); owned.push(g, m.material);              // (the grass picture is shared: not ours to free)
      // the pitch's lines, 12 cm
      const W = 0xf0f0ee, LW = 0.06;
      const L = (u0, v0, u1, v1) => {
        const du = u1 - u0, dv = v1 - v0, l = Math.hypot(du, dv), nu = (-dv / l) * LW, nv = (du / l) * LW;
        const A = (u, v) => toXZ(PITCH.u + u, PITCH.v + v);
        paint.quad(A(u0 + nu, v0 + nv), A(u1 + nu, v1 + nv), A(u1 - nu, v1 - nv), A(u0 - nu, v0 - nv), W, Math.max(1, Math.round(l / 6)));
      };
      const arc = (cu, cv, r, a0, a1, n = 24) => { for (let k = 0; k < n; k++) { const p0 = a0 + ((a1 - a0) * k) / n, p1 = a0 + ((a1 - a0) * (k + 1)) / n; L(cu + r * Math.cos(p0), cv + r * Math.sin(p0), cu + r * Math.cos(p1), cv + r * Math.sin(p1)); } };
      const { hl, hw } = PITCH;
      L(-hl, -hw, hl, -hw); L(-hl, hw, hl, hw); L(-hl, -hw, -hl, hw); L(hl, -hw, hl, hw); L(0, -hw, 0, hw);
      arc(0, 0, 9.15, 0, Math.PI * 2, 40); arc(0, 0, 0.12, 0, Math.PI * 2, 6);
      for (const e of [-1, 1]) {
        const g0 = e * hl, bx = g0 - e * 16.5, gx = g0 - e * 5.5;
        L(g0, -20.16, bx, -20.16); L(bx, -20.16, bx, 20.16); L(bx, 20.16, g0, 20.16);
        L(g0, -9.16, gx, -9.16); L(gx, -9.16, gx, 9.16); L(gx, 9.16, g0, 9.16);
        arc(g0 - e * 11, 0, 0.12, 0, Math.PI * 2, 6);
        const a = Math.acos(5.5 / 9.15);                   // the arc outside the box
        arc(g0 - e * 11, 0, 9.15, e > 0 ? Math.PI - a : -a, e > 0 ? Math.PI + a : a, 16);
        for (const sv of [-1, 1]) arc(g0, sv * hw, 1, e > 0 ? (sv > 0 ? Math.PI : Math.PI / 2) : (sv > 0 ? -Math.PI / 2 : 0), e > 0 ? (sv > 0 ? 1.5 * Math.PI : Math.PI) : (sv > 0 ? 0 : Math.PI / 2), 6);
      }
      // the asphalt loop at the north-east end: a running loop 1.6 m wide round a long oval of grass
      // (wholly inside the field, nearly 4 m clear of the track's inside edge: it used to reach up on to the track at its
      // outer end, where its pieces were left out and its torn ends lay in the flat band's grass, Martin 1 Dec "some
      // fishiness here")
      const LC = [48, -6.5], LH = 8, LR = 3.6, LW2 = 0.8, stad = (k, o) => {
        // a point k (0..1) round a stadium of straight half length LH (along v) and end radius LR + o
        const per = 4 * LH + 2 * Math.PI * (LR + o), s = k * per, r = LR + o;
        if (s < 2 * LH) return [LC[0] + r, LC[1] - LH + s];
        if (s < 2 * LH + Math.PI * r) { const a = (s - 2 * LH) / r; return [LC[0] + r * Math.cos(a), LC[1] + LH + r * Math.sin(a)]; }
        if (s < 4 * LH + Math.PI * r) return [LC[0] - r, LC[1] + LH - (s - 2 * LH - Math.PI * r)];
        const a = Math.PI + (s - 4 * LH - Math.PI * r) / r; return [LC[0] + r * Math.cos(a), LC[1] - LH + r * Math.sin(a)];
      };
      for (let k = 0; k < 72; k++) {
        const a = stad(k / 72, -LW2), b = stad(k / 72, LW2), c = stad((k + 1) / 72, LW2), d = stad((k + 1) / 72, -LW2);
        if (![a, b, c, d].every((q) => inField(q[0], q[1], 0.6))) continue;          // never up on the track
        paint.quad(toXZ(...a), toXZ(...b), toXZ(...c), toXZ(...d), 0xa7a29c);
      }
    }
    { const m = paint.mesh(); m.castShadow = false; near.add(m); owned.push(m.geometry, m.material); if (m.userData.thin) owned.push(m.userData.thin.geometry, m.userData.thin.material); }
    yield;
    // ---------------- Rapla's tall grass on the field round the pitch (the richer look, ?rich=1; Martin, 16 Dec 2026: "the
    // nice rapla grass to velodrome"): its blades in a band along the track's inside edge, thinning inwards, and thin
    // grass over the rest of the field off the pitch (which is mown), the north-east end round its asphalt loop and
    // clear of the ramps' holes (src/world/rpl/tallgrass.js; ?tallgrass=0 none). In the colours of the field's own lawn.
    if (VELO_GRASS) {
      const NG = 320, gP = [], gN = [], gH = [];
      for (let i = 0; i < NG; i++) {
        const t = (i / NG) * Math.PI * 2, r = se(t, IN), [x, z] = toXZ(r * Math.cos(t), r * Math.sin(t));
        // (inwards: towards the middle, square to the edge as the superellipse's gradient has it)
        const gu = Math.sign(Math.cos(t)) * IN[2] * Math.abs(r * Math.cos(t) / IN[0]) ** (IN[2] - 1) / IN[0], gv = Math.sign(Math.sin(t)) * IN[2] * Math.abs(r * Math.sin(t) / IN[1]) ** (IN[2] - 1) / IN[1];
        const l = Math.hypot(gu, gv), nu = -gu / l, nv = -gv / l;
        gP.push([x, z]); gN.push([nu * CS - nv * SN, nu * SN + nv * CS]); gH.push(0);
      }
      const inHole = (u, v) => [TUN.hole, TUN2.hole].some((H) => { let c = false; for (let i = 0, j = H.length - 1; i < H.length; j = i++) if ((H[i][1] > v) !== (H[j][1] > v) && u < ((H[j][0] - H[i][0]) * (v - H[i][1])) / (H[j][1] - H[i][1]) + H[i][0]) c = !c; return c; });
      const loopD = (u, v) => { const dv = Math.max(0, Math.abs(v + 6.5) - 8); return Math.abs(Math.hypot(u - 48, dv) - 3.6); };
      const offPitch = (u, v) => Math.abs(u - PITCH.u) > PITCH.hl + 3 || Math.abs(v - PITCH.v) > PITCH.hw + 1.5;
      const ok = (x, z) => { const [u, v] = toUV(x, z); return inField(u, v, 0.4) && offPitch(u, v) && !inHole(u, v) && loopD(u, v) > 1.4 && !tunNear(x, z, 1); };
      const lawn = lawnTex(), lc = lawn.image, lw = lc.width, lh = lc.height;
      const lpx = lc.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, lw, lh).data;
      const colourAt = (x, z, c) => {
        const o = ((((Math.floor(z / 4 * lh) % lh) + lh) % lh) * lw + (((Math.floor(x / 4 * lw) % lw) + lw) % lw)) * 4;
        return c.setRGB(lpx[o] / 255, lpx[o + 1] / 255, lpx[o + 2] / 255, THREE.SRGBColorSpace);
      };
      const box = [C[0] - IN[0], C[1] - IN[0], C[0] + IN[0], C[1] + IN[0]];
      yield* tallGrass(near, world, { P: gP, HW: gH, NORM: gN, N: NG }, (side) => (side > 0 ? 0.5 : null), { phone, inside: ok, box, bandOk: ok, colourAt, lift: 0.035, tone: 0.72 });
    }

    // ---------------- goals, benches, the ramp's walls, floodlights
    // (with TLN_PREVIEW the main building, the stands, the goals, benches and masts are Blender's: M, veloblend.js; what a
    // car touches is the same either way)
    const M = TLN_PREVIEW ? yield* bakedModels('velodrome') : null;
    const net = new Parts();
    const goal = (gu, gv, facing, w, h, dep) => {           // facing: +1 the goal's mouth towards +u
      const yawU = Math.atan2(-SN, CS);                    // (a box's x along u)
      const at = (du, dv) => toXZ(gu + du * facing, gv + dv);
      const y = (q) => fieldAt(q[0], q[1]);
      for (const sv of [-1, 1]) { const q = at(0, (sv * w) / 2); p.box(0.12, h, 0.12, 0xf4f4f2, q[0], y(q) + h / 2, q[1], yawU); }
      { const q = at(0, 0); p.box(0.12, 0.12, w + 0.12, 0xf4f4f2, q[0], y(q) + h, q[1], yawU); }
      for (const sv of [-1, 1]) { const q = at(-dep / 2, (sv * w) / 2); p.box(dep, 0.06, 0.06, 0xdedede, q[0], y(q) + 0.04, q[1], yawU); }
      { const q = at(-dep, 0); p.box(0.06, 0.06, w, 0xdedede, q[0], y(q) + 0.04, q[1], yawU); }
      // the net: back, two sides, the top
      { const q = at(-dep * 0.6, 0); net.box(0.02, h * 0.95, w, 0xffffff, q[0], y(q) + h * 0.48, q[1], yawU); }
      for (const sv of [-1, 1]) { const q = at(-dep * 0.3, (sv * w) / 2); net.box(dep * 0.6, h, 0.02, 0xffffff, q[0], y(q) + h / 2, q[1], yawU); }
      { const q = at(-dep * 0.3, 0); net.box(dep * 0.6, 0.02, w, 0xffffff, q[0], y(q) + h, q[1], yawU); }
    };
    if (!M) { goal(PITCH.u - PITCH.hl, PITCH.v, 1, 7.32, 2.44, 2.0); goal(PITCH.u + PITCH.hl, PITCH.v, -1, 7.32, 2.44, 2.0); }
    // (only the pitch's two goals: Martin 30 Nov, "remove the smaller goals")
    const yawU = Math.atan2(-SN, CS);
    if (!M) for (const [bu, bv] of [[-30, -28.3], [8, -28.3], [-12, 28.0], [26, 28.0]]) {        // benches along the touchlines
      const q = toXZ(bu, bv), y = fieldAt(q[0], q[1]);
      p.box(2.2, 0.06, 0.38, 0x8a5c36, q[0], y + 0.45, q[1], yawU);
      for (const e of [-0.9, 0.9]) { const r = toXZ(bu + e, bv); p.box(0.08, 0.45, 0.34, 0x3d4044, r[0], y + 0.22, r[1], yawU); }
    }
    // floodlight masts at the oval's four corners (places guessed but the one by the main building)
    const glow = new Parts(), MASTS = [[-46, 46], [47, 46], [-47, -47], [47, -47]];
    const solids = [];
    for (const [mu, mv] of MASTS) {
      const q = toXZ(mu, mv), y = gy(q[0], q[1]), H = 24, f = Math.atan2(-mv, -mu);
      if (!M) {
        const geo = new THREE.CylinderGeometry(0.18, 0.32, H, 8);
        p.add(geo, 0x8d9196, q[0], y + H / 2, q[1]); geo.dispose();
        const fx = Math.cos(f) * CS - Math.sin(f) * SN, fz = Math.cos(f) * SN + Math.sin(f) * CS;       // towards the field, on the map
        const hy = Math.atan2(-fz, fx) + Math.PI / 2;
        p.box(3.2, 2.0, 0.3, 0x5c6066, q[0] + fx * 0.35, y + H + 0.6, q[1] + fz * 0.35, hy);
        for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) {
          const o = -1.05 + a * 1.05, x = q[0] + fx * 0.55 + Math.cos(hy) * o, z = q[1] + fz * 0.55 - Math.sin(hy) * o;
          glow.box(0.8, 0.7, 0.08, 0xfff6dc, x, y + H + 0.15 + b * 0.9, z, hy);
        }
      }
      solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.5, hz: 0.5, tall: H });
    }
    yield;

    // ---------------- the access tunnel
    const tun = yield* tunnel(TUN, p, glow, solids, { raw, fieldAt, trackMat, meet, stone: !!M });
    const tun2 = yield* tunnel(TUN2, p, glow, solids, { raw, fieldAt, trackMat, meet, stone: !!M });
    tunNear = (x, z, m) => tun.near(x, z, m) || tun2.near(x, z, m) || nearDrive(x, z, m);
    tunShapes.push(tun, tun2);
    yield;
    const way = yield* startWay(p, glow, solids, tun2);
    yield;

    // ---------------- the stands
    const seats = [], WHITE = new THREE.Color(0xe7e8e4), BLUE = new THREE.Color(0x86a3c6), BLUE2 = new THREE.Color(0x93aecd);
    const stand = (sv, u0, u1, rows, blocks) => {
      // the outside edge on this side at u, and the way out from it (in u, v)
      const edge = (u) => { const [A, B, n] = OUT, v = sv * B * Math.max(0, 1 - Math.abs(u / A) ** n) ** (1 / n); return v; };
      const nrm = (u) => {
        const [A, B, n] = OUT, v = edge(u), gu = (n * Math.abs(u) ** (n - 1) / A ** n) * Math.sign(u), gv = (n * Math.abs(v) ** (n - 1) / B ** n) * Math.sign(v);
        const l = Math.hypot(gu, gv) || 1; return [gu / l, gv / l];
      };
      const rimAt = (u) => { const v = edge(u), t = Math.atan2(v, u); return fieldY + bank(1, t); };
      const STEPU = 3;
      for (let u = u0; u < u1 - 0.01; u += STEPU) {
        const ua = u, ub = Math.min(u1, u + STEPU), um = (ua + ub) / 2;
        const [na, nb] = [nrm(ua), nrm(ub)], rim = rimAt(um);
        // the steps (the walkway in front of them is the lip's, running down from the top: APRON)
        for (let k = 0; k < rows; k++) {
          const d0 = k < 0 ? 0.25 : 1.3 + k * 0.8, d1 = k < 0 ? 1.3 : d0 + 0.8, top = k < 0 ? rim - 1.05 : rim - 0.7 + 0.42 * k;
          const qa = toXZ(ua + na[0] * (d0 + d1) / 2, edge(ua) + na[1] * (d0 + d1) / 2), qb = toXZ(ub + nb[0] * (d0 + d1) / 2, edge(ub) + nb[1] * (d0 + d1) / 2);
          const qm = [(qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2], l = Math.hypot(qb[0] - qa[0], qb[1] - qa[1]);
          const ground = Math.min(raw(qm[0], qm[1]), top - 0.4) - 1.5;
          p.box(l + 0.04, top - ground, d1 - d0, k < 0 ? 0x9e9b93 : (k % 2 ? 0xa9a69e : 0xb1aea6), qm[0], (top + ground) / 2, qm[1], Math.atan2(-(qb[1] - qa[1]), qb[0] - qa[0]));
        }
        // (no solid: a car drives up the stand, the ground under it a slope, standY)
      }
      // the seats: one every 0.5 m along each row, none in the aisles; the block's colour
      for (let k = 0; k < rows; k++) {
        for (let u = u0 + 0.35; u < u1 - 0.3; u += 0.5) {
          const blk = blocks.find((b) => u >= b[0] && u < b[1]);
          if (!blk) continue;
          const n = nrm(u), d = 1.3 + k * 0.8 + 0.42, q = toXZ(u + n[0] * d, edge(u) + n[1] * d), top = rimAt(u) - 0.7 + 0.42 * k;
          const fx = -(n[0] * CS - n[1] * SN), fz = -(n[0] * SN + n[1] * CS);                   // looking in, towards the track
          const c = blk[2] === 'w' ? WHITE : (Math.floor(u * 7 + k * 3) % 5 === 0 ? BLUE2 : BLUE);
          seats.push([q[0], top, q[1], Math.atan2(fx, fz), 1, c]);
        }
      }
    };
    // the west stand: white, blue, blue, blue, white (aisles between); the east one in front of the main building
    if (M) yield* veloModels(M, { group, near, C, toXZ, yawU, y0: fieldY - 5.05, rimAt: (u, v) => fieldY + bank(1, Math.atan2(v, u)), OUT, fieldAt, gy, PITCH, MASTS, shadows, phone, far: seatGeometry });
    else {
    stand(-1, -38, 41, 9, [[-37.5, -24, 'w'], [-22.8, -6, 'b'], [-4.8, 12, 'b'], [13.2, 28, 'b'], [29.2, 40.5, 'w']]);
    yield;
    stand(1, -26, 31, 7, [[-25.5, -16, 'w'], [-14.8, -5, 'b'], [-3.8, 7, 'w'], [8.2, 18, 'b'], [19.2, 30.5, 'w']]);
    yield;
    const seatGeo = seatGeometry(); owned.push(seatGeo);
    const seatMat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); owned.push(seatMat);
    for (const im of instanced(seatGeo, seatMat, seats, 1200)) { im.castShadow = false; im.receiveShadow = true; near.add(im); }
    }
    yield;

    // ---------------- the start area: the kiosk shelter, its walls, tables, stones, hedges, the board
    // (with TLN_PREVIEW the shelter, its walls and what stands there are Blender's: S, veloblend.js; its solids are the ones below)
    const S = M ? yield* bakedModels('start') : null, TH = S ? yield* bakedModels('things') : null, own = !(S && TH);
    const lime = own ? limestoneTexture() : null, atlas = paintAtlas(); if (lime) owned.push(lime); owned.push(atlas);
    const T = texBoxes();
    const g0 = gy(...sh(12, 0));
    const roofY = g0 + 2.65;
    // the kiosk at the north end (limestone), the low wall beyond it, the end wall at the south end
    if (own) {
      { const q = sh(4.3, 0); T.box(q[0], q[1], SD, 4.3, 1.55, g0 - 0.4, roofY); }
      { const q = sh(-1.4, -1.35); T.box(q[0], q[1], SD, 1.4, 0.22, g0 - 0.4, g0 + 1.0); }
      { const q = sh(23.3, 0); T.box(q[0], q[1], SD, 1.25, 1.55, g0 - 0.4, roofY); }
    }
    // the curved wall: limestone, 1.4 m (Blender's 2.2, as it stands), from the shelter's end round towards the road
    {
      const n = 10, Y0 = g0 - 0.4, Y1 = g0 + 1.4, w = 0.25, tall = own ? 1.4 : 2.2;
      let al = 0;
      for (let k = 0; k < n; k++) {
        const a0 = ARC.a0 + ((ARC.a1 - ARC.a0) * k) / n, a1 = ARC.a0 + ((ARC.a1 - ARC.a0) * (k + 1)) / n;
        const P0 = (a, r) => [ARC.c[0] + r * Math.cos(a), ARC.c[1] + r * Math.sin(a)];
        const o0 = P0(a0, ARC.r + w), o1 = P0(a1, ARC.r + w), i0 = P0(a0, ARC.r - w), i1 = P0(a1, ARC.r - w);
        const l = Math.hypot(o1[0] - o0[0], o1[1] - o0[1]);
        if (own) { T.face(o1, o0, Y0, Y1, al); T.face(i0, i1, Y0, Y1, al); T.top(o0, o1, i1, i0, Y1); }
        al += l;
        const m = P0((a0 + a1) / 2, ARC.r), da = [o1[0] - o0[0], o1[1] - o0[1]];
        if (own) p.box(l + 0.05, 0.08, 0.6, 0x9a978f, m[0], Y1 + 0.04, m[1], Math.atan2(-da[1], da[0]));
        solids.push({ x: m[0], z: m[1], yaw: Math.atan2(-da[1], da[0]), hx: l / 2 + 0.1, hz: 0.5, tall });
      }
    }
    const limeMesh = own ? T.mesh(new THREE.MeshLambertMaterial({ map: lime }), 1.6) : null;
    if (limeMesh) { limeMesh.castShadow = shadows; group.add(limeMesh); owned.push(limeMesh.geometry, limeMesh.material); }
    solids.push({ x: sh(4.3, 0)[0], z: sh(4.3, 0)[1], yaw: SHYAW, hx: 4.3, hz: 1.55, tall: 2.7 }, { x: sh(23.3, 0)[0], z: sh(23.3, 0)[1], yaw: SHYAW, hx: 1.25, hz: 1.55, tall: 2.7 });
    // the roof: a concrete slab with its edge, the pillars, the counter and its shutter
    if (own) { const q = sh(12.3, 0); p.box(SHL + 0.6, 0.32, 3.9, 0x8c8f8a, q[0], roofY + 0.16, q[1], SHYAW); p.box(SHL + 0.7, 0.12, 4.0, 0x6f7d70, q[0], roofY + 0.37, q[1], SHYAW); }
    for (const a of [9.3, 13.1, 16.9, 20.4]) {
      const q = sh(a, -1.0), y = gy(q[0], q[1]);
      if (own) p.box(0.46, roofY - y + 0.3, 0.46, 0xa3a39d, q[0], (roofY + y - 0.3) / 2, q[1], SHYAW);
      solids.push({ x: q[0], z: q[1], yaw: SHYAW, hx: 0.5, hz: 0.5, tall: 2.7 });
    }
    if (own) {
      const q = sh(4.4, -1.6); p.box(3.4, 1.25, 0.05, 0xdedcd5, q[0], g0 + 1.6, q[1], SHYAW);
      for (let k = 1; k < 8; k++) { const r = sh(2.7 + k * 0.42, -1.63); p.box(0.02, 1.2, 0.02, 0xbab8b0, r[0], g0 + 1.6, r[1], SHYAW); }
      const c = sh(4.4, -1.75); p.box(3.6, 0.06, 0.32, 0x9a9890, c[0], g0 + 0.96, c[1], SHYAW);
      // the SB sign box on the roof over the kiosk
      const s = sh(4.6, -0.6); p.box(1.6, 1.0, 0.45, 0xe2701a, s[0], roofY + 0.45 + 0.5, s[1], SHYAW);
    }
    // the pictures: the sign's face, the posters, the hours; the main building's end wall
    const Q = wallQuads(AW * PPM * paintScale(), AH * PPM * paintScale(), PPM * paintScale());
    {
      const W = (a0, a1, c, y0, y1, reg) => Q.face(sh(a0, c), sh(a1, c), y0, y1, reg);     // (the west faces, seen from the west: north at the left)
      W(3.8, 5.4, -0.84, roofY + 0.45, roofY + 1.45, R.sb);
      W(1.6, 2.5, -1.58, g0 + 0.9, g0 + 2.3, R.cup);
      W(6.5, 7.2, -1.58, g0 + 0.9, g0 + 2.3, R.kebab);
      W(3.3, 5.5, -1.58, g0 + 2.27, g0 + 2.57, R.hours);
      // (the end wall looks south-west: the quad stands 6 cm off it, its left the north-west corner)
      const { a, b, y0 } = SPORT, dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), ox = (-dz / l) * 0.06, oz = (dx / l) * 0.06;
      if (!M) Q.face([a[0] + ox, a[1] + oz], [b[0] + ox, b[1] + oz], y0, y0 + 8.0, R.face);
      // (Blender's end wall has its window, its shop door and board: of the painted one only the club's logo, at its right)
      else Q.face([a[0] + (dx * 3.95) / l + ox, a[1] + (dz * 3.95) / l + oz], [a[0] + (dx * 6.95) / l + ox, a[1] + (dz * 6.95) / l + oz], y0 + 4.5, y0 + 8.0, { x: R.face.x + 3.95, y: R.face.y + 0.5, w: 3.0, h: 3.5 });
    }
    const qm = Q.mesh(new THREE.MeshLambertMaterial({ map: atlas, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }));
    group.add(qm); owned.push(qm.geometry, qm.material);
    // the stair up the side of the main building's end: 18 steps parallel to the wall, a white parapet
    if (!M) {
      const { a, b, y0 } = SPORT, l = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], out = [d[1], -d[0]];    // out: away from the building
      const at = (s, o) => [a[0] + d[0] * s + out[0] * o, a[1] + d[1] * s + out[1] * o], yaw = Math.atan2(-d[1], d[0]);
      for (let k = 0; k < 18; k++) {
        const s = 2.3 - k * 0.33, q = at(s, 0.85), top = y0 + 0.17 * (k + 1);
        p.box(0.34, top - y0 + 0.1, 1.4, 0xb9b7b0, q[0], (top + y0 - 0.1) / 2, q[1], yaw);
      }
      for (let k = 0; k < 6; k++) {
        const s0 = 2.45 - k, q = at(s0 - 0.5, 1.62), top = y0 + 0.17 * (k * 3 + 1.5) + 0.95;
        p.box(1.02, 1.0, 0.18, 0xe9e8e3, q[0], top - 0.5 + 0.1, q[1], yaw);
      }
    }
    // picnic tables, the bench, the bin by the shelter
    const table = (q, yaw) => {
      const y = gy(q[0], q[1]);
      p.box(1.9, 0.06, 0.75, 0x7b5434, q[0], y + 0.74, q[1], yaw);
      for (const e of [-1, 1]) {
        const r = [q[0] - Math.sin(yaw) * 0 + Math.cos(yaw + Math.PI / 2) * 0.62 * e, q[1] - Math.sin(yaw + Math.PI / 2) * 0.62 * e];
        p.box(1.9, 0.05, 0.28, 0x6f4a2d, r[0], y + 0.44, r[1], yaw);
      }
      for (const e of [-0.75, 0.75]) { const r = [q[0] + Math.cos(yaw) * e, q[1] - Math.sin(yaw) * e]; p.box(0.08, 0.74, 1.5, 0x5a3c25, r[0], y + 0.37, r[1], yaw); }
    };
    if (own) { table(sh(5.8, -3.6), SHYAW); table(sh(14.6, 0.2), SHYAW + 0.12); }
    if (own) { const q = sh(18.3, 0.1), y = gy(q[0], q[1]); p.box(1.8, 0.05, 0.42, 0x8a6240, q[0], y + 0.45, q[1], SHYAW); p.box(1.8, 0.35, 0.05, 0x8a6240, q[0], y + 0.75, sh(18.3, 0.32)[1], SHYAW);
      for (const e of [-0.7, 0.7]) { const r = sh(18.3 + e, 0.1); p.box(0.06, 0.45, 0.4, 0x3d4044, r[0], y + 0.22, r[1], SHYAW); } }
    if (own) { const q = sh(8.7, -2.0), y = gy(q[0], q[1]); p.box(0.45, 0.8, 0.45, 0x4a5056, q[0], y + 0.4, q[1], SHYAW); }
    // the notice board among the pines: two brown posts, a white board
    if (own) {
      const [bx, bz, f] = BOARD, y = gy(bx, bz), yaw = f + Math.PI / 2, ax = Math.cos(yaw), az = -Math.sin(yaw);
      for (const e of [-0.65, 0.65]) p.box(0.1, 2.4, 0.1, 0x7a4a2c, bx + ax * e, y + 1.2, bz + az * e, yaw);
      p.box(1.4, 1.5, 0.06, 0xf2f2ee, bx, y + 1.35, bz, yaw);
      p.box(1.5, 0.08, 0.1, 0x7a4a2c, bx, y + 2.12, bz, yaw);
    }
    // boulders
    {
      const rock = rockGeometry();
      for (const [x, z, s] of STONES) {
        if (tunNear(x, z, 0.8)) continue;
        if (roadNear(x, z, 6)) continue;
        if (own) { const y = gy(x, z), g = rock.clone().scale(s, s, s).rotateY((x * 7.1 + z) % 6.28); p.add(g, 0x8e8c86, x, y + s * 0.22, z); g.dispose(); }
        if (s > 0.5) solids.push({ x, z, yaw: 0, hx: s * 0.9, hz: s * 0.9, tall: s });
      }
      rock.dispose();
    }
    if (!own) yield* startModels(S, TH, { group, near, sh, yaw: SHYAW, g0, gy, STONES, BOARD, clear: (x, z) => !tunNear(x, z, 0.8) && !roadNear(x, z, 6), solids, shadows });
    yield;
    // the hedges along the road (never within a metre and a half of the road's edge)
    const kit = leafyPlants(group, shadows);
    plantHedges(kit);
    if (kit.ok) kit.finish();
    // (in parts of 40: each is written into the obstacle field of the squares it is in, the fence's 240 together were
    // a long frame on the lap)
    // the lap's halo lines and the arch over the finish line (src/world/tln/velohalo.js), on the banked ground
    {
      const trackY = (x, z) => {                          // (the drawn track's own surface, as its paint lies on it)
        const [u, v] = toUV(x, z), t = Math.atan2(v, u), ri = se(t, IN), ro = se(t, OUT);
        const s = Math.max(0, Math.min(1, (Math.hypot(u, v) - ri) / (ro - ri)));
        return Math.max(fieldY + bank(s, t), gy(x, z) + 0.03) + 0.02;
      };
      const hl = haloLines(trackY);
      group.add(hl); owned.push(hl.geometry, hl.material);
      // the worn line and tyre marks baked from the laps driven here (src/world/tln/veloline.js), on the same surface
      veloLine = createVeloLine(group, trackY);
      yield;
      // (the Majoraadi stage's black gantry, with moving neon lines instead of its flames: Martin 1 Dec, "change the start
      // arc to the same one as in majoraadi, no flames but some vapor wave neon lights moving"; its towers on the turf and
      // past the top, the line's sheet of light in its opening)
      {
        const V0 = FIN_V0 - 2.6, V1 = FIN_V1 + 1.3, [mx, mz] = toXZ(FIN_U, (V0 + V1) / 2);
        // (the outer tower, by the main stand, -1 across the arch: 20 cm of give on its inner face, Martin 3 Dec 2026: "add some
        // leeway when pushing against it, give like 20cm deformation room")
        const arch = buildArch({ group, world, x: mx, z: mz, tx: CS, tz: SN, half: (V1 - V0) / 2 - 0.725, clear: 4.6, glow: true, neon: true, give: [0.2, 0] });
        archNeon = arch;
        lapSign = signFor(arch.group, (V1 - V0) / 2 - 0.725, 4.6);
        owned.push(lapSign.mesh.geometry, lapSign.mesh.material, lapSign.tex);
        arch.group.traverse((o) => { if (o.isMesh) owned.push(o.geometry); });
        if (arch.lights) owned.push(arch.lights.mesh.material, arch.lights.tex);
        if (arch.glow) owned.push(arch.glow.material);
      }
      yield;
    }
    for (let k = 0; k < solids.length; k += 40) { world.addSolids(solids.slice(k, k + 40)); yield; }

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); owned.push(m.geometry, m.material); }
    const nm = net.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide }));
    if (nm) { nm.matrixAutoUpdate = false; near.add(nm); owned.push(nm.geometry, nm.material); }
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); owned.push(gm.geometry, gm.material); }
    yield 'frame';
    if (lime) { jobs.upload(lime); yield 'frame'; }
    jobs.upload(atlas);
    yield 'frame';
    jobs.upload(way.tex);
    yield;
    yield* fillGaps(bankQuads);
    yield* tun.dig();                                    // (last: everything above was laid on the undug ground)
    yield* tun2.dig();
  }

  // ---------------- the way from the start: the two lanes as see-through halos (Martin 1 Dec: "remove majority of
  // the arrows and all the dots. instead of it make the roads halo"), a chevron now and then, the two signs floating
  // over the lanes, the headwall's sign
  function* startWay(p, glow, solids, tun2) {
    const gy = (x, z) => world.heightAt(x, z);
    const PINK = 0xffa3e0, BLUE = 0x8fd4ff;
    const side = (q, w) => [q.x - q.tz * w, q.z + q.tx * w];    // (w > 0: right of the way along)
    const lit = { pos: [], col: [], idx: [] }, c3 = new THREE.Color();
    // a halo along a way [{ x, z, tx, tz, s, y? }]: bright edges glowing inwards, the middle faint, the ground seen
    // through it all; fade(s) 0..1 fades it in and out along
    const ACROSS = [[-1.12, 0], [-1, 0.8], [-0.93, 0.42], [-0.72, 0.16], [0, 0.1], [0.72, 0.16], [0.93, 0.42], [1, 0.8], [1.12, 0]];
    const halo = (pts, hw, hex, fade) => {
      c3.setHex(hex);
      let prev = -1;
      for (let i = 0; i < pts.length; i += 2) {
        const q = pts[i], f = fade(q.s), o = lit.pos.length / 4;
        for (const [k, al] of ACROSS) {
          const [x, z] = q.L ? [q.x + (q.R[0] - q.x) * k, q.z + (q.R[1] - q.z) * k] : side(q, k * (q.hw ?? hw));
          lit.pos.push(x, q.y != null ? q.y + 0.03 : gy(x, z) + 0.06, z, 0);
          lit.col.push(c3.r, c3.g, c3.b, al * f);
        }
        if (prev >= 0) for (let j = 0; j < ACROSS.length - 1; j++) lit.idx.push(prev + j, o + j, o + j + 1, prev + j, o + j + 1, prev + j + 1);
        prev = o;
      }
    };
    const chevron = (x, y, z, dx, dz, hex) => {
      c3.setHex(hex);
      for (const e of [-1, 1]) {
        const tip = [x + dx * 0.6, z + dz * 0.6], back = [x - dx * 0.55 - dz * e * 1.0, z - dz * 0.55 + dx * e * 1.0];
        const ax = back[0] - tip[0], az = back[1] - tip[1], al = Math.hypot(ax, az), px = (-az / al) * 0.16, pz = (ax / al) * 0.16;
        const o = lit.pos.length / 4;
        for (const [qx, qz] of [[tip[0] + px, tip[1] + pz], [back[0] + px, back[1] + pz], [back[0] - px, back[1] - pz], [tip[0] - px, tip[1] - pz]]) {
          lit.pos.push(qx, y, qz, 0); lit.col.push(c3.r, c3.g, c3.b, 0.9);
        }
        lit.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
      }
    };
    // a few chevrons: one every 15 m from s0 on
    const marks = (pts, hex, s0) => {
      let nc = s0;
      for (const q of pts) if (q.s >= nc) { chevron(q.x, (q.y != null ? q.y + 0.03 : gy(q.x, q.z) + 0.06) + 0.01, q.z, q.tx, q.tz, hex); nc += 15; }
    };
    const ramp = (s, a, b) => Math.min(1, Math.max(0, (s - a) / (b - a)));
    // the drive, then on down the tunnel and up into the field (its middle line runs field first)
    const drive = [...DRIVE.pts];
    {
      const T = tun2.line;
      let s = DRIVE.pts[DRIVE.pts.length - 1].s;
      for (let i = T.length - 2; i >= 0; i--) {
        const a = T[Math.min(T.length - 1, i + 1)], b = T[Math.max(0, i - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        s += Math.hypot(T[i][0] - T[i + 1][0], T[i][1] - T[i + 1][1]);
        drive.push({ x: T[i][0], z: T[i][1], y: T[i][2], tx: (b[0] - a[0]) / l, tz: (b[1] - a[1]) / l, s, tun: true });
      }
    }
    const dEnd = drive[drive.length - 1].s;
    halo(drive.filter((q) => !q.tun), DRIVE.hw, PINK, (s) => ramp(s, 0, 4));
    halo(drive.filter((q) => q.tun), 3.0, PINK, (s) => 1 - ramp(s, dEnd - 8, dEnd));
    marks(drive, PINK, 24);
    // the blue bend on to the hotlap, his second try (BEND above)
    halo(BEND.pts, 0, BLUE, (s) => ramp(s, 0, 4) * (1 - ramp(s, BEND.len - 6, BEND.len)));
    yield;
    {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(lit.pos.filter((v, i) => i % 4 !== 3), 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(lit.col, 4));
      g.setIndex(lit.idx); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }));
      m.matrixAutoUpdate = false; m.name = 'velodrome halo lanes';
      group.add(m); owned.push(g, m.material);
    }
    // the two signs floating side by side over the lanes where they still run together, 14 m on from the start; the
    // headwall's sign over the tunnel's mouth
    const tex = neonTexture(); owned.push(tex);
    const signMat = (depthTest) => sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.02, depthTest, depthWrite: false, toneMapped: false, side: THREE.DoubleSide }));
    const signIn = (over) => { const m = signMat(!over); signOver(m, over); return m; };
    // the floating pills are drawn over everything, last (Martin 1 Dec: "show the signs through all the forestry and
    // leaves"); the headwall's sign stays in the scene's depth
    const overMat = signIn(true), wallMat = signIn(false); owned.push(overMat, wallMat);
    pills.mat = overMat;
    const plane = (w, h, u1, v0, v1, x, y, z, nx, nz, over = false) => {
      const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv;
      for (let i = 0; i < uv.count; i++) { uv.setY(i, uv.getY(i) > 0.5 ? v1 : v0); uv.setX(i, uv.getX(i) > 0.5 ? u1 : 0); }
      g.rotateY(Math.atan2(nx, nz)); g.translate(x, y, z);
      const m = new THREE.Mesh(g, over ? overMat : wallMat); m.matrixAutoUpdate = false; m.renderOrder = over ? 20 : 2; group.add(m); owned.push(g);
    };
    {
      // (Martin 1 Dec: "move the pills 50m more back and make them a lot larger ... if you start driving you see them
      // longer", then twice that and 5 m nearer: 59 m on, the hotlap's over its lane, the velodrome's beside it to the left, both well clear above)
      const { fx, fz } = START, rx = -fz, rz = fx, AL = 59, H = 6.4, WV = H * 4, WP = H * 6, GAP = 2.0;
      let cL = 0, bd = Infinity;
      for (const q of LINK.pts) { const d = Math.abs((q.x - PAD[0]) * fx + (q.z - PAD[1]) * fz - AL); if (d < bd) { bd = d; cL = (q.x - PAD[0]) * rx + (q.z - PAD[1]) * rz; } }
      const at = (a) => [PAD[0] + fx * AL + rx * a, PAD[1] + fz * AL + rz * a];
      const y = gy(...at(cL)) + 5.2 + H / 2;
      for (const [a, w, u1, v0, v1] of [[cL - WP / 2 - GAP - WV / 2, WV, 1024 / NEON_W, 0.5, 1], [cL, WP, 1, 0, 0.5]]) {
        const [x, z] = at(a);
        plane(w, H, u1, v0, v1, x, y, z, -fx, -fz, true); pills.x = x; pills.z = z;               // (facing the start)
      }
    }
    {
      const { q, y0, y1, w } = tun2.mouth, h = Math.min(1.2, (y1 - y0) * 0.8), ww = Math.min(w * 0.85, h * 4);
      plane(ww, ww / 4, 1024 / NEON_W, 0.5, 1, q.x + q.tx * 1.0, y0 + Math.min((y1 - y0) / 2, 1.3), q.z + q.tz * 1.0, q.tx, q.tz);   // (on the headwall's face, 0.975 m out)
    }
    return { tex };
  }

  // ---------------- the access tunnel (TUN): its floor and walls, the ceiling under the track and the path, the two
  // mouths, rails along the open ramps, lamps inside. Drivable: the ground in it is lowered (a bump the kerbs leave
  // out), the track and the path over its covered part are a slab a car up there stands on, and the map's own ground
  // is left out over the open ramps (holes, put back on each new drawing of that ground in update).
  // The map's own ground is left out a whole triangle at a time (2 m, more further off) wherever one corner is on the
  // track, under the bank or a stand (DROP, patchHoles), but the velodrome's own ground stops at its own edges: in the
  // gaps between them the map's coarse ground showed, the low-detail backdrop drawn first under everything, pale
  // triangles at another height (Martin 3 Dec 2026: "quite a lot of weird see through places around the velodrome edge
  // ... there should not be a possibility to see anywhere underground unless it is a tunnel"): the bank's ragged outer
  // edge, the combs of short and long rows by the east terraces, the stands' ends and backs, round the arch's feet. So
  // a grass sheet a few centimetres under the ground the cars feel, in 1 m squares, wherever such a triangle may have
  // been left out and nothing of the velodrome's own covers the ground (under the map's kept ground it is out of sight);
  // not on the track or the field, nor at the tunnels' ramps and walls, which draw their own. Built once, one mesh.
  function* fillGaps(bankQuads) {
    // what the velodrome's own ground covers, on a 0.5 m grid over DROP's square: the lip and the bank (their quads),
    // the stands (their steps), the track and the field (all inside the top)
    const N2 = DROP.n * 2, cov = new Uint8Array(N2 * N2);
    const cell = (x, z) => [Math.floor((x - DROP.x0) * 2), Math.floor((z - DROP.z0) * 2)];
    const inTri = (px, pz, ax, az, bx, bz, cx, cz) => {
      const d1 = (px - bx) * (az - bz) - (ax - bx) * (pz - bz), d2 = (px - cx) * (bz - cz) - (bx - cx) * (pz - cz), d3 = (px - ax) * (cz - az) - (cx - ax) * (pz - az);
      return !((d1 < 0 || d2 < 0 || d3 < 0) && (d1 > 0 || d2 > 0 || d3 > 0));
    };
    for (let q = 0; q < bankQuads.length; q += 8) {
      const Q = bankQuads;
      const [c0, r0] = cell(Math.min(Q[q], Q[q + 2], Q[q + 4], Q[q + 6]), Math.min(Q[q + 1], Q[q + 3], Q[q + 5], Q[q + 7]));
      const [c1, r1] = cell(Math.max(Q[q], Q[q + 2], Q[q + 4], Q[q + 6]), Math.max(Q[q + 1], Q[q + 3], Q[q + 5], Q[q + 7]));
      for (let r = Math.max(0, r0); r <= Math.min(N2 - 1, r1); r++) {
        for (let c = Math.max(0, c0); c <= Math.min(N2 - 1, c1); c++) {
          // (a half-metre square counts as covered when its middle is: the sheet's 1 m squares need all four)
          const x = DROP.x0 + (c + 0.5) / 2, z = DROP.z0 + (r + 0.5) / 2;
          if (inTri(x, z, Q[q], Q[q + 1], Q[q + 2], Q[q + 3], Q[q + 4], Q[q + 5]) || inTri(x, z, Q[q], Q[q + 1], Q[q + 4], Q[q + 5], Q[q + 6], Q[q + 7])) cov[r * N2 + c] = 1;
        }
      }
      if ((q & 2047) === 0 && jobs.late()) yield;
    }
    // where the map's ground may be left out: within RE m of a DROP cell (its triangles reach that far from a corner;
    // further off the map's ground is drawn coarser, in bigger triangles) or of a tunnel's walls (holes.tests)
    const RE = 5, n = DROP.n, near = new Uint8Array(n * n), tmp = new Uint8Array(n * n);
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
      let on = DROP.m[r * n + c] === 1;
      if (!on) { const x = DROP.x0 + c + 0.5, z = DROP.z0 + r + 0.5; for (const t of holes.tests) if (t(x, z)) { on = true; break; } }
      if (on) for (let k = Math.max(0, c - RE); k <= Math.min(n - 1, c + RE); k++) tmp[r * n + k] = 1;
      if (c === n - 1 && (r & 15) === 15 && jobs.late()) yield;
    }
    for (let c = 0; c < n; c++) for (let r = 0; r < n; r++) if (tmp[r * n + c]) for (let k = Math.max(0, r - RE); k <= Math.min(n - 1, r + RE); k++) near[k * n + c] = 1;
    yield;
    const pos = [], uv = [], col = [], idx = [], vAt = new Map(), cL = new THREE.Color();
    const vert = (c, r) => {
      const key = r * (n + 1) + c;
      let i = vAt.get(key);
      if (i === undefined) {
        const x = DROP.x0 + c, z = DROP.z0 + r, [u, v] = toUV(x, z), t = Math.atan2(v, u), f = Math.min(1, Math.max(0, Math.hypot(u, v) - se(t, OUT)) / 6);
        i = pos.length / 3; vAt.set(key, i);
        // (under a stand's steps the map's own ground, inside their boxes: the cars' ground there is the slope over the rows)
        const st = standOf(u, v), e = Math.hypot(u, v) - se(t, OUT), under = st && e > APRON.walk && e < standBack(st);
        const h = world.heightAt(x, z);
        pos.push(x, (under ? Math.min(h - ownAt(x, z), h - 0.55) : h) - 0.06, z); uv.push(x / 4, z / 4);
        cL.setRGB(1.02 - 0.06 * f, 1.0 - 0.03 * f, 0.92 - 0.04 * f); col.push(cL.r, cL.g, cL.b);    // (as the bank's grass)
      }
      return i;
    };
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (!near[r * n + c]) continue;
        const x = DROP.x0 + c, z = DROP.z0 + r;
        // (all four half-metre squares covered: nothing to fill)
        const k = r * 2 * N2 + c * 2;
        if (cov[k] && cov[k + 1] && cov[k + N2] && cov[k + N2 + 1]) continue;
        let skip = false, inStand = 0;
        for (const [dx, dz] of [[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]]) {
          const [u, v] = toUV(x + dx, z + dz);
          // (inside the top: the track and the field; a tunnel's ramp, walls and verges; the drive)
          if (Math.hypot(u, v) < se(Math.atan2(v, u), OUT) + 0.05 || openNearUV(u, v, 0.02)) { skip = true; break; }
          const st = standOf(u, v), e = Math.hypot(u, v) - se(Math.atan2(v, u), OUT);
          if (st && e > APRON.walk && e < standBack(st) - 0.6) inStand++;
        }
        if (skip || inStand === 5) continue;                 // (wholly under a stand's steps)
        const a = vert(c, r), b = vert(c + 1, r), d = vert(c + 1, r + 1), e = vert(c, r + 1);
        const hs = [a, b, d, e].map((i) => pos[i * 3 + 1]);
        if (Math.max(...hs) - Math.min(...hs) > 1.2) continue;   // (a step: a wall's foot, not ground)
        idx.push(a, e, b, b, e, d);
      }
      if ((r & 7) === 7 && jobs.late()) yield;
    }
    if (!idx.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, laidLawn(new THREE.MeshLambertMaterial({ map: lawnTex(), vertexColors: true })));
    m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome gap fill';
    group.add(m); owned.push(g, m.material);                // (the grass picture is shared: not ours to free)
  }

  function* tunnel(TUN, p, glow, solids, { raw, fieldAt, trackMat, stone = false }) {      // (stone: its open walls, mouths and rails are Blender's, veloblend.js)
    const { DEPTH, CLEAR } = TUN, HW = Math.max(...TUN.hw) + Math.max(TUN.flare || 0, TUN.flareR || 0), WALL = Math.max(...TUN.wall);   // (the widest, for boxes round it)
    // the middle line: a Catmull-Rom curve through the points, a sample every 0.5 m with its way along (s)
    const P = TUN.pts, L = [], at = { };
    for (let i = 0; i < P.length - 1; i++) {
      const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)];
      const n = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / 0.5));
      if (i === TUN.bottom) at.bottom = L.length;
      if (i === TUN.in) at.in = L.length;
      if (i === TUN.out) at.out = L.length;
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        const f = (q) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3);
        L.push({ u: f(0), v: f(1) });
      }
    }
    L.push({ u: P[P.length - 1][0], v: P[P.length - 1][1] });
    let s = 0;
    for (let i = 0; i < L.length; i++) {
      const q = L[i], [x, z] = toXZ(q.u, q.v);
      if (i) s += Math.hypot(x - L[i - 1].x, z - L[i - 1].z);
      Object.assign(q, { x, z, s });
    }
    for (let i = 0; i < L.length; i++) {                  // the way along, and across to the left
      const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z);
      L[i].tx = (b.x - a.x) / l; L[i].tz = (b.z - a.z) / l; L[i].nx = -L[i].tz; L[i].nz = L[i].tx;
    }
    const S = { bottom: L[at.bottom].s, in: L[at.in].s, out: L[at.out].s, end: s };
    const across = (s, [a, b]) => a + (b - a) * Math.min(1, Math.max(0, (s - S.in) / (S.out - S.in)));
    const hwS = (s) => across(s, TUN.hw), wlS = (s) => across(s, TUN.wall);
    // the flare: on the +v side (FS: which way across that is) the field's ramp is wider by up to TUN.flare at its top
    const FS = L[0].nx * -SN + L[0].nz * CS > 0 ? 1 : -1;
    // (and on the other side the passage widened by widenR, the flare there growing from that)
    const WR = TUN.widenR || 0, FR = TUN.flareR || 0;
    const extS = (s, e) => {
      if (e === FS) return TUN.flare && s < S.in ? TUN.flare * (1 - s / S.in) : 0;
      if (s < S.in) return WR + (FR - WR) * (1 - s / S.in);
      const t = Math.min(1, Math.max(0, (S.out - 2 - s) / 8));
      return WR * t * t * (3 - 2 * t);
    };
    const wS = (s, e) => hwS(s) + extS(s, e);                         // the clear half width on side e
    const hwq = (q, e) => wS(q.s, e);
    for (const q of L) { q.hw = hwS(q.s); q.wl = wlS(q.s); }
    // a cell of the grid below inside the clear width, and m more (gd: signed, + on the side the normal points to)
    const inW = (k, m) => Math.abs(gd[k]) < wS(gs[k], gd[k] >= 0 ? 1 : -1) + m;
    const F = fieldY - DEPTH, gA = fieldAt(L[0].x, L[0].z), last = L[L.length - 1];
    // the outer ramp comes up to the path as it lies beyond the dip the map's ground has there
    const gE = Math.max(raw(last.x, last.z), raw(last.x + last.tx * 2, last.z + last.tz * 2));
    const ease = (t) => { t = Math.min(1, Math.max(0, t)); return 0.5 * t + 0.5 * t * t * (3 - 2 * t); };
    const floorAt = (s) => (s < S.bottom ? gA + (F - gA) * ease(s / S.bottom) : s <= S.out ? F : F + (gE - F) * ease((s - S.out) / (S.end - S.out)));
    const covered = (s) => s > S.in && s < S.out;
    // the ground outside as the velodrome draws it: the map's, and behind the track's top the run-off bank over it
    // (APRON; the same as the cars' ground there)
    const bankY = (x, z) => {
      const r0 = raw(x, z), [u, v] = toUV(x, z), t = Math.atan2(v, u), ri = se(t, IN), ro = se(t, OUT), e = Math.hypot(u, v) - ro;
      if (e <= 0 || e >= APRON.max) return r0;
      const h = apronY(fieldY + bank(1, t), e, topSlope(t, ro - ri));
      return h + Math.max(0, r0 - h) * smooth(0, APRON.riseTo, e);
    };
    // the ground beside it: the field's beside the inner ramp, outside the map's (past the dip it shows there)
    const sideAt = (q, e) => {
      const x = q.x + q.nx * e * (hwq(q, e) + q.wl), z = q.z + q.nz * e * (hwq(q, e) + q.wl);
      if (q.s < S.in + 0.01) return fieldAt(x, z);
      // (outside, the ground as drawn: by the outer mouth the velodrome's run-off bank stands metres over the map's
      // ground, and walls only as high as the map's left a gap under its edge, see-through: Martin 1 Dec)
      const gnd = (x, z) => (q.s > S.out - 0.01 ? Math.max(bankY(x, z), world.heightAt(x, z) - world.kerbAt(x, z)) : raw(x, z));
      let g = gnd(x, z);
      for (const k of [0.8, 1.6]) g = Math.max(g, gnd(x + q.nx * e * k, z + q.nz * e * k));
      return g;
    };
    // (eased along: the run-off bank's edge comes and goes beside the outer ramp, and the walls' tops had stood in
    // jags; each the highest within 1.5 m along, then averaged over 2 m each way)
    L.forEach((q, i) => { q.i = i; });
    const sideE = {};
    for (const e of [-1, 1]) {
      const a = L.map((q) => sideAt(q, e)), m = a.map((_, i) => { let v = -Infinity; for (let j = Math.max(0, i - 3); j <= Math.min(a.length - 1, i + 3); j++) v = Math.max(v, a[j]); return v; });
      sideE[e] = m.map((_, i) => {
        if (L[i].s < S.out - 0.01) return a[i];
        let sum = 0, n = 0; for (let j = Math.max(0, i - 4); j <= Math.min(m.length - 1, i + 4); j++) if (L[j].s > S.out - 0.01) { sum += m[j]; n++; }
        return sum / n;
      });
    }
    const side = (q, e) => (q.i !== undefined ? sideE[e][q.i] : sideAt(q, e));
    yield;

    // ---- what is where: a 0.25 m grid over it, of the way along (s) and the distance from the middle line
    const pad = HW + 5;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const q of L) { x0 = Math.min(x0, q.x - pad); x1 = Math.max(x1, q.x + pad); z0 = Math.min(z0, q.z - pad); z1 = Math.max(z1, q.z + pad); }
    const R = 0.25, nx = Math.ceil((x1 - x0) / R) + 1, nz = Math.ceil((z1 - z0) / R) + 1;
    const gs = new Float32Array(nx * nz).fill(NaN), gd = new Float32Array(nx * nz).fill(1e9);
    for (let r = 0; r < nz; r++) {
      const z = z0 + r * R;
      for (let c = 0; c < nx; c++) {
        const x = x0 + c * R;
        let best = 1e9, bi = -1;
        for (let i = 0; i < L.length; i += 2) { const dd = (x - L[i].x) ** 2 + (z - L[i].z) ** 2; if (dd < best) { best = dd; bi = i; } }
        if (best > (pad + 1) ** 2) continue;
        for (let i = Math.max(0, bi - 2); i <= Math.min(L.length - 1, bi + 2); i++) { const dd = (x - L[i].x) ** 2 + (z - L[i].z) ** 2; if (dd < best) { best = dd; bi = i; } }
        const q = L[bi], al = (x - q.x) * q.tx + (z - q.z) * q.tz, ac = (x - q.x) * q.nx + (z - q.z) * q.nz;
        const sv = q.s + al;
        if (sv < 0 || sv > S.end) continue;              // (past either end: not in it)
        gs[r * nx + c] = sv; gd[r * nx + c] = ac;
      }
      if (jobs.late()) yield;
    }
    const cell = (x, z) => { const c = Math.round((x - x0) / R), r = Math.round((z - z0) / R); return c < 0 || r < 0 || c >= nx || r >= nz ? -1 : r * nx + c; };

    // ---- the drawing: floor, walls, ceiling (one mesh in the track's own concrete), mouths and rails (boxes)
    const pos = [], uv = [], col = [], idx = [];
    // (wound to face the way w: [x, y, z])
    const facing = (a, b, c, w) => {
      const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
      return (uy * vz - uz * vy) * w[0] + (uz * vx - ux * vz) * w[1] + (ux * vy - uy * vx) * w[2] >= 0;
    };
    const quad = (a, b, c, d, k, ua, ub, w) => {           // corners [x, y, z]: a, b along the near edge, d, c the far one
      const o = pos.length / 3;
      for (const [q, t] of [[a, [ua, 0]], [b, [ub, 0]], [c, [ub, 1]], [d, [ua, 1]]]) { pos.push(...q); uv.push(t[0], t[1]); col.push(k, k * 0.99, k * 0.97); }
      if (facing(a, b, c, w)) idx.push(o, o + 1, o + 2, o, o + 2, o + 3); else idx.push(o, o + 2, o + 1, o, o + 3, o + 2);
    };
    const UP = [0, 1, 0], DOWN = [0, -1, 0];
    const P3 = (q, e, y) => [q.x + q.nx * e, y, q.z + q.nz * e];
    for (let i = 0; i < L.length - 1; i++) {
      const a = L[i], b = L[i + 1], ms = (a.s + b.s) / 2, inside = covered(ms), dark = inside ? 0.62 : 0.92;
      const fa = floorAt(a.s), fb = floorAt(b.s), ua = a.s / 5.2, ub = b.s / 5.2;
      quad(P3(a, -hwq(a, -1), fa + 0.02), P3(a, hwq(a, 1), fa + 0.02), P3(b, hwq(b, 1), fb + 0.02), P3(b, -hwq(b, -1), fb + 0.02), dark * 0.92, ua, ub, UP);
      for (const e of [-1, 1]) {
        if (stone && !inside) continue;
        const ha = hwq(a, e), hb = hwq(b, e), oa = ha + a.wl, ob = hb + b.wl;
        const IN2 = [-e * a.nx, 0, -e * a.nz], OUT2 = [e * a.nx, 0, e * a.nz];
        const ta = covered(a.s) && inside ? fa + CLEAR : side(a, e) + 0.15, tb = covered(b.s) && inside ? fb + CLEAR : side(b, e) + 0.15;
        quad(P3(a, e * ha, fa - 0.1), P3(b, e * hb, fb - 0.1), P3(b, e * hb, tb), P3(a, e * ha, ta), dark, ua, ub, IN2);
        if (!inside) {
          quad(P3(a, e * ha, ta), P3(b, e * hb, tb), P3(b, e * ob, tb), P3(a, e * oa, ta), 1.0, ua, ub, UP);
          quad(P3(a, e * oa, ta), P3(b, e * ob, tb), P3(b, e * ob, tb - 0.45), P3(a, e * oa, ta - 0.45), 0.95, ua, ub, OUT2);
        }
      }
      if (inside) quad(P3(a, -hwq(a, -1), fa + CLEAR), P3(a, hwq(a, 1), fa + CLEAR), P3(b, hwq(b, 1), fb + CLEAR), P3(b, -hwq(b, -1), fb + CLEAR), 0.7, ua, ub, DOWN);
    }
    {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, trackMat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'velodrome tunnel';
      group.add(m); owned.push(g);
    }
    yield;
    // the mouths: the wall over each opening, up to the track's inside edge and to the path with a low parapet
    const mouth = {}, tops = [];
    for (const [k, up] of [[at.in, 0.05], [at.out, 0.45]]) {
      const q = L[k], f = floorAt(q.s), yaw = Math.atan2(-q.nz, q.nx);
      const wP = hwq(q, 1) + q.wl, wM = hwq(q, -1) + q.wl, mid = (wP - wM) / 2;     // (a side widened: off the middle)
      let top = Math.max(world.heightAt(q.x, q.z), side(q, -1), side(q, 1));
      // (the outer one up to the bank that lies over the passage behind it, all across: the bank stood metres over a
      // headwall only as high as the map's ground, the sky and the track's edge seen over it from the ramp, Martin 1 Dec)
      if (k === at.out) for (let w = -wM; w <= wP + 0.01; w += 0.5) for (const b of [0.2, 0.8, 1.5]) top = Math.max(top, bankY(q.x + q.nx * w - q.tx * b, q.z + q.nz * w - q.tz * b));
      top += up; tops.push(+top.toFixed(3));
      // (the outer one 0.8 m thick to the front and a hand wider: the bank's last rows and the grass behind met its
      // face a few centimetres in front of it)
      const fw = k === at.out ? 0.4 : 0, dep = 0.35 + 2 * fw;
      if (!stone) p.box(wP + wM + 4 * fw, top - (f + CLEAR), dep, 0xb3afa8, q.x + q.nx * mid + q.tx * fw, (top + f + CLEAR) / 2, q.z + q.nz * mid + q.tz * fw, yaw);
      if (k === at.out) Object.assign(mouth, { q, y0: f + CLEAR, y1: top, w: 2 * (q.hw + q.wl) });
    }
    // rails along the open ramps where they are deep, lamps along the ceiling inside. The rail's top one smooth tube
    // through its posts, its height eased along (Martin 1 Dec: "make the railings ... smoothly moving and flowing"; a
    // 1.5 m bar at each post along the middle line's way had zigzagged where the ramp flares)
    const railed = (q, e) => {
      if (covered(q.s) || side(q, e) + 0.15 - floorAt(q.s) < 0.7) return false;
      // (none on the track or its inside metre: Martin 1 Dec 2026)
      const [ru, rv] = toUV(q.x + q.nx * e * (hwq(q, e) + 0.15), q.z + q.nz * e * (hwq(q, e) + 0.15)), rd = Math.hypot(ru, rv), rt = Math.atan2(rv, ru);
      return !(rd > se(rt, IN) - 1.2 && rd < se(rt, OUT) + 0.6);
    };
    const runs = { '-1': [[]], '1': [[]] };
    for (let i = 0; i < L.length; i += 3) {
      const q = L[i], f = floorAt(q.s);
      if (covered(q.s)) {
        if (i % 12 === 0) glow.box(0.25, 0.06, 1.0, 0xfff2d8, q.x, f + CLEAR - 0.04, q.z, Math.atan2(-q.nz, q.nx));
        for (const e of [-1, 1]) if (runs[e].at(-1).length) runs[e].push([]);
        continue;
      }
      for (const e of [-1, 1]) {
        const g = side(q, e), hq = hwq(q, e), x = q.x + q.nx * e * (hq + 0.15), z = q.z + q.nz * e * (hq + 0.15), ok = railed(q, e);
        if (!ok) { if (runs[e].at(-1).length) runs[e].push([]); continue; }
        runs[e].at(-1).push({ x, z, g });
        if (i % 6 === 0) solids.push({ x: q.x + q.nx * e * (hq + q.wl / 2), z: q.z + q.nz * e * (hq + q.wl / 2), yaw: Math.atan2(-q.tz, q.tx), hx: 0.9, hz: q.wl / 2, tall: 1.1 });
      }
    }
    if (!stone) {
      const rp = [], ri = [], R = 0.03;
      for (const e of [-1, 1]) for (const run of runs[e]) {
        if (run.length < 2) continue;
        // the top eased: each post's ground averaged with its neighbours' (two each way)
        const Y = run.map((_, k) => { let sum = 0, n = 0; for (let j = Math.max(0, k - 2); j <= Math.min(run.length - 1, k + 2); j++) { sum += run[j].g; n++; } return sum / n + 1.15; });
        run.forEach((q, k) => { const h = Math.max(0.3, Y[k] - (q.g + 0.15)); p.box(0.05, h, 0.05, 0x8a8e94, q.x, q.g + 0.15 + h / 2, q.z, 0); });
        // a square tube: four corners round each point, across the way and up
        const o = rp.length / 3;
        run.forEach((q, k) => {
          const a = run[Math.max(0, k - 1)], b = run[Math.min(run.length - 1, k + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / l, nz = (b.x - a.x) / l;
          for (const [cx, cy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) rp.push(q.x + nx * cx * R, Y[k] + cy * R, q.z + nz * cx * R);
        });
        for (let k = 0; k + 1 < run.length; k++) for (let j = 0; j < 4; j++) {
          const A = o + k * 4 + j, B = o + k * 4 + ((j + 1) % 4);
          ri.push(A, B, B + 4, A, B + 4, A + 4);
        }
      }
      if (ri.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(rp, 3));
        g.setIndex(ri); g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0x8a8e94, side: THREE.DoubleSide }));
        m.matrixAutoUpdate = false; m.name = 'tunnel rails';
        group.add(m); owned.push(g, m.material);
      }
    }
    // grass beside the outer ramp, over the map's ground it opens (the same shared grass as the field), and a
    // patch of path past its top end
    {
      // (the wide tunnel's: paving or grass as the map's ground beyond it is (Martin 1 Dec: the pale paving beside the
      // grass's ragged edge read as a hole), and grass over the passage just behind the outer mouth's headwall, where
      // the map's ground is left out round the open ramp: the sky and the stands showed through over the headwall)
      const paved = TUN.verge === 'paving', VW = paved ? 4.5 : 3.2;
      // (the map's surface says paved all round here: by the air photo, grass all along its north side, the bank's,
      // and on its south side for its first 10 m out of the mouth, then the paving round the start)
      // (and the side on the left going in from the road, to its road end: a pale wedge there read as missing grass,
      // Martin 1 Dec)
      const leftIn = (q, e) => e < 0;
      const grassy = (q, e) => q.nz * e < 0 || q.s < S.out + 10 || leftIn(q, e);
      const sets = [{ grass: true, gp: [], guv: [], gc: [], gi: [] }, { grass: false, gp: [], guv: [], gc: [], gi: [] }];
      const put = (a, b, c, d, grass) => {
        const t = sets[grass ? 0 : 1], k = grass ? [1.04, 1.0, 0.9] : [0.82, 0.8, 0.83], o = t.gp.length / 3;
        for (const q of [a, b, c, d]) { t.gp.push(...q); t.guv.push(q[0] / 4, q[2] / 4); t.gc.push(k[0], k[1], k[2]); }
        if (facing(a, b, c, UP)) t.gi.push(o, o + 1, o + 2, o, o + 2, o + 3); else t.gi.push(o, o + 2, o + 1, o, o + 3, o + 2);
      };
      // (from just past the top edge on, at the bank's own height where it is drawn: the bank's
      // columns stop raggedly by the open cutting, and the map's ground under them is left out, Martin 1 Dec "some parts
      // of the grass are missing ... paint them full so they go to the edge of the underpass entrance concrete borders")
      const lipAt = (q, w) => {
      const x = q.x + q.nx * w, z = q.z + q.nz * w, [u, v] = toUV(x, z), t = Math.atan2(v, u), ri = se(t, IN), ro = se(t, OUT);
      const e = Math.hypot(u, v) - ro, g0 = topSlope(t, ro - ri), r0 = raw(x, z);
      return { e, cr: crestE(g0), y: Math.max(r0, bankY(x, z)) + 0.04 };
      };
      for (let i = at.out; i < L.length - 1; i++) {
        const a = L[i], b = L[i + 1];
        for (const e of [-1, 1]) {
          const w0a = hwq(a, e) + a.wl, w0b = hwq(b, e) + b.wl, h = (q, w) => { const x = q.x + q.nx * e * w, z = q.z + q.nz * e * w; return Math.max(paved ? Math.max(raw(x, z), world.heightAt(x, z) - world.kerbAt(x, z)) : raw(x, z), bankY(x, z)) + 0.04; };
          put(P3(a, e * w0a, side(a, e) - 0.02), P3(b, e * w0b, side(b, e) - 0.02), P3(b, e * (w0b + VW), h(b, w0b + VW)), P3(a, e * (w0a + VW), h(a, w0a + VW)), !paved || grassy(a, e));
        }
      }
      // the verge's end at the road: it stands as high as the wall's end there, over the ground past it, and under its
      // end edge the sky showed (Martin 1 Dec: "add the grass to cover the seethrough part"): a bank down to the ground
      for (const e of [-1, 1]) {
        const a = L[L.length - 1], w0 = hwq(a, e) + a.wl, D = 1.6;
        const at2 = (w, l) => { const x = a.x + a.nx * e * w + a.tx * l, z = a.z + a.nz * e * w + a.tz * l; return [x, z]; };
        const top = (w) => { const [x, z] = at2(w, 0); return Math.max(paved ? Math.max(raw(x, z), world.heightAt(x, z) - world.kerbAt(x, z)) : raw(x, z), bankY(x, z)) + 0.04; };
        const low = (w) => { const [x, z] = at2(w, D); return [x, raw(x, z) + 0.07, z]; };
        // (the wall's own end face: it had none, and the sky showed in a square at its end, Martin 1 Dec "this square
        // still shows through")
        { const hw = hwq(a, e), yt = side(a, e) - 0.005, y0 = Math.min(floorAt(a.s), raw(...at2(w0, 0))) - 0.2; put(P3(a, e * (hw - 0.02), yt), P3(a, e * (w0 + 0.02), yt), P3(a, e * (w0 + 0.02), y0), P3(a, e * (hw - 0.02), y0), false); }
        const g = !paved || grassy(a, e), in0 = P3(a, e * w0, side(a, e) - 0.02), out0 = P3(a, e * (w0 + VW), top(w0 + VW));
        put(in0, out0, low(w0 + VW), low(w0), g);
        // (and its two sides closed down to the ground: under its inner edge, past the wall's end, a dark square showed)
        for (const [p, w] of [[in0, w0], [out0, w0 + VW]]) { const [x, z] = at2(w, 0), f = [x, raw(x, z) - 0.1, z], l = low(w); put(p, l, [l[0], l[1] - 0.17, l[2]], f, g && w > w0); }     // (the inner one a concrete cheek, as the wall's end)
      }
      if (paved) {
        // (at the map's own ground, which the holes are in: where the velodrome's bank is drawn over it, the bank shows;
        // never on the track or its lip, where grass had shown on the top: Martin 1 Dec)
        // a corner: where it falls short of the lip's crest (on the concrete, or the track) it is moved out along the
        // oval's radius on to the crest, so the grass ends in the crest's own smooth line (whole squares left out had
        // ended it in steps, and it lay on the concrete: Martin 1 Dec)
        const corner = (q, w) => {
          let x = q.x + q.nx * w, z = q.z + q.nz * w;
          const [u, v] = toUV(x, z), t = Math.atan2(v, u), ri = se(t, IN), ro = se(t, OUT), d = Math.hypot(u, v);
          const lim = ro + crestE(topSlope(t, ro - ri)) + 0.03, short = d < lim;
          if (short) [x, z] = toXZ(lim * Math.cos(t), lim * Math.sin(t));
          return { p: [x, Math.max(raw(x, z), bankY(x, z)) + 0.04, z], short };
        };
        for (let i = at.out; i > 0 && L[i].s > S.in; i--) {
          const a = L[i - 1], b = L[i];
          for (const e of [-1, 1]) {
            const wa = hwq(a, e) + a.wl + VW + 1.5, wb = hwq(b, e) + b.wl + VW + 1.5, n = Math.ceil(Math.max(wa, wb) / 1.5);
            for (let j = 0; j < n; j++) {
              const cs = [corner(a, e * wa * j / n), corner(b, e * wb * j / n), corner(b, e * wb * (j + 1) / n), corner(a, e * wa * (j + 1) / n)];
              if (cs.every((c) => c.short)) continue;
              put(cs[0].p, cs[1].p, cs[2].p, cs[3].p, true);
            }
          }
        }
      }
      for (const t of sets) {
        if (!t.gi.length) continue;
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(t.gp, 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(t.guv, 2));
        g.setAttribute('color', new THREE.Float32BufferAttribute(t.gc, 3));
        g.setIndex(t.gi); g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: t.grass ? lawnTex() : null, vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
        if (t.grass) laidLawn(m.material);
        m.receiveShadow = true; m.matrixAutoUpdate = false;
        group.add(m); owned.push(g, m.material);
      }
    }
    {                                                     // (a patch past the top end, over the map's ground left out there)
      const pv = TUN.verge === 'paving', q = last, e2 = (w, l) => [q.x + q.nx * w + q.tx * l, 0, q.z + q.nz * w + q.tz * l];
      const w = pv ? hwS(q.s) + wlS(q.s) + 4.5 : HW + WALL + 3.2, l0 = pv ? -0.3 : 0, l1 = pv ? 4 : 2.5;
      // (on the paved tunnel the part on the left going in, past its wall, is grass like the verge beside it)
      const wg = pv ? hwS(q.s) + wlS(q.s) : w;
      // (and on its other side too: the verge there is grass to the road end, and the pale paving beside the wall's end
      // read as a hole, Martin 1 Dec "this square still shows through")
      const cs = [e2(-wg, l0), e2(wg, l0), e2(wg, l1), e2(-wg, l1)].map((c) => [c[0], raw(c[0], c[2]) + 0.04, c[2]]);
      const path = flatPaint((x, z) => raw(x, z), 0.04);
      path.quad([cs[0][0], cs[0][2]], [cs[1][0], cs[1][2]], [cs[2][0], cs[2][2]], [cs[3][0], cs[3][2]], pv ? 0xd1ccd4 : 0xbab5b0, 3);
      const pm = path.mesh(); group.add(pm); owned.push(pm.geometry, pm.material);
      if (wg < w) for (const sd of [-1, 1]) {
        const gq = [e2(sd * wg, l0), e2(sd * w, l0), e2(sd * w, l1), e2(sd * wg, l1)].map((c) => [c[0], raw(c[0], c[2]) + 0.05, c[2]]);
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(gq.flat(), 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(gq.flatMap((c) => [c[0] / 4, c[2] / 4]), 2));
        g.setAttribute('color', new THREE.Float32BufferAttribute(gq.flatMap(() => [1.04, 1.0, 0.9]), 3));
        g.setIndex(facing(gq[0], gq[1], gq[2], UP) ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]);
        g.computeVertexNormals(); g.computeBoundingSphere();
        const m = new THREE.Mesh(g, laidLawn(new THREE.MeshLambertMaterial({ map: lawnTex(), vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
        m.receiveShadow = true; m.matrixAutoUpdate = false;
        group.add(m); owned.push(g, m.material);
      }
    }

    // the map's ground left out over the open ramps: a triangle with a corner on the ramp or its walls
    // (and the map's ground under the track: a triangle with its corners on it, none past the wall)
    const hb = holes.box || [C[0] - BOX[2] / 2, C[1] - BOX[2] / 2, C[0] + BOX[2] / 2, C[1] + BOX[2] / 2];
    holes.box = [Math.min(hb[0], x0), Math.min(hb[1], z0), Math.max(hb[2], x1), Math.max(hb[3], z1)];
    const test = (x, z) => {
      const k = cell(x, z);
      if (k < 0 || Number.isNaN(gs[k])) return false;
      return inW(k, wlS(gs[k]) + 0.05) && !(gs[k] > S.in + 0.3 && gs[k] < S.out - 0.3);
    };
    holes.tests.push(test);
    // (since 1 Dec 2026 any triangle with a corner on the track or on the bank behind its top: the field's grass and the
    // bank's mesh run on over the holes; those that stood over the track's edges were the lumps Martin saw. DROP)
    holes.tri = (ax, az, bx, bz, cx, cz) => {
      if (dropAt(ax, az) || dropAt(bx, bz) || dropAt(cx, cz)) return true;
      const mx = (ax + bx + cx) / 3, mz = (az + bz + cz) / 3;
      for (const t of holes.tests) if (t(ax, az) || t(bx, bz) || t(cx, cz) || t(mx, mz)) return true;
      return false;
    };

    return {
      mouth,
      // the middle line on the floor, outside end last: [x, z, y]
      line: L.map((q) => [q.x, q.z, floorAt(q.s)]),
      near: (x, z, m) => { const k = cell(x, z); return k >= 0 && !Number.isNaN(gs[k]) && inW(k, m); },
      // its shape for the Blender recipe (tools/tln/velo-profile.mjs asks): along it [u, v, across u, across v, the clear
      // half width and the ground's height on each side, the wall's thickness, the floor, open, a rail on each side], the mouths' tops
      profile: () => ({
        rows: L.filter((q, i) => i % 2 === 0 || i === L.length - 1 || i === at.in || i === at.out).map((q) => [q.u, q.v, q.nx * CS + q.nz * SN, -q.nx * SN + q.nz * CS, hwq(q, -1), hwq(q, 1), side(q, -1), side(q, 1), q.wl, floorAt(q.s), covered(q.s) ? 0 : 1, railed(q, -1) ? 1 : 0, railed(q, 1) ? 1 : 0].map((n) => +n.toFixed(3))),
        clear: CLEAR, tops, fieldY,
      }),
      // the ground for the cars, laid last: lowered to the floor along the ramps and the passage; the track and the
      // path over the passage a slab
      *dig() {
        const tg = new Float32Array(nx * nz);
        for (let k = 0; k < tg.length; k++) {
          if (Number.isNaN(gs[k]) || !inW(k, 0)) continue;
          const x = x0 + (k % nx) * R, z = z0 + Math.floor(k / nx) * R;
          tg[k] = Math.min(0, floorAt(gs[k]) - world.heightAt(x, z));
          if ((k & 1023) === 0 && jobs.late()) yield;
        }
        const bil = (x, z) => {
          let fx = (x - x0) / R, fz = (z - z0) / R, c = Math.floor(fx), r = Math.floor(fz);
          if (c < 0 || r < 0 || c >= nx - 1 || r >= nz - 1) return 0;
          fx -= c; fz -= r;
          const i = r * nx + c;
          return (tg[i] * (1 - fx) + tg[i + 1] * fx) * (1 - fz) + (tg[i + nx] * (1 - fx) + tg[i + nx + 1] * fx) * fz;
        };
        world.addBump({ x0, z0, x1, z1, noKerb: true, at: bil });
        yield 'frame';
        // the map's wall line across the outer mouth (its walls round the ramp stay: they are this ramp's walls)
        const free = [];
        for (let i = at.in; i < L.length && L[i].s < S.out + 1.2; i += 4) free.push({ x: L[i].x, z: L[i].z, yaw: Math.atan2(-L[i].tz, L[i].tx), hx: 1.1, hz: L[i].hw - 0.05 });
        world.addFree(free);
        yield;
        // the sides, for a car down in it: walls that stop only what is below their top (a car on the track over the
        // passage, or on the ground beside an open ramp, passes over them; one in it that drifts wide no longer
        // climbs its side up on to the banking)
        const ledges = [];
        for (let i = 0; i + 4 < L.length; i += 4) {
          const a = L[i], b = L[i + 4], m = L[i + 2], len = Math.hypot(b.x - a.x, b.z - a.z);
          for (const e of [-1, 1]) {
            const top = covered(m.s) ? floorAt(m.s) + CLEAR - 0.1 : Math.min(side(a, e), side(b, e)) - 0.3;
            if (top - floorAt(m.s) < 0.4) continue;
            const nx = -e * m.nx, nz = -e * m.nz;                // (the face looks in, to the middle line)
            ledges.push({ x: m.x + m.nx * e * (hwq(m, e) + 0.3), z: m.z + m.nz * e * (hwq(m, e) + 0.3), yaw: Math.atan2(-nx, -nz), hx: len / 2 + 0.1, hz: 0.3, top });
          }
        }
        world.addLedges(ledges);
        yield;
        tunAts.push((x, z) => (x < x0 || x > x1 || z < z0 || z > z1 ? 0 : bil(x, z)));
        // the ceiling over the passage, and over the open ramps as far as the camera needs one (a metre past each mouth)
        world.addCeiling({
          x0, z0, x1, z1,
          at(x, z, y) {
            const k = cell(x, z);
            if (k < 0 || Number.isNaN(gs[k]) || !inW(k, 0.4) || !(gs[k] > S.in - 1 && gs[k] < S.out + 1)) return Infinity;
            const c = floorAt(Math.min(S.out, Math.max(S.in, gs[k]))) + CLEAR;
            return y < c ? c : Infinity;
          },
        });
        world.addSlab({
          x0, z0, x1, z1,
          at(x, z) {
            const k = cell(x, z);
            if (k < 0 || Number.isNaN(gs[k]) || !inW(k, 0.6) || !(gs[k] > S.in - 0.2 && gs[k] < S.out + 0.2)) return -Infinity;
            return world.heightAt(x, z) - bil(x, z);
          },
        });
      },
    };
  }

  // the hedges: shared bushes (src/world/streetkit.js)
  function plantHedges(kit) {
    if (!kit || !kit.ok) return;
    const gy = (x, z) => world.heightAt(x, z);
    for (const [a, b, h, kind] of HEDGES) {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / (kind === 'hedge' ? 1.1 : 2.4)), yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
      for (let k = 0; k <= n; k++) {
        const t = k / n, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t;
        if (roadNear(x, z, 4.3 + 1.5) || tunNear(x, z, 1.0)) continue;
        if (kind === 'patchy' && k % 5 === 3) continue;
        const w = kind === 'hedge' ? 1.6 : 1.5 + ((k * 7) % 3) * 0.3, tint = kind === 'hedge' ? [0.62, 0.78, 0.55] : [0.5, 0.66, 0.5];
        kit.bush(x, gy(x, z) - 0.05, z, w, h + ((k * 5) % 3) * 0.1, yaw + k, tint, kind === 'hedge' ? 1.3 : w);
      }
    }
    // the row of small conifers outside the top at the south end (the 2024 oblique photos), set back past the run-off
    // so a car going over the top lands clear of them
    for (let k = 0; k < 11; k++) {
      const t = 2.8 + (k / 10) * 0.48, r = se(t, OUT) + 9 + (k % 2) * 0.5, [x, z] = toXZ(r * Math.cos(t), r * Math.sin(t));
      if (!tunNear(x, z, 1.5)) kit.thuja(x, gy(x, z), z, 4.2 + (k % 3) * 0.6, 0.75, k);
    }
  }

  // leave the map's ground out over the tunnel's open ramps, in each drawing of it that comes (a square drawn again
  // after it was let go, or at another level, comes without its holes)
  function patchHoles() {
    const [hx0, hz0, hx1, hz1] = holes.box;
    for (const sct of world.sectors.values()) {
      if (!sct.chunks) continue;
      for (const ch of sct.chunks) {
        const g = ch.mesh && ch.mesh.geometry;
        // (the ground puts another list of its triangles on as it changes detail with the distance: each is done anew)
        if (!g || !g.index || g.userData.veloHoles === g.index || !g.boundingSphere) continue;
        g.userData.veloHoles = g.index;
        const { center: o, radius: r } = g.boundingSphere;
        if (o.x + r < hx0 || o.x - r > hx1 || o.z + r < hz0 || o.z - r > hz1) continue;
        world.plainTile?.(ch);                         // (drawn whole here, its list changed by nothing but this: groundlod.js)
        const P = g.attributes.position.array, I = g.index.array, keep = new I.constructor(I.length);
        let n = 0;
        for (let t = 0; t < I.length; t += 3) {
          const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3;
          if (holes.tri(P[a], P[a + 2], P[b], P[b + 2], P[c], P[c + 2])) continue;
          keep[n++] = I[t]; keep[n++] = I[t + 1]; keep[n++] = I[t + 2];
        }
        if (n < I.length) { g.setIndex(new THREE.BufferAttribute(keep.slice(0, n), 1)); g.userData.veloHoles = g.index; g.userData.ownIndex = true; return; }   // (one a call)
      }
    }
  }

  let built = false, buildStarted = false, lastT = 0;
  // the floating pills: over everything only near them (from further off a hill or a house hides them as usual)
  const pills = { mat: null, x: 0, z: 0 };
  const MID = C, SPOTS = [[-945, 40], [-850, -10], [-905, -10], [-795, -10], [-850, 45], [-850, -65], [-880, 70]];
  return {
    info: () => ({ built, children: group.children.length, neon: archNeon?.lights ? archNeon.lights.tex.offset.x : null, sign: lapSign?.row ?? -1, line: veloLine?.info() ?? null }),
    line: () => veloLine,
    tunnels: () => tunShapes.map((t) => t.profile()),
    // the laps to go on the line's arch (signFor: SIGN_ROWS' row, -1 none)
    lapSign(row) { lapSign?.show(row); },
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - MID[0], car.z - MID[1]);
      if (built) {
        near.visible = d < 420; group.visible = d < 1200;
        if (pills.mat) signOver(pills.mat, Math.hypot(car.x - pills.x, car.z - pills.z) <= 260);
        veloLine?.update(car);
        if (archNeon && near.visible) { const t = performance.now(), dt = lastT ? Math.min(0.1, (t - lastT) / 1000) : 0; lastT = t; archNeon.update(dt); }
        if (holes.tri && d < 1500 && ++holes.every >= 6) { holes.every = 0; patchHoles(); }
        return;
      }
      if (buildStarted || d > 480) return;
      const there = () => SPOTS.every((q) => world.ready(q[0], q[1]));
      if (!there()) return;
      buildStarted = true;
      jobs.add(function* velodroom() { yield* build(); built = true; }, 'velodroom', there);
    },
  };
}
