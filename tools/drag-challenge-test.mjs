// A drag race challenge from the online list (Martin 2 Dec 2026: "add the challenge some player to a drag option"),
// in three browsers on the game's own server, from wherever the cars are:
//  1) Ann's list has the small start tree beside Bob's name (not beside her own line); a click asks Bob, who gets the
//     question big in the middle; his NO reaches Ann.
//  2) Asked again: Bob's ACCEPT puts both on their lines from the start of the game, kilometres away, and the race of
//     two starts; Cid's DRAG STRIP button meanwhile puts him on a line too, in a pair of his own (shared lanes, Martin
//     2 Dec 2026), and Ann's page draws his car see-through, Bob's not.
//  3) Bob leaves the line during GET READY, Ann never launches: NO WINNER on both pages.
//  4) Ann asks Bob for a rematch: Bob's lane is kept while he answers, Bob says NO, Ann hears it, and Cid pulls in
//     opposite her: the race of Ann and Cid starts. Bob's challenge to Ann then: she is busy.
//  (in 3, Ann's thumbs up after Bob's name on the outcome reaches Bob)
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node --import ./tools/draw-nothing.mjs tools/drag-challenge-test.mjs [url]     (three pages: two minutes so; drawn without a graphics card it never ends)
import { createRequire } from 'module';
import assert from 'node:assert/strict';
import { STRIP_O, STRIP_U } from '../src/race/dragrules.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6);

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name) {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 560 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  await page.goto(base);
  await page.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await page.evaluate(() => __game.startDriving());
  await page.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online, null, { timeout: 120000 });
  // (every toast kept, as one may come and go between two looks on this slow machine)
  await page.evaluate(() => { window.__toasts = []; const t = document.querySelector('#toast'); new MutationObserver(() => window.__toasts.push(t.textContent)).observe(t, { childList: true, characterData: true, subtree: true }); });
  return page;
}
const toasted = (page, re) => page.waitForFunction((s) => window.__toasts.some((t) => new RegExp(s).test(t)), re.source, { timeout: 20000 }).catch(async (e) => { console.log("toasts:", JSON.stringify(await page.evaluate(() => window.__toasts))); throw e; });
const big = (p) => p.evaluate(() => { const w = document.querySelector('#dragwin'); return w.classList.contains('hidden') ? '' : w.innerText.replace(/\s+/g, ' '); });
const bigIs = (p, re, timeout = 20000) => p.waitForFunction((s) => { const w = document.querySelector('#dragwin'); return !w.classList.contains('hidden') && new RegExp(s).test(w.innerText); }, re.source, { timeout })
  .catch(async (e) => { console.log('waiting for', re.source, JSON.stringify(await p.evaluate(() => { const d = __game.drag(); return { phase: d.phase, duel: d.duel, res: d.result, lanes: d.lanes, won: document.querySelector('#dragwin').className + ' | ' + document.querySelector('#dragwin').innerText, slip: document.querySelector('#dragslip h3')?.innerText, t: window.__toasts }; }))); throw e; });
const idOf = (p) => p.evaluate(() => __game.mp().id);
const onLine = (p) => p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show') && __game.drag().lanes.some((l) => l?.id === __game.mp().id && !l.w), null, { timeout: 240000, polling: 500 });
async function challenge(from, toId) {
  await from.waitForFunction((id) => !!document.querySelector(`#people [data-dch="${id}"]`), toId, { timeout: 30000 });
  await from.evaluate((id) => document.querySelector(`#people [data-dch="${id}"]`).click(), toId);
}
// the throttle held, A on green, A at the shift light, until the timeslip
async function run(page) {
  await page.keyboard.down('ArrowUp');
  await page.waitForFunction(() => performance.now() >= __game.drag().go + 50, null, { timeout: 30000, polling: 'raf' });
  await page.keyboard.press('a');
  const t0 = Date.now();
  while (Date.now() - t0 < 300000) {
    const s = await page.evaluate(() => { const c = __game.car; return { phase: __game.drag().phase, gear: c.gear, up: !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0 }; });
    if (s.phase === 'done') break;
    if (s.up) { await page.keyboard.press('a'); await page.waitForFunction((g) => __game.car.gear !== g || __game.drag().phase === 'done', s.gear, { timeout: 4000 }).catch(() => {}); }
    await page.waitForTimeout(40);
  }
  await page.keyboard.up('ArrowUp');
  return page.evaluate(() => ({ phase: __game.drag().phase, ...__game.drag().result }));
}

