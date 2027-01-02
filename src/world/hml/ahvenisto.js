// The Ahvenisto circuit at Hämeenlinna (Martin, 20 Dec 2026: "Let's go and start building ahvenisto and hämeenlinna ... the
// circuit deserves exceptional attention to detail"; behind ?fin=1). This first stage is the lap as it was measured:
//  - its line, both edges, every station's height and tilt and the two-level crossing come from the National Land Survey
//    of Finland's air photo and laser scans (tools/fin/ahvenisto-edges.py, ahvenisto-ground.py, ahvenisto-lap.py); the
//    ground itself, with the bends' real tilt and the lower road's cutting, is in the map's squares (tools/fin/bake.py),
//    so nothing here levels or lifts anything;
//  - the bridge is the map's own deck (vectors.json) at its real length, the ground under it open to the slopes on both sides
//    (tools/fin/ahvenisto-bridge.py); its beams, girder and slanted legs are Blender's (`bridge` in tools/fin/blender/life.py);
//  - what each wheel feels is exact at the tarmac's edge on the wooded lap (src/race/trackedge.js); in the stadium, where
//    the paddock's tarmac joins the track on both sides, the map's own squares answer;
//  - painted white lines along both edges, the start line, guard rails and the pit wall.
// Where each rail and wall begins and ends is a list by lap metres (tools/fin/ahvenisto-dress.py), gone through against
// two in-car recordings of the real lap on 23 Dec 2026; what else they showed beside the track is in seen.js.
import * as THREE from 'three';
import { createShelf } from '../shelf.js';
import { jobs } from '../../jobs.js';
import { nearby, haze } from '../../still.js';
import { AHVENISTO } from '../../race/circuit.js';
import { trackEdge } from '../../race/trackedge.js';
import { SURFACE } from '../data.js';
import { addSnags } from '../../cars/snag.js';
import { snagBlocks } from '../snagblocks.js';
import { thinFade, THIN, THIN_ON } from '../thinfade.js';
import { grainy, metreUV } from '../grain.js';
import { cutSquares } from '../cutsquares.js';
import { addRattle, RIB } from '../../race/rattle.js';
import SHAPE from './ahvenisto-shape.json';
import POND from './ahvenisto-pond.json';
import RAILS from './rails.js';
import { blocks } from './rxground.js';
import { rallycrossTrail, rallycrossTrailPut } from './rxtrail.js';
import { rallycrossWorld, rallycrossWear, rallycrossHalo, createRallycrossLine, sharedDepth } from './rallycross.js';
import { rallycrossSide } from './rxside.js';
import { softCovers, backSolids } from './softcovers.js';
import { tickTyreWalls, mendTyreWalls } from '../../cars/tyrewall.js';
import BRIDGE from './ahvenisto-bridge.json';
import { DRIFT_RUNS, driftSolids, driftPaint, driftFence, driftCone, driftTone, nearCone } from './drift.js';
import { DRIFT_LINES, driftRubber } from '../driftrubber.js';
import DRIFT_COURSE from './ahvenisto-drift.json';
import { driftHalo } from './drifthalo.js';
import { FORK_SIGN, START_FORK, createForkSign } from './forksign.js';
import { buildGantry } from './gantry.js';
import { buildPaddock, paddockSolids, askBaked, FIN_BAKE } from './paddock.js';
import { LIFE, askLife, buildLife, lifeTick } from './life.js';
import { SCRUB, scrubAt, tailAt, railSnags, fromLeft, POSTS, seenWorld, seenSolids, seenMesh, seenFaces } from './seen.js';
import { LEAVES, layLeaves, leafTick } from './leaves.js';
import { FALLEN_EVERYWHERE } from '../fin/nature.js';               // (then the city's own fallen leaves lie here too)
import { createTrackLitter, LITTER } from './tracklitter.js';
import { furnitureUnit, layRun, placeUnits } from './furnkit.js';
import { placeMarks } from './marks.js';
import { WEAR, TILE, wearPicture, worn } from './wear.js';
import { turnAhead, impactPlaces } from './impacts.js';
import { LINE_ON, createAhvenistoLine, tarmacHistory, paintAge, oldPaint, underGravel } from './tarmac.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { RICH_LOOK, DATA } from '../../city.js';
import { gridOf, GRID_LINE, AHV_GRID, ROW_GAP } from '../../race/grid.js';
import { paintScale } from '../paintscale.js';
import { multiplyMaterial } from '../tln/multiply.js';

const P = AHVENISTO.pts, HW = AHVENISTO.hw, N = P.length;
const { L, R, y: Y } = SHAPE;
export const CENTRE = [-135, 120];
// the driver's right at each lap point, from the two measured edges
const NORM = P.map((_, i) => { const dx = R[i][0] - L[i][0], dz = R[i][1] - L[i][1], d = Math.hypot(dx, dz) || 1; return [dx / d, dz / d]; });
// the stadium: the paddock's and the pit lane's tarmac joins the track there (stations by the lap's count)
const STADIUM = SHAPE.wood || [385, 1312];
const inStadium = (i) => i < STADIUM[0] || i >= STADIUM[1];
// the kerbs (tools/fin/ahvenisto-dress.py): [side, first station, last station], each KERB_W m wide outside the white line
const KERBS = RAILS.kerbs || [];
const KERB_W = 1.0, KERB_STRIPE = 1.2;
// every rail and wall there is: the circuit's own and the drift layout's (drift.js)
const RUNS = [...RAILS.runs, ...DRIFT_RUNS];
let SNAGS = [];                                    // the pieces that stand out of its rails and walls (seen.js railSnags)
// the barriers' paint, as Martin's photos show them all round the circuit: blue and white in turns
const BLUE = new THREE.Color(0x2c5fae), WHITE = new THREE.Color(0xeceef0), HOLE = new THREE.Color(0x30343a);
// (in the woods too, in sections of some 4 m: the recordings of 23 Dec 2026 show no bare steel anywhere; posts galvanised)
const CONCRETE = new THREE.Color(0xa9a6a3), DARK = new THREE.Color(0x55534f), PIPE = new THREE.Color(0xa9bccb), BARE = new THREE.Color(0xd3d1cd), POST = new THREE.Color(0x868c93);
const TARMAC_OUT = 0.15;       // m past the measured edge: the painted line's outer side (the bake paints to there)
// the ground's colours for the lit tall grass along the lap (tools/fin/ahvenisto-grass.py: the game's own ground photo at
// 2 m a dot, the tarmac, kerbs, paths and the crowns' deep shade filled from the grass beside them)
const GRASS_PIC = { url: `${DATA}ahvenisto-grass.jpg`, x0: -500, z0: -110, res: 2 };
// the measured edge at lap position s (a station's number with a fraction), side 1 right, -1 left
// the pond's shore every metre or so, its normals pointing out of the water (side 1 of tallGrass's band)
function pondRing() {
  const Pr = [], R = POND.slice(0, -1);
  for (let i = 0; i < R.length; i++) {
    const a = R[i], b = R[(i + 1) % R.length], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1])));
    for (let k = 0; k < n; k++) Pr.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  }
  let area = 0;
  for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length]; area += a[0] * b[1] - b[0] * a[1]; }
  const sg = area > 0 ? -1 : 1, M = Pr.length, NM = [], H = new Float32Array(M);
  for (let i = 0; i < M; i++) {
    const a = Pr[(i + M - 1) % M], b = Pr[(i + 1) % M], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    NM.push([(-(b[1] - a[1]) / l) * sg, ((b[0] - a[0]) / l) * sg]);
  }
  return { P: Pr, HW: H, NORM: NM, N: M };
}

function edgeAt(s, side) {
  const i = Math.floor(s) % N, j = (i + 1) % N, f = s - Math.floor(s), E = side > 0 ? R : L;
  return [E[i][0] + (E[j][0] - E[i][0]) * f, E[i][1] + (E[j][1] - E[i][1]) * f];
}

