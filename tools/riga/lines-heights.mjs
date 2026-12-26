// The height of every metre of Riga's tram and train lines (tools/riga/lines.py), from the world a car drives on: a street's own, a bridge's deck, a railway bridge's.
//   node tools/riga/lines-heights.mjs        (after lines.py ways: RIGA_SRC/work/lines-ways.json -> lines-heights.json; 20 s)
//   node tools/riga/lines-heights.mjs city=tln        (Tallinn's, after tools/tln/tramlines.py ways: TLN_SRC/work; its trains', after trainlines.py ways: file=train)
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { writeWorld } from '../world-node.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..'), TLN = process.argv.includes('city=tln'), DATA = join(root, 'public/data', TLN ? 'tln' : 'riga');
const FILE = process.argv.find((a) => a.startsWith('file='))?.slice(5) || 'lines';
const work = join(TLN ? process.env.TLN_SRC || '/tmp/tlnsrc' : process.env.RIGA_SRC || '/tmp/riga', 'work');
globalThis.fetch = async (name) => {
  let buf;
  try { buf = readFileSync(join(DATA, String(name).replace(/^data\//, ''))); } catch { return { ok: false }; }
  if (buf[0] === 0x1f && buf[1] === 0x8b) buf = gunzipSync(buf);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  return { ok: true, arrayBuffer: async () => ab, json: async () => JSON.parse(buf.toString('utf8')) };
};
const dir = mkdtempSync(join(tmpdir(), 'lr-'));
writeFileSync(join(dir, 'city.mjs'), `export const DATA = '', ATTACHED = '', TOWN_DATA = '', BORN_NEW = ${!TLN}, RIGA = ${!TLN}, TARTU = false, TOWN_GREEN = false;\n`);
writeFileSync(join(dir, 'jobs.mjs'), 'export const jobs = { add(f) { const g = f(); if (g && g.next) for (const _ of g); }, late: () => false };\n');
writeWorld(root, dir);
const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
const world = await loadWorldData();

const R = JSON.parse(readFileSync(join(DATA, 'rails.json'), 'utf8')), lines = JSON.parse(readFileSync(join(work, `${FILE}-ways.json`), 'utf8'));
// a railway's own bridge, as src/world/hel/rails.js reads it: its heights at even steps along the track
const own = new Map();
for (const [t, a, b, , , ...y] of R.b) { if (!own.has(t)) own.set(t, []); own.get(t).push({ a: a / 10, b: b / 10, y: y.map((v) => v / 100) }); }
const onBridge = (t, s) => {
  for (const D of own.get(t) || []) {
    if (s < D.a - 0.06 || s > D.b + 0.06) continue;
    const n = D.y.length - 1, f = Math.max(0, Math.min(n, (s - D.a) / (D.b - D.a || 1) * n)), i = Math.min(n - 1, Math.floor(f));
    return D.y[i] + (D.y[i + 1] - D.y[i]) * (f - i);
  }
  return NaN;
};
// (a tram's own strip over the street: tools/tln/railpave.mjs, as src/world/hel/rails.js reads it)
const long = R.t.map((t) => { let d = 0; for (let i = 3; i < t.length; i += 2) d += Math.hypot(t[i], t[i + 1]) / 10; return d; });
const lift = (t, s) => { const k = R.k?.[t]; if (!k) return 0; const n = k.length - 1, f = Math.max(0, Math.min(n, s / long[t] * n)), i = Math.min(n - 1, Math.floor(f)), u = parseInt(k[i], 36), v = parseInt(k[i + 1], 36); return (u + (v - u) * (f - i)) / 100; };
// (by squares, so each is loaded once)
const by = new Map();
lines.forEach((l, i) => l.p.forEach(([x, z], k) => { const key = `${Math.floor((x + 800) / 640)}_${Math.floor((z + 800) / 640)}`; if (!by.has(key)) by.set(key, []); by.get(key).push([i, k]); }));
const out = lines.map((l) => new Array(l.p.length)), kind = lines.map((l) => new Array(l.p.length));
let bridges = 0, decks = 0;
for (const list of by.values()) {
  const [i0, k0] = list[0], [x0, z0] = lines[i0].p[k0];
  await world.loadAround(x0, z0, 60);
  for (const [i, k] of list) {
    const L = lines[i], [x, z] = L.p[k], t = L.track[k];
    let y = onBridge(t, L.at[k]);
    if (y === y) bridges++; else if (R.t[t][0] & 16) { y = world.topAt(x, z, 1); decks++; } else y = world.heightAt(x, z) + lift(t, L.at[k]);
    out[i][k] = Math.round(y * 1000) / 1000; kind[i][k] = R.t[t][0];
  }
}
writeFileSync(join(work, `${FILE}-heights.json`), JSON.stringify({ y: out, kind }));
lines.forEach((l, i) => {
  let worst = 0, at = 0;
  for (let k = 1; k < out[i].length; k++) { const d = Math.abs(out[i][k] - out[i][k - 1]); if (d > worst) { worst = d; at = k; } }
  console.log(String(l.line).padEnd(14), out[i].length, 'm; heights', Math.min(...out[i]).toFixed(1), 'to', Math.max(...out[i]).toFixed(1), '; the greatest step in a metre', worst.toFixed(2), 'at', l.p[at].map(Math.round).join(' '));
});
console.log(by.size, 'squares,', bridges, 'm on railway bridges,', decks, 'm on street bridges');
