// The Ahvenisto circuit at Hämeenlinna (Martin, 20 Dec 2026: "Let's go and start building ahvenisto and hämeenlinna ... the
// circuit deserves exceptional attention to detail"; behind ?fin=1). This first stage is the lap as it was measured:
//  - its line, both edges, every station's height and tilt and the two-level crossing come from the National Land Survey
//    of Finland's air photo and laser scans (tools/fin/ahvenisto-edges.py, ahvenisto-ground.py, ahvenisto-lap.py); the
//    ground itself, with the bends' real tilt and the lower road's cutting, is in the map's squares (tools/fin/bake.py),
//    so nothing here levels or lifts anything;
//  - the bridge is the map's own deck (vectors.json), drawn and railed by src/world/decks.js;
//  - what each wheel feels is exact at the tarmac's edge on the wooded lap (src/race/trackedge.js); in the stadium, where
//    the paddock's tarmac joins the track on both sides, the map's own squares answer;
//  - painted white lines along both edges, the start line, guard rails and the pit wall.
// The rails' places are a rule, not a survey, but for the stadium's two (tools/fin/ahvenisto-dress.py says how): a later
// stage puts each where it stands.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still, haze } from '../../still.js';
import { AHVENISTO } from '../../race/circuit.js';
import { trackEdge } from '../../race/trackedge.js';
import { SURFACE } from '../data.js';
import { thinFade } from '../thinfade.js';
import { grainy, metreUV } from '../grain.js';
import { addRattle, RIB } from '../../race/rattle.js';
import SHAPE from './ahvenisto-shape.json';
import RAILS from './ahvenisto-rails.json';
import { buildPaddock, paddockSolids } from './paddock.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { tyrePile, instanced } from '../tln/culture.js';
import { RICH_LOOK, DATA } from '../../city.js';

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
// the barriers' paint, as Martin's photos show them all round the circuit: blue and white in turns
const BLUE = new THREE.Color(0x2c5fae), WHITE = new THREE.Color(0xeceef0), HOLE = new THREE.Color(0x30343a);
// (the realism run, 21 Dec 2026, against Martin's photos: in the woods the rails are bare galvanised steel with a blue
// section of 8 m now and then; only the stadium's rails carry the long blue and white panels; posts galvanised too)
const GALV = new THREE.Color(0xb3b8bd), POST = new THREE.Color(0x868c93);
const TARMAC_OUT = 0.15;       // m past the measured edge: the painted line's outer side (the bake paints to there)
// the ground's colours for the lit tall grass along the lap (tools/fin/ahvenisto-grass.py: the game's own ground photo at
// 2 m a dot, the tarmac, kerbs, paths and the crowns' deep shade filled from the grass beside them)
const GRASS_PIC = { url: `${DATA}ahvenisto-grass.jpg`, x0: -500, z0: -110, res: 2 };
// the measured edge at lap position s (a station's number with a fraction), side 1 right, -1 left
function edgeAt(s, side) {
  const i = Math.floor(s) % N, j = (i + 1) % N, f = s - Math.floor(s), E = side > 0 ? R : L;
  return [E[i][0] + (E[j][0] - E[i][0]) * f, E[i][1] + (E[j][1] - E[i][1]) * f];
}

