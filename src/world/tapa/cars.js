// The cars that stand in Tapa: where the summer flight's photo has them (kaart.maaamet.ee, 0.1 m a pixel), the makes and colours made up.
// [x, z, yaw (forward = sin yaw, -cos yaw), car, paint]; a page with the town alone has them (src/cities/tallinn-cars.js).
import { TAPA } from '../../city.js';

const E = 1.47, N = -0.14, P = Math.PI;       // (across the shop hall's car park; across Valve; and the other way round)
export const TAPA_CARS = !TAPA ? [] : [
  // the bays on Valve, before the flats and the station
  [15587.2, 2406.4, N, 'rav4', 'white'], [15592.2, 2405.2, N, 'passat', 'silver'], [15594.6, 2404.6, N, 'mazda6', 'red'], [15601.6, 2403.8, N + P, 'passat', 'grey'], [15609.6, 2402, N, 'mazda6', 'blue'],
  [15614.6, 2401.2, N, 'passat', 'blue'], [15622.2, 2400.2, N + P, 'mazda6', 'black'], [15627.4, 2399.4, N, 'passat', 'white'], [15632, 2398.8, N, 'rav4', 'white'], [15640.6, 2397, N, 'accord', 'silver'],
  [15645.4, 2396, N, 'passat', 'white'], [15651, 2395, N + P, 'mazda6', 'silver'], [15698.8, 2347, 3.0, 'passat', 'black'], [15702.4, 2352.2, 0.1, 'rav4', 'grey'],
  // the new shop hall
  [15922.4, 2500.6, E, 'passat', 'blue'], [15923.8, 2508.4, E + P, 'rav4', 'black'], [15925.2, 2514.2, E, 'mazda6', 'grey'], [15926.4, 2519.8, E, 'passat', 'white'], [15915.6, 2525.4, E + P, 'mazda6', 'red'], [15916.4, 2531.2, E, 'accord', 'black'],
  [15934.2, 2492, E + P, 'passat', 'silver'], [15995.6, 2527, 1.67, 'rav4', 'blue'],
  // the old one on the square: both sides of its car park and before its door
  [15770.6, 2538.2, 1.5, 'passat', 'black'], [15771.8, 2546.2, 1.5, 'mazda6', 'silver'], [15772.6, 2551, 1.5 + P, 'rav4', 'white'], [15783, 2536.2, 1.5, 'passat', 'grey'], [15786.4, 2550.8, 1.5, 'mazda6', 'red'], [15777.4, 2573, 1.5, 'accord', 'black'],
  [15747.8, 2599.4, 0.2, 'mazda6', 'black'], [15758.6, 2597, 0.2 + P, 'passat', 'blue'], [15772, 2594.4, 0.2, 'passat', 'silver'], [15782.6, 2592.4, 0.2, 'rav4', 'black'], [15760.6, 2609, 0.2, 'mazda6', 'white'], [15767, 2608.2, 0.2 + P, 'passat', 'white'], [15779.6, 2607, 0.2, 'rav4', 'white'],
  // by the culture house, the yard on the square, the shop on Paide maantee
  [15634.4, 2919.6, 2.6, 'passat', 'black'], [15638.6, 2916.6, 2.6 + P, 'mazda6', 'grey'], [15633.2, 2938, 2.5, 'rav4', 'white'], [15731.4, 2700.6, 2.8, 'passat', 'silver'], [15734, 2689, 2.7, 'mazda6', 'black'],
  [16014.6, 3145.4, 2.5, 'mazda6', 'silver'], [16017.6, 3173.6, 0.55, 'passat', 'white'], [16023.4, 3180.6, 0.55 + P, 'rav4', 'silver'], [16027.4, 3184.2, 0.55, 'mazda6', 'blue'], [16034.4, 3138.8, 1.2, 'passat', 'black'],
];
