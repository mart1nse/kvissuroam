// An online race on the Audru circuit charges its corner cuts as a timed lap does (Martin 9 Dec 2026, "race cut seconds";
// src/race/audrucuts.js: the car's middle over 1.5 m past a bend's inside line +2 s, over 2.5 m +5 s, once a bend): the
// server counts them from the lap as it followed it (worker/follow.js cutPen, 0.4 m in the car's favour) and adds them
// to the finish (worker/race.js settle, r.pa: "FINISHED · +N S" in the results). Before, a race there charged none.
// Two racers off Pärnu's grid round the lap's middle line, one of them over bends' insides; and Tartu's races untouched.
//   node tools/audru-race-cuts-test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { RaceDesk } = await import(root + '/worker/race.js');
const { courseOf, TOOME } = await import(root + '/worker/follow.js');
const { gridOf, gridLayout } = await import(root + '/src/race/grid.js');
const { audruCuts } = await import(root + '/src/race/audrucuts.js');
const LAP = JSON.parse(readFileSync(new URL('../src/race/audru.json', import.meta.url)));
const C = courseOf('parnu');
assert.equal(typeof C.cutPen, 'function', 'Pärnu\'s course counts corner cuts');
assert.equal(TOOME.cutPen, undefined, 'Tartu\'s does not');
assert.equal(courseOf('tallinn').cutPen, undefined, 'nor Tallinn\'s');
const P = LAP.pts, HW = LAP.hw, N = P.length;
const NX = [], NZ = [];
for (let i = 0; i < N; i++) { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]); NX.push((b[1] - a[1]) / l); NZ.push(-(b[0] - a[0]) / l); }
const bends = audruCuts(LAP).bends;

let clock = Date.UTC(2026, 11, 9, 9, 0, 0);
Date.now = () => clock;
// Pärnu's lobby with two pages (as tools/follow-test.mjs has Tartu's)
function world(course) {
  const meta = {}, refused = [];
  const sockets = [0, 1].map((i) => ({ a: { id: `p${i}`, name: `P${i}`, car: 'w201', drv: true, at: clock }, send() {}, deserializeAttachment() { return this.a; }, serializeAttachment(a) { this.a = a; } }));
  const L = {
    course, lapMin: 58800, limitNow: new Map(), meta: (k) => meta[k] ?? null, setMeta: (k, v) => { meta[k] = v; }, broadcast() {}, raceRefused: (r, ms, why) => refused.push([r.id, why]), margin() {},
    ctx: { getWebSockets: () => sockets, getWebSocketAutoResponseTimestamp: () => new Date(clock), storage: { setAlarm: () => Promise.resolve() } },
  };
  const w = { L, refused, desk: new RaceDesk(L) };
  w.msg = (i, m) => { sockets[i].a.at = clock; w.desk.message(sockets[i], sockets[i].a, m); };
  w.racer = (i) => w.desk.s.racers.find((r) => r.id === `p${i}`) || w.desk.s.last?.racers.find((r) => r.id === `p${i}`);
  w.pose = (i, p) => { const a = new Array(22).fill(0); a[0] = p[0]; a[1] = p[1]; a[21] = clock % 60000; w.desk.seen(`p${i}`, a, clock); };
  return w;
}
// the grid's spots for two cars, as racemode.js puts them there
const G = gridOf(LAP), A = G.A;
const spots = [...gridLayout([{ id: 'p0', car: 'w201' }, { id: 'p1', car: 'w201' }], 1, () => 2.2, G.shape).entries()]
  .sort((p, q) => (p[0] < q[0] ? -1 : 1)).map(([, g]) => [A[0] + G.ux * g.t - G.uz * g.lat, A[1] + G.uz * g.t + G.ux * g.lat]);
