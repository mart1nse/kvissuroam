// A drag race between two cities that each have a strip (Tartu's Ülenurme and Helsinki's Malmi, from the evening Finland went live,
// 26 Dec 2026): until then only cities without one were asked over, src/race/dragcall.js. Two or three pages, one server:
//  1) Hel on Malmi's line picks Tar, driving in Tartu, under CHALLENGE SOMEONE; Tar is asked with Helsinki's name, says yes, and the
//     road takes them to Malmi's line, nothing to choose meanwhile, where the race of the two starts;
//  2) the other way round: Tar2 on Ülenurme's line picks Hel, whose yes takes them to Tartu;
//  3) a page that knows no Finland (?fin=0) neither lists nor is asked by anybody there: its no comes at once.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node --import ./tools/draw-nothing.mjs tools/drag-cities-test.mjs [url]     (two to three minutes)
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const t0 = Date.now(), ok = (s) => console.log(`  ok ${s} · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
async function open(name, city, fin = 1) {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 560 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log(name, 'PAGEERR', e.message); process.exitCode = 1; });
  await p.goto(`${base}?fin=${fin}&q=low&city=${city}`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 120000, polling: 250 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 120000, polling: 250 });
  return p;
}
const toLine = async (p) => {
  await p.evaluate(() => __game.drag().goLine(__game.car, true));
  await p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 90000, polling: 250 });
};
// CHALLENGE's list opened again and again until it has `name` (the other cities' names come with their counts, every 30 s)
const PICK = '#dragask .three:not(.hidden) [data-drag="pick"], #dragask .btns [data-drag="pick"]';
async function list(p, name, wait = 70) {
  for (let i = 0; i < wait / 2; i++) {
    const r = await p.evaluate((q) => { const l = document.querySelector('#dragask .pick'); if (l.classList.contains('hidden')) [...document.querySelectorAll(q)].find((b) => b.offsetWidth)?.click(); return [...l.querySelectorAll('button')].map((b) => b.textContent); }, PICK);
    if (name && r.some((t) => t.startsWith(name))) return r;
    await p.waitForTimeout(2000);
  }
  return p.evaluate(() => [...document.querySelectorAll('#dragask .pick button')].map((b) => b.textContent));
}
const race = (p, foe) => p.waitForFunction((n) => { const d = window.__game?.drag?.(); return d?.phase === 'tree' && d.duel?.name === n; }, foe, { timeout: 120000, polling: 200 });
const big = (p) => p.evaluate(() => { const e = document.querySelector('#dragwin'); return e && !e.classList.contains('hidden') ? e.innerText.replace(/\s+/g, ' ') : ''; });
async function over(asker, askerName, other, otherName, city, NAME) {
  const l = await list(asker, otherName);
  assert.ok(l.some((t) => t.startsWith(otherName)), `${otherName} in the list: ${JSON.stringify(l)}`);
  await asker.click(`#dragask .pick [data-nm="${otherName}"]`);
  await other.waitForFunction((n) => new RegExp(`CHALLENGES YOU TO A DRAG RACE IN ${n}`).test(document.querySelector('#dragwin')?.textContent || ''), NAME, { timeout: 20000, polling: 100 });
  // (what the new page has to say on the line before the race is there: nothing to choose)
  await other.context().addInitScript(() => { window.__three = 0; setInterval(() => { const t = document.querySelector('#dragask:not(.hidden) .three:not(.hidden)'); if (t?.offsetWidth) window.__three++; }, 50); });
  await other.evaluate(() => document.querySelector('#dragwin [data-re="chyes"]').click());
  await other.waitForURL(new RegExp(`city=${city}`), { timeout: 30000 });
  await asker.waitForFunction(() => /ON THE WAY/.test(document.querySelector('#dragwin')?.textContent || ''), null, { timeout: 20000, polling: 100 });
  await Promise.all([race(asker, otherName), race(other, askerName)]);
  assert.equal(await other.evaluate(() => window.__three), 0, 'nothing to choose for whoever came over');
}

const [hel, tar] = await Promise.all([open('Hel', 'helsinki'), open('Tar', 'tartu')]);
ok('one drives in Helsinki, one in Tartu');
await toLine(hel);
await over(hel, 'Hel', tar, 'Tar', 'helsinki', 'HELSINKI');
ok('Malmi asks Tartu: the yes brings them to Malmi, the race of the two starts');
await tar.context().close();
await hel.waitForFunction(() => __game.drag().phase !== 'tree', null, { timeout: 60000, polling: 250 }).catch(() => {});
await hel.evaluate(() => { __game.drag().placed(); });

const [tar2, old] = await Promise.all([open('Tar2', 'tartu'), open('Old', 'tartu', 0)]);
await toLine(tar2);
await over(tar2, 'Tar2', hel, 'Hel', 'tartu', 'TARTU');
ok('Ülenurme asks Helsinki: the yes brings them to Tartu, the race of the two starts');
await tar2.context().close();

const hel2 = await open('Hel2', 'helsinki');
await toLine(old);
const l = await list(old, '', 36);
assert.ok(!l.some((t) => /^Hel2|HELSINKI/.test(t)), `no Finland in the list without it: ${JSON.stringify(l)}`);
await toLine(hel2);
await old.evaluate(() => { window.__asked = 0; new MutationObserver(() => { if (/CHALLENGES YOU/.test(document.querySelector('#dragwin').textContent)) window.__asked++; }).observe(document.querySelector('#dragwin'), { childList: true, subtree: true }); });
const l2 = await list(hel2, 'Old');
if (l2.some((t) => t.startsWith('Old'))) {
  await hel2.click('#dragask .pick [data-nm="Old"]');
  await hel2.waitForFunction(() => /OLD SAID NO|OLD .*NO/.test(document.querySelector('#toast')?.textContent || ''), null, { timeout: 15000, polling: 50 });
}
assert.equal(await old.evaluate(() => window.__asked), 0);
ok('a page that knows no Finland is asked nothing');
await browser.close();
