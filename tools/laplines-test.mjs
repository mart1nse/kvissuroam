// Fast Toomemägi laps' drives for the painted racing line (src/race/laplines.js; Martin 27 Nov 2026).
// 1) The server (a Lobby over node:sqlite): a drive is kept only for a lap it has from that ticket, on the board and
//    at most 5 % slower than its car's best (20 % until LINE_WIDE.until, never a Rocket), once a lap; its head must be that lap's; GET /api/lines counts and gives
//    the rows back; 410 once there are enough.
// 2) With the dev server (npx vite --port 5198), unless browser=0: a page with ?linelog=1 drives two Toomemägi laps
//    through the lap's own timer against a made-up server, one fast and one slow: only the fast one's drive is sent,
//    once the lap is stored; how long the page was busy packing it.
//    With city=tallinn the page is Tallinn's: since 2 Dec 2026 (LINE_TALLINN false) it sends nothing; before, both laps' drives went to Tallinn's lobby.
//    With city=rapla the page is Rapla's (behind ?rapla=1; Martin 13 Dec 2026: "oh start logging the line too"): every
//    lap's drive goes to Rapla's lobby, a slow lap's too, and a lap given up after 20 s (not one given up after 3 s).
//   node tools/laplines-test.mjs [base=http://localhost:5198] [browser=0] [city=tallinn|rapla]
import assert from 'node:assert/strict';
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');
const { pack, unpack, unb64, FIELDS } = await import(root + '/src/race/replay.js');
const { LINES_MAX, LINE_TALLINN, lineWorth, PART_HOUR, LINE_VELO, VELO_HOUR, LINE_RX, RX_HOUR, LINE_RAPLA, RAPLA_HOUR, RAPLA_PART_S } = await import(root + '/src/race/laplines.js');

