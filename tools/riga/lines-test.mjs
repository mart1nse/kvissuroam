// No two of Riga's trams or trains may be within reach of one another in any second of their round, and all of them keep to their rails.
//   node tools/riga/lines-test.mjs        (some 10 s, no page; city=tln Tallinn's)
import fs from 'node:fs';
import { Line } from '../../src/world/riga/timetable.js';

const TLN = process.argv.includes('city=tln'), read = (f) => JSON.parse(fs.readFileSync(new URL(`../../public/data/${TLN ? 'tln' : 'riga'}/${f}`, import.meta.url)));
const lines = read(TLN ? 'tramlines.json' : 'lines.json').map((d) => new Line(d));
const all = lines.reduce((m, l) => { const g = (a, b) => (b ? g(b, a % b) : a); return m * l.every / g(m, l.every); }, 1);
let bad = 0;
const fail = (s) => { if (bad++ < 20) console.log('FAIL', s); };

// the drawn tracks, a point every metre
const cell = (x, z) => Math.floor(x / 4) * 100003 + Math.floor(z / 4), rails = new Map();
for (const t of read('rails.json').t) {
  let x = t[1] / 10, z = t[2] / 10;
  for (let i = 3; i < t.length; i += 2) {
    const u = x + t[i] / 10, w = z + t[i + 1] / 10, n = Math.max(1, Math.ceil(Math.hypot(u - x, w - z)));
    for (let k = 0; k <= n; k++) { const p = x + (u - x) * k / n, q = z + (w - z) * k / n, c = cell(p, q); if (!rails.has(c)) rails.set(c, []); rails.get(c).push(p, q); }
    x = u; z = w;
  }
}
const o = [0, 0, 0];
for (const l of lines) {
  let far = 0, step = 0, was = null;
  for (let s = 0; s < l.metres; s += 2) {
    l.place(s, o, 0);
    let d = 99;
    for (let i = -1; i < 2; i++) for (let k = -1; k < 2; k++) { const c = rails.get(cell(o[0] + i * 4, o[2] + k * 4)); if (c) for (let j = 0; j < c.length; j += 2) d = Math.min(d, Math.hypot(c[j] - o[0], c[j + 1] - o[2])); }
    far = Math.max(far, d);
    if (d > 0.8) fail(`line ${l.ref} is ${d.toFixed(2)} m off the rails at ${o[0].toFixed(0)}, ${o[2].toFixed(0)}`);
    if (was != null) step = Math.max(step, Math.abs(o[1] - was) / 2);
    was = o[1];
  }
  console.log(`line ${l.ref}: ${(l.metres / 1000).toFixed(1)} km, ${l.count} of them, one every ${l.every} s; ${far.toFixed(2)} m off the rails at most, ${(step * 100).toFixed(1)} % the steepest`);
}

// every second of the round: a point every 1.5 m of each of them
let near = 9;
for (let now = 0; now < all; now++) {
  const at = new Map();
  let id = 0;
  for (const l of lines) for (let k = 0; k < l.count; k++) {
    id++;
    const s = l.along(k, now);
    if (s < 0) continue;
    for (let q = 0; q <= (l.tram ? 30.5 : TLN ? 75 : 107); q += 1.5) {
      if (s - q < 0 && !l.closed) break;
      l.place(s - q, o, 0);
      for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) {
        const c = at.get(cell(o[0] + i * 4, o[2] + j * 4));
        if (c) for (let r = 0; r < c.length; r += 5) if (c[r + 2] !== id && Math.abs(c[r + 3] - o[1]) < 4) { const d = Math.hypot(c[r] - o[0], c[r + 1] - o[2]); if (d < near) near = d; if (d < 2.4) fail(`second ${now}: line ${l.ref} and line ${c[r + 4]} ${d.toFixed(2)} m apart at ${o[0].toFixed(0)}, ${o[2].toFixed(0)}`); }
      }
      const c = cell(o[0], o[2]);
      if (!at.has(c)) at.set(c, []);
      at.get(c).push(o[0], o[2], id, o[1], l.ref);
    }
  }
}
console.log(`${all} seconds: the nearest two middles are ${near.toFixed(2)} m apart`);
console.log(bad ? `${bad} FAILED` : 'all good');
process.exit(bad ? 1 : 0);
