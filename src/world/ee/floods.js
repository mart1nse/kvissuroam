// Which landmarks of Estonia's four cities stand lit from below at dusk (Martin, 26 Dec 2026, "5(all)"), measured on the roofs as the game has them (a house's middle, half its length and
// half its width in metres, the way it lies in degrees) or on a landmark's own recipe. The colours are what such lamps are: old white-gold on stone and plaster, paler on white walls, a green
// white on copper; calmer than Riga's, for a pink evening. How it is drawn: src/floodlight.js.
import { CITY } from '../../city.js';

const GOLD = '#ffb765', SAND = '#ffcf94', PALE = '#ffe9cb', GREEN = '#cfeee0', COOL = '#c9dcff', ROSE = '#ff9fbc';
// a house: lamps along its foot (g), what of it is lit up to `top`
const house = (x, z, half, wide, deg, g, top, more) => {
  const a = deg * Math.PI / 180, l = Math.max(0, half - wide * 0.7), dx = Math.cos(a) * l, dz = Math.sin(a) * l;
  return { a: [x - dx, z - dz], b: [x + dx, z + dz], r: wide * 1.28 + 1.5, y: [g + 0.4, top], feet: [g], fall: 8.5, low: GOLD, high: SAND, k: 1.4, ...more };
};
// a tower: rows of lamps at the heights `feet`, light in the air round it
const tower = (x, z, r, feet, top, more) => ({ a: [x, z], r, y: [feet[0] + 0.5, top], feet, fall: 13, low: GOLD, high: SAND, k: 2.3, halo: 0.35, ...more });

