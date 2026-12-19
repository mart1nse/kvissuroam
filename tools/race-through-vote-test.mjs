// Nobody left on the lap, yet no START vote (Martin 2026-12-01, Toomemägi: "race completed no active drivers, but
// cannot start race vote"; 2 of 8 finished, the rest out, the race clock running on). A racer whose connection has
// just dropped holds the race open for BACK_MS in case the page comes back (worker/race.js held()), and until 1 Dec the
// START vote opened only once half of the racers had finished. Now it opens as soon as every racer is finished or out.
//   node tools/race-through-vote-test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { RaceDesk } = await import(root + '/worker/race.js');

let clock = 1_800_000_000_000;
Date.now = () => clock;
const meta = {}, stats = [];
const sock = (id, drv = true) => ({ a: { id, name: id, car: 'w201', drv, at: clock }, ping: clock, send() {}, deserializeAttachment() { return this.a; }, serializeAttachment(a) { this.a = a; } });
let sockets = ['a', 'b', 'c', 'd', 'e', 'x', 'y'].map((id) => sock(id));
const lobby = () => ({
  meta: (k) => meta[k] ?? null, setMeta: (k, v) => { meta[k] = v; }, broadcast() {}, raceStat: (r) => stats.push(r),
  ctx: { getWebSockets: () => sockets, getWebSocketAutoResponseTimestamp: (ws) => new Date(ws.ping), storage: { setAlarm: () => Promise.resolve() } },
});
let desk = new RaceDesk(lobby());
const find = (id) => sockets.find((s) => s.a.id === id);
const alive = () => { for (const s of sockets) { s.ping = clock; s.a.at = clock; } };
const msg = (id, m) => { const ws = find(id); ws.a.at = clock; desk.message(ws, ws.a, m); };
const R = (id) => desk.s.racers.find((r) => r.id === id);
const kind = () => desk.view().vote.kind;
const ok = (what) => console.log('ok  ', what);

// a race of five; x and y drive about
const race = () => {
  for (const id of ['a', 'b', 'c', 'd']) msg(id, { t: 'rv', on: 1 });
  msg('e', { t: 'rj', on: 1 });
  assert.equal(desk.s.phase, 'on');
  assert.deepEqual(desk.s.racers.map((r) => r.id), ['a', 'b', 'c', 'd', 'e']);
  clock = desk.s.tGreen + 30000; alive(); desk.alarm();
};
race();
const first = desk.s.id;
assert.equal(kind(), 'restart', 'racing: only the racers may vote, to restart');
// two through (as the server takes a finish, settle()), two out off the track and on a short cut
clock += 140000; alive();
R('a').ms = 165000; R('b').ms = 170000;
msg('c', { t: 'rd', why: 'off' }); msg('d', { t: 'rd', why: 'cut' });
assert.equal(desk.s.phase, 'on');
assert.equal(kind(), 'restart', 'e still on the lap: no START vote (2 of 5 through)');
ok('one still on the lap: the race is theirs');
// e's connection drops: held open for e to come back, but nobody is on the lap any more
clock += 5000;
{ const ws = find('e'); sockets = sockets.filter((s) => s !== ws); desk.gone(ws.a, ws); }
// (not out at once: a blip of the connection is back within DROP_MS, 19 Dec 2026)
assert.ok(!R('e').out, 'e not out the moment the connection went');
assert.equal(kind(), 'restart', 'e gone a moment: the race is still theirs');
clock += 6500; alive(); desk.alarm();
assert.equal(R('e').out, 'left');
assert.equal(desk.s.phase, 'on', 'held open for e (BACK_MS)');
assert.equal(kind(), 'start', 'nobody on the lap: the START vote is open at once');
ok('everyone finished or out: START vote open while the race waits for a dropped racer');
// e comes back before a vote: on the lap again, the race is theirs again
clock += 3000;
{ const ws = sock('e'); sockets.push(ws); desk.back(ws.a); }
assert.ok(!R('e').out, 'e back in the race');
assert.equal(kind(), 'restart', 'e back: no START vote');
ok('the dropped racer comes back: the race is theirs again');
clock += 3000;
{ const ws = find('e'); sockets = sockets.filter((s) => s !== ws); desk.gone(ws.a, ws); }
// a blip: back within DROP_MS, never out, nothing flickers
clock += 1500;
{ const ws = sock('e'); sockets.push(ws); desk.back(ws.a); }
assert.ok(!R('e').out && !R('e').lt, 'back within a blip: never out');
assert.equal(kind(), 'restart');
ok('a blip of the connection: never out, the votes stay as they were');
clock += 3000;
{ const ws = find('e'); sockets = sockets.filter((s) => s !== ws); desk.gone(ws.a, ws); }
clock += 6500; alive(); desk.alarm();
assert.equal(kind(), 'start');
// three of the six drivers vote (needStart(6) = 3): a new race starts, and the old one went down as done
for (const id of ['x', 'y', 'a']) msg(id, { t: 'rv', on: 1 });
assert.equal(desk.s.phase, 'on');
assert.equal(desk.s.id, first + 1, 'a new race');
assert.deepEqual(desk.s.racers.map((r) => r.id).sort(), ['a', 'x', 'y']);
assert.equal(desk.s.last.id, first, 'the last race is the one just through');
assert.equal(desk.s.last.racers.find((r) => r.id === 'a').ms, 165000);
assert.equal(stats.at(-1).end, 'done', 'counted as done, not as a restart');
ok('the vote starts a new race; the last one stays as it came out, counted as done');

