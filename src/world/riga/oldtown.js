// The lanes of Riga's Old Town as tools/riga/oldtown.py dresses them: src/world/lanes.js with Riga's own list.
import PLAN from './oldtown.json';
import { lanesPlan } from '../lanes.js';

lanesPlan(PLAN);
export { createLanes as createOldTown } from '../lanes.js';
