// The server's lap marks (2 Dec 2026): when a lap's finish and the next lap's start overtake each other on the way (2 Dec 2026: a
// page with no connection, during a deploy, sends both by two requests in the same frame). The finish is the lap
// before's, and the lap just started keeps its start. A start held up on its way is timed from the page's own moment
// (at, earlier only); a start told again after a lost connection; a lap's places through a restart of the server. Runs Lobby.lapMark on node's own SQLite; no server.
//   node tools/lapmark-order-test.mjs
import assert from 'node:assert/strict';
import { register } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject {}', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { Lobby } = await import('../worker/index.js');
const db = new DatabaseSync(':memory:');
const sql = { exec: (q, ...a) => { const st = db.prepare(q); const rows = /^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a) : (st.run(...a), []); return { toArray: () => rows, one: () => rows[0] }; } };
sql.exec('CREATE TABLE lapmarks (sid TEXT PRIMARY KEY, t0 INTEGER NOT NULL)');
sql.exec('ALTER TABLE lapmarks ADD COLUMN p0 INTEGER');
sql.exec('ALTER TABLE lapmarks ADD COLUMN pts TEXT');
sql.exec('CREATE TABLE lapseen (sid TEXT NOT NULL, ms INTEGER NOT NULL, took INTEGER NOT NULL, at INTEGER NOT NULL, trail TEXT, fl INTEGER)');
const lobby = { sql, trails: new Map(), trailAsked: new Set(), poses: new Map(), seenClean: Infinity };
for (const k of ['trailOf', 'trailFrom', 'lapPlace']) lobby[k] = Lobby.prototype[k];
const mark = (e, ms, now, at = null, re = false) => Lobby.prototype.lapMark.call(lobby, 'S', e, ms, now, null, at, re);
const place = (x, now) => lobby.lapPlace('S', x, 0, now);
const seen = () => sql.exec('SELECT ms, took, trail FROM lapseen ORDER BY at').toArray();
const T = 1_800_000_000_000;

// 1) in order: lap 1 12 s, lap 2 13 s
mark('s', 0, T); place(1, T + 4000); mark('f', 12000, T + 12000); mark('s', 0, T + 12000); place(2, T + 16000); mark('f', 13000, T + 25000);
assert.deepEqual(seen().map((r) => [r.ms, r.took]), [[12000, 12000], [13000, 13000]]);
assert.equal(JSON.parse(seen()[0].trail)[1], 1); assert.equal(JSON.parse(seen()[1].trail)[1], 2);

// 2) lap 3's finish overtaken on the way by lap 4's start
sql.exec('DELETE FROM lapseen');
mark('s', 0, T + 30000); place(3, T + 34000);
mark('s', 0, T + 42120);            // (lap 4's start, sent with lap 3's finish, came first)
mark('f', 12000, T + 42150);        // lap 3's finish
place(4, T + 46000);
mark('f', 12500, T + 54600);        // lap 4's finish
const r = seen();
assert.deepEqual(r.map((x) => [x.ms, x.took]), [[12000, 12150], [12500, 12480]], 'both laps timed from their own starts');
assert.equal(JSON.parse(r[0].trail)[1], 3, "lap 3's places go with lap 3");
assert.equal(JSON.parse(r[1].trail)[1], 4, "lap 4's with lap 4");

// 3) a velodrome's flying laps in order through it all: three laps, each from its own start
sql.exec('DELETE FROM lapseen');
mark('s', 0, T + 70000); mark('f', 11000, T + 81000); mark('s', 0, T + 81000); mark('f', 11500, T + 92500); mark('s', 0, T + 92500); mark('f', 12000, T + 104500);
assert.deepEqual(seen().map((x) => [x.ms, x.took]), [[11000, 11000], [11500, 11500], [12000, 12000]]);

// 4) a start mark held up 1.8 s on its way (Kompott's velodrome lap, 1 Dec): timed from the page's moment, never later
sql.exec('DELETE FROM lapseen'); sql.exec('DELETE FROM lapmarks'); lobby.trails.clear();
mark('s', 0, T + 201800, T + 200000); mark('f', 15620, T + 215620);
assert.deepEqual(seen().map((x) => [x.ms, x.took]), [[15620, 15620]], 'from the page moment');
sql.exec('DELETE FROM lapseen');
mark('s', 0, T + 300000, T + 301000); mark('f', 12000, T + 312000);
assert.equal(seen()[0].took, 12000, 'a moment after its arrival is not taken (only earlier)');
sql.exec('DELETE FROM lapseen');
mark('s', 0, T + 400000, T + 380000); mark('f', 12000, T + 412000);
assert.equal(seen()[0].took, 12000, 'more than 10 s earlier is not taken');

// 5) a deploy mid-lap: the server starts again with nothing in memory. The places kept in storage come back, the
// page tells its start again (re), and the lap is timed and seen in full
sql.exec('DELETE FROM lapseen'); sql.exec('DELETE FROM lapmarks'); lobby.trails.clear();
const S0 = T + 500000;
mark('s', 0, S0, S0);
for (let t = 2000; t <= 60000; t += 2000) place(t, S0 + t);
lobby.trails.clear(); lobby.trailAsked.clear();                   // the restart
mark('s', 0, S0 + 64000, S0, true);                              // told again once back
for (let t = 66000; t <= 70000; t += 2000) place(t, S0 + t);
mark('f', 71000, S0 + 71000);
let row = seen()[0], pts = JSON.parse(row.trail);
assert.equal(row.took, 71000);
assert.ok(pts.length / 3 >= 30, `places through the restart (${pts.length / 3})`);
assert.equal(pts[pts.length - 2], 70000);

// 6) the start was lost in the deploy: told again, it is the lap's start
sql.exec('DELETE FROM lapseen'); sql.exec('DELETE FROM lapmarks'); lobby.trails.clear(); lobby.trailAsked.clear();
const S1 = T + 600000;
mark('s', 0, S1 + 6000, S1, true);
place(1, S1 + 8000); place(2, S1 + 10000); place(3, S1 + 12000);
mark('f', 13000, S1 + 13000);
assert.deepEqual(seen().map((x) => [x.ms, x.took]), [[13000, 13000]]);

// 7) told again with an older, given-up lap's start in storage: replaced. Told again with this lap's start the server
// got late: taken back to the page's moment, its places shifted with it
sql.exec('DELETE FROM lapseen'); sql.exec('DELETE FROM lapmarks'); lobby.trails.clear();
mark('s', 0, T + 700000, T + 700000);                            // a lap given up
mark('s', 0, T + 760000, T + 750000, true);                      // the lap on, told again: its own start
mark('f', 20000, T + 770000);
assert.equal(seen()[0].took, 20000);
sql.exec('DELETE FROM lapseen');
mark('s', 0, T + 801500);                                         // no moment with it (no clock answer yet), 1.5 s late
place(5, T + 802000);
mark('s', 0, T + 810000, T + 800000, true);
mark('f', 14000, T + 814000);
row = seen()[0]; pts = JSON.parse(row.trail);
assert.equal(row.took, 14000);
assert.equal(pts[0], 20, 'the place 2 s into the lap');

// 8) a velodrome's flying laps with their moments, in order: each from its own start
sql.exec('DELETE FROM lapseen'); sql.exec('DELETE FROM lapmarks'); lobby.trails.clear();
mark('s', 0, T + 900050, T + 900000); mark('f', 11000, T + 911000); mark('s', 0, T + 911040, T + 911000); mark('f', 11500, T + 922500);
assert.deepEqual(seen().map((x) => [x.ms, x.took]), [[11000, 11000], [11500, 11500]]);
console.log('lapmark order: ok');
