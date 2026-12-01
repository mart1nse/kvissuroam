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
// runs the way the lap does, the penalty to its right: from the tyre wall's start (below), then along the median's
// middle (halfway between the inner carriageway's edge and the outer's on the map, traced every 6 lap points, lap points
// 2212 to 2558) over the Pirita bridge to the Rummu corner.
// The tyre wall on the median at the way in: src/world/tln/merivaljatyres.js.
// Martin 30 Nov 2026, the evening: "make sure that left from the tire wall is legal area in case someone overshoots
// it. but going around it is the perimeter penalty". The line now begins at the tyre wall's far end on the outer
// carriageway's far kerb and follows the wall's first row back across to the median's middle (MERI_WALL, the wall's
// YELLOW line in merivaljatyres.js in the map's metres): a car that overshoots the turn onto the outer carriageway or the
// median short of the wall is free, one past the wall's end or behind it has the seconds.
// Since 1 Dec 2026 the wall is four rows deep for its first 50 m and three to 100 m, and its stacks give when a car goes in
// (Martin: "Add 4 deep in first 50 m, then 3 deep upto first 100m which allows also for more deforming play"): along that
// part MERI_WALL is the wall's hard back behind its last row (merivaljatyres.js, the wall's `depth` behind each front
// stack, every fourth), which no car's middle reaches, so a car in the tyres is free; then the median's middle again.
export const MERI_WALL = [
  [-730.09, -547.55], [-727.98, -546.02], [-726.23, -544.43], [-724.85, -542.71], [-723.69, -540.72], [-722.91, -538.7], [-722.51, -536.42], [-722.47, -534.12],
  [-722.74, -531.68], [-723.17, -529.16], [-723.69, -526.65], [-724.27, -524.08], [-724.86, -521.5], [-725.43, -518.92], [-726.01, -516.35], [-726.6, -513.78],
  [-727.18, -511.2], [-727.76, -508.63], [-728.35, -506.05], [-728.34, -503.34], [-728.92, -500.77], [-729.51, -498.19], [-730.09, -495.62], [-730.67, -493.04],
  [-731.25, -490.47], [-731.83, -487.89], [-732.41, -485.31], [-733, -482.75], [-733.58, -480.16], [-734.16, -477.59], [-734.74, -475.02], [-735.32, -472.44],
  [-735.9, -469.86], [-736.48, -467.29], [-737.07, -464.71], [-737.65, -462.14], [-738.23, -459.57], [-738.82, -456.99], [-738.81, -454.28],
];
export const MERI_OUT_LINE = [
  ...MERI_WALL,
  [-739.8, -452.3], [-742.4, -441.1], [-745.2, -430.2], [-748.3, -419.4], [-751.8, -408.8],
  [-755.7, -398.7], [-760.3, -388.7], [-765.4, -378.5], [-770.8, -369.0], [-777.1, -360.5], [-784.5, -352.2],
  [-792.4, -344.0], [-800.3, -335.7], [-808.2, -327.5], [-816.2, -319.3], [-824.3, -311.2], [-832.4, -303.0],
  [-840.5, -294.8], [-848.6, -286.7], [-856.7, -278.5], [-864.8, -270.3], [-872.9, -262.0], [-880.9, -253.8],
  [-888.9, -245.6], [-897.0, -237.4], [-905.0, -229.2], [-913.1, -221.0], [-921.1, -212.8], [-929.2, -204.5],
  [-937.3, -196.2], [-945.4, -187.7], [-953.2, -179.4], [-961.1, -171.0], [-969.1, -162.6], [-977.1, -154.1],
  [-984.9, -145.7], [-992.7, -137.2], [-1000.5, -128.7], [-1008.3, -120.2], [-1016.0, -111.7], [-1023.7, -103.3],
  [-1031.2, -95.1], [-1039.0, -86.8], [-1047.0, -78.7], [-1055.0, -70.5], [-1062.8, -62.0], [-1070.5, -53.5],
  [-1078.4, -45.1], [-1086.6, -36.6], [-1094.6, -28.2]];
const MERI_DEEP = 26;          // (the median's far half, up to 7 m, and the outer carriageway, up to 13.6 m, and some)

