// The sun's shadow going off and on with the graphics level makes no shader program while somebody drives (22 Dec 2026).
// The players' own figures of 19 to 22 Dec (/stats): of the freezes of 1 s and more on computers half came at the two
// levels the shadow goes off and on between, in every city, most of them in Rapla: the switch gave nearly every surface
// in sight another program, about a hundred at once, out on the road (src/quality.js, `rest`).
//   node tools/shadow-rest-test.mjs [port=5198] [q=city=rapla] [touch] [cost=60]        (dev server; about a minute)
// The page draws nothing (its drawing calls are left out, so frames are quick) and its graphics process is a made-up one:
// it builds one program after another, `cost` ms each, and whatever the page asks it waits for all it was given before,
// as a browser without parallel building does (Firefox), and no frame is handed out meanwhile.
import { createRequire } from 'module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return i < 0 ? [a, ''] : [a.slice(0, i), a.slice(i + 1)]; }));
const touch = arg.touch !== undefined, cost = +(arg.cost || 60), T0 = Date.now();
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok ' : 'BAD'} ${what}`); };
try {
  const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: 1000, height: 560 } });
  const p = await ctx.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.addInitScript(() => {
    localStorage.setItem('kvissuroam.car', 'w201'); localStorage.setItem('kvissuroam.gfx', 'medium');
    const G = WebGL2RenderingContext.prototype, w = (window.__sr = { on: false, cost: 0, busy: 0, links: 0, worst: 0, frames: 0, asked: 0 });
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) G[k] = () => {};
    const link = G.linkProgram, now = () => performance.now();
    G.linkProgram = function (x) { if (w.on) { w.links++; w.busy = Math.max(w.busy, now()) + w.cost; } return link.call(this, x); };
    for (const k of ['getProgramParameter', 'getActiveUniform', 'getActiveAttrib', 'getUniformLocation', 'getAttribLocation', 'getProgramInfoLog', 'getError', 'readPixels']) {
      const f = G[k];
      G[k] = function (...a) { if (w.on) while (now() < w.busy) w.asked++; return f.apply(this, a); };
    }
    // (no parallel building)
    const ext = G.getExtension; G.getExtension = function (n) { return n === 'KHR_parallel_shader_compile' ? null : ext.call(this, n); };
    // (nor a frame while it builds)
    const raf = window.requestAnimationFrame.bind(window); let last = 0;
    window.requestAnimationFrame = (f) => raf(function wait(t) {
      if (w.on && now() < w.busy) return raf(wait);
      if (w.on) { const n = now(); if (last) w.worst = Math.max(w.worst, n - last); last = n; w.frames++; } else last = 0;
      f(t);
    });
  });
  await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&${arg.q || 'city=rapla'}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  await p.waitForFunction(() => {
    const n = __game.renderer.info.programs.length, w = window.__pn ??= { n: 0, t: performance.now() };
    if (n !== w.n) { w.n = n; w.t = performance.now(); }
    return n > 60 && performance.now() - w.t > 5000;
  }, null, { timeout: 150000, polling: 250 });
  // a change of level out on the road, and what the next `secs` brought
  const go = (mode, secs) => p.evaluate(async ([mode, secs, cost]) => {
    const w = window.__sr, G = __game, wait = (ms) => new Promise((r) => setTimeout(r, ms));
    Object.assign(w, { on: true, cost, busy: 0, links: 0, worst: 0, frames: 0 });
    await wait(300); w.worst = 0;
    G.gfx.setMode(mode);
    await wait(secs * 1000);
    w.on = false;
    return { links: w.links, worst: Math.round(w.worst), level: G.gfx.level, shadow: G.gfx.levels[G.gfx.level].shadow, enabled: G.renderer.shadowMap.enabled, rests: !!G.gfx.rests, strength: G.lights?.sun.shadow.intensity ?? null, programs: G.renderer.info.programs.length };
  }, [mode, secs, cost]);
  console.log('started', Math.round((Date.now() - T0) / 1000), 's;', await p.evaluate(() => `level ${__game.gfx.level}, shadow ${__game.renderer.shadowMap.enabled}, ${__game.renderer.info.programs.length} programs`));
  const off = await go('low', 12);
  console.log('off', JSON.stringify(off));
  say(off.links === 0, `shadow off while driving: ${off.links} programs made (0 allowed), the page's longest stop ${off.worst} ms`);
  const back = await go('medium', 6);
  console.log('on', JSON.stringify(back));
  say(back.links === 0, `shadow on again: ${back.links} programs made (0 allowed), the page's longest stop ${back.worst} ms`);
  say(errs.length === 0, `page errors: ${errs.length}${errs.length ? ` (${errs[0].slice(0, 200)})` : ''}`);
} finally { await b.close(); }
console.log(`${bad ? 'FAILED' : 'passed'}, ${Math.round((Date.now() - T0) / 1000)} s`);
process.exit(bad ? 1 : 0);
