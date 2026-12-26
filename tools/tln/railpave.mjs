// How far a tram's own strip stands over the street: the city's base map has much of Tallinn's as a raised pavement with a kerb round it (src/world/tln/pave.js lifts it
// 12 cm). The game lays the rails 330 m ahead of the car and the pavements 230 m, so the rails cannot ask the ground: their lift is worked out here, from the
// pavements' own triangles, and kept with the tracks: rails.json's `k`, a figure (centimetres, base 36) every 2 m along each track, '' where it lies level with the street.
//
//     node tools/tln/railpave.mjs        (15 s; after rails.py or pave.py, before tools/riga/lines-heights.mjs)
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ShapeUtils } from 'three';
import { S, G, G0, TILE, feelAt, wholeTile } from '../../src/world/tln/pavetile.js';

const DATA = join(dirname(fileURLToPath(import.meta.url)), '../../public/data/tln'), FILE = join(DATA, 'rails.json'), HAS = new Set(JSON.parse(readFileSync(join(DATA, '../../../src/world/tln/pavelist.json'), 'utf8')));
const RAIL = 0.567, STEP = 2, ASPHALT = 4, DECK = 16;
const flat = new Uint16Array((G + 1) * (G + 1)), squares = new Map();

// a tile's rise for a wheel, on level ground
function tile(x, z) {
  const sx = Math.floor((x - G0) / S), sz = Math.floor((z - G0) / S), key = `${sx}_${sz}`;
  if (!squares.has(key)) {
    const tiles = new Map();
    if (HAS.has(key)) {
      const f = readFileSync(join(DATA, 'pave', `${key}.bin`)), b = f.buffer.slice(f.byteOffset, f.byteOffset + f.byteLength), v = new DataView(b);
      let o = 4;
      for (let i = v.getUint16(0, true); i > 0; i--) o += 2 + v.getUint16(o, true) * 4;
      let n = v.getUint16(o, true);
      for (o += 2; n > 0; n--) { const end = o + 14 + v.getUint32(o + 10, true); tiles.set(v.getUint8(o) * 4 + v.getUint8(o + 1), { bytes: b.slice(o, end), feel: null }); o = end; }
    }
    squares.set(key, tiles);
  }
  const ox = Math.floor((x - G0) / TILE) * TILE + G0, oz = Math.floor((z - G0) / TILE) * TILE + G0, t = squares.get(key).get((ox - G0 - sx * S) / TILE * 4 + (oz - G0 - sz * S) / TILE);
  if (!t) return 0;
  t.feel ||= wholeTile({ bytes: t.bytes, H: flat, hs: 1, hoff: 0, ox, oz, stride: 1 }, ShapeUtils.triangulateShape).feel;
  return feelAt(t.feel, x - ox, z - oz);
}

const R = JSON.parse(readFileSync(FILE, 'utf8'));
let up = 0, all = 0;
R.k = R.t.map((t) => {
  if ((t[0] & 15) < ASPHALT || t[0] & DECK) return '';
  const x = [], z = [], s = [];
  for (let i = 1, a = 0, b = 0; i < t.length; i += 2) { a += t[i]; b += t[i + 1]; x.push(a / 10); z.push(b / 10); s.push(x.length > 1 ? s[s.length - 1] + Math.hypot(a / 10 - x[x.length - 2], b / 10 - z[z.length - 2]) : 0); }
  const long = s[s.length - 1], n = Math.max(1, Math.round(long / STEP)), out = [];
  for (let e = 0, i = 0; e <= n; e++) {
    const q = long * e / n;
    while (i + 2 < s.length && s[i + 1] < q) i++;
    const L = s[i + 1] - s[i] || 1, f = (q - s[i]) / L, tx = (x[i + 1] - x[i]) / L, tz = (z[i + 1] - z[i]) / L, px = x[i] + (x[i + 1] - x[i]) * f, pz = z[i] + (z[i + 1] - z[i]) * f;
    // (what most of the strip stands on: a kerb that only its edge touches does not lift it)
    const h = [-RAIL, 0, RAIL].map((o) => tile(px - tz * o, pz + tx * o)).sort((a, b) => a - b)[1];
    out.push(Math.round(h * 100)); all++; if (h > 0.03) up++;
  }
  return out.some((v) => v) ? out.map((v) => v.toString(36)).join('') : '';
});
writeFileSync(FILE, JSON.stringify(R));
console.log(`${up * STEP} m of ${all * STEP} m of tram track stand over the street; ${R.k.filter(Boolean).length} of ${R.t.length} tracks`);
