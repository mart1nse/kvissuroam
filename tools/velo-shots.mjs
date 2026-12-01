// Pictures of the Pirita velodrome (src/world/tln/velodroom.js) from a driver's height or above.
//   node tools/velo-shots.mjs <out dir> <name:u,v,lookU,lookV,camUp>[;...]
// u, v in the oval's frame (u along its long axis, v towards the main building). Needs vite on :5173 and Playwright.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2], shots = (process.argv[3] || 'a:0,35,30,35,2').split(';').map((s) => { const [n, r] = s.split(':'); return [n, r.split(',').map(Number)]; });
const C = [-849.67, -9.96], CS = 0.6917, SN = -0.7222, toXZ = (u, v) => [C[0] + u * CS - v * SN, C[1] + u * SN + v * CS];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (/velo|VELO/.test(m.text())) console.log('LOG', m.text()); });
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn' + (process.env.Q || ''), { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(4000);
let first = true;
for (const [name, [u, v, lu, lv, up = 1.7]] of shots) {
  const [x, z] = toXZ(u, v), [lx, lz] = toXZ(lu, lv);
  const yaw = Math.atan2(lx - x, -(lz - z));
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw }); }, [x, z, yaw]);
  await p.waitForTimeout(first ? 25000 : 6000); first = false;
  await p.evaluate(([x, z, lx, lz, up]) => {
    const g = __game, y = g.world.heightAt(x, z), ly = g.world.heightAt(lx, lz);
    window.__cam = [x, y + up, z, lx, ly + 0.5, lz, 60];
  }, [x, z, lx, lz, up]);
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log('shot', name);
}
await b.close();
