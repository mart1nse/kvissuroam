// The arrow keys while watching a replay (src/spectate.js; Martin 13 Dec 2026: "when watching a replay, clicking left
// right keyboard buttons skips 5s back and forward"). Checks, in a desktop browser, with a real record lap from the live
// site's board:
//  - Right skips a playing replay 5 s on and Left 5 s back, and it plays on from there, still the replay (the keys do not
//    go to another player or back to the own car), the camera cut to the car there;
//  - the own car is never steered meanwhile (the keys are the replay's, not the car's);
//  - paused, the keys move the still frame by 5 s and it stays paused; Left near the start stops at 0:00.0;
//  - a key held down winds through the lap, no faster than ten skips a second, and the page starts no new work for the
//    spots on the way (no map piece, ground picture or building work): the map comes in where the winding rests;
//  - Right inside the last 5 s ends the replay (its car waits past the line), Right again changes nothing, Left from
//    the end plays its last 5 s again;
//  - the line under the buttons says what the keys do, and the KEYBOARD list in the options names them;
//  - out of the replay, the arrow keys steer the car again.
// Run with the dev server on 5198: node tools/replay-skip-test.mjs [folder for pictures]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', dir = process.argv[2] || '', LIVE = 'https://www.linnaring.com';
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
  const g = __game, r = g.renderer; r.realRender = r.render; r.render = () => {};           // (no graphics card: nothing drawn until a picture is wanted)
  // the steering as the car would get it, every frame; and, while asked, each frame's replay moment and camera
  window.__steer = 0; window.__rec = null;
  const tick = () => {
    if (g.ctl?.left || g.ctl?.right) window.__steer++;
    const o = g.mp().replay, c = g.camera.position;
    if (window.__rec && o?.pose) { const f = g.watch().focus; window.__rec.push({ t: o.rp.t, x: o.pose[0], z: o.pose[1], fx: f.x, fz: f.z, cam: Math.hypot(c.x - o.pose[0], c.z - o.pose[1]), scrub: g.watch().scrubbing }); }
    requestAnimationFrame(tick);
  };
  tick();
  // what starts while asked: building work queued, map pieces and ground pictures loading
  window.__work = null;
  const add = g.jobs.add.bind(g.jobs);
  g.jobs.add = (fn, label) => { if (window.__work) window.__work.push(label || '?'); return add(fn, label); };
  window.__loads = () => ({ sectors: [...g.world.sectors.values()].filter((s) => s.state === 'loading').length, ground: g.terrain().pending() });
});
const state = () => p.evaluate(() => { const o = __game.mp().replay, w = __game.watch(); return o && { t: o.rp.t, dur: o.rp.ms / 1000, hold: o.rp.hold, run: o.rp.run, ended: o.rp.ended, live: o.live, active: w.active, id: w.id, scrubbing: w.scrubbing,
  x: o.pose[0], z: o.pose[1], fx: w.focus.x, fz: w.focus.z, pp: document.querySelector('#watch .scrub .pp').title, now: document.querySelector('#watch .scrub .now').textContent, st: document.querySelector('#watch .who .st').textContent }; });
const shot = async (name) => { if (!dir) return; await p.evaluate(() => { const g = __game; g.renderer.realRender(g.scene, g.camera); }); await p.screenshot({ path: `${dir}/${name}.png` }); console.log(`     picture ${name}.png`); };
const f1 = (v) => v.toFixed(1);
const key = async (k) => { await p.keyboard.press(k); await p.waitForTimeout(250); return state(); };

await p.evaluate(() => __game.board().show());
await p.waitForSelector(`#board [data-rp="${TRACK}|${CAR}"]`, { timeout: 30000 });
await p.click(`#board [data-rp="${TRACK}|${CAR}"]`);
await p.waitForFunction(() => document.querySelector('#watch .scrub.ready') && __game.mp().replay?.rp.run, null, { timeout: 120000 });
// (to a moment well inside the lap, so there is room both ways)
await p.evaluate(() => { __game.mp().replay.rp.t = 20; });
await p.waitForFunction(() => __game.mp().replay?.rp.run && __game.mp().replay.rp.t > 21, null, { timeout: 120000 });
const s0 = await state();
check('the replay plays', s0.active && !s0.hold && s0.id === '~replay', `${f1(s0.t)} s of ${f1(s0.dur)}`);
const hint = await p.evaluate(() => { const h = document.querySelector('#watch .hint'), r = h.getBoundingClientRect(); return { txt: h.textContent, shown: !h.classList.contains('hidden') && r.width > 0 && r.bottom <= innerHeight }; });
check('the line under the buttons names the keys', hint.shown && /5 S BACK \/ FORWARD/.test(hint.txt) && /SPACE\s*PAUSE/.test(hint.txt), hint.txt);
await shot('skip-1280-playing');

