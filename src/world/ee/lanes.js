// The lanes of Tartu's, Tallinn's and Pärnu's old towns dressed as Riga's are (26 Dec 2026, Martin, picking from the table of what the other cities have: "27(rt, tln pärnu)"): iron
// signs on scrolled brackets, a small neon, window boxes, lines of lights over the lanes and, where the map has a way through a house, a gateway that stands open on a lit
// courtyard. All of it is src/world/lanes.js; what is where is a list a town (public/data/ee/lanes-<city>.json, tools/tartu/lanes.py), asked for when the car comes near it. `?oldtown=0` without.
import { jobs } from '../../jobs.js';
import { CITY } from '../../city.js';
import { createLanes, lanesPlan } from '../lanes.js';

const TOWN = { tartu: [1590, 2790, 430], tallinn: [-5700, 2900, 520], parnu: [2990, 2080, 330] }[CITY];      // (its middle and how far it reaches: tools/tartu/lanes.py)

// came: said once the list is there, for the houses' own parts leave out what a gateway or a sign takes the place of
export function createOldLanes(scene, world, houses, { came = null, ...opts } = {}) {
  let lanes = null, state = TOWN ? 0 : 2;
  function* build() {
    let plan;
    fetch(`${import.meta.env.BASE_URL}data/ee/lanes-${CITY}.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { plan = j; }, () => { plan = null; });
    while (plan === undefined) yield 'wait';
    if (!plan) return;
    lanesPlan(plan); yield 'frame';
    lanes = createLanes(scene, world, houses, opts); came?.();
  }
  return {
    info: () => lanes?.info() ?? null,
    update(car) {
      if (!car) return;
      if (lanes) lanes.update(car);
      else if (!state && Math.abs(car.x - TOWN[0]) < TOWN[2] + 600 && Math.abs(car.z - TOWN[1]) < TOWN[2] + 600) { state = 1; jobs.add(build, 'old town lanes'); }
    },
  };
}
