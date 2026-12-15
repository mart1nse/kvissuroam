// The frame's sharpness in small steps (src/dynres.js): simulated cards, no page.  node tools/dynres-test.mjs
import { createDynres } from '../src/dynres.js';

let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
const R = 16.7;
// a card whose time is `pix` ms at full sharpness for its pixels plus `rest`, with a little noise; `timed` or not
function run(d, secs, { pix, rest = 2, timed = true, js = 3, noise = 1.5 }, s0) {
  let s = s0 ?? d.scale, rnd = 1;
  const r = () => { rnd = (rnd * 16807) % 2147483647; return rnd / 2147483647; };
  for (let t = 0; t < secs * 60; t++) {
    const card = pix * s * s + rest + (r() - 0.5) * 2 * noise + (r() < 0.04 ? 3 : 0);
    const ms = timed ? R : card > R * 0.98 ? 2 * R : R;
    const v = d.frame(ms, js, timed ? card : null, R, true);
    if (v != null) s = v;
  }
  return s;
}

{
  const d = createDynres();
  run(d, 10, { pix: 10 });
  ok(d.scale === 1, 'a card with room stays at full sharpness');
}
{
  const d = createDynres();
  const s = run(d, 30, { pix: 16 });
  ok(s < 1 && s >= 0.7, `pixels at the limit: steps down (to ${s})`);
  ok(s >= 0.8, `and not further than it needs (${s})`);
  const back = run(d, 60, { pix: 9 });
  ok(back === 1, `the load drops: back to full (${back})`);
}
{
  const d = createDynres();
  const s = run(d, 60, { pix: 2, rest: 16.5 });
  ok(s === 1, `a card late whatever the frame's size (not its pixels): given back (${s}, ${d.why})`);
  const again = run(d, 120, { pix: 2, rest: 16.5 });
  ok(again === 1, 'and left alone for minutes after');
}
{
  const d = createDynres();
  const s = run(d, 40, { pix: 17, timed: false });
  ok(s < 1, `a phone (no card timer), frames late while its code is quick: steps down (${s})`);
  const back = run(d, 60, { pix: 8, timed: false });
  ok(back === 1, `and back up when nothing is late (${back})`);
}
{
  const d = createDynres();
  let s = 1;
  for (let i = 0; i < 20; i++) s = Math.min(s, run(d, 1, { pix: 40 }));
  ok(s >= 0.7, `never under 70 % (${s})`);
}
{
  const d = createDynres();
  // frames late because the page's own code is slow: not the card's pixels
  const s = run(d, 30, { pix: 17, timed: false, js: 14 });
  ok(s === 1, 'untimed frames late from the game code: nothing given up');
}
{
  const d = createDynres();
  run(d, 30, { pix: 16 });
  d.on = false;
  ok(d.scale === 1, 'switched off: full sharpness');
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
