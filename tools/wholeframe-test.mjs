// The frame as large as the canvas where the card has room (src/wholeframe.js), with made-up cards. No page.  node tools/wholeframe-test.mjs
import { createWholeFrame, keptWhole } from '../src/wholeframe.js';
let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
const B = 16.7, K = 1.35;
// px: the work of a smaller frame's pixels, geo: the rest (ms). Gives the late frames and how often the size changed
function run(w, seconds, load, { high = false, tight = () => false } = {}) {
  let late = 0, moves = 0;
  for (let i = 0; i < seconds * 60; i++) {
    const s = i / 60, { geo, px } = load(s), k = 1 + (K - 1) * (1 - w.share), ms = geo + px * (K / k) ** 2, l = ms > B * 0.94;
    if (l) late++;
    if (w.frame(ms, B, l, true, tight(s), high) != null) moves++;
  }
  return { late, moves };
}
const even = (geo, px) => () => ({ geo, px });
let w = createWholeFrame(), r = run(w, 60, even(2, 3));
ok(w.share === 1 && r.late === 0 && r.moves === 2, `a strong card: whole (${r.moves} steps)`);
w = createWholeFrame(); r = run(w, 300, even(5, 7));
ok(w.share === 0 && r.moves === 0, 'AUTO, a card at 72 %: left alone');
w = createWholeFrame(); r = run(w, 300, even(3, 6.8));
ok(w.share === 0.5 && r.late === 0, `AUTO, a card at 59 %: half way at most, no late frame (${r.moves} changes)`);
w = createWholeFrame(); r = run(w, 600, even(4, 9.5), { high: true });
ok(w.share === 0 && r.late <= 250 && r.moves === 2, `HIGH, a card at 81 %: tried once, ${(r.late / 60).toFixed(1)} s of late frames, then never again`);
w = createWholeFrame(); r = run(w, 900, (s) => (s % 150 > 60 && s % 150 < 80 ? { geo: 6, px: 7 } : { geo: 2, px: 4 }));
ok(r.moves <= 4, `a lap with a heavy stretch: no going up and down (${r.moves} changes in 15 minutes, ${w.share})`);
w = createWholeFrame({ at: 2 }); r = run(w, 20, even(2, 3), { tight: (s) => s > 10 });
ok(w.share === 0, 'the hold or the sharpness steps begin: back to the smaller frame');
const box = {}, store = { getItem: (k) => box[k] ?? null, setItem: (k, v) => { box[k] = v; } }, day = 864e5;
let k = keptWhole('card', store, 0); w = createWholeFrame(k); run(w, 90, even(2, 3));
ok(keptWhole('card', store, day).at === 2 && keptWhole('other', store, day).at === 0, 'what held is where the next visit starts, for that card alone');
k = keptWhole('card', store, day); w = createWholeFrame(k); run(w, 30, even(6, 9));
ok(keptWhole('card', store, 2 * day).most === 0 && keptWhole('card', store, 9 * day).most === 2, 'what did not hold is left alone for a week');
ok(createWholeFrame({ at: 2 }).blind() === 0.5, 'a timer found wrong: a step back');
console.log(fails ? `\n${fails} wrong` : '\nall as it should be'); process.exit(fails ? 1 : 0);
