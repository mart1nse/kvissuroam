// Pirita lap forests: how many leafy trees the close-tree pools hold, what a frame draws, and how long a frame takes
// to draw (software drawing: only for before/after on the same machine).   node tools/tree-depth-probe.cjs [phone=1] [pts=..]
const { chromium } = require('playwright');
const arg = Object.fromEntries(process.argv.slice(2).filter((a) => a.includes('=')).map((a) => [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)]));
const PHONE = arg.phone === '1';
(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--js-flags=--expose-gc'] });
  const ctx = await browser.newContext(PHONE ? { viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 } : { viewport: { width: 1366, height: 700 } });
  await ctx.addInitScript(() => {
    localStorage.setItem('kvissuroam.car', 'm3');
    const gc = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (t, o) { if (o && o.failIfMajorPerformanceCaveat) o = { ...o, failIfMajorPerformanceCaveat: false }; return gc.call(this, t, o); };
    const G = WebGL2RenderingContext.prototype, gp = G.getParameter;
    G.getParameter = function (k) { return k === 0x9246 ? 'ANGLE (Apple, ANGLE Metal Renderer: Apple M3 Pro, Unspecified Version)' : gp.call(this, k); };
  });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('pageerror', e.message));
  await p.goto(`http://localhost:${arg.port || 5198}/?tln=1&city=tallinn${arg.q ? '&' + arg.q : ''}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForTimeout(4000);
  const P = await p.evaluate(() => __game.race().track.P.map((q) => [q[0], q[1]]));
  const pts = arg.pts ? arg.pts.split(',').map(Number) : [300, 520, 800, 1200, 1600, 1950, 2300, 2600];
  const res = [];
  for (const i of pts) {
    const j = Math.min(i + 4, P.length - 1);
    const [x, z] = P[i], yaw = Math.atan2(P[j][0] - x, -(P[j][1] - z));
    await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
    let same = 0, last = '';
    for (let k = 0; k < 30 && same < 3; k++) {
      await p.waitForTimeout(1500);
      const st = await p.evaluate(() => [__game.jobs.pending, __game.renderer.info.render.calls].join('|'));
      same = st === last ? same + 1 : 0; last = st;
    }
    const r = await p.evaluate(async () => {
      const geos = new Map();
      __game.scene.traverse((o) => { if (o.isInstancedMesh && /^tree:1:/.test(o.material.customProgramCacheKey?.() || '')) geos.set(o.geometry, o.material.customProgramCacheKey()); });
      let leafy = 0, leafyTris = 0, flat = 0;
      const per = {};
      __game.scene.traverse((o) => {
        if (!o.isInstancedMesh || !o.visible) return;
        if (geos.has(o.geometry)) { leafy += o.count; leafyTris += o.count * o.geometry.index.count / 3; per[geos.get(o.geometry)] = (per[geos.get(o.geometry)] || 0) + o.count; }
        else if (o.geometry.attributes.lie) flat += o.count;
      });
      const R = __game.renderer, gl = R.getContext();
      // frames: the game draws on its own; time a few of our own draws of the same view
      const t = [];
      for (let k = 0; k < 6; k++) { const t0 = performance.now(); R.render(__game.scene, __game.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); t.push(performance.now() - t0); }
      t.sort((a, b) => a - b);
      const i = R.info;
      R.render(__game.scene, __game.camera);
      const tiers = [0, 0, 0, 0];
      __game.world.treesNear(__game.camera.position.x, __game.camera.position.z, 300, (s, i) => { if (s.treeTier) tiers[s.treeTier[i]]++; });
      return { tiers, leafy, per, leafyKTris: Math.round(leafyTris / 1000), flat, calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), drawMs: Math.round(t[2]), lvl: __game.gfx.level, mem: Math.round(performance.memory.usedJSHeapSize / 1e6), geoms: i.memory.geometries };
    });
    r.pt = i;
    res.push(r);
    console.log(JSON.stringify(r));
  }
  if (arg.shots) {
    for (const i of arg.shots.split(',').map(Number)) {
      const j = Math.min(i + 4, P.length - 1);
      const [x, z] = P[i], yaw = Math.atan2(P[j][0] - x, -(P[j][1] - z));
      await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
      await p.waitForTimeout(12000);
      await p.screenshot({ path: `${arg.shots_dir || '.'}/pt${i}${arg.tag ? '-' + arg.tag : ''}.png` });
    }
  }
  await browser.close();
})();
