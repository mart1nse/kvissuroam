// Is the player's car on a flight: in the air for a while, or down from there only some seconds ago? (A jump off the ERM's roof goes on
// over the city in bounces, each a touch of a few hundredths of a second: Martin, 24 Dec 2026, his iPhone 13's page gone in the air or on
// landing, "see what you can find in terms of optimizations in memory".) What a phone does not need then waits: parked cars' models
// (src/world/parked.js), the ground behind (keepR in src/main.js).
let until = 0;
export function flying(car) {
  const t = performance.now();
  if (car.airTime > 0.8) until = t + 4000;
  return t < until;
}
