// Malmi's best drag times on LAP TIMES (Martin, 26 Dec 2026: "actually add then to the lap times part the malmi drag too"), one server:
//  1) LAP TIMES opened on the runway is on MALMI DRAG, empty, beside HELSINKI THUNDER;
//  2) a clean run on a computer and one on a phone (800x304) are the record, BEST TODAY and YOUR BEST, both over an eighth of a mile and
//     counted; the table is inside the phone's screen; the record's ▶ plays the run;
//  3) a page whose address changes how the car drives (&opplock=) races as ever and its time goes on no board;
//  4) Hämeenlinna's page shows them under HELSINKI, and this browser's own best with them; a Tartu page without ?fin=1 names neither
//     Helsinki nor Malmi anywhere on the board, and its own ÜLENURME tab is the quarter mile's.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node --import ./tools/draw-nothing.mjs tools/drag-board-test.mjs [url] [shots=dir]     (two minutes)
import { createRequire } from 'module';
import assert from 'node:assert/strict';
import { MALMI } from '../src/race/dragrules.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const t0 = Date.now(), ok = (s) => console.log(`  ok ${s} · ${((Date.now() - t0) / 1000).toFixed(0)} s`);

const context = async (name, phone) => {
  const ctx = await browser.newContext(phone ? { viewport: { width: 800, height: 304 }, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  return ctx;
};
async function open(ctx, q, drive = null) {
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log(q, 'PAGEERR', e.message); process.exitCode = 1; });
  await p.goto(`${base}?q=low&${q}`);
  if (!drive) { await p.waitForFunction(() => window.__game?.mode === 'menu' && __game.mp?.()?.online, null, { timeout: 120000, polling: 250 }); return p; }
  await p.waitForFunction(() => window.__game?.mode === 'menu' && __game.startDriving && document.querySelector('#loading').classList.contains('hidden'), null, { timeout: 120000, polling: 250 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, drive);
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 120000, polling: 250 });
  return p;
}
const board = (p) => p.evaluate(() => document.querySelector('#board').innerText.replace(/\s+/g, ' '));
const show = async (p) => { await p.evaluate(() => { if (document.querySelector('#board').classList.contains('hidden')) for (const t of ['keydown', 'keyup']) window.dispatchEvent(new KeyboardEvent(t, { key: 'l', code: 'KeyL', bubbles: true })); }); await p.waitForTimeout(600); };
const hide = (p) => p.evaluate(() => document.querySelector('#board [data-board="close"]')?.click());
const YAW = Math.atan2(MALMI.u[0], -MALMI.u[1]);
// a practice run at Malmi: full throttle, a gear as the revs ask for it
async function run(p) {
  await p.evaluate(() => __game.drag().goLine(__game.car, true));
  await p.waitForFunction(() => __game.drag().choosing && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 60000, polling: 250 });
  await p.waitForTimeout(500);
  await p.evaluate(() => document.querySelector('#dragask .three [data-drag="solo"]').click());
  // (set down up to 2 degrees askew: turned straight down the lane first)
  await p.evaluate((yaw) => { __game.car.yaw = yaw; }, YAW);
  await p.keyboard.down('ArrowUp');
  await p.waitForFunction(() => __game.drag().phase === 'tree' && performance.now() >= __game.drag().go + 50, null, { timeout: 60000, polling: 'raf' });
  // (a gear as the revs ask for it, and a tap of the steering whenever the car leaves the straight line down its lane)
  await p.evaluate((yaw) => {
    const c = __game.car, x0 = c.x, z0 = c.z, key = (type, code) => window.dispatchEvent(new KeyboardEvent(type, { key: code === 'KeyA' ? 'a' : code, code, bubbles: true }));
    let held = '';
    const on = () => {
      const off = (c.x - x0) * Math.cos(yaw) + (c.z - z0) * Math.sin(yaw), wrong = (c.yaw - yaw) * 57.3 + off * 1.2;
      const want = __game.drag().phase === 'done' || Math.abs(wrong) < 0.35 ? '' : wrong > 0 ? 'ArrowLeft' : 'ArrowRight';
      if (want !== held) { if (held) key('keyup', held); if (want) key('keydown', want); held = want; }
      if (__game.drag().phase === 'done') return;
      if (!c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0) { key('keydown', 'KeyA'); key('keyup', 'KeyA'); }
      requestAnimationFrame(on);
    };
    requestAnimationFrame(on);
  }, YAW);
  await p.keyboard.press('a');
  await p.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 60000, polling: 100 });
  await p.keyboard.up('ArrowUp');
  const r = await p.evaluate(() => { const x = __game.drag().result; return { et: x.et, red: x.red, foul: x.foul }; });
  assert.ok(r.et > 5 && r.et < 14 && !r.red && !r.foul, `a clean run: ${JSON.stringify(r)}`);
  return r.et;
}

