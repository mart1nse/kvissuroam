// The drives of each car's three best drivers on each track (Martin 16 Dec 2026: "start recording top3 of all records
// per track and per car ... just in case sth needs to be removed in the future"): a room (a Lobby over node:sqlite)
// keeps a drive that held up while its lap is among the three best drivers' in its car, lets go of the ones pushed
// out, keeps those of laps taken off the board, fills the table once from what it had, and when a record is taken
// off serves the lap that moved up from there. Since 23 Dec 2026 ("start recording (and being able to view by everyone)
// top3 times on every track fro every car") the drag strip's three too, the times of GET /api/top say which can be
// watched, and the drives still among the velodrome's and the rallycross's logged ones are taken in once.
//   node tools/top-drives-test.mjs  (no server, a few seconds)
import { register } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d !== '' ? `  (${d})` : ''}`); };
globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n });
const db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const ctx = { id: idOf('lobby'), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
const env = { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
const now = new Date().toISOString(), day = now.slice(0, 10);
const put = (l) => sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', l.id, l.track || 'raadi', l.name, l.car || 'focus', l.ms, now, day, l.hold ?? null);
const bytes = (s) => new TextEncoder().encode(s);

// 1. a room from before (no top_drives): its record replay and a fast lap's painted-line drive are taken in once
let L = new Lobby(ctx, env);
db.exec('DROP TABLE top_drives');
put({ id: 1, name: 'A', ms: 100000 }); put({ id: 2, name: 'B', ms: 101000 }); put({ id: 3, name: 'a', ms: 99500 });
put({ id: 4, name: 'C', ms: 102000 }); put({ id: 5, name: 'D', ms: 103000 });
put({ id: 6, track: 'toomemagi', name: 'E', car: 'w201', ms: 160000 });
sql.exec('INSERT INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', 'raadi', 'focus', 99500, 'a', now, bytes('rec-a'));
sql.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data) VALUES (?, ?, ?, ?, ?, ?, ?)', now, 6, 'w201', 160000, 160000, 10, bytes('line-e'));
sql.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data) VALUES (?, ?, ?, ?, ?, ?, ?)', now, 5, 'focus', 103000, 99500, 10, bytes('line-d'));
L = new Lobby(ctx, env);
const rows = () => sql.exec('SELECT lap FROM top_drives ORDER BY lap').toArray().map((r) => r.lap).join(',');
check(rows() === '3,6', 'filled once from the record replay and a top lap\'s line drive, not from a lap outside the three', rows());
check(L.topLaps('raadi', 'focus').join(',') === '3,2,4', 'the three best drivers, one lap a name (A and a are one)', L.topLaps('raadi', 'focus').join(','));

// 2. drives as they hold up: kept while among the three, pushed out by a faster driver
const keep = (id, track = 'raadi', car = 'focus') => { const l = sql.exec('SELECT id, name, at, ms FROM laps WHERE id = ?', id).one(); L.keepTopDrive(l, track, car, l.ms, bytes(`drv-${id}`)); };
keep(2); keep(4);
check(rows() === '2,3,4,6', 'B and C kept', rows());
keep(5);
check(rows() === '2,3,4,6', 'D (fourth) not kept', rows());
put({ id: 7, name: 'F', ms: 99000 }); keep(7);
check(rows() === '2,3,6,7', 'F goes in first, C (now fourth) goes', rows());
put({ id: 8, name: 'B', ms: 98000 }); keep(8);
check(rows() === '3,6,7,8', 'B\'s faster lap replaces B\'s older one', rows());

// 3. the record taken off: its drive stays, the lap that moved up is watched from the three
sql.exec('UPDATE laps SET hold = 2 WHERE id = 8');
L.cache = L.rebuildBoard(); L.rpIndex = null;
const b = L.board();
check(b.raadi.allTime.find((r) => r.car === 'focus')?.ms === 99000, 'F\'s 1:39.00 is the record now');
check(b.rp.raadi?.focus === 99000, 'and the board offers it as a record with a replay', b.rp.raadi?.focus);
const get = async (q) => { const r = await L.fetch(new Request(`https://www.linnaring.com/api/replay?${q}`, { headers: { 'cf-connecting-ip': '10.1.2.3' } })); return { st: r.status, ms: r.headers.get('x-ms'), name: decodeURIComponent(r.headers.get('x-name') || ''), body: r.ok ? new TextDecoder().decode(await r.arrayBuffer()) : '' }; };
let g = await get('track=raadi&car=focus');
check(g.st === 200 && g.ms === '99000' && g.body === 'drv-7', 'GET the record\'s replay gives F\'s drive', `${g.st} ${g.ms} ${g.body}`);
g = await get('lap=8');
check(g.body === 'drv-8', 'B\'s drive (lap taken off) is still there by its lap', g.body);
keep(2);
check(rows().split(',').includes('8'), 'and stays after the next drive comes', rows());
g = await get('lap=3');
check(g.body === 'rec-a' && g.name === 'a', 'any of the three by lap id', `${g.body} ${g.name}`);
g = await get('lap=999');
check(g.st === 404, 'a lap with no drive kept: 404', g.st);
g = await get('track=toomemagi&car=w201');
check(g.st === 200 && g.body === 'line-e', 'a record with no replay of its own but a line drive is served from the three', `${g.st} ${g.body}`);