// After a deploy (the server starts with no sockets) the racers are all 'left' for a moment on their way back: no
// START vote then, however few are left on the lap
{
  desk.close('restart', clock);
  sockets = ['a', 'b', 'c', 'd', 'e', 'x', 'y'].map((id) => sock(id));
  clock += 60000; alive();
  race();
  for (const ws of [...sockets]) { sockets = sockets.filter((s) => s !== ws); desk.gone(ws.a, ws); }
  assert.ok(desk.s.racers.every((r) => !r.out && r.lt), 'gone with their connections, not out yet (DROP_MS)');
  sockets = []; clock += 1;
  desk = new RaceDesk(lobby());
  clock += 2000;
  for (const id of ['x', 'y']) { const ws = sock(id); sockets.push(ws); desk.back(ws.a); }
  assert.equal(desk.s.phase, 'on');
  assert.equal(kind(), 'restart', 'just after a restart of the server: the racers may yet come back, no START vote');
  ok('just after a deploy: no START vote while the racers come back');
}

// START votes cast in the race's second half carry on when the race closes (Martin 9 Dec 2026, 20:33: "all tartu race
// votes went to zero right now": closing the race wiped them, and the vote began again at 0)
{
  desk.close('restart', clock); desk.save();
  sockets = ['a', 'b', 'c', 'd', 'e', 'x', 'y'].map((id) => sock(id));
  desk = new RaceDesk(lobby());
  clock += 60000; alive();
  race();
  clock += 140000; alive();
  R('a').ms = 165000; R('b').ms = 170000; R('c').ms = 172000;
  desk.check(clock);
  assert.equal(kind(), 'start', 'three of five through: the START vote is open');
  msg('x', { t: 'rv', on: 1 }); msg('a', { t: 'rv', on: 1 });
  assert.equal(desk.view().vote.ids.length, 2);
  // d asks for a restart meanwhile? no: only START is open now. d and e finish: the race closes as done
  R('d').ms = 180000; R('e').ms = 181000;
  clock += 1000; alive(); desk.check(clock);
  assert.equal(desk.s.phase, 'idle', 'all through: the race is over');
  assert.deepEqual(desk.view().vote.ids.sort(), ['a', 'x'], 'the two START votes are still in');
  assert.equal(kind(), 'start');
  // seven on the map need 4 (needStart): y and b make it, with the two from the race
  msg('y', { t: 'rv', on: 1 });
  assert.equal(desk.s.phase, 'idle', 'three of four');
  msg('b', { t: 'rv', on: 1 });
  assert.equal(desk.s.phase, 'on', 'the votes from the race count: four in, a new race');
  assert.deepEqual(desk.s.racers.map((r) => r.id).sort(), ['a', 'b', 'x', 'y']);
  ok('START votes cast near the end of a race carry on when it closes');
  // a RESTART vote goes with its race
  clock = desk.s.tGreen + 30000; alive(); desk.alarm();
  msg('a', { t: 'rv', on: 1 });
  assert.equal(desk.s.votes.a?.k, 'restart');
  desk.close('time', clock);
  assert.ok(!desk.s.votes.a, 'the restart vote is gone with the race');
  ok('a restart vote does not carry on');
}
