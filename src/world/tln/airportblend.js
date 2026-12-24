// The airport from Blender on a page with TLN_PREVIEW (live since 24 Dec 2026): the terminal under its ribbed blue roof, the pier with its
// glass joints and ten gates, the parking house in its twisted fins of rusty steel, the covered walk, the stairs' hoods and the
// lamp masts on the deck (tools/tln/blender/airport.py, every measure off the Land Board's laser flights; Martin, 22 Dec 2026:
// "go over all the POI points and all what has been created by hand previously").
// airport.js lays it as a part of its own build and leaves out what it drew there itself. The deck, its ramps and its edges
// are airportdeck.js's as before, the walls of the terminal and the pier the map's own: a car meets what it met, but for
// the hoods, posts and masts, which stand where the real ones do (airportplan.json, the recipe's own numbers).
import * as THREE from 'three';
import PLAN from './airportplan.json';
import { TLN_PREVIEW } from '../../city.js';
import { haze } from '../../still.js';
import { askBake, bakedCopies, bakedMesh, bakedModels } from './bake.js';
import { DECK, edgeKind } from './airportdeck.js';

const WING = Math.atan2(0.533, 0.846);                    // (the wings' own way: a hood's slope goes up along it)
const CELL = 46;                                          // m: the fins go in groups of about that, each with its near and its far form
const TONE = (t) => new THREE.Color(t, t * 0.98, t * 0.96);
let asked = false;
export function askAirport(far) {
  if (!TLN_PREVIEW || asked || far > 1300) return;
  asked = true; askBake('airport');
}

// lays the models into group; the solids it wants go into `solids`. False when the file did not come.
export function* layAirport(group, { shadows, touch, solids }) {
  const M = yield* bakedModels('airport');
  if (!M) return false;
  const near = touch ? 45 : 120, name = (id) => `airport ${id}`;
  const O = { term: PLAN.term, walk: PLAN.term, floor: PLAN.term, pier: PLAN.pier, park: PLAN.park, north: PLAN.north };
  for (const id of ['term', 'park', 'walk', 'floor', 'pier', 'north', 'walk_fine', 'term_fine', 'park_fine', 'pier_fine', 'north_fine']) for (const { part, geo } of M[id]) {
    const fine = id.endsWith('_fine'), [x, z, y] = O[fine ? id.slice(0, -5) : id];
    const m = bakedMesh(part, geo, { x, y, z, shadows: shadows && !fine && id !== 'floor', within: fine ? near : 0, name: name(id) });
    if (fine) haze.inAside(m, false);
    group.add(m);
    yield;
  }
  const lay = (id, list, o = {}) => { for (const m of bakedCopies(M[id], list, { shadows, name: name(id), ...o })) { if (o.within) haze.inAside(m, false); group.add(m); } };
  lay('hood', PLAN.hoods.map(([x, z, k]) => [x, DECK + 0.02, z, k ? Math.PI : WING]));
  lay('mast', PLAN.masts.map(([x, z], i) => [x, DECK + 0.02, z, x > -2680 ? 0 : WING + (i % 2 ? 0 : Math.PI / 2)]), { within: touch ? 150 : 330 });
  for (const [x, z, k] of PLAN.hoods) solids.push({ x, z, yaw: k ? 0 : WING, hx: 2.65, hz: 2.0, tall: 3.2 });
  for (const [x, z] of PLAN.posts) solids.push({ x, z, yaw: 0, hx: 0.18, hz: 0.3, tall: 3 });
  for (const [x, z] of PLAN.masts) solids.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12, tall: 9 });
  yield;
  // the fins: [x, foot, z, yaw, height, kind] one after another, each its own shade of rust
  const cells = new Map(), F = PLAN.fins;
  for (let i = 0; i < F.length; i += 6) {
    if (edgeKind(F[i], F[i + 2]) !== 'wall') continue;
    const key = `${Math.floor(F[i] / CELL)}_${Math.floor(F[i + 2] / CELL)}`;
    let c = cells.get(key);
    if (!c) cells.set(key, (c = [[], [], [], []]));
    const t = 0.94 + 0.12 * Math.sin(i * 1.7) * Math.sin(i * 0.31), q = [F[i], F[i + 1], F[i + 2], F[i + 3], TONE(t), [1, F[i + 4], 1]];
    c[F[i + 5]].push(q); c[3].push(q);
  }
  const fineTo = touch ? 14 : 55;
  for (const c of cells.values()) {
    const far = bakedCopies(M.fin_far, c[3], { shadows, beyond: fineTo, name: name('fins far') }), ball = far[0].boundingSphere;
    for (const m of far) group.add(m);
    for (let k = 0; k < 3; k++) if (c[k].length) for (const m of bakedCopies(M[`fin${k}`], c[k], { shadows, within: fineTo, name: name('fins') })) {
      m.boundingSphere = ball.clone(); haze.inAside(m, false); group.add(m);          // (the far form's own ball, so exactly one of the two is drawn)
    }
    yield;
  }
  return true;
}
