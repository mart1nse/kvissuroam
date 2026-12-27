// The race grid's places, one rule for the page that puts the car there (src/race/racemode.js) and for the server
// that looks for it standing there before the lights (worker/follow.js).
//
// The grid lies behind a line across a straight (gridOf: on Toomemägi the one that leads to the start, Martin's green
// line of 21 Nov; on Pirita-Kose where the hotlap starts): t metres along that straight from its origin, lat metres to
// the right of it (looking up the straight). Cars stand five abreast (three on Pirita-Kose) in rows 7.5 m apart, the
// first in the middle, then left and right of it, then the edges.
//
// Buses (Martin 29 Nov 2026: "take into account the length of the buses. currently some cars are put inside the
// second half of the bus. also make buses all start from the back always"): a 12 m bus stood in a car's place with
// the row behind starting 7.5 m back, so the cars of that row stood in its back half. Now every long car (a bus)
// stands behind all the cars, three abreast, in rows as long as a bus and a gap. Those who join late (src/race/
// racemode.js lateOk) stand behind the others of their kind in the order they joined: a car behind the cars (the
// buses move back a row if it takes a new one), a bus behind the buses.
export const GRID_LINE = -34;         // m along the straight from the grid's origin (P[N-30] on Toomemägi): the line, cars facing up the straight
export const ROW = 5, ROW_GAP = 7.5, COL_GAP = 2.7;
export const BUS_ROW = 3, BUS_COL_GAP = 3.6, BUS_GAP = 2.5;
export const LONG = 4;                // m half length: a car longer than this stands in the bus rows
const NOSE = 0.6;                     // m from the line to the front of the first row
export const MAX_ON_GRID = 30;        // (MAX_RACERS in worker/race.js)
const BUS_HALF = 6, BUS_PITCH = 2 * BUS_HALF + BUS_GAP;
// the order a row fills, as places across it in gaps from its middle: middle first, then left and right of it, then the edges
const fill = (n) => Array.from({ length: n }, (_, c) => c - (n - 1) / 2).sort((p, q) => Math.abs(p) - Math.abs(q) || p - q);
// A grid's shape: how many abreast and how far apart, cars and buses. Toomemägi's on Küüni: five cars, three buses.
export const KUUNI = { row: ROW, colGap: COL_GAP, busRow: BUS_ROW, busColGap: BUS_COL_GAP };
// Pirita-Kose's stands where the hotlap starts on Rummu tee (Martin 30 Nov 2026: "move the race start to the same place
// where the hotlap starts"), a road of two lanes 9 m across between the trees and the velodrome's lamp posts: three cars
// abreast, two buses, all on the tarmac.
export const RUMMU = { row: 3, colGap: 2.8, busRow: 2, busColGap: 3.6 };
// The velodrome's (Martin 3 Dec 2026, its races behind ?vrace=1): behind the finish line on the home straight, along the
// course's middle line round into the bend behind it (src/race/veloline.js), on a track 10 m across: four cars abreast
// in rows a little closer than a street grid's ("perhaps move each row a bit closer"), three buses. No cap below the
// race's own thirty: the last rows stand in the bend.
export const VELO_GRID = { row: 4, colGap: 2.3, busRow: 3, busColGap: 2.9, rowGap: 6 };
// Audru's (Pärnu; Martin 9 Dec 2026 17:02, his screenshot: "for race start grid, make this the start point, remove 3-4 cones
// that are in the way to the main straight aswell"): on the wide link road that comes up from the south-east to the
// bottom bend before the main straight (lap ~1460), some 55 m before it, facing up the road (12 m across): four cars
// abreast, three buses. AUDRU_LANE: the front row's middle and the way up the road; the cones across that road's mouth
// are left out (src/world/prn/audru.js, within LANE_HALF of its middle line).
export const AUDRU_LANE = (() => { const l = Math.hypot(0.814, 0.581); return { S: [175.6, 370.9], ux: -0.814 / l, uz: -0.581 / l, half: 5.8 }; })();
export const AUDRU_GRID = { row: 4, colGap: 2.6, busRow: 3, busColGap: 3.4 };
// Ahvenisto's (Hämeenlinna, ?fin=1, 21 Dec 2026): on the main straight as Toomemägi's, 13 to 15 m of tarmac that runs
// straight some 100 m back from the line before the last bend: four cars abreast in the middle (Küüni's five, set over
// towards Kaubamaja, reached the pit wall), three buses, from 6 m behind the line; thirty cars end some 70 m back, still on the straight.
export const AHV_GRID = { row: 4, colGap: 2.8, busRow: 3, busColGap: 3.6 };
// how far behind the line a car's middle can stand at most (one car and the rest in buses): the server's box
export const depthOf = (sh) => Math.max(...Array.from({ length: MAX_ON_GRID + 1 }, (_, c) => {
  const b = MAX_ON_GRID - c;
  const rg = sh.rowGap ?? ROW_GAP;
  return NOSE + Math.ceil(c / sh.row) * rg + (b ? (Math.ceil(b / sh.busRow) - 1) * BUS_PITCH + BUS_HALF : -rg + 2.5);
})) + 1;
export const GRID_DEPTH = depthOf(KUUNI);

