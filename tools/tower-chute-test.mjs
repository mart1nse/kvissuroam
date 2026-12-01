// The TV tower's parachute opens only for a car that goes off the terrace (`offTop` in src/world/tln/chuterule.js).
// Martin 1 Dec 2026: "parachute is shown on other random driving jumps aswell": after a car change the new car's clock
// started at 0 under the old car's time on the terrace, so any jump on the ground counted as one off the top.
//   node tools/tower-chute-test.mjs
import { offTop } from '../src/world/tln/chuterule.js';

const TOP = 200, out = [];
const check = (ok, what) => { out.push(ok); console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); };
const up = { y: TOP + 0.5 }, j = { topAt: 500, topCar: up };
// off the terrace's edge a moment after standing on it
up.y = TOP - 3; check(offTop(j, up, 501, TOP, 35), 'the car just off the terrace: the parachute may open');
check(!offTop(j, up, 504, TOP, 35), 'not 4 s after it was last up there');
// the same car, a jump on the ground below
up.y = TOP - 170; check(!offTop(j, up, 501.5, TOP, 60), 'not a car near the ground, even a moment after');
// a new car (its clock from 0 again) jumping anywhere, the old car's time on the terrace still kept
const fresh = { y: TOP - 2.5 };
check(!offTop(j, fresh, 10, TOP, 35), 'not a new car whose clock is behind the old car\'s time up there');
check(!offTop({ topAt: 500, topCar: fresh }, fresh, 10, TOP, 35), 'not a car whose clock went back');
check(!offTop({ topAt: -1e9, topCar: null }, fresh, NaN, TOP, 35), 'not a car never up there (and no clock)');
// far from the tower at the terrace's height (a Rocket's flight, say)
const far = { y: TOP - 3 }; check(!offTop({ topAt: 500, topCar: far }, far, 501, TOP, 900), 'not far from the tower');
const bad = out.filter((o) => !o).length;
console.log(bad ? `${bad} of ${out.length} FAILED` : `all ${out.length} passed`);
process.exit(bad ? 1 : 0);
