// The ERM jump board's rules (src/world/ermroof.js jumpRefused), on made-up flights off the roof's west edge:
// an honest one passes, a longer distance, a push in the air, a flight that rises, a take-off off the roof, a time
// that does not fit the drop and a car faster than it can go are each refused. Then the page's jump meter
// (src/world/ermjump.js) on a made-up drive: the replay it sends goes on up to 20 s past the landing (Martin 30 Nov
// 2026), ends sooner when the car stands still or is put elsewhere, and passes the rules; its packed size is shown.
// A bounce off the ground and a skim over a lip carry the jump on (10 and 12 Dec); the landing is where it stays down.
// A Rocket thrown up by a skylight is taken without a bounce in the roof's last 75 m, refused before them (15 Dec).
// And a jump is handed over to be kept as its metres are said, 0.3 s after the touch, in case the page goes before it is sent (26 Dec).
//   node tools/ermjump-test.mjs
import { jumpRefused, ermAt, ermSv, ROOF, S0, G, JUMP_SAMPLES, RISE_BOUNCE } from '../src/world/ermroof.js';
import { createErmJump } from '../src/world/ermjump.js';
import { pack, FIELDS } from '../src/race/replay.js';

let fails = 0;
const check = (ok, what, got) => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what} (${got || 'taken'})`); };
// a run-up along the roof towards its west edge at v km/h, off it, and down to the ground `drop` m lower
function flight(kmh, drop, { push = 0, rise = 0, s0 = S0 + 0.5, g = G, n = 90 } = {}) {
  const v = kmh / 3.6, xs = [], zs = [], ys = [];
  let s = s0 + v * 3, i0 = -1, i1 = -1, y = 0, vy = 0, air = false, vs = v;
  for (let k = 0; k < n; k++) {
    if (!air && s - vs * 0.1 < s0) { air = true; i0 = k - 1; vy = rise; }
    if (air) { vy -= g * 0.1; y += vy * 0.1; vs += push * 0.1; }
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
// a Rocket (Martin 2 Dec 2026, "let erm jump use thrust and jump aswell"): its BOOST pushing on in the air and its FLIP's
// rise are taken; a car without thrusters is still held to a plain fall
check(jumpRefused(p.j, p.xs, p.zs, p.ys, true) === '', 'a Rocket pushed on in the air by BOOST', jumpRefused(p.j, p.xs, p.zs, p.ys, true));
const flip = flight(100, 16, { rise: 10.3 });
check(jumpRefused(flip.j, flip.xs, flip.zs, flip.ys, true) === '', 'a Rocket\'s FLIP off the edge (5 m up first)', jumpRefused(flip.j, flip.xs, flip.zs, flip.ys, true));
check(run(flip) !== '', 'the same in a car without thrusters', run(flip));
// a Rocket thrown up by a skylight on the roof's east part: up at 36 m/s off the skylight at 370 km/h with its speed
// kept, 60 m and more over the roof, the whole roof flown and down 800 m on with no bounce. Taken from 13 Dec 2026
// ("Count them from now on"), refused 'early' since 15 Dec (Martin, of HaisuloomOnTop's 2125 m off the skylight at
// s 117: "you need to start upward momentum no earlier than lets say 75m"). The same throw within the roof's last
// 75 m is taken; still held there: its distance, its speed, and a height no thrown flight reaches
{
  const sky = flight(370, 22, { s0: 76, rise: 36, n: 150 });
  const { i0, i1 } = sky.j, drop = sky.ys[i0] - sky.ys[i1];
  const thr = (edit = {}) => jumpRefused({ ...sky.j, top: 405, drop, ...edit }, sky.xs, sky.zs, sky.ys, true);
  const up = Math.max(...sky.ys.slice(i0, i1)) - sky.ys[i0];
  check(sky.j.m > 700 && up > 60 && thr() === 'early', `a Rocket thrown ${up.toFixed(0)} m up by a skylight 245 m before the edge, no bounce: ${sky.j.m.toFixed(1)} m in ${sky.j.air.toFixed(1)} s`, thr());
  check(thr({ bn: 1 }) === 'early', 'the same with a bounce on the way', thr({ bn: 1 }));
  const late = flight(370, 22, { s0: S0 + 70, rise: 36, n: 150 });
  const dl = late.ys[late.j.i0] - late.ys[late.j.i1];
  const thl = (edit = {}) => jumpRefused({ ...late.j, top: 405, drop: dl, ...edit }, late.xs, late.zs, late.ys, true);
  check(thl() === '', `the same throw 70 m before the edge: ${late.j.m.toFixed(1)} m`, thl());
  check(thl({ m: late.j.m + 6 }) === 'distance', 'the same, said 6 m longer', thl({ m: late.j.m + 6 }));
  check(thl({ top: 250 }) === 'speed', 'the same in a Rocket that does 250 km/h at most', thl({ top: 250 }));
  const no = jumpRefused({ ...late.j, top: 330, drop: dl }, late.xs, late.zs, late.ys);
  check(no !== '', 'the same in a car without thrusters', no);
  const bank = flight(370, 22, { s0: S0 + 70, rise: 80, n: 240 });
  const db = bank.ys[bank.j.i0] - bank.ys[bank.j.i1], ub = Math.max(...bank.ys.slice(bank.j.i0, bank.j.i1)) - bank.ys[bank.j.i0];
  const bw = jumpRefused({ ...bank.j, top: 405, drop: db }, bank.xs, bank.zs, bank.ys, true);
  check(ub > 300 && ub < RISE_BOUNCE && bw === '', `a Rocket thrown ${ub.toFixed(0)} m up as the bank throws one at full speed (Zuzapuza, 20 Dec)`, bw);
  const moon = flight(370, 22, { s0: S0 + 70, rise: 145, n: 400 });
  const dm = moon.ys[moon.j.i0] - moon.ys[moon.j.i1], um = Math.max(...moon.ys.slice(moon.j.i0, moon.j.i1)) - moon.ys[moon.j.i0];
  const mw = jumpRefused({ ...moon.j, top: 405, drop: dm }, moon.xs, moon.zs, moon.ys, true);
  check(um > RISE_BOUNCE && mw === 'rise', `a Rocket said to go ${um.toFixed(0)} m up over the roof`, mw);
  // (a car on its wheels kicked 4 m up by one is refused as before)
  const hop = flight(200, 16, { s0: S0 + 70, rise: 9, n: 120 });
  const dh = hop.ys[hop.j.i0] - hop.ys[hop.j.i1], hw = jumpRefused({ ...hop.j, drop: dh, top: 330 }, hop.xs, hop.zs, hop.ys);
  check(['rise', 'air', 'push'].includes(hw), 'a car without thrusters kicked 4 m up by a skylight', hw);
}
// where it came down (the mark under the longest): between the samples either side of the touch
{
  const { i1 } = f.j, lx = (f.xs[i1 - 1] + f.xs[i1]) / 2, lz = (f.zs[i1 - 1] + f.zs[i1]) / 2;
  check(run(f, { lx, lz }) === '', 'the spot it came down on', run(f, { lx, lz }));
  check(run(f, { lx: lx + 10, lz }) === 'spot', 'a spot 10 m to the side', run(f, { lx: lx + 10, lz }));
}
// a Rocket's FLIP off the edge at 400 km/h (Martin 5 Dec 2026, "Somebody said they got over 400m and record is 399.
// Allow for Tesla physics"): lifted, then let down slowly, 700 m and more; still held to its speed and the samples
{
  const thr = (f, edit = {}) => jumpRefused({ ...f.j, top: 405, ...edit }, f.xs, f.zs, f.ys, true);
  const far = flight(400, 30, { rise: 10.3, g: G * 0.45, n: 140 });
  check(far.j.m > 600 && thr(far) === '', `a Rocket's FLIP at 400 km/h off the edge: ${far.j.m.toFixed(1)} m in ${far.j.air.toFixed(1)} s`, thr(far));
  check(run({ ...far, j: { ...far.j, top: 405 } }) === 'figures', 'the same in a car without thrusters', run({ ...far, j: { ...far.j, top: 405 } }));
  check(thr(far, { m: far.j.m + 6 }) === 'distance', 'the same, said 6 m longer', thr(far, { m: far.j.m + 6 }));
  check(thr(far, { top: 300 }) === 'speed', 'the same in a Rocket that does 300 km/h at most', thr(far, { top: 300 }));
  const warp = flight(400, 30, { rise: 10.3, g: G * 0.45, n: 140, push: 60 });
  check(thr(warp) === 'speed', `pushed on in the air past its THRUST top speed (${warp.j.m.toFixed(0)} m)`, thr(warp));
  check(thr(far, { m: 6100 }) === 'figures', 'a Rocket said to fly 6100 m', thr(far, { m: 6100 }));
  check(thr(far, { m: 2600 }) === 'distance', 'a Rocket said to fly 2600 m where it flew less', thr(far, { m: 2600 }));
}
// a Rocket skimming low at 380 km/h into the rising bank west of Raadi (Martin 6 Dec 2026, ElvaJonn's 650 m refused
// 'landing'): it touches the bank's foot just after a sample and is 3 m up it by the next; a drop said 3 m more is not
{
  const thr = (f, edit = {}) => jumpRefused({ ...f.j, top: 405, ...edit }, f.xs, f.zs, f.ys, true);
  const bank = flight(380, 20, { rise: 4, g: G * 0.3, n: 140 });
  const { i1 } = bank.j, ys = bank.ys.slice();
  ys[i1 - 1] = ys[i1] + 0.1;                         // (down at the bank's foot the moment after this sample)
  for (let i = i1; i < ys.length; i++) ys[i] += Math.min(6, 3 * (i - i1 + 1));
  const b = { ...bank, ys };
  check(thr(b) === '', `a Rocket touching a bank and 3 m up it by the next sample (${bank.j.m.toFixed(0)} m)`, thr(b));
  check(thr(b, { drop: bank.j.drop + 3 }) === 'landing', 'the same, said to drop 3 m more', thr(b, { drop: bank.j.drop + 3 }));
}
// a Rocket that comes down into a tree (Twiztyyyy's 760 m and torm's 374 m, refused 'spot' on 11 and 12 Dec 2026): it is
// stopped there, 5 m past the sample before, and lies 2.4 m back from the spot by the next sample
{
  const c = flight(300, 20, { n: 60 });
  const { i0, i1 } = c.j, ux = c.xs[i1 - 1] - c.xs[i1 - 2], uz = c.zs[i1 - 1] - c.zs[i1 - 2], L = Math.hypot(ux, uz);
  const lx = c.xs[i1 - 1] + (ux / L) * 5, lz = c.zs[i1 - 1] + (uz / L) * 5, xs = c.xs.slice(), zs = c.zs.slice();
  for (let i = i1; i < xs.length; i++) { xs[i] = lx - (ux / L) * 2.4; zs[i] = lz - (uz / L) * 2.4; }
  const m = Math.hypot(lx - c.xs[i0], lz - c.zs[i0]) - 0.5;
  const tree = (edit = {}) => jumpRefused({ ...c.j, top: 405, m, lx, lz, ...edit }, xs, zs, c.ys, true);
  check(tree() === '', `a Rocket stopped by a tree where it came down, 2.4 m back from it a sample later (${m.toFixed(0)} m)`, tree());
  check(tree({ lx: lx - (uz / L) * 12, lz: lz + (ux / L) * 12 }) === 'spot', 'the same, its spot said 12 m to the side', tree({ lx: lx - (uz / L) * 12, lz: lz + (ux / L) * 12 }));
  check(tree({ m: m + 10 }) === 'distance', 'the same, said 10 m longer', tree({ m: m + 10 }));
}
const fast = flight(200, 16);
check(run(fast) === '', 'an honest jump at 200 km/h', run(fast));

