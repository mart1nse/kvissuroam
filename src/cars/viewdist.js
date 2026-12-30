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
// On a computer CLOSE goes out in one even slope, from 4.8 m to 6 at 252 km/h (Martin, 30 Dec 2026: "use the transition from 0-50kph to fill the area of
// 0-100kph ... move away a bit slower. and then go smoothly to the next lenths. cap the max length at 6m"): 5.27 m, where it was at 50, is at 100 now, and
// that lies on the straight line to 6. (Before: 8.6 m at most, 7 for a morning.)
const CLOSE_MORE = 1.2 / 0.75;   // m, before the quarter CLOSE takes off everything
export function viewDist(speed, near, touch, more = 0) {
  const out = Math.min(speed, 55) * 0.035 + Math.min(speed, 70) * 0.075;
  const way = touch ? out * (1.2 - 0.5 * near) * 0.6 * (1 - 0.5 * near) : out * 1.2 * (1 - near) + CLOSE_MORE * Math.min(speed / 70, 1) * near;
  return (6.4 + 0.1 * (1 - near) + more + way) * (1 - 0.25 * near);
}
