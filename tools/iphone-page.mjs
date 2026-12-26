// A browser page dressed as an iPhone, for the tests of the touch HUD (tap-test, iphone-fit-test, iphone-full-test).
//   const { p, touch, tap } = await iphonePage(browser, { w: 874, h: 338, big: 402, ins: [0, 62, 20, 62] });
// w, h: what the page has with the browser's bars as they are; big: the height with the bars away, which is what `vh` counts on an iPhone (the
// style sheet's vh are written over with it: Chromium's own are the page's); ins: the safe area, top right bottom left. An iPhone has no
// full screen for pages, so that is taken away too (unless full: true). The picture is not drawn but for `draw(n)`.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
export const SAFARI = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1';
export const ANDROID = 'Mozilla/5.0 (Linux; Android 16; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36';
export const launch = () => chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });

export async function iphonePage(browser, { w = 874, h = 402, big = 0, ins = null, ua = SAFARI, q = '', full = false, port = 5198 } = {}) {
  const ctx = await browser.newContext({ userAgent: ua, viewport: { width: w, height: h }, screen: { width: big || h, height: w }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('pageerror', e.message));
  await p.routeWebSocket((u) => !u.port || +u.port !== port, () => {});      // (nobody online; the dev server's own stays)
  if (big) {
    await p.route(/\/src\/style\.css/, async (r) => {
      const res = await r.fetch();
      await r.fulfill({ response: res, body: (await res.text()).replace(/(?<![\w.])(\d*\.?\d+)vh\b/g, (_, n) => `${+(n * big / 100).toFixed(3)}px`) });
    });
  }
  const cdp = await ctx.newCDPSession(p);
  const safe = () => ins && cdp.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: ins[0], right: ins[1], bottom: ins[2], left: ins[3] } });
  await safe();
  if (!full) {
    await p.addInitScript(() => {
      for (const k of ['fullscreenEnabled', 'webkitFullscreenEnabled']) Object.defineProperty(Document.prototype, k, { get: () => undefined, configurable: true });
      delete Element.prototype.requestFullscreen; delete Element.prototype.webkitRequestFullscreen;
    });
  }
  await p.goto(`http://localhost:${port}/?q=low&trees=old${q}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.mode === 'menu' && document.getElementById('loading')?.classList.contains('hidden'), null, { timeout: 180000 });
  await p.evaluate(() => { const r = __game.renderer, real = r.render.bind(r); window.__draw = 0; r.render = (...a) => { if (window.__draw > 0) { window.__draw--; real(...a); } }; });
  const send = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([x, y, id = 0]) => ({ x, y, id, radiusX: 8, radiusY: 8 })) });
  const wait = (ms) => p.waitForTimeout(ms);
  const mid = (sel) => p.evaluate((s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
  // the fingers on the glass, by number: down(1, x, y), move, up. (To the browser a "touchEnd" names the fingers that go up.)
  const on = new Map();
  const all = () => [...on].map(([id, c]) => [...c, id]);
  const touch = {
    async down(id, x, y) { on.set(id, [x, y]); await send('touchStart', all()); },
    async move(id, x, y) { on.set(id, [x, y]); await send('touchMove', all()); },
    async up(id) { const c = on.get(id); on.delete(id); await send('touchEnd', on.size ? [[...c, id]] : []); },
  };
  return {
    ctx, p, cdp, touch, wait, mid,
    async tap(sel, { id = 1, slide = [0, 0], hold = 50 } = {}) {
      const [x, y] = typeof sel === 'string' ? await mid(sel) : sel;
      await touch.down(id, x, y); await wait(hold / 2);
      if (slide[0] || slide[1]) for (let i = 1; i <= 4; i++) { await touch.move(id, x + slide[0] * i / 4, y + slide[1] * i / 4); await wait(16); }
      await wait(hold / 2); await touch.up(id); await wait(250);
    },
    async drive(car = 'lfa') {
      await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
      await p.waitForFunction(() => __game.mode === 'drive' && !document.querySelector('#drive.going') && !document.getElementById('hud').classList.contains('hidden'), null, { timeout: 90000 });
      await wait(1200);
    },
    // (a phone's garage rests on a still picture after a while and draws nothing more)
    async draw(n = 2) { await p.evaluate((k) => { window.__draw = k; }, n); await p.waitForFunction(() => window.__draw <= 0, null, { timeout: 15000 }).catch(() => {}); },
    async size(width, height) { await p.setViewportSize({ width, height }); await safe(); await wait(700); },
  };
}
