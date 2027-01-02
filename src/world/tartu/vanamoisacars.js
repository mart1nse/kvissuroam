// The cars that stand in the grass at the Vanamõisa ringrada: of the years it was raced, outside the Jüriöö S and behind the pits. Cars alone, nobody by them.
// [x, z, yaw (forward = sin yaw, -cos yaw), car, paint]; src/cities/tartu-cars.js has them.
import { VANAMOISA } from '../../city.js';

export const VANAMOISA_CARS = !VANAMOISA ? [] : [
  [7578.9, 3303.0, -1.06, 'volga', '#1b1d22'], [7576.0, 3308.0, -0.97, 'volga', '#7d8f8c'], [7571.9, 3314.6, -1.0, 'raf977', '#a9b7a4'], [7567.0, 3322.2, -0.9, 'volga', '#8a7f6c'],
  [7562.7, 3496.7, 0.42, 'volga', '#5f7486'], [7569.3, 3501.0, 0.5, 'raf977', '#b8a98c'], [7577.2, 3503.8, 0.44, 'volga', '#22252b'],
];
