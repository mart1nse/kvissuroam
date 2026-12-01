// Where the Pirita-Kose worn line lies on what (Martin 1 Dec 2026: "make sure to check that they go on sidewalks, any
// painted other structures / parts of the tracks and small cutting areas"): a Tallinn page loads the map along the
// lap and, for every cell of the baked band that is worn (public/data/tln/pirita-line.json, rows every 4 m), reads
// what src/world/tln/piritaline.js reads (the carriageways, the hand-laid ground, the map's grid) and how much of the
// wear it shows there. Passes when every worn cell on hard ground or on a kerb's footway shows it (as rubber) and
// every worn cell on grass, gravel or dirt shows it (as worn soil); only water may show none.
//   node tools/lap-line-ground.mjs <cells.json: [[x, z, band, metres past the lap's half width, row], ...]> [base=http://127.0.0.1:5198]
// Needs the vite dev server and Playwright.
import { createRequire } from 'module';
import { readFileSync } from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const base = arg('base', 'http://127.0.0.1:5198');
const cells = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
const errs = []; p.on('pageerror', (e) => errs.push(e.message));
await p.goto(`${base}/?drive&nointro&q=low&tln=1&city=tallinn`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.pirita()?.line, null, { timeout: 240000 });
const r = await p.evaluate(async (cells) => {
  const g = __game, w = g.world, line = g.pirita().line;
  // the kerbs' footways are marked as the work queue gets to it
  const t0 = performance.now(); while (performance.now() - t0 < 4000) await new Promise((r) => setTimeout(r, 100));
  const out = { cells: cells.length, kinds: {}, none: [], kerb: [0, 0], kerbOff: [], beyond: [0, 0] };
  let lastLoad = null;
  for (const [x, z, band, past] of cells) {
    const k = `${Math.round(x / 300)},${Math.round(z / 300)}`;
    if (k !== lastLoad) { lastLoad = k; await w.loadAround(x, z, 300); }
    const [look, surf, share, soil] = line.ground(x, z);
    const kind = look ? `look${look}` : `grid${surf}`;
    const o = (out.kinds[kind] ||= { n: 0, shown: 0 });
    o.n++; o.shown += Math.min(1, share + 0.7 * soil);
    if (w.kerbAt(x, z) > 0.05) { out.kerb[0]++; if (share > 0.9) out.kerb[1]++; else out.kerbOff.push([x, z, +w.kerbAt(x, z).toFixed(3), look, surf, +share.toFixed(2), +soil.toFixed(2)]); }
    if (past > 0.5) { out.beyond[0]++; if (share + soil > 0.5) out.beyond[1]++; }
    if (share + soil < 0.5 && surf !== 4) out.none.push([x, z, band, look, surf, +share.toFixed(2), +soil.toFixed(2)]);
  }
  for (const o of Object.values(out.kinds)) o.shown = +(o.shown / o.n).toFixed(3);
  out.noneN = out.none.length; out.none = out.none.slice(0, 12); out.kerbOff = out.kerbOff.slice(0, 30);
  return out;
}, cells);
console.log(JSON.stringify({ ...r, errors: errs.slice(0, 4) }));
const bad = [];
if (r.noneN) bad.push(`${r.noneN} worn cells show nothing`);
if (r.kerb[1] < r.kerb[0]) bad.push(`${r.kerb[0] - r.kerb[1]} of ${r.kerb[0]} cells on kerbs' footways not as paving`);
if (errs.length) bad.push('page errors');
console.log(bad.length ? `FAIL: ${bad.join('; ')}` : 'OK');
await b.close();
process.exit(bad.length ? 1 : 0);
