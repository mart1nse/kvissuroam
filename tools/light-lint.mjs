// Is a change built light from the start? A quick look at the source and the files, no browser, a few seconds.
//
//   node tools/light-lint.mjs            the check (fails with a list of what is new and heavy)
//   node tools/light-lint.mjs --update   writes what stands now as tools/light-lint-baseline.json
//
// Why (Martin, 16 Dec 2026: "is it possible to make sure that everything that is built in the future in this project does it
// already in as optimized way as possible?"). The perf check (tools/perf-budget.cjs) measures, but it takes hours, runs at
// night and says what got heavier only after it was merged. Most of what the passes of 20 Nov to 15 Dec found is a pattern
// that can be read off the source before anything runs: a place built in one frame, a picture sent behind the warmer's
// back, a big canvas of a fixed size, a function too big for the browser's fast code, a ground photo or a picture without
// its packed copy. Each rule below names the lesson it comes from; CLAUDE.md "Build it light from the start" has them all.
//
// What stood on 16 Dec is the baseline (tools/light-lint-baseline.json: for each rule, how many times each file has it).
// A file may have a rule as often as it did then, never more, and a new file not at all: so old code passes as it is and
// every new piece is held to the rule. When a file gets lighter its figure can come down with --update. Raising a figure
// (or adding a file) by --update needs the reason in the commit, as a budget in tools/perf-budget.json does.
// Warnings (plain colour materials in a new file) are only printed.
//
// It runs in the perf check, and by itself on every pull request (.github/workflows/light-lint.yml). Node 20 or later,
// nothing to install.

import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';
import { bodyPicture } from './bake/car-ktx2.mjs';
import { stale as staleParked } from './bake/parked-lods.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = path.join(ROOT, 'tools', 'light-lint-baseline.json');
const UPDATE = process.argv.includes('--update');
const rel = (f) => path.relative(ROOT, f).split(path.sep).join('/');

function walk(dir, test, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const f = path.join(dir, e.name);
    if (e.isDirectory()) { if (e.name !== 'node_modules' && !e.name.startsWith('.')) walk(f, test, out); } else if (test(f)) out.push(f);
  }
  return out;
}

// the source with comments and the insides of strings blanked out (lengths kept), so a rule never matches a comment
function code(s) {
  const o = s.split('');
  const blank = (a, b) => { for (let i = a; i < b; i++) if (o[i] !== '\n') o[i] = ' '; };
  for (let k = 0; k < s.length; k++) {
    const c = s[k], n = s[k + 1];
    if (c === '/' && n === '/') { const e = s.indexOf('\n', k); const end = e < 0 ? s.length : e; blank(k, end); k = end; continue; }
    if (c === '/' && n === '*') { const e = s.indexOf('*/', k + 2); const end = e < 0 ? s.length : e + 2; blank(k, end); k = end - 1; continue; }
    if (c === '"' || c === "'") { let j = k + 1; for (; j < s.length && s[j] !== c && s[j] !== '\n'; j++) if (s[j] === '\\') j++; blank(k + 1, j); k = j; continue; }
    if (c === '`') { let j = k + 1; for (; j < s.length && s[j] !== '`'; j++) { if (s[j] === '\\') j++; else if (s[j] === '$' && s[j + 1] === '{') { let d = 0; for (; j < s.length; j++) { if (s[j] === '{') d++; else if (s[j] === '}' && !--d) break; } } } k = j; continue; }
  }
  return o.join('');
}

// a function's whole text, from `function name(` to its closing brace (on the blanked source, so braces in strings do not count)
function fnText(src, blanked, at) {
  let k = blanked.indexOf('{', blanked.indexOf(')', at)), d = 0;
  for (; k < blanked.length; k++) { if (blanked[k] === '{') d++; else if (blanked[k] === '}' && !--d) break; }
  return src.slice(at, k + 1);
}

// V8's bytecode for one function, compiled whole in Node (the same engine as Chrome; Node reads 2 to 4 % over Chrome's
// figure for substep and moved): a function over 60 KB is never optimised (61,440 bytes, max_optimized_bytecode_size)
// the functions that run every frame or every physics step, by name (a new one of that kind is named so, or added here)
const HOT = /^(frame|driveCam|substep|moved|step|tick|update\w*|on\w*Frame|wallContacts|wheelGround)$/;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'light-lint-'));
function bytecodeKB(name, text) {
  const f = path.join(tmp, `${name}.mjs`);
  fs.writeFileSync(f, text.replace(/^async\s+/, 'async '));
  try {
    const out = execFileSync(process.execPath, ['--no-lazy', '--print-bytecode', `--print-bytecode-filter=${name}`, f], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 1 << 28 });
    const m = out.match(/Bytecode length: (\d+)/);
    return m ? +m[1] / 1024 : null;
  } catch { return null; }
}

