// The Audru circuit's short cuts, all of them (Martin, 6 Dec 2026: "check for cutting options and make sure not possible.
// there are a few tarmac roads inbetween the area"): every straight drive from one place of the lap to another further
// on (from its line, or from just inside the metre the corner cut rule leaves free, src/race/audrucuts.js, on either side),
// through the lap timer's rules as race.js judges them: the hidden gates in order (src/race/lapgates.js; two or more left
// out cancel the lap at a strict gate, else it is not counted at the line), metres off the track (300 cancel), and the
// corner cut seconds. A drive through a wall (the pit wall, tyre walls, belts, rails: src/world/prn/audru-dress.json) or
// across water (the map's surface) is not a drive. Prints the drives that would count with no penalty and save more than
// MIN metres, the best first; none is the aim.
//   node tools/race/audru-cut-audit.mjs [MIN=3] [json]
import fs from 'fs';
import zlib from 'zlib';
import { lapGates, throughGate } from '../../src/race/lapgates.js';
import { audruCuts, APEX_OVER } from '../../src/race/audrucuts.js';

const R = new URL('../../', import.meta.url).pathname;
const LAP = JSON.parse(fs.readFileSync(R + 'src/race/audru.json'));
const DRESS = JSON.parse(fs.readFileSync(R + 'src/world/prn/audru-dress.json'));
const MIN = +(process.argv[2] || 3);
const P = LAP.pts, HW = LAP.hw, N = P.length;
const track = { name: LAP.name, pts: P, hw: HW, checkpoints: LAP.checkpoints, length: LAP.length };
const G = lapGates(track);
const cuts = audruCuts(LAP);
const s = [0];
for (let i = 1; i < N; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
const L = s[N - 1] + Math.hypot(P[0][0] - P[N - 1][0], P[0][1] - P[N - 1][1]);
const NX = [], NZ = [];
for (let i = 0; i < N; i++) { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]); NX.push((b[1] - a[1]) / l); NZ.push(-(b[0] - a[0]) / l); }

// the walls, a grid of their pieces (10 m)
const WG = new Map();
for (const w of DRESS.walls || []) for (let j = 0; j + 1 < w.pts.length; j++) {
  const a = w.pts[j], b = w.pts[j + 1];
  if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 6) continue;
  const key = `${Math.floor(a[0] / 10)},${Math.floor(a[1] / 10)}`;
  if (!WG.has(key)) WG.set(key, []);
  WG.get(key).push([a, b, w.k]);
}
const cross = (a, b, c, d) => {
  const o = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]));
  return o(a, b, c) !== o(a, b, d) && o(c, d, a) !== o(c, d, b);
};
function wallOn(a, b) {
  for (let gx = Math.floor(Math.min(a[0], b[0]) / 10) - 1; gx <= Math.floor(Math.max(a[0], b[0]) / 10); gx++)
    for (let gz = Math.floor(Math.min(a[1], b[1]) / 10) - 1; gz <= Math.floor(Math.max(a[1], b[1]) / 10); gz++)
      for (const [c, d, k] of WG.get(`${gx},${gz}`) || []) if (cross(a, b, c, d)) return k;
  return null;
}
// water from the map squares' surface bytes (4), 1 m cells: square sx_sz covers x sx*640-320.., as the game's world
const water = new Map();
function surf(x, z) {
  const sx = Math.floor((x + 320) / 640), sz = Math.floor((z + 320) / 640), key = `${sx}_${sz}`;
  if (!water.has(key)) {
    let buf = null;
    try { buf = zlib.gunzipSync(fs.readFileSync(`${R}public/data/prn/sec/${key}.kvs`)); } catch { /* none */ }
    water.set(key, buf ? buf.subarray(32 + 321 * 321 * 2, 32 + 321 * 321 * 2 + 640 * 640) : null);
  }
  const b = water.get(key);
  if (!b) return 0;
  const cx = Math.floor(x + 320 - sx * 640), cz = Math.floor(z + 320 - sz * 640);
  return b[cz * 640 + cx];
}

// the gate the lap timer waits for at lap point i (all before it passed)
const gateAt = (i) => { let k = 0; while (k < G.length && G[k].i <= i) k++; return k; };
const firstGateFrom = (j) => { let k = 0; while (k < G.length && G[k].i < j) k++; return k; };

