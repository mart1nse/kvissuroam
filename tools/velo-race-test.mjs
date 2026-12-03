// Tallinn's races on the Pirita velodrome (Martin 3 Dec 2026, behind ?vrace=1): the server's side (worker/race.js with
// worker/velofollow.js) and the shared rules (src/race/veloracerules.js, src/race/veloline.js, src/race/grid.js), with
// drives made up along the course: five laps from the grid, penalties owed, served by a loop or added at the finish, a
// short cut out, the grid's order from the last race, a restart on the same course, and Pirita-Kose's race untouched.
//   node tools/velo-race-test.mjs        (a few seconds, no server)
import assert from 'node:assert/strict';
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { RaceDesk } = await import(root + '/worker/race.js');
const { courseOf } = await import(root + '/worker/follow.js');
const { CARS } = await import(root + '/src/cars/specs.js');
const { gridLayout, VELO_GRID, GRID_LINE } = await import(root + '/src/race/grid.js');
const { carLimits } = await import(root + '/src/race/plausible.js');
const { at, nearest, LEN, VELO_RACE } = await import(root + '/src/race/veloline.js');
const { where, IN_LINE } = await import(root + '/src/race/velorules.js');
const { newRaceJudge, raceStep, loopsFor } = await import(root + '/src/race/veloracerules.js');
const { loopPose } = await import(root + '/src/race/penaltyloop.js');

let clock = Date.UTC(2026, 11, 3, 9, 0, 0);
Date.now = () => clock;
const limitNow = new Map(['w201', 'f40', 'bus', 'impreza'].map((c) => [c, carLimits(CARS[c])]));
const halfOf = (id) => CARS[id].halfLen ?? CARS[id].wheelbase / 2 + 0.85;

// a Tallinn lobby with n pages
function world(n, cars = []) {
  const meta = {}, refused = [];
  const sockets = Array.from({ length: n }, (_, i) => ({ a: { id: `p${i}`, name: `P${i}`, car: cars[i] || 'w201', drv: true, at: clock }, send() {}, deserializeAttachment() { return this.a; }, serializeAttachment(a) { this.a = a; } }));
  const L = {
    city: 'tallinn', course: courseOf('tallinn'), lapMin: 96000, limitNow, meta: (k) => meta[k] ?? null, setMeta: (k, v) => { meta[k] = v; }, broadcast() {}, raceRefused: (r, ms, why) => refused.push([r.id, why]), margin() {},
    ctx: { getWebSockets: () => sockets, getWebSocketAutoResponseTimestamp: () => new Date(clock), storage: { setAlarm: () => Promise.resolve() } },
  };
  const w = { L, refused, sockets, desk: new RaceDesk(L) };
  w.msg = (i, m) => { sockets[i].a.at = clock; w.desk.message(sockets[i], sockets[i].a, m); };
  w.racer = (i) => w.desk.s.racers.find((r) => r.id === `p${i}`) || w.desk.s.last?.racers.find((r) => r.id === `p${i}`);
  w.begin = (trk = 'velo') => { for (let i = 0; i < n; i++) w.msg(i, i < (trk ? 1 : 2) ? { t: 'rv', on: 1, ...(trk ? { trk } : {}) } : { t: 'rj', on: 1 }); assert.equal(w.desk.s.phase, 'on'); clock = w.desk.s.tGrid; };
  w.pose = (i, p) => { const a = new Array(22).fill(0); a[0] = p[0]; a[1] = p[1]; a[2] = p[2] || 0; a[21] = clock % 60000; w.desk.seen(`p${i}`, a, clock); };
  return w;
}
// the grid place of racer id as the page puts it (racemode.js gridPose)
function gridSpot(w, id) {
  const g = gridLayout(w.desk.s.racers, w.desk.s.seed, halfOf, VELO_GRID).get(id);
  return at(LEN + g.t - GRID_LINE, g.lat);
}
// A drive from a grid spot: on at a m/s2 up to v m/s along the course (moving over to lat 0 by the first bend), five laps
// and a little past the line. Places ten a second as [x, z, y]; fin: the index of the first place over the line at the
// end. ex(s, lap): lat to drive at s on that lap instead (a cut).
function drive(spot, { a = 6, v = 20, ex = null, laps = VELO_RACE.laps } = {}) {
  const n0 = nearest(spot.x, spot.z), s0 = n0.s > LEN / 2 ? n0.s - LEN : n0.s;
  const out = [];
  let s = s0, sp = 0, fin = -1;
  for (let k = 0; k < 20000; k++) {
    const lap = Math.floor(s / LEN), lat0 = n0.lat * Math.max(0, 1 - Math.max(0, s - s0) / 60);
    const lat = ex?.(((s % LEN) + LEN) % LEN, lap) ?? lat0;
    const p = at(s, lat);
    out.push([p.x, p.z, 0]);
    if (fin < 0 && s >= laps * LEN) fin = k;
    if (fin >= 0 && k > fin + 30) break;
    sp = Math.min(v, sp + a * 0.1); s += sp * 0.1;
  }
  return { path: out, fin };
}
// runs a race of the drives (plans[i]: { path, fin, grid, loops: [[k, loop]] }): the grid until the lights, then a
// place each tenth of a second, 'rf' at the finish
function run(w, plans) {
  const go = w.desk.s.tGreen;
  for (; clock < go; clock += 100) for (let i = 0; i < plans.length; i++) if (plans[i]) w.pose(i, plans[i].path[0]);
  clock = go;
  const steps = Math.max(...plans.filter(Boolean).map((p) => p.path.length)) + 50;
  for (let k = 0; k < steps; k++, clock += 100) {
    for (let i = 0; i < plans.length; i++) {
      const pl = plans[i];
      if (!pl) continue;
      for (const [kk, l] of pl.loops || []) if (kk === k) w.msg(i, { t: 'rl', ...l });
      if (k < pl.path.length) w.pose(i, pl.path[k]);
      if (k === pl.fin) w.msg(i, { t: 'rf', ms: pl.fin * 100 - 30 });
    }
    if (k % 20 === 0) w.desk.alarm();
  }
  return plans.map((_, i) => w.racer(i));
}
const fresh = (n, cars) => { const w = world(n, cars); w.begin(); return w; };

