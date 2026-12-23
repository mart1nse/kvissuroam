// A timed lap of Ahvenisto and the drift layout beside it (Martin, 23 Dec 2026: the drift layout "driven in parallel").
// Both begin over the same line, so every run of the drift course starts a lap that it never means to finish, and the lap's
// track limits called out their penalties as the car turned off round the loop. So while the car is on the loop's own ground
// (`lane`, src/world/hml/ahvenisto-drift.json: nothing of it within half a metre of the lap) the page holds the call back, and
// once it is OFF m past the lap's edge there the lap ends without a word of blame. The seconds are counted as they always
// were, so a car that only ran wide and comes back has the same lap as before; the server's check knows nothing of this.
import { ringIndex } from '../world/ringindex.js';
import DRIFT from '../world/hml/ahvenisto-drift.json';

export const inLane = ringIndex(DRIFT.lane);
export const LANE_OFF = 8;
