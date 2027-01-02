// Tartu's own sights made in Blender (tools/tartu/blender/, on Helsinki's kit; Martin, 26 Dec 2026: "add a few tartu POI's and detail them in high
// detail, with blender if possible. Pick 5 spots"): the cathedral ruins on Toomemägi, the town hall square, St John's church, the Snail Tower and the
// railway station. A recipe writes the models (public/data/tartu/bake/<name>.bin), its line in remaster.json and what a car meets there in
// plan.json (src/world/placeplan.js), so a new place is a recipe and nothing here. A page with TOOME_PREVIEW alone (?blender=0 without).
import AREAS from './remaster.json';
import PLAN from './plan.json';
import LOOSE from './loose.json';
import { planWorld, standFirm } from '../placeplan.js';
import { layAreas } from '../tln/remasterkit.js';
import { askTamme } from './tammeground.js';
import { eastGardens } from './eastgardens.js';

export const tartuPlacesWorld = (world) => { eastGardens(world); return planWorld(AREAS, PLAN, world, LOOSE); };
export const createTartuPlaces = (scene, world, o) => layAreas(AREAS, scene, world, { dir: 'tartu/bake/', loose: LOOSE, bays: (name) => PLAN[name].bays, firm: (name, e) => standFirm(PLAN[name], e, world), before: { tamme: askTamme, tammeplats: askTamme, tammekyljed: askTamme, tammelaas: askTamme }, ...o });
