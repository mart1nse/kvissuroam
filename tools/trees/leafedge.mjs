// The leaves that the trees' shade ends in (src/world/leafedge.js), drawn by themselves: what a shade looks like that goes from none to whole over the picture's width,
// one row for each of the four kinds (broad, small, spruce, pine), and how even the picture's figures are (every tenth of them should hold a tenth of the ground, or the shade's edge
// would be darker or lighter than the crown says).
//
//   node tools/trees/leafedge.mjs out.png [points a side: 512, a phone's 256]
import fs from 'node:fs';
import zlib from 'node:zlib';
import { leafSheet, LEAF_M } from '../../src/world/leafedge.js';

const out = process.argv[2], N = Number(process.argv[3]) || 512;
if (!out) { console.error('node tools/trees/leafedge.mjs out.png [points]'); process.exit(1); }
const t0 = performance.now(), a = leafSheet(N);
console.log(`${N} x ${N} points over ${LEAF_M} m in ${Math.round(performance.now() - t0)} ms`);
const names = ['broad', 'small', 'spruce', 'pine'], W = N * 2, H = N / 2, px = Buffer.alloc((W + 1) * H * 4);
for (let k = 0; k < 4; k++) {
  const tenths = new Array(10).fill(0);
  for (let i = k; i < a.length; i += 4) tenths[Math.min(9, a[i] * 10 / 256 | 0)]++;
  console.log(names[k].padEnd(7), tenths.map((n) => (n * 10 / N / N).toFixed(2)).join(' '));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const share = x / (W - 1) * 1.2 - 0.1, leaf = a[(y * N + (x % N)) * 4 + k] / 255, s = Math.min(1, Math.max(0, (share - leaf) / 0.08 + 0.5));
    px[(k * H + y) * (W + 1) + 1 + x] = 210 - 150 * s;
  }
}
const crc = (b) => zlib.crc32(b), piece = (name, data) => { const b = Buffer.concat([Buffer.from(name), data]), o = Buffer.alloc(8 + data.length + 4); o.writeUInt32BE(data.length, 0); b.copy(o, 4); o.writeUInt32BE(crc(b), 8 + data.length); return o; };
const head = Buffer.alloc(13); head.writeUInt32BE(W, 0); head.writeUInt32BE(H * 4, 4); head[8] = 8;
fs.writeFileSync(out, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), piece('IHDR', head), piece('IDAT', zlib.deflateSync(px)), piece('IEND', Buffer.alloc(0))]));