// 4. GET /api/top says which times can be watched (rp: the lap's id), and ?lap= gives the car, the controller and the splits
const top = async () => (await L.fetch(new Request('https://www.linnaring.com/api/top', { headers: { 'cf-connecting-ip': '10.1.2.3' } }))).json();
const reTop = () => { L.tops = null; };
sql.exec("UPDATE laps SET inp = 'gp', splits = '[30000,60000]', cp = 'x' WHERE id = 2");
reTop();
let t = (await top()).raadi.top.focus;
check(t.all.map((r) => `${r.name}:${r.rp || '-'}`).join(' ') === 'F:7 a:3 B:2 C:- D:-', 'the three with a drive kept carry its lap, the rest nothing', t.all.map((r) => `${r.name}:${r.rp || '-'}`).join(' '));
check(t.today.map((r) => r.rp || 0).join() === '7,3,2,0,0', 'and on today\'s list', t.today.map((r) => r.rp || 0).join());
let r = await L.fetch(new Request('https://www.linnaring.com/api/replay?lap=2', { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
check(r.headers.get('x-car') === 'focus' && r.headers.get('x-inp') === 'gp' && r.headers.get('x-splits') === '[30000,60000]' && r.headers.get('content-type') === 'application/octet-stream', 'a drive by its lap comes with the car, the controller and the splits', `${r.headers.get('x-car')} ${r.headers.get('x-inp')} ${r.headers.get('x-splits')}`);
put({ id: 9, name: 'G', ms: 99200 }); keep(9); reTop();
t = (await top()).raadi.top.focus;
check(t.all.map((x) => x.rp || 0).join() === '7,9,3,0,0', 'a new second place: its drive, and the one pushed out is offered no more', t.all.map((x) => x.rp || 0).join());

// 5. the drag strip: a race's replay is kept for each of its two drivers whose time is among their car's three best
const race = (id, l) => { sql.exec('INSERT INTO drag_hist (id, at, data) VALUES (?, ?, ?)', id, Date.now(), JSON.stringify({ at: now, l })); };
const run = (name, car, ms) => ({ name, car, et: ms / 1000, rt: 0.1 });
const data = (n) => JSON.stringify({ t0: -2, la: 0, a: `drv${n}`, b: null });
for (const [i, n, ms, car] of [[20, 'A', 11000], [21, 'B', 11100], [22, 'C', 11200], [23, 'D', 11300], [24, 'E', 12000, 'w201']]) put({ id: i, track: 'drag', name: n, ms, car: car || 'm3' });
race(1, [run('A', 'm3', 11000), run('B', 'm3', 11100)]); race(2, [run('C', 'm3', 11200), run('E', 'w201', 12000)]); race(3, [run('D', 'm3', 11300), run('X', 'm3', 10900)]);
check(L.dragBestKeep(1, data(1)) && L.dragBestKeep(2, data(2)), 'two races with times among the three: kept, and the board told');
check(!L.dragBestKeep(3, data(3)), 'a fourth place and a time that is not on the board: not kept');
const drag = () => sql.exec("SELECT lap FROM top_drives WHERE track = 'drag' ORDER BY lap").toArray().map((x) => x.lap).join();
check(drag() === '20,21,22,24', 'both cars of the first, both of the second', drag());
reTop();
t = (await top()).drag.top;
check(t.m3.all.map((x) => x.rp || 0).join() === '20,21,22,0' && t.w201.all[0].rp === 24, 'the drag times offered', JSON.stringify(t.m3.all.map((x) => x.rp || 0)));
r = await L.fetch(new Request('https://www.linnaring.com/api/replay?lap=21', { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
let j = await r.json();
check(r.headers.get('content-type') === 'application/json' && j.a === 'drv1' && j.e.l[1].name === 'B' && !r.headers.get('x-splits'), 'a drag time by its lap: the race as JSON with its entry');
r = await L.fetch(new Request('https://www.linnaring.com/api/replay?track=drag&car=m3', { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
check((await r.json()).e.l[0].name === 'A', 'the best one as before');
sql.exec('UPDATE laps SET hold = 2 WHERE id = 20'); L.cache = L.rebuildBoard(); L.rpIndex = null;
sql.exec("DELETE FROM replays WHERE track = 'drag'"); L.rpIndex = null;
r = await L.fetch(new Request('https://www.linnaring.com/api/replay?track=drag&car=m3', { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
j = await r.json();
check(L.board().rp.drag.m3 === 11100 && r.headers.get('x-ms') === '11100', 'the best one taken off: the one that moved up is watched', `${L.board().rp.drag.m3} ${r.headers.get('x-ms')}`);

// 6. once, in a room from before 23 Dec: the velodrome's logged drives (no lap's id on them) and the drag races still there
{
  const d2 = new DatabaseSync(':memory:');
  const sq = { exec: (q, ...a) => { const st = d2.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((x) => ({ ...x })) : (st.run(...a), [])); } };
  const c2 = { ...ctx, storage: { ...ctx.storage, sql: sq } };
  let M = new Lobby(c2, env);
  sq.exec("DELETE FROM meta WHERE k = 'top-drives-more'");
  const t0 = Date.parse('2026-12-07T18:00:00Z'), iso = (s) => new Date(t0 + s * 1000).toISOString();
  const lap = (id, track, name, car, ms, s) => sq.exec('INSERT INTO laps (id, track, name, car, ms, at, day) VALUES (?, ?, ?, ?, ?, ?, ?)', id, track, name, car, ms, iso(s), '2026-12-07');
  const line = (track, car, ms, s, d, part = null) => sq.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data, track, part) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', iso(s), -Math.round(1e6 * Math.random()) - 1, car, ms, ms, 10, bytes(d), track, part);
  lap(1, 'velo', 'A', 'm3', 13000, 0); lap(2, 'velo', 'B', 'm3', 13100, 60); lap(3, 'velo', 'C', 'm3', 13200, 120); lap(4, 'velo', 'D', 'm3', 13300, 180);
  lap(5, 'drag', 'A', 'm3', 11000, 0); lap(6, 'drag', 'B', 'm3', 11100, 0);
  line('velo', 'm3', 13000, 1, 'v1'); line('velo', 'm3', 13100, 4000, 'late'); line('velo', 'focus', 13100, 61, 'other car');
  line('velo', 'm3', 13200, 119, 'given up', 'off'); line('velo', 'm3', 13200, 121, 'v3'); line('velo', 'm3', 13300, 181, 'v4'); line('rx', 'm3', 13100, 62, 'other track');
  sq.exec('INSERT INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', 'drag', 'm3', 11000, 'A', iso(0), '{"a":"best"}');
  sq.exec('INSERT INTO drag_hist (id, at, data) VALUES (1, ?, ?)', t0, JSON.stringify({ l: [run('B', 'm3', 11100)] }));
  sq.exec('INSERT INTO drag_rp (id, at, keys, data) VALUES (1, ?, ?, ?)', t0, 'k', data(9));
  M = new Lobby(c2, env);
  const got = sq.exec('SELECT lap, data FROM top_drives ORDER BY lap').toArray().map((x) => `${x.lap}:${typeof x.data === 'string' ? JSON.parse(x.data).a : new TextDecoder().decode(x.data)}`).join(' ');
  check(got === '1:v1 3:v3 5:best 6:drv9', 'only the same car, time and track, right after the lap, a whole one; not the fourth', got);
  sq.exec('DELETE FROM top_drives'); M = new Lobby(c2, env);
  check(sq.exec('SELECT lap FROM top_drives').toArray().length === 0, 'and only once');
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