// 0) the shared rules on their own: five laps, then the finish; a lap of the course is ~345 m
{
  assert.ok(LEN > 330 && LEN < 360, `course ${LEN}`);
  const st = newRaceJudge(0), d = drive(at(LEN - 3, 0));
  let ev = [], fin = -1;
  for (let k = 1; k < d.path.length; k++) { const e = raceStep(st, d.path[k - 1][0], d.path[k - 1][1], d.path[k][0], d.path[k][1], 0.1); if (e) ev.push(e); if (e?.finish && fin < 0) fin = k; }
  assert.equal(ev.filter((e) => e.start).length, 1); assert.equal(ev.filter((e) => e.lap).length, VELO_RACE.laps); assert.equal(fin, d.fin);
  assert.ok(!ev.some((e) => e.cancel || e.pen));
  assert.deepEqual(loopsFor(2), { n: 1, dur: 2 }); assert.deepEqual(loopsFor(5), { n: 2, dur: 5 });
  console.log('rules: 5 laps from the line, no penalty on the middle line');
}

// 1) an honest race of two: both finish at the moment they crossed the line, places by time, on the velodrome
{
  const w = fresh(2, ['f40', 'w201']);
  assert.equal(w.desk.s.trk, 'velo');
  const a = drive(gridSpot(w, 'p0'), { v: 24 }), b = drive(gridSpot(w, 'p1'), { v: 19 });
  const [ra, rb] = run(w, [a, b]);
  assert.equal(ra.out, null, JSON.stringify(w.refused)); assert.equal(rb.out, null, JSON.stringify(w.refused));
  assert.ok(Math.abs(ra.ms - a.fin * 100) <= 100, `${ra.ms} for ${a.fin * 100}`);
  assert.ok(rb.ms > ra.ms);
  assert.equal(w.desk.s.phase, 'idle', 'the race closes once both are through');
  assert.equal(w.desk.s.last.trk, 'velo');
  console.log(`honest: ${(ra.ms / 1000).toFixed(1)} s and ${(rb.ms / 1000).toFixed(1)} s for five laps`);
  // 1b) the next grid: the last race turned round (the winner p0 behind p1), a newcomer behind both
  const w2 = world(3, ['f40', 'w201', 'w201']);
  w2.desk.s.lastV = w.desk.s.lastV;
  w2.begin();
  const lay = gridLayout(w2.desk.s.racers, w2.desk.s.seed, halfOf, VELO_GRID);
  const k = (id) => lay.get(id).k;
  assert.ok(k('p1') < k('p0') && k('p0') < k('p2'), `grid order ${k('p0')} ${k('p1')} ${k('p2')}`);
  console.log('grid: last race turned round, newcomer behind');
}

