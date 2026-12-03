// Velodrome races at their edges (3 Dec 2026, a test round after they went live): the server's side (worker/race.js,
// worker/velofollow.js) with drives along the course as tools/velo-race-test.mjs makes them, and what goes wrong in
// play: gaps in the positions, a deploy mid-race (the server starts again from what it wrote down), penalties on the
// last lap, a loop longer than owed, a late joiner, thirty racers, a spin, a finish claimed early.
//   node tools/velo-race-edge-test.mjs        (a few seconds, no server): the server's side (worker/race.js with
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

// a race of the drives, step by step: skip(i, k) true = that place never reaches the server; at(k) runs before step k
function run2(w, plans, { skip = () => false, at: hook = () => {} } = {}) {
  const go = w.desk.s.tGreen;
  for (; clock < go; clock += 100) for (let i = 0; i < plans.length; i++) if (plans[i] && !plans[i].late) w.pose(i, plans[i].path[0]);
  clock = go;
  const steps = Math.max(...plans.filter(Boolean).map((p) => p.path.length + (p.k0 || 0))) + 50;
  for (let k = 0; k < steps; k++, clock += 100) {
    hook(k);
    for (let i = 0; i < plans.length; i++) {
      const pl = plans[i];
      if (!pl) continue;
      const kk = k - (pl.k0 || 0);
      if (kk < 0) { if (pl.late && kk >= -40) w.pose(i, pl.path[0]); continue; }
      for (const [k1, l] of pl.loops || []) if (k1 === kk) w.msg(i, { t: 'rl', ...l });
      if (kk < pl.path.length && !skip(i, kk)) w.pose(i, pl.path[kk]);
      if (kk === pl.fin) w.msg(i, { t: 'rf', ms: pl.fin * 100 - 30 + (pl.k0 ? 0 : 0) });
    }
    if (k % 20 === 0) w.desk.alarm();
  }
  return plans.map((_, i) => w.racer(i));
}
const report = [];
function check(name, fn) {
  try { const r = fn(); report.push(['ok  ', name, r || '']); }
  catch (e) { report.push(['FAIL', name, e.message.replace(/\n/g, ' ').slice(0, 400)]); }
}

