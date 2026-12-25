// Which cities' rooms keep a drift board, and the track whose laps are on it as the page names them ('toome': the city's own
// circuit, 'rx': its second course): Rapla's KART (Martin, 14 Dec 2026) and Vantaa's kart track in Helsinki (24 Dec 2026: "add
// drift to Vantaa kart with same approach as in rapla"). The rooms' own side: worker/index.js this.drift.
import { CITY } from '../city.js';

export const DRIFT_OF = { rapla: 'toome', helsinki: 'rx' };
export const DRIFT_ON = DRIFT_OF[CITY] || null;
// Ahvenisto's drift layout is no lap: its runs have a board of their own in Hämeenlinna's room, by points as the others and with the
// judges' score out of 100 beside them (src/race/ahvdriftrun.js, worker/driftruns.js; Martin, 25 Dec 2026)
export const RUNS_OF = { hameenlinna: true };
export const RUNS_ON = !!RUNS_OF[CITY];
// (is a lap of this page's one of the board's: a circuit's lap has no track of its own)
export const driftLap = (lap) => !!DRIFT_ON && (lap.track || 'toome') === DRIFT_ON;