// 2) a cut over the inside line on the far straight on lap 2: +2 owed; not served, added at the finish (pa)
const cutIn = (s, lap) => (lap === 1 && s > 150 && s < 158 ? -(at(s).hw + 0.2) : null);
{
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { ex: cutIn }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run(w, [a, b]);
  assert.equal(ra.out, null, JSON.stringify(w.refused));
  assert.equal(ra.pa, 2, `penalty added ${ra.pa}`);
  assert.ok(Math.abs(ra.ms - (a.fin * 100 + 2000)) <= 100, `${ra.ms} for ${a.fin * 100} + 2 s`);
  console.log('cut not served: +2 s added');
}
// 3) the same cut, served by a loop on the home straight of the next lap: the drive stops there for the loop's time
// and goes on where it went in; nothing added, the time is the drive's own
{
  const w = fresh(2);
  const base = drive(gridSpot(w, 'p0'), { ex: cutIn }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  // (into the loop at s ~ 330 on lap 2, the third pass along the home straight before the line)
  let kIn = base.path.findIndex((p, k) => { const n = nearest(p[0], p[1]); return k > 100 && n.s > 320 && n.s < 330 && Math.floor(k / 10) > 25; });
  const p0 = base.path[kIn], p1 = base.path[kIn + 1], yaw = Math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]));
  const l = { x: p0[0], z: p0[1], y: 0, yaw, R: 6, n: 1, T: 2000 }, o = {};
  const loopPath = [];
  for (let t = 100; t < l.T; t += 100) { loopPose(l, t / l.T, o); loopPath.push([o.x, o.z, o.y]); }
  loopPath.push([p0[0], p0[1], 0]);
  const path = [...base.path.slice(0, kIn + 1), ...loopPath, ...base.path.slice(kIn + 1)];
  const a = { path, fin: base.fin + loopPath.length, loops: [[kIn + 1, l]] };
  const [ra] = run(w, [a, b]);
  assert.equal(ra.out, null, JSON.stringify(w.refused));
  assert.equal(ra.pa, undefined, `nothing added after the loop (${ra.pa})`);
  assert.ok(Math.abs(ra.ms - a.fin * 100) <= 100, `${ra.ms} for ${a.fin * 100}`);
  assert.ok(ra.ms >= base.fin * 100 + 1900, 'the loop took its time');
  console.log('cut served by a loop: nothing added, the loop\'s 2 s in the drive');
}
// 4) a loop told of but not driven (the car went straight on): not served, the 2 s added
{
  const w = fresh(2);
  const base = drive(gridSpot(w, 'p0'), { ex: cutIn }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const kIn = 380, p0 = base.path[kIn];
  const [ra] = run(w, [{ ...base, loops: [[kIn, { x: p0[0], z: p0[1], y: 0, yaw: 0, R: 6, n: 1, T: 2000 }]] }, b]);
  assert.equal(ra.pa, 2, `a loop not driven is not served (${ra.pa})`);
  console.log('loop told of, not driven: +2 s added');
}
// 5) across the turf (a short cut): out of the race
{
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { ex: (s, lap) => (lap === 2 && s > 60 && s < 120 ? -(at(s).hw + 12) : null) }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra, rb] = run(w, [a, b]);
  assert.equal(ra.out, 'cut'); assert.equal(ra.ms, null);
  assert.equal(rb.out, null);
  console.log(`across the turf: out (${w.desk.s.last ? 'race closed' : ''})`);
}
// 6) a restart vote keeps the race on the velodrome; since 3 Dec every Tallinn race is the velodrome's, flag or not
{
  const w = fresh(2);
  clock = w.desk.s.tGreen + 5000;
  w.msg(0, { t: 'rv', on: 1 }); w.msg(1, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.trk, 'velo', 'restarted on the velodrome');
  const w2 = world(2); w2.begin(null);
  assert.equal(w2.desk.s.trk, 'velo', 'a Tallinn race without the flag is on the velodrome');
  assert.equal(w2.desk.rules.maxMs, 3 * 60000);
  assert.equal(w.desk.rules.maxMs, 3 * 60000);
  // (and never in Tartu's room)
  const w3 = world(2); w3.L.city = 'tartu'; w3.desk = new RaceDesk(w3.L); w3.msg(0, { t: 'rv', on: 1, trk: 'velo' }); w3.msg(1, { t: 'rv', on: 1, trk: 'velo' });
  assert.equal(w3.desk.s.trk, null);
  assert.equal(w3.desk.rules.maxMs, 7 * 60000);
  console.log('every Tallinn race on the velodrome; Tartu\'s on its circuit');
}
// 7) the race closes three minutes after the lights
{
  const w = fresh(2);
  clock = w.desk.s.tGreen + 3 * 60000 + 10; w.desk.alarm();
  assert.equal(w.desk.s.phase, 'idle');
  console.log('closed at 3:00');
}
// 8) a grid of thirty stands on the track, the last rows in the bend behind the straight
{
  const rs = Array.from({ length: 30 }, (_, i) => ({ id: `c${i}`, car: i > 26 ? 'bus' : 'w201' }));
  const lay = gridLayout(rs, 1, halfOf, VELO_GRID);
  let deep = 0;
  for (const g of lay.values()) {
    const p = at(LEN + g.t - GRID_LINE, g.lat), w = where(p.x, p.z);
    assert.ok(w.din < -1 && w.dout < -1, `grid spot off the track: din ${w.din.toFixed(1)} dout ${w.dout.toFixed(1)}`);
    deep = Math.min(deep, g.t - GRID_LINE);
  }
  console.log(`grid of 30: all on the track, ${(-deep).toFixed(0)} m deep`);
}
// 9) one flagged vote among many drivers starts a velodrome race at once; a plain vote still waits for its share
{
  const w = world(8);
  w.msg(0, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.phase, 'idle', 'a plain vote of 1 in 8 waits');
  w.msg(1, { t: 'rv', on: 1, trk: 'velo' });
  assert.equal(w.desk.s.phase, 'on'); assert.equal(w.desk.s.trk, 'velo');
  const w2 = world(8); w2.L.city = 'tartu'; w2.desk = new RaceDesk(w2.L);
  w2.msg(0, { t: 'rv', on: 1, trk: 'velo' });
  assert.equal(w2.desk.s.phase, 'idle', 'not in Tartu');
  console.log('one ?vrace=1 vote starts a velodrome race');
}
// 10) no bus on the velodrome (Martin 3 Dec 2026): a bus driver's vote races them in the car they send (sw), or not at all
{
  const w = world(2, ['bus', 'w201']);
  w.msg(0, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.votes.p0, undefined, 'a bus with no other car named cannot vote');
  w.msg(0, { t: 'rv', on: 1, sw: 'f40' }); w.msg(1, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.phase, 'on', 'a race with the bus driver who named another car');
  assert.deepEqual(w.desk.s.racers.map((r) => r.car).sort(), ['f40', 'w201'], 'the bus driver races in the F40');
  const t = world(2, ['bus', 'bus']); t.L.city = 'tartu'; t.desk = new RaceDesk(t.L);
  assert.equal(t.desk.noRace('bus'), false, 'buses still race in Tartu');
  console.log('no bus on the velodrome: its driver races in the car named');
}
console.log('velo race: all good');
