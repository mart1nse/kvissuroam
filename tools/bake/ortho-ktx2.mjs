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
// Needs the basisu encoder: BASISU=/path/to/basisu, or on the PATH. Built from the official source:
//   git clone --depth 1 --branch v1_60 https://github.com/BinomialLLC/basis_universal && cd basis_universal &&
//   mkdir build && cd build && cmake .. -DCMAKE_BUILD_TYPE=Release -DSSE=TRUE && make -j4   (bin/basisu)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const args = process.argv.slice(2), force = args.includes('--force');
const dirs = args.filter((a) => !a.startsWith('--'));
const BASISU = process.env.BASISU || 'basisu';
if (!dirs.length) { console.error('usage: node tools/bake/ortho-ktx2.mjs <ortho dir> ...'); process.exit(1); }

const jobs = [];
for (const d of dirs) {
  for (const sub of ['', 'top', 'x']) {
    const dir = path.join(d, sub);
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      if (!f.endsWith('.jpg') || f === 'overview.jpg') continue;
      const src = path.join(dir, f), out = src.replace(/\.jpg$/, '.ktx2');
      if (!force && fs.existsSync(out) && fs.statSync(out).mtimeMs >= fs.statSync(src).mtimeMs) continue;
      jobs.push([src, out]);
    }
  }
}
console.log(`${jobs.length} tiles to encode`);
const run = ([src, out]) => new Promise((ok, bad) => {
  const p = spawn(BASISU, ['-ktx2', '-mipmap', '-y_flip', '-q', '255', '-comp_level', '2', src, '-output_file', out], { stdio: ['ignore', 'ignore', 'pipe'] });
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
