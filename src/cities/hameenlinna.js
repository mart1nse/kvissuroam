// Hämeenlinna's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built
// page of its own, loaded on Hämeenlinna's pages alone (src/start.js). The order is the one main.js had them in.
export { createHmlTown } from '../world/hml/town.js';
export { createKerbWalks } from '../world/hml/kerbwalk.js';
export { createHouseParts } from '../world/hml/houseparts.js';
export { ahvenistoWorld, ahvenistoSpots, createAhvenisto } from '../world/hml/ahvenisto.js';
export { createClearShade } from '../world/rpl/clearshade.js';
export { FIN_PLANTS, BERRY_UV, loadPlantPictures, finPlants } from '../world/hml/plants.js';
export { inLane, LANE_OFF } from '../race/ahvdrift.js';
export { stadiumLock } from '../race/ahvlock.js';
export { createNewSky, skyPick, createSkyPill, createRealSky, hazeBySun, HAZE_MEAN } from '../sky/index.js';
export const SKY_FIRST = 'AURORA';      // (the sky its pages open with, src/sky/styles.js; Martin, 24 Dec 2026: "for ahjvenisto lets go for aurora default on now")
export { loadTrees, createNewTrees } from '../trees/index.js';
