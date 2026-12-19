// Rapla's KART races (Martin 19 Dec 2026, of a race that evening: "put the track limits seconds during a race on top of the
// finish time ... Also i joined late - i was on the grass - make sure to put the race grid on the start finish straight
// tarmac"):
//  - the grid stands on the start straight, three abreast and close ("as close to each other as possible and also next
//    to each other"), and on back along the lap's middle line, on the tarmac, for thirty cars and for buses (src/race/grid.js raplaGrid), and the server sees a car standing there as on the grid
//  - the server charges the lap's track limits from the places and headings it followed (worker/follow.js cutPen,
//    src/race/raplalimits.js penIn with 0.4 m in the car's favour) and adds them to the finish (worker/race.js, r.pa)
//   node tools/rapla-race-limits-test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { RaceDesk } = await import(root + '/worker/race.js');
const { courseOf, CUT_EASE } = await import(root + '/worker/follow.js');
const { gridOf, GRID_LINE } = await import(root + '/src/race/grid.js');
const { raplaLimits, dimsOf } = await import(root + '/src/race/raplalimits.js');
const { CARS } = await import(root + '/src/cars/specs.js');
const LAP = JSON.parse(readFileSync(new URL('../src/race/rapla.json', import.meta.url)));
const C = courseOf('rapla');
assert.equal(typeof C.cutPen, 'function', 'Rapla\'s course counts the track limits');
const P = LAP.pts, HW = LAP.hw, N = P.length;
const NX = [], NZ = [];
for (let i = 0; i < N; i++) { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]); NX.push((b[1] - a[1]) / l); NZ.push(-(b[0] - a[0]) / l); }
const G = gridOf(LAP);
const halfLen = (id) => (id === 'bus' ? 6 : CARS[id] ? CARS[id].halfLen ?? (CARS[id].wheelbase ?? 2.7) / 2 + 0.85 : 2.2);
const nearest = (x, z) => { let bd = Infinity, bi = 0; for (let i = 0; i < N; i++) { const d = Math.hypot(P[i][0] - x, P[i][1] - z); if (d < bd) { bd = d; bi = i; } } return [bi, bd]; };

// 1) the grid: thirty cars, and cars with buses, all on the tarmac, apart, facing up the lap; the first twelve in the boxes
{
  const lim = raplaLimits(LAP);
  for (const mix of [Array(30).fill('w201'), [...Array(8).fill('focus'), 'bus', 'bus', ...Array(6).fill('w201')]]) {
    const lay = G.layout(mix.map((car, i) => ({ id: `r${i}`, car, late: i > 20 ? 1 : 0 })), 9, halfLen);
    const pl = [...lay.entries()].map(([id, g]) => ({ id, g, ...G.at(g.t, g.lat), car: mix[+id.slice(1)] }));
    for (const p of pl) {
      const half = halfLen(p.car), fx = Math.sin(p.yaw), fz = -Math.cos(p.yaw);
      // (its four corners within the white lines: least() of a car's middle over its wheels' reach, -1 inside)
      for (const s of [-1, 1]) {
        const cx = p.x + fx * s * (half - 0.4), cz = p.z + fz * s * (half - 0.4);
        assert.ok(lim.least(cx, cz, p.yaw, [0.1, 0.1, 0.95], -1) <= 0, `${p.id} (${p.car}, place ${p.g.k}) on the tarmac: ${lim.least(cx, cz, p.yaw, [0.1, 0.1, 0.95], -1)}`);
      }
      const [i] = nearest(p.x, p.z), tx = P[(i + 1) % N][0] - P[(i - 1 + N) % N][0], tz = P[(i + 1) % N][1] - P[(i - 1 + N) % N][1];
      assert.ok((fx * tx + fz * tz) / Math.hypot(tx, tz) > 0.9, `${p.id} faces up the lap`);
      const w = G.where(p.x, p.z);
      assert.ok(w && Math.abs(w.t - p.g.t) < 0.3 && Math.abs(w.lat - p.g.lat) < 0.1, `where() gives the place back: ${JSON.stringify(w)} for ${p.g.t} ${p.g.lat}`);
      assert.ok(GRID_LINE - p.g.t < G.depth, 'inside the server\'s box');
    }
    for (let a = 0; a < pl.length; a++) for (let b = a + 1; b < pl.length; b++) {
      const d = Math.hypot(pl[a].x - pl[b].x, pl[a].z - pl[b].z), need = Math.abs(pl[a].g.lat - pl[b].g.lat) > 1 ? 2.2 : halfLen(pl[a].car) + halfLen(pl[b].car) + 0.4;   // (0.9 along the middle line, less on a bend's inside)
      assert.ok(d >= need, `${pl[a].id} and ${pl[b].id} apart: ${d.toFixed(2)} m`);
    }
    console.log(`ok   ${mix.length} on the grid (${mix.includes('bus') ? 'with buses' : 'cars'}): on the tarmac, apart, the last ${Math.max(...pl.map((p) => GRID_LINE - p.g.t)).toFixed(0)} m back`);
  }
  // side by side, close: rows of three, 0.9 m between a row's longest car and the next row, a short row in the middle
  for (const n of [2, 3, 5, 30]) {
    const lay = [...G.layout(Array.from({ length: n }, (_, i) => ({ id: `r${i}`, car: 'w201' })), 3, () => 2.3).values()];
    const rows = Math.ceil(n / 3);
    for (const g of lay) {
      const row = Math.floor(g.k / 3), inRow = Math.min(3, n - row * 3), front = GRID_LINE - g.t - 2.3;
      assert.ok(Math.abs(front - (2.6 + row * 5.5)) < 1e-9, `${n}: place ${g.k} ${front} m back`);
      assert.ok(Math.abs(g.lat - ((g.k % 3) - (inRow - 1) / 2) * 2.5) < 1e-9, `${n}: place ${g.k} across: ${g.lat}`);
    }
    console.log(`ok   ${n} cars: ${rows} row${rows > 1 ? 's' : ''} side by side, the last ${(2.6 + (rows - 1) * 5.5 + 4.6).toFixed(1)} m back`);
  }
}

