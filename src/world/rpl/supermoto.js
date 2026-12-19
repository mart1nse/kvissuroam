// Rapla's SUPERMOTO lap (?rapla=1; Martin, 14 Dec 2026: "there is a nice gravel loop that i think is used for supermoto
// ... an opprtunity to create a timed gravel loop. lets kall the mnain circuit just KART and the graverl one SUPERMOTO.
// now in order to do a logical transition, please create a bridge - the part in pink - to make it as a logical lap. the
// surface of the bridge is then gravel. the bridge should just about clear the bus on the ideal line (right hand side of
// the start fnish side and it can start coming lower on the track afet the ideal trajectory line)").
// The course is src/race/raplasm.json (tools/race/rapla-supermoto.py: the gravel loop west of the kart track read off the
// Land Board's lidar ground and air photo, and the bridge's line and heights), its lap src/race/rxlap.js with the rules of
// src/race/smrules.js. It leaves the kart track's north hairpin on the outside, runs through the wood over the loop's own
// banks and tabletops (the map's ground has them), and from the last tabletop's brow the bridge carries it over the
// paddock's corner, the pit lane, the grid's strip and the start straight, and down to the hairpin's infield.
//  - the gravel: the ground's own loose gravel between the course's borders (world.vectors.overPaint, the cover's blue,
//    as the Audru rallycross's), fading out onto the grass over about half a metre, and gravel under each wheel there
//    (world.surfaceAt wrapped: only the map's grass turns to gravel, so the kart track's tarmac keeps its exact edge).
//  - the bridge: a deck the physics knows (world.decks, drawn here: `own`), its railings holding a car in (the deck's
//    `rail`), gravel on top (under the wheels too), its underside 3.5 m over the pit lane and the track's right-hand half
//    (a bus is 3.3 m) and lower from the track's middle on. One span over the pit lane, the grid's strip and the track
//    between two trestles that lie along the track, square trestles over the paddock and the infield, and closed sides
//    where it comes down to the ground at both ends (ledges: a car beside it is not lifted onto it).
//  - the timing line: a white line across the gravel at point RAPLASM.finish, clear of the kart track's tarmac.
//  - the gravel's look and its tyres (Martin, the same day, with 16 stills of Rapla Supermoto 2025: "the look of the
//    tarmac road. it seems more rough in places, especially the start part with pikirööpad and curves and angles etc.
//    try to model the look of it too"): lorry tyres laid flat along the insides of the bends and beside the jumps'
//    tops, single ones sunk into the ground, which give way to a car as the kart track's do (../tln/tyredraw.js). A
//    strip of trodden earth with long ruts lay over the gravel for an afternoon; he, that evening: "the new look of the
//    pikirööpad does not wuite work, pehas at this point revert to original gravel". The ground's own shapes (the banked
//    bends, the jumps) are the lidar's, in the map square (tools/race/rapla-sm-ground.py).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { RAPLA_LAP } from '../../race/circuit.js';
import { RAPLA } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { gravelPicture } from '../terrain.js';
import { fogBlack } from '../../fogblack.js';
import { givingWall, looseTyres } from '../tln/tyredraw.js';
import { lorryStack, BLACK, LORRY_R, LORRY_T } from '../tln/tyrewear.js';
import { WRAP_R } from './wraps.js';
import { buildArch } from '../../race/arch.js';
import { SM_FIN_OUT_R } from '../../race/smrules.js';
import SM from '../../race/raplasm.json';

const P = SM.pts, N = P.length, G0 = Math.round(SM.gravel[0]), D = SM.deck, D0 = D.from, D1 = D.to, DP = D.pts, DN = DP.length;
const CENTRE = [-45, 25];
// the bridge's look (Martin, 15 Dec 2026: "any ideas how to convert the bridge to something more sci-fi looking?", then of
// a list of five: "perhaps some sort of 1&2 combined?", and of two drafts he picked the white one): a floating white
// bridge, glass sides with light along the deck's edges (pink on its left, cyan on its right), slim leaning pylons in
// matte white where the trestles stood, a glow on the ground under the deck. `?smbridge=0` the steel arch bridge it
// replaced, `?smbridge=2` the draft in dark graphite.
const SCIFI = typeof location === 'undefined' ? 0 : +((/[?&]smbridge=(\d+)/.exec(location.search) || [])[1] ?? 1);
const BOX = [-118, -46, 20, 92];                        // x0, z0, x1, z1 round all of it
const inBox = (x, z) => x > BOX[0] && x < BOX[2] && z > BOX[1] && z < BOX[3];
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

