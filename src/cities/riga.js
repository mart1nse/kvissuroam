// Riga's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built page of
// its own, loaded on Riga's pages alone (src/start.js). A new place gets its line here and its name in Riga's list at the top of
// src/main.js.
export { rigaWorld, rigaSpots } from '../world/riga/world.js';
export { createMarks } from '../world/riga/marks.js';
export { createPave } from '../world/tln/pave.js';
// (what Helsinki's files draw out of a city's own data: its quays' walls, its railway and trams, its platforms)
export { createQuays } from '../world/hel/quays.js';
export { createRails as createHelRails } from '../world/hel/rails.js';
export { createStations as createHelStations } from '../world/hel/stations.js';
export { STREET_CARS, CAR_LISTS, LEGENDS } from './riga-cars.js';
export { createRigaRiver } from '../world/riga/river.js';
export { createRigaLines, tramsNear } from '../world/riga/lines.js';       // (its trams and trains, driving)
export { damMesh, damSide, tube } from '../world/riga/damwall.js';      // (src/world/decks.js asks for them)
export { cast, pier, slab } from '../world/riga/bridgelook.js';   // (and for these)
// (its tenements' cornices, oriels' feet, gables' suns, iron balconies, gates: Blender parts near the car, src/world/riga/tenements.js)
export { createTenements } from '../world/riga/tenements.js';
// (its wooden houses' carved cases, gables, verandas: src/world/riga/timber.js)
export { createTimber } from '../world/riga/timber.js';
// (petals under its chestnuts and lilacs: src/world/riga/petals.js)
export { createPetals } from '../world/riga/petals.js';
// (the Old Town's iron signs, neon, window boxes, lines of lights and the gateways one looks in through, src/world/riga/oldtown.js)
export { createOldTown } from '../world/riga/oldtown.js';
export const SKY_FIRST = 'STAR SILK';      // (the sky its pages open with, src/sky/styles.js; Martin, 30 Dec 2026: "sky slik theme is super beautiful, lets put that one as default"; AFTER RAIN from 26 Dec)
// (what its SKY pill and the sliders' first line, RIGA THEME, go through: Martin, 25 Dec 2026: "Let's try all? Add a new slide for easier flicking between the new ones")
// (and "leave only after rain, teal orange, stardrift, storm heart and nebula. delete other riga presets", 30 Dec 2026, with the galaxy he had built further)
export const SKY_THEMES = ['AFTER RAIN', 'TEAL AND ORANGE', 'STARDRIFT', 'STORM HEART', 'NEBULA', 'MILKY WAY', 'STAR SILK'];
// (after rain: the street mirrored in its wet stones, the lamps' streaks on them, a rainbow; Martin, 25 Dec 2026)
export { createWetMirror } from '../wetmirror.js';
export { createWetStreaks } from '../world/wetstreaks.js';
export { createRainbow } from '../sky/rainbow.js';
// (and the plain page's sky, an old phone's: Martin, 27 Dec 2026)
export { plainSky } from '../sky/plainsky.js';
// (its pigeons, crows and gulls; Martin, 26 Dec 2026)
export { createNature } from '../world/riga/birds.js';
// (its air and light: mist in the streets, steam, one wind; Martin, 26 Dec 2026)
export { createStreetAir } from '../streetair.js';
export { createAmbience } from '../world/riga/ambience.js';
// (every driven car's lamps lit, and what their light does on wet stones, walls, windows and signs; Martin, 29 Dec 2026)
export { createCarLights, CAR_BEAMS, CAR_AIR } from '../cars/carlights.js';
export { createWorldLamps, WORLD_BEAMS } from '../cars/worldlamps.js';
export const CAR_LAMPS = { dark: 0.8, lift: 2.4, wet: true };      // (dusk, not night: what is to show there is stronger; src/cars/lampbase.js)
// (the street lamps' light through the crowns, leaf shadows on road and walls: Helsinki's own, Martin's 19 of twenty)
export { createLampLight } from '../lamplight.js';
// (the rooms behind its windows, what they and its shops throw on the pavement: Martin, 27 Dec 2026)
export { createAlive } from '../world/alive.js';
export { createBikernieki } from '../world/riga/bikernieki.js';
export { createBikGate, GATE_OUT, BIK_START, GATE as BIK_GATE } from '../world/riga/bikgate.js';      // (the gate at its start: Martin, 1 Jan 2027)
export { createBikLook } from '../world/riga/biklook.js';          // (and its own look, worn round it: Martin, 29 Dec 2026)
// (its rallycross: the timed lap, and the course of Riga's races; Martin, 27 Dec 2026)
export { BIKRX_RX, bikRxWay } from '../race/bikrxrules.js';
export { BIKRX_LAP, BIKRX_LAPS } from '../race/bikrxrace.js';
export { createRxLap } from '../race/rxlap.js';
// (its drift course, the event's of July 2026: Martin, 1 Jan 2027)
export { createDriftRuns, inLane, LANE_OFF } from '../race/bikdriftlap.js';
export { runTrail } from '../race/bikdriftrun.js';
export { createDriftSteer } from '../race/bikdriftsteer.js';        // (and Ahvenisto's quick steering on the way there: Martin, 2 Jan 2027)
export { BIK_START as DRIFT_SPAWN } from '../world/riga/bikgate.js';
import { shaleTop, shaleKnown } from '../world/riga/speedway.js';
export { createSpeedway } from '../world/riga/speedway.js';         // the speedway oval beside its start straight (tools/riga/speedway/README.md)
export { createBetween } from '../world/riga/between.js';          // the apron, fence, hut and yard between the two (tools/riga/between/README.md)
export { createSpeedTrack } from '../race/speedlap.js';              // and its timed lap

