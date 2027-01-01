// The Biķernieki speedway's laps on Riga's LAP TIMES (behind ?riga=1; src/race/speedlap.js), as tools/bikernieki-board-test.mjs has the circuit's: a robot's
// lap in the real game goes to Riga's room as track 'speed' with its split time, its drive passes the room's checks, the board shows it on a tab of its
// own and none of it on the circuit's, a press on its time plays it round the oval, and a lap quicker than the least believed is not kept.
//   node tools/speedway-board-test.mjs [port=5198]        (vite dev server; Playwright; about 2 minutes)
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { readFileSync } = await import('node:fs');
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const root = new URL('..', import.meta.url).href.replace(/\/$/, ''), LAP = JSON.parse(readFileSync(new URL('../src/race/speedway.json', import.meta.url)));
const { Lobby } = await import(root + '/worker/index.js');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n });
const db = new DatabaseSync(':memory:'), cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const room = new Lobby({ id: idOf('riga'), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), acceptWebSocket() {}, blockConcurrencyWhile: (f) => f(), waitUntil() {} },
  { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
check(room.city === 'riga', "Riga's room knows its city", room.city);
// (the server's lap clock left out, as in tools/rx-replay-test.mjs: this robot drives its lap in seconds; the clock is every track's own test)
room.lapClock = () => '';
// (the board as Riga's room had it until 1 Jan 2027: kept from before the speedway, with no part for it. Each speedway lap failed on that)
{ const old = room.rebuildBoard(); delete old.speed; room.cache = old; room.saveBoard(); room.cache = null; }

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], replays = [], lines = [], answers = [], ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Robot'); sessionStorage.setItem('seeded', '1'); } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const ask = async (path, method, body, ip) => { const res = await room.fetch(new Request(`https://www.linnaring.com${path}`, { method, body, headers: { 'content-type': 'application/json', 'cf-connecting-ip': ip } })); return [res.status, await res.text()]; };
await ctx.route('**/api/**', async (r) => {
  const u = new URL(r.request().url()), q = u.pathname, post = r.request().method() === 'POST', riga = u.searchParams.get('city') === 'riga';
  if (q === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
  if (q === '/api/line') { lines.push(r.request().postDataJSON()); const [status, body] = await ask(`${q}${u.search}`, 'POST', r.request().postData(), '10.1.2.7'); lines.at(-1).got = status; return r.fulfill({ status, contentType: 'application/json', body }); }
  if (q === '/api/replay' && post) replays.push(r.request().postDataJSON());
  // (a ticket from ten minutes back, signed by the room: the robot drives its lap in a few seconds of the clock)
  if (q === '/api/ticket' && riga) { const s = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`; return r.fulfill({ json: { key: `${s}.${await room.sign(s)}` } }); }
  if (q === '/api/replay' && riga && !post) {                                    // (packed bytes, with the room's own headers)
    const res = await room.fetch(new Request(`https://www.linnaring.com${q}${u.search}`, { headers: { 'cf-connecting-ip': '10.1.2.5' } }));
    return r.fulfill({ status: res.status, headers: Object.fromEntries(res.headers), body: Buffer.from(await res.arrayBuffer()) });
  }
  if (['/api/board', '/api/top', '/api/lap', '/api/replay', '/api/mark'].includes(q) && riga) {
    const [status, body] = await ask(`${q}${u.search}`, post ? 'POST' : 'GET', post ? r.request().postData() : undefined, '10.1.2.5');
    if (post) answers.push(`${q} ${status} ${body.slice(0, 200)}`);
    return r.fulfill({ status, contentType: 'application/json', body });
  }
  return r.fulfill({ json: q === '/api/name' ? { name: 'Robot' } : {} });
});
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?drive&nointro&riga=1&city=riga&linelog=1&q=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 300000 });
await p.waitForTimeout(6000);
// (a lap robot as tools/speedway-test.mjs has, over the line once more for the drive's end)
await p.evaluate(async (c) => { await __game.world.loadAround(c[0], c[1], 260); }, LAP.pts[230]);
await p.waitForFunction(() => __game.speedway?.()?.done, null, { timeout: 120000 });
await p.evaluate(() => document.querySelector('[data-act="track-speed"]').click());
await p.waitForTimeout(3000);
const laps = await p.evaluate(({ L, R, P }) => {
  const g = __game, c = g.car, S = g.speedLap(), lap = S.lap, N = P.length, dt = 1 / 60, n0 = lap.laps.length;
  const T = P.map((q, i) => { const ux = R[i][0] - L[i][0], uz = R[i][1] - L[i][1], t = 4 / Math.hypot(ux, uz); return [L[i][0] + ux * t, L[i][1] + uz * t]; });
  const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
  S.teleported(); g.place(S.spawnPose()); g.sim(0.5, {});
  let i = 0, after = 0;
  for (let k = 0; k < 60 / dt && after < 240; k++) {
    let d = 1e9, j = i; for (let m = i - 3; m <= i + 6; m++) { const u = ((m % N) + N) % N, e = Math.hypot(c.x - T[u][0], c.z - T[u][1]); if (e < d) { d = e; j = u; } } i = j;
    const t = T[(i + 4 + Math.round(Math.abs(c.vx) * 0.3)) % N], e = wrap(Math.atan2(t[0] - c.x, -(t[1] - c.z)) - c.yaw);
    g.sim(dt, { up: Math.max(0, Math.min(1, (10.5 - c.vx) * 0.5)), down: 0, steer: Math.max(-1, Math.min(1, e * 2.2)) });
    lap.update(c, c.spec.id, c.spec.short, 'kb');
    if (lap.laps.length > n0) after++;
  }
  return lap.laps.slice(n0).map((l) => ({ ms: l.ms, pen: l.pen || 0 }));
}, { L: LAP.L, R: LAP.R, P: LAP.pts });
check(laps.length >= 1 && !laps[0].pen, "a robot's lap timed", laps.map((l) => (l.ms / 1000).toFixed(2)).join(', '));
for (let t = 0; t < 80 && !(posted.length && answers.some((a) => a.startsWith('/api/replay'))); t++) await p.waitForTimeout(500);
const l = posted[0];
check(!!l && l.track === 'speed' && l.splits?.length === 1 && !!l.k, 'sent to the server as track speed, with its split time and ticket', JSON.stringify(l || null).slice(0, 220));
const kept = () => db.prepare("SELECT name, car, ms, splits, cp, hold FROM laps").all();
const rep = answers.filter((a) => a.startsWith('/api/replay'));
check(answers.some((a) => /^\/api\/lap 200/.test(a)), "Riga's room takes the lap", answers.filter((a) => a.startsWith('/api/lap')).join(' | '));
check(replays.length >= 1 && rep.length >= 1 && rep.every((a) => /replay 200/.test(a)), "the record's drive passes the room's gates, car check and limits", rep.join(' | ') || 'none sent');
for (let t = 0; t < 40 && !lines[0]?.got; t++) await p.waitForTimeout(500);
check(lines.length >= 1 && lines.every((x) => x.track === 'speed' && x.got === 200) && !lines[0].part && lines[0].ms === laps[0].ms, "the lap's drive is logged for the worn line", lines.map((x) => `${x.track} ${x.ms} ${x.part || ''} ${x.got}`).join(' | ') || 'none sent');
if (l) {
  // the same lap sent again by a later visit that has no drive of it any more: the one logged for the worn line stands for it
  for (const t of ['laps', 'replays', 'top_drives']) sql.exec(`DELETE FROM ${t}`);
  room.rpIndex = null; room.cache = room.rebuildBoard();
  const late = JSON.parse((await ask('/api/lap?city=riga', 'POST', JSON.stringify({ laps: [{ ...l, ago: 30000 }] }), '10.1.2.8'))[1]);
  check(!late.hold && late.board?.speed?.allTime?.[0]?.ms === l.ms && late.board?.rp?.speed?.[l.car] === l.ms, 'a lap sent late is on the board by its logged drive', JSON.stringify({ hold: late.hold, best: late.board?.speed?.allTime?.[0] }));
  const now = new Date().toISOString();
  // and before Riga's launch nothing waits there: a late one without any drive stands, and so do the laps that were waiting and the logged ones
  sql.exec('CREATE TEMP TABLE kept AS SELECT * FROM replays');        // (the record's drive, for the watching below)
  for (const t of ['laps', 'replays', 'top_drives', 'lapseen']) sql.exec(`DELETE FROM ${t}`);
  room.rpIndex = null; room.cache = room.rebuildBoard();
  const bare = JSON.parse((await ask('/api/lap?city=riga', 'POST', JSON.stringify({ laps: [{ ...l, ms: l.ms - 7, ago: 700000, k: await (async (s) => `${s}.${await room.sign(s)}`)(`${(Date.now() - 3600000).toString(36)}.0123456789abcdee`) }] }), '10.1.2.9'))[1]);
  check(!bare.hold && bare.board?.speed?.allTime?.[0]?.ms === l.ms - 7, 'a late lap with no drive is on the board too', JSON.stringify(bare).slice(0, 160));
  sql.exec('UPDATE laps SET hold = 1');
  sql.exec('INSERT INTO lapseen (sid, ms, took, at, car, name) VALUES (?, ?, ?, ?, ?, ?)', 'x', l.ms - 2000, l.ms - 2000, Date.now(), l.car, 'Seen');
  sql.exec("DELETE FROM meta WHERE k = 'riga-unchecked'");
  new Lobby(room.ctx, room.env); room.cache = null;
  const all = db.prepare('SELECT name, ms, pen, hold FROM laps ORDER BY ms').all();
  check(all.length === 2 && all.every((x) => x.hold === null) && all[1].name === 'Seen' && all[1].ms === l.ms && all[1].pen === 2 && room.board().speed.laps === 2, 'the waiting and the logged laps are put on the board once', JSON.stringify(all));
  sql.exec('DELETE FROM laps');
  sql.exec('INSERT INTO replays SELECT * FROM kept');
  room.rpIndex = null;
  sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', 901, 'speed', 'Robot', l.car, l.ms, now, now.slice(0, 10), JSON.stringify(l.splits), l.cp || '', 'kb', l.ty || 'road');
  room.cache = room.rebuildBoard(); room.saveBoard();
  const bd = JSON.parse((await ask('/api/board?city=riga', 'GET', undefined, '10.1.2.3'))[1]);
  check(bd.speed?.allTime?.length === 1 && bd.speed.allTime[0].ms === l.ms && !bd.allTime?.length, "Riga's board has it", JSON.stringify({ laps: bd.speed?.laps, best: bd.speed?.allTime?.[0]?.ms, circuit: bd.laps }));
  const quick = { ...l, ms: 11000, splits: [5000] }, n0 = kept().length;
  const no = await ask('/api/lap?city=riga', 'POST', JSON.stringify({ laps: [quick] }), '10.1.2.6');
  check(kept().length === n0, 'a lap under the least believed is not kept', no.join(' ').slice(0, 160));
  await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); document.querySelector('#board [data-track="speed"], #board [data-trk="speed"]')?.click(); });
  await p.waitForFunction(() => /ROBOT/i.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 20000 }).catch(() => {});
  const txt = await p.$eval('#board', (e) => e.innerText).catch(() => '');
  check(/SPEEDWAY/.test(txt) && /ROBOT/i.test(txt), 'the board on the page shows SPEEDWAY with it', txt.replace(/\s+/g, ' ').slice(0, 200));
  // the replay: a press on the time, and the camera goes round the course (nothing drawn meanwhile: a replay's clock follows the frames)
  await p.evaluate(() => { __game.renderer.render = () => {}; });
  check(await p.$$eval('#board .rp', (e) => e.length) > 0, "its time is marked as one to watch");
  await p.click('#board .rp:visible', { timeout: 15000 }).catch((e) => console.log('     click:', e.message.slice(0, 160)));
  await p.waitForFunction(() => __game.watch?.()?.active, null, { timeout: 60000 }).catch(() => {});
  const way = await p.evaluate(async (P) => {
    const out = [], c = __game.camera.position;
    for (let k = 0; k < 6; k++) { let d = 1e9, at = 0; P.forEach((q, i) => { const e = Math.hypot(c.x - q[0], c.z - q[1]); if (e < d) { d = e; at = i; } }); out.push([at, +d.toFixed(1)]); await new Promise((f) => setTimeout(f, 3000)); }
    return { on: !!__game.watch?.()?.active, out };
  }, LAP.pts);
  check(way.on && new Set(way.out.map((w) => Math.round(w[0] / 20))).size > 3 && way.out.every((w) => w[1] < 40), 'and plays round the lap', JSON.stringify(way.out));
}
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
