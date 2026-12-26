// A car change in a race of two's start procedure (Martin 4 Dec 2026: "if i agree rematch then allow me to change car
// until lights out"): Ann and Bob on their lines, the start procedure running; Ann opens the garage, picks another car
// and drives out. Bob's line says ANN IS CHANGING CAR meanwhile, Ann comes back onto her own lane in the new car, the
// race starts again and Bob's page draws Ann's new car.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-garage-rematch-e2e.mjs [url] [shots=dir]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6);

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, phone) {
  const ctx = await browser.newContext(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, deviceScaleFactor: 1 } : { viewport: { width: 1100, height: 650 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); localStorage.setItem('kvissuroam.car', 'f40'); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  await page.goto(base);
  await page.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await page.evaluate(() => __game.startDriving());
  await page.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden'), null, { timeout: 120000 });
  return page;
}
async function toLine(page) {
  await page.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
  await page.waitForFunction(() => ['line', 'tree'].includes(__game.drag().phase) && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 250 });
}
const line = (P) => P.evaluate(() => document.querySelector('#dragask')?.innerText.replace(/\s+/g, ' '));
const tree = (P) => P.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 120000 });

const A = await open('Ann');
await toLine(A);
const B = await open('Bob', true);
await toLine(B);
await Promise.all([tree(A), tree(B)]);
const lane = await A.evaluate(() => __game.drag().lane);
const run1 = await B.evaluate(() => __game.drag().duel && __game.drag().go);
console.log('start procedure running, Ann in lane', lane);
// Ann into the garage (Esc) in the start procedure
await A.keyboard.press('Escape');
await A.waitForFunction(() => __game.mode === 'menu');
assert.equal(await A.evaluate(() => __game.drag().held), true, 'Ann\'s lane kept for her');
await B.waitForFunction(() => __game.drag().phase === 'line' && /CHANGING CAR/.test(document.querySelector('#dragask')?.innerText || ''), null, { timeout: 15000 });
console.log('  Bob:', await line(B));
if (shots) await B.screenshot({ path: `${shots}/bob-waits-844x390.png` });
// still held a few seconds on: no race starts without Ann
await B.waitForTimeout(4000);
assert.equal(await B.evaluate(() => __game.drag().phase), 'line', 'Bob waits on his line');
// another car, picked as the garage does it, then DRIVE
await A.evaluate(() => __game.setCar('m3'));
await A.waitForFunction(() => __game.car.spec.id === 'm3', null, { timeout: 15000 });
assert.equal(await A.evaluate(() => __game.drag().held), true, 'still kept after the car change');
await A.evaluate(() => __game.startDriving());
await A.waitForFunction(() => __game.mode === 'drive');
await Promise.all([tree(A), tree(B)]);
assert.equal(await A.evaluate(() => __game.drag().lane), lane, 'Ann back in her own lane');
assert.notEqual(await B.evaluate(() => __game.drag().go), run1, 'a new start');
const annId = await A.evaluate(() => __game.mp().id);
await B.waitForFunction((id) => __game.mp().carIdOf(id) === 'm3', annId, { timeout: 15000 });
console.log('  Bob sees Ann in', await B.evaluate((id) => __game.mp().carIdOf(id), annId), '·', await B.evaluate(() => document.querySelector('#dragtime, #dragmsg')?.innerText || ''));
if (shots) await B.screenshot({ path: `${shots}/bob-race-again-844x390.png` });
// and too late: the garage after green leaves the run as before
await A.waitForFunction(() => performance.now() > __game.drag().go + 50, null, { timeout: 30000, polling: 'raf' });
await A.keyboard.press('Escape');
await A.waitForFunction(() => __game.mode === 'menu');
assert.equal(await A.evaluate(() => __game.drag().held), false, 'after green nothing is kept');
await browser.close();
console.log('OK: a car change in the start procedure holds the race, keeps both lanes and starts it again in the new car');
