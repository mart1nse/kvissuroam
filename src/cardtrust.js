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
// Pure logic: tools/rates-test.mjs drives it with made-up cards.
const SPAN = 2000;              // ms of frames held against each other
const FEW = 40;                 // frames at least in them, and half of them timed
const MORE = 1.1;               // of the time there was: more than this cannot be
const RUN = 2;                  // such spans in a row

export function createCardTrust() {
  let sum = 0, n = 0, gaps = 0, frames = 0, over = 0, wrong = false, read = 0, had = 0;
  const clear = () => { sum = n = gaps = frames = 0; };
  return {
    // the timer has read more than there was time for: not to be used
    get wrong() { return wrong; },
    // what it read when that was found, and the time there was (ms a picture)
    get read() { return read; }, get had() { return had; },
    // a frame's time as the card's timer gives it
    card(ms) { if (ms > 0 && ms < 1000) { sum += ms; n++; } },
    // each drawn frame: ms since the one before; judge: driving, nothing special. True once: found out just now
    frame(ms, judge) {
      if (wrong) return false;
      if (!judge || !(ms > 0) || ms > 250) { clear(); over = 0; return false; }
      gaps += ms; frames++;
      if (gaps < SPAN || frames < FEW) return false;
      const card = n * 2 >= frames ? sum / n : 0, time = gaps / frames;
      clear();
      if (!(card > time * MORE)) { over = 0; return false; }
      if (++over < RUN) return false;
      wrong = true; read = card; had = time;
      return true;
    },
  };
}
