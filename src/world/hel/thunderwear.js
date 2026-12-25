// What cars, weather and the city have left on the Helsinki Thunder circuit, and where (Martin, 26 Dec 2026, of a list of street-race details: "do
// 1, 2, 3, 4 in blender of course and just a touch of 4 in some parts of the track"): 1 manhole covers and drain grates, 2 leaves and litter at the
// wall's foot, 3 scrapes and car paint on the wall with splinters under them, 4 old road markings painted over for the race. What each looks like is
// Blender's (tools/hel/thunder/blender/marks.py); src/world/hel/thundermarks.js lays them. By station (2 m) and side as in thunderplan.js, and like that file no three.js.
import { BRIDGES, GAPS, HATCHED, N, ROUND, STANDS, TYRE_ROWS, TYRES, edgeAt, wall } from './thunderplan.js';

// (a figure from 0 to 1 that is a place's own: the same on every page)
export const own = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const smooth = (t) => t * t * (3 - 2 * t);
const noise = (x, seed) => { const i = Math.floor(x), f = smooth(x - i); return own(i, seed) * (1 - f) + own(i + 1, seed) * f; };
const within = (list, side, st, more = 0) => list.some(([sd, a, b]) => sd === side && [st - N, st, st + N].some((s) => s > a - more && s < b + more));
export const across = (st, k) => { const a = edgeAt(1, st), b = edgeAt(-1, st); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; };
export const width = (st) => { const a = edgeAt(1, st), b = edgeAt(-1, st), x = b[0] - a[0], z = b[1] - a[1]; return Math.sqrt(x * x + z * z); };
const wayAt = (st) => { const a = across(st - 0.5, 0.5), b = across(st + 0.5, 0.5), x = b[0] - a[0], z = b[1] - a[1], l = Math.sqrt(x * x + z * z); return [x / l, z / l]; };

// ---- 1: iron in the road, { tile, x, z, rx, rz (its right on the ground), st }. A lid in the middle of each round patch of newer tarmac (that is what the patch is for) and
// one every 30 to 50 m between them, in a lane; small caps of water and gas valves; grates half a metre from the wall, where the gutter is
let IRON = null;
export function iron() {
  if (IRON) return IRON;
  IRON = [];
  const put = (tile, st, k, turn) => { const [x, z] = across(st, k), [fx, fz] = wayAt(st), c = Math.cos(turn), s = Math.sin(turn); IRON.push({ tile, x, z, rx: fx * c - fz * s, rz: fx * s + fz * c, st }); };
  const LIDS = ['lida', 'lidb', 'lidc', 'lidb', 'lida', 'plate'], CAPS = ['capa', 'capb', 'capc', 'capd', 'capb'], LANE = [0.19, 0.34, 0.5, 0.63, 0.8];
  const clear = (st, m) => IRON.every((q) => Math.abs(((q.st - st + N * 1.5) % N) - N / 2) > m);
  ROUND.forEach(([st, k], i) => put(i % 3 ? 'lidb' : 'lida', st, k, own(i, 3) * 6.28));
  for (let i = 0, s = 9; s < N - 4; i++, s += 15 + 11 * own(i, 1)) if (clear(s, 7)) { const t = LIDS[Math.floor(own(i, 2) * LIDS.length)]; put(t, s, LANE[Math.floor(own(i, 4) * LANE.length)] + (own(i, 5) - 0.5) * 0.07, t === 'plate' ? 0 : own(i, 6) * 6.28); }
  for (let i = 0, s = 16; s < N - 4; i++, s += 22 + 30 * own(i, 11)) if (clear(s, 3)) { const k = 0.12 + 0.76 * own(i, 13); for (let j = 0; j < 1 + Math.floor(own(i, 12) * 2.4); j++) put(CAPS[Math.floor(own(i, 14 + j) * CAPS.length)], s + j * (0.35 + 0.3 * own(i, 17 + j)), k + (own(i, 19 + j) - 0.5) * 0.12, own(i, 21 + j) * 6.28); }
  for (const side of [1, -1]) for (let i = 0, s = side > 0 ? 13 : 24; s < N - 4; i++, s += 17 + 9 * own(i, 31 + side)) {
    if (within(GAPS, side, s, 3) || within(HATCHED, side, s, 2)) continue;
    const [x, z, ax, az] = edgeAt(side, s, -0.52), [fx, fz] = wayAt(s);
    IRON.push({ tile: own(i, 33 + side) < 0.72 ? 'grate' : 'grater', x, z, rx: fx, rz: fz, st: s, by: [ax, az] });
  }
  return IRON;
}