// Where a circuit's grid stands: its origin A and the way up the straight (ux, uz), the line GRID_LINE metres along
// from A; t metres along, lat to the right (looking up the straight). The page that puts the car there (racemode.js)
// and the server that looks for it standing there (worker/follow.js) both take it from here. lap: the circuit's json.
//  - Toomemägi: on Küüni, the straight's line from P[N-30] towards the start/finish, ~95 m before it (Martin's green
//    line, 21 Nov), standing over towards Kaubamaja (kuuniSide).
//  - Pirita-Kose: where the hotlap starts (the lap's spawn point, 610 m before the line, past Rummu kurv), the front
//    row's middles level with it, up the straight of Rummu tee there.
//  - Audru: on the link road up to the bottom bend before the main straight (AUDRU_LANE), the front row's middles at S.
export function gridOf(lap) {
  const P = lap.pts, N = P.length;
  if (lap.name === 'Pirita-Kose') {
    const i = lap.spawn, a = P[i - 30], b = P[i + 10], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
    // (the line FRONT metres ahead of the spawn point: a car's middle stands NOSE and half a car behind it)
    const FRONT = NOSE + 2.2, s = P[i];
    const A = [s[0] + ux * (FRONT - GRID_LINE), s[1] + uz * (FRONT - GRID_LINE)];
    return { A, ux, uz, shape: RUMMU, depth: depthOf(RUMMU), side: () => 0 };
  }
  if (lap.name === 'Rapla' || lap.name === 'Helsinki Thunder' || lap.name === 'Bikernieki RX') return raplaGrid(lap);        // (Thunder's start road is 10 m between its walls and bends 45 m behind the line: Rapla's three abreast, back along the course)
  if (lap.name === 'Audru') {
    const { S: s, ux, uz } = AUDRU_LANE, FRONT = NOSE + 2.2;
    const A = [s[0] + ux * (FRONT - GRID_LINE), s[1] + uz * (FRONT - GRID_LINE)];
    return { A, ux, uz, shape: AUDRU_GRID, depth: depthOf(AUDRU_GRID), side: () => 0 };
  }
  const A = P[N - 30], L = Math.hypot(P[0][0] - A[0], P[0][1] - A[1]);
  // (Biķernieki the same: its start straight is 18 m of tarmac, straight for 120 m behind the line)
  if (lap.name === 'Ahvenisto' || lap.name === 'Bikernieki') {      // (the grid's line 6 m behind the start line: A is GRID_LINE ahead of it)
    const ux = (P[0][0] - A[0]) / L, uz = (P[0][1] - A[1]) / L, f = -GRID_LINE - 6;
    return { A: [P[0][0] + ux * f, P[0][1] + uz * f], ux, uz, shape: AHV_GRID, depth: depthOf(AHV_GRID), side: () => 0 };
  }
  return { A, ux: (P[0][0] - A[0]) / L, uz: (P[0][1] - A[1]) / L, shape: KUUNI, depth: GRID_DEPTH, side: kuuniSide };
}

