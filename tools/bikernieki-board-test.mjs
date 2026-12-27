// The Biķernieki lap on Riga's LAP TIMES (behind ?riga=1; src/race/bikernieki.json): a robot's lap in the real game goes to Riga's room (a Lobby over
// node:sqlite, as tools/rapla-sm-board-test.mjs has Rapla's) with its split times, the record's drive is sent after it and passes the room's own checks
// (gates, crashes, the car, the course's limits), the board shows it, a press on its time plays it round the lap, and a lap quicker than the least
// believed is not kept.
//   node tools/bikernieki-board-test.mjs [port=5198] [secs=230]        (vite dev server; Playwright; about 3 minutes)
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
const root = new URL('..', import.meta.url).href.replace(/\/$/, ''), LAP = JSON.parse(readFileSync(new URL('../src/race/bikernieki.json', import.meta.url)));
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

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], replays = [], answers = [], ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Robot'); sessionStorage.setItem('seeded', '1'); } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const ask = async (path, method, body, ip) => { const res = await room.fetch(new Request(`https://www.linnaring.com${path}`, { method, body, headers: { 'content-type': 'application/json', 'cf-connecting-ip': ip } })); return [res.status, await res.text()]; };
await ctx.route('**/api/**', async (r) => {
  const u = new URL(r.request().url()), q = u.pathname, post = r.request().method() === 'POST', riga = u.searchParams.get('city') === 'riga';
  if (q === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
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
await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?drive&nointro&riga=1&city=riga&linelog=0&q=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 300000 });
await p.waitForTimeout(6000);
// (a lap robot as tools/bikernieki-test.mjs has, over the line once more for the drive's end)
const laps = await p.evaluate(async ({ secs, P }) => {
  const g = __game, car = g.car, race = g.race(), dt = 1 / 60, N = P.length;
  { const k = N - 22, q = P[k], n = P[k + 1]; g.place({ x: q[0], z: q[1], yaw: Math.atan2(n[0] - q[0], -(n[1] - q[1])) }); g.sim(1, {}); }
  const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
  const curv = (i) => { const a = P[(i - 4 + N) % N], b = P[i % N], c = P[(i + 4) % N]; return Math.abs(wrap(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]))) / 8; };
  const n0 = race.laps.length;
  let i = N - 22, after = 0;
  for (let k = 0; k < secs / dt && after < 240; k++) {
    let d = 1e9, j = i;
    for (let m = i - 2; m <= i + 6; m++) { const q = P[((m % N) + N) % N], e = Math.hypot(car.x - q[0], car.z - q[1]); if (e < d) { d = e; j = ((m % N) + N) % N; } }
    i = j;
    let sp = 48; for (let a = 0; a < 90; a += 2) sp = Math.min(sp, Math.sqrt(4 / Math.max(curv(i + a), 1e-4) + 2 * 3 * Math.max(0, a - 2) * 2));
    sp = Math.max(6, sp);
    const t = P[(i + 3 + Math.round(Math.abs(car.vx) * 0.22)) % N], e = wrap(Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw);
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: Math.max(0, Math.min(0.9, (car.vx - sp - 0.5) * 0.45)), steer: Math.max(-1, Math.min(1, e * 2)) });
    race.update(car, car.spec.id, car.spec.short, 'kb');
    if (race.laps.length > n0) after++;
  }
  return race.laps.slice(n0).map((l) => ({ ms: l.ms, pen: l.pen || 0 }));
}, { secs: +arg('secs', '230'), P: LAP.pts });
check(laps.length >= 1 && !laps[0].pen, "a robot's lap timed", laps.map((l) => (l.ms / 1000).toFixed(2)).join(', '));
for (let t = 0; t < 80 && !(posted.length && answers.some((a) => a.startsWith('/api/replay'))); t++) await p.waitForTimeout(500);
const l = posted[0];
check(!!l && (l.track || 'toome') === 'toome' && l.splits?.length === 2 && !!l.k, 'sent to the server as the lap of the city, with its split times and ticket', JSON.stringify(l || null).slice(0, 220));
const kept = () => db.prepare("SELECT name, car, ms, splits, cp, hold FROM laps").all();
const rep = answers.filter((a) => a.startsWith('/api/replay'));
check(answers.some((a) => /^\/api\/lap 200/.test(a)), "Riga's room takes the lap", answers.filter((a) => a.startsWith('/api/lap')).join(' | '));
check(replays.length >= 1 && rep.length >= 1 && rep.every((a) => /replay 200/.test(a)), "the record's drive passes the room's gates, car check and limits", rep.join(' | ') || 'none sent');
if (l) {
  const now = new Date().toISOString();
  sql.exec('DELETE FROM laps');
  sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', 901, 'toomemagi', 'Robot', l.car, l.ms, now, now.slice(0, 10), JSON.stringify(l.splits), l.cp || '', 'kb', l.ty || 'road');
  room.cache = room.rebuildBoard(); room.saveBoard();
  const bd = JSON.parse((await ask('/api/board?city=riga', 'GET', undefined, '10.1.2.3'))[1]);
  check(bd.allTime?.length === 1 && bd.allTime[0].ms === l.ms, "Riga's board has it", JSON.stringify({ laps: bd.laps, best: bd.allTime?.[0]?.ms }));
  const quick = { ...l, ms: 61700 - 500, splits: [21000, 41000] }, n0 = kept().length;
  const no = await ask('/api/lap?city=riga', 'POST', JSON.stringify({ laps: [quick] }), '10.1.2.6');
  check(kept().length === n0, 'a lap under the least believed is not kept', no.join(' ').slice(0, 160));
  await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); });
  await p.waitForFunction(() => /ROBOT/i.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 20000 }).catch(() => {});
  const txt = await p.$eval('#board', (e) => e.innerText).catch(() => '');
  check(/BIKERNIEKI/.test(txt) && /ROBOT/i.test(txt), 'the board on the page shows BIKERNIEKI with it', txt.replace(/\s+/g, ' ').slice(0, 200));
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
  const gone = (way.out[5][0] - way.out[0][0] + LAP.pts.length) % LAP.pts.length;                  // (it may begin just before the line)
  check(way.on && gone > 10 && gone < LAP.pts.length / 2 && way.out.every((w) => w[1] < 30), 'and plays round the lap', JSON.stringify(way.out));
}
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
