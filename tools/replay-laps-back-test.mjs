// BACK TO LAP TIMES from a replay opened on the board (src/spectate.js backTo, board.js reopen; Martin 20 Dec 2026: "Add a
// button next to back to my car: back to lap times. Put it to the same page as was last used to open the replay. Perhaps
// make esc go there as well?"). In a desktop browser, with a real record lap from the live site's board:
//  - a replay opened from LAP TIMES shows BACK TO LAP TIMES beside BACK TO MY CAR, with the Esc mark on it;
//  - the button and Esc each end the watching and open the board on the tab and the scroll it was left at;
//  - BACK TO MY CAR still goes to the car, the board shut;
//  - a replay not opened from the board (the console's watchReplay) has no such button, and Esc goes to the car.
// Run with the dev server on 5198: node tools/replay-laps-back-test.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const board = await (await fetch(`${LIVE}/api/board`)).json();
const TRACK = 'toomemagi', CAR = Object.keys(board.rp?.[TRACK] || {}).sort((a, b) => board.rp[TRACK][a] - board.rp[TRACK][b])[0];
if (!CAR) { console.log('FAIL no replay on the live board'); process.exit(1); }
const rpRes = await fetch(`${LIVE}/api/replay?track=${TRACK}&car=${CAR}`);
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 620 } });
await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
await ctx.route('**/api/top?**', (r) => r.fulfill({ json: {} }));
await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
const p = await ctx.newPage();
p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
await p.goto(`${base}/?off=100&q=low&trees=old&lite=1&hidden=1`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => __game.startDriving());
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().board?.rp, null, { timeout: 120000 });
await p.evaluate(() => { __game.renderer.render = () => {}; });
const st = () => p.evaluate(() => ({ watching: __game.watch().active, open: __game.board().open, laps: !document.querySelector('#watch .lapsb').classList.contains('hidden'),
  esc: getComputedStyle(document.querySelector('#watch .lapsb kbd')).display !== 'none' && getComputedStyle(document.querySelector('#watch .back kbd')).display === 'none',
  tab: document.querySelector('#board .btab.on[data-tab]')?.dataset.tab, top: document.querySelector('#board').scrollTop }));

async function openFromBoard(scroll) {
  await p.evaluate(() => __game.board().show());
  await p.waitForSelector(`#board [data-rp="${TRACK}|${CAR}"]`, { timeout: 30000 });
  await p.click('#board .btab[data-tab="toome"]');
  const top = await p.evaluate((y) => { const b = document.querySelector('#board'); b.scrollTop = y; return b.scrollTop; }, scroll);
  await p.evaluate(([t, c]) => document.querySelector(`#board [data-rp="${t}|${c}"]`).click(), [TRACK, CAR]);
  await p.waitForFunction(() => __game.watch().active && __game.mp().replay, null, { timeout: 60000 });
  await p.waitForTimeout(500);
  return top;
}

let top = await openFromBoard(9999);
let s = await st();
check('from the board: BACK TO LAP TIMES shows, with Esc on it', s.watching && !s.open && s.laps && s.esc, JSON.stringify(s));
await p.click('#watch .lapsb');
await p.waitForTimeout(400);
s = await st();
check('the button: watching ends, the board on its tab and scroll', !s.watching && s.open && s.tab === 'toome' && Math.abs(s.top - top) < 2, `tab ${s.tab}, scroll ${s.top} / ${top}`);

top = await openFromBoard(120);
await p.keyboard.press('Escape');
await p.waitForTimeout(400);
s = await st();
check('Esc: watching ends, the board on its tab and scroll', !s.watching && s.open && s.tab === 'toome' && Math.abs(s.top - top) < 2, `tab ${s.tab}, scroll ${s.top} / ${top}`);

await openFromBoard(0);
await p.click('#watch .back');
await p.waitForTimeout(400);
s = await st();
check('BACK TO MY CAR: to the car, the board shut', !s.watching && !s.open);

await p.evaluate(([t, c]) => __game.watchReplay(t, c), [TRACK, CAR]);
await p.waitForFunction(() => __game.watch().active && __game.mp().replay, null, { timeout: 60000 });
await p.waitForTimeout(500);
s = await st();
check('not from the board: no BACK TO LAP TIMES', s.watching && !s.laps);
await p.keyboard.press('Escape');
await p.waitForTimeout(400);
s = await st();
check('and Esc goes to the car', !s.watching && !s.open);

await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
