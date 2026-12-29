// The Audru circuit's surface and furniture (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it", then with
// his onboard video, nine photos from the track's edge and sixteen of the Land Board's 2024 oblique photos: "make all
// the track edges smooth ... check all the angles from the sky to color the track accordingly, where it is darker,
// where there are patches ... do not use the porsche logo anywhere", and "rework fully the realism, no often repeating
// patterns on the ground on tarmac, grass etc ... make it complex and real looking, with still keeping some of the
// vaporwave aesthetic").
// The ground is the map's own air photo and nothing is laid over its tarmac (Martin 5 Dec 2026, on the tarmac laid
// from the photo unwrapped along the lap, with a grain and tar lines: "remove the tarmac layer, it currently makes it
// a bit more unrealistic. just leave the initial tarmac"):
//  - the grass is the map's photo (its straw of an early spring flight turned green by tools/bake/green_grass.py, the
//    mowing lines, dry and wet places and sand as they are), with fine blades multiplied over it beside the track
//    from one small sheet of noise read at sizes and turns that never line up, so no tile shows;
//  - white edge lines on the lap's smooth edges, left out at link roads' mouths; the kerbs where the photo has them,
//    each with its own stripes as the photo shows them (worn, uneven), ribbed;
//  - what stands (tools/race/audru-walls.py: the photo's thin black lines that the 2024 lidar finds standing): the pit
//    wall with its catch fence, stacks of black tyres, long barriers of black conveyor belt on posts, the steel rail
//    by the start with its red and white end; the white truss of the start gantry 10 m past the line (plain: no name
//    on it), the row of flags before the line (plain), orange cones across the link roads' mouths (a car knocks them flying);
//  - at the line itself the game's own black gantry (Martin 5 Dec 2026: "Also add our black gantry"; src/race/arch.js),
//    bare: no neon lines, no START · FINISH on it ("you can remove the neon light effects from the ganry and the start
//    finish text with the racing checkers").
// Built once through the work queue when the car is at the circuit; what stops a car is known from the start.
import * as THREE from 'three';
import { farPlace } from '../farplace.js';
import { fadeInto } from '../../reflect.js';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { tyrePile, instanced } from '../tln/culture.js';
import { buildArch } from '../../race/arch.js';
import LAP from '../../race/audru.json';
import DRESS from './audru-dress.json';
import { addRattle, RIB, quadLookup } from '../../race/rattle.js';
import { createVerge } from '../../race/audruverge.js';
import { homeApron } from './audruhome.js';
import { createCones } from '../../race/dragcones.js';
import { AUDRU_LANE } from '../../race/grid.js';
import { createAudruLine } from './audruline.js';
import { ownsWall } from './audruentry.js';
import { where as rxWhere, inBox as inRxBox, inCorridor } from '../../race/rxrules.js';
import { bannerSet, boardFaces, anySeen, audruAdsReady, linnaringGantry, gantryLift } from './audruads.js';
import { placePosts, postSolids, postBoxes, createPanels, hutKit, createHuts, finePosts } from './audrumarshal.js';
import { RICH_AUDRU, PRN_PREVIEW, DATA } from '../../city.js';
import { askPage, bakedPage, pageMaterial } from './blend.js';
import { layTrackside, fenceMaterial } from './audrufine.js';
import { tallGrass } from '../rpl/tallgrass.js';

const CENTRE = [20, 220], NEAR = 900;
// (the kerbs as Martin's photos show them: low ribbed slabs, a worn blue and an off white, a soft take on both; the blue
// as painted, past src/world/pastel.js, which made it #8c9ec5: Martin 6 Dec 2026, "add just a touch of blue back to the pastel kerbs")
const BLUE = 0x7b91c0, WHITE = 0xdcd9d2, BLACK = 0x34353c, LINE = 0xe9e6df;
// (the black a soft charcoal, as the photo's worn black reads: Martin's pastel rule keeps strong colours out)
// a kerb's shape across, from 2 cm inside the track's edge (u 0) to its grass side (u 1), as Martin's close-up of 7 Dec
// 2026 shows it: a foot rising from the tarmac, a rounded crown past the middle, a short face down to the grass.
// [u, m over the ground, a face (shaded), 1 where no surface goes on to the next point (the face is its own: the crown's
// shading stays round)]
const KERB_SHAPE = [[0, 0.004, 0], [0.12, 0.03, 0], [0.34, 0.06, 0], [0.56, 0.073, 0], [0.78, 0.069, 0], [1, 0.05, 0, 1], [1, 0.05, 1], [1, 0, 1]];
const KERB_SLABS = 6;                    // slabs a flag band (his close-up)
const CONCRETE = 0xa7a49d, CONCRETE_TOP = 0xb6b3ac, WALL_WHITE = 0xe7e4dd, TYRE = [0x2b2a31, 0x34333b, 0x24232a];
const BELT = 0x62616a, BELT_TOP = 0x706f78;           // (faded: Martin 9 Dec 15:09 and 16:43 "could be even more faded"; were 0x2c2b31, 0x3b3a41)
// (a belt's planking: a row's height; behind the Anderson's banners; how far in (m, up to 3 cm) row edge r of wall k's
// face e is pressed, and from the same, each row's shade)
// a belt's lengths (16-24 m) and each length a touch lighter, the next a touch darker (2.5-6 %), by the wall's number and the length's
const SEC_LEN = (k, n) => 16 + beltDent(k + 101, n, 3) / 0.03 * 8, secTone = (k, n) => 1 + (n % 2 ? 1 : -1) * (0.025 + beltDent(k + 211, n, 5) / 0.03 * 0.035);
const PLANK_H = 0.3, ADBLACK = 0x1e1d22, beltDent = (k, r, e) => { const v = Math.sin(k * 12.9898 + r * 78.233 + e * 37.719) * 43758.5453; return (v - Math.floor(v)) * 0.03; };
// (the double W-beam rails: two beams' feet over the ground; a beam's profile as [up, out toward the track] in m; the
// folds' tones: facing up, facing down)
const RAIL_BEAMS = [0.3, 0.64], W_BEAM = [[0, 0.13], [0.035, 0.19], [0.11, 0.2], [0.155, 0.14], [0.2, 0.2], [0.275, 0.19], [0.31, 0.13]];
const RAIL_LITE = 0xe2e6eb, RAIL_DARK = 0x80868e;
const STEEL = 0xb9bec6, POST = 0x8d929b, CONE = 0xf0925a, CONE_FOOT = 0x3a3a40, FLAG = 0xf1eee8, GANTRY = 0xeceae6, RED = 0xd9706c;
const PIT_T = 0.3, TYRE_D = 0.62, BELT_T = 0.24, RAIL_H = 0.8;      // m: the pit wall's thickness, a tyre across, a belt barrier's
export const STRAIGHT_R = [86, 110];      // lap points: the right edge's line and glow straight between (the pit wall's straight end)
const LINE_IN = 0.02, LINE_OUT = 0.18;    // m: the painted edge line from just inside the lap's edge out over the photo's line
const GANTRY_AT = 5;                     // lap points past the line (10 m), as the photo has it
const WEAR_FROM = 22, WEAR_HEAVY = 45, WEAR_FULL = 92;   // lap points: the pit wall's wear from, its heavy part fading in between (Martin 9 Dec)
const FOOT_W = 0.3, FOOT_H = 0.09;       // m: the pit wall's concrete footing, out from each face and up from the ground
const CONE_SIZE = 0.56;                  // of the drag strip's 90 cm cone: these are 50 cm
const ARCH_CLEAR = 4.6;                  // m under the black gantry's beam at the line (src/race/decor.js: the finish halo reaches up to it)

const P = LAP.pts, HW = LAP.hw, N = P.length;
// the walls the photo reading found, less those the first hairpin's outside barrier stands in for (src/world/prn/audruentry.js:
// its tyres, planks and boards, Martin 8 Dec 2026)
const startsAt = (w, p) => Math.hypot(w.pts[0][0] - p[0], w.pts[0][1] - p[1]) < 2.5;
// the sponsors' places (Martin 9 Dec 2026, src/world/prn/audruads.js): the belt barrier along the right of the straight
// after the hairpin a little higher with Anderson's banners on it, and the shorter belt set back past its end a steel
// guardrail ("in the end of the same banking there is an additional bank, change the additional one to the metal barrier style")
// Round 2 (Martin 9 Dec 09:25): "make the barrier a bit higher so the andersons logo comes out a bit more ... do not start
// with the andersons banners right from the beginning of the outer bend. just leave clear black fence space before"
// (adFrom: m along the wall left bare first); 09:27 "also add andersons banners to this pink part (outside of the
// lefthander before the back straights with the bend)": the belt past the cones at lap 506-520, round the bend's outside
// (its far part, and on round the next belt)
const AD_PLANK_H = 1.75;
// (adTo: m left bare at its end, Martin 10:04: "make them end earlier, so there is free black board seen still after
// logos end")
const AD_WALLS = [
  { at: [-327.12, 88.12], adFrom: 40, adTo: 22 },  // the straight after the hairpin
  { at: [-70.8, 505.8], adFrom: 50, adTo: 0 },     // the left-hander's outside after the cones, its far part
  { at: [-14.2, 603.5], adFrom: 0, adTo: 16 },     // and on round the bend
];
const TO_RAIL = [-112.88, 377.88];
const WALLS = (DRESS.walls || []).filter((w) => !ownsWall(w))
  .map((w) => { const a = w.k === 'b' && AD_WALLS.find((q) => startsAt(w, q.at)); return a ? { ...w, h: AD_PLANK_H, ad: 'andersons', adFrom: a.adFrom, adTo: a.adTo } : w.k === 'b' && startsAt(w, TO_RAIL) ? { ...w, k: 'g' } : w; });
