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
import { still, oneGo } from '../../still.js';
import { RAPLA_LAP } from '../../race/circuit.js';
import { RAPLA, RPL_PREVIEW } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { gravelPicture } from '../terrain.js';
import { givingWall, looseTyres, wallRows, wallBack } from '../tln/tyredraw.js';
import { lorryStack, roadSideOf, BLACK, WHITE as TYRE_WHITE, RED as TYRE_RED, LORRY_R, LORRY_T } from '../tln/tyrewear.js';
import { WRAP_R } from './wraps.js';
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, gantryLift } from '../prn/audruads.js';
import { SM_FIN_OUT_R } from '../../race/smrules.js';
import SM from '../../race/raplasm.json';
import KART_LAP from '../../race/rapla.json';
import { createRxHalo } from '../prn/rxhalo.js';
import { createSmLine } from './smline.js';
import { askTracks, baleForms, setBridge, setGantry, setStones } from './trackblend.js';

const P = SM.pts, N = P.length, G0 = Math.round(SM.gravel[0]), D = SM.deck, D0 = D.from, D1 = D.to, DP = D.pts, DN = DP.length;
const CENTRE = [-45, 25];
// the bridge's look (Martin, 15 Dec 2026: "any ideas how to convert the bridge to something more sci-fi looking?", then of
// a list of five: "perhaps some sort of 1&2 combined?", and of two drafts he picked the white one): a floating white
// bridge, glass sides with light along the deck's edges (pink on its left, cyan on its right), slim leaning pylons in
// matte white where the trestles stood, a glow on the ground under the deck. `?smbridge=0` the steel arch bridge it
// replaced, `?smbridge=2` the draft in dark graphite.
const SCIFI = typeof location === 'undefined' ? 0 : +((/[?&]smbridge=(\d)/.exec(location.search) || [])[1] ?? 1);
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
// what a car meets of the white bridge where it is drawn (Martin, 20 Dec 2026: "make the rapla bridge barriers actually be the
// size they looklike"): a car's side stops this far in from the slab's edge on the deck, at the glass (drawn 0.08 in) and a
// few centimetres for a car's mirrors, where the steel bridge's railing stood 0.3 in; a pylon's leg is this thick along the
// bridge (half; drawn 0.22 to 0.24), and the margin the physics asks a pier with is given back but for 5 cm
const RAIL_IN = SCIFI ? 0.15 : 0.3, LEG_HALF = 0.12, PIER_GIVE = 0.2;
// and the glass (the steel bridge's railing) holds a car only while it is lower than the glass's top: the physics asks
// from 0.4 m over the wheels, so a car whose tyres are over the top flies over it (Martin, 20 Dec 2026: "make the rapla
// bridge barrier as high as it seems. more powerful cars can jump off the bridge if takeoff at an angle"; it held a car
// 8 m over the deck)
const GLASS_H = 1.05;
// m: where the deck is lower than this over the ground a car is kept from under its sides (the white bridge's ends are open
// since 16 Dec 2026, Martin: "remove the full supports in the beginning and end and only use the light shafts", so this
// is the slab itself to a car: under it a car's roof meets the slab; the steel bridge, ?smbridge=0, keeps its walls)
const FILL = SCIFI ? 1.75 : 2.3;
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
// ---- the bridge's top under a point for the worn line (smline.js): on the deck (within ON of its middle) its top and
// deckTop.on true; beside it, where it stands over 0.3 m above the ground, its top too with .on false (nothing drawn
// there, and no sheet down to the ground); NaN elsewhere
const DBOX = (() => { let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (const q of DP) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); } return [x0 - 12, z0 - 12, x1 + 12, z1 + 12]; })();
function deckTop(x, z) {
  deckTop.on = false;
  if (x < DBOX[0] || x > DBOX[2] || z < DBOX[1] || z > DBOX[3]) return NaN;
  let best = Infinity, k = -1;
  for (let j = 0; j < DN; j++) { const dx = x - DP[j][0], dz = z - DP[j][1], d = dx * dx + dz * dz; if (d < best) { best = d; k = j; } }
  const dx = x - DP[k][0], dz = z - DP[k][1], along = dx * DT[k][0] + dz * DT[k][1], side = Math.abs(dx * DT[k][1] - dz * DT[k][0]);
  if ((k === 0 && along < -0.5) || (k === DN - 1 && along > 0.5)) return NaN;
  const y = deckY(DS[k] + along);
  if (side < HW - 0.6) { deckTop.on = true; return y; }
  return side < 12 && UP[k] > 0.3 ? y : NaN;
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
  const EDGE = [-0.5, 1.2], BANDS = 8;
  // Under the deck's low ends the gravel is as wide as the deck (3.2 m a side for the course's 2.5) and ends in a tongue
  // under it, not in a straight cut across at the deck's start: the deck's top fades in over its first metres, and what
  // shows through and beside it there is the ground (Martin, 19 Dec 2026: "a bit of greenery seen and hence also straight
  // gravel cut seen")
  const WIDER = 0.9, TONGUE = 4, pinch = (u) => WIDER - (2.9 + WIDER + EDGE[0]) * smooth(u);
  const more = [
    (i) => (i <= D0 + 4 ? WIDER * smooth((i - (D0 - 6)) / 6) : pinch((i - (D0 + 4)) / TONGUE)),
    (i) => (i >= lowFrom ? WIDER : pinch((lowFrom - i) / TONGUE)),
  ];
  const runs = [[FROM, D0 + 4 + TONGUE, more[0]], [lowFrom - TONGUE, D1 - 1, more[1]]];
  const wob = (i, k) => 0.5 + 0.5 * Math.sin(i * 0.31 + k * 2.3) * Math.cos(i * 0.117 + k * 0.7);
  for (const [a, b, add] of runs) {
    const ring = [];
    for (let i = a; i <= b; i++) ring.push(out(SM.L, i, EDGE[0] + add(i)));
    for (let i = b; i >= a; i--) ring.push(out(SM.R, i, EDGE[0] + add(i)));
    over.push({ cover: '#00f', outer: ring });
    // its edges fade out onto the grass (the cover's blue from 0.68 to 0.32 in bands: the ground's shader eases gravel in
    // over the blues 0.44 to 0.56, src/world/terrain.js), the outer edge wavering a little
    for (const [B, k] of [[SM.L, 0], [SM.R, 1]]) {
      for (let q = 0; q < BANDS; q++) {
        const at = (u) => (i) => add(i) + EDGE[0] + (EDGE[1] + 0.4 * (wob(i, k) - 0.5) - EDGE[0]) * u;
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
const RIDGE_OUT = SOFT + 0.95;                     // m past the border: the gravel's paint ends, then half a ridge's room and
// half a metre more (Martin 19 Dec 2026: "Move the ski boxes half a meter away from the road")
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

// ---- more of them, and a black and white tyre wall (Martin 19 Dec 2026, blue and yellow lines on three pictures:
// "the blue lines are the ski pyramids and the yello line shoud lbe a black/white tire wall"): rows of the same ridges
// evenly along the gravel, on the outside of the first bend where it leaves the kart track and before the arch, on its
// inside on to the arch and past it, on the outside of the second bend in the wood and of the last hairpin; and a tyre
// wall of the Pirita lap's stacks, white and red in turn (black and white at first), in the grass between the first bend and the kart track
// from, to, side (1 the left), m past that border
const ROWS = [[1, 15, -1, 3.1], [42, 52, -1, RIDGE_OUT], [44, 61, 1, RIDGE_OUT], [86, 107, -1, RIDGE_OUT], [210, 226, -1, RIDGE_OUT]];
const ROW_STEP = 2.6;
// the kart track: how far a point is past its edge (< 0 on it)
const KP = KART_LAP.pts, KN = KP.length;
function pastKart(x, z) {
  let best = Infinity;
  for (let i = 0; i < KN; i++) {
    const a = KP[i], b = KP[(i + 1) % KN], ex = b[0] - a[0], ez = b[1] - a[1], l2 = ex * ex + ez * ez || 1;
    const u = Math.max(0, Math.min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / l2));
    best = Math.min(best, Math.hypot(x - a[0] - ex * u, z - a[1] - ez * u) - KART_LAP.hw[i]);
  }
  return best;
}
// the timing arch's towers (built in the job below: their inner faces ARCH_OUT and SM_FIN_OUT_R m past the borders)
const TOWERS = (() => {
  const i = SM.finish, a = SM.L[i], b = SM.R[i], l = Math.hypot(a[0] - b[0], a[1] - b[1]), nx = (a[0] - b[0]) / l, nz = (a[1] - b[1]) / l;
  return [[a[0] + nx * (ARCH_OUT + 0.5), a[1] + nz * (ARCH_OUT + 0.5)], [b[0] - nx * (SM_FIN_OUT_R + 0.5), b[1] - nz * (SM_FIN_OUT_R + 0.5)]];
})();
// the wall: its front line from course point W_FROM to W_TO, OFF m past the right border at each end and between
const W_FROM = 19, W_TO = 41, W_OFF = [6.8, 3.4];
const TW_LINE = (() => {
  const line = [];
  for (let i = W_FROM; i <= W_TO; i++) {
    const t = (i - W_FROM) / (W_TO - W_FROM), o = W_OFF[0] + (W_OFF[1] - W_OFF[0]) * smooth(t);
    line.push([SM.R[i][0] - NX[i] * o, SM.R[i][1] - NZ[i] * o]);
  }
  // a stack every 0.66 m along it
  const out = [];
  let need = 0;
  for (let j = 1; j < line.length; j++) {
    const a = line[j - 1], b = line[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    while (need <= l) { const f = need / (l || 1); out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); need += 0.66; }
    need -= l;
  }
  return out;
})();
const ROW_RIDGES = ROWS.flatMap(([a, b, side, off]) => {
  const B = side > 0 ? SM.L : SM.R, edge = [];
  for (let i = a; i <= b; i++) edge.push([B[i][0] + NX[i] * side * off, B[i][1] + NZ[i] * side * off]);
  const out = [];
  let need = 0.7;
  for (let j = 1; j < edge.length; j++) {
    const p = edge[j - 1], q = edge[j], l = Math.hypot(q[0] - p[0], q[1] - p[1]);
    while (need <= l) { const f = need / (l || 1); out.push({ x: p[0] + (q[0] - p[0]) * f, z: p[1] + (q[1] - p[1]) * f, yaw: Math.atan2(q[0] - p[0], q[1] - p[1]) }); need += ROW_STEP; }
    need -= l;
  }
  return out;
}).filter((r) => {
  const ex = Math.sin(r.yaw) * 0.65, ez = Math.cos(r.yaw) * 0.65;
  return [[r.x - ex, r.z - ez], [r.x, r.z], [r.x + ex, r.z + ez]].every(([x, z]) => find(x, z).out > 0.45 && pastKart(x, z) > 1.5
    && TOWERS.every((t) => Math.hypot(t[0] - x, t[1] - z) > 1.6) && TW_LINE.every((t) => Math.hypot(t[0] - x, t[1] - z) > 1.2)
    && TYRES.every((t) => Math.hypot(t.x - x, t.z - z) > LORRY_R + 1) && APEX_AT.every((t) => Math.hypot(t.x - x, t.z - z) > WRAP_R + 1.2));
});
for (const r of ROW_RIDGES) if (RIDGES.every((o) => Math.hypot(o.x - r.x, o.z - r.z) > 1.9)) RIDGES.push(r);
// the wall's stacks: one row, a hard back behind it (src/world/tln/rummukurv.js's way), the way back away from the gravel
const wallOut = (k) => { const [x, z] = roadSideOf(TW_LINE, k, 1); return [-x, -z]; };
const WALL_ROWS = wallRows(TW_LINE, wallOut, () => 1);
{
  let seed = 19;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (const st of WALL_ROWS.stacks) { st.jx = (rnd() - 0.5) * 0.06; st.jz = (rnd() - 0.5) * 0.06; st.yaw = rnd() * 6.283; st.short = rnd() < 0.12; }
}
let wall = null;


let deck = null;
// before the map squares load (main.js, after raplaWorld: this wraps the kart track's own answer of what a wheel is on)
export function smWorld(world) {
  // no tree on the course or within 2 m of it (the wood it runs through was filled in by the map's bake), none under the bridge
  world.addClearing({ test: (x, z) => { if (!inBox(x, z)) return false; const w = find(x, z); return w.i >= FROM - 6 && w.out < 2; }, bushes: true });
  paint(world.vectors);
  // the deck (stations a metre apart; heights from its left edge to its right: level across)
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const q of DP) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); }
  deck = { kind: 1, hw: HW, pts: DP.map(([x, z, y]) => [x, z, y, y]), ws: null, rs: null, wall: 0, pr: null, rail: RAILS, w: 0, land: 0, b: '', name: 'supermoto bridge', own: true, ri: RAIL_IN, railH: GLASS_H + 0.4, os: 0, nr: 0, scrub: RAIL_SCRUB,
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
  // the trestles: only a car under the deck meets them. The white bridge's pylons are two slim legs leaning out to the
  // slab's edges (sciFi below), and a car meets those legs where they stand at its own height, not a wall across the whole
  // deck (Martin, 20 Dec 2026: "make the rapla bridge barriers actually be the size they looklike"); where the deck is too
  // low to drive under (its ends) the pylon stays a wall, as the slab is to a car's roof there
  for (const [x, z, ax, az, half, s] of D.piers) {
    const k = Math.min(DN - 1, Math.round(s)), H = UP[k] - SLAB - 0.16;
    if (!SCIFI || UP[k] < FILL) { piers.push([x, z, ax, az, half, deckY(s)]); continue; }
    const cx = -az, cz = ax, foot = half - 1.3, top = half - 0.3;
    // (the leg's middle from the ground to a car's roof, 1.5 m, and half its own width, 0.21, to each side of that)
    const at = (h) => foot + (top - foot) * (h + 0.3) / (H + 0.3), a = at(0), b = at(1.5), mid = (a + b) / 2;
    for (const sd of [1, -1]) piers.push([x + cx * sd * mid, z + cz * sd * mid, ax, az, (b - a) / 2 + 0.21, deckY(s), LEG_HALF, PIER_GIVE]);
  }
  tyres = givingWall(world, TYRES.map((t) => ({ x: t.x, z: t.z, bx: -t.nx, bz: -t.nz, room: 0.3, top: false })), 'rapla supermoto tyres', LORRY);
  wall = givingWall(world, WALL_ROWS.stacks, 'rapla supermoto tyre wall');
  world.addSolids(wallBack(TW_LINE, wallOut, WALL_ROWS.depth, 5));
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
const CONCRETE_A = 0.8;   // how solid the white bridge's concrete is drawn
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

// a colour made lighter or darker, and a number's own share of 0 to 1 (for shades that differ from part to part)
const shade = (hex, f) => { const r = Math.min(255, ((hex >> 16) & 255) * f), g = Math.min(255, ((hex >> 8) & 255) * f), b = Math.min(255, (hex & 255) * f); return (Math.round(r) << 16) | (Math.round(g) << 8) | Math.round(b); };
const hash1 = (n) => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };

// ---- the glass sides crack where a car hits them, and never break (Martin, 19 Dec 2026: "the bridge railing in
// supermoto. if i hit it then let it crack, but not fully break. make sure that a bit of speed is scrubbed of if a player
// wants to ride rthe railing"). One piece of CRACKS quads lying on the glass, flat until used, one small picture of two
// crack stars; a hit beside an old crack widens that one, the oldest is used again when all are out. The scrubbing is
// the deck's `scrub` (world.railPush, physics.js): rubbing along the railing takes off speed as the car leans on it.
const CRACKS = 24, RAIL_AT = HW - 0.08, RAIL_SCRUB = 0.3, CRACK_V = 2;
function crackPicture(T) {
  const cv = document.createElement('canvas');
  cv.width = T * 2; cv.height = T;
  const cx = cv.getContext('2d');
  let seed = 9173;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
  cx.lineCap = 'round';
  for (let v = 0; v < 2; v++) {
    const ox = v * T + T * 0.5, oy = T * 0.56, rays = [];
    cx.save(); cx.beginPath(); cx.rect(v * T + 1, 1, T - 2, T - 2); cx.clip();
    // (the bruise at the hit, then long cracks out of it that kink and fork, thinner as they go)
    const g = cx.createRadialGradient(ox, oy, 0, ox, oy, T * 0.16);
    g.addColorStop(0, 'rgba(255,255,255,0.75)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    cx.fillStyle = g; cx.fillRect(v * T, 0, T, T);
    const n = 9 + Math.floor(rnd() * 4);
    for (let i = 0; i < n; i++) {
      let a = (i + rnd() * 0.7) / n * Math.PI * 2, x = ox, y = oy, w = T / 64 * (1.1 + rnd() * 0.9);
      const len = T * (0.2 + rnd() * 0.3) / Math.max(0.55, Math.abs(Math.sin(a)) * 1.25), steps = 5 + Math.floor(rnd() * 3), pts = [[x, y]];
      for (let k = 0; k < steps; k++) {
        a += (rnd() - 0.5) * 0.5;
        const nx = x + Math.cos(a) * len / steps, ny = y + Math.sin(a) * len / steps;
        cx.strokeStyle = `rgba(255,255,255,${0.95 - 0.5 * k / steps})`; cx.lineWidth = w * (1 - 0.6 * k / steps);
        cx.beginPath(); cx.moveTo(x, y); cx.lineTo(nx, ny); cx.stroke();
        if (k > 0 && rnd() < 0.3) { const b = a + (rnd() < 0.5 ? 0.8 : -0.8), bl = len / steps * (0.8 + rnd()); cx.lineWidth = w * 0.45; cx.beginPath(); cx.moveTo(nx, ny); cx.lineTo(nx + Math.cos(b) * bl, ny + Math.sin(b) * bl); cx.stroke(); }
        x = nx; y = ny; pts.push([x, y]);
      }
      rays.push(pts);
    }
    // (and short cracks from one long crack to the next, in two rough rings)
    cx.lineWidth = T / 64 * 0.6;
    for (const at of [1, 3]) for (let i = 0; i < rays.length; i++) {
      if (rnd() < 0.3) continue;
      const a = rays[i][Math.min(at, rays[i].length - 1)], b = rays[(i + 1) % rays.length][Math.min(at + (rnd() < 0.5 ? 0 : 1), rays[(i + 1) % rays.length].length - 1)];
      cx.strokeStyle = 'rgba(255,255,255,0.6)'; cx.beginPath(); cx.moveTo(a[0], a[1]); cx.lineTo(b[0], b[1]); cx.stroke();
    }
    cx.restore();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
function glassCracks(phone) {
  const pos = new Float32Array(CRACKS * 12), uv = new Float32Array(CRACKS * 8), ix = [];
  for (let n = 0; n < CRACKS; n++) ix.push(n * 4, n * 4 + 1, n * 4 + 2, n * 4, n * 4 + 2, n * 4 + 3);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2).setUsage(THREE.DynamicDrawUsage));
  g.setIndex(ix);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(DP[DN >> 1][0], DP[DN >> 1][2], DP[DN >> 1][1]), DS[DN - 1] / 2 + 12);
  const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: crackPicture(phone ? 64 : 128), color: 0xeef8ff, transparent: true, opacity: 0.9, depthWrite: false, side: THREE.DoubleSide, fog: true }));
  mesh.name = 'supermoto bridge glass cracks'; mesh.renderOrder = 3;
  // each crack: its side, its place along the deck (stations) and its width (m); `next` the slot a new one takes
  const side = new Int8Array(CRACKS), mid = new Float32Array(CRACKS), wide = new Float32Array(CRACKS), kind = new Uint8Array(CRACKS);
  let next = 0, last = 0;
  // a point of the glass: s stations along, sd its side, y over the deck
  const put = (o, s, sd, y) => {
    const k = Math.min(DN - 2, Math.max(0, Math.floor(s))), f = s - k, a = DP[k], b = DP[k + 1], t = DT[f < 0.5 ? k : k + 1], d = RAIL_AT - 0.03;
    pos[o] = a[0] + (b[0] - a[0]) * f + t[1] * sd * d; pos[o + 1] = a[2] + (b[2] - a[2]) * f + y; pos[o + 2] = a[1] + (b[1] - a[1]) * f - t[0] * sd * d;
  };
  const lay = (n) => {
    const h = wide[n] / 2, a = Math.max(RAILS[0], mid[n] - h), b = Math.min(RAILS[1], mid[n] + h), u0 = kind[n] & 1 ? 0.5 : 0, fl = kind[n] & 2;
    // (the picture's part that fits the glass: a metre high out of the star's own height, its middle at a bumper's height)
    const ua = (a - mid[n] + h) / wide[n], ub = (b - mid[n] + h) / wide[n], v0 = 0.44 - 0.4 * GLASS_H / wide[n], v1 = v0 + GLASS_H / wide[n];
    put(n * 12, a, side[n], 0.04); put(n * 12 + 3, b, side[n], 0.04); put(n * 12 + 6, b, side[n], GLASS_H); put(n * 12 + 9, a, side[n], GLASS_H);
    const U = (u) => u0 + 0.5 * (fl ? 1 - u : u);
    uv.set([U(ua), v0, U(ub), v0, U(ub), v1, U(ua), v1], n * 8);
    g.attributes.position.needsUpdate = true; g.attributes.uv.needsUpdate = true;
  };
  return {
    mesh,
    // our car's speed into the railing since the last frame (car.railV, written by the physics)
    hit(car, now) {
      const v = car.railV;
      car.railV = 0;
      if (v < CRACK_V) return;
      let best = 0, bd = Infinity;
      for (let k = 0; k < DN; k++) { const d = Math.hypot(car.x - DP[k][0], car.z - DP[k][1]); if (d < bd) { bd = d; best = k; } }
      if (bd > HW + 2 || Math.abs(car.y - DP[best][2]) > 2.5) return;
      const dx = car.x - DP[best][0], dz = car.z - DP[best][1], t = DT[best];
      const s = Math.min(RAILS[1], Math.max(RAILS[0], best + dx * t[0] + dz * t[1])), sd = dx * t[1] - dz * t[0] > 0 ? 1 : -1, w = Math.min(2.6, 1 + v * 0.14);
      // (beside a crack already there: that one grows, a fifth at a time, to 3.2 m at most)
      for (let n = 0; n < CRACKS; n++) {
        if (side[n] !== sd || Math.abs(mid[n] - s) > Math.max(0.9, wide[n] * 0.45)) continue;
        if (now - last < 250) return;
        last = now;
        wide[n] = Math.min(3.2, Math.max(wide[n] * 1.2, w)); lay(n);
        return;
      }
      last = now;
      const n = next; next = (next + 1) % CRACKS;
      side[n] = sd; mid[n] = s; wide[n] = w; kind[n] = (Math.floor(s * 7.3) + (sd > 0 ? 1 : 0)) & 3;
      lay(n);
    },
    // whole again (H, the garage)
    reset() { if (side.every((q) => q === 0)) return; side.fill(0); pos.fill(0); next = 0; g.attributes.position.needsUpdate = true; },
  };
}

