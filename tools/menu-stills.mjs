// The garage's still pictures of the four cities with the richer look (public/menu-still*.jpg;
// shown behind the garage when another city's track is picked, and on phones: style.css body.away, STILL_PIC in main.js).
// Martin, 17 Dec 2026: "up-to-date nice high quality pics with the new rich look", then "still pics in garage for other
// cities, perhaps use dronw shots too". Each is the first of its city's drone shots behind the garage (DRONE_SHOTS in
// src/intro.js, ?dshot=0&dhold holds it at its start), drawn at twice the size and made smaller for its edges.
//   node tools/menu-stills.mjs <out dir> [tartu] [tallinn] [parnu] [rapla]   (dev server on :5198; software drawing, about 3 minutes each, one at a time)
// then, from the repo root, for each: python3 -c "from PIL import Image; Image.open('<out>/menu-still.png').convert('RGB')
//   .resize((1920, 888), Image.LANCZOS).save('public/menu-still.jpg', quality=88, optimize=True, progressive=True)"
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const PAGE = { hameenlinna: 'city=hameenlinna', helsinki: 'city=helsinki', tartu: 'city=tartu&rich=1', tallinn: 'city=tallinn&rich=1', parnu: 'audru=1&city=parnu&rich=1', rapla: 'audru=1&rapla=1&city=rapla', riga: 'riga=1&city=riga' };
const FILE = { hameenlinna: 'menu-still-hameenlinna', helsinki: 'menu-still-helsinki', tartu: 'menu-still', tallinn: 'menu-still-tallinn', parnu: 'menu-still-parnu', rapla: 'menu-still-rapla', riga: 'menu-still-riga' };
const [out, ...names] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const city of names.length ? names : Object.keys(PAGE)) {
  const p = await b.newPage({ viewport: { width: 480, height: 222 }, deviceScaleFactor: 2 });     // (small while the city builds: at the full size a frame takes seconds here and Audru's pits and trees were not in yet, 24 Dec 2026)
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:5198/?dshot=0&dhold&${PAGE[city]}`);
  await p.waitForFunction(() => window.__game?.world, null, { timeout: 400000 });
  const pieces = () => p.evaluate(() => { let n = 0; __game.scene.traverseVisible((o) => { if (o.isMesh) n++; }); return n; });
  await p.waitForTimeout(60000);
  for (let n = -1, still = 0, k = 0; still < 3 && k < 24; k++) { const m = await pieces(); still = Math.abs(m - n) < 4 ? still + 1 : 0; n = m; await p.waitForTimeout(8000); }
  await p.setViewportSize({ width: 1920, height: 888 }); await p.waitForTimeout(20000);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(8000);
  await p.screenshot({ path: `${out}/${FILE[city]}.png`, timeout: 300000 });
  console.log(city, 'ok');
  await p.close();
}
await b.close();
