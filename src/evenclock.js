// Even steps of the game's time (28 Dec 2026, the same ask). A frame's step is how long after the last one the browser says it began. The screen shows its pictures a
// whole number of refreshes apart, but Safari and Firefox round that time to a whole millisecond, so at 60 a second the steps read 16, 17, 17: the car and
// the road move 6 % farther in one picture than in the next, and a steady 60 looks less steady than it is. So a step that is within a millisecond and a half of
// whole refreshes is taken as exactly that; what is left over is given back a tenth a frame, so the game's clock never drifts from the real one.
// A frame that came at any other time (a slow one, a variable screen) keeps its own. `?evendt=0` without. node tools/evenclock-test.mjs
const NEAR = 0.0015;             // s
export function createEvenClock() {
  let r = 0, owed = 0;           // the refresh as the steps themselves say it (s), and real time less the game's
  return {
    get refresh() { return r; }, get owed() { return owed; },
    // raw: seconds since the last frame; hint: the screen's refresh as measured (s; 0: not known yet)
    step(raw, hint) {
      if (!(hint > 0)) { const o = owed; owed = 0; return raw + o; }
      if (!(Math.abs(r / hint - 1) < 0.1)) r = hint;
      const k = Math.round(raw / r);
      if (k < 1 || k > 4 || Math.abs(raw - k * r) > NEAR) { const o = owed; owed = 0; return Math.max(1e-4, raw + o); }
      // (the measured refresh is the shortest gaps', a rounded clock's 16 where 16.67 is true: the mean of the steps is right)
      r += (raw / k - r) * 0.02;
      const dt = k * r + owed * 0.1;
      owed += raw - dt;
      return dt;
    },
  };
}
