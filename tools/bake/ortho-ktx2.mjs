// The ground photos as KTX2 (Basis Universal ETC1S) beside their JPGs, for the graphics card (Martin, 15 Dec 2026: the
// first of the general performance wins). A JPG tile of 1024 x 1024 goes to the card as 4 bytes a pixel and its
// mipmaps, 5.6 MB; the same tile as ETC1S is turned in a worker into whatever the device's card reads packed (ETC2 or
// ASTC on phones, BC1/BC7 on computers), 0.7 MB with its mipmaps baked in, and the file is about the JPG's size.
// The picture is stored upside down (-y_flip): the ground's uvs were made for a JPG turned over on its way to the card.
//
//   node tools/bake/ortho-ktx2.mjs public/data/ortho [more dirs] [--force]
//
// Every .jpg in each folder and its top/ and x/ folders gets a .ktx2 (only where it is missing or older), and the
// city's meta.json (the folder above) gets ortho.ktx2 = 1, which is what makes a page ask for them (src/world/terrain.js).
// The far ground's overview.jpg is made square in a power of two (4096 when its long side is over 2600 px, else 2048)
// as it is packed: a computer's card reads it packed (a 4096 picture 22 MB where Tartu's 3024 x 4292 JPG was 69); a
// phone keeps the JPG, which its page shrinks to a small copy of its own.
//   --half those the city's meta.json names in ortho.half (tools/bake/wood-tiles.py: under the woods round a lap) are packed at
//          half their size, always; this packs those that are not yet
//   --odd  only those whose .ktx2 has a side that is no multiple of 4
// Needs the basisu encoder: BASISU=/path/to/basisu, or on the PATH. Built from the official source:
//   git clone --depth 1 --branch v1_60 https://github.com/BinomialLLC/basis_universal && cd basis_universal &&
//   mkdir build && cd build && cmake .. -DCMAKE_BUILD_TYPE=Release -DSSE=TRUE && make -j4   (bin/basisu)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const args = process.argv.slice(2), force = args.includes('--force'), odd = args.includes('--odd'), half = args.includes('--half');
const widthOf = (f) => (fs.existsSync(f) ? fs.readFileSync(f).readUInt32LE(20) : 0);
const isOdd = (f) => { if (!fs.existsSync(f)) return true; const b = fs.readFileSync(f); return !!(b.readUInt32LE(20) % 4 || b.readUInt32LE(24) % 4); };
const dirs = args.filter((a) => !a.startsWith('--'));
const BASISU = process.env.BASISU || 'basisu';
if (!dirs.length) { console.error('usage: node tools/bake/ortho-ktx2.mjs <ortho dir> ...'); process.exit(1); }

// (a JPG's width and height from its frame header)
function jpgSize(file) {
  const b = fs.readFileSync(file);
  for (let i = 2; i < b.length - 9;) {
    if (b[i] !== 0xff) { i++; continue; }
    const m = b[i + 1], len = b.readUInt16BE(i + 2);
    if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + len;
  }
  throw new Error(`${file}: no JPG frame header`);
}
const jobs = [];
for (const d of dirs) {
  const small = new Set((() => { try { return JSON.parse(fs.readFileSync(path.join(d, '..', 'meta.json'), 'utf8')).ortho?.half || []; } catch { return []; } })());
  for (const sub of ['', 'top', 'x']) {
    const dir = path.join(d, sub);
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      if (!f.endsWith('.jpg')) continue;
      const src = path.join(dir, f), out = src.replace(/\.jpg$/, '.ktx2');
      if (odd && !isOdd(out)) continue;
      const halved = sub === '' && small.has(f.slice(0, -4));
      if (half && !(halved && widthOf(out) > jpgSize(src)[0] / 2)) continue;
      if (!force && !odd && !half && fs.existsSync(out) && fs.statSync(out).mtimeMs >= fs.statSync(src).mtimeMs) continue;
      if (f === 'overview.jpg' && sub === '') { const s = Math.max(...jpgSize(src)) > 2600 ? 4096 : 2048; jobs.push([src, out, ['-resample', `${s}`, `${s}`]]); continue; }
      // (both sides a multiple of 4: a computer's card takes no packed picture of another size and draws it black. The span
      // tops are rectangles of any size, Tallinn's and Hämeenlinna's were made without this until 22 Dec 2026)
      if (halved) { jobs.push([src, out, ['-resample', ...jpgSize(src).map((n) => `${n / 2}`)]]); continue; }
      const size = jpgSize(src), four = size.map((n) => Math.max(4, Math.round(n / 4) * 4));
      if (size.some((n, i) => n !== four[i])) { jobs.push([src, out, ['-resample', `${four[0]}`, `${four[1]}`]]); continue; }
      jobs.push([src, out]);
    }
  }
}
console.log(`${jobs.length} tiles to encode`);
const run = ([src, out, more = []]) => new Promise((ok, bad) => {
  const p = spawn(BASISU, ['-ktx2', '-mipmap', '-y_flip', '-q', '255', '-comp_level', '2', ...more, src, '-output_file', out], { stdio: ['ignore', 'ignore', 'pipe'] });
  let err = '';
  p.stderr.on('data', (b) => { err += b; });
  p.on('close', (c) => (c === 0 && fs.existsSync(out) ? ok() : bad(new Error(`${src}: ${c} ${err.slice(-300)}`))));
});
let done = 0, jb = 0, kb = 0;
const t0 = Date.now();
async function worker() {
  while (jobs.length) {
    const j = jobs.shift();
    await run(j);
    jb += fs.statSync(j[0]).size; kb += fs.statSync(j[1]).size;
    if (++done % 100 === 0) console.log(`${done} done, ${Math.round((Date.now() - t0) / 1000)} s`);
  }
}
await Promise.all(Array.from({ length: Math.max(1, os.cpus().length) }, worker));
if (done) console.log(`${done} encoded: JPG ${(jb / 1e6).toFixed(0)} MB, KTX2 ${(kb / 1e6).toFixed(0)} MB`);
for (const d of dirs) {
  const meta = path.join(d, '..', 'meta.json');
  if (!fs.existsSync(meta)) continue;
  const raw = fs.readFileSync(meta, 'utf8');
  if (JSON.parse(raw).ortho?.ktx2 === 1) continue;
  // (one key put in as text: the file keeps the layout the bake wrote it in)
  if (!/"ortho":\s*\{/.test(raw)) { console.error(`${meta}: no "ortho" entry`); continue; }
  fs.writeFileSync(meta, raw.replace(/"ortho":\s*\{/, '"ortho": {"ktx2": 1, '));
  console.log(`${meta}: ortho.ktx2 = 1`);
}
