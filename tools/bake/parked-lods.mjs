// The parked cars' far forms for phones, one file a kind: public/data/parked/<kind>.bin (read by src/world/parkedfar.js).
//
//   node tools/bake/parked-lods.mjs [kind ...] [port=5198]      (dev server; a second or two a kind; no kind given: those that need it)
//   node tools/bake/parked-lods.mjs all                         every kind
//
// Each is what the car worker of a phone would make of the kind (packParked in src/world/parkedbake.js), asked for on a plain page and
// written down. tools/bake/parked-lods.json keeps the print of the model's own source each was made from, and light-lint fails when that has
// changed since: the car would be another one from afar than close up. (kit.js and parts.js, which every car shares, are not in the print:
// after a change there that shows on a parked car, run it with `all`.)
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { fileURLToPath } from 'url';
import { createRequire } from 'module';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const LIST = path.join(ROOT, 'tools', 'bake', 'parked-lods.json'), OUT = path.join(ROOT, 'public', 'data', 'parked');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');

// the kinds the game asks files of, and the source each kind's model is written in
export const kinds = () => [...read('src/world/parkedfar.js').match(/const KINDS = new Set\(\[([^\]]*)\]/)[1].matchAll(/'([^']+)'/g)].map((m) => m[1]);
export function printOf(kind) {
  const src = read('src/cars/models/index.js'), id = kind.replace(/^bus-.*/, 'bus');
  // (a parked legend: its own file with whatever of that folder it is made out of, the builder they all share last; src/cars/models/legends)
  const legend = read('src/cars/models/legends.js').match(new RegExp(`\\b${id}: \\(\\) => import\\('\\./legends/(\\w+\\.js)'`))?.[1];
  if (legend) {
    const dir = 'src/cars/models/legends', files = [legend];
    for (const f of files) for (const m of read(`${dir}/${f}`).matchAll(/from '\.\/(\w+\.js)'/g)) if (!files.includes(m[1])) files.push(m[1]);
    return printed([...files.filter((f) => f !== 'classic.js').map((f) => read(`${dir}/${f}`)), read(`${dir}/classic.js`), read('src/world/parkedbake.js')]);
  }
  const build = src.match(new RegExp(`[{\\s]${id}: (build\\w+)`))?.[1];
  const file = build && src.match(new RegExp(`import \\{[^}]*\\b${build}\\b[^}]*\\} from '\\./([\\w]+\\.js)'`))?.[1];
  if (!file) return null;
  const own = read(`src/cars/models/${file}`);
  // (a model made out of another's parts: the bZ4X and the RAV4)
  const others = [...own.matchAll(/from '\.\/(\w+\.js)'/g)].map((m) => m[1]).filter((f) => !['kit.js', 'parts.js', 'glbbody.js'].includes(f));
  return printed([own, ...others.map((f) => read(`src/cars/models/${f}`)), read('src/world/parkedbake.js')]);
}
function printed(texts) { const h = crypto.createHash('sha1'); for (const t of texts) h.update(t); return h.digest('hex'); }
export const listed = () => (fs.existsSync(LIST) ? JSON.parse(fs.readFileSync(LIST, 'utf8')) : {});
// what light-lint asks: the kinds whose file is missing or was made from another model
export const stale = () => { const l = listed(); return kinds().filter((k) => !fs.existsSync(path.join(OUT, `${k}.bin`)) || l[k] !== printOf(k)); };

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const args = process.argv.slice(2), port = (args.find((a) => a.startsWith('port=')) || 'port=5198').slice(5), named = args.filter((a) => !a.includes('='));
  const todo = named.includes('all') ? kinds() : named.length ? named : stale(), base = `http://localhost:${port}`;
  const browser = await chromium.launch(), page = await browser.newPage();
  page.on('pageerror', (e) => console.log('page error', e.message));
  await page.route('**/parked-lods.html', (r) => r.fulfill({ contentType: 'text/html', body: '<!doctype html><title>parked</title>' }));
  await page.goto(`${base}/parked-lods.html`);
  fs.mkdirSync(OUT, { recursive: true });
  const list = listed();
  for (const kind of todo) {
    const r = await page.evaluate(async (k) => {
      const [{ buildParkedInWorker }, F] = await Promise.all(['/src/cars/models/index.js', '/src/world/parkedfar.js'].map((m) => import(/* @vite-ignore */ m)));
      const id = k.replace(/^bus-.*/, 'bus'), opts = { ...F.PARKED_OPTS[id], scan: false, ...(id === 'bus' ? { city: k.slice(4) } : {}) };
      const d = await buildParkedInWorker(id, opts, { tint: false, tris: F.PHONE_TRIS, lowTris: F.PHONE_LOW, pack: true });
      if (!d) throw new Error(`${k}: the car worker made nothing`);
      const out = F.packFar(d), back = F.unpackFar(out.buffer);
      let far = 0;
      const P = d.lod.attrs.position.array, C = d.lod.attrs.color.array, Q = back.lod.attributes.position.array, D = back.lod.attributes.color.array;
      for (let i = 0; i < P.length; i++) far = Math.max(far, Math.abs(P[i] - Q[i]) * 1000, Math.abs(C[i] - D[i]) * 100);
      let s = ''; for (let i = 0; i < out.length; i += 32768) s += String.fromCharCode(...out.subarray(i, i + 32768));
      return { bin: btoa(s), corners: P.length / 3, tris: d.lodIndex.length / 3, low: (d.lowIndex?.length || 0) / 3, far };
    }, kind);
    const buf = Buffer.from(r.bin, 'base64');
    fs.writeFileSync(path.join(OUT, `${kind}.bin`), buf);
    list[kind] = printOf(kind);
    fs.writeFileSync(LIST, `${JSON.stringify(Object.fromEntries(Object.entries(list).sort()), null, 1)}\n`);
    console.log(`${kind.padEnd(12)} ${(buf.length / 1024).toFixed(0).padStart(4)} KB  ${r.corners} corners, ${r.tris} and ${r.low} triangles, ${r.far.toFixed(2)} (mm, or hundredths of a colour) at most from the model's own`);
  }
  await browser.close();
}
