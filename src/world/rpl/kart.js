// The EST1 Karting kart track at Ridaküla, north-east of Rapla (Martin, 12 Dec 2026: "lets do it", with his drone
// shots, race frames and a video of the track). Rapla only (?rapla=1).
//
// Read from the Land Board's air photo (measured only, never pasted) and Martin's pictures:
//  - the kerbs: orange and white slabs outside the painted white line (their look and the inside ones' ramps: kerbs.js), each where the
//    photo has one and as wide as it is there (kerbs.json: measured beside the lap's edges, which lie on the white
//    lines since 13 Dec, Martin: "review all the edges ... make the halo edges follow the asphalt edges", "or white
//    lines"; tools/race/rapla-edges.py traces the lines and draws the kerbs on the photo to check).
//  - the tyres: the red and white wrapped bundles on the grass strip between the grid and the pit lane (his evening
//    shot of the grid), the marshals' posts where the photo and his drone shot have them, a pair behind the apex of
//    the other tight corners (his race frames), the black rows on the infield and along the paddock side of the pit
//    lane (the photo's dark lines; his "AVATUD" frame).
//  - the low board on the infield of the long right-hander, the advert board by the top hairpin.
//  - the paddock: the cabins and the white tent by the pit lane, the karts lined up there.
//  - outside the first bend's exit, from his drone shot laid on the map by thirteen marks the photo shows too (the
//    red and white kerb's ends, the pit lane's lines, the bundles on the infield; they agree within 0.3 m): the three
//    teardrop flags on the grass 8 to 9 m from the white line ("make sure that flasg are not on track": the first
//    five stood on the east straight's tarmac, whose edge had been traced along a tree's shadow), the brown wooden
//    hut by the trees with the white box beside it, the marshal's bundles.
// Built in small steps through the work queue when the car comes within 420 m; what stops a car is known at once.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still, haze } from '../../still.js';
import { RAPLA_LAP } from '../../race/circuit.js';
import { areaKit, frame } from '../handbuilt.js';
import { RPL_PREVIEW } from '../../city.js';
import { askTracks, setAir, setGantry, setPaddock, setPiles, setPit, trackSolids } from './trackblend.js';
import { tyrePile, instanced } from '../tln/culture.js';
import { kartShape } from '../tln/fkkart.js';
import { addRattle, RIB } from '../../race/rattle.js';
import { setHouseColours } from '../streetkit.js';
import { addTyreStacks } from '../../cars/tyrestacks.js';
import { wrapBundles, wrapBlocks, SHINE } from './wraps.js';
import { givingWall, looseTyres, tickWalls, mendWalls } from '../tln/tyredraw.js';
import { addTyreWall } from '../../cars/tyrewall.js';
import { smDeckLow, smUnder, SM_WRAPS } from './supermoto.js';
import { lorryStack, BLACK, LORRY_R, LORRY_T } from '../tln/tyrewear.js';
import KERB_RUNS from './kerbs.json';
import { kerbShapes, kerbBumps, kerbMesh } from './kerbs.js';
import { createKartLine } from './kartline.js';
import { tallGrass, GRIP as TALL_GRIP, DRAG as TALL_DRAG } from './tallgrass.js';
import LINES from './lines.json';
import { RAPLA } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { trackEdge } from '../../race/trackedge.js';
import { kartLamps, lampSolids } from './lamps.js';
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, gantryLift } from '../prn/audruads.js';
import SM from '../../race/raplasm.json';
import LINE from '../../race/raplaline.json';
import { lineGrip } from '../../race/linegrip.js';

const CENTRE = [60, -20];
const P = RAPLA_LAP.pts, N = P.length;
export const KART_ARCH_OUT = 1, KART_ARCH_CLEAR = 4.3;     // the start line's gantry (see the build)
const SM_GRASS = typeof location === 'undefined' || !/[?&](smgrass|rich)=0/.test(location.search);
const HW = Array.isArray(RAPLA_LAP.hw) ? RAPLA_LAP.hw : P.map(() => RAPLA_LAP.hw);
// the lap's right-hand normal at each point (x, z; z grows south): (-tz, tx) of the direction along it
const NORM = P.map((_, i) => {
  const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
  return [-dz / l, dx / l];
});
// the lap's edge (the painted white line) at lap position s, a point's number with a fraction, on its right (side 1)
// or left (-1): [x, z, the way out from the track there]
function edgeAt(s, side) {
  const i = Math.floor(s), f = s - i, a = ((i % N) + N) % N, b = (a + 1) % N;
  const ax = P[a][0] + NORM[a][0] * side * HW[a], az = P[a][1] + NORM[a][1] * side * HW[a];
  const bx = P[b][0] + NORM[b][0] * side * HW[b], bz = P[b][1] + NORM[b][1] * side * HW[b];
  const nx = (NORM[a][0] + (NORM[b][0] - NORM[a][0]) * f) * side, nz = (NORM[a][1] + (NORM[b][1] - NORM[a][1]) * f) * side, l = Math.hypot(nx, nz) || 1;
  return [ax + (bx - ax) * f, az + (bz - az) * f, nx / l, nz / l];
}

// the same edge as a smooth curve through the lap points' edge (Martin, 13 Dec 2026, on the hairpin's inside kerb: "make
// the corner nice and round"; from point to point a tight bend's kerb and line were 2 m straight pieces)
function roundAt(s, side) {
  const i = Math.floor(s), f = s - i, e = edgeAt(s, side);
  if (f < 1e-6) return e;
  const [p0, p1, p2, p3] = [i - 1, i, i + 1, i + 2].map((k) => edgeAt(k, side));
  const cr = (k) => 0.5 * (2 * p1[k] + (p2[k] - p0[k]) * f + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * f * f + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * f * f * f);
  return [cr(0), cr(1), e[2], e[3]];
}
// the places along the edge from one lap position to another to draw it through: every lap point, and two or four
// times as many where the lap turns
function stations(from, to) {
  const at = [from, to];
  for (let i = Math.floor(from); i < to; i++) {
    const a = NORM[((i % N) + N) % N], b = NORM[(((i + 1) % N) + N) % N], turn = Math.acos(Math.min(1, a[0] * b[0] + a[1] * b[1]));
    const n = turn > 0.2 ? 4 : turn > 0.07 ? 2 : 1;
    for (let k = 0; k < n; k++) if (i + k / n > from && i + k / n < to) at.push(i + k / n);
  }
  return at;
}

// the kerbs (kerbs.json): [side, [lap position, metres out from the white line where the kerb begins, where it ends], ...],
// each as a strip of stations along the edge: [x, z, nx, nz, begins, ends] at its ends, at every lap point between
// them (more in a bend) and wherever its distance from the line changes
const kerbRuns = KERB_RUNS.runs.map(([side, ...knots]) => {
  const from = knots[0][0], to = knots[knots.length - 1][0], at = [...knots.map((k) => k[0]), ...stations(from, to)];
  return [...new Set(at)].sort((p, q) => p - q).map((s) => {
    let k = 0;
    while (k + 2 < knots.length && s > knots[k + 1][0]) k++;
    const f = Math.min(1, Math.max(0, (s - knots[k][0]) / (knots[k + 1][0] - knots[k][0])));
    return [...roundAt(s, side), knots[k][1] + (knots[k + 1][1] - knots[k][1]) * f, knots[k][2] + (knots[k + 1][2] - knots[k][2]) * f];
  });
});

