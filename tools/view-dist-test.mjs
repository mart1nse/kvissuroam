// CHASE and CLOSE stand equally far behind every car's own back end (src/cars/viewdist.js; Martin, 30 Dec 2026).
//   node tools/view-dist-test.mjs            the figures alone, no page, at once
//   node tools/view-dist-test.mjs page [port=5198]   and each model measured, and the camera where it really stands (dev server, about a minute)
import { createRequire } from 'module';
import { CARS } from '../src/cars/specs.js';
import { REAR, viewDist, rearShift } from '../src/cars/viewdist.js';
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
let bad = 0;
const say = (ok, t) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${t}`); };
const is = (v, w, t) => say(Math.abs(v - w) < 0.02, `${t}: ${v.toFixed(2)} m (${w})`);
const tail = (s) => REAR[s.id] + s.wheelbase * (0.5 - s.cgFront);
is(viewDist(0, 1, false), 4.8, 'CLOSE standing'); is(viewDist(100 / 3.6, 1, false), 5.27, 'CLOSE at 100 km/h'); is(viewDist(70, 1, false), 6, 'CLOSE at 252 km/h'); is(viewDist(90, 1, false), 6, 'CLOSE at 324 km/h');
is(viewDist(0, 0, false), 6.5, 'CHASE standing'); is(viewDist(70, 0, false), 15.11, 'CHASE at 252 km/h');
is(viewDist(70, 1, true), 5.93, 'a phone\'s CLOSE at 252 km/h, as it was'); is(viewDist(70, 0, true), 11.67, 'a phone\'s CHASE at 252 km/h, as it was');
is(rearShift(CARS.impreza), 0, 'the Impreza is the benchmark'); is(rearShift(CARS.bus), 0, 'the bus keeps its own view');
console.log(`     CLOSE by speed: ${[0, 50, 100, 150, 200, 252].map((k) => `${k} km/h ${viewDist(k / 3.6, 1, false).toFixed(1)}`).join(', ')}`);
say(Object.keys(CARS).every((id) => id === 'bus' || REAR[id]), 'every car has its back end in REAR');
if ('page' in arg) {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try {
    const p = await (await b.newContext({ viewport: { width: 1000, height: 560 } })).newPage();
    await p.addInitScript(() => { performance.setResourceTimingBufferSize(5000); localStorage.setItem('kvissuroam.view2', 'close'); const G = WebGL2RenderingContext.prototype; for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {}; });
    await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&city=rapla`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    const r = await p.evaluate(async (ids) => {
      const own = (f) => import(performance.getEntriesByType('resource').find((e) => new URL(e.name).pathname === f)?.name || f);
      const M = await own('/src/cars/models/index.js'), wait = (ms) => new Promise((go) => setTimeout(go, ms));
      return Promise.all(ids.map(async (id) => {
        const t0 = performance.now();
        while (!M.requestCarModel(id, true) && performance.now() - t0 < 90000) await wait(30);
        const car = M.instanceCarModel(id), g = car.group;
        while (!car.warmed && performance.now() - t0 < 90000) await wait(30);
        await wait(500);
        g.updateMatrixWorld(true);
        const inv = g.matrixWorld.clone().invert(); let hi = -9;
        g.traverse((o) => {
          const P = o.isMesh && o.geometry?.attributes?.position; if (!P) return;
          for (let k = o; k && k !== g; k = k.parent) if (!k.visible || k.userData.under) return;
          const m = inv.clone().multiply(o.matrixWorld), v = o.position.clone();
          for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); if (v.y > 0.05 && v.z > hi) hi = v.z; }
        });
        return [id, car.warmed, hi];
      }));
    }, Object.keys(REAR));
    for (const [id, warmed, z] of r) say(warmed && Math.abs(z - REAR[id]) < 0.04, `${id}: back end ${z.toFixed(2)} m behind the axles' middle (${REAR[id]}), camera ${(4.8 + rearShift(CARS[id])).toFixed(2)} m from the car's point, ${(4.8 + rearShift(CARS[id]) - tail(CARS[id])).toFixed(2)} from its back end`);
    // the camera as the page has it, the car standing
    const got = await p.evaluate(async () => { const c = __game.car, m = __game.camera; for (let i = 0; i < 200; i++) { await new Promise((go) => setTimeout(go, 50)); if (__game.camera.position.y && i > 100) break; } return [c.spec.id, Math.hypot(m.position.x - c.x, m.position.z - c.z), Math.hypot(c.vx, c.vy)]; });
    is(got[1], +(viewDist(got[2], 1, false) + rearShift(CARS[got[0]])).toFixed(2), `on the page, ${got[0]} in CLOSE`);
  } finally { await b.close(); }
}
process.exit(bad ? 1 : 0);
