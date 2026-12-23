// The frame's sharpness in small steps, where the card's pixels are the limit (Martin, 15 Dec 2026, a fifth general
// performance win: old laptops with built-in graphics, 4K screens, phones). The graphics level (src/quality.js) moves in
// rungs, and a rung down is a big change of sharpness, shadows and detail at once; between two rungs the frame can be
// drawn a few percent less sharp and stretched by the picture's finish (src/look.js, which sharpens what it stretches),
// 5 % of the width at a time, 70 % at the least. Only where the finish runs (it does the stretching).
//
// Like the hold beside it (src/hold.js), every step is judged by what it bought: a card that is late whatever the
// frame's size (his Mac, whose card's timer reads at its limit on smooth runs too, or a frame rate held by the browser)
// is given its sharpness back and left alone for five minutes, longer each time. A frame is late when the card took
// over 94 % of the frame's time (where the card can be timed) or when the frame came half a frame late while the
// page's own code was quick (where it cannot: phones, Safari, Firefox).
// Nothing here draws or measures: frame() is told each frame and answers with the sharpness to draw at, or null.
const WINDOW = 60;              // frames judged together
const STEP = 0.05;              // of the width
const LOW = 0.7;                // the least sharpness
const LIMIT = 0.94;             // of a frame's time on the card: at its limit
const OVER = 0.05, BAD = 0.15;  // shares of a window's frames late: two windows over, or one bad, and a step down
const ROOM = 0.8;               // of a frame's time: a timed card's mean must stay under this a step sharper
const CALM = 4;                 // windows with no late frame before a step back up
const FULL = [[20, 0.8], [12, 0.85], [6, 0.9]];     // a grid of so many others: the sharpness to start it at (`ahead`)
const EASY = 0.62;              // of a frame's time: a timed card's mean on the grid under this has room for the start as it is
const QUIET = 300;              // s: left alone after steps that bought nothing (doubled each time)

// was the card late with this frame? (the figures of `frame` below; the spots a lap is late at, src/spotsharp.js, ask it too)
export const cardLate = (ms, js, card, budget, longest = budget) => (card != null && card > 0 && card < 1000 ? card > budget * LIMIT
  : ms > Math.max(budget * 1.5, longest + budget * 0.5) && js < budget * 0.6);

export function createDynres({ on = true } = {}) {
  let s = 1, n = 0, late = 0, sum = 0, timed = 0, over = 0, calm = 0, settle = 0, clock = 0;
  let ref = null;               // the window before the first step down from full: { share, mean }
  let top = 1;                  // full, or what a phone that tires is left (`limit`)
  let ceil = 1, ceilUntil = 0, upAt = -1e9, quietUntil = 0, quiet = QUIET, why = '', last = null;
  const move = (to, w) => {
    s = Math.round(Math.max(LOW, Math.min(top, to)) * 100) / 100;
    why = w; n = late = sum = timed = 0; over = calm = 0; settle = 1;
    return s;
  };
  return {
    get scale() { return s; },
    get why() { return why; },
    get on() { return on; }, set on(v) { on = !!v; if (!on && s < 1) { top = 1; move(1, 'off'); } },
    // frames not to be judged went by, or the load changed (the graphics level, the hold): begin the window again
    reset() { n = late = sum = timed = 0; over = calm = 0; settle = 1; },
    // never sharper than this from now on (src/cool.js): the steps go on from there. The new sharpness, or null
    get top() { return top; },
    limit(v, w) { top = v; ref = null; return on && s > v ? move(v, w) : null; },
    // A full grid is about to start (Martin, 23 Dec 2026, of the optimizations to pick from: "9"): all of its cars pull away in
    // one picture with their smoke, the heaviest seconds of a race, and the steps above came only once frames had been late for
    // a second or two of it. So they are taken while the cars still stand on their spots, when nothing moves that could show
    // it: a tenth of the width for 6 others, a fifth for 20. Not where the card has room (its last window's mean), nor where the
    // sharpness was found to buy nothing. Given back as ever, once the frames are calm.
    ahead(others) {
      const to = FULL.find(([m]) => others >= m)?.[1] ?? 1;
      if (!on || to >= s || clock < quietUntil || (last != null && last < EASY)) return null;
      ref = null;
      return move(to, `a grid of ${others + 1}`);
    },
    // ms: the frame's length; js: the game's own code in it; card: the card's time (null: cannot be timed);
    // budget: the time a frame has (a refresh, or more when the frame rate is held); judge: driving, nothing special.
    // longest: the longest gap the frame rate leaves on purpose (a cap by the clock, 40 or 50 on a 60 Hz screen, holds
    // some pictures a refresh longer than others: those gaps are no late frames; budget when there is no such cap).
    frame(ms, js, card, budget, judge, longest = budget) {
      if (!on || !(budget > 0) || !(ms > 0) || ms > 1000) return null;
      if (!judge) { n = late = sum = timed = 0; return null; }
      clock += ms / 1000;
      n++;
      if (card != null && card > 0 && card < 1000) { timed++; sum += card; }
      if (cardLate(ms, js, card, budget, longest)) late++;
      if (n < WINDOW) return null;
      const share = late / n, mean = timed > n / 2 ? sum / timed : null;
      last = mean == null ? null : mean / budget;
      n = late = sum = timed = 0;
      if (settle > 0) { settle--; return null; }
      if (clock < quietUntil) return null;
      if (share >= OVER) { over++; calm = 0; } else { over = 0; calm = share === 0 ? calm + 1 : 0; }
      // (a step back up that the card could not hold: no higher than where it was, for a minute)
      if (share >= OVER && clock - upAt < 10) { ceil = s; ceilUntil = clock + 60; }
      if ((over >= 2 || share >= BAD) && s > LOW) {
        if (s === top) ref = { share, mean };
        // (judged once a tenth of the width is given up: the late frames at least a third fewer, or a timed card's mean
        // a twentieth lower, or the pixels were not what made them late)
        else if (ref && s <= top - 0.095 && !(share < ref.share * 0.67 || (mean != null && ref.mean != null && mean < ref.mean * 0.95))) {
          quietUntil = clock + quiet; quiet *= 2; ref = null;
          return move(top, 'no gain');
        }
        return move(s - (share >= BAD && s > LOW + STEP ? 2 * STEP : STEP), 'late');
      }
      if (s < top && calm >= CALM) {
        const next = Math.min(top, s + STEP);
        if (clock < ceilUntil && next > ceil) return null;
        // (a timed card: the step's pixels must fit; they grow with the square of the sharpness)
        if (mean != null && mean * (next / s) ** 2 > budget * ROOM) return null;
        upAt = clock;
        if (next === top) ref = null;
        return move(next, 'room');
      }
      return null;
    },
  };
}