// metres out from the white line where the grass begins, each side, at every quarter of a lap point: past the tarmac's
// painted edge, past a kerb and the bank behind a ramp
const GRASS_FROM = { 1: new Float32Array(N * 4).fill(0.3), '-1': new Float32Array(N * 4).fill(0.3) };
for (const [side, ...knots] of KERB_RUNS.runs) {
  const from = knots[0][0], to = knots[knots.length - 1][0], wide = Math.max(...knots.map((k) => k[2] - k[1]));
  for (let q = Math.floor(from * 4); q <= Math.ceil(to * 4); q++) {
    const s = Math.min(to, Math.max(from, q / 4));
    let k = 0;
    while (k + 2 < knots.length && s > knots[k + 1][0]) k++;
    const f = (s - knots[k][0]) / (knots[k + 1][0] - knots[k][0]);
    GRASS_FROM[side][((q % (N * 4)) + N * 4) % (N * 4)] = knots[k][2] + (knots[k + 1][2] - knots[k][2]) * f + (wide <= 1 ? 0.04 : 0.08);
  }
}
const grassBegins = (side, s) => GRASS_FROM[side][Math.round(s * 4) % (N * 4)];

// a row of things from a to b, one every `step` metres
function row(a, b, step) {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / step)), out = [];
  for (let k = 0; k <= n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  return out;
}
// the wrapped bundles: [x, z, colour 1 red / 2 white]
const WRAP = [];
// (the grid's row along the line of the photo's own, 1.7 to 2 m off the grid's white line; touching, as in his shot)
row([-15.29, 47.46], [2.21, 78.07], 0.95).forEach(([x, z], k) => WRAP.push([x, z, k % 2 ? 2 : 1]));
// the marshals' posts, where the photo has them (his drone shot shows the first three): the four on the infield at the
// first bend's entry, the three outside its exit, by the east kink, the top bend's infield, the middle of the infield
const POSTS = [[25.5, 91.85], [26.55, 92.2], [25.1, 92.8], [26.0, 93.45], [64.8, 117.9], [65.3, 117.2], [66.35, 8.5], [64.7, 8.5],
  [105.6, -139.7], [105.4, -140.8], [51.1, -0.6], [51.75, -1.5]];
POSTS.forEach(([x, z], k) => WRAP.push([x, z, k % 2 ? 2 : 1]));
WRAP.push([65.5, 118.3, 2]);
// behind the other tight corners' apexes, a pair (red, white) each
const APEX = [[69.09, -26.74], [68.6, -29.76], [136.99, -115.01], [137.91, -117.87],
  [69.54, -141.74], [68.09, -139.83], [68.46, -95.91], [68.91, -92.81], [37.28, -79.29], [35.51, -80.94], [18.58, -136.42], [16.44, -137.11],
  [30.48, 44.46], [29.32, 45.23], [-1.71, -1.35], [-3.73, -2.45]];
APEX.forEach(([x, z], k) => WRAP.push([x, z, k % 2 ? 2 : 1]));
// and one at each apex of the supermoto loop's pyramid bends (src/world/rpl/supermoto.js)
WRAP.push(...SM_WRAPS);
// the black tyre rows, stacks of three: [x, z]
const TYRES = [
  ...row([-24.2, 40.5], [-13.3, 64.2], 0.62),            // the paddock side of the pit lane
  ...row([4.2, 53.3], [10.8, 65.0], 0.62),               // the infield by the grid
].filter(([x, z]) => !smDeckLow(x, z, 3.4));               // (none under the supermoto bridge's ramp)
const PILE_R = 0.31;
// the infield of the long right-hander, two deep: the barrier down the middle between two stretches of the track, which
// gives a little when it is hit (Martin, 19 Dec 2026: "make the tyre barrier also move, but just very slightly when hitting
// it"). A car bounces off it as off the fixed rows; only what a hit has over HOLD's `hold` shoves the stacks it met, a
// tenth of that, and they slide to a stop within a few centimetres (some 10 cm at 15 m/s into it, never past `most`),
// passing a little of it to their neighbours (src/cars/tyrewall.js, as the Audru rallycross's tractor tyres). The garage
// stands them where they were.
const MID = [...row([77.3, -76.1], [68.4, -66.8], 0.62), ...row([77.75, -75.65], [68.85, -66.35], 0.62)];
const MID_B = (() => { const l = Math.hypot(68.4 - 77.3, -66.8 + 76.1); return [(-66.8 + 76.1) / l, -(68.4 - 77.3) / l]; })();
const MID_H = 0.24;                                         // m: a tyre of a pile three high (tyrePile at about 1.7 high)
const HOLD = { r: PILE_R, h: MID_H, tyres: 3, mass: 300, bounce: 0.15, slide: 9, most: 0.25, hold: 3, give: 0.12, fly: Infinity, pop: Infinity, rock: 0.6 };
// Outside the first bend (Martin, 13 Dec 2026, on the air photo beside his own picture of the game: "there is grass from
// green line to teh wall. the wall is actually one row of one tire height lorry black tires, then a second row of black
// lorry tires (now doubel layerd) and then the wall, which the color is white-red"). The wall's line as the air photo
// has it (the map's own wall along it, a plain low wall, goes: raplaWorld), from the pit lane's end to the paddock's road.
const WALL1 = [[6.6, 97.0], [7.1, 97.6], [10.25, 99.25], [12.3, 101.3], [14.4, 103.8], [16.3, 107.0], [17.75, 109.5], [19.6, 112.2], [21.9, 114.9], [24.2, 117.5],
  [26.8, 119.7], [29.3, 121.3], [32.0, 122.8], [35.3, 124.0], [38.5, 124.7], [41.4, 125.4], [43.5, 126.0]];
