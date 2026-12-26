// Tallinn on /stats (Martin 1 Dec 2026, "make stats also reflect tallinn").
// 1) A Stats object over node:sqlite: Tartu and Tallinn bundles, both lobbies' minutes and a race from each, and the
//    answers for both cities together, Tartu and Tallinn: Tallinn's laps never in Toomemägi's, its map squares never on
//    Tartu's map, the busiest minute of the two together, different players per city, each city's board.
// 2) /stats drawn from those answers (public/ served here) for each city on a desktop and a phone, no script errors,
//    no sideways scroll. out=folder keeps pictures.
//   node tools/city-stats-test.mjs [browser=0] [out=folder]
import assert from 'node:assert/strict';
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { createServer } from 'node:http';
import { readFileSync, existsSync, mkdirSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const root = new URL('..', import.meta.url);
const { Stats } = await import(new URL('worker/stats.js', root).href);

let clock = Date.UTC(2026, 11, 2, 10, 0, 0);       // 2 Dec 12:00 Tallinn, after the split
const RealDate = Date;
globalThis.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [clock])); } static now() { return clock; } };

const db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const asked = [];
const board = {
  lobby: { toomemagi: { laps: 10, drivers: 4, first: '2026-11-16T07:00:00Z', inp: { kb: 10 }, pen: 1, cars: { impreza: { laps: 10, drivers: 4, pen: 1, ms: 70000, name: 'A' } } } },
  tallinn: { toomemagi: { laps: 3, drivers: 2, first: '2026-12-01T18:00:00Z', inp: { pad: 3 }, pen: 0, cars: { focus: { laps: 3, drivers: 2, pen: 0, ms: 80000, name: 'B' } } },
    velo: { laps: 2, drivers: 1, first: '2026-12-01T18:00:00Z', inp: { kb: 2 }, pen: 0, cars: { focus: { laps: 2, drivers: 1, pen: 0, ms: 19870, name: '67' } } },
    tower: { laps: 1, drivers: 1, first: '2026-12-01T18:30:00Z', inp: { kb: 1 }, pen: 0, cars: { impreza: { laps: 1, drivers: 1, pen: 0, ms: 12340, name: 'C' } } } },
  parnu: { toomemagi: { laps: 4, drivers: 2, first: '2026-12-09T16:00:00Z', inp: { kb: 4 }, pen: 1, cars: { lfa: { laps: 4, drivers: 2, pen: 1, ms: 95000, name: 'D' } } },
    rx: { laps: 3, drivers: 1, first: '2026-12-09T16:10:00Z', inp: { kb: 3 }, pen: 0, cars: { lfa: { laps: 3, drivers: 1, pen: 0, ms: 61000, name: 'D' } } } },
};
const S = new Stats({ storage: { sql } }, { LOBBY: { idFromName: (n) => n, get: (n) => ({ lapSummary: () => { asked.push(n); return Promise.resolve(board[n]); } }) } });
let ipN = 0;
const post = async (b) => (await S.fetch(new Request('https://x/api/stats', { method: 'POST', body: JSON.stringify(b), headers: { 'cf-connecting-ip': `10.1.${ipN++ % 250}.1` } }))).json();
const get = async (q) => { S.cache.clear(); return (await S.fetch(new Request('https://x/api/stats?' + q, { headers: { 'cf-connecting-ip': String(Math.random()) } }))).json(); };

let seed = 20261201;
const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return (t ^ (t >>> 14)) >>> 0; };
const browser = () => [rnd() >>> 20, Math.min(32, Math.clz32(rnd()) + 1)];
// 30 Tartu visits (20 drive, 6 on the lap, 2 on Majoraadi), 12 Tallinn visits (8 drive, 3 on Pirita-Kose, 2 velodrome laps, 1 terrace lap)
for (let i = 0; i < 30; i++) assert.equal((await post({ v: 1, dev: 'desktop', u: browser(), first: { dev: 'desktop', os: 'Windows', br: 'Chrome', lang: 'et', src: 'direct' }, menu: 30,
  ...(i < 20 ? { drive: 600, km: 10, drove: true, car: { impreza: 600 }, heat: { '0,0': 600 } } : {}),
  ...(i < 6 ? { laps: { start: 2, cp1: 1, finish: 1 }, lapCar: { impreza: 1 }, runT: { lap: 80 }, runKm: { lap: 4.9 } } : {}),
  ...(i < 2 ? { stage: { start: 1, finish: 1 }, stageCar: { impreza: 1 } } : {}),
  // (four T440s's and a T480 by their graphics chips, src/chips.js; keys nobody sends)
  ...(i < 4 ? { chip: { 'old|n': 1, 'old|plain': 1, 'old|20-30': 150, 'old|60+': 50, 'old|l1': 200, 'old|h': 2, 'old|w': 31.5, 'old|wn': 1, 'old|sv': 1, 'old|nope': 5, 'toaster|n': 1, 'old|l99': 7 } } : {}),
  // (and an iPhone 13, 26 Dec 2026: src/stats.js `chip`)
  ...(i === 5 ? { chip: { 'iph|n': 1, 'iph|60+': 140, 'iph|20-30': 60, 'iph|l2': 200, 'iph|h': 5, 'iph|h:buil': 3, 'iph|h:card': 2, 'iph|h:cat': 9, 'iph|uv': 20, 'iph|held': 60 } } : {}),
  ...(i === 4 ? { chip: { 'office|n': 1, 'office|60+': 100, 'office|l3': 100 } } : {}) })).ok, true);
