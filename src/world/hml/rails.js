// The circuit's rails and walls as they stand (ahvenisto-rails.json, tools/fin/ahvenisto-dress.py), less the pieces across the rallycross's two
// ways off the main straight and back onto it (Martin, 25 Dec 2026: "a hole ... which can be there permanently").
import RAILS from './ahvenisto-rails.json';
import { clearRuns } from './rxground.js';

export default { ...RAILS, runs: clearRuns(RAILS.runs) };
