// The cars that stand in Hämeenlinna (src/world/parked.js reads them; a page has its own city's alone, src/start.js): a few in each of the town's car parks
// (tools/fin/cars.py), none on the circuit or by it, those of the places where its car people meet, and the drift cars of the
// drift day in the circuit's paddock (src/world/hml/driftday.js).
import BAYS from '../world/hml/streetcars.json';
import { MEETS } from '../world/hml/meets.js';
import { dayCars } from '../world/hml/driftday.js';
// (the third figure: drawn whole only right beside you, a lap goes by the drift day's paddock)
export const CAR_LISTS = [...MEETS, ['driftday', dayCars(), true]];

export const STREET_CARS = BAYS.map(([x, z, deg], i) => ({ key: `h${i}`, x, z, yaw: (deg * Math.PI) / 180, row: true }));