// ---- 3: where cars touch the wall, [side, from, to, how much]: the outside of a bend's way out, less at its inside where a wheel is laid against the concrete, and the
// narrow places. Read off the lap's bends: a right hander throws a car at the driver's left wall (side 1), a left hander at the right one
export const RUBBED = [
  [-1, 104, 122, 1], [1, 127.5, 148, 1], [1, 234, 254, 1.4], [-1, 220, 229, 0.8], [-1, 304, 314, 0.8], [1, 290, 304, 0.6], [1, 325, 343, 1], [1, 417, 432, 0.7], [-1, 464, 480, 0.6], [-1, 493, 514, 1.1], [1, 478, 490, 0.7],
  [1, 818.5, 824, 0.7], [-1, 784, 798, 0.9], [-1, 857, 873, 1.1], [1, 840, 852, 0.7], [1, 911, 927, 1], [-1, 888, 901, 0.7], [1, 935, 945, 0.8], [-1, 946, 957, 1], [1, 960, 973, 1], [-1, 962, 980, 0.8], [1, 1032, 1048, 0.9], [-1, 1008, 1020, 0.7],
  [1, 1123, 1144, 1.1], [-1, 1108, 1123, 0.6], [-1, 1180, 1202, 1.1], [1, 1231, 1250, 1.1], [-1, 1216, 1228, 0.7], [-1, 1288.5, 1297, 0.9], [1, 1270, 1283, 0.6], [1, 1373, 1394, 1.1], [-1, 1471, 1483, 0.7], [1, 1434, 1448, 0.8], [1, 1495, 1501, 0.6], [-1, 1502, 1521, 1.1],
  // (and here and there along a straight, where two went side by side)
  [1, 40, 52, 0.35], [-1, 160, 176, 0.35], [1, 372, 384, 0.35], [-1, 596, 612, 0.4], [1, 688, 700, 0.35], [-1, 1062, 1076, 0.35], [1, 1330, 1340, 0.35], [-1, 1406, 1418, 0.35],
];
// (the colours cars were and are painted in: silver, white, red, blue, yellow, black, green, orange)
const PAINTS = [0xc9ccd0, 0xeceae4, 0xb8352f, 0x3a5f9e, 0xd9b13c, 0x3c3d42, 0x3f7f63, 0xd0703a, 0xc9ccd0, 0xb8352f];
// the marks, { slab (its number in wall()), at (m along it from its beginning), tile, long, tall (shares of the tile's own size), y (m, its middle over the wall's foot), tint, a (how strong) }, and
// what lies under them: { x, z, turn, kind, colour, k }. `bare(i)`: whether a slab has nothing before its face
export function rubs(bare) {
  const W = wall(), marks = [], bits = [];
  RUBBED.forEach(([side, from, to, much], z) => {
    const S = []; W.forEach((s, i) => { if (s.side === side && !s.end && s.st >= from && s.st <= to && bare(i)) S.push(i); });
    if (!S.length) return;
    const n = Math.max(1, Math.round(S.length * 1.35 * much));
    for (let j = 0; j < n; j++) {
      const r = (q) => own(z * 41 + j, q), slab = S[Math.floor(r(1) * S.length)], at = r(2) * 2.2, p = r(3), long = 0.7 + 0.6 * r(4), tint = PAINTS[Math.floor(r(5) * PAINTS.length)], a = 0.72 + 0.28 * r(6);
      if (p < 0.5) marks.push({ slab, at, tile: `rub${Math.floor(r(7) * 3)}`, long, tall: 0.8 + 0.5 * r(8), y: 0.3 + 0.24 * r(9), tint: 0xffffff, a });
      else if (p < 0.86) { marks.push({ slab, at, tile: `paint${Math.floor(r(7) * 3)}`, long, tall: 0.8 + 0.5 * r(8), y: 0.46 + 0.26 * r(9), tint, a: Math.min(1, a + 0.1) }); if (r(10) < 0.5) marks.push({ slab, at: at + 0.3, tile: `rub${Math.floor(r(11) * 3)}`, long: long * 0.8, tall: 0.8, y: 0.34 + 0.1 * r(12), tint: 0xffffff, a: 0.8 * a }); }
      else if (p < 0.97) marks.push({ slab, at, tile: `chip${Math.floor(r(7) * 2)}`, long: 1, tall: 1, y: 0.829, tint: 0xffffff, a: 0.95 });
      else marks.push({ slab, at, tile: `arc${Math.floor(r(7) * 2)}`, long: 0.7, tall: 0.75, y: 0.42, tint: 0xffffff, a: 0.75 * a });
      // (splinters of a bumper or a mirror, a crumb of concrete: a few under the harder ones)
      if (p >= 0.5 && r(13) < 0.75) for (let q = 0; q < 2 + Math.floor(r(14) * 5); q++) {
        const s = W[slab], t = own(z * 41 + j, 20 + q) * 1.3 - 0.15, out = 0.05 + 0.75 * own(z * 41 + j, 30 + q) ** 2, k = own(z * 41 + j, 40 + q);
        bits.push({ x: s.a[0] + (s.b[0] - s.a[0]) * t - Math.sin(s.yaw) * out, z: s.a[1] + (s.b[1] - s.a[1]) * t - Math.cos(s.yaw) * out, turn: k * 6.28, kind: p > 0.86 ? 3 : Math.floor(k * 2.99), colour: p > 0.86 ? 0xffffff : q % 4 === 3 ? 0x2c2c30 : tint, k: 0.7 + 0.8 * own(z * 41 + j, 50 + q) });
      }
    }
  });
  return { marks, bits };
}