// (the stretch of an Anderson's wall its banners run along: first and last point)
const adJ = (w) => {
  let j0 = 0;
  for (let d = 0; j0 + 1 < w.pts.length && d < (w.adFrom || 0); j0++) d += Math.hypot(w.pts[j0 + 1][0] - w.pts[j0][0], w.pts[j0 + 1][1] - w.pts[j0][1]);
  let j1 = w.pts.length - 1;
  for (let d = 0; j1 - 1 > j0 && d < (w.adTo || 0); j1--) d += Math.hypot(w.pts[j1][0] - w.pts[j1 - 1][0], w.pts[j1][1] - w.pts[j1 - 1][1]);
  return [j0, j1];
};
for (const w of WALLS) if (w.ad) w.adJ = adJ(w);
// each lap point's way across: NX, NZ to one side ("L", the python scripts' +1), the other its opposite
const NX = new Float32Array(N), NZ = new Float32Array(N);
for (let i = 0; i < N; i++) { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l; }
const wrap = (i) => ((i % N) + N) % N;
const at = (i, off) => { const k = wrap(i); return [P[k][0] + NX[k] * off, P[k][1] + NZ[k] * off]; };

// (between two lap points: f lap points on from point i, off m to the side of the half width there)
const atF = (i, f, out, s) => { const a = wrap(i), b = wrap(i + 1), h = HW[a] + (HW[b] - HW[a]) * f + out; return [P[a][0] + (P[b][0] - P[a][0]) * f + (NX[a] + (NX[b] - NX[a]) * f) * s * h, P[a][1] + (P[b][1] - P[a][1]) * f + (NZ[a] + (NZ[b] - NZ[a]) * f) * s * h]; };
// which side the pits are on at the line, and how far the pit wall is from the lap there
const PIT = (() => {
  let best = 1e9, s = -1;
  const g = P[GANTRY_AT];
  for (const w of WALLS) if (w.k === 'p') for (const q of w.pts) { const d = Math.hypot(q[0] - g[0], q[1] - g[1]); if (d < best) { best = d; s = (q[0] - g[0]) * NX[GANTRY_AT] + (q[1] - g[1]) * NZ[GANTRY_AT] > 0 ? 1 : -1; } }
  return { side: s, off: best < 40 ? best : HW[GANTRY_AT] + 3 };
})();
const PIT_SIDE = PIT.side, FAR = -PIT_SIDE;
// the gantry's two feet: on the grass across from the pits, and behind the pit wall
const FEET = [at(GANTRY_AT, FAR * (HW[GANTRY_AT] + 1.7)), at(GANTRY_AT, PIT_SIDE * (PIT.off + 2.6))];