const TARTU = [
  house(1385, 2861, 20, 11.8, 64, 6.5, 26, { high: PALE }),                                          // the Town Hall and its little tower
  tower(1385, 2861, 5, [26], 46, { k: 2 }),
  house(1277, 2568, 31, 8.6, -17, 4.6, 34),                                                          // St John's, brick, and its tower
  tower(1258, 2573.5, 8, [4.6, 33], 72, { high: GREEN }),
  house(1270.9, 2746, 35, 14, 81, 7.8, 31, { low: SAND, high: PALE, k: 1.2 }),                         // the University's main building
  house(989.5, 2849, 46, 16, 2, 32, 60, { feet: [31.5, 45], fall: 10, k: 1.6 }),                       // the cathedral's ruins on the hill
  house(1293, 2997.6, 19, 8, -4, 31.7, 52, { low: SAND, high: PALE, k: 1.1 }),                         // the old Observatory
  house(1108.3, 3286.7, 28, 12.8, 60, 32.3, 58, { feet: [32, 44], k: 1.5 }),                           // St Mary's
  house(1172, 4047.5, 25, 19, 46, 24.6, 52, { feet: [24, 37], fall: 10 }),                             // St Paul's, red brick
  house(1469.6, 2569.5, 23, 11.2, -12, 1.2, 40, { low: SAND, high: PALE, k: 1.2 }),                     // the Dormition cathedral
  { a: [1592.6, 2778.8], b: [1644.5, 2752.7], r: 5, y: [3.4, 15], feet: [2.8], fall: 9, low: PALE, high: ROSE, k: 1.5, halo: 0 },      // the arched footbridge
  { a: [1466.5, 2319.6], b: [1504.8, 2240.5], r: 10, y: [2.6, 17], feet: [2.6], fall: 9, low: PALE, high: ROSE, k: 1.4, halo: 0 },     // the Freedom Bridge's arches
];
const TALLINN = [
  house(-6042.6, 3112.2, 20, 16, -28, 44, 74, { feet: [43.5, 60], low: SAND, high: PALE }),             // the Nevsky cathedral and its domes
  tower(-6044.3, 3112, 9, [68], 104, { high: PALE, k: 1.8 }),
  tower(-6181.8, 3179.9, 9, [41.9, 62], 92, { fall: 15 }),                                            // Tall Hermann
  house(-6061.7, 2965.6, 27, 16, 1, 46.9, 74, { feet: [46.5, 60], low: SAND, high: PALE }),              // the Dome church
  tower(-6079.4, 2964.1, 8, [70], 118, { high: GREEN }),
  house(-5854.6, 3092.9, 32, 8.6, 8, 23.2, 60, { feet: [22.6, 38] }),                                  // St Nicholas'
  tower(-5873.5, 3091, 9, [23, 62, 88], 132, { fall: 16, high: GREEN }),
  house(-5566, 2486, 26, 12, 8, 16, 52, { feet: [15.6, 32] }),                                         // St Olaf's, and the tallest spire of all
  tower(-5591, 2484.6, 11, [16, 60, 98], 178, { fall: 19, high: GREEN, k: 2.6, halo: 0.45 }),
  house(-5706.8, 2968.8, 21.6, 9.4, 16, 14.6, 42, { low: SAND, high: PALE }),                            // the Town Hall
  tower(-5690, 2972, 6, [34], 84, { high: PALE, k: 1.8 }),
  tower(-5933.8, 3227.6, 11, [33.9, 52], 74, { low: SAND, high: SAND, k: 1.7 }),                         // Kiek in de Kök
  house(-5706.5, 3337.5, 18.6, 8.3, 6, 17.5, 42, { low: SAND, high: PALE, k: 1.2 }),                     // St John's on Freedom Square
  tower(-5721.8, 3332.3, 6, [17.5, 42], 68, { high: PALE, k: 1.6 }),
  house(-6051.8, 3532.5, 26, 19, -20, 28.8, 58, { feet: [28.4, 44] }),                                 // St Charles' and its two towers
  tower(-6077.6, 3535.6, 14, [54], 82, { k: 1.7 }),
  house(-5477.1, 2349.6, 17, 14, -22, 12, 38, { k: 1.2 }),                                            // Fat Margaret
  house(-3117.5, 2771.5, 25.7, 11.3, -72, 12.1, 30, { low: ROSE, high: PALE, k: 1.1 }),                   // Kadriorg palace
  // the old town's wall by its towers, along the park and at the Viru gate
  ...[[-5882.5, 2721, 8, 34, 50], [-5872.1, 2640.2, 8, 34, 49], [-5830.7, 2575.9, 7, 32, 52], [-5742.2, 2536.4, 7, 27, 51], [-5705.9, 2499.7, 7, 25, 49], [-5634.1, 2418.9, 7, 18, 51],
    [-5452.7, 2913.2, 6, 10, 38], [-5958.1, 3175.6, 9, 38, 66]].map(([x, z, r, g, top]) => tower(x, z, r, [g], top, { k: 1.5, halo: 0.2 })),
];
const PARNU = [
  house(2645, 2233, 9, 7.6, 40, 0.6, 14, { low: SAND, high: PALE, k: 1.3 }),                             // Tallinn Gate
  tower(3108.9, 2069, 7, [2.2], 24, { low: SAND, high: PALE, fall: 9, k: 1.4, halo: 0.2 }),               // the Red Tower
  house(2817, 2049.3, 13, 8, -5, 2.9, 30, { low: SAND, high: PALE, k: 1.2 }),                            // St Catherine's green domes
  tower(2808.7, 2049.9, 5, [18], 38, { high: GREEN, k: 1.6 }),
  house(2952, 2214, 18, 12, -5, 2.1, 30, { k: 1.3 }),                                                  // St Elisabeth's
  tower(2937.4, 2211.3, 5, [2.1, 17], 42, { high: PALE, k: 1.8 }),
  house(2727, 3098, 17, 12, -40, 2.4, 22, { low: SAND, high: PALE, k: 1.1 }),                            // the Mud Baths round their dome
  house(2747, 2048.5, 33, 23, 72, 4.6, 32, { low: COOL, high: PALE, k: 0.8 }),                           // Endla's glass
  house(2937.1, 1813.9, 36, 21, 2, 3.1, 28, { low: COOL, high: PALE, k: 0.8 }),                          // the Concert Hall
];
const RAPLA = [
  house(-2766, 1752, 24, 11, 1.4, 63, 80, { low: SAND, high: PALE, k: 1.3 }),                            // the church of Mary Magdalene and its two towers
  tower(-2747.2, 1759.9, 5.5, [63.4, 80], 108, { high: PALE, k: 1.9 }),
  tower(-2747.2, 1744.1, 5.5, [63.4, 80], 108, { high: PALE, k: 1.9 }),
];
export const FLOODS_EE = { tartu: TARTU, tallinn: TALLINN, parnu: PARNU, rapla: RAPLA }[CITY] || [];
