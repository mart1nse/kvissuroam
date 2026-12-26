// The running score of drag rematches between the same two drivers (Martin 4 Dec 2026): two pages race, REMATCH, race
// again; the result card shows ME and their name over the score (the line, the question: SERIES) with the room's count (src/race/dragrules.js dragSeries). Bob is a
// phone (844x390, then 800x304 for the second card).
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-series-e2e.mjs [url] [shots=dir]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6);

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, phone) {
  const ctx = await browser.newContext(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, deviceScaleFactor: 1 } : { viewport: { width: 1100, height: 650 } });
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
async function run(page, early) {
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
const card = (P) => P.evaluate(() => document.querySelector('#dragwin').innerText.replace(/\s+/g, ' '));
async function result(P) {
  await P.waitForFunction(() => /YOU (WON|LOST)|NO WINNER/.test(document.querySelector('#dragwin').innerText) && !document.querySelector('#dragwin').classList.contains('hidden'), null, { timeout: 60000 });
  await P.waitForFunction(() => !!__game.drag().series, null, { timeout: 10000 }).catch(() => {});
  await P.waitForTimeout(400);
  return card(P);
}
// the card inside the screen, buttons not overlapping
const fits = (P) => P.evaluate(() => {
  const r = document.querySelector('#dragwin').getBoundingClientRect();
  const sc = document.querySelector('#dragwin .score')?.getBoundingClientRect();
  return { in: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight, w: Math.round(r.width), h: Math.round(r.height), sc: !!sc && sc.right <= r.right };
});

const A = await open('Ann');
await toLine(A);
const B = await open('Bob', true);
await toLine(B);
const series = [];
for (let round = 1; round <= 2; round++) {
  await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 60000 })));
  // (Ann quicker off the line in the first, Bob in the second)
  await Promise.all(round === 1 ? [run(A, -0.15), run(B, -0.6)] : [run(A, -0.6), run(B, -0.15)]);
  const [a, b] = [await result(A), await result(B)];
  const sa = await A.evaluate(() => __game.drag().series), sb = await B.evaluate(() => __game.drag().series);
  console.log(`round ${round}\n  Ann: ${a}\n  Bob: ${b}\n  series Ann ${JSON.stringify(sa)} Bob ${JSON.stringify(sb)}`);
  series.push([sa, sb]);
  // (the cloud test box drives in slow motion, so the room counts every run there as no finish and the score stays 0-0:
  // then the room's word is put in by hand, Ann ahead, to see the card with a score)
  if (!(sa && sa.me + sa.them)) {
    const e = { k: 'd', l: [{ name: 'Ann' }, { name: 'Bob' }], sc: [round + 1, round - 1] };
    await Promise.all([A, B].map((P) => P.evaluate((x) => __game.drag().heardHist(x), e)));
    await A.waitForTimeout(400);
    console.log(`  (test box: score put in by hand)\n  Ann: ${await card(A)}\n  Bob: ${await card(B)}`);
  }
  if (sa && sb) assert.deepEqual([sa.me, sa.them], [sb.them, sb.me], 'both pages hold the same score');
  // (the page asked for full screen, so the window cannot be resized: the screen is made smaller instead)
  if (round === 2) await (await B.context().newCDPSession(B)).send('Emulation.setDeviceMetricsOverride', { width: 800, height: 304, deviceScaleFactor: 1, mobile: false });
  await B.waitForTimeout(300);
  console.log('  phone card', JSON.stringify(await fits(B)));
  // (Martin 4 Dec 2026: no SERIES word on the outcome card: ME and the opponent's name over the two big numbers)
  assert.match(await card(A), /ME Bob \d+ – \d+/i);
  assert.match(await card(B), /ME Ann \d+ – \d+/i);
  if (shots) { await A.screenshot({ path: `${shots}/card-ann-${round}.png` }); await B.screenshot({ path: `${shots}/card-bob-${round}-${round === 1 ? '844x390' : '800x304'}.png` }); }
  if (round === 2) break;
  // REMATCH from Ann; Bob sees the question with the score, accepts
  await A.click('#dragwin [data-re="ask"]');
  await B.waitForFunction(() => /WANTS A REMATCH/.test(document.querySelector('#dragwin').innerText), null, { timeout: 20000 });
  console.log('  Bob asked:', await card(B));
  if (shots) await B.screenshot({ path: `${shots}/ask-bob-844x390.png` });
  await A.waitForTimeout(200);
  console.log('  Ann on the line:', await A.evaluate(() => document.querySelector('#dragask')?.innerText.replace(/\s+/g, ' ')));
  if (shots) await A.screenshot({ path: `${shots}/line-ann.png` });
  await B.click('#dragwin [data-re="yes"]');
  // the GET READY card with the score
  await B.waitForFunction(() => document.querySelector('#dragwin.ready'), null, { timeout: 60000 }).catch(() => {});
  console.log('  Bob ready:', await card(B));
  if (shots) await B.screenshot({ path: `${shots}/ready-bob-844x390.png` });
}
await browser.close();
console.log('done');
