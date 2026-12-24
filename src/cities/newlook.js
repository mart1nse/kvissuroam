// The look built for Helsinki, its sky with real clouds (src/sky/) and its trees grown by their kind (src/trees/): a piece of the built page
// of its own, which src/start.js puts beside the city's own places on a page that has the look (FIN_LOOK in src/city.js), so no
// other page loads any of it.
export { createNewSky, skyPick, createSkyPill, createRealSky, hazeBySun, HAZE_MEAN } from '../sky/index.js';
export { loadTrees, createNewTrees } from '../trees/index.js';
