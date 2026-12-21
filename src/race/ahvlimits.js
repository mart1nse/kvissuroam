// Track limits on the Ahvenisto circuit (Hämeenlinna, behind ?fin=1), shared by the page (race.js), the server's check of
// a lap's replay (worker/index.js) and of a race (worker/follow.js).
//
// Martin, 21 Dec 2026: "Add the usual gates and track limits penalties when all 4 wheels more than let's say 30cm over
// inner white line. Outside you can leave more room when you overshoot". Rapla's rule (raplalimits.js): all four wheels
// past a white line, the one nearest the track counting, +2 s over FREE and +5 s a metre further, once a lap for each
// bend with the straights' halves beside it. Here FREE is 0.3 m on a bend's inside, and on its outside OUT_MORE metres
// more (my pick: a car that runs wide out of a fast bend onto the grass keeps its lap until it is well out).
// The lap crosses itself: the search for the car's place keeps near the last place (raplalimits.js nearest's hint), and
// the hidden gates leave the crossing alone (raplagates.js).
import { trackLimits } from './raplalimits.js';
export const AHV_FREE = 0.3;
export const AHV_OUT_MORE = 1.5;
export const ahvLimits = (lap) => trackLimits(lap, { free: AHV_FREE, outMore: AHV_OUT_MORE });
