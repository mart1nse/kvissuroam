// What stands round the real Ahvenisto beside its barriers (Martin, 23 Dec 2026, with two in-car recordings of the lap: "try
// to go through all frames and check all the surroundings", then of the 35 things found "do all except for 18 , 23, 33, 34").
// The recordings said what is there and about where; the National Land Survey's air photo of 2026 where exactly. The things
// are Blender's (tools/fin/blender/life.py) and lie in life.js's merged pieces; no picture, name or sponsor of the real
// place is in them. Here are the lists, by metres along the lap and the driver's side, and what of it a car meets:
//  - marshals' places (white tube frames with a mesh box), drums, the timber poles, the high white fences;
//  - tyre walls wrapped in tarpaulin, bales of black tyres, loose ones, a rail's flared ends;
//  - the board walls: the long white one on the last wood's bank, the tall one before the first corner with its boards;
//  - the paddock's gallery, offices and stair tower, the container, the huts, the flagpoles;
//  - stones and pine roots on the banks the road was cut through (the banks' bare earth is in the ground's own photo:
//    tools/fin/ahvenisto-earth.py).
import { AHVENISTO } from '../../race/circuit.js';
import { SURFACE, surfaceArea } from '../data.js';
import { snagsAlong } from '../../cars/snag.js';
import RX from '../../race/ahvrx.json';
import SHAPE from './ahvenisto-shape.json';
import RAILS from './rails.js';
import { GARAGES, TOWER } from './paddock.js';

const P = AHVENISTO.pts, HW = AHVENISTO.hw, N = P.length, { L, R, y: Y } = SHAPE;
const BLUE = 0x47699b, WHITE = 0xe6e7e8, BOX = 0x3f6fa9;
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

// ---- places: m metres along the lap, side -1 left, 1 right, d metres past the tarmac's edge
function at(m, side, d) {
  const s = ((m / 2) % N + N) % N, i = Math.floor(s), j = (i + 1) % N, f = s - i, E = side > 0 ? R : L;
  const mix = (a, b, k) => a[k] + (b[k] - a[k]) * f, ex = mix(E[i], E[j], 0), ez = mix(E[i], E[j], 1);
  let nx = mix(R[i], R[j], 0) - mix(L[i], L[j], 0), nz = mix(R[i], R[j], 1) - mix(L[i], L[j], 1);
  const l = Math.hypot(nx, nz) * side; nx /= l; nz /= l;
  return [ex + nx * d, ez + nz * d, -nx, -nz, Y[i] + (Y[j] - Y[i]) * f];           // (and the way to the track, the road's height)
}
// whether a point beside the lap at m is clear of every other stretch of it: past the bridge's edge there is the other road (Martin,
// 24 Dec 2026: "some tires under the bridge", three loose ones put beside the upper road, lying on the lower one)
function clear(x, z, m, pad = 2.5) {
  const s = m / 2;
  for (let i = 0; i < N; i++) { const d = Math.abs(i - s); if (Math.min(d, N - d) > 12 && (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2 < (HW[i] + pad) ** 2) return false; }
  return true;
}
// a line along the lap that has the track on its right hand, as a unit laid along it looks at the track: on the driver's
// right it runs backwards; ds: the distances past the edge spread along it
function run(m0, m1, side, ds, step = 2) {
  const out = [], n = Math.max(1, Math.round((m1 - m0) / step));
  for (let k = 0; k <= n; k++) {
    const t = (k / n) * (ds.length - 1), a = Math.min(ds.length - 2, Math.floor(t)), d = ds.length < 2 ? ds[0] : ds[a] + (ds[a + 1] - ds[a]) * (t - a);
    const q = at(m0 + (m1 - m0) * k / n, side, d); out.push([q[0], q[1], q[4]]);
  }
  return side > 0 ? out.reverse() : out;
}
// a line cut in bays of one length: [x, z, x, z] a bay, the road's height beside it kept where the line had it
function bays(line, len) {
  const S = [0];
  for (let k = 1; k < line.length; k++) S.push(S[k - 1] + Math.hypot(line[k][0] - line[k - 1][0], line[k][1] - line[k - 1][1]));
  const total = S[S.length - 1], n = Math.max(1, Math.round(total / len)), out = [];
  let k = 0;
  const point = (s) => { while (k + 2 < S.length && S[k + 1] < s) k++; const f = (s - S[k]) / (S[k + 1] - S[k] || 1), a = line[k], b = line[k + 1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] === undefined ? undefined : a[2] + (b[2] - a[2]) * f]; };
  for (let i = 0, a = point(0); i < n; i++) { const b = point(total * (i + 1) / n); out.push([a, b, i]); a = b; }
  return out;
}

// ---- the marshals' places: [m, side, drums beside it] behind the rail on their side (ahvenisto.js `furniture`), or [m, side,
// drums, x, z] where they stand clear of the lap
export const POSTS = [[118, -1, 0, 151.9, 148.5], [390, 1], [399, 1], [668, 1, 0, -33, -17.5], [803, 1], [876, 1, 2], [1000, -1, 1], [1148, -1], [1386, 1], [1525, 1], [1758, 1, 2],
  [1872, -1], [1972, 1], [2172, -1], [2320, -1], [2386, 1]];
