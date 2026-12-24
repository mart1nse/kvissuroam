// A first visit's level weighed on the graphics card itself, behind the loading bar.
//
// Martin, 24 Dec 2026: "A lot of people have regular work laptops ... smooth playin gis nr 1 priority". The chip's name gives a first
// visit its rung (src/chips.js), but a name does not say everything: a laptop on its battery or hot from ten open tabs may draw at half its
// pace, one memory module where there are two takes a third off it, and a card the list does not know starts at the top. So once
// the start has settled and the scene round the car has been drawn once each way (`drawRound` in src/main.js: every program used, every
// buffer on the card), four views from the car are drawn a few times more with the card's timer on, some 12 frames, and the rung is the one
// whose frame leaves the card a third of a 60th free. Nothing of it is seen. Where the browser gives no timer (Firefox, Safari), and on a
// Mac, whose timer reads too long (src/cardtrust.js), the name's rung stands.
//
// Pure logic: tools/chips-test.mjs holds it. `?startweigh=0` without.
import { rateOf, rungFor } from './chips.js';

const VIEWS = 4, TAKES = 3;      // each view so many times, its quickest counts (another window's work only ever adds)
const LONG = 1800;               // ms: a card that has not answered by then keeps the rung it has
const SLOW = 25;                 // ms a frame at the rung a card without a name on the list starts on: under it, it stays there (a big card
//                                  with little to do slows its own clock and reads far longer than it needs)
// The rung over which a name's kind does not begin, whatever its card reads: the page's own work is what an old laptop has too little time for,
// and the sun's shadow (its programs, some seconds of making them on such a computer) is climbed to.
const MOST = { old: 2, office: 4, newer: 4 };

export function createStartWeigh() {
  const best = new Array(VIEWS).fill(Infinity), got = new Array(VIEWS).fill(0);
  let t0 = 0, turn = 0, over = false;
  const all = () => got.every((k) => k >= TAKES);
  return {
    views: VIEWS,
    // the view to draw in this frame; -1 once all are in or the time is up (`done`)
    next(now) {
      if (!t0) t0 = now;
      if (all() || now - t0 > LONG) over = true;
      if (over) return -1;
      for (let i = 0; i < VIEWS; i++) { const v = (turn + i) % VIEWS; if (got[v] < TAKES) { turn = v + 1; return v; } }
      return -1;
    },
    // a view's time on the card came back (ms)
    note(v, ms) { if (over || !(ms > 0) || ms > 2000) return; got[v]++; best[v] = Math.min(best[v], ms); },
    get done() { return over; },
    // what a frame costs: the mean of the heavier half of the views (0: too few came back)
    get ms() {
      const t = best.filter((x) => x < Infinity).sort((a, b) => b - a);
      return t.length < VIEWS ? 0 : (t[0] + t[1]) / 2;
    },
  };
}

// The rung to begin on, from a frame of `ms` weighed at rung `at` of a picture of `mp` megapixels at full sharpness; `kind` as chips.js has it.
export function fitRung(levels, mp, ms, at, kind) {
  if (!(ms > 0) || !levels[at]) return at;
  const to = rungFor(levels, mp, rateOf(ms, levels[at], mp));
  if (!kind) return ms > SLOW ? Math.min(at, to) : at;
  const lit = levels.findIndex((l) => l.shadow > 0);
  return Math.min(to, MOST[kind] ?? at, lit > 0 ? lit - 1 : levels.length - 1);
}
