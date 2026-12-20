// The effect weigh (src/weigh.js): node tools/weigh-test.mjs
// A made-up card whose frame costs a base plus each effect that is on, with noise, a slow drift, clouds drifting across
// the view (a swing of 10 ms over some 25 s, as on Martin's Mac at 2560 x 1440), a beat of one heavy frame in six and the
// odd wild frame. Holds that each effect's weighed cost is its own, that everything is put back,
// and that a run broken off puts everything back and keeps nothing.
import { createWeigh } from '../src/weigh.js';

let bad = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${got !== undefined ? `: ${got}` : ''}`); if (!cond) bad++; };

const COST = { fog: 2.4, lens: 0.9, clouds: 1.6, free: 0, mirror: 2.2 };      // (mirror: and its beat, 6 ms one frame in six = 1 more)
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
function run(stopAt = -1) {
  const on = Object.fromEntries(Object.keys(COST).map((k) => [k, true]));
  const w = createWeigh();
  const effects = Object.keys(COST).map((k) => ({ id: k, name: k.toUpperCase(), off() { on[k] = false; }, on() { on[k] = true; }, settle: k === 'mirror' ? 60 : undefined }));
  w.start(effects);
  const lag = [];
  let f = 0;
  while (w.running && f < 40000) {
    if (f === stopAt) { w.stop('the car moved'); break; }
    w.frame();
    let ms = 30 + f * 0.0005 + 5 * Math.sin(f / 240) + (rnd() - 0.5) * 0.8 + (f % 6 === 5 && on.mirror ? 6 : 0) + (rnd() < 0.01 ? 40 : 0);
    for (const k in COST) if (on[k]) ms += COST[k];
    lag.push(ms);
    if (lag.length > 3) w.note(lag.shift());      // (the card's answer comes three frames late)
    f++;
  }
  return { w, on, f };
}
{
  const { w, on, f } = run();
  ok('finishes', !w.running && w.why === 'done', `${f} frames`);
  ok('everything back on', Object.values(on).every(Boolean));
  for (const r of w.result.items) ok(`${r.name} weighed near ${COST[r.id]} ms (within its ±, twice over)`, Math.abs(r.ms - COST[r.id] - (r.id === 'mirror' ? 1 : 0)) < Math.max(0.35, 2 * r.err), r.ms.toFixed(2));
  ok('sorted heaviest first', w.result.items[0].id === 'mirror');
  ok('text has a line each', w.text('head').split('\n').length === 2 + Object.keys(COST).length);
  console.log(w.text('made-up card'));
}
{
  const { w, on } = run(1000);
  ok('broken off: not running, nothing kept', !w.running && !w.result && w.why === 'the car moved');
  ok('broken off: everything back on', Object.values(on).every(Boolean));
  ok('again after a break', w.start([{ id: 'x', name: 'X', off() {}, on() {} }]) === true);
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