const SRC = walk(path.join(ROOT, 'src'), (f) => f.endsWith('.js'));
const found = {};          // rule -> file -> count
const notes = [];          // lines printed whatever happens
const hard = [];           // fails with no baseline
const warn = [];
const add = (rule, file, n = 1) => { if (!n) return; ((found[rule] ||= {})[file] = (found[rule][file] || 0) + n); };
const count = (s, re) => (s.match(re) || []).length;

const RULES = {
  'one-frame-build': 'A place that builds itself when the car comes near, all in one frame: give its build() to the work queue as a generator (jobs.add(function* () { ... yield ... }), the built flag set before jobs.add; see baeristreet.js, kaluri.js). Freeze frames of 20 Nov.',
  'send-behind-warmer': 'renderer.initTexture outside main.js (sendTex), warm.js and phonetex.js: a picture goes to the card through sendTex / jobs.upload, or a phone skips its small copy (29 Nov).',
  'compile-in-frame': 'renderer.compile outside warm.js: new programs are made ahead by the warmer (warm.scope, compileAsync), never in a frame (the iPhone shader freezes of 24 Nov).',
  'fixed-big-canvas': 'A canvas side of 1024 pixels or more written as a number: size painted canvases with paintScale() (0.6 on phones, 0.45 on a tight iPhone), share an atlas. A 2048x2048 canvas is 16 MB on the page and again on the card.',
  'window-size': 'The renderer or the camera sized from innerWidth/innerHeight: the picture\'s size comes from fitView in main.js only (29 Nov).',
  'loose-picture': 'A picture file of over a megapixel in public/ with no .ktx2 beside it: pack it for the card (tools/bake/ortho-ktx2.mjs, basisu) or make it smaller. A JPG is 4 bytes a pixel on the card; KTX2 ETC1S an eighth to a quarter.',
  'cut-out-of-file': 'A piece cut out of a picture by createImageBitmap(file, x, y, w, h): given a file, each call unpacks the whole of it anew, and Safari\'s engine keeps every one of those as long as the piece is there (the towns\' plants: 60 MB of an iPhone\'s page for the 1.7 it draws, 26 Dec). Unpack the file once, cut the pieces out of that and close it: src/world/leafpic.js.',
  'own-unzip': 'A packed file opened by a DecompressionStream of its own: `await unzipped(buf)` of src/unzip.js does it, one file after another, and lets every piece go at once. The short way has each file four times over in an iPhone\'s browser, and all that came together (130 MB in the middle of a jump into Riga\'s Old Town, 2 Jan 2027).',
  'model-pictures': 'A GLB\'s pictures over its 16 Dec total (a new model: over 6.5 megapixels, or a picture over 2048 on a side). A car body is one 2048 picture and small ones (the car skill); every megapixel is 4 MB on a phone\'s card, and twice while it is unpacked.',
};