// Rapla's (Martin 19 Dec 2026, after a race whose late joiner stood on the grass: "make sure to put the race grid on the
// start finish straight tarmac"): the plain grid's straight ran 94 m back from the line, past the last bend's start and
// out onto the grass, for everyone. Now it stands on the start straight from the line back (src/world/rpl/lines.json's
// boxes begin 2.2 m behind it), and since that evening ("actually try to put races as close to each other as possible and
// also next to each other as there is no quialifying") three abreast across the 8.5 m of tarmac, 2.5 m apart, each row
// 0.9 m behind the longest car of the one ahead: thirty cars in some 55 m, all on the straight. Past it the places go on
// back along the lap's middle line. Buses after the cars, in the right half (the bridge's underside is 3.4 m and more
// over the track's right half).
// t and lat are the plain grid's (GRID_LINE at the start line, t the metres along the lap from there, negative behind,
// lat to the right), so the server's look at the grid (worker/follow.js) reads them through where(x, z).
export const RAPLA_BOX = { first: 2.2, gap: 0.4, row: 3, col: 2.5, gap2: 0.9, bus: 1.6 };
function raplaGrid(lap) {
  const P = lap.pts, N = P.length, FWD = 12, REACH = 260;
  const Q = (k) => P[((-k % N) + N) % N];                // k points behind the start line (negative: ahead of it)
  // the chain from FWD points ahead of the line to far enough behind it for a grid of thirty buses: c, metres behind
  const chain = [];
  let c = 0;
  for (let k = 0; k >= -FWD; k--) { if (k < 0) c -= Math.hypot(Q(k)[0] - Q(k + 1)[0], Q(k)[1] - Q(k + 1)[1]); chain.unshift([Q(k)[0], Q(k)[1], c]); }
  c = 0;
  for (let k = 1; c < REACH && k < N - FWD; k++) { c += Math.hypot(Q(k)[0] - Q(k - 1)[0], Q(k)[1] - Q(k - 1)[1]); chain.push([Q(k)[0], Q(k)[1], c]); }
  const M = chain.length;
  // the way forward (towards the line) at chain place i, over a few points so a bend's corners do not jerk it
  const fwdAt = (i) => {
    const a = chain[Math.min(M - 1, i + 2)], b = chain[Math.max(0, i - 2)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
  };
  // a place t, lat: on the middle line GRID_LINE - t metres behind the start line, lat to its right
  function at(t, lat) {
    const d = GRID_LINE - t;
    let i = 0;
    while (i < M - 2 && chain[i + 1][2] <= d) i++;
    const A = chain[i], B = chain[i + 1], f = Math.max(0, Math.min(1, (d - A[2]) / ((B[2] - A[2]) || 1)));
    const u0 = fwdAt(i), u1 = fwdAt(i + 1);
    let ux = u0[0] + (u1[0] - u0[0]) * f, uz = u0[1] + (u1[1] - u0[1]) * f;
    const l = Math.hypot(ux, uz) || 1;
    ux /= l; uz /= l;
    const x = A[0] + (B[0] - A[0]) * f, z = A[1] + (B[1] - A[1]) * f;
    return { x: x - uz * lat, z: z + ux * lat, yaw: Math.atan2(ux, -uz) };
  }
  // where a place is in those terms (null: further than 15 m from the chain)
  function where(x, z) {
    let best = 225, bt = 0, bl = 0;
    for (let i = 0; i < M - 1; i++) {
      const A = chain[i], B = chain[i + 1], ex = B[0] - A[0], ez = B[1] - A[1], L2 = ex * ex + ez * ez || 1;
      const f = Math.max(0, Math.min(1, ((x - A[0]) * ex + (z - A[1]) * ez) / L2));
      const px = A[0] + ex * f, pz = A[1] + ez * f, d2 = (x - px) * (x - px) + (z - pz) * (z - pz);
      if (d2 < best) {
        best = d2;
        const L = Math.sqrt(L2), ux = -ex / L, uz = -ez / L;          // (forward: from B towards A)
        bt = GRID_LINE - (A[2] + (B[2] - A[2]) * f);
        bl = (x - px) * -uz + (z - pz) * ux;
      }
    }
    return best < 225 ? { t: bt, lat: bl } : null;
  }
  const B = RAPLA_BOX;
  // (rows of three across the tarmac, side by side, each as close behind the one ahead as its longest car lets it; a row
  // short of three stands in the middle. Buses after the cars, one behind the other in the right half)
  function layout(racers, seed, halfLen) {
    const out = new Map(), order = gridOrder(racers, seed, halfLen);
    const cars = order.filter((x) => (halfLen(x.car) ?? 2.2) <= LONG), buses = order.filter((x) => (halfLen(x.car) ?? 2.2) > LONG);
    let front = B.first + B.gap;
    for (let i = 0; i < cars.length; i += B.row) {
      const row = cars.slice(i, i + B.row);
      let back = 0;
      row.forEach((x, c) => {
        const half = halfLen(x.car) ?? 2.2;
        back = Math.max(back, 2 * half);
        out.set(x.id, { k: out.size, t: GRID_LINE - front - half, lat: (c - (row.length - 1) / 2) * B.col, long: false });
      });
      front += back + B.gap2;
    }
    for (const x of buses) {
      const half = halfLen(x.car) ?? 2.2;
      out.set(x.id, { k: out.size, t: GRID_LINE - front - half, lat: B.bus, long: true });
      front += 2 * half + B.gap2;
    }
    return out;
  }
  // (how far back a car's middle can stand at most: thirty buses, or thirty cars)
  const many = (half) => Array.from({ length: MAX_ON_GRID }, (_, i) => ({ id: `g${i}`, car: half }));
  // (thirty buses in one column would reach 400 m back, round two bends: the places stop where the chain does)
  const depth = Math.min(REACH - 10, Math.max(...[2.2, BUS_HALF].map((h) => Math.max(...[...layout(many(h), 0, (c) => c).values()].map((g) => GRID_LINE - g.t)))) + 1);
  const s = at(GRID_LINE, 0), ux = Math.sin(s.yaw), uz = -Math.cos(s.yaw);
  return { A: [P[0][0] - ux * GRID_LINE, P[0][1] - uz * GRID_LINE], ux, uz, shape: KUUNI, depth, side: () => 0, layout, at, where };
}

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
export function gridOrder(racers, seed, halfLen) {
  const isLong = (x) => (halfLen(x.car) ?? 2.2) > LONG;
  // (gk: a place the server gave, the velodrome's: the last race's order turned round, newcomers behind; src/race/veloline.js)
  const gk = (x) => (Number.isFinite(x.gk) ? x.gk : 1e9);
  const early = racers.filter((x) => !x.late).sort((p, q) => gk(p) - gk(q) || gridHash(seed, p.id) - gridHash(seed, q.id) || (p.id < q.id ? -1 : 1));
  const late = racers.filter((x) => x.late);
  return [...early.filter((x) => !isLong(x)), ...late.filter((x) => !isLong(x)), ...early.filter(isLong), ...late.filter(isLong)];
}
export function gridLayout(racers, seed, halfLen, shape = KUUNI) {
  const COLS = fill(shape.row), BUS_COLS = fill(shape.busRow);
  const isLong = (x) => (halfLen(x.car) ?? 2.2) > LONG;
  const order = gridOrder(racers, seed, halfLen);
  const out = new Map();
  let front = NOSE, kind = null, n = 0;
  for (const x of order) {
    const long = isLong(x), per = long ? shape.busRow : shape.row;
    if (kind === null) kind = long;
    else if (kind !== long || n >= per) { front += kind ? BUS_PITCH : shape.rowGap ?? ROW_GAP; kind = long; n = 0; }
    const lat = long ? BUS_COLS[n] * shape.busColGap : COLS[n] * shape.colGap;
    const half = halfLen(x.car) ?? 2.2;
    out.set(x.id, { k: out.size, t: GRID_LINE - front - half, lat, long });
    n++;
  }
  return out;
}
