// The Audru rallycross's record drives judged again on the server (worker/rxcheck.js; 9 Dec 2026, Martin: "anything to
// cover on both audru circuits regarding lap time governance on boards"): the course's rules over the drive, and the car
// check (src/race/plausible.js) with the places on the course's gravel judged as loose ground (rxLoose), as Majoraadi's
// are. Until then a rallycross lap was judged as if all of it were tarmac, and a car tuned for more grip on the gravel
// passed. No page or server needed: node tools/rx-car-check-test.mjs
// The honest drives are real laps from players' browsers (tools/fixtures/replays-rx, from GET /api/lines?city=parnu&
// track=rx on 9 Dec 2026). They must hold with the gravel judged as gravel, by the same margin as before; and the same
// drive judged against the same car with less grip (a car tuned for grip driving it) must be refused on the gravel at a
// smaller tune than as tarmac.
import { register } from 'node:module';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { rxCheck, rxLoose } = await import(root + '/worker/rxcheck.js');
const { carLimitsSteps, carLimits, judgeDrive } = await import(root + '/src/race/plausible.js');
const { CARS } = await import(root + '/src/cars/specs.js');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

const lims = {};
const limOf = (car) => {
  if (!lims[car]) { const it = carLimitsSteps(CARS[car], 1e9); let r; while (!(r = it.next()).done); lims[car] = r.value; }
  return lims[car];
};
const dir = new URL('./fixtures/replays-rx/', import.meta.url), drives = [];
for (const f of readdirSync(dir).sort()) {
  const a = gunzipSync(readFileSync(new URL(f, dir))).toString().split(',').map(Number), n = a[3], F = a[1];
  const xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n), roll = new Float64Array(n);
  let x = 0, z = 0, y = 0, r = 0;
  for (let i = 0; i < n; i++) { x += a[4 + i * F] / 100; z += a[5 + i * F] / 100; y += a[6 + i * F] / 100; r += a[9 + i * F] / 1000; xs[i] = x; zs[i] = z; ys[i] = y; roll[i] = r; }
  const [, car, ms] = f.replace('.gz', '').split('-');
  drives.push({ f, car, ms: +ms, xs, zs, ys, roll });
}
check(drives.length >= 8, 'the real laps are there', `${drives.length}`);
const judge = (d, lim, loose) => judgeDrive(d.xs, d.zs, d.ys, lim, { roll: d.roll, noGas: true, ...(loose ? { loose: rxLoose(d.xs, d.zs) } : {}) });
const over = (j) => Math.max(j.pull, j.grip, j.stop, j.top);
// A tuned car's lap: the honest drive judged against the same car with less grip (a drive that needs 1 / s of the car's
// grip is what a car tuned to that much more would drive). The most of its grip it can be left with before the drive is
// refused, judged as tarmac and with the gravel as gravel: the higher, the smaller the tune that is caught.
const tunedLim = (car, s) => carLimits({ ...CARS[car], id: `${car}~grip${s.toFixed(2)}`, grip: (CARS[car].grip ?? 1) * s });
const caughtAt = (d, loose) => { for (let s = 1; s >= 0.3; s -= 0.05) if (judge(d, tunedLim(d.car, s), loose).why) return +s.toFixed(2); return 0; };

for (const d of drives) {
  const why = rxCheck(d.xs, d.zs, 0);
  const loose = rxLoose(d.xs, d.zs), share = loose.reduce((s, q) => s + q, 0) / loose.length;
  const t = judge(d, limOf(d.car), false), g = judge(d, limOf(d.car), true);
  check(!why && !t.why && !g.why && over(g) <= over(t) + 0.2, `${d.f}: holds with its gravel judged as gravel`, `${why || 'course ok'}; ${(share * 100).toFixed(0)} % on the gravel; s over as tarmac ${over(t)}, as gravel ${over(g)}`);
  // (the gravel is about 420 of the course's 1058 m, slower than the tarmac: a lap's places are 35 to 60 % on it, a slow
  // lap with a long stop on the tarmac less)
  check(share > 0.15 && share < 0.65, `${d.f}: its places on the gravel found`, `${(share * 100).toFixed(0)} %`);
}
// a tuned car: caught at a smaller tune with the gravel judged as gravel (never a larger one)
let sooner = 0;
for (const d of drives) {
  const st = caughtAt(d, false), sg = caughtAt(d, true);
  if (sg > st) sooner++;
  check(sg >= st && sg > 0, `${d.f}: a car tuned for grip is caught on the gravel no later than as tarmac`, `refused from ${st ? (1 / st).toFixed(2) : '-'} x the car's grip as tarmac, from ${(1 / sg).toFixed(2)} x as gravel`);
}
check(sooner >= 4, 'judging the gravel as gravel catches a smaller tune on most laps', `${sooner} of ${drives.length}`);
// places off the course or on its tarmac are not loose
{
  const R = await import(root + '/src/race/rxrules.js');
  const on = (i, m = 0) => [R.P[i][0] + R.NX[i] * m, R.P[i][1] + R.NZ[i] * m];
  const at = (pts) => [...rxLoose(Float64Array.from(pts.map((p) => p[0])), Float64Array.from(pts.map((p) => p[1])))];
  check(at([on(300), on(200), on(450)]).every((v) => v === 1), 'the middle of the gravel stretch is loose');
  check(at([on(50), on(95), on(700), on(1000)]).every((v) => v === 0), 'the tarmac and the blends into it are not');
  check(at([on(300, R.WL[300] + 3)]).every((v) => v === 0), 'the grass beside the gravel is not');
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exitCode = fails ? 1 : 0;
