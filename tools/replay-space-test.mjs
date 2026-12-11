// Space while watching a replay (src/spectate.js; Martin 11 Dec 2026: "make spacebar act as pause and if replay has ended
// let it act as hitting play from the start again"). Checks, in a desktop browser, with a real record lap from the live
// site's board:
//  - Space pauses a playing replay (a still frame: its clock stands, the button shows PLAY) and Space again plays it on;
//  - the handbrake is never pulled meanwhile (the key is the replay's, not the car's);
//  - once the replay has ended and its car waits past the line, Space plays it again from the start, still watching;
//  - the KEYBOARD list in the options names it.
// Run with the dev server on 5198: node tools/replay-space-test.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const board = await (await fetch(`${LIVE}/api/board`)).json();
const TRACK = 'toomemagi', CAR = Object.keys(board.rp?.[TRACK] || {}).sort((a, b) => board.rp[TRACK][a] - board.rp[TRACK][b])[0];
if (!CAR) { console.log('FAIL no replay on the live board'); process.exit(1); }
const rpRes = await fetch(`${LIVE}/api/replay?track=${TRACK}&car=${CAR}`);
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };
console.log(`     replay: ${TRACK} ${CAR} ${rpHead['x-ms']} ms, ${rpBody.length} bytes`);

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
await ctx.route('**/api/top?**', (r) => r.fulfill({ json: {} }));
await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
const p = await ctx.newPage();
p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
await p.goto(`${base}/?off=100&q=low&trees=old&lite=1&hidden=1`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => __game.startDriving());
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().board?.rp, null, { timeout: 120000 });
await p.evaluate(() => {
  const g = __game, r = g.renderer; r.render = () => {};           // (no graphics card: nothing drawn)
  // the handbrake as the car would get it, every frame
  window.__hb = 0;
  const tick = () => { if (g.ctl?.handbrake) window.__hb++; requestAnimationFrame(tick); };
  tick();
});
const state = () => p.evaluate(() => { const o = __game.mp().replay; return o && { t: o.rp.t, dur: o.rp.ms / 1000, hold: o.rp.hold, ended: o.rp.ended, active: __game.watch().active,
  pp: document.querySelector('#watch .scrub .pp').title, now: document.querySelector('#watch .scrub .now').textContent }; });
const f1 = (v) => v.toFixed(1);

await p.evaluate(() => __game.board().show());
await p.waitForSelector(`#board [data-rp="${TRACK}|${CAR}"]`, { timeout: 30000 });
await p.click(`#board [data-rp="${TRACK}|${CAR}"]`);
await p.waitForFunction(() => document.querySelector('#watch .scrub.ready') && __game.mp().replay?.rp.run, null, { timeout: 120000 });
await p.waitForTimeout(1500);
const s0 = await state();
check('the replay plays', s0.active && s0.t > 0.3 && !s0.hold, `${f1(s0.t)} s`);

await p.keyboard.down('Space'); await p.waitForTimeout(400); await p.keyboard.up('Space');
const a = await state();
await p.waitForTimeout(1200);
const b = await state();
check('Space pauses it: a still frame', a.hold && b.hold && a.t === b.t && a.now === b.now, `${f1(a.t)} s, button ${b.pp}`);
check('paused: the button offers PLAY', b.pp === 'Play');

await p.keyboard.press('Space');
await p.waitForTimeout(1200);
const c = await state();
check('Space again plays it on from there', !c.hold && c.t > b.t + 0.5 && c.t < b.t + 3, `${f1(b.t)} -> ${f1(c.t)} s, button ${c.pp}`);

// to the end: the car waits past the line
await p.evaluate(() => { const o = __game.mp().replay; o.rp.t = o.rp.ms / 1000 - 0.3; });
await p.waitForFunction(() => __game.mp().replay?.rp.ended, null, { timeout: 20000 });
await p.waitForTimeout(800);
const d = await state();
check('the replay has ended, still watched', d.ended && d.active && Math.abs(d.t - d.dur) < 0.05, `${f1(d.t)} of ${f1(d.dur)} s`);
await p.keyboard.press('Space');
await p.waitForTimeout(1500);
const e = await state();
check('Space on an ended replay plays it from the start', e && e.active && !e.ended && !e.hold && e.t > 0.2 && e.t < 3, e ? `${f1(e.t)} s, button ${e.pp}` : 'gone');

// paused, then let run to its end: Space still starts it over
await p.keyboard.press('Space');
await p.evaluate(() => { const o = __game.mp().replay; o.rp.hold = false; o.rp.t = o.rp.ms / 1000 - 0.3; });
await p.waitForFunction(() => __game.mp().replay?.rp.ended, null, { timeout: 20000 }).catch(() => {});
await p.evaluate(() => { __game.mp().replay.rp.hold = true; });
await p.keyboard.press('Space');
await p.waitForTimeout(1200);
const f = await state();
check('Space on an ended replay left paused plays it from the start too', f && f.active && !f.ended && !f.hold && f.t > 0.2 && f.t < 3 && f.pp === 'Pause', f ? `${f1(f.t)} s, button ${f.pp}` : 'gone');

const hb = await p.evaluate(() => window.__hb);
check('the handbrake was never pulled', hb === 0, `${hb} frames`);

// out of the replay: Space is the handbrake again
await p.keyboard.press('Escape');
await p.waitForFunction(() => !__game.watch().active, null, { timeout: 10000 });
await p.keyboard.down('Space'); await p.waitForTimeout(300);
const hb2 = await p.evaluate(() => window.__hb);
await p.keyboard.up('Space');
check('back in the car, Space is the handbrake', hb2 > 0, `${hb2} frames`);

const keys = await p.evaluate(async () => (await import('/src/keylist.js')).keyListHtml({}));
check('the KEYBOARD list names Space for replays', /Space<\/kbd><\/dt><dd>a replay: pause/.test(keys));

await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
