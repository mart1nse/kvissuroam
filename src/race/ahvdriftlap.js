// Ahvenisto's drift runs on the page, by the code every drift course has (src/race/driftlap.js; Martin, 25 Dec 2026: "so that both drift and track are dirvable at the same time. add clipping
// zones and ... the best scoring system you can do"): when a run begins and ends, what the screen shows of it, its lights on the road.
// What it is worth is src/race/ahvdriftrun.js's; the board and its replays are worker/driftruns.js's and src/net/multiplayer.js's.
//
// The timed lap and the drift layout share the main straight and the way down to the loop, so nothing has to be chosen: every car that comes
// past the gate is written down, ten times a second, and becomes a run once it is sideways by the cone. Its box then stands beside the
// running lap's clock (Martin, that evening: "drift score can essentially always start even on a timed regular circuit lap and if you dont turn
// onto the drift part that leaves the main road, you just leave the drift scoring part and overlays. vice versa also when you turn
// onto the drift corner, then your lap time stops"; 26 Dec: "if i open the drift start scoring line, then drift score is shown in addition to
// the timer") and stays there, sliding or not, until the road parts: round the loop the lap ends without a word (src/race/ahvdrift.js)
// and the box has the place to itself; on along the circuit, or onto the rallycross's gravel, the run is over, the box goes without a
// word and nothing of it is kept (src/race/ahvturns.js). What the slide costs the lap are its own track limits' seconds. On a lap of the rallycross
// and in an online race there is no run. From the DRIFT button (or H after it), and round after round, the box stands there from the start.
// That button puts the car on the grid before the line (he, 26 Dec: "add new spawn places for drift (before the gantry)"), so the laps' clocks
// begin beside its box as for anybody; but it was the run that was asked for (`asked`), so its edges glow instead of the circuit's until the road parts.
//
// Its walls give a little (`world.softWalls`, src/cars/softwall.js; Martin, the same day: "so there is less of a sudden impact when
// clipping the rear in the outside barrier ... so you can just get away with a few brushes there") by the course while no timed lap
// runs: a lap's walls and rails are as hard as they were, the circuit's and the rallycross's alike. On the run that was asked for they give
// beside the lap's clock too, but only sideways, and the first that does ends that lap without a word: no lap is ever driven against a soft wall.
// And on a lap that has plainly become a run (30 Dec 2026; he, of the flick down from the first bend: "when I go into the wall slightly with the rear when
// drifting it wants to bog down into the wall": the lap's clock was on beside his slide, and that wall takes the speed of whoever leans on it, 85 km/h to 47 in a
// second): DRIFTED s sideways since the first bend, and AT_ANGLE degrees now. The wall that gives ends that lap too, without a word. They stay soft for
// FLICK s after the slide, as the tail comes round from one side to the other.
//
// The box is the drift pill of KART and Vantaa's kart track (src/race/drifthud.js: the points, the combo and its line, the angle, the
// points at stake at the bottom, the light under the car, the marks that fly up, the soft sounds) with the nine zones under it, each
// filling as it was filled, and the judges' score beside them in small. The nine zones' own ground is lit (src/race/driftzonelights.js), and the course's
// edges glow (Martin, 26 Dec 2026: "perhaps show the halo edges for drift track too"; src/world/hml/drifthalo.js): round the loop as long as no lap
// has gone another way, a lap still on its way to the fork among them, and all round, in the circuit's place, once a run has the track to itself or a car
// with no lap on has turned into the loop. The rallycross's are out for as long as somebody drifts (`drifting`; he, that evening, of one that ran across the
// loop: "when drift is ongoin, perhaps do not show the rallycross edge halos? show drift course ones instead").
import { createDriftRuns as runsOn } from './driftlap.js';
import { otherTurn } from './ahvturns.js';
import { inLane } from './ahvdrift.js';
import { RULES } from './ahvdriftrun.js';
import DRIFT from '../world/hml/ahvenisto-drift.json';

// where the DRIFT button puts the car: in the middle of the grid, 20 m before the line and its gantry, where he stood in his picture (in the event's
// start boxes just past the line until then): straight back along the course's middle, which begins 2 m before the line
const BACK = 22, [FROM, TO] = [DRIFT.mid[1], DRIFT.mid[16]], WAY = Math.hypot(TO[0] - FROM[0], TO[1] - FROM[1]);
export const DRIFT_SPAWN = { x: FROM[0] - (TO[0] - FROM[0]) / WAY * BACK, z: FROM[1] - (TO[1] - FROM[1]) / WAY * BACK, yaw: Math.atan2(TO[0] - FROM[0], -(TO[1] - FROM[1])) };

export const createDriftRuns = (o) => runsOn({
  city: 'hameenlinna', RULES, mid: DRIFT.mid, cue: 'THE SLIDE BEGINS BY THE CONE', inLane, otherTurn,
  fork: 625,                              // m along the course: a lap past it has gone on along the circuit
  sign: [290, 580],                       // from the first bend's end to just before the roads part
}, o);
