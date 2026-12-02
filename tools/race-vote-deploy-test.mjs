// Start votes through a deploy or a dropped connection (Martin 2 Dec 2026: "votes start again from 0 time to time").
// A deploy drops every page's connection; each close took that player's START vote away, so after every deploy the
// vote began at 0. A start vote now stays while its voter is away (it does not count meanwhile) and counts again
// when the page is back; it still lapses after VOTE_MS. A driver going off the map still takes theirs.
//   node tools/race-vote-deploy-test.mjs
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
const meta = {};
const sock = (id) => ({ a: { id, name: id, car: 'w201', drv: true, at: clock }, ping: clock, send() {}, deserializeAttachment() { return this.a; }, serializeAttachment(a) { this.a = a; } });
const all = ['a', 'b', 'c', 'd', 'e', 'f'].map(sock);
let sockets = [...all];
const L = {
  meta: (k) => meta[k] ?? null, setMeta: (k, v) => { meta[k] = v; }, broadcast() {},
  ctx: { getWebSockets: () => sockets, getWebSocketAutoResponseTimestamp: (ws) => new Date(ws.ping), storage: { setAlarm: () => Promise.resolve() } },
};
let desk = new RaceDesk({ ...L, ctx: { ...L.ctx } });
const find = (id) => all.find((s) => s.a.id === id);
const msg = (id, m) => { const ws = find(id); ws.a.at = clock; desk.message(ws, ws.a, m); };
const votes = () => desk.view ? desk.view(clock).vote : null;
const tally = () => desk.ballot(clock);

// six on the map: a start needs 3 (needStart). a and b vote.
msg('a', { t: 'rv', on: 1 }); clock += 1000; msg('b', { t: 'rv', on: 1 });
assert.equal(desk.s.phase !== 'on', true, 'two of six: no race yet');
assert.ok(desk.s.votes.a && desk.s.votes.b);

// the deploy: every connection closes (the old lobby hears it), the new one reads the race back from storage
clock += 5000;
for (const ws of all) desk.gone(ws.a, ws);
assert.ok(desk.s.votes.a && desk.s.votes.b, 'the start votes stay through the closes');
sockets = [];
desk = new RaceDesk({ ...L, ctx: { ...L.ctx } });
assert.ok(desk.s.votes.a && desk.s.votes.b, 'and are read back');
// the pages are back 2 s later, and c votes: three of six, the race is on
clock += 2000; sockets = [...all];
for (const ws of all) ws.a.at = clock;
msg('c', { t: 'rv', on: 1 });
assert.equal(desk.s.phase, 'on', 'the votes from before the deploy count again');
assert.deepEqual(desk.s.racers.map((r) => r.id).sort(), ['a', 'b', 'c']);

// a voter whose page does not come back does not count, and the vote lapses after VOTE_MS as any vote does
const meta2 = {};
const L2 = { ...L, meta: (k) => meta2[k] ?? null, setMeta: (k, v) => { meta2[k] = v; } };
sockets = [...all];
for (const ws of all) ws.a.at = clock;
desk = new RaceDesk({ ...L2, ctx: { ...L2.ctx } });
msg('a', { t: 'rv', on: 1 }); msg('b', { t: 'rv', on: 1 });
desk.gone(find('b').a, find('b')); sockets = all.filter((s) => s.a.id !== 'b');
msg('c', { t: 'rv', on: 1 });
assert.notEqual(desk.s.phase, 'on', "b is away: b's vote does not count");
clock += 121000; for (const ws of sockets) ws.a.at = clock;
desk.lapse(clock);
assert.ok(!desk.s.votes.b, 'it lapses');
console.log('race vote through a deploy: ok');
