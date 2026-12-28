// The rude names already on the boards, made milder once (worker/oldnames.js), in a room over node:sqlite holding each city's
// live laps (only read): the names change, every time, car and place on the board stays, and it happens once.
// node tools/old-names-test.mjs (a few seconds, no dev server)
import assert from 'node:assert/strict';
import { register } from 'node:module';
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
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');

globalThis.WebSocketRequestResponsePair = class {};
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const RUDE = /vitu(?!s)|neekeri/i;
for (const city of ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki']) {
  const db = new DatabaseSync(':memory:');
  const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const ctx = { id: { name: city }, storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
  const env = { STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
  const open = () => new Lobby(ctx, env);
  open();
  const laps = await (await fetch(`https://www.linnaring.com/api/laps.json?city=${city}`)).json();
  // (and one of each made up, so this goes on testing something once the live ones are renamed)
  const base = { ...laps[0], hold: null };
  laps.push({ ...base, id: 900001, name: 'vitu kollane kreem', ms: 1000001 }, { ...base, id: 900002, name: 'Neekeri', ms: 1000002 }, { ...base, id: 900003, name: 'Pilvitu', ms: 1000003 });
  for (const l of laps) {
    sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
      ...[l.id, l.track, l.name, l.car, l.ms, l.at, l.day, l.splits, l.cp, l.inp, l.ty, l.pen, l.hold].map((v) => v ?? null));
  }
  const race = { l: [{ name: 'vituwheels', et: 12.1 }, { name: 'Martin', et: 12.2 }] };
  sql.exec('INSERT INTO drag_hist (at, data) VALUES (?, ?)', '2026-12-28T00:00:00.000Z', JSON.stringify(race));
  sql.exec('INSERT INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', 'drag', 'e61', 12100, 'vituwheels', 'x', JSON.stringify({ a: 'H4sI' + 'vitu'.repeat(40), e: race }));
  sql.exec('INSERT INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', 'toomemagi', 'e61', 12100, 'vituwheels', 'x', new Uint8Array([1, 2, 3]));
  sql.exec("DELETE FROM meta WHERE k IN ('board', 'milder-names')");
  open();
  const now = sql.exec('SELECT id, name, ms, car FROM laps ORDER BY id').toArray(), was = [...laps].sort((a, b) => a.id - b.id);
  assert.deepEqual(now.map((r) => [r.id, r.ms, r.car]), was.map((r) => [r.id, r.ms, r.car]));
  const diff = now.filter((r, i) => r.name !== was[i].name).map((r) => [was.find((w) => w.id === r.id).name, r.name]);
  assert.ok(!now.some((r) => r.name !== 'Pilvitu' && RUDE.test(r.name)));
  assert.equal(now.find((r) => r.id === 900003).name, 'Pilvitu');
  assert.equal(JSON.parse(sql.exec('SELECT data FROM drag_hist').toArray()[0].data).l[0].name, 'vtuwheels');
  const rp = sql.exec("SELECT name, data FROM replays ORDER BY track").toArray();
  assert.deepEqual(rp.map((r) => r.name), ['vtuwheels', 'vtuwheels']);
  assert.ok(rp[0].data.includes('vituvituvitu') && rp[0].data.includes('vtuwheels'));
  assert.deepEqual([...rp[1].data], [1, 2, 3]);
  const L = open();
  assert.ok(!RUDE.test(JSON.stringify(L.board()).replaceAll('Pilvitu', '')));
  sql.exec("UPDATE laps SET name = 'vitu' WHERE id = 900001");
  open();
  assert.equal(sql.exec('SELECT name FROM laps WHERE id = 900001').one().name, 'vitu');   // (once only)
  console.log(`${city}: ${laps.length} laps, renamed ${diff.length}: ${[...new Set(diff.map((d) => d.join(' -> ')))].join(', ')}`);
}
