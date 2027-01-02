// What stands beside Biķernieki's tracks as one list: the circuit's plan (tools/riga/bikernieki/plan.py), the rallycross track's
// (tools/riga/bikernieki/rx/plan.py), whose runs are places on the map, not metres along the circuit (a run's fifth figure 1), and the drift course's with the
// corner all three share (tools/riga/bikernieki/drift/plan.py, out of corner.py).
//
// Three disciplines in one place (Martin, 1 and 2 Jan 2027: "the drift track shoudl be open by defaul ... creativity needed on how to and when change the track
// frunitture to be event specific", "you can always remove some props if the other discipline is driven and vice versa, like in ahvenisto"). Most of it stands for all
// of them, where it stands in life. What belongs to one alone is a set, a run's sixth figure, a thing's too; the boxes a car meets of it are in SETS, in no other
// list. Which set a piece is in is said in the plans' tools; when each stands is src/world/riga/bikswitch.js:
//   pit    a timed lap of the circuit: the pit wall goes on past the loop's mouth, belted tyres stand on the lower green
//   rx     the rallycross: the black strapped wall over the start straight, its other piece before the stands' yard, the printed cloths on the walls it turns in between,
//          the smooth black wall round the end of the pit wall with its fence, the loop's wall on over the lawn in the west, a short block by the access road
//   norx   everybody else: the wall from the loop to the pit wall, the west side's wall and long tyres, the crowd's stand, lounge, tents and cloths (the rallycross has lawn there)
//   crowd  the drift, whose crowd stands in the triangle between the loop and the lower green
//   loop   a drift run that has turned into the loop: its outer wall runs on across the start straight, with the row beside the finish
import CIRCUIT from './bikernieki-plan.json';
import RALLY from './bikrx-plan.json';
import DRIFT from './bikdrift-plan.json';

const PLAN = { ...CIRCUIT };
for (const k of ['runs', 'things', 'solids']) PLAN[k] = [...CIRCUIT[k], ...RALLY[k], ...DRIFT[k]];
export const SETS = { rx: [], norx: [], pit: [], crowd: [], loop: [] };
for (const P of [CIRCUIT, RALLY, DRIFT]) for (const k in P.sets || {}) SETS[k].push(...P.sets[k]);
export default PLAN;
