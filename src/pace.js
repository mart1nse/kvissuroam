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
//    picture did, or (where the card can be timed) the card's time of a tenth of its pictures ran past their refreshes
//    (Martin, 19 Dec 2026, Rapla with a crowd: "seems a bit hitchy", the page on time and the card at its limit in 425
//    of 600 frames, so the screen showed every third picture twice and nothing here saw it); five such windows in a row with no change of graphics level meanwhile (AUTO's detail has had its say)
//    and one more refresh is given to every picture: 60 to 30 on a 60 Hz screen, 60 to 40 and then 30 on a 120 Hz one,
//    never under 28 a second. Back up a step for a try when the frames show room for it: where the graphics card can be
//    timed, the game's code and the card's time of nine pictures in ten under three quarters of the faster rate's
//    refresh, for ten seconds; where it cannot, after a minute and the game's code under half of it. A try that misses
//    again within fifteen seconds goes back and the next waits twice as long; after three such the step is kept for
//    the visit.
//
// Pure logic: tools/pace-test.mjs drives it with made-up refreshes and frames.
export const PACES = ['auto', 'full', '50', '40', '30'];
const KEY = 'kvissuroam.pace';
const WINDOW = 2000;            // ms of drawn pictures a verdict
const BAD_RUN = 5;              // missing windows in a row before a step down
const BACK_BAD = 3;             // missing windows in a row that end a try at the faster rate
const TRY_FAIL = 15000;         // ms: a try that misses within this has failed
const ROOM = 0.75;              // of the faster rate's time a picture: what the game and the card may take, nine in ten
const ROOM_RUN = 5;             // windows with room in a row before a try (with the card timed)
const BLIND_WAIT = 60000;       // ms before a try where the card cannot be timed
const MIN_FPS = 28;
const CARD_LIMIT = 0.94;        // of a picture's refreshes: a card past this has missed them (as src/cardframes.js)

export function createPace({ saved = undefined, store = true, decide = true } = {}) {
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  let choice = PACES.includes(saved ?? read()) ? (saved ?? read()) : 'auto';
  // the screen's refresh: the tenth shortest of the last 120 gaps between the browser's calls (a slow device's calls
  // come late, so their mean is no refresh)
  const gaps = new Float32Array(120), sorted = new Float32Array(120);
  let n = 0, refresh = 1000 / 60, known = false;
  // AUTO's own state: how many refreshes more than the base each picture gets (0: none)
  let extra = 0, bad = 0, room = 0, since = 0, clock = 0, tried = 0, tryAt = -1, fails = 0, why = '';
  let win = [], works = [], winMs = 0, lastBase = 1, cardLate = 0;
  let quick = false;            // a phone that tires (src/cool.js): a step that keeps 38 a second and more comes sooner, the way back later

  const hz = () => 1000 / refresh;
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

  function step(to, w) { extra = to; bad = 0; room = 0; since = clock; why = w; win = []; works = []; winMs = 0; cardLate = 0; }

  function judge(base) {
    const e = base + extra, s = win.slice().sort((a, b) => a - b);
    const late = win.filter((g) => g > refresh * (e + 0.5)).length;
    const timed = !!works.timed;
    // (the card late: the page hands its pictures over on time and the screen still shows some twice)
    const missing = late >= win.length * 0.1 || s[s.length >> 1] > refresh * (e + 0.3) || (timed && cardLate >= win.length * 0.1);
    const w = works.slice().sort((a, b) => a - b), p90 = w.length ? w[Math.floor(w.length * 0.9)] : Infinity;
    win = []; works = []; winMs = 0; cardLate = 0;
    if (missing) {
      room = 0;
      bad++;
      // (a try at the faster rate that missed: back, and the next try waits longer)
      if (tryAt >= 0 && clock - tryAt < TRY_FAIL && bad >= BACK_BAD) { fails++; tryAt = -1; step(extra + 1, 'missed again'); return; }
      if (bad >= (quick && hz() / (e + 1) >= 38 ? 2 : BAD_RUN) && hz() / (e + 1) >= MIN_FPS) { tryAt = -1; step(extra + 1, 'missing'); }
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
    set(c) {
      if (!PACES.includes(c)) return;
      choice = c;
      if (store) try { localStorage.setItem(KEY, c); } catch { /* private mode */ }
      extra = 0; bad = 0; room = 0; fails = 0; tryAt = -1; why = ''; win = []; works = []; winMs = 0; cardLate = 0;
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
      refresh = sorted[12];
      known = true;
    },
    // the refreshes each picture stays, given what the screen and the graphics level would draw (base)
    every,
    gapMs,
    // each drawn picture: ms since the one before; work: the game's code and the card's time for it (ms; card null where
    // it cannot be timed); steady: driving, not just after a start; moved: the graphics level changed in this frame
    frame(ms, js, card, steady, base, moved = false) {
      if (!(ms > 0) || ms > 1000) return;
      if (base !== lastBase) { lastBase = base; win = []; works = []; winMs = 0; bad = 0; room = 0; cardLate = 0; }
      if (choice !== 'auto' || !decide || !known) return;
      clock += ms;
      if (!steady || moved) { win = []; works = []; winMs = 0; bad = 0; room = 0; cardLate = 0; return; }
      win.push(ms);
      if (card != null && card > refresh * (base + extra) * CARD_LIMIT) cardLate++;
      works.push(js + (card ?? 0));
      if (card == null) works.timed = false; else if (works.timed === undefined) works.timed = true;
      if ((winMs += ms) >= WINDOW) judge(base);
    },
    // for the options window
    line(base) {
      const e = every(base), fps = Math.round(hz() / e);
      if (choice === 'auto') return extra ? `steady ${fps} a second (AUTO: frames kept missing ${Math.round(hz() / base)})` : '';
      if (choice === 'full') return '';
      if (byClock(choice, base)) return `at most ${capOf(choice)} a second (not even on a ${Math.round(hz())} Hz screen: some pictures stay a refresh longer)`;
      return `steady ${fps} a second`;
    },
  };
}
