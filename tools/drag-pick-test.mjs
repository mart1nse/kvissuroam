// CHALLENGE on the drag line (Martin 2 Dec 2026: "when i am at the start line alone, then on the popup, add a button:
// CHALLENGE, which will popup the tartu drivers (and perhaps actually also show tallinn ones ...) show which car they
// have and sort according to the same car first"), four pages on the game's own server:
//  1) Ann alone on the line (M3): CHALLENGE lists Bob (M3) before Cid (F40); Bob picked, his ACCEPT, the race of two.
//  2) Ann alone again: Dan, driving in Tallinn, is in the list; picked, his page asks him, ACCEPT takes him to Tartu,
//     and there both are put on the lines and the race of two starts.
//   npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-pick-test.mjs [url]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, car, city = '') {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 560 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  if (process.env.WSDBG) page.on('websocket', (ws) => { ws.on('framereceived', (f) => { const d = String(f.payload); if (/"op":"(ch|chno|chgo|chx|chway|chok)"/.test(d)) console.log(name, '<-', d.slice(0, 200)); }); ws.on('framesent', (f) => { const d = String(f.payload); if (/"op":"(ch|chno|chok|chx|cht|chin)"/.test(d)) console.log(name, '->', d.slice(0, 200)); }); });
  await page.goto(`${base}?drag=1&q=low&trees=old${city ? `&city=${city}` : ''}`);
  await page.waitForFunction(() => window.__game?.mp?.(), null, { timeout: 240000 });
  await page.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await page.waitForFunction(() => __game.mode === 'drive' && __game.mp().online, null, { timeout: 180000 });
  return page;
}
const onLine = (p) => p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show') && __game.drag().lanes.some((l) => l?.id === __game.mp().id && !l.w), null, { timeout: 240000, polling: 500 });
const duel = (p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 240000, polling: 300 });
const rows = (p) => p.evaluate(() => [...document.querySelectorAll('#dragask .pick .rows button')].map((b) => b.textContent));

const A = await open('Ann', 'm3'), B = await open('Bob', 'm3'), C = await open('Cid', 'f40');
await A.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
await onLine(A);
await A.waitForFunction(() => !document.querySelector('#dragask [data-drag="pick"]').classList.contains('hidden'), null, { timeout: 10000 });
await A.click('#dragask [data-drag="pick"]');
let r = await rows(A);
console.log('1) the list:', JSON.stringify(r));
const iB = r.findIndex((t) => t.startsWith('Bob')), iC = r.findIndex((t) => t.startsWith('Cid'));
assert.ok(iB >= 0 && iC >= 0 && iB < iC, 'Bob (the same car) before Cid');
await A.click('#dragask .pick [data-nm="Bob"]');
await B.waitForFunction(() => /CHALLENGES YOU/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000 });
await B.click('#dragwin [data-re="chyes"]');
await Promise.all([A, B].map(duel));
console.log('   Bob said yes: the race of two is on');
await B.keyboard.press('Backspace');
await A.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 120000, polling: 500 });
await C.close();

// ---- 2) a driver in Tallinn
const D = await open('Dan', 'm3', 'tallinn');
await A.keyboard.press('KeyR');
await onLine(A);
await A.waitForFunction(() => !document.querySelector('#dragask [data-drag="pick"]').classList.contains('hidden'), null, { timeout: 30000 });
// (the other city's names come with the city button's count, asked every 30 s)
for (let i = 0; i < 40; i++) {
  await A.evaluate(() => { const p = document.querySelector('#dragask .pick'); if (!p.classList.contains('hidden')) document.querySelector('#dragask [data-drag="pick"]').click(); document.querySelector('#dragask [data-drag="pick"]').click(); });
  r = await rows(A);
  if (r.some((t) => t.startsWith('Dan'))) break;
  await A.waitForTimeout(3000);
}
console.log('2) the list:', JSON.stringify(r));
assert.ok(r.some((t) => /^Dan.*TALLINN/.test(t)), 'Dan listed, in Tallinn');
await A.click('#dragask .pick [data-nm="Dan"]');
await D.waitForFunction(() => /CHALLENGES YOU TO A DRAG RACE IN TARTU/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000 });
await D.click('#dragwin [data-re="chyes"]');
await A.waitForFunction(() => /ON THE WAY/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000 })
  .catch(async (e) => { console.log('   Ann:', await A.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || ''))); throw e; });
console.log('   Dan said yes; Ann sees him on the way');
await D.waitForURL(/city=tartu/, { timeout: 30000 });
await D.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
await Promise.all([A, D].map(duel));
assert.equal(await D.evaluate(() => __game.drag().duel.name), 'Ann');
console.log('   Dan came over to Tartu: the race of two with Ann is on');
console.log('OK: CHALLENGE on the drag line, a driver here and one from Tallinn');
await browser.close();
