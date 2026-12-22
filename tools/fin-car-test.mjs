// The cars only a page with ?fin=1 shows (FIN_CARS in src/cars/specs.js; the BMW 530d Touring, Martin 22 Dec 2026: "add
// the bmw only under our latest fin=1"): the garage's lists without the key and with it, and each city's room, a Lobby
// over node:sqlite each: Hämeenlinna's takes such a car as any other (its laps on the board's lists, a race's car to
// swap into), the other cities' rooms do not know it.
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
function room(city) {
  const db = new DatabaseSync(':memory:'), cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
  const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const id = (n) => ({ n, equals: (o) => o.n === n }), name = city === 'tartu' ? 'lobby' : city;
  const ctx = { id: id(name), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {}, blockConcurrencyWhile: (f) => f() };
  const env = { LOBBY: { idFromName: id, get: () => ({}) }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
  return { L: new Lobby(ctx, env), sql };
}
for (const city of ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna']) {
  const { L, sql } = room(city), takes = city === 'hameenlinna', at = new Date().toISOString();
  assert.equal(L.city, city, 'the room knows its city');
  const put = (car, ms) => sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, inp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', 'toomemagi', 'Test', car, ms, at, at.slice(0, 10), '{}', null);
  put('m3', 100000); for (const id of FIN_CARS) put(id, 101000);
  L.tops = null; L.cache = null;
  const top = await (await L.fetch(new Request('https://www.linnaring.com/api/top', { headers: { 'cf-connecting-ip': '10.0.0.1' } }))).json();
  assert.ok(top.toomemagi.top.m3, `${city}: a car everyone has is on the lists`);
  for (const id of FIN_CARS) {
    assert.equal(!!top.toomemagi.top[id], takes, `${city}: ${id} on the lists`);
    assert.equal(L.race.swapCar(id), takes ? id : null, `${city}: ${id} to race in`);
  }
}
console.log('2. only the room of Hämeenlinna takes it');
