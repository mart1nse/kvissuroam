// The big map while it is dragged about (Martin 1 Dec 2026: "If i open the map, then it is fairly laggy when moving
// it around (at least in mobile)"). Opens the map on a phone-sized page with the processor slowed (cpu=4) and drags it
// round in circles for a few seconds, then pinches in and out with the mouse wheel; prints the frames' lengths (rAF
// gaps), the page's busiest moments (long tasks) and what the map's own drawing took.
// Needs the dev server: npx vite --port 5198, then node tools/map-pan-test.mjs [city=tartu|tallinn] [cpu=4] [port=5198] [shot=file.png] [q=mapunder=0]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), city = arg('city', 'tartu'), cpu = +arg('cpu', '4'), shot = arg('shot', '');
const more = process.argv.find((s) => s.startsWith('q='))?.slice(2);                    // (q=city=helsinki&mapunder=0: more of the page's address)
const stub = arg('draw3d', '1') === '0', line = arg('line', '') === '1';
const W = +arg('w', '844'), H = +arg('h', '390');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const p = await ctx.newPage();
let errs = 0;
p.on('pageerror', (e) => { errs++; console.log('page error:', e.message); });
await p.goto(`http://localhost:${port}/?q=low${city === 'tallinn' ? '&tln=1&city=tallinn' : ''}${more ? `&${more}` : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
await p.evaluate(() => __game.startDriving());
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 240000 });
await p.waitForTimeout(6000);
if (stub) await p.evaluate(() => { __game.renderer.render = () => {}; });   // (draw3d=0: the map's own cost alone, without the game's 3D drawing in software)
const cdp = await ctx.newCDPSession(p);
await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
await p.evaluate(() => __game.openMap());
await p.waitForTimeout(1500);
await p.evaluate(() => {
  window.__gaps = []; window.__long = [];
  let last = performance.now();
  const f = (t) => { window.__gaps.push(t - last); last = t; if (window.__gapsOn) requestAnimationFrame(f); };
  window.__gapsOn = true; requestAnimationFrame(f);
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__long.push(e.duration); }).observe({ type: 'longtask' });
});
// a finger: pointer events from the page's own touch (Input.dispatchTouchEvent gives pointerType touch)
const cxp = W / 2, cyp = H / 2;
const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y, id: 1 }] });
const prof = arg('prof', '') === '1';
if (prof) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 }); await cdp.send('Profiler.start'); }
const t0 = Date.now();
await touch('touchStart', cxp, cyp);
let i = 0;
while (Date.now() - t0 < 6000) {
  i++;
  // (circles, or line=1: straight across, three screens one way and back, so the painted picture runs out)
  const a = i * 0.08, r = 120;
  if (line) {          // swipes of 14 px a step from the right edge to the left one, lifted and put down again
    const x = W - 40 - ((i * 14) % (W - 80));
    if (x > W - 40 - 14) { await touch('touchEnd', 0, 0); await touch('touchStart', x, cyp); }
    await touch('touchMove', x, cyp);
  }
  else await touch('touchMove', cxp + Math.cos(a) * r - r, cyp + Math.sin(a) * r * 0.6);
  await new Promise((go) => setTimeout(go, 8));
}
await touch('touchEnd', 0, 0);
if (prof) {
  const { profile } = await cdp.send('Profiler.stop');
  const self = new Map(), dt = new Map();
  profile.samples.forEach((id, k) => dt.set(id, (dt.get(id) || 0) + (profile.timeDeltas[k] || 0)));
  for (const n of profile.nodes) {
    const c = n.callFrame, key = `${c.functionName || '(anon)'} ${c.url.split('/').pop()}:${c.lineNumber + 1}`;
    self.set(key, (self.get(key) || 0) + (dt.get(n.id) || 0) / 1000);
  }
  console.log([...self].sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, v]) => `${v.toFixed(0).padStart(7)} ms  ${k}`).join('\n'));
}
// zoom: the wheel in and out about the middle
for (let j = 0; j < 30; j++) { await p.mouse.move(cxp, cyp); await p.mouse.wheel(0, j < 15 ? -120 : 120); await new Promise((go) => setTimeout(go, 40)); }
await p.waitForTimeout(500);
const r = await p.evaluate(() => { window.__gapsOn = false; return { gaps: window.__gaps.slice(1), long: window.__long, tally: __game.bigmap().tally }; });
const g = r.gaps.sort((a, b) => a - b), q = (f) => g[Math.min(g.length - 1, Math.floor(g.length * f))];
const avg = g.reduce((s, v) => s + v, 0) / g.length;
console.log(`${city} cpu x${cpu} ${W}x${H}: ${g.length} frames, ${(1000 / avg).toFixed(1)} fps, median ${q(0.5).toFixed(1)} ms, p90 ${q(0.9).toFixed(1)}, worst ${g[g.length - 1].toFixed(0)}; over 50 ms ${g.filter((v) => v > 50).length}; long tasks ${r.long.length} (${r.long.reduce((s, v) => s + v, 0).toFixed(0)} ms in all); moves sent ${i}; tiles painted ${r.tally?.tiles} (${(r.tally?.ms / Math.max(1, r.tally?.tiles)).toFixed(1)} ms each), map frames ${r.tally?.frames}, ${(r.tally?.all / Math.max(1, r.tally?.frames)).toFixed(1)} ms a frame of which moving the tiles ${(r.tally?.blit / Math.max(1, r.tally?.frames)).toFixed(1)}; page errors ${errs}`);
if (arg('json', '') === '1') console.log('JSON ' + JSON.stringify({ city, frames: g.length, fps: +(1000 / avg).toFixed(1), worst: Math.round(g[g.length - 1]), over50: g.filter((v) => v > 50).length,
  mapMs: +(r.tally?.all / Math.max(1, r.tally?.frames)).toFixed(1), tileMs: +(r.tally?.ms / Math.max(1, r.tally?.tiles)).toFixed(1), errors: errs }));
if (shot) { await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 }); await p.waitForTimeout(800); await p.screenshot({ path: shot }); }
await browser.close();