// ---- the page's meter: off the west edge at 100 km/h, down 16 m, then on along the ground for `after` s (a hop
// halfway), a stop, or R; frames of 1/60 s
const roofAt = (x, z) => { const [s, v] = ermSv(x, z); return s >= S0 && s <= 170 && Math.abs(v) < 38 ? ROOF(s) : -Infinity; };
// (skim: { drop }: the touch is on a lip, the ground behind it that much lower; bounce.after: down on the ground for that
// long first, the floor of a pit, before the bank throws it up. sent.said: the messages shown; sent.kept: what was handed over to be kept)
async function drive({ after = 30, stopAt = Infinity, rAt = Infinity, dt = 1 / 60, nose = 0, kmh = 100, drop = 16, g = G, top = 210, bounce = null, skim = null, toss = null } = {}) {
  const sent = [];
  sent.said = [];
  sent.kept = [];
  const ej = createErmJump({ roofAt, keep: (j, tr, spec, at) => sent.kept.push({ j, tr, spec, at, sent: sent.length }), show: (j) => sent.said.push(j), groundAt: () => ground, pose: (c, o) => { o.fill(0); o[0] = c.x; o[1] = c.z; o[2] = c.y; o[3] = c.vx; o[4] = c.vy; o[5] = c.vz; o[20] = 3; }, send: (j, tr, spec, at) => sent.push({ j, tr, spec: spec || car.spec, at }) });
  const v = kmh / 3.6, ux = ermAt(-1, 0)[0] - ermAt(0, 0)[0], uz = ermAt(-1, 0)[1] - ermAt(0, 0)[1];
  const car = { x: 0, z: 0, y: 0, vx: 0, vy: 0, vz: 0, airborne: false, spec: { id: 'test', ref: { top } } };
  let s = toss ? toss.s + v * 2 : S0 + v * 5 + 0.37, t = 0, y = ROOF(s), vy = 0, landT = -1, ground = ROOF(S0) - drop, gx = 0, gz = 0, hop = 0, bounced = false, skimmed = false, roll = 0, tossed = 0;
  while (t < 40) {
    t += dt;
    if (landT < 0) {
      s -= v * dt;
      if (roll > 0) {
        // (down on the pit's floor, rolling on; then the bank throws it up)
        roll -= dt; y = ground; car.airborne = false; car.touch = true;
        vy = roll > 0 ? 0 : bounce.v;
      } else {
        // (toss: { s, v }: thrown up at v m/s where the roof is at s, a skylight's step; down on the roof again or on)
        if (toss && !tossed && s < toss.s) { tossed = 1; vy = toss.v; }
        if (s < S0 || tossed === 1) { vy -= g * dt; y += vy * dt; } else y = ROOF(s);
        if (tossed === 1 && s >= S0 && y <= ROOF(s)) { tossed = 2; y = ROOF(s); vy = 0; }
        car.airborne = (s < S0 && y > ground) || (tossed === 1 && s >= S0);
        // (nose first: its body touches the ground while its middle is still `nose` m up, physics.js car.touch)
        car.touch = !car.airborne || (nose > 0 && y <= ground + nose);
        // (a skim: the wheels on a lip for this frame, and the ground behind it lower)
        if (y <= ground && skim && !skimmed) { skimmed = true; y = ground; vy = 0; ground -= skim.drop; }
        else if (y <= ground && bounce && !bounced && bounce.after) { bounced = true; y = ground; vy = 0; roll = bounce.after; }
        // (bounce: thrown up off the ground at bounce.v m/s, the touch seen in that frame or not, physics.js car.touch)
        else if (y <= ground && bounce && !bounced) { bounced = true; y = ground; vy = bounce.v; car.touch = bounce.seen; car.airborne = !bounce.seen; }
        else if (y <= ground) { y = ground; landT = t; [gx, gz] = ermAt(s, 0); }
      }
      [car.x, car.z] = ermAt(s, 0); car.y = y; car.vx = v * ux; car.vz = v * uz; car.vyUp = vy;
    } else {
      const a = t - landT, go = a < stopAt ? 1 : 0;
      gx += ux * v * dt * go; gz += uz * v * dt * go;
      if (a > rAt) { gx += 500; rAt = Infinity; }
      hop = a > 8 && a < 9 ? 1.2 * Math.sin((a - 8) * Math.PI) : 0;
      car.x = gx; car.z = gz; car.y = ground + hop; car.airborne = hop > 0.01; car.touch = !car.airborne; car.vyUp = 0;
    }
    ej.update(car, dt);
    if (landT >= 0 && t - landT > after) break;
  }
  ej.reset();
  return sent;
}
const xs = (tr) => { const o = [[], [], []]; for (let i = 0; i < tr.n; i++) for (let k = 0; k < 3; k++) o[k].push(tr.data[i * FIELDS + k] / 100); return o; };
for (const [what, opt, lo, hi] of [
  ['a jump driven on along the ground for 30 s: the replay goes 20 s past the landing', {}, 21, 22],
  ['a jump and a stop 5 s after the landing: the replay ends 3 s into the stop', { stopAt: 5 }, 7.5, 8.5],
  ['a jump and R 6 s after the landing: the replay ends there', { rAt: 6 }, 5.5, 6.5],
  ['the same at 12 frames a second', { dt: 1 / 12 }, 0, 22],
]) {
  const sent = await drive(opt);
  const one = sent.length === 1 ? sent[0] : null;
  const after = one ? (one.tr.n - 1 - one.j.i1) * 0.1 : NaN;
  const [X, Z, Y] = one ? xs(one.tr) : [[], [], []];
  const why = one ? jumpRefused({ ...one.j, top: one.spec.ref.top }, X, Z, Y) : 'nothing sent';
  const kb = one ? (await pack(one.tr)).length / 1024 : 0;
  check(one && after >= lo && after <= hi && one.tr.n <= JUMP_SAMPLES && !why, `${what}: ${after.toFixed(1)} s after, ${one?.tr.n} samples, ${kb.toFixed(1)} KB packed`, why);
}
{
  // thrown up by a skylight 245 m before the edge (Martin 15 Dec 2026): said as not counted, nothing sent, no best kept;
  // a throw 70 m before it and a skylight's small hop that comes down on the roof again are jumps as before
  const a = await drive({ after: 3, kmh: 370, drop: 22, top: 405, toss: { s: 76, v: 36 } });
  check(a.length === 0 && a.said.length > 0 && a.said.every((j) => j.early), `a skylight's throw 245 m before the edge: ${a.said[0]?.m.toFixed(1)} m said not counted, ${a.length} sent`, '');
  const b = await drive({ after: 3, kmh: 370, drop: 22, top: 405, toss: { s: S0 + 70, v: 36 } });
  check(b.length === 1 && !b.said[0]?.early, `the same 70 m before the edge: ${b[0]?.j.m.toFixed(1)} m sent`, '');
  const c = await drive({ after: 3, kmh: 200, toss: { s: 76, v: 5 } });
  check(c.length === 1 && !c.said[0]?.early, `a hop off a skylight and down on the roof, then off the edge: ${c[0]?.j.m.toFixed(1)} m sent`, '');
}
{
  // the first touch by any part of the car is the landing (Martin 2 Dec 2026): a nose 1.2 m under the middle lands it sooner
  const [a] = await drive({ after: 5 }), [b] = await drive({ after: 5, nose: 1.2 });
  const [X, Z, Y] = b ? xs(b.tr) : [[], [], []];
  const why = b ? jumpRefused({ ...b.j, top: 210 }, X, Z, Y) : 'nothing sent';
  check(a && b && b.j.m < a.j.m - 0.5 && b.j.air < a.j.air && b.j.lx != null && !why, `nose first: ${b?.j.m.toFixed(1)} m against ${a?.j.m.toFixed(1)} m on the wheels`, why);
}
{
  // a Rocket's long flight (Martin 5 Dec 2026): out past where the car is written down near the hall, the replay still
  // has the whole of it, is sent and passes the rules
  const [a] = await drive({ after: 5, kmh: 400, drop: 30, g: G * 0.2, top: 405 });
  const [X, Z, Y] = a ? xs(a.tr) : [[], [], []];
  const why = a ? jumpRefused({ ...a.j, top: 405 }, X, Z, Y, true) : 'nothing sent';
  check(a && a.j.m > 600 && !why, `a Rocket's ${a?.j.m.toFixed(1)} m flight out past 950 m from the hall is sent and taken`, why);
}
{
  // a bounce (Martin 10 Dec 2026, "lets add bounce option"): thrown up again by the ground, the bank west of Raadi, the
  // jump flies on and says so (bn), whether the frame saw the touch or not; a small hop off the landing is no bounce
  const [a] = await drive({ after: 5 });
  for (const [what, b, thr] of [['a bounce, the touch seen', { v: 15, seen: true }], ['a bounce no frame touched (thrown up between two)', { v: 15, seen: false }], ["a Rocket's bounce at 300 km/h", { v: 25, seen: true }, true]]) {
    const [j] = await drive({ after: 5, bounce: b, ...(thr ? { kmh: 300, top: 405 } : {}) });
    const [X, Z, Y] = j ? xs(j.tr) : [[], [], []];
    const why = j ? jumpRefused({ ...j.j, top: thr ? 405 : 210 }, X, Z, Y, !!thr) : 'nothing sent';
    check(j && j.j.bn === 1 && j.j.m > (thr ? 0 : a.j.m + 20) && !why, `${what}: ${j?.j.m.toFixed(1)} m, bn ${j?.j.bn}`, why);
    if (j && !thr) {
      const bare = { ...j.j }; delete bare.bn;
      const no = jumpRefused({ ...bare, top: 210 }, X, Z, Y);
      check(no !== '', 'the same said without its bounce', no);
    }
  }
  const [h] = await drive({ after: 5, bounce: { v: 3, seen: true } });
  check(h && !h.j.bn && Math.abs(h.j.m - a.j.m) < 0.5, `a 3 m/s hop off the landing is the landing: ${h?.j.m.toFixed(1)} m against ${a.j.m.toFixed(1)} m`, h ? '' : 'nothing sent');
}
{
  // a skim (Martin 12 Dec 2026, 67's 447 m: "it seems like it actually jumped, but the jump part did not count"): the
  // wheels on a lip for a frame with the ground gone behind it, or down in a pit for half a second before the bank throws
  // the car up: it had not stayed down, the jump flies on and says so (bn). The landing is where it stays down for a second
  const a = await drive({ after: 5 });
  const rule = (j, thr = false) => { const [X, Z, Y] = j ? xs(j.tr) : [[], [], []]; return j ? jumpRefused({ ...j.j, top: thr ? 405 : 210 }, X, Z, Y, thr) : 'nothing sent'; };
  check(a.said.length === 1 && a.said[0].m === a[0].j.m, `a plain landing says its distance once: ${a.said.map((x) => x.m).join(', ')} m`, a.said.length === 1 ? '' : `${a.said.length} messages`);
  const k = await drive({ after: 5, skim: { drop: 6 } });
  check(k[0] && k[0].j.bn === 1 && k[0].j.m > a[0].j.m + 20 && k.said.length === 1 && !rule(k[0]), `wheels on a lip, a 6 m drop behind it: ${k[0]?.j.m.toFixed(1)} m against ${a[0].j.m.toFixed(1)} m to the lip, bn ${k[0]?.j.bn}`, rule(k[0]));
  const st = await drive({ after: 5, skim: { drop: 1 } });
  check(st[0] && !st[0].j.bn && Math.abs(st[0].j.m - a[0].j.m) < 0.5 && !rule(st[0]), `a 1 m step down behind the touch is the landing: ${st[0]?.j.m.toFixed(1)} m`, rule(st[0]));
  const pit = await drive({ after: 5, kmh: 300, top: 405, bounce: { v: 25, seen: true, after: 0.6 } });
  const flat = await drive({ after: 5, kmh: 300, top: 405 });
  check(pit[0] && pit[0].j.bn === 1 && pit[0].j.m > flat[0].j.m + 200 && pit.said.length === 2 && Math.abs(pit.said[0].m - flat[0].j.m) < 0.5 && pit.said[1].m === pit[0].j.m && !rule(pit[0], true),
    `a Rocket down in a pit for 0.6 s, then thrown up by the bank: ${pit.said.map((x) => `${x.m.toFixed(1)} m`).join(', then ')}, bn ${pit[0]?.j.bn}`, rule(pit[0], true));
  const late = await drive({ after: 5, kmh: 300, top: 405, bounce: { v: 25, seen: true, after: 1.3 } });
  check(late[0] && !late[0].j.bn && Math.abs(late[0].j.m - flat[0].j.m) < 0.5 && !rule(late[0], true), `down for 1.3 s before the bank: it had landed, ${late[0]?.j.m.toFixed(1)} m`, rule(late[0], true));
  // (put elsewhere half a second after the touch, before it is known to have stayed: it had not flown on, the jump is that)
  const r = await drive({ after: 5, rAt: 0.5 });
  check(r.length === 1 && Math.abs(r[0].j.m - a[0].j.m) < 0.5 && !r[0].j.bn && !rule(r[0]), `R half a second after the landing: the jump is kept, ${r[0]?.j.m.toFixed(1)} m`, rule(r[0]));
}
{
  // a landed jump is handed over to be kept as its metres are said and once it has stayed down (Martin 26 Dec 2026, an iPhone 13: "landing on the erm jump made a refresh
  // unfortunately. user said the jump was with boing to around 1100m"): what is kept 0.3 s after the touch passes the server's rules as it is, and is the jump sent later
  const rule = (k, thr) => { const [X, Z, Y] = xs(k.tr); return jumpRefused({ ...k.j, top: k.spec.ref.top }, X, Z, Y, thr); };
  const a = await drive({ after: 5 }), [k1, k2] = a.kept;
  check(a.kept.length === 2 && k1.sent === 0 && (k1.tr.n - 1 - k1.j.i1) * 0.1 < 0.6 && !rule(k1) && !rule(k2), `a landing is kept twice before it is sent, the first with ${((k1.tr.n - 1 - k1.j.i1) * 0.1).toFixed(1)} s after the touch in its replay`, rule(k1) || rule(k2));
  check(a.kept.every((k) => k.at === a[0].at && k.at > 0 && k.j.m === a[0].j.m && k.j.lx === a[0].j.lx), `both are the jump sent later: ${a.kept.map((k) => k.j.m).join(', ')} and ${a[0].j.m} m`, '');
  const b = await drive({ after: 5, kmh: 300, top: 405, bounce: { v: 25, seen: true, after: 0.6 } });
  check(b.kept.length === 3 && b.kept[0].j.m < b.kept[1].j.m - 200 && b.kept[1].j.bn === 1 && b.kept.every((k) => k.at === b[0].at && !rule(k, true)) && b.kept[2].j.m === b[0].j.m,
    `down in a pit, then thrown on: kept with ${b.kept.map((k) => `${k.j.m.toFixed(1)} m`).join(', ')}, one flight`, b.kept.map((k) => rule(k, true)).join(''));
  const c = await drive({ after: 3, kmh: 370, drop: 22, top: 405, toss: { s: 76, v: 36 } });
  check(c.kept.length === 0, 'a jump that does not count is not kept', '');
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
