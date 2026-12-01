// The TV tower's parachute (teletornjump.js): its rule alone, with nothing imported, so that a test in node reads it
// (tools/tower-chute-test.mjs).
// May a car in the air begin the way down off the terrace? Only the car that stood up there a moment ago, by its own
// clock (a car changed in the garage starts its clock at 0 again: with the old car's time kept, every jump anywhere for
// the next minutes opened the parachute, Martin 1 Dec 2026), still near the top and near the tower.
export function offTop(j, car, now, top, r) {
  return j.topCar === car && now >= j.topAt && now - j.topAt <= 3 && car.y < top - 2 && car.y > top - 40 && r < 250;
}
