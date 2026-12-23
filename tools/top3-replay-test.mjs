// The three best drivers' laps in a car, watched by anyone from LAP TIMES (Martin 23 Dec 2026: "start recording (and being
// able to view by everyone) top3 times on every track fro every car"; board.js replayOf, worker/index.js driveOf): the
// room is a Lobby over node:sqlite with the live site's laps and the drives it keeps of one car's three best (only read
// from it; a drag race between the strip's second and third is made from the best one's replay). Checks that an opened
// car has a ▶ on places 1 to 3 on every track of the city and none on 4 and 5, none in the closed rows but the drag
// strip's, that it fits a computer and phones (844x390, 800x304), and that pressing the 2nd and 3rd place's plays that
// driver's lap, told by its place, with the controller and the split times.
//   npx vite --port 5198, then node tools/top3-replay-test.mjs [port=5198] [only=tartu,tallinn,phone844,phone800] [out=folder]
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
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
const port = +arg('port', 5198), out = arg('out', null), only = arg('only', 'tartu,tallinn,phone844,phone800').split(',');
if (out) mkdirSync(out, { recursive: true });
const { Lobby } = await import(new URL('../worker/index.js', import.meta.url).href);
const LIVE = 'https://www.linnaring.com';
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d !== '' ? `  (${d})` : ''}`); };
globalThis.WebSocketRequestResponsePair = class {};

// a city's room with the live laps, and the drives of this car's three best on each of its tracks
async function room(city, car) {
  const q = city === 'tartu' ? '' : `?city=${city}`, db = new DatabaseSync(':memory:');
  const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
  const sql = { exec: (s, ...a) => { const st = db.prepare(s); return cursor(/^\s*(SELECT|PRAGMA)/i.test(s) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const idOf = (n) => ({ n, equals: (o) => o?.n === n });
  const ctx = { id: idOf(city === 'tartu' ? 'lobby' : city), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
  const L = new Lobby(ctx, { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } });
  const cols = ['id', 'track', 'name', 'car', 'ms', 'at', 'day', 'splits', 'cp', 'inp', 'ty', 'pen', 'hold'];
  for (const l of await (await fetch(`${LIVE}/api/laps.json${q}`)).json()) sql.exec(`INSERT INTO laps (${cols.join(', ')}) VALUES (${cols.map(() => '?').join(', ')})`, ...cols.map((k) => l[k] ?? null));
  const three = {};
  for (const track of city === 'tartu' ? ['toomemagi', 'raadi'] : ['toomemagi', 'velo']) {
    const best = await fetch(`${LIVE}/api/replay?track=${track}&car=${car}${q.replace('?', '&')}`), rec = best.ok ? new Uint8Array(await best.arrayBuffer()) : null;
    three[track] = L.topLaps(track, car).map((id) => sql.exec('SELECT id, name, ms, at, splits, inp FROM laps WHERE id = ?', id).one());
    for (const l of three[track]) {
      const r = await fetch(`${LIVE}/api/replay?lap=${l.id}${q.replace('?', '&')}`);
      // (one the live room has no drive of, from before they were kept: the record's in its place, only for this test)
      const z = r.ok ? new Uint8Array(await r.arrayBuffer()) : rec;
      if (z) L.keepTopDrive(l, track, car, l.ms, z);
    }
  }
  if (city === 'tartu') {
    const j = await (await fetch(`${LIVE}/api/replay?track=drag&car=${car}`)).json();
    three.drag = L.topLaps('drag', car).map((id) => sql.exec('SELECT id, name, ms, at, inp FROM laps WHERE id = ?', id).one());
    const [a, b, c] = three.drag, side = (l) => ({ name: l.name, car, et: l.ms / 1000, rt: 0.2, inp: l.inp });
    const race = (id, l) => { sql.exec('INSERT INTO drag_hist (id, at, data) VALUES (?, ?, ?)', id, new Date().toISOString(), JSON.stringify({ at: new Date().toISOString(), l })); L.dragBestKeep(id, JSON.stringify({ t0: j.t0, la: j.la, a: j.a, b: j.b || j.a })); };
    race(900001, [side(a), side(b)]); race(900002, [side(c), side(b)]);
  }
  sql.exec("DELETE FROM meta WHERE k = 'board'");
  L.cache = null; L.tops = null;
  return { L, three };
}

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fmt = (ms, d) => (d ? (ms / 1000).toFixed(3) : `${Math.floor(ms / 60000)}:${((ms % 60000) / 1000).toFixed(2).padStart(5, '0')}`);
async function part(name, city, car, opts, tabs, play) {
  const { L, three } = await room(city, car);
  const ctx = await b.newContext(opts);
  await ctx.addInitScript((c) => { localStorage.setItem('kvissuroam.name', 'Tester'); localStorage.setItem('kvissuroam.car', c); }, car);
  const asked = [];
  let n = 0;
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url());
    if (u.pathname === '/api/name') return r.fulfill({ status: 200, contentType: 'application/json', body: '{"name":"Tester"}' });
    if (!['/api/board', '/api/top', '/api/replay'].includes(u.pathname) || (u.searchParams.get('city') || 'tartu') !== city) return r.fulfill({ status: 404, contentType: 'application/json', body: '{"error":"not here"}' });
    if (u.pathname === '/api/replay') asked.push(u.search);
    const res = await L.fetch(new Request(`${LIVE}${u.pathname}${u.search}`, { headers: { 'cf-connecting-ip': `10.1.${++n % 250}.1` } }));
    return r.fulfill({ status: res.status, headers: Object.fromEntries(res.headers), body: Buffer.from(await res.arrayBuffer()) });
  });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${port}/?q=low&trees=old&fixedintro&shot=0.3${city === 'tartu' ? '' : `&city=${city}`}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.board?.() && __game.mp().board, null, { timeout: 240000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 120000 });
  // (the drawing left out: a software frame takes a second, and a replay's clock follows the frames)
  const quick = (on) => p.evaluate((q) => { const g = __game.renderer; g.drawn ||= g.render; g.render = q ? () => {} : g.drawn; }, on);
  await quick(true);
  const tap = (sel) => (opts.hasTouch ? p.tap(sel) : p.click(sel));
  for (const [tab, track] of tabs) {
    await p.evaluate(() => __game.board().show());
    if (tab) await tap(`#board [data-tab="${tab}"]`);
    await p.waitForSelector(`#board tbody[data-car="${car}"].open tr.more [data-rp]`, { timeout: 20000 }).catch(() => {});
    const seen = await p.evaluate((c) => {
      const vis = (e) => !!e && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 6;
      const g = document.querySelector(`#board tbody[data-car="${c}"]`), rows = [...g.querySelectorAll('tr.main, tr.more')];
      const cells = rows.map((r) => r.querySelector('td.ev, td.dw'));
      return { rows: cells.map((d) => ({ t: d.querySelector('b')?.firstChild?.textContent || '', rp: d.querySelector('b')?.dataset.rp || '', play: vis(d.querySelector('b i')) })),
        closed: [...document.querySelectorAll('#board tbody.car:not(.open) b.rp.tp i')].filter(vis).length, wide: Math.round(document.querySelector('#board table').getBoundingClientRect().width), vw: innerWidth,
        lines: cells.map((d) => new Set([...d.children].filter((e) => e.getBoundingClientRect().width).map((e) => Math.round(e.getBoundingClientRect().bottom / 12))).size) };
    }, car);
    const T = three[track], d = track === 'drag';
    check(T.every((l, i) => seen.rows[i]?.play && (track === 'velo' || seen.rows[i].t === fmt(l.ms, d))) && T.slice(1).every((l, i) => seen.rows[i + 1].rp === `${track}|${car}|${l.id}|${i + 2}`), `${name} ${track}: a ▶ on places 1 to 3`, seen.rows.map((r) => `${r.t}${r.play ? '▶' : ''}`).join(' '));
    check(seen.rows.slice(3).every((r) => !r.play && !r.rp) && !seen.closed, `${name} ${track}: none on 4 and 5, none in the closed rows`);
    check(seen.wide <= seen.vw, `${name} ${track}: the table fits`, `${seen.wide} of ${seen.vw}`);
    if (out) {
      await p.evaluate((c) => document.querySelector(`#board tbody[data-car="${c}"]`).scrollIntoView({ block: 'center' }), car);
      await p.screenshot({ path: `${out}/${name}-${track}.png` });
    }
    for (const pl of play) {
      const l = T[pl - 1];
      if (await p.evaluate(() => !__game.board().open)) { await p.evaluate(() => __game.board().show()); if (tab) await tap(`#board [data-tab="${tab}"]`); }
      const sel = `#board tbody[data-car="${car}"] [data-rp="${track}|${car}|${l.id}|${pl}"]`;
      await p.waitForSelector(sel, { timeout: 10000 });
      asked.length = 0;
      await tap(sel);
      await p.waitForFunction(() => { const o = __game.mp().remote('~replay'); return __game.watch?.()?.active && o?.rp.run && o.rp.t > 1; }, null, { timeout: 90000 }).catch(() => {});
      const s = await p.evaluate(() => { const o = __game.mp().remote('~replay'), B = document.querySelector('#watch, .watchbar'); return { name: o?.name, label: o?.rp.label, t: o?.rp.t, inp: o?.rp.inp, ms: o?.rp.lapMs, splits: o ? __game.mp().replaySplits(o.rp) : null, bar: [...document.querySelectorAll('.who')].map((e) => e.innerText.replace(/\s+/g, ' ')).join('|'), two: !!__game.mp().remote('~replay2') }; });
      check(s.t > 1 && s.name === (d && pl === 3 ? l.name : s.name) && asked.length === 1 && asked[0].includes(`lap=${l.id}`), `${name} ${track}: place ${pl} plays`, `${s.name} ${s.label} ${s.t?.toFixed(1)} s · ${s.bar}`);
      if (d) check(s.two, `${name} ${track}: with the other car of its race`);
      else check(s.name === l.name && s.ms === l.ms && s.inp === (l.inp || null) && s.label === `${track === 'raadi' ? 'STAGE' : 'LAP'} REPLAY · ${pl === 2 ? '2ND' : '3RD'}` && JSON.stringify(s.splits) === JSON.stringify(l.splits ? JSON.parse(l.splits) : null), `${name} ${track}: that driver's lap, told by its place`, `${s.name} ${s.ms} ${s.inp} splits ${s.splits?.length || 0}`);
      if (out && pl === play[0]) { await quick(false); await p.waitForTimeout(2500); await p.screenshot({ path: `${out}/${name}-${track}-plays.png` }); await quick(true); }
      await p.evaluate(() => __game.watch().stop());
      await p.waitForTimeout(300);
    }
  }
  check(!errs.length, `${name}: no page errors`, errs.slice(0, 3).join(' | '));
  await ctx.close();
}
const phone = (w, h) => ({ ...devices['iPhone 13 landscape'], viewport: { width: w, height: h } });
const PARTS = {
  tartu: () => part('tartu', 'tartu', 'impreza', { viewport: { width: 1280, height: 800 } }, [['toome', 'toomemagi'], ['raadi', 'raadi'], ['drag', 'drag']], [2, 3]),
  tallinn: () => part('tallinn', 'tallinn', 'm3', { viewport: { width: 1280, height: 800 } }, [['toome', 'toomemagi'], ['velo', 'velo']], [2]),
  phone844: () => part('phone844', 'tartu', 'impreza', phone(844, 390), [['toome', 'toomemagi'], ['raadi', 'raadi']], [2]),
  phone800: () => part('phone800', 'tallinn', 'm3', phone(800, 304), [['velo', 'velo']], [3]),
};
for (const k of only) await PARTS[k]();
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
