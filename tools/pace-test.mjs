// src/pace.js: the steady frame rate (FRAME RATE in the options). Drives it with made-up screens and devices, no page.
//   node tools/pace-test.mjs
import { createPace } from '../src/pace.js';
import { createGovernor } from '../src/quality.js';

let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };

// a seeded random, so every run is the same
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

// A device on a screen of `hz`: work() gives the ms a frame takes the device (game code and card together) and how much
// of it the page's own code is; card: whether the card can be timed. Steps the screen's refreshes for `s` seconds:
// a frame is drawn at the first refresh at or after the previous one's work is done and `every` refreshes have gone.
// Returns what the pace did: the drawn gaps and the pace's extra over time.
function run(p, { hz = 60, base = 1, s = 60, work, card = true, steady = () => true, clock = { t: 0 } }) {
  const R = 1000 / hz, out = { gaps: [], extras: [] };
  let last = clock.t, busyTill = clock.t, prevTick = clock.t;
  const end = clock.t + s * 1000;
  for (let t = clock.t + R; t <= end; t += R) {
    p.tick(t - prevTick < R * 0.5 ? R : t - prevTick);
    prevTick = t;
    if (t < busyTill - 0.01) continue;                      // (the device is still on the last frame: this refresh is missed)
    const every = p.every(base);
    if (t - last < R * (every - 0.5)) continue;             // (as main.js skipRefresh)
    const gap = t - last;
    last = t;
    const w = work(t);
    busyTill = t + w.total;
    p.frame(gap, w.js, card ? w.total - w.js : null, steady(t), base);
    out.gaps.push(gap);
    out.extras.push([t, p.extra]);
  }
  clock.t = end;
  return out;
}
const unevenShare = (gaps, R, every) => gaps.filter((g) => g > R * (every + 0.5)).length / gaps.length;