// ---- the sponsors' rails and boards, read off the map's air photo (the rails' dark lines and shadows, the one board it
// shows) and Martin's own newer air photos and onboard stills of 9 Dec 2026
// (lap point i plus f, off m from the lap's middle on side s)
const offAt = (i, off, s) => { const a = Math.floor(i), f = i - a, b = wrap(a + 1), k = wrap(a); return [P[k][0] + (P[b][0] - P[k][0]) * f + (NX[k] + (NX[b] - NX[k]) * f) * s * off, P[k][1] + (P[b][1] - P[k][1]) * f + (NZ[k] + (NZ[b] - NZ[k]) * f) * s * off]; };
const offLine = (i0, i1, off, s, step = 0.5) => { const out = []; for (let i = i0; i < i1 + 1e-6; i += step) out.push(offAt(Math.min(i, i1), off, s)); return out; };
const sideOf = (i, p) => ((p[0] - P[i][0]) * NX[i] + (p[1] - P[i][1]) * NZ[i] > 0 ? 1 : -1);
// the fast left-hander before the back straight: one long steel guardrail on its outside 5 m past the edge (the
// photo's dark line), and behind it three tall plank boards (his air photo; the middle one on the map's photo too)
const FAST_S = sideOf(822, [341.5, 237]);
const FAST_RAIL = { k: 'g', h: 0.75, double: true, pts: offLine(786, 858, 11.0, FAST_S, 1) };
export const BOARD_KINDS = ['torepoodBanner', 'torepoodBanner', 'torepoodBanner'];   // Martin's picks, 9 Dec: TOREPOOD, his day-neon banner
const FAST_BOARDS = [[803.5, 812.5], [815, 828], [830, 838]].map(([a, b], n) => ({ kind: BOARD_KINDS[n], pts: offLine(a, b, 20.3, FAST_S) }));
// after the left-hander at the far end of the back straight: the steel rail on the right at an angle to the track, one
// straight run from beside the track to the low black barrier by the sand trap (his oblique's pink; the photo's dark
// line, a little bowed), with Winbaum's sign along its middle third (his green; LINNARING's aqua band since 9 Dec 13:50)
const ANGLE = (() => {
  const B = [-82.9, 12.1], u = [0.752, -0.659], n = [0.659, 0.752];
  const OFF = [[-4, 0.6], [0, 0.2], [15, -1.7], [30, -2.0], [75, -2.0], [100, -1.8], [130, -1.5], [150, -1.0], [178, 0.25]];
  const off = (s) => { let k = 0; while (k < OFF.length - 2 && s > OFF[k + 1][0]) k++; const [s0, o0] = OFF[k], [s1, o1] = OFF[k + 1]; return o0 + (o1 - o0) * Math.min(1, Math.max(0, (s - s0) / (s1 - s0))); };
  const pts = [];
  // (to 118 m: past where the feed comes in it ran on straight beside it to the track, Martin 10:03 "you can now remove
  // the duplicate straight part")
  for (let t = -4; t <= 118 + 1e-6; t += 2) { const o = off(t); pts.push([B[0] + u[0] * t + n[0] * o, B[1] + u[1] * t + n[1] * o]); }
  // (the band the whole length since Martin 9 Dec 14:42: "change it to a continuous plank with logos, just leave a bit of
  // gap (with the same aqua background) between every logo"; was its middle third)
  // (14:51, his pink on an onboard shot: two logos off the start and a little more off the end, back to bare steel)
  return { k: 'g', h: 0.75, double: true, pts, ads: [12, 96].map((t) => Math.round((t + 4) / 2)) };
})();
// the steel barrier feeding into it from the tyre stack at the gravel crossing (Martin 9 Dec 09:25: "feed the metal
// barrier in, like in blue line"; the map photo's dark line with its shadow, from the stack's end down to the rail)
const FEED = (() => {
  const pts = [[29.75, -116.49], [27.75, -110], [25, -103.1], [21.9, -95.6], [19, -89.4], [16.25, -83.75], [13.1, -78.75], [9.75, -74.4], [7.5, -71.5]];
  pts.push(ANGLE.pts[ANGLE.pts.length - 1]);                 // (the rail's end, 118 m along: met at a shallow angle)
  // (a smooth curve through them, a post every 2 m or so: the walls' build skips longer steps)
  const out = [];
  for (let j = 0; j + 1 < pts.length; j++) {
    const p0 = pts[Math.max(0, j - 1)], p1 = pts[j], p2 = pts[j + 1], p3 = pts[Math.min(pts.length - 1, j + 2)];
    const m = Math.max(1, Math.round(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 2));
    for (let k = 0; k < m; k++) {
      const t = k / m, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((c) => 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3)));
    }
  }
  out.push(pts[pts.length - 1]);
  return { k: 'g', h: 0.75, double: true, pts: out };
})();
// the higher boards just behind the low black barrier by the sand trap (his in-game shots' yellow): four, 1.6 m behind it,
// with Winbaum's sign (LINNARING's since 9 Dec 13:50). First behind the barrier on from the corner; moved to the one before it (Martin 9 Dec 09:25: "the
// larger winbaum banners should come to the barrier right before it"), the long one along the gravel trap
const BLACK_ON = [-86.6, 15.1];
const BEHIND = (() => {
  const w = (DRESS.walls || []).find((x) => x.k === 'b' && startsAt(x, BLACK_ON));
  if (!w) return [];
  const m = w.pts[w.pts.length >> 1];
  let bi = 0, bd = 1e9;
  for (let i = 0; i < N; i += 2) { const d = (P[i][0] - m[0]) ** 2 + (P[i][1] - m[1]) ** 2; if (d < bd) { bd = d; bi = i; } }
  const back = [], L = [0];
  for (let j = 0; j < w.pts.length; j++) {
    const a = w.pts[Math.max(0, j - 1)], b = w.pts[Math.min(w.pts.length - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    let nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    if ((P[bi][0] - m[0]) * nx + (P[bi][1] - m[1]) * nz > 0) { nx = -nx; nz = -nz; }        // (away from the track)
    back.push([w.pts[j][0] + nx * 1.6, w.pts[j][1] + nz * 1.6]);
    if (j) L.push(L[j - 1] + Math.hypot(back[j][0] - back[j - 1][0], back[j][1] - back[j - 1][1]));
  }
  const out = [];
  // (one long board since Martin 9 Dec 14:47 "here as well continuous": was four boards at 6-28, 31-53, 56-78, 81-103 m)
  for (const [d0, d1] of [[6, 103]]) { const pts = back.filter((_, j) => L[j] >= d0 && L[j] <= d1); if (pts.length > 1) out.push({ kind: 'linnaring', pts }); }
  return out;
})();
const BOARDS = [...FAST_BOARDS, ...BEHIND];
const BOARD_LO = 0.45, BOARD_HI = 2.75;
// (the TOREPOOD boards a metre taller for one big address each, Martin 9 Dec 13:35: "you can increase the height of the
// banner area if needed")
const boardHi = (b) => (b.kind === 'torepoodBanner' ? 3.75 : BOARD_HI);
WALLS.push(FAST_RAIL, ANGLE, FEED);
// the marshal posts round the lap, where the photos show them, behind the barriers (src/world/prn/audrumarshal.js)
const POSTS = placePosts(P, HW, [...WALLS, ...BOARDS]);

// ---- The trial of Rapla's richer look at Audru (?rich=1 on a Pärnu page, src/city.js RICH_LOOK; Martin, 14 Dec 2026:
// "taking all the current features in rapla ... implementing them in some other track, perhaps starting from audru
// racetrack. adding the mirroring of the cars, tarmac etc. the very nice grass along with puddles ... detailing of the
// tire walls and barriers and logos"). Here the circuit's own part of it, all off without the key:
//  - SHINE: on a computer the tyre walls, the belt barriers, rails and pit wall, the tall boards and the sponsors'
//    banners read the one environment the cars' paint mirrors (src/reflect.js), as Rapla's wrapped stacks do
//    (src/world/rpl/wraps.js SHINE); a phone keeps the plain ones. `?shine=0` without.
//  - the lit tall grass beside the edges and behind the kerbs (src/world/rpl/tallgrass.js; its colours
//    audru-grass.jpg, tools/race/audru-grass-colours.py), half as thick a metre as Rapla's on a lap three times as
//    long. `?grasslit=0` unlit, `?tallgrass=0` without.
const RICH_Q = typeof location === 'undefined' ? '' : location.search;
const SHINE = RICH_AUDRU && !/[?&]shine=0/.test(RICH_Q);
const TALL = RICH_AUDRU && !/[?&]tallgrass=0/.test(RICH_Q);
export const GRASS_PIC = { url: `${DATA}audru-grass.jpg`, x0: -335, z0: -190, res: 2 };   // (400 px: read once, its unpacking kept short)
const NORM = P.map((_, i) => [NX[i], NZ[i]]);
// +1 when a line's left (as it runs) looks at the track (by the lap point nearest its middle)
const railSide = (pts) => {
  const m = pts[pts.length >> 1], a = pts[0], b = pts[pts.length - 1];
  let bi = 0, bd = 1e9;
  for (let i = 0; i < N; i += 2) { const d = (P[i][0] - m[0]) ** 2 + (P[i][1] - m[1]) ** 2; if (d < bd) { bd = d; bi = i; } }
  return (P[bi][0] - m[0]) * -(b[1] - a[1]) + (P[bi][1] - m[1]) * (b[0] - a[0]) > 0 ? 1 : -1;
};

// inside the rallycross course's borders or its start corridor (src/race/audrurx.json): no cones there (a mouth the
// course goes through; a mouth beside the stretch it shares with the lap lies just past its border and keeps its cones)
// the race grid's link road (src/race/grid.js AUDRU_LANE): its mouth at the bottom bend before the main straight
const onGridLane = (x, z) => { const { S, ux, uz, half } = AUDRU_LANE, dx = x - S[0], dz = z - S[1], a = dx * ux + dz * uz; return a > -10 && a < 110 && Math.abs(-dx * uz + dz * ux) < half; };
const onRallycross = (x, z) => inRxBox(x, z) && (rxWhere(x, z).out < 0 || inCorridor(x, z));
export function createAudru(scene, world, { shadows = true, sound = null, phone = false } = {}) {
  // (the richer look's materials that read the environment the cars' paint mirrors: a computer's, SHINE above)
  const shine = SHINE && !phone;
  const shineMat = (o, rough, env) => (shine ? new THREE.MeshStandardMaterial({ ...o, roughness: rough, metalness: 0, envMapIntensity: env }) : new THREE.MeshLambertMaterial(o));
  const group = farPlace(nearby(new THREE.Group()));          // (some 360 pieces, nine in ten seen only near: src/still.js)
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false, cones = null, panels = null, huts = null;
  const adMeshes = [];          // (the sponsors' banners: taps, src/world/prn/audruads.js bindAudruAds)
  let adSpots = null;           // (the Anderson's banners' points: seen, src/adviews.js 'aa')
  if (PRN_PREVIEW) { askPage('audru'); askPage('yard'); }
  const line = createAudruLine(group, world);      // (the worn racing line and tyre marks, src/world/prn/audruline.js)
  // The circuit is dressed in one go as the car comes, but its map squares come one by one: where a square's ground was
  // not in yet, the ground's height was the far coarse grid's, 5 to 15 cm under the real ground on the north and south
  // ends, and the kerbs and white lines laid on it were under the ground that came later. From afar they showed (their
  // depth pulled forward a little), and as the car came near the ground covered them (Martin 6 Dec 2026: "some kerbs
  // keep disappearing before me when i aproach them"). So the whole build reads the heights as they were when it began
  // (`rough`: the squares not in then, read on the coarse grid all through), and when such a square comes, whatever was
  // laid on it is lifted by the difference, once, in the work queue (settle). Nothing is done in a frame meanwhile.
  const SEC = world.meta.sector, rough = new Set(), laid = [], laidInst = [];
  const sectorAt = (x, z) => world.sectors.get((Math.floor((x - SEC.grid0) / SEC.size) + 512) * 4096 + (Math.floor((z - SEC.grid0) / SEC.size) + 512));
  function liftPart(a, i, n, s) {
    let moved = false;
    for (; i < n; i += 3) {
      const x = a[i], z = a[i + 2];
      if (x < s.x0 || x >= s.x1 || z < s.z0 || z >= s.z1) continue;
      a[i + 1] += world.heightAt(x, z) - world.coarseHeight(x, z); moved = true;
    }
    return moved;
  }
  function* settle(s) {
    if (s.state !== 'ready') { rough.add(s); return; }
    const lift = (x, z) => world.heightAt(x, z) - world.coarseHeight(x, z);
    const inS = (x, z) => x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1;
    for (const m of laid) {
      const pa = m.geometry.attributes.position, a = pa.array, b = m.geometry.boundingSphere;
      // (a piece none of which stands in this square is not gone over: 16 ms of one frame coming to the circuit)
      if (b && !m.userData.sphereOf && (b.center.x + b.radius < s.x0 || b.center.x - b.radius > s.x1 || b.center.z + b.radius < s.z0 || b.center.z - b.radius > s.z1)) continue;
      let moved = false;
      for (let i = 0; i < a.length; i += 3072) {
        if (liftPart(a, i, Math.min(a.length, i + 3072), s)) moved = true;
        if (jobs.late()) yield;
      }
      if (moved) { pa.needsUpdate = true; const near = m.userData.sphereOf; if (near) m.geometry.boundingSphere.copy(near.geometry.boundingSphere); else m.geometry.computeBoundingSphere(); }
    }
    const mx = new THREE.Matrix4();
    for (const im of laidInst) {
      let moved = false;
      for (let k = 0; k < im.count; k++) {
        im.getMatrixAt(k, mx);
        const e = mx.elements;
        if (!inS(e[12], e[14])) continue;
        e[13] += lift(e[12], e[14]); im.setMatrixAt(k, mx); moved = true;
      }
      if (moved) { im.instanceMatrix.needsUpdate = true; const near = im.userData.sphereOf; if (near) im.boundingSphere.copy(near.boundingSphere); else im.computeBoundingSphere(); }
      if (jobs.late()) yield;
    }
    cones?.reground();
  }
  const settleSoon = (s) => { if (!done || !rough.delete(s)) return; jobs.add(function* () { yield* settle(s); }, 'audru circuit: ground came'); };
  world.onSectorLoad(settleSoon);
  // where the tyres rattle: every kerb, from a tyre's half width inside its edge to just past its far side
  // (src/race/rattle.js; positions only, a few hundred flat pieces)
  for (const k of DRESS.kerbs) for (let j = 0; j < k.n; j++) addRattle([atF(k.a + j, 0, -0.15, k.s), atF(k.a + j, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, -0.15, k.s)], RIB);
  // A kerb is hard ground under the wheels (Martin 5 Dec 2026: "bumping over kerbs ... shown as tarmac"), but the map's 1 m
  // surface grid is grass under and behind it: paved cells there reached up to 0.7 m past the kerb's grass side, and the
  // ground drew them as asphalt, a grey strip of teeth between kerb and grass (Martin 8 Dec 2026: "fill the area right
  // after the kerbs with grass where it seems grass is missing"; tools/race/audru-kerbgrass.py). So the kerb's own band,
  // from 0.8 m inside the track's edge (the last paved cell's reach) to just past its grass side, is paved here.
  const hard = quadLookup();
  for (const k of DRESS.kerbs) for (let j = 0; j < k.n; j++) hard.add([atF(k.a + j, 0, -0.8, k.s), atF(k.a + j, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, k.w + 0.08, k.s), atF(k.a + j + 1, 0, -0.8, k.s)], 1);
  // (and the edge's outer 0.8 m for 4 lap points past each end, where the grid behind is grass too: Martin 8 Dec 2026, on a
  // grey square past the end of the kerb at 476, "fill this square w grass too")
  const mouthNear = (i, s) => { const O = s === 1 ? DRESS.openL : DRESS.openR; for (let d = -3; d <= 3; d++) if (O[wrap(i + d)] > 0) return true; return false; };
  for (const k of DRESS.kerbs) for (const j of [-4, -3, -2, -1, k.n, k.n + 1, k.n + 2, k.n + 3]) if (!mouthNear(k.a + j, k.s)) hard.add([atF(k.a + j, 0, -0.8, k.s), atF(k.a + j, 0, 0.1, k.s), atF(k.a + j + 1, 0, 0.1, k.s), atF(k.a + j + 1, 0, -0.8, k.s)], 1);
  const surfaceAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) { const s = surfaceAt.call(this, x, z, y); return s === 0 && hard.at(x, z) ? 1 : s; };
  // the grass right behind the kerbs, for each wheel on it: slippery patches, and behind inside kerbs a dip with soft ground
  // (src/race/audruverge.js; Martin 9 Dec 2026, "if you cut then it is not that beneficial")
  world.verge = createVerge(LAP, DRESS.kerbs, (x, z) => world.surfaceAt(x, z));
  // what stops a car, known at once: a box a wall's stretch between two of its points
  {
    const solids = [];
    const T = { p: PIT_T, t: TYRE_D, b: BELT_T, r: 0.24, g: 0.24 };
    for (const w of WALLS) {
      for (let j = 0; j + 1 < w.pts.length; j++) {
        const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
        if (len > 6 || len < 0.01) continue;
        solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: len / 2 + 0.05, hz: T[w.k] / 2 });
      }
    }
    for (const [x, z] of FEET) solids.push({ x, z, yaw: 0, hx: 0.35, hz: 0.35 });
    // (the sponsors' tall boards)
    for (const b of BOARDS) for (let j = 0; j + 1 < b.pts.length; j++) {
      const a = b.pts[j], c = b.pts[j + 1], dx = c[0] - a[0], dz = c[1] - a[1], len = Math.hypot(dx, dz);
      if (len > 0.01) solids.push({ x: (a[0] + c[0]) / 2, z: (a[1] + c[1]) / 2, yaw: Math.atan2(-dz, dx), hx: len / 2 + 0.05, hz: 0.12 });
    }
    solids.push(...postSolids(POSTS));
    world.addSolids(solids);
  }

  // The Pärnu preview's Blender units in place of the plain boxes (?city=parnu&fin=1; src/world/prn/audrufine.js), on
  // the same points and heights; what stops a car above is the same either way
  function* fineTrackside(page, h, wallY) {
    const smooth = (pts) => { const raw = pts.map((q) => h(q[0], q[1])), n = raw.length; return raw.map((_, j) => { const r = Math.min(3, j, n - 1 - j); let t = 0; for (let k = j - r; k <= j + r; k++) t += raw[k]; return t / (2 * r + 1); }); };
    const mat = pageMaterial(page, { shine }), rub = pageMaterial(page, { shine, env: 1.0, colours: false }), flags = [];
    for (let n = 0; n < 8; n++) { const i = wrap(-18 + n * 2), [x, z] = at(i, FAR * (HW[i] + 2.0)); flags.push([x, h(x, z), z, Math.atan2(NX[i], NZ[i]) + (FAR > 0 ? Math.PI : 0) + Math.PI / 2 + 0.12 * Math.sin(n * 2.1)]); }
    const { pieces, tyres, fence } = yield* layTrackside(page, mat, rub, {
      walls: WALLS, wallY, side: railSide, secTone, secLen: SEC_LEN, h, tyreD: TYRE_D, flags, feet: FEET,
      gantryY: Math.min(h(FEET[0][0], FEET[0][1]), h(FEET[1][0], FEET[1][1])) - 0.1,
      boards: BOARDS, boardY: (b) => smooth(b.pts), boardHi,
    }, { phone, shadows });
    for (const m of pieces) { group.add(m); laid.push(m); yield; }
    for (const m of tyres) { group.add(m); laidInst.push(m); yield; }
    if (fence) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(fence.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(fence.uv, 2));
      g.setIndex(fence.idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, fenceMaterial(`${DATA}bake/mesh.png`));
      m.name = 'audru fence'; m.matrixAutoUpdate = false; m.userData.within = 500; group.add(m); laid.push(m);
    }
  }

  function* build() {
    const fine = PRN_PREVIEW ? yield* bakedPage('audru') : null, yard = PRN_PREVIEW ? yield* bakedPage('yard') : null;
    for (const s of world.sectors.values()) if (s.state !== 'ready') rough.add(s);
    const h = (x, z) => { const s = sectorAt(x, z); return s && rough.has(s) ? world.coarseHeight(x, z) : world.heightAt(x, z); };
    // a wall's own heights: the ground's under each of its points, evened out along it (the lidar's ground wobbles 3 to
    // 5 cm from one 2 m point to the next beside a wall, and a wall standing on that had a wavy foot and top, plain to see
    // on the simple ground of the low graphics: Martin 5 Dec 2026, "wavy edge to the barrier on the right")
    const wallYs = new Map();
    const wallY = (w) => {
      let Y = wallYs.get(w);
      if (Y) return Y;
      const raw = w.pts.map((q) => h(q[0], q[1])), n = raw.length, R = w.k === 'p' ? 5 : 3;
      Y = raw.map((_, j) => { const r = Math.min(R, j, n - 1 - j); let t = 0; for (let k = j - r; k <= j + r; k++) t += raw[k]; return t / (2 * r + 1); });
      wallYs.set(w, Y);
      return Y;
    };
    const mesh = (pos, col, idx, mat, uv = null, asPainted = false) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      if (col) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      if (col && asPainted) (g.attributes.color.userData ||= {}).pastel = true;      // (src/world/pastel.js leaves these colours)
      if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, mat);
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m); laid.push(m);
      return m;
    };
    const flat = (order) => new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -order, polygonOffsetUnits: -order });
    const quad = (pos, col, idx, pts, c) => { const o = pos.length / 3; for (const q of pts) { pos.push(q[0], q[1], q[2]); if (col) col.push(c.r, c.g, c.b); } idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); };

    // ---- the grass's blades beside the track, multiplied over the photo as far as its grass goes (fading out to its far side)
    {
      const pos = [], fade = [], idx = [];
      const kerbW = { 1: new Float32Array(N), '-1': new Float32Array(N) };
      for (const k of DRESS.kerbs) for (let j = 0; j <= k.n; j++) kerbW[k.s][(k.a + j) % N] = k.w;
      for (const s of [1, -1]) {
        const V = s === 1 ? DRESS.vergeL : DRESS.vergeR;
        let open = false, o = 0;
        for (let i = 0; i <= N; i++) {
          const k = i % N, v = V[k];
          if (!(v > 0)) { open = false; continue; }
          const d0 = HW[k] + (kerbW[s][k] ? kerbW[s][k] - 0.05 : LINE_OUT - 0.01), d1 = HW[k] + v, mid = d0 + (d1 - d0) * 0.6;
          const n0 = pos.length / 3;
          for (const [d, f] of [[d0, 1], [mid, 1], [d1, 0]]) { const [x, z] = at(k, s * d); pos.push(x, h(x, z) + 0.03, z); fade.push(f); }
          if (open) idx.push(o, o + 1, n0, n0, o + 1, n0 + 1, o + 1, o + 2, n0 + 1, n0 + 1, o + 2, n0 + 2);
          open = true; o = n0;
          if ((i & 63) === 63 && jobs.late()) yield;
        }
      }
      if (idx.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setAttribute('aFade', new THREE.Float32BufferAttribute(fade, 1));
        g.setIndex(idx);
        const m = new THREE.Mesh(g, bladesMaterial());
        m.matrixAutoUpdate = false; m.renderOrder = 1;
        group.add(m); laid.push(m);
      }
    }
    yield;
    // ---- the white edge lines, laid on the photo's own (Martin 5 Dec 2026: "make the your side painted white lines follow
    // the white lines that are visible from looking above"): the lap's edge is the inner side of the photo's line, read
    // off it as one smooth curve (tools/race/build-audru.py), and the line covers it from there out, 20 cm; none across
    // a link road's mouth
    {
      const pos = [], col = [], idx = [];
      const cl = new THREE.Color(LINE);
      const y = (q) => [q[0], h(q[0], q[1]) + 0.03, q[1]];
      // (beside the pit wall's straight end the right line runs straight, as the wall and the edge glow do: race.js,
      // tools/race/audru-pitend.py; Martin 6 Dec 2026, "also the white line could use some better trajectory")
      const [sa, sb] = STRAIGHT_R, along = [0];
      for (let i = sa + 1; i <= sb; i++) along.push(along[along.length - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
      const lineAt = (i, s, out) => {
        if (s === 1 || i < sa || i > sb) return at(i, s * (HW[i] + out));
        const A = at(sa, -(HW[sa] + out)), B = at(sb, -(HW[sb] + out)), f = along[i - sa] / along[sb - sa];
        return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f];
      };
      // (none under a kerb either: the kerb's foot slopes up from the track's edge over it)
      const under = { 1: new Uint8Array(N), '-1': new Uint8Array(N) };
      for (const k of DRESS.kerbs) for (let j = 0; j < k.n; j++) under[k.s][(k.a + j) % N] = 1;
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          const j = (i + 1) % N;
          if (O[i] || O[j] || under[s][i]) continue;
          quad(pos, col, idx, [y(lineAt(i, s, -LINE_IN)), y(lineAt(i, s, LINE_OUT)), y(lineAt(j, s, -LINE_IN)), y(lineAt(j, s, LINE_OUT))], cl);
        }
        if (jobs.late()) yield;
      }
      mesh(pos, col, idx, flat(4));
    }
    // ---- the kerbs: the Estonian flag's bands as the photo shows them (Martin 7 Dec 2026: "btw the kerbs have the estonian
    // flag theme in the audru circuit"): white, black and blue, each about 2.4 m, in the order and from the place each kerb's
    // own photo has (`f`, tools/race/audru-kerbflag.py). Each band is six concrete slabs with a rounded top, as his close-up
    // from the track shows them: a low lip at the track's edge rising to a crown past the middle and down a little to the
    // grass, and a dark joint between slabs (the joints and the slabs' rounded ends are in the rib picture, the crown in
    // the shape). 7.5 cm at the crown: the worn line and the tyre marks still lie over it (src/world/prn/audruline.js).
    {
      const pos = [], col = [], idx = [], uv = [], wear = [];
      const FLAGC = [new THREE.Color(WHITE), new THREE.Color(BLACK), new THREE.Color(BLUE)];
      let seed = 31;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      // (how near a place on a kerb is to its corner's apex, 0..1: the lap's bend there against the sharpest of that kerb)
      const bend = (i) => { const a = P[wrap(i - 2)], b = P[wrap(i)], c = P[wrap(i + 2)]; return Math.abs(Math.atan2((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0]), (c[0] - b[0]) * (b[0] - a[0]) + (c[1] - b[1]) * (b[1] - a[1]))); };
      for (const k of DRESS.kerbs) {
        const bs = []; for (let j = -2; j <= k.n + 2; j++) bs.push(bend(k.a + j));
        const sm = bs.map((_, j) => { let t = 0, n = 0; for (let q = Math.max(0, j - 3); q <= Math.min(bs.length - 1, j + 3); q++) { t += bs[q]; n++; } return t / n; });
        const top = Math.max(...sm) || 1;
        const apexAt = (f) => { const j = Math.min(sm.length - 1, Math.max(0, Math.round(f) + 2)); return Math.pow(sm[j] / top, 1.5); };
        // the kerb's own length along its middle (on a bend's outside longer than the lap's 2 m a point), every 10 cm of lap
        const F = [], A = [];
        for (let f = 0, last = null; f <= k.n + 1e-6; f += 0.05) {
          const q = atF(k.a + Math.floor(f), f - Math.floor(f), k.w / 2, k.s);
          A.push(last ? A[A.length - 1] + Math.hypot(q[0] - last[0], q[1] - last[1]) : 0); F.push(f); last = q;
        }
        const L = A[A.length - 1];
        const fAt = (t) => { let lo = 0, hi = A.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (A[m] <= t) lo = m; else hi = m; } return F[lo] + (F[hi] - F[lo]) * ((t - A[lo]) / ((A[hi] - A[lo]) || 1)); };
        const [band, off, order] = k.f || [2.42, 0, 0];
        const slab = band / KERB_SLABS, step = slab * 2;          // (a row of the shape every second joint)
        // the rows: every second joint, and both ends
        const ts = [0];
        for (let j = Math.ceil(off / step + 1e-6); j * step - off < L - 0.05; j++) if (j * step - off > 0.05) ts.push(j * step - off);
        ts.push(L);
        for (let r = 0; r + 1 < ts.length; r++) {
          const t0 = ts[r], t1 = ts[r + 1], bi = Math.floor(((t0 + t1) / 2 + off) / band) % 3;
          const c = FLAGC[order ? [0, 2, 1][bi] : bi].clone().multiplyScalar(0.9 + rnd() * 0.14);   // (each pair of slabs worn its own way)
          const o = pos.length / 3;
          for (const t of [t0, t1]) {
            const f = fAt(t), i = k.a + Math.min(k.n - 1, Math.floor(f)), fr = f - (i - k.a), w = apexAt(f), v = (t + off) / slab;
            for (const [u, y, face] of KERB_SHAPE) {
              const q = atF(i, fr, -0.02 + u * (k.w + 0.02), k.s);
              pos.push(q[0], h(q[0], q[1]) + y, q[1]);
              const sh = face ? 0.8 : 1; col.push(c.r * sh, c.g * sh, c.b * sh);
              uv.push(u, v); wear.push(w);
            }
          }
          const S = KERB_SHAPE.length;
          // (wound to face up on either side of the track: a face seen from behind gets its light from below)
          for (let j = 0; j + 1 < S; j++) if (KERB_SHAPE[j][3] !== 1) {
            if (k.s < 0) idx.push(o + j, o + j + 1, o + S + j, o + S + j, o + j + 1, o + S + j + 1);
            else idx.push(o + j, o + S + j, o + j + 1, o + S + j, o + S + j + 1, o + j + 1);
          }
        }
        if (jobs.late()) yield;
      }
      const km = flat(4);         // (as before: over the edge line where its lip lies on it)
      km.map = ribTex();
      wornKerbs(km);
      if (idx.length) {
        const g = mesh(pos, col, idx, km, uv, true).geometry;
        g.setAttribute('wear', new THREE.Float32BufferAttribute(wear, 1));
        // (the crown's light kept near the flat ground's: a low sun on a slope that faces it lit the kerb twice as bright,
        // washed out to plain white with its dirt gone; the shape shows in the light still, a third of it)
        const nr = g.attributes.normal.array;
        for (let j = 0; j < nr.length; j += 3) { const x = nr[j] * 0.35, y = Math.abs(nr[j + 1]) * 0.35 + 0.65, z = nr[j + 2] * 0.35, l = Math.hypot(x, y, z); nr[j] = x / l; nr[j + 1] = y / l; nr[j + 2] = z / l; }
      }
    }
    yield;
    // ---- upright things in one mesh of plain colours: the pit wall, the belt barriers, the steel rail, the gantry, the flag poles
    {
      const pos = [], col = [], idx = [];
      const box = (x, y0, z, hx, hy, hz, yaw, c) => {      // a box from y0 up by hy, hx along its yaw, hz across
        const cs = Math.cos(yaw), sn = Math.sin(yaw), o = pos.length / 3;
        for (const [a, b, e] of [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]) { pos.push(x + a * hx * cs + e * hz * sn, y0 + b * hy, z - a * hx * sn + e * hz * cs); col.push(c.r, c.g, c.b); }
        for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
      };
      // a bar of square section t from one point in space to another (the gantry's lattice)
      const bar = (a, b, t, c) => {
        const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), u = new THREE.Vector3(0, 1, 0);
        if (Math.abs(d.clone().normalize().y) > 0.9) u.set(1, 0, 0);
        const s1 = new THREE.Vector3().crossVectors(d, u).normalize().multiplyScalar(t / 2), s2 = new THREE.Vector3().crossVectors(d, s1).normalize().multiplyScalar(t / 2), o = pos.length / 3;
        for (const e of [a, b]) for (const [p1, p2] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(e[0] + s1.x * p1 + s2.x * p2, e[1] + s1.y * p1 + s2.y * p2, e[2] + s1.z * p1 + s2.z * p2); col.push(c.r, c.g, c.b); }
        for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
      };
      const side = new THREE.Color(CONCRETE), white = new THREE.Color(WALL_WHITE), topc = new THREE.Color(CONCRETE_TOP), steel = new THREE.Color(STEEL), post = new THREE.Color(POST), gan = new THREE.Color(GANTRY);
      const belt = new THREE.Color(BELT), beltTop = new THREE.Color(BELT_TOP), red = new THREE.Color(RED);
      const adBlack = new THREE.Color(ADBLACK);
      let wi = 0;
      for (const w of WALLS) {
        wi++;
        if (w.k === 't' || fine) continue;
        const T = w.k === 'p' ? PIT_T : BELT_T, Y = wallY(w);
        // (the belts in lengths of about 20 m, each a touch lighter or darker than the next: Martin 9 Dec 17:13 "add slight
        // difference in coloring toning every 20m or so"; the step falls on a joint between stretches)
        let wd = 0, sec = 0, secEnd = SEC_LEN(wi, 0);
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          while (wd >= secEnd) secEnd += SEC_LEN(wi, ++sec);
          wd += len;
          if (len > 6 || len < 0.01) continue;
          const ya = Y[j], yb = Y[j + 1];
          if (w.k === 'g') {
            // (every steel rail round the circuit since Martin 9 Dec 15:10: "replacing them with the new design of the metal
            // barriers"; the pit exit's low single beam too)
            // the newer steel barriers (the rail by the angle, its feed, the fast left-hander's): two W-beams one over
            // the other, bright galvanised, on posts with spacer blocks (Martin 9 Dec 14:52, two onboard stills: "increase
            // the detail and look of the metal barrier"); each fold its own face, lit by how it leans
            const s = (w.side ||= railSide(w.pts)), ux = dx / len, uz = dz / len, nx = -uz * s, nz = ux * s, yaw = Math.atan2(-dz, dx);
            const at = (q, yy, d, y) => [q[0] + nx * d, yy + y, q[1] + nz * d];
            const tone = 0.96 + ((j * 7919) % 9) / 100;            // (panels a shade apart)
            const shade = (c) => new THREE.Color(c).multiplyScalar(tone);
            const lite = shade(RAIL_LITE), dark = shade(RAIL_DARK), mid = shade(STEEL);
            for (const y0 of RAIL_BEAMS) {
              for (let k = 0; k + 1 < W_BEAM.length; k++) {
                const [y1, d1] = W_BEAM[k], [y2, d2] = W_BEAM[k + 1];
                quad(pos, col, idx, [at(a, ya, d1, y0 + y1), at(b, yb, d1, y0 + y1), at(a, ya, d2, y0 + y2), at(b, yb, d2, y0 + y2)], d2 > d1 ? dark : d2 < d1 ? lite : mid);
              }
              box(a[0] + nx * 0.075, ya + y0 + 0.07, a[1] + nz * 0.075, 0.045, 0.17, 0.05, yaw, post);
            }
            box(a[0] - nx * 0.01, ya - 0.1, a[1] - nz * 0.01, 0.05, RAIL_BEAMS[1] + 0.42, 0.04, yaw, post);
            if (j === w.pts.length - 2) box(b[0] - nx * 0.01, yb - 0.1, b[1] - nz * 0.01, 0.05, RAIL_BEAMS[1] + 0.42, 0.04, yaw, post);
            continue;
          }
          if (w.k === 'r') {
            // the steel rail: three rails on posts; its last 2 m at the gantry's end red and white
            const last = j >= w.pts.length - 2 || j === 0;
            [[0.12, 0.3], [0.36, 0.54], [0.6, RAIL_H]].forEach(([y0, y1], n) => quad(pos, col, idx, [[a[0], ya + y0, a[1]], [b[0], yb + y0, b[1]], [a[0], ya + y1, a[1]], [b[0], yb + y1, b[1]]], last ? (n % 2 ? white : red) : steel));
            box(a[0], ya, a[1], 0.05, RAIL_H + 0.04, 0.05, 0, post);
            continue;
          }
          const nx = -dz / len * T / 2, nz = dx / len * T / 2;
          // (down into the ground: the ground drawn wobbles under the evened line)
          const al = [a[0] + nx, ya - 0.4, a[1] + nz], ar = [a[0] - nx, ya - 0.4, a[1] - nz], bl = [b[0] + nx, yb - 0.4, b[1] + nz], br = [b[0] - nx, yb - 0.4, b[1] - nz];
          const up = (q, yy) => [q[0], yy + w.h, q[2]];
          if (w.k === 'b') {
            // a belt barrier: black conveyor belt a metre high, a post behind it every other stretch
            // (Martin 9 Dec 15:09: "aweflly deep black ... some unevenness so the light plays ... a bit more faded black";
            // 16:57: "make the transitions horizontal between colors, like they would be put together from lines of the
            // planking"): each face in rows of planking a plank high, each row its own faded shade and its own slight
            // lean (its edges pressed in, only inward, so a banner over the face stays clear), the same all along the
            // wall; behind the Anderson's banners full black again (16:57 "make it again full black in the middle of the
            // andersons logos": the gaps between the logos)
            const rows = Math.max(3, Math.round((w.h + 0.4) / PLANK_H)), inAd = w.ad && j >= w.adJ[0] && j < w.adJ[1];
            for (const e of [1, -1]) {
              const ex = e * nx / (T / 2), ez = e * nz / (T / 2);
              // (the foot and the top edge true: they meet the ground and the top)
              const pt = (q, yy, r) => { const d = r === 0 || r === rows ? 0 : -beltDent(wi, r, e) * 1.4; return [q[0] + ex * (T / 2 + d), yy - 0.4 + (w.h + 0.4) * r / rows, q[1] + ez * (T / 2 + d)]; };
              for (let r = 0; r < rows; r++) {
                const c = inAd ? adBlack : belt.clone().multiplyScalar((0.78 + beltDent(wi, r + 11, e) * 17) * secTone(wi, sec));
                const q4 = [pt(a, ya, r), pt(b, yb, r), pt(a, ya, r + 1), pt(b, yb, r + 1)];
                quad(pos, col, idx, e > 0 ? q4 : [q4[1], q4[0], q4[3], q4[2]], c);
              }
            }
            quad(pos, col, idx, [up(al, ya), up(bl, yb), up(ar, ya), up(br, yb)], inAd ? adBlack : beltTop.clone().multiplyScalar(secTone(wi, sec)));
            if (j % 2 === 0) box(a[0], ya, a[1], 0.06, w.h + 0.08, 0.06, 0, post);
            continue;
          }
          // (the pit wall: which face looks at the track is painted white, raw concrete toward the pits)
          let bd = 1e9, tx = 0, tz = 0;
          for (let q = 0; q < N; q += 2) { const d = (P[q][0] - a[0]) ** 2 + (P[q][1] - a[1]) ** 2; if (d < bd) { bd = d; tx = P[q][0] - a[0]; tz = P[q][1] - a[1]; } }
          const tl = Math.hypot(tx, tz) || 1, lt = tx * nx + tz * nz > 0;
          quad(pos, col, idx, [al, bl, up(al, ya), up(bl, yb)], lt ? white : side); quad(pos, col, idx, [br, ar, up(br, yb), up(ar, ya)], lt ? side : white);
          quad(pos, col, idx, [up(al, ya), up(bl, yb), up(ar, ya), up(br, yb)], topc);
          // its footing: a low concrete step along both faces, its top a straight line over the ground's wobble and its
          // outer face steep, so where it meets the ground does not wander
          for (const e of [1, -1]) {
            const fx = e * nx / (T / 2), fz = e * nz / (T / 2);
            const pt = (q, yy, out, up) => [q[0] + fx * (T / 2 + out), yy + up, q[1] + fz * (T / 2 + out)];
            quad(pos, col, idx, [pt(a, ya, 0, FOOT_H), pt(b, yb, 0, FOOT_H), pt(a, ya, FOOT_W, FOOT_H), pt(b, yb, FOOT_W, FOOT_H)], topc);
            quad(pos, col, idx, [pt(a, ya, FOOT_W, FOOT_H), pt(b, yb, FOOT_W, FOOT_H), pt(a, ya, FOOT_W + 0.08, -0.4), pt(b, yb, FOOT_W + 0.08, -0.4)], side);
          }
          // (the catch fence's posts, one every other stretch: up 2.6 m over the wall, the top leaning to the track)
          if (j % 2 === 0) {
            box(a[0], ya + w.h, a[1], 0.05, 2.6, 0.05, 0, post);
            box(a[0] + tx / tl * 0.28, ya + w.h + 2.6, a[1] + tz / tl * 0.28, 0.3, 0.07, 0.04, Math.atan2(-tz, tx), post);
          }
        }
        if (jobs.late()) yield;
      }
      if (fine) yield* fineTrackside(fine, h, wallY);
      // the start gantry: a white lattice beam on two lattice legs, from the grass across from the pits over the track
      // and the pit wall; a dark box of start lights under it over the track's middle (no name on it)
      if (!fine) {
        const [L, R] = FEET, y0 = Math.min(h(L[0], L[1]), h(R[0], R[1])) - 0.1, TOP = 6.4, D = 0.9, HB = 1.0;
        const dx = R[0] - L[0], dz = R[1] - L[1], len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len, vx = -uz, vz = ux;
        const pt = (s, y, e) => [L[0] + ux * s + vx * e * D / 2, y0 + y, L[1] + uz * s + vz * e * D / 2];
        for (const s of [0, len]) {
          for (const e of [-1, 1]) for (const o of [-0.3, 0.3]) bar(pt(s + o, 0, e), pt(s + o, TOP, e), 0.09, gan);
          for (let y = 0.4, n = 0; y < TOP - HB - 0.3; y += 0.75, n++) for (const e of [-1, 1]) bar(pt(s - 0.3, y, e), pt(s + 0.3, y + 0.75, n % 2 ? e : e), 0.05, gan);
        }
        for (const e of [-1, 1]) for (const y of [TOP - HB, TOP]) bar(pt(-0.3, y, e), pt(len + 0.3, y, e), 0.09, gan);
        const bays = Math.max(4, Math.round(len / 1.1));
        for (let n = 0; n < bays; n++) {
          const s0 = len * n / bays, s1 = len * (n + 1) / bays;
          for (const e of [-1, 1]) bar(pt(s0, n % 2 ? TOP : TOP - HB, e), pt(s1, n % 2 ? TOP - HB : TOP, e), 0.05, gan);
          bar(pt(s0, TOP, -1), pt(s0, TOP, 1), 0.05, gan); bar(pt(s0, TOP - HB, -1), pt(s0, TOP - HB, 1), 0.05, gan);
        }
        const yaw = Math.atan2(-uz, ux), mid = at(GANTRY_AT, 0);
        box(mid[0], y0 + TOP - HB - 0.62, mid[1], 1.3, 0.55, 0.14, yaw, new THREE.Color(0x30323a));
      }
      // the flags: eight poles on the grass across from the pits before the line (the photo shows their shadows), each a tall plain banner
      const flag = new THREE.Color(FLAG);
      if (!fine) for (let n = 0; n < 8; n++) {
        const i = wrap(-18 + n * 2), [x, z] = at(i, FAR * (HW[i] + 2.0)), y0 = h(x, z);
        box(x, y0, z, 0.04, 7.5, 0.04, 0, post);
        const yaw = Math.atan2(-NZ[i], NX[i]) + Math.PI / 2;
        box(x + Math.cos(yaw) * 0.5, y0 + 3.3, z - Math.sin(yaw) * 0.5, 0.45, 4.1, 0.015, yaw, flag);
      }
      // the marshal posts: the pads here; huts, roofs, the panels' poles and housings in their own mesh (a car breaks them)
      const kit = hutKit();
      kit.hidden = !!yard;
      postBoxes(POSTS, box, h, kit);
      // (the walls, belts, rails, the gantry and the flags: with the richer look a satin finish that takes the place)
      const m = mesh(pos, col, idx, shineMat({ vertexColors: true, side: THREE.DoubleSide }, 0.55, 1.3));
      m.castShadow = shadows;
      let hm = null;
      if (yard) {                                    // (the preview's: the kit's lists alone, for the parts that fly)
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(kit.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(kit.col, 3));
        hm = { geometry: g };
        for (const m of yield* finePosts(yard, POSTS, h, { shine, shadows, phone })) { group.add(m); laid.push(m); }
      } else {
        hm = mesh(kit.pos, kit.col, kit.idx, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
        hm.castShadow = shadows;
      }
      // (the panels' faces of LEDs: green, yellow before a car stopped on the circuit)
      panels = createPanels(group, POSTS, h, P, HW);
      laidInst.push(panels.mesh);
      huts = createHuts(group, world, POSTS, hm, panels);
    }
    yield;
    // ---- the sponsors' banners and tall boards (src/world/prn/audruads.js): their font and poster first
    while (!audruAdsReady()) yield 'wait';
    {
      const faceTo = (pts) => {        // +1 when a line's left (as it runs) looks at the track
        const m = pts[pts.length >> 1], a = pts[0], b = pts[pts.length - 1];
        let bi = 0, bd = 1e9;
        for (let i = 0; i < N; i += 2) { const d = (P[i][0] - m[0]) ** 2 + (P[i][1] - m[1]) ** 2; if (d < bd) { bd = d; bi = i; } }
        return (P[bi][0] - m[0]) * -(b[1] - a[1]) + (P[bi][1] - m[1]) * (b[0] - a[0]) > 0 ? 1 : -1;
      };
      const ys = (pts) => { const raw = pts.map((q) => h(q[0], q[1])), n = raw.length; return raw.map((_, j) => { const r = Math.min(3, j, n - 1 - j); let t = 0; for (let k = j - r; k <= j + r; k++) t += raw[k]; return t / (2 * r + 1); }); };
      const sets = {};
      const set = (kind) => (sets[kind] ||= bannerSet(kind));
      yield 'frame';                                                   // (Anderson's picture painted with its first strip)
      for (const w of WALLS) {
        if (w.ad) {
          const [j0, j1] = w.adJ;
          const pts = w.pts.slice(j0, j1 + 1);
          set(w.ad).strip(pts, wallY(w).slice(j0, j1 + 1), { lo: 0.12, hi: w.h - 0.06, out: BELT_T / 2 + 0.015, side: faceTo(pts), whole: true });
        }
        if (w.ads) { const pts = w.pts.slice(w.ads[0], w.ads[1] + 1); yield 'frame'; set('linnaring').strip(pts, wallY(w).slice(w.ads[0], w.ads[1] + 1), { lo: 0.18, hi: 1.02, out: 0.23, side: faceTo(pts), whole: true }); }
      }
      const pos = [], col = [], idx = [];
      for (const b of BOARDS) {
        const Y = ys(b.pts), side = faceTo(b.pts);
        if (!fine) boardFaces(pos, col, idx, b.pts, Y, { lo: BOARD_LO, hi: boardHi(b), side });
        if (!sets[b.kind]) yield 'frame';
        set(b.kind).strip(b.pts, Y, { lo: BOARD_LO + 0.1, hi: boardHi(b) - 0.1, out: 0.012, side, ...(b.kind === 'torepoodBanner' ? { centre: true } : { fit: true }) });
      }
      if (idx.length) { const m = mesh(pos, col, idx, shineMat({ vertexColors: true, side: THREE.DoubleSide }, 0.45, 1.3)); m.castShadow = shadows; }
      // the pit wall's last stretch toward the first corner, worn where loose cars touch it (Martin 9 Dec 10:01): its track
      // face from lap point WEAR_FROM on, a few scratches and dents at first and the heavy wear coming in slowly from
      // WEAR_HEAVY to its full by WEAR_FULL (13:31: "feed them in over a longer period"; src/world/prn/audruads.js)
      for (const w of WALLS) {
        if (w.k !== 'p') continue;
        const near = (q) => { let bi = 0, bd = 1e9; for (let i = 0; i < N; i += 2) { const d = (P[i][0] - q[0]) ** 2 + (P[i][1] - q[1]) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
        const lapAt = w.pts.map(near);
        let j0 = w.pts.length - 1;
        while (j0 > 0 && lapAt[j0 - 1] >= WEAR_FROM && lapAt[j0 - 1] < N / 2) j0--;
        const pts = w.pts.slice(j0), Y = wallY(w).slice(j0), laps = lapAt.slice(j0);
        if (pts.length < 2) continue;
        yield 'frame';
        const o = { lo: FOOT_H, hi: w.h, out: PIT_T / 2 + 0.01, side: faceTo(pts) };
        set('pitwearLight').strip(pts, Y, o);
        const sm = (t) => t * t * (3 - 2 * t);
        set('pitwear').strip(pts, Y, { ...o, out: o.out + 0.004, fade: (t) => sm(Math.max(0, Math.min(1, (laps[Math.round(t * (laps.length - 1))] - WEAR_HEAVY) / (WEAR_FULL - WEAR_HEAVY)))) });
      }
      for (const k of Object.keys(sets)) {
        const m = sets[k].mesh();
        if (!m) continue;
        // (the richer look: the banners' vinyl gives back a little of the place, the cars' environment added over
        // their unlit picture)
        if (shine && scene.environment) for (const mt of [m.material].flat()) { mt.envMap = scene.environment; mt.combine = THREE.AddOperation; mt.reflectivity = 0.06; mt.needsUpdate = true; }
        group.add(m); laid.push(m);
        if (m.userData.ad.url) adMeshes.push(m);           // (sponsors only: the wear and LINNARING's own banners are not taps)
        if (k === 'andersons') adSpots = sets[k].spots;
        yield;
      }
    }
    yield;
    // ---- the catch fence's mesh over the pit wall: one see-through sheet
    if (!fine) {
      const pos = [], idx = [];
      for (const w of WALLS) {
        if (w.k !== 'p') continue;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1];
          if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 6) continue;
          const ya = wallY(w)[j] + w.h, yb = wallY(w)[j + 1] + w.h;
          quad(pos, null, idx, [[a[0], ya, a[1]], [b[0], yb, b[1]], [a[0], ya + 2.6, a[1]], [b[0], yb + 2.6, b[1]]], null);
        }
      }
      if (idx.length) { const m = mesh(pos, null, idx, new THREE.MeshBasicMaterial({ color: 0x9aa0aa, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false })); m.receiveShadow = false; m.userData.within = 500; }
    }
    yield;
    // ---- the tyre walls: stacks a tyre apart along each, as high as the lidar found the wall
    if (!fine) {
      const list = [], cols = TYRE.map((c) => new THREE.Color(c));
      let seed = 11;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (const w of WALLS) {
        if (w.k !== 't') continue;
        let carry = 0;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) { carry = 0; continue; }
          for (let d = carry; d < len; d += TYRE_D) { const x = a[0] + dx * d / len, z = a[1] + dz * d / len; list.push([x, h(x, z) - 0.02, z, rnd() * 6.283, w.h / 0.4, cols[(rnd() * cols.length) | 0]]); }
          carry = (carry - len) % TYRE_D; if (carry < 0) carry += TYRE_D;
        }
        if (jobs.late()) yield;
      }
      // (the richer look: rubber with a dull sheen that takes the place, as Rapla's black tyres)
      const mat = shineMat({ vertexColors: true }, 0.5, 1.4);
      for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 420; group.add(im); laidInst.push(im); yield; }
    }
    // ---- orange cones: a row across each link road's mouth, as the photos show them closed off; a car knocks them flying
    // (Martin 6 Dec 2026: "let the cones on the track fly away"): the drag strip's cones (src/race/dragcones.js) at the
    // size of these, three instanced meshes that only move when hit; stood up again when the car is put somewhere
    {
      const spots = [];
      for (const s of [1, -1]) {
        const O = s === 1 ? DRESS.openL : DRESS.openR;
        for (let i = 0; i < N; i++) {
          if (!O[i] || i % 2) continue;
          if (s === PIT_SIDE && (i > N - 150 || i < 110)) continue;        // (the pit straight's own wide tarmac is no mouth)
          const [x, z] = at(i, s * (HW[i] + 0.35));
          if (onRallycross(x, z)) continue;                                 // (the rallycross goes through this mouth: left open)
          if (homeApron(x, z)) continue;                                    // (none by the spawn: Martin 9 Dec 2026)
          if (onGridLane(x, z)) continue;                                   // (the race grid's road open to the main straight: Martin 9 Dec 2026)
          spots.push([x, z, Math.atan2(NX[i], -NZ[i]) + (i % 6) * 0.13]);
        }
      }
      cones = createCones({ group, spots, groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: NEAR, size: CONE_SIZE, color: CONE, footColor: CONE_FOOT, sound });
      for (const m of cones.meshes) m.castShadow = shadows;
    }
    yield;
    // ---- the game's black gantry over the line (Martin 5 Dec 2026: "Also add our black gantry"): the one of the Majoraadi
    // stage and the velodrome, bare (no flame cannons, no neon lines); one tower on the grass across from the pits, in
    // front of the steel rail, the other behind the pit wall
    {
      const far = HW[0] + 1.0, pit = PIT.off + PIT_T / 2 + 0.15;
      const [x, z] = at(0, (FAR * far + PIT_SIDE * pit) / 2);
      const arch = buildArch({ group, world, x, z, tx: -NZ[0], tz: NX[0], half: (far + pit) / 2, clear: ARCH_CLEAR, neon: true, lines: false, lift: gantryLift((far + pit) / 2) });
      yield;
      linnaringGantry(arch, arch.depth);
    }
    yield;
    // ---- the richer look's tall grass (?rich=1, see SHINE at the top), last: the grass waits for its colours
    if (TALL) {
      const kerbW = { 1: new Float32Array(N), '-1': new Float32Array(N) };
      for (const k of DRESS.kerbs) for (let j = 0; j <= k.n; j++) kerbW[k.s][(k.a + j) % N] = k.w;
      // (from just past the edge line, or past a kerb's far side)
      // (none along the pit wall, on either side of it: Martin, 15 Dec 2026, "in audru, remove grass from the sides of the
      // start finish straight barrier"; lap points whose edge on the pits' side is within 10 m of the wall)
      const byWall = new Uint8Array(N);
      for (let i = 0; i < N; i++) {
        const [ex, ez] = at(i, PIT_SIDE * HW[i]);
        for (const w of WALLS) if (w.k === 'p' && !byWall[i]) for (let j = 1; j < w.pts.length; j++) {
          const a = w.pts[j - 1], b = w.pts[j], dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((ex - a[0]) * dx + (ez - a[1]) * dz) / l2));
          if (Math.hypot(a[0] + dx * t - ex, a[1] + dz * t - ez) < 10) { byWall[i] = 1; break; }
        }
        if (jobs.late()) yield;
      }
      const begins = (side, f) => { const k = wrap(Math.round(f)); return side === PIT_SIDE && byWall[k] ? null : kerbW[side][k] ? kerbW[side][k] + 0.1 : LINE_OUT + 0.06; };
      // (Martin, 20 Dec 2026: "the audru grass as a bit light or sharp ... blend in just a touch more ... cheaper too": the
      // blades at the ground's own tone, 1.02 for 1.2, their tips lighter and glowing with the sun behind by 0.6 of the
      // other tracks', a tenth shorter, 8 blades a tuft and 0.6 of the tufts: 0.6 of the triangles)
      // (a job of its own, once the ground is in all round the lap: a blade is asked for its height and for what it stands on once, and the squares
      // that were still coming had it on the coarse far ground, up to 0.35 m off, and on the paddock's tarmac; 29 Dec 2026)
      jobs.add(function* () { yield* tallGrass(group, world, { P, HW, NORM, N }, begins, { phone, thin: 0.6, pic: GRASS_PIC, tone: 1.02, tip: 0.6, blades: 8, tall: 0.9 }); }, 'audru circuit: tall grass', () => { for (let i = 0; i < N; i += 20) if (!world.ready(P[i][0], P[i][1])) return false; return true; });
    }
    done = true;
    // (the squares that came while it was being built: lifted now)
    for (const s of [...rough]) if (s.state === 'ready') settleSoon(s);
  }

  return {
    info: () => ({ built, done, posts: POSTS.length, kerbs: DRESS.kerbs.length, walls: WALLS.length, cones: cones ? cones.meshes[0].count : 0, knocked: cones ? cones.knocked : 0 }),
    // every frame: our car (null while watching somebody) and the others drawn near (src/net/multiplayer.js players())
    cones(car, dt, others) { if (cones) cones.update(car, dt, others && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR ? others() : null); },
    // the marshal posts' flag panels: a car stopped on the circuit gets a yellow before it and a green after
    marshals(car, dt, others) { if (panels && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR) panels.update(car, dt, others); },
    panels: () => panels,
    posts: POSTS,
    // the marshal posts broken by our car running into them (src/world/prn/audrumarshal.js createHuts)
    huts(car, dt, sound) { if (huts) huts.update(car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR ? car : null, dt, sound); },
    hutsInfo: () => huts?.info() ?? null,
    // the sponsors' banners, for their taps; and are the Anderson's ones on screen now (src/adviews.js 'aa')
    adMeshes,
    adSeen: (camera) => !!adSpots && group.visible && anySeen(adSpots, camera),
    // (all of them up again: the car put somewhere, src/main.js place)
    resetCones() { cones?.reset(); },
    line,
    update(car) {
      if (car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR + 600) line.update(car);
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'audru circuit');
    },
  };
}

