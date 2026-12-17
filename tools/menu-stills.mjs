// The garage's still pictures of Tartu and Tallinn with the richer look (public/menu-still.jpg, menu-still-tallinn.jpg;
// shown behind the garage when another city's track is picked, and on phones: style.css body.away, STILL_PIC in main.js).
// Martin, 17 Dec 2026: "up-to-date nice high quality pics with the new rich look". The menu's drone (src/intro.js) is
// held at one spot by ?stillcam, low over a road looking towards the low sun so the rays through the trees show (the
// drone's own loop at 70 to 100 m showed only haze), drawn at twice the size and made smaller for its edges.
//   node tools/menu-stills.mjs <out dir> [tartu] [tallinn]   (dev server on :5198; software drawing, about 3 minutes each)
// then, from the repo root: python3 -c "from PIL import Image; Image.open('<out>/tartu.png').convert('RGB')
//   .resize((1920, 888), Image.LANCZOS).save('public/menu-still.jpg', quality=88, optimize=True, progressive=True)"
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
// stillcam: x, metres over the ground, z, then the point looked at the same way
const VIEWS = {
  tartu: '1584.1,10,3028,1502.4,3,2940.2',      // the Toomemägi lap's start, along the street past the glass front
  tallinn: '1254.7,8,-494.2,1147.9,3,-548.8',   // the Pirita-Kose lap in the Kloostrimetsa woods, the sun ahead
};
const [out, ...names] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const city of names.length ? names : Object.keys(VIEWS)) {
  const p = await b.newPage({ viewport: { width: 1920, height: 888 }, deviceScaleFactor: 2 });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:5198/?fixedintro&stillcam=${VIEWS[city]}&city=${city}&rich=1`);
  await p.waitForFunction(() => window.__game?.world, null, { timeout: 400000 });
  await p.waitForTimeout(70000);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(8000);
  await p.screenshot({ path: `${out}/${city}.png`, timeout: 300000 });
  console.log(city, 'ok');
  await p.close();
}
await b.close();
