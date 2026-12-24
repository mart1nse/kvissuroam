// Where Helsinki's and Vantaa's car people meet, and the cars that stand there (Martin, 24 Dec 2026: "check main car culture underground venues, give more
// detail to them and perhaps add some parking performance cars to these locations", then "research up to 20 ... car culture hot spots and gathering places").
// The dressed places are recipes (tools/hel/blender/cars_*.py), each with its own cars, which it writes into meets.json. Here are the few that have no recipe:
// a fuel station by the airport's road, the taxi ranks at the Central Station and the old cars on the Senate Square.
// [x, z, yaw, model, paint] (yaw: 0 north, clockwise, as everywhere): src/cities/helsinki-cars.js hands them to src/world/parked.js.
import { HEL_PREVIEW } from '../../city.js';
import ROWS from './meets.json';

const N = 0, E = Math.PI / 2, S = Math.PI;

// a row of cars from a to b (m), one every `step`, all with `yaw` (a little crooked, as people park); '' an empty bay
function row(ax, az, bx, bz, step, yaw, cars, crook = 0.03) {
  const L = Math.sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az)), out = [];
  for (let i = 0; i < cars.length; i++) {
    if (!cars[i]) continue;
    const t = ((i + 0.5) * step) / L, [id, paint] = cars[i].split(' '), k = ((i * 7919 + Math.round(ax)) % 13) / 6.5 - 1;
    out.push([+(ax + (bx - ax) * t).toFixed(2), +(az + (bz - az) * t).toFixed(2), +(yaw + k * crook).toFixed(3), id, paint]);
  }
  return out;
}

export const MEETS = !HEL_PREVIEW ? [] : [
  // St1 Ruskeasanta on Tuusulantie: the bays along the forecourt
  ['sr', row(3420.6, -5430.5, 3424.4, -5405, 2.75, -E - 0.14, ['m3 black', 'e30 #1a1b1e', '', 'volvo240 #9aa2aa', 'f31 white', '', 'evo6 #b9bcc0', 'passat grey'])],
  // the taxi ranks on Elielinaukio and before the station's front (24 Dec 2026: "some more details around houses etc near helsinki train station"),
  // where they stand in the city's air photo; the third word: a lamp on the roof (src/world/parked.js)
  ['tx', [
    ...row(-308.7, 9765.2, -308.7, 9793, 5.6, N, ['passat black', 'merce white', '', 'mercglc black', '']),
    ...row(-305.1, 9764.8, -305.1, 9798, 5.75, N, ['merce black', 'mercglc grey', 'passat black', '', '', '']),
    ...row(-301.6, 9764.2, -301.6, 9798, 5.75, N, ['bz4x white', 'merce black', 'passat silver', 'mercglc white', 'rav4 white', 'merce grey']),
    ...row(-297.2, 9760, -297.2, 9800.4, 5.75, N, ['merce black', 'passat black', 'bz4x white', 'merce blue', 'mercglc silver', 'rav4 grey', 'modely red']),
  ], true],
  ['tf', [[-257.4, 9811.4, -0.74, 'merce', 'white'], [-252.9, 9811.6, -0.72, 'rav4', 'silver'], [-246.7, 9811.3, -0.76, 'passat', 'black'], [-241.2, 9811, -0.73, 'mercglc', 'white'], [-237.3, 9811.3, -0.75, 'merce', 'grey']], true],
  // the Senate Square: a few of the parade's old ones before the University
  ['sn', row(324.5, 9930, 324.5, 9968, 5.2, E, ['kupla #86b596', 'amazon #9fb6c4', 'saab96 #4f6b3a', '', 'w123 #23392c', 'datsun100a #d8a13a'])],
  // the places Blender dressed, each with the cars its recipe parks there (tools/hel/blender/cars_*.py write meets.json)
  ...Object.entries(ROWS),
];