// a drive from a grid spot round the lap's middle line (off at 5 m/s2 to v m/s) and 3 s past the line; off(i): metres to
// the left of the line at lap point i. Places ten a second.
function drive(grid, v, off = () => 0) {
  let i0 = 0, bd = Infinity;
  for (let i = N - 200; i < N; i++) { const d = Math.hypot(P[i][0] - grid[0], P[i][1] - grid[1]); if (d < bd) { bd = d; i0 = i; } }
  const at = (k) => { const i = k % N, o = off(i); return [P[i][0] + NX[i] * o, P[i][1] + NZ[i] * o]; };
  const path = [grid];
  for (let k = i0 + 1; k <= 2 * N + 3; k++) path.push(at(k));         // (to the line, then the lap and over the line again)
  const out = [];
  let s = 0, x = grid[0], z = grid[1], j = 0, sp = 0;
  while (j < path.length - 1) {
    sp = Math.min(v, sp + 0.5);
    let left = sp * 0.1;
    while (left > 0 && j < path.length - 1) {
      const [bx, bz] = path[j + 1], l = Math.hypot(bx - x, bz - z);
      if (l <= left) { left -= l; x = bx; z = bz; j++; } else { x += (bx - x) / l * left; z += (bz - z) / l * left; left = 0; }
    }
    out.push([x, z]); s += sp * 0.1;
  }
  const e = out.at(-1), b = out.at(-2);
  for (let k = 1; k <= 30; k++) out.push([e[0] + (e[0] - b[0]) * k, e[1] + (e[1] - b[1]) * k]);
  return out;
}
// the moment a drive crosses the line (its place nearest lap point 0 after most of the lap), in tenths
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
// the bends' inside, `m` past the line (their middle third, where a racing line touches it)
const inside = (picks, m) => (i) => {
  for (const [a, b, s] of picks) {
    const n = (b - a + N) % N, d = (i - a + N) % N;
    if (d >= n / 3 && d <= 2 * n / 3) return s * (HW[i] + m);
  }
  return 0;
};
const two = [bends[2], bends[5]];
console.log('bends cut:', two.map(([a, b, s]) => `${a}-${b} ${s > 0 ? 'L' : 'R'}`).join(', '));

// 1) both on the lap's middle: no seconds
{
  const w = world(C);
  const [a, b] = race(w, [drive(spots[0], 36), drive(spots[1], 34)]);
  assert.ok(!a.out && a.ms > 0, JSON.stringify(w.refused)); assert.ok(!b.out && b.ms > 0);
  assert.ok(!a.pa && !b.pa, `no seconds on the middle line: ${a.pa} ${b.pa}`);
  console.log(`ok   both on the middle line: ${(a.ms / 1000).toFixed(1)} s and ${(b.ms / 1000).toFixed(1)} s, no seconds`);
}
// 2) 1.2 m past the inside line on two bends (free to 1.5 m): no seconds
{
  const w = world(C);
  const [a] = race(w, [drive(spots[0], 36, inside(two, 1.2)), drive(spots[1], 34)]);
  assert.ok(!a.out && a.ms > 0); assert.ok(!a.pa, `free metres: ${a.pa}`);
  console.log('ok   1.2 m over two bends\' insides: free');
}
// 3) 2 m past it on two bends: +2 s each; 3.5 m: +5 s each; the quicker car then loses the race
{
  const w = world(C), cut = drive(spots[0], 36, inside(two, 2)), fair = drive(spots[1], 35.8);
  const [a, b] = race(w, [cut, fair]);
  assert.ok(!a.out && a.ms > 0, JSON.stringify(w.refused)); assert.equal(a.pa, 4, `2 m over two bends: +4 s (had ${a.pa})`);
  assert.ok(Math.abs(a.ms - (finOf(cut) * 100 + 4000)) <= 200, `its time has them: ${a.ms} for ${finOf(cut) * 100} + 4000`);
  assert.ok(a.ms > b.ms, 'the honest car, a little slower, wins');
  console.log(`ok   2 m over two bends: +${a.pa} s, ${(a.ms / 1000).toFixed(1)} s against the honest car's ${(b.ms / 1000).toFixed(1)} s`);
  const w2 = world(C);
  const [c] = race(w2, [drive(spots[0], 36, inside(two, 3.5)), drive(spots[1], 34)]);
  assert.equal(c.pa, 10, `3.5 m over two bends: +10 s (had ${c.pa})`);
  console.log(`ok   3.5 m over two bends: +${c.pa} s`);
}
// 4) the same drive in a lobby whose course counts no cuts (Tartu's, Tallinn's): nothing added
{
  const plain = { ...C };
  delete plain.cutPen;
  const w = world(plain);
  const [a] = race(w, [drive(spots[0], 36, inside(two, 3.5)), drive(spots[1], 34)]);
  assert.ok(!a.pa, 'a course without cutPen adds nothing');
  console.log('ok   a course without corner cuts adds nothing');
}
console.log('all ok');
