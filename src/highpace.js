// HIGH on a fast screen: every refresh while the device holds it, every second one when it cannot.
//
// GRAPHICS HIGH, chosen by hand, draws every refresh of a screen faster than 90 Hz (AUTO, MEDIUM and LOW draw
// every second one there: `every` in main.js frame). A device that cannot finish a frame in a refresh then shows
// some pictures for one refresh and some for two, all the time: Martin's Xiaomi 17T, 29 Nov 2026, "also
// stuttering after opening": HIGH, game code 7.5 ms of a 120 Hz screen's 8.3, "frame rate uneven 75% of the time,
// 55 frames dropped, late frames 40/2 s" (and 25 and 26 Nov: 71 to 99 pictures a second, never even). An even 60
// is the smoother picture, so HIGH now watches the gaps between the screen's refreshes as the page gets them:
//  - the screen's own refresh is the tenth shortest of the last 120 gaps, a gap half as long again is a refresh
//    missed;
//  - four lots of 120 running with a tenth or more missed, while driving and not just after a start (the first
//    seconds build and load on any device): from then on every second refresh (every third on 240 Hz), as AUTO does;
//  - back to every refresh for another try after 30 s, then after 60 s, if the game's own code takes under half a
//    refresh (a fast computer that had a bad moment); a device whose code alone fills the refresh stays as it is.
// Pure logic, so tools/highpace-test.mjs can drive it with made-up gaps.
export function createHighPace() {
  const gaps = new Float32Array(120), sorted = new Float32Array(120);
  let n = 0, low = 16.7, every = 1, bad = 0, since = 0, tries = 0;
  return {
    get every() { return every; }, get refresh() { return low; },
    reset() { every = 1; bad = 0; tries = 0; },
    // each refresh the page gets. gap: ms since the one before; now: the clock (ms); steady: driving, and no
    // start within the last 15 s; js: the game's own code in a frame (ms). Gives the refreshes a picture stays.
    feed(gap, now, steady, js) {
      if (!(gap > 2 && gap < 100)) return every;
      gaps[n++ % 120] = gap;
      if (n % 120) return every;
      sorted.set(gaps); sorted.sort();
      low = sorted[12];
      if (every === 1) {
        let missed = 0;
        for (let i = 0; i < 120; i++) if (gaps[i] > low * 1.5) missed++;
        bad = steady && missed >= 12 ? bad + 1 : 0;
        const want = Math.max(1, Math.ceil((1000 / low - 5) / 90));
        if (bad >= 4 && want > 1) { every = want; bad = 0; since = now; tries++; }
      } else if (tries < 3 && now - since > 30000 * 2 ** (tries - 1) && js < low * 0.5) { every = 1; bad = 0; }
      return every;
    },
  };
}
