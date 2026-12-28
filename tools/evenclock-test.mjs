// The even steps of the game's time (src/evenclock.js). node tools/evenclock-test.mjs
import { createEvenClock } from '../src/evenclock.js';
let fails = 0;
const ok = (what, c, got) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}${c ? '' : `  (got ${JSON.stringify(got)})`}`); if (!c) fails++; };
const rnd = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);
// n frames at `hz`; late(i): refreshes a picture stays; stamp(t): the time the browser says; hint: the refresh the game measured
function drive({ hz = 60, n = 3600, late = () => 1, stamp = (t) => Math.round(t), hint = 1 / hz }) {
  const c = createEvenClock(); let t = 0, was = 0, sum = 0, worst = 0; const steps = [], raws = [];
  for (let i = 0; i < n; i++) { t += late(i) * 1000 / hz; const at = stamp(t, i), raw = (at - was) / 1000; was = at; const s = c.step(raw, hint); sum += s; steps.push(s); raws.push(raw); worst = Math.max(worst, Math.abs(sum - at / 1000)); }
  const tail = steps.slice(600), r = raws.slice(600), spread = (a) => (Math.max(...a) - Math.min(...a)) * 1000;
  return { spread: spread(tail), rawSpread: spread(r), worst: worst * 1000, least: Math.min(...steps) };
}
{ const r = drive({}); ok('60 Hz, whole milliseconds: steps within 0.2 ms of each other where they were 1', r.rawSpread >= 0.99 && r.spread < 0.2, r); ok('and the clock never off by 2 ms', r.worst < 2, r); }
{ const r = drive({ hint: 0.016 }); ok('the refresh measured as 16 ms (the shortest gaps): the same', r.spread < 0.2 && r.worst < 6, r); }
{ const r = drive({ hz: 120, n: 7200, late: () => 2 }); ok('120 Hz, every second refresh', r.spread < 0.2 && r.worst < 2, r); }
{ const q = rnd(5), r = drive({ late: () => (q() < 0.05 ? 2 : 1) }); ok('dropped frames keep their length: no drift', r.worst < 2 && r.spread > 16 && r.spread < 17, r); }
{ const q = rnd(9), r = drive({ stamp: (t) => t + q() * 0.02 }); ok('exact stamps (Chrome) stay as they are', r.spread < 0.2 && r.worst < 0.5, r); }
{ const q = rnd(3), r = drive({ late: () => 0.8 + q() * 2 }); ok('a variable screen: no drift, no step of nothing', r.worst < 4 && r.least > 0.01, r); }
{ const c = createEvenClock(); ok('the refresh not known yet: the raw step', c.step(0.017, 0) === 0.017); c.step(1 / 60, 1 / 60); ok('a tab that comes back: the raw step', Math.abs(c.step(3, 1 / 60) - 3) < 0.002); ok('no time gone by: next to nothing', c.step(0, 1 / 60) < 0.003); }
console.log(fails ? `\n${fails} failed` : '\nall ok'); process.exit(fails ? 1 : 0);
