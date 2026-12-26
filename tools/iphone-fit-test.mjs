// iPhone on its side, the touch HUD with a Rocket (BOOST, FLIP), the race button and the online line:
//   node tools/iphone-fit-test.mjs [outdir] [tag] [cases]     (needs the dev server: npx vite --port 5198)
// Martin's iPhone 13 in Chrome, 1 Dec 2026: opened on its side, the page was laid out 844 wide but only 750 showed,
// GAS and the top buttons cut off on the right until the phone was turned upright and back (main.js, the notch fit).
// "chrome-broken" lays the page out 844 wide and looks at the left 750 as that phone did: every button must be in
// it. On every size FLIP must not stand over the count or your line. Screenshots go to outdir.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '.', tag = process.argv[3] || 'x';
const UA_CR = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1';
const UA_SF = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1';
const cases = (process.argv[4] || 'chrome-broken,chrome-ok,safari,s800').split(',');
const SC = {
  'chrome-broken': { ua: UA_CR, vp: { width: 844, height: 334 }, screen: { width: 390, height: 844 }, show: 750 },
  'chrome-ok': { ua: UA_CR, vp: { width: 750, height: 334 }, screen: { width: 390, height: 844 } },
  'safari': { ua: UA_SF, vp: { width: 844, height: 390 }, screen: { width: 390, height: 844 } },
  'safari-bar': { ua: UA_SF, vp: { width: 844, height: 340 }, screen: { width: 390, height: 844 } },
  's800': { ua: UA_SF, vp: { width: 800, height: 304 }, screen: { width: 360, height: 800 } },
  'pro-max': { ua: UA_CR, vp: { width: 932, height: 370 }, screen: { width: 430, height: 932 }, show: 814 },
  'se': { ua: UA_SF, vp: { width: 667, height: 375 }, screen: { width: 375, height: 667 } },
};
let failed = 0;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const name of cases) {
  const s = SC[name];
  const ctx = await b.newContext({ userAgent: s.ua, viewport: s.vp, screen: s.screen, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('pageerror', e.message));
  await p.goto(`http://localhost:5198/?q=low&trees=old`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  await p.evaluate(() => { const r = __game.renderer, real = r.render.bind(r); window.__draw = 0; r.render = (...a) => { if (window.__draw > 0) { window.__draw--; real(...a); } }; });
  await p.evaluate(() => __game.setCar('rocket', true));
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 60000 });
  await p.waitForTimeout(6000);
  await p.evaluate(() => { const fake = () => { const b = document.getElementById('rbtn'), r = document.getElementById('rsub'); if (!b) return; b.className = ''; b.innerHTML = '<span>START RACE</span><span class="rtrack">TOOMEMÄGI</span>'; r.innerHTML = '<span class="res">RESULTS ›</span>○○○○○ <b>0 / 5</b> VOTES'; const c = document.querySelector('#people .count'); c.classList.remove('hidden'); c.querySelector('span').textContent = '3 ONLINE'; }; fake(); setInterval(fake, 50); });
  await p.waitForTimeout(500);
  await p.evaluate(() => { window.__draw = 2; });
  await p.waitForFunction(() => window.__draw === 0, null, { timeout: 120000 });
  const info = await p.evaluate(() => {
    const W = document.body.clientWidth, H = document.body.clientHeight;
    const vis = [...document.querySelectorAll('#hud button, #hud .pad, #topbar, #minimap, #dash, #people, #carname, #street, #racevote, #citypill, .pill, #rlist')]
      .filter((e) => e.offsetParent !== null || getComputedStyle(e).position === 'fixed')
      .map((e) => { const r = e.getBoundingClientRect(); return { id: e.id || e.className || e.tagName, l: Math.round(r.left), t: Math.round(r.top), r: Math.round(r.right), b: Math.round(r.bottom) }; })
      .filter((r) => r.r > r.l && r.b > r.t);
    const z = +getComputedStyle(document.body).zoom || 1;
    const btn = [...document.querySelectorAll('[data-ctl], #topbar button, #trackpills button')].filter((e) => e.offsetParent).map((e) => { const r = e.getBoundingClientRect(); return { id: e.dataset.ctl || e.textContent.trim().slice(0, 12), r: r.right }; });
    const f = document.querySelector('[data-ctl="flip"]')?.getBoundingClientRect();
    const hit = (e) => { if (!f || !e || !e.offsetParent) return false; const r = e.getBoundingClientRect(); return r.right > f.left && r.left < f.right && r.bottom > f.top && r.top < f.bottom; };
    return { inner: [innerWidth, innerHeight], body: [W, H], zoom: z, rightmost: Math.max(...btn.map((x) => x.r)), overFlip: ['#people .count', '#people .me'].filter((q) => hit(document.querySelector(q))) };
  });
  const show = s.show || s.vp.width;
  const ok = info.rightmost <= show + 0.5 && !info.overFlip.length;
  if (!ok) failed++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: buttons end at ${info.rightmost.toFixed(0)} of ${show} shown${info.overFlip.length ? `, FLIP over ${info.overFlip}` : ''}`);
  const clip = { x: 0, y: 0, width: s.show || s.vp.width, height: s.vp.height };
  await p.screenshot({ path: `${out}/${tag}-${name}.png`, clip, timeout: 120000 });
  await ctx.close();
}
await b.close();
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