const A = await open('Ann'), B = await open('Bob'), C = await open('Cid');
const [ia, ib, ic] = [await idOf(A), await idOf(B), await idOf(C)];
const far = await A.evaluate(() => { const c = __game.car, m = __game.drag().strip.frame.at(0, 0); return Math.round(Math.hypot(c.x - m[0], c.z - m[1])); });
console.log(`the cars start ${far} m from the strip's line`);
// (the server's own copy of the strip's place, src/race/dragrules.js, the same as the page's src/race/dragstrip.js)
const fr = await A.evaluate(() => { const f = __game.drag().strip.frame; return [...f.O, ...f.U]; });
assert.ok([...STRIP_O, ...STRIP_U].every((v, i) => Math.abs(v - fr[i]) < 1e-6), `the strip's frame the same on both sides: ${fr} / ${[...STRIP_O, ...STRIP_U]}`);

// ---- 1) the mark, the question, a no
await challenge(A, ib);
assert.ok(await A.evaluate(() => !document.querySelector('#people .me [data-dch]')), 'no mark on one\'s own line');
if (shots) await A.screenshot({ path: `${shots}/challenge-list.png` });
await bigIs(A, /CHALLENGE SENT/);
await bigIs(B, /Ann CHALLENGES YOU TO A DRAG RACE/i);
console.log('Ann sees:', await big(A), '| Bob sees:', await big(B));
if (shots) await B.screenshot({ path: `${shots}/challenge-question.png` });
if (shots) await A.screenshot({ path: `${shots}/challenge-sent.png` });
assert.equal(await big(C), '', 'Cid sees nothing');
await B.evaluate(() => document.querySelector('#dragwin [data-re="chno"]').click());
await toasted(A, /BOB SAID NO/);
await A.waitForFunction(() => document.querySelector('#dragwin').classList.contains('hidden'), null, { timeout: 10000 });
console.log('1) asked from the list, Bob said no, Ann told');

// ---- 2) a yes: both on their lines from afar, the race of two; Cid on a line of his own meanwhile (shared lanes)
await C.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
await onLine(C);
assert.ok(await C.evaluate(() => !__game.drag().lanes[1 - __game.drag().lane]), 'Cid alone in his pair');
await A.waitForTimeout(3200);
await challenge(A, ib);
await bigIs(B, /CHALLENGES YOU/);
// (Enter takes only a rematch: a challenge from somebody new stays a question, Martin 8 Dec 2026)
await B.keyboard.press('Enter');
await B.waitForTimeout(600);
await bigIs(B, /CHALLENGES YOU/);
await B.evaluate(() => document.querySelector('#dragwin [data-re="chyes"]').click());
// (as soon as Ann is on her line: Cid's car see-through on her page, Bob's solid, and Ann's on Cid's)
const fades = await A.waitForFunction((c, ) => { const d = __game.drag(); return ['line', 'tree'].includes(d.phase) && d.pairs.some((p) => p.some((l) => l?.id === c)) && d.lanes.some((l) => l?.id === __game.mp().id && !l.w); }, ic, { timeout: 300000, polling: 200 })
  .then(() => A.evaluate(([c, b]) => [__game.drag().faded(c), __game.drag().faded(b)], [ic, ib]));
