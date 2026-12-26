// The garage in the middle of a drag (Martin 2 Dec 2026: "started a drag, went to garage chose a different car and then
// pressed R which put me to some gravel road"), two pages on the game's own server:
//  1) Ann on the line, waiting: the garage, another car, DRIVE, R: on the line, the same lane.
//  2) Ann and Bob in a race of two, its tree on: Ann to the garage, another car, DRIVE: Bob's race judged (Ann no
//     finish), R puts Ann back on the line (this was the gravel road: the car change had put her drag off and emptied
//     the car's way back).
//  3) Ann on the line, the garage with the same car, DRIVE, then the DRAG STRIP button: on the line again.
//  4) Ann off the line, P: on the line and the practice tree running, no second P.
//  5) Ann at Toomemägi, Bob presses REMATCH: Ann asked where she is, ACCEPT, both on the lines, the race of two.
//  1b) Ann on the line, the garage, an electric car (the Rocket), DRIVE, TOOMEMÄGI: at Toomemägi and stays there (Martin
//     4 Dec 2026: the car was held on the line it had left and snapped back to the strip after every jump).
//   npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-garage-test.mjs [url]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/?drag=1&q=low&trees=old';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, car) {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 560 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  if (process.env.WSDBG) page.on('websocket', (ws) => { ws.on('framereceived', (f) => { const d = String(f.payload); if (/"op":"(ch|chno|chgo|chx|re|reno)"/.test(d)) console.log(name, '<-', d.slice(0, 200)); }); ws.on('framesent', (f) => { const d = String(f.payload); if (/"op":"(ch|chno|chok|chx|re|reno)"/.test(d)) console.log(name, '->', d.slice(0, 200)); }); });
  await page.goto(base);
  await page.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await page.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await page.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online, null, { timeout: 120000 });
  return page;
}
const onLine = (p) => p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show') && __game.drag().lanes.some((l) => l?.id === __game.mp().id && !l.w), null, { timeout: 240000, polling: 500 });
const toStrip = async (p) => { await p.evaluate(() => document.querySelector('[data-act="track-drag"]').click()); await onLine(p); };
// the garage, another car (or the same), DRIVE
async function garage(p, car) {
  await p.keyboard.press('KeyG');
  await p.waitForFunction(() => __game.mode === 'menu', null, { timeout: 10000 });
  if (car) { await p.evaluate((c) => __game.setCar(c), car); await p.waitForTimeout(1200); }
  await p.click('#drive');
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden'), null, { timeout: 20000 });
  await p.waitForFunction(() => !document.querySelector('#getready.show'), null, { timeout: 120000, polling: 500 });
}
const where = (p) => p.evaluate(() => ({ phase: __game.drag().phase, lane: __game.drag().lane, car: __game.car.spec.id, x: Math.round(__game.car.x), z: Math.round(__game.car.z), mine: __game.drag().pairs.some((q) => q.some((l) => l?.id === __game.mp().id)) }));

const A = await open('Ann', 'm3');
// ---- 1) waiting on the line
await toStrip(A);
const w0 = await where(A);
await garage(A, 'impreza');
let w = await where(A);
console.log('   after the garage:', JSON.stringify(w));
assert.equal(w.car, 'impreza');
await A.keyboard.press('KeyR');
await onLine(A);
w = await where(A);
console.log('1) waiting, garage, another car, R:', JSON.stringify(w0), '->', JSON.stringify(w));
assert.equal(w.lane, w0.lane, 'the same lane');
assert.ok(Math.hypot(w.x - w0.x, w.z - w0.z) < 3, 'on the line, not on a gravel road');

// ---- 1b) on the line, the garage, an electric car, DRIVE, TOOMEMÄGI: there, not held on the line it left
await garage(A, 'rocket');
const w6 = await where(A);
console.log('   out of the garage in the Rocket:', JSON.stringify(w6));
assert.equal(w6.phase, 'off');
await A.evaluate(() => document.querySelector('#trackpills [data-act="track-toome"]').click());
await A.waitForTimeout(3000);
const w7 = await where(A);
const away = Math.hypot(w7.x - w6.x, w7.z - w6.z);
console.log('1b) the Rocket out of the garage, TOOMEMÄGI:', JSON.stringify(w7), `${Math.round(away)} m from the strip's line`);
assert.ok(away > 1000, 'at Toomemägi, not held on the drag line');
await garage(A, 'impreza');
await toStrip(A);

