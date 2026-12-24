// Riga's hand-made places, as src/main.js asks for them: this file and all that only it reads is a piece of the built page of
// its own, loaded on Riga's pages alone (src/start.js). A new place gets its line here and its name in Riga's list at the top of
// src/main.js.
export { rigaWorld, rigaSpots } from '../world/riga/world.js';
export { createBikernieki } from '../world/riga/bikernieki.js';

import BIK from '../race/bikernieki.json';
import { behind } from '../world/riga/biksides.js';
// (the pines' floor along the Biķernieki lap, its plants behind the walls: src/world/trackwoods.js, tools/race/track-woods.py bikernieki)
export const BIK_FLOOR = { name: 'bikernieki', laps: [BIK.pts], openNear: 30, okAt: behind };
