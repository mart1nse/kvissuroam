// Tallinn's lobby follows a racer round Pirita-Kose as Tartu's does round Toomemägi (worker/follow.js courseOf,
// 28 Nov 2026): a car that stands on the grid, leaves after the lights and drives the lap's centre line is seen to
// start, pass every gate and finish; the same drive with a stretch of the lap left out is not. Tartu's own course is
// untouched (tools/follow-test.mjs).
//   node tools/pirita-follow-test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { courseOf, TOOME } = await import(root + '/worker/follow.js');
const LAP = JSON.parse(readFileSync(new URL('../src/race/pirita.json', import.meta.url)));
const C = courseOf('tallinn');
assert.notEqual(C, TOOME);
assert.equal(C.LAP.name, 'Pirita-Kose');
assert.ok(C.PT, 'the pace table (worker/pace-pirita.json) is of these gates: node tools/race/pace-geometric.mjs pirita');
const P = LAP.pts, N = P.length;

// the grid's middle spot of the first row (src/race/racemode.js gridPose), the car standing there: where the hotlap
// starts (src/race/grid.js gridOf, Martin 30 Nov 2026)
const { gridOf, GRID_LINE } = await import(root + '/src/race/grid.js');
const G = gridOf(LAP), A = G.A, ux = G.ux, uz = G.uz;
const T = GRID_LINE - 0.6 - 2.2;                              // (a car's half length)
const grid = [A[0] + ux * T, A[1] + uz * T];
const sp = P[LAP.spawn];
console.log('grid front row middle', grid.map((v) => v.toFixed(1)).join(', '), '·', Math.hypot(grid[0] - sp[0], grid[1] - sp[1]).toFixed(2), 'm from the hotlap start point');
assert.ok(Math.hypot(grid[0] - sp[0], grid[1] - sp[1]) < 1, 'the grid stands where the hotlap starts');

function drive(skip = null) {
  const r = {}, f = C.newFollow(1);
  const go = 10000;
  let now = 0, ev = [];
  const at = (x, z) => { const e = C.follow(r, f, x, z, now, go, false, now % 60000, 0); if (e) ev.push(e); now += 100; };
  for (let k = 0; k < 40; k++) at(...grid);                    // 4 s standing, the lights at 10 s
  while (now < go) at(...grid);
  // off the grid at 4 m/s2 up to 35 m/s: along the lap's points from the hotlap start to the line, then round
  let v = 0, s = 0;
  const path = [grid, ...P.slice(LAP.spawn + 1), ...P, P[0], P[1], P[2], P[3]];
  let i = 0, x = grid[0], z = grid[1];
  while (i < path.length - 1) {
    v = Math.min(35, v + 0.4);
    let left = v * 0.1;
    while (left > 0 && i < path.length - 1) {
      const [bx, bz] = path[i + 1], l = Math.hypot(bx - x, bz - z);
      if (l <= left) { left -= l; x = bx; z = bz; i++; } else { x += (bx - x) / l * left; z += (bz - z) / l * left; left = 0; }
    }
    // (a cut: the stretch from skip[0] to skip[1] left out, the car put straight on)
    if (skip && i >= skip[0] && i < skip[1]) { i = skip[1]; [x, z] = path[i]; }
    at(x, z);
    s += v * 0.1;
  }
  return { ev, r };
}
const honest = drive();
const gates = honest.ev.filter((e) => e === 'gate').length;
console.log('honest:', honest.ev.filter((e) => e !== 'arm').slice(0, 2).join(' '), '...', gates, 'gates,', honest.ev.at(-1), 'fs', honest.r.fs);
assert.ok(honest.ev.includes('start'));
assert.ok(honest.ev.includes('finish'), 'the lap is finished');
const cut = drive([900, 1400]);
console.log('cut:', cut.ev.includes('finish') ? 'FINISHED' : 'no finish', cut.r.gt, 'of', C.PASS.length);
assert.ok(!cut.ev.includes('finish'), 'a lap with a kilometre left out is not finished');
// standing anywhere on a grid of thirty is standing on the grid; on the old grid, 60 m before the line, it is not
const { gridLayout } = await import(root + '/src/race/grid.js');
const thirty = [...gridLayout(Array.from({ length: 30 }, (_, i) => ({ id: `c${i}`, car: i % 7 ? 'w201' : 'bus' })), 5, (c) => (c === 'bus' ? 6 : 2.2), G.shape).values()];
for (const g of thirty) {
  const x = A[0] + ux * g.t - uz * g.lat, z = A[1] + uz * g.t + ux * g.lat, r = {}, f = C.newFollow(1);
  for (let k = 0; k < 5; k++) C.follow(r, f, x, z, k * 100, 10000);
  assert.ok(r.arm, `a car standing on the grid at ${g.t.toFixed(1)}, ${g.lat} is seen standing there`);
}
{
  const o = P[N - 30], r = {}, f = C.newFollow(1);
  for (let k = 0; k < 5; k++) C.follow(r, f, o[0], o[1], k * 100, 10000);
  assert.ok(!r.arm, 'standing on the old grid by the line is not standing on the grid');
}
console.log('ok: thirty on the grid all seen standing there (to', Math.min(...thirty.map((g) => g.t)).toFixed(1), 'm), none on the old grid');
console.log('ok: Pirita-Kose followed to the finish in Tallinn\'s lobby; a cut lap refused');
