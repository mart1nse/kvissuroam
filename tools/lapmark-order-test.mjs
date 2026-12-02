// The server's lap marks when a lap's finish and the next lap's start overtake each other on the way (2 Dec 2026: a
// page with no connection, during a deploy, sends both by two requests in the same frame). The finish is the lap
// before's, and the lap just started keeps its start. Runs Lobby.lapMark on node's own SQLite; no server.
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
sql.exec('CREATE TABLE lapseen (sid TEXT NOT NULL, ms INTEGER NOT NULL, took INTEGER NOT NULL, at INTEGER NOT NULL, trail TEXT, fl INTEGER)');
const lobby = { sql, trails: new Map(), trailAsked: new Set(), poses: new Map(), seenClean: Infinity };
const mark = (e, ms, now) => Lobby.prototype.lapMark.call(lobby, 'S', e, ms, now);
const place = (x, now) => { const tr = lobby.trails.get('S'); if (tr) tr.pts.push(Math.round((now - tr.t0) / 100), x, 0); };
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
console.log('lapmark order: ok');
