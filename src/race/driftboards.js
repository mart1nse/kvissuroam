// Which cities' rooms keep a drift board, and the track whose laps are on it as the page names them ('toome': the city's own
// circuit, 'rx': its second course): Rapla's KART (Martin, 14 Dec 2026) and Vantaa's kart track in Helsinki (24 Dec 2026: "add
// drift to Vantaa kart with same approach as in rapla"). The rooms' own side: worker/index.js this.drift.
// (none of Vantaa's while it is a practice track: vantaapractice.js)
import { CITY, HML, HEL, RIGA } from '../city.js';
import { VANTAA_PRACTICE } from './vantaapractice.js';

export const DRIFT_OF = { rapla: 'toome', ...(VANTAA_PRACTICE ? {} : { helsinki: 'rx' }) };
export const DRIFT_ON = DRIFT_OF[CITY] || null;
// Ahvenisto's drift layout is no lap: its runs have a board of their own in Hämeenlinna's room, by points as the others and with the
// judges' score out of 100 beside them (src/race/ahvdriftrun.js, worker/driftruns.js; Martin, 25 Dec 2026)
export const RUNS_OF = { hameenlinna: true, riga: true };
export const RUNS_ON = !!RUNS_OF[CITY];
// (is a lap of this page's one of the board's: a circuit's lap has no track of its own)
export const driftLap = (lap) => !!DRIFT_ON && (lap.track || 'toome') === DRIFT_ON;
// A page whose address changes how a car steers or grips (the switches for trying things: main.js, linegrip.js) drives another car than
// everybody else's, a Focus on keys that never spins: it counts and shows its scores, and sends none to a drift board (26 Dec 2026,
// Martin: "Only the three cheats"). A new switch of that kind gets its name here. In Finland's cities and Riga it sends no laps either (submitLap in
// src/net/multiplayer.js), and softcovers=0 is one too: Ahvenisto's tyre walls as hard as they were are other walls than everybody else's.
const SWITCHES = ['opplock', 'rwdlock', 'hotlock', 'opprate', 'oppfrom', 'donut', 'turnin', 'inward', 'linegrip', 'softcovers', 'launch'];
export const switchedIn = (search) => { const p = new URLSearchParams(search); return SWITCHES.some((k) => p.has(k)) || p.get('donutspin') === '0' || p.get('donutawd') === '0'; };
export const SWITCHED = typeof location !== 'undefined' && switchedIn(location.search);
// (?donutspin=0 and ?donutawd=0, donuts as they were until 30 and 31 Dec 2026, send none anywhere; =1 is what everybody has)
export const LAPS_STAY = SWITCHED && (HML || HEL || RIGA || new URLSearchParams(location.search).get('donutspin') === '0' || new URLSearchParams(location.search).get('donutawd') === '0');
if (SWITCHED && (DRIFT_ON || RUNS_ON)) console.info('steering switches in the address: drift scores (and in Finland and Riga laps) stay on this page');