function judge(a, b, i, j) {
  // the drive: points 2 m apart from a to b
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 2));
  const pts = [];
  for (let k = 0; k <= n; k++) pts.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  if (wallOn(a, b)) return { why: 'wall' };
  for (const p of pts) if (surf(p[0], p[1]) === 4) return { why: 'water' };
  let gate = gateAt(i), pen = 0, deep = 0, off = 0, h = i, out = 0;
  for (let k = 1; k < pts.length; k++) {
    const p = pts[k], q = pts[k - 1];
    for (let g = gate; g < G.length; g++) {
      if (!throughGate(G[g], q[0], q[1], p[0], p[1])) continue;
      if (g === gate + 1) gate++;
      else if (g > gate) { if (G[g].strict) return { why: 'cancel' }; break; }
      gate++;
    }
    const m = cuts.cutsAt(p[0], p[1], 0, h); h = cuts.last;
    if (m) { pen |= m; deep |= cuts.deep; }
    const d = Math.hypot(p[0] - P[h][0], p[1] - P[h][1]);
    if (d > HW[h] + 9) off += 2;
    out = Math.max(out, d - HW[h]);
  }
  if (pen && deep) return { why: 'penalty' };
  if (off > 300) return { why: 'off' };
  // on along the lap from j: its gates in order
  const m = firstGateFrom(j);
  if (m > gate + 1) return { why: G[m]?.strict ? 'cancel' : 'not counted' };
  if (pen) return { why: 'light' };          // (only the +2 s metre: counts, with its seconds; how much it saves is shown)
  // (a drive that never leaves the track by more than the free APEX_OVER (and a little: the line drawn between lap points) is a racing line, not a short cut)
  if (out <= APEX_OVER + 0.3) return { why: 'on track' };
  return { why: '', out };
}

const found = [];
const IN = APEX_OVER - 0.1;
const ends = (i) => [[P[i][0], P[i][1], 'line'], ...[1, -1].map((sd) => [P[i][0] + NX[i] * sd * (HW[i] + IN), P[i][1] + NZ[i] * sd * (HW[i] + IN), sd > 0 ? `L+${IN}` : `R+${IN}`])];
const tally = {}, lightBest = { saved: 0 };
for (let i = 0; i < N; i += 2) {
  for (let dj = 6; dj <= 500; dj += 2) {
    const j = (i + dj) % N;
    if (j < i) continue;              // (over the line: the lap ends there)
    const along = s[j] - s[i];
    for (const A of ends(i)) for (const B of ends(j)) {
      const saved = along - Math.hypot(B[0] - A[0], B[1] - A[1]) - (A[2] === 'line' ? 0 : 0);
      if (saved < MIN) continue;
      const r = judge(A, B, i, j);
      tally[r.why || 'COUNTS'] = (tally[r.why || 'COUNTS'] || 0) + 1;
      if (r.why === 'light' && saved > lightBest.saved) Object.assign(lightBest, { saved: +saved.toFixed(1), i, j, from: A[2], to: B[2] });
      if (!r.why) found.push({ i, j, from: A[2], to: B[2], saved: +saved.toFixed(1), out: +r.out.toFixed(1) });
    }
  }
}
// the best of each place (one line per lap point it leaves from, the most saved)
found.sort((p, q) => q.saved - p.saved);
const shown = [];
for (const f of found) if (!shown.some((g) => Math.abs(g.i - f.i) < 15 && Math.abs(g.j - f.j) < 15)) shown.push(f);
console.log('drives tried that save over', MIN, 'm:', JSON.stringify(tally));
console.log(shown.length ? `${shown.length} places a short cut counts:` : 'NO SHORT CUT COUNTS');
if (lightBest.saved) console.log(`most saved by a drive with only +2 s cuts: ${lightBest.saved} m (lap ${lightBest.i} ${lightBest.from} to ${lightBest.j} ${lightBest.to})`);
for (const f of shown.slice(0, 40)) console.log(`  lap ${f.i} (${f.from}) to ${f.j} (${f.to}): ${f.saved} m saved, ${f.out} m off the track`);
if (process.argv.includes('json')) fs.writeFileSync('/tmp/audru-cuts.json', JSON.stringify(shown));
process.exitCode = shown.length ? 1 : 0;
