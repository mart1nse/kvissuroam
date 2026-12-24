// The cars that stand in Riga (src/world/parked.js reads them; a page has its own city's alone, src/start.js): in the kerbside bays, along the centre's kerbs
// and in its car parks (tools/riga/cars.py).
import BAYS from '../world/riga/streetcars.json';

export const STREET_CARS = BAYS.map(([x, z, deg], i) => ({ key: `g${i}`, x, z, yaw: (deg * Math.PI) / 180, row: true }));