// ---- the drafts' own parts (`?smbridge=1` and `2`): glass sides on slim posts, light along the deck's edges above and
// below, and leaning pylons where the trestles stood (the same places: the piers a car under the deck meets are as before)
function* sciFi(at, bar, tube, quad, h, glass, { RAIL, RAIL_H, LEG, PALE }) {
  const L = (sd) => (sd > 0 ? 'pink' : 'cyan');
  for (const sd of [1, -1]) {
    for (let k = RAILS[0]; k < RAILS[1]; k++) glass.pos.push(...at(k, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, 0.04), ...at(k + 1, sd, RAIL, RAIL_H), ...at(k, sd, RAIL, RAIL_H));
    // (no posts between the glass: Martin, 19 Dec 2026, "the glass border does not have posts in between. remove the posts")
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
      if (SCIFI === 1) {
        // (a leg of its own shade, darker and damp at its foot)
        const tn = 0.9 + 0.16 * hash1(s * 3 + sd), f = 0.16, mid = [foot[0] + (top[0] - foot[0]) * f, foot[1] + (top[1] - foot[1]) * f, foot[2] + (top[2] - foot[2]) * f];
        bar(foot, mid, 0.24, 0.42, shade(LEG, tn * 0.78));
        bar(mid, top, 0.22, 0.4, shade(LEG, tn));
      } else bar(foot, top, 0.22, 0.4, LEG);
      const lx = (tx - fx), ly = top[1] - foot[1], lz = (tz - fz), ll = Math.hypot(lx, ly, lz);
      const o = 0.2, ox = cx * sd * o * (ly / ll), oy = -o * Math.hypot(lx, lz) / ll, oz = cz * sd * o * (ly / ll);
      const along = (f) => [foot[0] + lx * f + ox, foot[1] + ly * f + oy, foot[2] + lz * f + oz];
      tube(along(0.12), along(0.86), sd > 0 ? 'pink' : 'cyan');
    }
    bar(tops[0], tops[1], 0.32, 0.22, SCIFI === 1 ? shade(LEG, 0.8) : LEG);
    if (jobs.late()) yield;
  }
}
// the glow under the bridge on the ground: added light in a band under the deck where it is over 1.2 m up, pink on its
// left and cyan on its right, brightest under its middle and fading where it climbs high
function underGlow(h) {
  const p = [], c = [], ix = [], ACROSS = [-HW - 1.2, -HW * 0.55, 0, HW * 0.55, HW + 1.2], WEIGHT = [0, 0.8, 1, 0.8, 0];
  const pink = new THREE.Color(0xff7ad9), cyan = new THREE.Color(0x5fe6ff), cc = new THREE.Color();
  const most = SCIFI === 2 ? 0.3 : 0.2;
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

// ---- behind ?fin=1 (Martin, 23 Dec 2026, of the ideas for the track): straw bales by the jumps, what the tyres throw out of the
// bends, the white bridge's fittings (Blender's, trackblend.js). None of it is met: a bale flies off without taking any speed
const clearOf = (x, z, d) => TYRES.every((t) => Math.hypot(t.x - x, t.z - z) > LORRY_R + d) && APEX_AT.every((t) => Math.hypot(t.x - x, t.z - z) > WRAP_R + d) && TOWERS.every((t) => Math.hypot(t[0] - x, t[1] - z) > 1 + d)
  && TW_LINE.every((t) => Math.hypot(t[0] - x, t[1] - z) > 0.7 + d) && RIDGES.every((t) => Math.hypot(t.x - x, t.z - z) > 0.7 + d);
// four bales end to end each side of a jump's top, behind its tyre: [[x, z, yaw]]
function baleSpots(world) {
  const out = [];
  for (const i of JUMPS) for (const side of [1, -1]) for (let k = 0; k < 4; k++) {
    const w = (side > 0 ? WL[i] : WR[i]) + 2 * LORRY_R + 0.75, tx = -NZ[i], tz = NX[i], a = (k - 1.5) * 1.06, wob = hash1(i * 7 + side * 3 + k);
    const x = P[i][0] + NX[i] * side * (w + 0.1 * wob) + tx * a, z = P[i][1] + NZ[i] * side * (w + 0.1 * wob) + tz * a;
    let tree = false;
    world.treesNear(x, z, 0.9, () => { tree = true; });
    if (tree || find(x, z).out < 1.1 || pastKart(x, z) < 3 || smUnder(x, z, 1.5) || !clearOf(x, z, 0.35)) continue;
    out.push([x, z, Math.atan2(-tz, tx) + (wob - 0.5) * 0.16]);
  }
  return out;
}
// handfuls of stones and earth past the outer border, more of them the tighter the bend and a little further on: [[x, y, z, yaw, size]]
function thrown(h) {
  const out = [], K = new Float32Array(N), n3 = 3;
  for (let i = G0 + n3; i < D0 - n3; i++) {
    const a = P[i - n3], b = P[i], c = P[i + n3], ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1];
    K[i] = Math.atan2(ux * vz - uz * vx, ux * vx + uz * vz) / Math.max(1, (Math.hypot(ux, uz) + Math.hypot(vx, vz)) / 2);       // (over 0 turning right)
  }
  let seed = 29, need = 0;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
  for (let i = G0 + 4; i < D0 - 4; i++) {
    let most = 0;
    for (let k = i; k > i - 6; k--) if (k >= 0 && Math.abs(K[k]) > Math.abs(most)) most = K[k];
    if (Math.abs(most) < 0.03) { need = 0; continue; }
    const side = most > 0 ? 1 : -1;
    for (need += Math.min(2.2, Math.abs(most) * 17); need >= 1; need--) {
      const w = (side > 0 ? WL[i] : WR[i]) - 0.35 + 2.1 * rnd() * rnd(), f = rnd(), x = P[i][0] + NX[i] * side * w - NZ[i] * f, z = P[i][1] + NZ[i] * side * w + NX[i] * f;
      if (pastKart(x, z) < 0.8 || smUnder(x, z, 0.3) || !clearOf(x, z, 0.3)) continue;
      out.push([x, h(x, z), z, rnd() * 6.283, 0.85 + 0.75 * rnd()]);
    }
  }
  return out;
}
// the bridge's plates over its slab's joints, a cable tray under it where it stands high, its pylons' feet (trackblend.js setBridge)
function fittings(at, h) {
  const out = [];
  for (const sd of [1, -1]) for (let k = 3; k < DN - 1; k += 3) if (UP[k] > 0.75) { const a = at(k - 1, sd, HW, 0), b = at(k + 1, sd, HW, 0); out.push(['joint', ...at(k, sd, HW, 0), [b[0] - a[0], b[1] - a[1], b[2] - a[2]], -sd]); }
  for (let k = 0; k < DN - 1; k++) if (UP[k] > 1.5 && UP[k + 1] > 1.5) { const a = at(k, 1, HW - 1.5, -SLAB), b = at(k + 1, 1, HW - 1.5, -SLAB), d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; out.push(['tray', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, d, -1, Math.hypot(...d) + 0.004]); }
  for (const [x, z, ax, az, half, s] of D.piers) for (const sd of [1, -1]) { const fx = x - az * sd * (half - 1.3), fz = z + ax * sd * (half - 1.3), k = Math.min(DN - 1, Math.round(s)); out.push(['anchor', fx, h(fx, fz), fz, [DT[k][0], 0, DT[k][1]], 1]); }
  return out;
}

