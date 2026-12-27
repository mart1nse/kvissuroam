// What stands beside both of Biķernieki's tracks as one list: the circuit's plan (tools/riga/bikernieki/plan.py) and the rallycross track's
// (tools/riga/bikernieki/rx/plan.py), whose runs are places on the map, not metres along the circuit (a run's fifth figure 1).
import CIRCUIT from './bikernieki-plan.json';
import RALLY from './bikrx-plan.json';

const PLAN = { ...CIRCUIT };
for (const k of ['runs', 'things', 'solids']) PLAN[k] = [...CIRCUIT[k], ...RALLY[k]];
export default PLAN;
