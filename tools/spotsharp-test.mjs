// The sharpness just before a spot that makes frames late (src/spotsharp.js, with src/dynres.js beside it): a simulated lap
// and card, no page.  node tools/spotsharp-test.mjs
import { createSpotSharp } from '../src/spotsharp.js';
import { createDynres, cardLate } from '../src/dynres.js';

let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
const R = 16.7, LEN = 2600, RAD = LEN / 2 / Math.PI;
let rnd = 1; const r = () => { rnd = (rnd * 16807) % 2147483647; return rnd / 2147483647; };
// one lap round a circle at v m/s; heavy(m) -> [ms of pixels at full sharpness, ms of the rest]; dir -1 the other way round
function lap(S, d, { v = 30, heavy, dir = 1, timed = true, wob = 0 }) {
  const out = { late: 0, changes: 0, least: 1, where: [] };
  let s = Math.min(d.scale, S.cap), lat = 3 * (r() - 0.5) * wob;
  for (let m = 0; m < LEN; m += v / 60) {
    const a = dir * m / RAD, x = Math.cos(a) * (RAD + lat) + 700, z = Math.sin(a) * (RAD + lat) - 300;
    const [pix, rest] = heavy(dir > 0 ? m : LEN - m), card = pix * s * s + rest + (r() - 0.5) * 1.5, ms = timed ? R : card > R * 0.98 ? 2 * R : R;
    const was = cardLate(ms, 3, timed ? card : null, R);
    if (was) { out.late++; out.where.push(Math.round(m)); }
    d.frame(ms, 3, timed ? card : null, R, S.cap >= 1);
    const c = Math.min(d.scale, S.frame(x, z, v, was ? 1 : 0, s));
    if (c !== s) out.changes++;
    s = c; out.least = Math.min(out.least, s);
  }
  return out;
}
const BEND = (m) => (m > 1200 && m < 1330 ? [16.5, 2] : [9, 2]);          // 130 m of a lap too heavy: 4.3 s at 30 m/s
{
  const S = createSpotSharp(), d = createDynres(), L = [];
  for (let i = 0; i < 6; i++) L.push(lap(S, d, { heavy: BEND, wob: 1 }));
  ok(L[0].late > 30, `the first lap is late at the bend (${L[0].late} frames)`);
  ok(L[1].late < L[0].late * 0.25, `the second hardly (${L.map((l) => l.late).join(', ')})`);
  ok(L.slice(2, 4).every((l) => l.late <= 12), 'nor the ones after');
  ok(L[2].changes <= 4, `the sharpness goes down and up again once a lap (${L.map((l) => l.changes).join(', ')} changes)`);
  ok(Math.min(...L.map((l) => l.least)) >= 0.75, `never under 75 % (${Math.min(...L.map((l) => l.least))})`);
  const M = createSpotSharp(), e = createDynres({ on: false }); let only = 0;
  for (let i = 0; i < 6; i++) only += lap({ cap: 1, frame: () => 1 }, createDynres(), { heavy: BEND, wob: 1 }).late;
  const all = L.reduce((a, l) => a + l.late, 0);
  ok(all < only * 0.45, `six laps: ${all} late frames with it, ${only} with the sharpness's own steps alone`);
  for (let i = 0; i < 3; i++) lap(M, e, { heavy: () => [9, 2] });
  ok(M.spots === 0 && M.cap === 1, 'a lap with room learns nothing');
}
{
  const S = createSpotSharp(), d = createDynres({ on: false }), L = [];
  for (let i = 0; i < 6; i++) L.push(lap(S, d, { heavy: (m) => (m > 1200 && m < 1330 ? [2, 16.5] : [9, 2]) }));
  ok(S.spots === 0 && L[5].least === 1, `a bend late whatever the sharpness: given back for good (${L.map((l) => l.least).join(', ')})`);
}
{
  const S = createSpotSharp(), d = createDynres({ on: false });
  lap(S, d, { heavy: BEND });
  const back = lap(S, d, { heavy: () => [9, 2], dir: -1 });
  ok(back.least === 1, 'driven the other way round: what was learnt one way is not used');
  const L = lap(S, d, { heavy: BEND });
  ok(L.late < 25, `and is there for the next lap the right way (${L.late} late)`);
}
{
  const S = createSpotSharp(), d = createDynres({ on: false }), L = [];
  for (let i = 0; i < 4; i++) L.push(lap(S, d, { heavy: BEND, timed: false, v: 20 }));
  ok(L[2].late < L[0].late * 0.3, `a phone, whose card is not timed (${L.map((l) => l.late).join(', ')})`);
}
{
  const S = createSpotSharp(), d = createDynres({ on: false });
  for (let i = 0; i < 2; i++) lap(S, d, { heavy: BEND });
  for (let i = 0; i < 40; i++) S.frame(5000 + i * 0.5, 0, 30, 0, 1);
  ok(S.cap === 1, 'put somewhere else: nothing held');
  const t0 = performance.now(); for (let i = 0; i < 1e6; i++) S.frame(i * 0.5 % 90000, 0, 30, 0, 1);
  ok(performance.now() - t0 < 1500, `a frame of it costs ${((performance.now() - t0) / 1e3).toFixed(3)} thousandths of a ms`);
}
console.log(fails ? `${fails} FAILED` : 'all ok'); process.exit(fails ? 1 : 0);