for (const f of SRC) {
  const r = rel(f), s = fs.readFileSync(f, 'utf8'), b = code(s);
  // a place's one-frame build: a `built` flag, something added to the scene, no work queue and no generator
  if (/\bbuilt\s*=\s*true\b/.test(b) && /\.add\(/.test(b) && !/\bjobs\.add\(/.test(b) && !/function\s*\*/.test(b)) add('one-frame-build', r);
  if (!['src/main.js', 'src/warm.js', 'src/world/phonetex.js'].includes(r)) add('send-behind-warmer', r, count(b, /\.initTexture\(/g));
  if (r !== 'src/warm.js') add('compile-in-frame', r, count(b, /\brenderer\.compile\(/g));
  add('fixed-big-canvas', r, count(b, /\.(?:width|height)\s*=\s*(?:\d{5,}|[1-9]\d{3})\s*[;,)\n]/g) + count(b, /new OffscreenCanvas\(\s*[1-9]\d{3}\b/g) + count(b, /\bcanvas\(\s*[1-9]\d{3}\s*[,)]/g));
  if (r !== 'src/world/leafpic.js') add('cut-out-of-file', r, count(b, /\bcreateImageBitmap\((?:[^,(){}]|\([^()]*\))+(?:,(?:[^,(){}]|\([^()]*\))+){4}/g));
  // (replay.js opens one short replay, baked.js is the car worker's and its text stands for the parked cars' files)
  if (!['src/unzip.js', 'src/race/replay.js', 'src/cars/models/legends/baked.js'].includes(r)) add('own-unzip', r, count(b, /\bnew DecompressionStream\(/g));
  if (r !== 'src/main.js') add('window-size', r, count(b, /setSize\([^)]*\binner(?:Width|Height)/g) + count(b, /\.aspect\s*=\s*[^;\n]*\binner(?:Width|Height)/g));
  // functions too big for the browser's fast code (any named function whose text is long enough to come near)
  for (const m of b.matchAll(/\b(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(/g)) {
    const text = fnText(s, b, m.index);
    if (text.length < 24000) continue;           // about 15 KB of bytecode: far from the line
    const kb = bytecodeKB(m[1], text);
    if (kb == null) { notes.push(`  (could not compile ${m[1]} in ${r} by itself to weigh it)`); continue; }
    const line = `  ${m[1]} (${r}): ${kb.toFixed(1)} KB of bytecode`;
    // only what runs every frame or every physics step matters (a place's build runs once: slower compilers are fine there)
    if (!HOT.test(m[1])) { if (kb > 58) notes.push(`${line} (runs once, so its size costs nothing in a frame)`); continue; }
    if (kb > 58) hard.push(`${line}: over 58 KB. V8 gives a function over 60 KB to none but its simpler compilers. Move a whole section into a function of its own (CLAUDE.md, "The page's busiest code").`);
    else if (kb > 50) warn.push(`${line}: near the 58 KB line. Add nothing to it; a new thing is a function of its own that it calls.`);
    else if (kb > 20) notes.push(line);
  }
  // a new file's plain materials (only a colour, no picture, no colours of its own): a warning, see "Nuance, light"
  const plain = [...b.matchAll(/new THREE\.Mesh(?:Standard|Lambert|Phong)Material\(\{([^}]*)\}/g)].filter((m) => !/\b(map|vertexColors)\b/.test(m[1])).length;
  if (plain >= 3 && !/\b(grainy|grainMap|pixelSheet|painter|paintTexture|paintWall|onBeforeCompile|vertexColors|\.map\s*=)\b/.test(b)) found['~plain'] = { ...(found['~plain'] || {}), [r]: plain };
}

// pictures in public/: a ground photo must have its packed copy (KTX2 since 15 Dec), and any other big picture should
function imageSize(f) {
  const fd = fs.openSync(f, 'r'), buf = Buffer.alloc(65536), n = fs.readSync(fd, buf, 0, buf.length, 0); fs.closeSync(fd);
  if (buf.readUInt32BE(0) === 0x89504e47) return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
  if (buf[0] === 0xff && buf[1] === 0xd8) {
    for (let p = 2; p + 9 < n;) { const m = buf[p + 1], L = buf.readUInt16BE(p + 2); if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return [buf.readUInt16BE(p + 7), buf.readUInt16BE(p + 5)]; p += 2 + L; }
  }
  return null;
}
const PUB = path.join(ROOT, 'public');
for (const dir of walk(PUB, (f) => path.basename(f) === 'meta.json').map(path.dirname)) {
  const ortho = path.join(dir, 'ortho');
  if (!fs.existsSync(ortho)) continue;
  const meta = JSON.parse(fs.readFileSync(path.join(dir, 'meta.json'), 'utf8'));
  const jpgs = fs.readdirSync(ortho).filter((x) => x.endsWith('.jpg'));
  const bare = jpgs.filter((x) => !fs.existsSync(path.join(ortho, x.replace(/\.jpg$/, '.ktx2'))));
  const where = rel(ortho);
  if (!meta.ortho?.ktx2) hard.push(`  ${rel(dir)}/meta.json: ortho.ktx2 is not set, so every ground photo goes to the card as a JPG (5.6 MB a tile where KTX2 is 0.7 to 1.4). Run tools/bake/ortho-ktx2.mjs ${where}.`);
  if (bare.length) hard.push(`  ${where}: ${bare.length} of ${jpgs.length} ground photos without a .ktx2 (${bare.slice(0, 3).join(', ')}...). Run tools/bake/ortho-ktx2.mjs ${where} after every ortho bake.`);
  if (jpgs.includes('overview.jpg') && !fs.existsSync(path.join(ortho, 'overview.ktx2'))) hard.push(`  ${where}/overview.jpg has no overview.ktx2 (a computer draws the far ground from it: Tartu's 69 MB on the card is 22 packed). tools/bake/ortho-ktx2.mjs makes it.`);
}
for (const f of walk(PUB, (x) => /\.(png|jpe?g|webp)$/i.test(x))) {
  const r = rel(f);
  if (/\/ortho\//.test(r) || /\/(mly|photos?)\//.test(r) || /menu-still|load-still|icon|favicon|og-|share/.test(r)) continue;   // ground photos above; street photos and page pictures are not drawn on the card whole
  const sz = imageSize(f);
  if (sz && sz[0] * sz[1] > 1.05e6 && !fs.existsSync(f.replace(/\.\w+$/, '.ktx2'))) add('loose-picture', r);
}
// a car body's packed picture (17 Dec 2026): made from the GLB's body picture as it is now, or the car wears its old paint
for (const f of walk(PUB, (x) => x.endsWith('.glb'))) {
  const k = f.replace(/\.glb$/, '.body.ktx2'), pic = bodyPicture(f), car = path.basename(f, '.glb');
  if (!pic) continue;
  const lf = path.join(path.dirname(f), 'body-ktx2.json'), list = fs.existsSync(lf) ? JSON.parse(fs.readFileSync(lf, 'utf8')) : {};
  if (!fs.existsSync(k)) hard.push(`  ${rel(f)}: no ${path.basename(k)} beside it (the body picture is 22 MB on the card as a JPG, 3 to 6 packed). Run node tools/bake/car-ktx2.mjs ${rel(f)}.`);
  else if (list[car] !== crypto.createHash('sha1').update(pic.bytes).digest('hex')) hard.push(`  ${rel(f)}: its body picture changed since ${path.basename(k)} was made, so the game would show the old one. Run node tools/bake/car-ktx2.mjs ${rel(f)}.`);
  const back = f.replace(/\.glb$/, '.rear.json');               // (the finer picture of its back, where it has one: made from the same body)
  if (fs.existsSync(back) && JSON.parse(fs.readFileSync(back, 'utf8')).of !== crypto.createHash('sha1').update(pic.bytes).digest('hex')) hard.push(`  ${rel(f)}: its body changed since ${path.basename(back)} was made. Run tools/cars/${car === 'gt3rs' ? 'gt3rs/rear.py' : 'rear/cars.py'} again (its head says how).`);
}
// pictures inside models (GLB): their megapixels
for (const f of walk(PUB, (x) => x.endsWith('.glb'))) {
  const r = rel(f), buf = fs.readFileSync(f), jl = buf.readUInt32LE(12), j = JSON.parse(buf.subarray(20, 20 + jl).toString()), bin = 20 + jl + 8;
  let mp = 0, side = 0;
  for (const im of j.images || []) {
    if (im.bufferView == null) continue;
    const bv = j.bufferViews[im.bufferView], o = bin + (bv.byteOffset || 0), s = buf.subarray(o, o + bv.byteLength);
    let w = 0, h = 0;
    if (s.readUInt32BE(0) === 0x89504e47) { w = s.readUInt32BE(16); h = s.readUInt32BE(20); }
    else if (s[0] === 0xff) { for (let p = 2; p + 9 < s.length;) { const m = s[p + 1], L = s.readUInt16BE(p + 2); if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) { h = s.readUInt16BE(p + 5); w = s.readUInt16BE(p + 7); break; } p += 2 + L; } }
    mp += w * h / 1e6; side = Math.max(side, w, h);
  }
  if (side > 2048) hard.push(`  ${r}: a picture of ${side} pixels on a side. 2048 at most (the car skill: one 2048 body picture).`);
  // counted in tenths of a megapixel, so the baseline's figure is the model's own total
  add('model-pictures', r, Math.round(mp * 10));
}

// the parked cars' far forms for phones, a file a kind (24 Dec 2026), made from the model as its source has it now, or a car is another one from
// afar than close up
for (const k of staleParked()) hard.push(`  public/data/parked/${k}.bin: missing, or that car's model changed since it was made. Run node tools/bake/parked-lods.mjs ${k} (dev server, some seconds) and commit it with tools/bake/parked-lods.json.`);

// a phone's file of each picture of leaves (26 Dec 2026), made from the picture as it is now, or a phone draws the plants of before
try {
  for (const [f, was] of Object.entries(JSON.parse(fs.readFileSync(path.join(PUB, 'data', 'leaf-small.json'), 'utf8')))) {
    const now = crypto.createHash('sha1').update(fs.readFileSync(path.join(ROOT, f))).digest('hex');
    if (now !== was || !fs.existsSync(path.join(ROOT, f.replace(/\.webp$/, '-s.webp')))) hard.push(`  ${f}: changed since its phone's file (-s.webp) was made, or that is missing. Run python3 tools/bake/leaf-small.py and commit what it writes.`);
  }
} catch (e) { hard.push(`  public/data/leaf-small.json not read (${e.message}): python3 tools/bake/leaf-small.py writes it.`); }

// every track the perf check drives has its two budget lines (12 Dec: without them the check stops after 1.5 h of driving);
// one driven as a phone alone (its entry ends in 'phone') has the phone's
try {
  const pb = fs.readFileSync(path.join(ROOT, 'tools', 'perf-budget.cjs'), 'utf8');
  const budget = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'perf-budget.json'), 'utf8'));
  const block = pb.match(/const TRACK_DRIVES = \[([\s\S]*?)\n\];/);
  for (const [, who, rest] of block ? block[1].matchAll(/\[\s*'([^']+)'([^\]]*)/g) : []) {
    for (const k of /'phone'\s*$/.test(rest) ? [who + 'Phone'] : [who, who + 'Phone']) if (!budget.drive?.[k]) hard.push(`  tools/perf-budget.json: no drive.${k} for the track '${who}' in TRACK_DRIVES (a new track gets <name> and <name>Phone under drive, or the perf check stops in its summary after an hour and a half).`);
  }
} catch (e) { notes.push(`  (TRACK_DRIVES not read: ${e.message})`); }

fs.rmSync(tmp, { recursive: true, force: true });

// ---- against the baseline
const plainNew = found['~plain'] || {};
delete found['~plain'];
if (UPDATE) {
  const out = { _note: 'What each file had of each rule of tools/light-lint.mjs when this was written. A file may not have more, a new file none. Write it again (node tools/light-lint.mjs --update) when a figure comes down; raising one needs the reason in the commit.' };
  for (const k of Object.keys(RULES)) out[k] = Object.fromEntries(Object.entries(found[k] || {}).sort());
  out._files = SRC.map(rel).sort();       // the files that stood then (a new one is warned of its plain materials)
  fs.writeFileSync(BASE, JSON.stringify(out, null, 1) + '\n');
  console.log(`light-lint: baseline written to ${rel(BASE)}`);
}
const base = fs.existsSync(BASE) ? JSON.parse(fs.readFileSync(BASE, 'utf8')) : {};
const over = [];
for (const [rule, files] of Object.entries(found)) {
  for (const [file, n] of Object.entries(files)) {
    const was = base[rule]?.[file] ?? (rule === 'model-pictures' ? 65 : 0);
    if (n > was) over.push({ rule, file, n, was });
  }
}
for (const [file, n] of Object.entries(plainNew)) if (!(base._files || []).includes(file)) warn.push(`  ${file}: ${n} plain colour materials and no grain. Big surfaces get nuance the light way (CLAUDE.md "Nuance, light": src/world/grain.js, pixelSheet, the shader's noise).`);

if (notes.length) console.log('Biggest functions (V8 bytecode, Node):\n' + notes.join('\n'));
if (warn.length) console.log('\nWarnings:\n' + warn.join('\n'));
if (!over.length && !hard.length) { console.log('\nlight-lint: OK (nothing heavier than the baseline)'); process.exit(0); }
console.log('\nlight-lint: NOT LIGHT');
for (const h of hard) console.log(h);
const byRule = {};
for (const o of over) (byRule[o.rule] ||= []).push(o);
for (const [rule, list] of Object.entries(byRule)) {
  console.log(`\n${rule}: ${RULES[rule]}`);
  for (const o of list) console.log(rule === 'model-pictures' ? `  ${o.file}: ${(o.n / 10).toFixed(1)} megapixels, was ${(o.was / 10).toFixed(1)}` : `  ${o.file}: ${o.n}${o.was ? `, was ${o.was}` : ' (new)'}`);
}
console.log('\nOld code passes as it stood on 16 Dec (tools/light-lint-baseline.json); this is new. If it truly must be so, write the');
console.log('baseline again with --update and give the reason in the commit.');
process.exit(1);
