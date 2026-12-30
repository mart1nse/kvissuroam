// Helsinki's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built
// page of its own, loaded on Helsinki's pages alone (src/start.js). A new place gets its line here and its name in
// Helsinki's list at the top of src/main.js.
export { helsinkiWorld, helsinkiSpots } from '../world/hel/world.js';
export { STREET_CARS, CAR_LISTS } from './helsinki-cars.js';
export { createMarks } from '../world/hel/marks.js';
export { hallsWorld, hallsClear, createHalls } from '../world/hel/halls.js';      // (the sights one drives into)
export { createStadiumTower } from '../world/hel/stadiontower.js';      // (the lift up the Olympic Stadium's tower, and the jump off it)
export { createQuays } from '../world/hel/quays.js';
export { createTunnels } from '../world/hel/tunnels.js';
export { createThunder } from '../world/hel/thunder.js';
export { bindThunderAds } from '../world/hel/thunderads.js';
export { createRaketti } from '../world/hel/raketti.js';      // (Linnanmäki's tower that shoots a car up)
export { createMetro } from '../world/hel/metro.js';
export { createSkywheel } from '../world/hel/skywheel.js';
export { createHelLines } from '../world/hel/lines.js';       // (its trams, trains and metro)
export { createRails as createHelRails } from '../world/hel/rails.js';
export { createStations as createHelStations } from '../world/hel/stations.js';
export { createPave } from '../world/tln/pave.js';
export { createVantaa, vantaaWorld, CENTRE as VANTAA_CENTRE } from '../world/hel/vantaa.js';
export { VANTAA_LAP } from '../race/vantaalap.js';
export { kartLock } from '../race/vantaalock.js';
export { VANTAA_BENDS, VANTAA_RX } from '../race/vantaarules.js';
export { createRxLap } from '../race/rxlap.js';
// (its drag strip, an eighth of a mile on Malmi's old runway: src/race/dragcourse.js, malmistrip.js)
export { createDrag } from '../race/drag.js';
export { createMalmiStrip as createDragStrip } from '../race/malmistrip.js';
export { createDragLive } from '../race/draglive.js';
export { MID as DRAG_MID, D as DRAG_FRAME, FINISH as DRAG_FINISH } from '../race/dragcourse.js';
export { dragCam, plan as dragPlan, checkShots as dragCheck, packPair as dragPack, unpackPair as dragUnpack } from '../race/dragreplay.js';
// (what its northern lights do to the town, the water and the streets: src/north/)
export { createLampLight } from '../lamplight.js';
export { createCarLights, CAR_BEAMS, CAR_AIR } from '../cars/carlights.js';      // (and every driven car's lamps lit)
export { createWorldLamps, WORLD_BEAMS } from '../cars/worldlamps.js';      // (and where their light goes on to: walls, windows, signs, shadows)
export const CAR_LAMPS = {};      // (the base as it stands, as dark as the sky's style is: src/cars/lampbase.js)
export { createAmbience } from '../north/helair.js';
export { createNorth, railMirror, NORTH_LOOK, NORTH_WATER, NORTH_WATER_GLSL, NORTH_WATER_BODY, LIVE_SKY } from '../north/index.js';
// (the sky its pages open with, src/sky/styles.js; Martin, 25 Dec 2026: "Let's try adding ahvenisto northern lights look over all Finland, so Helsinki too")
export const SKY_FIRST = 'AURORA';
export { plainSky } from '../sky/plainsky.js';      // (the same sky on the light pages, by its colours alone)
// (its woods' floor and the grass round it: src/world/trackwoods.js, `python3 tools/race/track-woods.py vantaa`)
import { VANTAA_LAP as VK } from '../race/vantaalap.js';
export const VANTAA_FLOOR = { name: 'vantaa', laps: [VK.pts], openNear: 30 };
export { createNature } from '../world/fin/nature.js';      // (what grows, lies and moves outdoors in both cities of Finland)
export { createAlive } from '../world/alive.js';      // (the light in its houses, on its pavements and in its signs)
export { createRoadWear, roadWearWorld, roadWorn } from '../world/roadwear.js';      // (how its streets are worn: wheel tracks, stopping zones, cracks, broken edges)
export { default as wearSquares } from '../world/hel/wearlist.json';
