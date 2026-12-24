// Where Riga's car people meet, and the cars that stand there (Martin, 24 Dec 2026: "Oh and car underground culture hotspots too"), as Helsinki's
// (src/world/hel/meets.js). Each place is a recipe, tools/riga/blender/cars_*.py, which writes the cars it parks into meets.json;
// src/cities/riga-cars.js hands them to src/world/parked.js: [x, z, yaw, model, paint, lift] (yaw: 0 north, clockwise, as everywhere).
import ROWS from './meets.json';

export const MEETS = [
  // before the congress house by Kalpaka bulvaris: the old cars' parade shows itself there in the summer. The boulevard's own kerb has trees and no bays, so
  // they stand on the paved square, in a row along the lane that comes in from Valdemara iela; no recipe, nothing else is put there
  ['kongress', [[532.20, -399.40, 0.494, 'volga', '#111214'], [535.10, -397.72, 0.503, 'amazon', '#9fb6c4'], [538.00, -396.05, 0.512, 'w123', '#d8c59c'], [543.80, -392.70, 0.531, 'kupla', '#a9c9b8'],
    [546.71, -391.02, 0.540, 'saab96', '#c8503c'], [549.61, -389.35, 0.549, 'lada', '#d9b23c'], [552.51, -387.67, 0.499, 'datsun100a', '#7fb3a6']]],
  ...Object.entries(ROWS),
];

// what stands among the street cars, one in eleven: the city's own old cars, and quick ones ('model paint')
export const LEGENDS = ['lada #c9b48a', 'w201 silver', 'volga #111214', 'e30 ~b9bdc1', 'raf2203 #e9e3d0', 'audi200 silver', 'm3 white', 'lada #a8201a', 'evo6 ~b9bcc0', 'raf977 #a8322a', 'w123 #d8c59c', 'volvo240 #14233f',
  'lada #6f93ad', 'impreza blue', 'volga #b9d3c4', 'e30 #1a1b1e', 'raf2203 #d9ad35', 'gt3rs shark', 'r32 ~3a3e44', 'lada #eeeae0', 'w201 black', 'volvo240 ~9aa2aa', 'raf977 #3f6f9e', 'delta #b80f14', 'saab900 #0b0c0e', 'w123 #23392c',
  'volga #eceae2', 'm3 blue', 'escort2 #eeeeea', 'kupla #7fa6c2'];
