// How far behind the car CHASE and CLOSE stand (driveCam in src/main.js), in one place without a page, so that tools/view-dist-test.mjs can ask it.
//
// Every car has the same gap behind its own back end since 30 Dec 2026 (Martin: "change the chase cam at the start to be measured perhaps from the back
// of the car? so the cars would be equal far off. lets say take the subaru as a bench mark and align all the other cars"). Before, the distance was from the
// car's own point, its centre of gravity, and the back end lay anywhere from 1.87 m (Carrera GT) to 2.86 m (Passat) behind that.

// where each car's back end is, metres behind the middle between its axles, measured on the model as it is drawn. A new car gets its line here: the test
// above says the figure. (Not the bus: its view is one of its own, `cam` in specs.js, far enough back to see over its roof.)
export const REAR = {
  w201: 2.34, crv: 2.32, enyaq: 2.42, rav4: 2.33, passat: 2.53, mazda6: 2.47, bz4x: 2.49, f40: 2.16, cgt: 2.09, lfa: 2.28, audi200: 2.39, m3: 2.37,
  impreza: 2.16, focus: 2.10, murcielago: 2.30, e61: 2.57, gt3rs: 2.30, rocket: 2.13,
};
const IMPREZA = 2.16 + 2.52 * (0.5 - 0.43);   // the benchmark: its back end behind its own point

// metres further back (or nearer) than the Impreza's camera, for the same gap
export function rearShift(spec) {
  const rear = spec ? REAR[spec.id] : undefined;
  return rear === undefined ? 0 : rear + spec.wheelbase * (0.5 - spec.cgFront) - IMPREZA;
}

// The Impreza's distance from its own point. speed in m/s; near 0 CHASE, 1 CLOSE; more: a car's own `cam.dist`.
// A phone goes out less with speed in both (Martin, 26 Dec 2026: "Only on mobile, don't let the chase cam go out that far with speed. Reduce the max amount
// by 40%"), and CLOSE half of that again (the same evening: "reduce the close camera going out with speed once more, now by 50 percent less").
// CLOSE's share of the way out with speed on a computer: from 4.8 m to 7 at 252 km/h (Martin, 30 Dec 2026: "change it from 8.6 to 7 and align the middle
// distances accordingly"; 0.7 before).
const CLOSE_OUT = 0.4088;
export function viewDist(speed, near, touch, more = 0) {
  const out = Math.min(speed, 55) * 0.035 + Math.min(speed, 70) * 0.075;
  const share = touch ? (1.2 - 0.5 * near) * 0.6 * (1 - 0.5 * near) : 1.2 + (CLOSE_OUT - 1.2) * near;
  return (6.4 + 0.1 * (1 - near) + more + out * share) * (1 - 0.25 * near);
}
