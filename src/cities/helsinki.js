// Helsinki's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built
// page of its own, loaded on Helsinki's pages alone (src/start.js). A new place gets its line here and its name in
// Helsinki's list at the top of src/main.js.
export { helsinkiWorld, helsinkiSpots } from '../world/hel/world.js';
export { createVantaa, vantaaWorld, CENTRE as VANTAA_CENTRE } from '../world/hel/vantaa.js';
export { VANTAA_LAP } from '../race/vantaalap.js';
export { kartLock } from '../race/vantaalock.js';
export { VANTAA_BENDS, VANTAA_RX } from '../race/vantaarules.js';
export { createRxLap } from '../race/rxlap.js';