// brown timber poles behind the rails: [from m, to m, side, past the edge, how far apart]
const POLES = [[772, 962, 1, 6.6, 36], [1018, 1082, -1, 6.2, 32], [1296, 1500, 1, 6.2, 34], [1596, 1790, 1, 9, 36], [1846, 1902, -1, 8.4, 34], [2112, 2202, -1, 8.4, 36], [2302, 2604, -1, 4.6, 36]];
// tyre walls under tarpaulin, sheets of some 4 m of real folds (`tarpa` to `tarpd`): { line, parts: [metres, colour, sheets] from the line's
// start (or two colours in turn, a sheet each; a 1 more: the last of them stops short of the next one and the dark shows), high: of 1.05 m, rail: the
// rail behind shows over them, taut: lashed tight, the top one line from joint to joint (`tauta` to `tautd`; the ground at their foot:
// tools/fin/ahvenisto-coverfoot.py) }
const TARP = 0x6cb8f0, CHARCOAL = 0x9a9da4, SHEET = 0xffffff;
// (hit, they give and keep the dent: softcovers.js; `?softcovers=0` as hard as they were)
export const SOFT = typeof location === 'undefined' || !/[?&]softcovers=0/.test(location.search);
// (the first corner's outer row, its face: [lap metre, m past the tarmac's edge])
const FIRST_BEND = [[216.5, 10.5], [217, 10.62], [219, 11.45], [221, 12], [223, 12.13], [225, 11.5], [227, 10.63], [229, 9.7], [231, 8.85], [233, 8.2], [235, 7.4], [237, 6.8], [239, 6.2], [241, 5.95], [243, 5.58], [245, 5.3],
  [247, 5.2], [249, 5.05], [251, 4.98], [253, 4.9], [255, 4.88], [258, 4.8]];
