// Riga's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built page of
// its own, loaded on Riga's pages alone (src/start.js). A new place gets its line here and its name in Riga's list at the top of
// src/main.js.
export { rigaWorld, rigaSpots } from '../world/riga/world.js';
// (the look built for Helsinki: the sky of src/sky/ and the trees of src/trees/, src/city.js FIN_LOOK)
export { createNewSky, skyPick, createSkyPill, createRealSky, hazeBySun, HAZE_MEAN } from '../sky/index.js';
export { loadTrees, createNewTrees } from '../trees/index.js';