// ---- where a point is by the course: its nearest middle point and how far past the nearer border (m, <= 0 inside)
const CELL = 4, grid = new Map(), key = (c, r) => c * 100003 + r;
const ARCH_OUT = 1;                    // m from each border to the timing line's gantry's tower
const NX = new Float32Array(N), NZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
for (let i = 0; i < N; i++) {
  const p = P[(i + N - 1) % N], q = P[(i + 1) % N], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
  NX[i] = (q[1] - p[1]) / l; NZ[i] = -(q[0] - p[0]) / l;                // (to the left)
  WL[i] = Math.hypot(SM.L[i][0] - P[i][0], SM.L[i][1] - P[i][1]); WR[i] = Math.hypot(SM.R[i][0] - P[i][0], SM.R[i][1] - P[i][1]);
}
for (let i = 0; i < N; i++) {
  const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
  for (let dc = -3; dc <= 3; dc++) for (let dr = -3; dr <= 3; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
}
const near = { i: -1, out: 0 };
function find(x, z) {
  near.i = -1;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  let best = Infinity, bi = -1;
  for (const i of a) { const dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
  near.i = bi; near.out = off >= 0 ? off - WL[bi] : -off - WR[bi];
  return near;
}

// ---- the bridge's line: each point's way along and to the left, metres along, and how high its top is over the ground
const DT = DP.map((_, k) => { const a = DP[Math.max(0, k - 1)], b = DP[Math.min(DN - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; });
const DS = [0];
for (let k = 1; k < DN; k++) DS.push(DS[k - 1] + Math.hypot(DP[k][0] - DP[k - 1][0], DP[k][1] - DP[k - 1][1]));
const UP = DP.map((q, k) => q[2] - D.ground[k]);
const HW = D.hw, SLAB = D.slab;
// m: where the deck is lower than this over the ground a car is kept from under its sides (the white bridge's ends are open
// since 16 Dec 2026, Martin: "remove the full supports in the beginning and end and only use the light shafts", so this
// is the slab itself to a car: under it a car's roof meets the slab; the steel bridge, ?smbridge=0, keeps its walls)
const FILL = SCIFI ? 1.75 : 2.3;
const DARK = SCIFI === 2 || SCIFI === 6 || SCIFI === 8 || SCIFI === 9 || SCIFI === 10 || SCIFI === 14 || SCIFI === 16 || SCIFI === 24;   // (the dark drafts: violet glass, a stronger glow under)
const LOW = 1.2;                  // ...and under this the ground beneath it is the course's gravel too (its ends)
// the deck's top at s metres along it, and the point there
const deckY = (s) => { let k = 0; while (k < DN - 2 && DS[k + 1] < s) k++; const f = Math.max(0, Math.min(1, (s - DS[k]) / (DS[k + 1] - DS[k]))); return DP[k][2] + (DP[k + 1][2] - DP[k][2]) * f; };
// the two closed ends: [first, last] deck points of each (the west one on the tabletop's slope, the east one down to the infield)
const ENDS = (() => {
  let a = 0, b = DN - 1;
  while (a < DN - 1 && UP[a + 1] < FILL) a++;
  while (b > 0 && UP[b - 1] < FILL) b--;
  return [[0, a], [b, DN - 1]];
})();
const closedAt = (k) => !SCIFI && (k <= ENDS[0][1] || k >= ENDS[1][0]);
// the railings: from where the deck is a step over the ground to where it is down to one again (even stations: the posts
// stand 2 m apart), so nothing stands by the kart track's edge at its far foot
const RAILS = (() => { let a = 0, b = DN - 1; while (a < DN - 2 && UP[a] < 0.35) a++; while (b > 1 && UP[b] < 0.35) b--; return [a + (a % 2), b - (b % 2)]; })();

// is the ground at the point the course's gravel: between the borders from where it leaves the kart track to the
// bridge's far foot, but under the bridge only where it is low
const FROM = G0 - 5;
function gravelHere(x, z) {
  const w = find(x, z);
  if (w.i < FROM || w.out > 0) return false;
  return w.i < D0 || (w.i <= D1 && UP[w.i - D0] < LOW);
}
// ---- the wedge from the bridge's far foot to the kart track: the deck's width from a metre under its end, opening to
// the left, as far as the track's own tarmac. Tarmac first (Martin, 15 Dec 2026: "add tarmac when coming down the bridge
// to the light blue area"), gravel as the course's since 16 Dec ("convert part in red into gravel"): the grid has it
// grass, so the kart track's exact edge still says tarmac to its white line, and the wrap below makes the rest gravel
const [APRON, APRON_SOFT] = (() => {
  const e = DP[DN - 1], t = DT[DN - 1], lx = t[1], lz = -t[0], at = (along, left) => [e[0] + t[0] * along + lx * left, e[1] + t[1] * along + lz * left];
  // (and the same a metre wider on its open left side, painted under it in a paler blue: the gravel eases onto the grass)
  return [0, 1].map((m) => [at(-1, HW + 0.2 + m * 0.6), at(3.2, HW + 0.9 + m), at(8.5, HW + 2.2 + m), at(8.5, -HW - 0.2 - m * 0.6), at(-1, -HW - 0.2 - m * 0.6)]);
})();
function onApron(x, z) {
  let inside = false;
  for (let i = 0, j = APRON.length - 1; i < APRON.length; j = i++) {
    const a = APRON[i], b = APRON[j];
    if ((a[1] > z) !== (b[1] > z) && x < a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])) inside = !inside;
  }
  return inside;
}

// ---- the map's grid of surfaces (for whatever reads the grid itself): gravel, from well clear of the kart track's own
// stamps (src/world/rpl/kart.js FEEL_OUT) to the bridge's foot
if (RAPLA) for (let i = G0 + 8; i < D0; i++) surfaceArea([SM.L[i], SM.L[i + 1], SM.R[i + 1], SM.R[i]], SURFACE.GRAVEL);
if (RAPLA) surfaceArea(APRON, SURFACE.GRASS);

// ---- the ground's paint
function paint(vectors) {
  const over = (vectors.overPaint ||= []);
  const out = (B, i, d) => { const e = B[i], p = P[i], l = Math.hypot(e[0] - p[0], e[1] - p[1]) || 1; return [e[0] + ((e[0] - p[0]) / l) * d, e[1] + ((e[1] - p[1]) / l) * d]; };
  // (the bridge's far foot and the few metres from it to the kart track: to the course's last point)
  const lowFrom = D0 + ENDS[1][0] + Math.max(0, UP.slice(ENDS[1][0]).findIndex((u) => u < 0.6));
  const runs = [[FROM, D0 + 2], [lowFrom, D1 - 1]];
  const wob = (i, k) => 0.5 + 0.5 * Math.sin(i * 0.31 + k * 2.3) * Math.cos(i * 0.117 + k * 0.7);
  const EDGE = [-0.5, 1.2], BANDS = 8;
  for (const [a, b] of runs) {
    const ring = [];
    for (let i = a; i <= b; i++) ring.push(out(SM.L, i, EDGE[0]));
    for (let i = b; i >= a; i--) ring.push(out(SM.R, i, EDGE[0]));
    over.push({ cover: '#00f', outer: ring });
    // its edges fade out onto the grass (the cover's blue from 0.68 to 0.32 in bands: the ground's shader eases gravel in
    // over the blues 0.44 to 0.56, src/world/terrain.js), the outer edge wavering a little
    for (const [B, k] of [[SM.L, 0], [SM.R, 1]]) {
      for (let q = 0; q < BANDS; q++) {
        const at = (u) => (i) => EDGE[0] + (EDGE[1] + 0.4 * (wob(i, k) - 0.5) - EDGE[0]) * u;
        const da = at(q / BANDS), db = at((q + 1) / BANDS), band = [];
        for (let i = a; i <= b; i++) band.push(out(B, i, da(i)));
        for (let i = b; i >= a; i--) band.push(out(B, i, db(i)));
        over.push({ cover: `rgb(0,0,${Math.round(255 * (0.68 - 0.36 * (q + 0.5) / BANDS))})`, outer: band });
      }
    }
  }
  // the wedge at the bridge's far foot: the course's gravel, its open side fading onto the grass as the borders do
  over.push({ cover: 'rgb(0,0,128)', outer: APRON_SOFT });
  over.push({ cover: '#00f', outer: APRON });
  // the kart track's tarmac again where the course leaves it and comes back to it, over the gravel's paint: its edge
  // stays where its white line is
  const K = RAPLA_LAP.pts, KN = K.length, KHW = Array.isArray(RAPLA_LAP.hw) ? RAPLA_LAP.hw : K.map(() => RAPLA_LAP.hw);
  const by = [];
  for (let i = 0; i < KN; i++) if ([P[0], P[G0], P[N - 3]].some((q) => Math.hypot(K[i][0] - q[0], K[i][1] - q[1]) < 16)) by.push(i);
  if (by.length > 2) {
    const a = by[0], b = by[by.length - 1], edge = (i, side) => {
      const p = K[(i + KN - 1) % KN], q = K[(i + 1) % KN], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
      return [K[i][0] + (q[1] - p[1]) / l * side * (KHW[i] + 0.15), K[i][1] - (q[0] - p[0]) / l * side * (KHW[i] + 0.15)];
    };
    const ring = [];
    for (let i = a; i <= b; i++) ring.push(edge(i, 1));
    for (let i = b; i >= a; i--) ring.push(edge(i, -1));
    over.push({ cover: '#f00', outer: ring });
  }
}

// ---- the lorry tyres laid flat by the gravel: along the inside of each bend, and one each side of a jump's top
// (the jumps' tops: the course points tools/race/rapla-sm-ground.py prints)
const JUMPS = [66, 110, 126, 191, 252, 280];
// (the bends are rows of ski pyramids, RIDGES below, with wrapped tyre stacks at the apex, APEX; the first bend's row of
// lorry tyres went the same way on 16 Dec 2026, Martin's yellow rings and dashes on it: "round things are tire stacs
// wrapped. yellow lines are the ski things")
// the apexes' one item each: the KART track's own wrapped bundles (src/world/rpl/wraps.js, built and shoved by kart.js:
// SM_WRAPS), not a lorry tyre (Martin 15 Dec 2026: "use the same ski pyramids and one tire in the center approach for
// two other turns aswell. also, you can convert the lone tire to a stacked tyres in wrapping. use the already created
// item that used on main track"): course point, its inside, red 1 / white 2
const APEX = [[29, 1, 2], [40, 1, 1], [97, 1, 1], [151, -1, 2], [228, 1, 1]];
const SOFT = 0.7;
const LORRY = { r: LORRY_R, h: LORRY_T, tyres: 2, mass: 190, bounce: 0.1, slide: 9, most: 1, fly: 9, pop: 12, side: 0.3, rock: 0.5 };
const TYRES = (() => {
  const out = [], put = (i, side, clear = 0) => {
    const w = (side > 0 ? WL[i] : WR[i]) + LORRY_R + 0.3 + clear, x = P[i][0] + NX[i] * side * w, z = P[i][1] + NZ[i] * side * w;
    if (out.every((t) => Math.hypot(t.x - x, t.z - z) > 1.6)) out.push({ x, z, nx: -NX[i] * side, nz: -NZ[i] * side });
  };
  // (the low second jump stands at the second bend's way out: its inside tyre is the bend's)
  for (const i of JUMPS) { put(i, i === 110 ? -1 : 1); put(i, -1); }
  const J = out.length;
  for (const [i, side, colour] of APEX) { const n = out.length; put(i, side, 1 + WRAP_R - LORRY_R); if (out.length > n) Object.assign(out[n], { clear: WRAP_R + 1 + SOFT, colour }); }
  // ...a metre clear of the gravel's edge wherever it runs, not only at the tyre's own course point: inside a bend whose
  // gravel is wider at the apex the points' ways to the left meet, and a tyre set out from one point lay on the gravel
  // that another's width had put there (Martin: "Move the tires aswell in the apex")
  const CLEAR0 = LORRY_R + 1 + SOFT;      // (the paint fades out over SOFT m past the border: a metre from the gravel as it is seen)
  for (let k = J; k < out.length; k++) {
    const t = out[k], CLEAR = t.clear || CLEAR0;
    for (let n = 0; n < 12; n++) {
      const w = find(t.x, t.z), side = (t.x - P[w.i][0]) * NX[w.i] + (t.z - P[w.i][1]) * NZ[w.i] >= 0 ? 1 : -1;
      const B = side > 0 ? SM.L : SM.R;
      let best = Infinity, qx = 0, qz = 0, sx = 0, sz = 0;
      for (let i = Math.max(1, w.i - 30); i <= Math.min(D0, w.i + 30); i++) {
        const a = B[i - 1], b = B[i], ex = b[0] - a[0], ez = b[1] - a[1], l2 = ex * ex + ez * ez || 1;
        const u = Math.max(0, Math.min(1, ((t.x - a[0]) * ex + (t.z - a[1]) * ez) / l2)), x = a[0] + ex * u, z = a[1] + ez * u;
        const d = (t.x - x) ** 2 + (t.z - z) ** 2;
        if (d < best) { best = d; qx = x; qz = z; sx = ex; sz = ez; }
      }
      // which side of the edge the tyre is on: by the edge's own way there (its outside is the course's `side`)
      const d = Math.sqrt(best), sl = Math.hypot(sx, sz) || 1, ox = sz / sl * side, oz = -sx / sl * side;
      const outside = (t.x - qx) * ox + (t.z - qz) * oz >= 0, sd = outside ? d : -d;
      if (Math.abs(CLEAR - sd) < 0.03) break;
      const ux = d > 0.05 ? (t.x - qx) / d * (outside ? 1 : -1) : ox, uz = d > 0.05 ? (t.z - qz) / d * (outside ? 1 : -1) : oz;
      t.x += ux * (CLEAR - sd); t.z += uz * (CLEAR - sd); t.nx = -ux; t.nz = -uz;
    }
  }
  return out;
})();
// the apexes' wrapped stacks: [x, z, colour] as kart.js's WRAP list has them
const APEX_AT = TYRES.filter((t) => t.colour);
export const SM_WRAPS = APEX_AT.map((t) => [t.x, t.z, t.colour]);
TYRES.splice(TYRES.length - APEX_AT.length, APEX_AT.length);
let tyres = null;
// ---- the bends' insides: the cross-country ski pyramids of the Audru rallycross (src/race/rxridges.js) along the
// gravel's edge as it is seen, in a pastel neon (Martin 15 Dec 2026, his red line round the second bend: "leave only the
// middle tire in the apex and replace the other tires with the crosscountry ski pyramids that we have in audru
// rallycross, this time make them in a lighter neony color perhaps?"; and that afternoon the right hander in the wood
// and the last hairpin the same way): 2.2 m apart at the apex, wider towards the ends as there, none within 2 m of the
// apex's stack
const RIDGE_OUT = SOFT + 0.45;                     // m past the border: the gravel's paint ends, then half a ridge's room
const RIDGE_BENDS = [[22, 46, 34, 1], [76, 120, 97, 1], [136, 166, 151, -1], [210, 245, 228, 1]];       // from, to, apex, the inside
const RIDGES = RIDGE_BENDS.flatMap(([a, b, apex, side]) => {
  const B = side > 0 ? SM.L : SM.R, edge = [];
  for (let i = a; i <= b; i++) edge.push([B[i][0] + NX[i] * side * RIDGE_OUT, B[i][1] + NZ[i] * side * RIDGE_OUT, i]);
  const acc = [0];
  for (let j = 1; j < edge.length; j++) acc.push(acc[j - 1] + Math.hypot(edge[j][0] - edge[j - 1][0], edge[j][1] - edge[j - 1][1]));
  const A = acc[apex - a], end = acc[acc.length - 1];
  const step = (s) => 2.2 + 3.4 * Math.pow(Math.min(1, s < A ? (A - s) / A : (s - A) / (end - A)), 1.3);
  const at = (s) => {
    let j = 1;
    while (j < edge.length - 1 && acc[j] < s) j++;
    const p = edge[j - 1], q = edge[j], u = (s - acc[j - 1]) / ((acc[j] - acc[j - 1]) || 1);
    return { x: p[0] + (q[0] - p[0]) * u, z: p[1] + (q[1] - p[1]) * u, yaw: Math.atan2(q[0] - p[0], q[1] - p[1]) };
  };
  const out = [];
  for (let s = A; s <= end - 0.7; s += step(s)) out.push(at(s));
  for (let s = A - step(A); s >= 0.7; s -= step(s)) out.push(at(s));
  return out.filter((r) => TYRES.every((t) => Math.hypot(t.x - r.x, t.z - r.z) > LORRY_R + 1.4) && APEX_AT.every((t) => Math.hypot(t.x - r.x, t.z - r.z) > WRAP_R + 1.6));
});
const RIDGE_COLOURS = { body: '#ff7fd0', word: '#3a1f55', sun: '#5ff2ff' };


let deck = null;
// before the map squares load (main.js, after raplaWorld: this wraps the kart track's own answer of what a wheel is on)
export function smWorld(world) {
  // no tree on the course or within 2 m of it (the wood it runs through was filled in by the map's bake), none under the bridge
  world.addClearing({ test: (x, z) => { if (!inBox(x, z)) return false; const w = find(x, z); return w.i >= FROM - 6 && w.out < 2; }, bushes: true });
  paint(world.vectors);
  // the deck (stations a metre apart; heights from its left edge to its right: level across)
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const q of DP) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); }
  deck = { kind: 1, hw: HW, pts: DP.map(([x, z, y]) => [x, z, y, y]), ws: null, rs: null, wall: 0, pr: null, rail: RAILS, w: 0, land: 0, b: '', name: 'supermoto bridge', own: true, ri: 0.3, os: 0, nr: 0,
    x0: x0 - HW - 2, z0: z0 - HW - 2, x1: x1 + HW + 2, z1: z1 + HW + 2 };
  world.decks.push(deck);
  // its closed sides: a car on the ground beside a low end is kept out from under it (and so not lifted onto it); one on
  // the deck is above them
  const ledges = [], piers = [];
  for (const [a, b] of ENDS) {
    for (let k = a; k < b; k++) {
      if (Math.max(UP[k], UP[k + 1]) < 0.3) continue;
      const p = DP[k], q = DP[k + 1], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, tx = (q[0] - p[0]) / l, tz = (q[1] - p[1]) / l;
      for (const sgn of [1, -1]) {
        const nx = tz * sgn, nz = -tx * sgn;                      // out from the deck on this side
        ledges.push({ x: (p[0] + q[0]) / 2 + nx * (HW - 0.3), z: (p[1] + q[1]) / 2 + nz * (HW - 0.3), yaw: Math.atan2(-nx, -nz), hx: l / 2 + 0.15, hz: 0.3, top: Math.min(p[2], q[2]) - 0.2 });
      }
    }
  }
  // (and across under it where each closed end stops)
  for (const k of [ENDS[0][1], ENDS[1][0]]) piers.push([DP[k][0], DP[k][1], DT[k][0], DT[k][1], HW, DP[k][2]]);
  // the trestles: only a car under the deck meets them
  for (const [x, z, ax, az, half, s] of D.piers) piers.push([x, z, ax, az, half, deckY(s)]);
  tyres = givingWall(world, TYRES.map((t) => ({ x: t.x, z: t.z, bx: -t.nx, bz: -t.nz, room: 0.3, top: false })), 'rapla supermoto tyres', LORRY);
  world.addLedges(ledges);
  world.addPiers(piers);
  // what a wheel is on: gravel on the bridge, and on the course's ground where the map has grass
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (!inBox(x, z)) return s;
    if (s === SURFACE.PAVED) return y !== undefined && x > deck.x0 && x < deck.x1 && z > deck.z0 && z < deck.z1 && this.deckUnder(x, z, y) === deck ? SURFACE.GRAVEL : s;
    if (s !== SURFACE.GRASS) return s;
    return gravelHere(x, z) || onApron(x, z) ? SURFACE.GRAVEL : s;
  };
  if (mapAt.map) world.surfaceAt.map = mapAt.map;
}
// is a point under the bridge where its top is less than `most` m over the ground (the kart track's tyre row by the pit
// lane leaves its stacks out there: a stack under the low ramp stopped a car up on it)
export function smDeckLow(x, z, most) {
  for (let k = 0; k < DN; k++) {
    if (UP[k] >= most) continue;
    const dx = x - DP[k][0], dz = z - DP[k][1];
    if (Math.abs(dx * DT[k][0] + dz * DT[k][1]) < 0.8 && Math.abs(dx * DT[k][1] - dz * DT[k][0]) < HW + 0.9) return true;
  }
  return false;
}
// is a point under the bridge or within `margin` m of its edges, at any height (a box of world.addSolids has no height of
// its own: it stops a car up on the deck too, CLAUDE.md "Nothing solid stands under the bridge")
export function smUnder(x, z, margin) {
  for (let k = 0; k < DN; k++) {
    const dx = x - DP[k][0], dz = z - DP[k][1];
    if (Math.abs(dx * DT[k][0] + dz * DT[k][1]) < 0.8 && Math.abs(dx * DT[k][1] - dz * DT[k][0]) < HW + margin) return true;
  }
  return false;
}
// is a point on the course or within d metres of its borders (the wood's shrubs keep off it: ./undergrowth.js)
export function smNear(x, z, d) {
  if (!inBox(x, z)) return false;
  const w = find(x, z);
  return w.i >= FROM - 6 && w.out < d;
}
// is a car on the lap's own ground: its gravel from 3 m past the kart track's edge, or up on the bridge (not on the kart
// track under it or beside it, nor on the hairpin the two share: the kart lap's panel stays up there)
export function smOwn(x, z, y) {
  if (!inBox(x, z)) return false;
  const w = find(x, z);
  if (w.i < 0 || w.out > 1) return false;
  if (w.i >= D0 && w.i <= D1) return UP[w.i - D0] < LOW || y > DP[w.i - D0][2] - 1.2;
  return w.i >= G0 + 3 && w.i < D0;
}

