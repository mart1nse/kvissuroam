// Rapla's SUPERMOTO lap (?rapla=1; Martin, 14 Dec 2026): the gravel loop west of the kart track, closed by a bridge over
// the pit lane and the start straight (src/world/rpl/supermoto.js). Its course is src/race/raplasm.json
// (tools/race/rapla-supermoto.py), its rules the Audru rallycross's (src/race/rxrules.js: the lap from its own line, two
// checkpoints, seconds for the bends cut and for time off the course), and it is Rapla's room's track 'rx' as that is
// Pärnu's. The car is put on the bridge's top, facing along it (the timing line is round the hairpin from there).
import SM from './raplasm.json';
import { rxRules } from './rxrules.js';

// the least lap believed (377 m: 15 s would be 90 km/h all the way round; a quick lap is about twice that)
export const SM_LAP_MIN = 15000;
// Track limits (Martin 17 Dec 2026: "track limits on all inside korners? and outside a bit more leevay?"): the inside of
// each of the gravel's bends, named here by course point (left 1, right -1), costs the rallycross's seconds (the car's
// middle 1.5 m past the border free, +2 s to 2.5 m, +5 s further, once a bend); the long sweeps between them and the
// bridge's railed bend are none. The tarmac hairpin off the kart track (points 0 to 17) is left free: its inside is the
// kart track's own tarmac. Off the outside, or beside a straight, the car's middle may be 3 m past the border before
// its time off the course counts (1 m before). And the timing line's gantry's right tower stands FIN_OUT_R m past the
// right border (src/world/rpl/supermoto.js): all that passes between its towers is on the course.
// (bend 2 from point 70 since 19 Dec 2026: its inside's approach, cut straight from the first bend's exit, was a free 3 m)
export const SM_BENDS = [[23, 50, 1], [70, 108, 1], [138, 166, -1], [193, 248, 1], [255, 277, -1]];
// the car's middle past a bend's inside before +2 s (all four wheels about 0.2 m over the gravel's edge; 1.5 until 19 Dec
// 2026, Martin: "review potential cutting scenarios and remove them": the inner wheels could run 0.6 m off for nothing)
export const SM_CUT_FREE = 1.1;
// the bridge from about a metre over the ground (deck points 304..369): a car's middle half a metre past its border is
// beside it, on the ground under or round it (nothing on the lap judged heights), and the lap ends there (Martin 19 Dec 2026,
// the same review: beside the bridge the outside's 3 m and 12 s let a car skip its climb and its jump)
export const SM_STRICT = [304, 369, 0.5];
export const SM_FIN_OUT_R = 2;       // 4 at first; 2 since 17 Dec afternoon (Martin: "bring the right post inward ot the blue line")
export const SM_RULES = rxRules(SM, { lapMin: SM_LAP_MIN, spawnAhead: 5, bends: SM_BENDS, cutFree: SM_CUT_FREE, strict: SM_STRICT, strictWhy: 'OFF THE BRIDGE', outRoom: 3, finOutR: SM_FIN_OUT_R });
