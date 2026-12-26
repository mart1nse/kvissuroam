// Nothing asks for a shader program that is still being built (26 Dec 2026).
// The players' own figures (/stats, "What each long freeze was"): after the new look went live 10 of Rapla's 18 freezes of a second
// and more on computers read "building: warmer: first use of shader(s) physical ...", 3 to 10 s each, all on Windows, in the first
// half minute after DRIVE. There a long program takes seconds to build, and whoever asks about it before it is done waits it out.
//   node tools/first-use-test.mjs [port=5198] [q=city=rapla] [k=2] [jump=raplakirik] [glb=1000] [car=w201] [secs=10]      (dev server; about a minute)
// The page draws nothing (so frames are quick) and its programs are built by a made-up Windows: `workers` (3) at a time, 3.5 s for a
// standard material's and by its length for any other, times k (small until DRIVE, so the garage is there soon); a question about one
// that is not done, or a drawing with it, stands the page still until it is. jump: a map spot's id, jumped to on the road.
// glb: the scanned bodies come that many ms after DRIVE, as on a slow line.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return i < 0 ? [a, ''] : [a.slice(0, i), a.slice(i + 1)]; }));
const k = +(arg.k || 2), secs = +(arg.secs || 10), LONG = 250, T0 = Date.now();
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok ' : 'BAD'} ${what}`); };
try {
  const ctx = await b.newContext({ viewport: { width: 1000, height: 560 } });
  const p = await ctx.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.addInitScript(([k, workers, car]) => {
    localStorage.setItem('kvissuroam.car', car);
    const G = WebGL2RenderingContext.prototype, now = () => performance.now(), DONE = 0x91B1;
    const w = (window.__fu = { k, stops: [], free: Array(workers).fill(0), hidden: 0, looks: 0 }), text = new WeakMap(), of = new WeakMap(), made = new WeakMap();
    let cur = null;
    function wait(x) {
      const m = made.get(x), from = now();
      if (!m || from >= m.done) return;
      while (now() < m.done);
      w.stops.push({ at: from, ms: Math.round(now() - from), name: m.name, asked: Math.round(from - m.at), by: new Error().stack.split('\n').slice(3, 12).map((l) => (l.match(/at (\S+)/) || [])[1]).join(' < ') });
    }
    for (const n of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) G[n] = () => { if (cur) wait(cur); };
    const { shaderSource, attachShader, linkProgram, useProgram, getProgramParameter, getExtension } = G;
    G.shaderSource = function (s, t) { text.set(s, t); return shaderSource.call(this, s, t); };
    G.attachShader = function (x, s) { of.set(x, (of.get(x) || '') + '\n' + (text.get(s) || '')); return attachShader.call(this, x, s); };
    G.linkProgram = function (x) {
      const t = of.get(x) || '', standard = /#define (PHYSICAL|STANDARD)/.test(t), name = (t.match(/#define SHADER_NAME (\S+)/) || t.match(/#define SHADER_TYPE (.*)/) || [])[1] || '?';
      const i = w.free.indexOf(Math.min(...w.free)), at = now();
      w.free[i] = Math.max(w.free[i], at) + w.k * (standard ? 3500 : 40 + t.length / 250);
      made.set(x, { at, done: w.free[i], name: `${standard ? 'standard ' : ''}${name} ${t.length >> 10} KB` });
      return linkProgram.call(this, x);
    };
    G.useProgram = function (x) { cur = x; return useProgram.call(this, x); };
    G.getProgramParameter = function (x, q) { if (q === DONE) return !(made.get(x)?.done > now()); wait(x); return getProgramParameter.call(this, x, q); };
    for (const n of ['getActiveUniform', 'getActiveAttrib', 'getUniformLocation', 'getAttribLocation', 'getProgramInfoLog']) { const f = G[n]; G[n] = function (x, ...a) { wait(x); return f.call(this, x, ...a); }; }
    G.getExtension = function (n) { return n === 'KHR_parallel_shader_compile' ? getExtension.call(this, n) || { COMPLETION_STATUS_KHR: DONE } : getExtension.call(this, n); };
  }, [0.02, +(arg.workers || 3), arg.car || 'w201']);
  let letGo; const driven = new Promise((r) => { letGo = r; });
  if (arg.glb) await p.route(/models\/[^/]*\.glb/, async (r) => { await driven; await new Promise((f) => setTimeout(f, +arg.glb)); r.continue(); });
  await p.goto(`http://localhost:${arg.port || 5198}/?nointro&${arg.q || 'city=rapla'}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && document.querySelector('#loading')?.classList.contains('hidden'), null, { timeout: 180000, polling: 200 });
  await p.waitForTimeout(2000);
  const t1 = await p.evaluate((k) => { __fu.k = k; document.querySelector('#drive').click(); return performance.now(); }, k);
  letGo();
  await p.waitForFunction(() => !document.body.classList.contains('drivego') && document.querySelector('#menu').classList.contains('hidden'), null, { timeout: 60000, polling: 50 });
  // (our own car never has pieces missing, five looks a second: its scanned body may wait unseen only while the simple one still stands)
  const t2 = await p.evaluate(() => {
    setInterval(() => {
      const car = __game.model.group, simple = !car.children.some((o) => o.userData.under);
      let n = 0; car.traverse((o) => { if (o.isMesh && o.layers.mask === 0 && !(simple && /_glb$/.test(o.name))) n++; });
      __fu.looks++; if (n) __fu.hidden++;
    }, 200);
    return performance.now();
  });
  console.log(`${arg.q || 'city=rapla'}: the road opens ${((t2 - t1) / 1000).toFixed(1)} s after DRIVE`);
  if (arg.jump) {
    await p.waitForTimeout(2000);
    await p.evaluate((id) => { const s = __game.spots.find((q) => q.id === id); __game.dropAt(s.x, s.z, s); }, arg.jump);
    await p.waitForTimeout(500);
    await p.waitForFunction(() => !document.querySelector('#getready').classList.contains('show'), null, { timeout: 60000, polling: 50 }).then(() => say(true, 'GETTING READY ends after a jump'), () => say(false, 'GETTING READY never ends after a jump'));
  }
  await p.keyboard.down('ArrowUp');
  await p.waitForTimeout(secs * 1000);
  const r = await p.evaluate(() => ({ stops: __fu.stops, hidden: __fu.hidden, looks: __fu.looks, scan: __game.model.group.children.some((o) => /_glb$/.test(o.name) && o.visible), programs: __game.renderer.info.programs.length }));
  const long = r.stops.filter((s) => s.at >= t1 && s.ms > LONG);
  say(!long.length, `no stop of over ${LONG} ms for a program still being built since DRIVE (${r.programs} programs in all)`);
  for (const s of long) console.log(`     ${s.at < t2 ? 'behind the bar' : `on the road, ${((s.at - t2) / 1000).toFixed(1)} s in`}: ${s.ms} ms for ${s.name}, asked for ${s.asked} ms before: ${s.by}`);
  say(!r.hidden, `our own car whole at each of ${r.looks} looks${r.hidden ? `, but for ${r.hidden}` : ''}; its scanned body ${r.scan ? 'is on' : 'has not come on yet'}`);
  say(!errs.length, `page errors: ${errs.length} ${errs[0]?.slice(0, 200) || ''}`);
} finally { await b.close(); }
console.log(`${bad ? 'FAILED' : 'passed'}, ${Math.round((Date.now() - T0) / 1000)} s`);
process.exit(bad ? 1 : 0);
