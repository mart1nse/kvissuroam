// The picture follows its box on the page even when the window's resize event never comes:
//   node tools/view-fit-test.mjs [port=5198]      (needs the dev server: npx vite --port 5198)
// A friend's iPhone 15 Pro Max, 29 Nov 2026: on opening, the car and the world stretched out sideways with the
// buttons right. The picture was sized as the page loaded and on `resize` only; a phone turned on its side (or laid
// out anew) that sends no usable resize left the picture drawn for the old shape and stretched over the new one.
// Here a page is opened upright as a phone, every resize and orientationchange event is swallowed before the game
// hears it, and the phone is turned: the picture's pixels and the camera must still take the new shape.
import { createRequire } from 'node:module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');

const port = +(process.argv.find((a) => a.startsWith('port='))?.slice(5) || 5198);
let failed = 0;
const check = (ok, msg) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${msg}`); if (!ok) failed++; };

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const ctx = await b.newContext({ ...devices['iPhone 14 Pro Max'], userAgent: devices['Pixel 7'].userAgent, deviceScaleFactor: 1 });
  // (that size by an Android's name: an iPhone held upright does not start the game until it is turned, src/turn.js)
  const p = await ctx.newPage();
  await p.addInitScript(() => {
    for (const ev of ['resize', 'orientationchange']) addEventListener(ev, (e) => e.stopImmediatePropagation(), true);
    if (window.visualViewport) visualViewport.addEventListener = () => {};
  });
  await p.goto(`http://localhost:${port}/`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  const read = () => p.evaluate(() => { const c = document.querySelector('#view'); return { w: c.width, h: c.height, cw: c.clientWidth, ch: c.clientHeight, aspect: __game.camera.aspect, dpr: __game.renderer.getPixelRatio() }; });
  const fits = (v) => Math.abs(v.w / v.h - v.cw / v.ch) < 0.02 && Math.abs(v.aspect - v.cw / v.ch) < 0.02;
  const up = await read();
  check(up.ch > up.cw && fits(up), `opened upright: the picture ${up.w}x${up.h} fits its box ${up.cw}x${up.ch}`);
  await p.setViewportSize({ width: 932, height: 430 });
  await p.waitForTimeout(1500);
  const side = await read();
  check(side.cw > side.ch, `turned on its side: the box is ${side.cw}x${side.ch}`);
  check(fits(side), `and with no resize event the picture is ${side.w}x${side.h} (camera ${side.aspect.toFixed(2)}, box ${(side.cw / side.ch).toFixed(2)})`);
  await p.setViewportSize({ width: 800, height: 304 });
  await p.waitForTimeout(1500);
  const bar = await read();
  check(fits(bar), `the browser's bars take some height: ${bar.w}x${bar.h} for a box of ${bar.cw}x${bar.ch}`);
} finally { await b.close(); }
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
