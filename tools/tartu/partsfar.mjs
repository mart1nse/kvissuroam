// The far form of the parts on the houses (tools/tartu/blender/parts of public/data/tartu/bake/houseparts.bin; Martin, 23 Dec
// 2026, of ten ideas for Pärnu: "Do 1 2 3 4 5 6 7 8 10", the seventh simpler balconies and glass porches past 60 m): a balcony's
// 306 triangles are 4 to 5 cm steps of rails, slabs and frames, a pixel at 60 m. Its far form is the same corners in a list that
// moves nothing more than ERR (src/cars/lighten.js), and the shade that a picture lays on the near one is its corners' own: a
// corner's part of the picture says nothing between corners that were not neighbours.
//   node tools/tartu/partsfar.mjs [public/data/tartu/bake/houseparts]      after every bake of the parts
// Writes <that>-far.bin: how many bytes the near file has (another bake than this one's is not mixed with it: src/world/partkit.js),
// how many units; for each its number, its corners, and the corners as the near file has them.
import fs from 'node:fs';
import sharp from 'sharp';
import { lighten, lightenReady } from '../../src/cars/lighten.js';

const base = process.argv[2] || 'public/data/tartu/bake/houseparts';
const ERR = +(process.env.ERR || 0.05), MANY = 200;             // (m; the triangles from which a part is worth a second form)
await lightenReady();
const near = fs.readFileSync(`${base}.bin`), { data: ao, info } = await sharp(`${base}-ao.png`).greyscale().raw().toBuffer({ resolveWithObject: true });
const shade = (u, v) => { const x = Math.min(info.width - 1, Math.floor(u * info.width)), y = Math.min(info.height - 1, Math.floor((1 - v) * info.height)); return ao[(y * info.width + x) * info.channels] / 255; };
const out = [], head = Buffer.alloc(8);
let units = 0;
for (let k = 0, o = 4, all = near.readUInt32LE(0); k < all; k++) {
  const n = near.readUInt32LE(o), at = o + 4;
  o = at + n * 20;
  if (n / 3 < MANY) continue;
  const pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3), key = new Float32Array(n * 2), lit = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const b = at + i * 20;
    for (let q = 0; q < 3; q++) { pos[i * 3 + q] = near.readInt16LE(b + q * 2) * 0.005; nrm[i * 3 + q] = near.readInt8(b + 8 + q) / 127; }
    // (a colour is a material here: corners of two are never one)
    key[i * 2] = near.readUInt16LE(b + 12) / 65536; key[i * 2 + 1] = near.readUInt16LE(b + 14) / 65536;
  }
  for (let t = 0; t < n; t += 3) {
    const uv = [0, 1, 2].map((q) => [near.readUInt16LE(at + (t + q) * 20 + 16) / 65535, near.readUInt16LE(at + (t + q) * 20 + 18) / 65535]);
    // (the face's shade, at seven places of it, a little nearer its corner for each)
    const mid = [0, 1].map((c) => (uv[0][c] + uv[1][c] + uv[2][c]) / 3);
    for (let q = 0; q < 3; q++) { let s = 0; for (const f of [0, 0.3, 0.6]) s += shade(mid[0] + (uv[q][0] - mid[0]) * f, mid[1] + (uv[q][1] - mid[1]) * f); lit[t + q] = s / 3; }
  }
  const list = lighten({ pos, nrm, uv: key, list: null, err: ERR, lean: 0.03, prune: true });
  if (list.length > n * 0.7) continue;
  // (the shade of a corner: the mean of all that stand at its place and face its way)
  const same = new Map(), id = (i) => `${[0, 1, 2].map((q) => Math.round(pos[i * 3 + q] * 200)).join()} ${[0, 1, 2].map((q) => Math.round(nrm[i * 3 + q] * 2)).join()} ${key[i * 2]} ${key[i * 2 + 1]}`;
  for (let i = 0; i < n; i++) { const e = same.get(id(i)) || [0, 0]; e[0] += lit[i]; e[1]++; same.set(id(i), e); }
  const b = Buffer.alloc(8 + list.length * 20);
  b.writeUInt32LE(k, 0); b.writeUInt32LE(list.length, 4);
  for (let j = 0; j < list.length; j++) {
    const i = list[j], q = 8 + j * 20, [s, m] = same.get(id(i));
    near.copy(b, q, at + i * 20, at + i * 20 + 20);
    // (where a near corner has its place in the picture, a far one has its light, below nothing so that the program knows)
    b.writeInt16LE(-Math.max(1, Math.round((0.28 + 0.72 * s / m) * 32767)), q + 16); b.writeInt16LE(0, q + 18);
  }
  out.push(b); units++;
  console.log(`unit ${k}: ${n / 3} triangles, far ${list.length / 3}`);
}
head.writeUInt32LE(near.length, 0); head.writeUInt32LE(units, 4);
fs.writeFileSync(`${base}-far.bin`, Buffer.concat([head, ...out]));