for (let i = 0; i < 12; i++) assert.equal((await post({ v: 1, city: 'tallinn', dev: 'phone', u: browser(), first: { dev: 'phone', os: 'iOS', br: 'Safari', lang: 'et', src: 'direct' }, menu: 20,
  ...(i < 8 ? { drive: 300, km: 6, drove: true, car: { focus: 300 }, heat: { '-3,-2': 300 } } : {}),
  ...(i < 3 ? { laps: { start: 1, finish: 1 }, lapCar: { focus: 1 }, runT: { lap: 75 } } : {}),
  ...(i === 1 || i === 2 ? { tl: { 'velo:start': 2, 'velo:finish': 1, 'velo:x': 1, 'velo:hack': 5 }, tlCar: { 'velo:focus': 1, 'velo:nocar': 3 }, runT: { velo: 40 } } : {}),
  ...(i === 0 ? { tl: { 'tower:start': 2, 'tower:finish': 1 }, tlCar: { 'tower:impreza': 1 } } : {}),
  ...(i === 3 ? { runT: { tower: 30, nope: 9 }, runKm: { tower: 0.4 } } : {}) })).ok, true);
// both lobbies' same minute: 30 online in Tartu, 12 in Tallinn
S.addLoad({ v: 1, t: clock, on: 30, drv: 20, wait: 0, cap: 100, drivers: ['A', 'B'] });
S.addLoad({ v: 1, city: 'tallinn', t: clock + 20000, on: 12, drv: 8, wait: 0, cap: 100, drivers: ['C'] });
// a race in each city
const race = (city, ms) => ({ v: 1, ...(city ? { city } : {}), ran: true, end: 'done', at: clock, racers: [{ car: 'impreza', ms }, { car: 'focus', out: 'off' }] });
S.addRace(race(null, 75000));
S.addRace(race('tallinn', 82000));