import BIK from '../race/bikernieki.json';
import BIKRX from '../race/bikrx.json';
import SPEEDWAY from '../race/speedway.json';
import { createRxHalo } from '../world/prn/rxhalo.js';
import { roundEdge } from '../world/riga/bikrxglow.js';
import { createBikDriftHalo as driftEdgesHalo } from '../world/riga/bikdrifthalo.js';
import { behind } from '../world/riga/biksides.js';
// (the pines' floor along the Biķernieki lap, its plants behind the walls: src/world/trackwoods.js, tools/race/track-woods.py bikernieki)
export { drivenCover } from '../world/riga/dry.js';      // (its roads round the circuit have dried a little: Martin, 27 Dec 2026)
// the edges of its rallycross and of the speedway in light: thin lines low on the ground, SUPERMOTO's in Rapla (Martin, 30 Dec 2026; the circuit's own: THIN in src/race/race.js; `&smallhalo=0`)
const SMALL = /[?&]smallhalo=0/.test(globalThis.location?.search || '') ? null : { band: 0.45, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.65, smooth: 1, edge: 1.5, inset: 0.14 };
// (from the start straight into the drift loop and out of it, m 30 to 200, they are twice as wide and brighter, as nothing else says there which way the road goes: Martin, 2 Jan 2027)
const inBend = (i) => Math.max(0, Math.min(1, (i - 24) / 14, (206 - i) / 14));
export const createBikRxHalo = (scene, world) => createRxHalo(scene, world, { course: { ...BIKRX, R: roundEdge(BIKRX.R) }, circuit: BIK, name: 'bikernieki rallycross halo', ...SMALL, whole: true, ...(SMALL && { wide: (i) => 1 + inBend(i), keep: (i) => 1 + 0.45 * inBend(i) }) });
// its drift course's (Martin, 1 Jan 2027), and the runs on it: the score, the box, the board's trail
export const createBikDriftHalo = (scene, world) => driftEdgesHalo(scene, world, BIK, SMALL);
export const createSpeedHalo = (scene, world) => (SMALL ? createRxHalo(scene, world, { course: SPEEDWAY, circuit: { pts: [], hw: [] }, name: 'speedway halo', ...SMALL, inset: 0.24, top: shaleTop(world), may: shaleKnown }) : null);
export const BIK_FLOOR = { name: 'bikernieki', laps: [BIK.pts], openNear: 30, okAt: behind };
export { createRoadWear, roadWearWorld, roadWorn } from '../world/roadwear.js';      // (how its streets are worn: wheel tracks, stopping zones, cracks, broken edges)
export { default as wearSquares } from '../world/riga/wearlist.json';
// (landmarks one drives into: tools/riga/README.md; Martin, 27 Dec 2026)
export { hallsWorld, hallsClear, createHalls } from '../world/riga/halls.js';
