// Watching on a phone (Martin 2 Dec 2026: "implement watching on mobile ... from list and race results and watching
// also replays", and "the player's own world is loaded and then watching loads even more ... older iphones might start
// restarting"). A is a phone (844x390, or 800x304 with `small`), B and C drive on desktops far from A and from each other.
//  - a name in A's list beside the gas pedal: the first tap only lights it (TAP AGAIN TO WATCH), the second watches;
//  - while watching the pedals and steering are gone, the pill has tap buttons and no key hints, and fits the screen;
//  - A's phone holds one place: once the camera is on B, the map round A's own car is let go (on a desktop it stays);
//  - the arrow button goes on to C, BACK TO MY CAR returns: the car where it stood, the map back under it;
//  - the big map's list: a second tap on a name watches;
//  - a lap record's time on LAP TIMES plays its replay (a real one from the live board), slider and all.
// Needs the built game and its server: npm run build; npx wrangler dev --port 8787.
// Usage: node tools/watch-phone-test.mjs [picture dir] [small]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const dir = process.argv[2] || '', small = process.argv.includes('small');
const VP = small ? { width: 800, height: 304 } : { width: 844, height: 390 };
const P = JSON.parse(fs.readFileSync(new URL('../src/race/track.json', import.meta.url))).pts;
const LIVE = 'https://www.linnaring.com';
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
let board = null, rpHead = null, rpBody = null, CAR = null;
try {
  board = await (await fetch(`${LIVE}/api/board`)).json();
  CAR = Object.keys(board.rp?.toomemagi || {}).sort((a, b) => board.rp.toomemagi[a] - board.rp.toomemagi[b])[0];
  const r = await fetch(`${LIVE}/api/replay?track=toomemagi&car=${CAR}`);
  rpBody = Buffer.from(await r.arrayBuffer()); rpHead = { 'content-type': 'application/octet-stream', 'x-ms': r.headers.get('x-ms'), 'x-name': r.headers.get('x-name') };
} catch (e) { console.log('no live replay to play:', e.message); board = null; }
const open = async (car, name, phone) => {
  const b = await chromium.launch({ args });
  const ctx = await b.newContext(phone ? { viewport: VP, hasTouch: true, isMobile: true, deviceScaleFactor: 1 } : { viewport: { width: 960, height: 540 } });
  if (phone && board && rpBody) {
    await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
    await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
  }
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log('PAGEERR', name, e.message); process.exitCode = 1; });
  await p.addInitScript((n) => { localStorage.setItem('kvissuroam.name', n); }, name);
  await p.goto('http://localhost:8787/?q=low&trees=old');
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
  return [b, p];
};
const place = (p, i) => p.evaluate(([x, z, a, b]) => __game.place({ x, z, yaw: Math.atan2(a - x, -(b - z)) }), [P[i][0], P[i][1], P[i + 3][0], P[i + 3][1]]);
const shot = async (p, f) => {
  if (!dir) return;
  await p.evaluate(() => { const r = __game.renderer; r.render = r.realRender; });
  await p.waitForTimeout(5000);
  await p.screenshot({ path: `${dir}/${f}${small ? '-small' : ''}.png` });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
};
const state = (p) => p.evaluate(() => {
  const g = __game, w = g.watch(), c = g.car, cam = g.camera.position, vis = (s) => { const e = document.querySelector(s); return !!e && getComputedStyle(e).visibility !== 'hidden' && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0; };
  const r = document.querySelector('#watch')?.getBoundingClientRect();
  return { watching: w?.id || null, view: !!w?.view, cam: [cam.x | 0, cam.z | 0], car: [c.x | 0, c.z | 0],
    pill: !document.querySelector('#watch')?.classList.contains('hidden'), who: document.querySelector('#watch .who')?.textContent,
    pads: vis('#touch .pad.right button'), kbd: vis('#watch kbd'), steps: vis('#watch .nextp'), hint: vis('#watch .hint'),
    box: r ? [r.left | 0, r.top | 0, r.right | 0, r.bottom | 0] : null, vw: innerWidth, vh: innerHeight,
    home: g.world.ready(c.x, c.z), ready: document.querySelector('#getready')?.classList.contains('show'),
    list: [...document.querySelectorAll('#people .who li')].map((l) => `${l.className}:${l.textContent}`) };
});
const ok = (cond, what) => { console.log(cond ? 'PASS' : 'FAIL', what); if (!cond) process.exitCode = 1; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const far = (i) => { let best = 0, bd = 0; for (let k = 0; k < P.length - 4; k += 20) { const d = Math.hypot(P[k][0] - P[i][0], P[k][1] - P[i][1]); if (d > bd) { bd = d; best = k; } } return best; };

const [ba, A] = await open('w201', 'Phone', true);
const [bb, B] = await open('m3', 'Bee', false);
const [bc, C] = await open('w201', 'Cee', false);
console.log('all driving', process.uptime() | 0);
// A at home in Kvissentali (far from the lap), B and C on the lap, on opposite sides of it
await A.evaluate(() => __game.dropAt(70, 0));
const iB = 100, iC = far(iB);
await place(B, iB); await place(C, iC);
await A.waitForFunction(() => __game.mode === 'drive' && !document.querySelector('#getready')?.classList.contains('show') && __game.world.ready(__game.car.x, __game.car.z), null, { timeout: 120000 });
// (a short phone has no room for names under your line: there the big map's list is the way in)
const listed = await A.waitForFunction(() => [...document.querySelectorAll('#people .who li[data-id]')].some((l) => /Bee/.test(l.textContent)), null, { timeout: 15000 }).then(() => true, () => false);
let a; const home = (await state(A)).car;
if (listed) {

  await shot(A, 'phone-list');
  const row = (name) => A.locator('#people .who li[data-id]', { hasText: name });
  await row('Bee').tap();
  await A.waitForTimeout(700);
  a = await state(A);
  console.log(JSON.stringify(a));
  ok(!a.watching && a.list.some((l) => /arm/.test(l) && /TAP AGAIN TO WATCH/.test(l)), 'first tap on a name only lights it: TAP AGAIN TO WATCH');
  await shot(A, 'phone-armed');
  await A.waitForTimeout(4500);
  a = await state(A);
  ok(!a.watching && !a.list.some((l) => /arm/.test(l)), 'left alone, the name goes back to normal');
  await row('Bee').tap(); await A.waitForTimeout(500); await row('Bee').tap();
} else {
  console.log('no room for names beside the pedal on this screen: watching starts from the big map list');
  await A.evaluate(() => __game.openMap());
  await A.waitForSelector('#roster li', { timeout: 20000 });
  await A.locator('#roster li', { hasText: 'Bee' }).tap(); await A.waitForTimeout(600);
  await A.locator('#roster li', { hasText: 'Bee' }).tap();
}
await A.waitForFunction(() => __game.watch().view, null, { timeout: 180000 });
await A.waitForTimeout(4000);
a = await state(A);
const bpos = await B.evaluate(() => [__game.car.x | 0, __game.car.z | 0]);
console.log(JSON.stringify(a));
ok(a.watching && a.pill && dist(a.cam, bpos) < 60, `second tap watches: the camera is on Bee (${dist(a.cam, bpos).toFixed(0)} m)`);
ok(!a.pads, 'pedals and steering gone while watching');
ok(!a.kbd && !a.hint && a.steps, 'tap buttons for the other players, no key hints');
ok(a.box && a.box[0] >= 0 && a.box[2] <= a.vw && a.box[3] <= a.vh, `the pill fits the screen (${a.box})`);
ok(dist(a.car, bpos) > 1500 && !a.home, `one place held: the map round our own car, ${dist(a.car, bpos).toFixed(0)} m away, is let go`);
await shot(A, 'phone-watching');
// on to C with the arrow button
await A.locator('#watch .nextp[data-step="1"]').tap();
await A.waitForFunction((id) => __game.watch().id && __game.watch().id !== id && __game.watch().view, a.watching, { timeout: 180000 });
await A.waitForTimeout(3000);
let a2 = await state(A);
const cpos = await C.evaluate(() => [__game.car.x | 0, __game.car.z | 0]);
ok(a2.watching !== a.watching && dist(a2.cam, cpos) < 60, 'the arrow button goes on to Cee');
ok(!a2.home, 'still one place held on the way from one watched car to the next');
// back
await A.evaluate(() => { const e = document.querySelector('#getready'); window.__sawReady = false; new MutationObserver(() => { if (e.classList.contains('show')) window.__sawReady = true; }).observe(e, { attributes: true }); });
await A.locator('#watch .back').tap();
await A.waitForTimeout(1500);
a = await state(A);
ok(!a.watching && !a.pill && (await A.evaluate(() => window.__sawReady)), 'BACK TO MY CAR: GETTING READY while the map comes back');
await A.waitForFunction(() => !document.querySelector('#getready')?.classList.contains('show'), null, { timeout: 120000 });
a = await state(A);
ok(a.home && a.pads && dist(a.car, home) < 3, 'our car where it stood, the map under it, the pedals back');
// the big map's list
await A.evaluate(() => __game.openMap?.());
if (!(await A.locator('#roster li', { hasText: 'Bee' }).count())) await A.locator('#minimap').tap();
await A.waitForSelector('#roster li', { timeout: 20000 });
await A.locator('#roster li', { hasText: 'Bee' }).tap(); await A.waitForTimeout(600);
ok(/TAP AGAIN TO WATCH/.test(await A.locator('#roster').textContent()), 'big map list: TAP AGAIN TO WATCH');
await shot(A, 'phone-roster');
await A.locator('#roster li', { hasText: 'Bee' }).tap();
await A.waitForFunction(() => __game.watch().view, null, { timeout: 180000 });
ok(true, 'big map list: the second tap watches');
await A.locator('#watch .back').tap();
await A.waitForFunction(() => !document.querySelector('#getready')?.classList.contains('show') && !__game.watch().active, null, { timeout: 120000 });
// a record's replay from LAP TIMES
if (board && rpBody) {
  await A.evaluate(([t, c]) => __game.watchReplay(t, c), ['toomemagi', CAR]);
  await A.waitForFunction(() => __game.watch().view && /REPLAY/.test(document.querySelector('#watch .who')?.textContent || ''), null, { timeout: 180000 });
  await A.waitForTimeout(4000);
  a = await state(A);
  console.log(JSON.stringify(a));
  ok(a.watching === '~replay' && !a.steps && !a.pads, 'a lap record replay plays on the phone, without the arrow buttons');
  ok(a.box && a.box[0] >= 0 && a.box[2] <= a.vw && a.box[3] <= a.vh, `the pill with its slider fits the screen (${a.box})`);
  await shot(A, 'phone-replay');
  await A.locator('#watch .back').tap();
}
await Promise.all([ba.close(), bb.close(), bc.close()]);
console.log(process.exitCode ? 'FAILED' : 'ALL PASS');
