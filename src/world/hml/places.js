// Hämeenlinna's places made in Blender (tools/hel/blender/hel.py with CITY=hameenlinna; Martin, 24 Dec 2026: "research up to 20 ... car culture hot spots and
// gathering places ... Detail them in Helsinki and hämeenlinna"): a recipe writes the models (public/data/hml/bake/<name>.bin), its line in remaster.json and
// what a car meets there in plan.json (src/world/placeplan.js), so a new place is a recipe and nothing here.
import AREAS from './remaster.json';
import PLAN from './plan.json';
import { planWorld } from '../placeplan.js';
import { layAreas } from '../tln/remasterkit.js';
import { moatWorld } from './moat.js';

export const hmlPlacesWorld = (world) => { moatWorld(world); planWorld(AREAS, PLAN, world); };
export const createHmlPlaces = (scene, world, o) => layAreas(AREAS, scene, world, o);
