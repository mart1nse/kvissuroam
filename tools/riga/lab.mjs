// Pictures of one place's Blender models by themselves (tools/bakelab.html on the dev server), without the map:
//   node tools/riga/lab.mjs <out dir> <name of the bake> [models=main,fine] [ground=<y>] <view>...      a view: name:x,y,z,tx,ty,tz[,fov]   (the recipe's own metres: x, z from its
//   Site's middle, y the height over its zero)
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, name, ...rest] = process.argv.slice(2), opt = (k) => rest.find((a) => a.startsWith(k + '='))?.slice(k.length + 1), views = rest.filter((a) => a.includes(':'));
mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1200, height: 800 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() !== 'log' && !/GPU stall|vite/.test(m.text())) console.log(m.type(), m.text().slice(0, 300)); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/tools/bakelab.html?city=riga&riga=1&name=${name}${opt('models') ? `&models=${opt('models')}` : ''}${opt('ground') ? `&ground=${opt('ground')}` : ''}`, { timeout: 120000 });
await p.waitForFunction(() => window.__done, null, { timeout: 120000 });
for (const v of views) {
  const [n, c] = v.split(':'), a = c.split(',').map(Number);
  await p.evaluate(([a]) => __look(a.slice(0, 6), a[6]), [a]);
  await p.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 90 });
  console.log(`${out}/${n}.jpg`);
}
await b.close();
