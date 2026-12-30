// The turn-your-phone screen and the game played on its side in a frame (src/turn.js, public/turned.html).
//   node tools/turn-test.mjs [only=screen|held|button|wait] [outdir]     (needs the dev server: npx vite --port 5198; half a minute a part, side by side)
// Whether Facebook's browser on a real phone gives full screen or tells gravity this cannot say (/stats counts the visits played turned).
import { createRequire } from 'node:module';
import { launch, SAFARI, ANDROID } from './iphone-page.mjs';
import fs from 'node:fs';
const only = process.argv.find((a) => a.startsWith('only='))?.slice(5), part = (k) => !only || only === k;
const out = process.argv.slice(2).find((a) => !a.startsWith('only=')), PORT = +(process.env.PORT || 5198), WS = `http://localhost:${PORT}`;
if (out) fs.mkdirSync(out, { recursive: true });
let failed = 0;
const ok = (good, what, more = '') => { if (!good) failed++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${good || !more ? '' : ` (${more})`}`); };
const FB = `${ANDROID.replace('Pixel 9', 'SM-A546B; wv')} [FB_IAB/FB4A;FBAV/540.0.0.0;]`;
const b = await launch();
async function page({ w = 390, h = 780, ua = ANDROID, full = false, q = '' } = {}) {
  const ctx = await b.newContext({ userAgent: ua, viewport: { width: w, height: h }, screen: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { ok(false, `no error on the page: ${e.message}`); });
  await p.routeWebSocket((u) => !u.port || +u.port !== PORT, () => {});
  if (!full) await p.addInitScript(() => { Object.defineProperty(Document.prototype, 'fullscreenEnabled', { get: () => false }); });
  await p.goto(`${WS}/?q=low&trees=old&gfx=low${q}`, { waitUntil: 'domcontentloaded', timeout: 120000 });
  return { ctx, p };
}
const seen = (f) => f.evaluate(() => getComputedStyle(document.getElementById('rotate')).display !== 'none');
const lying = async (p, ms = 15000) => { try { await p.waitForFunction(() => window.__turned && document.querySelector('iframe')?.contentWindow?.innerWidth > 0, null, { timeout: ms }); return true; } catch { return false; } };
const game = (p) => p.frames().find((f) => f.parentFrame() === p.mainFrame() && !/about:/.test(f.url()));
// a phone's sense of what is down, some 60 times a second
const lean = (p, x, y, ms) => p.evaluate(async ([gx, gy, t]) => {
  const t0 = performance.now();
  while (performance.now() - t0 < t && !window.__turning) { const e = new Event('devicemotion'); e.accelerationIncludingGravity = { x: gx, y: gy, z: 1 }; dispatchEvent(e); await new Promise((r) => setTimeout(r, 40)); }
}, [x, y, ms]).catch(() => {});

// 1 the screen by itself, in two browsers and at small sizes
if (part('screen')) for (const [name, o] of [['facebook', { ua: FB }], ['chrome', {}], ['small', { ua: FB, w: 360, h: 560 }], ['tablet', { w: 800, h: 1180 }]]) {
  const { ctx, p } = await page(o);
  await p.waitForFunction(() => document.getElementById('turnbtn') && getComputedStyle(document.getElementById('rotate')).display !== 'none');
  await p.waitForTimeout(1500);
  const s = await p.evaluate(() => {
    const r = [...document.querySelectorAll('#rotate > *')].filter((e) => e.offsetParent !== null || getComputedStyle(e).display !== 'none').map((e) => e.getBoundingClientRect());
    return { fits: r.every((k) => k.top >= 0 && k.bottom <= innerHeight && k.left >= -1 && k.right <= innerWidth + 1), app: !document.getElementById('inapp').classList.contains('hidden'), text: document.querySelector('#inapp p').textContent };
  });
  ok(s.fits, `${name}: all of the screen is on the phone`, JSON.stringify(s));
  ok(s.app === (o.ua === FB) && (!s.app || /Facebook/.test(s.text)), `${name}: the way to one's own browser only inside an app`, JSON.stringify(s));
  if (out) { await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/upright-${name}.png` }); }
  await ctx.close();
}

// 2 held sideways: an upright phone stays, one on its side for a moment stays, for two seconds it goes, the right way round
if (part('held')) {
  const { ctx, p } = await page({ ua: FB });
  await p.waitForFunction(() => document.getElementById('turnbtn'));
  await p.waitForLoadState('load');
  await lean(p, 1, 9.5, 2600); await lean(p, -9.5, 0.5, 900); await lean(p, 1, 9.5, 200);
  ok(!(await lying(p, 300)), 'held upright, or on its side for a moment: the screen stays');
  await lean(p, -9.5, 0.5, 9000);
  ok(await lying(p), 'held on its side for two seconds: the game lies down by itself');
  ok(await p.evaluate(() => __turned.side) === -90, 'and to the side the phone is held');
  await lean(p, 9.5, 0.5, 2500);
  ok(await p.evaluate(() => __turned.side) === 90, 'turned over when the phone is');
  await ctx.close();
}

// 3 the button, and a drive in the frame
if (part('button')) {
  const { ctx, p } = await page({ ua: SAFARI });
  await p.waitForFunction(() => document.getElementById('turnbtn'));
  await p.tap('#turnbtn');
  ok(await lying(p), 'TURN IT FOR ME turns the picture where the browser will not');
  ok(new URL(p.url()).pathname === '/' && /q=low/.test(p.url()), 'the address is still the game\'s own', p.url());
  let f = null; for (let i = 0; i < 50 && !f; i++) { f = game(p); await p.waitForTimeout(100); }
  await f.waitForFunction(() => window.__game?.mode === 'menu' && document.getElementById('loading')?.classList.contains('hidden'), null, { timeout: 180000 });
  const s = await f.evaluate(() => ({ w: innerWidth, h: innerHeight, touch: document.body.classList.contains('touch'), zoom: document.body.style.zoom, bars: !document.getElementById('fullpill')?.classList.contains('hidden') && !!document.getElementById('fullpill') }));
  ok(s.w === 780 && s.h === 390 && s.touch && !s.zoom && !s.bars, 'the game has a phone\'s screen held sideways', JSON.stringify(s));
  ok(!(await seen(f)), 'and does not ask to be turned');
  if (out) { await f.waitForTimeout(2500); await p.screenshot({ path: `${out}/turned-garage.png` }); }
  await f.evaluate(() => { const r = __game.renderer, real = r.render.bind(r); window.__draw = 0; r.render = (...a) => { if (window.__draw > 0) { window.__draw--; real(...a); } }; __game.setCar('w201', true); __game.startDriving(); });
  await f.waitForFunction(() => __game.mode === 'drive' && !document.querySelector('#drive.going') && !document.getElementById('hud').classList.contains('hidden'), null, { timeout: 90000 });
  await f.waitForTimeout(1500);
  // a finger on GAS, where it is on the glass: the middle of the button, turned
  const at = (sel) => f.evaluate((q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
  const glass = ([x, y]) => [390 - y, x];
  const cdp = await ctx.newCDPSession(p);
  const [gx, gy] = glass(await at('.gas'));
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: gx, y: gy, id: 1 }] });
  await f.waitForTimeout(3500);
  const v = await f.evaluate(() => Math.hypot(__game.car.vx || 0, __game.car.vz || 0) || Math.abs(__game.car.speed || 0));
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  ok(v > 2, 'GAS under a finger drives the car', `${v} m/s`);
  const [ox, oy] = glass(await at('#topbar [data-act="options"]'));
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: ox, y: oy, id: 1 }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await f.waitForTimeout(400);
  ok(await f.evaluate(() => !document.getElementById('options').classList.contains('hidden')), 'a tap on OPTIONS opens them');
  if (out) { await f.evaluate(() => { document.getElementById('options').classList.add('hidden'); window.__draw = 3; }); await f.waitForFunction(() => window.__draw <= 0, null, { timeout: 30000 }).catch(() => {}); await p.screenshot({ path: `${out}/turned-drive.png` }); }
  // the screen turns by itself after all, and back
  await p.setViewportSize({ width: 780, height: 390 }); await p.waitForTimeout(600);
  const l = await p.evaluate(() => { const r = document.querySelector('iframe').getBoundingClientRect(); return { w: r.width, h: r.height, side: __turned.side }; });
  ok(l.w === 780 && l.h === 390 && l.side === 0 && await f.evaluate(() => __game.mode) === 'drive', 'the screen turns after all: the picture lies straight and the drive goes on', JSON.stringify(l));
  await p.setViewportSize({ width: 390, height: 780 }); await p.waitForTimeout(600);
  ok(await seen(f), 'upright again: asked to turn it');
  await f.evaluate(() => document.getElementById('turnbtn').click()); await p.waitForTimeout(600);
  ok(!(await seen(f)) && await f.evaluate(() => __game.mode) === 'drive', 'and the button turns the picture without a new load');
  await p.reload({ waitUntil: 'domcontentloaded' });
  ok(await lying(p), 'loaded again on an upright phone: turned at once');
  await ctx.close();
}
// 4 an iPhone held upright: nothing of the game runs until it lies on its side (a page held up by its start leaves the turned screen half done); others load on
if (part('wait')) {
  const begun = (p) => p.evaluate(() => performance.getEntriesByType('resource').some((r) => /\/src\/main\.js|\/assets\/main-/.test(r.name)) || !!window.__game);
  const iphone = async () => {
    const { ctx, p } = await page({ ua: SAFARI.replace('Version/26.0', 'CriOS/143.0.7499.108') });
    await p.waitForFunction(() => window.__upright === true, null, { timeout: 60000 });
    await p.waitForTimeout(4000);
    ok(!(await begun(p)) && await seen(p), 'an iPhone upright: asked to turn it, the game has not begun');
    await p.setViewportSize({ width: 750, height: 340 });
    await p.waitForTimeout(250);
    ok(!(await begun(p)), 'nor in the middle of the turn');
    await p.waitForFunction(() => window.__game?.mode === 'menu' && document.getElementById('loading')?.classList.contains('hidden'), null, { timeout: 180000 });
    ok(!(await seen(p)) && await p.evaluate(() => !window.__upright && innerWidth === 750), 'on its side: the game starts and the garage opens');
    await ctx.close();
  };
  const stuck = async () => {
    const { ctx, p } = await page({ ua: SAFARI });
    await p.waitForFunction(() => window.__upright === true, null, { timeout: 60000 });
    await p.evaluate(() => { Object.defineProperty(window, 'orientation', { value: 90, configurable: true }); });
    ok(await p.waitForFunction(() => window.__upright === false, null, { timeout: 6000 }).then(() => true, () => false), 'a page that keeps its upright layout on a phone on its side starts all the same');
    await ctx.close();
  };
  const android = async () => {
    const { ctx, p } = await page();
    ok(await p.waitForFunction(() => !!window.__game, null, { timeout: 120000 }).then(() => true, () => false) && await seen(p), 'an Android phone upright loads behind the screen as before');
    await ctx.close();
  };
  await Promise.all([iphone(), stuck(), android()]);
}
await b.close();
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
