// What a city's page has beside its roads, written down for tools/bake/roadside.py: the roads and the ground painted by hand
// as the running game knows them (the map's own, the fixes in src/world/data.js, the town at the end of the city's road),
// its bridges, the list of things from the survey as it lies in the file and as the game has it (with the hand-placed ones),
// and which of them the hand-made places take out. Dev server first; half a minute to a minute a city.
//
//     node tools/roadside-dump.mjs <city> <out.json> [query]        (riga: riga=1; helsinki, hameenlinna: fin=1)      PORT=5198
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { ({ chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright')); }
const [city, out, q = city === 'riga' ? 'riga=1' : city === 'helsinki' || city === 'hameenlinna' ? 'fin=1' : ''] = process.argv.slice(2);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 320, height: 180 } });
const HOOK = 'if (opts.clear) cleared = opts.clear(d);';                 // (src/world/props.js, where the list has come and nothing is drawn of it yet)
await page.route('**/src/world/props.js*', async (route) => {
  const answer = await route.fetch(), text = await answer.text();
  if (!text.includes(HOOK)) throw new Error('src/world/props.js has no such line: ' + HOOK);
  await route.fulfill({ response: answer, body: text.replace(HOOK, `const asked = Object.fromEntries(Object.entries(d.sectors).map(([k, v]) => [k, v.slice()])); ${HOOK} window.__roadside = { d, cleared, asked, world };`) });
});
const t0 = Date.now();
await page.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&xmas=0&city=${city}&${q}`);
await page.waitForFunction(() => window.__roadside, null, { timeout: 200000 });
await page.waitForTimeout(1500);
const got = await page.evaluate(() => {
  const { d, cleared, asked, world } = window.__roadside, V = world.vectors;
  return {
    stride: d.stride, sectors: d.sectors, survey: asked, cleared: [...cleared],
    thin: (window.__game?.propThin?.()?.removed || []).map((r) => r.id),
    over: (V.overPaint || []).map((a) => ({ outer: a.outer, holes: a.holes, cover: a.cover })),
    roads: V.roads.map((r) => ({ n: r.name, t: r.type, w: r.w, s: r.s, e: r.e, p: r.pts.map((p) => [p[0], p[1]]) })),
    decks: (world.decks || []).map((k) => ({ pts: k.pts.map((p) => [p[0], p[1]]), hw: k.hw, ws: k.ws })),
  };
});
writeFileSync(out, JSON.stringify(got));
console.log(`${city}: ${Object.values(got.sectors).reduce((n, a) => n + a.length / got.stride, 0)} things in ${Object.keys(got.sectors).length} squares, ${got.cleared.length} taken out, ${got.roads.length} roads, ${got.over.length} painted by hand, ${got.decks.length} bridges, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
await browser.close();
