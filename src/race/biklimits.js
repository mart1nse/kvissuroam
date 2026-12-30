// Track limits on the Biķernieki circuit (Riga, behind ?riga=1; 24 Dec 2026), shared by the page (race.js), the server's check of a
// lap's replay (worker/index.js) and of a race (worker/follow.js), as the Ahvenisto circuit's: all four wheels past the tarmac's edge
// (two were enough for some hours of 30 Dec 2026, then Martin: "change the penalty back to 4 wheels over the line plus the 30cm"; the rallycross keeps two),
// the one nearest the track counting, +2 s past FREE and +5 s a metre further, once for each bend, 1.5 m more on a bend's outside
// (the gravel beds and the grass under the pines gain nobody anything). The hidden gates stand every 10 m as at Rapla (raplagates.js):
// the lap folds back on itself through the wood, and the links between its halves are no short cut. Most of the way the limit is not the
// tarmac's edge but a line behind the barriers, as Martin drew it (bikrelax.js).
import { trackLimits } from './raplalimits.js';
import { BIK_RELAX } from './bikrelax.js';
export const BIK_FREE = 0.3;
export const BIK_OUT_MORE = 1.5;
export const bikLimits = (lap) => trackLimits(lap, { relax: BIK_RELAX, free: BIK_FREE, outMore: BIK_OUT_MORE, beside: 40 });
