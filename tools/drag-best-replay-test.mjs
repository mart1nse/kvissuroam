// ▶ on the best drag times (Martin 4 Dec 2026: "add replays to best drag times in results page"): a car's best quarter
// mile on LAP TIMES' ÜLENURME tab carries a round ▶ when the server keeps the replay of the race it was driven in
// (worker/index.js dragBestKeep, GET /api/replay?track=drag&car=). Pressing it plays that race's two cars as ▶ on
// LAST DRAG RACES does. Checks the ▶, its look on a desktop and on phones (844x390, 800x304) and that it plays.
// Needs a server whose board has a best drag time with its replay: the cloud box drives every run to DNF, so on it run
// tools/drag-hist-replay-test.mjs, stop wrangler, give that race's entry in drag_hist figures and the laps table those
// two times, delete meta 'drag-best-rp' and 'board' (the room keeps the race's replay for its best on start), restart.
//   npx wrangler dev --port 8787 --persist-to <dir>; node tools/drag-best-replay-test.mjs [url] [shots=dir]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?q=low&trees=old';
const shots = process.argv.slice(2).find((v) => v.startsWith('shots='))?.slice(6) || '/tmp';
const origin = new URL(base).origin;

const board = await (await fetch(`${origin}/api/board`)).json();
const [car, ms] = Object.entries(board.rp?.drag || {})[0] || [];
assert.ok(car, 'a best drag time with its replay on the board (see above)');
const got = await (await fetch(`${origin}/api/replay?track=drag&car=${car}`)).json();
console.log('best', car, ms, 'replay bytes', JSON.stringify(got).length, 'race', got.e?.l?.map((s) => s && `${s.name} ${s.et}`).join(' / '));
assert.ok(got.a && Array.isArray(got.e?.l), 'the race and its entry kept with the best');

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const iphone = devices['iPhone 13 landscape'];
for (const [tag, opts] of [['desktop', { viewport: { width: 1280, height: 720 } }], ['phone-844', { ...iphone, viewport: { width: 844, height: 390 } }], ['phone-800', { ...iphone, viewport: { width: 800, height: 304 } }]]) {
  const ctx = await browser.newContext(opts);
  await ctx.addInitScript(() => { try { localStorage.setItem('kvissuroam.name', 'Bob'); } catch {} });
  let asked = 0;
  ctx.on('request', (r) => { if (r.url().includes('/api/replay?track=drag')) asked++; });
  const P = await ctx.newPage();
  P.on('pageerror', (x) => console.log(tag, 'PAGEERR', x.message));
  await P.goto(base);
  await P.waitForFunction(() => window.__game?.drag?.() && __game.mp().board, null, { timeout: 240000 });
  await P.evaluate(() => __game.startDriving());
  await P.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden'), null, { timeout: 120000 });
  await P.waitForTimeout(1500);
  await P.evaluate(() => { __game.board().show(); document.querySelector('#board [data-tab="drag"]').click(); });
  const sel = `#board b.rp.dbp[data-rp="drag|${car}"]`;
  await P.waitForSelector(sel, { timeout: 20000 }).catch(async (x) => { await P.screenshot({ path: `${shots}/fail-${tag}.png` }); console.log(await P.evaluate(() => document.querySelector("#board")?.innerHTML.slice(0, 3000))); throw x; });
  const n = await P.evaluate((s) => document.querySelectorAll(s).length, sel);
  const box = await P.evaluate((s) => { const r = document.querySelector(`${s} i`).getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), vw: innerWidth }; }, sel);
  console.log(tag, '▶ on the best:', n, 'times', JSON.stringify(box));
  assert.ok(n >= 1 && box.w > 6 && box.right <= box.vw, '▶ shown inside the screen');
  await P.screenshot({ path: `${shots}/best-${tag}.png` });
  await P.evaluate((s) => document.querySelector(s).click(), sel);
  await P.waitForFunction(() => document.body.classList.contains('dragrp') && !!__game.dragData(), null, { timeout: 30000 });
  await P.waitForTimeout(2500);
  const s = await P.evaluate(() => ({ a: !!__game.mp().remote('~replay'), b: !!__game.mp().remote('~replay2'), board: !document.querySelector('#board.hidden') }));
  console.log(tag, 'plays:', JSON.stringify(s), 'asked', asked);
  assert.ok(s.a && s.b && asked === 1, 'both cars of the race play');
  await P.screenshot({ path: `${shots}/best-${tag}-playing.png` });
  await ctx.close();
}
await browser.close();
console.log('OK: ▶ on a best drag time plays its race');
