// GRAPHICS HIGH picked by hand has the whole look on a computer found slow before, its button in OPTIONS loads it at the same spot, and HIGH that did badly opens on AUTO
// (src/highword.js; Martin, 30 Dec 2026). A dev server, some two minutes a part.
//   node tools/high-page-test.mjs [only=high|auto] [port=5198] [city=helsinki] [shots=<dir>]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const city = arg.city || 'helsinki', base = `http://localhost:${arg.port || 5198}/?city=${city}&realplain=1&nointro&drive`;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const is = (what, got, want) => { const ok = JSON.stringify(got) === JSON.stringify(want); if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${JSON.stringify(got)}${ok ? '' : ` (wanted ${JSON.stringify(want)})`}`); };
const up = (p) => p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 170000 });
const see = (p) => p.evaluate(async () => {
  const c = await import('/src/city.js');
  return { plain: c.PLAIN_WHY, sky: !!c.NEW_SKY, mode: __game.gfx?.mode ?? localStorage.getItem('kvissuroam.gfx'), kept: localStorage.getItem('kvissuroam.gfx') };
});
const page = async (name, store, f) => {
  if (arg.only && arg.only !== name) return;
  const ctx = await b.newContext({ viewport: { width: 640, height: 360 } }), p = await ctx.newPage(), errs = [];
  await ctx.addInitScript((s) => { if (!sessionStorage.getItem('put')) { sessionStorage.setItem('put', '1'); for (const k in s) localStorage.setItem(k, s[k]); } }, store);
  // (a graphics card to the game: its button is not for a machine that draws in software)
  await ctx.addInitScript(() => {
    for (const C of [HTMLCanvasElement, window.OffscreenCanvas]) { const g = C.prototype.getContext; C.prototype.getContext = function (k, o) { return g.call(this, k, o?.failIfMajorPerformanceCaveat ? { ...o, failIfMajorPerformanceCaveat: false } : o); }; }
    const g = WebGL2RenderingContext.prototype.getParameter;
    WebGL2RenderingContext.prototype.getParameter = function (k) { return k === 0x9246 ? 'ANGLE (NVIDIA, NVIDIA GeForce GTX 1060, D3D11)' : g.call(this, k); };
    window.toasts = []; addEventListener('DOMContentLoaded', () => new MutationObserver(() => { const m = /[A-Z ]+ LAST TIME · GRAPHICS ARE ON AUTO/.exec(document.querySelector('#toast')?.textContent || ''); if (m) window.toasts.push(m[0]); }).observe(document.body, { subtree: true, childList: true, characterData: true }));
  });
  p.on('pageerror', (e) => errs.push(e.message));
  try { await p.goto(base, { timeout: 120000 }); await up(p); await f(p); } catch (e) { errs.push(e.message.split('\n')[0]); }
  is('no errors', errs, []);
  await ctx.close();
};
const slow = { 'kvissuroam.xlow': '1' };
await Promise.all([
  page('high', { ...slow, 'kvissuroam.gfx': 'high' }, async (p) => {
    const s = await see(p);
    is('HIGH on a computer once slow', [s.plain, s.sky, s.kept], ['', true, 'high']);
    is('no button there', await p.evaluate(() => document.querySelector('#opt-whole').classList.contains('hidden')), true);
    if (arg.shots) { await p.waitForTimeout(20000); await p.screenshot({ path: `${arg.shots}/high.png`, timeout: 90000 }); }
  }),
  page('auto', { ...slow, 'kvissuroam.gfx': 'high', 'kvissuroam.highBad': 'slow' }, async (p) => {
    const s = await see(p);
    is('HIGH that ran slowly opens on AUTO', [s.plain, s.kept], ['slow last time', 'auto']);
    is('and says so', await p.waitForFunction(() => toasts.length > 0, null, { timeout: 60000 }).then(() => true, () => false), true);
    // picked again in the options: the button, and the full look at the same spot
    await p.evaluate(() => { __game.car.x += 25; document.querySelector('[data-gfx="high"]').click(); });
    const w = await p.evaluate(() => ({ kept: localStorage.getItem('kvissuroam.gfx'), x: __game.car.x, z: __game.car.z }));
    is('HIGH picked again', w.kept, 'high');
    const shown = await p.waitForFunction(() => !document.querySelector('#opt-whole').classList.contains('hidden'), null, { timeout: 20000 }).then(() => true, () => false);
    is('the button', shown, true);
    await Promise.all([p.waitForNavigation({ timeout: 90000 }), p.evaluate(() => { document.querySelector('#opt-whole button').click(); })]);
    await up(p);
    const n = await see(p);
    is('then the full look', [n.plain, n.sky, n.kept], ['', true, 'high']);
    const back = await p.waitForFunction((w) => !/here=/.test(location.search) && Math.hypot(__game.car.x - w.x, __game.car.z - w.z) < 6, w, { timeout: 60000 }).then(() => true, () => false);
    is('where the car stood, and the address as it was', back, true);
  }),
]);
await b.close();
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
