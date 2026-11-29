// HIGH on a fast screen falls back to every second refresh when the device cannot hold every one
// (src/highpace.js): node tools/highpace-test.mjs
import { createHighPace } from '../src/highpace.js';

let failed = 0;
const check = (ok, msg) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${msg}`); if (!ok) failed++; };
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

// a screen of `hz`, a game whose frame takes `work(t)` ms: the gaps the page gets while every refresh is drawn
// (a frame over the refresh takes the next one), and the plain refresh once pictures stay `every` refreshes
function run(hz, work, seconds, { steady = () => true, js = 3 } = {}) {
  const p = createHighPace(), r = 1000 / hz;
  let t = 0, at = -1;
  while (t < seconds * 1000) {
    const w = work(t) + (rnd() - 0.5) * 0.6;
    const gap = p.every === 1 ? Math.max(1, Math.ceil(w / r - 1e-6)) * r : r;
    t += gap;
    const was = p.every;
    p.feed(gap + (rnd() - 0.5) * 0.4, t, steady(t), typeof js === 'function' ? js(t) : js);
    if (was === 1 && p.every > 1 && at < 0) at = t / 1000;
  }
  return { p, at };
}

{ const { p } = run(120, () => 5, 120); check(p.every === 1, `120 Hz held with room (5 ms of 8.3): every refresh (${p.every})`); }
{ const { p } = run(60, () => 19, 120); check(p.every === 1, `a 60 Hz screen never draws every second refresh, however slow (${p.every})`); }
{
  // Martin's Xiaomi: about a quarter of the frames take two refreshes
  const { p, at } = run(120, () => (rnd() < 0.25 ? 9.5 : 7.5), 120, { js: 7.5 });
  check(p.every === 2, `120 Hz, 7.5 ms of game code, a quarter of the frames late: every second refresh (${p.every})`);
  check(at > 0 && at < 8, `within seconds of steady driving (${at.toFixed(1)} s)`);
  check(Math.abs(p.refresh - 8.33) < 0.6, `the screen's refresh is read through the late frames (${p.refresh.toFixed(1)} ms)`);
}
{ const { p } = run(120, () => (rnd() < 0.25 ? 9.5 : 7.5), 300, { js: 7.5 }); check(p.every === 2, 'and it stays there: the code alone nearly fills a refresh'); }
{ const { p } = run(120, () => (rnd() < 0.25 ? 9.5 : 7.5), 60, { steady: () => false }); check(p.every === 1, 'not judged just after a start or behind the menu'); }
{
  // a fast computer with ten bad seconds (a place building itself): falls back, and tries every refresh again
  const { p, at } = run(144, (t) => (t > 20000 && t < 30000 && rnd() < 0.3 ? 9 : 3), 120, { js: 3 });
  check(at > 20 && at < 30, `a fast computer's bad spell is seen (${at.toFixed(1)} s)`);
  check(p.every === 1, `and it is back on every refresh afterwards (${p.every})`);
}
{ const { p } = run(240, () => (rnd() < 0.3 ? 5 : 3.9), 60, { js: 3.9 }); check(p.every === 3, `240 Hz that cannot be held: every third refresh, as AUTO draws (${p.every})`); }
{ const { p } = run(120, () => (rnd() < 0.05 ? 9.5 : 6), 120); check(p.every === 1, 'a late frame in twenty is left alone'); }

console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