// (other pairs are hidden on the line until their car is 5 m down the strip, #1406: 0 there, 0.25 past it)
assert.deepEqual(fades, [0, null], "on Ann's page: Cid's car hidden (other pair on its line), Bob's solid");
assert.equal(await C.evaluate((a) => __game.drag().faded(a), ia), 0, "on Cid's page: Ann's car hidden");
console.log('   Ann on her line: Cid faded, Bob solid on her page; Ann faded on Cid\'s');
const dump = async () => { for (const [n, p] of [['A', A], ['B', B], ['C', C]]) console.log(n, JSON.stringify(await p.evaluate(() => ({ p: __game.drag().phase, l: __game.drag().lanes, big: document.querySelector('#dragwin').innerText, t: window.__toasts })))); };
// (the race of two starts as soon as both are there: the tree, in its hold)
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 300000, polling: 200 }))).catch(async (e) => { await dump(); throw e; });
const lanes = await A.evaluate(() => [__game.drag().duel.lane === 1 ? 0 : 1, __game.drag().duel.lane]);
console.log('2) both on their lines, the race on; Ann\'s lane, Bob\'s:', JSON.stringify(lanes));
assert.deepEqual(lanes, [0, 1], 'Ann in the right lane, Bob in the left');
assert.equal(await A.evaluate(() => __game.drag().duel.name), 'Bob');
assert.ok(await C.evaluate(() => __game.drag().phase === 'line' && !__game.drag().lanes[1 - __game.drag().lane]), 'Cid still alone in his pair, not in their race');
console.log('   the race of two on; Cid on a line of his own beside it');
await C.keyboard.press('Backspace');
await C.waitForFunction(() => __game.drag().phase !== 'line', null, { timeout: 10000 });
if (shots) await A.screenshot({ path: `${shots}/challenge-ready.png` });

// ---- 3) Bob leaves in GET READY, Ann never launches (this machine draws a few frames a second with three browsers open:
// a timed run here takes minutes and its launch is late, tools/drag-test.mjs drives one): no winner on either page
await B.keyboard.press('Backspace');
await bigIs(A, /NO WINNER/, 90000);
await bigIs(B, /NO WINNER/, 90000);
console.log('3) Bob left in GET READY, Ann did not start: Ann sees', await big(A), '| Bob sees', await big(B));
// (a click away from the result banner puts it away, Martin 2 Dec; the slip as it was)
assert.match(await big(A), /NEW OPPONENT/);
// (a thumbs up for Bob after his name on the outcome, Martin 4 Dec 2026: it reaches Bob, and Ann's thumb goes faint)
const kuBob = await B.evaluate(() => __game.mp().myKudos.kn);
await A.evaluate(() => document.querySelector('#dragwin .vs [data-re="ku"]').click());
await B.waitForFunction((n) => __game.mp().myKudos.kn > n, kuBob, { timeout: 20000 });
assert.ok(await A.evaluate(() => document.querySelector('#dragwin .vs [data-re="ku"]').classList.contains('wait')), 'Ann\'s thumb faint after it went');
assert.ok(!(await A.evaluate(() => document.querySelector('#dragwin').classList.contains('hidden'))), 'the outcome stays up after the thumb');
console.log('   Ann\'s thumbs up on the outcome reached Bob');
await A.mouse.click(60, 500);
await A.waitForFunction(() => document.querySelector('#dragwin').classList.contains('hidden'), null, { timeout: 10000 });
console.log('   a click away from the banner put it away');

// ---- 3a) Martin 2 Dec: Ann BACK TO THE LINE (R: her lane again), Bob REMATCH (the other lane than his: hers too). They
// stood in the same lane in two pairs; now Bob is moved across and the two race
await A.keyboard.press('r');
await onLine(A);
const annR = await A.evaluate(() => __game.drag().lane);
await B.keyboard.press('Enter');                  // (Enter is REMATCH on the outcome card, Martin 8 Dec 2026)
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 300000, polling: 200 })))
  .catch(async (e) => { await dump(); throw e; });