// The north side of Kloostrimetsa tee from Pirita Keskus east past Metsniku tee (Martin, 30 Nov 2026, a pink loop on the
// air photo: "pirita track, make this area 5s penalty"): the mall's plaza and car park on the corner, the northbound
// half of Merivälja tee north of the crossing, and the footway, drives and gardens along the houses to past Metsniku
// tee. A car whose middle is inside it has the same CUT_PEN seconds, once a lap. Its north side and
// its two ends are Martin's line, traced on the game's air photo; along the road its south side is 2.5 m past the road's
// north edge (the map road's edge, 4.3 m right of the lap line, or past the front of the parking bays, E in
// src/world/tln/piritakeskus.js, where they are), as at Raiduri: wheels over the kerb or in the bays' mouths are free,
// a car up on the pavement or in the bays is not. Traced west along the north side, back east along the road.
export const PIRITA_KESKUS = [
  [-380.8, -658.5], [-388.0, -656.7], [-394.4, -652.7], [-402.7, -649.3], [-435.1, -639.0], [-460.9, -634.9], [-479.6, -633.5], [-506.0, -629.1],
  [-540.2, -626.2], [-570.5, -618.7], [-599.5, -616.6], [-619.1, -612.7], [-695.6, -608.7], [-707.6, -606.4], [-709.3, -604.5], [-709.7, -602.1],
  [-705.9, -596.3], [-699.6, -590.6], [-695.3, -588.7], [-691.2, -584.0], [-683.4, -582.2], [-681.3, -580.7], [-673.1, -581.6], [-664.9, -582.6],
  [-656.7, -583.6], [-648.6, -584.5], [-640.4, -585.5], [-632.3, -586.4], [-624.3, -587.4], [-616.2, -588.3], [-608.2, -589.3], [-600.2, -590.3],
  [-592.1, -591.3], [-584.1, -592.3], [-576.1, -593.4], [-568.1, -594.4], [-560.0, -595.4], [-551.8, -596.5], [-543.4, -597.7], [-535.3, -598.7],
  [-527.2, -599.8], [-519.1, -600.9], [-511.1, -601.9], [-503.0, -603.0], [-494.9, -604.1], [-486.9, -605.1], [-478.8, -606.2], [-470.7, -607.3],
  [-462.7, -608.3], [-454.7, -609.4], [-446.7, -610.4], [-438.7, -611.5], [-430.7, -612.5], [-422.7, -613.6], [-414.7, -614.6], [-406.7, -615.7],
  [-402.2, -622.1], [-388.2, -639.6],
];

// Kose kurv, the left from Kose tee onto Lükati tee (Martin, 30 Nov 2026, on a picture of the corner from Kose tee: "make
// the left of this tree banned area, 5 sec penalty when goin through the bushes and 20 inside of the tree at 45 degrees
// (the line of the tape)"). The bushes on the inside (src/world/tln/kosekurv.js, which throw a car up): a car whose
// middle comes within KOSE_BUSH_R of one, its side well into the leaves, has CUT_PEN seconds. The tree nearest the apex
// and the spectators' tape from it into the woods, halfway between the two roads' ways: a car that crosses the line from
// the tree's middle along the tape, KOSE_TAPE (past the tape's last stake), has gone inside the tree and has KOSE_PEN.
// Each once a lap. (The same figures as kosekurv.js: the shrubs [x, z, width], the tree, the tape's way.)
export const KOSE_PEN = 20;
const KOSE_SHRUBS = [[300.0, 485.3, 3.2], [298.4, 484.4, 3.4], [302.0, 483.0, 3.2], [305.0, 478.0, 2.8], [293.6, 486.6, 2.8]];
export const KOSE_BUSHES = KOSE_SHRUBS.map(([x, z, w]) => [x, z, w * 0.42 + 0.5]);
export const KOSE_TREE = [296.5, 487.5];
// (the way halfway between Kose tee's way in, lap points 350 to 364, and Lükati tee's way out, 394 to 410, pirita.json)
export const KOSE_TAPE_DIR = [-0.5647554657121435, -0.8252583013507105];
export const KOSE_TAPE = [KOSE_TREE, [KOSE_TREE[0] + KOSE_TAPE_DIR[0] * 26, KOSE_TREE[1] + KOSE_TAPE_DIR[1] * 26]];
const JUMP = 12;               // m: a step longer than this (a car put somewhere else) crosses no line

// { pts, north } a line west to east with the penalty north of it (z at x); { pts, deep } a line with the penalty to its
// right, up to deep metres; { area } a closed outline with the penalty inside it
const LINES = [
  { pts: RAIDURI_LINE, north: true, name: 'CORNER CUT' }, { pts: MERI_OUT_LINE, deep: MERI_DEEP, name: 'OUTER CARRIAGEWAY' },
  { area: PIRITA_KESKUS, box: boxOf(PIRITA_KESKUS), name: 'OFF THE ROAD' },
  { circles: KOSE_BUSHES, box: [292, 307, 475, 489], name: 'THROUGH THE BUSHES' },
  { cross: KOSE_TAPE, pen: KOSE_PEN, name: 'INSIDE THE TREE' },
];
// what the page's notice calls each one, and its seconds
export const CUT_NAMES = LINES.map((l) => l.name);
export const CUT_PENS = LINES.map((l) => l.pen ?? CUT_PEN);

