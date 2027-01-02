// The Vanamõisa ringrada, 4.34 km of public road east of Tartu that was raced round from 1959 to 1965 (Martin, 2 Jan 2027: "this would be a new track in
// Tartu. the difficult part here is that soem parts of teh roads are gone and we need to build it onto the current map ... it is not important to keep the
// contemporary roads as is ... still leave the surroundigs of today as much as possible"). Its ground, in the map's own squares, is tools/tartu/vanamoisa's;
// here is its tarmac, one old rough grey all the way round as in the film of 1959, with a white line along both edges, and what stands beside it. Nobody
// stands there: no people beside a track. What is built comes a stretch of the lap at a time as the car comes near.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { createRxHalo } from '../prn/rxhalo.js';
import { trackEdge } from '../../race/trackedge.js';
import { SURFACE } from '../data.js';
import { COURSE, HW, N, NORM, P, border, find } from './vanamoisatrack.js';
import { laneLines } from './vanamoisalines.js';
import { askSide, sideThings } from './vanamoisaside.js';

const BAY = 124;                                       // m of the lap a stretch (35 of them)
const NEAR = 520;                                      // m: built as the car comes this near

// ---- before the map squares load (main.js)
export function vanamoisaWorld(world) {
  const v = world.vectors, areas = (v.areas ||= []), over = (v.overPaint ||= []), tones = (v.toneOver ||= []);
  const ring = (side) => { const out = []; for (let m = 0; m < N; m += 2) out.push(border(m, side).slice(0, 2)); return out; };
  const course = { outer: ring(-1), holes: [ring(1)] };            // (driven anticlockwise: its right hand edge is the outer one)
  areas.push({ t: 1, ...course });
  over.push({ ...course, cover: '#f00' });
  tones.push({ ...course, tone: 'rgb(160,126,34)' });             // (34: one even shade, roadtex.js EVEN)
  // (today's own painted lines are not its: two lanes' middle dashes, the junction's)
  const prev = v.markSkip;
  v.markSkip = (x, z) => find(x, z).out < 2.5 || (prev ? prev(x, z) : false);
  exactEdge(world);
}

// what each wheel is on, to the centimetre at the tarmac's edge (src/race/trackedge.js). Where another road's tarmac or gravel joins it the map answers
function exactEdge(world) {
  const edge = trackEdge({ P, HW, NORM }, (s, side) => border(s, -side), Array.from({ length: N }, (_, k) => k), [], { edge: 0.05, out: 1.5 });
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s > SURFACE.GRAVEL) return s;
    const e = edge.at(x, z);
    if (e < 0 || e === s) return s;
    if (e === 0 && (s === SURFACE.GRAVEL || beside(mapAt, this, x, z))) return s;
    return y !== undefined && y - this.heightAt(x, z) > 0.9 ? s : e;
  };
}
// a road goes on there: tarmac still, 2.2 m further out
function beside(mapAt, world, x, z) {
  const w = find(x, z);
  if (w.i < 0) return false;
  const n = NORM[w.i], d = (w.off > 0 ? -1 : 1) * 2.2;
  return mapAt.call(world, x + n[0] * d, z + n[1] * d) === SURFACE.PAVED;
}

export function createVanamoisa(scene, world, { shadows = true, phone = false } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'vanamõisa ringrada';
  scene.add(group);
  // the glowing lines along both edges, as low and thin as the supermoto loop's (main.js sets when they show)
  const halo = createRxHalo(scene, world, { course: COURSE, circuit: { pts: [], hw: [] }, name: 'vanamõisa halo', band: 0.45, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.5, smooth: 2, edge: 1.5 });
  const h = (x, z) => world.heightAt(x, z);
  const bays = [];
  for (let m = 0; m < N; m += BAY) { const to = Math.min(N, m + BAY), c = P[Math.min(N - 1, Math.round((m + to) / 2))]; bays.push({ m, to, x: c[0], z: c[1], built: false, done: false }); }
  const there = (b) => () => { for (let m = b.m; m <= b.to; m += 20) { const p = P[m % N]; if (!world.ready(p[0], p[1])) return false; } return true; };

  function* build(b) {
    yield* laneLines(group, h, b.m, b.to, { phone });
    yield* sideThings(group, world, h, b.m, b.to, { shadows, phone });
    b.done = true;
  }
  return {
    group, halo,
    info: () => ({ bays: bays.length, built: bays.filter((b) => b.built).length, done: bays.filter((b) => b.done).length, pieces: group.children.length, halo: halo.info() }),
    update(car) {
      halo.update(car.x, car.z);
      for (const b of bays) {
        if (b.built || (b.x - car.x) ** 2 + (b.z - car.z) ** 2 > NEAR * NEAR) continue;
        const ok = there(b);
        if (!ok()) continue;
        b.built = true;
        askSide();
        jobs.add(function* () { yield* build(b); }, 'vanamõisa ringrada', ok);
      }
    },
  };
}
