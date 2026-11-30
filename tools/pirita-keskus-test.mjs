// The +5 s area north of Kloostrimetsa tee by Pirita Keskus (src/race/piritacuts.js PIRITA_KESKUS, Martin 30 Nov 2026).
// No server: checks the page's and the server's rule (cutAt / cutsIn) on points round the lap.
//   node tools/pirita-keskus-test.mjs
import { readFileSync } from 'node:fs';
import { cutAt, cutsIn, CUT_NAMES } from '../src/race/piritacuts.js';

const lap = JSON.parse(readFileSync(new URL('../src/race/pirita.json', import.meta.url)));
const P = lap.pts, N = P.length, K = CUT_NAMES.indexOf('OFF THE ROAD');
let fails = 0;
const ok = (cond, what) => { console.log(`${cond ? 'OK  ' : 'FAIL'} ${what}`); if (!cond) fails++; };
// the lap point i, off metres to the right of the way the lap runs
const at = (i, off) => {
  const a = P[(i - 2 + N) % N], b = P[(i + 2) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return [P[i][0] - ((b[1] - a[1]) / l) * off, P[i][1] + ((b[0] - a[0]) / l) * off];
};

// 1) the road itself is free: the whole lap, out to the road's edge and 2 m past it, both sides
let worst = 0;
for (let i = 0; i < N; i++) for (const off of [-6.3, -4.3, 0, 4.3, 6.3]) if (cutAt(...at(i, off)) === K) { worst++; if (worst < 4) console.log('  in the area at lap point', i, 'off', off); }
ok(worst === 0, 'the lap line and 2 m past both of its edges are free all the way round');

// 2) how far right of the lap line a car may go along Kloostrimetsa tee and through the turn before it pays
const reach = [];
for (let i = 2040; i <= 2215; i += 5) { let o = 0; while (o < 40 && cutAt(...at(i, o)) !== K) o += 0.1; reach.push([i, +o.toFixed(1)]); }
console.log('  metres right of the lap line before the area (lap point, metres; 40 = never):', JSON.stringify(reach));
ok(reach.every(([, o]) => o >= 6.7), 'nowhere closer than 6.7 m right of the lap line (the road edge 4.3 m and 2.4 m more)');
ok(reach.filter(([i]) => i >= 2050 && i <= 2180).every(([, o]) => o < 8.5), 'along the straight it begins within 8.5 m of the lap line');

// 3) places in it
const inside = {
  'the plaza in front of the mall': [-686, -595], 'a parking bay at its back': [-640, -589.5], 'the northbound lanes of Merivälja tee': [-703, -599],
  'the footway by the youth centre': [-560, -603], 'a drive past Metsniku tee': [-450, -625], 'a garden by the east end': [-395, -640],
};
for (const [w, p] of Object.entries(inside)) ok(cutAt(...p) === K, `${w} (${p}) costs the seconds`);
const outside = { 'the lap at the turn': [-705, -567], 'Merivälja south of the crossing': [-712, -545], 'the mall\'s roof beyond the line': [-660, -625], 'Kloostrimetsa past the east end': [-370, -625] };
for (const [w, p] of Object.entries(outside)) ok(cutAt(...p) !== K, `${w} (${p}) is free`);

// 4) the server's count: once a lap however long the car stays, and its 0.4 m of leeway
const xs = [], zs = [];
for (let i = 2060; i <= 2160; i++) { const p = at(i, 12); xs.push(p[0]); zs.push(p[1]); }
ok(cutsIn(xs, zs) === 1 && cutsIn(xs, zs, 0.4) === 1, 'a drive 100 lap points along the footway counts once (page and server)');
const edge = at(2100, 0); let o = 0; while (cutAt(...at(2100, o)) !== K) o += 0.01;
ok(cutAt(...at(2100, o + 0.2), 0.4) !== K && cutAt(...at(2100, o + 0.5), 0.4) === K, `the server waits 0.4 m past the page's line (${edge.map((v) => v.toFixed(1))} + ${o.toFixed(2)} m)`);

console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
