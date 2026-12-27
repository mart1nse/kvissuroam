// The cities' own pictures in the garage's country panel (public/garage/pc-<city>.jpg, `cityPic` in src/garagemap/index.js), upright
// as they stand there. A country of one city fills the whole panel with its picture, 365 x 640 on a computer and twice that in
// dots, where the free roam cards' 384 x 216 was soft (Martin, 27 Dec 2026: "this riga garage pic couod be w better quality").
//   node tools/city-pics.mjs <out dir> [city,city...] [q=<more of the address>]   (dev server on :5198; software drawing, some minutes a city)
// then, from the repo root: 800 wide for the country of one city, 720 for two, 480 for four (at most a megapixel: light-lint):
//   python3 -c "from PIL import Image
//   for c, w in dict(riga=800, helsinki=720, hameenlinna=720, tartu=480, tallinn=480, parnu=480, rapla=480).items():
//     Image.open(f'<out>/pc-{c}.png').convert('RGB').resize((w, w * 13 // 8), Image.LANCZOS).save(f'public/garage/pc-{c}.jpg', quality=80, optimize=True, progressive=True)"
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
// where the camera stands and looks: x, metres over the ground, z; and how wide it sees, up and down
const VIEW = {
  riga: { page: 'riga=1&city=riga&sky=rose', eye: [472, 2.5, 452], look: [500, 12.4, 491], fov: 59 },
  tartu: { page: 'city=tartu', eye: [1431, 3.6, 2836], look: [1397, 10.5, 2857], fov: 62 },
  tallinn: { page: 'city=tallinn&xmas=0', eye: [-5694, 3, 2900], look: [-5701, 16, 2960], fov: 60 },
  parnu: { page: 'city=parnu', eye: [2730, 6, 1862], look: [2744, 8, 2048], fov: 40 },
  rapla: { page: 'city=rapla', eye: [-2772, 5, 1812], look: [-2742, 21, 1752], fov: 62 },
  helsinki: { page: 'city=helsinki', eye: [384, 5, 9985], look: [367, 15, 9880], fov: 58 },
  hameenlinna: { page: 'city=hameenlinna', eye: [2533, 2.2, 889], look: [2556, 5, 884], fov: 62 },
};
const [out, ...rest] = process.argv.slice(2), only = rest.find((a) => !a.includes('='))?.split(','), q = rest.find((a) => a.startsWith('q='))?.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const city of only || Object.keys(VIEW)) {
  const { page, eye, look, fov } = VIEW[city], p = await b.newPage({ viewport: { width: 240, height: 390 } });      // (small while the place builds)
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:5198/?drive&nointro&gfx=high&framemp=0&dynres=0&hold=0&${page}${q ? `&${q}` : ''}`);
  await p.waitForFunction(() => window.__game?.world && __game.car && document.getElementById('loading').classList.contains('hidden'), null, { timeout: 400000 });
  await p.evaluate(async ([e, l, f]) => {
    const w = __game.world, yaw = Math.atan2(l[0] - e[0], -(l[2] - e[2])), x = e[0] - Math.sin(yaw) * 12, z = e[2] + Math.cos(yaw) * 12;      // (the car behind the camera)
    await w.loadAround(x, z, 420); __game.place({ x, z, yaw });
    const y = w.heightAt(e[0], e[2]); window.__cam = [e[0], y + e[1], e[2], l[0], y + l[1], l[2], f];
  }, [eye, look, fov]);
  await p.waitForTimeout(40000);
  await p.waitForFunction(() => !(__game.jobs?.pending > 0), null, { timeout: 120000, polling: 500 }).catch(() => console.log('still building at', city));
  await p.setViewportSize({ width: 960, height: 1560 });
  await p.evaluate(() => { __game.lookPut('clights', 0); __game.lookPut('clrays', 0); __game.lookPut('steam', 0); document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }); });
  await p.waitForTimeout(60000);                  // (the picture is built up over several frames)
  await p.screenshot({ path: `${out}/pc-${city}.png`, timeout: 300000 });
  console.log(city, 'ok'); await p.close();
}
await b.close();