// ---- playing: Right 5 s on, Left 5 s back
await p.evaluate(() => { window.__rec = []; });
await p.waitForTimeout(300);
const a = await key('ArrowRight');
const recA = await p.evaluate(() => { const r = window.__rec; window.__rec = null; return r; });
check('Right skips 5 s on and it plays on', a.id === '~replay' && !a.hold && a.t > s0.t + 5 && a.t < s0.t + 8, `${f1(s0.t)} -> ${f1(a.t)} s`);
{ // (the first frame at the new moment and the ones after it: the camera is at the car, not on its way there)
  const i = recA.findIndex((f, k) => k > 0 && f.t - recA[k - 1].t > 4), after = recA.slice(i, i + 6);
  check('the camera cuts to the car there', i > 0 && after.every((f) => f.cam < 25), i > 0 ? `${after.map((f) => f1(f.cam)).join(' ')} m` : 'no skip seen in the frames');
  check('one skip alone holds nothing back: the map follows the car at once', recA.every((f) => !f.scrub));
}
const b = await key('ArrowLeft');
check('Left skips 5 s back and it plays on', b.id === '~replay' && !b.hold && b.t > a.t - 5 && b.t < a.t - 2.5, `${f1(a.t)} -> ${f1(b.t)} s`);
await p.waitForTimeout(800);
const b2 = await state();
check('it runs on from there', b2.run && b2.t > b.t + 0.3, `${f1(b.t)} -> ${f1(b2.t)} s, ${b2.st}`);

// ---- paused: the still frame moves by 5 s
await p.keyboard.press('Space'); await p.waitForTimeout(300);
const c0 = await state();
const c1 = await key('ArrowRight');
check('paused, Right moves the still frame 5 s on', c1.hold && Math.abs(c1.t - c0.t - 5) < 1e-6 && c1.pp === 'Play' && c1.now !== c0.now && Math.hypot(c1.x - c0.x, c1.z - c0.z) > 5, `${c0.now} -> ${c1.now}`);
const c2 = await key('ArrowLeft'), c3 = await key('ArrowLeft');
check('paused, Left moves it 5 s back, twice', c3.hold && Math.abs(c2.t - c0.t) < 1e-6 && Math.abs(c3.t - c0.t + 5) < 1e-6, `${c1.now} -> ${c2.now} -> ${c3.now}`);
await p.waitForTimeout(1200);
const c4 = await state();
check('and it stays paused there', c4.hold && c4.t === c3.t && !c4.live && c4.id === '~replay', c4.now);
await p.evaluate(() => { __game.mp().replay.rp.t = 3.2; });
const c5 = await key('ArrowLeft');
check('Left near the start stops at the start', c5.hold && c5.t === 0 && c5.now === '0:00.0', c5.now);
await p.keyboard.press('Space'); await p.waitForTimeout(600);

