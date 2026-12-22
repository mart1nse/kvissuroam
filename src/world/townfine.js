// What a town drawn whole in Blender's parts (TOWN_FINE in src/city.js: Pärnu's and Rapla's, under ?fin=1) has of its own, for
// the modules they share: the fences (prn/yards.js), the plants (prn/greens.js), the ground's photo (terrain.js).
//  - from: the corner of its land's kinds (greens.bin, tools/tartu/frame.py GREEN), cells of 4 m
//  - away(car): the car is off its laps, so the files of the gardens may come (nothing of them is asked for while lapping)
//  - circuit: its laps' box, the middle and half its sides (m): the ground there keeps the photo as it is
//  - baskets: the streets whose lamp posts carry petunias
import { PARNU } from '../city.js';

export const TOWN = PARNU ? {
  name: 'parnu', from: [560, -2400], away: (car) => car.x > 430, circuit: [7, 215, 420, 480],
  baskets: [[2700, 1930, 3330, 2330], [2560, 2330, 2860, 3200]],      // the old town; Supeluse and the streets down to the beach
} : {
  name: 'rapla', from: [-5280, -160], away: (car) => Math.hypot(car.x - 20, car.z) > 420, circuit: [20, -20, 260, 260],
  baskets: [[-2860, 1700, -2560, 2320]],                              // Tallinna mnt from the church to the central square
};
