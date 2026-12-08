// LAP TIMES with each car's five best (board.js, worker/tops.js; Martin 26 Nov 2026) in the real page: the server's
// answers come from a Lobby over node:sqlite holding the live site's laps (only read from it), this browser has a
// few laps of its own. Checks that the picked car's row opens with the board, a click opens and closes a row (in
// both circuits' tables), your place shows after your best, the rows stay as left when the board is shown again,
// and takes pictures on a computer and on phones.
//   npm run build && npx vite preview --port 4173, then node tools/top-board-test.mjs [port=4173] [laps=laps.json] [out=folder]
import assert from 'node:assert/strict';
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync, mkdirSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = +arg('port', 4173), out = arg('out', null);
if (out) mkdirSync(out, { recursive: true });
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');

const laps = arg('laps') ? JSON.parse(readFileSync(arg('laps'), 'utf8')) : await (await fetch('https://www.linnaring.com/api/laps.json')).json();
globalThis.WebSocketRequestResponsePair = class {};
const db = new DatabaseSync(':memory:');
const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
const ctxDO = { storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
const L = new Lobby(ctxDO, { STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
for (const l of laps) {
  sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
    ...[l.id, l.track, l.name, l.car, l.ms, l.at, l.day, l.splits, l.cp, l.inp, l.ty, l.pen, l.hold].map((v) => v ?? null));
}
sql.exec("DELETE FROM meta WHERE k = 'board'");
L.cache = null;

// this browser's own laps (Martin's bests as his board showed them on 26 Nov) and a name on the board
const ME = 'Martin';
const own = { w201: 190000, audi200: 176420, passat: 193030, crv: 195000, enyaq: 179150, rav4: 190630, mazda6: 191140, bz4x: 174000, m3: 171840, impreza: 168060, f40: 168930, cgt: 173850, bus: 293060 };
const at = (d) => `2026-11-${d}T12:00:00.000Z`;
const ownLaps = Object.entries(own).map(([car, ms], i) => ({ ms, car, carShort: car, at: at(17 + (i % 8)), inp: 'kb' }));
// (stage runs from before the stage opened to everyone, 26 Nov 16:00 UTC, are test runs the page leaves out: src/race/raadi.js)
const ownRuns = [{ ms: 124120, car: 'impreza', at: at(27), ty: 'gravel', inp: 'kb' }, { ms: 129800, car: 'audi200', at: at(27), ty: 'gravel', inp: 'kb' }];

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const asked = [];
// (the Tallinn room: its own Lobby, with no laps, as ?city=tallinn asks it)
const sql2 = (() => { const d2 = new DatabaseSync(':memory:'); return { exec: (q, ...a) => { const st = d2.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } }; })();
const L2 = new Lobby({ ...ctxDO, storage: { sql: sql2, setAlarm: () => Promise.resolve() } }, L.env);
// (with Tallinn's live laps, Pirita-Kose's and the velodrome's)
const lapsTln = await (await fetch('https://www.linnaring.com/api/laps.json?city=tallinn')).json();
for (const l of lapsTln) {
  sql2.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
    ...[l.id, l.track, l.name, l.car, l.ms, l.at, l.day, l.splits, l.cp, l.inp, l.ty, l.pen, l.hold].map((v) => v ?? null));
}
sql2.exec("DELETE FROM meta WHERE k = 'board'");
L2.cache = null;
async function open(name, ctxOpts, { raadi = false, city = null } = {}) {
  const ctx = await b.newContext(ctxOpts);
  await ctx.addInitScript(([laps, runs, me]) => {
    if (sessionStorage.getItem('seeded')) return;
    localStorage.setItem('kvissuroam.laps', JSON.stringify(laps));
    localStorage.setItem('kvissuroam.raadi', JSON.stringify(runs));
    localStorage.setItem('kvissuroam.name', me);
    localStorage.setItem('kvissuroam.car', 'impreza');
    sessionStorage.setItem('seeded', '1');
  }, [ownLaps, ownRuns, ME]);
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url());
    if (u.pathname === '/api/board' || u.pathname === '/api/top') {
      if (u.pathname === '/api/top') asked.push(u.search);
      const res = await (u.searchParams.get('city') === 'tallinn' ? L2 : L).fetch(new Request(`https://www.linnaring.com${u.pathname}${u.search}`, { headers: { 'cf-connecting-ip': `10.1.${asked.length % 250}.1` } }));
      return r.fulfill({ status: res.status, contentType: 'application/json', body: await res.text() });
    }
    if (u.pathname === '/api/name') return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ name: ME }) });
    return r.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"not here"}' });
  });
  await ctx.routeWebSocket('**/api/ws', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage();
  const errors = [];
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://localhost:${port}/?q=low&trees=old&fixedintro&shot=0.3${raadi ? '' : '&raadi=0'}${city ? `&tln=1&city=${city}` : ''}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.board?.(), null, { timeout: 240000 });
  await p.evaluate(() => __game.board().show());
  if (city) return { ctx, p, errors, name };
  await p.waitForFunction(() => document.querySelector('#board tbody.car.open tr.more'), null, { timeout: 20000 });
  await p.waitForTimeout(400);
  return { ctx, p, errors, name };
}
const state = (p) => p.evaluate(() => [...document.querySelectorAll('#board table')].map((t) => [...t.querySelectorAll('tbody.car')].map((g) => `${g.dataset.car}${g.classList.contains('open') ? '+' : ''}${g.classList.contains('nomore') ? '.' : ''}`).join(' ')));
// (the everyday cars' row at the bottom, Martin 7 Dec 2026: opened when shut, before one of its cars is clicked)
const openGroup = async (p, tap = (sel) => p.click(sel)) => { if (await p.$('#board tbody.grp:not(.open)')) await tap('#board tbody.grp:not(.open) tr.gmain th'); };
const EVERYDAY = ['crv', 'enyaq', 'rav4', 'mazda6', 'bz4x'];
// each table: whether its group row comes after every other car, and which cars show
const groupState = (p) => p.evaluate(() => [...document.querySelectorAll('#board table')].map((t) => {
  const kids = [...t.querySelectorAll(':scope > tbody')];
  const gi = kids.findIndex((k) => k.classList.contains('grp'));
  return { gi, last: gi >= 0 && kids.slice(gi + 1).every((k) => k.classList.contains('ing')) && kids.slice(0, gi).every((k) => !k.classList.contains('ing')),
    open: gi >= 0 && kids[gi].classList.contains('open'), inside: kids.slice(gi + 1).map((k) => k.dataset.car),
    shown: kids.filter((k) => k.dataset.car && getComputedStyle(k).display !== 'none').map((k) => k.dataset.car) };
}));
const shot = async (p, file, sel) => {
  if (!out) return;
  if (sel) await p.evaluate((s) => { const bd = document.querySelector('#board'), el = document.querySelector(s); bd.scrollTop = el.getBoundingClientRect().top + bd.scrollTop - 36; }, sel);
  await p.screenshot({ path: `${out}/${file}` });
};