// ---- 1) the server
globalThis.WebSocketRequestResponsePair = class {};
const db = new DatabaseSync(':memory:');
const sql = { exec: (q, ...a) => { const st = db.prepare(q); const rows = /^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), []); return { toArray: () => rows, one: () => rows[0] }; } };
const ctxDO = { storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
const L = new Lobby(ctxDO, { STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
const at = new Date().toISOString();
const lap = (sid, car, ms, pen = null, hold = null) => sql.exec('INSERT INTO laps (track, name, car, ms, at, day, sid, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', 'toomemagi', 'T', car, ms, at, at.slice(0, 10), sid, pen, hold);
const sid = (k) => k.toString(16).padStart(16, '0');
lap(sid(1), 'impreza', 157000);              // the record
lap(sid(2), 'impreza', 164000);              // 4.5 % slower
lap(sid(3), 'impreza', 197000);              // 25 % slower
lap(sid(4), 'impreza', 150000, null, 2);     // taken off the board
lap(sid(5), 'audi200', 172000, 5);           // its car's record, 5 s of it a crash
lap(sid(6), 'impreza', 158000, null, null);
sql.exec("INSERT INTO laps (track, name, car, ms, at, day, sid) VALUES ('raadi', 'T', 'impreza', 110000, ?, ?, ?)", at, at.slice(0, 10), sid(7));
const ticket = async (k) => { const t0 = (Date.now() - 5000).toString(36), s = sid(k); return `${t0}.${s}.${await L.sign(`${t0}.${s}`)}`; };
const drive = (ms) => {                                       // a lap's drive as replay.js keeps it
  const n = Math.floor(ms / 100) + 1, data = new Int32Array(n * FIELDS);
  for (let i = 0; i < n; i++) { data[i * FIELDS] = Math.round(1000 * Math.cos(i / 300)); data[i * FIELDS + 1] = Math.round(1000 * Math.sin(i / 300)); data[i * FIELDS + 16] = i % 40 < 3 ? 6 : 0; }
  return { n, ms, data };
};
let ipN = 0;
const post = async (body, ip = `10.0.0.${++ipN}`) => {
  const r = await L.fetch(new Request('https://x/api/line', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': ip }, body: JSON.stringify(body) }));
  return [r.status, (await r.json()).error || 'ok'];
};
const get = async (q = '') => (await L.fetch(new Request(`https://x/api/lines${q}`, { headers: { 'cf-connecting-ip': 'reader' } }))).json();
const z157 = await pack(drive(157000));
console.log('a lap of 2:37 packed', z157.length, 'characters');
assert.ok(z157.length < 60000);
assert.deepEqual(await post({ k: await ticket(1), car: 'impreza', ms: 157000, z: z157 }), [200, 'ok'], 'the record');
assert.deepEqual(await post({ k: await ticket(1), car: 'impreza', ms: 157000, z: z157 }), [200, 'ok'], 'the same again: ok');
assert.deepEqual(await post({ k: await ticket(2), car: 'impreza', ms: 164000, z: await pack(drive(164000)) }), [200, 'ok'], '4.5 % slower');
assert.deepEqual(await post({ k: await ticket(3), car: 'impreza', ms: 197000, z: await pack(drive(197000)) }), [400, 'not fast enough'], '25 % slower');
assert.deepEqual(await post({ k: await ticket(4), car: 'impreza', ms: 150000, z: await pack(drive(150000)) }), [400, 'no such lap'], 'off the board');
assert.deepEqual(await post({ k: await ticket(5), car: 'audi200', ms: 172000, z: await pack(drive(167000)) }), [200, 'ok'], 'penalty seconds: the drive is the clock\'s time');
assert.deepEqual(await post({ k: await ticket(6), car: 'impreza', ms: 158000, z: await pack(drive(150000)) }), [400, 'invalid'], 'a drive of another length');
assert.deepEqual(await post({ k: await ticket(2), car: 'audi200', ms: 164000, z: z157 }), [400, 'no such lap'], 'another car');
assert.deepEqual(await post({ k: (await ticket(6)).replace(/.$/, 'x'), car: 'impreza', ms: 158000, z: await pack(drive(158000)) }), [400, 'invalid'], 'a made-up ticket');
assert.deepEqual(await post({ k: await ticket(7), car: 'impreza', ms: 110000, z: await pack(drive(110000)) }), [400, 'no such lap'], 'a Raadi run (a Toomemägi time since the floor went to 1:30, #1165)');
assert.deepEqual(await post({ v: 1, track: 'raadi', car: 'impreza', n: 900, z: 'H4sIAAAA' }), [410, 'gone'], 'an old page\'s Raadi run');
const c = await get();
assert.deepEqual([c.total, c.max, c.cars], [3, LINES_MAX, { impreza: 2, audi200: 1 }]);
const rows = (await get('?after=0&limit=2')).rows;
assert.deepEqual(rows.map((r) => [r.car, r.ms, r.best, r.n]), [['impreza', 157000, 157000, 1571], ['impreza', 164000, 157000, 1641]]);
const back = await unpack(unb64(rows[0].z));
assert.equal(back.n, 1571); assert.equal(back.frames[40][16], 0.6, 'the slides come back');
assert.equal((await get(`?after=${rows[1].id}`)).rows.length, 1);
// rate: 20 an hour from one address
for (let i = 0; i < 20; i++) await post({}, 'busy');
assert.equal((await post({}, 'busy'))[0], 429);
// enough
L.lineN = LINES_MAX;
assert.deepEqual(await post({ k: await ticket(6), car: 'impreza', ms: 158000, z: await pack(drive(158000)) }), [410, 'enough']);
L.lineN = null;
const LATER = Date.parse('2026-12-01T00:00:00Z'), WIDE = Date.parse('2026-11-29T08:00:00Z');
assert.ok(lineWorth(164850, 157000, 'w201', LATER) && !lineWorth(164851, 157000, 'w201', LATER) && !lineWorth(160000, undefined, 'w201', LATER));
assert.ok(lineWorth(188400, 157000, 'w201', WIDE) && !lineWorth(188401, 157000, 'w201', WIDE) && !lineWorth(157000, 157000, 'rocket', WIDE) && !lineWorth(157000, 157000, 'rocket', LATER));
// Tallinn's lobby (Pirita-Kose, Martin 28 Nov: every lap of his test runs): a slow lap too, and one the server did not keep
L.city = 'tallinn';
if (LINE_TALLINN) {
  assert.deepEqual(await post({ k: await ticket(3), car: 'impreza', ms: 197000, z: await pack(drive(197000)) }), [200, 'ok'], 'Tallinn: 25 % slower');
  assert.deepEqual(await post({ k: await ticket(9), car: 'impreza', ms: 200000, z: await pack(drive(200000)) }), [200, 'ok'], 'Tallinn: a lap not kept');
  assert.deepEqual(await post({ k: await ticket(4), car: 'impreza', ms: 150000, z: await pack(drive(150000)) }), [400, 'no such lap'], 'Tallinn: off the board still not');
  assert.deepEqual(await post({ k: await ticket(9), car: 'impreza', ms: 200000, z: await pack(drive(190000)) }), [400, 'invalid'], 'Tallinn: a drive of another length');
  assert.deepEqual((await get('?after=0&limit=60')).rows.slice(-2).map((r) => [r.ms, r.lap < 0]), [[197000, false], [200000, true]]);
  // laps given up there (Martin 1 Dec 2026: "log pirita trajectori info from non completed laps"): their drive so far
  const partOf = async (ms, part = 'off', ip = 'driver') => post({ k: await ticket(9), car: 'impreza', ms, part, z: await pack(drive(ms)) }, ip);
  assert.deepEqual(await partOf(42000), [200, 'ok'], 'Tallinn: a lap given up after 42 s');
  assert.deepEqual(await partOf(42000, 'jump'), [200, 'ok'], 'Tallinn: the same length again (another one)');
  assert.deepEqual(await partOf(9000), [400, 'invalid'], 'Tallinn: under PART_S');
  assert.deepEqual(await partOf(42000, 'lunch'), [400, 'invalid'], 'Tallinn: an unknown reason');
  assert.deepEqual(await post({ car: 'impreza', ms: 42000, part: 'off', z: await pack(drive(42000)) }, 'driver'), [400, 'invalid'], 'Tallinn: no ticket');
  assert.deepEqual(await post({ k: await ticket(9), car: 'impreza', ms: 42000, part: 'off', z: await pack(drive(30000)) }, 'driver'), [400, 'invalid'], 'Tallinn: a drive of another length');
  const parts = (await get('?after=0&limit=60')).rows.filter((r) => r.part);
  assert.deepEqual(parts.map((r) => [r.part, r.ms, r.lap < 0, r.n]), [['off', 42000, true, 421], ['jump', 42000, true, 421]]);
  // their own hourly count, apart from the finished laps'
  for (let i = 0; i < PART_HOUR; i++) assert.equal((await partOf(20000, 'cut', 'driver2'))[0], 200);
  assert.deepEqual(await partOf(20000, 'cut', 'driver2'), [429, 'too many requests'], 'Tallinn: PART_HOUR an hour');
  assert.deepEqual(await post({ k: await ticket(3), car: 'impreza', ms: 197000, z: await pack(drive(197000)) }, 'driver2'), [200, 'ok'], 'Tallinn: a finished lap still goes');
} else {
  // (Pirita-Kose's logging over, Martin 2 Dec 2026: an older page's finished laps and laps given up are both turned away)
  assert.deepEqual(await post({ k: await ticket(3), car: 'impreza', ms: 197000, z: await pack(drive(197000)) }), [410, 'gone'], 'Tallinn: logging over');
  assert.deepEqual(await post({ k: await ticket(9), car: 'impreza', ms: 42000, part: 'off', z: await pack(drive(42000)) }, 'driver'), [410, 'gone'], 'Tallinn: logging over (given up)');
}
// the Pirita velodrome (Martin 5 Dec 2026: "yes add logging to velodrome"): every lap and laps given up, marked 'velo'
if (LINE_VELO) {
  const v = async (b, ip = 'velo1') => post({ k: await ticket(9), track: 'velo', car: 'impreza', ...b }, ip);
  assert.deepEqual(await v({ ms: 15400, z: await pack(drive(15400)) }), [200, 'ok'], 'velo: a lap');
  assert.deepEqual(await v({ ms: 17400, pen: 2, z: await pack(drive(15400)) }), [200, 'ok'], 'velo: a lap with +2 (the drive is the clock\'s 15.4)');
  assert.deepEqual(await v({ ms: 17400, z: await pack(drive(15400)) }), [400, 'invalid'], 'velo: a drive of another length');
  assert.deepEqual(await v({ ms: 4000, z: await pack(drive(4000)) }), [400, 'invalid'], 'velo: under the lap floor');
  assert.deepEqual(await v({ ms: 5200, part: 'cut', z: await pack(drive(5200)) }), [200, 'ok'], 'velo: given up after 5 s');
  assert.deepEqual(await v({ ms: 1500, part: 'off', z: await pack(drive(1500)) }), [400, 'invalid'], 'velo: given up too soon');
  assert.deepEqual(await post({ track: 'velo', car: 'impreza', ms: 15400, z: await pack(drive(15400)) }), [400, 'invalid'], 'velo: no ticket');
  const rows = (await get('?track=velo&after=0&limit=60')).rows;
  assert.deepEqual(rows.map((r) => [r.ms, r.part || null, r.lap < 0]), [[15400, null, true], [17400, null, true], [5200, 'cut', true]]);
  assert.ok((await get('?after=0&limit=60')).rows.every((r) => r.ms > 100000), 'the room\'s own lap\'s rows leave the velodrome\'s out');
  const c = await get('?track=velo');
  assert.deepEqual([c.track, c.total, c.cars.impreza], ['velo', 3, 3]);
  for (let i = 0; i < VELO_HOUR; i++) assert.equal((await v({ ms: 5000, part: 'off', z: await pack(drive(5000)) }, 'velo2'))[0], 200);
  assert.deepEqual(await v({ ms: 5000, part: 'off', z: await pack(drive(5000)) }, 'velo2'), [429, 'too many requests'], 'velo: VELO_HOUR an hour');
} else {
  // (the velodrome's logging over, Martin 8 Dec 2026: an older page's laps are turned away, which stops it)
  assert.deepEqual(await post({ k: await ticket(9), track: 'velo', car: 'impreza', ms: 15400, z: await pack(drive(15400)) }, 'velo1'), [410, 'gone'], 'velo: logging over');
  assert.deepEqual(await post({ k: await ticket(9), track: 'velo', car: 'impreza', ms: 5200, part: 'cut', z: await pack(drive(5200)) }, 'velo1'), [410, 'gone'], 'velo: logging over (given up)');
}
// the Audru rallycross (Martin 7 Dec 2026: "Start logging the ideal line too"): Pärnu's room, every lap and laps given up, 'rx'
if (LINE_RX) {
  const was = L.city;
  L.city = 'tartu';     // (Tallinn has a second course since Tapa's)
  assert.deepEqual(await post({ k: await ticket(9), track: 'rx', car: 'impreza', ms: 52000, z: await pack(drive(52000)) }, 'rx0'), [410, 'gone'], 'rx: not in Tartu\'s room');
  L.city = 'parnu';
  const v = async (b, ip = 'rx1') => post({ k: await ticket(9), track: 'rx', car: 'impreza', ...b }, ip);
  assert.deepEqual(await v({ ms: 52000, z: await pack(drive(52000)) }), [200, 'ok'], 'rx: a lap');
  assert.deepEqual(await v({ ms: 52000, z: await pack(drive(50000)) }), [400, 'invalid'], 'rx: a drive of another length');
  assert.deepEqual(await v({ ms: 20000, z: await pack(drive(20000)) }), [400, 'invalid'], 'rx: under the lap floor');
  assert.deepEqual(await v({ ms: 6000, part: 'off', z: await pack(drive(6000)) }), [200, 'ok'], 'rx: given up after 6 s');
  assert.deepEqual(await v({ ms: 3000, part: 'off', z: await pack(drive(3000)) }), [400, 'invalid'], 'rx: given up too soon');
  const rows = (await get('?track=rx&after=0&limit=60')).rows;
  assert.deepEqual(rows.map((r) => [r.ms, r.part || null, r.lap < 0]), [[52000, null, true], [6000, 'off', true]]);
  assert.ok((await get('?after=0&limit=60')).rows.every((r) => r.ms > 100000), 'the room\'s own lap\'s rows leave the rallycross\'s out');
  assert.ok((await get('?track=velo&after=0&limit=60')).rows.every((r) => r.ms < 20000), 'the velodrome\'s rows leave the rallycross\'s out');
  const c = await get('?track=rx');
  assert.deepEqual([c.track, c.total, c.cars.impreza], ['rx', 2, 2]);
  for (let i = 0; i < RX_HOUR; i++) assert.equal((await v({ ms: 6000, part: 'off', z: await pack(drive(6000)) }, 'rx2'))[0], 200);
  assert.deepEqual(await v({ ms: 6000, part: 'off', z: await pack(drive(6000)) }, 'rx2'), [429, 'too many requests'], 'rx: RX_HOUR an hour');
  L.city = was;
}
// the Biķernieki speedway and rallycross (Martin 30 Dec 2026: "make it record them perhaps"): Riga's room, each on its own track
{
  const was = [L.city, L.rxMin];
  const v = async (track, b, ip = 'sw1') => post({ k: await ticket(9), track, car: 'w201', ...b }, ip);
  L.city = 'parnu';
  assert.deepEqual(await v('speed', { ms: 29000, z: await pack(drive(29000)) }), [410, 'gone'], 'speed: not in Pärnu\'s room');
  L.city = 'riga'; L.rxMin = 40000;
  const rx0 = (await get('?track=rx')).total;
  assert.deepEqual(await v('speed', { ms: 29000, z: await pack(drive(29000)) }), [200, 'ok'], 'speed: a lap');
  assert.deepEqual(await v('speed', { ms: 31000, pen: 2, z: await pack(drive(29000)) }), [200, 'ok'], 'speed: a lap with +2');
  assert.deepEqual(await v('speed', { ms: 11000, z: await pack(drive(11000)) }), [400, 'invalid'], 'speed: under the lap floor');
  assert.deepEqual(await v('speed', { ms: 6000, part: 'off', z: await pack(drive(6000)) }), [200, 'ok'], 'speed: given up after 6 s');
  assert.deepEqual(await v('rx', { ms: 78000, z: await pack(drive(78000)) }), [200, 'ok'], 'Riga: a rallycross lap');
  assert.deepEqual((await get('?track=speed&after=0&limit=60')).rows.map((r) => [r.ms, r.part || null]), [[29000, null], [31000, null], [6000, 'off']]);
  const c = await get('?track=speed');
  assert.deepEqual([c.track, c.total], ['speed', 3]);
  assert.equal((await get('?track=rx')).total, rx0 + 1);
  [L.city, L.rxMin] = was;
}
// Rapla's kart track (Martin 13 Dec 2026: "oh start logging the line too"): Rapla's room, as the Audru circuit's: every lap,
// kept or not, in a hidden car too, and the laps given up from RAPLA_PART_S seconds; RAPLA_HOUR an hour of each
if (LINE_RAPLA) {
  const was = [L.city, L.lapMin];
  L.city = 'rapla'; L.lapMin = 34800;
  const n0 = (await get('?after=0&limit=60')).rows.length, id0 = (await get()).total;
  lap(sid(20), 'w201', 90530);
  lap(sid(21), 'w201', 80000, null, 2);
  const r = async (b, ip = 'rpl1') => post({ k: await ticket(9), car: 'w201', ...b }, ip);
  assert.deepEqual(await post({ k: await ticket(20), car: 'w201', ms: 90530, z: await pack(drive(90530)) }, 'rpl1'), [200, 'ok'], 'Rapla: a lap on the board');
  assert.deepEqual(await r({ ms: 140000, z: await pack(drive(140000)) }), [200, 'ok'], 'Rapla: a slow lap the server did not keep');
  assert.deepEqual(await r({ ms: 52000, pen: 5, z: await pack(drive(47000)) }), [200, 'ok'], 'Rapla: penalty seconds, the drive is the clock\'s time');
  assert.deepEqual(await r({ car: 'gt3rs', ms: 41000, z: await pack(drive(41000)) }), [200, 'ok'], 'Rapla: a hidden car');
  assert.deepEqual(await post({ k: await ticket(21), car: 'w201', ms: 80000, z: await pack(drive(80000)) }, 'rpl1'), [400, 'no such lap'], 'Rapla: off the board still not');
  assert.deepEqual(await r({ ms: 30000, z: await pack(drive(30000)) }), [400, 'invalid'], 'Rapla: under the lap floor');
  assert.deepEqual(await r({ ms: 60000, z: await pack(drive(50000)) }), [400, 'invalid'], 'Rapla: a drive of another length');
  assert.deepEqual(await post({ car: 'w201', ms: 60000, z: await pack(drive(60000)) }, 'rpl1'), [400, 'invalid'], 'Rapla: no ticket');
  assert.deepEqual(await r({ ms: 7000, part: 'off', z: await pack(drive(7000)) }), [200, 'ok'], 'Rapla: given up after 7 s');
  assert.deepEqual(await r({ ms: (RAPLA_PART_S - 2) * 1000, part: 'off', z: await pack(drive((RAPLA_PART_S - 2) * 1000)) }), [400, 'invalid'], 'Rapla: given up too soon');
  assert.deepEqual(await r({ ms: 7000, part: 'lunch', z: await pack(drive(7000)) }), [400, 'invalid'], 'Rapla: an unknown reason');
  const rows = (await get('?after=0&limit=60')).rows.slice(n0);
  assert.deepEqual(rows.map((x) => [x.car, x.ms, x.part || null, x.lap < 0]), [['w201', 90530, null, false], ['w201', 140000, null, true], ['w201', 52000, null, true], ['gt3rs', 41000, null, true], ['w201', 7000, 'off', true]]);
  assert.equal((await get()).total, id0 + 5);
  // an hour's laps from one address: RAPLA_HOUR finished and as many given up, each its own count
  const z41 = await pack(drive(41000)), z7 = await pack(drive(7000));
  for (let i = 0; i < RAPLA_HOUR; i++) assert.equal((await r({ ms: 41000, z: z41 }, 'rpl2'))[0], 200);
  assert.deepEqual(await r({ ms: 41000, z: z41 }, 'rpl2'), [429, 'too many requests'], 'Rapla: RAPLA_HOUR finished laps an hour');
  for (let i = 0; i < RAPLA_HOUR; i++) assert.equal((await r({ ms: 7000, part: 'cut', z: z7 }, 'rpl2'))[0], 200);
  assert.deepEqual(await r({ ms: 7000, part: 'cut', z: z7 }, 'rpl2'), [429, 'too many requests'], 'Rapla: RAPLA_HOUR laps given up an hour');
  [L.city, L.lapMin] = was;
}
L.city = 'tartu';
assert.deepEqual(await post({ k: await ticket(9), car: 'nosuch', ms: 157000, z: z157 }, 'hid'), [400, 'invalid'], 'Tartu: no car the game does not have');
assert.deepEqual(await post({ k: await ticket(9), track: 'velo', car: 'impreza', ms: 15400, z: await pack(drive(15400)) }, 'velo3'), [410, 'gone'], 'Tartu: no velodrome');
assert.deepEqual(await post({ k: await ticket(9), car: 'impreza', ms: 42000, part: 'off', z: await pack(drive(42000)) }, 'driver3'), [410, 'gone'], 'Tartu: no laps given up');
console.log('OK: the server side');

// ---- 2) a page
if (arg('browser', '1') !== '0') {
  const base = arg('base', 'http://localhost:5198');
  const { chromium } = createRequire(import.meta.url)('playwright');
  const RPL = arg('city', 'tartu') === 'rapla';        // city=rapla: Rapla's kart track, where every lap's drive goes
  const TLN = arg('city', 'tartu') === 'tallinn' || RPL;      // city=tallinn: Pirita-Kose, where every lap's drive went
  const CITY = RPL ? 'rapla' : TLN ? 'tallinn' : null;
  const T = JSON.parse(readFileSync(new URL(`../src/race/${RPL ? 'rapla' : TLN ? 'pirita' : 'track'}.json`, import.meta.url))).pts, N = T.length;
  // (Rapla: a short run on past the line, since the flying lap it starts counts as given up from 5 s there)
  const TAIL = RPL ? 12 : 40;
  const lapPath = []; for (let k = N - 30; k < N + N + TAIL; k++) lapPath.push(T[k % N]);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 1000, height: 600 } });
  const board = { v: 5, track: 'toomemagi', day: at.slice(0, 10), allTime: [{ car: 'impreza', name: 'Someone', ms: 157000, at }], today: [], laps: 1, recent: [], inputs: [], refs: [], raadi: { allTime: [], today: [], laps: 0, recent: [] }, rp: {} };
  const lines = [], laps = [];
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), p = u.pathname; if (process.env.DBG) console.log('req', r.request().method(), u.pathname + u.search);
    if (p === '/api/ticket') return r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } });
    if (p === '/api/board') return r.fulfill({ json: board });
    if (p === '/api/lap') { const j = r.request().postDataJSON(); laps.push(...(j.laps || [j]).map((l) => (process.env.DBG ? JSON.stringify({ ...l, splits: undefined }) : l.ms))); return r.fulfill({ json: { ok: true, saved: 1, board } }); }
    if (p === '/api/line') { lines.push({ ...r.request().postDataJSON(), city: u.searchParams.get('city') }); return r.fulfill({ json: { ok: true } }); }
    return r.fulfill({ json: {} });
  });
  const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', (e) => errs.push(e.message))
  await pg.goto(`${base}/?linelog=1&q=low&trees=old${RPL ? '&rapla=1&city=rapla' : TLN ? '&tln=1&city=tallinn' : ''}`, { timeout: 180000 });
  await pg.waitForFunction(() => window.__game?.race?.(), null, { timeout: 240000 });
  await pg.evaluate(() => { __game.setCar('impreza', true); __game.startDriving(); });
  await pg.waitForFunction(() => __game.mode === 'drive', null, { timeout: 120000 });
  await new Promise((r) => setTimeout(r, 3000));
  // two laps through the lap's own timer: the first at 2:40 (1.9 % over the record), the next at 2:50 (8 % over)
  const out = [];
  for (const secs of RPL ? [60, 95] : [160, 200]) {       // (Rapla: a lap of 1:00 and one of 1:35, both sent)
    out.push(await pg.evaluate(({ path, secs, tail }) => {
      const rc = __game.race(), up = rc.update, n0 = rc.laps.length; rc.update = () => {};
      const dt = secs / (path.length - 30 - tail);
      let time = 1000 + Math.random() * 1000;
      for (const [x, z] of path) { time += dt; up.call(rc, { x, z, y: 0, yaw: 0, pitch: 0, roll: 0, vx: 30, vy: 0, steer: 0, time, skidF: 0.3, skidR: 0 }, 'impreza', 'IMPREZA'); }
      rc.update = up; const l = rc.laps.slice(n0); return l.map((x) => x.ms);
    }, { path: lapPath, secs, tail: TAIL }));
    await new Promise((r) => setTimeout(r, 6000));
  }
  // Tallinn: laps given up (Martin 1 Dec 2026): one after 60 s of driving (a jump far away), one after 5 s (not sent)
  const given = [];
  if (TLN) for (const [secs, frac] of RPL ? [[20, 0.4], [3, 0.06]] : [[60, 0.4], [5, 0.04]]) {
    given.push(await pg.evaluate(({ path, secs, frac }) => {
      const rc = __game.race(), up = rc.update; rc.update = () => {};
      const k = Math.floor(path.length * frac) + 31, dt = secs / (k - 31);
      let time = 5000 + Math.random() * 1000;
      for (const [x, z] of path.slice(0, k)) { time += dt; up.call(rc, { x, z, y: 0, yaw: 0, pitch: 0, roll: 0, vx: 30, vy: 0, steer: 0, time, skidF: 0, skidR: 0 }, 'impreza', 'IMPREZA'); }
      const [x, z] = path[k];
      up.call(rc, { x: x + 500, z, y: 0, yaw: 0, pitch: 0, roll: 0, vx: 0, vy: 0, steer: 0, time: time + dt, skidF: 0, skidR: 0 }, 'impreza', 'IMPREZA');
      rc.update = up; return rc.running ?? null;
    }, { path: lapPath, secs, frac }));
    await new Promise((r) => setTimeout(r, 4000));
  }
  const jobsBusy = await pg.evaluate(() => __game.jobs?.stats?.() || null);
  console.log(JSON.stringify({ laps: out, stored: laps, lines: lines.map((l) => [l.car, l.ms, l.part, l.z.length]), given, sent: await pg.evaluate(() => __game.mp().linesSent), jobs: jobsBusy, errors: errs.slice(0, 4) }));
  if (TLN && !RPL && !LINE_TALLINN) {
    assert.deepEqual(lines, [], 'Tallinn: logging over, nothing sent');
    assert.deepEqual(errs, []);
    await b.close();
    console.log('OK: a Tallinn page sends no drives (Pirita-Kose logging over)');
    process.exit(0);
  }
  const done = lines.filter((l) => !l.part), part = lines.filter((l) => l.part);
  assert.equal(done.length, TLN ? 2 : 1, TLN ? 'Tallinn: both laps\' drives' : 'one drive sent: the fast lap\'s');
  if (TLN) {
    assert.deepEqual(part.map((l) => [l.part, l.car, l.city]), [['jump', 'impreza', CITY]], RPL ? 'Rapla: the lap given up after 20 s, not the one after 3 s' : 'Tallinn: the lap given up after 60 s, not the one after 5 s');
    const g = await unpack(unb64(part[0].z));
    assert.ok(Math.abs(g.ms - part[0].ms) <= 1 && part[0].ms > (RPL ? 15000 : 50000) && part[0].ms < (RPL ? 22000 : 62000) && /^H4sI/.test(part[0].z) && part[0].k, 'its drive so far');
  } else assert.equal(part.length, 0);
  assert.ok(lines.every((l) => l.city === CITY), 'to the city\'s own lobby');
  assert.ok(Math.abs(lines[0].ms - out[0][0]) < 1 && lines[0].car === 'impreza' && /^H4sI/.test(lines[0].z) && lines[0].k);
  const back2 = await unpack(unb64(lines[0].z));
  assert.ok(Math.abs(back2.ms - lines[0].ms) <= 1, 'the drive is that lap\'s');
  assert.deepEqual(errs, []);
  await b.close();
  console.log(RPL ? 'OK: a Rapla page sends every lap\'s drive to its own lobby, and a lap\'s given up after 5 s' : TLN ? 'OK: a Tallinn page sends every lap\'s drive to its own lobby, and a lap\'s given up after 15 s' : 'OK: the page sends only the fast lap\'s drive');
}
process.exit(0);
