// Tapa's autocross lap (Tallinn's page with ?fin=1, src/city.js TAPA; Martin 23 Dec 2026: "you will create a timed lap on the
// autocross tracks ... our aim would be to recreate the 2023 autokross tapa etapp track, its layout"): the big outer ring of
// clay, 1,415 m clockwise, its course src/race/tapacross.json (tools/tapa/cross/), its rules the Audru rallycross's
// (src/race/rxrules.js: the lap from its own line, two checkpoints, seconds for the bends cut and for time off the course).
// It is Tallinn's room's track 'rx', as that is Pärnu's and Rapla's. A car starts from the start straight, as the heats did,
// joins the ring some 100 m before the line and is timed from there on.
import TX from './tapacross.json';
import { rxRules } from './rxrules.js';

// the least lap believed (1,415 m: 121 km/h all the way round; a quick lap is about 65 s)
export const TAPA_LAP_MIN = 42000;
// the inside of each bend by course point (left 1, right -1), read off the course's own line: what is cut there costs the
// rallycross's seconds. The long sweeps between them are none, and nor is the mouth of the start straight.
export const TAPA_BENDS = [[95, 114, -1], [322, 356, 1], [462, 527, -1], [780, 806, 1], [820, 862, -1], [900, 929, -1], [980, 999, 1], [1173, 1209, 1], [1290, 1313, 1], [1319, 1346, -1], [1394, 1432, -1]];
export const TAPA_RX = rxRules(TX, { lapMin: TAPA_LAP_MIN, fromCorridor: true, bends: TAPA_BENDS, cutFree: 1.5, outRoom: 3, finOutL: 2, finOutR: 2 });
