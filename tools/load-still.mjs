// The loading screen's picture (public/load-still*.jpg, src/style.css #loading): Ahvenisto's long left under the moon, drawn at
// 3840 x 1776 by the game itself. Martin picked the view on 26 Dec 2026 and asked for it sharper on large screens on the 27th.
//   node tools/load-still.mjs <out dir>   (dev server on :5198; software drawing, some 12 minutes, alone on the machine)
// then, from the repo root:
//   python3 -c "from PIL import Image; im = Image.open('<out>/load-still.png').convert('RGB')
//   for w, h, q, n in ((1400, 648, 80, ''), (2560, 1184, 80, '-2560'), (3840, 1776, 76, '-3840')):
//     im.resize((w, h), Image.LANCZOS).save(f'public/load-still{n}.jpg', quality=q, optimize=True, progressive=True)"
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2], SKY = 12;                 // (the sky's clock, s: the curtains and the coloured clouds stand as he picked them)
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 480, height: 222 }, deviceScaleFactor: 2 });      // (small while the place builds)
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.route('**/src/main.js*', async (r) => {        // (the clock held, and the frames counted)
  const a = await r.fetch(), t = await a.text(), n = t.replace('elapsed += dt;', 'elapsed = window.__el ?? elapsed + dt; window.__n = (window.__n || 0) + 1;');
  if (n === t) throw new Error('load-still: the line of the clock in src/main.js has changed');
  await r.fulfill({ response: a, body: n });
});
await p.goto('http://127.0.0.1:5198/?city=hameenlinna&framemp=0&dynres=0&hold=0&drive&nointro');
await p.waitForFunction(() => window.__game?.world && __game.car && document.getElementById('loading').classList.contains('hidden'), null, { timeout: 400000 });
await p.evaluate(() => {
  const way = 297 * Math.PI / 180, up = 10 * Math.PI / 180, w = __game.world, x = -273.774, z = 78.668, y = w.heightAt(x, z) + 3.4, c = __game.car;
  window.__cam = [x, y, z, x + Math.sin(way) * Math.cos(up) * 100, y + Math.sin(up) * 100, z - Math.cos(way) * Math.cos(up) * 100, 53];
  c.x = x + 0.891 * 7; c.z = z + 0.454 * 7; c.y = w.heightAt(c.x, c.z) + 0.3;                    // (the car behind the camera, its lamps out)
});
await p.waitForTimeout(80000);
await p.evaluate((sky) => {
  __game.lookPut('clights', 0); __game.lookPut('clrays', 0); window.__el = sky;
  __game.scene.traverse((o) => { if (o.name === 'great clouds') o.material.uniforms.uIn.value = 1; });
  document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; });
}, SKY);
await p.setViewportSize({ width: 1920, height: 888 });
const from = await p.evaluate(() => window.__n);
while (await p.evaluate(() => window.__n) - from < 40) await p.waitForTimeout(3000);               // (the picture is built up over several frames)
await p.screenshot({ path: `${out}/load-still.png`, timeout: 600000 });
await b.close();