// the record over all cars from the laps themselves (laps on the board, hidden cars left out by the server)
const fmt = (ms) => { const m = Math.floor(ms / 60000), s = ms / 1000 - m * 60; return `${m}:${s < 10 ? '0' : ''}${s.toFixed(2)}`; };   // (as fmtTime)
const fastest = (track) => fmt(db.prepare("SELECT MIN(ms) m FROM laps WHERE track = ? AND hold IS NULL").get(track).m);   // (the rocket counts since it went live, #925)
// 1) a computer, Toomemägi only (?raadi=0, as before the stage went live)
{
  const { ctx, p, errors } = await open('desktop', { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  let s = await state(p);
  assert.match(s[0], /impreza\+/, 'the picked car opens with the board');
  assert.equal((s[0].match(/\+/g) || []).length, 1, 'only it');
  const lines = await p.$$eval('#board tbody[data-car="impreza"] tr.more', (t) => t.map((r) => r.innerText.replace(/\s+/g, ' ').trim()));
  assert.equal(lines.length, 4, 'four more lines under it');
  assert.ok(lines.every((l, i) => l.startsWith(String(i + 2))), 'numbered 2 to 5');
  const pills = await p.$$eval('#board em.pl', (e) => e.map((x) => x.textContent));
  assert.ok(pills.length >= 10, `a place after your best (${pills.join(' ')})`);
  const lr = await p.$eval('#board .today.lr', (e) => e.innerText.replace(/\s+/g, ' ').trim());
  assert.ok(lr.startsWith('LAP RECORD') && lr.includes(fastest('toomemagi')), `the lap record over all cars (${lr})`);
  // the everyday cars: one row after all the others, shut, its cars hidden; a click shows them, again hides them
  let g = (await groupState(p))[0];
  assert.ok(g.last && !g.open, `the group row at the bottom, shut (${JSON.stringify(g)})`);
  assert.deepEqual(g.inside, EVERYDAY, 'the five everyday cars in it');
  assert.ok(EVERYDAY.every((id) => !g.shown.includes(id)), 'hidden while shut');
  await shot(p, '18-desktop-group-shut.png', 'tbody.grp');
  await p.click('#board tbody.grp tr.gmain th');
  g = (await groupState(p))[0];
  assert.ok(g.open && EVERYDAY.every((id) => g.shown.includes(id)), 'a click shows them');
  await p.click('#board tbody.grp tr.gmain th');
  g = (await groupState(p))[0];
  assert.ok(!g.open && EVERYDAY.every((id) => !g.shown.includes(id)), 'a second click hides them');
  await openGroup(p);
  // a click on a car opens it (and on a time without a replay too), again closes it; the picked car stays open
  await p.click('#board tbody[data-car="bz4x"] tr.main th');
  s = await state(p);
  assert.match(s[0], /bz4x\+/, 'a click opens a row');
  assert.match(s[0], /impreza\+/, 'the others stay open');
  const plain = await p.$('#board tbody[data-car="m3"] tr.main td.td b:not(.rp)');
  if (plain) { await plain.click(); assert.match((await state(p))[0], /m3\+/, 'a click on a time with no replay opens the row'); await plain.click(); }
  await shot(p, '11-desktop-toomemagi.png');
  await shot(p, '19-desktop-group-open.png', 'tbody.grp');
  await p.click('#board tbody[data-car="bz4x"] tr.main th');
  assert.doesNotMatch((await state(p))[0], /bz4x\+/, 'a second click closes it');
  // shown again: the rows as left, the picked car open
  await p.click('#board tbody[data-car="f40"] tr.main th');
  await p.click('#board .bclose');
  await p.evaluate(() => __game.board().show());
  await p.waitForTimeout(300);
  s = await state(p);
  assert.match(s[0], /f40\+/, 'rows stay as left while the page is open');
  assert.ok(asked.some((q) => q.includes('me=Martin') && q.includes('impreza.168060')), 'asks with your name and your bests');
  assert.deepEqual(errors, [], 'no page errors');
  console.log('desktop:', s[0]);
  await ctx.close();
}
// 2) both circuits (?raadi=1), a tab each since 27 Nov: the stage's tab opens the picked car there too, with its record
{
  const { ctx, p, errors } = await open('both', { viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 }, { raadi: true });
  await openGroup(p);
  await p.click('#board tbody[data-car="bz4x"] tr.main th');
  assert.match((await state(p))[0], /bz4x\+/, 'opened on Toomemägi');
  const rec1 = await p.$eval('#board .bcol h3 .rec', (e) => e.innerText.replace(/\s+/g, ' ').trim());
  assert.ok(rec1.includes(fastest('toomemagi')), `Toomemägi's record (${rec1})`);
  await p.click('#board [data-tab="raadi"]');
  await p.waitForTimeout(300);
  const s = await state(p);
  assert.match(s[0], /impreza\+/, 'the picked car open in the stage table too');
  const gr = (await groupState(p))[0];
  assert.ok(gr.last && gr.open, `the group at the bottom of the stage table, still open (${JSON.stringify(gr)})`);
  assert.ok((await p.$$('#board tbody.car.open tr.more')).length > 0, 'with its five');
  const rec2 = await p.$eval('#board .bcol h3 .rec', (e) => e.innerText.replace(/\s+/g, ' ').trim());
  assert.ok(rec2.includes(fastest('raadi')), `the stage's record (${rec2})`);
  console.log('records:', rec1, '|', rec2);
  await shot(p, '12-desktop-majoraadi.png');
  assert.deepEqual(errors, [], 'no page errors');
  console.log('stage:', s[0]);
  await ctx.close();
}
// 3) phones (both circuits, as live)
for (const [file, dev] of [['13-phone-844x390.png', { ...devices['iPhone 13 landscape'], viewport: { width: 844, height: 390 } }], ['14-phone-800x304.png', { ...devices['iPhone 13 landscape'], viewport: { width: 800, height: 304 } }]]) {
  const { ctx, p, errors } = await open(file, dev, { raadi: true });
  const fits = await p.$$eval('#board .bcol h3 .rec', (e) => e.length === 1 && e.every((x) => x.getBoundingClientRect().right <= innerWidth));
  assert.ok(fits, 'the record within the screen');
  await shot(p, file.replace('.png', '-top.png'));
  await shot(p, file.replace('.png', '-group-shut.png'), 'tbody.grp');
  const gw = await p.$eval('#board tbody.grp tr.gmain', (e) => e.getBoundingClientRect().right <= innerWidth);
  assert.ok(gw, 'the group row within the screen');
  await openGroup(p, (sel) => p.tap(sel));
  assert.ok((await groupState(p))[0].open, 'a tap opens the group');
  await shot(p, file.replace('.png', '-group-open.png'), 'tbody.grp');
  await p.tap('#board tbody[data-car="bz4x"] tr.main th');
  assert.match((await state(p))[0], /bz4x\+/, 'a tap opens a row');
  const wide = await p.evaluate(() => document.querySelector('#board table').getBoundingClientRect().width <= innerWidth);
  assert.ok(wide, 'the table fits the screen');
  await shot(p, file, 'tbody[data-car="impreza"]');
  assert.deepEqual(errors, [], 'no page errors');
  await ctx.close();
}
// 4) from Tallinn (Martin 1 Dec 2026: "no 5 best shown on laptimes anymore, at least when opening from tallinn"):
// the TARTU tab of LAP TIMES opens the cars' five best as Tartu's own page does, asked of Tartu's room
for (const [file, opts] of [['15-tallinn-sees-tartu.png', { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 }], ['16-tallinn-sees-tartu-844x390.png', { ...devices['iPhone 13 landscape'], viewport: { width: 844, height: 390 } }]]) {
  const { ctx, p, errors } = await open(file, opts, { city: 'tallinn' });
  const tap = (sel) => (opts.hasTouch ? p.tap(sel) : p.click(sel));
  await tap('#board [data-bcity="tartu"]');
  await p.waitForFunction(() => document.querySelector('#board tbody.car.open tr.more'), null, { timeout: 20000 });
  await p.waitForTimeout(300);
  const h = await p.$eval('#board h2', (e) => e.textContent);
  assert.match(h, /TARTU/, `on Tartu's times (${h})`);
  let s = await state(p);
  assert.match(s[0], /impreza\+/, 'the picked car open with its five');
  const lines = await p.$$eval('#board tbody[data-car="impreza"] tr.more', (t) => t.length);
  assert.equal(lines, 4, 'four more lines under it');
  assert.ok(asked.some((q) => !q.includes('city=tallinn') && q.includes('impreza.168060')), "Tartu's room asked, with your Tartu bests");
  const pills = await p.$$eval('#board em.pl', (e) => e.length);
  assert.ok(pills >= 10, `your places there (${pills})`);
  assert.ok((await groupState(p))[0].last, "the group at the bottom of Tartu's table too");
  await openGroup(p, tap);
  await tap('#board tbody[data-car="bz4x"] tr.main th');
  assert.match((await state(p))[0], /bz4x\+/, 'a click opens a row');
  await shot(p, file, 'tbody[data-car="impreza"]');
  await tap('#board [data-otab="raadi"]');
  await p.waitForTimeout(300);
  s = await state(p);
  assert.ok((await p.$$('#board tbody.car.open tr.more')).length > 0, `Majoraadi's rows open too (${s[0]})`);
  await shot(p, file.replace('.png', '-majoraadi.png'), 'tbody[data-car="impreza"]');
  // and back on Tallinn's own: its room asked for its own lists
  await tap('#board [data-bcity="tallinn"]');
  await p.waitForTimeout(300);
  assert.doesNotMatch(await p.$eval('#board h2', (e) => e.textContent), /TARTU/, "back on Tallinn's own");
  assert.ok(asked.some((q) => q.includes('city=tallinn')), "Tallinn's room asked for its own");
  assert.deepEqual(errors, [], 'no page errors');
  console.log('from Tallinn:', s[0]);
  await ctx.close();
}
// 5) Tallinn's results seen from Tartu (Martin 1 Dec 2026: "add pirita velodrome to the tallinn results page"): a
// PIRITA-KOSE tab and a VELODROME tab, the velodrome's times from Tallinn's room
{
  const { ctx, p, errors } = await open('tartu-sees-tallinn', { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 }, { city: 'tartu' });
  await p.click('#board [data-bcity="tallinn"]');
  await p.waitForTimeout(800);
  const tabs = await p.$$eval('#board [data-otab]', (e) => e.map((x) => x.textContent));
  assert.deepEqual(tabs, ['PIRITA-KOSE', 'VELODROME'], `Tallinn's two tabs (${tabs.join(' | ')})`);
  await p.click('#board [data-otab="velo"]');
  await p.waitForTimeout(800);
  const h3 = await p.$eval('#board .bcol h3', (e) => e.innerText.replace(/\s+/g, ' ').trim());
  assert.match(h3, /VELODROME/, `the velodrome's table (${h3})`);
  const velo = lapsTln.filter((l) => l.track === 'velo' && !l.hold);
  if (velo.length) {
    // (the velodrome's times to the thousandth: rounded to hundredths a 0:10.896 read 0:10.90, 8 Dec 2026)
    const ms = Math.min(...velo.map((l) => l.ms)), best = `${Math.floor(ms / 60000)}:${((ms % 60000) / 1000).toFixed(3).padStart(6, '0')}`;
    assert.ok(h3.includes(best), `its record from Tallinn's room (${best})`);
  }
  assert.ok(asked.some((q) => q.includes('city=tallinn') && q.includes('velo=')), "Tallinn's room asked for the velodrome's five");
  assert.ok((await groupState(p))[0].last, "the group at the bottom of the velodrome's table");
  await shot(p, '17-tartu-sees-tallinn-velodrome.png');
  assert.deepEqual(errors, [], 'no page errors');
  console.log('velodrome from Tartu:', h3);
  await ctx.close();
}
await b.close();
console.log('top-board-test: all passed');
