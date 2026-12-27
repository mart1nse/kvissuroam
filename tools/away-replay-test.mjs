// The replay of a car only one driver has a time in, and another city's replays (Martin 27 Dec 2026, "cant check replay for
// 530d": Tallinn's one lap in it, looked at from another city's page; src/race/board.js carRows, main.js watchAway). With the
// live site's board and a real record lap, that car left with one driver:
//  - on its own city's page the car has its arrow, opens, shows the ▶ and plays;
//  - from another city's page, the garage's and the road's, a computer and two phones: nothing to press in the closed row, the
//    opened one's ▶ goes to that city and plays there, once: the page loaded again opens as ever;
// Dev server on 5198: node --import ./tools/draw-nothing.mjs tools/away-replay-test.mjs [only=home,garage,road,phone844,phone800] [out=folder]
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const only = arg('only', 'home,garage,road,phone844,phone800').split(','), out = arg('out', null);
if (out) mkdirSync(out, { recursive: true });
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com', T = 'toomemagi';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const get = async (path) => (await fetch(`${LIVE}${path}`)).json();
const boards = { tartu: await get('/api/board'), tallinn: await get('/api/board?city=tallinn') }, top = await get('/api/top?city=tallinn');
const CAR = boards.tallinn.rp[T].e61 ? 'e61' : Object.keys(boards.tallinn.rp[T])[0];
const lines = top[T].top[CAR];
lines.all = lines.all.slice(0, 1); lines.today = [];
const rpRes = await fetch(`${LIVE}/api/replay?track=${T}&car=${CAR}&city=tallinn`), rpBody = Buffer.from(await rpRes.arrayBuffer());
const rpHead = Object.fromEntries(['x-ms', 'x-name'].map((k) => [k, rpRes.headers.get(k)]));

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const row = `#board tbody[data-car="${CAR}"]`;
async function part(name, city, opts, driving) {
  const ctx = await browser.newContext(opts), asked = [];
  await ctx.addInitScript(() => localStorage.setItem('kvissuroam.name', 'Tester'));
  await ctx.route('**/api/**', (r) => {
    const u = new URL(r.request().url()), c = u.searchParams.get('city') || 'tartu';
    if (u.pathname === '/api/name') return r.fulfill({ json: { name: 'Tester' } });
    if (u.pathname === '/api/board' && boards[c]) return r.fulfill({ json: boards[c] });
    if (u.pathname === '/api/top' && c === 'tallinn') return r.fulfill({ json: top });
    if (u.pathname === '/api/replay' && c === 'tallinn') { asked.push(u.search); return r.fulfill({ status: 200, headers: rpHead, body: rpBody }); }
    return r.fulfill({ status: 404, json: {} });
  });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage(), errs = [];
  p.on('pageerror', (e) => { errs.push(e.message); console.log(`     page error: ${e.message}`); });
  const up = async () => { await p.waitForFunction(() => window.__game?.board?.() && window.__gameUp && __game.mp().board, null, { timeout: 240000 }); };
  await p.goto(`${base}/?q=low&lite=1&city=${city}`, { timeout: 180000 });
  await up();
  if (driving) { await p.evaluate(() => __game.startDriving()); await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 }); }
  await p.evaluate(() => __game.board().show());
  if (city !== 'tallinn') { await p.waitForSelector('#board [data-bcity="tallinn"]', { state: 'attached', timeout: 30000 }); await p.evaluate(() => document.querySelector('#board [data-bcity="tallinn"]').click()); }
  await p.waitForSelector(`${row} td.ev b`, { state: 'attached', timeout: 30000 });
  await p.waitForTimeout(800);
  const state = () => p.evaluate((s) => {
    const g = document.querySelector(s), b = g.querySelector('td.ev b'), i = b.querySelector('i');
    g.scrollIntoView({ block: 'center' });
    return { open: g.classList.contains('open'), arrow: getComputedStyle(g.querySelector('.chev')).visibility, play: !!i && getComputedStyle(i).display !== 'none', press: getComputedStyle(b).pointerEvents, rp: b.dataset.rp || '',
      wide: document.querySelector('#board table').getBoundingClientRect().width <= innerWidth };
  }, row);
  const tap = (sel) => (opts.hasTouch ? p.tap(sel) : p.click(sel));
  let s = await state();
  if (s.open) { await tap(`${row} tr.main th`); s = await state(); }
  check(`${name}: one driver's car has its arrow, no ▶ while closed`, s.arrow === 'visible' && !s.play && !s.open && (city === 'tallinn' || s.press === 'none'), JSON.stringify(s));
  // (from another city a press on the closed row's time opens the row)
  await tap(`${row} tr.main th`);
  s = await state();
  check(`${name}: opened, its ▶ is there and the table fits`, s.open && s.play && s.press !== 'none' && s.rp.startsWith(`${T}|${CAR}`) && s.wide, JSON.stringify(s));
  if (out) await p.screenshot({ path: `${out}/${name}.png` });
  await tap(`${row} td.ev b.rp`);
  await p.waitForFunction(() => { try { return __game.watch().active && __game.mp().remote('~replay')?.rp.t > 1; } catch { return false; } }, null, { timeout: 240000 }).catch(() => {});
  const w = await p.evaluate(() => ({ at: location.search, on: window.__game?.watch?.()?.active, name: window.__game?.mp?.().remote('~replay')?.name, t: window.__game?.mp?.().remote('~replay')?.rp.t }));
  check(`${name}: it plays, in Tallinn`, !!w.on && w.t > 1 && w.name === decodeURIComponent(rpHead['x-name']) && asked.length === 1, `${JSON.stringify(w)} asked ${asked}`);
  if (city !== 'tallinn' && name === 'garage') {
    await p.reload(); await up(); await p.waitForTimeout(6000);
    check(`${name}: loaded again, nothing plays by itself`, await p.evaluate(() => !__game.watch().active) && asked.length === 1);
  }
  check(`${name}: no page error`, !errs.length, errs.slice(0, 3).join(' | '));
  await ctx.close();
}
const wide = { viewport: { width: 1280, height: 720 } }, phone = (w, h) => ({ ...devices['iPhone 13 landscape'], viewport: { width: w, height: h } });
const PARTS = {
  home: () => part('home', 'tallinn', wide, true),
  garage: () => part('garage', 'tartu', wide, false),
  road: () => part('road', 'tartu', wide, true),
  phone844: () => part('phone844', 'tartu', phone(844, 390), true),
  phone800: () => part('phone800', 'tartu', phone(800, 304), false),
};
for (const k of only) await PARTS[k]().catch((e) => check(`${k}: ran through`, false, e.message.slice(0, 300)));
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
