// A few more trees and shrubs inside the Audru rallycross (Martin 9 Dec 2026: "can we perhaps dow ith a little bit more
// bush and tree to the inside of the rallycross tracks? see the locations in pic", a 2024 oblique of the infield): where
// his photo shows young conifers and a few birches round the pond (a clump by its south-east corner, a row along the
// east shore, a few by the middle of that shore and the north lobe, one on the round island) and the map has only one
// or two of them, the rest added, with low shrubs at their feet. Spots from his photo through an affine fit on the
// pond's islands and the drain ditch (the map's own trees there fell within 5 m of the photo's), each kept 1.3 m or more
// from the water, 11 m or more from the course and 14 m from a tyre wall.
//
// They are the map's own trees (world.addTrees: [x, z, height, crown, type], 4 spruce, 5 pine, 1 birch) and shrubs (the
// map's leafy lumps through PLANTED, src/world/plantings.js), so they cost nothing when the rallycross builds itself.
import { PARNU } from '../../city.js';
import { shrub } from '../plantings.js';

export const TREES = [[216.6,38.8,6.5,3.6,5],[212.4,34.6,5.2,3.0,4],[205.0,19.8,5.6,3.2,4],[204.6,15.8,6.2,3.4,5],[200.9,12.6,4.8,2.8,4],[182.9,5.4,5.4,3.0,4],[175.7,0.6,6.0,3.4,5],[164.3,-4.0,4.6,2.8,4],[160.8,3.0,5.2,3.0,4],[172.0,37.0,6.8,4.2,1],[133.0,-19.8,5.0,3.0,5]];
// [x, z, width, top]
export const SHRUBS = [[208.5,36.2,2.4,1.5],[217.4,45.6,2.0,1.2],[212.0,39.0,1.6,1.1],[207.4,28.4,2.2,1.4],[201.5,17.5,1.6,1.0],[179.0,3.6,2.2,1.3],[171.4,-2.6,1.8,1.1],[166.8,0.8,2.4,1.5],[158.6,-1.6,1.6,1.0],[131.7,-6.7,2.0,1.2],[130.1,-3.6,1.6,1.0],[134.2,-24.0,1.8,1.1],[175.0,39.6,1.6,1.0],[169.6,35.2,1.4,0.9]];

if (PARNU) for (const [x, z, w, top] of SHRUBS) shrub(x, z, w, top);

// (before the map squares load: rxWorld)
export function rxTrees(world) { world.addTrees(TREES); }
