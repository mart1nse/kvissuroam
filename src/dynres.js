// The frame's sharpness in small steps, where the card's pixels are the limit (Martin, 15 Dec 2026, a fifth general
// performance win: old laptops with built-in graphics, 4K screens, phones). The graphics level (src/quality.js) moves in
// rungs, and a rung down is a big change of sharpness, shadows and detail at once; between two rungs the frame can be
// drawn a few percent less sharp and stretched by the picture's finish (src/look.js, which sharpens what it stretches),
// 5 % of the width at a time, 70 % at the least. Only where the finish runs (it does the stretching).
//
// Like the hold beside it (src/hold.js), every step is judged by what it bought: a card that is late whatever the
// frame's size (a frame rate held by the browser, another app on the card) is given its sharpness back and left alone for
// five minutes, longer each time. A frame is late when the card took over 94 % of the frame's time (where the card can be
// timed) or when the frame came half a frame late while the page's own code was quick (where it cannot: phones, Safari,
// Firefox, and a card whose timer cannot be believed, src/cardtrust.js).
//
// On a computer these steps have their say before AUTO halves the frame rate (`helps`; src/pace.js; Martin, 24 Dec 2026: 60 a
// second is worth more to him there than the last tenths of the sharpness), so they have rules of their own (`judgePc`):
//  - each step is held against the window right before it, the one after a step that bought nothing is twice as long (going into
//    a heavy stretch the load may grow as fast as a small step takes it away), and two such in a row end it, for a minute
//    first. A phone's are held against the first late window, half a lap ago as it may be: a lap that grew heavier meanwhile
//    read as steps that bought nothing, full sharpness just where it was too much, and five minutes of a halved frame rate;
//  - a card with time to spare slows its own clock, so its timer reads four fifths of a frame's time however little it has
//    to do, and a step back up never seemed to fit: once given up in one heavy street the sharpness stayed at 70 % for the
//    visit. After a quarter of a minute without late frames a step is tried now whatever the timer says;
//  - where the card is not timed, two late frames a second go on being two pictures shown twice, and count in time.
// (An iPhone and an iPad have the computer's rules too since 26 Dec 2026: between 60 and 30 their screen has nothing, see src/pace.js.
// Not on an Android phone, which goes to a steady 40 or 30 at its full sharpness instead: he, 19 Dec 2026, "40-50 is something that is
// already fairly fine ... make the high graphics a bit more prio".)
// Nothing here draws or measures: frame() is told each frame and answers with the sharpness to draw at, or null.
const WINDOW = 60;              // frames judged together
const STEP = 0.05;              // of the width
const LOW = 0.7;                // the least sharpness
const LIMIT = 0.94;             // of a frame's time on the card: at its limit
const BUSY = 0.75;              // and with this much of it the card may be why a frame came late
const OVER = 0.05, BAD = 0.15;  // shares of a window's frames late: two windows over, or one bad, and a step down
const ROOM = 0.8;               // of a frame's time: a timed card's mean must stay under this a step sharper
const CALM = 4;                 // windows with no late frame before a step back up
const LONG = 15;                // and before a computer's that its card's timer says will not fit
const CEIL = 60, CEIL_MAX = 240;        // s: a step back up that could not be held is not tried again for this long, twice as long after each
const FULL = [[20, 0.8], [12, 0.85], [6, 0.9]];     // a grid of so many others: the sharpness to start it at (`ahead`)
const EASY = 0.62;              // of a frame's time: a timed card's mean on the grid under this has room for the start as it is
const QUIET = 300;              // s: left alone after steps that bought nothing (doubled each time)
const PC_QUIET = 60, PC_QUIET_MAX = 480;        // the same on a computer

// was the card late with this frame? (the figures of `frame` below; the spots a lap is late at, src/spotsharp.js, ask it too)
export function cardLate(ms, js, card, budget, lateAt = budget * 1.5, wait = false) {
  const timed = card != null && card > 0 && card < 1000;
  return timed && !wait ? card > budget * LIMIT : ms > lateAt && js < budget * 0.6 && (!timed || card > budget * BUSY);
}

