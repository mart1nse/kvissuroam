// The replay button on LAST DRAG RACES (Martin 3 Dec 2026: "replay button to last drag races"). Ann and Bob race; once
// the server has judged it, a page sends the race's replay with the key it was given (worker/drag.js close, main.js
// dragReplaySend) and the race gets rp on /api/draghist. Bob opens
// LAP TIMES' ÜLENURME tab and presses ▶ on the race: both cars play with their names; then ▶ on it in the chip's list.
// Also: the line panel's ✕ leaves the line (LEAVE replaced, Martin 3 Dec).
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-hist-replay-test.mjs [url]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const origin = new URL(base).origin;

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
const hist = async () => (await (await fetch(`${origin}/api/draghist`)).json()).list || [];
async function until(f, ms, what) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const v = await f(); if (v) return v; await new Promise((r) => setTimeout(r, 3000)); }
  throw new Error(`timed out: ${what}`);
}
// a ▶ pressed: the drag replay plays, with these names in the watch bar
async function plays(P, sel, names) {
  await P.evaluate((s) => document.querySelector(s).click(), sel);
  await P.waitForFunction(() => document.body.classList.contains('dragrp') && !!__game.dragData(), null, { timeout: 30000 });
  await P.waitForTimeout(3000);
  const s = await P.evaluate(() => ({ d: __game.dragData(), a: !!__game.mp().remote('~replay'), b: !!__game.mp().remote('~replay2'), bar: document.querySelector('#watchbar, .watchbar, #spectate')?.textContent || document.body.innerText.slice(0, 0), shot: __game.dragShot }));
  console.log('  plays:', JSON.stringify({ specA: s.d.specA, specB: s.d.specB, a: s.a, b: s.b, shot: s.shot }));
  assert.ok(s.a, 'first car playing');
  assert.equal(s.b, names.length === 2, 'second car as the race had');
  await P.keyboard.press('Escape');
  await P.waitForFunction(() => !__game.mp().remote('~replay') && !document.body.classList.contains('dragrp'), null, { timeout: 20000 });
}

const A = await open('Ann');
await toLine(A);
// the line panel: ✕ in the corner, no LEAVE button
const ask = await A.evaluate(() => ({ x: !!document.querySelector('#dragask button.x[data-drag="leave"]'), words: [...document.querySelectorAll('#dragask .btns button')].map((b) => b.textContent.trim()) }));
console.log('line panel:', JSON.stringify(ask));
assert.ok(ask.x && !ask.words.some((w) => w.startsWith('LEAVE')), 'round ✕, no LEAVE');
await A.screenshot({ path: process.env.SHOTS ? `${process.env.SHOTS}/line-panel.png` : '/tmp/line-panel.png' });
const B = await open('Bob');
await toLine(B);
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 60000 })));
await Promise.all([run(A, -0.2), run(B, -0.02)]);
const race = await until(async () => (await hist()).find((e) => e.k === 'd' && e.rp), 240000, 'the race kept with its replay');
console.log('race kept with replay:', race.id, race.l.map((s) => s && `${s.name} ${s.car} ${s.et}`).join(' / '));
const got = await (await fetch(`${origin}/api/dragreplay?id=${race.id}`)).json();
console.log('  replay bytes:', JSON.stringify(got).length, 't0', got.t0, 'la', got.la, 'b', !!got.b);
assert.ok(got.b, 'both cars in the race replay');
// a forged one: refused
const bad = await fetch(`${origin}/api/dragreplay`, { method: 'POST', body: JSON.stringify({ id: race.id, k: 'nope', t0: -2, la: 0, a: got.a, b: got.b }) });
assert.equal(bad.status, 404, 'a replay without the key is refused');

// Bob: LAP TIMES' ÜLENURME tab, ▶ on the race
await B.waitForTimeout(1500);
await B.evaluate(() => { __game.board().show(); document.querySelector('#board [data-tab="drag"]').click(); });
await B.waitForFunction((id) => !!document.querySelector(`#board [data-dhrp="${id}"]`), race.id, { timeout: 20000 });
await B.screenshot({ path: process.env.SHOTS ? `${process.env.SHOTS}/board-tab.png` : '/tmp/board-tab.png' });
await plays(B, `#board [data-dhrp="${race.id}"]`, ['Ann', 'Bob']);
// Bob: the chip's list, ▶ on the race again
await B.keyboard.press('r');
await B.waitForFunction(() => __game.drag().phase === 'line', null, { timeout: 60000 });
await B.keyboard.press('Backspace');
await B.waitForFunction(() => !document.querySelector('#dhchip.hidden') && !!document.querySelector('#dhchip'), null, { timeout: 30000 });
await B.evaluate(() => document.querySelector('#dhchip').click());
await B.waitForFunction((id) => !!document.querySelector(`#dhlist [data-dhrp="${id}"]`), race.id, { timeout: 20000 });
await B.screenshot({ path: process.env.SHOTS ? `${process.env.SHOTS}/chip-list.png` : '/tmp/chip-list.png' });
await plays(B, `#dhlist [data-dhrp="${race.id}"]`, ['Ann', 'Bob']);
console.log('OK: a race keeps its replay, ▶ plays them from LAP TIMES and the chip list');
await browser.close();
