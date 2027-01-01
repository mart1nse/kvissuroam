// What is drawn of each length of a fence that a car knocks out (`bays` of a city's plan.json, written by a place's recipe; Martin, 1 Jan 2027, of Tamme
// staadion: "let al the fencings be breakable"). A bay says where its length runs; the triangles of the place's baked models that lie wholly along it are its own.
//   node tools/loose/fences.mjs tartu        (a second, no page) -> src/world/tartu/loose.json
// AFTER EVERY BAKE of a place with bays, or its fences stand firm again (the page sees that the file is not of the same bake and says so).
// loose.json: { place: { m: { "model part": [corners, triangles] }, f: [a bay: [for each of m in turn: [first triangle, how many ...] or 0]] } }
import fs from 'node:fs';
import { parts, runs, shapes } from './comps.mjs';

const city = process.argv[2], A = JSON.parse(fs.readFileSync(`src/world/${city}/remaster.json`)), PLAN = JSON.parse(fs.readFileSync(`src/world/${city}/plan.json`)), out = {};
const FLOOR = new Set(['concrete', 'sport', 'lawn', 'line', 'mark', 'pavers', 'grit', 'tarmac', 'glow', 'setts', 'slabs', 'floor']), END = 0.09;
for (const [name, p] of Object.entries(PLAN)) {
  if (!p.bays) continue;
  const at = A[name].at, L = parts(`public/data/${city}/bake/${name}.bin`).filter((q) => !FLOOR.has(q.part) && q.model !== 'light');
  const B = p.bays.map(([x0, z0, x1, z1, y0, y1, h, , wide]) => { const l = Math.hypot(x1 - x0, z1 - z0); return { x: x0 - at[0], z: z0 - at[2], c: (x1 - x0) / l, s: (z1 - z0) / l, l, y0: y0 - at[1], y1: y1 - at[1], h, wide, end: wide > 1 ? 1.1 : END, t: L.map(() => []), cx: (x0 + x1) / 2 - at[0], cz: (z0 + z1) / 2 - at[2] }; });
  // how badly the corners V lie along bay b: under 0 not at all
  const fits = (b, V) => {
    let m = 0, off = 0;
    for (const [x, y, z] of V) {
      const u = (x - b.x) * b.c + (z - b.z) * b.s, v = (z - b.z) * b.c - (x - b.x) * b.s, g = y - b.y0 - (b.y1 - b.y0) * Math.min(1, Math.max(0, u / b.l));
      if (u < -b.end || u > b.l + b.end || Math.abs(v) > b.wide || g < -0.35 || g > b.h + 1.3) return -1;
      m += u; off += Math.abs(v);
    }
    m /= V.length;
    return Math.max(0, -m, m - b.l) + 0.01 * (off / V.length);
  };
  const best = (V) => { let k = null, d = Infinity; for (const b of B) { if (Math.hypot(V[0][0] - b.cx, V[0][2] - b.cz) > b.l / 2 + 2.5) continue; const q = fits(b, V); if (q >= 0 && q < d) { d = q; k = b; } } return k; };
  L.forEach((q, no) => {
    const at3 = (i) => [q.P[i * 3], q.P[i * 3 + 1], q.P[i * 3 + 2]];
    for (const c of shapes(q, no)) {
      const V = c.t.flatMap((t) => [0, 1, 2].map((k) => at3(q.I[t * 3 + k]))), b = best(V);
      if (b) b.t[no].push(...c.t); else for (const t of c.t) best([0, 1, 2].map((k) => at3(q.I[t * 3 + k])))?.t[no].push(t);      // (a bar's corners are the next one's too)
    }
  });
  const used = L.map((q, i) => i).filter((i) => B.some((b) => b.t[i].length)), none = B.filter((b) => !b.t.some((t) => t.length)).length;
  out[name] = { m: Object.fromEntries(used.map((i) => [`${L[i].model} ${L[i].part}`, [L[i].n, L[i].t]])), f: B.map((b) => used.map((i) => (b.t[i].length ? runs(b.t[i]) : 0))) };
  const k = B.map((b) => b.t.reduce((s, t) => s + t.length, 0));
  console.log(`${name}: ${B.length} lengths, ${Math.min(...k)} to ${Math.max(...k)} triangles each${none ? `, ${none} WITH NOTHING DRAWN` : ''}; ${Object.keys(out[name].m).join(', ')}`);
}
fs.writeFileSync(`src/world/${city}/loose.json`, `{\n${Object.entries(out).map(([k, v]) => `${JSON.stringify(k)}:${JSON.stringify(v)}`).join(',\n')}\n}\n`);
