// What the hand-painted house fronts of Tartu's remastered squares are painted as (skinHouses in src/world/houseskin.js), for the
// recipe of the same house: its other sides are drawn from that (tools/tartu/houses.py), so they are of one kind and colour with
// the painted ones.
//   node tools/tartu/painted.mjs [port=5198] [city=tallinn]        (dev server; some 3 minutes; writes tools/tartu/painted.txt, tools/tln/painted.txt)
import { createRequire } from 'node:module';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = (process.argv.find((s) => s.startsWith('port=')) || 'port=5198').slice(5);
const TLN = process.argv.includes('city=tallinn'), OUT = TLN ? 'tools/tln/painted.txt' : 'tools/tartu/painted.txt';
const here = (f) => new URL(`../../${f}`, import.meta.url);
// (Tartu's squares with such houses; all of Tallinn has them)
const LIST = [...readFileSync(here('src/city.js'), 'utf8').match(/HOUSE_SQUARES = [^\n]*/)[0].matchAll(/'(\d+_\d+)'/g)].map((m) => m[1]), inSquares = (k) => TLN || LIST.includes(k);
// (the places by the middles their modules name, one stop for what lies within 150 m, and along the lap)
const all = TLN ? [] : JSON.parse(readFileSync(here('src/race/track.json'))).pts.filter((_, i) => i % 60 === 0).map((p) => [p[0], p[1]]);
for (const d of TLN ? ['src/world/tln/'] : ['src/world/', 'src/race/']) for (const f of readdirSync(here(d)).filter((n) => n.endsWith('.js'))) {
  const text = readFileSync(here(d + f), 'utf8');
  if (/skinHouses/.test(text)) for (const m of text.matchAll(TLN ? /\[\s*(-?\d{4,5}(?:\.\d+)?),\s*(\d{3,5}(?:\.\d+)?)\s*\]/g : /\[\s*(\d{3,4}(?:\.\d+)?),\s*(\d{4}(?:\.\d+)?)\s*\]/g)) all.push([+m[1], +m[2]]);
}
const stops = [];
for (const q of all) if (inSquares(`${Math.floor((q[0] + 800) / 640)}_${Math.floor((q[1] + 800) / 640)}`) && !stops.some((k) => Math.hypot(k[0] - q[0], k[1] - q[1]) < 150)) stops.push(q);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=${TLN ? 'tallinn' : 'tartu'}&fin=1&nogl=1`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { const r = __game.renderer; if (r) r.render = () => {}; });
let got = [];
for (const [x, z] of stops) {
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 500); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  for (let k = 0, calm = 0; k < 30 && calm < 2; k++) { await p.waitForTimeout(250); calm = await p.evaluate(() => { __game.jobs.drain(); return __game.world.pending() === 0 && !__game.jobs.pending; }) ? calm + 1 : 0; }
  got = await p.evaluate(async () => {
    const { skinned } = await import('/src/world/houseskin.js'), c = document.createElement('canvas').getContext('2d');
    const hex = (v) => { if (v === undefined) return null; if (Array.isArray(v)) return v.map((q) => Math.min(255, Math.round(q)).toString(16).padStart(2, '0')).join(''); c.fillStyle = v; return c.fillStyle.slice(1); };
    return skinned.filter((s) => s.sec && s.spec).map((s) => ({ sec: s.sec, base: s.base, x: s.x, z: s.z, r: s.r, kind: s.glass ? 'glass' : s.spec.kind || 'wood', upper: s.spec.upper?.kind || '', wall: hex(s.spec.wall), trim: hex(s.spec.trim), n: s.spec.floors?.length || 0, plinth: hex(s.spec.plinth?.col) }));
  });
}
await b.close();
const rows = [...new Map(got.filter((s) => inSquares(s.sec)).map((s) => [`${s.sec} ${s.base} ${Math.round(s.x)} ${Math.round(s.z)}`, s])).values()].sort((a, c) => a.sec.localeCompare(c.sec) || a.base - c.base || a.x - c.x);
writeFileSync(here(OUT), `# written by tools/tartu/painted.mjs: square, the house's base (cm), its middle, how far its walls reach, painted as, what is above, colours, storeys\n${rows.map((s) => [s.sec, s.base, s.x, s.z, s.r, s.kind, s.upper || '-', s.wall || '-', s.trim || '-', s.plinth || '-', s.n].join(' ')).join('\n')}\n`);
console.log(`${stops.length} stops, ${got.length} painted houses, ${rows.length} in the squares`);
