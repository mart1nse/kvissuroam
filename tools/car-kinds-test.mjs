// No car makes a shader program out on the road (Martin, 22 Dec 2026, his Xiaomi in a race at Ahvenisto: "Check hitches in
// ahvenisto", 933, 725 and 641 ms of "first use of 1 shader" as another player's car came near; src/cars/carkinds.js).
// A page is driving; then every car there is arrives as another player's, and is asked for see-through as in a race's
// start. None of it may make a program: they are all made behind the first loading bar.
//   node tools/car-kinds-test.mjs [port=5198] [only=phone|computer|tallinn] [json=1]          (dev server; about a minute)
// A part of the perf check too (tools/perf-budget.cjs).
import { createRequire } from 'module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return i < 0 ? [a, ''] : [a.slice(0, i), a.slice(i + 1)]; }));
const PAGES = [['phone', 'fin=1&city=hameenlinna', true], ['computer', 'fin=1&city=hameenlinna&aatest', false], ['tallinn', 'city=tallinn', true]].filter(([n]) => !arg.only || arg.only === n);
let bad = 0;
const sum = { cars: 0, made: 0, who: [] };
const T0 = Date.now();
const page = async ([name, q, phone]) => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  try {
    const ctx = await b.newContext(phone ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: 1000, height: 560 } });
    const p = await ctx.newPage(), errs = [];
    p.on('pageerror', (e) => errs.push(e.message));
    if (arg.v !== undefined) p.on('console', (m) => m.text().startsWith('car ') && console.log(name, m.text(), Math.round((Date.now() - T0) / 1000)));
    // (nothing is drawn: only the programs are looked at)
    await p.addInitScript(() => { performance.setResourceTimingBufferSize(5000); localStorage.setItem('kvissuroam.car', 'w201'); const G = WebGL2RenderingContext.prototype; for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {}; });
    await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&${q}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    // (the start is over when the page has made no program for five seconds)
    await p.waitForFunction(() => {
      const n = __game.renderer.info.programs.length, w = window.__pn ??= { n: 0, t: performance.now() };
      if (n !== w.n) { w.n = n; w.t = performance.now(); }
      return n > 60 && performance.now() - w.t > 5000;
    }, null, { timeout: 150000, polling: 250 });
    if (arg.v !== undefined) console.log(name, 'started', Math.round((Date.now() - T0) / 1000));
    const r = await p.evaluate(async () => {
      // (the page's own copies: a dev server gives a file edited since it started another address)
      const own = (f) => import(performance.getEntriesByType('resource').find((e) => new URL(e.name).pathname === f)?.name || f);
      const M = await own('/src/cars/models/index.js'), { CARS } = await own('/src/cars/specs.js'), { CAR_KINDS, fadeKind } = await own('/src/cars/carkinds.js');
      const R = __game.renderer, wait = (ms) => new Promise((go) => setTimeout(go, ms)), out = [];
      const n0 = R.info.programs.length;
      for (const id of [...Object.keys(CARS)]) {
        const was = new Set(R.info.programs), t0 = performance.now();
        while (!M.requestCarModel(id, true) && performance.now() - t0 < 20000) await wait(30);
        const car = M.instanceCarModel(id);
        while (!car.warmed && performance.now() - t0 < 25000) await wait(30);
        await wait(150);
        const solid = R.info.programs.filter((x) => !was.has(x)).map((x) => (x.name || x.type));
        // see-through, as setFade in src/net/multiplayer.js makes it
        let clear = [];
        {
          const at = new Set(R.info.programs), g = car.group.clone(true);
          const drawn = (o) => { for (let k = o; k; k = k.parent) if (k.userData.under) return false; return true; };
          const list = []; g.traverse((o) => { if (o.isMesh && drawn(o) && o.material.transparent !== true) list.push(o); });
          for (const o of list) { const m = o.material.clone(); fadeKind(m, true); m.opacity = 0.5; o.material = m; }
          R.compile({ traverseVisible() {}, traverse: (f) => list.forEach(f) }, __game.camera, __game.scene);
          clear = R.info.programs.filter((x) => !at.has(x)).map((x) => x.name || x.type);
        }
        out.push([id, car.warmed, solid, clear]);
        console.log(`car ${id}`);
      }
      return { n0, n1: R.info.programs.length, share: CAR_KINDS.share, out };
    });
    const made = r.out.filter((x) => x[2].length || x[3].length), late = r.out.filter((x) => !x[1]).map((x) => x[0]);
    const ok = !made.length && !late.length && !errs.length && (!phone || r.share);
    if (!ok) bad++;
    sum.cars += r.out.length - late.length;
    for (const [id, , solid, clear] of made) { sum.made += solid.length + clear.length; sum.who.push(`${id} (${name})`); }
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${r.out.length} cars, programs ${r.n0} before and ${r.n1} after${r.share ? ', the see-through ones by the same programs' : phone ? '; a phone must share them with the see-through ones (CAR_KINDS.share)' : ', see-through ones too'}${late.length ? `; never ready: ${late}` : ''}${errs.length ? `; errors: ${errs.slice(0, 3)}` : ''}`);
    for (const [id, , solid, clear] of made) console.log(`       ${id} made ${[...solid, ...clear.map((x) => `${x} (see-through)`)].join(', ')}`);
  } finally { await b.close(); }
};
await Promise.all(PAGES.map(page));
if (arg.json) console.log(`JSON ${JSON.stringify(sum)}`);
process.exit(bad ? 1 : 0);
