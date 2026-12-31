// Can the graphics card's timer be believed?
//
// Martin, 24 Dec 2026, his Mac on half a Toomemägi lap: "the auto frame rate dropped me to 30fps, however when switching to
// full it was actually fine. but it was so smoother to be honest". The card's timer (createGpuTimer in src/quality.js) read
// 21.5 ms a picture there at a true 60 a second with every picture on time, and 51.4 ms at the 30 AUTO held him to. A card
// draws one picture after another, so in a second it cannot work for more than a second: 60 pictures of 21.5 ms are 1.3. The
// timer reads too long on such a computer, most likely because a picture goes to a Mac's card in pieces that it works on side
// by side and their times are added up, and because a card with time to spare slows its own clock, so that the slower the
// frames are asked for the longer each one reads. Everything steered by that figure then saw a card that is late whatever is
// given up: the hold (src/hold.js) and the sharpness steps (src/dynres.js) gave up trying, and AUTO's frame rate halved.
//
// So the card's mean time a picture is held against the time there was for a picture, two seconds of driving at a time. More
// than there was, by a tenth, twice in a row, and the timer is left out of account for the visit: the frames themselves say
// whether they are late, as on every computer without a timer (Safari, Firefox). A card that really has too much to do holds
// the page's frames back within two or three of them, so its reading never gets there: a true timer is never doubted.
//
// WHY it reads too long (31 Dec 2026, read in the source of ANGLE, what Chrome draws with on a Mac: src/libANGLE/renderer/metal, not
// measured on his): the frame goes to the card in batches, a new one after every 16 passes, and the timer's answer is the SUM of the
// batches' own times. The card works on one batch's corners beside the pixels of the one before, so that time is in the sum twice. Biķernieki's
// frame is 23 passes and more (two or three batches), a Tartu street's 11 to 12 (one as a rule), and a pass more can cost a whole batch.
//
// So how much too long is learned from what cannot be (Martin, the same day: "anything that could be done to get a more accurate number on the card
// read?"): the most the figure has been over the time there was, in two spans in a row, is what it is divided by for whoever READS it
// (`fair`; the options window, src/cardframes.js). It is still the most the card can have taken there, nearer the truth the heavier the
// heaviest place was, so it is kept in the browser for the same card and browser (`keep`). Nothing is steered by it, and
// a timer that was never found wrong is shown as it is. No work for the card: sums that were made already.
//
// Pure logic: tools/rates-test.mjs drives it with made-up cards, tools/card-fair-test.mjs what is shown.
const SPAN = 2000;              // ms of frames held against each other
const FEW = 40;                 // frames at least in them, and half of them timed
const MORE = 1.1;               // of the time there was: more than this cannot be
const RUN = 2;                  // such spans in a row
const MOST = 2;                 // times too long at most: more is something else
const DAYS = 30;                // what an earlier visit found is good for so long
const KEY = 'kvissuroam.cardread';

// What the visits before found, for this card and browser (`who`), and the way to write it down.
export function keptRead(who, store = globalThis.localStorage, now = Date.now()) {
  let ratio = 1;
  try {
    const k = JSON.parse(store.getItem(KEY) || 'null');
    if (k && k.who === who && now - k.t >= 0 && now - k.t < DAYS * 864e5 && k.r > MORE && k.r <= MOST) ratio = k.r;
  } catch { /* none */ }
  return { ratio, keep(r) { try { store.setItem(KEY, JSON.stringify({ who, r: Math.round(r * 1000) / 1000, t: now })); } catch { /* full or shut */ } } };
}

export function createCardTrust({ ratio = 1, keep = null } = {}) {
  let sum = 0, n = 0, gaps = 0, frames = 0, over = 0, wrong = false, read = 0, had = 0, last = 0;
  const clear = () => { sum = n = gaps = frames = 0; };
  return {
    // the timer has read more than there was time for: not to be used
    get wrong() { return wrong; },
    // what it read when that was found, and the time there was (ms a picture)
    get read() { return read; }, get had() { return had; },
    // how many times too long the timer has been found to read (1: never), and a figure of it put right by that, for the eye alone
    get ratio() { return ratio; },
    fair(ms) { return ms / ratio; },
    // a frame's time as the card's timer gives it
    card(ms) { if (ms > 0 && ms < 1000) { sum += ms; n++; } },
    // each drawn frame: ms since the one before; judge: driving, nothing special. True once: found out just now
    frame(ms, judge) {
      if (!judge || !(ms > 0) || ms > 250) { clear(); over = last = 0; return false; }
      gaps += ms; frames++;
      if (gaps < SPAN || frames < FEW) return false;
      const card = n * 2 >= frames ? sum / n : 0, time = gaps / frames;
      clear();
      const r = card / time, both = Math.min(r, last, MOST);
      last = r;
      if (both > MORE && both > ratio * 1.005) { ratio = both; keep?.(ratio); }
      if (wrong) return false;
      if (!(r > MORE)) { over = 0; return false; }
      if (++over < RUN) return false;
      wrong = true; read = card; had = time;
      return true;
    },
  };
}
