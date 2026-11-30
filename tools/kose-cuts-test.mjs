// Kose kurv's penalties (src/race/piritacuts.js, Martin 30 Nov 2026: "5 sec penalty when goin through the bushes and 20
// inside of the tree at 45 degrees (the line of the tape)"). No server or page: drives as lines of points, sampled as
// the page does (every frame, 0.3 m) and as the server does (every 100 ms of the replay, 2.5 m at 90 km/h, 0.4 m margin).
//   node tools/kose-cuts-test.mjs
import { readFileSync } from 'node:fs';
import { cutPenIn, cutsAt, KOSE_BUSHES, KOSE_TREE, KOSE_TAPE, CUT_PENS, CUT_NAMES } from '../src/race/piritacuts.js';
import { KOSE_IN } from '../src/race/piritaedge.js';
const LAP = JSON.parse(readFileSync(new URL('../src/race/pirita.json', import.meta.url)));
const P = LAP.pts, N = P.length;
let bad = 0;
const ok = (c, what) => { console.log(`${c ? 'OK  ' : 'FAIL'} ${what}`); if (!c) bad++; };

// a drive through the given points, sampled every `step` metres
function drive(pts, step) {
  const xs = [], zs = [];
  for (let j = 0; j + 1 < pts.length; j++) {
    const a = pts[j], b = pts[j + 1], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
    for (let t = 0; t < n; t++) { xs.push(a[0] + (b[0] - a[0]) * t / n); zs.push(a[1] + (b[1] - a[1]) * t / n); }
  }
  xs.push(pts.at(-1)[0]); zs.push(pts.at(-1)[1]);
  return [xs, zs];
}
// the page's seconds (each frame, a cut's bit once) and the server's
const page = (pts) => { const [xs, zs] = drive(lane(pts), 0.3); return cutPenIn(xs, zs, 0); };
const server = (pts, phase = 0) => { const [xs, zs] = drive(lane(pts), 2.5); return cutPenIn(xs.slice(phase), zs.slice(phase), 0.4); };
const both = (pts, want, what) => {
  const p = page(pts), s = [0, 1, 2].map((ph) => server(pts, ph));
  ok(p === want && s.every((v) => v <= p), `${what}: page ${p} s, server ${s.join('/')} s (want ${want}, server never more than the page)`);
};

const nrm = (i) => { const q = P[Math.min(N - 1, i + 2)], o = P[Math.max(0, i - 2)], l = Math.hypot(q[0] - o[0], q[1] - o[1]); return [-(q[1] - o[1]) / l, (q[0] - o[0]) / l]; };
const along = (i0, i1, off) => P.slice(i0, i1 + 1).map((p, k) => { const [nx, nz] = nrm(i0 + k); return [p[0] + nx * off, p[1] + nz * off]; });
// along Kose tee to the corner (lap point 366) and on from it up Lükati tee (from 397), the cut put between them
const IN = '<in>', OUT = '<out>';
const lane = (pts) => pts.flatMap((p) => (p === IN ? along(330, 366, 0) : p === OUT ? along(397, 430, 0) : [p]));


// the lap itself, its middle and up to the edges, all round: nothing at Kose kurv
for (const off of [-4.5, -3, 0, 3, 4.5]) {
  const [xs, zs] = drive(along(0, N - 1, off), 0.5);
  ok(cutPenIn(xs, zs, 0) === 0, `the whole lap ${off} m from its middle: no seconds`);
}
// the real asphalt's inside edge round the corner, and 1 m out over the gravel at the apex: free
const edge = KOSE_IN.edge.slice().reverse();
both([IN, ...edge, OUT], 0, 'hugging the asphalt\'s inside edge');
const apex = edge.reduce((m, e) => (Math.hypot(e[0] - 303.4, e[1] - 485.7) < Math.hypot(m[0] - 303.4, m[1] - 485.7) ? e : m));
const towards = (p, q, d) => {
  if (p === IN) p = P[366]; if (p === OUT) p = P[397]; if (q === IN) q = P[366]; if (q === OUT) q = P[397];
  return towardsXY(p, q, d);
};
const towardsXY = (p, q, d) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0] + (q[0] - p[0]) / l * d, p[1] + (q[1] - p[1]) / l * d]; };
const tree = KOSE_TREE;
both([IN, ...edge.map((e) => (e === apex ? towards(e, [305.25, 495.73].map((v, k) => 2 * e[k] - v), 0.9) : e)), OUT], 0, 'the middle 0.9 m over the apex onto the gravel');
// through the bushes: 5 s
// (in off Kose tee by the apex, lap point 375; the one left of the tree back out past the tree's road side)
const IN2 = P[375];
for (const [x, z] of KOSE_BUSHES.slice(0, 4)) both([IN, IN2, [x, z], OUT], 5, `straight through the bush at ${x}, ${z}`);
both([IN, ...along(366, 370, 0), [293.6, 486.6], [297.6, 490.4], [300.5, 489.6], OUT], 5, 'through the bush left of the tree and back out on its road side');
// left of the tree, over the tape's line deep in the corner: 20 s; and through the bush beside it as well: 25 s
const across = (d) => [KOSE_TAPE[0][0] + (KOSE_TAPE[1][0] - KOSE_TAPE[0][0]) * d, KOSE_TAPE[0][1] + (KOSE_TAPE[1][1] - KOSE_TAPE[0][1]) * d];
for (const d of [0.25, 0.4, 0.55, 0.75]) both([IN, towards(across(d), IN, 3), across(d), towards(across(d), OUT, 3), OUT], 20, `over the tape's line ${(d * 26).toFixed(1)} m from the tree`);
both([IN, [293.6, 486.6], across(0.15), OUT], 25, 'through the bush left of the tree and over the line');
// right of the tree between it and the bushes, and between the bushes and the apex: free or 5, never 20
both([IN, [297.6, 490.2], [300.5, 489.2], OUT], 0, 'between the tree and the road');
// a car put across the line (a jump of over 12 m) crosses nothing
{
  const [xs, zs] = [[...[across(0.4)].map((p) => p[0] - 8), across(0.4)[0] + 8], [across(0.4)[1] + 1, across(0.4)[1] - 1]];
  ok(cutPenIn(xs, zs) === 0, 'a car put from one side of the line to the other (16 m) is no crossing');
}
// the page's notice names
ok(CUT_NAMES.includes('THROUGH THE BUSHES') && CUT_NAMES.includes('INSIDE THE TREE') && CUT_PENS[CUT_NAMES.indexOf('INSIDE THE TREE')] === 20, 'notices and seconds');
ok(cutsAt(300, 485.3) !== 0 && cutsAt(...IN) === 0, 'cutsAt');
console.log(bad ? `${bad} failed` : 'all passed');
process.exit(bad ? 1 : 0);
