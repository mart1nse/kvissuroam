// Every city's page starts without the richer look: ?rich=0, and as a weak computer or one with GRAPHICS LOW saved gets it
// (src/city.js PLAIN_WHY; ?realplain=1 lets a test browser have it). From 21 to 22 Dec 2026 none of them did: a line in
// src/main.js took the place's haze for granted, which such a page has none of, and nothing tested opened one.
//   node tools/plain-start-test.mjs [port=5198] [city=tartu,tallinn,parnu,rapla,hameenlinna,helsinki,riga]      (dev server; some two minutes)
// And each has its own world's sky (Martin, 30 Dec 2026: "no world should revert pack to the simple look"): a city whose pages open with a sky of its own (SKY_FIRST in its
// src/cities/<city>.js) has that one's name on the light pages too, a computer's and a phone's that stepped down (src/lighter.js); src/sky/plainsky.js
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const cities = (arg.city || 'tartu,tallinn,parnu,rapla,hameenlinna,helsinki,riga').split(',');
const OWN = { hameenlinna: 'aurora', helsinki: 'aurora', riga: 'star silk' };
const pages = [...cities.map((c) => [c, 'rich=0', false]), [cities[0], 'realplain=1', true], ...cities.filter((c) => OWN[c]).flatMap((c) => [[c, 'realplain=1', true], [c, 'newlook=0&taa=0', false]])];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const one = async ([city, q, low]) => {
  const ctx = await b.newContext({ viewport: { width: 640, height: 360 } }), p = await ctx.newPage(), errs = [];
  if (low) await ctx.addInitScript(() => localStorage.setItem('kvissuroam.gfx', 'low'));
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${arg.port || 5198}/?city=${city}${city === 'riga' ? '&riga=1' : ''}&${q}&q=low&nointro&drive`, { timeout: 120000 }).catch((e) => errs.push(e.message));
  const ok = await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 100000 }).then(() => true, () => false);
  const sky = ok ? await p.evaluate(() => { let n = ''; __game.scene.traverse((o) => { if (/sky/.test(o.material?.name || '')) n = o.material.name; }); return n; }) : '';
  if (ok && OWN[city] && sky !== `plain sky, ${OWN[city]}`) errs.push(`not its own sky but "${sky}"`);
  if (!ok || errs.length) bad++;
  console.log(`${ok && !errs.length ? 'ok  ' : 'FAIL'} ${city}, ${low ? 'GRAPHICS LOW saved' : `?${q}`}: ${ok ? 'driving' : 'did not start'}${errs.length ? ` · ${errs[0]}` : OWN[city] ? `, ${sky}` : ''}`);
  await ctx.close();
};
const left = [...pages];
await Promise.all([0, 1].map(async () => { while (left.length) await one(left.shift()); }));
await b.close();
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
