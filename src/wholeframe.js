// The frame as large as the canvas, on a computer whose card has the time for it.
//
// A big canvas's frame is drawn smaller than it since 27 Dec 2026 (`builtK` in src/look.js: 74 % of the width at 2560 x 1440), on every computer alike, and
// the finest detail is a little softer for it. Martin, 1 Jan 2027: "would like full quality on max perf machines, but would like mac like things to be good too".
//
// So where the card's own timer can be believed and a window of frames shows time to spare, the frame grows to the canvas's size in two steps, each
// a third more pixels. On AUTO a step wants the card under 60 % of a frame's time and goes back over 72 %, before the graphics level would (SHARP_HOLD in
// src/quality.js). On HIGH, where no level is at stake, a step is tried under 85 %, as a card with time to spare slows its clock and reads that busy
// with little to do; what then comes late takes it back at once. A step taken back is not tried again in the visit, and both answers are kept in the browser for the
// card: what held is where the next visit starts, what did not is left alone for a week. Never on a Mac (its timer reads too long, and a few more pixels can make
// its frames late without the timer saying so), a phone, or while the hold, the sharpness steps or a slower frame rate say that there is no room.
//
// Pure logic: tools/wholeframe-test.mjs. `?wholeframe=0` never, `=1` always whole.
const WINDOW = 120, CALM = 4;           // frames judged together; windows with room before a step
const ROOM = 0.6, BACK = 0.72, ROOM_HIGH = 0.85, LATE = 0.05;
const KEY = 'kvissuroam.wholeframe', DAYS = 7, STEPS = 2;

export function keptWhole(who, store = globalThis.localStorage, now = Date.now()) {
  let at = 0, most = STEPS;
  try {
    const k = JSON.parse(store.getItem(KEY) || 'null');
    if (k && k.who === who) { at = Math.min(STEPS, Math.max(0, k.at | 0)); if (now - k.t >= 0 && now - k.t < DAYS * 864e5) most = Math.min(STEPS, Math.max(at, k.most | 0)); }
  } catch { /* none */ }
  return { at, most, keep(a, m) { try { store.setItem(KEY, JSON.stringify({ who, at: a, most: m, t: now })); } catch { /* full or shut */ } } };
}

export function createWholeFrame({ at = 0, most = STEPS, keep = null } = {}) {
  let n = 0, late = 0, sum = 0, timed = 0, calm = 0, settle = 1, steady = 0;
  const clear = () => { n = late = sum = timed = 0; };
  const put = (to) => { at = to; calm = steady = 0; settle = 1; clear(); return at / STEPS; };
  const back = () => { most = at - 1; const v = put(at - 1); keep?.(at, most); return v; };
  return {
    // how much of the way to the canvas's own size (0: as `builtK` has it, 1: whole)
    get share() { return at / STEPS; }, get most() { return most; },
    // the timer was found wrong: nothing to go by. The new share, or null
    blind() { return at > 0 ? back() : null; },
    // each drawn frame. card: its time on the card or null; budget: the time there is; isLate: it came late or was at the card's limit; judge: driving, nothing special;
    // tight: something else has begun to give up sharpness or rate; high: HIGH is picked by hand. The new share, or null
    frame(card, budget, isLate, judge, tight, high) {
      if (tight && at > 0) return back();
      if (!judge || tight || !(budget > 0)) { clear(); calm = 0; return null; }
      n++; if (isLate) late++;
      if (card > 0 && card < 1000) { timed++; sum += card; }
      if (at > 0 && late >= 10) return back();         // (at once: this is the step's own doing, or the card has no room for it any more)
      if (n < WINDOW) return null;
      const share = late / n, load = timed > n / 2 ? sum / timed / budget : null;
      clear();
      if (settle > 0) { settle--; return null; }
      if (at > 0 && (share >= LATE || (!high && load > BACK))) return back();
      if (load == null) return null;
      if (at > 0 && ++steady === 10) keep?.(at, most);
      calm = share === 0 && load < (high ? ROOM_HIGH : ROOM) ? calm + 1 : 0;
      return calm >= CALM && at < most ? put(at + 1) : null;
    },
  };
}