export function createSupermoto(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  group.name = 'rapla supermoto';
  scene.add(group);
  let built = false, done = false, quads = 0, bales = null;
  if (RPL_PREVIEW) askTracks();

  function* build() {
    const pos = [], col = [], uvs = [], idx = [], c = new THREE.Color();
    const A = new THREE.Vector3(), B = new THREE.Vector3(), Cc = new THREE.Vector3();
    // a flat four-cornered face (its own corners, so its light is its own)
    // (its grain: a piece of one of the picture's four tiles, as long and as high as the face is in metres, begun
    // somewhere else on every face so no two neighbours repeat)
    let turn = 7;
    // (the white bridge is concrete since 19 Dec 2026: its faces take the atlas's concrete tile unless they say another)
    const defTile = SCIFI === 1 ? CONCRETE_T : STEEL_T;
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
    // (Martin, 19 Dec 2026: "all white rapla bridge elements, add some texture and variety between different elements, take
    // on a concrete look": pale cast concrete with the atlas's board marks, pores and stains; the slab's edge, its flanges,
    // its ribbed underside, the legs and their caps each a concrete of their own, panels and legs a shade apart)
    if (SCIFI === 1) { STEEL = 0xe9e5de; UNDER = 0xb9b3ac; PALE = 0xf3f0ea; LEG = 0xdcd6cd; WALL = 0xe0dad1; SHEET = 0xc6c0b9; }
    if (SCIFI === 2) { STEEL = 0x3a3748; UNDER = 0x24222e; PALE = 0x55516a; LEG = 0x3d3a4c; WALL = 0x34313f; SHEET = 0x2a2834; }
    // the slab: its sides and its underside (not where the closed ends' walls take over)
    for (let k = 0; k < DN - 1; k++) {
      for (const s of [1, -1]) {
        quad(at(k, s, HW, 0), at(k + 1, s, HW, 0), at(k + 1, s, HW, -SLAB), at(k, s, HW, -SLAB), SCIFI === 1 ? shade(STEEL, 0.93 + 0.12 * hash1(Math.floor(k / 3) * 2 + (s > 0 ? 0 : 1))) : STEEL);   // (cast in lengths of 3 m, each its own shade)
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
    const glass = { pos: [] };
    if (SCIFI) yield* sciFi(at, bar, tube, quad, h, glass, { RAIL, RAIL_H, LEG, PALE, WALL });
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
    const grain = SCIFI > 1 ? null : grainAtlas(phone ? 64 : 128);       // (the dark draft is clean painted panels: no grain)
    yield 'frame';
    const frameMat = new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide });
    // (Martin, 19 Dec 2026, of the concrete: "add a touch of see through to the concrete part too make it more subtle":
    // the white bridge's concrete lets a fifth of what stands behind it through; it still writes its depth, so its own
    // far faces do not show through the near ones)
    if (SCIFI === 1) { frameMat.transparent = true; frameMat.opacity = CONCRETE_A; oneGo(frameMat); }
    const frame = new THREE.Mesh(geo, frameMat);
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
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: SCIFI === 2 ? 0xc9a8ff : 0xbfeaff, emissive: SCIFI === 2 ? 0x2a1640 : 0x10242c, transparent: true, opacity: SCIFI === 2 ? 0.34 : 0.28, depthWrite: false, side: THREE.DoubleSide }));
      m.name = 'supermoto bridge glass'; m.renderOrder = 2;
      group.add(m);
      cracks = glassCracks(phone);
      group.add(cracks.mesh);
      // the glow under it on the ground: added light, brightest under the deck's middle and where it flies low
      const u = underGlow(h);
      group.add(u);
    }
    yield 'frame';
    // its gravel top: the ground's own gravel picture at the ground's size (Martin, 18 Dec 2026: "make the rapla bridge
    // gravel look like any other gravel right aside it"; a tile of its own before, redder and a speckle of single pixels)
    // (and where the deck meets the ground at each end it comes in out of the ground's own gravel, Martin, 19 Dec 2026:
    // "gravel road to gravel briudge transition is not smooth. there is a line. make it smooth and review also the coming
    // down part": the deck's top ended in a square edge of its own tone and width on the ground's gravel. Its first and
    // last FEATHER stations are a piece of their own that is nothing at the deck's very end and whole 3 m on, and along
    // its sides nothing while the deck lies within 0.3 m of the ground)
    {
      const W = HW - 0.1, IN = 0.7, FEATHER = 5, mat = gravelPicture();
      const strip = (k0, k1, soft) => {
        const p = [], uv = [], col = [], ix = [];
        for (let k = k0; k <= k1; k++) {
          const a = soft ? smooth(Math.min(k, DN - 1 - k) / 3) : 1, e = soft ? a * smooth(UP[k] / 0.3) : 1;
          p.push(...at(k, 1, W, 0.012), ...at(k, 1, W - IN, 0.012), ...at(k, -1, W - IN, 0.012), ...at(k, -1, W, 0.012));
          const v = DS[k] / 2.4;
          uv.push(0, v, IN / 2.4, v, (2 * W - IN) / 2.4, v, (2 * W) / 2.4, v);
          col.push(1, 1, 1, e, 1, 1, 1, a, 1, 1, 1, a, 1, 1, 1, e);
          if (k > k0) { const n = (k - k0) * 4; for (let j = 0; j < 3; j++) ix.push(n - 4 + j, n - 3 + j, n + j, n - 3 + j, n + 1 + j, n + j); }
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
        g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        if (soft) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
        g.setIndex(ix);
        g.computeVertexNormals();
        const m = soft ? new THREE.MeshLambertMaterial({ map: mat, vertexColors: true, transparent: true, side: THREE.DoubleSide }) : new THREE.MeshLambertMaterial({ map: mat, side: THREE.DoubleSide });
        if (soft) oneGo(m);
        const top = new THREE.Mesh(g, m);
        top.name = soft ? 'supermoto bridge gravel end' : 'supermoto bridge gravel'; top.receiveShadow = shadows; top.castShadow = shadows && !soft;
        group.add(top);
      };
      strip(FEATHER, DN - 1 - FEATHER, false);
      strip(0, FEATHER, true); strip(DN - 1 - FEATHER, DN - 1, true);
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
      // (and the LINNARING sign on its beam, as Pärnu's gantries have, glowing so the car's paint mirrors it when it
      // passes under: Martin 19 Dec 2026, "add the linnaring logo to this arch in supermoto. i think similar as we had in
      // pärnu. make it glow too so if i drive underit, it mirrors"; its font first, a few seconds at most)
      while (!audruAdsReady()) yield 'wait';
      const arch = buildArch({ group, world, x: b[0] + nx * mid, z: b[1] + nz * mid, tx: nz, tz: -nx, half: (l - r) / 2, neon: true, lines: false, lift: gantryLift((l - r) / 2) });
      linnaringGantry(arch, arch.depth, { glow: true });
      if (RPL_PREVIEW) jobs.add(function* fine() {
        const o = { phone, shadows };
        yield* setGantry(arch, 'sm', o);
        yield* setStones(group, thrown(h), o);
        if (SCIFI === 1) yield* setBridge(group, fittings(at, h), o);
        const forms = yield* baleForms();
        if (!forms) return;
        let make = null;
        import('../../race/dragcones.js').then((m) => { make = m.createCones; });
        while (!make) yield 'wait';
        bales = make({ group, spots: baleSpots(world), groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: 420, own: { forms, hx: 0.475, hz: 0.225, h: 0.38, mass: 13, free: true } });
        for (const m of bales.meshes) { m.castShadow = shadows; m.receiveShadow = true; m.name = 'supermoto straw bales'; }
      }, 'rapla supermoto, Blender');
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
    // the tyre wall between the first bend and the kart track, white and red in turn (Martin 19 Dec 2026: "change the tire
    // barrier to white red")
    {
      const im = wall.mesh(WALL_ROWS.stacks.map((st, k) => ({ x: st.x + st.jx, z: st.z + st.jz, y: h(st.x, st.z) - 0.02, yaw: st.yaw, short: st.short, road: roadSideOf(TW_LINE, st.k, 1), colour: k % 2 ? TYRE_RED : TYRE_WHITE })), 19);
      im.castShadow = shadows;
      group.add(im);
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

  let ridges = null, cracks = null;
  // the glowing edge bands along both borders of the gravel (Martin 19 Dec 2026: "add left and right track halos to the
  // gravel parts"): the Audru rallycross's (src/world/prn/rxhalo.js), none on the kart tarmac or the bridge; main.js sets
  // which show
  const ease = (v) => { const t = Math.min(1, Math.max(0, v)); return t * t * (3 - 2 * t); };
  // (Martin 19 Dec 2026: "make them lower, make them start lower, (altogether more like lines on the road)": a band
  // on the gravel itself, no fence)
  const halo = createRxHalo(scene, world, { course: SM, circuit: KART_LAP, name: 'supermoto halo',
    // (19 Dec 17:02: "in the air in some places (like before jumps etc. make it follow roughly the grond and make its
    // width also abit narrower": smoothed over 1 m either side, not 6, which lifted it over a jump's foot)
    // (19 Dec 17:19: "not quite smooth at the sides, a bit wobbly": the borders' single-point kinks softened for the
    // halo alone over 1.5 m, the band cut straight across them; at most 0.5 m off the gravel's edge, at bend 2)
    band: 0.45, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.65, smooth: 1, edge: 1.5,
    keep: (i) => (i < G0 || i >= D0 ? 0 : Math.min(ease((i - G0 - 2) / 6), ease((D0 - i) / 6))) });
  // the worn racing line and tyre marks, over the bridge's deck too (smline.js)
  const line = createSmLine(group, world, deckTop);
  return {
    line,
    halo,
    info: () => ({ built, done, quads, deck: DN, ends: ENDS, ridges: ridges ? ridges.count : 0, knocked: ridges ? ridges.knocked : 0, halo: halo.info() }),
    get ridgeList() { return ridges; },
    // every frame: our car (null while watching somebody) and the others drawn near, as the rallycross's ridges
    ridges(car, dt, others) {
      if (car && car.railV > 0) { if (cracks) cracks.hit(car, performance.now()); else car.railV = 0; }
      if (!ridges) return;
      const o = others && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < 420 ? others() : null;
      ridges.update(car, dt, o);
      if (bales) bales.update(car, dt, o);
    },
    resetRidges() { ridges?.reset(); cracks?.reset(); bales?.reset(); },
    update(car) {
      if (car) halo.update(car.x, car.z);
      if (car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < 900) line.update(car);
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      const there = () => [DP[0], DP[DN >> 1], DP[DN - 1], P[SM.finish]].every((q) => world.ready(q[0], q[1]));
      if (!there()) return;
      built = true;
      jobs.add(build, 'rapla supermoto bridge', there);
    },
  };
}
