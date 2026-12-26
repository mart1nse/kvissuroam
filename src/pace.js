// A steady frame rate (Martin, 15 Dec 2026: "1-4 all seem great options, build perhaps one by one and ship"; the second of
// those: "a steady frame-rate cap ... AUTO choosing it when a machine keeps missing 60").
//
// A device that cannot hold its screen's rate shows some pictures for one refresh and some for two, in no order: at 45
// to 55 a second on a 60 Hz screen a picture in ten or more stays twice as long as its neighbours, and the drive
// judders though the counter reads fifty. Every picture held for the same number of refreshes reads smoother: 30 a
// second on a 60 Hz screen, 40 on a 120 Hz one (every third refresh; at 60 Hz 40 cannot be even), 48 or 36 on 144 Hz.
//
// FRAME RATE in the options (kept in this browser, `kvissuroam.pace`):
//  - FULL: as before, every refresh the screen and the graphics level allow;
//  - 50 / 40 / 30: every Nth refresh, N the whole number that gives that rate on this screen where the screen's rate is
//    near a multiple of it (50 on 100 and 150 Hz, 48 on 144; 40 on 80, 120 and 240 Hz); elsewhere 50 and 40 are a cap by
//    the clock, at most that many pictures a second, some held a refresh longer than others (Martin, 19 Dec 2026: "limit
//    my frame rate max in options? ... make it configurable 30, 40, 50"); 30 is always whole refreshes, as before;
//  - AUTO (the default): FULL until frames keep missing. While driving (not in the first seconds after the car was put
//    somewhere), a two-second window is missing when a tenth of its pictures came a refresh or more late, or its middle
//    picture did. Five such windows in a row with no change of graphics level meanwhile (AUTO's detail has had its say) and
//    one more refresh is given to every picture: 60 to 30 on a 60 Hz screen, 60 to 40 and then 30 on a 120 Hz one, never
//    under 28 a second. The way back:
//     - a phone: where the graphics card can be timed, once the game's code and the card's time of nine pictures in ten are
//       under three quarters of the faster rate's refresh for ten seconds; where it cannot, after a minute and the game's
//       code under half of it. A try that misses again within fifteen seconds goes back and the next waits twice as long;
//       after three such the step is kept for the visit;
//     - a computer has rules of its own, which would rather have 60 (`judgePc`; Martin, 24 Dec 2026, his Mac on the Toomemägi
//       lap: "the auto frame rate dropped me to 30fps, however when switching to full it was actually fine. but it was so
//       smoother to be honest. perhaps in more higher perf machines we could prioritize higher fps aswell? ... cannot come on
//       the cost on hitchiness of course"). The share of driving time at 60 a second had gone from 72 % to 54 the day after
//       this file came and to 40 since: the richer look weighs more, but two reasons were in here. From 19 Dec a card at its
//       limit counted as missing though every picture came on time (Rapla with a crowd), by a timer that reads longer than there
//       is time for on his Mac (src/cardtrust.js): 30 after ten seconds of steady driving on every visit. And one heavy stretch
//       of ten seconds was for good: a card that takes four fifths of a refresh holds 60 all day and never had the "room" of
//       the rule above to be let back.
//       Now only a picture that really came late is a late one, on phones too; while less sharpness still helps (`easier`,
//       src/dynres.js), the rate waits for it, 16 s at most; and 60 is tried again after 20 s at the steady rate, then after
//       one, three and ten minutes, never given up for the visit. A try that misses is over in two or three seconds.
//     - an iPhone and an iPad go by the computer's rules since 26 Dec 2026 (Martin, of an iPhone 13's player: "Crashes seem to be a lot better.
//       However a bit of stutteriness or kaktkendlikkus is reported"). Their screen has nothing between 60 and 30 and their card cannot be timed, so
//       ten seconds of frames missing in one busy street were a minute at 30 at the least, and three tries that missed the whole visit. A made-up iPhone on a lap with
//       one heavy stretch (tools/rates-test.mjs): 44 pictures a second by the phones' rules, 59 by these. An Android phone keeps the phones' rules
//       (he, 19 Dec 2026: "40-50 is something that is already fairly fine ... make the high graphics a bit more prio").
//     - an Android phone on a fast screen gives up a graphics level before it goes from 40 to 30 (`lighter`; Martin, 26 Dec 2026, his Xiaomi at
//       Ahvenisto: "Finished a drift lap in Xiaomi and started lagging": level 8 of 8, 30 a second, the frame 75 % as sharp, the card at its limit). One picture
//       in ten late is missing here, while the level goes by the middle picture: so the rate went to 30, where the level judges nothing, and both stayed.
//
// Pure logic: tools/pace-test.mjs drives it with made-up refreshes and frames.
export const PACES = ['auto', 'full', '50', '40', '30'];
const KEY = 'kvissuroam.pace';
const WINDOW = 2000;            // ms of drawn pictures a verdict
const BAD_RUN = 5;              // missing windows in a row before a step down
const BACK_BAD = 3;             // missing windows in a row that end a try at the faster rate
const TRY_FAIL = 15000;         // ms: a try that misses within this has failed
const ROOM = 0.75;              // of the faster rate's time a picture: what the game (and a phone's card) may take, nine in ten
const ROOM_RUN = 5;             // windows with room in a row before a try (with the card timed)
const BLIND_WAIT = 60000;       // ms before a try where the card cannot be timed
const MIN_FPS = 28;
const FORTY = 36;               // a second: under this a phone is asked for a lighter graphics level first (`lighter`)
const MISS = 0.1;               // of a window's pictures late: the rate is not kept
// a computer's (judgePc)
const EASIER_RUN = 8;           // missing windows in a row at most in which the sharpness is waited for
const EASIER_LATE = 0.6;        // of a window's pictures late: less sharpness will not bring back that many
const PC_WAIT = 20000, PC_WAIT_MAX = 600000;        // ms at the steady rate before a try, three times as long after each step down
const TRY_WINDOW = 1000;        // ms of a try's pictures judged together, the first of them not: a card with time to spare has to wake up
const TRY_BAD = 0.25;           // of a try's pictures late: over at once (otherwise after two misses in a row)
const HELD = 60000;             // ms the faster rate has held: one step down is forgotten

