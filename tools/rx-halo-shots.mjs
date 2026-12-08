// Pictures from above of the Audru rallycross's halo lines (src/world/prn/rxhalo.js) beside the circuit's (race.js),
// in the three states Martin asked for (8 Dec 2026): after a spawn (both), on a rallycross lap (only the rallycross's),
// on a circuit lap (only the circuit's).   node tools/rx-halo-shots.mjs <out dir> [spawn,rx,circuit]
// (dev server on PORT, 5198 by default; Playwright, software drawing: slow)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/rx-halo-shots';
const STATES = (process.argv[3] || 'spawn,rx,circuit').split(',');
(await import('fs')).mkdirSync(out, { recursive: true });
// [name, eye x, eye height over the ground, eye z, target x, target z, fov]: from above, and from high behind at a slant
const VIEWS = [['top', 205, 330, 20.01, 205, 20, 55], ['junction', 205, 70, 95, 255, 145, 60], ['hairpin', 330, 60, 205, 285, 135, 60],
  ['gravel', 165, 90, 60, 225, -40, 60], ['north', 280, 90, -150, 190, -60, 60]];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const state of STATES) {
  const ctx = await b.newContext({ viewport: { width: 1200, height: 1200 }, deviceScaleFactor: +(process.env.DSF || 1) });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
  await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online')) el.style.visibility = 'hidden'; });
  // load all round the course, and let the halo's stretches build
  for (const [x, z] of [[240, 140], [150, 0], [250, -60], [180, -120]]) {
    await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [x, z]);
    await p.waitForTimeout(6000);
  }
  // the state: a lap started by driving over its line, then the car stopped
  const lap = (state) => p.evaluate(async (state) => {
    const g = __game, car = g.car, dt = 1 / 60;
    const P = state === 'rx' ? (await import('/src/race/audrurx.json')).default.pts : (await import('/src/race/audru.json')).default.pts, n = P.length;
    const i0 = state === 'rx' ? 108 : n - 12, past = state === 'rx' ? 132 : 10;
    const a = P[i0], c = P[i0 + 3];
    await g.world.loadAround(a[0], a[1], 200);
    g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
    await new Promise((r) => setTimeout(r, 3000));
    // (driven over the line along the middle, then stopped)
    let i = i0;
    let over = false;
    for (let k = 0; k < 900; k++) {
      let best = Infinity; for (let j = i; j < i + 20; j++) { const q = P[j % n]; const d = Math.hypot(q[0] - car.x, q[1] - car.z); if (d < best) { best = d; i = j % n; } }
      if (state === 'rx' ? i > past : i < n / 2 && i > past) over = true;
      if (over && Math.abs(car.vx) < 0.3) break;
      const t = P[(i + 6) % n], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
      let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      g.sim(dt, { up: over ? 0 : 0.7, down: over ? 1 : 0, steer: Math.max(-1, Math.min(1, d * 2.4)) });
      if (state === 'rx') g.rx.update(car, car.spec.id, car.spec.short, 'kb'); else g.race().update(car, car.spec.id, car.spec.short, 'kb');
    }
    return { rx: !!g.rx?.running, circuit: !!g.race()?.running, at: [car.x.toFixed(1), car.z.toFixed(1)], i, on: g.rx.on, msg: document.querySelector('#rxlap .msg')?.textContent };
  }, state);
  if (state === 'spawn') await p.evaluate(async () => { const g = __game; g.place({ x: 231, z: 129, yaw: 2.45 }); });
  else console.log(state, JSON.stringify(await lap(state)));
  for (const [name, ex, eh, ez, tx, tz, fov] of VIEWS) {
    await p.evaluate(([ex, eh, ez, tx, tz, fov]) => { const g = __game, y = g.world.heightAt(tx, tz); window.__cam = [ex, y + eh, ez, tx, y, tz, fov]; }, [ex, eh, ez, tx, tz, fov]);
    await p.waitForTimeout(+(process.env.WAIT || 9000));
    const info = await p.evaluate(() => JSON.stringify(__game.rxPlace().halo.info()));
    await p.screenshot({ path: `${out}/${state}-${name}.png` });
    console.log(state, name, info);
  }
  await ctx.close();
}
await b.close();
