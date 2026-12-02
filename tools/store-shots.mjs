// Pictures of the Selver and Coop kits (src/world/stores.js): node tools/store-shots.mjs <out dir> <query> <store index>...
// Needs the vite dev server on :5173 and Playwright. Each store is seen from in front of its sign, looking at the building.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, query, ...idx] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync(new URL(/tln=1/.test(query) ? '../public/data/tln/stores.json' : '../public/data/stores.json', import.meta.url)));
const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const b = await chromium.launch({ args });
const p = await b.newPage({ viewport: { width: 960, height: 540 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('console', m.type(), m.text().slice(0, 200)); });
await p.goto(`http://127.0.0.1:5173/?drive&nointro&${query}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(8000);
for (const spec of idx) {
  const [i, view = 'road'] = spec.split(':');
  const s = D.st[+i], px = s.p[0], pz = s.p[2], [cx, cz] = s.c;
  let dx = px - cx, dz = pz - cz; const d = Math.hypot(dx, dz) || 1; dx /= d; dz /= d;
  const back = view === 'top' ? 60 : 35, up = view === 'top' ? 22 : 3.5;
  const ex = cx + dx * (d + back) + dz * 8, ez = cz + dz * (d + back) - dx * 8;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [ex, ez]);
  await p.waitForTimeout(15000);
  await p.evaluate(([cam]) => { const g = __game, y = g.world.heightAt(cam[3], cam[5]), y0 = g.world.heightAt(cam[0], cam[2]); window.__cam = [cam[0], cam[1] + y0, cam[2], cam[3], cam[4] + y, cam[5], cam[6]]; }, [[ex, up, ez, cx, 2.5, cz, 55]]);
  await p.waitForTimeout(9000);
  const file = `${out}/store${i}-${D.brands[s.b]}-${view}.png`;
  await p.screenshot({ path: file, timeout: 180000 });
  console.log(file, JSON.stringify(await p.evaluate(() => __game.stores?.()?.info())));
}
await b.close();
