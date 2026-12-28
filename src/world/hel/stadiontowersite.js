// The Olympic Stadium's tower in Helsinki with a lift up it for a car, a round deck to drive on and a board to jump off (Martin, 28 Dec 2026, of the best views
// over the city: "yes create a lift there, with jumpg off etc - helsinki stadium i mean."): where each thing stands. Its working is src/world/towerlift.js and towerjump.js,
// the TV tower's in Tallinn; the deck is drawn by tools/hel/blender/stadiontower.py, which asks this file for the rail's line (so nothing but towersite.js is
// imported here): after a change here the recipe runs again.
import { towerSite } from '../towersite.js';

const AT = [-1017.4, 8030.8], TOP = 80.6, OUT = 15;            // the tower's middle; the deck's floor (the map's height: some 71 m over the street); how far out it goes
const TARGET = [-956.1, 7958.0];                               // the pitch's centre spot
const JUMP = Math.atan2(TARGET[1] - AT[1], TARGET[0] - AT[0]);

export const SITE = towerSite({
  at: AT, topY: TOP, out: OUT, inner: 5,
  // the lift on the forecourt before the way in to the track, between the lamps' strip and the stand
  ang: Math.atan2(8058.6 - AT[1], -1006.2 - AT[0]), r: 30,
  // the board straight at the pitch; in by the gate beside the tower one drives back to the lift
  jumpAng: JUMP, jumpHw: 2.6, target: TARGET, targetY: 10.16, openBelow: 9,
  // (the map's own outline of the stadium there: what stands is the recipe's, tools/hel/blender/stadion.py)
  free: [{ x: AT[0], z: AT[1], yaw: 0, hx: 17.5, hz: 17.5 }], boardFree: [19, 7],
  clearR: 20, beam: 0.4,                                       // (the column of light: under this dark sky as bright as Tallinn's it is a sheet of milk)
  words: { lift: 'STADIUM TOWER LIFT', top: 'THE STADIUM TOWER · 71 M UP · JUMP OFF THE BOARD' },
  bestKey: 'kvissuroam.towerJump.helsinki',
});
