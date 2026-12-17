// A scanned car's body picture as KTX2 (Basis Universal ETC1S) beside its GLB (Martin, 17 Dec 2026, of the night's ideas:
// "smaller car body pictures"). The body's 2048 x 2048 JPG went to the graphics card as 4 bytes a pixel with its mipmaps,
// 22 MB for each kind of car on the page (the player's, the parked ones', other players'); as ETC1S it is turned in a
// worker into what the device's card reads packed, 2.8 MB (BC1, ETC) to 5.6 (BC7) with its mipmaps baked in, and the
// file is about the JPG's size. At quality 255 the picture is 41 dB in brightness from the JPG, its worst block the
// same to the eye at twice its size. src/cars/models/glbbody.js puts it on the body in place of the GLB's own JPG (which
// stays the fallback, ?carktx=0).
//
//   node tools/bake/car-ktx2.mjs public/models/*.glb [--force]
//
// Each GLB's material named `body` or ending in `body` gives its base colour picture, written as <car>.body.ktx2 next to
// the GLB, and the picture's hash in public/models/body-ktx2.json (only where the hash changed: tools/light-lint.mjs
// fails a GLB whose body picture is not the one its KTX2 was made from, or the car would wear its old paint). Not flipped: a glTF picture goes to the card as it is stored.
// A new car (the car skill) runs it once its GLB is final. Needs basisu, as tools/bake/ortho-ktx2.mjs says.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';

const args = process.argv.slice(2), force = args.includes('--force');
const files = args.filter((a) => !a.startsWith('--'));
const BASISU = process.env.BASISU || 'basisu';
const MAIN = !!process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname);
if (MAIN && !files.length) { console.error('usage: node tools/bake/car-ktx2.mjs <car.glb> ...'); process.exit(1); }

// (the GLB's JSON and its binary chunk)
function readGlb(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32LE(0) !== 0x46546c67) throw new Error(`${file}: not a GLB`);
  let o = 12, json = null, bin = null;
  while (o < b.length) {
    const len = b.readUInt32LE(o), type = b.readUInt32LE(o + 4);
    if (type === 0x4e4f534a) json = JSON.parse(b.subarray(o + 8, o + 8 + len).toString('utf8'));
    else if (type === 0x004e4942) bin = b.subarray(o + 8, o + 8 + len);
    o += 8 + len;
  }
  return { json, bin };
}

const listOf = (f) => path.join(path.dirname(f), 'body-ktx2.json');
const lists = new Map();
const list = (f) => { const l = listOf(f); if (!lists.has(l)) lists.set(l, fs.existsSync(l) ? JSON.parse(fs.readFileSync(l, 'utf8')) : {}); return lists.get(l); };
// (the body's base colour picture: its bytes and the file kind; tools/light-lint.mjs reads it the same way)
export function bodyPicture(f) {
  const { json, bin } = readGlb(f);
  const mat = (json.materials || []).find((m) => /body$/.test(m.name || ''));
  const ti = mat?.pbrMetallicRoughness?.baseColorTexture?.index;
  if (ti === undefined) return null;
  const img = json.images[json.textures[ti].source], bv = json.bufferViews[img.bufferView];
  return { bytes: bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength), ext: img.mimeType === 'image/png' ? '.png' : '.jpg' };
}

if (MAIN) {
for (const f of files) {
  const out = f.replace(/\.glb$/, '.body.ktx2'), car = path.basename(f, '.glb');
  const pic = bodyPicture(f);
  if (!pic) { console.log(`${path.basename(f)}: no body picture`); continue; }
  const hash = crypto.createHash('sha1').update(pic.bytes).digest('hex');
  if (!force && fs.existsSync(out) && list(f)[car] === hash) { console.log(`${path.basename(out)}: up to date`); continue; }
  const tmp = path.join(os.tmpdir(), `car-ktx2-${process.pid}-${car}${pic.ext}`);
  fs.writeFileSync(tmp, pic.bytes);
  const r = spawnSync(BASISU, ['-q', '255', '-comp_level', '2', '-mipmap', '-srgb', '-ktx2', tmp, '-output_file', out], { encoding: 'utf8' });
  fs.rmSync(tmp, { force: true });
  if (r.status !== 0) { console.error(`${path.basename(f)}: basisu failed\n${r.stdout}\n${r.stderr}`); process.exitCode = 1; continue; }
  list(f)[car] = hash;
  console.log(`${path.basename(out)}: ${Math.round(fs.statSync(out).size / 1024)} KB (picture in the GLB ${Math.round(pic.bytes.length / 1024)} KB)`);
}
}
for (const [l, v] of lists) fs.writeFileSync(l, JSON.stringify(Object.fromEntries(Object.entries(v).sort()), null, 1) + '\n');
