// What the four Estonian cities got after they went live (Martin, 26 Dec 2026: "add the estinia additions currently under fin=1. we can then make a combo launch for new EE features + full
// finland launch at some point"): a page asks for this file only while EE_MORE (src/city.js) is on, beside its own city's and into the same list (src/start.js), so a live page is as light as
// it was. Most of it was built for Finland and Riga and is shared; what is Estonia's own, its places and values, is in src/world/ee/.
import { CITY, RAPLA } from '../city.js';
import * as lamps from '../cars/carlights.js';
import * as world from '../cars/worldlamps.js';
import parnu from '../world/prn/wearlist.json';
import rapla from '../world/rpl/wearlist.json';
import tartu from '../world/tartu/wearlist.json';
import tallinn from '../world/tln/wearlist.json';

export { createNature } from '../world/fin/nature.js';      // (fallen leaves that swirl, moss at the kerbs, birds, creeper on old walls)
export { createAlive } from '../world/alive.js';             // (lit rooms' light on the pavement, neon and old signs)
export { createLampLight } from '../lamplight.js';                // (the street lamps' light on what stands round them, through the leaves)
export { createCarLights } from '../cars/carlights.js';            // (every driven car's lamps lit; their light on the road ahead in Rapla alone, at the end here)
export { createFloodPass } from '../floodpass.js';                // (landmarks lit from below, laid on the finished frame)
export { createAmbience } from '../world/ee/air.js';             // (steam, covers that clunk, mist on the water, those landmarks)
export { createTimber } from '../world/riga/timber.js';            // (the wooden houses' carved cases, gables and verandas: Tartu, Tallinn, Pärnu)
export { createOldLanes } from '../world/ee/lanes.js';           // (signs, neon, window boxes, lines of lights, gateways of those three's old towns)
export { LOOK_MORE, MOTES_AT, NORTH_LOOK } from '../world/ee/look.js';
export { createRoadWear, roadWearWorld, roadWorn } from '../world/roadwear.js';      // (the broken edges of tarmac without a kerb, and what lies loose there)
export { bareStreet } from '../world/wear/bare.js';
export const wearSquares = { tartu, tallinn, parnu, rapla }[CITY];
// (Martin, the same day: "head ligths that light the road only rapla, all other car lights in all EE", and the night after: "add the same lights also to rapla": so there alone, too, the two
// beams that stand before a car in Finland, and the soft glow of that light in mist, smoke, dust or whirled up leaves)
export const CAR_BEAMS = RAPLA ? lamps.CAR_BEAMS : null, CAR_AIR = RAPLA ? lamps.CAR_AIR : null;
// (and where that light goes on to, by the kart track and in the town: src/cars/worldlamps.js)
export const WORLD_BEAMS = RAPLA ? world.WORLD_BEAMS : null, createWorldLamps = world.createWorldLamps, CAR_WORLD = { gain: 4 }, CAR_BURN = RAPLA ? 0.6 : 0, CAR_FRONT = RAPLA ? 0.5 : 1;
// how dark it is there for a lamp, 0 to 1 (the northern lights are 1): a dusk by the kart track, dark enough for the beams (`clear` in src/cars/carlights.js), a bright evening elsewhere
const DARK = RAPLA ? 0.85 : 0.5;
export const CAR_DARK = () => DARK;
