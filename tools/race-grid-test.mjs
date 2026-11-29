// The race grid's places (src/race/grid.js), in node, a few seconds. Martin 29 Nov 2026: "take into account the length
// of the buses. currently some cars are put inside the second half of the bus. also make buses all start from the back
// always", and the three kiosks by the start on Küüni gone (the grid's left column stood half in them).
// For many grids of every size, of every mix of cars and buses, with late joiners:
//   - no two cars overlap (each car's own length and width, and 0.4 m between them)
//   - every bus stands behind every car that was in before the countdown ran out
//   - every car stands where the server looks for it on the grid (worker/follow.js: the box behind the line)
//   - on Küüni (Tartu, the grid over towards Kaubamaja: kuuniSide) no car touches the kiosks left by the park (src/race/landmarks.js)
//   - places stay where they are while nobody changes: k counts from the front with no gaps
//   node tools/race-grid-test.mjs
import { gridLayout, GRID_LINE, GRID_DEPTH, kuuniSide } from '../src/race/grid.js';
import { CARS } from '../src/cars/specs.js';
import fs from 'fs';

const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/track.json', import.meta.url)));
const P = LAP.pts, N = P.length, A = P[N - 30], L = Math.hypot(P[0][0] - A[0], P[0][1] - A[1]);
const ux = (P[0][0] - A[0]) / L, uz = (P[0][1] - A[1]) / L;
const BOX_BACK = GRID_DEPTH + 4, BOX_HALF = 9;                         // (racemode.js, follow.js)
const half = (id) => { const s = CARS[id]; return s ? s.halfLen ?? (s.wheelbase ?? 2.7) / 2 + 0.85 : null; };
const wid = (id) => { const s = CARS[id]; return s.halfWid ?? s.track / 2 + 0.13; };
// the kiosks left on Küüni (landmarks.js KIOSKS from 3): in the grid's frame
const KIOSKS = [];
for (let i = 3; i < 10; i++) {
  const t = i / 9, x = 1652 + 44 * t, z = 3113 + 46 * t, dx = x - A[0], dz = z - A[1];
  KIOSKS.push({ t: dx * ux + dz * uz, lat: -dx * uz + dz * ux, ht: 1.3, hl: 1.3 });
}
const ids = Object.keys(CARS).filter((id) => !CARS[id].thrusters);
const buses = ids.filter((id) => half(id) > 4), cars = ids.filter((id) => half(id) <= 4);
if (!buses.length) throw new Error('no bus among the cars');

let seed = 12345;
const rnd = () => ((seed = Math.imul(seed ^ (seed >>> 15), 2246822507) + 0x9e3779b9 >>> 0) / 2 ** 32);
let fails = 0, grids = 0;
const fail = (msg) => { if (fails++ < 20) console.log('FAIL', msg); };
for (let trial = 0; trial < 4000; trial++) {
  const n = 1 + Math.floor(rnd() * 30), busShare = [0, 0.1, 0.3, 0.6, 1][trial % 5];
  const racers = [];
  for (let i = 0; i < n; i++) {
    const car = rnd() < busShare ? buses[0] : cars[Math.floor(rnd() * cars.length)];
    racers.push({ id: `p${trial}_${i}_${Math.floor(rnd() * 1e6)}`, car, late: i > n * 0.7 && rnd() < 0.5 ? 1 : 0 });
  }
  // (late ones come after the others on the server's list)
  racers.sort((p, q) => p.late - q.late);
  const lay = gridLayout(racers, trial * 7919, half);
  grids++;
  const spots = racers.map((x) => ({ x, ...lay.get(x.id) }));
  const ks = spots.map((s) => s.k).sort((p, q) => p - q);
  if (ks.some((k, i) => k !== i)) fail(`trial ${trial}: places ${ks}`);
  for (let i = 0; i < spots.length; i++) {
    const s = spots[i], h = half(s.x.car), w = wid(s.x.car), lat = s.lat + kuuniSide(s.t);
    if (!(s.t <= GRID_LINE - 0.6 - h + 1e-6)) fail(`trial ${trial}: ${s.x.car} over the line (${s.t})`);
    if (!(Math.abs(s.lat) < BOX_HALF && s.t > GRID_LINE - BOX_BACK)) fail(`trial ${trial}: ${s.x.car} outside the server's box (${s.t.toFixed(1)}, ${s.lat})`);
    if (Math.abs(lat) >= BOX_HALF) fail(`trial ${trial}: ${s.x.car} outside the server's box on Küüni (${lat})`);
    for (const k of KIOSKS) if (Math.abs(s.t - k.t) < h + k.hl && Math.abs(lat - k.lat) < w + k.ht + 0.2) fail(`trial ${trial}: ${s.x.car} in a kiosk (${s.t.toFixed(1)}, ${lat.toFixed(1)})`);
    for (let j = i + 1; j < spots.length; j++) {
      const o = spots[j], ho = half(o.x.car), wo = wid(o.x.car);
      if (Math.abs(s.t - o.t) < h + ho + 0.4 && Math.abs(s.lat - o.lat) < w + wo + 0.4) fail(`trial ${trial}: ${s.x.car} (${s.t.toFixed(1)}, ${s.lat}) and ${o.x.car} (${o.t.toFixed(1)}, ${o.lat}) overlap`);
      // buses behind every car that was in before the countdown ran out (late ones stand behind them all anyway)
      const [b, c] = s.long && !o.long ? [s, o] : o.long && !s.long ? [o, s] : [null, null];
      if (b && !c.x.late && !b.x.late && b.t + half(b.x.car) > c.t - half(c.x.car)) fail(`trial ${trial}: a bus ahead of a ${c.x.car}`);
      if (b && !c.x.late && !b.x.late && b.k < c.k) fail(`trial ${trial}: a bus placed before a ${c.x.car} on the list`);
    }
  }
  // the same list in another order on the server gives the same grid (the places come from the seed)
  const again = gridLayout([...racers].sort((p, q) => p.late - q.late || (p.id < q.id ? 1 : -1)), trial * 7919, half);
  if (racers.some((x) => !x.late && again.get(x.id).k !== lay.get(x.id).k)) fail(`trial ${trial}: the order of the list moved places`);
}
// the deepest grid: thirty buses
const thirty = Array.from({ length: 30 }, (_, i) => ({ id: `b${i}`, car: buses[0] }));
const deep = Math.min(...[...gridLayout(thirty, 1, half).values()].map((s) => s.t));
console.log(`${grids} grids; thirty buses reach ${deep.toFixed(1)} m (box to ${(GRID_LINE - BOX_BACK).toFixed(1)}); one row of cars and two buses:`);
const show = gridLayout([{ id: 'a', car: 'w201' }, { id: 'b', car: 'bus' }, { id: 'c', car: 'm3' }, { id: 'd', car: 'bus' }, { id: 'e', car: 'f40' }, { id: 'f', car: 'passat' }], 3, half);
for (const [id, s] of show) console.log(`  ${id} k ${s.k} t ${s.t.toFixed(1)} lat ${s.lat.toFixed(1)}${s.long ? ' (bus)' : ''}`);
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
