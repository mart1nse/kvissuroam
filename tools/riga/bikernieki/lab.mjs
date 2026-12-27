// Pictures of Biķernieki's Blender models by themselves (tools/bakelab.html on the dev server):
//   node tools/riga/bikernieki/lab.mjs <page> <model,model,...|all> <out.png> [cam=x,y,z,tx,ty,tz] [apart=4] [port=5198] [w=1400] [h=800] [fov=40]
// (page: walls -> public/data/riga/bake/bikwalls.bin; in the game's frame, x = u, y up, z = v: the driver's side is at -z)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [page, models, out, ...rest] = process.argv.slice(2), o = Object.fromEntries(rest.map((a) => a.split('=')));
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +(o.w || 1400), height: +(o.h || 800) } });
p.on('pageerror', (e) => console.log('page:', e.message));
await p.goto(`http://localhost:${o.port || 5198}/tools/bakelab.html?riga=1&city=riga&name=bik${page}${models === 'all' ? '' : `&models=${models}`}&apart=${o.apart || 0}${page.startsWith('rx') ? '&pic=rxprint:/data/riga/bake/bik-rx.jpg' : ''}&ground=0&fov=${o.fov || 40}&cam=${o.cam || '-3,2,-7,1,0.8,0'}`);
await p.waitForFunction(() => window.__done, null, { timeout: 60000 }).catch(() => console.log('not done in a minute'));
await p.screenshot({ path: out }); await b.close();
