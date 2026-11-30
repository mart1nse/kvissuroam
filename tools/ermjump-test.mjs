// The ERM jump board's rules (src/world/ermroof.js jumpRefused), on made-up flights off the roof's west edge:
// an honest one passes, a longer distance, a push in the air, a flight that rises, a take-off off the roof, a time
// that does not fit the drop and a car faster than it can go are each refused.
//   node tools/ermjump-test.mjs
import { jumpRefused, ermAt, ROOF, S0, G } from '../src/world/ermroof.js';

let fails = 0;
const check = (ok, what, got) => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what} (${got || 'taken'})`); };
// a run-up along the roof towards its west edge at v km/h, off it, and down to the ground `drop` m lower
function flight(kmh, drop, { push = 0, rise = 0, s0 = S0 + 0.5 } = {}) {
  const v = kmh / 3.6, xs = [], zs = [], ys = [];
  let s = s0 + v * 3, i0 = -1, i1 = -1, y = 0, vy = 0, air = false, vs = v;
  for (let k = 0; k < 60; k++) {
    if (!air && s - vs * 0.1 < s0) { air = true; i0 = k - 1; vy = rise; }
    if (air) { vy -= G * 0.1; y += vy * 0.1; vs += push * 0.1; }
    const yRoof = ROOF(Math.max(s, S0)), yy = air ? Math.max(yRoof - drop, yRoof + y) : yRoof;
    if (air && i1 < 0 && yy <= yRoof - drop + 1e-6) i1 = k;
    const [x, z] = ermAt(s, 0);
    xs.push(x); zs.push(z); ys.push(i1 >= 0 ? ROOF(S0) - drop : yy);
    s -= (i1 >= 0 ? 0 : vs * 0.1);
  }
  const m = Math.hypot(xs[i1] - xs[i0], zs[i1] - zs[i0]);
  return { j: { m, air: (i1 - i0) * 0.1, drop, top: 210, i0, i1 }, xs, zs, ys };
}
const run = (f, edit = {}) => jumpRefused({ ...f.j, ...edit }, f.xs, f.zs, f.ys);
const f = flight(100, 16);
check(run(f) === '', 'an honest jump at 100 km/h off a 16 m roof', run(f));
check(run(f, { m: f.j.m + 6 }) === 'distance', 'the same, said 6 m longer', run(f, { m: f.j.m + 6 }));
check(run(f, { air: f.j.air + 0.6 }) === 'air', 'the same, said 0.6 s longer in the air', run(f, { air: f.j.air + 0.6 }));
check(run(f, { drop: f.j.drop + 5 }) === 'landing', 'the same, said to drop 5 m more', run(f, { drop: f.j.drop + 5 }));
check(run(f, { top: 50 }) === 'speed', 'the same in a car that does 50 km/h at most', run(f, { top: 50 }));
const p = flight(100, 16, { push: 6 });
check(run(p) === 'push', 'pushed on in the air (thrusters)', run(p));
const r = flight(100, 16, { rise: 9 });
check(['rise', 'air'].includes(run(r)), 'flying up 4 m over the roof', run(r));
const o = flight(100, 16, { s0: S0 - 60 });
check(run(o) === 'roof', 'taking off 60 m before the roof', run(o));
const fast = flight(200, 16);
check(run(fast) === '', 'an honest jump at 200 km/h', run(fast));
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