// A tunnel's walls: the concrete faces each side of the road under the deck, and their wing walls some 3 m out from under it,
// holding the bank. The map's ground is cut hard-edged under the deck and 2.2 m behind these faces (tools/fin/bake.py TRENCH,
// BEHIND), so the 2 m grid's ramp up is behind the wall. Pieces of [ax, az, bx, bz, road height a, b, top a, b, the way out
// from the road x, z].
const WING = 7, SLAB = 0.7;
// how far (x, z) is outside a deck's outline (0 under it) and the deck's top there
function deckUnder(deck) {
  const D = deck.pts, hw = deck.hw;
  return (x, z) => {
    let out = Infinity, top = 0;
    for (let k = 0; k + 1 < D.length; k++) {
      const a = D[k], b = D[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
      const t = ((x - a[0]) * dx + (z - a[1]) * dz) / (l * l), tc = Math.max(0, Math.min(1, t));
      const lat = ((x - a[0]) * -dz + (z - a[1]) * dx) / l, f = Math.max(0, Math.min(1, (hw - lat) / (2 * hw)));
      const o = Math.hypot(Math.max(0, Math.abs(lat) - hw), (t < 0 ? -t : t > 1 ? t - 1 : 0) * l);
      if (o < out) { out = o; top = (a[2] + (a[3] - a[2]) * f) * (1 - tc) + (b[2] + (b[3] - b[2]) * f) * tc; }
    }
    return [out, top];
  };
}
function abutments(deck, lines) {
  const under = deckUnder(deck);
  const list = [];
  for (const run of lines) {
    let was = null;
    for (const [x, z, road, nx, nz] of run) {
      const [out, top] = under(x, z);
      if (out > WING) { was = null; continue; }
      // (a wing's top follows the bank the map has behind it: whole at the deck, down to the road's level 3 m on)
      const k = Math.max(0, Math.min(1, (out - 0.5) / 6)), t = out < 0.05 ? top - SLAB : road + 0.3 + (top - 0.1 - road) * (1 - k);
      if (t - road < 0.5) { was = null; continue; }
      const now = [x, z, road, t, nx, nz, out];
      if (was) list.push([was[0], was[1], x, z, was[2], road, was[3], t, nx, nz, Math.max(was[6], out) > 0.05]);
      was = now;
    }
  }
  return list;
}
// the access road's tunnel under the first hairpin's entry (tools/fin/bake.py): its walls 3.4 m each side of its middle
function tunnelLines(t) {
  const U = t.under, hw = t.uhw || 3.4;
  return [-1, 1].map((side) => {
    const run = [];
    for (let k = 0; k + 1 < U.length; k++) {
      const a = U[k], b = U[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = -dz / l * side, nz = dx / l * side;
      for (let d = 0; d < l; d += 0.5) { const f = d / l; run.push([a[0] + dx * f + nx * hw, a[1] + dz * f + nz * hw, a[2] + (b[2] - a[2]) * f, nx, nz]); }
    }
    return run;
  });
}
let WALLS = [];

// before the map squares load (main.js): what each wheel feels, exact at the edge
// ---- the marshals' places (seen.js: where the recordings of 23 Dec 2026 show them, instead of the plan's guesses of 21 Dec):
// [metres from the line, the driver's side -1 left 1 right]. One stands 1.4 m behind the rail on its side, or 4.4 m past the
// edge where none is near, never on tarmac or within 4 m of another stretch of the lap; and the great board behind the rail
// before the first bend's covered tyres, where Martin's recording of 26 Dec 2026 and the drone model have it: its middle, the way it looks
// (x, z), width, height, foot
const SIGNS = [[186.95, 232.5, -0.992, 0.126, 11.4, 4.27, 1.15]];
const legsOf = ({ w }) => { const n = Math.max(1, Math.round(w / 3.7)); return Array.from({ length: n + 1 }, (_, k) => (k / n - 0.5) * (w - 0.6)); };
let FURN = null;
function furniture(world) {
  const clearOfLap = (x, z, s) => {
    for (let i = 0; i < N; i += 2) {
      const di = Math.min(Math.abs(i - s), N - Math.abs(i - s));
      if (di < 12) continue;
      if (Math.hypot(P[i][0] - x, P[i][1] - z) < HW[i] + 4) return false;
    }
    return true;
  };
  const spot = (s, side, back) => {
    s = ((s % N) + N) % N;
    const n = [NORM[s][0] * side, NORM[s][1] * side];
    let best = null, bd = 25;
    for (const run of RAILS.runs) {
      if (run.side !== side) continue;
      for (const q of run.pts) {
        const d = Math.hypot(q[0] - P[s][0], q[1] - P[s][1]), out = (q[0] - P[s][0]) * n[0] + (q[1] - P[s][1]) * n[1];
        if (d < bd && out > HW[s]) { bd = d; best = q; }
      }
    }
    let out = best ? (best[0] - P[s][0]) * n[0] + (best[1] - P[s][1]) * n[1] + back : HW[s] + 3 + back;
    for (let k = 0; k < 12; k++, out += 1) {
      const x = P[s][0] + n[0] * out, z = P[s][1] + n[1] * out;
      if (world.surfaceAt(x, z) !== SURFACE.PAVED && clearOfLap(x, z, s) && !blocks(x, z, 1.8)) return [x, z];
    }
    return null;
  };
  const posts = [];
  POSTS.forEach(([m, side, drums = 0, x, z], k) => {
    const s = Math.round(m / 2), c = x === undefined ? spot(s, side, 1.4) : [x, z];
    if (c) { const l = Math.hypot(P[s][0] - c[0], P[s][1] - c[1]); posts.push({ x: c[0], z: c[1], fx: (P[s][0] - c[0]) / l, fz: (P[s][1] - c[1]) / l, num: k + 1, drums }); }
  });
  const signs = SIGNS.map(([x, z, fx, fz, w, h, foot]) => ({ x, z, fx, fz, w, h, foot }));
  return { posts, signs };
}

// the kerbs' rise over the ground under them (0 off a kerb): the piece's shape in the drawing (`build`) less the ground
const KERB_CELL = 2;
let kerbHeight = () => 0;
function kerbBump(runs) {
  const seg = [], cells = new Map();
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const run of runs) for (let j = 0; j + 1 < run.length; j++) {
    const [ex, ez, nx, nz] = run[j], [fx, fz] = run[j + 1], len = Math.hypot(fx - ex, fz - ez) || 1e-6;
    const k = seg.length / 7;
    seg.push(ex, ez, nx, nz, (fx - ex) / len, (fz - ez) / len, len);
    const xs = [ex, fx, ex + nx * KERB_W, fx + nx * KERB_W], zs = [ez, fz, ez + nz * KERB_W, fz + nz * KERB_W];
    const a0 = Math.floor((Math.min(...xs) - 0.3) / KERB_CELL), a1 = Math.floor((Math.max(...xs) + 0.3) / KERB_CELL);
    const b0 = Math.floor((Math.min(...zs) - 0.3) / KERB_CELL), b1 = Math.floor((Math.max(...zs) + 0.3) / KERB_CELL);
    for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) {
      const key = a * 65536 + b;
      let l = cells.get(key);
      if (!l) cells.set(key, (l = []));
      l.push(k);
    }
    x0 = Math.min(x0, ...xs); z0 = Math.min(z0, ...zs); x1 = Math.max(x1, ...xs); z1 = Math.max(z1, ...zs);
  }
  const S = new Float64Array(seg);
  const at = (x, z) => {
    const l = cells.get(Math.floor(x / KERB_CELL) * 65536 + Math.floor(z / KERB_CELL));
    if (!l) return 0;
    let h = 0;
    for (let q = 0; q < l.length; q++) {
      const o = l[q] * 7, dx = x - S[o], dz = z - S[o + 1];
      const u = dx * S[o + 4] + dz * S[o + 5];
      if (u < -0.02 || u > S[o + 6] + 0.02) continue;
      const d = dx * S[o + 2] + dz * S[o + 3];
      if (d < -0.05 || d > KERB_W + 0.05) continue;
      const rim = Math.min(1, (d + 0.05) / 0.05, (KERB_W + 0.05 - d) / 0.05);
      const v = 0.025 * rim + 0.04 * Math.max(0, 1 - Math.abs(d - KERB_W * 0.5) / (KERB_W * 0.5));
      if (v > h) h = v;
    }
    return h;
  };
  kerbHeight = at;
  return { x0: x0 - 1, z0: z0 - 1, x1: x1 + 1, z1: z1 + 1, at };
}

let side = null;                       // what stands beside the rallycross (rxside.js)
let covers = null;                     // the tyre walls under cloth, which give (softcovers.js)
export function ahvenistoWorld(world) {
  driftTone(world); seenWorld(world);
  // the bridge: life.js draws it but for its top, its railing holds a car where the rails on it stand, its ends lie on the slopes
  for (const d of world.decks) if (d.name === 'Ahvenisto') { d.bare = LIFE; d.ri = 0.13; d.ends = 1.9; }
  const places = P.map((_, i) => i);
  // the kerbs: hard ground to their far side, and the tyres rattle on them (src/race/rattle.js)
  const kerbRuns = KERBS.map(([side, a, b]) => {
    const run = [];
    for (let i = a; i <= b; i++) { const e = edgeAt(i, side), k = i % N; run.push([e[0], e[1], NORM[k][0] * side, NORM[k][1] * side, 0, KERB_W + 0.05]); }
    for (let j = 0; j + 1 < run.length; j++) {
      const q = run[j], r = run[j + 1], o = (c, d) => [c[0] + c[2] * d, c[1] + c[3] * d];
      addRattle([o(q, -0.15), o(q, KERB_W + 0.08), o(r, KERB_W + 0.08), o(r, -0.15)], RIB);
    }
    return run;
  });
  // and the car rides up on them as they are drawn (Martin, 22 Dec 2026: "in all drivable places make sure to make the car
  // interact accordingly - so a kerb raises the car accordingly"): 2.5 cm proud of the tarmac with a 4 cm crown at the
  // middle, in a grid of 2 m cells of the kerbs' pieces (a lookup only near a kerb)
  world.addBump(kerbBump(kerbRuns));
  const edge = trackEdge({ P, HW, NORM }, edgeAt, places, kerbRuns, { edge: TARMAC_OUT, out: 4.0, keep: (i) => inStadium(i) });
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s > SURFACE.GRAVEL) return s;                   // (dirt, water: the map's)
    const e = edge.at(x, z);
    if (e < 0 || e === s) return s;
    // (the map's squares are a metre: one half on the tarmac that the photo read as bare ground is tarmac all the same,
    // and bare ground past the edge stays the map's)
    if (s === SURFACE.GRAVEL && e !== SURFACE.PAVED) return s;
    return y !== undefined && y - this.heightAt(x, z) > 0.9 ? s : e;      // (up on the bridge: what the map said of it)
  };
  world.surfaceAt.map = (x, z, y) => mapAt.call(world, x, z, y);
  world.ahvenistoEdge = edge;
  rallycrossWorld(world);
  if (LIFE) { side = rallycrossSide(world); covers = softCovers(world); }
  // what stops a car: every rail and wall, a box a piece
  // (none over a deck: a solid box has no height and would stop a car on the road under it; the deck's own railing
  // holds a car up there)
  // (each deck's box first, padded by its half width and a little: the city has 114 decks and the rails 838 pieces, and
  // the outline's test for all of them was 2 million segments at the start; ChatGPT's mailbox note of 21 Dec 2026)
  const unders = (world.vectors?.decks || []).map((d) => {
    const pad = (d.hw || 0) + 0.61;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of d.pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
    return { x0: x0 - pad, x1: x1 + pad, z0: z0 - pad, z1: z1 + pad, at: deckUnder(d) };
  });
  const bridge = (world.vectors?.decks || []).find((d) => d.n === 'Ahvenisto'), roof = bridge && deckUnder(bridge), piers = bridge ? underBridge(world, bridge, roof) : [];
  const overDeck = (x, z) => unders.some((u) => x >= u.x0 && x <= u.x1 && z >= u.z0 && z <= u.z1 && u.at(x, z)[0] < 0.6);
  const solids = driftSolids();
  for (const run of RUNS) {
    const q = run.pts, half = run.kind === 'wall' ? 0.14 : 0.1;
    for (let k = 0; k + 1 < q.length; k++) {
      const a = q[k], b = q[k + 1];
      if (overDeck((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) {
        // (the lower road's own rail goes on under the bridge: a pier, which a car up on the deck never meets)
        const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        if (bridge && !run.deck && roof((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)[0] < 0.6) piers.push(under(roof, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -(b[1] - a[1]) / l, (b[0] - a[0]) / l, l / 2 + 0.05, half));
        continue;
      }
      solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.05, hz: half, high: run.kind === 'wall' ? 0.9 : 0.75 });
    }
  }
  FURN = furniture(world);
  for (const p of FURN.posts) solids.push({ x: p.x - p.fx * 0.5, z: p.z - p.fz * 0.5, yaw: Math.atan2(p.fx, p.fz), hx: 1.28, hz: 0.55 });
  for (const b of FURN.signs) for (const u of legsOf(b)) solids.push({ x: b.x - b.fz * u, z: b.z + b.fx * u, yaw: 0, hx: 0.2, hz: 0.2 });
  // (and the stadium's buildings, src/world/hml/paddock.js, and what else stands round the lap, seen.js)
  // (all of it takes speed off a car that leans on it, much where that could win time and little elsewhere, scrubAt, but on a drift
  // run, whose walls give: physics.js; what stands behind the cloth covers takes none: those cost enough as they give, and a hit there is to stay soft)
  const lap = solids.concat(paddockSolids(), seenSolids().filter((b) => !(covers && b.cover) && !overDeck(b.x, b.z)));
  world.addSolids(lap.map((b) => (tailAt(b.x, b.z) ? { ...b, scrub: scrubAt(b.x, b.z), tail: true } : { ...b, scrub: scrubAt(b.x, b.z) })));
  addSnags(world, SNAGS = railSnags(solids));                  // (and what catches whoever rides a rail round a bend: src/cars/snag.js)
  world.wallSwing = true;                        // (a hard hit on any of it throws the car off and round: physics.js wallSwing)
  if (covers) world.addSolids(backSolids());
  if (bridge) bridge.scrub = SCRUB;              // (the bridge's own railings: data.js railPush)
  // the tunnel's walls and what stands under the bridge stop a car on the road below and never one up on the deck: piers, which
  // have a top (src/world/data.js)
  const tunnel = (world.vectors?.decks || []).find((d) => d.n === 'Ahvenisto tunnel');
  WALLS = tunnel?.under ? abutments(tunnel, tunnelLines(tunnel)) : [];
  // (under the deck at once; the wing walls when the circuit is built, their tops held to the bank the map has behind them)
  world.addPiers(piers.concat(WALLS.filter((w) => !w[10]).map(pierOf)));
}
// The open ground under the bridge (Martin, 24 Dec 2026: "open the land up on both sides under the bridge as in the video so that
// the construction of the posts more visible"): bare earth to a wheel between the lower road's own edges and the slopes, whatever
// road goes over it; a car stops at the feet of the legs and up the slope where the girder comes down to its roof.
const GIRDER = 0.95;          // m from the bridge's top down to its girder's underside: a pier's top, so a car on the deck passes it
const pierScrub = (x, z) => scrubAt(x, z) + 0.35;          // (0.35: a box's own rub, which a pier has none of)
const under = (roof, x, z, nx, nz, half, thick) => [x, z, nx, nz, half, roof(x, z)[1] - GIRDER, thick, 0, pierScrub(x, z)];
function underBridge(world, deck, roof) {
  const over = world.surfaceAt, pad = deck.hw + 1, X = deck.pts.map((p) => p[0]), Z = deck.pts.map((p) => p[1]);
  const x0 = Math.min(...X) - pad, x1 = Math.max(...X) + pad, z0 = Math.min(...Z) - pad, z1 = Math.max(...Z) + pad;
  // the lower road there, its tarmac to the painted line's outer side
  const ring = [];
  for (const [E, sg] of [[L, -1], [R, 1]]) { const row = []; for (let i = SHAPE.lower - 16; i <= SHAPE.lower + 16; i++) row.push([E[i][0] + NORM[i][0] * sg * TARMAC_OUT, E[i][1] + NORM[i][1] * sg * TARMAC_OUT]); ring.push(...(sg < 0 ? row : row.reverse())); }
  const onLower = (x, z) => { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const az = ring[i][1], bz = ring[j][1]; if ((az > z) !== (bz > z) && x < (ring[j][0] - ring[i][0]) * (z - az) / (bz - az) + ring[i][0]) c = !c; } return c; };
  world.surfaceAt = function (x, z, y) {
    if (x > x0 && x < x1 && z > z0 && z < z1) {
      const h = this.heightAt(x, z);
      if (y === undefined || y - h <= 0.9) { const [out, top] = roof(x, z); if (out === 0 && top - h > 0.9) return onLower(x, z) ? SURFACE.PAVED : SURFACE.GRAVEL; }
    }
    return over.call(this, x, z, y);
  };
  world.surfaceAt.map = over.map;
  const list = BRIDGE.feet.map(([x, z, way]) => under(roof, x, z, Math.cos(way), Math.sin(way), 0.55, 0.4));
  for (const row of BRIDGE.stops) for (let k = 0; k + 1 < row.length; k++) {
    const a = row[k], b = row[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    list.push(under(roof, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -(b[1] - a[1]) / l, (b[0] - a[0]) / l, l / 2 + 0.05, 0.3));
  }
  return list;
}
const at2 = (p, y, nx, nz, out, up) => [p[0] + nx * out, y + up, p[1] + nz * out];
const pierOf = ([ax, az, bx, bz, , , ta, tb, nx, nz]) => [(ax + bx) / 2 + nx * 0.3, (az + bz) / 2 + nz * 0.3, nx, nz, Math.hypot(bx - ax, bz - az) / 2 + 0.05, Math.min(ta, tb), 0.3, 0, pierScrub((ax + bx) / 2, (az + bz) / 2)];
// A wing wall holds the bank and never stands over it (Martin, 20 Dec 2026, of the first picture under the bridge: "seems
// like possibly cant drive through", "review all under and oerpasses so that they make sense": the wings stood as thin
// fins well over the ground behind them): each end's top is at most 0.35 m over the map's ground 1.4 m behind the wall.
function fitWings(world) {
  const top = (x, z, nx, nz, t) => Math.min(t, world.heightAt(x + nx * 1.4, z + nz * 1.4) + 0.35);
  const out = [];
  for (const w of WALLS) {
    if (!w[10]) { out.push(w); continue; }
    const ta = top(w[0], w[1], w[8], w[9], w[6]), tb = top(w[2], w[3], w[8], w[9], w[7]);
    if (Math.max(ta - w[4], tb - w[5]) < 0.4) continue;
    out.push([w[0], w[1], w[2], w[3], w[4], w[5], Math.max(ta, w[4]), Math.max(tb, w[5]), w[8], w[9], true]);
  }
  return out;
}