export function createDynres({ on = true, computer = false } = {}) {
  let s = 1, n = 0, late = 0, sum = 0, timed = 0, gaps = 0, over = 0, calm = 0, settle = 0, clock = 0;
  let ref = null;               // (a phone) the window before the first step down from full: { share, mean }
  let top = 1;                  // full, or what a phone that tires is left (`limit`)
  let ceil = 1, ceilUntil = 0, ceilFor = CEIL, upAt = -1e9, quietUntil = 0, quiet = computer ? PC_QUIET : QUIET, why = '', last = null;
  // (a computer) the window before the step just taken, not judged yet: { share, mean, gap }; steps in a row that bought
  // nothing; whether the last window had late frames enough for a step; the sharpness the faster frame rate was left at, and
  // the steady one's when it was tried again (`paced`)
  let taken = null, flat = 0, busy = false, left = 1, rest = 1;
  function move(to, w) {
    s = Math.round(Math.max(LOW, Math.min(top, to)) * 100) / 100;
    why = w; n = late = sum = timed = gaps = 0; over = calm = 0; settle = 1; taken = null;
    return s;
  }
  // frames not to be judged went by, or the load changed: begin the window again
  function reset() { n = late = sum = timed = gaps = 0; over = calm = 0; settle = 1; taken = null; }
  // begin again at this sharpness, all that was found out about it forgotten. The new sharpness, or null
  function from(v, w) {
    ref = null; ceilUntil = quietUntil = flat = 0; busy = false;
    if (on && v !== s) return move(v, w);
    reset();
    return null;
  }
  // a step back up that the card could not hold: no higher than where it was, for a minute, then two and four, until one past
  // it has held. (`ceil` was the step itself until 24 Dec 2026, which barred nothing: where the card cannot be timed, and
  // nothing else says that a step will not fit, a load at the limit went up and down every eight seconds, some frames late
  // each time)
  function ceiling(share) {
    if (share >= OVER && clock - upAt < 10) { ceil = s - STEP; ceilUntil = clock + ceilFor; ceilFor = Math.min(CEIL_MAX, ceilFor * 2); upAt = -1e9; }
    else if (upAt > 0 && clock - upAt >= 10) { if (s > ceil + 0.001) ceilFor = CEIL; upAt = -1e9; }
  }
  // the step back up, or null: barred, or (a timed card, `mean`) its pixels do not fit; they grow with the square of the sharpness
  function up(mean, budget) {
    const next = Math.min(top, s + STEP);
    if ((clock < ceilUntil && next > ceil + 0.001) || (mean != null && mean * (next / s) ** 2 > budget * ROOM)) return null;
    upAt = clock;
    if (next === top) ref = null;
    return move(next, 'room');
  }
  // a computer's window: see the top
  function judgePc(share, mean, gap, budget) {
    if (taken) {
      const b = taken;
      taken = null;
      flat = share < b.share * 0.67 || (mean != null && b.mean != null ? mean < b.mean * 0.97 : gap < b.gap * 0.97) ? 0 : flat + 1;
      if (flat >= 2) { flat = 0; quietUntil = clock + quiet; quiet = Math.min(PC_QUIET_MAX, quiet * 2); return move(top, 'no gain'); }
    }
    ceiling(share);
    // (one late frame may be anything; two in each window, where the card is not timed: five such windows make a step)
    const few = share * WINDOW < 1.5;
    if (share >= OVER) over++; else if (few || mean != null) over = flat = 0; else over += 0.4;
    calm = few ? calm + 1 : 0;
    if ((over >= 2 || share >= BAD) && s > LOW) {
      const to = move(s - (share >= BAD || flat ? 2 * STEP : STEP), 'late');
      taken = { share, mean, gap };
      return to;
    }
    return s < top && calm >= CALM ? up(calm < LONG ? mean : null, budget) : null;
  }
  return {
    get scale() { return s; },
    get why() { return why; },
    get on() { return on; }, set on(v) { on = !!v; if (!on && s < 1) { top = 1; move(1, 'off'); } },
    // (a computer) frames keep coming late and a step may still help, or the last one is not judged yet: AUTO's frame rate waits
    get helps() { return on && clock >= quietUntil && (taken !== null || (busy && s > LOW)); },
    // (the graphics level or the hold has changed the load)
    reset,
    // what was concluded from a card's timer that reads wrong is forgotten (src/cardtrust.js). The new sharpness, or null
    afresh(w) { quiet = computer ? PC_QUIET : QUIET; last = null; return from(top, w); },
    // (a computer) AUTO's frame rate has changed (src/pace.js, its `why`; steady: to a slower one). The steady rate has twice the
    // time for a picture and begins at the full sharpness: a card with time to spare slows its clock, so its time never says
    // that there is room. The faster rate is tried again at the sharpness it was left at, a tenth less after each try that
    // missed, and such a try gets back what it had before. The new sharpness, or null
    paced(w, steady) {
      const was = s, again = w === 'missed again';
      if (w === 'tried again') { rest = was; return from(Math.min(was, left), 'as the faster frame rate was left'); }
      left = again ? Math.max(LOW, was - 2 * STEP) : was;
      return from(again ? Math.max(was, rest) : steady ? top : was, 'the steady frame rate has the time');
    },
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
    // lateAt: the length from which a frame came late: half a frame past the longest gap the frame rate leaves on purpose (a
    // cap by the clock, 40 or 50 on a 60 Hz screen, holds some pictures a refresh longer than others).
    // wait: the hold (src/hold.js) still has steps of its own to take, which are seen less: until the first step here only
    // a frame that came late counts, not the card's time by itself.
    frame(ms, js, card, budget, judge, lateAt = budget * 1.5, wait = false) {
      if (!on || !(budget > 0) || !(ms > 0) || ms > 1000) return null;
      if (!judge) { n = late = sum = timed = gaps = 0; return null; }
      clock += ms / 1000;
      n++; gaps += ms;
      if (card != null && card > 0 && card < 1000) { timed++; sum += card; }
      if (cardLate(ms, js, card, budget, lateAt, wait && s === top)) late++;
      if (n < WINDOW) return null;
      const share = late / n, mean = timed > n / 2 ? sum / timed : null, gap = gaps / n;
      busy = share >= OVER;
      last = mean == null ? null : mean / budget;
      n = late = sum = timed = gaps = 0;
      if (settle > 0) { settle--; return null; }
      if (clock < quietUntil) return null;
      if (computer) return judgePc(share, mean, gap, budget);
      if (share >= OVER) { over++; calm = 0; } else { over = 0; calm = share === 0 ? calm + 1 : 0; }
      ceiling(share);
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
      return s < top && calm >= CALM ? up(mean, budget) : null;
    },
  };
}