// the bridge's grain: four tiles in one small picture, each a grey that the face's own colour is multiplied by. Steel
// plate (2 x 1 m: rain streaks, rust creeping from its edges, a row of rivets), concrete (2 x 2 m: board marks, stains
// running down), the kick plate's slanted stripes (1 x 0.32 m, in its own two colours), a ribbed sheet for the underside
const STEEL_T = 0, CONCRETE_T = 1, HAZARD_T = 2, SHEET_T = 3;
const TILE_M = [[2, 1], [2, 2], [1, 0.32], [2, 2]];
function grainAtlas(T) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = T * 2;
  const cx = cv.getContext('2d'), im = cx.createImageData(T * 2, T * 2), d = im.data;
  let seed = 4099;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
  const col = Array.from({ length: 4 }, () => Float32Array.from({ length: T }, () => rnd()));
  const streak = Float32Array.from({ length: T }, () => (rnd() < 0.16 ? 0.25 + rnd() * 0.75 : 0)), blot = Array.from({ length: 7 }, () => [rnd() * T, rnd() * T, (0.05 + rnd() * 0.1) * T]);
  const put = (tile, x, y, r, g, b) => { const i = (((tile >> 1) * T + y) * T * 2 + (tile & 1) * T + x) * 4; d[i] = Math.max(0, Math.min(255, r * 255)); d[i + 1] = Math.max(0, Math.min(255, g * 255)); d[i + 2] = Math.max(0, Math.min(255, b * 255)); d[i + 3] = 255; };
  for (let y = 0; y < T; y++) {
    for (let x = 0; x < T; x++) {
      const u = x / T, v = y / T, n = rnd();
      // steel
      {
        let k = 0.86 + n * 0.14 - streak[x] * 0.2 * Math.min(1, v * 1.6) * (0.6 + 0.4 * rnd());
        let rust = Math.max(0, 1 - Math.min(v, 1 - v) / 0.09) * (0.35 + 0.65 * col[0][x]) * 0.7;
        for (const [bx, by, br] of blot) rust = Math.max(rust, Math.max(0, 1 - Math.hypot(x - bx, y - by) / br) * 0.8);
        rust *= 0.6 + 0.4 * rnd();
        const riv = (Math.abs(v - 0.14) < 0.5 / T + 0.012 || Math.abs(v - 0.86) < 0.5 / T + 0.012) && ((u * 16) % 1) < 0.22;
        if (riv) k *= ((u * 16) % 1) < 0.11 ? 1.14 : 0.72;
        put(STEEL_T, x, y, k * (1 - rust * 0.18), k * (1 - rust * 0.42), k * (1 - rust * 0.6));
      }
      // concrete
      {
        const board = (v * 8) % 1 < 0.06 ? 0.84 : 1, stain = Math.max(0, col[1][x] - 0.62) * 2.2 * Math.max(0, 1 - v * 1.3), pore = n < 0.03 ? 0.7 : 1;
        const k = (0.84 + n * 0.16) * board * pore * (1 - stain * 0.38) * (0.94 + 0.06 * Math.sin(u * 19 + v * 7));
        put(CONCRETE_T, x, y, k, k * 0.985, k * 0.97);
      }
      // the kick plate: slanted stripes of faded red and cream, scuffed along its foot
      {
        const on = ((u * 2 + v * 0.64) % 1) < 0.5, scuff = (0.9 + n * 0.1) * (1 - Math.max(0, v - 0.7) * 0.9 * col[2][x]);
        if (on) put(HAZARD_T, x, y, 0.86 * scuff, 0.52 * scuff, 0.52 * scuff); else put(HAZARD_T, x, y, 0.9 * scuff, 0.87 * scuff, 0.84 * scuff);
      }
      // ribbed sheet
      {
        const rib = 0.5 + 0.5 * Math.cos(v * 16 * Math.PI), k = (0.62 + 0.38 * rib) * (0.9 + n * 0.1) * (1 - 0.25 * Math.max(0, col[3][y] - 0.7));
        put(SHEET_T, x, y, k, k, k * 1.02);
      }
    }
  }
  cx.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false;
  return t;
}

