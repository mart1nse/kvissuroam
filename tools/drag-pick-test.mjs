// CHALLENGE on the drag line (Martin 2 Dec 2026: "when i am at the start line alone, then on the popup, add a button:
// CHALLENGE, which will popup the tartu drivers (and perhaps actually also show tallinn ones ...) show which car they
// have and sort according to the same car first"), four pages on the game's own server:
//  1) Ann alone on the line (M3): CHALLENGE lists Bob (M3) before Cid (F40); Bob picked, his ACCEPT, the race of two.
//  2) Ann alone again: Dan, driving in Tallinn, is in the list; picked, his page asks him, ACCEPT takes him to Tartu,
//     and there both are put on the lines and the race of two starts.
//  3) Ann alone once more: Eve, driving in Pärnu (?audru=1, the third city, 8 Dec 2026), is in the list beside the
//     Tallinn drivers, each with their city; picked, it is Pärnu's room that asks her, and her yes brings her to Tartu.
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
  // (?audru=1 on every page: Tartu's knows of Pärnu's drivers only with it, and Pärnu is a city only with it)
  await page.goto(`${base}?drag=1&audru=1&rapla=0&q=low&trees=old${city ? `&city=${city}` : ''}`);
  await page.waitForFunction(() => window.__game?.mp?.(), null, { timeout: 240000 });
  await page.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await page.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online, null, { timeout: 180000 });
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
assert.ok(iB >= 0 && (iC < 0 || iB < iC), 'Bob (the same car) before Cid');
if (iC < 0) console.log('   (Cid not listed yet)');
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
// (Martin 4 Dec 2026: the road blurs over as with the city button, not the loading screen; the new page wakes on the line)
await D.context().addInitScript(() => {
  if (!/city=tartu/.test(location.search)) return;
  const tr = window.__trace = [];
  const t0 = performance.now();
  const tick = () => {
    const f = document.querySelector('#cityfade'), L = document.querySelector('#loading'), g = window.__game;
    let d = null;
    try { const c = g?.car; if (c && g.drag?.()) d = { x: Math.round(c.x), z: Math.round(c.z), ph: g.drag().phase }; } catch { /* not yet */ }
    tr.push({ t: Math.round(performance.now() - t0), fade: f ? +getComputedStyle(f).opacity : 0, load: !!L && !L.classList.contains('hidden') && getComputedStyle(L).display !== 'none' && document.documentElement.classList.contains('go'), mode: g?.mode, ...d });
    if (tr.length < 4000) setTimeout(tick, 50);
  };
  tick();
});
// (what the Tallinn page puts up first after ACCEPT, told on its console before it goes)
let first = '';
const onCon = (m) => { const t = m.text(); if (!first && /^FIRST /.test(t)) first = t.slice(6); };
D.on('console', onCon);
await D.evaluate(() => { const iv = setInterval(() => {
  const f = document.querySelector('#cityfade'), L = document.querySelector('#loading');
  const w = f ? 'blur' : L && !L.classList.contains('hidden') ? 'loading' : '';
  if (w) { console.log(`FIRST ${w}`); clearInterval(iv); }
}, 20); });
const way = A.waitForFunction(() => /ON THE WAY/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000, polling: 100 });
await D.waitForFunction(() => !document.querySelector('#dragwin').classList.contains('hidden'), null, { timeout: 10000 });
await D.evaluate(() => document.querySelector('#dragwin [data-re="chyes"]').click());
await way.catch(async (e) => { console.log('   Ann:', await A.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || ''))); throw e; });
await D.waitForURL(/city=tartu/, { timeout: 30000 });
D.off('console', onCon);
assert.equal(first, 'blur', 'Tallinn: the blur on ACCEPT, not the loading screen');
console.log('   Tallinn: the road blurs over on ACCEPT');
console.log('   Dan said yes; Ann sees him on the way');
await D.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
await Promise.all([A, D].map(duel));
assert.equal(await D.evaluate(() => __game.drag().duel.name), 'Ann');
{
  // (the race of two may be on before the blur has thinned)
  await D.waitForFunction(() => (window.__trace || []).some((e) => e.mode === 'drive' && e.fade < 0.98), null, { timeout: 60000, polling: 100 }).catch(() => {});
  const tr = await D.evaluate(() => window.__trace || []);
  assert.ok(tr.length > 10, 'traced the arrival');
  assert.ok(!tr.some((e) => e.load), 'Tartu: no loading screen on arrival');
  // (from the first moment the blur thins, the car is on the strip's line and stays there)
  const lift = tr.findIndex((e) => e.mode === 'drive' && e.fade < 0.98);
  assert.ok(lift >= 0, 'the blur lifted');
  const seen = tr.slice(lift).filter((e) => e.x !== undefined);
  const far = seen.filter((e) => Math.hypot(e.x - seen.at(-1).x, e.z - seen.at(-1).z) > 30);
  console.log(`   blur lifted at ${tr[lift].t} ms, car at ${tr[lift].x},${tr[lift].z} (${tr[lift].ph}); ${far.length} traced frames away from the line after`);
  assert.equal(far.length, 0, 'never anywhere but the strip once the blur thins');
  assert.ok(['line', 'tree'].includes(tr[lift].ph), 'on the line as the blur lifts');
}
console.log('   Dan came over to Tartu: the race of two with Ann is on');
await D.keyboard.press('Backspace');
await A.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 120000, polling: 500 });
await D.close();

