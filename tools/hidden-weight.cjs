// What the frame draws that shows no pixel (Martin, 17 Dec 2026, the night's pass: "do some novel checks to make sure
// things are not loaded or bringing excessive weight if they are behind something").
//   node tools/hidden-weight.cjs [q=rich=1] [views=6] [track=] [touch] [port=5198]
// At settled views along a lap the frame's scene is drawn again with the depth it left, each piece in an occlusion query
// (no pixel came through: behind something), and again as its box (what src/occlude.js can catch), and whether its ball
// lies wholly past the haze's end. Totals by piece: ALL drawn, hidden, BOX hidden, FAR. A piece src/occlude.js watches is
// marked (watched): the game leaves it out of the frame itself when its box is hidden; these passes draw everything.
// Needs the dev server (npx vite --port 5198).
const { chromium, devices } = require('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
(async () => {
  const touch = process.argv.includes('touch'), views = +arg('views', 6), q = arg('q', 'rich=1');
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high'); });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?nointro&${q}`, { timeout: 300000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 300000 });
  await p.evaluate(() => __game.startDriving());
  const pts = await p.evaluate((t) => { const r = __game.race(); const tr = t && r.tracks ? r.tracks[t] : r.track; return tr.P.map((q) => [q[0], q[1]]); }, arg('track', ''));
  const tot = {};
  for (let i = 0; i < views; i++) {
    const k = Math.floor((i + 0.5) * pts.length / views), a = pts[k], c = pts[(k + 3) % pts.length];
    await p.evaluate(([a, c]) => { __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }); }, [a, c]);
    await p.waitForTimeout(4000);
    await p.waitForFunction(() => __game.jobs.pending === 0 && __game.world.ready(__game.car.x, __game.car.z), null, { timeout: 60000, polling: 500 }).catch(() => {});
    await p.waitForTimeout(4000);
    await p.evaluate(() => {
      const g = __game, R = g.renderer, gl = R.getContext(), scene = g.scene, cam = g.camera;
      const sm = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false;
      const rb = R.renderBufferDirect;
      const top = (o) => { let t = o, ch = []; while (t.parent && t.parent !== scene) { if (t.name && ch.length < 2) ch.push(t.name); t = t.parent; } const wt = o.userData.occ ? ' (watched)' : '', ud = o.userData.farGround ? ' FARGROUND' : o.userData.sharpGround ? ' SHARPGROUND' : ''; return (t.name ? `${t.name}/${o.name || ''}` : `#${scene.children.indexOf(t)}${ud} ${o.isInstancedMesh ? 'inst ' : ''}${(Array.isArray(o.material) ? o.material[0] : o.material)?.type || ''}`) + wt; };
      const tris = (geo, obj, grp) => { const n = grp ? grp.count : (geo.index ? geo.index.count : geo.attributes.position?.count || 0); return (Math.min(n, geo.drawRange.count) / 3) * (obj.isInstancedMesh ? obj.count : 1); };
      const items = [];
      const fogFar = scene.fog?.far || 1e9;
      // pass 1: the frame as drawn, depth kept (a target of our own: the page's canvas may have no depth)
      const W = gl.drawingBufferWidth >> 1, H = gl.drawingBufferHeight >> 1;
      const rt = window.__hidRT ||= (() => { let RT = null; scene.traverse((o) => { if (o.shadow?.map) RT = o.shadow.map.constructor; }); return new RT(W, H, { depthBuffer: true }); })();
      R.setRenderTarget(rt); R.autoClear = true;
      R.render(scene, cam);
      // pass 2: the same, no colour or depth written, each draw in a query
      const mats = new Set(); scene.traverse((o) => { for (const m of [o.material].flat()) if (m) mats.add(m); });
      const keep = [...mats].map((m) => [m, m.colorWrite, m.depthWrite, m.depthFunc, m.polygonOffset, m.polygonOffsetFactor, m.polygonOffsetUnits]);
      for (const m of mats) { m.colorWrite = false; m.depthWrite = false; m.depthFunc = 3; /* LessEqual */ const po = m.polygonOffset; m.polygonOffset = true; m.polygonOffsetFactor = (po ? m.polygonOffsetFactor : 0) - 1; m.polygonOffsetUnits = (po ? m.polygonOffsetUnits : 0) - 8; }
      const bg = scene.background; scene.background = null;
      R.renderBufferDirect = function (c, s, geo, mat, obj, grp) {
        if (c !== cam) return rb.call(this, c, s, geo, mat, obj, grp);
        const qy = gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED, qy);
        try { return rb.call(this, c, s, geo, mat, obj, grp); } finally {
          gl.endQuery(gl.ANY_SAMPLES_PASSED);
          // past the haze: the piece's ball wholly beyond the fog's end
          let far = false;
          if (geo.boundingSphere && !obj.isInstancedMesh) { const sp = geo.boundingSphere.clone().applyMatrix4(obj.matrixWorld); far = sp.center.distanceTo(cam.position) - sp.radius > fogFar; }
          // and the piece's box in the world, as a stand-in would be drawn
          let bq = null;
          try {
            const bb = obj.isInstancedMesh ? (obj.boundingBox || (obj.computeBoundingBox(), obj.boundingBox)) : (geo.boundingBox || (geo.computeBoundingBox(), geo.boundingBox));
            if (bb && isFinite(bb.min.x)) { (window.__boxes ||= []).push([bb, obj.matrixWorld]); bq = window.__boxes.length - 1; }
          } catch {}
          items.push({ bq, qy, nm: top(obj), mat: mat.name || mat.type, tris: tris(geo, obj, grp), far, tr: mat.transparent });
        }
      };
      const ac = R.autoClear; R.autoClear = false;
      try { R.render(scene, cam); } finally {
        R.autoClear = ac; R.renderBufferDirect = rb; scene.background = bg; R.shadowMap.autoUpdate = sm;
        for (const [m, cw, dw, df, po, pf, pu] of keep) { m.colorWrite = cw; m.depthWrite = dw; m.depthFunc = df; m.polygonOffset = po; m.polygonOffsetFactor = pf; m.polygonOffsetUnits = pu; }
      }
      // pass 3: each box, no writes, in a query of its own
      const Mesh = scene.children.find((o) => o.isMesh)?.constructor;
      let bm = null;
      for (const it of items) {
        if (it.bq === null) continue;
        const [bb, mw] = window.__boxes[it.bq];
        if (!window.__boxMesh) {
          let geoC = null, matC = null; scene.traverse((o) => { if (!geoC && o.isMesh && o.geometry?.type === 'BoxGeometry') geoC = o.geometry.constructor; if (!matC && o.material?.type === 'MeshBasicMaterial') matC = o.material.constructor; });
          window.__boxMesh = new Mesh(new geoC(1, 1, 1), new matC({ colorWrite: false, depthWrite: false, side: 2, fog: false }));
          window.__boxMesh.frustumCulled = false;
          window.__boxScene = new scene.constructor(); window.__boxScene.add(window.__boxMesh);
        }
        const m = window.__boxMesh;
        bb.getCenter(m.position); bb.getSize(m.scale); m.scale.addScalar(0.2); m.quaternion.identity(); m.updateMatrix();
        m.matrix.premultiply(mw); m.matrixAutoUpdate = false; m.matrixWorld.copy(m.matrix);
        const q2 = gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED, q2);
        R.autoClear = false; R.render(window.__boxScene, cam); R.autoClear = true;
        gl.endQuery(gl.ANY_SAMPLES_PASSED); it.bqy = q2;
      }
      window.__boxes = [];
      R.setRenderTarget(null);
      window.__hidItems = items;
      return 0;
    });
    await p.evaluate(() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok))));
    await p.waitForTimeout(300);
    const r = await p.evaluate(() => {
      const gl = __game.renderer.getContext(), items = window.__hidItems;
      const out = { all: [0, 0], hidden: [0, 0], far: [0, 0], by: {} };
      for (const it of items) {
        const vis = gl.getQueryParameter(it.qy, gl.QUERY_RESULT); gl.deleteQuery(it.qy);
        out.all[0]++; out.all[1] += it.tris; { const k = 'ALL ' + it.nm; (out.by[k] ||= [0, 0, 0]); out.by[k][0]++; out.by[k][1] += it.tris; }
        const bvis = it.bqy ? gl.getQueryParameter(it.bqy, gl.QUERY_RESULT) : 1; if (it.bqy) gl.deleteQuery(it.bqy);
        if (!bvis) { const k = 'BOX ' + it.nm; (out.by[k] ||= [0, 0, 0]); out.by[k][0]++; out.by[k][1] += it.tris; out.box = (out.box || 0) + it.tris; }
        if (!vis) { out.hidden[0]++; out.hidden[1] += it.tris; const k = it.nm; (out.by[k] ||= [0, 0, 0]); out.by[k][0]++; out.by[k][1] += it.tris; }
        if (it.far) { out.far[0]++; out.far[1] += it.tris; const k = 'FAR ' + it.nm; (out.by[k] ||= [0, 0, 0]); out.by[k][0]++; out.by[k][1] += it.tris; }
      }
      return out;
    });
    console.log(`view ${i} (${Math.round(a[0])},${Math.round(a[1])}): draws ${r.all[0]} / ${Math.round(r.all[1] / 1000)}k tris; hidden ${r.hidden[0]} / ${Math.round(r.hidden[1] / 1000)}k; past haze ${r.far[0]} / ${Math.round(r.far[1] / 1000)}k; box hidden ${Math.round((r.box || 0) / 1000)}k`);
    for (const [k, v] of Object.entries(r.by)) { (tot[k] ||= [0, 0]); tot[k][0] += v[0]; tot[k][1] += v[1]; }
  }
  console.log('\nhidden or past the haze, summed over views (draws / k tris):');
  for (const [k, v] of Object.entries(tot).sort((a, c) => c[1][1] - a[1][1]).slice(0, 60)) console.log(`  ${String(v[0]).padStart(4)}  ${String(Math.round(v[1] / 1000)).padStart(6)}k  ${k}`);
  await b.close();
})();
