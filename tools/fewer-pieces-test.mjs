// What an office laptop's frame is spared, and that the picture is the same (24 Dec 2026, Martin: "A lot of people have regular
// work laptops ... increase the smoothness there"). Three quarters of the page's work in a frame is preparing the pieces drawn,
// so: the solid ones are drawn program by program (src/draworder.js), pieces of copies that hold none are left out and what
// stands still is not put together again each frame (src/still.js), the parked cars past 110 m are one piece a kind
// (src/world/parked.js), and the water's and the far ground's pieces behind the haze are not asked after (`nearby` in
// src/still.js). Each is switched off and on again on one page, standing at the same spot, and the two drawings are held
// against each other pixel by pixel.
//   node tools/fewer-pieces-test.mjs [port=5198] [city=tartu,tallinn]        (dev server; about a minute)
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return i < 0 ? [a, ''] : [a.slice(0, i), a.slice(i + 1)]; }));
// spots with many parked cars 120 to 420 m off in view (x, z, yaw; nulls: where the page starts, the way it stands)
const SPOTS = { tartu: [[1573, 3156, null], [2371, -687, -2.79]], tallinn: [[null, null, null], [-1986, 6873, 0.87]] };
let bad = 0;
const ok = (yes, what) => { console.log(`${yes ? 'ok  ' : 'FAIL'} ${what}`); if (!yes) bad++; };

async function city(name) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  try {
    const p = await (await b.newContext({ viewport: { width: 960, height: 540 } })).newPage(), errs = [];
    p.on('pageerror', (e) => errs.push(e.message));
    await p.addInitScript(() => localStorage.setItem('kvissuroam.car', 'm3'));
    await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&noonline&canvasdepth=1&city=${name}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive' && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    await p.evaluate(() => __game.jobs.setLive?.(false));
    for (const [x, z, yaw] of SPOTS[name]) {
      if (x !== null) await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw: yaw ?? __game.car.yaw }); }, [x, z, yaw]);
      await p.waitForFunction(() => __game.jobs.pending < 1 && !(__game.parked()?.busy), null, { timeout: 90000 }).catch(() => {});
      await p.waitForTimeout(3000);
      const r = await p.evaluate(async () => {
        const g = __game, R = g.renderer, gl = R.getContext(), parked = g.parked();
        const own = (f) => import(performance.getEntriesByType('resource').find((e) => new URL(e.name).pathname === f)?.name || f);
        const { byProgram } = await own('/src/draworder.js'), { haze } = await own('/src/still.js');
        const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, auto = R.shadowMap.autoUpdate;
        // (looked at from 30 m over the car too, where the far car parks show)
        const cam = g.camera.clone(), views = [];
        cam.updateMatrixWorld(); views.push(cam.clone());
        cam.position.y += 30; cam.updateMatrixWorld(); views.push(cam.clone());
        const shot = (c) => { R.setRenderTarget(null); haze.begin(c, g.scene.fog); try { R.render(g.scene, c); } finally { haze.end(); } const a = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, a); return a; };
        const far = (a, b, by = 3) => { let n = 0, most = 0; for (let i = 0; i < a.length; i += 4) { const d = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); if (d > by) { n++; if (d > most) most = d; } } return [n, most]; };
        const list = (c) => { haze.begin(c, g.scene.fog); R.setRenderTarget(null); R.render(g.scene, c); haze.end(); const o = R.renderLists.get(g.scene, 0).opaque; let was = null, turns = 0; const ps = new Set(); let empty = 0; for (const it of o) { const q = R.properties.get(it.material).currentProgram; ps.add(q); if (q !== was) { turns++; was = q; } if (it.object.isInstancedMesh && it.object.count === 0) empty++; } return { n: o.length, turns, programs: ps.size, empty }; };
        R.shadowMap.autoUpdate = false;
        const out = [];
        for (const c of views) {
          const eye = { x: c.position.x, y: c.position.y, z: c.position.z };
          const put = (on) => { parked.copies = on; const keep = g.camera.matrixWorld.clone(); g.camera.matrixWorld.copy(c.matrixWorld); parked.update(g.car, 1, eye); g.camera.matrixWorld.copy(keep); };
          put(true); shot(c); shot(c);
          R.setOpaqueSort(null); const old = shot(c); const oldList = list(c);
          R.setOpaqueSort(byProgram); const now = shot(c); const nowList = list(c);
          put(false); shot(c); const each = shot(c), eachN = list(c).n;
          put(true); const same = shot(c);
          out.push({ order: far(old, now), oldList, nowList, copies: far(each, same), eachN, cars: parked.bodies.filter((q) => q.copy).length, drawn: parked.group.children.filter((q) => q.isInstancedMesh && q.visible).reduce((n, q) => n + q.count, 0) });
        }
        // (from 200 m up too, where a city's far ground and water show most)
        cam.position.y += 170; cam.updateMatrixWorld();
        const behind = [...views, cam].map((c) => {
          if (c === cam) shot(c);
          haze.nearbyOn = 1; const all = shot(c); haze.nearbyOn = 2;
          const few = shot(c), n = haze.nearby.filter(([name]) => name === 'water' || name === 'ground');
          return { d: far(all, few, 0), all: n.reduce((t, q) => t + q[1], 0), asked: n.reduce((t, q) => t + q[2], 0) };
        });
        R.shadowMap.autoUpdate = auto;
        // (what is put together again in a frame in which nothing moves but our own car's wheels)
        const M = g.scene.matrixWorld.constructor.prototype, com = M.compose; let made = 0;
        M.compose = function (...a) { made++; return com.apply(this, a); };
        g.scene.updateMatrixWorld(); made = 0; g.scene.updateMatrixWorld(); M.compose = com;
        return { W, H, out, made, behind };
      });
      const at = `${name} ${x === null ? 'start' : `(${x}, ${z})`}`;
      r.out.forEach((o, i) => {
        const v = `${at}${i ? ' from 30 m up' : ''}`;
        // (two surfaces that lie at the very same depth: whichever is drawn last shows, a pixel here and there)
        ok(o.order[0] <= r.W * r.H * 2e-5, `${v}: drawn program by program the picture is the same (${o.order[0]} pixels differ), ${o.oldList.n} pieces, ${o.oldList.programs} programs in ${o.oldList.turns} turns before, ${o.nowList.turns} now`);
        ok(o.nowList.turns <= o.nowList.programs * 1.3 + 4 && o.nowList.empty <= 2, `${v}: programs not taken up again and again, ${o.nowList.empty} empty pieces of copies`);
        ok(o.copies[0] <= r.W * r.H * 0.0005, `${v}: ${o.cars} far parked cars as ${o.eachN - o.nowList.n} pieces fewer look the same (${o.copies[0]} pixels differ, by ${o.copies[1]} at most; ${o.drawn} of them in reach of the view)`);
      });
      r.behind.forEach((o, i) => ok(o.d[0] === 0 && o.asked < o.all / 2, `${at}${['', ' from 30 m up', ' from 200 m up'][i]}: ${o.asked} of ${o.all} pieces of water and far ground asked after, the picture the same (${o.d[0]} pixels differ)`));
      ok(r.made < 60, `${at}: ${r.made} places worked out in a frame where nothing moves`);
    }
    ok(!errs.length, `${name}: no errors on the page${errs.length ? `: ${errs.slice(0, 2).join(' | ')}` : ''}`);
  } finally { await b.close(); }
}
for (const c of (arg.city || 'tartu,tallinn').split(',')) await city(c);
console.log(bad ? `${bad} FAILED` : 'ALL OK');
process.exit(bad ? 1 : 0);