// ---- 3) a driver in Pärnu, and one in Tallinn of the same name beside her
const E = await open('Eve', 'm3', 'parnu'), F = await open('Eve', 'f40', 'tallinn');
await A.keyboard.press('KeyR');
await onLine(A);
await A.waitForFunction(() => !document.querySelector('#dragask [data-drag="pick"]').classList.contains('hidden'), null, { timeout: 30000 });
for (let i = 0; i < 40; i++) {
  await A.evaluate(() => { const p = document.querySelector('#dragask .pick'); if (!p.classList.contains('hidden')) document.querySelector('#dragask [data-drag="pick"]').click(); document.querySelector('#dragask [data-drag="pick"]').click(); });
  r = await rows(A);
  if (r.some((t) => /^Eve.*PÄRNU/.test(t)) && r.some((t) => /^Eve.*TALLINN/.test(t))) break;
  await A.waitForTimeout(3000);
}
console.log('3) the list:', JSON.stringify(r));
assert.ok(r.some((t) => /^Eve.*PÄRNU/.test(t)), 'Eve listed, in Pärnu');
assert.ok(r.some((t) => /^Eve.*TALLINN/.test(t)), 'and the Eve of Tallinn, as her own line');
await A.click('#dragask .pick [data-nm="Eve"][data-ct="parnu"]');
await E.waitForFunction(() => /CHALLENGES YOU TO A DRAG RACE IN TARTU/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000 });
assert.ok(!(await F.evaluate(() => /CHALLENGES YOU/.test(document.querySelector('#dragwin:not(.hidden)')?.textContent || ''))), 'the Eve of Tallinn is not asked');
assert.ok(await A.evaluate(() => /WAITING FOR.*EVE|EVE/i.test(document.querySelector('#dragwin')?.textContent || '')), 'Ann waits for Eve');
{
  const way3 = A.waitForFunction(() => /ON THE WAY FROM PÄRNU/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000, polling: 100 });
  await E.evaluate(() => document.querySelector('#dragwin [data-re="chyes"]').click());
  await way3.catch(async (e) => { console.log('   Ann:', await A.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || ''))); throw e; });
}
// (the address is enough: with seven pages open the new one's load can take over half a minute)
await E.waitForURL(/city=tartu/, { timeout: 120000, waitUntil: 'commit' });
console.log('   Eve said yes in Pärnu; Ann sees her on the way from Pärnu');
await E.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
{
  const say = (p) => p.evaluate(() => { const d = __game.drag(); return `${d.phase} duel:${d.duel?.name || '-'} lanes:${JSON.stringify((d.lanes || []).map((l) => l && [l.id === __game.mp().id ? 'me' : l.name || l.id, l.w ? 'w' : '']))} online:${__game.mp().online} win:"${(document.querySelector('#dragwin:not(.hidden)')?.textContent || '').slice(0, 90)}" toast:"${document.querySelector('#toast')?.textContent || ''}" ready:${!!document.querySelector('#getready.show')}`; }).catch((e) => String(e));
  await Promise.all([A, E].map(duel)).catch(async (e) => { console.log('   Ann:', await say(A)); console.log('   Eve:', await say(E)); throw e; });
}
assert.equal(await E.evaluate(() => __game.drag().duel.name), 'Ann');
assert.ok(await E.evaluate(() => /[?&]audru=1/.test(location.search)), 'the flag came along to Tartu');
console.log('   Eve came over to Tartu: the race of two with Ann is on');
// Eve backs out: the race ends for Ann
await E.keyboard.press('Backspace');
await A.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 120000, polling: 500 });
console.log('OK: CHALLENGE on the drag line, a driver here, one from Tallinn and one from Pärnu');
await browser.close();
