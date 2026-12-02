// The drag race's action replay (src/race/dragreplay.js, Martin 2 Dec 2026): two pages race, then REPLAY on the result
// banner plays both cars from 2 s before green, through its camera shots, the last one past the finish line looking
// back; the strip's own banner and slip are there again after.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-replay-test.mjs [url] [shots=dir]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6);

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name) {
  const ctx = await browser.newContext({ viewport: { width: 800, height: 450 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  await page.goto(base);
  await page.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await page.evaluate(() => __game.startDriving());
  await page.waitForFunction(() => __game.mode === 'drive', null, { timeout: 120000 });
  return page;
}
async function toLine(page) {
  await page.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
  await page.waitForFunction(() => ['line', 'tree'].includes(__game.drag().phase) && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 250 });
}
async function run(page, early = -0.05) {
  await page.keyboard.down('ArrowUp');
  await page.waitForFunction((e) => __game.drag().phase === 'tree' && performance.now() >= __game.drag().go - e * 1000, early, { timeout: 60000, polling: 'raf' });
  await page.keyboard.press('a');
  const t0 = Date.now();
  while (Date.now() - t0 < 300000) {
    const s = await page.evaluate(() => { const c = __game.car; return { phase: __game.drag().phase, gear: c.gear, up: !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0 }; });
    if (s.phase === 'done') break;
    if (s.up) {
      await page.keyboard.press('a');
      await page.waitForFunction((g) => __game.car.gear !== g || __game.drag().phase === 'done', s.gear, { timeout: 4000 }).catch(() => {});
    }
    await page.waitForTimeout(40);
  }
  await page.keyboard.up('ArrowUp');
}

const A = await open('Ann');
await toLine(A);
const B = await open('Bob');
await toLine(B);
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 30000 })));
await Promise.all([run(A, -0.2), run(B, -0.02)]);
await A.waitForFunction(() => /YOU (WON|LOST)/.test(document.querySelector('#dragwin').innerText) && !document.querySelector('#dragwin').classList.contains('hidden'), null, { timeout: 40000 });
await A.waitForFunction(() => !!document.querySelector('#dragwin [data-re="replay"]'), null, { timeout: 15000 });
console.log('banner:', await A.evaluate(() => document.querySelector('#dragwin').innerText.replace(/\s+/g, ' ')));
assert.ok(await A.evaluate(() => !!document.querySelector('#dragslip [data-drag="replay"]')), 'REPLAY on the slip too');
if (shots) await A.screenshot({ path: `${shots}/replay-banner.png` });