// places along a line every `step` m from `from` m in: [x, z, tx, tz] (t: the line's way there)
function alongLine(line, step, from = 0) {
  const out = [];
  let need = from;
  for (let i = 0; i + 1 < line.length; i++) {
    const a = line[i], b = line[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    while (need <= l) { out.push([a[0] + (b[0] - a[0]) * need / l, a[1] + (b[1] - a[1]) * need / l, (b[0] - a[0]) / l, (b[1] - a[1]) / l]); need += step; }
    need -= l;
  }
  return out;
}
// the red and white blocks, 1.45 m each: [x, z, turn, colour]; the lorry tyres on the track's side of them (the track is
// to the left of the line's way: (tz, -tx)), a row of two high against the blocks and a row of one in front of it
const BLOCKS1 = alongLine(WALL1, 1.47, 0.75).map(([x, z, tx, tz], k) => [x, z, Math.atan2(tz, tx), k % 2 ? 1 : 2]);
// the long red and white wall outside the bend by the woods (Martin, 13 Dec 2026, a line drawn on his game shot beside an
// onboard photo: "a red/white barrier here"): its line read off the air photo, where it shows pale along the wood's
// edge from above the outer kerb to under the trees (the last 10 m, under the crowns, carried on round)
const WALL2 = [[124, -155], [131, -151.3], [138, -147.6], [143.6, -143.9], [149.1, -140.8], [154.1, -137.5], [157.4, -134.4], [159.7, -131.1], [160.6, -127.5], [160.9, -123], [160.4, -118.5]];
const BLOCKS2 = alongLine(WALL2, 1.47, 0.75).map(([x, z, tx, tz], k) => [x, z, Math.atan2(tz, tx), k % 2 ? 1 : 2]);
const LORRY2 = alongLine(WALL1, 1.02, 0.2).map(([x, z, tx, tz]) => [x + tz * 0.9, z - tx * 0.9, tz, -tx]);
const LORRY1 = alongLine(WALL1, 1.02, 0.71).map(([x, z, tx, tz]) => [x + tz * 1.88, z - tx * 1.88, tz, -tx]);
// (a tyre of some 60 kg, earth in it: a slow knock only rocks the car, a hard one shoves them back a little into the
// blocks, where they are a stiff spring, as the Audru rallycross's)
const LORRY = { r: LORRY_R, h: LORRY_T, tyres: 2, mass: 190, bounce: 0.1, slide: 9, most: 1, fly: 9, pop: 12, side: 0.3, rock: 0.5 };
// low boards on the infield: [a, b, height, colour of the face]
const BOARDS = [];       // (none left: both were plastic barriers in truth, BLOCKS3 and BLOCKS4)
// the long barrier's other half, on from the two-deep tyre row on the infield of the long right-hander: red and white
// moulded plastic barriers, a little higher than the tyres (Martin, 14 Dec 2026, with a race frame; a low dark board before)
const BLOCKS3 = alongLine([[68.2, -66.6], [56.5, -50.1]], 1.47, 0.73).map(([x, z, tx, tz], k) => [x, z, Math.atan2(tz, tx), k % 2 ? 2 : 1]);
// (the white board that stood by the infield: the same plastic blocks, Martin 14 Dec 2026 with a still of his video: "the
// other currently white barrier is also this pyramidal shape more, white than reds, but still a few reds too": from
// the end the karts come to first red, white, red, then white)
const BLOCKS4 = alongLine([[15.0, -89.3], [15.5, -78.75]], 1.47, 0.73).map(([x, z, tx, tz], k) => [x, z, Math.atan2(tz, tx), k === 0 || k === 2 ? 1 : 2]);
// (one white block more at the end of the red and white row by the grid, just past the line, and two cones on the grass
// beside the track after it: Martin 14 Dec 2026 on a still from the grid, "in the end of the redwhite row on the right
// side rght near the start/finish there is also one white pyramidal element. also there are two cones aside the line")
const BLOCK5 = [[2.21 + 0.496 * 1.3, 78.07 + 0.868 * 1.3, Math.atan2(0.868, 0.496), 2]];
const CONES = [[2, 1.4], [5.5, 0.8]].map(([s, out]) => { const i = Math.floor(s), f = s - i, d = HW[i] + (HW[i + 1] - HW[i]) * f + out; return [P[i][0] + (P[i + 1][0] - P[i][0]) * f + NORM[i][0] * d, P[i][1] + (P[i + 1][1] - P[i][1]) * f + NORM[i][1] * d, s * 2.1]; });
// the paddock's cabins: [x, z, yaw, length, depth, height, colour]
// (steel site cabins, Martin 14 Dec 2026 with a still of the two by the start straight: "mimic the two hhouses near the
// start triaght, to look more textured": ribbed blue-grey sheet, white-framed windows towards the track, a darker
// roof edge gone rusty in places)
// (the two grey ones stand end to end, their long sides to the track: the air photo's dark roofs are one strip 7.4 m long
// there; last: the side the row of windows is on, -1 or 1)
const CABINS = [[-5.3, 84.4, 0.52, 4.6, 3.6, 2.7, 0xaab3bd, 1], [-8.62, 76.18, 0.47 - Math.PI / 2, 3.62, 3.2, 2.5, 0x8793a1, -1], [-6.98, 79.42, 0.47 - Math.PI / 2, 3.62, 3.2, 2.56, 0x94a0ad, -1]];
// the wooden hut by the trees outside the first bend's exit: [x, z of its middle, its turn]; on his drone shot the foot
// of its south wall runs from (73.4, 112.9) to (76.4, 115.0). HUT_L along that wall, HUT_D deep; the wall that faces
// the grid (his race frame at the finish line) is the 4.3 m one with the wide shuttered window
const HUT = [76.1, 112.2, -0.6033], HUT_L = 3.8, HUT_D = 4.3;
const HUT_F = frame([HUT[0], HUT[1]], [Math.cos(HUT[2]), -Math.sin(HUT[2])]);
// the white box beside it, towards the trees: [along the hut's frame, across it, length, depth, height] (its front
// edge is the pale band of the air photo from (77.3, 113.9) to (79.0, 115.1), within 0.2 m of where the drone shot
// puts it)
const HUT_BOX = [3.1, 0.05, 2.0, 1.5, 1.3];
// the map's own block for the hut (square 1_1) stands a metre south-west of that, 2.7 m tall with a flat roof: it is
// hidden and its ground freed: [x, z of its middle, its id, half its sides with half a metre more]
const HUT_MAP = [75.96, 113.32, 6608, 2.4, 2.9];
// the white tent by the paddock road
const TENT = [-23.5, 74.0, 0.45];
// the karts lined up along the pit lane: [x, z, yaw] (yaw: the frame's turn, nose along the lane, south to north)
const LANE = [0.44, 0.9];
const KARTS = [];
// (the first row starts 6 m from the SUPERMOTO bridge's line: a solid box has no height, so a kart under the deck's edge
// stopped a car up on the deck, Martin 14 Dec 2026: "bridge has some invisible wall in the middle")
for (let k = 2; k < 6; k++) KARTS.push([-16.6 + LANE[0] * 1.7 * k, 57.6 + LANE[1] * 1.7 * k]);
for (let k = 0; k < 6; k++) KARTS.push([-11.2 + LANE[0] * 1.7 * k, 66.3 + LANE[1] * 1.7 * k]);
// (none under the SUPERMOTO bridge or within 1.5 m of it: since its line moved east on 16 Dec 2026 it passes over row 1's
// first three, and a solid box stops a car up on the deck too)
for (let k = KARTS.length - 1; k >= 0; k--) if (smUnder(KARTS[k][0], KARTS[k][1], 2.3)) KARTS.splice(k, 1);
const KART_YAW = Math.atan2(-LANE[1], LANE[0]);   // nose the way the grid runs (forward is local +x)
// the teardrop flags on the grass outside the first bend's exit, beside the red and white kerb: [x, z] (his drone shot)
const FLAGS = [[77.3, 71.9], [74.9, 85.9], [71.1, 99.0]];
// the yellow pole by the bundles on the infield at the first bend's entry
const POLE = [27.2, 91.7];

// The open ground round the track (the photo's mown grass, the paddock): the map's woods were filled in where the
// Land Board's tree layer has none (north of the town), and the darker photo south of z 0 read as woodland there.
// Its east side follows the wood's edge behind the flags and the hut (13 Dec: eight filled-in trees stood on their grass),
// its north-east corner the long wall outside the bend by the woods (WALL2, 1.5 m behind it).
const OPEN = [[-15, -167], [124, -157.5], [131, -152.8], [138, -149.1], [144.4, -145.2], [150, -142], [155.2, -138.6], [158.7, -135.3], [161.2, -131.7], [162.1, -127.7], [162.4, -123], [161.9, -117], [151, -106], [130, -100], [105, -75], [85, -50], [75, -15], [76, 10], [79, 45], [84.5, 58], [85, 100],
  [81, 106], [81, 119], [77, 125], [35, 125], [20, 120], [-5, 110], [-20, 90], [-45, 80], [-55, 35], [-47.5, 0], [-42.5, -30], [-22.5, -75], [-20, -125]];
const CLEAR = 2.5;       // and no tree within this of the track's edge anywhere, whatever a later bake of the map puts there
export function inOpen(x, z) {
  if (x < -56 || x > 163 || z < -168 || z > 126) return false;
  let c = false;
  for (let i = 0, j = OPEN.length - 1; i < OPEN.length; j = i++) {
    const a = OPEN[i], b = OPEN[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  if (c) return true;
  // (squares compared, no Math.hypot: the builds of the grass, the wood floor and the map's trees ask this some
  // hundred thousand times behind the bar, and hypot was most of the asking)
  // (and only the lap points of the 16 m squares round the point: every point of the lap was asked for each of them,
  // 5.9 ms a frame of a slow computer's first seconds, the night of 19 Dec 2026)
  if (!openGrid) {
    openGrid = new Map();
    for (let i = 0; i < N; i++) { const k = Math.floor(P[i][0] / 16) * 4096 + Math.floor(P[i][1] / 16); let l = openGrid.get(k); if (!l) openGrid.set(k, l = []); l.push(i); }
  }
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16);
  for (let gx = cx - 1; gx <= cx + 1; gx++) for (let gz = cz - 1; gz <= cz + 1; gz++) {
    const l = openGrid.get(gx * 4096 + gz);
    if (!l) continue;
    for (let j = 0; j < l.length; j++) { const i = l[j], p = P[i], dx = x - p[0], dz = z - p[1], r = HW[i] + CLEAR; if (dx * dx + dz * dz < r * r) return true; }
  }
  return false;
}
let openGrid = null;
// The track's painted tarmac as wide as its white lines (Martin, 13 Dec 2026: "the painted asphalt is wider in some
// places" and "messes a bit up the kerbs"). The map has the track as a road 10.6 m wide all the way round, and the
// ground paints every road at its one width; the lines are 7.9 to 11.1 m apart, 8.7 at most points, so the paint ran a
// metre past them on both sides and the kerbs lay inside it. The map's road is narrowed to fit inside the lines
// everywhere, and the ground between the lines (and TARMAC_OUT past them, the line's own width) is one paved shape.
const TARMAC_OUT = 0.15, TARMAC_ROAD = 7.0;
function raplaTarmac(vectors) {
  if (!vectors || !vectors.roads) return;
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 3 || r.w < 9) continue;
    let on = 0;
    for (const q of r.pts) { let d = 1e9; for (let i = 0; i < N; i++) d = Math.min(d, Math.hypot(q[0] - P[i][0], q[1] - P[i][1])); if (d < 4.5) on++; }
    if (on === r.pts.length) r.w = TARMAC_ROAD;
  }
  const edge = (side) => P.map((q, i) => [q[0] + NORM[i][0] * side * (HW[i] + TARMAC_OUT), q[1] + NORM[i][1] * side * (HW[i] + TARMAC_OUT)]);
  (vectors.areas ||= []).push({ t: 1, outer: edge(1), holes: [edge(-1)] });
  // and from the white line out to a kerb that begins away from it (Martin, 13 Dec 2026: "first corner exit kerb, some grass
  // or darker patch comes from under the kerb, make it asphalty until the start of the kerb": that kerb begins a metre
  // out at its first end, and the photo's verge showed between)
  for (const run of kerbRuns) {
    if (!run.some((q) => q[4] > 0.2)) continue;
    vectors.areas.push({ t: 1, outer: [...run.map((q) => [q[0] - q[2] * 0.3, q[1] - q[3] * 0.3]), ...run.slice().reverse().map((q) => [q[0] + q[2] * (q[4] + 0.2), q[1] + q[3] * (q[4] + 0.2)])] });
  }
}
// What the tyres feel, trimmed to the white lines too (Martin, 13 Dec 2026: "yes trim that to the lines aswell"). The
// map's grid of surfaces (1 m squares) has the track as that same 10.6 m road: tarmac a metre past the lines at most
// points. Stamped over it as the squares load, in this order: grass from FEEL past each line out to where the road's
// squares end, then tarmac between the lines and FEEL past them (a square under a line is never grass), then the kerbs.
// Not on the right from the last bend to the first bend's exit: the pit lane's and the paddock's tarmac joins there.
const LINE_STRIP = 4.5, LINE_PER_M = 0.01, LINE_FLOOR = 0.9;       // (the tarmac's grip by the racing line: world.verge below)
const FEEL = 0.7, FEEL_OUT = 3.2, FEEL_KEEP = [475, 36];
if (RAPLA) {
  const at = (i, side, d) => [P[i][0] + NORM[i][0] * side * (HW[i] + d), P[i][1] + NORM[i][1] * side * (HW[i] + d)];
  for (const side of [-1, 1]) for (let i = 0; i < N; i++) {
    if (side === 1 && (i >= FEEL_KEEP[0] || i < FEEL_KEEP[1])) continue;
    const j = (i + 1) % N;
    surfaceArea([at(i, side, FEEL), at(j, side, FEEL), at(j, side, FEEL_OUT), at(i, side, FEEL_OUT)], SURFACE.GRASS);
  }
  for (let i = 0; i < N; i++) { const j = (i + 1) % N; surfaceArea([at(i, -1, FEEL), at(j, -1, FEEL), at(j, 1, FEEL), at(i, 1, FEEL)], SURFACE.PAVED); }
  // (a kerb's ends FEEL longer, as its outer side: a square half under a kerb's end is the kerb's)
  const longer = (a, b) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; return [a[0] + (a[0] - b[0]) / l * FEEL, a[1] + (a[1] - b[1]) / l * FEEL, ...a.slice(2)]; };
  for (const kerb of kerbRuns) for (let k = 0, run = [longer(kerb[0], kerb[1]), ...kerb, longer(kerb[kerb.length - 1], kerb[kerb.length - 2])]; k + 1 < run.length; k++) {
    const a = run[k], b = run[k + 1], out = (q, d) => [q[0] + q[2] * d, q[1] + q[3] * d];
    surfaceArea([out(a, 0), out(a, a[5] + FEEL), out(b, b[5] + FEEL), out(b, 0)], SURFACE.PAVED);
  }
}
// Grass where the map has the paddock's paving run on to the track's edge (the map's paved ground is painted as tarmac and
// felt as it): outside the first bend from the white line to the wall, and the strip between the grid and the pit lane
// that the wrapped bundles stand on (his evening shot of the grid). d: how far past the white line they begin.
const rightEdge = (from, to, d) => { const out = []; for (let i = from; ; i = (i + 1) % N) { out.push([P[i][0] + NORM[i][0] * (HW[i] + d), P[i][1] + NORM[i][1] * (HW[i] + d)]); if (i === to) break; } return out; };
const grassAreas = (d) => [
  [[11.3, 95.3], [13.5, 97.6], [15.6, 100.6], [17.6, 103.2], ...rightEdge(15, 27, d), [44.5, 116.3], [44.4, 126.2], ...WALL1.slice().reverse(), [6.2, 96.2], [8.5, 95.2]],
  [...rightEdge(494, 1, d), [3.0, 80.2], [0.9, 78.8], [-16.6, 48.2], [-17.0, 45.4]],
];
if (RAPLA) for (const outer of grassAreas(FEEL)) surfaceArea(outer, SURFACE.GRASS);
// What each wheel feels, exact at the tarmac's edge (Martin, 14 Dec 2026: "if you couod make it exact indeed on the edge
// of the track"; src/race/trackedge.js). The grid above keeps its margin of FEEL past each line, so a wheel found grass
// 0.6 to 1.2 m past the white line at most points. From the track's own shapes instead: tarmac to the painted line's
// outer side (TARMAC_OUT, where the painted tarmac ends) and on the kerbs to their far side, grass from there, and the
// map's own answer on the right where the pit lane and the paddock join (FEEL_KEEP), but for the two grass areas there.
let EDGE = null;          // (the track's exact edge once the world has it, for the tarmac's grip by the line below)
function exactEdge(world) {
  const places = [...new Set(stations(0, N))].filter((s) => s < N).sort((p, q) => p - q);
  const edge = trackEdge({ P, HW, NORM }, roundAt, places, kerbRuns, { edge: TARMAC_OUT, out: FEEL_OUT + 0.4, keep: (i, side) => side === 1 && (i >= FEEL_KEEP[0] || i < FEEL_KEEP[1]), grass: grassAreas(0) });
  EDGE = edge;
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s > SURFACE.PAVED) return s;                    // (gravel, dirt, water: the map's)
    const e = edge.at(x, z);
    if (e < 0 || e === s) return s;
    return y !== undefined && y - this.heightAt(x, z) > 0.9 ? s : e;      // (up on a roof or a deck: what the map said of it)
  };
  world.surfaceAt.map = (x, z, y) => mapAt.call(world, x, z, y);       // (the grid's own answer, for tools/rapla-edge-test.mjs)
}
// before the map squares load (main.js, with the other cities' changes to the map's things)
export function raplaWorld(world) {
  world.addClearing({ test: inOpen });
  exactEdge(world);
  raplaTarmac(world.vectors);
  for (const outer of grassAreas(TARMAC_OUT)) (world.vectors.overPaint ||= []).push({ outer, cover: '#000' });
  world.vectors.walls = (world.vectors.walls || []).filter((w) => !w.some((p) => Math.hypot(p[0] - 43.6, p[1] - 126.6) < 0.5));
  setHouseColours(world.walls, '1_1', -160, -160, [{ base: HUT_MAP[2], x: HUT_MAP[0], z: HUT_MAP[1], reach: 8, hide: true }]);      // (the colour survey has the block: its own entry is the one to mark)
}