// The bridge's abutments: the concrete faces each side of the lower road under the deck, and their wing walls some 3 m out
// from under it, holding the upper road's bank. The map's ground is cut hard-edged under the deck and 2.2 m behind these
// faces (tools/fin/bake.py TRENCH, BEHIND), so the 2 m grid's ramp up is behind the wall. Pieces of [ax, az, bx, bz,
// road height a, b, top a, b, the way out from the road x, z].
const TRENCH = 0.8, WING = 7, SLAB = 0.7;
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
// the lower road's two wall lines at the crossing: [x, z, road height, nx, nz] every half station, the normal to the road
function lowerLines() {
  return [-1, 1].map((side) => {
    const run = [];
    for (let s = SHAPE.lower - 18; s <= SHAPE.lower + 18; s += 0.5) {
      const i = ((Math.floor(s) % N) + N) % N, e = edgeAt(s + N, side), nx = NORM[i][0] * side, nz = NORM[i][1] * side;
      run.push([e[0] + nx * TRENCH, e[1] + nz * TRENCH, Y[i], nx, nz]);
    }
    return run;
  });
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
export function ahvenistoWorld(world) {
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
  const overDeck = (x, z) => unders.some((u) => x >= u.x0 && x <= u.x1 && z >= u.z0 && z <= u.z1 && u.at(x, z)[0] < 0.6);
  const solids = [];
  for (const run of RAILS.runs) {
    const q = run.pts, half = run.kind === 'wall' ? 0.14 : 0.1;
    for (let k = 0; k + 1 < q.length; k++) {
      const a = q[k], b = q[k + 1];
      if (overDeck((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) continue;
      solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.05, hz: half });
    }
  }
  world.addSolids(solids.concat(paddockSolids()));          // (and the stadium's buildings, src/world/hml/paddock.js)
  // the abutments stop a car on the lower road and never one up on the deck: piers, which have a top (src/world/data.js)
  const decks = world.vectors?.decks || [], deck = decks.find((d) => d.n === 'Ahvenisto'), tunnel = decks.find((d) => d.n === 'Ahvenisto tunnel');
  WALLS = [...(deck ? abutments(deck, lowerLines()) : []), ...(tunnel?.under ? abutments(tunnel, tunnelLines(tunnel)) : [])];
  // (under the deck at once; the wing walls when the circuit is built, their tops held to the bank the map has behind them)
  world.addPiers(WALLS.filter((w) => !w[10]).map(pierOf));
}
const at2 = (p, y, nx, nz, out, up) => [p[0] + nx * out, y + up, p[1] + nz * out];
const pierOf = ([ax, az, bx, bz, , , ta, tb, nx, nz]) => [(ax + bx) / 2 + nx * 0.3, (az + bz) / 2 + nz * 0.3, nx, nz, Math.hypot(bx - ax, bz - az) / 2 + 0.05, Math.min(ta, tb), 0.3];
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

// the general spawn: on the main straight some 44 m before the line, facing along the lap
export function ahvenistoHome() {
  const i = AHVENISTO.spawn, a = P[i], b = P[(i + 1) % N];
  return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };
}

