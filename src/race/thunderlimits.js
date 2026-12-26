// Track limits on the Helsinki Thunder street circuit (Helsinki, behind ?fin=1; 24 Dec 2026), shared by the page (race.js), the
// server's check of a lap's replay (worker/index.js) and of a race (worker/follow.js), as the Ahvenisto circuit's.
//
// The course is a walled street: its edges are the faces of the concrete wall (src/world/hel/thunderplan.js) and a car can
// leave it only by the openings the city's traffic has today (GAPS there). Who does so is past the line with all four wheels:
// Ahvenisto's rule and figures (raplalimits.js trackLimits), +2 s past FREE and +5 s a metre further, once for each bend. The
// hidden gates stand every 10 m as at Rapla (raplagates.js), so a way round a block through two openings is no lap. One opening
// leads to a run-off that costs nothing, as Martin drew it (thunderrelax.js).
import { trackLimits } from './raplalimits.js';
import { THUNDER_RELAX } from './thunderrelax.js';
export const THUNDER_FREE = 0.3;
export const THUNDER_OUT_MORE = 1.5;
export const thunderLimits = (lap) => trackLimits(lap, { relax: THUNDER_RELAX, free: THUNDER_FREE, outMore: THUNDER_OUT_MORE, beside: 40 });
