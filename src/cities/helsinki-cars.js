// The cars that stand in Helsinki (src/world/parked.js reads them; a page has its own city's alone, src/start.js): the ones in the kerbside bays
// (tools/hel/cars.py) and those of the places where car people meet.
import BAYS from '../world/hel/streetcars.json';
export { MEETS as CAR_LISTS } from '../world/hel/meets.js';

export const STREET_CARS = BAYS.map(([x, z, deg], i) => ({ key: `h${i}`, x, z, yaw: (deg * Math.PI) / 180, row: true }));