// ---- the bold drafts (Martin, 18 Dec 2026 21:59: "go nuts with the design, can be really like hovery or whatever out of
// this world ethereal glowy, ledlighty"): 10 HOVER (dark deck floating on light, no legs, beams under it), 11 LED (silver
// deck, rows of LEDs down its sides, neon hoops over the road), 12 AURA (pearl deck in a halo of light, legs of light,
// hoops). Added light in one piece (vertex colours, additive, fogBlack): no picture, one program as the glows have.
const PINK_G = [1.0, 0.36, 0.78], CYAN_G = [0.3, 0.85, 1.0];
function glowQuad(G, p0, p1, p2, p3, c0, c1, k0 = 1, k1 = 0) {
  const n = G.pos.length / 3;
  G.pos.push(...p0, ...p1, ...p2, ...p3);
  for (const [c, k] of [[c0, k0], [c0, k0], [c1, k1], [c1, k1]]) G.col.push(c[0] * k, c[1] * k, c[2] * k);
  G.ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
}
// a beam of light round a line from a (foot) to b (top): two crossed sheets, brightest at the top
function beam(G, a, b, c, w) {
  for (const [dx, dz] of [[w / 2, 0], [0, w / 2]]) glowQuad(G, [b[0] - dx, b[1], b[2] - dz], [b[0] + dx, b[1], b[2] + dz], [a[0] + dx, a[1], a[2] + dz], [a[0] - dx, a[1], a[2] - dz], c, c, 0.16, 0.0);
}
function* bold(at, tube, G) {
  const C = (sd) => (sd > 0 ? PINK_G : CYAN_G);
  for (const sd of [1, -1]) {
    for (let k = 0; k < DN - 1; k++) {
      if (SCIFI === 10) {
        // the deck floats on its light: a sheet under the slab, bright at the edge, and a curtain fading to the ground
        glowQuad(G, at(k, sd, HW + 0.05, -SLAB - 0.05), at(k + 1, sd, HW + 0.05, -SLAB - 0.05), at(k + 1, sd, 0, -SLAB - 0.05), at(k, sd, 0, -SLAB - 0.05), C(sd), C(sd), 0.3, 0.06);
        const g0 = at(k, sd, HW + 0.3, 0), g1 = at(k + 1, sd, HW + 0.3, 0), fall = Math.min(2.2, Math.max(0, UP[k] - 0.3));
        if (fall > 0.2) glowQuad(G, at(k, sd, HW + 0.05, -SLAB - 0.05), at(k + 1, sd, HW + 0.05, -SLAB - 0.05), [g1[0], g1[1] - SLAB - fall, g1[2]], [g0[0], g0[1] - SLAB - fall, g0[2]], C(sd), C(sd), 0.1, 0);
      }
      // rows of short LEDs down the slab's sides, pink and cyan in turn
      if (SCIFI === 11) for (const dy of [-0.12, -0.32]) { const p0 = at(k, sd, HW + 0.03, dy), p1 = at(k + 1, sd, HW + 0.03, dy); tube(p0, [p0[0] + (p1[0] - p0[0]) * 0.35, p0[1] + (p1[1] - p0[1]) * 0.35, p0[2] + (p1[2] - p0[2]) * 0.35], (k + (dy < -0.2 ? 1 : 0)) % 2 ? 'pink' : 'cyan'); }
      if (SCIFI === 12) {
        // an aura round the slab: light up from its top edge and down from its foot, fading out
        glowQuad(G, at(k, sd, HW + 0.02, 0), at(k + 1, sd, HW + 0.02, 0), at(k + 1, sd, HW + 0.6, 0.9), at(k, sd, HW + 0.6, 0.9), C(sd), C(sd), 0.1, 0);
        glowQuad(G, at(k, sd, HW + 0.02, -SLAB), at(k + 1, sd, HW + 0.02, -SLAB), at(k + 1, sd, HW + 0.7, -SLAB - 1.4), at(k, sd, HW + 0.7, -SLAB - 1.4), C(sd), C(sd), 0.14, 0);
      }
    }
    if (jobs.late()) yield;
  }
  // neon hoops over the road every 9 m (11, 12): half rings 4.6 m over the deck, pink and cyan in turn, a glow behind
  if (SCIFI === 11 || SCIFI === 12) for (let k = 6, j = 0; k < DN - 4; k += 9, j++) {
    const R = HW + 0.25, M = 14, pts = [];
    for (let m = 0; m <= M; m++) { const a = Math.PI * m / M, d = Math.cos(a) * R, y = Math.sin(a) * 4.4; pts.push(at(k, d >= 0 ? 1 : -1, Math.abs(d), y)); }
    for (let m = 0; m < M; m++) tube(pts[m], pts[m + 1], j % 2 ? 'cyan' : 'pink');
    if (SCIFI === 12) for (let m = 0; m < M; m++) { const a = pts[m], b = pts[m + 1]; glowQuad(G, [a[0], a[1] + 0.25, a[2]], [b[0], b[1] + 0.25, b[2]], [b[0], b[1] - 0.25, b[2]], [a[0], a[1] - 0.25, a[2]], j % 2 ? CYAN_G : PINK_G, j % 2 ? CYAN_G : PINK_G, 0.07, 0.07); }
    if (jobs.late()) yield;
  }
}

// ---- the novel drafts (Martin, 19 Dec 2026: "the round loops perhaps not, but show a few novel ideas. go fully out of
// the box with colors, materials"): 13 PEARL OIL (a satin iridescent film, its hue drifting along the bridge), 14 SUNSET
// STRIPES (the sides in the vaporwave sun's four bands, dark gaps between), 15 CHROME (a mirror slab, the woods and
// the sky in it), 16 NEON WIREFRAME (a black slab drawn by its lines of light, a truss of light down its sides), 17
// LIGHTBOX (frosted lilac panels lit from inside, dark seams every 3 m)
const IRI = [0xff6fc0, 0x9a7bff, 0x4fd2ff, 0x6ff7bc, 0xffcf6a, 0xff6fc0];
function iri(t) {
  const f = ((t % 1) + 1) % 1 * (IRI.length - 1), i = Math.floor(f), a = new THREE.Color(IRI[i]), b = new THREE.Color(IRI[i + 1]);
  return a.lerp(b, f - i).getHex();
}
function* novel(at, tube, G) {
  const C = (sd) => (sd > 0 ? PINK_G : CYAN_G);
  for (const sd of [1, -1]) {
    for (let k = 0; k < DN - 1; k++) {
      if (SCIFI === 16) {
        tube(at(k, sd, HW + 0.03, 0.0), at(k + 1, sd, HW + 0.03, 0.0), sd > 0 ? 'pink' : 'cyan');
        tube(at(k, sd, HW + 0.03, -SLAB), at(k + 1, sd, HW + 0.03, -SLAB), sd > 0 ? 'cyan' : 'pink');
        if (k % 2 === 0 && k + 2 < DN) tube(at(k, sd, HW + 0.03, (k / 2) % 2 ? 0 : -SLAB), at(k + 2, sd, HW + 0.03, (k / 2) % 2 ? -SLAB : 0), k % 4 ? 'pink' : 'cyan');
      }
      if (SCIFI === 17) {
        if (k % 3) glowQuad(G, at(k, sd, HW + 0.02, -0.04), at(k + 1, sd, HW + 0.02, -0.04), at(k + 1, sd, HW + 0.02, -SLAB + 0.04), at(k, sd, HW + 0.02, -SLAB + 0.04), C(sd), C(sd), 0.1, 0.05);
        else glowQuad(G, at(k, sd, HW + 0.6, -SLAB - 0.02), at(k + 1, sd, HW + 0.6, -SLAB - 0.02), at(k + 1, sd, 0, -SLAB - 0.02), at(k, sd, 0, -SLAB - 0.02), C(sd), C(sd), 0.12, 0.04);
      }
    }
    if (jobs.late()) yield;
  }
}

