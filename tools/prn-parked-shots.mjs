// Pictures of Pärnu's parked cars and buses (src/world/prn/parkedprn.js): node tools/prn-parked-shots.mjs <out dir> [view...]
// Needs the vite dev server on :5173 and Playwright. A view: name:ex,ey,ez,tx,tz[,fov] (camera height ey over the ground).
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...views] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' || /parked/.test(m.text())) console.log('console', m.type(), m.text().slice(0, 200)); });
await p.goto('http://127.0.0.1:5173/?drive&nointro&audru=1&city=parnu');
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
await p.waitForTimeout(8000);
console.log('spots', await p.evaluate(() => __game.parked().spots.length));
for (const v of views) {
  const [name, nums] = v.split(':');
  const [ex, ey, ez, tx, tz, fov = 55] = nums.split(',').map(Number);
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [tx + 25, tz + 25]);
  await p.evaluate(([cam]) => { const g = __game, y = g.world.heightAt(cam[3], cam[4]), y0 = g.world.heightAt(cam[0], cam[2]); window.__cam = [cam[0], cam[1] + y0, cam[2], cam[3], y + 0.5, cam[4], cam[5]]; }, [[ex, ey, ez, tx, tz, fov]]);
  // until the parked cars round here stand (models are built one at a time)
  for (let k = 0; k < 40; k++) {
    await p.waitForTimeout(5000);
    const st = await p.evaluate(([x, z]) => { const P = __game.parked(); const near = P.bodies.filter((b) => Math.hypot(b.x - x, b.z - z) < 80); const want = P.spots.filter((s) => Math.hypot(s.x - x, s.z - z) < 80); return [near.length, want.length, want.filter((s) => s.done).length]; }, [tx, tz]);
    if (k % 4 === 0) console.log(name, 'bodies/spots/done', st);
    if (st[2] === st[1] && k > 3) break;
  }
  await p.waitForTimeout(6000);
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(`${out}/${name}.png`);
}
await b.close();
