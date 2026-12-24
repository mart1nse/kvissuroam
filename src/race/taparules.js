// Tapa's autocross lap (Tallinn's page with Tapa joined to its map, src/city.js TAPA; Martin 23 Dec 2026: "you will create a timed lap on the
// autocross tracks ... our aim would be to recreate the 2023 autokross tapa etapp track, its layout"): the big outer ring of
// clay, 1,415 m clockwise, its course src/race/tapacross.json (tools/tapa/cross/), its rules the Audru rallycross's
// (src/race/rxrules.js: the lap from its own line, two checkpoints), but judged by the wheels (src/race/rxwheels.js; Martin 24
// Dec 2026: "implement track limits (4 wheels over edge + 50cm). also add the gates and reverse blocks and the usual shebang").
// It is Tallinn's room's track 'rx', as that is Pärnu's and Rapla's. A car starts from the start straight, as the heats did,
// joins the ring some 100 m before the line and is timed from there on.
import TX from './tapacross.json';
import { rxRules } from './rxrules.js';

// the least lap believed (1,415 m: 121 km/h all the way round; a quick lap is about 65 s)
export const TAPA_LAP_MIN = 42000;
// the inside of each bend by course point (left 1, right -1), read off the course's own line: 5 s out there end the lap, 12
// anywhere else. The long sweeps between them are none, and nor is the mouth of the start straight.
export const TAPA_BENDS = [[95, 114, -1], [322, 356, 1], [462, 527, -1], [780, 806, 1], [820, 862, -1], [900, 929, -1], [980, 999, 1], [1173, 1209, 1], [1290, 1313, 1], [1319, 1346, -1], [1394, 1432, -1]];
export const TAPA_RX = rxRules(TX, { lapMin: TAPA_LAP_MIN, fromCorridor: true, bends: TAPA_BENDS, wheels: { free: 0.5, step: 1 }, finOutL: 2, finOutR: 2 });
