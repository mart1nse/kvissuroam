// The Audru rallycross's short cuts, all of them (as tools/race/audru-cut-audit.mjs does the Audru circuit's): every straight
// drive from one place of the course to another further on, up to MAXD metres along it, from its middle, from just inside
// the metre past a border that is still the course (rxrules OUT_ROOM) or from just inside a bend's free metres (CUT_FREE
// and the bend's SHIFT), through the lap's own rules as src/race/rxrules.js judges them (judgeStep: too long off the
// course, too far out, a sector skipped, the corner cut seconds; driven at the plan's pace, 20 m/s on the gravel and 27 on
// the tarmac, so a stretch off the course takes as long as a car takes over it). A drive through a wall (the course's tyre
// walls, src/race/audrurx.json walls; the circuit's walls, src/world/prn/audru-dress.json) or across water is not a drive.
// Prints the drives that leave the course and would count with no penalty, saving more than MIN metres on the course's
// middle line, the best first; and the most seconds any counted drive saves after its penalty (net). None is the aim;
// small savings by a drive that stays within the free metres are the racing line, not a short cut.
//   node tools/race/rx-cut-audit.mjs [MIN=3] [MAXD=300]
import { register } from 'node:module';
import fs from 'fs';
import zlib from 'zlib';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const R = new URL('../../', import.meta.url).pathname;
const X = await import(R + 'src/race/rxrules.js');
const { P, N, NX, NZ, WL, WR, BEND, SHIFT, CUT_FREE, OUT_ROOM, SECTORS, FINISH_I, newLap, judgeStep } = X;
const RX = JSON.parse(fs.readFileSync(R + 'src/race/audrurx.json'));
const DRESS = JSON.parse(fs.readFileSync(R + 'src/world/prn/audru-dress.json'));
const MIN = +(process.argv[2] || 3), MAXD = +(process.argv[3] || 300);
const wrap = (i) => ((i % N) + N) % N;
const sectorOf = (i) => Math.floor((wrap(i - FINISH_I) / N) * SECTORS) % SECTORS;
const [G0, G1] = RX.gravel;
const pace = (i) => (i >= G0 && i <= G1 ? 20 : 27);

// the walls, a grid of their pieces (10 m)
const WG = new Map();
const addWall = (pts, k) => {
  for (let j = 0; j + 1 < pts.length; j++) {
    const a = pts[j], b = pts[j + 1];
    if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 6) continue;
    const key = `${Math.floor(a[0] / 10)},${Math.floor(a[1] / 10)}`;
    if (!WG.has(key)) WG.set(key, []);
    WG.get(key).push([a, b, k]);
  }
};
for (const w of DRESS.walls || []) addWall(w.pts, w.k);
for (const w of RX.walls || []) addWall(w.pts, w.name);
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
// water from the map squares' surface bytes (4), as tools/race/audru-cut-audit.mjs reads them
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
  return b[Math.floor(z + 320 - sz * 640) * 640 + Math.floor(x + 320 - sx * 640)];
}

// a drive from a to b, leaving from course point i for point j: '' when it counts, with its seconds and how far out it went
function judge(a, b, i, j) {
  if (wallOn(a, b)) return { why: 'wall' };
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 1));
  for (let k = 0; k <= n; k += 4) if (surf(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) === 4) return { why: 'water' };
  const st = newLap();
  st.i = i; st.sec = sectorOf(i);
  // (out: the most metres past what is free there, a bend's inside free metres or the course's OUT_ROOM)
  let out = -Infinity, past = 0;
  for (let k = 1; k <= n; k++) {
    const x = a[0] + (b[0] - a[0]) * k / n, z = a[1] + (b[1] - a[1]) * k / n;
    const ev = judgeStep(st, x, z, (l / n) / pace(st.i));
    if (ev?.cancel) return { why: 'cancel' };
    const w = X.where(x, z, st.i), sd = w.off >= 0 ? 1 : -1;
    out = Math.max(out, w.out - (BEND[w.i] === sd ? Math.max(OUT_ROOM, CUT_FREE + SHIFT[w.i]) : OUT_ROOM));
    past = Math.max(past, w.out);
  }
  // on along the course from j: its sectors in turn
  const d = (sectorOf(j) - st.sec + SECTORS) % SECTORS;
  if (d >= 2 && d <= SECTORS / 2) return { why: 'cancel' };
  return { why: '', pen: st.pen, out, past, offT: st.off };
}