// A) a gap of 1 s in the positions at speed (the network or a page hitch), mid-lap: still in
check('1 s gap at 28 m/s mid-lap', () => {
  const w = fresh(2, ['f40', 'f40']);
  const a = drive(gridSpot(w, 'p0'), { v: 28 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b], { skip: (i, k) => i === 0 && k >= 300 && k < 310 });
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  return `${ra.ms} ms`;
});
check('0.6 s gap at 28 m/s mid-lap', () => {
  const w = fresh(2, ['f40', 'f40']);
  const a = drive(gridSpot(w, 'p0'), { v: 28 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b], { skip: (i, k) => i === 0 && k >= 300 && k < 306 });
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''}`);
  return `${ra.ms} ms`;
});
// B) a gap of 3 s across the finish line
check('3 s gap across the finish line', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 24 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b], { skip: (i, k) => i === 0 && k >= a.fin - 15 && k < a.fin + 15 });
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  return `${ra.ms} ms for ${a.fin * 100}`;
});
// C) a deploy mid-race: the server starts again from what it wrote down, its memory of the laps gone
for (const [kd, kg] of [[200, 20], [333, 20], [517, 20], [260, 60], [410, 80]]) check(`deploy mid-race at ${kd / 10} s, ${kg / 10} s down`, () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 24 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra, rb] = run2(w, [a, b], { skip: (i, k) => k >= kd && k < kd + kg, at: (k) => { if (k === kd + kg) { w.desk = new RaceDesk(w.L); } if (k > kd + kg && !w.seenOut) for (const r of w.desk.s.racers) if (r.out) { w.seenOut = `${r.id} out ${r.out} ${r.vc || ''} at ${k}`; } } });
  if (w.seenOut) throw new Error(w.seenOut + JSON.stringify(w.refused));
  if (!ra || !rb) throw new Error(`racers gone: phase ${w.desk.s.phase} last ${JSON.stringify(w.desk.s.last?.racers)} racers ${JSON.stringify(w.desk.s.racers.map((r) => [r.id, r.out, r.ms]))}`);
  assert.equal(ra.out, null, `p0 out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  assert.equal(rb.out, null, `p1 out ${rb.out} ${rb.vc || ''}`);
  return `${ra.ms} / ${rb.ms} ms`;
});
// D) a penalty on the last lap past the home straight's middle: added at the finish
check('cut on the last lap, not served: added', () => {
  const w = fresh(2);
  const cut = (s, lap) => (lap === 4 && s > 150 && s < 158 ? -(at(s).hw + 0.2) : null);
  const a = drive(gridSpot(w, 'p0'), { ex: cut }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b]);
  assert.equal(ra.out, null); assert.equal(ra.pa, 2);
  return `pa ${ra.pa}`;
});
// E) a loop longer than owed: the extra is not a credit for a later penalty
check('loop over-long is not credit for the next penalty', () => {
  const w = fresh(2);
  const cut = (s, lap) => ((lap === 1 || lap === 3) && s > 150 && s < 158 ? -(at(s).hw + 0.2) : null);
  const base = drive(gridSpot(w, 'p0'), { ex: cut }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  let kIn = base.path.findIndex((p, k) => { const n = nearest(p[0], p[1]); return n.s > 320 && n.s < 330 && k > 300; });
  const p0 = base.path[kIn], p1 = base.path[kIn + 1], yaw = Math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]));
  const l = { x: p0[0], z: p0[1], y: 0, yaw, R: 6, n: 2, T: 5000 }, o = {};
  const loopPath = [];
  for (let t = 100; t < l.T; t += 100) { loopPose(l, t / l.T, o); loopPath.push([o.x, o.z, o.y]); }
  loopPath.push([p0[0], p0[1], 0]);
  const path = [...base.path.slice(0, kIn + 1), ...loopPath, ...base.path.slice(kIn + 1)];
  const [ra] = run2(w, [{ path, fin: base.fin + loopPath.length, loops: [[kIn + 1, l]] }, b]);
  assert.equal(ra.out, null, JSON.stringify(w.refused));
  assert.equal(ra.pa, 2, `second +2 never served, added ${ra.pa}`);
  return `pa ${ra.pa}`;
});
// F) a late joiner after the lights: their own start from the grid, time counted from the race's lights
check('late joiner 8 s after the lights', () => {
  const w = fresh(3);
  w.racer(2) && w.desk.s.racers.splice(w.desk.s.racers.findIndex((r) => r.id === 'p2'), 1);
  const a = drive(gridSpot(w, 'p0'), { v: 24 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  let c = null;
  const plans = [a, b, null];
  run2(w, plans, { at: (k) => {
    if (k === 80) {
      w.msg(2, { t: 'rj', on: 1 });
      const r = w.desk.s.racers.find((x) => x.id === 'p2');
      assert.ok(r?.late, 'joined late');
      c = drive(gridSpot(w, 'p2'), { v: 22 }); c.k0 = 80 + 25; c.late = true; plans[2] = c;
    }
  } });
  const rc = w.racer(2);
  assert.equal(rc.out, null, `late out ${rc.out} ${JSON.stringify(w.refused)}`);
  return `${rc.ms} ms`;
});
// G) thirty racers, all honest: all finish; the server's time per position
check('30 racers', () => {
  const w = world(30);
  w.begin();
  const plans = [];
  for (let i = 0; i < 30; i++) plans.push(drive(gridSpot(w, `p${i}`), { v: 18 + (i % 7) }));
  const t0 = performance.now(); let n = 0;
  const realNow = Date.now;
  const rs = run2(w, plans);
  const out = rs.filter((r) => r.out || r.ms == null);
  assert.equal(out.length, 0, out.map((r) => `${r.id} ${r.out} ${r.vc || ''}`).join(', ') + ' ' + JSON.stringify(w.refused.slice(0, 3)));
  return `${((performance.now() - t0) / 1000).toFixed(1)} s for the whole race`;
});
// H) a spin: the car goes back 8 m and on again
check('no gap at 28 m/s (f40)', () => {
  const w = fresh(2, ['f40', 'f40']);
  const a = drive(gridSpot(w, 'p0'), { v: 28 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b]);
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
});
check('spin, 8 m back and on', () => {
  const w = fresh(2);
  const base = drive(gridSpot(w, 'p0'), { v: 20 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const k = 400, p = base.path;
  const back = [];
  for (let j = 1; j <= 8; j++) back.push(p[k - Math.round(j / 2)]);
  for (let j = 8; j >= 1; j--) back.push(p[k - Math.round(j / 2)]);
  const path = [...p.slice(0, k), ...back, ...p.slice(k)];
  const [ra] = run2(w, [{ path, fin: base.fin + back.length }, b]);
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc}`);
});
// I) a finish word before the laps are done: not counted, and the race goes on for the other
check('finish claimed after 3 laps', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 24, laps: 3 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  a.fin = Math.max(a.fin, 360);
  const [ra, rb] = run2(w, [a, b]);
  assert.equal(ra.ms ?? null, null, `taken ${ra.ms}`);
  assert.equal(rb.out, null);
  return `p0 ${ra.out}`;
});
// J) gaps over 1.5 s (the server's "found again" path) at places round the lap, and one across the line mid-race
for (const k0 of [150, 190, 230, 270, 310, 350]) check(`2 s gap from ${k0 / 10} s`, () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 22 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra] = run2(w, [a, b], { skip: (i, k) => i === 0 && k >= k0 && k < k0 + 20 });
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  return `${ra.ms} ms`;
});
for (const [g, nm] of [[10, '2 s'], [25, '5 s']]) check(`${nm} gap across the line after lap 2`, () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 22 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const kl = a.path.findIndex((p, k) => k > 200 && nearest(p[0], p[1]).s < 5 && nearest(a.path[k - 1][0], a.path[k - 1][1]).s > 300 && k > 300);
  const [ra] = run2(w, [a, b], { skip: (i, k) => i === 0 && k >= kl - g && k < kl + g });
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  return `${ra.ms} ms (line at step ${kl})`;
});

// K) a deploy while a racer is in a penalty loop: the loop still served once seen back down
check('deploy during a penalty loop', () => {
  const w = fresh(2);
  const cut = (s, lap) => (lap === 1 && s > 150 && s < 158 ? -(at(s).hw + 0.2) : null);
  const base = drive(gridSpot(w, 'p0'), { ex: cut }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const kIn = base.path.findIndex((p, k) => { const n = nearest(p[0], p[1]); return n.s > 320 && n.s < 330 && k > 250; });
  const p0 = base.path[kIn], p1 = base.path[kIn + 1], yaw = Math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]));
  const l = { x: p0[0], z: p0[1], y: 0, yaw, R: 6, n: 1, T: 2000 }, o = {};
  const loopPath = [];
  for (let t = 100; t < l.T; t += 100) { loopPose(l, t / l.T, o); loopPath.push([o.x, o.z, o.y]); }
  loopPath.push([p0[0], p0[1], 0]);
  const path = [...base.path.slice(0, kIn + 1), ...loopPath, ...base.path.slice(kIn + 1)];
  const kd = kIn + 8;
  const [ra] = run2(w, [{ path, fin: base.fin + loopPath.length, loops: [[kIn + 1, l]] }, b], { at: (k) => { if (k === kd) w.desk = new RaceDesk(w.L); } });
  assert.equal(ra.out, null, `${ra.out} ${JSON.stringify(w.refused)}`);
  assert.equal(ra.pa, undefined, `loop served across the deploy (added ${ra.pa})`);
});
// L) +2 that goes deeper (+5 in all), one loop of 5 s (two times round): nothing added
check('+2 deepened to +5, one 5 s loop', () => {
  const w = fresh(2);
  const cut = (s, lap) => (lap === 1 && s > 150 && s < 158 ? -(at(s).hw + 1 + (s - 150) * 0.15) : null);
  const base = drive(gridSpot(w, 'p0'), { ex: cut }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const kIn = base.path.findIndex((p, k) => { const n = nearest(p[0], p[1]); return n.s > 320 && n.s < 330 && k > 250; });
  const p0 = base.path[kIn], p1 = base.path[kIn + 1], yaw = Math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]));
  const l = { x: p0[0], z: p0[1], y: 0, yaw, R: 6, n: 2, T: 5000 }, o = {};
  const loopPath = [];
  for (let t = 100; t < l.T; t += 100) { loopPose(l, t / l.T, o); loopPath.push([o.x, o.z, o.y]); }
  loopPath.push([p0[0], p0[1], 0]);
  const path = [...base.path.slice(0, kIn + 1), ...loopPath, ...base.path.slice(kIn + 1)];
  const [ra] = run2(w, [{ path, fin: base.fin + loopPath.length, loops: [[kIn + 1, l]] }, b]);
  assert.equal(ra.out, null, `${ra.out} ${JSON.stringify(w.refused)}`);
  assert.equal(w.desk.s.last.racers.find((x) => x.id === 'p0').pa, undefined, `added ${ra.pa}`);
  return `server owed ${ra.vj?.pen ?? '?'}`;
});
// M) the race at 3:00 with one through and one still going: results kept, the one going out of time, next grid
check('closed at 3:00 with one through', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 24 }), b = drive(gridSpot(w, 'p1'), { v: 8 });
  run2(w, [a, b]);
  clock = w.desk.s.tGreen + 3 * 60000 + 100; w.desk.alarm();
  const L = w.desk.s.last;
  assert.equal(w.desk.s.phase, 'idle');
  assert.ok(L.racers.find((x) => x.id === 'p0').ms > 0);
  assert.equal(L.racers.find((x) => x.id === 'p1').out, 'time');
  assert.deepEqual(w.desk.s.lastV, ['p1', 'p0']);
  return `p1 ${L.racers.find((x) => x.id === 'p1').out}`;
});
// N) a restart vote mid-race: the new race on the velodrome, its grid in the order it had
check('restart vote mid-race', () => {
  const w = fresh(3);
  clock = w.desk.s.tGreen + 20000;
  const id0 = w.desk.s.id;
  for (let i = 0; i < 3 && w.desk.s.id === id0; i++) w.msg(i, { t: 'rv', on: 1 });
  assert.equal(w.desk.s.id, id0 + 1, JSON.stringify({ ph: w.desk.s.phase, r: w.desk.s.racers.map((r) => [r.id, r.out]), v: w.desk.view().vote }));
  for (let i = 0; i < 3; i++) if (!w.desk.s.racers.some((r) => r.id === `p${i}`)) w.msg(i, { t: 'rj', on: 1 });
  assert.equal(w.desk.s.racers.length, 3);
  assert.ok(w.desk.s.racers.every((r) => Number.isFinite(r.gk)), 'grid places from the race restarted');
});
// O) standing still 20 s mid-race: out ('still'); the other finishes and the race closes
check('stood still mid-race', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 22 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const k = 300, stop = Array.from({ length: 230 }, () => a.path[k]);
  const pa = [...a.path.slice(0, k), ...stop];
  const [ra, rb] = run2(w, [{ path: pa, fin: -1 }, b]);
  assert.equal(ra.out, 'still'); assert.ok(rb.ms > 0);
  assert.equal(w.desk.s.phase, 'idle');
});
// P) wrong way: turned round and 30 m back: out
check('turned round, 30 m back: out', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 20 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const k = 300, back = Array.from({ length: 15 }, (_, j) => a.path[k - j]);
  const [ra] = run2(w, [{ path: [...a.path.slice(0, k), ...back, ...a.path.slice(k - 15)], fin: a.fin + 30 }, b]);
  assert.equal(ra.out, 'cut');
  return ra.vc;
});
// Q) the racer leaves (rd quit) mid-race; the other finishes and the race closes at once
check('quit mid-race, the other finishes', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 22 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const [ra, rb] = run2(w, [{ path: a.path.slice(0, 200), fin: -1 }, b], { at: (k) => { if (k === 201) w.msg(0, { t: 'rd', why: 'quit' }); } });
  assert.equal(ra.out, 'quit'); assert.ok(rb.ms > 0);
  assert.equal(w.desk.s.phase, 'idle');
});
// R) a page that reloaded mid-race: its car back at the garage spot far away, the server's laps run on; it must not
// hold the race open to 3:00 once the rest are through
check('page reloaded mid-race (car far away, no finish word)', () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 22 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const away = Array.from({ length: 900 }, () => [-962, 52.5, 0]);
  const pa = [...a.path.slice(0, 200), ...away];
  const [ra, rb] = run2(w, [{ path: pa, fin: -1 }, b]);
  const closedAt = w.desk.s.phase === 'idle' ? 'closed' : 'still open';
  assert.ok(rb.ms > 0);
  assert.equal(ra.out, 'velo', 'out as off the velodrome');
  assert.equal(w.desk.s.phase, 'idle', `race ${closedAt}, p0 ${ra.out}`);
  return `p0 ${ra.out}`;
});
// S) the page's own word for off the velodrome is kept as that (it was taken as retired)
check('rd velo kept', () => {
  const w = fresh(2);
  clock = w.desk.s.tGreen + 5000;
  w.msg(0, { t: 'rd', why: 'velo' });
  assert.equal(w.racer(0).out, 'velo');
});
// T) R mid-race: back to a spot about 3 s before (the game's own R), and on from there: still racing (page: R is not
// judged across, racemode.js VJ_HOP), nothing gained
for (const [k0, nm] of [[300, 'on a straight'], [345, 'in a bend'], [420, 'other bend']]) check(`R back 3 s ${nm}`, () => {
  const w = fresh(2);
  const a = drive(gridSpot(w, 'p0'), { v: 20 }), b = drive(gridSpot(w, 'p1'), { v: 18 });
  const path = [...a.path.slice(0, k0), ...a.path.slice(k0 - 30)];
  const [ra] = run2(w, [{ path, fin: a.fin + 30 }, b]);
  assert.equal(ra.out, null, `out ${ra.out} ${ra.vc || ''} ${JSON.stringify(w.refused)}`);
  return `${ra.ms} ms`;
});
console.log(report.map((r) => r.join('  ')).join('\n'));
if (report.some((r) => r[0] === 'FAIL')) process.exit(1);
console.log('velo race edges: all good');