// 1. a smooth device never gets a steady cap
{
  const p = createPace({ saved: 'auto', store: false });
  const r = run(p, { s: 120, work: () => ({ total: 9 + rnd() * 4, js: 4 }) });
  ok(p.extra === 0 && r.extras.every(([, e]) => e === 0), 'a device that holds 60 stays at 60');
  ok(Math.abs(p.refresh - 1000 / 60) < 0.5, `the screen's refresh found: ${p.refresh.toFixed(2)} ms`);
}
// 2. an uneven device (half its frames over a refresh) goes to a steady 30 after about ten seconds, and is even there
{
  const p = createPace({ saved: 'auto', store: false });
  const r = run(p, { s: 40, work: () => ({ total: 13 + rnd() * 9, js: 6 }) });
  const at = r.extras.find(([, e]) => e > 0)?.[0];
  ok(p.extra === 1, `uneven at 60: steady 30 (${p.line(1)})`);
  ok(at > 9000 && at < 14000, `after ${(at / 1000).toFixed(1)} s of missing (5 windows of 2 s)`);
  const after = r.gaps.slice(r.extras.findIndex(([, e]) => e > 0) + 2);
  ok(unevenShare(r.gaps.slice(0, 300), 1000 / 60, 1) > 0.2 && after.every((g) => Math.abs(g - 1000 / 30) < 1), `before: ${Math.round(unevenShare(r.gaps.slice(0, 300), 1000 / 60, 1) * 100)} % of pictures a refresh late; after: every picture 33.3 ms`);
  ok(p.refresh > 16 && p.refresh < 17.4, `the refresh is still the screen's (${p.refresh.toFixed(2)} ms), not the slow calls' mean`);
}
// 3. not while standing (garage, GETTING READY): nothing is judged
{
  const p = createPace({ saved: 'auto', store: false });
  run(p, { s: 40, work: () => ({ total: 13 + rnd() * 9, js: 6 }), steady: () => false });
  ok(p.extra === 0, 'nothing judged while not driving');
}
// 4. with the card timed: room again (the heavy part over) gives a try at 60 after 20 s, which holds
{
  const p = createPace({ saved: 'auto', store: false }), clock = { t: 0 };
  run(p, { s: 14, work: () => ({ total: 13 + rnd() * 9, js: 6 }), clock });
  ok(p.extra === 1, 'steady 30 under load');
  run(p, { s: 8, work: () => ({ total: 7 + rnd() * 2, js: 3 }), clock });
  ok(p.extra === 1, 'not back up before 20 s at 30');
  run(p, { s: 30, work: () => ({ total: 7 + rnd() * 2, js: 3 }), clock });
  ok(p.extra === 0 && p.tries === 1, `back to 60 once there is room (tries ${p.tries})`);
  run(p, { s: 60, work: () => ({ total: 7 + rnd() * 2, js: 3 }), clock });
  ok(p.extra === 0, 'and it holds');
}
// 5. where the card cannot be timed: a try after a minute that misses goes back, the next waits longer, three and done
{
  const p = createPace({ saved: 'auto', store: false }), clock = { t: 0 };
  const heavy = () => ({ total: 13 + rnd() * 9, js: 4 });       // (the page's code is light: the card is the heavy part, unseen)
  run(p, { s: 30, work: heavy, card: false, clock });
  ok(p.extra === 1, 'steady 30, card not timed');
  const times = [];
  let was = p.extra;
  for (let k = 0; k < 900; k++) {
    run(p, { s: 1, work: heavy, card: false, clock });
    if (p.extra !== was) { times.push([Math.round(clock.t / 1000), p.extra]); was = p.extra; }
  }
  const ups = times.filter(([, e]) => e === 0).map(([t]) => t), downs = times.filter(([, e]) => e === 1).map(([t]) => t);
  ok(ups.length === 3, `three tries at 60, at ${ups.join(', ')} s; back at ${downs.join(', ')} s`);
  ok(ups[1] - downs[0] > (ups[0] - 30) * 1.6, 'each try waits longer than the one before');
  ok(p.extra === 1, 'then steady 30 for the visit');
  ok(downs.every((d, i) => d - ups[i] < 16), 'a failed try lasts under 15 s');
}
// 6. a 120 Hz screen, AUTO drawing every 2nd refresh (60): an uneven 60 goes to a steady 40, and a device that cannot
//    hold 40 either to 30, never further
{
  const p = createPace({ saved: 'auto', store: false }), clock = { t: 0 };
  run(p, { hz: 120, base: 2, s: 30, work: () => ({ total: 15 + rnd() * 6, js: 5 }), clock });
  ok(p.extra === 1 && Math.round(1000 / (p.refresh * p.every(2))) === 40, `120 Hz, uneven 60: ${p.line(2)}`);
  run(p, { hz: 120, base: 2, s: 30, work: () => ({ total: 22 + rnd() * 10, js: 5 }), clock });
  ok(p.extra === 2 && Math.round(1000 / (p.refresh * p.every(2))) === 30, `uneven 40: ${p.line(2)}`);
  run(p, { hz: 120, base: 2, s: 60, work: () => ({ total: 30 + rnd() * 20, js: 5 }), clock });
  ok(p.extra === 2, 'never under 28 a second');
}
// 7. the fixed choices
{
  const p = createPace({ saved: '40', store: false });
  run(p, { hz: 60, s: 3, work: () => ({ total: 5, js: 2 }) });
  ok(p.can('40') && p.every(1) === 1 && Math.abs(p.gapMs(1) - 25) < 1e-9 && !p.even('40'), `40 on a 60 Hz screen: a cap by the clock (${p.line(1)})`);
  const q = createPace({ saved: '40', store: false });
  run(q, { hz: 120, base: 2, s: 3, work: () => ({ total: 5, js: 2 }) });
  ok(q.every(2) === 3 && q.gapMs(2) === 0 && q.even('40'), `40 on a 120 Hz screen: every 3rd refresh (${q.line(2)})`);
  q.set('30');
  ok(q.every(2) === 4 && q.gapMs(2) === 0, '30 on a 120 Hz screen: every 4th');
  q.set('50');
  ok(q.every(2) === 2 && Math.abs(q.gapMs(2) - 20) < 1e-9, `50 on a 120 Hz screen: a cap by the clock (${q.line(2)})`);
  q.set('full');
  ok(q.every(2) === 2 && q.line(2) === '' && q.gapMs(2) === 0, 'FULL: as the screen and the level give it');
  const h = createPace({ saved: '40', store: false });
  run(h, { hz: 144, s: 3, work: () => ({ total: 5, js: 2 }) });
  ok(h.every(1) === 1 && Math.abs(h.gapMs(1) - 25) < 1e-9, `144 Hz: 40 not even, a cap by the clock (${h.line(1)})`);
  h.set('50');
  ok(h.every(1) === 3 && h.gapMs(1) === 0, `144 Hz: 50 is every 3rd refresh (${h.line(1)})`);
  h.set('30');
  ok(h.every(1) === 5 && h.gapMs(1) === 0, '144 Hz: 30 is every 5th');
  const c = createPace({ saved: '50', store: false });
  run(c, { hz: 100, s: 3, work: () => ({ total: 5, js: 2 }) });
  ok(c.every(1) === 2 && c.gapMs(1) === 0, `100 Hz: 50 is every 2nd refresh (${c.line(1)})`);
  const d = createPace({ saved: '50', store: false });
  run(d, { hz: 48, s: 3, work: () => ({ total: 5, js: 2 }) });
  ok(d.every(1) === 1 && d.gapMs(1) === 0, 'a screen slower than the cap: nothing held');
  const f = createPace({ saved: 'full', store: false });
  run(f, { s: 40, work: () => ({ total: 13 + rnd() * 9, js: 6 }) });
  ok(f.extra === 0 && f.every(1) === 1, 'FULL: never steadied, however uneven');
}
// 7b. a cap by the clock as main.js frame draws it (skipRefresh with capMs): the cap's rate on average, a picture one or
// two refreshes, never three; a device that falls behind is drawn at once and counted again from there
{
  const cap = (hz, base, choice, s = 10, slow = () => 0) => {
    const p = createPace({ saved: choice, store: false });
    const R = 1000 / hz;
    for (let t = R; t < 3000; t += R) p.tick(R);
    let drawn = 0, due = 0, n = 0, busy = 0;
    const gaps = [];
    for (let t = 0; t <= s * 1000; t += R) {
      if (t < busy - 0.01) continue;
      const every = p.every(base), gap = p.gapMs(base);
      if (every > 1 && t - drawn < R * (every - 0.5)) continue;
      if (gap > 0) { if (t < due - R * 0.5) continue; due = t - due > R ? t + gap : due + gap; }
      if (n++) gaps.push(t - drawn);
      drawn = t;
      busy = t + slow(n);
    }
    return { fps: gaps.length / (gaps.reduce((a, b) => a + b, 0) / 1000), gaps, R };
  };
  const a = cap(60, 1, '50');
  ok(Math.abs(a.fps - 50) < 0.5 && a.gaps.every((g) => g < a.R * 2.5), `50 on 60 Hz: ${a.fps.toFixed(1)} a second, one or two refreshes a picture`);
  const b = cap(60, 1, '40');
  ok(Math.abs(b.fps - 40) < 0.5 && b.gaps.every((g) => g < b.R * 2.5), `40 on 60 Hz: ${b.fps.toFixed(1)} a second`);
  const c = cap(120, 2, '50');
  ok(Math.abs(c.fps - 50) < 0.5, `50 on 120 Hz (every 2nd refresh before the cap): ${c.fps.toFixed(1)} a second`);
  const d = cap(165, 2, '50');
  ok(Math.abs(d.fps - 50) < 0.7, `50 on 165 Hz: ${d.fps.toFixed(1)} a second`);
  // (59.94 Hz, a common screen, and 60.00: 50 is a cap by the clock, not one refresh a picture at the full rate; the
  // tolerance for "whole refreshes" was 0.2 and 60 / 50 is 1.2, an outside review of 20 Dec 2026)
  for (const hz of [59.94, 60, 60.02]) {
    const z = cap(hz, 1, '50');
    ok(Math.abs(z.fps - 50) < 0.6, `50 on ${hz} Hz: ${z.fps.toFixed(1)} a second, not the screen's rate`);
  }
  const e = cap(60, 1, '50', 10, (n) => (n % 50 === 0 ? 120 : 0));
  ok(e.fps < 50.5 && e.gaps.filter((g) => g < e.R * 0.5).length === 0, `a device that stalls now and then is not drawn twice to catch up (${e.fps.toFixed(1)} a second)`);
}
// 8. a change of graphics level resets the count (AUTO's detail has its say first)
{
  const p = createPace({ saved: 'auto', store: false });
  const R = 1000 / 60;
  for (let i = 0; i < 120; i++) p.tick(R);
  for (let k = 0; k < 30; k++) for (let i = 0; i < 40; i++) p.frame(i % 2 ? 2 * R : R, 5, 10, true, 1, i === 0 && k % 4 === 0);
  ok(p.extra === 0, 'a level change every 8 s keeps it from stepping');
}
// 8b. test runs (decide false): AUTO never steadies
{
  const p = createPace({ saved: 'auto', store: false, decide: false });
  run(p, { s: 40, work: () => ({ total: 13 + rnd() * 9, js: 6 }) });
  ok(p.extra === 0, 'a page that does not decide (automated test runs) never steadies');
}
// 9. AUTO's detail while the frames are held steady (src/quality.js): judged as at the faster rate, no rung climbed
{
  const g = createGovernor({ levels: 9, start: 4 });
  let moved = null;
  for (let t = 0; t < 120000; t += 33.3) moved = g.feed(33.3 / 2, 6, true) || moved;
  ok(!moved && g.level === 4, 'held at 30 with room: no rung climbed');
  const h = createGovernor({ levels: 9, start: 4 });
  for (let t = 0; t < 120000; t += 33.3) moved = h.feed(33.3 / 2, 6, false) || moved;
  ok(h.level > 4, `the same frames not held: climbs as before (to ${h.level})`);
  const k = createGovernor({ levels: 9, start: 4 });
  for (let t = 0; t < 30000; t += 60) k.feed(60 / 2, null, true);
  ok(k.level < 4, `held at 30 and still slower (17 a second): goes down (to ${k.level})`);
}
// 10. the page on time and the card's timer over the refresh: no reason to steady. (From 19 to 24 Dec 2026 it was one: Rapla
//     with a crowd on Martin's Mac, the card past the refresh in 425 of 600 frames. That timer reads more there than there is
//     time for, src/cardtrust.js, and AUTO held him at 30 on every lap that FULL drew at an even 60)
{
  const R = 1000 / 60;
  const drive = (p, s, card) => { for (let i = 0; i < s * 60; i++) { p.tick(R); const e = p.every(1); if (i % e) continue; p.frame(R * e, 3, card(), true, 1); } };
  for (const computer of [false, true]) {
    const p = createPace({ saved: 'auto', store: false, computer });
    drive(p, 120, () => 17 + rnd() * 9);
    ok(p.extra === 0, `${computer ? 'a computer' : 'a phone'}: card 17 to 26 ms by its timer, every picture on time: stays at 60`);
  }
}
// 11. a computer's own rules (Martin, 24 Dec 2026: "in more higher perf machines we could prioritize higher fps aswell? ...
//     cannot come on the cost on hitchiness"): 60 tried again by itself, soon at first
const pc = (o = {}) => createPace({ saved: 'auto', store: false, computer: true, ...o });
const heavy = () => ({ total: 13 + rnd() * 9, js: 4 });         // (half its pictures a refresh late)
// the times (s) and rates of AUTO's steps over so many seconds
function steps(p, s, work, clock, o = {}) {
  const r = run(p, { s, work, clock, ...o }), out = [];
  let was = null;
  for (const [t, e] of r.extras) { if (was !== null && e !== was) out.push([t / 1000, e]); was = e; }
  return out;
}
{
  // a heavy stretch, then a card that takes 14 of 16.7 ms: enough for 60 all day, but no "room" by a phone's rule (4.)
  const p = pc(), clock = { t: 0 }, light = () => ({ total: 13 + rnd() * 2, js: 4 });
  run(p, { s: 14, work: heavy, clock });
  ok(p.extra === 1, `a heavy stretch: ${p.line(1)}`);
  const up = steps(p, 60, light, clock);
  ok(up.length === 1 && p.extra === 0 && up[0][0] > 29 && up[0][0] < 34, `lighter again, though the card takes four fifths of a refresh: 60 after ${(up[0]?.[0] - 10).toFixed(0)} s, and it holds`);
  const q = createPace({ saved: 'auto', store: false }), c = { t: 0 };
  run(q, { s: 14, work: heavy, clock: c });
  run(q, { s: 60, work: light, clock: c });
  ok(q.extra === 1, '(a phone keeps its steady rate there: its graphics come first)');
}
{
  // too weak for 60 for good: tries ever more seldom, each over in some three seconds, never given up
  const p = pc(), clock = { t: 0 }, all = steps(p, 3000, heavy, clock);
  const ups = all.filter(([, e]) => e === 0).map(([t]) => t), downs = all.filter(([, e]) => e === 1).map(([t]) => t);
  const waits = ups.map((t, i) => Math.round(t - downs[i]));
  ok([20, 60, 180, 540, 600, 600].every((w, i) => waits[i] >= w - 1 && waits[i] <= w + 4), `too weak for 60: tried again after ${waits.join(', ')} s`);
  ok(ups.every((t, i) => downs[i + 1] - t < 4), `each try over in ${Math.max(...ups.map((t, i) => downs[i + 1] - t)).toFixed(1)} s at most`);
  ok(/tried again in \d+ (s|min)\)$/.test(p.line(1)), `and the options window says when: ${p.line(1)}`);
}
{
  // what it learnt is forgotten a step for every minute at 60
  const p = pc(), clock = { t: 0 }, light = () => ({ total: 10, js: 4 });
  steps(p, 120, heavy, clock);
  steps(p, 400, light, clock);
  ok(p.extra === 0, 'light for six minutes: back at 60');
  const again = steps(p, 60, (t) => (t < 535000 ? heavy() : light()), clock);
  ok(again.length === 2 && again[1][0] - again[0][0] < 24, `a heavy stretch after that: 60 again after ${(again[1]?.[0] - again[0]?.[0]).toFixed(0)} s, as the first time`);
}
{
  // while less sharpness still helps the rate waits for it, but not for ever, nor where most pictures are late
  const first = (easier, work) => { const p = pc({ easier: () => easier }); return steps(p, 40, work, { t: 0 })[0]?.[0] ?? 0; };
  const few = (() => { let i = 0; return () => ({ total: i++ % 4 === 0 ? 18 : 12, js: 4 }); });
  const a = first(false, few()), b = first(true, few()), c = first(true, () => ({ total: 20 + rnd() * 3, js: 4 }));
  ok(a > 9 && a < 14, `a quarter of the pictures late, nothing else to give up: steady after ${a.toFixed(0)} s`);
  ok(b > 15 && b < 20, `the sharpness being given up meanwhile: after ${b.toFixed(0)} s`);
  ok(c > 9 && c < 14, `nearly all of them late: after ${c.toFixed(0)} s all the same`);
}
{
  // the browser goes over to 30 calls a second to save the battery: a picture each of them, not every second one
  const p = pc(), clock = { t: 0 };
  run(p, { s: 14, work: heavy, clock });
  ok(p.extra === 1, 'steady 30 on a 60 Hz screen');
  run(p, { hz: 30, s: 9, work: () => ({ total: 8, js: 3 }), clock });
  ok(p.extra === 0 && Math.abs(p.refresh - 1000 / 30) < 0.5, `the browser calls 30 times a second: ${(1000 / (p.refresh * p.every(1))).toFixed(0)} a second, not 15`);
}
{
  // a 120 Hz screen and a card so busy that no two calls come a refresh apart: still a screen of 120
  const p = pc();
  for (let i = 0; i < 240; i++) p.tick(1000 / 120);
  for (let i = 0; i < 2400; i++) p.tick((1000 / 120) * (2 + Math.floor(rnd() * 3)));
  ok(Math.abs(p.refresh - 1000 / 120) < 0.2, `calls 17, 25 and 33 ms apart on a 120 Hz screen: ${(1000 / p.refresh).toFixed(0)} Hz still`);
  for (let i = 0; i < 360; i++) p.tick(1000 / 60);
  ok(Math.abs(p.refresh - 1000 / 60) < 0.2, `every one of them 17 ms apart: a screen of ${(1000 / p.refresh).toFixed(0)} Hz now`);
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