// one small sheet of noise for the whole circuit: red a fine grain, green soft blotches. Read at sizes and turns that
// never line up, it gives the grass its blades without a tile showing
let noise = null;
function noiseTex() {
  if (noise) return noise;
  const S = 256, px = new Uint8Array(S * S * 4);
  let seed = 5;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // (the blotches: a coarse grid of values, smoothly joined, wrapping)
  const G = 16, grid = new Float32Array(G * G);
  for (let k = 0; k < G * G; k++) grid[k] = rnd();
  const sm = (t) => t * t * (3 - 2 * t);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const k = (y * S + x) * 4, r = rnd();
      px[k] = Math.round(128 + (r < 0.07 ? 96 : r < 0.22 ? -84 : (rnd() - 0.5) * 100));        // light stones, dark pits, the rest in between
      const gx = x / S * G, gy = y / S * G, x0 = Math.floor(gx), y0 = Math.floor(gy), fx = sm(gx - x0), fy = sm(gy - y0);
      const v = (a, b) => grid[((y0 + b) % G) * G + ((x0 + a) % G)];
      px[k + 1] = Math.round(255 * (v(0, 0) * (1 - fx) * (1 - fy) + v(1, 0) * fx * (1 - fy) + v(0, 1) * (1 - fx) * fy + v(1, 1) * fx * fy));
      px[k + 2] = 128; px[k + 3] = 255;
    }
  }
  noise = new THREE.DataTexture(px, S, S, THREE.RGBAFormat);
  noise.wrapS = noise.wrapT = THREE.RepeatWrapping;
  noise.generateMipmaps = true; noise.minFilter = THREE.LinearMipmapLinearFilter; noise.magFilter = THREE.LinearFilter;
  noise.anisotropy = 4;
  noise.needsUpdate = true;
  return noise;
}