export const COVERS = [
  // the first corner, up the hill, as Martin's recording has it frame by frame (26 Dec 2026: "review first right hand corner barrier location on
  // the hill"), the drone model of the place with it: before the bridge nine pieces that come in from the bank to the rail's start ...
  { line: [[148.5, 139.5], [148.7, 146], [149.5, 150.6], [151.07, 156.65], [151.9, 160.86], [153.26, 166.05], [154.25, 170.21], [154.81, 173.41], [155.75, 176.42], [156.38, 178.43], [157.36, 180.97]],
    parts: [[4.2, SHEET, 1], [4.3, TARP, 1], [6.2, SHEET, 2], [2.6, TARP, 1], [2, SHEET, 1], [2.9, TARP, 1], [5.1, SHEET, 1, 1], [4.8, SHEET, 1], [8.1, TARP, 2], [2.1, SHEET, 1]], taut: true },
  { line: run(704, 744, 1, [3.1, 3.1]), turn: [TARP, SHEET] },
  { line: run(940, 1012, -1, [4.6, 4.3, 3.9, 3.1]), turn: [SHEET, TARP] },
  { line: run(1056, 1064, 1, [5.6, 4.8]), turn: [SHEET, TARP], rub: 0.5 },      // (inside the bend, where leaning on it wins nothing: half the speed taken)
  // the left-hander after the bridge as Martin's four pictures from the car have it (26 Dec 2026: "the barriers in this corner are a bit
  // different from the incar"): where the outer rail begins, sheets hung on before it, dark, blue, dark, blue, to stacks of blue tyres
  { line: run(1270.4, 1290.6, 1, [6, 4.7, 4.1, 3.6, 3]), parts: [[4.1, CHARCOAL, 1], [6.8, TARP, 2], [5.4, CHARCOAL, 1], [4.7, TARP, 1]], rail: true, tyres: true },
  // then a gap where a path goes up the bank, and the low white and blue row at its foot, behind the sand
  { line: [[-484.6, 213], [-485.6, 209.5], [-486.6, 206], [-488.2, 201], [-489.4, 195.5], [-490.6, 191.5], [-493.3, 185.5], [-495.3, 181.5]],
    parts: [[3.3, SHEET, 1], [3.6, TARP, 1], [4, SHEET, 1], [6, TARP, 2], [4, SHEET, 1], [6, TARP, 2], [4, SHEET, 1]], high: 0.8, rub: 0.5 },
  // ... and round the first corner's outside, from the rail past the bridge to the rail at the bank's foot
  { line: FIRST_BEND.map(([m, d]) => at(m, -1, d + 0.45).slice(0, 2)),
    parts: [[5, SHEET, 1], [6.5, TARP, 2], [6.1, SHEET, 2], [6.1, TARP, 2], [4.6, SHEET, 1, 1], [2.1, SHEET, 1], [6, TARP, 2], [5.5, SHEET, 1], [7.3, TARP, 2], [4.5, SHEET, 1]],
    taut: true, rub: 2 },      // (the ground before it is free, ahvrelax.js: it takes more speed than the others, or it is the quickest brake; tools/soft-wall-test.mjs)
];
// their sheets, each [from, to, colour, whether it stops short of the next one]: the parts drawn to the line's own length
export const sheets = COVERS.map(({ line, parts, turn }) => {
  if (turn) return bays(line, 4).map(([a, b, i]) => [a, b, turn[i % 2]]);
  const S = [0]; for (let k = 1; k < line.length; k++) S.push(S[k - 1] + Math.hypot(line[k][0] - line[k - 1][0], line[k][1] - line[k - 1][1]));
  const total = S[S.length - 1], all = parts.reduce((q, p) => q + p[0], 0), out = [];
  const point = (s) => { let k = 0; while (k + 2 < S.length && S[k + 1] < s) k++; const f = (s - S[k]) / (S[k + 1] - S[k]); return [0, 1].map((c) => line[k][c] + (line[k + 1][c] - line[k][c]) * f); };
  let s = 0;
  for (const [m, colour, n, slit] of parts) for (let i = 0; i < n; i++) { const e = s + m / n / all * total; out.push([point(s), point(e), colour, slit && i === n - 1]); s = e; }
  return out;
});
// (their lines a step behind the sheets, as rails: nothing tall grows before them, src/world/hml/plants.js)
export const COVER_RUNS = COVERS.map(({ line }) => ({ pts: line.map(([x, z], k) => { const a = line[Math.max(0, k - 1)], b = line[Math.min(line.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [x + (b[1] - a[1]) / l * 0.75, z - (b[0] - a[0]) / l * 0.75]; }) }));
// the sand outside that corner, from half a metre past the tarmac to the low row's foot: gravel to a wheel, pale in the ground's paint
const SAND = [...[1212, 1218, 1224, 1230, 1236, 1242, 1248, 1254, 1260, 1265].map((m) => at(m, 1, 0.55)), at(1269, 1, 1.6),
  [-475.9, 214.6], [-478.4, 211.8], [-479.7, 208.9], [-482.4, 205.2], [-483.4, 202.1], [-485.6, 198.7], [-486.9, 195.2], [-488.9, 191.6], [-489.9, 188.4], [-491.9, 184.9], [-493.6, 181.2],
  [-492.3, 178.3], [-488.6, 176.6], [-485.2, 174.2], [-479.8, 172.3], [-474.3, 170.1], [-466.8, 168.4], [-459.9, 166.1], [-452.2, 164.9]].map(([x, z]) => [x, z]);
// and the one outside the last bend (Martin, 26 Dec 2026, with an in-car recording and a picture of the game: "ahvenisto last corner outside - looks to be a
// sand runoff? go frame by frame"): it begins on a straight line across where the gate's paved bay ends, lies behind the kerb to the foot of the dark
// wall, the blocks and the rail, leaves a metre and a half of tarmac round the start line and runs on into the rallycross's gravel. The city's map had
// all of it as the paddock's tarmac. A strip of mown grass is left before the rail.
const LAST_RAIL = [[2790, 3.6], [2796, 3.4], [2806, 3.3], [2817, 3.2]];
const lastSand = (kerb, strip) => [[2721.8, kerb], [2740, kerb], [2760, kerb], [2780, kerb], [2793.5, kerb], [2795, strip], [2806, strip], [2811, 0.45], [2817, 0.35],
  ...LAST_RAIL.toReversed(), [2788, 6.2], [2783.9, 7.5], [2779.6, 8.3], [2775, 8.7], [2766.4, 9.3], [2758.4, 9.7], [2750.3, 9.8], [2742, 10.5], [2733.9, 11.9], [2726, 14.1]].map(([m, d]) => at(m, -1, d).slice(0, 2));
// (the wheels' squares are a metre and the tone's dots half of one: under the kerb both are sand too, or a pale paved rim shows behind it; to a wheel
// kerb and tarmac answer by their own edges)
const LAST_SAND = lastSand(0.55, 1.5), LAST_UNDER = lastSand(0.1, 1.0);
const LAST_GRASS = [...LAST_RAIL, [2817, 4.5], [2806, 4.6], [2796, 4.7], [2792, 4.8], [2788, 6.2]].map(([m, d]) => at(m, -1, d).slice(0, 2));
// (grass and weeds along the kerb's outer edge: weeds.js)
export const KERB_BACK = Array.from({ length: 33 }, (_, k) => at(2724 + k * 2.1, -1, 1.12));
// what cars have drawn into it: pairs of wheel tracks that leave the road and come back, or run on along it, as the recording's (into the
// rallycross's own piece of tracks, which begins where this sand ends)
export function lastSandTracks(marks, F) {
  for (const [m0, m1, d0, deep, d1] of [[2724, 2768, 1.6, 5.2, 2.2], [2728, 2786, 2.6, 7.4, 2.0], [2738, 2794, 1.5, 3.2, 2.1], [2746, 2812, 2.4, 4.6, 0.9], [2722.6, 2747, 7.5, 9.2, 6.4], [2760, 2790, 5.4, 6.4, 3.4]]) {
    for (const q of [-0.75, 0.75]) {
      const pts = [];
      for (let m = m0; m <= m1; m += 1.5) { const u = (m - m0) / (m1 - m0), w = Math.sin(Math.PI * u) ** 1.3, d = (d0 + (d1 - d0) * u) * (1 - w) + deep * w + q; if (d > 1.15 || m > 2796) pts.push(at(m, -1, Math.max(d, 0.6))); }
      if (pts.length > 2) marks.ribbon(pts, 0.24 + 0.1 * hash(m0, q), F, 2);
    }
  }
}
const BALES = [[160.6, 159], [163.8, 165.8], [157.8, 152.4], [9.3, 43.6]], LOOSE = [[1134, -1, 4.6], [1147, -1, 6.4]];
// the long white board wall on the bank, and the tall wall before the first corner on the edge of the access road's tunnel
const BOARDS = run(2200, 2620, -1, [6, 10, 15.4, 14, 8.6, 7.6, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5]);
const ADWALL = run(160.5, 187, -1, [2.4, 1.75, 1.6, 1.65, 1.75]);
// the high white mesh fences: [line, how high, on the road's own height (over the bridge)]
const FENCES = [
  [run(1092, 1130, -1, [0.62, 0.62]), 4.6, true], [run(1090, 1128, 1, [0.62, 0.62]), 4.6, true],
  [run(481, 590, 1, [1.42, 1.42]), 4.6, false], [run(136, 159, -1, [10.9, 9.2, 7.7, 5.9, 4.3, 3.1]), 3.2, false], [run(188, 205, -1, [1.9, 2.2, 2.8, 4, 5.7]), 3.2, false],
];
const CHAIN = run(1528, 1612, 1, [16, 15.5, 16]);
// the last bend's low dark walls carry a white pipe railing (ahvenisto-rails.json `paint`)
const LOWWALLS = RAILS.runs.filter((r) => r.paint === 'dark').map((r) => r.pts);
const FLAGPOLES = [[66.5, 31.5], [69.4, 34.2], [72.4, 36.8], [75.4, 39.3], [78.5, 41.8], [81.6, 44.2]];
// single things: [unit, x, z, the way it looks (x, z), first colour, half its length and depth for a car]
const toLap = (x, z) => { let bi = 0, bd = 1e9; for (let i = 0; i < N; i++) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return [P[bi][0] - x, P[bi][1] - z]; };
const SINGLE = [
  ['container', -303, 238, toLap(-303, 238), BOX, 3.05, 1.25], ['container', -66, -52.5, [-0.12, 1], WHITE, 3.05, 1.25],
  ['hut', -132.8, -17.8, toLap(-132.8, -17.8), 0, 1.55, 1.2],
  ['whiteboard', 25.2, 140.4, [-1, 0.1], 0, 2.5, 0.12], ['offices', 18.6, 45.6, [-1, 0.06], 0, 4.7, 2.5], ['tyrebale', ...BALES[0], [0, 1], 0, 0.95, 0.95], ['tyrebale', ...BALES[1], [0.4, 1], 0, 0.95, 0.95],
  ['tyrebale', ...BALES[2], [0.8, 1], 0, 0.95, 0.95], ['tyrebale', ...BALES[3], [1, 0.3], 0, 0.95, 0.95],
  // (a pale stump past the low row's end)
  ['barrel', -495.9, 180.2, [1, 0], 0xd9d6cd, 0.2, 0.2, { s: 0.62, high: 1.5 }],
  // (the blue tub and drum behind the rail where the lower road comes out from under the bridge)
  ...[['skip', 1938, 3.3, BOX, 1.05, 0.7], ['barrel', 1933.5, 3.5, BLUE, 0.3, 0.3]].map(([name, m, d, c, hx, hz]) => { const q = at(m, -1, d); return [name, q[0], q[1], [q[2], q[3]], c, hx, hz]; }),
];
// a rail's flared end where it starts by the road: [m, side]
const FLARES = [[748, 1], [896, 1], [1066, 1], [2545, 1], [1130, -1], [1942, -1], [2205, -1]];

// what lies on the cuts: [from m, to m, side, from and to past the edge, units, how many]
const STONES = [[1090, 1212, 1, 7.5, 12.5, ['screea', 'screeb', 'screea'], 34], [1532, 1612, 1, 7, 12.5, ['screea', 'screeb'], 18], [1645, 1760, 1, 7, 13, ['screec'], 15],
  [1980, 2072, 1, 5.5, 12, ['screec', 'screeb'], 18], [2076, 2132, 1, 3.5, 8, ['screeb'], 7], [2230, 2266, 1, 7, 12, ['screea', 'screeb'], 9], [2354, 2392, 1, 7, 12, ['screea', 'screeb'], 9],
  [302, 388, -1, 6.5, 11, ['screec'], 8], [402, 482, -1, 9, 15, ['screec', 'screeb'], 10],
  // (at the dark wall's foot behind the last bend, thickest near its end)
  [2732, 2778, -1, 7.7, 8.7, ['screeb', 'screec'], 5], [2764, 2776, -1, 7.2, 8.4, ['screec', 'screeb'], 4]];
const ROOTS = [[982, 1014, 1, 11.4, 5], [1100, 1200, 1, 13.4, 7], [1984, 2066, 1, 12.6, 6], [1660, 1750, 1, 13, 4]];

// the boards by the track, their faces in ahvenisto.js's one picture: [m, side, past the edge, over the ground, cell]
export const CELLS = { 100: 0, 50: 1, ENTRY: 2 };
const SIGNS = [[40, 1, 0.72, 1.18, 100, false], [2546, -1, 3.0, 1.0, 50, true], [384, 1, 3.1, 1.0, 'ENTRY', true]];

// ---- before the map squares: the trees that are not there, the bridge's and the tunnel's own thin railings left out
export function seenWorld(world) {
  for (const [outer, under] of [[SAND, SAND], [LAST_SAND, LAST_UNDER]]) {
    surfaceArea(under, SURFACE.GRAVEL);
    // (half a blue under the road's red first, as rallycross.js: where the two meet neither was whole, and a rim of the photo's pale concrete showed)
    if (world.vectors) { (world.vectors.overPaint ||= []).push({ outer: under, cover: 'rgb(0,0,128)', op: 'lighten' }, { outer, cover: '#00f' }); (world.vectors.toneOver ||= []).push({ outer: under, tone: 'rgb(220,134,0)' }); }
  }
  surfaceArea(LAST_GRASS, SURFACE.GRASS);
  if (world.vectors) world.vectors.overPaint.push({ outer: LAST_GRASS, cover: '#000' });
  for (const d of world.decks) if (d.name === 'Ahvenisto' || d.name === 'Ahvenisto tunnel') d.nr = 1;
  // (between the first corner and the hall the photo has grass and a few bushes; and no trunk stands in a wall or a hut)
  const boxes = seenSolids().map((b) => ({ ...b, c: Math.cos(b.yaw), s: Math.sin(b.yaw) }));
  const lawn = [[146, 122], [157, 122], [161, 138], [180, 169], [177, 180], [172, 190], [160, 190], [150, 165]];
  const inside = (x, z) => { let c = false; for (let i = 0, j = lawn.length - 1; i < lawn.length; j = i++) { const a = lawn[i], b = lawn[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  world.addClearing({ x0: -480, z0: -80, x1: 200, z1: 420, test: (x, z) => x > -480 && x < 200 && z > -80 && z < 420 && (inside(x, z) || boxes.some((b) => { const dx = x - b.x, dz = z - b.z; return Math.abs(dx * b.c - dz * b.s) < b.hx + 0.9 && Math.abs(dx * b.s + dz * b.c) < b.hz + 0.9; })) });
}

// ---- how much of a car's speed the lap's rails and walls take while it leans on them (src/cars/physics.js wallScrub; Helsinki Thunder's own figure,
// hel/thunderplan.js SCRUB). Martin, 26 Dec 2026: "do cheating and edge case and innovative approaches checks for ahvenisto": the steel rail on the outside
// of a bend steered a car round it that hardly braked, with no penalty: 1.3 s quicker at 1,400 to 1,600 m, a third of a second in the
// first bend. With it every such ride found is slower than the road (tools/soft-wall-test.mjs)
// 0.7 until 30 Dec 2026 (he: it "slows down a lot" with hardly any movement of the car): little now, and railSnags below throw whoever rides a rail round
export const SCRUB = 0.2;
// and that much only where riding it could win anything (he, the next day: "leave stickyness only to the places where potential time win and even there use some
// spin animation"; Helsinki Thunder's way): along the outside of the bends whose quickest ride along the wall comes near the road's when it takes only
// SCRUB_LIGHT, [side of the lap (1 right), from m, to m], and of the rallycross's own on its way round. Everywhere else a touch costs hardly more than at any
// other wall. A hard hit throws the car off and round on both (world.wallSwing in src/cars/physics.js). After a change: tools/soft-wall-test.mjs
export const SCRUB_LIGHT = 0.1;
export const OUTER = [[-1, 146, 350], [1, 690, 850], [-1, 935, 1132], [1, 1254, 1620], [-1, 2280, 2480], [1, 2736, 2972]];
export const OUTER_RX = [[1, 40, 66], [1, 196, 230], [-1, 234, 270]];
// The barrier on the right down to the fork (the lap's 480 to 588 m) was one of them until 2 Jan 2027 (Martin: "remove the barrier ride slowing down ribs from this
// right barrier. a small rear slide into it should not impact"): drifters come down it sideways. It has no bumps, and gives to a tail that slides (softwall.js)
const TAIL_SOFT = [[1, 472, 592]];
export const tailAt = (x, z) => !!beside(P, AHVENISTO.length / N, TAIL_SOFT, x, z);
// how far from a course's middle a wall is still that course's (m)
const WALL_REACH = 17;
const beside = (pts, step, zones, x, z) => {
  const N = pts.length, on = (i) => pts[((i % N) + N) % N];
  for (const [side, from, to] of zones) {
    let best = WALL_REACH * WALL_REACH, at = null;
    for (let i = Math.round(from / step); i <= Math.round(to / step); i++) { const p = on(i), d = (p[0] - x) ** 2 + (p[1] - z) ** 2; if (d < best) { best = d; at = i; } }
    if (at === null) continue;
    const a = on(at - 1), b = on(at + 1), p = on(at), dx = b[0] - a[0], dz = b[1] - a[1], along = ((x - p[0]) * dx + (z - p[1]) * dz) / Math.hypot(dx, dz);
    // (past a zone's end is not beside it)
    if (Math.abs(along) < step + 1 && side * ((z - p[1]) * dx - (x - p[0]) * dz) > 0) return [p[0], p[1], dx, dz];
  }
  return null;
};
// (the point of the course whose bend a place stands outside of and the way the lap goes there, null: no such place)
const bendBy = (x, z) => beside(P, AHVENISTO.length / N, OUTER, x, z) || beside(RX.pts, RX.length / RX.pts.length, OUTER_RX, x, z);
export const scrubAt = (x, z) => (bendBy(x, z) ? SCRUB : SCRUB_LIGHT);
// whether cars come at a place of those from the left of whoever looks at it from the road's side out along (nx, nz) (as furnkit.js's units have it: from -u)
export const fromLeft = (x, z, nx, nz) => { const p = bendBy(x, z); return !p || p[2] * nz - p[3] * nx > 0; };
// and the pieces that stand 10 cm out of those rails and walls, on the road's side (src/cars/snag.js): boxes in order along each
export const SNAG_GAP = 12;
export const railSnags = (boxes) => snagsAlong(boxes.flatMap((b) => {
  const p = b.hx > 0.4 && bendBy(b.x, b.z);
  if (!p) return [];
  const nx = Math.sin(b.yaw), nz = Math.cos(b.yaw), s = (p[0] - b.x) * nx + (p[1] - b.z) * nz < 0 ? -1 : 1;
  return [{ ...b, ox: nx * s, oz: nz * s }];
}), SNAG_GAP);
// ---- what a car meets of it (world.addSolids): boxes, hx along, hz across (`cover`: a covered wall's, which gives: softcovers.js)
let solidList = null;
export function seenSolids() {
  if (solidList) return solidList;
  const out = [], along = (a, b, hz) => out.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.03, hz });
  for (const [i, list] of sheets.entries()) {
    for (const [a, b] of list) { along(a, b, 0.42); out[out.length - 1].cover = true; }
    if (COVERS[i].tyres) { const [a, b] = list[list.length - 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; out.push({ x: b[0] + ux * 0.35 + uz * 0.44, z: b[1] + uz * 0.35 - ux * 0.44, yaw: Math.atan2(-uz, ux), hx: 0.33, hz: 0.95, cover: true }); }
  }
  for (const [a, b] of bays(BOARDS, 4)) along(a, b, 0.12);
  for (const [, x, z, [fx, fz], , hx, hz] of SINGLE) out.push({ x, z, yaw: Math.atan2(fx, fz), hx, hz });
  for (const [x, z] of FLAGPOLES) out.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 });
  // (the gallery's posts, one a bay)
  for (const [a, b] of bays(GARAGES.slice(0, 2), 4.377)) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l; out.push({ x: a[0] + nx * 1.28, z: a[1] + nz * 1.28, yaw: Math.atan2(nx, nz), hx: 0.1, hz: 0.1 }); }
  return (solidList = out);
}

// ---- the poles' places: on the map's own ground off every road, not under a roof
function poles(world) {
  const out = [];
  for (const [m0, m1, side, d, gap] of POLES) for (let m = m0 + 3; m <= m1; m += gap) {
    const [x, z] = at(m, side, d + 1.2 * (hash(m, 1) - 0.5));
    if (world.surfaceAt(x, z) === SURFACE.PAVED) continue;
    let near = false;
    for (let i = 0; i < N && !near; i += 2) if ((P[i][0] - x) ** 2 + (P[i][1] - z) ** 2 < (HW[i] + 1.5) ** 2) near = true;
    if (!near) out.push([x, z, hash(m, 2) * 0.6 - 0.3 + Math.atan2(at(m, side, 0)[2], at(m, side, 0)[3])]);
  }
  return out;
}

// ---- the see-through sheets of the high fences' mesh, into the catch fence's piece: quad(a, b, c, d)
export function seenMesh(world, quad) {
  for (const [line, high, deck] of FENCES) for (const [a, b] of bays(line, 4)) {
    const y0 = deck ? a[2] : world.heightAt(a[0], a[1]), y1 = deck ? b[2] : world.heightAt(b[0], b[1]);
    quad([a[0], y0 + 0.1, a[1]], [b[0], y1 + 0.1, b[1]], [b[0], y1 + high - 0.03, b[1]], [a[0], y0 + high - 0.03, a[1]]);
  }
  for (const [a, b] of bays(CHAIN, 4)) { const y0 = world.heightAt(a[0], a[1]), y1 = world.heightAt(b[0], b[1]); quad([a[0], y0, a[1]], [b[0], y1, b[1]], [b[0], y1 + 1.72, b[1]], [a[0], y0 + 1.72, a[1]]); }
}

// ---- the faces of the boards: face(x, y of its foot, z, the way it looks x, z, width, height, kind, which)
export function seenFaces(world, face) {
  for (const [m, side, d, up, text] of SIGNS) {
    const [x, z] = at(m, side, d), [tx, tz] = at(m - 26, side, -3), l = Math.hypot(tx - x, tz - z), fx = (tx - x) / l, fz = (tz - z) / l;
    face(x + fx * 0.014, world.heightAt(x, z) + up, z + fz * 0.014, fx, fz, 1, 1, 'sign', CELLS[text]);
  }
  // the tall wall's boards over its plywood: one or two a bay, dark and white in turns
  for (const [a, b, i] of bays(ADWALL, 4)) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, y = (a[2] + b[2]) / 2 - 0.05, one = i % 3 === 1;
    for (const [c, w] of one ? [[0.5, 3.86]] : [[0.25, 1.92], [0.75, 1.92]]) face(a[0] + ux * l * c - uz * 0.03, y + 2.8, a[1] + uz * l * c + ux * 0.03, -uz, ux, w, one ? 1.8 : 1.5 + 0.5 * hash(i, c), 'advert', (i * 2 + (c > 0.5 ? 1 : 0)) % 6);
  }
}

