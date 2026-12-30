// The road is shown with everything in: come over from another city's garage as a phone whose graphics process is slow over each program.
//
//   node tools/arrive-test.cjs [city=helsinki] [track=rx] [cost=180] [garage] [stuck]      (dev server on 5198 or port=; under a minute a city)
//
// Martin, 30 Dec 2026, his Xiaomi at Helsinki's Thunder start: "car was down ... with only wheels and walls were not there yet. Perhaps load a bit more
// before?" The cover went at 20 s with 332 pieces still held back by the warmer, walls and the car's own body with them, and what was built behind it had
// its programs made out on the road, 0.2 to 0.5 s each. Held here: as the cover goes nothing is held back, no program waits to be built, and our car has
// its body. `stuck`: the car's scan never comes; the road is shown all the same, 25 s and a little after the start, with the simple body.
// `garage`: come from the other city's garage, whose copy stands over the page with DRIVE as its bar, not by the city button's blur. On 30 Dec 2026 a slip in
// that way alone left every such DRIVE at LOADING for good, and only the blur's way had been tried.
// Nothing is drawn (each program takes `cost` ms, and a question about one waits for the whole row, as on such a phone).
const { chromium, devices } = require('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
(async () => {
  const stuck = process.argv.includes('stuck'), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  let bad = 0;
  const ok = (yes, text) => { console.log(yes ? 'ok  ' : 'FAIL', text); if (!yes) bad++; };
  try {
    const ctx = await b.newContext({ ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 2 }), p = await ctx.newPage();
    p.on('pageerror', (e) => ok(false, `page error: ${e.message}`));
    if (stuck) await p.route(/models\/m3[^/]*\.glb/, () => {});
    await p.addInitScript(([cost, garage]) => {
      sessionStorage.setItem('kvissuroam.ghost', JSON.stringify(garage ? { html: '<button id="drive" class="going"><i id="drivefill"></i><b>LOADING</b></button>', css: ['/none.css'], cssText: ' ', shot: 'none', at: Date.now() } : { kind: 'blur', at: Date.now() }));
      localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high');
      const G = WebGL2RenderingContext.prototype, now = performance.now.bind(performance); let busy = 0;
      for (const n of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[n] = () => {};
      const link = G.linkProgram; G.linkProgram = function (x) { busy = Math.max(busy, now()) + cost; return link.call(this, x); };
      for (const k of ['getProgramParameter', 'getActiveUniform', 'getActiveAttrib', 'getUniformLocation', 'getAttribLocation', 'getProgramInfoLog', 'getError', 'readPixels']) { const f = G[k]; G[k] = function (...a) { while (now() < busy); return f.apply(this, a); }; }
      const fs = G.fenceSync, gs = G.getSyncParameter, at = new WeakMap();
      G.fenceSync = function (...a) { const f = fs.apply(this, a); at.set(f, busy); return f; };
      G.getSyncParameter = function (f, k) { return now() < (at.get(f) || 0) ? 0x9118 : gs.call(this, f, k); };
      const ext = G.getExtension; G.getExtension = function (n) { return n === 'KHR_parallel_shader_compile' ? null : ext.call(this, n); };
      // (looked at as the cover begins to go, in the same task)
      new MutationObserver((l, o) => {
        if (!window.__game || __game.mode !== 'drive' || document.documentElement.classList.contains('ghosted')) return;
        o.disconnect();
        let body = 0; __game.model.group.traverse((m) => { if (/_glb$/.test(m.name) && m.visible && m.layers.mask) body++; });
        let simple = 0; __game.model.group.traverse((m) => { if (/_paint$/.test(m.name) && m.visible && m.layers.mask) simple++; });
        window.__open = { ms: Math.round(now()), held: __game.warmer.waiting, unbuilt: __game.warmer.unbuilt, body, simple };
      }).observe(document, { subtree: true, attributes: true, attributeFilter: ['class'] });
    }, [+arg('cost', 180), process.argv.includes('garage')]);
    const city = arg('city', 'helsinki');
    await p.goto(`http://localhost:${arg('port', 5198)}/?city=${city}${city === 'riga' ? '&riga=1' : ''}&go=1&drive=1${arg('track') ? `&track=${arg('track')}` : ''}`);
    const o = await p.waitForFunction(() => window.__open, null, { timeout: 100000 }).then((h) => h.jsonValue());
    console.log(`${city}: the road shown ${(o.ms / 1000).toFixed(1)} s after the page began`);
    ok(o.held === 0, `nothing held back from the picture (${o.held})`);
    ok(o.unbuilt === 0, `no program waiting to be built (${o.unbuilt})`);
    ok(stuck ? o.simple > 0 : o.body > 0, stuck ? 'the simple body stands where the scan never came' : 'the car has its body');
  } finally { await b.close(); }
  process.exit(bad ? 1 : 0);
})();