// ---- a key held down: winds through the lap, the map left where it was meanwhile
await p.waitForFunction(() => __game.mp().replay?.rp.run, null, { timeout: 60000 });
await p.waitForTimeout(1500);
const w0 = await state(), l0 = await p.evaluate(() => { window.__rec = []; window.__work = []; return __loads(); });
await p.keyboard.down('ArrowRight');
// (the keyboard's own repeat, as a browser sends it: quicker than the game takes skips)
for (let k = 0; k < 60; k++) { await p.waitForTimeout(25); await p.evaluate(() => document.body.dispatchEvent(new KeyboardEvent('keydown', { code: 'ArrowRight', key: 'ArrowRight', repeat: true, bubbles: true, cancelable: true }))); }
const w1 = await state(), l1 = await p.evaluate(() => __loads());
const wind = await p.evaluate(() => { const r = { rec: window.__rec, work: window.__work }; window.__rec = null; return r; });
await p.keyboard.up('ArrowRight');
{
  const R = wind.rec, at = R.map((f, k) => (k > 0 && f.t - R[k - 1].t > 4 ? k : -1)).filter((k) => k > 0), hops = at.length, secs = 60 * 0.025;
  // (from the second skip on, the first that came close behind another: where the map is streamed in does not move)
  const from = R.slice(at[1] ?? R.length), moved = from.length ? Math.max(...from.map((f) => Math.hypot(f.fx - from[0].fx, f.fz - from[0].fz))) : -1;
  const far = from.length ? Math.hypot(from.at(-1).x - from[0].x, from.at(-1).z - from[0].z) : 0;
  check('held down, Right winds on through the lap', w1.t > w0.t + 30 && w1.id === '~replay', `${f1(w0.t)} -> ${f1(w1.t)} s in ${hops} skips`);
  check('no faster than ten skips a second', hops >= 5 && hops <= Math.ceil(secs * 10 * 1.6) + 2, `${hops} skips in about ${f1(secs)} s of key repeats`);
  check('winding: the map stays streamed in where it was', w1.scrubbing && moved === 0 && far > 100 && from.every((f) => f.scrub), `map ${f1(moved)} m on, car ${f1(far)} m on, over ${from.length} frames`);
  check('winding: no building work, map piece or ground picture starts', wind.work.length === 0 && l1.sectors <= l0.sectors && l1.ground <= l0.ground, `jobs ${wind.work.length}${wind.work.length ? ` (${[...new Set(wind.work)].slice(0, 6).join(', ')})` : ''}, map pieces loading ${l0.sectors} -> ${l1.sectors}, ground ${l0.ground} -> ${l1.ground}`);
}
await p.waitForFunction(() => !__game.watch().scrubbing, null, { timeout: 5000 }).catch(() => {});
await p.waitForFunction(() => __game.mp().replay?.rp.run, null, { timeout: 60000 }).catch(() => {});
await p.waitForTimeout(1000);
const w2 = await state();
check('at rest: the map comes in round the car and the lap plays on', !w2.scrubbing && Math.hypot(w2.fx - w2.x, w2.fz - w2.z) < 1 && (w2.ended || (w2.run && w2.t > w1.t)), `${f1(w1.t)} -> ${f1(w2.t)} s, ${w2.st}`);
await shot('skip-1280-after-wind');

// ---- the end: Right inside the last 5 s ends it, Left from there plays the last 5 s again
await p.evaluate(() => { const o = __game.mp().replay; o.rp.ended = 0; o.rp.t = o.rp.ms / 1000 - 3; });
await p.waitForTimeout(300);
await p.keyboard.press('ArrowRight');
await p.waitForFunction(() => __game.mp().replay?.rp.ended, null, { timeout: 10000 }).catch(() => {});
const e0 = await state();
check('Right inside the last 5 s ends the replay, still watched', e0 && !!e0.ended && e0.active && Math.abs(e0.t - e0.dur) < 0.05, e0 ? `${f1(e0.t)} of ${f1(e0.dur)} s` : 'gone');
const e1 = await key('ArrowRight');
check('Right at the end changes nothing', e1 && e1.ended === e0.ended && e1.t === e0.t && e1.active);
const e2 = await key('ArrowLeft');
check('Left from the end plays the last 5 s again', e2 && !e2.ended && !e2.hold && e2.active && e2.t > e2.dur - 5 && e2.t < e2.dur - 2.5, e2 ? `${f1(e2.t)} of ${f1(e2.dur)} s` : 'gone');

const steer = await p.evaluate(() => window.__steer);
check('the own car was never steered', steer === 0, `${steer} frames`);

// ---- out of the replay: the arrow keys steer the car again
await p.keyboard.press('Escape');
await p.waitForFunction(() => !__game.watch().active, null, { timeout: 10000 });
await p.keyboard.down('ArrowLeft'); await p.waitForTimeout(300);
const steer2 = await p.evaluate(() => window.__steer);
await p.keyboard.up('ArrowLeft');
check('back in the car, the arrow keys steer', steer2 > 0, `${steer2} frames`);

const keys = await p.evaluate(async () => (await import('/src/keylist.js')).keyListHtml({}));
check('the KEYBOARD list names the arrow keys for replays', /<kbd>←<\/kbd><kbd>→<\/kbd><\/dt><dd>a replay: 5 s back \/ forward/.test(keys));

await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
