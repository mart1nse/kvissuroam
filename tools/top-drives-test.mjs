// The drives of each car's three best drivers on each track (Martin 16 Dec 2026: "start recording top3 of all records
// per track and per car ... just in case sth needs to be removed in the future"): a room (a Lobby over node:sqlite)
// keeps a drive that held up while its lap is among the three best drivers' in its car, lets go of the ones pushed
// out, keeps those of laps taken off the board, fills the table once from what it had, and when a record is taken
// off serves the lap that moved up from there.   node tools/top-drives-test.mjs  (no server, a few seconds)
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
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
