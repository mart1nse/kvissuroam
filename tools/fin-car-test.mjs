// The cars only a page with Finland's key shows (FIN_CARS in src/cars/specs.js; none since Finland's launch, 26 Dec 2026, when the
// BMW 530d Touring came to every city): the garage's lists without the key and with it, and each city's room, a Lobby
// over node:sqlite each: Finland's take such a car as any other (its laps on the board's lists, a race's car to
// swap into), the other cities' rooms do not know it; the BMW everywhere.
//   node tools/fin-car-test.mjs
import assert from 'node:assert/strict';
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
const { CARS, CAR_ORDER, CAR_GROUPS, HIDDEN_CARS, FIN_CARS, carHidden } = await import(root + '/src/cars/specs.js');

// 1) the lists
for (const id of FIN_CARS) {
  assert.ok(CARS[id] && HIDDEN_CARS.includes(id), `${id} is a car and hidden`);
  assert.ok(CAR_ORDER.includes(id) && CAR_GROUPS.some((g) => g.ids.includes(id)), `${id} has its place in the garage`);
  assert.equal(carHidden(id, false), true, `${id} hidden without ?fin=1`);
  assert.equal(carHidden(id, true), false, `${id} shown with ?fin=1`);
}
for (const id of CAR_ORDER) if (!HIDDEN_CARS.includes(id)) assert.equal(carHidden(id, false), false, `${id} shown to all`);
console.log(`1. ${FIN_CARS.join(', ') || 'no car'} only with the key, the other ${CAR_ORDER.length - HIDDEN_CARS.length} cars as before`);

// 2) the rooms
globalThis.WebSocketRequestResponsePair = class {};
const { Lobby } = await import(root + '/worker/index.js');
function room(city, db = new DatabaseSync(':memory:')) {
  const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
  const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const id = (n) => ({ n, equals: (o) => o.n === n }), name = city === 'tartu' ? 'lobby' : city;
  const ctx = { id: id(name), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {}, blockConcurrencyWhile: (f) => f() };
  const env = { LOBBY: { idFromName: id, get: () => ({}) }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
  return { L: new Lobby(ctx, env), sql, db };
}
for (const city of ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki']) {
  const { L, sql } = room(city), takes = city === 'hameenlinna' || city === 'helsinki', at = new Date().toISOString();
  assert.equal(L.city, city, 'the room knows its city');
  const put = (car, ms) => sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, inp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', 'toomemagi', 'Test', car, ms, at, at.slice(0, 10), '{}', null);
  put('m3', 100000); put('e61', 102000); for (const id of FIN_CARS) put(id, 101000);
  L.tops = null; L.cache = null;
  const top = await (await L.fetch(new Request('https://www.linnaring.com/api/top', { headers: { 'cf-connecting-ip': '10.0.0.1' } }))).json();
  assert.ok(top.toomemagi.top.m3, `${city}: a car everyone has is on the lists`);
  assert.ok(top.toomemagi.top.e61 && L.race.swapCar('e61') === 'e61', `${city}: the BMW 530d Touring`);
  for (const id of FIN_CARS) {
    assert.equal(!!top.toomemagi.top[id], takes, `${city}: ${id} on the lists`);
    assert.equal(L.race.swapCar(id), takes ? id : null, `${city}: ${id} to race in`);
  }
}
console.log('2. the rooms agree, and all of them have the BMW 530d Touring');

// 3) Finland's launch: what its two rooms kept while they were tried out goes once, the first time the new version opens them; the
// drives behind the worn lines stay, what is driven after it stays, and no other city loses anything
const KEPT = ['lap_lines', 'drag_lines'], GONE = ['laps', 'replays', 'top_drives', 'driftlaps', 'replay_refused', 'lapseen', 'lapmarks', 'drag_hist', 'drag_rp'];
for (const city of ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki']) {
  const { sql, db } = room(city), wiped = city === 'hameenlinna' || city === 'helsinki', now = new Date().toISOString();
  const tables = [...GONE, ...KEPT, ...(city === 'hameenlinna' ? ['driftruns'] : [])];
  const fill = () => {
    for (const t of tables) {
      const cols = sql.exec(`PRAGMA table_info(${t})`).toArray();
      assert.ok(cols.length, `${city}: a table ${t}`);
      const use = cols.filter((c) => !(c.pk && /INT/i.test(c.type) && c.name === 'id'));
      const v = (c) => (c.name === 'hold' ? null : c.name === 'track' ? 'toomemagi' : c.name === 'name' ? 'Tester' : c.name === 'car' ? 'm3' : c.name === 'at' && !/INT/i.test(c.type) ? now : c.name === 'day' ? now.slice(0, 10) : c.name === 'ms' ? 100000 : /INT|REAL/i.test(c.type) ? 1 : c.name === 'splits' || c.name === 'data' ? '{}' : '1');
      sql.exec(`INSERT OR REPLACE INTO ${t} (${use.map((c) => c.name).join(', ')}) VALUES (${use.map(() => '?').join(', ')})`, ...use.map(v));
    }
  };
  const count = () => Object.fromEntries(tables.map((t) => [t, sql.exec(`SELECT count(*) AS n FROM ${t}`).toArray()[0].n]));
  fill();
  sql.exec("DELETE FROM meta WHERE k = 'cleanup-fin-launch'");              // (as the live rooms are before this version)
  const had = count();
  assert.ok(Object.values(had).every((n) => n > 0), `${city}: something in each (${JSON.stringify(had)})`);
  const { L } = room(city, db), has = count();
  for (const t of tables) assert.equal(has[t], wiped && !KEPT.includes(t) ? 0 : had[t], `${city}: ${t} after the launch`);
  if (!wiped) { L.tops = null; L.cache = null; }                            // (the made-up lap was put past the room's own list)
  const top = await (await L.fetch(new Request('https://www.linnaring.com/api/top', { headers: { 'cf-connecting-ip': '10.0.0.1' } }))).json();
  assert.equal(!!top.toomemagi.top.m3, !wiped, `${city}: its board`);
  fill();
  const again = count();
  room(city, db);
  assert.deepEqual(count(), again, `${city}: once and never again`);
}
console.log('3. at the launch only Hämeenlinna and Helsinki were cleared, once');
