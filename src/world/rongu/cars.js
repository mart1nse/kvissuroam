// The cars that stand in Rõngu: where the summer flight's photo has them (tools/attach, 0.31 m a pixel), the makes and colours made up.
// [x, z, yaw (forward = sin yaw, -cos yaw), car, paint]; a page with the town alone has them (src/cities/tartu-cars.js).
import { RONGU } from '../../city.js';

const A = 2.26, B = 0.69;                     // (the works' car park: its two ways to stand)
export const RONGU_CARS = !RONGU ? [] : [
  // the works' car park by the Viljandi road (thirteen of the photo's twenty-one: each is a whole model)
  [-8631.3, 14150.1, A, 'passat', 'grey'], [-8638.9, 14159.4, A, 'mazda6', 'silver'],
  [-8623.9, 14161.5, A + Math.PI, 'passat', 'bronze'], [-8627, 14165.3, A, 'passat', 'white'],
  [-8611.5, 14146.3, A, 'accord', 'silver'], [-8609.0, 14161.3, A, 'mazda6', 'white'], [-8618.1, 14172.9, A, 'passat', 'white'],
  [-8606.8, 14138.2, B, 'passat', 'blue'], [-8585.5, 14154.9, B, 'rav4', 'white'], [-8579.8, 14159.5, B, 'passat', 'red'], [-8577.9, 14161.0, B, 'mazda6', 'black'],
  [-8596.6, 14161.3, B, 'mazda6', 'grey'], [-8586.9, 14168.9, B, 'rav4', 'blue'],
  // the school's row
  [-8461, 13481.4, 0, 'passat', 'silver'], [-8466.4, 13486.4, 0, 'rav4', 'grey'], [-8435, 13479.4, 0, 'mazda6', 'white'], [-8430.8, 13479.4, Math.PI, 'passat', 'white'], [-8424, 13479.4, 0, 'accord', 'black'],
  // the middle of the town, the pub, the bakery's yard, the Coop
  [-8367.4, 14243.7, -1.29, 'passat', 'white'], [-8392.5, 14267.3, 1.85, 'mazda6', 'black'], [-8394.6, 14275.5, 1.85, 'rav4', 'blue'], [-8314, 14257.2, 1.5, 'rav4', 'grey'], [-8302, 14240, 1.9, 'mazda6', 'silver'],
  [-8387.6, 14297.6, 0, 'mazda6', 'grey'], [-8382.4, 14298, Math.PI, 'rav4', 'white'], [-8364.6, 14304, 0.35, 'passat', 'silver'], [-8367.8, 14303, 0.35, 'mazda6', 'white'],
  [-8331, 14265.4, 2.9, 'passat', 'black'], [-8328.2, 14266.2, 2.9, 'mazda6', 'grey'], [-8325.4, 14267.4, 2.9, 'rav4', 'white'], [-8322, 14283.4, 0.3, 'passat', 'white'],
  [-8323.4, 14066.4, 2.3, 'passat', 'blue'], [-8326, 14069.4, 2.3, 'rav4', 'silver'], [-8330.6, 14073.6, 2.3, 'mazda6', 'red'],
  // by the flats
  [-8607, 13801, 0.05, 'passat', 'white'], [-8612, 13785, 0.2, 'mazda6', 'grey'], [-8580.6, 13820.4, 0.2, 'passat', 'black'], [-8566, 13824.4, 2, 'rav4', 'blue'], [-8540, 13818, 0.2, 'passat', 'grey'], [-8537.2, 13817.6, 0.2, 'mazda6', 'blue'],
  [-8553.4, 13833, 1.55, 'accord', 'white'], [-8573, 13868.4, 0.5, 'mazda6', 'black'], [-8577, 13873.4, 0.6, 'passat', 'silver'], [-8581.6, 13881.4, 0.45, 'rav4', 'grey'],
];