let clock = Date.UTC(2026, 11, 19, 19, 0, 0);
Date.now = () => clock;
function world(course) {
  const meta = {}, refused = [];
  const sockets = [0, 1].map((i) => ({ a: { id: `p${i}`, name: `P${i}`, car: 'w201', drv: true, at: clock }, send() {}, deserializeAttachment() { return this.a; }, serializeAttachment(a) { this.a = a; } }));
  const L = {
    course, lapMin: 34800, limitNow: new Map(), meta: (k) => meta[k] ?? null, setMeta: (k, v) => { meta[k] = v; }, broadcast() {}, raceRefused: (r, ms, why) => refused.push([r.id, why]), margin() {},
    ctx: { getWebSockets: () => sockets, getWebSocketAutoResponseTimestamp: () => new Date(clock), storage: { setAlarm: () => Promise.resolve() } },
  };
  const w = { L, refused, desk: new RaceDesk(L) };
  w.msg = (i, m) => { sockets[i].a.at = clock; w.desk.message(sockets[i], sockets[i].a, m); };
  w.racer = (i) => w.desk.s.racers.find((r) => r.id === `p${i}`) || w.desk.s.last?.racers.find((r) => r.id === `p${i}`);
  w.pose = (i, p) => { const a = new Array(23).fill(0); a[0] = p[0]; a[1] = p[1]; a[3] = p[2]; a[21] = clock % 60000; w.desk.seen(`p${i}`, a, clock); };
  return w;
}
// the grid's places for two cars, as racemode.js puts them there
const spots = [...G.layout([{ id: 'p0', car: 'w201' }, { id: 'p1', car: 'w201' }], 1, () => 2.2).entries()]
  .sort((p, q) => (p[0] < q[0] ? -1 : 1)).map(([, g]) => G.at(g.t, g.lat)).map((q) => [q.x, q.z, q.yaw]);