assert.equal(await B.evaluate(() => __game.drag().lane), 1 - annR, 'Bob in the other lane');
assert.equal(await A.evaluate(() => __game.drag().duel.name), 'Bob');
console.log(`3a) Ann BACK TO THE LINE (lane ${annR}), Bob REMATCH with Enter: Bob moved to lane ${1 - annR}, the race on`);
await B.keyboard.press('Backspace');
await bigIs(A, /NO WINNER/, 90000);
await A.waitForTimeout(4200);

// ---- 3b) Ann asks for a rematch, Bob does not press ACCEPT but the DRAG STRIP button: his kept lane all the same, the race
await A.evaluate(() => document.querySelector('#dragwin [data-re="ask"]').click());
await onLine(A);
await bigIs(B, /WANTS A REMATCH/);
await A.waitForFunction((b) => { const d = __game.drag(); return d.lanes[1 - d.lane]?.id === b && d.lanes[1 - d.lane].w; }, ib, { timeout: 10000 });
const annLane = await A.evaluate(() => __game.drag().lane);
await B.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 300000, polling: 200 })));
assert.equal(await B.evaluate(() => __game.drag().lane), 1 - annLane, 'Bob in the lane kept for him');
console.log(`3b) rematch taken with the DRAG STRIP button: Bob in lane ${1 - annLane}, the race on`);
// (the photo finish's way of drawing only the two racers: everything back as it was after)
// (in one go: something of the place may be built between two questions to the page)
const [shown0, seven, shown1] = await A.evaluate(() => { const n = () => __game.scene?.children?.filter((c) => c.visible).length ?? -1; return [n(), __game.mp().only(new Set(), () => 7), n()]; });
assert.equal(seven, 7);
assert.equal(shown1, shown0, 'all shown again after');
await B.keyboard.press('Backspace');
await bigIs(A, /NO WINNER/, 90000);
await A.waitForTimeout(4200);

// ---- 4) the rematch (Enter), Bob's lane kept, his no, Cid then
await A.keyboard.press('NumpadEnter');
await onLine(A);
await bigIs(B, /WANTS A REMATCH/).catch(async (e) => { console.log('B', JSON.stringify(await B.evaluate(() => ({ p: __game.drag().phase, l: __game.drag().lanes, big: document.querySelector('#dragwin').className, t: window.__toasts })))); throw e; });
// (a rematch swaps the sides: Ann in Bob's old lane, hers kept for him)
await A.waitForFunction((b) => { const d = __game.drag(); return d.lanes[1 - d.lane]?.id === b && d.lanes[1 - d.lane].w; }, ib, { timeout: 10000 });
console.log('4) rematch asked; the lanes:', JSON.stringify(await A.evaluate(() => __game.drag().lanes)));
assert.ok(/WAITING FOR/.test(await A.evaluate(() => document.querySelector('#dragask .other').innerText)), 'Ann waits for Bob');
await B.evaluate(() => document.querySelector('#dragwin [data-re="no"]').click());
await toasted(A, /BOB SAID NO TO A REMATCH/);
await A.waitForFunction(() => { const d = __game.drag(); return !d.lanes[1 - d.lane]; }, null, { timeout: 10000 });
await C.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
await Promise.all([A, C].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 30000 })));
assert.equal(await C.evaluate(() => __game.drag().duel.name), 'Ann');
console.log('   Bob said no; Cid took the lane; Ann races Cid');
await B.evaluate(() => window.__toasts.length = 0);
await B.waitForTimeout(3200);
await challenge(B, ia);
await toasted(B, /ANN IS BUSY/);
console.log('   Bob challenging Ann during that race: she is busy');
console.log('OK: a drag race challenge from the online list: asked, said no to, said yes to from afar, raced beside another driver, a rematch said no to with the lane kept');
await browser.close();