const all = await get('days=7'), tar = await get('days=7&city=tartu'), tln = await get('days=7&city=tallinn');
assert.deepEqual([all.city, tar.city, tln.city], ['all', 'tartu', 'tallinn']);
assert.deepEqual([all.total.sessions, tar.total.sessions, tln.total.sessions], [42, 30, 12], 'visits');
assert.deepEqual([tar.total.laps.finish, tln.total.laps.finish, all.total.laps.finish], [6, 3, 9], 'Pirita-Kose laps never in Toomemägi\'s');
assert.deepEqual(tln.total.tl, { 'velo:start': 4, 'velo:finish': 2, 'velo:x': 2, 'tower:start': 2, 'tower:finish': 1 }, 'the short laps, made-up keys dropped');
assert.deepEqual(tln.total.tlCar, { 'velo:focus': 2, 'tower:impreza': 1 });
assert.equal(tar.total.tl, undefined);
assert.deepEqual(tar.total.chip, { 'old|n': 4, 'old|plain': 4, 'old|20-30': 600, 'old|60+': 200, 'old|l1': 800, 'old|h': 8, 'old|w': 126, 'old|wn': 4, 'old|sv': 4, 'iph|n': 1, 'iph|60+': 140, 'iph|20-30': 60, 'iph|l2': 200, 'iph|h': 5, 'iph|h:buil': 3, 'iph|h:card': 2, 'iph|uv': 20, 'iph|held': 60, 'office|n': 1, 'office|60+': 100, 'office|l3': 100 }, 'the computers by their graphics chips, made-up keys dropped (24 Dec 2026)');
assert.equal(tln.total.chip, undefined);
assert.deepEqual([tln.total.runT.tower, tln.total.runKm.tower, tln.total.runT.nope], [30, 0.4, undefined], 'the terrace lap\'s time on the clock (10 Dec 2026)');
assert.deepEqual(Object.keys(tar.total.heat), ['0,0']);
assert.deepEqual(Object.keys(tln.total.heat), ['-3,-2']);
assert.deepEqual(Object.keys(all.total.heat), ['0,0'], 'both cities: Tartu\'s map squares only');
assert.deepEqual(all.heatTln, { '-3,-2': 2400 }, 'and Tallinn\'s apart, for the map card\'s button');
assert.deepEqual([tar.total.race.n, tln.total.race.n, all.total.race.n], [1, 1, 2], 'races per city');
assert.deepEqual([tar.total.raceBest.impreza, tln.total.raceBest.impreza], [75000, 82000]);
assert.deepEqual([tar.load.onMax, tln.load.onMax, all.load.onMax], [30, 12, 42], 'the busiest minute of the two together');
assert.deepEqual([all.split.tartu.sessions, all.split.tallinn.sessions], [30, 12]);
assert.deepEqual([all.split.tartu.load.onMax, all.split.tallinn.load.onMax], [30, 12]);
const near = (got, want, what) => assert.ok(Math.abs(got - want) <= 1, `${what}: ${got}, want about ${want}`);
near(all.players.n.all, 42, 'players, both'); near(tar.players.n.all, 30, 'players, Tartu'); near(tln.players.n.all, 12, 'players, Tallinn');
near(tln.players.n.drive, 8, 'Tallinn drivers'); near(tln.players.n.lap, 3, 'Pirita-Kose lap players');
near(all.split.tallinn.players.n.all, 12, 'Tallinn players in the split');
assert.equal(tln.players.n.stage, undefined, 'no Majoraadi in Tallinn');
assert.equal(all.daily.at(-1).tln.sessions, 12, 'Tallinn\'s part of each day');
assert.equal(all.daily.at(-1).sessions, 42);
assert.deepEqual([all.board.toomemagi.laps, all.boardTln.velo.laps, all.boardTln.tower.laps], [10, 2, 1], 'both boards');
assert.equal(tar.boardTln, null); assert.equal(tln.board, null);
assert.deepEqual(all.drivers.top.map((x) => x.name).sort(), ['A', 'B', 'C'], 'both cities\' drivers, the same minute');
const h24 = await get('hours=24'), h24t = await get('hours=24&city=tallinn');
assert.equal(h24.total.sessions, 42); assert.equal(h24t.total.sessions, 12);
assert.equal(h24.visits.at(-1).tln.velo, 2);
assert.equal(h24t.visits.at(-1).velo, 2);
assert.ok(!/"u":\[/.test(JSON.stringify(all)), 'no slots in the answer');

// Pärnu, the third city (its launch, 9 Dec 2026): its bundles under `prn`, its rallycross as tl rx:..., its room's
// minute and race, its own board; posted after the two-city figures above, so those stand as they were
for (let i = 0; i < 5; i++) assert.equal((await post({ v: 1, city: 'parnu', dev: 'desktop', u: browser(), first: { dev: 'desktop', os: 'macOS', br: 'Chrome', lang: 'et', src: 'direct' }, menu: 10,
  ...(i < 4 ? { drive: 200, km: 4, drove: true, car: { lfa: 200 }, heat: { '1,1': 200 } } : {}),
  ...(i < 2 ? { laps: { start: 1, cp1: 1, finish: 1 }, lapCar: { lfa: 1 }, runT: { lap: 100 } } : {}),
  ...(i === 0 ? { tl: { 'rx:start': 3, 'rx:finish': 2, 'rx:x': 1, 'rx:pen': 1 }, tlCar: { 'rx:lfa': 2 }, runT: { rx: 160 }, runKm: { rx: 2 } } : {}),
  ...(i === 1 ? { ad: { 'aa:v': 3, 'aa:s': 12 } } : {}) })).ok, true);
S.addLoad({ v: 1, city: 'parnu', t: clock + 40000, on: 5, drv: 4, wait: 0, cap: 100, drivers: ['D'] });
S.addRace(race('parnu', 101000));
const all3 = await get('days=7'), prn = await get('days=7&city=parnu'), tar3 = await get('days=7&city=tartu'), tln3 = await get('days=7&city=tallinn');
assert.equal(prn.city, 'parnu');
assert.deepEqual([all3.total.sessions, tar3.total.sessions, tln3.total.sessions, prn.total.sessions], [47, 30, 12, 5], 'Pärnu\'s visits its own');
assert.deepEqual([prn.total.laps.finish, tar3.total.laps.finish, all3.total.laps.finish], [2, 6, 11], 'Audru laps never in Toomemägi\'s');
assert.deepEqual(prn.total.tl, { 'rx:start': 3, 'rx:finish': 2, 'rx:x': 1, 'rx:pen': 1 }, 'the rallycross');
assert.deepEqual(prn.total.tlCar, { 'rx:lfa': 2 });
assert.deepEqual([prn.total.runT.rx, prn.total.runKm.rx], [160, 2]);
// the day's figures on every timed track for the hotlapping card's columns per day (10 Dec 2026): each city's own tracks
// only, Toomemägi never with Pirita-Kose's or Audru's laps, nothing for a track without any
assert.equal(all3.daily.length, 1);
assert.deepEqual(all3.daily[0].hl.toome, [480, 29.4, 12, 6], 'Toomemägi\'s day');
assert.deepEqual(Object.keys(all3.daily[0].hl).sort(), ['audru', 'pirita', 'rx', 'stage', 'toome', 'velo'], 'every track that had laps that day');
assert.deepEqual(all3.daily[0].hl.rx, [160, 2, 3, 2], 'the rallycross\'s day');
assert.deepEqual(Object.keys(prn.daily[0].hl).sort(), ['audru', 'rx'], 'one city: its own tracks');
assert.deepEqual(tar3.daily[0].hl.toome, all3.daily[0].hl.toome, 'Tartu alone the same');
assert.deepEqual(tln3.total.tl, tln.total.tl, 'Tallinn\'s short laps as they were');
assert.deepEqual(Object.keys(prn.total.heat), ['1,1']);
assert.deepEqual(Object.keys(all3.total.heat), ['0,0'], 'all cities: Tartu\'s map squares only');
assert.deepEqual(all3.heatPrn, { '1,1': 800 }, 'and Pärnu\'s apart, for the map card\'s button');
assert.deepEqual([prn.total.race.n, all3.total.race.n], [1, 3], 'races per city');
assert.deepEqual([prn.load.onMax, all3.load.onMax], [5, 47], 'the busiest minute of the three together');
assert.deepEqual([all3.split.parnu.sessions, all3.split.parnu.load.onMax], [5, 5]);
near(prn.players.n.all, 5, 'players, Pärnu'); near(prn.players.n.lap, 2, 'Audru lap players'); near(all3.players.n.all, 47, 'players, all');
near(tar3.players.n.all, 30, 'Tartu players without Pärnu\'s');
assert.equal(all3.daily.at(-1).prn.sessions, 5); assert.equal(all3.daily.at(-1).prn.rx, 2);
assert.deepEqual([all3.boardPrn.toomemagi.laps, all3.boardPrn.rx.laps, prn.boardPrn.rx.laps], [4, 3, 3], 'Pärnu\'s board');
assert.equal(prn.board, null); assert.equal(prn.boardTln, null); assert.equal(tar3.boardPrn, null);
assert.ok(all3.drivers.top.some((x) => x.name === 'D'), 'Pärnu\'s drivers');
assert.equal(all3.total.ad['aa:v'], 3, 'Pärnu\'s banner views at the row\'s top, for /andersons');
assert.equal(prn.total.ad, undefined);
const h24p = await get('hours=24&city=parnu'), h24a = await get('hours=24');
assert.equal(h24p.total.sessions, 5); assert.equal(h24a.visits.at(-1).prn.rx, 2); assert.equal(h24p.visits.at(-1).rx, 2);
console.log('server: ok');

// the online list's hotlap (Martin 1 Dec 2026: "add to driving if there is a hotlap ongoing. for both cities and specify
// which one"): a lobby over node:sqlite with three cars on the map, their newest positions as the page sends them
{
  globalThis.Date = RealDate;
  globalThis.WebSocketRequestResponsePair = class {};
  const { Lobby } = await import(new URL('worker/index.js', root).href);
  const { toXZ } = await import(new URL('src/race/velorules.js', root).href);
  const mk = () => { const d = new DatabaseSync(':memory:'); return { exec: (q, ...a) => { const st = d.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } }; };
  const online = async (city, cars) => {
    const now = RealDate.now();
    const socks = cars.map(([name, , drv]) => ({ att: { id: name, name, car: 'focus', drv, w: drv ? 'map' : 'garage', at: now }, deserializeAttachment() { return this.att; } }));
    const ctx = { id: city, storage: { sql: mk(), setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => socks, getWebSocketAutoResponseTimestamp: () => new RealDate(), waitUntil() {} };
    const L = new Lobby(ctx, { LOBBY: { idFromName: (n) => ({ equals: (id) => id === n }) } });
    cars.forEach(([name, [x, z, fl]]) => { const p = new Array(21).fill(0); p[0] = x; p[1] = z; p[20] = fl; L.poses.set(name, { p, t: now }); });
    return (await (await L.fetch(new Request('https://x/api/online', { headers: { 'cf-connecting-ip': '1' } }))).json());
  };
  const [vx, vz] = toXZ(13, 20);
  const t = await online('tallinn', [['Velo', [vx, vz, 8], true], ['Pirita', [-700, -300, 8], true], ['Plain', [-700, -300, 0], true]]);
  const hot = Object.fromEntries(t.players.map((p) => [p.name, p.hot || null]));
  assert.deepEqual(hot, { Velo: 'velo', Pirita: 'pirita', Plain: null }, 'Tallinn: velodrome, Pirita-Kose, none');
  assert.equal(t.at.hot, 2);
  const r = await online('lobby', [['Toome', [0, 0, 8], true], ['Stage', [2660, 470, 8], true]]);
  assert.deepEqual(Object.fromEntries(r.players.map((p) => [p.name, p.hot || null])), { Toome: 'toome', Stage: null }, 'Tartu: Toomemägi; a Majoraadi run is not tagged so');
  const pa = await online('parnu', [['Audru', [-100, 170, 8], true]]);
  assert.deepEqual(pa.players.map((p) => p.hot), ['audru'], 'Pärnu: Audru');
  // Rapla, the fourth city (12 Dec 2026, live since 19 Dec): its kart track's hotlap is named, and its room tells /stats
  // its minutes, races and drag counts under its own name since its launch, as Pärnu's does
  const ra = await online('rapla', [['Kart', [7.6, 75.3, 8], true]]);
  assert.deepEqual(ra.players.map((p) => p.hot), ['rapla'], 'Rapla: the kart track');
  {
    const told = [];
    const say = (what) => async (x) => { told.push(`${what} ${x.city || 'tartu'}`); };
    const STATS = { idFromName: () => 'stats', get: () => ({ addLoad: say('load'), addRace: say('race'), addDrag: say('drag') }) };
    for (const city of ['rapla', 'parnu']) {
      const now = RealDate.now();
      const socks = [{ att: { id: 'A', name: 'A', car: 'focus', drv: true, w: 'map', at: now }, deserializeAttachment() { return this.att; } }];
      const ctx = { id: city, storage: { sql: mk(), setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => socks, getWebSocketAutoResponseTimestamp: () => new RealDate(), waitUntil() {} };
      const L = new Lobby(ctx, { LOBBY: { idFromName: (n) => ({ equals: (id) => id === n }) }, STATS });
      L.loadTick(now); L.raceStat({ n: 2 }); L.dragStat({ k: 'run' });
    }
    await new Promise((r) => setTimeout(r, 20));
    assert.deepEqual(told, ['load rapla', 'race rapla', 'drag rapla', 'load parnu', 'race parnu', 'drag parnu'], 'Rapla\'s and Pärnu\'s rooms tell /stats under their own names');
  }
  globalThis.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [clock])); } static now() { return clock; } };
  console.log('online hotlaps: ok');
}

