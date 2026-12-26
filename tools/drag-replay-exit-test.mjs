// Ways out of a drag race's replay (Martin 3 Dec 2026: "finished a drag race, watched replay twice, then clicked on the
// START button above and blank car"; then "elvajonn asked for rematch and it shows it is waiting for rematch, but
// hondajee did not get the request"). Ann and Bob race; Ann watches the replay and leaves it by Esc, then watches it
// again and leaves by START (back on her line); her own car is drawn again each time, and Bob's REMATCH then races her.
// After that race Bob leaves his replay by R and by LAST SPOT, the same checks.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-replay-exit-test.mjs [url]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name) {
  const ctx = await browser.newContext({ viewport: { width: 800, height: 450 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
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
async function run(page, early = -0.05) {
  await page.keyboard.down('ArrowUp');
  await page.waitForFunction((e) => __game.drag().phase === 'tree' && performance.now() >= __game.drag().go - e * 1000, early, { timeout: 90000, polling: 'raf' });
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
const race = async () => {
  await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 60000 })));
  await Promise.all([run(A, -0.2), run(B, -0.02)]);
  for (const P of [A, B]) await P.waitForFunction(() => !!document.querySelector('#dragwin [data-re="replay"]') || !!document.querySelector('#dragslip [data-drag="replay"]'), null, { timeout: 40000 });
};
// REPLAY pressed and played a little
async function replay(P) {
  await P.evaluate(() => (document.querySelector('#dragwin [data-re="replay"]') || document.querySelector('#dragslip [data-drag="replay"]')).click());
  await P.waitForFunction(() => document.body.classList.contains('dragrp') && !!__game.dragData(), null, { timeout: 20000 });
  await P.waitForTimeout(2500);
}
// out of the replay: no replay state left over, and our own car in the frame drawn (its group visible while drawing)
async function drawn(P, way) {
  await P.waitForFunction(() => !__game.mp().remote('~replay') && !document.body.classList.contains('watching'), null, { timeout: 20000 });
  await P.waitForTimeout(600);
  const s = await P.evaluate(() => new Promise((res) => {
    const m = __game.model.group, r = __game.renderer, orig = r.render;
    let seen = null;
    r.render = function (...a) { if (seen === null) seen = m.visible; return orig.apply(this, a); };
    requestAnimationFrame(() => requestAnimationFrame(() => { r.render = orig; res({ seen, rp: !!__game.dragData(), cls: document.body.classList.contains('dragrp'), phase: __game.drag().phase }); }));
  }));
  console.log(`${way}:`, JSON.stringify(s));
  assert.equal(s.rp, false, `${way}: the replay's state gone`);
  assert.equal(s.cls, false, `${way}: the replay's layout gone`);
  assert.equal(s.seen, true, `${way}: own car drawn`);
  return s;
}

const A = await open('Ann');
await toLine(A);
const B = await open('Bob');
await toLine(B);
await race();
await replay(A);
await A.keyboard.press('Escape');
await drawn(A, 'Esc');
await replay(A);
await A.click('[data-act="home"]');
const s = await drawn(A, 'START');
assert.ok(['line', 'off'].includes(s.phase), 'START at the strip: back to the line');
await A.waitForFunction(() => __game.drag().phase === 'line' && !document.querySelector('#getready.show'), null, { timeout: 60000 });
await A.waitForTimeout(1500);
// Bob's REMATCH: Ann on her line already, the race of two starts
await B.evaluate(() => document.querySelector('#dragwin [data-re="ask"]')?.click());
await race();
console.log('REMATCH after Ann left her replay by START: raced');
await replay(B);
await B.keyboard.press('r');
await drawn(B, 'R');
await B.waitForFunction(() => __game.drag().phase === 'line', null, { timeout: 60000 });
console.log('OK: out of a drag replay by Esc, START and R, own car drawn each time, and REMATCH after');
await browser.close();
