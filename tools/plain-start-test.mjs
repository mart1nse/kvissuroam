// Every city's page starts without the richer look: ?rich=0, and as a weak computer or one with GRAPHICS LOW saved gets it
// (src/city.js PLAIN_WHY; ?realplain=1 lets a test browser have it). From 21 to 22 Dec 2026 none of them did: a line in
// src/main.js took the place's haze for granted, which such a page has none of, and nothing tested opened one.
//   node tools/plain-start-test.mjs [port=5198] [city=tartu,tallinn,parnu,rapla]      (dev server; about a minute)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const cities = (arg.city || 'tartu,tallinn,parnu,rapla').split(',');
const pages = [...cities.map((c) => [c, 'rich=0', false]), [cities[0], 'realplain=1', true]];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const one = async ([city, q, low]) => {
  const ctx = await b.newContext({ viewport: { width: 640, height: 360 } }), p = await ctx.newPage(), errs = [];
  if (low) await ctx.addInitScript(() => localStorage.setItem('kvissuroam.gfx', 'low'));
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${arg.port || 5198}/?city=${city}&${q}&q=low&nointro&drive`, { timeout: 120000 }).catch((e) => errs.push(e.message));
  const ok = await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 100000 }).then(() => true, () => false);
  if (!ok || errs.length) bad++;
  console.log(`${ok && !errs.length ? 'ok  ' : 'FAIL'} ${city}, ${low ? 'GRAPHICS LOW saved' : '?rich=0'}: ${ok ? 'driving' : 'did not start'}${errs.length ? ` · ${errs[0]}` : ''}`);
  await ctx.close();
};
const left = [...pages];
await Promise.all([0, 1].map(async () => { while (left.length) await one(left.shift()); }));
await b.close();
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
