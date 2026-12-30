// Holding the screen's refresh: what the player sees, not what the page sends.
//
// Martin, 15 Dec 2026, of the stutters on his Mac at GRAPHICS HIGH that the game's own counters did not show (see
// src/cardframes.js: the page handed every frame over on time and the card finished some after the screen's refresh):
// "any thing that can be done to optimize for such scenarios? trying to understand what is the surroundings the game
// is in and optimizing on the real life fps for the player and not just what game sends, but what player eventually
// sees".
//
// The graphics level (src/quality.js) goes by the frame rate and by the card's usual time, and a card at 86 % of a
// refresh with one frame in twenty over it is neither slow nor busy to it. So this watches the card's time of every
// frame (where the browser lets it be measured) and, while frames keep landing at the card's limit, gives up a few
// things a player does not see, one at a time, least visible first (`steps` of them: main.js says what they are, the
// car's mirror at half its rate, then the frame drawn a little less sharp and stretched by the picture's finish).
// It is a governor beside the level's, with the same habits:
//   - a step is taken after three seconds of frames at the limit (at once when one frame in ten is), not on one;
//   - every step is judged by what the card did after it. Two steps in a row that bought nothing mean the card is
//     late for a reason the game has no hand in (another app on the card, a recording, the chip's own pace): both
//     are given back and nothing more is tried for five minutes, longer each time. But for the first `keep` steps, which nobody
//     can see: those stay taken while the card is late, and do not count as such steps (Martin, 30 Dec 2026, Ahvenisto on his Mac,
//     "still abit hitchy": half of all frames at the card's limit, 15.5 ms without the mirror's work and 23 to 26 with it. The work put
//     into fewer frames leaves the card's mean where it was, so it read as buying nothing and all of it was given back for the visit);
//   - a step is given back after eight seconds in which no frame would have been at the limit with what the step
//     had bought added to it, and a step that could not be held once given back waits longer the next time.
// Nothing here draws or measures: note() is told each frame's card time and answers with the step to be at.
const WINDOW = 90;              // frames judged together: a second and a half at 60 Hz
const LIMIT = 0.94;             // of a refresh: a frame over it is at the card's limit (as src/cardframes.js)
const OVER = 0.03;              // this share of a window's frames at the limit is a window over
const BAD = 0.1;                // and this share is acted on at once
const ROOM = 0.86;             // of a refresh: the mean a window must stay under, with what a step bought added, to give it back

// idle(i): the step at HOLD[i] would change nothing now (its effect is off: a look's value at 0), so a move goes past it
// at once rather than spending a judged window on it, which would read as a step that bought nothing.
export function createHold(steps, idle, keep = 0) {
  let k = 0, n = 0, late = 0, tight = 0, sum = 0, overRun = 0, clearRun = 0, settle = 0, clock = 0, best = Infinity;
  let calm = 0;                 // windows in a row with no frame at the limit
  let judge = null;             // the card before the step just taken: { mean, share }
  let flat = 0, fails = 0, barred = 0, gaveBack = -1e9, outside = false, quietUntil = 0;
  const gain = [];              // by step: the card's mean ms before and after it, as last judged
  function move(to, why) {
    if (idle) {
      if (to > k) while (to < steps && idle(to - 1)) to++;
      else while (to > 0 && idle(to - 1)) to--;
    }
    k = to; n = late = tight = sum = 0; overRun = clearRun = 0; settle = 1;
    return { to, why };
  }
  return {
    get step() { return k; },
    // the card is late whatever is given up (until it has been calm again)
    get outside() { return outside; },
    // no step will be taken for a while (after steps that bought nothing)
    get resting() { return clock < quietUntil; },
    get gains() { return gain.map((g) => (g ? [+g[0].toFixed(2), +g[1].toFixed(2)] : null)); },
    // frames not to be judged went by (the garage, a jump, the level changed): begin the window again
    reset() { n = late = tight = sum = 0; overRun = clearRun = 0; judge = null; settle = 0; },
    // ms: the card's time for a frame; refresh: the screen's ms a frame as measured now.
    // Answers { to, why } when the step changes ('late', 'no gain', 'room'), else null.
    note(ms, refresh) {
      if (!steps || !(ms > 0) || !(ms < 1000) || !(refresh > 0)) return null;
      // (the screen's own pace is the quickest the frames have come at; a page that falls behind reads slower)
      best = Math.min(refresh, best * 1.0002);
      // (what the step held now bought, as last judged: a frame that would be at the limit without it is `tight`)
      const bought = gain[k] ? Math.max(0, gain[k][0] - gain[k][1]) : 0;
      n++; sum += ms;
      if (ms > best * LIMIT) late++;
      if (ms + bought > best * LIMIT) tight++;
      clock += best;
      if (n < WINDOW) return null;
      const mean = sum / n, share = late / n, close = tight;
      n = late = tight = sum = 0;
      if (settle > 0) { settle--; return null; }      // (the window a step was taken in holds the change itself)
      if (judge) {
        const j = judge;
        judge = null;
        gain[k] = [j.mean, mean];
        if (mean < j.mean * 0.97 || share < j.share * 0.6) flat = 0;
        else if (k > keep && (++flat >= 2 || k >= steps)) {
          flat = 0; outside = true;
          quietUntil = clock + 300000 * 2 ** Math.min(3, fails++);
          return move(Math.max(keep, k - 2), 'no gain');
        }
      }
      if (share >= OVER) {
        clearRun = calm = 0;
        overRun++;
        if (k >= steps || (k >= keep && clock < quietUntil) || (overRun < 2 && share < BAD)) return null;
        // (what was given back a moment ago could not be held: longer before the next try)
        if (clock - gaveBack < 20000) barred = clock + 60000 * 2 ** Math.min(4, fails++);
        outside = false;
        judge = { mean, share };
        return move(k + 1, 'late');
      }
      overRun = 0;
      if (share === 0 && ++calm >= 5) outside = false;
      if (share > 0) calm = 0;
      // (one frame of a window may be anything: a picture sent, the browser's own work)
      if (close > 1 || mean + bought > best * ROOM) { clearRun = 0; return null; }
      clearRun++;
      if (clearRun < 5 || k === 0 || clock < barred) return null;
      gaveBack = clock;
      return move(k - 1, 'room');
    },
  };
}
