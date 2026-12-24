// A browser that saves the battery told from a slow computer (src/saver.js): made-up browsers in the garage. No page.
//   node tools/saver-test.mjs
import { createSaver } from '../src/saver.js';
import { createGovernor } from '../src/quality.js';
let bad = 0;
const check = (what, ok, got = '') => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${got !== '' ? ` (${got})` : ''}`); };
// a page in the garage for `s` seconds. rate: the pictures a second the browser hands out at most; work: ms the chip needs for a drawn one
// (the browser waits with its next call until the one before last is done); every: as src/main.js menuEvery (half the calls of a 60 Hz screen)
function garage(saver, { s = 20, rate = 60, work = 5, calm = true } = {}) {
  let t = 0, last = 0, busy = 0, drew = false, k = 0, asked = 0;
  const step = 1000 / rate;
  while (t < s * 1000) {
    let next = last + step;
    if (busy > next) next = Math.ceil(busy / (1000 / 60)) * (1000 / 60);
    const gap = next - last; last = t = next;
    saver.tick(gap, calm, drew);
    if (saver.asking) asked++;
    const every = saver.asking ? 3 : gap > 25 ? 1 : 2;
    drew = ++k % every === 0;
    if (drew) busy = Math.max(busy, t) + work;
  }
  return asked;
}
{ let said = []; const v = createSaver({ told: (f) => said.push(f) }); garage(v); check('a screen of 60, nothing held', v.fps === 0 && !said.length); }
{ let said = []; const v = createSaver({ told: (f) => said.push(f) }); const a = garage(v, { rate: 30 }); check('the browser hands out 30: found', v.fps === 30 && said.join() === '30', `asked for ${a} calls`); check('and asked once, some 1.5 s', a > 0 && a < 50);
  garage(v, { rate: 60, s: 2 }); check('the charger in, 60 again: let go within 2 s', v.fps === 0 && said.join() === '30,0'); }
{ const v = createSaver(); const a = garage(v, { work: 30, s: 14 }); check('a chip that needs 30 ms for the garage: not the browser', v.fps === 0, `asked for ${a} calls`); check('and not asked again and again', a < 60); }
{ const v = createSaver(); garage(v, { rate: 30, calm: false }); check('while things load it is not asked', v.fps === 0 && !v.asking); }
{ const v = createSaver(); garage(v, { rate: 30 }); garage(v, { rate: 30, calm: false, s: 60 }); check('held through a drive', v.fps === 30); }

// the governor told so: a small chip at its first rung, 30 a second from the browser, the card with room at 60
const run = (g, s, ms, gpu, js) => { const seen = []; for (let t = 0; t < s * 1000; t += ms) { const c = g.feed(ms, gpu(g.level), false, 1, 0, 0, js); if (c) seen.push(`${c.from}>${c.to} ${c.why}`); } return seen; };
const cost = [0.25, 0.36, 0.56, 0.94, 1.08, 1.34, 1.45], card = (k) => (l) => k * cost[l];
{ const g = createGovernor({ levels: 7, start: 1, cost, early: 0.72 }); g.heldTo(30); const m = run(g, 90, 33.3, card(22), 7); check('told: the level does not sink', g.level >= 1, m.join(', ')); check('told: nor is it climbed past what 60 a second allows', cost[g.level] * 22 < 16.7, `level ${g.level}, ${(cost[g.level] * 22).toFixed(1)} ms`); }
{ const g = createGovernor({ levels: 7, start: 1, cost, early: 0.72 }); const m = run(g, 60, 33.3, card(22), 7); check('not told, at the second rung from the bottom: back there with the cap known', g.level === 1 && g.capped > 0, m.join(', ')); }
{ const g = createGovernor({ levels: 7, start: 5, cost }); const m = run(g, 90, 33.3, card(9), 7); check('unplugged in a drive, the card timed: three rungs down bought nothing, all given back', g.level >= 5 && Math.round(g.capped) === 30, m.join(', ')); }
{ // the game's own code is the limit: 34 ms at the top, less with every rung, never even
  const g = createGovernor({ levels: 7, start: 6, cost }); let i = 0; const seen = [];
  for (let t = 0; t < 120000;) { const ms = [22, 24, 26, 28, 30, 32, 34][g.level] + (i++ % 3) * 3; t += ms; const c = g.feed(ms, 6 * cost[g.level], false, 1, 0, 0, ms * 0.9); if (c) seen.push(`${c.from}>${c.to} ${c.why}`); }
  check('a slow processor is no battery saver: the level goes down', g.level <= 1 && !g.capped, seen.join(', ')); }
{ // (two rungs that take sharpness alone are gone past where the game's own code is the limit)
  const thin = (i) => i === 6 || i === 5, g = createGovernor({ levels: 7, start: 6, cost, thin }); let first = null, i = 0;
  while (!first && i < 2000) first = g.feed(26 + (i++ % 3) * 3, 5, false, 1, 0, 0, 24);
  check('a slow processor: rungs of sharpness alone gone past', first?.to === 3, `${first?.from}>${first?.to}`);
  const h = createGovernor({ levels: 7, start: 6, cost, thin }); first = null; i = 0;
  while (!first && i < 2000) first = h.feed(26 + (i++ % 3) * 3, 22, false, 1, 0, 0, 6);
  check('a slow card: sharpness first, as ever', first?.to === 5, `${first?.from}>${first?.to}`); }
{ // the first minute on a small chip
  const g = createGovernor({ levels: 7, start: 1, cost, early: 0.72 }), f = createGovernor({ levels: 7, start: 1, cost });
  const at = (g) => { let t = 0; while (t < 180000 && g.level < 2) { t += 16.7; g.feed(16.7, 9 * cost[g.level] / cost[1], false, 1, 0, 0, 5); } return t / 1000; };
  const a = at(g), b = at(f); check('a small chip climbs to a rung of 14 ms after its first minute, another at once', a > 60 && a < 80 && b < 15, `${a.toFixed(0)} s, ${b.toFixed(0)} s`); }
console.log(bad ? `${bad} FAILED` : 'ALL OK');
process.exit(bad ? 1 : 0);