// covered wall n's units: [name, x, z, yaw, colour, second, y, how it is drawn out, its sheet (-1 the first's end, or past the last)].
// No two sheets folded alike beside each other, an end taken round the last stack; the rail behind in pieces of half a metre, so it can bow
export function coverUnits(world, n) {
  const H = (x, z) => world.heightAt(x, z), out = [], list = sheets[n], { high = 1, rail, tyres, taut } = COVERS[n], last = list.length - 1, a = list[0], b = list[last];
  const turn = ([p, q]) => Math.atan2(-(q[1] - p[1]), q[0] - p[0]);
  for (const [i, [p, q, colour, slit]] of list.entries()) {
    const dx = q[0] - p[0], dz = q[1] - p[1], y0 = H(...p), y1 = H(...q), g = (y1 - y0) / (dx * dx + dz * dz), tip = [g * dx, g * dz], long = (Math.hypot(dx, dz) + 0.04) / 4;
    out.push([slit ? 'tautd' : taut ? ['tauta', 'tautb', 'tautc'][i % 3] : ['tarpa', 'tarpc', 'tarpb', 'tarpd'][(i + n) % 4], p[0], p[1], turn(list[i]), colour, 0, y0, { tip, long, high }, i]);
    if (rail) for (let k = 0; k < 8; k++) out.push(['tarprail', p[0] + dx * k / 8, p[1] + dz * k / 8, turn(list[i]), WHITE, 0, y0 + (y1 - y0) * k / 8, { tip, long: long / 8, high }, i]);
  }
  if (!rail) out.push(['tarpend', a[0][0], a[0][1], turn(a), a[2], 0, H(...a[0]), { high }, -1]);
  if (!tyres) out.push(['tarpend', b[1][0], b[1][1], turn(b) + Math.PI, b[2], 0, H(...b[1]), { high }, last + 1]);
  else out.push(['bluetyres', b[1][0], b[1][1], turn(b), 0xffffff, 0, H(...b[1]), {}, last + 1]);
  return out;
}