// ---- five new bridges from nothing (Martin, 19 Dec 2026: "disregard any previous suggestion. redesign the bridge and
// give 5 new options. nothing needs to remain and nothing is off the table"): 20 CABLE-STAYED (two tall A masts, fans of
// cables), 21 TIMBER TRESTLE (wooden bents, cross braces, a truss along the long span), 22 BRUTALIST (concrete walls and
// monolith fins, a solid parapet with a slit of light), 23 CRYSTAL (ice shards for legs and for the railing), 24 FLOATING
// ROCK (no legs: inverted basalt pyramids hovering over beams of light). The deck, its piers' places and what a car meets
// are as they were; only what is drawn changes.
function* redo(at, bar, tube, quad, h, glass, { PALE, LEG, UNDER, STEEL }) {
  const RAIL = HW - 0.08, G = glass.glow;
  const hh = (n) => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
  const piers = D.piers.map(([x, z, ax, az, half, s]) => ({ x, z, cx: -az, cz: ax, ax, az, half, k: Math.min(DN - 1, Math.round(s)) }));
  // a pier's point: `across` m to its side, `along` m along the deck, at height y
  const pp = (q, across, along, y) => [q.x + q.cx * across + q.ax * along, y, q.z + q.cz * across + q.az * along];
  const gy = (q, across, along = 0) => { const a = pp(q, across, along, 0); return h(a[0], a[2]) - 0.3; };
  const under = (q) => DP[q.k][2] - SLAB, top = (q) => DP[q.k][2];
  // a four-sided body between a bottom ring and a top ring (the top may be one point), flat faces
  const prism = (b, t, hex, cap = true) => { for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(t[i], t[j], b[j], b[i], hex); } if (cap) quad(t[0], t[1], t[2], t[3], hex); };
  const ring = (q, a0, a1, l0, l1, y) => [pp(q, a0, l0, typeof y === 'function' ? y(a0, l0) : y), pp(q, a1, l0, typeof y === 'function' ? y(a1, l0) : y), pp(q, a1, l1, typeof y === 'function' ? y(a1, l1) : y), pp(q, a0, l1, typeof y === 'function' ? y(a0, l1) : y)];
  const L = (sd) => (sd > 0 ? 'pink' : 'cyan'), C = (sd) => (sd > 0 ? PINK_G : CYAN_G);
  const [SA, SB] = [piers[2], piers[3]];                     // the long span over the track lies between these two

  if (SCIFI === 20) {
    // slim rail: posts, a top rail and two wires
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k += 2) {
      const j = Math.min(RAILS[1], k + 2);
      bar(at(k, sd, RAIL, 0), at(k, sd, RAIL, 1.0), 0.05, 0.05, PALE);
      bar(at(k, sd, RAIL, 1.0), at(j, sd, RAIL, 1.0), 0.07, 0.05, PALE);
      for (const y of [0.4, 0.7]) bar(at(k, sd, RAIL, y), at(j, sd, RAIL, y), 0.025, 0.025, UNDER);
      tube(at(k, sd, RAIL - 0.04, 0.05), at(j, sd, RAIL - 0.04, 0.05), L(sd));
    }
    yield;
    for (const q of piers) {
      if (q === SA || q === SB) {
        // an A mast: two legs from the ground beside the deck to a head 13 m over it, and a fan of cables each way
        const head = pp(q, 0, 0, top(q) + 13);
        for (const sd of [1, -1]) {
          const foot = pp(q, sd * (q.half + 0.9), 0, gy(q, sd * (q.half + 0.9)));
          bar(foot, head, 0.42, 0.5, LEG);
          tube([foot[0] + q.cx * sd * 0.26, foot[1] + 0.4, foot[2] + q.cz * sd * 0.26], [head[0] + q.cx * sd * 0.26, head[1] - 0.6, head[2] + q.cz * sd * 0.26], L(sd));
          for (const dk of [-15, -12, -9, -6, -3, 3, 6, 9, 12, 15]) {
            const k = q.k + dk; if (k < RAILS[0] || k > RAILS[1]) continue;
            if ((q === SA && dk > 11) || (q === SB && dk < -11)) continue;      // (the two fans meet at mid span)
            bar([head[0], head[1] - 0.5 - Math.abs(dk) * 0.12, head[2]], at(k, sd, HW + 0.1, -0.05), 0.045, 0.045, PALE);
          }
        }
        bar(pp(q, -(q.half + 0.2), 0, under(q) - 0.2), pp(q, q.half + 0.2, 0, under(q) - 0.2), 0.3, 0.3, LEG);
      } else {
        // a slim V from one foot
        const foot = pp(q, 0, 0, gy(q, 0));
        for (const sd of [1, -1]) bar(foot, pp(q, sd * (q.half - 0.3), 0, under(q) - 0.05), 0.18, 0.24, LEG);
      }
      if (jobs.late()) yield;
    }
  }

  if (SCIFI === 21) {
    const WOOD = [0x9a6a40, 0x8a5a36, 0xa87748, 0x7a4e2e];
    const w = (n) => WOOD[Math.floor(hh(n) * 4)];
    // a board fence: posts every 2 m, three boards
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k += 2) {
      const j = Math.min(RAILS[1], k + 2);
      bar(at(k, sd, RAIL, 0), at(k, sd, RAIL, 1.15), 0.13, 0.13, w(k));
      for (const y of [0.35, 0.7, 1.05]) bar(at(k, sd, RAIL - 0.08, y), at(j, sd, RAIL - 0.08, y), 0.035, 0.15, w(k * 3 + y * 10 + sd));
    }
    yield;
    // a bent at each pier: two battered posts, a cap, cross braces in tiers; diagonals along the bridge between near bents
    piers.forEach((q, n) => {
      const y1 = under(q) - 0.3, feet = [], tops = [];
      for (const sd of [1, -1]) {
        const foot = pp(q, sd * (q.half + 0.6), 0, gy(q, sd * (q.half + 0.6))), t = pp(q, sd * (q.half - 0.2), 0, y1);
        feet.push(foot); tops.push(t);
        bar(foot, t, 0.26, 0.26, w(n * 7 + sd));
      }
      bar(pp(q, -(q.half + 0.3), 0, y1 + 0.15), pp(q, q.half + 0.3, 0, y1 + 0.15), 0.3, 0.3, w(n));
      const H = y1 - Math.max(feet[0][1], feet[1][1]), tiers = Math.max(1, Math.round(H / 2.2));
      const lerp = (a, b, f) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
      for (let t = 0; t < tiers; t++) {
        const f0 = t / tiers, f1 = (t + 1) / tiers;
        bar(lerp(feet[0], tops[0], f0), lerp(feet[1], tops[1], f1), 0.08, 0.16, w(n * 5 + t));
        bar(lerp(feet[1], tops[1], f0), lerp(feet[0], tops[0], f1), 0.08, 0.16, w(n * 5 + t + 2));
        if (t) bar(lerp(feet[0], tops[0], f0), lerp(feet[1], tops[1], f0), 0.1, 0.16, w(n + t));
      }
      const nx = piers[n + 1];
      if (nx && nx.k - q.k < 10) for (const sd of [1, -1]) {
        bar(pp(q, sd * (q.half + 0.55), 0, gy(q, sd * (q.half + 0.6)) + 0.3), pp(nx, sd * (nx.half - 0.15), 0, under(nx) - 0.4), 0.09, 0.16, w(n * 11 + sd));
        bar(pp(nx, sd * (nx.half + 0.55), 0, gy(nx, sd * (nx.half + 0.6)) + 0.3), pp(q, sd * (q.half - 0.15), 0, under(q) - 0.4), 0.09, 0.16, w(n * 13 + sd));
      }
    });
    yield;
    // the long span: a timber truss along each side, above the deck (posts 3 m apart, a top chord, diagonals to mid span)
    for (const sd of [1, -1]) {
      const O = HW + 0.2, TH = 2.7, k0 = SA.k, k1 = SB.k, mid = (k0 + k1) / 2;
      for (let k = k0; k < k1; k += 3) {
        const j = Math.min(k1, k + 3);
        bar(at(k, sd, O, -SLAB), at(k, sd, O, TH), 0.2, 0.2, w(k + sd));
        bar(at(k, sd, O, TH), at(j, sd, O, TH), 0.22, 0.24, w(k * 2 + sd));
        if ((k + j) / 2 < mid) bar(at(k, sd, O, TH), at(j, sd, O, 0), 0.1, 0.18, w(k * 3)); else bar(at(k, sd, O, 0), at(j, sd, O, TH), 0.1, 0.18, w(k * 3));
      }
      bar(at(k1, sd, O, -SLAB), at(k1, sd, O, TH), 0.2, 0.2, w(k1));
      // (a string of warm lamps under the top chord)
      for (let k = k0; k < k1; k++) tube(at(k, sd, O - 0.14, TH - 0.2), at(k + 1, sd, O - 0.14, TH - 0.2), 'pink');
    }
  }

  if (SCIFI === 22) {
    // a solid parapet, a slit of light along its inner face
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k++) {
      bar(at(k, sd, HW - 0.05, 0.55), at(k + 1, sd, HW - 0.05, 0.55), 0.3, 1.1, k % 4 ? STEEL : PALE);
      tube(at(k, sd, HW - 0.22, 0.8), at(k + 1, sd, HW - 0.22, 0.8), L(sd));
    }
    yield;
    // at each pier a wall under the deck and a monolith fin each side, rising 3.4 m past the deck and leaning out a little
    for (const q of piers) {
      const yu = under(q), big = q === SA || q === SB, up = big ? 5.2 : 3.4;
      prism(ring(q, -q.half, q.half, -0.35, 0.35, (a, l) => gy(q, a, l)), ring(q, -q.half, q.half, -0.35, 0.35, yu), LEG, false);
      for (const sd of [1, -1]) {
        const a0 = sd * (q.half + 0.12), a1 = sd * (q.half + 0.85);
        prism(ring(q, Math.min(a0, a1), Math.max(a0, a1), -1.3, 1.3, (a, l) => gy(q, a, l)), ring(q, Math.min(a0, a1 + sd * 0.35), Math.max(a0, a1 + sd * 0.35), -0.55, 0.55, top(q) + up), hh(q.k + sd) < 0.5 ? STEEL : PALE);
        tube(pp(q, a0 - sd * 0.03, 0, top(q) + 0.2), pp(q, a0 - sd * 0.03, 0, top(q) + up - 0.3), L(sd));
      }
      if (jobs.late()) yield;
    }
  }

  if (SCIFI === 23) {
    const ICE = [0xbfe9ff, 0xe3c8ff, 0xffd0ea, 0xc8fff0, 0xf2fbff];
    const ice = (n) => ICE[Math.floor(hh(n) * ICE.length)];
    // the railing: shards of glass of uneven height, a line of light at their feet
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k++) {
      const a = 0.75 + 0.9 * hh(k * 2 + sd), b = 0.75 + 0.9 * hh(k * 2 + sd + 1), m = 0.5 + 0.3 * hh(k * 5 + sd);
      const p0 = at(k, sd, RAIL, 0.04), p1 = at(k + 1, sd, RAIL, 0.04), pm = [p0[0] + (p1[0] - p0[0]) * m, p0[1], p0[2] + (p1[2] - p0[2]) * m];
      glass.pos.push(...p0, ...pm, ...[pm[0], pm[1] + a, pm[2]], ...[p0[0], p0[1] + a * 0.55, p0[2]]);
      glass.pos.push(...pm, ...p1, ...[p1[0], p1[1] + b * 0.5, p1[2]], ...[pm[0], pm[1] + b, pm[2]]);
      tube(at(k, sd, RAIL - 0.04, 0.05), at(k + 1, sd, RAIL - 0.04, 0.05), L(sd));
    }
    yield;
    // at each pier a cluster of crystals each side: spikes from the ground, some to the slab, some on past the deck's edge
    piers.forEach((q, n) => {
      for (const sd of [1, -1]) for (let i = 0; i < 5; i++) {
        const r = hh(n * 31 + i * 7 + sd), r2 = hh(n * 17 + i * 3 + sd + 9), sz = 0.35 + 0.45 * r;
        const a = sd * (q.half - 0.4 + 0.5 * i * 0.5), l = (r2 - 0.5) * 2.4, past = i >= 3;
        const apex = pp(q, sd * (past ? q.half + 0.5 + 0.5 * r : q.half - 0.6 * r), l * 0.4, past ? top(q) + 1.0 + 2.6 * r2 : under(q) + 0.02);
        const base = ring(q, Math.min(a - sz, a + sz) + (past ? sd * 0.9 : 0), Math.max(a - sz, a + sz) + (past ? sd * 0.9 : 0), l - sz, l + sz, (x, y) => gy(q, x, y));
        for (let e = 0; e < 4; e++) quad(apex, apex, base[(e + 1) % 4], base[e], ice(n * 13 + i * 5 + e + sd));
      }
      for (const sd of [1, -1]) beam(G, pp(q, sd * q.half, 0, gy(q, sd * q.half)), pp(q, sd * q.half, 0, under(q)), C(sd), 1.6);
    });
  }

  if (SCIFI === 24) {
    const ROCK = [0x2c2a3a, 0x232130, 0x353246, 0x1c1a26];
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k++) {
      glass.pos.push(...at(k, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, 0.9), ...at(k, sd, RAIL, 0.9));
      tube(at(k, sd, RAIL - 0.04, 0.05), at(k + 1, sd, RAIL - 0.04, 0.05), L(sd));
      tube(at(k, sd, RAIL, 0.9), at(k + 1, sd, RAIL, 0.9), L(sd));
    }
    for (const sd of [1, -1]) for (let k = 0; k < DN - 1; k++) {
      tube(at(k, sd, HW + 0.15, -SLAB - 0.03), at(k + 1, sd, HW + 0.15, -SLAB - 0.03), L(sd));
      if (UP[k] > 0.8) glowQuad(G, at(k, sd, HW + 0.05, -SLAB - 0.05), at(k + 1, sd, HW + 0.05, -SLAB - 0.05), at(k + 1, sd, 0, -SLAB - 0.05), at(k, sd, 0, -SLAB - 0.05), C(sd), C(sd), 0.28, 0.06);
    }
    yield;
    // no legs: under the deck at each pier an inverted pyramid of dark rock, hovering over a small rock and a beam of light
    piers.forEach((q, n) => {
      const yu = under(q), g = gy(q, 0) + 0.3, H = yu - g, tip = pp(q, 0, 0, g + Math.max(0.5, H * 0.38));
      const base = ring(q, -(q.half - 0.1), q.half - 0.1, -2.6, 2.6, yu);
      for (let e = 0; e < 4; e++) { quad(base[e], base[(e + 1) % 4], tip, tip, ROCK[(n + e) % 4]); tube(base[e], tip, e % 2 ? 'pink' : 'cyan'); }
      if (H > 1.6) {
        // (a rock floating under the tip: two pyramids base to base)
        const c = g + Math.max(0.5, H * 0.38) * 0.45, rr = 0.45 + 0.25 * hh(n), mid = ring(q, -rr, rr, -rr, rr, c), a = pp(q, 0, 0, c + rr * 1.5), b = pp(q, 0, 0, c - rr * 1.2);
        for (let e = 0; e < 4; e++) { quad(a, a, mid[(e + 1) % 4], mid[e], ROCK[(n + e + 1) % 4]); quad(mid[e], mid[(e + 1) % 4], b, b, ROCK[(n + e + 2) % 4]); }
      }
      beam(G, pp(q, 0, 0, g - 0.2), tip, n % 2 ? PINK_G : CYAN_G, 1.2);
    });
  }
}

