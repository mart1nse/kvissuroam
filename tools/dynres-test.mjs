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
    if (drawn) d.frame(t - drawn, 3, null, Math.max(R, capMs), true, R * Math.ceil(capMs / R - 0.01) + Math.max(R, capMs) / 2);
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
// a step back up that the card cannot hold is not tried again for a minute, then two and four (until 24 Dec 2026 it was tried
// every eight seconds where the card is not timed, some frames late each time)
// (untimed: a frame is a refresh, or two where `late(t, sharpness)` says so; t in seconds. The steps taken as [t, sharpness, why])
function untimed(d, secs, late) {
  const out = [];
  let s = d.scale;
  for (let t = 0, i = 0; t < secs; i++) {
    const ms = late(t, s, i) ? 2 * R : R, v = d.frame(ms, 3, null, R, true);
    t += ms / 1000;
    if (v != null) { s = v; out.push([Math.round(t), v, d.why]); }
  }
  return out;
}
for (const computer of [false, true]) {
  // (fits at 95 % and not at 100)
  const tops = untimed(createDynres({ computer }), 900, (t, s) => 17.6 * s * s > R).filter(([, s]) => s === 1).map(([t]) => t);
  ok(tops.length === 5 && tops[2] - tops[1] > 110 && tops[4] - tops[3] > 230, `${computer ? 'a computer' : 'a phone'} that just cannot hold full sharpness, not timed: tried after ${tops.join(', ')} s`);
}
// A computer's own rules (Martin, 24 Dec 2026: 60 a second comes before the last tenths of the sharpness there)
const pc = () => createDynres({ computer: true });
{
  // going into a heavy stretch the load grows while the steps are taken: they are not found to buy nothing
  const got = untimed(pc(), 40, (t, s) => 12 * (1 + 0.55 * Math.min(1, t / 14)) * s * s + 2 > R);      // (14 to 20.6 ms at full sharpness within 14 s)
  ok(got.some(([, s]) => s <= 0.85) && !got.some(([, , why]) => why === 'no gain'), `the load grows with each step: goes on down (${got.map(([, s]) => s).join(', ')})`);
}
{
  // a card with time to spare slows its clock: its timer reads four fifths of a frame however little there is to do
  const back = (d) => { run(d, 20, { pix: 16 }); const low = d.scale; for (let t = 0; t < 120 * 60; t++) d.frame(R, 3, R * 0.8, R, true); return [low, d.scale]; };
  const [low, now] = back(pc()), [, phone] = back(createDynres());
  ok(low < 1 && now === 1, `two minutes without a late frame, the timer at 80 % all the while: ${low} back to ${now}`);
  ok(phone < 1, `(a phone goes by its timer: ${phone})`);
}
{
  // two late frames a second, the card not timed: they count in time
  const two = untimed(pc(), 30, (t, s, i) => s > 0.96 && i % 30 === 0), one = untimed(pc(), 60, (t, s, i) => s > 0.96 && i % 60 === 0);
  ok(two[0]?.[1] === 0.95 && two[0][0] < 8, `two pictures a second shown twice, not timed: ${two[0]?.[1]} after ${two[0]?.[0]} s`);
  ok(!one.length, 'one a second may be anything: full sharpness');
}
{
  // late for another reason than its pixels: two steps in a row that bought nothing, all given back, left alone for a minute
  const d = pc(), at = untimed(d, 200, (t, s, i) => i % 5 === 0).filter(([, , why]) => why === 'no gain').map(([t]) => t);
  ok(at.length === 3 && at[0] < 10 && at[1] - at[0] >= 60 && at[1] - at[0] < 75 && at[2] - at[1] >= 120, `late whatever its sharpness: given back after ${at.join(', ')} s`);
  ok(d.scale === 1 && !d.helps, 'and it does not claim to help');
}
{
  // while the hold has steps of its own to take (`wait`) the card's time alone is no reason, a frame that really came late is
  const d = pc();
  for (let t = 0; t < 20 * 60; t++) d.frame(R, 3, 16.3, R, true, R * 1.5, true);
  ok(d.scale === 1, 'the hold still has steps: a card at its limit with every frame on time is left to it');
  for (let t = 0; t < 10 * 60; t++) d.frame(t % 4 || d.scale < 0.93 ? R : 2 * R, 3, 17.5 * d.scale ** 2, R, true, R * 1.5, true);
  ok(d.scale === 0.9, `frames that really come late are not (${d.scale})`);
}
{
  // AUTO's frame rate and the sharpness together (`paced`, src/pace.js)
  const d = pc(), late = (secs, k) => { for (let t = 0; t < secs * 60; t++) d.frame(t % k ? R : 2 * R, 3, null, R, true); };
  late(2.2, 4);
  ok(d.scale === 0.9 && d.helps, `late, a step taken (${d.scale}): the frame rate waits for it`);
  ok(d.paced('missing', true) === 1, 'to a steady rate: full sharpness');
  for (let t = 0; t < 20 * 30; t++) d.frame(2 * R, 3, null, 2 * R, true, 2.5 * R);
  ok(!d.helps && d.scale === 1, 'all on time there: nothing given up');
  ok(d.paced('tried again', false) === 0.9, 'the faster rate tried again: as it was left');
  ok(d.paced('missed again', true) === 1, 'missed again: full sharpness');
  ok(d.paced('tried again', false) === 0.8, 'the next try a tenth lower');
}
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