// 1) the empty tab, where the car stands
const cA = await context('Ann'), cB = await context('Bob', true);
const [ann, bob] = await Promise.all([open(cA, 'fin=1&city=helsinki', 'focus'), open(cB, 'fin=1&city=helsinki', 'impreza')]);
ok('both driving in Helsinki');
await ann.evaluate(() => __game.drag().goLine(__game.car, true));
await ann.waitForFunction(() => __game.drag().choosing, null, { timeout: 60000, polling: 250 });
await show(ann);
let t = await board(ann);
assert.deepEqual(await ann.evaluate(() => [...document.querySelectorAll('#board .btab[data-tab]')].map((b) => [b.innerText.trim(), b.classList.contains('on')])), [['HELSINKI THUNDER', false], ['MALMI DRAG', true]]);
assert.match(t, /0 clean eighth miles on Malmi's runway/);
await hide(ann);
ok('LAP TIMES on the runway opens on MALMI DRAG, beside HELSINKI THUNDER');

// 2) a run each
const [a, b] = await Promise.all([run(ann), run(bob)]);
await ann.waitForFunction(() => __game.mp().board?.drag?.allTime?.length === 2, null, { timeout: 30000, polling: 250 });
for (const [p, mine] of [[ann, a], [bob, b]]) {
  await show(p);
  t = await board(p);
  console.log(`     ${t.slice(-900)}`);
  assert.match(t, /2 clean eighth miles on Malmi's runway/);
  assert.match(t, /1\/8 MILE ET/);
  const best = Math.min(a, b), txt = (x) => (x).toFixed(3);
  assert.ok(new RegExp(`RECORD.{0,40}${txt(best)}`).test(t), `the record ${best} in: ${t.slice(0, 200)}`);
  assert.ok(t.includes(txt(mine)) && /YOUR LAST RUNS/.test(t) && /LATEST RUNS · EVERYONE/.test(t));
  const wide = await p.evaluate(() => { const el = document.querySelector('#board'), w = innerWidth; return [...el.querySelectorAll('td, th, h3, .btab, li')].filter((x) => { const r = x.getBoundingClientRect(); return r.width && (r.right > w + 1 || r.left < -1); }).length + (el.scrollWidth > el.clientWidth + 1 ? 100 : 0); });
  assert.equal(wide, 0, 'all of it inside the screen');
  if (shots) await p.screenshot({ path: `${shots}/${p === ann ? 'computer' : 'phone'}.png` });
}
assert.match(await board(ann), /LAST DRAG RACES/);
ok(`both runs on the board (${a.toFixed(3)} and ${b.toFixed(3)} s), on a computer and a phone`);
// (the drive itself comes after the time: the board has its button once it is there)
await bob.waitForFunction(() => { const b = document.querySelector('#board [data-rp^="drag|"]'); if (b) b.click(); return !!b; }, null, { timeout: 30000, polling: 1000 });
await bob.waitForFunction(() => !!__game.mp().remote('~replay')?.rp, null, { timeout: 30000, polling: 250 });
ok('a record plays');

// 3) a page with a switch: judged, in the history, on no board
const cC = await context('Cid'), cid = await open(cC, 'fin=1&city=helsinki&opplock=70', 'murcielago');
await run(cid);
await cid.waitForTimeout(2500);
assert.equal(await ann.evaluate(() => __game.mp().board.drag.allTime.length), 2, 'no time of a page with a switch');
assert.match(await cid.evaluate(async () => JSON.stringify(await (await fetch(`/api/draghist?city=helsinki`)).json())), /Cid/, 'in the history');
await cC.close();
ok('a page with a steering switch keeps its time to itself');

// 4) from another city, and from a page that knows no Finland
await ann.close(); await bob.close();             // (one page a browser is online)
const hml = await open(cA, 'fin=1&city=hameenlinna', 'focus');
await show(hml);
await hml.evaluate(() => document.querySelector('#board [data-bcity="helsinki"]').click());
await hml.waitForFunction(() => !!document.querySelector('#board [data-otab="drag"]'), null, { timeout: 10000, polling: 100 });
await hml.evaluate(() => document.querySelector('#board [data-otab="drag"]').click());
await hml.waitForFunction(() => /2 clean eighth miles/.test(document.querySelector('#board').innerText) && /LAST DRAG RACES/.test(document.querySelector('#board').innerText), null, { timeout: 30000, polling: 250 });
t = await board(hml);
assert.ok(t.includes(a.toFixed(3)) && /YOUR LAST RUNS/.test(t), 'your own best there too');
assert.match(t, /old airfield at Malmi/);
if (shots) await hml.screenshot({ path: `${shots}/from-hameenlinna.png` });
await hml.close();
const trt = await open(cA, 'fin=0&city=tartu', 'focus');
await show(trt);
assert.doesNotMatch(await trt.evaluate(() => document.body.innerText), /MALMI|HELSINKI/i);
await trt.evaluate(() => document.querySelector('#board [data-tab="drag"]').click());
t = await board(trt);
assert.match(t, /1\/4 MILE ET/); assert.match(t, /0 clean quarter miles at Ülenurme/); assert.doesNotMatch(t, /YOUR LAST RUNS/);
ok('Hämeenlinna shows them; a live Tartu page names no Malmi, and its own strip has its own times');
await browser.close();