// computer: a computer's rules (judgePc; an iPhone's too), else a phone's; easier(): whether something a player sees less is being given up
// just now for the frames' sake
// lighter(): (an Android phone) one graphics level less, true when there was one to give: asked before a rate under FORTY is taken
export function createPace({ saved = undefined, store = true, decide = true, computer = false, easier = null, lighter = null } = {}) {
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  let choice = PACES.includes(saved ?? read()) ? (saved ?? read()) : 'auto';
  // the screen's refresh: the tenth shortest of the last 120 gaps between the browser's calls (a slow device's calls
  // come late, so their mean is no refresh)
  const gaps = new Float32Array(120), sorted = new Float32Array(120);
  let n = 0, refresh = 1000 / 60, known = false;
  // AUTO's own state: how many refreshes more than the base each picture gets (0: none)
  let extra = 0, bad = 0, room = 0, since = 0, clock = 0, tried = 0, tryAt = -1, fails = 0, why = '';
  let win = [], works = [], winMs = 0, lastBase = 1;
  // a computer's: steps down not forgotten yet, since when the rate has held, a try's windows so far, the game's code too long for the faster rate
  let downs = 0, heldAt = 0, pieces = 0, heavy = false;
  let quick = false;            // a phone that tires (src/cool.js): a step that keeps 38 a second and more comes sooner, the way back later

  const hz = () => 1000 / refresh;
  // the refreshes a picture stays on such a screen before any steady rate (what frame() in main.js draws, but for HIGH)
  const baseOf = (r) => Math.max(1, Math.ceil((1000 / r - 5) / 90));
  // the tenth shortest gap is longer than the refresh known: another screen, or a card so busy that no two of the
  // browser's calls come a refresh apart. A 120 Hz screen's come 17, 25 and 33 ms apart then and read as a screen of 60 whose
  // pictures are on time. One in twenty on a refresh of the screen known and between two of the slower one's says so.
  function busy(r) {
    let k = 0;
    for (let i = 0; i < 120; i++) {
      const a = gaps[i] / r, b = gaps[i] / refresh;
      if (Math.abs(a - Math.round(a)) > 0.15 && Math.abs(b - Math.round(b)) < 0.15) k++;
    }
    return k >= 6;
  }
  // (within 0.15 of a whole number of refreshes: 48 on 144 Hz and 41 on 165 still count, a 60 Hz screen's 50 does not.
  // It was 0.2, and 60 / 50 is 1.2: on a screen measured at 60.00 Hz or a little under (59.94 is common) 50 counted as
  // one refresh a picture and ran at the full 60; an outside review of 20 Dec 2026 found it)
  const evenFor = (fps) => { const k = hz() / fps; return Math.abs(k - Math.round(k)) <= 0.15 ? Math.max(1, Math.round(k)) : 0; };
  // the refreshes a picture stays for a fixed choice (0: this screen cannot give it evenly)
  const thirty = () => Math.max(1, Math.round(hz() / 30));
  const capOf = (c) => (c === '50' ? 50 : c === '40' ? 40 : 0);
  // (50 or 40 where the screen cannot give it in whole refreshes: a cap by the clock, see gapMs)
  const byClock = (c, base) => capOf(c) > 0 && !evenFor(capOf(c)) && hz() / base > capOf(c) + 1;
  const fixed = (c, base) => (c === '30' ? Math.max(base, thirty())
    : capOf(c) ? Math.max(base, evenFor(capOf(c)) || base) : base);
  const every = (base) => (choice === 'auto' ? base + extra : fixed(choice, base));
  // ms at least between pictures for a cap by the clock (0: none, the refreshes of every() decide)
  const gapMs = (base) => (choice !== 'auto' && known && byClock(choice, base) ? 1000 / capOf(choice) : 0);

  const clear = () => { win = []; works = []; winMs = 0; };
  function step(to, w) { extra = to; bad = 0; room = 0; since = heldAt = clock; why = w; clear(); }
  // a window's pictures at e refreshes each: the share of them late, and whether that is missing
  const by = (a, b) => a - b;
  const lateShare = (e) => { let k = 0; for (let i = 0; i < win.length; i++) if (win[i] > refresh * (e + 0.5)) k++; return k / win.length; };
  const missed = (e, late) => late >= MISS || win.slice().sort(by)[win.length >> 1] > refresh * (e + 0.3);

  // ms a computer still stays at the steady rate before its next try. (The game's own code too long for the faster rate as
  // it is: three times the wait and not never, a processor with time to spare slows down as well)
  const rest = () => Math.min(PC_WAIT_MAX, PC_WAIT * 3 ** Math.max(0, downs - 1) * (heavy ? 3 : 1)) - (clock - since);

  // a computer's window (see the top)
  function judgePc(base) {
    const e = base + extra, late = lateShare(e), miss = missed(e, late), trying = tryAt >= 0;
    heavy = works.sort(by)[Math.floor(works.length * 0.9)] > refresh * Math.max(base, e - 1) * ROOM;
    clear();
    if (trying && pieces++ === 0) return;
    if (miss) {
      room = 0; bad++;
      if (hz() / (e + 1) < MIN_FPS) return;
      if (trying ? bad >= 2 || late >= TRY_BAD
        : bad >= EASIER_RUN || (bad >= BAD_RUN && !(late < EASIER_LATE && easier?.()))) {
        downs++; tryAt = -1;
        step(extra + 1, trying ? 'missed again' : 'missing');
      }
      return;
    }
    bad = 0; room++;
    if (trying) { if (clock - tryAt >= TRY_FAIL) tryAt = -1; return; }
    if (!extra) { if (downs && clock - heldAt >= HELD) { downs--; heldAt = clock; } return; }
    if (room < ROOM_RUN || rest() > 0) return;
    tried++; pieces = 0;
    step(extra - 1, 'tried again');
    tryAt = clock;
  }

  function judge(base) {
    const e = base + extra, timed = !!works.timed, missing = missed(e, lateShare(e));
    const w = works.sort(by), p90 = w.length ? w[Math.floor(w.length * 0.9)] : Infinity;
    clear();
    if (missing) {
      room = 0;
      bad++;
      // (a try at the faster rate that missed: back, and the next try waits longer)
      if (tryAt >= 0 && clock - tryAt < TRY_FAIL && bad >= BACK_BAD) { fails++; tryAt = -1; step(extra + 1, 'missed again'); return; }
      if (bad >= (quick && hz() / (e + 1) >= 38 ? 2 : BAD_RUN) && hz() / (e + 1) >= MIN_FPS) {
        // (from 40 to 30: a graphics level less first, see the top)
        if (hz() / e >= FORTY && hz() / (e + 1) < FORTY && lighter?.()) { bad = 0; return; }
        tryAt = -1; step(extra + 1, 'missing');
      }
      return;
    }
    bad = 0;
    if (tryAt >= 0 && clock - tryAt >= TRY_FAIL) { tryAt = -1; fails = 0; }
    if (!extra || fails >= 3) return;
    // room for one refresh less a picture?
    const faster = refresh * (e - 1);
    room = p90 < faster * (timed ? ROOM : 0.5) ? room + 1 : 0;
    const wait = (timed ? 20000 : BLIND_WAIT) * (quick ? 5 : 1) * 2 ** fails;
    if (clock - since >= wait && (timed ? room >= ROOM_RUN : room >= 1)) { tried++; step(extra - 1, 'room'); tryAt = clock; }
  }

  return {
    PACES,
    get choice() { return choice; },
    get refresh() { return refresh; },
    get known() { return known; },
    // refreshes added by AUTO (0: none), and why the last step was taken
    get extra() { return choice === 'auto' ? extra : 0; },
    get why() { return why; },
    get tries() { return tried; },
    // (a computer) seconds until the faster rate is tried again, at the earliest (0: at the full rate, or a phone)
    get again() { return computer && choice === 'auto' && extra ? Math.max(1, Math.round(rest() / 1000)) : 0; },
    set(c) {
      if (!PACES.includes(c)) return;
      choice = c;
      if (store) try { localStorage.setItem(KEY, c); } catch { /* private mode */ }
      extra = 0; bad = 0; room = 0; fails = 0; tryAt = -1; why = ''; downs = 0; heldAt = clock; heavy = false; clear();
    },
    // a phone eased before it is warm: `rest` one refresh more a picture at once, where that still gives 38 a second and more
    ease(rest) {
      quick = true;
      if (rest && choice === 'auto' && decide && known && hz() / (lastBase + extra + 1) >= 38) step(extra + 1, 'cooler');
    },
    // every choice can be had: one the screen cannot give evenly is a cap by the clock (gapMs)
    can() { return true; },
    // whether a fixed choice is held evenly on this screen (whole refreshes), for the options' toast
    even(c) { return !capOf(c) || !!evenFor(capOf(c)); },
    // every call of the browser for a frame, drawn or not (ms since the one before)
    tick(gap) {
      if (!(gap > 2 && gap < 100)) return;
      gaps[n++ % 120] = gap;
      if (n % 120) return;
      sorted.set(gaps); sorted.sort();
      let r = sorted[12];
      if (computer) {
        // (the mean of the gaps about that long: where the calls' times jitter the tenth shortest is a little short of the refresh)
        let sum = 0, k = 0;
        for (let i = 0; i < 120; i++) if (sorted[i] > r * 0.9 && sorted[i] < r * 1.2) { sum += sorted[i]; k++; }
        r = sum / k;
      }
      if (known && r > refresh * 1.1 && busy(r)) return;
      if (computer) {
        // (another screen, or a browser that saves the battery and calls 30 times a second: what the steps were taken for is
        // gone, and a picture every second call would be 15 a second there)
        if (known && extra && Math.abs(r / refresh - 1) > 0.2) { downs = 0; tryAt = -1; step(0, 'another screen'); }
      } else if (known && extra && Math.abs(r / refresh - 1) > 0.2) {
        // (a phone that turns its screen down to 60 Hz by itself: the pictures stay as long as they did, not as many refreshes, or 30 a second were 20)
        const b = baseOf(r), to = Math.max(0, Math.round((lastBase + extra) * refresh / r) - b);
        lastBase = b; step(to, 'another screen');
      }
      refresh = r;
      known = true;
    },
    // the refreshes each picture stays, given what the screen and the graphics level would draw (base)
    every,
    gapMs,
    // each drawn picture: ms since the one before; the game's code and the card's time for it (ms; card null where it
    // cannot be timed, and a computer's is not asked); steady: driving, not just after a start; moved: the graphics level
    // changed in this frame
    frame(ms, js, card, steady, base, moved = false) {
      if (!(ms > 0) || ms > 1000) return;
      if (base !== lastBase) { lastBase = base; bad = 0; room = 0; clear(); }
      if (choice !== 'auto' || !decide || !known) return;
      clock += ms;
      if (!steady || moved) { bad = 0; room = 0; clear(); return; }
      win.push(ms);
      winMs += ms;
      if (computer) { works.push(js); if (winMs >= (tryAt >= 0 ? TRY_WINDOW : WINDOW)) judgePc(base); return; }
      works.push(js + (card ?? 0));
      if (card == null) works.timed = false; else if (works.timed === undefined) works.timed = true;
      if (winMs >= WINDOW) judge(base);
    },
    // for the options window
    line(base) {
      const e = every(base), fps = Math.round(hz() / e);
      if (choice === 'auto') return extra ? `steady ${fps} a second (AUTO: frames kept missing ${Math.round(hz() / base)}${computer ? `, tried again in ${this.again < 100 ? `${this.again} s` : `${Math.round(this.again / 60)} min`}` : ''})` : '';
      if (choice === 'full') return '';
      if (byClock(choice, base)) return `at most ${capOf(choice)} a second (not even on a ${Math.round(hz())} Hz screen: some pictures stay a refresh longer)`;
      return `steady ${fps} a second`;
    },
  };
}
