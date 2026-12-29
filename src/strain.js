// A card whose timer cannot be believed, but says a lot more than it ever does when all is well.
//
// Martin, 29 Dec 2026, his Mac after two laps at Biķernieki: "not quite fully smooth". 60 pictures a second handed over, none late by the page's clock,
// and 595 of 600 frames at the card's limit: its timer read 25.7 ms where there were 16.7, had been left out of account for that (src/cardtrust.js),
// and so nothing was given up at all. The same Mac reads 1.25 to 1.3 times the time there is on laps he finds fine, 1.5 to 1.6 there. The figure is wrong as
// a time, but it still goes up and down with the work.
//
// So it is asked one thing only: is it far over (OVER times the time there was, two spans of 4 s in a row)? Then the frame is a tenth less sharp in width, a
// fifth fewer pixels, which the picture built up over several frames hardly shows, and 0.85 if that was not enough. A step that did not bring the
// figure down by 3 % is given back and nothing tried again for the visit. It is given back too after 24 s under BACK. Where the timer is right this
// never runs: the hold and the sharpness steps go by it themselves.
//
// Pure logic: tools/rates-test.mjs drives it.
const SPAN = 4000, FEW = 60, OVER = 1.4, BACK = 1.05, RUN = 2, CALM = 6, SHARP = [1, 0.9, 0.85];

export function createStrain() {
  let sum = 0, n = 0, gaps = 0, frames = 0, over = 0, calm = 0, at = 0, before = 0, skip = false, useless = false, ratio = 0;
  const clear = () => { sum = n = gaps = frames = 0; };
  return {
    // the most the frame may be of its full sharpness
    get sharp() { return SHARP[at]; },
    get ratio() { return ratio; }, get useless() { return useless; },
    card(ms) { if (ms > 0 && ms < 1000) { sum += ms; n++; } },
    // each drawn frame, as in cardtrust.js. True: `sharp` has changed
    frame(ms, judge) {
      if (useless) return false;
      if (!judge || !(ms > 0) || ms > 250) { clear(); over = calm = 0; return false; }
      gaps += ms; frames++;
      if (gaps < SPAN || frames < FEW) return false;
      const r = n * 2 >= frames ? sum / n / (gaps / frames) : 0;
      clear();
      if (!r) return false;
      if (skip) { skip = false; return false; }         // (the span the step itself fell into)
      ratio = r;
      if (before) {
        const bought = r < before * 0.97;
        before = 0;
        if (!bought) { useless = true; at = 0; return true; }
      }
      over = r > OVER ? over + 1 : 0; calm = r < BACK ? calm + 1 : 0;
      if (over >= RUN && at < SHARP.length - 1) { before = r; at++; over = calm = 0; skip = true; return true; }
      if (calm >= CALM && at > 0) { at--; over = calm = 0; skip = true; return true; }
      return false;
    },
  };
}
