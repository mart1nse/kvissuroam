// Does every city's page start at all? (30 Dec 2026, Martin: "Could not start the game (Cannot read properties of undefined (reading 'some'))": a change
// made for Riga's sky stopped all four Estonian cities for every player, and nothing had opened one of their pages.) Each city's page is opened, the first
// picture's loading bar gone within two minutes, no error of the page's own. After a change to anything the cities share.
//   node --import ./tools/draw-nothing.mjs tools/cities-open-test.mjs [url=http://localhost:5198/] [only=tartu,riga] [touch] [q=<more of the address>]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const URL0 = arg('url', 'http://localhost:5198/'), q = arg('q', ''), touch = process.argv.includes('touch');
const CITIES = arg('only', 'tartu,tallinn,parnu,rapla,hameenlinna,helsinki,riga').split(',');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
async function open(city) {
  const ctx = await browser.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 960, height: 540 } });
  const page = await ctx.newPage(), errs = [], t0 = Date.now();
  page.on('pageerror', (e) => errs.push((e.stack || String(e)).split('\n').slice(0, 3).join(' | ')));
  await page.goto(`${URL0}?off=100&city=${city}${city === 'riga' ? '&riga=1' : ''}${q ? `&${q}` : ''}`, { waitUntil: 'domcontentloaded' });
  let up = false;
  while (!up && !errs.length && Date.now() - t0 < 120000) { await page.waitForTimeout(500); up = await page.evaluate(() => { const l = document.querySelector('#loading'); return !!window.__game && (!l || getComputedStyle(l).display === 'none' || +getComputedStyle(l).opacity === 0); }); }
  const ok = up && !errs.length; if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${city}: ${ok ? `open after ${Math.round((Date.now() - t0) / 1000)} s` : errs[0] || 'still loading after two minutes'}`);
  await ctx.close();
}
const row = [...CITIES];
await Promise.all([0, 1].map(async () => { while (row.length) await open(row.shift()); }));
await browser.close();
console.log(bad ? `${bad} of ${CITIES.length} did not start` : 'every city starts');
process.exit(bad ? 1 : 0);