// Helsinki (live since 26 Dec 2026): its drag runs are an eighth of a mile, so all cities together leave them out. From its first
// bundle on /stats of all cities answered 500 for that: what is left out on purpose came to `sumDays` as undefined
{
  for (const city of ['hameenlinna', 'helsinki']) assert.equal((await post({ v: 1, city, dev: 'desktop', u: browser(), first: { dev: 'desktop', os: 'Windows', br: 'Chrome', lang: 'fi', src: 'direct' }, menu: 10, drive: 100, km: 2, drove: true, car: { lfa: 100 }, laps: { start: 1, finish: 1 }, lapCar: { lfa: 1 } })).ok, true);
  const before = (await get('days=7')).total;
  assert.equal(S.addDrag({ v: 1, city: 'helsinki', k: 'prac', l: [{ car: 'lfa', et: 6.5, trap: 180, rt: 0.6, inp: 'kb', name: 'M' }] }), true);
  assert.equal((await get('days=7&city=helsinki')).total.drag.runs, 1);
  for (const q of ['days=7', 'days=all', 'hours=24']) {
    const a = await get(q);
    assert.equal(a.error, undefined, `${q}: an answer`);
    assert.equal(a.total.sessions, before.sessions, `${q}: every city's visits`);
    assert.deepEqual([a.split.helsinki.sessions, a.split.hameenlinna.sessions], [1, 1], `${q}: Helsinki's and Hämeenlinna's own`);
    assert.deepEqual(a.total.drag, before.drag, `${q}: Malmi's runs not among Ülenurme's`);
  }
  console.log('Helsinki among all cities: ok');
}
if (arg('browser', '1') === '0') process.exit(0);
globalThis.Date = RealDate;
const answers = { all: all3, tartu: tar3, tallinn: tln3, parnu: prn, h_all: h24a, h_tallinn: h24t, h_parnu: h24p, h_tartu: await (async () => { globalThis.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [clock])); } static now() { return clock; } }; const r = await get('hours=24&city=tartu'); globalThis.Date = RealDate; return r; })() };
// (the page draws its days up to today: move the test's days onto today's dates)
const today = new RealDate().toLocaleDateString('sv-SE', { timeZone: 'Europe/Tallinn' });
for (const k of ['all', 'tartu', 'tallinn', 'parnu']) { const a = answers[k]; a.to = today; a.daily.forEach((r) => { r.day = today; }); }
// (30 days: three days of the same answer, the card's columns per day; 10 Dec 2026)
const dayBack = (n) => new RealDate(RealDate.now() - n * 864e5).toLocaleDateString('sv-SE', { timeZone: 'Europe/Tallinn' });
answers.d30 = { ...answers.all, days: 30, daily: [2, 1, 0].map((n) => ({ ...answers.all.daily[0], day: dayBack(n), hl: n === 1 ? { toome: [3600, 100, 50, 10] } : answers.all.daily[0].hl })) };
for (const k of ['h_all', 'h_tartu', 'h_tallinn', 'h_parnu']) { const a = answers[k]; const hr = Math.floor(RealDate.now() / 36e5) * 36e5; a.visits.forEach((r) => { r.at = hr; }); }
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const out = arg('out', null);
if (out) mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const srv = createServer((q, s) => {
  const p = new URL(q.url, 'http://x').pathname;
  const f = new URL('public' + (p === '/stats' ? '/stats.html' : p), root);
  if (!existsSync(f)) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'content-type': types[f.pathname.slice(f.pathname.lastIndexOf('.'))] || 'application/octet-stream' });
  s.end(readFileSync(f));
}).listen(0);
const port = srv.address().port;
const errors = [];
const pw = await chromium.launch();
const WHO = { tartu: ['TartuTiit', 'toome', 3], tallinn: ['TallinnTom', 'pirita', 2], parnu: ['PärnuPeeter', 'audru', 1] };
const online = (city) => { if (!WHO[city || 'tartu']) return JSON.stringify({ now: RealDate.now(), total: 0, drv: 0, at: {}, players: [] }); const [name, hot, total] = WHO[city || 'tartu']; return JSON.stringify({ now: RealDate.now(), total, drv: 1, at: { hot: 1 }, players: [{ name, car: 'focus', drv: true, hot, since: RealDate.now() - 60000 }] }); };
for (const [dev, opts] of [['desktop', { viewport: { width: 1280, height: 900 }, deviceScaleFactor: out ? 2 : 1 }], ['phone', { ...devices['iPhone 13'] }]]) {
  const c = await pw.newContext(opts);
  const p = await c.newPage();
  p.on('pageerror', (e) => errors.push(`${dev}: ${e.message}`));
  await p.route('**/api/stats?**', (rt) => { const u = new URL(rt.request().url()); const cty = u.searchParams.get('city') || 'all'; rt.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(u.searchParams.get('days') === '30' && cty === 'all' ? answers.d30 : answers[(u.searchParams.get('hours') ? 'h_' : '') + cty]) }); });
  await p.route('**/api/online**', (rt) => rt.fulfill({ status: 200, contentType: 'application/json', body: online(new URL(rt.request().url()).searchParams.get('city')) }));
  // Both cities, the default (Martin 1 Dec 2026): shared cards added together, each city's circuits apart, a map button per
  // city; and Tartu or Tallinn alone ("still leave the toggle options")
  const views = [
    ['all', ['CITY BY CITY', 'PIRITA-KOSE LAP', 'TOOMEMÄGI LAP', 'VELODROME AND TV TOWER TERRACE', 'VELODROME BOARD, ALL TIME', 'TV TOWER TERRACE BOARD',
      'ONLINE RACES IN TALLINN', 'ONLINE NOW IN TALLINN', 'TALLINNTOM', 'TARTUTIIT', 'MAJORAADI STAGE', 'WHERE PEOPLE DRIVE IN TARTU', 'PIRITA-KOSE HOTLAP', 'TOOMEMÄGI HOTLAP', 'STATS · 6 ONLINE', '1 ON A HOTLAP', '47\nGAME VISITS',
      'AUDRU CIRCUIT LAP', 'AUDRU RALLYCROSS', 'RALLYCROSS BOARD, ALL TIME', 'ONLINE RACES IN PÄRNU', 'ONLINE NOW IN PÄRNU', 'PÄRNUPEETER', 'AUDRU HOTLAP', 'RALLYCROSS LAPS FINISHED']],
    ['tartu', ['TOOMEMÄGI LAP', 'MAJORAADI STAGE', 'TARTUTIIT', 'WHERE PEOPLE DRIVE IN TARTU', '30\nGAME VISITS'], ['PIRITA-KOSE', 'VELODROME', 'TALLINNTOM', 'AUDRU', 'PÄRNUPEETER']],
    ['tallinn', ['PIRITA-KOSE LAP', 'HOW PIRITA-KOSE LAPS ENDED', 'VELODROME LAPS FINISHED PER CAR', 'WHERE PEOPLE DRIVE IN TALLINN', 'TALLINNTOM', '12\nGAME VISITS'], ['MAJORAADI STAGE', 'TOOMEMÄGI LAP', 'TARTUTIIT', 'AUDRU']],
    ['parnu', ['AUDRU CIRCUIT LAP', 'HOW AUDRU CIRCUIT LAPS ENDED', 'AUDRU RALLYCROSS', 'AUDRU RALLYCROSS LAPS FINISHED PER CAR', 'AUDRU RALLYCROSS BOARD, ALL TIME', 'AUDRU CIRCUIT LAP BOARD, ALL TIME', 'WHERE PEOPLE DRIVE IN PÄRNU', 'PÄRNUPEETER', 'AUDRU HOTLAP', '5\nGAME VISITS'],
      ['MAJORAADI STAGE', 'TOOMEMÄGI LAP', 'PIRITA-KOSE', 'VELODROME', 'TARTUTIIT', 'TALLINNTOM']],
  ];
  for (const [cty, words, not = []] of views) for (const per of ['7', '1']) {
    const hash = [per === '1' ? '' : 'days=7', cty === 'all' ? '' : 'city=' + cty].filter(Boolean).join('&');
    await p.goto(`http://localhost:${port}/stats?r=${cty}${per}${hash ? '#' + hash : ''}`, { waitUntil: 'domcontentloaded' });
    await p.waitForSelector('.tiles', { timeout: 30000 });
    await p.waitForFunction((w) => document.body.innerText.toUpperCase().includes(w), ({ tartu: 'TARTUTIIT', parnu: 'PÄRNUPEETER' })[cty] || 'TALLINNTOM', { timeout: 10000 }).catch(() => {});
    await p.waitForTimeout(400);
    const txt = await p.evaluate(() => document.body.innerText.toUpperCase());
    for (const w of words) assert.ok(txt.includes(w), `${dev} ${cty} ${per}: shows "${w}"`);
    for (const w of not) assert.ok(!txt.includes(w), `${dev} ${cty} ${per}: no "${w}"`);
    // (a hotlap row says only its track, no "driving"; the total online at the top and in the title, Martin 2 Dec 2026)
    assert.ok(!txt.includes('DRIVING · '), `${dev} ${cty}: no "driving ·" before a hotlap`);
    assert.equal(await p.title(), `LINNARING · STATS · ${{ all: 6, tartu: 3, tallinn: 2, parnu: 1 }[cty]} ONLINE`);
    assert.equal(await p.locator('.range.city button[aria-pressed="true"]').getAttribute('data-city'), cty, 'the switch shows the city');
    // every timed track together at the top (Martin 10 Dec 2026): the city's tracks in the table, each column's
    // segments the whole column, the totals over them
    const hl = await p.evaluate(() => {
      const card = [...document.querySelectorAll('.card')].find((c) => /HOTLAPPING ON EVERY TIMED TRACK/i.test(c.querySelector('h2')?.textContent || ''));
      if (!card) return null;
      return { first: card === document.querySelector('.grid > .card'), rows: [...card.querySelectorAll('table.hlt tbody tr')].map((r) => r.cells[0].textContent.replace(/runs$/, '')),
        figs: [...card.querySelectorAll('.hl .fig b')].map((b) => b.textContent),
        fill: [...card.querySelectorAll('.hl .stk')].map((st) => Math.round([...st.children].reduce((a, d) => a + d.getBoundingClientRect().height, 0))) };
    });
    assert.ok(hl, `${dev} ${cty} ${per}: the hotlapping card`);
    assert.ok(hl.first, `${dev} ${cty}: the hotlapping card first`);
    const HLR = { tartu: ['Toomemägi', 'Majoraadi stage', 'Drag strip'], tallinn: ['Pirita-Kose', 'Velodrome'], parnu: ['Audru circuit', 'Audru rallycross'], rapla: ['Rapla KART', 'Rapla SUPERMOTO'], hameenlinna: ['Ahvenisto', 'Ahvenisto rallycross'], helsinki: ['Helsinki Thunder', 'Malmi drag strip'] };
    assert.deepEqual(hl.rows, cty === 'all' ? [...HLR.tartu, ...HLR.tallinn, ...HLR.parnu, ...HLR.rapla, ...HLR.hameenlinna, ...HLR.helsinki] : HLR[cty], `${dev} ${cty}: the tracks`);
    assert.ok(hl.fill.every((h, i) => (/^0(\.0)?( km)?$/.test(hl.figs[i]) ? h === 0 : Math.abs(h - 200) <= 1)), `${dev} ${cty}: each column filled, an empty one when its total is 0 (${hl.fill}; ${hl.figs})`);
    // (Tartu: 6 Toomemägi laps of 80 s and 4.9 km, 12 started; 2 Majoraadi runs. Tallinn: a Pirita-Kose lap of 75 s, the
    // velodrome's 80 s, the terrace not in the card. Pärnu: an Audru lap of 100 s, the rallycross's 160 s and 2 km)
    const LAPS0 = { all: ['15 min', '31.4 km', '26', '17'], tartu: ['8 min', '29.4 km', '14', '8'], tallinn: ['3 min', '0.0 km', '7', '5'], parnu: ['4 min', '2.0 km', '5', '4'] }[cty];
    assert.deepEqual(hl.figs, LAPS0, `${dev} ${cty}: the totals ${hl.figs}`);
    if (cty === 'all') {
      // (each track's hotlap its own colour)
      const cols = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('.who b.hot')].map((b) => [b.className, getComputedStyle(b).color])));
      assert.ok(cols['hot pirita'] && cols['hot toome'] && cols['hot pirita'] !== cols['hot toome'], `hotlap colours ${JSON.stringify(cols)}`);
      await p.click('button.mapcity[data-c="tallinn"]');
      await p.waitForFunction(() => document.body.innerText.toUpperCase().includes('WHERE PEOPLE DRIVE IN TALLINN'), null, { timeout: 5000 });
      assert.equal(await p.evaluate(() => !document.getElementById('frzmap')), true, 'no freeze map on Tallinn\'s');
      await p.click('button.mapcity[data-c="parnu"]');
      await p.waitForFunction(() => document.body.innerText.toUpperCase().includes('WHERE PEOPLE DRIVE IN PÄRNU'), null, { timeout: 5000 });
      assert.equal(await p.evaluate(() => !document.getElementById('frzmap')), true, 'no freeze map on Pärnu\'s');
    } else assert.equal(await p.locator('button.mapcity').count(), 0, 'one city: its own map, no map button');
    const wide = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    assert.ok(wide <= 0, `${dev} ${cty}: no sideways scroll (${wide} px)`);
    if (out && per === '7') await p.screenshot({ path: `${out}/stats-${cty}-${dev}.png`, fullPage: true });
    if (cty === 'all') await p.click('button.mapcity[data-c="tartu"]');
  }
  // 7 days and over (Martin 10 Dec 2026): one column per day of the picked total, split by track, its amount on top;
  // the 24 h columns name each slice beside them
  await p.goto(`http://localhost:${port}/stats?r=d30#days=30`, { waitUntil: 'domcontentloaded' });
  await p.waitForSelector('.hld .dc', { timeout: 30000 });
  const perDay = () => p.evaluate(() => ({ cols: document.querySelectorAll('.hld .dc').length, picked: [...document.querySelectorAll('.hlpick .fig')].map((b) => b.getAttribute('aria-pressed')),
    ems: [...document.querySelectorAll('.hld em')].map((e) => e.textContent), hs: [...document.querySelectorAll('.hld .dst')].map((e) => Math.round(e.getBoundingClientRect().height)),
    shown: getComputedStyle(document.querySelector('.hld em')).display !== 'none' }));
  let pd = await perDay();
  assert.equal(pd.cols, 3, `${dev}: a column per day`);
  assert.deepEqual(pd.picked, ['true', 'false', 'false', 'false'], `${dev}: time on the clock first`);
  assert.deepEqual(pd.ems, ['15 min', '1.0 h', '15 min'], `${dev}: each day's amount`);
  assert.ok(pd.hs[1] > pd.hs[0] * 3 && Math.abs(pd.hs[0] - pd.hs[2]) <= 1, `${dev}: heights by the day's amount (${pd.hs})`);
  await p.click('.hlpick .fig:nth-child(4)');
  pd = await perDay();
  assert.deepEqual(pd.picked, ['false', 'false', 'false', 'true'], `${dev}: finished picked`);
  assert.deepEqual(pd.ems, ['17', '10', '17'], `${dev}: finished per day`);
  assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0, `${dev}: per day, no sideways scroll`);
  if (out) await p.screenshot({ path: `${out}/stats-perday-${dev}.png`, fullPage: false });
  // (the computers by their graphics chips: src/chips.js, 24 Dec 2026)
  await p.goto(`http://localhost:${port}/stats?r=chip#days=7`, { waitUntil: 'domcontentloaded' });
  await p.waitForSelector('details[data-fold="chips"]', { timeout: 30000, state: 'attached' });
  await p.evaluate(() => { for (const k of ['tech', 'chips']) document.querySelector(`details[data-fold="${k}"]`).open = true; });
  const chips = await p.evaluate(() => [...document.querySelectorAll('details[data-fold="chips"] tbody tr')].map((r) => [...r.cells].map((c) => c.textContent)));
  assert.deepEqual(chips.map((r) => r[0]), ['Built-in graphics of up to 2015', 'Built-in graphics of 2016 to 2021'], `${dev}: a row for each kind of computer seen`);
  assert.deepEqual(chips[0].slice(1), ['4100% with the lighter page', '0.2', '25%', '0%', '0%', '75%', '0%', '6.0', '0.0', '2100% of the time', '31.54 weighed'], `${dev}: the old laptops' row`);
  assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0, `${dev}: the chips' card, no sideways scroll`);
  const phones = await p.evaluate(() => { document.querySelector('details[data-fold="phones"]').open = true; return [...document.querySelectorAll('details[data-fold="phones"] tbody tr')].map((r) => [r.dataset.tip, ...[...r.cells].map((c) => c.textContent)]); });
  assert.equal(phones.length, 1, `${dev}: one kind of phone seen`);
  assert.deepEqual(phones[0].slice(1), ['iPhone, up to the 14', '1', '0.1', '70%', '0%', '0%', '30%', '0%', '15.0', '0.0', '3100% of the time', '10%', '30%'], `${dev}: the iPhone 13's row`);
  assert.ok(phones[0][0].endsWith('Short hitches: building 3, graphics card or browser 2'), `${dev}: what its hitches were`);
  assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0, `${dev}: the phones' card, no sideways scroll`);
  if (out) { await p.waitForTimeout(600); await p.locator('details[data-fold="phones"]').screenshot({ path: `${out}/stats-phones-${dev}.png` }); }
  if (out) { await p.waitForTimeout(600); await p.locator('details[data-fold="chips"]').screenshot({ path: `${out}/stats-chips-${dev}.png` }); }
  await p.goto(`http://localhost:${port}/stats?r=h1`, { waitUntil: 'domcontentloaded' });
  await p.waitForSelector('.hlc .lbl > span', { timeout: 30000 });
  const nm = await p.evaluate(() => [...document.querySelector('.hlc .lbl').querySelectorAll(':scope > span')].map((s) => [s.textContent, s.getBoundingClientRect().top]));
  assert.ok(nm.length >= 3 && nm.every((x, i) => !i || x[1] - nm[i - 1][1] >= 14.5), `${dev}: 24 h slices named, apart (${JSON.stringify(nm)})`);
  assert.ok(nm.some((x) => /^Toomemägi \d+%$/.test(x[0])), `${dev}: name and share`);
  await c.close();
}
await pw.close();
srv.close();
assert.deepEqual(errors, []);
console.log('page: ok');