// ---- the drafts' own parts (`?smbridge=1` and `2`): glass sides on slim posts, light along the deck's edges above and
// below, and leaning pylons where the trestles stood (the same places: the piers a car under the deck meets are as before)
function* sciFi(at, bar, tube, quad, h, glass, { RAIL, RAIL_H, LEG, PALE }) {
  const L = (sd) => (sd > 0 ? 'pink' : 'cyan');
  for (const sd of [1, -1]) {
    for (let k = RAILS[0]; k < RAILS[1]; k++) glass.pos.push(...at(k, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, RAIL_H), ...at(k, sd, RAIL, RAIL_H));
    for (let k = RAILS[0]; k <= RAILS[1]; k += 6) bar(at(k, sd, RAIL, 0), at(k, sd, RAIL, RAIL_H), 0.05, 0.05, PALE);
    // (and a line of light at the glass's foot, on the deck: what the driver sees of the edges)
    for (let k = RAILS[0]; k < RAILS[1]; k++) tube(at(k, sd, RAIL - 0.04, 0.05), at(k + 1, sd, RAIL - 0.04, 0.05), L(sd));
    // a strip of light along the slab's top edge, the whole bridge, and along its lower edge and under it where it flies
    for (let k = 0; k < DN - 1; k++) {
      tube(at(k, sd, HW + 0.15, -0.035), at(k + 1, sd, HW + 0.15, -0.035), L(sd));
      if (closedAt(k) && closedAt(k + 1)) continue;
      tube(at(k, sd, HW + 0.02, -SLAB - 0.03), at(k + 1, sd, HW + 0.02, -SLAB - 0.03), L(sd));
      tube(at(k, sd, HW - 0.6, -SLAB - 0.03), at(k + 1, sd, HW - 0.6, -SLAB - 0.03), L(sd));
    }
    if (jobs.late()) yield;
  }
  // the pylons: two slim legs leaning out from narrow feet to the slab's edges, a thin cap under the slab, a band of light
  // up each leg's outer face
  for (const [x, z, ax, az, half, s] of D.piers) {
    const cx = -az, cz = ax, tops = [];
    for (const sd of [1, -1]) {
      const fx = x + cx * sd * (half - 1.3), fz = z + cz * sd * (half - 1.3), tx = x + cx * sd * (half - 0.3), tz = z + cz * sd * (half - 0.3);
      const k = Math.min(DN - 1, Math.round(s)), sl = s + (tx - x) * DT[k][0] + (tz - z) * DT[k][1];
      const top = [tx, deckY(sl) - SLAB - 0.16, tz], foot = [fx, h(fx, fz) - 0.3, fz];
      tops.push(top);
      if (SCIFI < 10 || SCIFI >= 11) bar(foot, top, 0.22, 0.4, LEG);
      if (SCIFI === 16) tube([foot[0], foot[1], foot[2]], [top[0], top[1] - 0.05, top[2]], sd > 0 ? 'pink' : 'cyan');
      else { tube(foot, top, sd > 0 ? 'pink' : 'cyan'); beam(glass.glow, foot, top, sd > 0 ? PINK_G : CYAN_G, SCIFI === 10 ? 0.8 : 0.6); }
      const lx = (tx - fx), ly = top[1] - foot[1], lz = (tz - fz), ll = Math.hypot(lx, ly, lz);
      const o = 0.2, ox = cx * sd * o * (ly / ll), oy = -o * Math.hypot(lx, lz) / ll, oz = cz * sd * o * (ly / ll);
      const along = (f) => [foot[0] + lx * f + ox, foot[1] + ly * f + oy, foot[2] + lz * f + oz];
      tube(along(0.12), along(0.86), sd > 0 ? 'pink' : 'cyan');
    }
    if (SCIFI < 10 || SCIFI >= 11) bar(tops[0], tops[1], 0.32, 0.22, LEG);
    if (jobs.late()) yield;
  }
  if (SCIFI >= 10 && SCIFI <= 12) yield* bold(at, tube, glass.glow);
  if (SCIFI >= 13) yield* novel(at, tube, glass.glow);
  // (draft 5: fins down the slab's sides every 2 m, a rhythm of light and shade)
  if (SCIFI === 5) for (const sd of [1, -1]) for (let k = 0; k < DN; k += 2) { const SL = 0.62; bar(at(k, sd, HW + 0.12, 0.02), at(k, sd, HW + 0.12, -SL), 0.12, 0.22, PALE); }
  // (draft 4: a dark shadow gap along the slab's side, half way down)
  if (SCIFI === 4 || (SCIFI >= 6 && SCIFI < 10)) for (const sd of [1, -1]) for (let k = 0; k < DN - 1; k++) quad(at(k, sd, HW + 0.01, -0.22), at(k + 1, sd, HW + 0.01, -0.22), at(k + 1, sd, HW + 0.01, -0.3), at(k, sd, HW + 0.01, -0.3), PALE);
}
// the glow under the bridge on the ground: added light in a band under the deck where it is over 1.2 m up, pink on its
// left and cyan on its right, brightest under its middle and fading where it climbs high
function underGlow(h) {
  const p = [], c = [], ix = [], ACROSS = [-HW - 1.2, -HW * 0.55, 0, HW * 0.55, HW + 1.2], WEIGHT = [0, 0.8, 1, 0.8, 0];
  const pink = new THREE.Color(0xff7ad9), cyan = new THREE.Color(0x5fe6ff), cc = new THREE.Color();
  const most = SCIFI === 20 || SCIFI === 21 || SCIFI === 22 ? 0 : SCIFI === 10 || SCIFI === 24 ? 0.55 : SCIFI >= 11 ? 0.4 : DARK ? 0.3 : 0.2;
  let rows = 0;
  for (let k = 0; k < DN; k++) {
    const I = most * Math.max(0, Math.min(1, (UP[k] - LOW) / 1.2)) * Math.min(1, 3.6 / Math.max(UP[k], 0.1));
    for (let j = 0; j < ACROSS.length; j++) {
      const d = ACROSS[j], x = DP[k][0] + DT[k][1] * d, z = DP[k][1] - DT[k][0] * d;
      p.push(x, h(x, z) + 0.06, z);
      cc.copy(cyan).lerp(pink, (d / (HW + 1.2) + 1) / 2).multiplyScalar(I * WEIGHT[j]);
      c.push(cc.r, cc.g, cc.b);
    }
    if (rows) { const n = rows * 5, m = n - 5; for (let j = 0; j < 4; j++) ix.push(m + j, m + j + 1, n + j, m + j + 1, n + j + 1, n + j); }
    rows++;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  g.setIndex(ix);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  m.name = 'supermoto bridge underglow'; m.renderOrder = 3;
  return m;
}

export function createSupermoto(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  group.name = 'rapla supermoto';
  scene.add(group);
  let built = false, done = false, quads = 0;

  function* build() {
    const pos = [], col = [], uvs = [], idx = [], c = new THREE.Color();
    const A = new THREE.Vector3(), B = new THREE.Vector3(), Cc = new THREE.Vector3();
    // a flat four-cornered face (its own corners, so its light is its own)
    // (its grain: a piece of one of the picture's four tiles, as long and as high as the face is in metres, begun
    // somewhere else on every face so no two neighbours repeat)
    let turn = 7, defTile = STEEL_T;
    const quad = (p0, p1, p2, p3, hex, tile = defTile) => {
      const n = pos.length / 3;
      pos.push(...p0, ...p1, ...p2, ...p3);
      c.setHex(hex, THREE.SRGBColorSpace);
      for (let k = 0; k < 4; k++) col.push(c.r, c.g, c.b);
      const len = Math.hypot(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]), hgt = Math.hypot(p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]);
      const du = Math.min(1, len / TILE_M[tile][0]), dv = Math.min(1, hgt / TILE_M[tile][1]);
      turn = (Math.imul(turn, 1103515245) + 12345) >>> 0;
      const u0 = tile === HAZARD_T ? 0 : (1 - du) * ((turn >>> 8) % 97) / 96, v0 = tile !== STEEL_T ? 0 : dv < 0.6 ? 0.2 + (0.6 - dv) * ((turn >>> 16) % 89) / 88 : (1 - dv) * ((turn >>> 16) % 89) / 88;   // (a thin bar from the plate's middle, clear of its rusty edges)
      const U = (u) => ((tile & 1) + 0.02 + 0.96 * u) / 2, V = (v) => ((tile >> 1) + 0.02 + 0.96 * v) / 2;
      uvs.push(U(u0), V(v0), U(u0 + du), V(v0), U(u0 + du), V(v0 + dv), U(u0), V(v0 + dv));   // (the face's first edge is its top: the picture's rows run down)
      idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
      quads++;
    };
    // a bar from a to b, w wide and h deep (its four long faces)
    const bar = (a, b, w, h, hex) => {
      A.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize();
      B.set(0, 1, 0); if (Math.abs(A.y) > 0.9) B.set(1, 0, 0);
      Cc.crossVectors(A, B).normalize(); B.crossVectors(Cc, A).normalize();
      const at = (p, i, j) => [p[0] + Cc.x * i * w / 2 + B.x * j * h / 2, p[1] + Cc.y * i * w / 2 + B.y * j * h / 2, p[2] + Cc.z * i * w / 2 + B.z * j * h / 2];
      for (const [i0, j0, i1, j1] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) quad(at(a, i0, j0), at(b, i0, j0), at(b, i1, j1), at(a, i1, j1), hex);   // (its length along the grain)
    };
    // a deck point's edge: side 1 left, -1 right, d from the middle, dy over the deck's top
    const at = (k, side, d, dy) => [DP[k][0] + DT[k][1] * side * d, DP[k][2] + dy, DP[k][1] - DT[k][0] * side * d];
    let STEEL = 0x8a86a0, UNDER = 0x5e5a6c, PALE = 0xdcd7e0, LEG = 0x77728a, WALL = 0xb0abb8, SHEET = 0x8d899c, WHITE = 0xffffff, ARCH = 0x9a8fb8;
    if (SCIFI === 1) { STEEL = 0xeceaf2; UNDER = 0xd6d2e0; PALE = 0xf4f2f8; LEG = 0xeeecf3; WALL = 0xe2dfea; SHEET = 0xcfcbda; }
    if (SCIFI === 2) { STEEL = 0x3a3748; UNDER = 0x24222e; PALE = 0x55516a; LEG = 0x3d3a4c; WALL = 0x34313f; SHEET = 0x2a2834; }
    // (drafts, 18 Dec: 3 pastel two-tone, 4 pearl with graphite, 5 warm concrete with fins)
    if (SCIFI === 3) { STEEL = 0xc9a9e8; UNDER = 0x9c84c0; PALE = 0xffd9c8; LEG = 0xffc0d4; WALL = 0xc9a9e8; SHEET = 0x8e78b4; }
    if (SCIFI === 4) { STEEL = 0xf1eff4; UNDER = 0x2e2c38; PALE = 0x3a3846; LEG = 0x353341; WALL = 0xe9e6ee; SHEET = 0x26242f; }
    // (more drafts: 6 midnight navy, 7 sci-fi silver and violet, 8 black with pale edges, 9 deep plum)
    if (SCIFI === 6) { STEEL = 0x232a4a; UNDER = 0x161b33; PALE = 0x8fa6ff; LEG = 0x2a3256; WALL = 0x232a4a; SHEET = 0x12162a; }
    if (SCIFI === 7) { STEEL = 0xc7cbd8; UNDER = 0x3b2a5c; PALE = 0x7ff0ff; LEG = 0x9aa0b4; WALL = 0xc7cbd8; SHEET = 0x2e2148; }
    if (SCIFI === 8) { STEEL = 0x141418; UNDER = 0x0c0c10; PALE = 0xf2f0f6; LEG = 0x18181d; WALL = 0x141418; SHEET = 0x0a0a0d; }
    if (SCIFI === 9) { STEEL = 0x4a2846; UNDER = 0x2a1630; PALE = 0xffb8de; LEG = 0x553052; WALL = 0x4a2846; SHEET = 0x22122a; }
    if (SCIFI === 10) { STEEL = 0x1c1830; UNDER = 0x120f22; PALE = 0x2a2442; LEG = 0x1c1830; WALL = 0x1c1830; SHEET = 0x120f22; }
    if (SCIFI === 11) { STEEL = 0xd4d8e4; UNDER = 0x3a3156; PALE = 0x2a2640; LEG = 0xb8bccb; WALL = 0xd4d8e4; SHEET = 0x2e2648; }
    if (SCIFI === 12) { STEEL = 0xf6f2fb; UNDER = 0xe6dff2; PALE = 0xffffff; LEG = 0xf6f2fb; WALL = 0xf6f2fb; SHEET = 0xddd4ec; }
    if (SCIFI === 13) { STEEL = 0xe8d8f0; UNDER = 0x6a5a8c; PALE = 0xf6eefa; LEG = 0xd8c8e8; WALL = 0xe8d8f0; SHEET = 0x5a4c7a; }
    if (SCIFI === 14) { STEEL = 0xffb0c8; UNDER = 0x3a2650; PALE = 0x2a1c3a; LEG = 0x2e2040; WALL = 0xffb0c8; SHEET = 0x2a1c3a; }
    if (SCIFI === 15) { STEEL = 0xf2f4f8; UNDER = 0xdfe3ea; PALE = 0xffffff; LEG = 0xe8ebf0; WALL = 0xf2f4f8; SHEET = 0xd4d8e0; }
    if (SCIFI === 16) { STEEL = 0x15131e; UNDER = 0x0d0c14; PALE = 0x1d1a28; LEG = 0x15131e; WALL = 0x15131e; SHEET = 0x0d0c14; }
    if (SCIFI === 17) { STEEL = 0xe9e0ff; UNDER = 0xcfc2f2; PALE = 0xf7f2ff; LEG = 0xd9ceff; WALL = 0xe9e0ff; SHEET = 0xc4b6ec; }
    if (SCIFI === 20) { STEEL = 0xf2f1f6; UNDER = 0xd9d6e2; PALE = 0xfafafa; LEG = 0xeeedf3; WALL = 0xf2f1f6; SHEET = 0xcfcbda; }
    if (SCIFI === 21) { STEEL = 0x8a5a36; UNDER = 0x5e3c24; PALE = 0xb98a58; LEG = 0x7a4e2e; WALL = 0x8a5a36; SHEET = 0x6b4428; defTile = SHEET_T; }
    if (SCIFI === 22) { STEEL = 0xb9b4ae; UNDER = 0x8d8882; PALE = 0xcfcac4; LEG = 0xaaa59f; WALL = 0xb9b4ae; SHEET = 0x7f7a75; defTile = CONCRETE_T; }
    if (SCIFI === 23) { STEEL = 0xd8ecff; UNDER = 0xa9b8e6; PALE = 0xf0f8ff; LEG = 0xc8e0ff; WALL = 0xd8ecff; SHEET = 0x98a6d8; }
    if (SCIFI === 24) { STEEL = 0x24222e; UNDER = 0x15141c; PALE = 0x34313f; LEG = 0x24222e; WALL = 0x24222e; SHEET = 0x121118; }
    if (SCIFI === 5) { STEEL = 0xcbc3bb; UNDER = 0x9d958f; PALE = 0xe8e2dc; LEG = 0xbdb4ab; WALL = 0xc4bcb4; SHEET = 0x8f8882; }
    // the slab: its sides and its underside (not where the closed ends' walls take over)
    for (let k = 0; k < DN - 1; k++) {
      for (const s of [1, -1]) {
        if (SCIFI === 13) quad(at(k, s, HW, 0), at(k + 1, s, HW, 0), at(k + 1, s, HW, -SLAB), at(k, s, HW, -SLAB), iri(k / 24 + (s > 0 ? 0 : 0.3)));
        else if (SCIFI === 14) for (let b = 0; b < 4; b++) { const y0 = -SLAB * b / 4, y1 = -SLAB * (b + 1) / 4 + 0.03; quad(at(k, s, HW, y0), at(k + 1, s, HW, y0), at(k + 1, s, HW, y1), at(k, s, HW, y1), [0xffb070, 0xff7aa8, 0xd062d8, 0x7a5ee0][b]); }
        else quad(at(k, s, HW, 0), at(k + 1, s, HW, 0), at(k + 1, s, HW, -SLAB), at(k, s, HW, -SLAB), STEEL);
        // (an edge girder's two flanges stand out from the slab's side: a shadow line along the whole bridge)
        for (const dy of [0.02, -SLAB]) {
          quad(at(k, s, HW, dy), at(k + 1, s, HW, dy), at(k + 1, s, HW + 0.13, dy), at(k, s, HW + 0.13, dy), dy > 0 ? PALE : UNDER);
          quad(at(k, s, HW + 0.13, dy), at(k + 1, s, HW + 0.13, dy), at(k + 1, s, HW + 0.13, dy - 0.07 * Math.sign(dy + 0.1)), at(k, s, HW + 0.13, dy - 0.07 * Math.sign(dy + 0.1)), STEEL);
        }
      }
      if (!closedAt(k) || !closedAt(k + 1)) quad(at(k, 1, HW, -SLAB), at(k + 1, 1, HW, -SLAB), at(k + 1, -1, HW, -SLAB), at(k, -1, HW, -SLAB), SHEET, SHEET_T);
      if (jobs.late()) yield;
    }
    // the railings: a kick plate, posts 2 m apart, two rails; over the long span diagonals between the posts
    const RAIL = HW - 0.08, RAIL_H = 1.05;
    const [spanA, spanB] = D.piers.filter((q) => Math.abs(q[4] - HW) > 0.05).map((q) => q[5]);
    for (const s of SCIFI ? [] : [1, -1]) {
      for (let k = RAILS[0]; k < RAILS[1]; k++) quad(at(k, s, RAIL, 0.32), at(k + 1, s, RAIL, 0.32), at(k + 1, s, RAIL, 0), at(k, s, RAIL, 0), WHITE, HAZARD_T);
      for (let k = RAILS[0]; k <= RAILS[1]; k += 2) {
        const j = Math.min(RAILS[1], k + 2);
        bar(at(k, s, RAIL, 0), at(k, s, RAIL, RAIL_H), 0.08, 0.08, PALE);
        if (j === k) continue;
        bar(at(k, s, RAIL, RAIL_H), at(j, s, RAIL, RAIL_H), 0.09, 0.09, PALE);
        bar(at(k, s, RAIL, 0.68), at(j, s, RAIL, 0.68), 0.06, 0.06, PALE);
        if (spanA !== undefined && DS[k] >= spanA - 1 && DS[j] <= spanB + 1) bar(at(k, s, RAIL, (k / 2) % 2 ? RAIL_H : 0.32), at(j, s, RAIL, (k / 2) % 2 ? 0.32 : RAIL_H), 0.06, 0.06, PALE);
        if (jobs.late()) yield;
      }
    }
    // over the long span a bowstring arch each side, outside the railing on the edge girder: its rib, hangers to the deck,
    // braces across where a bus passes under them, and a tube of light along each rib and each top rail (Martin: "no
    // depth, details and grain ... perhaps convert it to a more virtual cool looking bridge")
    const neon = { pink: [], cyan: [] };
    const tube = (a, b, which) => { const n = pos.length, nc = col.length, nu = uvs.length, m = idx.length; bar(a, b, 0.05, 0.05, WHITE); neon[which].push(...pos.splice(n)); col.length = nc; uvs.length = nu; idx.length = m; quads -= 4; };
    if (spanA !== undefined && !SCIFI) {
      const ka = DS.findIndex((v) => v >= spanA - 0.5), kb = DS.findIndex((v) => v >= spanB + 0.5), ARCH_H = 4.6, OUT = HW + 0.2;
      const rise = (k) => { const t = (k - ka) / (kb - ka); return 4 * ARCH_H * t * (1 - t); };
      for (const sd of [1, -1]) {
        for (let k = ka; k < kb; k++) {
          bar(at(k, sd, OUT, rise(k)), at(k + 1, sd, OUT, rise(k + 1)), 0.2, 0.3, ARCH);
          tube(at(k, sd, OUT + 0.14, rise(k)), at(k + 1, sd, OUT + 0.14, rise(k + 1)), sd > 0 ? 'pink' : 'cyan');
          if (k > ka && (k - ka) % 2 === 0) bar(at(k, sd, OUT, 0), at(k, sd, OUT, rise(k) - 0.12), 0.06, 0.06, PALE);
        }
        // (its feet: a plate on the girder)
        for (const k of [ka, kb]) bar(at(k, sd, OUT, -SLAB), at(k, sd, OUT, 0.25), 0.5, 0.34, LEG);
        if (jobs.late()) yield;
      }
      for (let k = ka + 2; k <= kb - 2; k += 2) {
        if (rise(k) < 4.0) continue;
        bar(at(k, 1, OUT, rise(k)), at(k, -1, OUT, rise(k)), 0.12, 0.16, ARCH);
        if (rise(k + 2) >= 4.0) { bar(at(k, 1, OUT, rise(k)), at(k + 2, -1, OUT, rise(k + 2)), 0.05, 0.05, PALE); bar(at(k, -1, OUT, rise(k)), at(k + 2, 1, OUT, rise(k + 2)), 0.05, 0.05, PALE); }
      }
    }
    for (const sd of [1, -1]) for (let k = RAILS[0]; k < RAILS[1]; k++) tube(at(k, sd, RAIL + 0.07, RAIL_H), at(k + 1, sd, RAIL + 0.07, RAIL_H), sd > 0 ? 'pink' : 'cyan');
    yield;
    // the trestles: two legs, a beam under the slab, a cross between the legs, a concrete foot under each leg
    const h = (x, z) => world.heightAt(x, z);
    const glass = { pos: [], glow: { pos: [], col: [], ix: [] } };
    if (SCIFI >= 20) yield* redo(at, bar, tube, quad, h, glass, { PALE, LEG, UNDER, STEEL });
    else if (SCIFI) yield* sciFi(at, bar, tube, quad, h, glass, { RAIL, RAIL_H, LEG, PALE, WALL });
    for (const [x, z, ax, az, half, s] of SCIFI ? [] : D.piers) {
      const cx = -az, cz = ax, leg = [];
      for (const sd of [1, -1]) {
        const lx = x + cx * sd * (half - 0.35), lz = z + cz * sd * (half - 0.35);
        // (the deck's underside over this leg: a trestle that lies along the track is not square to the bridge)
        const k = Math.round(s), sl = s + (lx - x) * DT[Math.min(DN - 1, k)][0] + (lz - z) * DT[Math.min(DN - 1, k)][1];
        const top = deckY(sl) - SLAB, g = h(lx, lz) - 0.3;
        leg.push([[lx, g, lz], [lx, top - 0.28, lz]]);
        bar(leg[leg.length - 1][0], [lx, top, lz], 0.3, 0.3, LEG);
        {
          const f = 0.42, y0 = g, y1 = h(lx, lz) + 0.28, cn = [[-f, -f], [f, -f], [f, f], [-f, f]].map(([i, j]) => [lx + ax * i + cx * j, lz + az * i + cz * j]);
          for (let q = 0; q < 4; q++) { const a = cn[q], b = cn[(q + 1) % 4]; quad([a[0], y1, a[1]], [b[0], y1, b[1]], [b[0], y0, b[1]], [a[0], y0, a[1]], WALL, CONCRETE_T); }
          quad([cn[0][0], y1, cn[0][1]], [cn[1][0], y1, cn[1][1]], [cn[2][0], y1, cn[2][1]], [cn[3][0], y1, cn[3][1]], WALL, CONCRETE_T);
        }
      }
      bar([leg[0][1][0] + cx * 0.35, leg[0][1][1] + 0.14, leg[0][1][2] + cz * 0.35], [leg[1][1][0] - cx * 0.35, leg[1][1][1] + 0.14, leg[1][1][2] - cz * 0.35], 0.34, 0.28, LEG);
      const lift = (q, f) => [q[0][0], q[0][1] + 0.5 + (q[1][1] - q[0][1] - 0.7) * f, q[0][2]];
      bar(lift(leg[0], 0), lift(leg[1], 1), 0.1, 0.1, LEG);
      bar(lift(leg[0], 1), lift(leg[1], 0), 0.1, 0.1, LEG);
      if (jobs.late()) yield;
    }
    yield;
    // the closed ends: walls from the slab down into the ground along both sides, and across where each stops
    for (const [a, b] of SCIFI ? [] : ENDS) {
      for (let k = a; k < b; k++) {
        for (const s of [1, -1]) {
          const p = at(k, s, HW - 0.02, -SLAB), q = at(k + 1, s, HW - 0.02, -SLAB);
          const gp = Math.min(p[1], h(p[0], p[2]) - 0.4), gq = Math.min(q[1], h(q[0], q[2]) - 0.4);
          if (gp < p[1] || gq < q[1]) quad(p, q, [q[0], gq, q[2]], [p[0], gp, p[2]], WALL, CONCRETE_T);
        }
        if (jobs.late()) yield;
      }
    }
    for (const k of SCIFI ? [] : [ENDS[0][1], ENDS[1][0]]) {
      const p = at(k, 1, HW - 0.02, -SLAB), q = at(k, -1, HW - 0.02, -SLAB);
      quad(p, q, [q[0], h(q[0], q[2]) - 0.4, q[2]], [p[0], h(p[0], p[2]) - 0.4, p[2]], WALL, CONCRETE_T);
    }
    yield;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    yield 'frame';
    const grain = SCIFI && SCIFI !== 21 && SCIFI !== 22 ? null : grainAtlas(phone ? 64 : 128);       // (the drafts are clean painted panels: no grain)
    yield 'frame';
    const frame = new THREE.Mesh(geo, SCIFI === 15 ? new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 1, roughness: 0.14, envMapIntensity: 1.3, side: THREE.DoubleSide }) : SCIFI === 13 ? new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.15, roughness: 0.22, envMapIntensity: 1.0, side: THREE.DoubleSide }) : new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide }));
    frame.name = 'supermoto bridge'; frame.castShadow = shadows; frame.receiveShadow = shadows;
    group.add(frame);
    // the tubes of light: unlit, so the picture's finish lets them glow (pastel pink and cyan, the game's own two)
    for (const [which, hex] of [['pink', 0xffa6e6], ['cyan', 0x9defff]]) {
      const g = new THREE.BufferGeometry(), ix = [];
      for (let n = 0; n < neon[which].length / 3; n += 4) ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
      g.setAttribute('position', new THREE.Float32BufferAttribute(neon[which], 3));
      g.setIndex(ix);
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: hex, side: THREE.DoubleSide, fog: true }));
      m.name = 'supermoto bridge light ' + which;
      group.add(m);
    }
    if (SCIFI) {
      // the glass sides: one faint sheet each, flat (drawn in one go)
      const g = new THREE.BufferGeometry(), ix = [];
      for (let n = 0; n < glass.pos.length / 3; n += 4) ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
      g.setAttribute('position', new THREE.Float32BufferAttribute(glass.pos, 3));
      g.setIndex(ix); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: DARK ? 0xc9a8ff : 0xbfeaff, emissive: DARK ? 0x2a1640 : 0x10242c, transparent: true, opacity: DARK ? 0.34 : 0.28, depthWrite: false, side: THREE.DoubleSide }));
      m.name = 'supermoto bridge glass'; m.renderOrder = 2;
      group.add(m);
      // the glow under it on the ground: added light, brightest under the deck's middle and where it flies low
      const u = underGlow(h);
      group.add(u);
      if (glass.glow.pos.length) {
        const gg = new THREE.BufferGeometry();
        gg.setAttribute('position', new THREE.Float32BufferAttribute(glass.glow.pos, 3));
        gg.setAttribute('color', new THREE.Float32BufferAttribute(glass.glow.col, 3));
        gg.setIndex(glass.glow.ix);
        const gm = new THREE.Mesh(gg, fogBlack(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: true, toneMapped: false, side: THREE.DoubleSide })));
        gm.name = 'supermoto bridge aura'; gm.renderOrder = 3;
        group.add(gm);
      }
    }
    yield 'frame';
    // its gravel top: the ground's own gravel picture at the ground's size (Martin, 18 Dec 2026: "make the rapla bridge
    // gravel look like any other gravel right aside it"; a tile of its own before, redder and a speckle of single pixels)
    {
      const p = [], uv = [], ix = [], W = HW - 0.1;
      for (let k = 0; k < DN; k++) {
        p.push(...at(k, 1, W, 0.012), ...at(k, -1, W, 0.012));
        uv.push(0, DS[k] / 2.4, (2 * W) / 2.4, DS[k] / 2.4);
        if (k) { const n = k * 2; ix.push(n - 2, n - 1, n, n - 1, n + 1, n); }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(ix);
      g.computeVertexNormals();
      const top = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: gravelPicture(), side: THREE.DoubleSide }));
      top.name = 'supermoto bridge gravel'; top.receiveShadow = shadows; top.castShadow = shadows;
      group.add(top);
    }
    yield;
    // the timing line: white across the gravel, on the ground's own heights
    {
      const i = SM.finish, l = SM.L[i], r = SM.R[i], tx = -NZ[i], tz = NX[i], p = [], ix = [], M = 12;
      for (let k = 0; k <= M; k++) {
        const x = l[0] + (r[0] - l[0]) * k / M, z = l[1] + (r[1] - l[1]) * k / M;
        for (const d of [-0.2, 0.2]) { const px = x + tx * d, pz = z + tz * d; p.push(px, h(px, pz) + 0.035, pz); }
        if (k) { const n = k * 2; ix.push(n - 2, n - 1, n, n - 1, n + 1, n); }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
      g.setIndex(ix);
      g.computeVertexNormals();
      const line = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xeeece6, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      line.name = 'supermoto timing line'; line.receiveShadow = shadows;
      group.add(line);
    }
    yield;
    // and the game's black gantry over it (Martin 17 Dec 2026: "add the black arch, going over the sides like 1m inside the
    // arch"): its towers' inner faces 1 m outside each border, plain black as the Audru rallycross's finish (no neon lines,
    // no flame cannons), one mesh and the towers solid (src/race/arch.js)
    // (the right tower further out since the same morning, SM_FIN_OUT_R m past the border, Martin: "move the right post
    // more outward. everything that passes through is not penalized": the lap's rules take that room as the course's)
    {
      const i = SM.finish, a = SM.L[i], b = SM.R[i], wl = Math.hypot(a[0] - b[0], a[1] - b[1]);
      const nx = (a[0] - b[0]) / wl, nz = (a[1] - b[1]) / wl, l = wl + ARCH_OUT, r = -SM_FIN_OUT_R, mid = (l + r) / 2;
      buildArch({ group, world, x: b[0] + nx * mid, z: b[1] + nz * mid, tx: nz, tz: -nx, half: (l - r) / 2, neon: true, lines: false });
    }
    yield;
    // the lorry tyres: the one shape, three high, stood so deep that one shows
    {
      const im = tyres.mesh(TYRES.map((t) => ({ x: t.x, y: h(t.x, t.z) - 0.05 - 2 * LORRY_T, z: t.z, road: [t.nx, t.nz], colour: BLACK, hit: 0.5, dirt: 0.9 })), 71, lorryStack());
      im.castShadow = shadows;
      group.add(im);
      looseTyres(scene);
    }
    yield;
    // the ski pyramids inside the second bend (the rallycross's own file, loaded only here)
    {
      let make = null;
      import('../../race/rxridges.js').then((m) => { make = m.createRidges; });
      while (!make) yield 'wait';
      ridges = make({ group, spots: RIDGES, groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: 420, phone, shadows, colours: RIDGE_COLOURS, glow: 0.28, name: 'supermoto ski pyramids' });
    }
    done = true;
  }

  let ridges = null;
  return {
    info: () => ({ built, done, quads, deck: DN, ends: ENDS, ridges: ridges ? ridges.count : 0, knocked: ridges ? ridges.knocked : 0 }),
    get ridgeList() { return ridges; },
    // every frame: our car (null while watching somebody) and the others drawn near, as the rallycross's ridges
    ridges(car, dt, others) {
      if (!ridges) return;
      const o = others && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < 420 ? others() : null;
      ridges.update(car, dt, o);
    },
    resetRidges() { ridges?.reset(); },
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![DP[0], DP[DN >> 1], DP[DN - 1], P[SM.finish]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'rapla supermoto bridge');
    },
  };
}