await A.click('#dragwin [data-re="replay"]');
await A.waitForFunction(() => document.body.classList.contains('dragrp') && __game.mp().remote('~replay')?.rp?.drag, null, { timeout: 10000 });
console.log('race:', JSON.stringify(await A.evaluate(() => ({ me: __game.drag().result, rd: (() => { const r = __game.drag().replayData?.(); return r && { t0: r.t0, end: r.end, an: r.a?.n, bn: r.b?.n }; })() }))));
// every 0.05 s of the whole replay: at least one car in the picture (Martin 2 Dec: "check that always at least one car is shown")
const chk = await A.evaluate(() => __game.dragCheck());
if (shots) { const fs = await import('node:fs'); fs.writeFileSync(`${shots}/replay-data.json`, JSON.stringify(await A.evaluate(() => { const d = __game.dragData(); const fr = (r) => r && { ms: r.ms, n: r.n, frames: r.frames.map((f) => [...f]) }; return { ...d, a: fr(d.a), b: fr(d.b), aspect: __game.camera.aspect }; }))); }
console.log('camera check:', JSON.stringify(chk));
assert.equal(chk.none, 0, 'a car in every frame');
assert.ok(chk.fixed / chk.n < 0.05, 'the planned shots show a car nearly always by themselves');
assert.deepEqual(chk.shots.sort((x, y) => x - y), [0, 1, 2, 3, 4, 5, 6, 7], 'all eight shots');
const both = await A.evaluate(() => ({ a: __game.mp().remote('~replay')?.car, b: __game.mp().remote('~replay2')?.car, ms: __game.mp().remote('~replay').rp.ms }));
console.log('replay cars:', JSON.stringify(both));
assert.ok(both.a && both.b, 'both cars in the replay');
// every shot seen, in order, and a picture of each
const seen = [];
const t0 = Date.now();
while (Date.now() - t0 < 400000) {
  const s = await A.evaluate(() => { const o = __game.mp().remote('~replay'), b = __game.mp().remote('~replay2'); return { on: document.body.classList.contains('dragrp'), shot: __game.dragShot, t: o?.rp.t, run: o?.rp.run, a: o?.pose && [o.pose[0], o.pose[1]], b: b?.pose && [b.pose[0], b.pose[1]], st: document.querySelector('#watch .st')?.textContent }; });
  if (!s.on) { console.log('replay over:', JSON.stringify(s), await A.evaluate(() => ({ toast: document.querySelector('#toast')?.textContent, watching: document.body.classList.contains('watching'), phase: __game.drag().phase }))); break; }
  if (s.shot != null && !seen.includes(s.shot)) {
    seen.push(s.shot);
    console.log(`shot ${s.shot} at ${s.t?.toFixed(2)} s of the replay (${s.st})`);
    if (shots) await A.screenshot({ path: `${shots}/replay-shot${s.shot}.png` });
  }
  if ((Date.now() - t0) % 10000 < 200) console.log('  at', JSON.stringify(s));
  await A.waitForTimeout(150);
}
console.log('shots seen:', seen.join(' '));
assert.ok(seen.every((v, i) => !i || v > seen[i - 1]), 'the shots in order');
assert.ok(seen.includes(7) && seen.length >= 6, 'most shots seen live, the finish one among them');
await A.waitForFunction(() => !document.body.classList.contains('dragrp') && !__game.mp().remote('~replay'), null, { timeout: 20000 });
// the race's own banner (or the slip) back as it was, and the strip's phase untouched
const after = await A.evaluate(() => ({ phase: __game.drag().phase, banner: !document.querySelector('#dragwin').classList.contains('hidden'), canReplay: __game.drag().canReplay }));
console.log('after:', JSON.stringify(after));
assert.equal(after.phase, 'done', 'the run still over, not cancelled');
assert.ok(after.canReplay, 'REPLAY can be pressed again');
if (shots) await A.screenshot({ path: `${shots}/replay-after.png` });
// Bob watches the race's replay; the result is small at the side with REMATCH (Martin 2 Dec: "when watching replay of my
// own last race, add the buttons to rematch and allow to see rematch request"). Ann asks for a rematch meanwhile: Bob
// sees it over his replay, ACCEPT ends the replay and the race of two runs again.
await B.waitForFunction(() => !!document.querySelector('#dragwin [data-re="replay"]') || !!document.querySelector('#dragslip [data-drag="replay"]'), null, { timeout: 20000 });
await B.evaluate(() => (document.querySelector('#dragwin [data-re="replay"]') || document.querySelector('#dragslip [data-drag="replay"]')).click());
await B.waitForFunction(() => document.body.classList.contains('dragrp'), null, { timeout: 10000 });
const showsOn = (p, sel) => p.evaluate((q) => { const e = document.querySelector(q); return !!e && getComputedStyle(e).display !== 'none' && !e.closest('.hidden') && e.getBoundingClientRect().width > 0; }, sel);
await B.waitForTimeout(1500);
assert.ok(await showsOn(B, '#dragwin [data-re="ask"]'), 'REMATCH on the replay');
if (shots) await B.screenshot({ path: `${shots}/replay-rematch-button.png` });
await A.click('#dragwin [data-re="ask"]');
await B.waitForFunction(() => /WANTS A REMATCH/.test(document.querySelector('#dragwin').innerText) && document.body.classList.contains('dragrp'), null, { timeout: 20000 });
const yes = (await showsOn(B, '#dragwin [data-re="yes"]')) ? '#dragwin [data-re="yes"]' : '#dragwin [data-re="chyes"]';
assert.ok(await showsOn(B, yes), 'the rematch ask with ACCEPT over the replay');
if (shots) await B.screenshot({ path: `${shots}/replay-rematch-ask.png` });
await B.click(yes);
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 40000 })));
assert.ok(await B.evaluate(() => !__game.mp().remote('~replay')), 'the replay ended for the rematch');
console.log('rematch asked and accepted during the replay: both on the tree again');
console.log('OK: the race of two, REPLAY, both cars through eight shots with a car always in view, back to the result');
await browser.close();
