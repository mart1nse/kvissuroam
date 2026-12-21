// The Ahvenisto circuit's track limits and hidden gates (src/race/ahvlimits.js, raplagates.js), no page: a few seconds.
//   node tools/ahvenisto-limits-test.mjs
import { readFileSync } from 'node:fs';
import { ahvLimits, AHV_FREE, AHV_OUT_MORE } from '../src/race/ahvlimits.js';
import { raplaLimits, partsOf, DIMS, LIGHT, PEN } from '../src/race/raplalimits.js';
import { lapGates } from '../src/race/lapgates.js';
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url)));
const P = LAP.pts, N = P.length, HW = LAP.hw;
let bad = 0;
const ok = (c, what, more = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}${more ? '  (' + more + ')' : ''}`); if (!c) bad++; };
const lim = ahvLimits(LAP);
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
  if (one(s, 0.2) === 0 && one(s, AHV_FREE + 0.15) === LIGHT) inLight++;
  if (one(s, AHV_FREE + 1.3) === PEN) inPen++;
  if (one(-s, AHV_FREE + 0.3) === 0 && one(-s, AHV_FREE + AHV_OUT_MORE - 0.2) === 0) outFree++;
  if (one(-s, AHV_FREE + AHV_OUT_MORE + 0.3) === LIGHT) outLight++;
}
ok(inLight === bends.length, 'inside of every bend: 0.2 m past free, 0.45 m past +2 s', `${inLight}/${bends.length}`);
ok(inPen === bends.length, 'inside of every bend: 1.6 m past +5 s', `${inPen}/${bends.length}`);
ok(outFree === bends.length, `outside of every bend: free up to ${AHV_FREE + AHV_OUT_MORE} m`, `${outFree}/${bends.length}`);
ok(outLight === bends.length, 'outside of every bend: past that +2 s', `${outLight}/${bends.length}`);
// a part charged once: twice over the same inside costs the same
{ const s = bends[0][1], i = bends[0][0]; const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 || Math.abs(j - i - 6) <= 1 ? s * (HW[j] + h + 0.6) : 0)); ok(lim.penIn(xs, zs, ws, DIMS) === LIGHT, 'a bend charged once a lap'); }
// Rapla's own limits are what they were
const R = JSON.parse(readFileSync(new URL('../src/race/rapla.json', import.meta.url)));
ok(raplaLimits(R).starts.join() === partsOf(R.pts).join(), "Rapla's parts unchanged");
// the gates: every 10 m or so, none near the crossing, checkpoints kept
const g = lapGates(LAP), hid = g.filter((q) => q.cp < 0);
ok(g.filter((q) => q.cp >= 0).length === LAP.checkpoints.length, 'checkpoint gates kept', g.filter((q) => q.cp >= 0).map((q) => q.i).join());
let gap = 0; for (let k = 1; k < g.length; k++) gap = Math.max(gap, g[k].i - g[k - 1].i);
ok(hid.length > 200 && gap * 2 <= 60, 'a hidden gate every 10 m, the longest gap under 60 m', `${hid.length} gates, longest ${gap * 2} m`);
// the crossing: where the lap passes within 16 m of a far part of itself
const far = []; for (let i = 0; i < N; i += 1) for (let j = 0; j < N; j += 1) if (Math.abs(((j - i + N + N / 2) % N) - N / 2) > 14 && Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < 16) { far.push(i); break; }
ok(far.length > 0 && far.length < 40, 'the crossing found and small', `points ${far[0]}..${far[far.length - 1]}, ${far.length}`);
ok(!hid.some((q) => far.includes(q.i)), 'no hidden gate at the crossing');
// a cut across a bend's infield misses gates
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
