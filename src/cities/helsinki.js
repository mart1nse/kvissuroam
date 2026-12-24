// Helsinki's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built
// page of its own, loaded on Helsinki's pages alone (src/start.js). A new place gets its line here and its name in
// Helsinki's list at the top of src/main.js.
export { helsinkiWorld, helsinkiSpots } from '../world/hel/world.js';
export { STREET_CARS, CAR_LISTS } from './helsinki-cars.js';
export { createMarks } from '../world/hel/marks.js';
export { createQuays } from '../world/hel/quays.js';
// (the look built for it: the sky of src/sky/ and the trees of src/trees/, src/city.js FIN_LOOK)
export { createNewSky, skyPick, createSkyPill, createRealSky, hazeBySun, HAZE_MEAN } from '../sky/index.js';
export { loadTrees, createNewTrees } from '../trees/index.js';
export { createThunder } from '../world/hel/thunder.js';
export { bindThunderAds } from '../world/hel/thunderads.js';
export { createMetro } from '../world/hel/metro.js';
export { createRails as createHelRails } from '../world/hel/rails.js';
export { createStations as createHelStations } from '../world/hel/stations.js';
export { createPave } from '../world/tln/pave.js';
export { createVantaa, vantaaWorld, CENTRE as VANTAA_CENTRE } from '../world/hel/vantaa.js';
export { VANTAA_LAP } from '../race/vantaalap.js';
export { kartLock } from '../race/vantaalock.js';
export { VANTAA_BENDS, VANTAA_RX } from '../race/vantaarules.js';
export { createRxLap } from '../race/rxlap.js';
// (its woods' floor and the grass round it: src/world/trackwoods.js, `python3 tools/race/track-woods.py vantaa`)
import { VANTAA_LAP as VK } from '../race/vantaalap.js';
export const VANTAA_FLOOR = { name: 'vantaa', laps: [VK.pts], openNear: 30 };
