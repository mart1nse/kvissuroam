// Rapla's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built
// page of its own, loaded on Rapla's pages alone (src/start.js). The order is the one main.js had them in.
export { raplaSpots } from '../world/rpl/spots.js';
export { HOME as RAPLA_HOME, createRaplaHome } from '../world/rpl/home.js';
export { createRaplaKart, raplaWorld } from '../world/rpl/kart.js';
export { createRaplaUndergrowth } from '../world/rpl/undergrowth.js';
export { createClearShade } from '../world/rpl/clearshade.js';
export { createSupermoto, smWorld, smOwn, smNear } from '../world/rpl/supermoto.js';
export { raplaTownWorld, createRaplaTown, raplaRoadProps, raplaRoadClear } from '../world/rpl/town.js';
export { createRxLap } from '../race/rxlap.js';
export { createRemaster, remasterWalls } from '../world/tln/remaster.js';
export { hallsWorld, hallsClear, createHalls } from '../world/rpl/halls.js';
