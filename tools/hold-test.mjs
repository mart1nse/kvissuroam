// Holding the screen's refresh (src/hold.js): node tools/hold-test.mjs
// A made-up card on a 60 Hz screen: its time for a frame is a base, less what each step given up buys, with one
// frame in six heavier (the car's look round). Holds when a step is taken, judged, given back and left alone.
import { createHold } from '../src/hold.js';

let bad = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${got !== undefined ? `: ${got}` : ''}`); if (!cond) bad++; };
const R = 1000 / 60;

// drive(seconds): feeds frames; card(k, f) is the card's ms at step k for frame f. Returns the moves made.
function rig(steps, card, keep = 0) {
  const h = createHold(steps, null, keep);
  let f = 0, t = 0;
  const log = [];
  return {
    h, log,
    drive(seconds, refresh = R) {
      const moves = [];
      for (let i = 0; i < Math.round(seconds * 1000 / refresh); i++, f++) {
        t += refresh;
        const m = h.note(card(h.step, f, t), refresh);
        if (m) { moves.push({ ...m, at: +(t / 1000).toFixed(1) }); log.push(m); }
      }
      return moves;
    },
  };
}
const spiky = (base, spike = 2.2) => (f) => base + (f % 6 === 3 ? spike : 0);

{ // a card with room: nothing is ever given up
  const r = rig(3, (k, f) => spiky(11)(f));
  const m = r.drive(120);
  ok('a card at 11 ms with a spike to 13.2: no step in two minutes', m.length === 0 && r.h.step === 0);
}
{ // his recording: 14.4 ms and one frame in six over the refresh; each step buys 0.8 ms
  const r = rig(3, (k, f) => spiky(14.4 - 0.8 * k)(f));
  const m = r.drive(60);
  ok('14.4 ms with one frame in six at 16.6: the first step within 2 s', m[0]?.to === 1 && m[0].why === 'late' && m[0].at <= 2, JSON.stringify(m[0]));
  ok('two steps taken (13.6 + 2.2 is still at the limit of 15.7, 12.8 + 2.2 is not), then held', r.h.step === 2 && m.length === 2, JSON.stringify(m));
  ok('each step judged by what the card did', r.h.gains[1]?.[0] > r.h.gains[1]?.[1] && r.h.gains[2]?.[0] > r.h.gains[2]?.[1], JSON.stringify(r.h.gains));
  ok('not said to be outside the game', !r.h.outside);
  const m2 = r.drive(120);
  ok('nothing given back in two more minutes: the mean of the card is not under eight tenths of a refresh', m2.length === 0 && r.h.step === 2, JSON.stringify(m2));
}
{ // the load goes away (the first lap's): everything is given back, a step at a time
  let heavy = true;
  const r = rig(3, (k, f) => spiky((heavy ? 14.4 : 10.5) - 0.8 * k)(f));
  r.drive(30);
  ok('steps taken while it is heavy', r.h.step === 2, r.h.step);
  heavy = false;
  const m = r.drive(60);
  ok('all given back within a minute once the card is calm', r.h.step === 0 && m.every((x) => x.why === 'room'), JSON.stringify(m));
  ok('the first no sooner than 7 s after', m[0].at >= 37, m[0]?.at);
  const m2 = r.drive(120);
  ok('and it stays so', m2.length === 0);
}
{ // the card is late whatever is given up (another app on the card): two steps that buy nothing are given back
  const r = rig(3, (k, f) => spiky(14.4)(f));
  const m = r.drive(40);
  ok('two steps tried, both given back as no gain', m.length === 3 && m[2].why === 'no gain' && m[2].to === 0 && r.h.step === 0, JSON.stringify(m));
  ok('said to be outside the game', r.h.outside);
  const m2 = r.drive(200);
  ok('left alone for five minutes', m2.length === 0, JSON.stringify(m2));
  const m3 = r.drive(120);
  ok('then tried once more, and left alone for longer', m3.length === 3 && m3[2].why === 'no gain' && r.h.step === 0, JSON.stringify(m3));
  ok('ten minutes this time', r.drive(540).length === 0);
}
{ // his Mac at Ahvenisto, 30 Dec 2026: 15.5 ms a frame, 23 to 26 in ten of the mirror's fifteen; in fewer frames the mean hardly moves
  const card = (k, f) => 15.5 + (f % 15 < (k >= 1 ? 6 : 10) ? (k >= 1 ? 12 : 7.2) : 0);
  const r = rig(5, card, 3), m = r.drive(60);
  ok('the first three, out of sight, are never given back as buying nothing', r.h.step === 3 && !m.some((x) => x.to < 3 && x.why === 'no gain'), JSON.stringify(m));
  ok('those past them are, and the card is said to be late all the same', m.at(-1).why === 'no gain' && r.h.outside);
  r.drive(200);
  ok('and they stay taken meanwhile', r.h.step === 3);
}
{ // but they come back like any other once the card has room
  let heavy = true;
  const r = rig(5, (k, f) => spiky(heavy ? 15.5 : 10)(f), 3);
  r.drive(60); heavy = false; r.drive(90);
  ok('all given back once the card is calm, the ones out of sight too', r.h.step === 0, r.h.step);
}
{ // a step that helps and a step that does not: one flat step is kept (the next may help)
  const r = rig(3, (k, f) => spiky(14.6 - (k >= 2 ? 2.4 : 0))(f));
  const m = r.drive(40);
  ok('the first step buys nothing, the second does: both kept, not outside', r.h.step === 2 && !r.h.outside && m.length === 2, JSON.stringify(m));
}
{ // what is given back cannot be held: it is taken again and waits longer
  const r = rig(1, (k, f, t) => (k === 0 ? 14.4 : 12.9) + (f % 6 === 3 ? 2.2 : 0) - (k === 1 && Math.floor(t / 1000) % 50 > 25 ? 3 : 0));
  const m = r.drive(300);
  const backs = m.filter((x) => x.why === 'room').map((x) => x.at);
  ok('given back in a calm stretch, taken again when it is not', backs.length >= 1 && m.some((x, i) => x.why === 'late' && i > 0));
  ok('and the waits between giving back grow', backs.length < 5, backs.join(' '));
}
{ // a frame in ten at the limit is acted on in the first window; a single late frame never
  const r = rig(2, (k, f) => (k ? 12 : 13) + (f % 9 === 0 ? 4 : 0));
  const m = r.drive(5);
  ok('one frame in nine over: a step after the first window (1.5 s)', m[0]?.at <= 1.6, m[0]?.at);
  const q = rig(2, (k, f) => (f % 400 === 7 ? 30 : 11));
  ok('one long frame every 400: no step', q.drive(120).length === 0);
}
{ // the screen's own pace: a page fallen to half rate does not hide a card over the refresh; no steps where there are none
  const r = rig(2, (k) => 19 - 4 * k);
  r.drive(3);                    // at 60: sees the pace
  const m = r.drive(20, R * 2);  // the page now gets every second refresh
  ok('a card at 19 ms on a page at half rate is still late for a 60 Hz screen', r.h.step >= 1, JSON.stringify(m));
  const z = createHold(0);
  let any = false;
  for (let i = 0; i < 2000; i++) any = any || !!z.note(30, R);
  ok('no steps to take: never moves', !any && z.step === 0);
  const g = createHold(2);
  ok('junk readings are not counted', g.note(NaN, R) === null && g.note(0, R) === null && g.note(5000, R) === null && g.note(12, 0) === null);
}
{ // a step whose effect is off (its look's value at 0) is gone past: steps 1 and 2 idle, only 0 and 3 buy
  const idle = (i) => i === 1 || i === 2;
  const h = createHold(4, idle);
  let f = 0, moves = [];
  const card = (k) => 15.6 - (k >= 1 ? 1 : 0) - (k >= 4 ? 1 : 0) + (f % 6 === 3 ? 2.2 : 0);
  for (let i = 0; i < 60 * 40; i++, f++) { const m = h.note(card(h.step), R); if (m) moves.push(m); }
  ok('the first step is taken alone, the second goes past both idle ones to the last', moves[0]?.to === 1 && moves[1]?.to === 4, JSON.stringify(moves));
  ok('and nothing read as bought nothing', !moves.some((m) => m.why === 'no gain'), JSON.stringify(moves));
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
