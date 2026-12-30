// The rough look into every hall that one sees from afar through its open doors and its glass (Martin, 30 Dec 2026: "the open doors are one colour ... more inviting from far to
// have the rough inside look painted into the far view blank colour?"): one small picture a hall (<hall>far.webp beside its bake) and where each of its sheets lies in it
// (src/world/<map>/farviews.json), read by src/world/tartu/farview.js. On the dev server, seconds a hall, after a new bake of the hall:
//   node tools/tartu/farviews.mjs [port=5211] city=tartu [hall ...]        (no hall: every one of that city)
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright'), ROOT = path.resolve(import.meta.dirname, '../..'), args = process.argv.slice(2), opt = Object.fromEntries(args.filter((a) => a.includes('=')).map((a) => a.split('=')));
const MAP = { tartu: 'tartu', helsinki: 'hel', hameenlinna: 'hml', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', riga: 'riga' }, map = MAP[opt.city || 'tartu'], names = args.filter((a) => !a.includes('='));
const dir = path.join(ROOT, 'src/world', map, map === 'tartu' ? '' : 'halls'), tail = map === 'tartu' ? 'plan.json' : '.json', out = path.join(ROOT, 'src/world', map, 'farviews.json');
const all = fs.readdirSync(dir).filter((f) => f.endsWith(tail)).map((f) => f.slice(0, -tail.length)).filter((h) => { const P = JSON.parse(fs.readFileSync(path.join(dir, h + tail))); return P.hide && P.doors && P.floors; });
const V = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out)) : {}, b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const list = names.length ? names : all;
const one = async () => {
  for (let h; (h = list.shift());) {
    const p = await b.newPage({ viewport: { width: 640, height: 360 } }), P = JSON.parse(fs.readFileSync(path.join(dir, h + tail)));
    try {
      await p.goto(`http://127.0.0.1:${opt.port || 5211}/tools/farlab.html?city=${opt.city || 'tartu'}&hall=${h}${map === 'riga' ? '&riga=1' : ''}`);
      await p.waitForFunction(() => document.title === 'ready', null, { timeout: 90000 });
      const v = await p.evaluate(() => window.view());
      if (!v) { console.log(h, 'has no sheet'); continue; }
      const file = path.join(ROOT, 'public/data', map === 'tartu' ? 'tartu/bake' : `${map}/${P.dir}`, `${P.name || h}far.webp`), buf = Buffer.from(v.webp.split(',')[1], 'base64');
      fs.writeFileSync(file, buf); V[P.name || h] = { w: v.w, h: v.h, sheets: v.sheets }; console.log(h, `${v.w}x${v.h}`, `${v.sheets.length} sheets`, `${(buf.length / 1024).toFixed(1)} KB`);
    } catch (e) { console.log(h, 'FAILED', e.message.slice(0, 120)); } finally { await p.close(); }
  }
};
await Promise.all([one(), one()]);
await b.close();
fs.writeFileSync(out, `{\n${Object.keys(V).sort().map((k) => `"${k}": ${JSON.stringify(V[k])}`).join(',\n')}\n}\n`);
