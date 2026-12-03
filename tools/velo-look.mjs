// Pictures round the Pirita velodrome from any camera (for before/after shots of its ground).
//   node tools/velo-look.mjs <out dir> 'name:cx,cy,cz,lx,ly,lz[,fov]' [...]
// Camera and target in map metres; a y written with a leading 'g' (g1.6) is that much over the ground the cars feel there.
// Needs vite on :5173.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2], shots = process.argv.slice(3).map((s) => { const [n, r] = s.split(':'); return [n, r.split(',')]; });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1100, height: 640 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn' + (process.env.Q || ''), { timeout: 300000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
const [cx, , cz] = shots[0][1];
await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 500); __game.place({ x, z: z + 3, yaw: 0 }); }, [+cx, +cz]);
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 400000, polling: 1000 });
await p.waitForTimeout(8000);
for (const [name, v] of shots) {
  await p.evaluate((v) => {
    const g = __game, y = (s, x, z) => (String(s)[0] === 'g' ? g.world.heightAt(+x, +z) + +String(s).slice(1) : +s);
    window.__cam = [+v[0], y(v[1], v[0], v[2]), +v[2], +v[3], y(v[4], v[3], v[5]), +v[5], +(v[6] || 60)];
    if (g.car?.mesh) g.car.mesh.visible = false;
  }, v);
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log('shot', name);
}
await b.close();
