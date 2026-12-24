// Helsinki's landmarks, squares and quays made in Blender (tools/hel/blender/*.py; Martin, 24 Dec 2026: "Build a realistic city in blender", "Focus extra on
// main sightseeing places and of course city center"). A recipe writes three things: its models (public/data/hel/bake/<name>.bin), its line in
// remaster.json (what of the map's own houses it takes the place of) and its line in plan.json (what a car meets there that the map does not have). So a
// new place is a recipe and nothing here.
// plan.json's lists are told in src/world/markskit.js, which reads them.
import AREAS from './remaster.json';
import PLAN from './plan.json';
import { HEL_PREVIEW } from '../../city.js';
import { planWorld } from '../markskit.js';
import { layAreas } from '../tln/remasterkit.js';

export function marksWorld(world) {
  if (!HEL_PREVIEW) return;
  for (const d of world.decks) if (d.name === 'Kruunuvuorensilta') d.own = 1;          // (drawn by blender/kruunu.py, tops and all: decks.js leaves it)
  planWorld(world, AREAS, PLAN);
}

export const createMarks = (scene, world, o) => (HEL_PREVIEW ? layAreas(AREAS, scene, world, o) : null);
