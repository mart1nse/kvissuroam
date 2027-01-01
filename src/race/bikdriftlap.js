// Biķernieki's drift runs on the page (Martin, 1 Jan 2027: "regular circuit track spawn i think works for drift too, with always the drift scorin starting rom the score line. players can
// choose whether to go on a hot lap of go on a drift lap - the drift track shoudl be open by defaul"): src/race/driftlap.js with this course handed over. What a run is
// worth is bikdriftrun.js's; the board and its replays are worker/driftruns.js's and src/net/multiplayer.js's.
//
// Nothing has to be chosen. The course begins where the circuit's spawn stands, 20 m before the score line, and the circuit's own line comes after its end: whoever goes sideways past the
// score line has a run, its box shown by itself, and whoever drives on past the loop has his lap as ever. Turned into the loop, a flying lap ends without a word
// (`inLane`, LANE_OFF, src/race/race.js), and the walls round it are the event's (src/world/riga/bikswitch.js). DRIFT, the button and the garage's card, only has the box up from
// the start and R and H lead back there. On the rallycross's way there is no run.
import { ringIndex } from '../world/ringindex.js';
import { createDriftRuns as runsOn } from './driftlap.js';
import { road as otherTurn, FORK, RULES } from './bikdriftrun.js';
import DRIFT from '../world/riga/bikernieki-drift.json';

export const inLane = ringIndex(DRIFT.lane);
export const LANE_OFF = 8;                 // m off the circuit inside the loop's ground: a lap has turned into it
const CLOSE = 0.5;                         // of the way to the wall that pays: said beside the zone's points

export const createDriftRuns = (o) => runsOn({
  city: 'riga', RULES, mid: DRIFT.mid, cue: 'THE SLIDE BEGINS BY THE SCORE LINE', inLane, otherTurn,
  fork: FORK, sign: null, gateV: 2,
  mouth: 45,                               // the rallycross runs down the loop's last metres on its own way
  near: (v) => (v >= CLOSE ? 'CLOSE' : null),
}, o);
