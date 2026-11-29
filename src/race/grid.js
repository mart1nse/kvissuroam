// The race grid's places, one rule for the page that puts the car there (src/race/racemode.js) and for the server
// that looks for it standing there before the lights (worker/follow.js).
//
// The grid lies behind a line across the straight that leads to the start (Martin's green line, 21 Nov): t metres
// along that straight from the lap's point N-30, lat metres to the right of it (looking up the straight).
// Cars stand five abreast in rows 7.5 m apart, the first in the middle, then left and right of it, then the edges.
//
// Buses (Martin 29 Nov 2026: "take into account the length of the buses. currently some cars are put inside the
// second half of the bus. also make buses all start from the back always"): a 12 m bus stood in a car's place with
// the row behind starting 7.5 m back, so the cars of that row stood in its back half. Now every long car (a bus)
// stands behind all the cars, three abreast, in rows as long as a bus and a gap. Those who join late (src/race/
// racemode.js lateOk) stand behind the others of their kind in the order they joined: a car behind the cars (the
// buses move back a row if it takes a new one), a bus behind the buses.
export const GRID_LINE = -34;         // m along the straight from P[N-30]: the line, cars facing up the straight
export const ROW = 5, ROW_GAP = 7.5, COL_GAP = 2.7;
const COLS = [2, 1, 3, 0, 4];         // the order a row fills: middle first
export const BUS_ROW = 3, BUS_COL_GAP = 3.6, BUS_GAP = 2.5;
const BUS_COLS = [1, 0, 2];
export const LONG = 4;                // m half length: a car longer than this stands in the bus rows
const NOSE = 0.6;                     // m from the line to the front of the first row
export const MAX_ON_GRID = 30;        // (MAX_RACERS in worker/race.js)
const BUS_HALF = 6, BUS_PITCH = 2 * BUS_HALF + BUS_GAP;
// how far behind the line a car's middle can stand at most (one car and the rest in buses): the server's box
export const GRID_DEPTH = Math.max(...Array.from({ length: MAX_ON_GRID + 1 }, (_, c) => {
  const b = MAX_ON_GRID - c;
  return NOSE + Math.ceil(c / ROW) * ROW_GAP + (b ? (Math.ceil(b / BUS_ROW) - 1) * BUS_PITCH + BUS_HALF : -ROW_GAP + 2.5);
})) + 1;

// On Küüni (Toomemägi's grid) the whole grid stands towards Kaubamaja, off the row of kiosks by the park
// (src/race/landmarks.js): its left column stood half in them (Martin 29 Nov 2026). The row comes 1.4 m nearer the
// straight's line over its length, so from its fourth kiosk back the grid moves over with it, 1 m more by its end.
export const kuuniSide = (t) => 1.5 + Math.min(1, Math.max(0, (-68 - t) / 45));

export const gridHash = (seed, id) => {
  let h = seed >>> 0;
  for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 2654435761) >>> 0;
  return h;
};

// The grid of a race: racers as the server lists them ({ id, car, late }), seed the race's own, halfLen(car) a
// car's half length in metres. Returns a Map id -> { k, t, lat, long } where k is the place counted from the
// front (the list on the grid goes in that order), t and lat the middle of the car (see above).
// Those in before the countdown ran out stand in a random order (the race's seed), cars first, then the cars that
// joined late by the order of joining, then the buses the same way. Each page works it out from the same list, so
// all agree; a racer who leaves, joins late, or changes into or out of a bus before the lights moves those behind.
export function gridLayout(racers, seed, halfLen) {
  const isLong = (x) => (halfLen(x.car) ?? 2.2) > LONG;
  const early = racers.filter((x) => !x.late).sort((p, q) => gridHash(seed, p.id) - gridHash(seed, q.id) || (p.id < q.id ? -1 : 1));
  const late = racers.filter((x) => x.late);
  const order = [...early.filter((x) => !isLong(x)), ...late.filter((x) => !isLong(x)), ...early.filter(isLong), ...late.filter(isLong)];
  const out = new Map();
  let front = NOSE, kind = null, n = 0;
  for (const x of order) {
    const long = isLong(x), per = long ? BUS_ROW : ROW;
    if (kind === null) kind = long;
    else if (kind !== long || n >= per) { front += kind ? BUS_PITCH : ROW_GAP; kind = long; n = 0; }
    const lat = long ? (BUS_COLS[n] - 1) * BUS_COL_GAP : (COLS[n] - 2) * COL_GAP;
    const half = halfLen(x.car) ?? 2.2;
    out.set(x.id, { k: out.size, t: GRID_LINE - front - half, lat, long });
    n++;
  }
  return out;
}
