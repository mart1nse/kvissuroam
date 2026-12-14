// Rapla's SUPERMOTO lap (?rapla=1; Martin, 14 Dec 2026): the gravel loop west of the kart track, closed by a bridge over
// the pit lane and the start straight (src/world/rpl/supermoto.js). Its course is src/race/raplasm.json
// (tools/race/rapla-supermoto.py), its rules the Audru rallycross's (src/race/rxrules.js: the lap from its own line, two
// checkpoints, seconds for the bends cut and for time off the course), and it is Rapla's room's track 'rx' as that is
// Pärnu's. The car is put on the bridge's top, facing along it (the timing line is round the hairpin from there).
import SM from './raplasm.json';
import { rxRules } from './rxrules.js';

// the least lap believed (377 m: 15 s would be 90 km/h all the way round; a quick lap is about twice that)
export const SM_LAP_MIN = 15000;
export const SM_RULES = rxRules(SM, { lapMin: SM_LAP_MIN, spawnAhead: 5 });
