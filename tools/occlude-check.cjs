// Does src/occlude.js leave out anything that is in fact in view? Flies a lap (no physics, a faked clock as
// tools/drawn-lap.cjs), and every fourth frame draws the scene whole and asks, for each piece the frame left out as
// hidden, whether any of its pixels would have come through (an occlusion query). Prints the counts every 30 s.
//   node tools/occlude-check.cjs [q=rich=1] [step=0.6 m a frame] [n=600 s at most] [touch] [port=5198]
const { chromium, devices } = require('playwright');
const FLY = require('./freeze-fly.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
(async () => {
  const touch = process.argv.includes('touch'), q = arg('q', 'rich=1'), step = +arg('step', 0.6), n = +arg('n', 600);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true } : { viewport: { width: 960, height: 540 } });
  await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high'); });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.addInitScript(FLY);
  await p.addInitScript(() => {
    const raf = window.requestAnimationFrame.bind(window), real = performance.now.bind(performance);
    let skipped = 0, end = real(), fr = 0;
    performance.now = () => real() - skipped;
    window.__pop = { checks: 0, wrong: 0, outs: 0, names: {} , pend: [] };
    window.requestAnimationFrame = (f) => raf(() => {
      if (f.name !== 'frame') return f(performance.now());
      const gap = real() - end; if (gap > 15) skipped += gap - 15;
      f(performance.now());
      end = real();
      if (!window.__rec || ++fr % 4) return;
      try {
        const g = __game, R = g.renderer, gl = R.getContext(), scene = g.scene, cam = g.camera, P = window.__pop;
        for (const [qy, nm] of P.pend) { if (gl.getQueryParameter(qy, gl.QUERY_RESULT)) { P.wrong++; P.names[nm] = (P.names[nm] || 0) + 1; } gl.deleteQuery(qy); }
        P.pend = [];
        const outs = new Set(g.occlusion.pieces.filter((e) => e.out).map((e) => e.o));
        P.checks++; P.outs += outs.size;
        if (!outs.size) return;
        let RT = null; scene.traverse((o) => { if (o.shadow?.map) RT = o.shadow.map.constructor; });
        const rt = window.__rt ||= new RT(gl.drawingBufferWidth >> 1, gl.drawingBufferHeight >> 1, { depthBuffer: true });
        const sm = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false;
        R.setRenderTarget(rt); R.render(scene, cam);
        const mats = new Set(); for (const o of outs) for (const m of [o.material].flat()) mats.add(m);
        const rb = R.renderBufferDirect;
        const boxesOf = new Set([...outs].map((o) => (o.userData.occ || o.userData.occOf?.userData.occ)?.box).filter(Boolean)); const hideOthers = []; scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && o.visible && !outs.has(o) && !boxesOf.has(o)) { hideOthers.push(o); o.visible = false; } }); for (const bx of boxesOf) { bx.visible = true; mats.add(bx.material); }
        const keep = [...mats].map((m) => [m, m.colorWrite, m.depthWrite, m.depthFunc, m.polygonOffset, m.polygonOffsetFactor, m.polygonOffsetUnits]);
        for (const m of mats) { m.colorWrite = false; m.depthWrite = false; m.depthFunc = 3; }
        R.renderBufferDirect = function (c, s, geo, mat, obj, grp) { const qy = gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED, qy); try { return rb.call(this, c, s, geo, mat, obj, grp); } finally { gl.endQuery(gl.ANY_SAMPLES_PASSED); const e = obj.userData.occ || obj.userData.occOf?.userData.occ || { bb: new (obj.geometry.boundingBox?.constructor || Object)(), resF: 0, zeros: 0 }, isBox = mat.name === 'occlusion box', d = Math.round(Math.hypot(e.bb.getCenter(new obj.position.constructor()).x - cam.position.x, 0, 0)); const ch = []; for (let t = obj.parent; t && t !== scene && ch.length < 4; t = t.parent) ch.push(t.name || t.type); const cc = e.bb.getCenter(new obj.position.constructor()); P.pend.push([qy, `${isBox ? 'BOX ' : ''}${ch.join('<')} @${Math.round(cc.x)},${Math.round(cc.z)} ${obj.userData.sharpGround ? 'ground tile' : obj.name || obj.type} ${mat.type} ${Math.round((geo.index ? geo.index.count : geo.attributes.position.count) / 3)}t h${Math.round(e.bb.max.y - e.bb.min.y)} dist${Math.round(e.bb.distanceToPoint(cam.position))} age${__game.occlusion.at - e.resF} z${e.zeros}`]); } };
        const ac = R.autoClear, bg = scene.background; R.autoClear = false; scene.background = null;
        try { R.render(scene, cam); } finally {
          R.autoClear = ac; scene.background = bg; R.renderBufferDirect = rb; R.setRenderTarget(null); R.shadowMap.autoUpdate = sm;
          for (const o of hideOthers) o.visible = true;
          for (const [m, cw, dw, df, po, pf, pu] of keep) { m.colorWrite = cw; m.depthWrite = dw; m.depthFunc = df; m.polygonOffset = po; m.polygonOffsetFactor = pf; m.polygonOffsetUnits = pu; }
        }
      } catch (e) { console.log('CHK', e.message); }
    });
  });
  p.on('console', (m) => { if (/CHK/.test(m.text())) console.log(m.text()); });
  await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?nointro&${q}`, { timeout: 300000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 300000 });
  const pts = await p.evaluate(() => __game.race().track.P.map((q) => [q[0], q[1]]));
  await p.evaluate(async (r) => { const g = __game; g.startDriving(); await g.world.loadAround(r[0], r[1], 260); g.place({ x: r[0], z: r[1], yaw: 0 }); }, pts[0]);
  await p.waitForTimeout(20000);
  await p.evaluate(([pts, step]) => { window.__rec = true; __fly(pts.concat([pts[0], pts[1]]), step); }, [pts, step]);
  const t0 = Date.now();
  while (Date.now() - t0 < n * 1000) { await p.waitForTimeout(30000); const s = await p.evaluate(() => ({ ...__pop, self: __game.occlusion.stats, pend: undefined, dist: __flyStat.dist, done: __flyStat.done })); console.log(JSON.stringify(s)); if (s.done) break; }
  await b.close();
})();
