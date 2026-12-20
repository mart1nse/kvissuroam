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
import SHAPE from './ahvenisto-shape.json';
import RAILS from './ahvenisto-rails.json';

const P = AHVENISTO.pts, HW = AHVENISTO.hw, N = P.length;
const { L, R, y: Y } = SHAPE;
export const CENTRE = [-135, 120];
// the driver's right at each lap point, from the two measured edges
const NORM = P.map((_, i) => { const dx = R[i][0] - L[i][0], dz = R[i][1] - L[i][1], d = Math.hypot(dx, dz) || 1; return [dx / d, dz / d]; });
// the stadium: the paddock's and the pit lane's tarmac joins the track there (stations by the lap's count)
const STADIUM = SHAPE.wood || [385, 1312];
const inStadium = (i) => i < STADIUM[0] || i >= STADIUM[1];
const TARMAC_OUT = 0.15;       // m past the measured edge: the painted line's outer side (the bake paints to there)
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
function abutments(deck) {
  const D = deck.pts, hw = deck.hw;
  // how far (x, z) is outside the deck's outline (0 under it) and the deck's top there
  const under = (x, z) => {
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
  const list = [];
  for (const side of [-1, 1]) {
    let was = null;
    for (let s = SHAPE.lower - 18; s <= SHAPE.lower + 18; s += 0.5) {
      const i = ((Math.floor(s) % N) + N) % N, e = edgeAt(s + N, side), nx = NORM[i][0] * side, nz = NORM[i][1] * side;
      const x = e[0] + nx * TRENCH, z = e[1] + nz * TRENCH, [out, top] = under(x, z);
      if (out > WING) { was = null; continue; }
      // (a wing's top follows the bank the map has behind it: whole at the deck, down to the road's level 3 m on)
      const road = Y[i], k = Math.max(0, Math.min(1, (out - 0.5) / 6)), t = out < 0.05 ? top - SLAB : road + 0.3 + (top - 0.1 - road) * (1 - k);
      if (t - road < 0.5) { was = null; continue; }
      const now = [x, z, road, t, nx, nz, out];
      if (was) list.push([was[0], was[1], x, z, was[2], road, was[3], t, nx, nz, Math.max(was[6], out) > 0.05]);
      was = now;
    }
  }
  return list;
}
let WALLS = [];

// before the map squares load (main.js): what each wheel feels, exact at the edge
export function ahvenistoWorld(world) {
  const places = P.map((_, i) => i);
  const edge = trackEdge({ P, HW, NORM }, edgeAt, places, [], { edge: TARMAC_OUT, out: 4.0, keep: (i) => inStadium(i) });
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
  const solids = [];
  for (const run of RAILS.runs) {
    const q = run.pts, half = run.kind === 'wall' ? 0.14 : 0.1;
    for (let k = 0; k + 1 < q.length; k++) {
      const a = q[k], b = q[k + 1];
      solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + 0.05, hz: half });
    }
  }
  world.addSolids(solids);
  // the abutments stop a car on the lower road and never one up on the deck: piers, which have a top (src/world/data.js)
  const deck = (world.vectors?.decks || []).find((d) => d.n === 'Ahvenisto');
  WALLS = deck ? abutments(deck) : [];
  // (under the deck at once; the wing walls when the circuit is built, their tops held to the bank the map has behind them)
  world.addPiers(WALLS.filter((w) => !w[10]).map(pierOf));
}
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

    // ---- the guard rails (two steel beams on posts) and the pit wall: one merged piece a run
    const steel = grainy(new THREE.MeshLambertMaterial({ color: 0xa9adb6, side: THREE.DoubleSide }), 'metal');
    const concrete = grainy(new THREE.MeshLambertMaterial({ color: 0xb9b4bd }), 'concrete');
    for (const run of RAILS.runs) {
      const q = run.pts, pos = [], idx = [], wall = run.kind === 'wall';
      const quad = (a, b, c, d) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      // (the side the track is on: towards the lap's nearest point)
      const hs = q.map(([x, z]) => world.heightAt(x, z));
      for (let k = 0; k + 1 < q.length; k++) {
        const a = q[k], b = q[k + 1], ya = hs[k], yb = hs[k + 1];
        const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
        const at = (p, y, out, up) => [p[0] + nx * out, y + up, p[1] + nz * out];
        if (wall) {
          // a concrete wall 1 m high and 0.28 m thick: both faces and the top
          const t = 0.14, H = 1.0;
          quad(at(a, ya, t, -0.3), at(b, yb, t, -0.3), at(b, yb, t, H), at(a, ya, t, H));
          quad(at(b, yb, -t, -0.3), at(a, ya, -t, -0.3), at(a, ya, -t, H), at(b, yb, -t, H));
          quad(at(a, ya, t, H), at(b, yb, t, H), at(b, yb, -t, H), at(a, ya, -t, H));
        } else {
          // two beams, each a shallow fold standing 4 cm proud at its middle, on both faces of the posts
          for (const y0 of [0.3, 0.66]) for (const sg of [-1, 1]) {
            quad(at(a, ya, 0.05 * sg, y0), at(b, yb, 0.05 * sg, y0), at(b, yb, 0.09 * sg, y0 + 0.15), at(a, ya, 0.09 * sg, y0 + 0.15));
            quad(at(a, ya, 0.09 * sg, y0 + 0.15), at(b, yb, 0.09 * sg, y0 + 0.15), at(b, yb, 0.05 * sg, y0 + 0.3), at(a, ya, 0.05 * sg, y0 + 0.3));
          }
          // a post at each joint: two crossed sheets
          const tx = (b[0] - a[0]) / l * 0.05, tz = (b[1] - a[1]) / l * 0.05;
          quad([a[0] - tx, ya - 0.3, a[1] - tz], [a[0] + tx, ya - 0.3, a[1] + tz], [a[0] + tx, ya + 1.0, a[1] + tz], [a[0] - tx, ya + 1.0, a[1] - tz]);
          quad(at(a, ya, -0.05, -0.3), at(a, ya, 0.05, -0.3), at(a, ya, 0.05, 1.0), at(a, ya, -0.05, 1.0));
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      metreUV(g, wall ? 'concrete' : 'metal');
      const m = new THREE.Mesh(g, wall ? concrete : steel);
      m.name = wall ? 'ahvenisto pit wall' : 'ahvenisto rail'; m.matrixAutoUpdate = false;
      m.castShadow = shadows && wall; m.receiveShadow = true;
      if (!wall) haze.inAside(m, false);           // (a thin rail is nothing in the looks the paint mirrors)
      m.userData.within = phone ? 260 : 420;
      group.add(m);
      if (jobs.late()) yield;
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
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: concrete.color, map: concrete.map, side: THREE.DoubleSide }));
      m.name = 'ahvenisto abutments'; m.matrixAutoUpdate = false; m.castShadow = shadows; m.receiveShadow = true;
      group.add(m);
    }
    done = true;
  }

  return {
    info: () => ({ built, done, rails: RAILS.runs.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 900) return;
      if (![[60, 50], [-135, 120], [-400, 300], [100, 300]].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'ahvenisto circuit');
    },
  };
}
