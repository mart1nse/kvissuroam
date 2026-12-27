// The houses of Tartu that one drives into (halls.js), a line each: a new one is its recipe (tools/tartu/blender/<name>.py, over halls.py), the
// plan that writes and the survey's houses it stands in for. What a place had there by hand before goes from that place's own file.
import { hallHouse, createHall } from './halls.js';
import TASKU from './taskuplan.json';
import AURA from './auraplan.json';
import AHHAA from './ahhaaplan.json';
import KAUBAMAJA from './kaubamajaplan.json';
import KVARTAL from './kvartalplan.json';
import LOUNA from './lounakeskusplan.json';
import MAGAZIIN from './magaziinplan.json';

const MALLS = [
  { plan: TASKU, houses: [['4_6', -38]] },                  // Tasku, by the Riia and Turu junction (its neighbours by the bus station share the survey's house)
  { plan: AURA, houses: [['4_6', -207]] },                  // Aura Keskus, the water centre on Turu
  { plan: AHHAA, houses: [['4_6', -93]] },                  // AHHAA, the science centre: two silver domes over its halls
  { plan: KAUBAMAJA, houses: [['3_6', 30]] },               // Tartu Kaubamaja on its hill: two floors, a ramp between them and the car park
  { plan: KVARTAL, houses: [['4_6', 69], ['4_6', 877]] },   // Kvartal across Turu: the hill inside it, two floors and two ramps (877: the survey's stray plate over its canopy)
  { plan: LOUNA, houses: [['-1_9', 3981], ['-1_9', 3829]] },  // Lõunakeskus: its streets of shops, Coop, the ice hall and the parking deck (3829 goes on to the west: only what is inside the plan's outline goes)
  { plan: MAGAZIIN, houses: [] },                           // Magaziin by Circle K in Kvissentali (newer than the survey: nothing of it to hide)
];

// as the page starts, before a map square is built
export function mallsWalls() { for (const m of MALLS) hallHouse(m.plan, m.houses, m.also); }

export function createMalls(scene, world, options) {
  const halls = MALLS.map((m) => createHall(scene, world, m.plan, options));
  return {
    info: () => halls.map((h) => h.info()),
    update(car) { for (let i = 0; i < halls.length; i++) halls[i].update(car); },
  };
}
