// The cars that stand in Hämeenlinna (src/world/parked.js reads them; a page has its own city's alone, src/start.js): a few in each of the town's car parks
// (tools/fin/cars.py), none on the circuit or by it, and those of the places where its car people meet.
import BAYS from '../world/hml/streetcars.json';
export { MEETS as CAR_LISTS } from '../world/hml/meets.js';

export const STREET_CARS = BAYS.map(([x, z, deg], i) => ({ key: `h${i}`, x, z, yaw: (deg * Math.PI) / 180, row: true }));