// ---- 2: how thick leaves and grit lie at the wall's foot at a station, 0 to 1: the wind leaves them in stretches; more where a street comes in, in the lee of the stands and
// the footbridges, at a bend's outside where nobody drives; little on the fast line's own side of a straight
export function drifted(side, st) {
  let k = 1.25 * noise(st / 7.3, side > 0 ? 61 : 62) * (0.45 + 0.8 * noise(st / 31, side > 0 ? 63 : 64)) - 0.2;
  if (within(GAPS, side, st, 10)) k += 0.3;
  if (within(TYRE_ROWS, side, st, 2)) k += 0.22;
  for (const [, s] of BRIDGES) if (Math.abs(st - s) < 7) k += 0.25;
  for (const [sd, s, n] of STANDS) if (sd === side && Math.abs(st - s) < n * 1.2 + 4) k += 0.2;
  return Math.max(0, Math.min(1, k * 1.3));
}
// the foot of each slab that has some: { i (the slab), t (thick), out (how far before its face it begins: tyres stand there) }
export function drifts(bare) {
  const out = [];
  wall().forEach((s, i) => { const t = drifted(s.side, s.st); if (t > 0.16 && !s.end) out.push({ i, t, out: within(TYRE_ROWS, s.side, s.st) ? TYRES : 0, bare: bare(i) }); });
  return out;
}

// ---- 4: a touch of it: old markings rolled over with dark paint, where none of 1997's lie. A crossing's bars: [station, from share, to share, m long]; an old lane line:
// [from, to, share, m of paint, m of air]
export const BLACKED = [[67, 0.06, 0.94, 3.2], [476, 0.08, 0.6, 3], [863.5, 0.1, 0.92, 3.4], [1478, 0.3, 0.95, 3]];
export const BLACKED_LINES = [[232, 262, 0.47, 3, 6], [1240, 1264, 0.3, 3, 3], [596, 622, 0.505, 3, 9]];
