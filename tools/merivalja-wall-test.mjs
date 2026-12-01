// The +5 s outer carriageway of Merivälja tee (src/race/piritacuts.js MERI_OUT_LINE) along the tyre wall that gives
// (Martin 1 Dec 2026: four rows deep for its first 50 m, three to 100 m; the line there is the wall's hard back).
// No server: checks the page's and the server's rule (cutAt / cutsIn) on points round the wall.
//   node tools/merivalja-wall-test.mjs
import { readFileSync } from 'node:fs';
import { cutAt, cutsIn, CUT_NAMES, MERI_WALL } from '../src/race/piritacuts.js';

const lap = JSON.parse(readFileSync(new URL('../src/race/pirita.json', import.meta.url)));
const P = lap.pts, N = P.length, K = CUT_NAMES.indexOf('OUTER CARRIAGEWAY');
let fails = 0;
const ok = (cond, what) => { console.log(`${cond ? 'OK  ' : 'FAIL'} ${what}`); if (!cond) fails++; };
const at = (i, off) => {
  const a = P[(i - 2 + N) % N], b = P[(i + 2) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return [P[i][0] - ((b[1] - a[1]) / l) * off, P[i][1] + ((b[0] - a[0]) / l) * off];
};
// 1) the lap's own carriageway is free, out to 4 m right of the lap line, from the turn to the Rummu corner
let bad = 0;
for (let i = 2190; i <= 2560; i++) for (const off of [-4, 0, 2, 4]) if (cutAt(...at(i, off)) === K) bad++;
ok(bad === 0, 'the lap\'s carriageway is free all along Merivälja and Pirita tee');
// 2) along the wall's hard back: 1.0 m in front of it (a car's middle can get no nearer: half its width and the gap the
// solid keeps) is free, 1.5 m behind it costs
let front = 0, behind = 0, n = 0;
for (let j = 1; j + 1 < MERI_WALL.length; j++) {
  const a = MERI_WALL[j - 1], b = MERI_WALL[j + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const rx = -(b[1] - a[1]) / l, rz = (b[0] - a[0]) / l;            // (to the right of the line's way)
  const q = MERI_WALL[j];
  n++;
  if (cutAt(q[0] - rx * 1.0, q[1] - rz * 1.0) !== K) front++;
  if (cutAt(q[0] + rx * 1.5, q[1] + rz * 1.5) === K) behind++;
}
ok(front === n, `a car pressed into the tyres up to the hard back pays nothing (${front} of ${n} places)`);
ok(behind === n, `behind the wall costs the seconds (${behind} of ${n} places)`);
// 3) round the wall's end, onto the outer carriageway past it: costs
ok(cutAt(...at(2285, 9)) === K, 'past the wall\'s end on the outer carriageway costs');
// 4) overshooting the turn short of the wall's start (on the outer carriageway by the median's nose) is free
ok(cutAt(...at(2203, 9)) !== K && cutAt(...at(2206, 7)) !== K, 'overshooting onto the outer carriageway short of the wall is free');
// 5) the server counts a drive along the outer carriageway once, with its 0.4 m of leeway
const xs = [], zs = [];
for (let i = 2290; i <= 2330; i++) { const p = at(i, 9); xs.push(p[0]); zs.push(p[1]); }
ok(cutsIn(xs, zs) >= 1 && cutsIn(xs, zs, 0.4) >= 1, 'a drive along the outer carriageway is counted (page and server)');
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
