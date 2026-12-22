// Pictures of the Blender units alone (tools/prn/blendlab.html), a few seconds each:
//   node tools/prn/blendlab.mjs <out.jpg> "page=audru&units=belt0,belt1&gap=0" [more out and query pairs]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const a = process.argv.slice(2), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
await Promise.all(Array.from({ length: a.length / 2 }, async (_, k) => {
  const p = await b.newPage({ viewport: { width: +(process.env.W || 1280), height: +(process.env.H || 640) } });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message)); p.on('console', (m) => { if (m.type() !== 'debug' && !/vite|GPU stall/.test(m.text())) console.log(m.text().slice(0, 200)); });
  await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/tools/prn/blendlab.html?${a[k * 2 + 1]}`);
  await p.waitForFunction(() => document.title === 'ready', null, { timeout: 60000 });
  await p.screenshot({ path: a[k * 2], type: 'jpeg', quality: 90 });
}));
await b.close();
