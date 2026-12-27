// Pictures of a hall's inside by itself (halllab.html), several views in one page, for looking at while its recipe is tuned:
//   node tools/tartu/hall-shots.mjs <dir> file=tartu/bake/taskuin [port=5198] [size=960x540] [mid=u,v] u,y,v,tu,ty,tv[,fov] ...
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const [width, height] = opt('size', '960x540').split('x').map(Number), dir = args[0], file = opt('file', 'tartu/bake/taskuin');
const [mu, mv] = opt('mid', '0,0').split(',').map(Number);              // (a house over 160 m long: `mid` in its plan)
mkdirSync(dir, { recursive: true });
const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width, height } });
page.on('pageerror', (e) => console.log('error', e.message));
await page.goto(`http://localhost:${opt('port', 5198)}/tools/tartu/halllab.html?file=${file}`);
await page.waitForFunction(() => document.title === 'ready', null, { timeout: 60000 });
let i = 0;
for (const v of args.filter((a) => /^-?[\d.]+(,-?[\d.]+){5,6}$/.test(a))) {
  await page.evaluate((a) => window.look(...a), v.split(',').map(Number).map((x, j) => x - [mu, 0, mv, mu, 0, mv, 0][j]));
  await page.screenshot({ path: `${dir}/${String(i++).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 88 });
}
await browser.close();
console.log(i, 'pictures in', dir);
