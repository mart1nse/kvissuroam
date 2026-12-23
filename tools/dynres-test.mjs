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
// a cap by the clock (40 or 50 on a 60 Hz screen, no card timer): the gaps the cap leaves on purpose are no late frames
// (an outside review, 20 Dec 2026: such a page stepped to 90 % and back, the device doing perfectly)
for (const fps of [50, 40]) {
  const d = createDynres(), capMs = 1000 / fps;
  let due = 0, drawn = 0;
  for (let t = 0; t < 60000; t += R) {
    if (t < due - R * 0.5) continue;
    due = t - due > R ? t + capMs : due + capMs;
    if (drawn) d.frame(t - drawn, 3, null, Math.max(R, capMs), true, R * Math.ceil(capMs / R - 0.01));
    drawn = t;
  }
  ok(d.scale === 1, `${fps} by the clock on a 60 Hz screen, nothing late: full sharpness (${d.scale}${d.why ? ', ' + d.why : ''})`);
}
// the card's own time each frame: a beat (every sixth frame past the refresh, the rest with room) is late frames; its
// running average never was (main.js now hands dynres each frame's own time)
{
  const beat = (t, s) => (t % 6 === 5 ? 19 : 10) * s * s + 1;
  const d = createDynres();
  for (let t = 0, s = 1; t < 30 * 60; t++) { const v = d.frame(R, 3, beat(t, s), R, true); if (v != null) s = v; }
  ok(d.scale < 1, `a card past the refresh every sixth frame, by each frame's own time: steps down (${d.scale})`);
  const e = createDynres();
  let ema = 10;
  for (let t = 0, s = 1; t < 30 * 60; t++) { ema += (beat(t, s) - ema) * 0.1; const v = e.frame(R, 3, ema, R, true); if (v != null) s = v; }
  ok(e.scale === 1, `the same by its running average: never seen (${e.scale})`);
}
// a full grid about to start: less sharp while the cars still stand, only where the card has no room, given back afterwards
{
  const d = createDynres();
  run(d, 10, { pix: 10 });
  ok(d.ahead(4) === null && d.scale === 1, 'five on the grid: nothing');
  ok(d.ahead(24) === 0.8 && d.scale === 0.8, `25 on the grid, the card at three quarters of a frame: ${d.scale}, ${d.why}`);
  run(d, 20, { pix: 19 });
  ok(d.scale >= 0.75 && d.scale <= 0.9, `the start is heavy: stays about there (${d.scale})`);
  const back = run(d, 60, { pix: 9 });
  ok(back === 1, `the field spreads out: back to full (${back})`);
  const e = createDynres();
  run(e, 10, { pix: 6 });
  ok(e.ahead(24) === null && e.scale === 1, 'the same grid, a card with room: nothing');
  const f = createDynres();
  run(f, 10, { pix: 8, timed: false });
  ok(f.ahead(12) === 0.85, `a phone whose card cannot be timed, 13 on the grid: ${f.scale}`);
  ok(run(f, 60, { pix: 8, timed: false }) === 1, 'and back up when nothing is late');
  const g = createDynres();
  run(g, 60, { pix: 2, rest: 16.5 });
  ok(g.ahead(24) === null, 'a card late whatever the sharpness: left alone');
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
