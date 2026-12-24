// Tallinn's hand-built places and old streets made in Blender, set down in the map (Martin, 22 Dec 2026: "go over all the
// POI points and all what has been created by hand previously", "house fronts, real color, texture, 3d depth"); behind
// TLN_PREVIEW (live since 24 Dec 2026). What stands where is written by the tools with the models (tools/tln/blender/place.py into
// remaster.json, a line an area): the point the models are measured from, the map's houses they take the place of and the
// lines their new walls stand on. So a new area is a recipe in tools/tln/blender and nothing here.
// - The map's own houses stay under them (what a car meets, the sides and yards no photograph shows): a house's walls
//   along the area's lines and its roof are left out as its map square is built, the town hall whole (`cut`, `hide` in
//   scenery.js), its other walls painted as its front is.
// - An area's file is fetched within ASK metres and its models set down in the work queue within NEAR; small things
//   (`metal`: bars, lamps, pipes; `sheet`: awnings, flags) are drawn from near only, and neither is in the car's mirror.
// - Nothing solid is added or moved, but for a house that is newer than the map (`blocks`: SKYON, Maakri 30): four walls that
//   stop a car up on the roofs round it, and its own roof to stand on. (On the ground the map has its foot.)
import TLN_AREAS from './remaster.json';
import RPL_AREAS from '../rpl/remaster.json';
import { RPL_PREVIEW, TLN_PREVIEW } from '../../city.js';
import { layAreas, takeWalls } from './remasterkit.js';

// (Rapla's culture centre and station are made with the same tools: tools/rpl/blender/places.py)
const ON = TLN_PREVIEW || RPL_PREVIEW, AREAS = RPL_PREVIEW ? RPL_AREAS : TLN_AREAS;

// the map's houses under the new ones (after every place has given its own colours)
export const remasterWalls = (walls) => { if (ON) takeWalls(AREAS, walls); };
export const remastered = (name) => ON && !!AREAS[name];
export const createRemaster = (scene, world, o) => (ON ? layAreas(AREAS, scene, world, o) : null);
