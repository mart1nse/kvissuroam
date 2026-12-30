// Helsinki's landmarks, squares and quays made in Blender (tools/hel/blender/*.py; Martin, 24 Dec 2026: "Build a realistic city in blender", "Focus extra on
// main sightseeing places and of course city center"). A recipe writes three things: its models (public/data/hel/bake/<name>.bin), its line in
// remaster.json (what of the map's own houses it takes the place of) and its line in plan.json (what a car meets there that the map does not have). So a
// new place is a recipe and nothing here.
// (what the figures of plan.json are: src/world/placeplan.js)
import AREAS from './remaster.json';
import PLAN from './plan.json';
import LOOSE from './loose.json';
import { HEL_PREVIEW } from '../../city.js';
import { planWorld, standFirm } from '../placeplan.js';
import { layAreas } from '../tln/remasterkit.js';

// what a car meets, all at the start: a few hundred figures
export function marksWorld(world) {
  if (!HEL_PREVIEW) return;
  for (const d of world.decks) if (d.name === 'Kruunuvuorensilta') d.own = 1;          // (drawn by blender/kruunu.py, tops and all: decks.js leaves it)
  planWorld(AREAS, PLAN, world, LOOSE);
}

export const createMarks = (scene, world, o) => (HEL_PREVIEW ? layAreas(AREAS, scene, world, { ...o, loose: LOOSE, firm: (name, e) => standFirm(PLAN[name], e, world) }) : null);