// a drive from a grid place round the lap's middle line (to v m/s) and 3 s past the line; off(i): metres to the left of the
// middle at lap point i. Places ten a second, each with the way it points.
function drive(grid, v, off = () => 0) {
  const [i0] = nearest(grid[0], grid[1]);
  const at = (k) => { const i = k % N, o = off(i); return [P[i][0] + NX[i] * o, P[i][1] + NZ[i] * o]; };
  const path = [grid];
  for (let k = i0 + 1; k <= N + N + 3; k++) path.push(at(k));         // (to the line, then the lap and over the line again)
  const out = [];
  let x = grid[0], z = grid[1], j = 0, sp = 0;
  while (j < path.length - 1) {
    sp = Math.min(v, sp + 0.5);
    let left = sp * 0.1;
    while (left > 0 && j < path.length - 1) {
      const [bx, bz] = path[j + 1], l = Math.hypot(bx - x, bz - z);
      if (l <= left) { left -= l; x = bx; z = bz; j++; } else { x += (bx - x) / l * left; z += (bz - z) / l * left; left = 0; }
    }
    out.push([x, z]);
  }
  const e = out.at(-1), b = out.at(-2);
  for (let k = 1; k <= 30; k++) out.push([e[0] + (e[0] - b[0]) * k, e[1] + (e[1] - b[1]) * k]);
  return out.map((p, k) => { const q = out[Math.min(out.length - 1, k + 1)], r = out[Math.max(0, k - 1)]; return [p[0], p[1], k ? Math.atan2(q[0] - r[0], -(q[1] - r[1])) : grid[2]]; });
}
const finOf = (path) => { let best = 0, bd = Infinity; for (let k = Math.floor(path.length / 2); k < path.length; k++) { const d = Math.hypot(path[k][0] - P[0][0], path[k][1] - P[0][1]); if (d < bd) { bd = d; best = k; } } return best; };
function race(w, paths) {
  for (let i = 0; i < 2; i++) w.msg(i, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.phase, 'on');
  clock = w.desk.s.tGrid;
  const go = w.desk.s.tGreen;
  for (; clock < go; clock += 100) for (let i = 0; i < 2; i++) w.pose(i, spots[i]);
  clock = go;
  const fins = paths.map(finOf), steps = Math.max(...paths.map((p) => p.length)) + 60;
  for (let k = 0; k < steps; k++, clock += 100) {
    for (let i = 0; i < 2; i++) {
      if (k < paths[i].length) w.pose(i, paths[i][k]);
      if (k === fins[i] + 2) w.msg(i, { t: 'rf', ms: fins[i] * 100 });
    }
    if (k % 20 === 0) w.desk.alarm();
  }
  return [w.racer(0), w.racer(1)];
}
const lim = raplaLimits(LAP), dims = dimsOf(CARS.w201);
const own = (path) => lim.penIn(path.map((p) => p[0]), path.map((p) => p[1]), path.map((p) => p[2]), dims, CUT_EASE);
// 2) both on the middle line: from the painted boxes, through the line, no seconds
{
  const w = world(C);
  const [a, b] = race(w, [drive(spots[0], 22), drive(spots[1], 21)]);
  assert.ok(!a.out && a.ms > 0, JSON.stringify([w.refused, a, b])); assert.ok(!b.out && b.ms > 0, JSON.stringify(w.refused));
  assert.ok(!a.pa && !b.pa, `no seconds on the middle line: ${a.pa} ${b.pa}`);
  console.log(`ok   both from the grid on the middle line: ${(a.ms / 1000).toFixed(1)} s and ${(b.ms / 1000).toFixed(1)} s, no seconds`);
}
// 3) wide over the line through two stretches (a car's middle hw + m from the lap's middle): the lap's own seconds, added
for (const [m, what] of [[1.6, 'light'], [4, 'deep']]) {
  // (to the outside of the bend there: a car past the inside's reach misses a gate, src/race/raplagates.js)
  const outSide = (i) => { const a = P[(i - 4 + N) % N], b = P[(i + 4) % N]; return -Math.sign(NX[i] * (a[0] + b[0] - 2 * P[i][0]) + NZ[i] * (a[1] + b[1] - 2 * P[i][1])) || 1; };
  const stretch = (i) => ((i >= 60 && i <= 75) || (i >= 300 && i <= 315) ? outSide(i) * (HW[i] + m) : 0);
  const w = world(C), wide = drive(spots[0], 22, stretch), fair = drive(spots[1], 21.5);
  const [a, b] = race(w, [wide, fair]);
  const want = own(wide.slice(wide.findIndex((p, k) => k > 5 && Math.hypot(p[0] - P[0][0], p[1] - P[0][1]) < 3)));
  assert.ok(!a.out && a.ms > 0, JSON.stringify(w.refused));
  assert.ok(want >= 2, `the drive is over the limits (${want} s)`);
  assert.equal(a.pa, want, `${what}: +${want} s (had ${a.pa})`);
  assert.ok(Math.abs(a.ms - (finOf(wide) * 100 + want * 1000)) <= 200, `its time has them: ${a.ms}`);
  assert.ok(a.ms > b.ms, 'the honest car, a little slower, wins');
  console.log(`ok   ${m} m wide over two stretches: +${a.pa} s, ${(a.ms / 1000).toFixed(1)} s against the honest car's ${(b.ms / 1000).toFixed(1)} s`);
}
// 4) a late joiner: put in the box behind the others, seen standing there, its finish taken
{
  const lay = G.layout([{ id: 'a', car: 'w201' }, { id: 'b', car: 'w201', late: 1 }], 5, () => 2.2);
  const g = lay.get('b'), q = G.at(g.t, g.lat), w = G.where(q.x, q.z);
  assert.ok(w && w.t <= GRID_LINE + 1 && w.t > GRID_LINE - G.depth - 4 && Math.abs(w.lat) < 9, 'a late joiner\'s place is in the server\'s box');
  console.log(`ok   a late joiner stands in place ${g.k + 1}, ${(GRID_LINE - g.t).toFixed(1)} m back`);
}
// 5) a finish said before the server saw the car over the line, by pages that say it again on every race message (as every
// page did until 19 Dec 2026): no storm of messages (it shut the finishers' sockets for flooding, and the results
// flickered OUT and back while their finishes were never taken), and both finishes taken
{
  const w = world(C), paths = [drive(spots[0], 22), drive(spots[1], 21.8)], fins = paths.map(finOf);
  const said = [null, null];
  let rf = 0, depth = 0;
  w.L.broadcast = (m) => {
    if (m.t !== 'race' || depth > 50) return;
    depth++;
    for (let i = 0; i < 2; i++) {
      const me = m.r.racers?.find((x) => x.id === `p${i}`);
      if (said[i] && me && !me.out && me.ms == null) { rf++; w.msg(i, said[i]); }
    }
    depth--;
  };
  for (let i = 0; i < 2; i++) w.msg(i, { t: 'rv', on: 1 });
  clock = w.desk.s.tGrid;
  for (; clock < w.desk.s.tGreen; clock += 100) for (let i = 0; i < 2; i++) w.pose(i, spots[i]);
  clock = w.desk.s.tGreen;
  const steps = Math.max(...paths.map((q) => q.length)) + 60;
  for (let k = 0; k < steps; k++, clock += 100) {
    for (let i = 0; i < 2; i++) {
      // (the page's word three positions before the one that shows it over the line)
      if (k === fins[i] - 3) { said[i] = { t: 'rf', ms: (fins[i] - 3) * 100 }; rf++; w.msg(i, said[i]); }
      if (k < paths[i].length) w.pose(i, paths[i][k]);
    }
    if (k % 20 === 0) w.desk.alarm();
  }
  const a = w.racer(0), b = w.racer(1);
  assert.ok(rf <= 8, `the finish said ${rf} times`);
  assert.ok(!a.out && a.ms > 0 && !b.out && b.ms > 0, JSON.stringify([a, b, w.refused]));
  console.log(`ok   finishes said early and again on each race message: said ${rf} times in all, both taken (${(a.ms / 1000).toFixed(1)} s, ${(b.ms / 1000).toFixed(1)} s)`);
}
// 6) the connection gone right after the finish was said, back a moment later: the finish is taken (it was lost before)
{
  const w = world(C), paths = [drive(spots[0], 22), drive(spots[1], 21.8)], fins = paths.map(finOf);
  for (let i = 0; i < 2; i++) w.msg(i, { t: 'rv', on: 1 });
  clock = w.desk.s.tGrid;
  for (; clock < w.desk.s.tGreen; clock += 100) for (let i = 0; i < 2; i++) w.pose(i, spots[i]);
  clock = w.desk.s.tGreen;
  const steps = Math.max(...paths.map((q) => q.length)) + 60;
  let gone = false;
  for (let k = 0; k < steps; k++, clock += 100) {
    for (let i = 0; i < 2; i++) {
      if (i === 0 && k === fins[0] - 2) { w.msg(0, { t: 'rf', ms: (fins[0] - 2) * 100 }); w.desk.left({ id: 'p0' }); gone = true; assert.ok(w.racer(0).cl, 'the claim is kept while the page is away'); }
      if (i === 0 && gone && k === fins[0] - 1) { w.desk.back({ id: 'p0' }); gone = false; }
      if (k < paths[i].length && !(i === 0 && gone)) w.pose(i, paths[i][k]);
    }
    if (k % 20 === 0) w.desk.alarm();
  }
  const a = w.racer(0);
  assert.ok(!a.out && a.ms > 0, JSON.stringify([a, w.refused]));
  console.log(`ok   gone with the connection right after saying it finished, back a moment later: the finish taken (${(a.ms / 1000).toFixed(1)} s)`);
}
console.log('all ok');
