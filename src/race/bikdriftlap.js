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
import LAP from './bikernieki.json';

export const inLane = ringIndex(DRIFT.lane);
export const LANE_OFF = 8;                 // m off the circuit inside the loop's ground: a lap has turned into it
const CLOSE = 0.5;                         // of the way to the wall that pays: said beside the zone's points

// Gone on along the circuit where the loop turns away from it (Martin, 2 Jan 2027, on the start straight with the drift's lines still across it: "perhaps cancel drift
// earlier, as soon as i have not turned to the dirft bend"). The rules' own other road (bikdriftrun.js, which the server counts by as well) wants to be sure of it, some 25 m past the
// fork. The screen knows it where the grass between the two roads begins, NOSE m along the circuit's lap: who is there on the circuit's side of it and goes the circuit's way, within
// some 13 degrees, has not turned in and no longer can. Whoever slides wide into the loop is turning by then, 20 degrees and more from that way.
const NOSE = 3507, EARLY = 3, LONG = 2, SAME = 0.974;
export function goneOn() {
  const P = LAP.pts, a = Math.floor(NOSE / 2) - 8, b = Math.min(P.length - 2, a + 60);      // (a point every 2 m)
  let far = 0;
  return {
    reset() { far = 0; },
    step(x, z, dx, dz, at) {
      if (!(at.s > FORK && at.s < FORK + 100 && -at.off - DRIFT.edge[at.i][0] > 0.5)) { far = 0; return false; }
      const go = Math.sqrt(dx * dx + dz * dz);
      if (go < 0.01) return false;
      let best = Infinity, i = a;
      for (let k = a; k <= b; k++) { const p = P[k], ex = x - p[0], ez = z - p[1], q = ex * ex + ez * ez; if (q < best) { best = q; i = k; } }
      const tx = P[i + 1][0] - P[i - 1][0], tz = P[i + 1][1] - P[i - 1][1], l = Math.sqrt(tx * tx + tz * tz), m = 2 * i + ((x - P[i][0]) * tx + (z - P[i][1]) * tz) / l;
      far = m > NOSE - EARLY && Math.sqrt(best) < LAP.hw[i] + 1.5 && (dx * tx + dz * tz) / (go * l) > SAME ? far + go : 0;
      return far > LONG;
    },
  };
}

export const createDriftRuns = (o) => runsOn({
  city: 'riga', RULES, mid: DRIFT.mid, cue: 'THE SLIDE BEGINS BY THE SCORE LINE', inLane, otherTurn,
  fork: FORK, sign: null, gateV: 2,
  mouth: 45,                               // the rallycross runs down the loop's last metres on its own way
  near: (v) => (v >= CLOSE ? 'CLOSE' : null),
  past: goneOn, stays: true,
}, o);
