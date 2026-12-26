// Track limits on the Ahvenisto circuit (Hämeenlinna, behind ?fin=1), shared by the page (race.js), the server's check of
// a lap's replay (worker/index.js) and of a race (worker/follow.js).
//
// Martin, 21 Dec 2026: "Add the usual gates and track limits penalties when all 4 wheels more than let's say 30cm over
// inner white line. Outside you can leave more room when you overshoot". Rapla's rule (raplalimits.js): all four wheels
// past a white line, the one nearest the track counting, +2 s over FREE and +5 s a metre further, once a lap for each
// bend with the straights' halves beside it. Here FREE is 0.3 m on a bend's inside, and on its outside OUT_MORE metres
// more (my pick: a car that runs wide out of a fast bend onto the grass keeps its lap until it is well out).
// And where Martin drew the track's edge further out (26 Dec 2026, ahvrelax.js) the limit is that line: on the ground up to it nothing counts,
// and the metres past it are FREE as on a bend's inside, OUT_MORE being the white line's alone.
// The lap crosses itself: the search for the car's place keeps near the last place (raplalimits.js nearest's hint), and
// the hidden gates leave the crossing alone (raplagates.js).
import { trackLimits } from './raplalimits.js';
import { AHV_RELAX } from './ahvrelax.js';
export const AHV_FREE = 0.3;
export const AHV_OUT_MORE = 1.5;
export const ahvLimits = (lap) => trackLimits(lap, { relax: AHV_RELAX, free: AHV_FREE, outMore: AHV_OUT_MORE, beside: 40 });