// the general spawn: out of the last hairpin, 580 m before the line, facing along the lap (Martin, 25 Dec 2026: "in order to have
// a nice run in to the lap"; on the main straight until then)
export function ahvenistoHome() {
  const i = AHVENISTO.spawn, a = P[i], b = P[(i + 1) % N];
  return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };
}

export function ahvenistoSpots({ lap }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = lap ? [{ id: 'ahvenisto', name: 'Ahvenisto', sub: 'Hämeenlinna · the circuit, a run-up before the line', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : [];
  // the town (plain since 21 Dec 2026): the market square before the town hall (Raatihuoneenkatu 15), the railway
  // station's forecourt
  // and where the town's car people meet (tools/hel/blender/cars_*.py; Martin, 24 Dec 2026)
  list.push(
    { id: 'hmltori', name: 'Kauppatori', sub: 'The truck weekend\'s evening on the square', x: 2530.5, z: 890.7, to: [2560.9, 880.7] },
    { id: 'hmlasema', name: 'Rautatieasema', sub: 'Hämeenlinna · in by the forecourt, out to the trains', x: 3248, z: 312, to: [3278, 284] },
    { id: 'hmllinna', name: 'Häme Castle', sub: 'Over the moat and into its yards', x: 2310.6, z: 240.4, to: [2297.8, 225] },
    // (sights one drives into: halls.js)
    { id: 'hmlvankila', name: 'Old Prison', sub: 'Through the hall of cells, by the castle', x: 2265.9, z: 203.6, to: [2260.2, 194.2] },
    { id: 'taidemuseo', name: 'Art Museum', sub: 'Two old granaries, their doors open', x: 3131.9, z: 746.5, to: [3144.1, 741.8] },
    { id: 'vanajakirkko', name: 'Vanaja Church', sub: 'Under its star vaults of about 1500', x: 4505.9, z: 2931.5, to: [4518.7, 2934.0] },
    { id: 'kantola', name: 'Kantola', sub: 'Drive-in and swap meet by the lake', x: 3827, z: 2149, to: [3813, 2112] },
    { id: 'areena', name: 'Pulleri halls', sub: 'Old cars, a dance floor and a jukebox', x: 747.8, z: -164, to: [774.6, -179.7] },
    { id: 'tiirio', name: 'Tiiriö', sub: 'Thursday evening by the motorway', x: 28.8, z: -1191.1, to: [5, -1158] },
    { id: 'vanaja', name: 'Vanaja works', sub: 'Where the lorries were built', x: 5476, z: 2813.5, to: [5530, 2822] },
    { id: 'driftcamp', name: 'Drift camp', sub: 'Where the drivers sleep, or try to', x: 3890, z: 2082, to: [3910.1, 2114.3] },
    { id: 'pulleri', name: 'Pulleri Viritys', sub: 'The tuner show by the halls', x: 791.5, z: -163.8, to: [839.8, -188] },
    { id: 'rinksa', name: 'Rinksa 1992', sub: 'The gravel lot between two rounds of town', x: 2040.6, z: 1040, to: [2080.2, 1025.6] },
    { id: 'tolkki', name: 'Night garage', sub: 'Bays by the half hour, all night long', x: -459.8, z: -1495.4, to: [-459.6, -1520] },
  );
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}

// the faces' picture, 512 wide: the great board at the top, the marshals' numbers, the made-up trades of the tall wall before
// the first corner (two across, three down) and the boards by the track beside them
const FACE_H = 640, CELL_W = 512 / 6;
const numberCell = (n) => { const x = ((n - 1) % 6) * CELL_W, y = 192 + Math.floor((n - 1) / 6) * 64; return [x + 2, y + 2, x + CELL_W - 2, y + 62]; };
const faceCell = (kind, n) => (kind === 'sign' ? [344, 385 + n * 85, 426, 467 + n * 85] : [(n % 2) * 170 + 1, 385 + Math.floor(n / 2) * 85, (n % 2) * 170 + 168, 468 + Math.floor(n / 2) * 85]);
function paintFaces(c) {
  c.textAlign = 'center'; c.textBaseline = 'middle';
  const word = (text, x, y, size, ink, w) => { c.fillStyle = ink; c.font = `bold ${size}px "Arial Narrow", sans-serif`; c.fillText(text, x, y, w); };
  // the boards by the track: distance to the first corner, to the last one, the way in
  [['100', '#e3c23c', '#201f1d', 62], ['50', '#e3c23c', '#201f1d', 74], ['ENTRY', '#eceded', '#26282b', 40]].forEach(([text, ground, ink, size], k) => {
    const y = 384 + k * 85; c.fillStyle = ground; c.fillRect(342, y, 86, 85); c.strokeStyle = ink; c.lineWidth = 2; c.strokeRect(346, y + 4, 78, 77); word(text, 385, y + 44, size * 0.66, ink, 69);
  });
  greatBoard(c, word);
  for (let n = 1; n <= 18; n++) {
    const [x, y, x1, y1] = numberCell(n);
    c.fillStyle = '#f2f2ef'; c.fillRect(x, y, x1 - x, y1 - y);
    c.strokeStyle = '#1e1e1e'; c.lineWidth = 4; c.strokeRect(x + 4, y + 4, x1 - x - 8, y1 - y - 8);
    word(String(n), (x + x1) / 2, y + 31, 40, '#141414');
  }
  // (no real trade's name or mark on any of them)
  [['LINNARING', '#2b2c33', '#f0b6d8', '#4fb6bd'], ['VARIKKO', '#e9e8e4', '#33518c', '#3f63a4'], ['HÄMEENLINNA', '#2f4a39', '#e6e2d2', '#c9a45c'], ['KAHVIO', '#25262b', '#e4c26a', '#8d5a3c'], ['RATA 1967', '#e6e2d6', '#7d3f3a', '#9c4a45'], ['', '#3f63a4', '#e9e8ea', '#e9e8ea']].forEach(([text, ground, ink, band], n) => {
    const [x, y, x1, y1] = faceCell('advert', n), w = x1 - x, h = y1 - y;
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
    c.fillStyle = ground; c.fillRect(x, y, w, h); c.fillStyle = band;
    if (n === 5) for (let k = 0; k < 6; k++) { c.beginPath(); c.moveTo(x + k * 32 - 10, y + h); c.lineTo(x + k * 32 + 4, y + h); c.lineTo(x + k * 32 + 46, y); c.lineTo(x + k * 32 + 32, y); c.fill(); }
    else if (n % 2) c.fillRect(x, y + h - 14, w, 8); else { c.beginPath(); c.moveTo(x, y + h); c.lineTo(x + 44, y + h); c.lineTo(x + 22, y); c.lineTo(x, y); c.fill(); }
    if (text) word(text, x + w / 2 + (n % 2 ? 0 : 12), y + h * 0.47, 32, ink, n % 2 ? 146 : 112);
    // (rain and dust down it)
    for (let k = 0; k < 14; k++) { c.fillStyle = k % 3 ? 'rgba(70,60,50,0.05)' : 'rgba(255,255,255,0.05)'; c.fillRect(x + (k * 47) % w, y, 3 + (k * 7) % 9, h); }
    c.restore();
  });
}
// the great board, 512 by 192: dusk in violet and rose over an uphill road, a coupe of no make sideways in its own smoke
// (deep colours under the pastel pass's own bound, src/world/pastel.js, or it lifts them all to one pale lilac)
function greatBoard(c, word) {
  c.save(); c.beginPath(); c.rect(0, 0, 512, 192); c.clip();
  let g = c.createLinearGradient(0, 0, 512, 60); for (const [f, k] of [[0, '#9b8168'], [0.16, '#533236'], [0.6, '#372339'], [1, '#5f3d3f']]) g.addColorStop(f, k); c.fillStyle = g; c.fillRect(0, 0, 512, 192);
  g = c.createLinearGradient(0, 50, 0, 150); g.addColorStop(0, 'rgba(111,98,128,0)'); g.addColorStop(0.5, 'rgba(111,98,128,0.9)'); g.addColorStop(1, 'rgba(65,55,83,1)'); c.fillStyle = g; c.fillRect(0, 50, 512, 142);
  c.fillStyle = '#1d1727'; c.beginPath(); c.moveTo(0, 158); c.lineTo(512, 138); c.lineTo(512, 192); c.lineTo(0, 192); c.fill();
  for (let k = 0; k < 40; k++) { const t = k / 40, x = 20 + 170 * t + 26 * Math.sin(k * 2.4), y = 150 - 34 * t * Math.abs(Math.sin(k * 1.7)) - 6 * t, r = 12 + 22 * (1 - t) + 6 * Math.sin(k * 5.1); g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(236,230,242,0.34)'); g.addColorStop(1, 'rgba(236,230,242,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
  // the coupe, nose to the right and a little down the road
  c.translate(176, 164); c.rotate(-0.05);
  const path = (k, pts) => { c.fillStyle = k; c.beginPath(); pts.forEach((p, i) => (i ? c.quadraticCurveTo(...p) : c.moveTo(...p))); c.closePath(); c.fill(); };
  path('rgba(20,16,28,0.55)', [[-12, 2], [110, 12, 236, 2], [110, -8, -12, 2]]);
  path('#efe9ee', [[-8, -12], [-14, -44, 10, -47], [38, -50, 58, -68], [90, -80, 126, -62], [140, -50, 158, -46], [214, -42, 230, -24], [234, -10, 226, -6], [110, 0, -8, -12]]);
  path('#6e4a4d', [[92, -6], [120, -30, 158, -46], [214, -42, 230, -24], [234, -10, 226, -6], [160, -1, 92, -6]]);
  path('#181322', [[50, -49], [62, -66, 84, -70], [104, -70, 118, -60], [128, -52, 134, -47], [90, -47, 50, -49]]);
  path('#efe9ee', [[88, -47], [90, -60, 94, -70], [97, -70, 99, -70], [95, -58, 94, -47], [90, -47, 88, -47]]);
  path('#181322', [[-16, -50], [-18, -62, -12, -62], [6, -62, 22, -58], [22, -55, 22, -55], [0, -57, -10, -56], [-10, -50, -16, -50]]);
  path('#e0cfad', [[212, -36], [226, -32, 229, -25], [220, -26, 214, -28], [212, -32, 212, -36]]);
  for (const [x, k] of [[24, 1], [186, 0.9]]) for (const [r, ink] of [[21, '#1c1922'], [14, '#cdbfd8'], [11, '#4a4452'], [4, '#e6dcea']]) { c.fillStyle = ink; c.beginPath(); c.ellipse(x, -9, r * k, r, 0, 0, 7); c.fill(); }
  c.restore();
  c.save(); c.shadowColor = 'rgba(24,18,28,0.75)'; c.shadowOffsetY = 3; word('AHVENISTO', 262, 40, 74, '#f6f1f4', 470); c.restore();
  word('MÄKI YLÖS, KAASU POHJAAN', 262, 79, 19, '#f3dfe4', 430); word('HÄMEENLINNA   ·   RATA   ·   1967', 256, 181, 13, '#d9cfe0', 380);
  c.strokeStyle = 'rgba(24,18,28,0.8)'; c.lineWidth = 4; c.strokeRect(1, 1, 510, 190);
}

export function createAhvenisto(scene, world, { shadows = true, phone = false, sound = null, sun = null, rattle = null } = {}) {
  const halo = rallycrossHalo(scene, world, AHVENISTO), drift = driftHalo(scene, world, AHVENISTO), fork = FORK_SIGN ? createForkSign(world) : null, startSign = FORK_SIGN ? createForkSign(world, START_FORK) : null;
  const group = nearby(new THREE.Group());
  group.name = 'ahvenisto';
  scene.add(group);
  let hitsAt = null, built = false, done = false, life = null, leaves = 0, cone = null, clock = 0, thump = -1, bounce = -1;
  const floor = (x, z, i) => world.floorAt(x, z, Y[i] + 0.4);      // (the bridge's deck where the lap is on it)

  // the worn line, the tyre marks and the doughnuts (src/world/hml/tarmac.js), a stretch at a time as the car comes near
  const line = LINE_ON ? createAhvenistoLine(group, world, AHVENISTO, HW, floor) : null, rxLine = createRallycrossLine(group, world);

  // what lies on the tarmac beside the line, and what a car does to it (src/world/hml/tracklitter.js)
  const litter = LITTER && RICH_LOOK && sun ? createTrackLitter({ world, phone, sun, sound: rattle, P, HW, NORM, Y, floor, kerbs: KERBS, kerbWide: KERB_W, runs: RUNS, line }) : null;

  function* build() {
    const on = createShelf(group, phone);          // (a phone's many small lists on shared ones: src/world/shelf.js)
    askBaked(phone); if (LIFE) askLife();
    let wearTex = null, wearDone = !WEAR;
    if (WEAR) wearPicture(`${DATA}wear.webp`, phone).then((t) => { wearTex = t; }).catch((err) => console.warn('ahvenisto wear', err)).finally(() => { wearDone = true; });
    const turn = turnAhead(P), hits = WEAR ? impactPlaces(P, turn, RAILS.runs) : [];
    // ---- the painted white lines along both edges and the start line: one flat mesh on the ground's own tilt
    {
      const pos = [], idx = [], old = [], W = 0.15;
      // (each point's paint worn by where the wheels run, the fourth of its figures; src/world/hml/tarmac.js oldPaint)
      const age = LINE_ON ? paintAge(P, NORM) : null, box = 0.42;
      const strip = (pts, w, lift = 0.03) => {
        const o = pos.length / 3;
        for (let k = 0; k < pts.length; k++) {
          const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, nz = (b[0] - a[0]) / l * w / 2;
          for (const sg of [-1, 1]) { const x = pts[k][0] + nx * sg, z = pts[k][1] + nz * sg; pos.push(x, floor(x, z, pts[k][2]) + lift, z); old.push(pts[k][3] ?? box); }
          if (k) idx.push(o + 2 * k - 2, o + 2 * k - 1, o + 2 * k, o + 2 * k, o + 2 * k - 1, o + 2 * k + 1);
        }
      };
      for (const side of [-1, 1]) {
        // (in runs of 60 stations, so a long loop is not one strip, and a point every metre: the line lies on the ground)
        for (let i0 = 0; i0 < N; i0 += 60) {
          const pts = [];
          for (let s = i0; s <= Math.min(N, i0 + 60) + 1e-9; s += 0.5) { const e = edgeAt(s, side), i = Math.floor(s) % N; pts.push([e[0] - NORM[i][0] * side * W / 2, e[1] - NORM[i][1] * side * W / 2, i, age ? age[side][i] : 0]); }
          strip(pts, W);
          if (jobs.late()) yield;
        }
      }
      // the start line, across the tarmac at the lap's first point
      { const a = edgeAt(0, -1), b = edgeAt(0, 1), pts = []; for (let k = 0; k <= 12; k++) pts.push([a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12, 0]); strip(pts, 0.4); }
      // the race grid's boxes where a race puts the cars (src/race/grid.js gridOf, AHV_GRID; Martin, 21 Dec 2026: "lets try
      // yes" to ChatGPT's paint marks, whose own stagger is unknown): the pole line across the track 6 m behind the start
      // line, and before each car's nose a bar with short legs back, four abreast, eight rows
      {
        const G = gridOf(AHVENISTO), gx = -G.uz, gz = G.ux;
        const nearI = (x, z) => { let bi = 0, bd = 1e9; for (let i = N - 90; i < N + 10; i++) { const q = P[i % N], d = (q[0] - x) ** 2 + (q[1] - z) ** 2; if (d < bd) { bd = d; bi = i % N; } } return bi; };
        const at = (t, lat) => { const x = G.A[0] + G.ux * t + gx * lat, z = G.A[1] + G.uz * t + gz * lat; return [x, z, nearI(x, z)]; };
        const line = (t0, l0, t1, l1, w) => { const pts = []; for (let k = 0; k <= 6; k++) pts.push(at(t0 + (t1 - t0) * k / 6, l0 + (l1 - l0) * k / 6)); strip(pts, w); };
        const pole = HW[nearI(...at(GRID_LINE, 0))] - 0.3;
        line(GRID_LINE, -pole, GRID_LINE, pole, 0.25);
        const cols = [-1.5, -0.5, 0.5, 1.5].map((c) => c * AHV_GRID.colGap);
        for (let r = 0; r < 8; r++) {
          const tf = GRID_LINE - 0.35 - r * (AHV_GRID.rowGap ?? ROW_GAP);
          for (const lat of cols) {
            line(tf, lat - 1.1, tf, lat + 1.1, 0.12);
            for (const sg of [-1, 1]) line(tf, lat + sg * 1.04, tf - 1.2, lat + sg * 1.04, 0.12);
          }
          if (jobs.late()) yield;
        }
      }
      // (the drift course's paint where the rallycross goes over it: how far in it lies, tarmac.js oldPaint)
      { const o0 = old.length; yield* driftPaint(strip, P); for (let i = o0; i < old.length; i++) old[i] += underGravel(sharedDepth(pos[i * 3], pos[i * 3 + 2])); }
      yield* placeMarks(strip, P, NORM, edgeAt);
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      const nor = new Float32Array(pos.length); for (let i = 1; i < nor.length; i += 3) nor[i] = 1;
      g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
      g.setIndex(idx);
      if (LINE_ON) g.setAttribute('aAge', new THREE.Float32BufferAttribute(old, 1));
      const paint = thinFade(new THREE.MeshLambertMaterial({ color: 0xf1efe9, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      const lineMat = LINE_ON && THIN_ON ? oldPaint(paint) : paint;
      for (const part of cutSquares(g)) {
        const m = new THREE.Mesh(part, lineMat);
        m.name = 'ahvenisto lines'; m.receiveShadow = true; m.matrixAutoUpdate = false;
        if (THIN_ON) m.userData.within = THIN.value.y * 1.7;     // (faded out by there, to the frame's corners: src/world/thinfade.js)
        haze.inAside(m, false);
        on.add(m);
      }
    }
    yield;

    // ---- the guard rails and the walls (Martin, 21 Dec 2026, with photos of the circuit: "kerbing colour and shape
    // barrier visuals", "review the placement and sizing of all the track furniture"): the rails three steel beams to
    // about a metre, painted in blue and white sections of 4 m; the walls concrete blocks 1.1 m high in 2 m panels, blue
    // and white in turns with a row of round lifting holes; a catch fence over the pit wall. One merged piece a run.
    const paint = grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide }), 'metal');
    const concrete = grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true }), 'concrete');
    // the catch fence's mesh, and the paddock's tall lamp posts behind the pit wall (his photo of the grid: a post about
    // every 25 m, some 10 m high, its arm and head over the wall towards the track)
    const mesh = { pos: [], idx: [] }, lamp = { pos: [], col: [], idx: [] };
    // which way of a run's normal the track lies (asked of the nearest lap point): 1 along it, -1 against it
    const trackSide = (A, nx, nz) => {
      let best = 1e9, bi = 0;
      for (let i = 0; i < N; i += 2) { const d = (P[i][0] - A[0]) ** 2 + (P[i][1] - A[1]) ** 2; if (d < best) { best = d; bi = i; } }
      return (P[bi][0] - A[0]) * nx + (P[bi][1] - A[1]) * nz > 0 ? 1 : -1;
    };
    const lamps = [], fences = [];                  // (where the Blender lamp posts and fence posts go: x, y, z, yaw)
    function lampAt(A, sg, nx, nz) {
      const ox = -nx * sg, oz = -nz * sg;           // (away from the track)
      const C = [A[0] + ox * 3.2, A[1] + oz * 3.2], y = world.heightAt(C[0], C[1]), H = 10.5;
      if (kit.lamp) { lamps.push([C[0], y, C[1], Math.atan2(-ox, -oz)]); return; }
      const lq = (a, b, c, d, k) => { const o = lamp.pos.length / 3; lamp.pos.push(...a, ...b, ...c, ...d); for (let j = 0; j < 4; j++) lamp.col.push(k.r, k.g, k.b); lamp.idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      const box = (cx, cy, cz, w, h, d, k, ux, uz) => {
        // a box w across (along u's normal), d along u, h high, its foot at cy
        const vx = -uz, vz = ux, c = [];
        for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) c.push([cx + vx * w / 2 * a + ux * d / 2 * b, cz + vz * w / 2 * a + uz * d / 2 * b]);
        for (let e = 0; e < 4; e++) { const p = c[e], q = c[(e + 1) % 4]; lq([p[0], cy, p[1]], [q[0], cy, q[1]], [q[0], cy + h, q[1]], [p[0], cy + h, p[1]], k); }
        lq([c[0][0], cy + h, c[0][1]], [c[1][0], cy + h, c[1][1]], [c[2][0], cy + h, c[2][1]], [c[3][0], cy + h, c[3][1]], k);
        lq([c[3][0], cy, c[3][1]], [c[2][0], cy, c[2][1]], [c[1][0], cy, c[1][1]], [c[0][0], cy, c[0][1]], k);
      };
      box(C[0], y - 0.3, C[1], 0.22, H + 0.3, 0.22, POST, -ox, -oz);                                     // the pole
      box(C[0] - ox * 0.9, y + H - 0.12, C[1] - oz * 0.9, 0.1, 0.1, 1.9, POST, -ox, -oz);               // the arm
      box(C[0] - ox * 1.85, y + H - 0.3, C[1] - oz * 1.85, 0.32, 0.2, 0.7, HOLE, -ox, -oz);             // the head
    }
    // the Blender units (stage three of the film-like pass, on by default, `?finBake=0` without; a phone keeps the plain
    // shapes). With them a run is cut in stretches of some 70 m, each the unit's copies within NEAR of the camera and
    // the plain shapes beyond it (`userData.beyond`, the same sphere: one of the two is drawn), so the fine shapes are
    // only ever the few hundred metres round the car
    const kit = {};
    while (!wearDone) yield 'wait';
    if (wearTex) { jobs.upload(wearTex); yield; }
    if (FIN_BAKE && !phone) {
      kit.rail = yield* furnitureUnit('rail', 'metal', 2, { kind: 'rail', tex: wearTex }); kit.wall = yield* furnitureUnit('wallblock', 'concrete', 3, { kind: 'wall', tex: wearTex });
      kit.fence = yield* furnitureUnit('fencepost', 'metal');
      kit.lamp = yield* furnitureUnit('lamppost', 'metal');
    }
    // (where one length of the rail stands bent out of its joint: seen.js railSnags; cars come at the one from its left, at the other from its right)
    if (FIN_BAKE) { kit.crash = yield* furnitureUnit('railcrash', 'metal', 2, null, phone); kit.crashl = yield* furnitureUnit('railcrashl', 'metal', 2, null, phone); }
    const crashes = SNAGS.filter((s) => s.high < 0.8);
    hitsAt = hits.map((h) => [h.s, h.run.kind || 'rail', Math.round(h.at)]);
    // (where cars hit the barriers, src/world/hml/wear.js: scrapes in other cars' paint and a tyre's smear over 8 or 9 m, the
    // rail bent back up to a hand's width, a wall's block out of its line; the car's own check of the rail stays straight)
    for (const h of hits) {
      let a = 0, k = 0;
      const q = h.run.pts;
      for (; k + 2 < q.length; k++) { const l = Math.hypot(q[k + 1][0] - q[k][0], q[k + 1][1] - q[k][1]); if (a + l > h.at) break; a += l; }
      const l = Math.hypot(q[k + 1][0] - q[k][0], q[k + 1][1] - q[k][1]) || 1;
      h.away = -trackSide(q[k], -(q[k + 1][1] - q[k][1]) / l, (q[k + 1][0] - q[k][0]) / l);
    }
    const NEAR = 120, STRETCH = 72, runs = [];
    // (a rail over the bridge or the tunnel stands on the deck, or hard by its edge at its height, not on the road under it)
    const tops = (world.vectors?.decks || []).filter((d) => d.n?.startsWith('Ahvenisto')).map(deckUnder);
    const footAt = (run, x, z) => { const h = world.heightAt(x, z); if (run.deck) for (const f of tops) { const [out, top] = f(x, z); if (out < 1.6) return Math.max(h, top); } return h; };
    for (const run of RUNS) {
      const wall = run.kind === 'wall';
      if (!(wall ? kit.wall : kit.rail)) { runs.push({ run, pts: run.pts, k0: 0, sec0: 0, m0: 0 }); continue; }
      let i0 = 0, len = 0, sec0 = 0, m0 = 0;
      for (let i = 1; i < run.pts.length; i++) {
        len += Math.hypot(run.pts[i][0] - run.pts[i - 1][0], run.pts[i][1] - run.pts[i - 1][1]);
        if (len >= STRETCH || i === run.pts.length - 1) {
          runs.push({ run, pts: run.pts.slice(i0, i + 1), k0: i0, sec0, m0 });
          sec0 += Math.max(1, Math.round(len / (wall ? 3 : 2))); m0 += len; len = 0; i0 = i;
        }
      }
    }
    for (const { run, pts: q, k0, sec0, m0 } of runs) {
      const pos = [], col = [], idx = [], wall = run.kind === 'wall', fence = !!run.fence, wood = run.by === 'wood';
      const fix = { pos: [], col: [], idx: [] };          // (what stands at every distance: the catch fence's posts and wires)
      const unitKit = wall ? kit.wall : kit.rail;
      let nearSphere = null;
      // the run's sections, the same in both forms so that no colour changes as the one gives way to the other: 3 m
      // panels of the wall (Martin's photos: three slabs in one colour), 2 m of rail, coloured by twos
      let len = 0;
      for (let i = 1; i < q.length; i++) len += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]);
      const per = wall || run.cuts ? 1 : 2, step = len / Math.max(1, Math.round(len / (wall ? 3 : 2)));
      const tone = new THREE.Color(), chance = (n) => { const v = Math.sin((n + run.from * 7.7) * 91.7) * 43758.55; return v - Math.floor(v); };
      // (each section sun-bleached and dirty by its own chance; hit: where a car struck, darker in the plain shapes too)
      // (`cuts`: the metres along the run where its paint changes, as measured on the real one, tools/fin/ahvenisto-dress.py)
      const colourAt = (j) => {
        const n = run.cuts ? run.cuts.filter((m) => m < m0 + (j + 0.5) * step).length : Math.floor((sec0 + j) / per + 1e-6), c = run.paint === 'dark' ? DARK : run.paint === 'bare' ? CONCRETE : run.paint === 'steel' ? BARE : run.tone ? (n % 3 ? WHITE : BARE) : n % 2 ? BLUE : WHITE;
        if (!WEAR) return c;
        const k = 0.86 + 0.14 * chance(n), g = 0.16 * chance(n + 0.5), l = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
        return tone.setRGB((c.r + (l * 1.15 - c.r) * g) * k, (c.g + (l * 1.1 - c.g) * g) * k, (c.b + (l - c.b) * g) * k);
      };
      // (how worn its sections are: in stretches, by a slow wave of the run's own, and the places cars hit)
      const mine = hits.filter((h) => h.run === run), sect = wall ? 3 : 2, tile = TILE[wall ? 'wall' : 'rail'], long = tile / sect;
      const wearAt = (j) => {
        const n = sec0 + j, base = (wood ? 0.5 : 0.6) + 0.3 * Math.sin(n * 0.31 + run.from) * Math.sin(n * 0.083 + 1.7) + 0.16 * (chance(n + 0.25) - 0.5);
        let hard = 0, from = 0;
        for (const h of mine) { const j0 = Math.floor((h.at - tile * (h.flip ? 0.6 : 0.4)) / sect); if (n >= j0 && n < j0 + long) { hard = h.flip ? -h.hard : h.hard; from = j0 / long; } }
        return [Math.min(1, base + Math.abs(hard) * 0.35), hard, n / long, from];
      };
      const dent = mine.length ? (t) => { let o = 0; for (const h of mine) o += h.away * h.hard * (wall ? 0.05 : 0.17) * Math.exp(-(((sec0 * step + t - h.at) / 2.2) ** 2)); return o; } : null;
      // the bent joints on this stretch: the rail is left out there and the bent piece set in
      const gaps = [], torn = [[], []];
      if (!wall && kit.crash && kit.crashl) {
        for (const s of crashes) {
          const x = s.x - s.nx * 0.1, z = s.z - s.nz * 0.1;
          for (let i = 0, a = 0; i + 1 < q.length; i++) {
            const dx = q[i + 1][0] - q[i][0], dz = q[i + 1][1] - q[i][1], l = Math.hypot(dx, dz) || 1, u = ((x - q[i][0]) * dx + (z - q[i][1]) * dz) / l, off = Math.abs((x - q[i][0]) * dz - (z - q[i][1]) * dx) / l;
            if (off < 0.2 && u >= 0 && u < l && !s.laid) {
              const t = a + u, ux = s.nz, uz = -s.nx, y = footAt(run, x, z), left = fromLeft(s.x, s.z, s.nx, s.nz);
              if (t > 1.3 && t < len - 1.3) gaps.push([t - 1, t + 1]);
              const c = new THREE.Color().copy(colourAt(Math.floor(t / step))).multiplyScalar(0.94);
              torn[left ? 0 : 1].push([x, y, z, Math.atan2(s.nx, s.nz), c, Math.atan2(footAt(run, x + ux, z + uz) - footAt(run, x - ux, z - uz), 2)]);
              s.laid = true;
            }
            a += l;
          }
        }
        gaps.sort((a, b) => a[0] - b[0]);
      }
      if (unitKit) {
        const ms = yield* layRun(unitKit, q, q.map(([x, z]) => footAt(run, x, z)), colourAt, { shadows: shadows && wall, within: NEAR, name: wall ? 'wall' : 'rail', wear: wearTex && wearAt, bend: wearTex && dent, loose: wearTex && wall ? 0.018 : 0, gaps: gaps.length ? gaps : null });
        for (const m of ms) { if (!wall) haze.inAside(m, false); on.add(m); nearSphere = m.boundingSphere; }
      }
      // (as far as the fine rail itself, a plain one goes on past that; over a phone's plain rail)
      torn.forEach((list, k) => { if (list.length) for (const m of placeUnits(k ? kit.crashl : kit.crash, list, { within: phone ? 110 : NEAR, name: 'old crash' })) { if (nearSphere) m.boundingSphere = nearSphere.clone(); haze.inAside(m, false); on.add(m); } });
      let c = WHITE;
      const quad = (a, b, cc, d, k = c, to = null) => { const t = to || { pos, col, idx }, o = t.pos.length / 3; t.pos.push(...a, ...b, ...cc, ...d); for (let j = 0; j < 4; j++) t.col.push(k.r, k.g, k.b); t.idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      const hs = q.map(([x, z]) => footAt(run, x, z));
      let along = 0;
      for (let kk = 0; kk + 1 < q.length; kk++) {
        const k = kk + k0;                 // (the point's number in its whole run: the fence's posts and lamps go by it)
        const A = q[kk], B = q[kk + 1], ya = hs[kk], yb = hs[kk + 1];
        const l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, nx = -(B[1] - A[1]) / l, nz = (B[0] - A[0]) / l, tx = (B[0] - A[0]) / l, tz = (B[1] - A[1]) / l;
        // (a piece of the run cut at each panel's or section's end, so the colours change there)
        let s0 = 0;
        while (s0 < l - 1e-6) {
          const j = Math.floor(((along + s0) / step + sec0) / per + 1e-6);
          const s1 = Math.max(s0 + 1e-3, Math.min(l, ((j + 1) * per - sec0) * step - along)), f0 = s0 / l, f1 = s1 / l;
          c = colourAt(j * per - sec0);
          const a = [A[0] + (B[0] - A[0]) * f0, A[1] + (B[1] - A[1]) * f0], b = [A[0] + (B[0] - A[0]) * f1, A[1] + (B[1] - A[1]) * f1];
          const y0 = ya + (yb - ya) * f0, y1 = ya + (yb - ya) * f1;
          const at = (p, y, out, up) => [p[0] + nx * out, y + up, p[1] + nz * out];
          if (wall) {
            // an upright panel 1.1 m high and 0.4 thick, as in Martin's photos: both faces, the top, six holes a face
            const H = 1.1, t = 0.2;
            quad(at(a, y0, t, -0.3), at(b, y1, t, -0.3), at(b, y1, t, H), at(a, y0, t, H));
            quad(at(b, y1, -t, -0.3), at(a, y0, -t, -0.3), at(a, y0, -t, H), at(b, y1, -t, H));
            quad(at(a, y0, t, H), at(b, y1, t, H), at(b, y1, -t, H), at(a, y0, -t, H), CONCRETE);
            for (let u = 0.25; u < s1 - s0; u += 0.5) for (const sg of [-1, 1]) {
              const g = u / (s1 - s0), m = [a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g], ym = y0 + (y1 - y0) * g + 0.84, r = 0.05, o = sg * (t + 0.012);
              quad([m[0] + nx * o - tx * r, ym - r, m[1] + nz * o - tz * r], [m[0] + nx * o + tx * r, ym - r, m[1] + nz * o + tz * r], [m[0] + nx * o + tx * r, ym + r, m[1] + nz * o + tz * r], [m[0] + nx * o - tx * r, ym + r, m[1] + nz * o - tz * r], HOLE);
            }
          } else {
            // three beams, each a shallow fold standing 4 cm proud at its middle, on both faces of the posts
            for (const yb0 of [0.28, 0.52, 0.76]) for (const sg of [-1, 1]) {
              quad(at(a, y0, 0.05 * sg, yb0), at(b, y1, 0.05 * sg, yb0), at(b, y1, 0.09 * sg, yb0 + 0.11), at(a, y0, 0.09 * sg, yb0 + 0.11));
              quad(at(a, y0, 0.09 * sg, yb0 + 0.11), at(b, y1, 0.09 * sg, yb0 + 0.11), at(b, y1, 0.05 * sg, yb0 + 0.22), at(a, y0, 0.05 * sg, yb0 + 0.22));
            }
          }
          s0 = s1;
        }
        if (!wall) {
          // a post at each joint, galvanised: two crossed sheets
          const px = tx * 0.05, pz = tz * 0.05;
          quad([A[0] - px, ya - 0.3, A[1] - pz], [A[0] + px, ya - 0.3, A[1] + pz], [A[0] + px, ya + 1.0, A[1] + pz], [A[0] - px, ya + 1.0, A[1] - pz], POST);
          quad(at2(A, ya, nx, nz, -0.05, -0.3), at2(A, ya, nx, nz, 0.05, -0.3), at2(A, ya, nx, nz, 0.05, 1.0), at2(A, ya, nx, nz, -0.05, 1.0), POST);
        }
        if (fence) {
          // the catch fence stands behind the wall, on the paddock's side (his photos): a galvanised post every 2 m, 3.3 m
          // tall, a pipe along the wall's back edge, the mesh one see-through sheet from the ground up, as Audru's
          const sg = trackSide(A, nx, nz), v = -sg * 0.5, p0 = -sg * 0.3;
          const n = Math.max(1, Math.round(l / 2));
          for (let i = 0; i < n; i++) {
            const f = i / n, x = A[0] + (B[0] - A[0]) * f + nx * v, z = A[1] + (B[1] - A[1]) * f + nz * v, y = ya + (yb - ya) * f;
            if (kit.fence) { fences.push([x, y, z, Math.atan2(nx * sg, nz * sg)]); continue; }
            quad([x - nx * 0.03, y, z - nz * 0.03], [x + nx * 0.03, y, z + nz * 0.03], [x + nx * 0.03, y + 3.3, z + nz * 0.03], [x - nx * 0.03, y + 3.3, z - nz * 0.03], POST, fix);
            quad([x - tx * 0.03, y, z - tz * 0.03], [x + tx * 0.03, y, z + tz * 0.03], [x + tx * 0.03, y + 3.3, z + tz * 0.03], [x - tx * 0.03, y + 3.3, z - tz * 0.03], POST, fix);
          }
          for (const [h, w, k0c] of [[1.1, 0.11, PIPE], [3.2, 0.05, POST]]) {
            const at0 = h < 2 ? p0 : v;
            quad(at2(A, ya, nx, nz, at0, h), at2(B, yb, nx, nz, at0, h), at2(B, yb, nx, nz, at0, h + w), at2(A, ya, nx, nz, at0, h + w), k0c, fix);
          }
          const o = mesh.pos.length / 3;
          mesh.pos.push(...at2(A, ya, nx, nz, v, 0.1), ...at2(B, yb, nx, nz, v, 0.1), ...at2(B, yb, nx, nz, v, 3.22), ...at2(A, ya, nx, nz, v, 3.22));
          mesh.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
          if (wall ? k % 6 === 3 && k < 46 : k % 9 === 7) lampAt(B, sg, nx, nz);       // (along the pit straight, ~24 m apart, and round the first bend's inside)
        }
        along += l;
      }
      for (const t of [{ pos, col, idx }, fix]) {
        if (!t.idx.length) continue;
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(t.pos, 3));
        g.setAttribute('color', new THREE.Float32BufferAttribute(t.col, 3));
        g.setIndex(t.idx);
        g.computeVertexNormals();
        metreUV(g, wall ? 'concrete' : 'metal');
        const m = new THREE.Mesh(g, wall ? concrete : paint);
        m.name = t === fix ? 'ahvenisto fence posts' : wall ? 'ahvenisto wall' : 'ahvenisto rail'; m.matrixAutoUpdate = false;
        m.castShadow = shadows && wall; m.receiveShadow = true;
        if (!wall) haze.inAside(m, false);           // (a thin rail is nothing in the looks the paint mirrors)
        m.userData.within = phone ? 260 : 420;
        // (the plain shapes give way to the unit's copies near: the same sphere as theirs, so one of the two is drawn)
        if (t !== fix && nearSphere) { g.boundingSphere = nearSphere.clone(); m.userData.beyond = NEAR; }
        on.add(m);
      }
      if (jobs.late()) yield;
    }
    // ---- the cone the drift layout's slide begins past (drift.js)
    {
      cone = driftCone(group, world, sound);
      for (const c of cone.meshes) { c.castShadow = shadows; haze.inAside(c, false); }
    }
    yield;
    // (and the slabs that have come forward out of the concrete walls)
    { const slabs = SNAGS.filter((s) => s.high >= 0.8); if (slabs.length) { const m = snagBlocks('concrete', slabs, (x, z) => world.heightAt(x, z), { within: phone ? 130 : 240 }); haze.inAside(m, false); on.add(m); } }
    // (the fence's and the lamps' posts as Blender units, one shape each at every distance: 80 and 140 triangles)
    yield* on.flush();
    if (fences.length) for (const m of placeUnits(kit.fence, fences, { within: 260, name: 'fence post' })) { haze.inAside(m, false); on.add(m); }
    if (lamps.length) for (const m of placeUnits(kit.lamp, lamps, { shadows, within: 500, name: 'lamp post' })) on.add(m);
    // (the high white fences' mesh with it, seen.js)
    if (LIFE) seenMesh(world, (a, b, c, d) => { const o = mesh.pos.length / 3; mesh.pos.push(...a, ...b, ...c, ...d); mesh.idx.push(o, o + 1, o + 2, o, o + 2, o + 3); });
    if (mesh.idx.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(mesh.pos, 3));
      g.setIndex(mesh.idx);
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x9aa0aa, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false }));
      m.name = 'ahvenisto catch fence'; m.matrixAutoUpdate = false; m.userData.within = phone ? 260 : 500;
      haze.inAside(m, false);
      on.add(m);
    }
    if (lamp.idx.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(lamp.pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(lamp.col, 3));
      g.setIndex(lamp.idx);
      g.computeVertexNormals();
      metreUV(g, 'metal');
      const m = new THREE.Mesh(g, paint);
      m.name = 'ahvenisto lamp posts'; m.matrixAutoUpdate = false; m.castShadow = shadows; m.receiveShadow = true;
      on.add(m);
    }
    // ---- the boards' faces and the marshals' numbers (FURN, placed in ahvenistoWorld, and seen.js): one small picture,
    // painted once: the place's name, three track boards, the numbers, six boards of made-up trades and a banner
    if (FURN && (FURN.posts.length || FURN.signs.length)) {
      const K = paintScale(), cv = document.createElement('canvas');
      cv.width = Math.round(512 * K); cv.height = Math.round(FACE_H * K);
      const c = cv.getContext('2d');
      c.scale(cv.width / 512, cv.height / FACE_H);
      paintFaces(c);
      const tex = new THREE.CanvasTexture(cv);
      tex.colorSpace = THREE.SRGBColorSpace;
      const face = { pos: [], uv: [], idx: [] }, steel = { pos: [], col: [], idx: [] };
      // a face: centre (x, y of its foot, z), facing f, w wide, h high, the picture's box u0..u1, v0..v1 (from the top)
      const faceQuad = (x, y, z, fx, fz, w, h, u0, u1, t0, t1) => {
        const ax = -fz * w / 2, az = fx * w / 2, o = face.pos.length / 3;       // (a: the viewer's left)
        face.pos.push(x + ax, y, z + az, x - ax, y, z - az, x - ax, y + h, z - az, x + ax, y + h, z + az);
        face.uv.push(u0 / 512, 1 - t1 / FACE_H, u1 / 512, 1 - t1 / FACE_H, u1 / 512, 1 - t0 / FACE_H, u0 / 512, 1 - t0 / FACE_H);
        face.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
      };
      const sq = (a, b, cc, d, k) => { const o = steel.pos.length / 3; steel.pos.push(...a, ...b, ...cc, ...d); for (let j = 0; j < 4; j++) steel.col.push(k.r, k.g, k.b); steel.idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      const box = (cx, cy, cz, w, h, d, k, ux, uz) => {
        const vx = -uz, vz = ux, q = [];
        for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) q.push([cx + vx * w / 2 * a + ux * d / 2 * b, cz + vz * w / 2 * a + uz * d / 2 * b]);
        for (let e = 0; e < 4; e++) { const p = q[e], r = q[(e + 1) % 4]; sq([p[0], cy, p[1]], [r[0], cy, r[1]], [r[0], cy + h, r[1]], [p[0], cy + h, p[1]], k); }
        sq([q[0][0], cy + h, q[0][1]], [q[1][0], cy + h, q[1][1]], [q[2][0], cy + h, q[2][1]], [q[3][0], cy + h, q[3][1]], k);
      };
      const GREY = new THREE.Color(0x8d939b);
      for (const b of FURN.signs) {
        const y = world.heightAt(b.x, b.z);
        box(b.x, y + b.foot, b.z, b.w + 0.1, b.h + 0.1, 0.1, GREY, b.fx, b.fz);                    // the panel's back
        for (const u of legsOf(b)) box(b.x - b.fz * u - b.fx * 0.1, y - 0.6, b.z + b.fx * u - b.fz * 0.1, 0.14, b.foot + b.h * 0.9 + 0.6, 0.14, POST, b.fx, b.fz);
        faceQuad(b.x + b.fx * 0.07, y + b.foot + 0.05, b.z + b.fz * 0.07, b.fx, b.fz, b.w, b.h, 1, 511, 1, 191);
      }
      for (const p of FURN.posts) {
        const y = world.heightAt(p.x, p.z), [u0, t0, u1, t1] = numberCell(p.num);
        if (!LIFE) for (const sg of [-1, 1]) box(p.x - p.fz * sg * 1.25, y - 0.2, p.z + p.fx * sg * 1.25, 0.06, 2.5, 0.06, WHITE, p.fx, p.fz);       // (the frame itself: seen.js)
        faceQuad(p.x + p.fx * 0.06, y + 1.71, p.z + p.fz * 0.06, p.fx, p.fz, 0.8, 0.46, u0, u1, t0, t1);
      }
      if (LIFE) seenFaces(world, (x, y, z, fx, fz, w, h, kind, n) => { const [u0, t0, u1, t1] = faceCell(kind, n); faceQuad(x, y, z, fx, fz, w, h, u0, u1, t0, t1); });
      const gs = new THREE.BufferGeometry();
      gs.setAttribute('position', new THREE.Float32BufferAttribute(steel.pos, 3));
      gs.setAttribute('color', new THREE.Float32BufferAttribute(steel.col, 3));
      gs.setIndex(steel.idx);
      gs.computeVertexNormals();
      metreUV(gs, 'metal');
      const ms = new THREE.Mesh(gs, paint);
      ms.name = 'ahvenisto posts and boards'; ms.matrixAutoUpdate = false; ms.castShadow = shadows; ms.receiveShadow = true;
      ms.userData.within = phone ? 260 : 420;
      on.add(ms);
      const gf = new THREE.BufferGeometry();
      gf.setAttribute('position', new THREE.Float32BufferAttribute(face.pos, 3));
      gf.setAttribute('uv', new THREE.Float32BufferAttribute(face.uv, 2));
      gf.setIndex(face.idx);
      gf.computeVertexNormals();
      const mf = new THREE.Mesh(gf, new THREE.MeshLambertMaterial({ map: tex }));
      mf.name = 'ahvenisto board faces'; mf.matrixAutoUpdate = false; mf.receiveShadow = true;
      mf.userData.within = phone ? 260 : 420;
      haze.inAside(mf, false);
      on.add(mf);
      yield;
    }
    // ---- the kerbs: flat concrete 1 m wide outside the white line, a 4 cm crown, blue and white stripes of 1.2 m
    if (KERBS.length) {
      const pos = [], col = [], idx = [], wr = [], old = new THREE.Color();
      // (a row of three corners at station s; a stripe's ends split at exact multiples of KERB_STRIPE along the line,
      // a pair of rows in the two colours there: ChatGPT's review of 21 Dec 2026 found the colour changing on the next
      // quarter station's row, stripes 0.84 to 1.64 m)
      const row = (s, side, a, k, last) => {
        const i = Math.floor(s) % N, e = edgeAt(s, side), n = [NORM[i][0] * side, NORM[i][1] * side], o = pos.length / 3;
        for (const [d, up] of [[-0.05, 0.0], [KERB_W * 0.5, 0.04], [KERB_W, 0.0]]) {
          const x = e[0] + n[0] * d, z = e[1] + n[1] * d;
          pos.push(x, floor(x, z, i) - kerbHeight(x, z) + 0.025 + up, z);   // (the ground under the kerb, not its rise)
          // (its paint as old as the kerb: some fresh, some gone pale; worn most in its middle, where the bend's apex is)
          // (the white greys a little; the blue wears through to the white and the concrete under it, a stripe more than the next:
          // in Martin's recording of 23 Dec 2026 the kerbs read as white with a little blue left)
          const f = k === BLUE ? Math.min(0.94, worst.blue + 0.3 * worst.stripe) : worst.pale;
          if (k === BLUE) old.setRGB(k.r + (0.7 - k.r) * f, k.g + (0.71 - k.g) * f, k.b + (0.73 - k.b) * f); else old.setRGB(k.r + (0.62 - k.r) * f, k.g + (0.61 - k.g) * f, k.b + (0.6 - k.b) * f);
          col.push(old.r, old.g, old.b);
          const t = Math.min(1, Math.max(0, (s - worst.a) / (worst.b - worst.a)));
          wr.push(worst.k * (0.5 + 0.5 * Math.sin(Math.PI * t)), 0, s * 2 / TILE.kerb + worst.a * 0.37, 1 - Math.max(0, d) / KERB_W);
        }
        if (last >= 0) idx.push(last, last + 1, o + 1, last, o + 1, o, last + 1, last + 2, o + 2, last + 1, o + 2, o + 1);
        return o;
      };
      let worst = null;
      for (const [side, a, b] of KERBS) {
        const c = Math.sin(a * 12.9898 + side) * 43758.5453, u = c - Math.floor(c);
        worst = { a, b, k: WEAR ? 0.72 + 0.28 * u : 0, pale: WEAR ? 0.05 + 0.2 * ((u * 7.3) % 1) : 0, blue: WEAR ? 0.38 + 0.27 * ((u * 7.3) % 1) : 0, stripe: 0 };
        let along = 0, stripe = 0, last = row(a, side, a, WHITE, -1);
        for (let s = a; s < b - 1e-9; s += 0.25) {
          const t = Math.min(s + 0.25, b), e = edgeAt(s, side), f = edgeAt(t, side);
          const len = Math.hypot(f[0] - e[0], f[1] - e[1]);
          // every stripe end inside this step, at its own place along it
          while ((stripe + 1) * KERB_STRIPE < along + len - 0.02) {
            stripe++;
            const at = s + (t - s) * ((stripe * KERB_STRIPE - along) / len);
            last = row(at, side, a, stripe % 2 ? WHITE : BLUE, last);
            worst.stripe = WEAR ? Math.abs(Math.sin(stripe * 12.9898 + a) * 43758.5453) % 1 : 0;
            last = row(at, side, a, stripe % 2 ? BLUE : WHITE, -1);
          }
          along += len;
          last = row(t, side, a, stripe % 2 ? BLUE : WHITE, last);
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, 'concrete');
      g.setAttribute('aWear', new THREE.Float32BufferAttribute(wr, 4));
      const kerbMat = worn(grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }), 'concrete'), 'kerb', wearTex);
      for (const part of cutSquares(g)) {
        const m = new THREE.Mesh(part, kerbMat);
        m.name = 'ahvenisto kerbs'; m.matrixAutoUpdate = false; m.receiveShadow = true;
        m.userData.within = phone ? 260 : 420;
        on.add(m);
      }
    }
    // ---- the tarmac's wear (ChatGPT's review of 21 Dec 2026: "apron repairs, braking wear and shoulder variation ...
    // using the existing road material"): marks that darken or lighten the ground's own tarmac, Pirita's kind
    // (src/world/tln/multiply.js, one program for both): mended patches, most on the stadium's older apron; crack seals
    // in the woods; the edges' last half metre broken and paler in stretches; and before each sharp bend the braking
    // zone's rubber, a broad soft darkening over the middle of the track (no tyre streaks: Martin, 30 Nov 2026, at
    // Pirita, only marks from laps driven). Laid by a seeded rule, not read off a photo.
    {
      let seed = 4711;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      const pos = [], uv = [], fa = [], ka = [], idx = [];
      let n = 0;
      const at = (s, o) => {
        const i = Math.floor(((s % N) + N) % N), j = (i + 1) % N, f = s - Math.floor(s);
        const nx = NORM[i][0] + (NORM[j][0] - NORM[i][0]) * f, nz = NORM[i][1] + (NORM[j][1] - NORM[i][1]) * f;
        return [P[i][0] + (P[j][0] - P[i][0]) * f + nx * o, P[i][1] + (P[j][1] - P[i][1]) * f + nz * o, i];
      };
      const hwAt = (s) => HW[Math.floor(((s % N) + N) % N)];
      const along = (sa, sb, o, step = 0.75) => { const out = []; for (let s = sa; s < sb; s += step) out.push(at(s, typeof o === 'function' ? o(s) : o)); out.push(at(sb, typeof o === 'function' ? o(sb) : o)); return out; };
      const ribbon = (pts, w0, F, kind, round = false) => {      // (round: as wide as a circle is there, a stain)
        if (pts.length < 2) return;
        let len = 0, w = w0;
        for (let k = 0; k < pts.length; k++) {
          const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)];
          const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
          if (k) len += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]);
          if (round) w = w0 * Math.sqrt(Math.max(0.0004, 1 - (2 * k / (pts.length - 1) - 1) ** 2));
          for (const sd of [-1, 1]) {
            const x = pts[k][0] - (dz / l) * (w / 2) * sd, z = pts[k][1] + (dx / l) * (w / 2) * sd;
            pos.push(x, (pts[k][3] ?? floor(x, z, pts[k][2])) + 0.03, z); uv.push(sd < 0 ? 0 : 1, len); fa.push(F[0], F[1], F[2]); ka.push(kind);
          }
          if (k) idx.push(n - 2, n - 1, n, n, n - 1, n + 1);
          n += 2;
        }
      };
      const PATCH = [[0.8, 0.8, 0.82], [0.86, 0.86, 0.88], [0.74, 0.74, 0.77], [1.09, 1.08, 1.06]];
      const SEAL = [0.68, 0.68, 0.71], RUBBER = [0.86, 0.86, 0.88], PALE = [1.1, 1.09, 1.07];
      // (stations are 2 m; the lap's own count: s from 0 to N)
      for (let s = rnd() * 10; s < N; s += (inStadium(Math.floor(s)) ? 6 : 14) + rnd() * 14) {
        const h = hwAt(s), F = PATCH[rnd() < 0.15 ? 3 : rnd() < 0.35 ? 2 : rnd() < 0.6 ? 1 : 0], kind = rnd();
        if (kind < 0.45) { const side = rnd() < 0.5 ? 1 : -1, len = 0.8 + rnd() * 2; ribbon(along(s, s + len, side * (h / 2 - 0.1), 0.6), h - 0.4 + rnd() * 0.4, F, 0); }
        else if (kind < 0.65) { const len = 0.5 + rnd() * 0.7, pts = []; for (let o = -h + 0.1; o <= h - 0.1 + 1e-6; o += (2 * h - 0.2) / 4) pts.push(at(s, o)); ribbon(pts, len, F, 0); }
        else { const side = rnd() < 0.5 ? 1 : -1, len = 0.6 + rnd() * 0.8; ribbon(along(s, s + len, side * (0.8 + rnd() * (h - 2)), 0.3), 1 + rnd() * 1.6, F, 0); }
      }
      if (jobs.late()) yield;
      for (let s = rnd() * 20; s < N; ) {                         // crack seals along, in the woods
        const len = 6 + rnd() * 25, o0 = (rnd() - 0.5) * 2, wob = rnd() * 6, sb = Math.min(N - 1, s + len);
        if (!inStadium(Math.floor(s))) ribbon(along(s, sb, (q) => o0 + 0.18 * Math.sin((q - s) * 0.22 + wob) + 0.07 * Math.sin((q - s) * 0.94)), 0.08, SEAL, 1);
        s = sb + 4 + rnd() * 25;
      }
      for (let s = rnd() * 8; s < N; s += 4 + rnd() * 14) {      // and across
        if (inStadium(Math.floor(s)) && rnd() < 0.6) continue;
        const h = hwAt(s), pts = [], wob = rnd() * 6;
        for (let o = -h + 0.3; o <= h - 0.3 + 1e-6; o += (2 * h - 0.6) / 6) pts.push(at(s + 0.18 * Math.sin(o * 1.3 + wob) + o * 0.03, o));
        ribbon(pts, 0.08, SEAL, 1);
      }
      if (jobs.late()) yield;
      for (let s = rnd() * 10; s < N; s += 6 + rnd() * 20) {    // the edges broken and paler in stretches
        const side = rnd() < 0.5 ? 1 : -1, len = 3 + rnd() * 10;
        ribbon(along(s, Math.min(N - 1, s + len), (q) => side * (hwAt(q) - 0.3)), 0.45 + rnd() * 0.3, PALE, side > 0 ? 11 : 10);
      }
      // the worn margin past the white line or a kerb's far side (ChatGPT's dry plan of 21 Dec 2026, #2274: "a narrow worn
      // margin beyond the white line or outer kerb. Break it at asphalt aprons, bridges and pit openings"): dust and
      // trodden grass 0.4 to 0.9 m wide in stretches, only where the map's grass is there at the track's own height (so
      // not over the paved aprons, the stadium's openings or off the deck). Torn on its far side, in grains (kinds 10 and 11 of
      // multiply.js, 26 Dec 2026: soft at both sides it read as a blur along the line)
      const DUST = [0.78, 0.73, 0.65];
      const kerbAt = { 1: new Uint8Array(N), '-1': new Uint8Array(N) };
      for (const [side, a, b] of KERBS) for (let i = a; i <= b; i++) kerbAt[side][i % N] = 1;
      for (const side of [1, -1]) {
        for (let s = rnd() * 6; s < N - 2; ) {
          const len = 8 + rnd() * 30, w = 0.4 + rnd() * 0.5, pts = [];
          for (let q = s; q < Math.min(N - 1, s + len); q += 0.75) {
            const i = Math.floor(q) % N, e = edgeAt(q, side), o = TARMAC_OUT + (kerbAt[side][i] ? KERB_W + 0.05 : 0.02) + w / 2;
            const x = e[0] + NORM[i][0] * side * o, z = e[1] + NORM[i][1] * side * o;
            const ok = !inStadium(i) && world.surfaceAt(x, z) === SURFACE.GRASS && Math.abs(world.heightAt(x, z) - Y[i]) < 0.8;
            if (ok) { pts.push([x, z, i]); continue; }
            if (pts.length > 3) ribbon(pts, w, DUST, side > 0 ? 10 : 11);
            pts.length = 0;
          }
          if (pts.length > 3) ribbon(pts, w, DUST, side > 0 ? 10 : 11);
          s += len + 3 + rnd() * 18;
        }
        if (jobs.late()) yield;
      }
      // the ground's shade at the foot of every rail and wall (the realism run of 21 Dec 2026, Martin's photos: grass darker
      // and greener under the beams, a damp dark band along the pit wall's blocks): a soft band along each run's line, as
      // wide as the shade a rail or block throws in the sky's light, on the ground's own height under it
      const FOOT = [0.74, 0.76, 0.76], FOOT_WALL = [0.66, 0.67, 0.7];
      for (const run of RUNS) {
        const wall = run.kind === 'wall', q = run.pts, pts = [];
        for (let k = 0; k + 1 < q.length; k++) {
          const A = q[k], B = q[k + 1], l = Math.hypot(B[0] - A[0], B[1] - A[1]);
          for (let u = 0; u < l; u += 1.5) { const x = A[0] + (B[0] - A[0]) * u / l, z = A[1] + (B[1] - A[1]) * u / l, h = world.heightAt(x, z); if (world.floorAt(x, z, h + 12) > h + 1) { if (pts.length > 1) ribbon(pts.splice(0), wall ? 1.5 : 1.0, wall ? FOOT_WALL : FOOT, 1); pts.length = 0; continue; } pts.push([x, z, run.from % N, h]); }
        }
        const e = q[q.length - 1]; pts.push([e[0], e[1], run.from % N, world.heightAt(e[0], e[1])]);
        ribbon(pts, wall ? 1.5 : 1.0, wall ? FOOT_WALL : FOOT, 1);
      }
      if (jobs.late()) yield;
      // braking zones: the heading's turn over the 20 m ahead; where it peaks over 35 degrees, the 50 m before turn-in
      for (let i = 0; i < N; i++) {
        if (turn[i] < 0.6 || turn[i] < turn[(i + N - 1) % N] || turn[i] < turn[(i + 1) % N]) continue;
        let skip = false;
        for (let k = 1; k <= 30; k++) if (turn[(i + N - k) % N] > turn[i]) skip = true;
        if (skip) continue;
        ribbon(along(i - 25, i + 2, 0, 1), Math.min(4.2, 2 * HW[i] - 2), RUBBER, 1);
      }
      // and its history: stretches laid anew, oil, crumbs of rubber, the grid's own marks (src/world/hml/tarmac.js)
      if (LINE_ON) {
        const G = gridOf(AHVENISTO), gx = -G.uz, gz = G.ux, boxes = [];
        const nearI = (x, z) => { let bi = 0, bd = 1e9; for (let i = N - 90; i < N + 10; i++) { const q = P[i % N], d = (q[0] - x) ** 2 + (q[1] - z) ** 2; if (d < bd) { bd = d; bi = i % N; } } return bi; };
        for (let r = 0; r < 8; r++) for (const c of [-1.5, -0.5, 0.5, 1.5]) {
          const tf = GRID_LINE - 0.35 - r * (AHV_GRID.rowGap ?? ROW_GAP), lat = c * AHV_GRID.colGap;
          boxes.push((t, o) => { const x = G.A[0] + G.ux * (tf + t) + gx * (lat + o), z = G.A[1] + G.uz * (tf + t) + gz * (lat + o); return [x, z, nearI(x, z)]; });
        }
        yield* tarmacHistory({ P, HW, NORM, rnd, at, along, ribbon, boxes, late: () => jobs.late() });
      }
      if (idx.length) {
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        geo.setAttribute('f', new THREE.Float32BufferAttribute(fa, 3));
        geo.setAttribute('k', new THREE.Float32BufferAttribute(ka, 1));
        geo.setIndex(idx);
        const mat = multiplyMaterial();
        for (const part of cutSquares(geo)) {
          const m = new THREE.Mesh(part, mat);
          m.name = 'ahvenisto wear'; m.userData.ahead = true; m.renderOrder = 2; m.matrixAutoUpdate = false;
          haze.inAside(m, false);
          on.add(m);
        }
      }
      yield;
    }
    if (fork) yield* fork.build(on);
    if (startSign) yield* startSign.build(on);
    if (DRIFT_LINES) yield* driftRubber(on, { mid: DRIFT_COURSE.mid, long: 860, name: 'ahvenisto drift lines', top: floor, P, both: sharedDepth });
    yield* on.flush();
    yield* rallycrossWear(on, world, haze);
    yield* rallycrossTrail(on, world, haze);
    // ---- the tunnel's walls: the face to the road and a top 0.5 m deep
    if (WALLS.length) {
      WALLS = fitWings(world);
      world.addPiers(WALLS.filter((w) => w[10]).map(pierOf));
      const pos = [], idx = [], col = [], GREY = new THREE.Color(0xb9b4bd);
      const quad = (a, b, c, d) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); for (let j = 0; j < 4; j++) col.push(GREY.r, GREY.g, GREY.b); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      WALLS.forEach(([ax, az, bx, bz, ra, rb, ta, tb, nx, nz]) => {
        quad([ax, ra - 0.6, az], [bx, rb - 0.6, bz], [bx, tb, bz], [ax, ta, az]);
        quad([ax, ta, az], [bx, tb, bz], [bx + nx * 0.5, tb, bz + nz * 0.5], [ax + nx * 0.5, ta, az + nz * 0.5]);
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, 'concrete');
      const m = new THREE.Mesh(g, grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide }), 'concrete'));
      m.name = 'ahvenisto abutments'; m.matrixAutoUpdate = false; m.castShadow = shadows; m.receiveShadow = true;
      on.add(m);
    }
    yield;
    // ---- the stadium's buildings and stands (src/world/hml/paddock.js)
    yield* buildPaddock(world, on, { shadows, phone });
    // ---- the race weekend: the paddock's tents and vans, flags, boulders, swans (src/world/hml/life.js)
    yield* on.flush();
    if (LIFE) life = yield* buildLife({ world, group: on, P, HW, NORM, pit: RAILS.runs.find((r) => r.fence), posts: FURN?.posts || [], boxes: paddockSolids().concat(seenSolids()), phone, shadows, side, covers });
    // (the drift layout's red and white barrier lies among its things; its plain form where they are not, drift.js)
    if (!life?.blocks) {
      const m = driftFence(world, concrete);
      m.castShadow = shadows; m.receiveShadow = true; m.userData.within = phone ? 260 : 420;
      haze.inAside(m, false);
      on.add(m);
    }
    // ---- the black gantry over the line (src/world/hml/gantry.js)
    yield* buildGantry(group, world, P);
    // ---- leaves on the tarmac near the trees, thrown up behind the car (src/world/hml/leaves.js)
    if (LEAVES && !FALLEN_EVERYWHERE) leaves = yield* layLeaves(on, { P, HW, NORM, world, floor, phone });
    // ---- dust, rubber, stones, clods, needles off the line
    if (litter) yield* litter.build(group);
    // ---- (last: it waits on its picture, and the wing walls' piers and the paddock must not wait for it)
    // ---- no tufts of grass on the verge: it is mown, and its blades are the ground's own picture (24 Dec 2026, Martin's
    // screenshot: tufts 3 cm high stood on it from 21 Dec on as dark triangles strewn along the white line)
    if (RICH_LOOK) {
      // reeds round the pond inside the bend at 1,300 to 1,500 m (ChatGPT's review of 21 Dec 2026: "low reeds and an
      // irregular water edge"; the water itself is the bake's, tools/fin/bake.py): the same tufts, taller and thicker,
      // on the bank's first metres, the ring of the open water in src/world/hml/ahvenisto-pond.json
      yield* tallGrass(on, world, pondRing(), (side) => (side > 0 ? 0.4 : null), { phone, thin: 0.9, pic: GRASS_PIC, tone: 0.95, tip: 0.8, blades: 9, tall: 1.5, tint: [0.42, 0.5, 0.24, 0.35] });
    }
    yield* on.flush();
    done = true;
  }

  // (is the ground of the whole circuit in? Asked before every step of its build: src/jobs.js)
  const there = () => [[60, 50], [-135, 120], [-400, 300], [100, 300]].every((q) => world.ready(q[0], q[1]));

  return {
    // (the drift layout's cone: knocked by any car near; up again as a car is put on the line)
    cones(car, dt, others) { if (cone) cone.update(car, dt, car && nearCone(car) ? others() : null); },
    resetCones() { cone?.reset(); },
    // (at: whom it is drawn round, own: the player's car or null, others: the cars that stir it too)
    litter(at, own, dt, others) { litter?.update(at, own, dt, others); }, litterOf: () => litter?.litter,
    // what gives when it is hit: the rallycross's tyres and posts, the tyre walls under cloth. car: the one that is met; own: the player's
    // (tyrewall.js notes its hits there); sound: src/audio.js
    tick(car, dt, sound, own) {
      if (!side || car.x < -600 || car.x > 300 || car.z < -250 || car.z > 450) return;
      clock += dt;
      const r = tickTyreWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      side.tick(car); rallycrossTrailPut(); covers?.tick(dt);
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - thump > 0.15) { thump = clock; sound.rubber('thump', Math.min(1.3, 0.2 + hit / 9)); }
      if (r.kicked && clock - bounce > 0.1) { bounce = clock; sound.rubber('bounce', Math.min(0.8, r.kicked / 25)); }
    },
    // (another car watched: what stands on its way)
    look(at) { if (side) { side.look(at.x, at.z); rallycrossTrailPut(); } },
    mend() { if (!side) return; mendTyreWalls(world); side.mend(); covers?.mend(); },
    halo,                                 // (the rallycross's: src/race/ahvtracks.js says when it shows)
    driftHalo: drift, forkSign: fork, startSign,     // (the drift course's edges and the sign where the roads part: src/race/ahvdriftlap.js)
    info: () => ({ built, done, rails: RUNS.length, kerbs: KERBS.length, posts: FURN?.posts.map((p) => [p.num, Math.round(p.x), Math.round(p.z)]), signs: FURN?.signs.length, hits: hitsAt, line: line?.info(), rxLine: rxLine?.info(), life, leaves, cone: cone ? cone.knocked : null, side: side?.info(), covers: covers?.info(), litter: litter?.info() }),
    update(car) {
      if (car && (life || leaves)) { const now = performance.now(); lifeTick(now); leafTick(car, now); }
      if (built && line && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < 1100) { line.update(car); rxLine?.update(car); }
      if (car && done && Math.abs(car.x) < 700 && Math.abs(car.z) < 700) { halo.update(car.x, car.z); drift.update(car.x, car.z); }
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 900) return;
      if (!there()) return;
      built = true;
      jobs.add(build, 'ahvenisto circuit', there);
    },
  };
}
