// What each long freeze was, on /stats (src/stats.js `frw`, worker/stats.js, public/stats.html; Martin, 23 Dec 2026, of the
// optimizations to pick from: "2", name the cause of each long freeze). Rapla's page stands still on purpose, once in a job of
// the work queue and once in a timer of the page's own right after the car was put across the map; the bundle it sends goes
// through the server's own counting, and /stats is drawn from the day's totals.
//   node tools/freeze-names-test.mjs [base=http://localhost:5198] [out=folder]      (dev server; a minute)
import { createRequire, register } from 'node:module';
import { mkdirSync } from 'node:fs';

register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject {}', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { addBundle } = await import('../worker/stats.js');
const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules'] }));
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const base = arg('base', 'http://localhost:5198'), out = arg('out', '');
let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const t = {};
try {
  const ctx = await b.newContext({ viewport: { width: 400, height: 225 } });
  await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.gfx', 'low'); });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const bundles = [];
  await ctx.route('**/api/stats', (r) => { if (r.request().method() === 'POST') bundles.push(JSON.parse(r.request().postData())); return r.fulfill({ json: {} }); });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => { console.log('page error', e.message); fails++; });
  await page.goto(`${base}/?city=rapla&drive&nointro&stats=1`, { timeout: 240000 });
  await page.waitForFunction(() => window.__game?.car && __game.world.pending() === 0 && __game.jobs.pending === 0, null, { timeout: 120000, polling: 300 });
  await page.waitForTimeout(6000);
  // (the page's frames are slow in software drawing: the freezes are 1.6 s and more)
  await page.evaluate(() => { __game.jobs.add(function* () { const t0 = performance.now(); while (performance.now() - t0 < 1700); yield; }, 'a made up place 12'); });
  await page.waitForTimeout(5000);
  await page.evaluate(() => { __game.place({ x: 72, z: 60, yaw: 0 }); setTimeout(function () { const t0 = performance.now(); while (performance.now() - t0 < 1700); }, 400); });
  await page.waitForTimeout(5000);
  // (a stop in the drawing right after the frame's sharpness changed, whose pictures are made anew then)
  await page.evaluate(() => {
    const { scene, look } = __game, was = scene.onAfterRender; let n = 0;
    look.scale = look.scale > 0.85 ? 0.8 : 0.95;
    scene.onAfterRender = function (...a) { was?.apply(this, a); if (n++) return; const t0 = performance.now(); while (performance.now() - t0 < 1700); scene.onAfterRender = was; };
  });
  await page.waitForTimeout(5000);
  await page.evaluate(() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); dispatchEvent(new Event('pagehide')); });
  await page.waitForTimeout(500);
  for (const q of bundles) addBundle(t, q);
  const had = Object.keys(t.rpl?.frw || {});
  console.log(had.map((k) => `     ${k}`).join('\n') || '     none');
  ok(had.some((k) => /\|building: a made up place\|/.test(k)), "the job's name is the freeze's cause");
  ok(had.some((k) => /\|page: [^|]+\|[^|]*put somewhere near/.test(k)), 'the page busy outside the frame, right after the car was put somewhere');
  ok(had.some((k) => /\|drawing: the sharpness changed\|/.test(k)), 'a stop in the drawing right after the sharpness changed');
  const u = {};
  addBundle(u, { v: 1, city: 'rapla', frw: { 'desktop|Windows|<b>x</b>||1-3s': 1, 'desktop|Windows|building: x||1-3s': 1, 'desktop|Windows|drawing: new shaders|graphics level up, new shaders|3-10s': 2 } });
  ok(Object.keys(u.rpl.frw).length === 2, 'a made up cause is not counted');
  // /stats drawn from it
  const total = { v: 1, drive: 600, frw: { ...t.rpl.frw, ...u.rpl.frw }, frz: t.rpl.frz };
  const st = await ctx.newPage();
  st.on('pageerror', (e) => { console.log('stats page error', e.message); fails++; });
  await st.setViewportSize({ width: 1100, height: 900 });
  await st.route('**/api/stats?**', (r) => r.fulfill({ json: { from: '2026-12-23', to: '2026-12-23', days: 1, heat: 250, names: {}, daily: [], total, drivers: { n: 0, top: [] } } }));
  await st.route('**/api/online**', (r) => r.fulfill({ json: { n: 0, people: [] } }));
  await st.goto(`${base}/stats.html#city=rapla`, { timeout: 60000 });
  await st.waitForSelector('.tiles', { timeout: 30000 });
  const text = await st.evaluate(() => { document.querySelectorAll('details').forEach((d) => { d.open = true; }); return document.body.innerText.toLowerCase(); });
  for (const w of ['what each long freeze was', 'building: a made up place', 'drawing: new shaders', 'graphics level up']) ok(text.includes(w), `/stats says "${w}"`);
  if (out) {
    mkdirSync(out, { recursive: true });
    await st.evaluate(() => { [...document.querySelectorAll('summary, h2, b')].find((e) => /what each long freeze was/i.test(e.textContent))?.scrollIntoView(); });
    await st.screenshot({ path: `${out}/stats-freezes.png` });
  }
} finally { await b.close(); }
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