// the infield's piles where they have slid, leaning the way they were shoved (only those that moved; nothing made a frame)
const _mm = new THREE.Matrix4(), _mr = new THREE.Matrix4(), _mq = new THREE.Quaternion(), _mp = new THREE.Vector3(), _ms = new THREE.Vector3(), _mu = new THREE.Vector3(0, 1, 0), _mx = new THREE.Vector3();
function midDraw(W, im, base) {
  W.anyDirty = false;
  for (let i = 0; i < W.n; i++) {
    if (!W.dirty[i]) continue;
    W.dirty[i] = 0;
    const b = base[i];
    _mq.setFromAxisAngle(_mu, b[3]);
    _mm.compose(_mp.set(0, 0, 0), _mq, _ms.set(1, b[4], 1));
    const lx = W.lx[i], lz = W.lz[i], la = Math.hypot(lx, lz);
    if (la > 1e-4) _mm.premultiply(_mr.makeRotationAxis(_mx.set(lz / la, 0, -lx / la), la));
    _mm.setPosition(b[0] + W.dx[i], b[1], b[2] + W.dz[i]);
    im.setMatrixAt(i, _mm);
  }
  im.instanceMatrix.needsUpdate = true;
}

export function createRaplaKart(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the tyres a car meets: each one its wheels ride onto and its body meets (src/cars/tyrestacks.js)
  addTyreStacks(world, TYRES.map(([x, z]) => [x, z, PILE_R]));
  const mid = addTyreWall(world, MID.map(([x, z]) => ({ x, z, bx: MID_B[0], bz: MID_B[1], room: HOLD.most, tyres: 3 })), { name: 'rapla infield tyres', ...HOLD });
  let midMesh = null, midBase = null;
  // the wrapped bundles give when a car meets them (src/world/rpl/wraps.js)
  const wraps = wrapBundles(world, WRAP, { phone, shadows });
  // the first bend's wall: its lorry tyres (src/cars/tyrewall.js through tyredraw.js, as the Audru rallycross's) and its blocks
  const lorry = givingWall(world, [...LORRY1.map(([x, z, nx, nz]) => ({ x, z, bx: -nx, bz: -nz, room: 0.3, top: false })), ...LORRY2.map(([x, z, nx, nz]) => ({ x, z, bx: -nx, bz: -nz, room: 0.3 }))], 'rapla first bend', LORRY);
  const blocks = wrapBlocks(world, [...BLOCKS1, ...BLOCKS2], { phone, shadows });
  const plastics = wrapBlocks(world, [...BLOCKS3, ...BLOCKS4, ...BLOCK5], { phone, shadows, plastic: true });
  // what stops a car: the boards, the cabins, the hut, the tent's legs, the karts, the flag poles
  const solids = [];
  for (const [a, b] of BOARDS) solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, hz: 0.1 });
  for (const [x, z, yaw, l, d] of CABINS) solids.push({ x, z, yaw, hx: l / 2, hz: d / 2 });
  solids.push({ x: HUT[0], z: HUT[1], yaw: HUT[2], hx: HUT_L / 2, hz: HUT_D / 2 });
  { const [x, z] = HUT_F.at(HUT_BOX[0], HUT_BOX[1]); solids.push({ x, z, yaw: HUT[2], hx: HUT_BOX[2] / 2, hz: HUT_BOX[3] / 2 }); }
  for (const [x, z] of KARTS) solids.push({ x, z, yaw: KART_YAW, hx: 0.8, hz: 0.6 });
  for (const [x, z] of [...FLAGS, POLE]) solids.push({ x, z, yaw: 0, hx: 0.06, hz: 0.06 });
  world.addFree([{ x: HUT_MAP[0], z: HUT_MAP[1], yaw: HUT[2], hx: HUT_MAP[3], hz: HUT_MAP[4] }]);     // (the hidden block's walls would stand on as walls nobody sees)
  solids.push(...lampSolids());      // (the neon lamp posts, lamps.js)
  if (RPL_PREVIEW) { askTracks(); solids.push(...trackSolids()); }      // (behind ?fin=1: the paddock's vans, tents and trailers, 16 m and more from both laps, trackblend.js)
  world.addSolids(solids);
  // the inside kerbs' ramps in the physics (kerbs.js)
  const shapes = kerbShapes(kerbRuns);
  kerbBumps(world, shapes);
  // the tall grass holds the tyres less and drags them more than mown grass (Martin, 14 Dec 2026: "perhaps this would make it
  // cost a bit more aswell in traction"): all the grass of the track's clearing, each wheel on its own ground (world.verge,
  // src/cars/physics.js, as behind the Audru circuit's kerbs)
  // And the track's own tarmac grips by how far a wheel is from the racing line (Martin, 18 Dec 2026: "make the ideal line
  // part as a 4-5m wide strip which is with 100% grip and then make it fade away 1m = 1% until 90% and never go below it";
  // src/race/linegrip.js, the line from the worn band, src/race/raplaline.json): whole within 2.25 m of it, a hundredth
  // less a metre past that, 0.9 at least; the kerbs as the tarmac they are, the pit lane and the paddock whole.
  // ?linegrip=0 the tarmac whole everywhere.
  const byLine = typeof location !== 'undefined' && /[?&]linegrip=0/.test(location.search) ? null : lineGrip(LINE.pts, { strip: LINE_STRIP, perM: LINE_PER_M, floor: LINE_FLOOR });
  world.lineGrip = byLine;
  world.verge = { at(x, z, out, o = 0) {
    out[o] = 1; out[o + 1] = 0; out[o + 2] = 0;
    if (x < -60 || x > 165 || z < -170 || z > 130) return false;
    const s = world.surfaceAt(x, z);
    if (s === SURFACE.PAVED) {
      if (byLine === null || EDGE === null || EDGE.at(x, z) !== 1) return false;
      out[o] = byLine.grip(x, z);
      return out[o] < 1;
    }
    if (s !== SURFACE.GRASS) return false;
    out[o] = TALL_GRIP; out[o + 2] = TALL_DRAG;
    return true;
  } };
  // the kerbs rattle under the tyres (src/race/rattle.js)
  for (const run of kerbRuns) for (let j = 0; j + 1 < run.length; j++) {
    const a = run[j], b = run[j + 1], out = (q, d) => [q[0] + q[2] * d, q[1] + q[3] * d];
    addRattle([out(a, a[4] - 0.1), out(a, a[5] + 0.05), out(b, b[5] + 0.05), out(b, b[4] - 0.1)], RIB);
  }

  function* build() {
    const h = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);
    const C = { black: new THREE.Color(0x17181b), red: new THREE.Color(0xc23a32), white: new THREE.Color(0xeeece6) };
    let seed = 11;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

    // ---- the black tyre rows: one pile shape, three high
    const pile = tyrePile();
    // (rubber has a dull sheen: on a computer the black tyres take a rim of the sky, where they were black shapes in the dusk)
    const tyreMat = phone || !SHINE ? new THREE.MeshLambertMaterial({ vertexColors: true }) : new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, metalness: 0, envMapIntensity: 1.4 });
    const list = TYRES.map(([x, z]) => [x + (rnd() - 0.5) * 0.05, h(x, z) - 0.01, z + (rnd() - 0.5) * 0.05, rnd() * 6.283, 1.6 + rnd() * 0.25, C.black]);
    const plainPiles = instanced(pile, tyreMat, list, 150);
    for (const im of plainPiles) { im.castShadow = shadows; haze.inAside(im, false); group.add(im); }   // (128 triangles a pile: not in the looks the car's paint mirrors)
    // (the infield's two rows that give: one piece of their own, its copies put where the stacks have slid; midDraw)
    midBase = MID.map(([x, z]) => [x + (rnd() - 0.5) * 0.05, h(x, z) - 0.01, z + (rnd() - 0.5) * 0.05, rnd() * 6.283, 1.6 + rnd() * 0.25, C.black]);
    midMesh = instanced(pile, tyreMat, midBase, MID.length)[0];
    midMesh.boundingSphere.radius += 0.5;
    midMesh.castShadow = shadows; haze.inAside(midMesh, false); group.add(midMesh);
    yield;

    // ---- the wrapped bundles: stacks of tyres in stretch film, red or white, gathered to a knot at the top
    yield* wraps.build(group, h);
    yield;
    yield* blocks.build(group, h);
    yield* plastics.build(group, h);
    yield;
    // (the lorry tyres: the one shape, three high, stood so deep that one or two show)
    {
      const im = lorry.mesh([...LORRY1.map(([x, z, nx, nz]) => ({ x, y: h(x, z) - 0.03 - 2 * LORRY_T, z, road: [nx, nz], colour: BLACK, hit: 0.5, dirt: 0.8 })),
        ...LORRY2.map(([x, z, nx, nz]) => ({ x, y: h(x, z) - 0.03 - LORRY_T, z, road: [nx, nz], colour: BLACK, hit: 0.3, dirt: 0.7 }))], 57, lorryStack());
      im.castShadow = shadows;
      group.add(im);
      looseTyres(scene);
    }
    yield;

    // ---- the kerbs (kerbs.js): the narrow inside ones worn concrete ramps, the wide outside ones flat and ribbed
    yield* kerbMesh(group, shapes, h, { phone });
    yield;

    // ---- the painted white lines, sharp (Martin, 13 Dec 2026: "is it possibel to make the white lines on tarmac, like grid
    // spots and pit entry and exit lines a bit more crisp?": they were only the air photo's own, 12 cm of paint in a
    // picture of 6 to 25 cm a dot). One flat mesh laid on the photo's lines: the track's two edge lines (the lap's
    // edges), and lines.json (tools/race/rapla-lines.py reads them off the photo): the grid's boxes, the start line, the
    // pit lane's lines from its way in to its way out, the dashes across the paddock road's mouth.
    {
      const pos = [], idx = [], W = 0.13;
      const strip = (pts, w) => {
        // (cut so that no piece is longer than 1.5 m: it lies on the ground)
        const q = [pts[0]];
        for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5)); for (let k = 1; k <= n; k++) q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); }
        const o = pos.length / 3;
        for (let i = 0; i < q.length; i++) {
          const a = q[Math.max(0, i - 1)], b = q[Math.min(q.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, nz = (b[0] - a[0]) / l * w / 2;
          for (const sg of [-1, 1]) { const x = q[i][0] + nx * sg, z = q[i][1] + nz * sg; pos.push(x, h(x, z) + 0.03, z); }
          if (i) idx.push(o + 2 * i - 2, o + 2 * i - 1, o + 2 * i, o + 2 * i, o + 2 * i - 1, o + 2 * i + 1);
        }
      };
      const [g0, g1] = LINES.edgeGap, edge = (from, to, side) => stations(from, to).sort((p, q) => p - q).map((s) => roundAt(s, side));
      strip(edge(0, N, -1), W);
      strip(edge(g1, N + g0, 1), W);
      yield;
      for (const [a, b] of LINES.dashes) strip([edgeAt(a, 1), edgeAt(b, 1)], W);
      for (const [w, ...pts] of LINES.lines) { strip(pts, w); if (jobs.late()) yield; }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      const nor = new Float32Array(pos.length); for (let i = 1; i < nor.length; i += 3) nor[i] = 1;
      g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
      g.setIndex(idx);
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xf1efe9, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      m.name = 'painted lines'; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield;

    // ---- the game's black gantry over the start line with LINNARING on its beam, glowing (Martin 19 Dec 2026: "also add
    // the same gantry to the main track start finish too with linnaring logo. replace it with the current halo gantry"):
    // as the SUPERMOTO line's, its towers' inner faces KART_ARCH_OUT m outside the painted edge lines, the beam
    // KART_ARCH_CLEAR m up (src/race/decor.js leaves out its posts of light and START · FINISH banner on a Rapla page)
    {
      while (!audruAdsReady()) yield 'wait';
      const a = P[0], b = P[1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), half = HW[0] + KART_ARCH_OUT;
      const arch = buildArch({ group, world, x: a[0], z: a[1], tx: (b[0] - a[0]) / l, tz: (b[1] - a[1]) / l, half, clear: KART_ARCH_CLEAR, neon: true, lines: false, lift: gantryLift(half) });
      linnaringGantry(arch, arch.depth, { glow: true });
      gantry = arch;
    }
    yield;

    // ---- the boxes: boards, cabins, hut, tent, flags
    // (behind ?fin=1 Blender's cabins and tent, hut and feather flags stand in for these near the camera: each lot of them a piece of its own)
    const A0 = areaKit(world, group, { shadows, fenceColour: 0x8f959b });
    const own = [0, 1].map(() => { if (!RPL_PREVIEW) return A0; const g = still(new THREE.Group()); group.add(g); return Object.assign(areaKit(world, g, { shadows }), { g }); });
    let A = A0, p = A.p;
    for (const [a, b, hh, c] of BOARDS) { A.bar(a, b, 0.08, 0, hh, c); A.bar(a, b, 0.1, hh, hh + 0.04, 0xd9d6cf); }
    p = own[0].p;
    for (const [ci, [x, z, yaw, l, d, hh, c, face]] of CABINS.entries()) {
      const y = h(x, z), F = frame([x, z], [Math.cos(yaw), -Math.sin(yaw)]);
      const col = new THREE.Color(c), rib = col.clone().multiplyScalar(0.84).getHex(), post = col.clone().multiplyScalar(0.93).getHex();
      p.box(l, hh, d, c, x, y + hh / 2, z, yaw);
      // the sheet's ribs on all four sides (the glass and the door are laid over them), corner posts, a skid under it
      for (const sg of [-1, 1]) {
        for (let u = -l / 2 + 0.22; u < l / 2 - 0.1; u += 0.24) { const [rx, rz] = F.at(u, sg * (d / 2 + 0.012)); p.box(0.05, hh - 0.3, 0.025, rib, rx, y + hh / 2 - 0.03, rz, yaw); }
        for (let v = -d / 2 + 0.22; v < d / 2 - 0.1; v += 0.24) { const [rx, rz] = F.at(sg * (l / 2 + 0.012), v); p.box(0.025, hh - 0.3, 0.05, rib, rx, y + hh / 2 - 0.03, rz, yaw); }
        for (const sv of [-1, 1]) { const [qx, qz] = F.at(sg * (l / 2 - 0.04), sv * (d / 2 - 0.04)); p.box(0.14, hh, 0.14, post, qx, y + hh / 2, qz, yaw); }
      }
      // the roof's edge: a dark band, rusty along parts of it
      p.box(l + 0.1, 0.2, d + 0.1, 0x6f7780, x, y + hh - 0.02, z, yaw);
      p.box(l + 0.06, 0.05, d + 0.06, 0x9ea3a8, x, y + hh + 0.1, z, yaw);
      for (const [u, len, sg] of [[l * 0.22, l * 0.34, 1], [-l * 0.3, l * 0.2, 1], [l * 0.05, l * 0.3, -1]]) { const [rx, rz] = F.at(u, sg * (d / 2 + 0.056)); p.box(len, 0.1 + 0.04 * ((ci + (sg > 0 ? 1 : 0)) % 2), 0.02, 0x8a5b47, rx, y + hh + 0.02, rz, yaw); }
      // windows in white frames on both long sides, with a sill; the door at one end
      const win = (u, sg, w) => {
        const [fx, fz] = F.at(u, sg * (d / 2 + 0.03)), [gx, gz] = F.at(u, sg * (d / 2 + 0.045)), [sx, sz] = F.at(u, sg * (d / 2 + 0.07));
        p.box(w + 0.16, 1.06, 0.05, 0xe9ecee, fx, y + 1.52, fz, yaw);
        p.box(w, 0.9, 0.05, 0x3c4a59, gx, y + 1.52, gz, yaw);
        p.box(0.04, 0.9, 0.06, 0xe9ecee, gx, y + 1.52, gz, yaw);
        p.box(w + 0.24, 0.04, 0.1, 0xdfe3e6, sx, y + 0.98, sz, yaw);
      };
      const m = l > 4 ? 3 : 2;
      for (let k = 0; k < m; k++) win(-l / 2 + l * (k + 0.5) / m, face, Math.min(1.1, l / m - 0.6));      // (towards the pit lane and the track)
      win(l * 0.2, -face, 1.0);
      const [dx, dz] = F.at(-l * 0.25, -face * (d / 2 + 0.03));
      p.box(0.98, 2.06, 0.05, 0xe9ecee, dx, y + 1.03, dz, yaw);
      p.box(0.86, 1.96, 0.06, post, dx, y + 1.0, dz, yaw);
    }
    yield;
    A = own[1]; p = A.p;
    {
      // the hut: dark boards, the south wall weathered grey, a rust-red roof flat on top with a short slope down to the
      // eaves north and south (his race frame shows it end-on from the grid, his drone shot from above)
      const F = HUT_F, y = h(HUT[0], HUT[1]), L = HUT_L, D = HUT_D, WALL = 0x5b4335, SIDE = 1.68, TOP = 2.0, BEND = D / 2 - 0.41, EAVE = D / 2 + 0.22;
      A.box(F, 0, 0, L, D, -0.3, SIDE, WALL, y);
      A.box(F, 0, D / 2 + 0.02, L - 0.06, 0.04, 0, SIDE - 0.1, 0x8c8a84, y);
      // (local x along the frame, z across it: the end walls' tops, then the roof's three faces, seen from below too)
      const pos = [], nor = [];
      const quad = (q, n) => { for (const k of [0, 1, 2, 0, 2, 3]) { pos.push(...q[k]); nor.push(...n); } };
      for (const e of [-1, 1]) {
        const x = e * L / 2, q = [[x, SIDE, -D / 2], [x, TOP, -BEND], [x, TOP, BEND], [x, SIDE, D / 2]];
        quad(e > 0 ? q : q.slice().reverse(), [e, 0, 0]);
      }
      p.add(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)), WALL, HUT[0], y, HUT[1], F.YAW);
      pos.length = nor.length = 0;
      const x0 = -L / 2 - 0.15, x1 = L / 2 + 0.15, prof = [[-EAVE, 1.51], [-BEND, TOP + 0.04], [BEND, TOP + 0.04], [EAVE, 1.51]];
      for (let k = 0; k + 1 < prof.length; k++) {
        const [v0, y0] = prof[k], [v1, y1] = prof[k + 1], l = Math.hypot(v1 - v0, y1 - y0), n = [0, (v1 - v0) / l, -(y1 - y0) / l];
        const q = [[x0, y0, v0], [x0, y1, v1], [x1, y1, v1], [x1, y0, v0]];
        quad(q, n); quad(q.slice().reverse(), [0, -n[1], -n[2]]);
      }
      p.add(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)), 0x8a5a52, HUT[0], y, HUT[1], F.YAW);
      // the wide window in the wall that faces the grid, its two shutters closed
      A.box(F, -L / 2 - 0.02, -0.56, 0.05, 2.15, 0.75, 1.5, 0x77665a, y);
      A.box(F, -L / 2 - 0.04, -0.56, 0.05, 0.06, 0.75, 1.5, 0x3f2f26, y);
      // the white box beside it
      const [bs, bv, bl, bd, bh] = HUT_BOX;
      A.box(F, bs, bv, bl, bd, 0, bh, 0xe4e4e0, y);
      A.box(F, bs, bv, bl + 0.08, bd + 0.08, bh, bh + 0.06, 0xc9cacc, y);
    }
    {
      p = own[0].p;
      const [x, z, yaw] = TENT, y = h(x, z), F = frame([x, z], [Math.cos(yaw), -Math.sin(yaw)]);
      for (const [s, v] of [[-1.45, -1.45], [1.45, -1.45], [1.45, 1.45], [-1.45, 1.45]]) { const [lx, lz] = F.at(s, v); p.box(0.05, 2.1, 0.05, 0xc9cacc, lx, y + 1.05, lz, yaw); }
      p.box(3.0, 0.25, 3.0, 0xf2f2f0, x, y + 2.15, z, yaw);
      p.add(new THREE.ConeGeometry(2.15, 0.8, 4).rotateY(Math.PI / 4), 0xf2f2f0, x, y + 2.67, z, yaw);
    }
    p = own[1].p;
    for (const [x, z] of FLAGS) {
      const y = h(x, z);
      p.add(new THREE.CylinderGeometry(0.025, 0.035, 3.6, 6), 0x9a9da2, x, y + 1.8, z);
      // the teardrop: a tall sail from the pole, widest near the top
      const sail = new THREE.Shape();
      sail.moveTo(0, 0.4); sail.lineTo(0, 3.5); sail.quadraticCurveTo(0.75, 3.55, 0.8, 2.6); sail.quadraticCurveTo(0.7, 1.0, 0, 0.4);
      const sg = new THREE.ShapeGeometry(sail, 6).translate(0.02, 0, 0);
      p.add(sg, 0xd44a6a, x, y, z, Math.PI / 2 + 0.25);
      const back = sg.clone(), ix = back.index.array;
      for (let t = 0; t < ix.length; t += 3) { const v = ix[t]; ix[t] = ix[t + 2]; ix[t + 2] = v; }
      const nr = back.attributes.normal.array; for (let t = 0; t < nr.length; t++) nr[t] = -nr[t];
      p.add(back, 0xd44a6a, x, y, z, Math.PI / 2 + 0.25);   // (its back)
    }
    { const [x, z] = POLE; A0.p.add(new THREE.CylinderGeometry(0.03, 0.04, 3.6, 6), 0xd8c43a, x, h(x, z) + 1.8, z); }
    yield;
    for (const K of new Set([A0, ...own])) yield* K.K.finishSteps();

    // ---- the neon lamp posts (lamps.js)
    kartLamps(group, h, { shadows, shine: SHINE && !phone });
    yield;

    // ---- the karts in the pit lane
    const kartMat = new THREE.MeshLambertMaterial({ vertexColors: true });
    for (const im of instanced(kartShape(), kartMat, KARTS.map(([x, z]) => [x, h(x, z) + 0.02, z, KART_YAW, 1, null]), 32)) { im.castShadow = shadows; (own[0].g || group).add(im); }
    yield;

    // ---- the two cones beside the track after the line: the drag strip's, 55 cm, knocked flying by a car
    // (asked for here and not at the top of the file: importing it there changed the order the game's modules start
    // in, and in Tallinn a 0.9 megapixel picture then went to the graphics card while driving off from Lennusadam)
    let createCones = null;
    import('../../race/dragcones.js').then((m) => { createCones = m.createCones; });
    while (!createCones) yield 'wait';
    cones = createCones({ group, spots: CONES, groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: 400, size: 0.6, color: 0xf0875a, footColor: 0xd9703f });
    for (const m of cones.meshes) m.castShadow = shadows;
    yield;

    // ---- behind ?fin=1: what stands round the track made in Blender (trackblend.js), a job of its own: it waits for its files
    if (RPL_PREVIEW) jobs.add(function* fine() {
      const o = { phone, shadows };
      yield* setPit(group, { pit: own[0].g.children.slice(), hut: own[1].g.children.slice() }, o);
      yield* setGantry(gantry, 'kart', o);
      piles = yield* setPiles(group, [...plainPiles, midMesh], o);
      yield* setPaddock(group, o);
      air = yield* setAir(group, scene, FLAGS, h, o);
    }, 'rapla kart track, Blender');

    // ---- the tall grass along the edges and behind the kerbs (tallgrass.js; last, as it waits for its colour picture)
    yield* tallGrass(group, world, { P, HW, NORM, N }, grassBegins, { phone, inside: inOpen, box: [-60, -170, 165, 130] });
    // ---- and along the supermoto loop's gravel (Martin, 14 Dec 2026: "also use all the other tricks around the gravel
    // track too (new nice grass etc)"): the same blades from 0.4 m past each border, three fifths as many a metre;
    // the loop's middle and half width from its two borders, which the course's own line does not halve
    if (SM_GRASS) {
      const n = SM.pts.length, mid = SM.L.map((l, i) => [(l[0] + SM.R[i][0]) / 2, (l[1] + SM.R[i][1]) / 2]);
      const hw = SM.L.map((l, i) => Math.hypot(SM.R[i][0] - l[0], SM.R[i][1] - l[1]) / 2);
      const norm = SM.L.map((l, i) => { const dx = SM.R[i][0] - l[0], dz = SM.R[i][1] - l[1], d = Math.hypot(dx, dz) || 1; return [dx / d, dz / d]; });
      yield* tallGrass(group, world, { P: mid, HW: hw, NORM: norm, N: n }, () => 0.4, { phone, thin: 0.6 });
    }
    done = true;
  }

  let built = false, done = false, clock = 0, tThump = -1, tBounce = -1, cones = null, gantry = null, piles = null, air = null;
  const line = createKartLine(group, world);
  return {
    line,
    info: () => ({ built, done, tyres: TYRES.length, wraps: WRAP.length, kerbs: kerbRuns.length, bundles: wraps.info(), cones: cones ? cones.knocked : 0 }),
    // every frame after the car has moved (main.js): the wrapped bundles shoved about; the garage stands them up again
    tick(car, dt, sound, own = car) {
      if (!car) return;
      clock += dt;
      const r = tickWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      const slid = midMesh && mid.anyDirty;
      if (slid) midDraw(mid, midMesh, midBase);
      if (piles) piles(car, false);
      if (piles && slid) piles(car, true);
      if (air) air(car);
      wraps.draw(car, dt, sound, r);
      blocks.draw(car, dt);
      plastics.draw();
      cones?.update(car, dt);
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - tThump > 0.15) { tThump = clock; sound.rubber('thump', Math.min(1.3, 0.2 + hit / 9)); }
      if (r.landed > 2.2 && clock - tBounce > 0.07) { tBounce = clock; sound.rubber('bounce', Math.min(1, r.landed / 9)); }
      if (r.kicked && clock - tBounce > 0.1) { tBounce = clock; sound.rubber('bounce', Math.min(0.8, r.kicked / 25)); }
    },
    mend() { mendWalls(world); wraps.mend(); blocks.mend(); plastics.mend(); cones?.reset(); },
    update(car) {
      if (car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < 900) line.update(car);     // (the worn line and tyre marks, kartline.js)
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      const there = () => [[0, 60], [70, 0], [100, -130], [20, -120], [-15, 80]].every((q) => world.ready(q[0], q[1]));
      if (!there()) return;
      built = true;
      jobs.add(build, 'rapla kart track', there);
    },
  };
}