// ---- 2) in a race of two, its tree on
const B = await open('Bob', 'f40');
await B.evaluate(() => document.querySelector('[data-act="track-drag"]').click());   // (opposite Ann: the race at once)
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 240000, polling: 300 })));
await garage(A, 'm3');
await B.waitForFunction(() => __game.drag().duel?.res?.dnf, null, { timeout: 60000 });
console.log('2) Ann to the garage in the race: Bob has her run as no finish');
w = await where(A);
// (since 4 Dec 2026 her lane is kept for her in the start procedure, so she comes back to a race she never started: done)
assert.ok(['off', 'done'].includes(w.phase), `the drag over after the car change (${w.phase})`);
await A.keyboard.press('KeyR');
await onLine(A);
const w2 = await where(A);
console.log('   R after:', JSON.stringify(w), '->', JSON.stringify(w2));
assert.equal(w2.car, 'm3');

// ---- 3) the same car, DRIVE, the DRAG STRIP button
await B.keyboard.press('Backspace').catch(() => {});
await garage(A, null);
await A.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
await onLine(A);
console.log('3) the garage with the same car, then the DRAG STRIP button: on the line');

// ---- 4) P off the line: straight into a practice start, no second P (Martin 2 Dec 2026)
await A.keyboard.press('Backspace');
await A.waitForFunction(() => __game.drag().phase === 'off', null, { timeout: 10000 });
await A.evaluate(() => { __game.car.x += 300; __game.car.z += 300; });
await A.waitForTimeout(500);
await A.keyboard.press('KeyP');
await A.waitForFunction(() => __game.drag().phase === 'tree' && !__game.drag().duel, null, { timeout: 120000, polling: 300 });
console.log('4) P off the line: the practice tree runs');

// ---- 5) REMATCH with the other driver off somewhere far: asked wherever they are, both on the lines on their yes
await A.evaluate(() => document.querySelector('#trackpills [data-act="track-toome"]').click());   // (Toomemägi: kilometres away)
await A.waitForFunction(() => __game.mode === 'drive' && !document.querySelector('#getready.show') && __game.drag().phase === 'off', null, { timeout: 120000, polling: 500 });
console.log('   Ann off:', JSON.stringify(await where(A)), 'Bob:', JSON.stringify(await B.evaluate(() => ({ phase: __game.drag().phase, duel: __game.drag().duelId }))));
console.log('   Bob before:', await B.evaluate(() => JSON.stringify({ ph: __game.drag().phase, pairs: __game.drag().pairs, online: __game.mp().online })));
await B.evaluate(() => __game.drag().rematch());
await B.waitForTimeout(1500);
console.log('   Bob after:', await B.evaluate(() => JSON.stringify({ ph: __game.drag().phase, lane: __game.drag().lane })));
console.log('   Bob after REMATCH:', await B.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || '')), '| Ann:', await A.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || '')));
await A.waitForTimeout(3000).then(async () => console.log('   3 s on, Bob:', await B.evaluate(() => (document.querySelector('#dragwin')?.textContent || '') + ' | ' + (document.querySelector('#toast')?.textContent || ''))));
await A.waitForFunction(() => document.querySelector('[data-re="chyes"]') && /REMATCH/.test(document.querySelector('[data-re="chyes"]').closest('div').parentElement.textContent), null, { timeout: 20000, polling: 300 });
await A.evaluate(() => document.querySelector('[data-re="chyes"]').click());
await Promise.all([A, B].map((p) => p.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 120000, polling: 300 })));
console.log('5) REMATCH with Ann away: she was asked, said yes, the race of two is on');

console.log('OK: back on the line after the garage (R, the DRAG STRIP button), P off the line, REMATCH with the other driver away, an electric car free to go');
await browser.close();