// the places a drive leaves from and comes to at point i: the middle, and on either side just inside what is free there
const IN = 0.1;
function ends(i) {
  const e = [[P[i][0], P[i][1], 'mid']];
  for (const sd of [1, -1]) {
    const free = BEND[i] === sd ? Math.max(OUT_ROOM, CUT_FREE + SHIFT[i]) : OUT_ROOM;
    const w = (sd > 0 ? WL[i] : WR[i]) + free - IN;
    e.push([P[i][0] + NX[i] * sd * w, P[i][1] + NZ[i] * sd * w, `${sd > 0 ? 'L' : 'R'}+${(free - IN).toFixed(1)}`]);
  }
  return e;
}
const E = Array.from({ length: N }, (_, i) => ends(i));
const found = [], tally = {};
let bestNet = null;
for (let i = 0; i < N; i++) {
  for (let dj = 6; dj <= MAXD; dj += 2) {
    const j = wrap(i + dj);
    // (over the finish line: the lap ends there)
    if (wrap(j - FINISH_I) < wrap(i - FINISH_I)) continue;
    for (const A of E[i]) for (const B of E[j]) {
      const saved = dj - Math.hypot(B[0] - A[0], B[1] - A[1]);
      if (saved < MIN) continue;
      const r = judge(A, B, i, j);
      const kind = r.why || (r.pen ? `+${r.pen} s` : r.out <= 0.1 ? 'on course' : 'COUNTS');
      tally[kind] = (tally[kind] || 0) + 1;
      if (r.why) continue;
      // (seconds saved after its penalty, at the pace of where it left)
      const net = saved / pace(i) - r.pen;
      if (!bestNet || net > bestNet.net) bestNet = { net: +net.toFixed(2), saved: +saved.toFixed(1), pen: r.pen, i, j, from: A[2], to: B[2] };
      if (kind === 'COUNTS') found.push({ i, j, from: A[2], to: B[2], saved: +saved.toFixed(1), out: +r.past.toFixed(1), offT: +r.offT.toFixed(1), s: +(saved / pace(i)).toFixed(2) });
    }
  }
}
found.sort((p, q) => q.saved - p.saved);
const shown = [];
for (const f of found) if (!shown.some((g) => Math.abs(g.i - f.i) < 15 && Math.abs(g.j - f.j) < 15)) shown.push(f);
console.log(`drives tried that save over ${MIN} m (up to ${MAXD} m along):`, JSON.stringify(tally));
console.log(shown.length ? `${shown.length} places a drive off the course counts with no penalty:` : 'NO DRIVE OFF THE COURSE COUNTS FREE');
for (const f of shown.slice(0, 40)) console.log(`  course ${f.i} (${f.from}) to ${f.j} (${f.to}): ${f.saved} m saved (~${f.s} s), ${f.out} m past the border, ${f.offT} s off at the end`);
if (bestNet) console.log(`most a counted drive saves after its seconds: ${bestNet.net} s (${bestNet.saved} m, +${bestNet.pen} s; course ${bestNet.i} ${bestNet.from} to ${bestNet.j} ${bestNet.to})`);
if (process.argv.includes('json')) fs.writeFileSync('/tmp/rx-cuts.json', JSON.stringify(shown));
process.exitCode = shown.some((f) => f.s >= 0.1) ? 1 : 0;