export function ahvenistoSpots({ lap }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = lap ? [{ id: 'ahvenisto', name: 'Ahvenisto', sub: 'Hämeenlinna · on the main straight', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : [];
  // the town (plain since 21 Dec 2026): the market square before the town hall (Raatihuoneenkatu 15), the railway
  // station's forecourt
  list.push({ id: 'hmltori', name: 'Kauppatori', sub: 'Hämeenlinna · the town hall', x: 2554, z: 911, to: [2565, 940] },
    { id: 'hmlasema', name: 'Rautatieasema', sub: 'Hämeenlinna · the railway station', x: 3248, z: 312, to: [3278, 284] });
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}

export function createAhvenisto(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  group.name = 'ahvenisto';
  scene.add(group);
  let built = false, done = false;
  const floor = (x, z, i) => world.floorAt(x, z, Y[i] + 0.4);      // (the bridge's deck where the lap is on it)

  function* build() {
    // ---- the painted white lines along both edges and the start line: one flat mesh on the ground's own tilt
    {
      const pos = [], idx = [], W = 0.15;
      const strip = (pts, w, lift = 0.03) => {
        const o = pos.length / 3;
        for (let k = 0; k < pts.length; k++) {
          const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, nz = (b[0] - a[0]) / l * w / 2;
          for (const sg of [-1, 1]) { const x = pts[k][0] + nx * sg, z = pts[k][1] + nz * sg; pos.push(x, floor(x, z, pts[k][2]) + lift, z); }
          if (k) idx.push(o + 2 * k - 2, o + 2 * k - 1, o + 2 * k, o + 2 * k, o + 2 * k - 1, o + 2 * k + 1);
        }
      };
      for (const side of [-1, 1]) {
        // (in runs of 60 stations, so a long loop is not one strip, and a point every metre: the line lies on the ground)
        for (let i0 = 0; i0 < N; i0 += 60) {
          const pts = [];
          for (let s = i0; s <= Math.min(N, i0 + 60) + 1e-9; s += 0.5) { const e = edgeAt(s, side), i = Math.floor(s) % N; pts.push([e[0] - NORM[i][0] * side * W / 2, e[1] - NORM[i][1] * side * W / 2, i]); }
          strip(pts, W);
          if (jobs.late()) yield;
        }
      }
      // the start line, across the tarmac at the lap's first point
      { const a = edgeAt(0, -1), b = edgeAt(0, 1), pts = []; for (let k = 0; k <= 12; k++) pts.push([a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12, 0]); strip(pts, 0.4); }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      const nor = new Float32Array(pos.length); for (let i = 1; i < nor.length; i += 3) nor[i] = 1;
      g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
      g.setIndex(idx);
      const m = new THREE.Mesh(g, thinFade(new THREE.MeshLambertMaterial({ color: 0xf1efe9, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
      m.name = 'ahvenisto lines'; m.receiveShadow = true; m.matrixAutoUpdate = false;
      haze.inAside(m, false);
      group.add(m);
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
    function lampAt(A, ya, nx, nz) {
      // nx, nz: the wall's normal; the track lies on the side the lap is (asked of the nearest lap point)
      let best = 1e9, bi = 0;
      for (let i = 0; i < N; i += 2) { const d = (P[i][0] - A[0]) ** 2 + (P[i][1] - A[1]) ** 2; if (d < best) { best = d; bi = i; } }
      const sg = (P[bi][0] - A[0]) * nx + (P[bi][1] - A[1]) * nz > 0 ? 1 : -1, ox = -nx * sg, oz = -nz * sg;   // (away from the track)
      const C = [A[0] + ox * 3.2, A[1] + oz * 3.2], y = world.heightAt(C[0], C[1]), H = 10.5;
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
    for (const run of RAILS.runs) {
      const q = run.pts, pos = [], col = [], idx = [], wall = run.kind === 'wall', fence = wall && run.by === 'photo' && run.from > N / 2, wood = run.by === 'rule';
      let c = WHITE;
      const quad = (a, b, cc, d, k = c) => { const o = pos.length / 3; pos.push(...a, ...b, ...cc, ...d); for (let j = 0; j < 4; j++) col.push(k.r, k.g, k.b); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      const hs = q.map(([x, z]) => world.heightAt(x, z));
      let along = 0;
      for (let k = 0; k + 1 < q.length; k++) {
        const A = q[k], B = q[k + 1], ya = hs[k], yb = hs[k + 1];
        const l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, nx = -(B[1] - A[1]) / l, nz = (B[0] - A[0]) / l, tx = (B[0] - A[0]) / l, tz = (B[1] - A[1]) / l;
        // (a piece of the run cut at each panel's or section's end, so the colours change there)
        const unit = wall ? 2 : wood ? 4 : 6;
        let s0 = 0;
        while (s0 < l - 1e-6) {
          const s1 = Math.min(l, s0 + unit - ((along + s0) % unit) || unit), f0 = s0 / l, f1 = s1 / l, j = Math.floor((along + s0 + 1e-6) / unit);
          c = wood ? ((Math.floor(j / 2) + run.from) % 5 === 2 ? BLUE : GALV) : j % 2 ? BLUE : WHITE;
          const a = [A[0] + (B[0] - A[0]) * f0, A[1] + (B[1] - A[1]) * f0], b = [A[0] + (B[0] - A[0]) * f1, A[1] + (B[1] - A[1]) * f1];
          const y0 = ya + (yb - ya) * f0, y1 = ya + (yb - ya) * f1;
          const at = (p, y, out, up) => [p[0] + nx * out, y + up, p[1] + nz * out];
          if (wall) {
            // a block 1.1 m high, 0.5 m thick at its foot and 0.3 at its top: both faces, the top, and two holes a face
            const H = 1.1, f = 0.25, t = 0.15;
            quad(at(a, y0, f, -0.3), at(b, y1, f, -0.3), at(b, y1, t, H), at(a, y0, t, H));
            quad(at(b, y1, -f, -0.3), at(a, y0, -f, -0.3), at(a, y0, -t, H), at(b, y1, -t, H));
            quad(at(a, y0, t, H), at(b, y1, t, H), at(b, y1, -t, H), at(a, y0, -t, H));
            if (s1 - s0 > 1.2) for (const u of [0.3, 0.7]) for (const sg of [-1, 1]) {
              const m = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], ym = y0 + (y1 - y0) * u + 0.82, r = 0.07, o = sg * (t + 0.035) + sg * 0.012;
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
        if (fence && k % 2 === 0) {
          // the catch fence over the pit wall: a post every 4 m and three wires, 3 m over the blocks
          quad(at2(A, ya, nx, nz, -0.05, 1.1), at2(A, ya, nx, nz, 0.05, 1.1), at2(A, ya, nx, nz, 0.05, 4.1), at2(A, ya, nx, nz, -0.05, 4.1), POST);
          quad([A[0] - tx * 0.05, ya + 1.1, A[1] - tz * 0.05], [A[0] + tx * 0.05, ya + 1.1, A[1] + tz * 0.05], [A[0] + tx * 0.05, ya + 4.1, A[1] + tz * 0.05], [A[0] - tx * 0.05, ya + 4.1, A[1] - tz * 0.05], POST);
        }
        if (fence) {
          for (const h of [1.12, 4.05]) quad(at2(A, ya, nx, nz, 0, h), at2(B, yb, nx, nz, 0, h), at2(B, yb, nx, nz, 0, h + 0.05), at2(A, ya, nx, nz, 0, h + 0.05), POST);
          // (the mesh itself: one see-through sheet over the blocks, as Audru's)
          const o = mesh.pos.length / 3;
          mesh.pos.push(...at2(A, ya, nx, nz, 0, 1.15), ...at2(B, yb, nx, nz, 0, 1.15), ...at2(B, yb, nx, nz, 0, 4.05), ...at2(A, ya, nx, nz, 0, 4.05));
          mesh.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
          if (k % 6 === 3 && k < 46) lampAt(B, yb, nx, nz);       // (along the pit straight, ~24 m apart)
        }
        along += l;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, wall ? 'concrete' : 'metal');
      const m = new THREE.Mesh(g, wall ? concrete : paint);
      m.name = wall ? 'ahvenisto wall' : 'ahvenisto rail'; m.matrixAutoUpdate = false;
      m.castShadow = shadows && wall; m.receiveShadow = true;
      if (!wall) haze.inAside(m, false);           // (a thin rail is nothing in the looks the paint mirrors)
      m.userData.within = phone ? 260 : 420;
      group.add(m);
      if (jobs.late()) yield;
    }
    if (mesh.idx.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(mesh.pos, 3));
      g.setIndex(mesh.idx);
      const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x9aa0aa, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false }));
      m.name = 'ahvenisto catch fence'; m.matrixAutoUpdate = false; m.userData.within = phone ? 260 : 500;
      haze.inAside(m, false);
      group.add(m);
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
      group.add(m);
    }
    // ---- a tyre wall in front of the first hairpin's outer rail (ChatGPT's mailbox answer of 21 Dec 2026, from Martin's
    // photo of the first right and the air photo's dark band along that rail): stacks four high, blue and white in turn,
    // from 190 to 245 m, against the rail (whose box stops a car), so a car touches tyres first
    {
      const run = RAILS.runs.find((r) => r.by === 'photo' && r.side === -1 && r.from >= 90 && r.from <= 96);
      if (run) {
        const list = [], q = run.pts, tyreB = new THREE.Color(0x3d6fc0), tyreW = new THREE.Color(0xe8eaec), D = 0.64;
        let carry = 0, n = 0;
        for (let k = 0; k + 1 < q.length; k++) {
          const a = q[k], b = q[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
          if (!l) continue;
          let nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
          // (towards the track: the side the lap's nearest point is on)
          let bi = 0, bd = 1e9;
          for (let i = 80; i < 140; i++) { const d = (P[i][0] - a[0]) ** 2 + (P[i][1] - a[1]) ** 2; if (d < bd) { bd = d; bi = i; } }
          if ((P[bi][0] - a[0]) * nx + (P[bi][1] - a[1]) * nz < 0) { nx = -nx; nz = -nz; }
          for (let d = carry; d < l; d += D) {
            const t = d / l, x = a[0] + (b[0] - a[0]) * t + nx * 0.42, z = a[1] + (b[1] - a[1]) * t + nz * 0.42;
            const along = Math.hypot(x - P[0][0], z - P[0][1]);       // (only to have a steady seed)
            list.push([x, world.heightAt(x, z) - 0.02, z, along * 3.1, 2.2, Math.floor(n++ / 2) % 2 ? tyreB : tyreW]);
          }
          carry = (carry - l) % D; if (carry < 0) carry += D;
        }
        const mat = new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true });   // (the tyres' own shades are their grain)
        for (const im of instanced(tyrePile(), mat, list, 120)) { im.name = 'ahvenisto tyre wall'; im.castShadow = shadows; im.receiveShadow = true; im.userData.within = phone ? 260 : 420; group.add(im); }
      }
    }
    // ---- the kerbs: flat concrete 1 m wide outside the white line, a 4 cm crown, blue and white stripes of 1.2 m
    if (KERBS.length) {
      const pos = [], col = [], idx = [];
      for (const [side, a, b] of KERBS) {
        let along = 0, prev = null;
        for (let s = a; s <= b + 1e-9; s += 0.25) {
          const i = Math.floor(s) % N, e = edgeAt(s, side), n = [NORM[i][0] * side, NORM[i][1] * side];
          if (prev) along += Math.hypot(e[0] - prev[0], e[1] - prev[1]);
          prev = e;
          const k = Math.floor(along / KERB_STRIPE) % 2 ? BLUE : WHITE, o = pos.length / 3;
          for (const [d, up] of [[-0.05, 0.0], [KERB_W * 0.5, 0.04], [KERB_W, 0.0]]) {
            const x = e[0] + n[0] * d, z = e[1] + n[1] * d;
            pos.push(x, floor(x, z, i) + 0.025 + up, z); col.push(k.r, k.g, k.b);
          }
          // (each stripe its own corners: a new row where the colour changes)
          if (s > a) idx.push(o - 3, o - 2, o + 1, o - 3, o + 1, o, o - 2, o - 1, o + 2, o - 2, o + 2, o + 1);
          const next = along + Math.hypot(edgeAt(s + 0.25, side)[0] - e[0], edgeAt(s + 0.25, side)[1] - e[1]);
          if (Math.floor(next / KERB_STRIPE) !== Math.floor(along / KERB_STRIPE) && s + 0.25 <= b) {
            const k2 = k === BLUE ? WHITE : BLUE;
            for (let j = 0; j < 3; j++) { pos.push(pos[(o + j) * 3], pos[(o + j) * 3 + 1], pos[(o + j) * 3 + 2]); col.push(k2.r, k2.g, k2.b); }
          }
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, 'concrete');
      const m = new THREE.Mesh(g, grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }), 'concrete'));
      m.name = 'ahvenisto kerbs'; m.matrixAutoUpdate = false; m.receiveShadow = true;
      m.userData.within = phone ? 260 : 420;
      group.add(m);
    }
    // ---- the bridge's abutments and wing walls: the face to the road and a top 0.5 m deep
    if (WALLS.length) {
      WALLS = fitWings(world);
      world.addPiers(WALLS.filter((w) => w[10]).map(pierOf));
      const pos = [], idx = [];
      const quad = (a, b, c, d) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      for (const [ax, az, bx, bz, ra, rb, ta, tb, nx, nz] of WALLS) {
        quad([ax, ra - 0.6, az], [bx, rb - 0.6, bz], [bx, tb, bz], [ax, ta, az]);
        quad([ax, ta, az], [bx, tb, bz], [bx + nx * 0.5, tb, bz + nz * 0.5], [ax + nx * 0.5, ta, az + nz * 0.5]);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, 'concrete');
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xb9b4bd, map: concrete.map, side: THREE.DoubleSide }));
      m.name = 'ahvenisto abutments'; m.matrixAutoUpdate = false; m.castShadow = shadows; m.receiveShadow = true;
      group.add(m);
    }
    yield;
    // ---- the stadium's buildings and stands (src/world/hml/paddock.js)
    yield* buildPaddock(world, group, { shadows, phone });
    // ---- (last: it waits on its picture, and the wing walls' piers and the paddock must not wait for it)
    // ---- the tall grass along both edges, lit as the ground (src/world/rpl/tallgrass.js; the circuit look, Martin's list of
    // 21 Dec 2026): from just past the white line or a kerb's far side, only on the map's grass (not the paddock, the pit
    // lane or the other road at the crossing) and where the photo is green; as Audru's, 0.5 of the tufts for a longer lap
    if (RICH_LOOK) {
      const kerbOut = { 1: new Uint8Array(N), '-1': new Uint8Array(N) };
      for (const [side, a, b] of KERBS) for (let i = a; i <= b; i++) kerbOut[side][i % N] = 1;
      const begins = (side, f) => { const k = Math.round(f) % N; return kerbOut[side][k] ? TARMAC_OUT + KERB_W + 0.1 : TARMAC_OUT + 0.06; };
      yield* tallGrass(group, world, { P, HW, NORM, N }, begins, { phone, thin: 0.5, pic: GRASS_PIC, tone: 1.02, tip: 0.6, blades: 8, tall: 0.9, green: true });
    }
    done = true;
  }

  return {
    info: () => ({ built, done, rails: RAILS.runs.length, kerbs: KERBS.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 900) return;
      if (![[60, 50], [-135, 120], [-400, 300], [100, 300]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'ahvenisto circuit');
    },
  };
}
