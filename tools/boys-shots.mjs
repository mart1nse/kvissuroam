// Pictures of the two boys (src/world/kids.js): running with the Äksi jogger and by the Kärkna flats.
// node tools/boys-shots.mjs <out dir> [port]   (vite dev server on :5173 or the port given, Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, port = '5173'] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 960, height: 540 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('console', m.text().slice(0, 200)); });
await p.goto(`http://127.0.0.1:${port}/?drive&nointro`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
const go = (x, z, yaw) => p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
const shot = async (name) => { await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 }); console.log(name); };
// Kärkna: the car on road 41 east of them, the camera on the road's edge looking at them
await go(-3010, -5915, -1.1);
await p.waitForTimeout(20000);
const K = await p.evaluate(() => __game.karkna().boys.map((b) => [b.fig.group.position.x, b.fig.group.position.y, b.fig.group.position.z, b.fig.group.visible]));
console.log('karkna', JSON.stringify(K));
const kc = [(K[0][0] + K[1][0]) / 2, K[0][1], (K[0][2] + K[1][2]) / 2];
for (const [n, ox, oz, h, d] of [['karkna-road', 2.5, -6, 1.6, 0], ['karkna-near', 1.2, -3.2, 1.3, 0], ['karkna-wide', 18, -14, 4, 0]]) {
  await p.evaluate(([c, ox, oz, h]) => { window.__cam = [c[0] + ox, c[1] + h, c[2] + oz, c[0], c[1] + 0.9, c[2], 50]; }, [kc, ox, oz, h]);
  await p.waitForTimeout(4000);
  await shot(n);
}
// Äksi: the car parked by Järve tänav, the camera beside the runners as they come by
await go(-1760, -13175, 0);
await p.waitForTimeout(20000);
// (the runners held at three places on the loop by the test hook, the camera ahead of them looking back)
for (const [n, at, side] of [['aksi-1', 40, 3], ['aksi-2', 75, -3], ['aksi-3', 120, 2.5]]) {
  const info = await p.evaluate(([at, side]) => {
    window.__joggerS = at;
    const a = __game.aksi(), P = a.at(at), fx = Math.sin(P.yaw), fz = -Math.cos(P.yaw), y = __game.world.heightAt(P.x, P.z);
    window.__cam = [P.x + fx * 7 - fz * side, y + 1.7, P.z + fz * 7 + fx * side, P.x - fx * 1, y + 0.8, P.z - fz * 1, 50];
    return [P, a.boys.map((b) => [b.fig.group.position.x, b.fig.group.position.z])];
  }, [at, side]);
  console.log(n, JSON.stringify(info));
  await p.waitForTimeout(2500);
  await shot(n);
}
await p.evaluate(() => { delete window.__joggerS; });
await b.close();
