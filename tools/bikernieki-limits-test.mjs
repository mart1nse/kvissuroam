// The Biķernieki circuit's track limits and hidden gates (src/race/biklimits.js, raplagates.js) and the server's own course of it (worker/follow.js),
// no page: a few seconds. As tools/ahvenisto-limits-test.mjs.
//   node tools/bikernieki-limits-test.mjs
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
import { bikLimits, BIK_FREE, BIK_OUT_MORE } from '../src/race/biklimits.js';
import { DIMS, LIGHT, PEN } from '../src/race/raplalimits.js';
import { lapGates, throughGate } from '../src/race/lapgates.js';
const LAP = JSON.parse(readFileSync(new URL('../src/race/bikernieki.json', import.meta.url)));
const P = LAP.pts, N = P.length, HW = LAP.hw;
let bad = 0;
const ok = (c, what, more = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}${more ? '  (' + more + ')' : ''}`); if (!c) bad++; };
const lim = bikLimits(LAP);
// the lap's right at point i, and which side a bend's inside is (the chord's bow over 5 points)
const nrm = (i) => { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [-dz / l, dx / l]; };
const yawAt = (i) => { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); };
const bowAt = (i, w = 10) => { const a = P[(i - w + N) % N], b = P[(i + w) % N], [nx, nz] = nrm(i); return ((a[0] + b[0]) / 2 - P[i][0]) * nx + ((a[1] + b[1]) / 2 - P[i][1]) * nz; };
// a drive along the middle, one sample a point, with the car moved sideways by off(i) metres (to the right)
const drive = (off) => { const xs = [], zs = [], ws = []; for (let i = 0; i <= N; i++) { const j = i % N, [nx, nz] = nrm(j), o = off(j); xs.push(P[j][0] + nx * o); zs.push(P[j][1] + nz * o); ws.push(yawAt(j)); } return [xs, zs, ws]; };
ok(lim.penIn(...drive(() => 0), DIMS) === 0, 'a lap along the middle costs nothing');
ok(lim.penIn(...drive((i) => 0.4 * Math.sin(i / 9) * HW[i]), DIMS) === 0, 'weaving inside the lines costs nothing');
// the sharpest bends: the point where the chord bows most, and its inside
const bends = []; for (let i = 0; i < N; i++) { const b = bowAt(i); if (Math.abs(b) > 3 && Math.abs(b) >= Math.abs(bowAt((i + 1) % N)) && Math.abs(b) >= Math.abs(bowAt((i - 1 + N) % N))) bends.push([i, Math.sign(b)]); }
ok(bends.length >= 6, 'bends found', bends.length);
const h = DIMS[2];
let inLight = 0, inPen = 0, outFree = 0, outLight = 0, outSame = 0;
for (const [i, s] of bends) {
  // all four wheels a little past the inside line at the apex: the car's middle HW + half track + d
  const one = (side, d) => { const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 ? side * (HW[j] + h + d) : 0)); return lim.penIn(xs, zs, ws, DIMS); };
  if (one(s, 0.2) === 0 && one(s, BIK_FREE + 0.15) === LIGHT) inLight++;
  if (one(s, BIK_FREE + 1.3) === PEN) inPen++;
  if (one(-s, BIK_FREE + 0.3) === 0 && one(-s, BIK_FREE + BIK_OUT_MORE - 0.2) === 0) outFree++;
  if (one(-s, BIK_FREE + BIK_OUT_MORE + 0.3) === LIGHT) outLight++;
}
ok(inLight === bends.length, 'inside of every bend: 0.2 m past free, 0.45 m past +2 s', `${inLight}/${bends.length}`);
ok(inPen === bends.length, 'inside of every bend: 1.6 m past +5 s', `${inPen}/${bends.length}`);
ok(outFree === bends.length, `outside of every bend: free up to ${BIK_FREE + BIK_OUT_MORE} m`, `${outFree}/${bends.length}`);
ok(outLight === bends.length, 'outside of every bend: past that +2 s', `${outLight}/${bends.length}`);
// a part charged once: twice over the same inside costs the same
{ const s = bends[0][1], i = bends[0][0]; const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 || Math.abs(j - i - 6) <= 1 ? s * (HW[j] + h + 0.6) : 0)); ok(lim.penIn(xs, zs, ws, DIMS) === LIGHT, 'a bend charged once a lap'); }
// the gates: every 10 m or so, checkpoints kept
const g = lapGates(LAP), hid = g.filter((q) => q.cp < 0);
ok(g.filter((q) => q.cp >= 0).length === LAP.checkpoints.length, 'checkpoint gates kept', g.filter((q) => q.cp >= 0).map((q) => q.i).join());
let gap = 0; for (let k = 1; k < g.length; k++) gap = Math.max(gap, g[k].i - g[k - 1].i);
ok(hid.length > 200 && gap * 2 <= 60, 'a hidden gate every 10 m, the longest gap under 60 m', `${hid.length} gates, longest ${gap * 2} m`);
// any straight way from one place on the lap to another up to 800 m on, trees and walls or not: does it count, and is it worth its seconds?
{
  const at = (i) => ((i % N) + N) % N, S = [0]; for (let i = 0; i < N; i++) S.push(S[i] + Math.hypot(P[at(i + 1)][0] - P[i][0], P[at(i + 1)][1] - P[i][1]));
  const mid = Array.from({ length: N + 1 }, (_, i) => P[i % N]);
  const pass = (k, a, b) => { for (;;) { if (g[k] && throughGate(g[k], a[0], a[1], b[0], b[1])) k++; else if (g[k + 1] && throughGate(g[k + 1], a[0], a[1], b[0], b[1])) k += 2; else return k; } }, by = [0];
  for (let i = 1; i <= N; i++) by.push(pass(by[i - 1], mid[i - 1], mid[i]));
  ok(by[N] === g.length, 'the middle passes every gate', `${by[N]} of ${g.length}`);
  const secs = (pts) => lim.penIn(pts.map((p) => p[0]), pts.map((p) => p[1]), pts.map((p, k) => { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); }), DIMS);
  const SLOW = 14, WIN = 30; let tried = 0, counts = 0, pays = 0, most = 0;       // (14 m/s: as if every metre saved were one of the slowest bend's)
  for (let a = 2; a < N - 8; a += 5) for (let n = 6; n <= 400 && a + n <= N - 2; n += 5) for (const sa of [-1, 0, 1]) for (const sb of [-1, 0, 1]) {
    const b = a + n, na = nrm(a), nb = nrm(b), A = [P[a][0] + na[0] * sa * (HW[a] - 1), P[a][1] + na[1] * sa * (HW[a] - 1)], B = [P[b][0] + nb[0] * sb * (HW[b] - 1), P[b][1] + nb[1] * sb * (HW[b] - 1)], l = Math.hypot(B[0] - A[0], B[1] - A[1]), saved = S[b] - S[a] - l;
    if (saved < 4) continue;
    tried++;
    const cut = [], m = Math.ceil(l); for (let k = 0; k <= m; k++) cut.push([A[0] + ((B[0] - A[0]) * k) / m, A[1] + ((B[1] - A[1]) * k) / m]);
    const end = Math.min(N, b + WIN); let k = by[a], q = P[a]; for (const p of cut) { k = pass(k, q, p); q = p; } for (let j = b; j <= end; j++) { k = pass(k, q, mid[j]); q = mid[j]; }
    if (k !== by[end]) continue;
    counts++; most = Math.max(most, saved);
    const pen = secs(cut); if (pen && saved / SLOW > pen) pays++;
  }
  ok(!pays && counts > 50 && most < 20, 'no short cut that counts is worth its seconds, through the wood and the walls too', `${tried} tried, ${counts} count, ${most.toFixed(0)} m saved at most`);
}
// the server's course: the same limits with its leeway
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { courseOf } = await import('../worker/follow.js'), C = courseOf('riga'), { CARS } = await import('../src/cars/specs.js');
ok(C && C.LAP.name === LAP.name && C.LAP.pts.length === N, "Riga's room judges this lap", C?.LAP?.name);
{
  const spec = CARS.w201 || Object.values(CARS)[0], [i, s] = bends[0], run = (d) => { const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 ? s * (HW[j] + h + d) : 0)); return C.cutPen({ xs, zs, ws }, spec); };
  ok(run(-1) === 0 && run(BIK_FREE + 2) > 0, 'and charges a cut of a bend', `${run(-1)}, ${run(BIK_FREE + 2)}`);
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