// ---- the things themselves: put(unit, x, z, yaw, first colour, second, y, { s, tip }) of life.js
export function* laySeen({ world, put, posts, phone, late }) {
  const H = (x, z) => world.heightAt(x, z), K = phone ? 0.5 : 1;
  const tip = (x, z, d = 1) => [(H(x + d, z) - H(x - d, z)) / (2 * d), (H(x, z + d) - H(x, z - d)) / (2 * d)];
  // a bay from a to b: its u along them, leant along their slope, drawn to their own length by the units' overlap
  const bay = (name, a, b, c1, c2, ya = H(a[0], a[1]), yb = H(b[0], b[1]), more) => { const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz || 1, g = (yb - ya) / l2; put(name, a[0], a[1], Math.atan2(-dz, dx), c1, c2, ya, { tip: [g * dx, g * dz], ...more }); };

  for (const p of posts) {
    const yaw = Math.atan2(p.fx, p.fz), y = H(p.x, p.z);
    put('mframe', p.x, p.z, yaw, 0xffffff, 0, y);
    for (let k = 0; k < (p.drums || 0); k++) { const u = 1.75 + 0.66 * k; put('barrel', p.x + Math.cos(yaw) * u - Math.sin(yaw) * 0.4, p.z - Math.sin(yaw) * u - Math.cos(yaw) * 0.4, k, k % 2 ? WHITE : BLUE); }
  }
  for (const [x, z, yaw] of poles(world)) put('tpole', x, z, yaw, 0xffffff, 0, H(x, z), { tip: [0.02 * (hash(x, z) - 0.5), 0.02 * (hash(z, x) - 0.5)] });
  yield;
  if (!SOFT) for (let n = 0; n < COVERS.length; n++) { for (const [name, x, z, yaw, c1, c2, y, more] of coverUnits(world, n)) put(name, x, z, yaw, c1, c2, y, more); if (late()) yield; }
  for (const [m, side, d] of LOOSE) { const [x, z] = at(m, side, d); if (clear(x, z, m)) put('tyresloose', x, z, m, 0xffffff, 0, H(x, z), { tip: tip(x, z) }); }
  for (const [m, side] of FLARES) {
    const r = RAILS.runs.filter((q) => q.side === side && q.kind === 'rail').map((q) => (side > 0 ? q.pts[0] : q.pts[q.pts.length - 1])), c = at(m, side, 3);
    const q = r.reduce((a, b) => (Math.hypot(a[0] - c[0], a[1] - c[1]) < Math.hypot(b[0] - c[0], b[1] - c[1]) ? a : b)), [, , fx, fz] = at(m, side, 0);
    put('flare', q[0], q[1], Math.atan2(fx, fz), WHITE, BLUE, H(q[0], q[1]));
  }
  yield;
  for (const [a, b, i] of bays(BOARDS, 4)) { bay((i * 7) % 3 ? 'boardsa' : 'boardsb', a, b, 0xffffff, 0, H(a[0], a[1]) - 0.1, H(b[0], b[1]) - 0.1); if (late()) yield; }
  for (const [a, b] of bays(ADWALL, 4)) bay('adwall', a, b, 0xffffff, 0, a[2] - 0.05, b[2] - 0.05);
  for (const [line, high, deck] of FENCES) {
    for (const [a, b] of bays(line, 2)) bay(high > 4 ? 'fencehi' : 'fencelo', a, b, 0xffffff, 0, deck ? a[2] : undefined, deck ? b[2] : undefined);
    if (late()) yield;
  }
  for (const [a, b] of bays(CHAIN, 2)) bay('chainfence', a, b, 0xffffff, 0);
  for (const pts of LOWWALLS) for (const [a, b] of bays(pts, 2)) bay('piperail', a, b, WHITE, 0, H(a[0], a[1]) + 1.06, H(b[0], b[1]) + 1.06);
  for (const [x, z] of FLAGPOLES) put('pole', x, z, 0);
  yield;
  for (const [name, x, z, [fx, fz], c, , , more] of SINGLE) { put(name, x, z, Math.atan2(fx, fz), c || 0xffffff, 0, H(x, z), more); if (late()) yield; }
  // the paddock: the gallery along its house's side to the track, the stair tower at race control's end
  {
    const [a, b] = GARAGES, y = Math.min(H(...a), H(...b));
    for (const [p, q] of bays([a, b], 4.377)) { bay('gallery', p, q, 0xffffff, 0, y, y); if (late()) yield; }
    const [s, e] = TOWER, l = Math.hypot(e[0] - s[0], e[1] - s[1]), ux = (e[0] - s[0]) / l, uz = (e[1] - s[1]) / l;
    const x = s[0] - ux * 2.75 + uz * 2.4, z = s[1] - uz * 2.75 - ux * 2.4; put('scaffold', x, z, Math.atan2(-uz, ux), 0xffffff, 0, H(x, z));
  }
  yield;
  for (const [m, side, d, up, , legs] of SIGNS) if (legs) { const [x, z] = at(m, side, d), [tx, tz] = at(m - 26, side, -3); put('boardlegs', x, z, Math.atan2(tx - x, tz - z), 0xffffff, 0, H(x, z) + up - 0.78); }
  // the banks: stones down them where they are bare, roots at their upper edge
  for (let r = 0; r < STONES.length; r++) {
    const [m0, m1, side, d0, d1, units, n] = STONES[r];
    for (let k = 0; k < n * K; k++) {
      const m = m0 + (m1 - m0) * (k + hash(k, r)) / (n * K), [x, z, fx, fz] = at(m, side, d0 + (d1 - d0) * hash(k, r + 20) ** 1.4), T = tip(x, z, 1.5);
      if (world.surfaceAt(x, z) === SURFACE.PAVED || Math.hypot(...T) > 1.6 || !clear(x, z, m)) continue;
      put(units[k % units.length], x, z, Math.atan2(fx, fz) + (hash(k, r + 40) - 0.5) * 0.8, 0xffffff, 0, H(x, z) - 0.02, { s: 0.75 + 0.6 * hash(k, r + 60), on: H });
      if (late()) yield;
    }
  }
  yield;
  if (!phone) for (const [m0, m1, side, d, n] of ROOTS) for (let k = 0; k < n; k++) {
    const m = m0 + (m1 - m0) * (k + 0.8 * hash(k, m0)) / n, [x, z, fx, fz] = at(m, side, d);
    if (clear(x, z, m)) put('roots', x, z, Math.atan2(fx, fz), 0xffffff, 0, H(x, z), { s: 0.9 + 0.4 * hash(k, d), on: H });
  }
}
