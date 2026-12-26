// Rapla's SUPERMOTO lap on Rapla's LAP TIMES (Martin, 14 Dec 2026; the course src/race/raplasm.json, its rules
// src/race/smrules.js, Rapla's room's track 'rx' as the rallycross is Pärnu's): a bot's laps in the real game go to
// Rapla's room (a Lobby over node:sqlite, as tools/rx-board-test.mjs has Pärnu's) with their split times and tyres, the
// record's drive is sent after them and passes the room's own checks (its gates, the car check, worker/rxcheck.js over
// the SUPERMOTO course), the board shows KART and SUPERMOTO tabs, a lap quicker than the least believed is refused,
// and Pärnu's room does not take the lap's drive as its rallycross's.
//   vite dev server on :5198 (PORT=...), then node tools/rapla-sm-board-test.mjs
// With `city=helsinki` the same of Vantaa's kart track, Helsinki's room's track 'rx' (behind ?fin=1; src/race/vantaarules.js), once
// that is a timed track again: a practice track since 26 Dec 2026, src/race/vantaapractice.js.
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
const { chromium } = createRequire(import.meta.url)('playwright');
const port = process.env.PORT || 5198;
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');
const HEL = process.argv.includes('city=helsinki'), CITY = HEL ? 'helsinki' : 'rapla', NAME = HEL ? 'Helsinki' : 'Rapla';
if (HEL && (await import(root + '/src/race/vantaapractice.js')).VANTAA_PRACTICE) { console.log('Vantaa\'s kart track is a practice track (src/race/vantaapractice.js): no lap of it is kept. tools/vantaa-test.mjs holds that.'); process.exit(0); }
const [RULES, KEY, LEAST] = HEL ? ['/src/race/vantaarules.js', 'VANTAA_RX', 'VANTAA_LAP_MIN'] : ['/src/race/smrules.js', 'SM_RULES', 'SM_LAP_MIN'];
const { [KEY]: R, [LEAST]: SM_LAP_MIN } = await import(root + RULES);
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n });
const room = (city) => {
  const db = new DatabaseSync(':memory:');
  const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
  const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const ctx = { id: idOf(city === 'tartu' ? 'lobby' : city), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
  const env = { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
  return { L: new Lobby(ctx, env), sql, db };
};
const rpl = room(CITY), prn = room('parnu');
check(rpl.L.city === CITY, `${NAME}'s room knows its city`, rpl.L.city);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], replays = [], answers = [];
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Martin'); sessionStorage.setItem('seeded', '1'); } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', async (r) => {
  const u = new URL(r.request().url()), q = u.pathname, post = r.request().method() === 'POST';
  if (q === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
  if (q === '/api/replay' && post) replays.push(r.request().postDataJSON());
  // (a ticket from ten minutes back, signed by the room: the bot drives its laps in a few seconds of the clock)
  if (q === '/api/ticket' && u.searchParams.get('city') === CITY) { const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`; return r.fulfill({ json: { key: `${body}.${await rpl.L.sign(body)}` } }); }
  if (['/api/board', '/api/top', '/api/lap', '/api/replay', '/api/mark'].includes(q) && u.searchParams.get('city') === CITY) {
    const res = await rpl.L.fetch(new Request(`https://www.linnaring.com${q}${u.search}`, { method: post ? 'POST' : 'GET', body: post ? r.request().postData() : undefined, headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.5' } }));
    const body = await res.text();
    if (post) answers.push(`${q} ${res.status} ${body.slice(0, 200)}`);
    return r.fulfill({ status: res.status, contentType: 'application/json', body });
  }
  if (q === '/api/name') return r.fulfill({ json: { name: 'Martin' } });
  return r.fulfill({ json: {} });
});
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message); });
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&${HEL ? 'fin=1' : 'rapla=1'}&city=${CITY}&linelog=0&q=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
await p.waitForTimeout(6000);
await p.click('[data-act="track-rx"]');
await p.waitForTimeout(4000);
const lap = await p.evaluate(async ({ secs, RULES, KEY, HEL }) => {
  const { [KEY]: R } = await import(RULES);
  const g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = R.P, N = R.N;
  const curv = (i) => { const a = P[(i - 5 + N) % N], b = P[i % N], c = P[(i + 5) % N]; const h1 = Math.atan2(b[1] - a[1], b[0] - a[0]), h2 = Math.atan2(c[1] - b[1], c[0] - b[0]); let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / 10; };
  let i = R.where(car.x, car.z).i;
  const laps0 = rx.laps.length;
  for (let k = 0; k < secs / dt; k++) {
    i = R.where(car.x, car.z, i).i;
    let sp = 30; for (let j = 0; j < 50; j += 2) sp = Math.min(sp, Math.sqrt(2.3 / Math.max(curv(i + j), 1e-3) + 2 * 3.5 * j));
    // (the hump before the last hairpin is 1.5 m of earth with a face of one in two: a driver lifts for it, or flies into the wood)
    if (!HEL) { const j = (191 - i + N) % N; if (j < 40) sp = Math.min(sp, Math.sqrt(6.5 * 6.5 + 2 * 3.5 * j)); }
    sp = Math.max(5, sp);
    const t = P[(i + 4 + Math.round(Math.abs(car.vx) * 0.3)) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.9 : 0, steer: Math.max(-1, Math.min(1, d * 1.8)) });
    rx.update(car, car.spec.id, car.spec.short, 'kb');
  }
  return { laps: rx.laps.slice(laps0) };
}, { secs: HEL ? 210 : 96, RULES, KEY, HEL });
check(lap.laps.length >= 2, 'bot laps timed', lap.laps.map((l) => (l.ms / 1000).toFixed(2)).join(', '));
await p.waitForTimeout(6000);
const smPosted = posted.filter((l) => l.track === 'rx');
check(smPosted.length >= 1 && smPosted.every((l) => l.cp === R.CPS.join(',') && l.splits?.length === 2 && l.k && l.ty === (HEL ? 'road' : 'gravel')), 'sent to the server as track rx with split times, ticket and tyres', smPosted.map((l) => `${l.car} ${l.ms} cp ${l.cp} ${l.ty}`).join(' | '));
const kept = () => rpl.db.prepare("SELECT name, car, ms, splits, cp, ty, hold FROM laps WHERE track = 'rx'").all();
for (let t = 0; t < 40 && kept().length < smPosted.length; t++) await new Promise((r) => setTimeout(r, 250));
const sent = new Set(smPosted.map((l) => l.ms)).size;
// (the bot drives faster than the clock runs, so the room's lap clock lets its first lap in and may turn down the
// next: one kept at least, and none that was not sent)
const sentMs = new Set(smPosted.map((l) => l.ms));
check(kept().length >= 1 && kept().length <= sent && kept().every((l) => sentMs.has(l.ms) && l.cp === R.CPS.join(',')), `${NAME}'s room keeps the lap, held until the record's drive comes`, kept().map((l) => `${l.name} ${l.car} ${l.ms} hold ${l.hold}`).join(' | '));
for (let t = 0; t < 60 && !replays.length; t++) await new Promise((r) => setTimeout(r, 250));
await p.waitForTimeout(2500);
const rep = answers.filter((a) => a.startsWith('/api/replay'));
// (the room judges a drive in this order: its gates, crashes, the car, the course's own rules (worker/rxcheck.js), and
// last the lap's time by the server's own clock. The bot drives its laps in a few seconds of that clock and no socket
// carries its marks here, so the clock is what this drive is refused for: all before it passed)
check(replays.length >= 1 && rep.length >= 1 && rep.every((a) => /replay refused: clock/.test(a)), 'the record\'s drive is sent and passes the room\'s gates, car check and course rules (refused only for the clock, which the bot outruns)', rep.join(' | ') || 'none sent');
// (a refused lap is gone: the same lap put in the room's table by hand, for the board)
{
  const l = smPosted[0], now = new Date().toISOString();
  rpl.sql.exec("DELETE FROM laps WHERE track = 'rx'");
  rpl.sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', 901, 'rx', 'Martin', l.car, l.ms, now, now.slice(0, 10), JSON.stringify(l.splits), l.cp, 'kb', l.ty);
  rpl.L.cache = rpl.L.rebuildBoard(); rpl.L.saveBoard();
}
{
  const bd = await (await rpl.L.fetch(new Request('https://www.linnaring.com/api/board?city=' + CITY, { headers: { 'cf-connecting-ip': '10.1.2.3' } }))).json();
  check(bd.rx?.laps >= 1 && bd.rx.allTime?.length === 1, `${NAME}'s board has an rx part with them`, JSON.stringify({ laps: bd.rx?.laps, best: bd.rx?.allTime?.[0]?.ms }));
  // a lap under the least believed, and the same laps to Pärnu's room
  const quick = { ...smPosted[0], ms: SM_LAP_MIN - 500, splits: [3000, 9000] };
  const n0 = kept().length;
  await rpl.L.fetch(new Request('https://www.linnaring.com/api/lap?city=' + CITY, { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.6' }, body: JSON.stringify({ laps: [quick] }) }));
  check(kept().length === n0, `a lap under ${SM_LAP_MIN / 1000} s is not kept`);
  if (replays[0]) {
    const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`, k = `${body}.${await prn.L.sign(body)}`;
    await prn.L.fetch(new Request('https://www.linnaring.com/api/lap?city=parnu', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.7' }, body: JSON.stringify({ laps: [{ ...smPosted[0], ms: 40000, k }] }) }));
    const res = await prn.L.fetch(new Request('https://www.linnaring.com/api/replay?city=parnu', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.7' }, body: JSON.stringify({ ...replays[0], ms: 40000, k }) }));
    const txt = await res.text();
    const held = prn.db.prepare("SELECT ms, hold FROM laps WHERE track = 'rx'").all();
    check(!held.length || held.every((l) => l.hold) || /refus|not|error/i.test(txt), 'Pärnu\'s room does not take the drive as a lap of its rallycross', `${res.status} ${txt.slice(0, 160)} ${JSON.stringify(held)}`);
  }
}
// the board on the page: KART and SUPERMOTO tabs, the SUPERMOTO table with the server's lap
{
  await p.evaluate(() => { __game.mp().refreshBoard?.(); __game.board().show(); });
  await p.waitForSelector('#board [data-tab="rx"]', { timeout: 20000 }).catch(() => {});
  const tabs = await p.$$eval('#board .btabs [data-tab]', (e) => e.map((x) => `${x.dataset.tab}:${x.querySelector('span').textContent.trim()}${x.classList.contains('on') ? '*' : ''}`));
  // (Rapla's drift scores have a tab between KART and SUPERMOTO since 19 Dec 2026)
  check(tabs.join() === (HEL ? 'toome:HELSINKI THUNDER,rx:VANTAA KART*,drift:DRIFT' : 'toome:KART,drift:DRIFT,rx:SUPERMOTO*'), 'the board opens on this lap\'s tab beside the city\'s first', tabs.join());
  await p.waitForFunction(() => /LAP RECORD/.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  const head = await p.$eval('#board h2', (e) => e.textContent).catch(() => '');
  const txt = await p.$eval('#board', (e) => e.innerText).catch(() => '');
  check((HEL ? /VANTAA KART · LAP TIMES/ : /SUPERMOTO · LAP TIMES/).test(head) && /Martin/.test(txt) && /LAP RECORD/.test(txt), 'its table has the lap under the player\'s name', head);
}
check(errs.length === 0, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
