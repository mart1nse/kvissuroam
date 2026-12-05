// Pictures of places in Pärnu: node tools/prn-shots.mjs <out dir> name:ex,up,ez,tx,ty,tz[,fov] ...
// (the camera's eye at ex, ez, `up` metres over the ground there, looking at tx, tz, `ty` over the ground there)
// Needs the vite dev server on :5198 and Playwright. Software drawing: slow, and only a check of the look.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...specs] = process.argv.slice(2);
const q = process.env.Q || 'audru=1&city=parnu';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('console', m.text().slice(0, 200)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&${q}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const spec of specs) {
  const [name, rest] = spec.split(':');
  const [ex, up, ez, tx, ty, tz, fov = 55] = rest.split(',').map(Number);
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [tx, tz]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  await p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6]]; }, [[ex, up, ez, tx, ty, tz, fov]]);
  await p.waitForTimeout(8000);
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(name);
}
await b.close();
