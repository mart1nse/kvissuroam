// Rapla town's hand-made places (Martin, 12 Dec 2026, kaardista "create rapla city"): main.js wires only this file,
// a new batch is a new module added here (as src/world/prn/riiamnt.js does for Pärnu's Riia mnt).
//   - jaama.js: the Jaama end of Viljandi mnt and Jaama tn up to the railway station (batch 1)
//   - centre.js: the church, the stone bridge, Tallinna mnt to the culture centre and the central square (batch 2)
//   - north.js: Prisma, Magaziin, Selver, Hepa and the steam engine, Espak, Tallinna mnt 3 and 5 (batch 3)
//   - sights.js: Okta Centrum, Sadolin Spordihoone, TREV-2's hall, the rescue and police house (batch 4)
//   - roads.js: Viljandi mnt's crossing islands, zebras and keep-right posts, the station's turning circle, the guard
//     rails (batch 5); its zebras and posts are props (raplaRoadProps, raplaRoadClear: main.js's createProps)
//   - the fronts of every other house facing the main roads and the centre's streets: Pärnu's roadfronts.js with
//     Rapla's list (public/data/rpl/fronts.json from tools/rpl/roadfronts.py; re-run it after adding a hand-made block);
//     not under ?fin=1, where every house stands as it is (src/world/tartu/houses.js, tools/rpl/looks.txt)
import { jaamaWalls, createJaama } from './jaama.js';
import { centreWalls, createCentre } from './centre.js';
import { northWalls, createNorth } from './north.js';
import { sightsWalls, createSights } from './sights.js';
import { raplaRoadsWorld, createRaplaRoads } from './roads.js';
import { createRoadFronts } from '../prn/roadfronts.js';
import { RPL_PREVIEW } from '../../city.js';

export { raplaRoadProps, raplaRoadClear } from './roads.js';

// the map's plain shop signs and pylons that a hand-made place draws itself: [x, z, r]
const SKIP = [
  [-368.9, 3663.8, 12],           // Konsum Ehituskeskus: the name is on its gable (and no store kit: the front is painted)
  [-439.9, 3638.1, 12],           // the Jaama Hepa's pylon: the pink one stands on the grass island
  [-2824.2, 2059.9, 4],           // Konsum's name is painted over its door to Hariduse
  [-2799.8, 1512.6, 3], [-2826.4, 1510.6, 3],          // the Rappeli centre's and Selver's names are painted on the hall
  [-2694.7, 1531.3, 4],           // the Tallinna mnt Hepa: its own pylon and canopy
  [-2673.5, 1371.0, 3],           // Prisma's name is painted on its walls
];

// before the map's squares load: wall and roof colours of the blocks the places paint, the signs they replace
export function raplaTownWorld(world) {
  jaamaWalls(world.walls); centreWalls(world.walls); northWalls(world.walls); sightsWalls(world.walls);
  raplaRoadsWorld(world);
  const prev = world.signSkip;
  world.signSkip = (x, z) => SKIP.some(([sx, sz, r]) => Math.hypot(x - sx, z - sz) < r) || (prev ? prev(x, z) : false);
}

// the places, each building its sites as the car comes near (main.js PLACES)
export function createRaplaTown(scene, world, opts) {
  const made = RPL_PREVIEW && !/[?&](roadfronts=1|houses=0)/.test(location.search);
  return [createJaama(scene, world, opts), createCentre(scene, world, opts), createNorth(scene, world, opts), createSights(scene, world, opts), createRaplaRoads(scene, world, opts),
    ...(made ? [] : [createRoadFronts(scene, world, { ...opts, label: 'rpl road fronts' })])];
}
