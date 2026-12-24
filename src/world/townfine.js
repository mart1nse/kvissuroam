// What a town drawn whole in Blender's parts (TOWN_GREEN in src/city.js: Pärnu's, Rapla's, Tallinn's and Rõngu's, under ?fin=1) has of its own, for
// the modules they share: the fences (prn/yards.js), the plants (prn/greens.js), the ground's photo (terrain.js).
//  - away(car): the car is off its laps, so the files of the gardens may come (nothing of them is asked for while lapping)
//  - circuit: its laps' box, the middle and half its sides (m): the ground there keeps the photo as it is
//  - baskets: the streets whose lamp posts carry petunias; basketMix: always these colours (MIXES in prn/greens.js), else by the street
//  - cityMap: its fences, hedges, beds and land are the city's own base map's (Tallinn), not measured in a laser flight and read off
//    OpenStreetMap: a line crosses no street, a lawn between blocks of flats is one. Each map square's come with it (tln/greenfile.js)
import { PARNU, TALLINN, HEL, RIGA, RONGU } from '../city.js';
import { greenNear } from './tln/greenfile.js';

export const TOWN = PARNU ? {
  name: 'parnu', away: (car) => car.x > 430, circuit: [7, 215, 420, 480],
  baskets: [[2700, 1930, 3330, 2330], [2560, 2330, 2860, 3200]],      // the old town; Supeluse and the streets down to the beach
} : TALLINN ? {
  name: 'tallinn', away: (car) => greenNear(car.x, car.z), circuit: [0, 0, 1, 1], baskets: [], cityMap: true,
} : HEL ? {
  name: 'helsinki', away: (car) => greenNear(car.x, car.z), circuit: [0, 0, 1, 1], cityMap: true,
  baskets: [[-345, 9640, -270, 9815]], basketMix: 5,                                // the squares west of the Central Station
} : RIGA ? {
  name: 'riga', away: (car) => greenNear(car.x, car.z), circuit: [7609, -1751, 455, 735], baskets: [], cityMap: true,      // (Biķernieki, whose ground is tools/riga/bikernieki/paint.py's)
} : RONGU ? {
  // (at the end of Tartu's map: Tartu's own squares have no such files, so nothing of it is asked for there)
  name: 'rongu', away: (car) => greenNear(car.x, car.z), circuit: [0, 0, 1, 1], baskets: [],
} : {
  name: 'rapla', away: (car) => Math.hypot(car.x - 20, car.z) > 420, circuit: [20, -20, 260, 260],
  baskets: [[-2860, 1700, -2560, 2320]],                              // Tallinna mnt from the church to the central square
};
