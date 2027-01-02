// A judged run of Ahvenisto's drift layout (Martin, 25 Dec 2026: "add clipping zones and test driving thorugh it and the best
// scoring system you can do. review other games etc").
//
// Two scores, both worked out from the drive alone: the samples a replay keeps (src/race/replay.js: the car's place and heading
// ten times a second). The page counts them as they are written down and the server counts them again from the drive it is sent
// (worker/index.js takeRun), with this same file.
//
// POINTS, the score of the board (Martin, the same day, told that the real event is judged out of 100: "Perhaps still keep the
// scoring of points w multipliers etc and keep top score with this approach. And add on the side the judges score as additional
// info"). As the games have it and as KART's here (driftscore.js): every metre driven sideways the right way, by its angle and
// its speed, times the combo. The combo starts at 1, grows while the slide goes on and with every zone filled, and lives through a
// change of side. A clipping zone is worth its own points by how much of it was filled, half again from PERFECT on, times the
// combo; so is a quick change of side.
// They are at stake while the combo lives (Martin, the same night: "get it more like the most popular drift games, socring and limitds and
// run over wise", then "perhaps you lose the points not banked when you crash, spin or go more than 1m over the white lines with the closest
// part of the car to the white line"): a car that goes straight for the seconds a combo lives banks them, and so does the finish. A crash (HIT),
// a spin or the whole car over OVER m past the road's painted edge loses what is not banked; two wheels 1 m over the edge cost a step of the
// combo, and a brush of a wall nothing.
//
// JUDGES, out of 100, beside it: as the real thing is judged there (Drift Masters 2026: the round's qualifying briefing and the
// judging rules; Formula Drift 2026 fills its zones by telemetry the same way).
//   LINE 60   the nine clipping zones, in the order they are driven. An outside zone (1, 3, 5, 6, 8; 8 points each) is filled
//             by the rear wheel on the slide's outside: each half metre of the zone's length counts by how near the wheel
//             came to the painted box there, all of it inside the box, nothing REACH m short of it. An inside zone (2, 4, 7, 9;
//             5 points each) by how near the front inside wheel came to the white square. Only while the car slides the zone's way.
//   ANGLE 20  the slide's angle over every metre between the zones, all of it from FULL degrees, the two changes of side left out.
//   STYLE 20  the start of the slide 5 (sideways by the cone, then quickly to an angle), the flow 10 (each change of side by how
//             quick it is, 3 and 3, and 4 for a slide held steady), the speed 5.
//   Off it    1 each time the slide goes away where there should be one, 1 each time two wheels leave the road and 1 more for the whole car, 2 for
//             a crash, 5 for a spin.
//
// The run ends at the circuit's start and finish line, under its gantry (Martin, 26 Dec 2026: "Perhaps make the drift scoring end at the start finish
// line?"), 81 m on from the event's own finish. Down that straight every metre sideways still counts, to either side, and what is at stake is safe at the
// line. The judges' marks end where the event's do, over the top of the loop: nobody is asked for a slide on a straight.
//
// Nothing of that ends the run ("run is not canceled when you go off the track or spin or stop"): it goes on to the finish, and only one
// driven to its finish is for the board. A car that has turned off onto another road (on along the circuit where the loop leaves it, or onto the
// rallycross's gravel: ahvturns.js) or left the course for good (LEFT m from it for some seconds) is on no run any more, and hears no word of
// it: what it had is worth nothing. Metres and zones count once, on the way ahead: turning back earns nothing.
//
// A car with thrusters may use them on its run (Martin, 27 Dec 2026: "open up tesla for ahvenisto drifting"), and earns nothing by it: while the
// nozzles blow (gas; THRUST in the drive's own flags) it counts as driving straight, for points, zones and judges alike. A spin, a crash
// and the road's edge are read as ever.
//
// A run begins by itself: a car that is sideways the right way at the cone by the first bend (the painted lines there are the
// event's own) is on one, and one that only comes through on a timed lap never hears of it. The lap knows nothing of a run,
// nor a run of the lap: neither touches the other's clock, limits or marks.
// (The judge itself, for any course, is src/race/driftrun.js.)
import DRIFT from '../world/hml/ahvenisto-drift.json';
import { driftCourse } from './driftrun.js';
import { otherTurn } from './ahvturns.js';
import { RUN_TOP, RUN_LEAST } from './driftruns.js';
export { RUN_TOP, RUN_LEAST, fmtRun } from './driftruns.js';
export { MAX_S, BLOWS, HOME, LINE_MAX, ANGLE_MAX, STYLE_MAX, SIDE, LOST, HIT, RUN_COMBO, PERFECT, ZONE_OUT, ZONE_IN, SWITCH } from './driftrun.js';

export const RUN_V = 8;                                   // the rules' number: the server counts its kept runs again when it changes

// (once round, and some metres past the line, where the course begins again: a place there is its beginning's, the first of two alike is taken)
const PAST_LINE = 6;
const [B1, B3, B5, B6, B8] = DRIFT.boxes, [Q2, Q4, Q7, Q9] = DRIFT.squares;
const C = driftCourse({
  mid: [...DRIFT.mid, ...DRIFT.mid.slice(0, PAST_LINE)], edge: [...DRIFT.edge, ...DRIFT.home, ...DRIFT.edge.slice(0, PAST_LINE)],
  marks: DRIFT.marks, back: 36, road: otherTurn,          // (marks: where the slide is to begin, where it must have, the event's finish, the line)
  zones: ({ zone, square }) => [zone(1, true, 1, B1), square(Q2, 1), zone(3, true, 1, B3), square(Q4, 1), zone(5, true, 1, B5), zone(6, true, -1, B6), square(Q7, -1), zone(8, true, 1, B8), square(Q9, 1)],
  legs: (Z, [, b, top]) => [[b, Z[4].s1 + 1, 1], [Z[5].s0 - 1, Z[6].s1 + 1, -1], [Z[7].s0 - 1, top, 1]],
});
export const { ZONES, LEGS, GATE, FINISH, onCourse, wayAt, driftJudge, runOf, runTrail } = C;
// what the board's server goes by (worker/driftruns.js)
export const RULES = { ...C, RUN_V, RUN_TOP, RUN_LEAST, track: 'driftrun' };
