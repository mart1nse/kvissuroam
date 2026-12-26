// What Tartu, Tallinn, Pärnu and Rapla get of the richer things the other cities have (EE_MORE in src/city.js, ?fin=1 until they go live together): a piece of the built
// page of its own, which src/start.js puts beside the city's own places on such a page alone, so the live ones stay as light as they are.
import { CITY } from '../city.js';
import parnu from '../world/prn/wearlist.json';
import rapla from '../world/rpl/wearlist.json';
import tartu from '../world/tartu/wearlist.json';
import tallinn from '../world/tln/wearlist.json';

export { createRoadWear, roadWearWorld, roadWorn } from '../world/roadwear.js';      // (the broken edges of tarmac without a kerb, and what lies loose there)
export { bareStreet } from '../world/wear/bare.js';
export const wearSquares = { tartu, tallinn, parnu, rapla }[CITY];
