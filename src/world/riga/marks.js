// Riga's landmarks, squares and bridges made in Blender (tools/riga/blender/*.py; Martin, 24 Dec 2026: "go for full realism with blender", "Add 5 POI
// points and detail them highly"). A recipe writes three things: its models (public/data/riga/bake/<name>.bin), its line in remaster.json (what of the
// map's own houses it takes the place of) and its line in plan.json (what a car meets there that the map does not have; its lists are told in
// src/world/markskit.js). So a new place is a recipe and nothing here.
import AREAS from './remaster.json';
import PLAN from './plan.json';
import { RIGA_PREVIEW } from '../../city.js';
import { planWorld } from '../markskit.js';
import { layAreas } from '../tln/remasterkit.js';

export function marksWorld(world) { if (RIGA_PREVIEW) planWorld(world, AREAS, PLAN); }

export const createMarks = (scene, world, o) => (RIGA_PREVIEW ? layAreas(AREAS, scene, world, o) : null);