function boxOf(a) {
  const xs = a.map((p) => p[0]), zs = a.map((p) => p[1]);
  return [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
}
// metres the point (x, z) is inside the closed outline a (box: its bounds), or a negative number when outside it
function insideBy(a, box, x, z) {
  if (x < box[0] || x > box[1] || z < box[2] || z > box[3]) return -1;
  let inside = false, best = Infinity;
  for (let i = 0, j = a.length - 1; i < a.length; j = i++) {
    const p = a[i], q = a[j];
    if ((p[1] > z) !== (q[1] > z) && x < ((q[0] - p[0]) * (z - p[1])) / (q[1] - p[1]) + p[0]) inside = !inside;
    const dx = q[0] - p[0], dz = q[1] - p[1], t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (z - p[1]) * dz) / (dx * dx + dz * dz)));
    best = Math.min(best, Math.hypot(x - p[0] - dx * t, z - p[1] - dz * t));
  }
  return inside ? best : -best;
}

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

// whether the step from (px, pz) to (x, z) crosses the segment c (no margin: the server's samples are places the page's
// frames passed through, and the segment's ends are a tree's trunk and the woods)
function crosses(c, px, pz, x, z) {
  if (px === undefined || Math.hypot(x - px, z - pz) > JUMP) return false;
  const [a, b] = c, dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
  const s0 = ((px - a[0]) * dz - (pz - a[1]) * dx) / l, s1 = ((x - a[0]) * dz - (z - a[1]) * dx) / l;
  if (s0 === 0 || Math.sign(s0) === Math.sign(s1)) return false;
  const t = s0 / (s0 - s1), qx = px + (x - px) * t, qz = pz + (z - pz) * t;
  const u = ((qx - a[0]) * dx + (qz - a[1]) * dz) / (l * l);
  return u >= 0 && u <= 1;
}

// whether the car at (x, z) is in cut k; margin: metres past the line before it counts; (px, pz): where the car was a
// step before, for the lines that count when crossed
function hit(k, x, z, margin, px, pz) {
  const { pts: l, north, deep, area, box, circles, cross } = LINES[k];
  if (cross) return crosses(cross, px, pz, x, z);
  if (circles) {
    if (x < box[0] || x > box[1] || z < box[2] || z > box[3]) return false;
    return circles.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r - margin);
  }
  if (area) return insideBy(area, box, x, z) > margin;
  if (!north) {
    const d = rightOf(l, x, z);
    return d > margin && d < deep;
  }
  if (x < l[0][0] || x > l[l.length - 1][0]) return false;
  for (let j = 0; j + 1 < l.length; j++) {
    const a = l[j], b = l[j + 1];
    if (x < a[0] || x > b[0]) continue;
    const d = a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]) - z;
    if (d > margin && d < DEEP) return true;
  }
  return false;
}
// which cut the point (x, z) is in (0, 1, ...), or -1
export function cutAt(x, z, margin = 0, px, pz) {
  for (let k = 0; k < LINES.length; k++) if (hit(k, x, z, margin, px, pz)) return k;
  return -1;
}
// all the cuts it is in, a bit each
export function cutsAt(x, z, margin = 0, px, pz) {
  let m = 0;
  for (let k = 0; k < LINES.length; k++) if (hit(k, x, z, margin, px, pz)) m |= 1 << k;
  return m;
}

// the cuts a drive has (its places xs, zs), a bit each: each corner's once
function cutBits(xs, zs, margin) {
  let seen = 0;
  for (let i = 0; i < xs.length; i++) seen |= cutsAt(xs[i], zs[i], margin, i ? xs[i - 1] : undefined, i ? zs[i - 1] : undefined);
  return seen;
}
// how many cuts a drive has
export function cutsIn(xs, zs, margin = 0) {
  let n = 0;
  for (let b = cutBits(xs, zs, margin), k = 0; b; b >>= 1, k++) if (b & 1) n++;
  return n;
}
// the seconds its cuts cost
export function cutPenIn(xs, zs, margin = 0) {
  let s = 0;
  for (let b = cutBits(xs, zs, margin), k = 0; b; b >>= 1, k++) if (b & 1) s += CUT_PENS[k];
  return s;
}
