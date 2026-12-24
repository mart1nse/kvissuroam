// Where Helsinki's and Vantaa's car people meet, and the cars that stand there (Martin, 24 Dec 2026: "check main car culture underground venues, give more
// detail to them and perhaps add some parking performance cars to these locations"). The places are the public ones: Heureka's car park, where Vantaa
// Cruising gathers on the third Friday of a month; Malmi's old airfield, where Helsinki Cruising Night sets off; the Market Square, where it ends; the Senate
// Square of the classic car parade; and two all-night fuel stations by Ring III. The bays are the ones in the city's air photo.
// [x, z, yaw, model, paint] (yaw: 0 north, clockwise, as everywhere): src/cities/helsinki-cars.js hands them to src/world/parked.js.
import { HEL_PREVIEW } from '../../city.js';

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
  // the Market Square's car park: two rows, noses out to the aisle
  ['mk', [
    ...row(545, 10145, 583, 10145, 2.55, S, ['m3 silver', 'w201 black', '', 'f31 cyan', 'gt3rs shark', '', 'passat white', 'audi200 silver', 'm3 black', '', 'rav4 white', 'w201 bmwred', 'mazda6 grey', '']),
    ...row(545, 10157.3, 583, 10157.3, 2.55, N, ['passat black', '', 'w201 silver', 'm3 white', 'mazda6 white', '', 'f31 black', 'gt3rs guards', '', 'rav4 silver', 'audi200 black', '', 'm3 bmwred', 'passat grey']),
  ]],
  // Heureka's: the long row by the railway and the one across from it
  ['hk', [
    ...row(5796.6, -3121, 5757.2, -2974, 2.7, 1.309, ['passat silver', 'm3 white', 'm3 black', 'w201 silver', '', 'gt3rs python', 'cgt silver', '', 'f31 cyan', 'm3 bmwred', 'w201 black', 'audi200 silver', '', '', 'rav4 white', 'mazda6 red', '', 'w201 bmwred',
      'm3 silver', 'f31 white', '', 'gt3rs guards', 'm3 blue', '', 'passat black', '', 'rav4 grey', 'mazda6 silver', '', 'passat white', '', '', 'rav4 black', 'mazda6 white']),
    ...row(5807.6, -3092, 5779, -2985, 2.7, 1.309 + S, ['m3 silver', '', 'w201 black', 'w201 white', 'f31 black', '', 'm3 cyan', 'audi200 black', '', 'gt3rs shark', '', 'mazda6 blue', 'passat grey', '', 'rav4 white', '', '', 'mazda6 black', 'passat silver', '', 'rav4 blue']),
  ]],
  // Malmi: two lines along the old runway, noses to the middle, before they set off
  ['ml', [
    ...row(5682.5, 560, 5668.3, 670, 9, E + 0.35, ['w201 silver', 'm3 black', 'audi200 silver', 'w201 bmwred', 'm3 white', 'f31 cyan', 'cgt black', 'gt3rs python', 'w201 black', 'm3 blue', 'audi200 black'], 0.05),
    ...row(5700.5, 566, 5686.3, 676, 9, -E - 0.1, ['m3 bmwred', 'w201 white', 'gt3rs guards', 'w201 blue', 'm3 silver', 'audi200 silver', 'f31 black', 'm3 cyan', 'w201 silver', 'gt3rs shark'], 0.05),
  ]],
  // St1 Ruskeasanta on Tuusulantie and Neste by Ring III: the bays along the forecourt
  ['sr', row(3420.6, -5430.5, 3424.4, -5405, 2.75, -E - 0.14, ['m3 black', 'w201 silver', '', 'gt3rs shark', 'f31 white', '', 'm3 bmwred', 'passat grey'])],
  ['nk', row(3246.4, -3241, 3245.6, -3192, 2.7, -E, ['passat white', '', 'm3 silver', 'w201 black', 'm3 white', '', 'audi200 silver', 'rav4 grey', '', 'f31 cyan', 'mazda6 white', '', 'gt3rs guards', 'mazda6 black', '', 'passat silver', 'rav4 white', 'passat blue'])],
  // the Senate Square: a few of the parade's old ones before the University
  ['sn', row(324.5, 9930, 324.5, 9968, 5.2, E, ['w201 silver', 'audi200 silver', 'w201 black', '', 'w201 bmwred', 'w201 white'])],
];