// the three readings of the noise at a place on the ground (w, metres): fine, middling, broad
const READ = `
  vec3 audruNoise(vec2 w, float fine) {
    float a = texture2D(uAudruNoise, w * fine).r;
    float b = texture2D(uAudruNoise, mat2(0.8, -0.6, 0.6, 0.8) * w * (fine * 0.283) + 0.37).r;
    float c = texture2D(uAudruNoise, mat2(0.342, 0.94, -0.94, 0.342) * w * 0.0437 + 0.11).g;
    return vec3(a, b, c);
  }`;

// the grass's blades: nothing of its own colour, only light and shade multiplied twice over what is under it (the
// photo's grass with its mowing lines, dry places and sand), fading out with distance and toward the strip's far side
let blades = null;
function bladesMaterial() {
  if (blades) return blades;
  blades = new THREE.ShaderMaterial({
    uniforms: { uAudruNoise: { value: noiseTex() } },
    vertexShader: `
      attribute float aFade;
      varying vec2 vW;
      varying float vK;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vW = position.xz;
        vK = aFade * (1.0 - smoothstep(25.0, 90.0, length(mv.xyz)));
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform sampler2D uAudruNoise;
      varying vec2 vW;
      varying float vK;
      ${READ}
      void main() {
        // (blades: the fine grain drawn out one way, two layers at an angle to each other)
        vec3 n = audruNoise(vec2(vW.x * 3.1, vW.y * 0.9), 1.0);
        float m = audruNoise(vec2(vW.x * 0.7 + vW.y * 0.5, vW.y * 2.3 - vW.x * 0.4), 1.0).x;
        float d = (0.62 + 0.48 * n.x + 0.28 * m) * (0.84 + 0.32 * n.y) * (0.9 + 0.2 * n.z);
        vec3 tint = vec3(0.97, 1.03, 0.95);
        gl_FragColor = vec4(0.5 * mix(vec3(1.0), d * tint, vK), 1.0);
      }`,
    transparent: true, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.SrcColorFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  return blades;
}

// a kerb's slabs along it, one a tile: the dark joint between two, the ends rounded down into it (multiplied with the band's
// colour; Martin's close-up of 7 Dec 2026)
let ribs = null;
// Kerbs that have seen racing, not fresh paint (Martin 6 Dec 2026: "add some texture and realism to the kerbs. first of all
// they should not look pristine and then most likely around the edges and apexes they are a touch more worn"): over the
// painted stripes and ribs, grime in soft blotches everywhere, rubber laid on from the track's side (the cars' inside wheels
// ride its first half metre) and heavier toward the corner's apex (`wear`, 0..1 a vertex), the paint chipped through to
// grey concrete in small flakes, more where it is worn, and a fine grain. All from the circuit's one noise sheet, read at
// the ground's own place: no picture of its own, one shader program as before. (The worn line and the tyre marks lie over
// the kerbs as well: src/world/prn/audruline.js.)
function wornKerbs(m) {
  m.customProgramCacheKey = () => 'audru-kerb-worn';
  m.onBeforeCompile = (sh) => {
    fadeInto(sh, 2);   // (the mirror's fade between rounds, src/reflect.js)
    sh.uniforms.uAudruNoise = { value: noiseTex() };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float wear;\nvarying float vWear;\nvarying vec2 vKerbW;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWear = wear;\nvKerbW = (modelMatrix * vec4(transformed, 1.0)).xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D uAudruNoise;\nvarying float vWear;\nvarying vec2 vKerbW;' + READ)
      .replace('#include <color_fragment>', `#include <color_fragment>
  {
    vec3 n = audruNoise(vKerbW, 0.12);                          // (fine: flakes of 3 cm, middling: 11 cm, broad: metres)
    float blot = texture2D(uAudruNoise, vKerbW * 0.31 + 0.53).g;  // (soft blotches of a few tens of cm)
    float streak = texture2D(uAudruNoise, vec2(vMapUv.x * 0.35, vMapUv.y * 0.009) + 0.21).g;   // (long along the kerb)
    float across = vMapUv.x;                                     // 0 at the track's edge, 1 at the grass
    float ride = 1.0 - smoothstep(0.0, 0.6, across);             // where the wheels run up on it
    float worn = clamp(0.3 * ride + 0.5 * ride * vWear + 0.25 * vWear, 0.0, 1.0);
    // grime everywhere in blotches; rubber where it is worn, in streaks along the kerb
    float grime = 0.18 + 0.5 * smoothstep(0.25, 0.85, blot) + 0.14 * n.z + 0.65 * worn * smoothstep(0.2, 0.75, streak);
    diffuseColor.rgb *= mix(vec3(1.0), vec3(0.36, 0.35, 0.36), clamp(grime, 0.0, 0.85));
    // chips: the paint gone to the concrete in small flakes, more where it is worn
    float chip = smoothstep(0.66 - 0.12 * worn, 0.74 - 0.12 * worn, n.x * 0.6 + n.y * 0.4);
    float lum = dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11));
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.56, 0.55, 0.53) * (0.7 + 0.5 * lum), chip * 0.75);
    diffuseColor.rgb *= 0.9 + 0.2 * n.y;                         // (grain)
    // dust: the grass side's soil thrown and blown onto it, and a film of it all over (lighter than grime: on the black
    // bands it shows grey)
    float dirt = texture2D(uAudruNoise, vKerbW * 0.173 + 0.71).g;
    float dust = (0.16 + 0.4 * smoothstep(0.45, 1.0, across)) * smoothstep(0.15, 0.7, dirt + 0.25 * n.x);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.27, 0.25, 0.21), clamp(dust, 0.0, 0.5));        // (linear: a light soil)
    // (every slab a little its own: laid at another time, washed another way)
    diffuseColor.rgb *= 0.93 + 0.12 * fract(sin(floor(vMapUv.y) * 12.9898) * 43758.5453);
  }`);
  };
}

function ribTex() {
  if (ribs) return ribs;
  const cv = document.createElement('canvas');
  cv.width = 2; cv.height = 32;
  const g = cv.getContext('2d');
  for (let y = 0; y < 32; y++) {
    const e = Math.min(y + 0.5, 31.5 - y) / 32;             // 0 at a joint, 0.5 mid slab
    const v = e < 0.03 ? 70 : e < 0.06 ? 150 : Math.round(255 - 70 * Math.pow(Math.max(0, 1 - (e - 0.06) / 0.16), 2));
    g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(0, y, 2, 1);
  }
  ribs = new THREE.CanvasTexture(cv);
  ribs.colorSpace = THREE.SRGBColorSpace;
  ribs.wrapS = ribs.wrapT = THREE.RepeatWrapping;
  ribs.anisotropy = 4;
  return ribs;
}
