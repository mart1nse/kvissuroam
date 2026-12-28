// The other driver's car in a drag race of two, drawn where it is now (src/race/drag.js; Martin 28 Dec 2026, with a
// recording: "other car in drag can be hitchy"). Their page says some 30 times a second where the car is, how fast and when,
// and between those the car is carried on from the last one. It was carried on at the full speed it said and put where each
// new message had it, and their page drew 14 pictures a second: a page that slow drives in slow motion (a frame moves the car
// on by 50 ms at most, src/main.js), so the car stood a quarter too far on at every message and was pulled back, 14 times a
// second. So:
//  - what is believed is how far the car really got between its messages: `rate`, its way against what its speed says;
//  - the drawn car goes on evenly at that speed and is brought to where it should be bit by bit, never backwards;
//  - when the messages end (theirs stop some seconds after the finish) it goes over to the ordinary place of a player's
//    car, which is shown a fifth of a second late, over a second or so instead of in one frame.
// Works with what every page sends (an older one's times are read in the middle of its frame, a few ms off). Nothing is made
// a frame. `node tools/drag-follow-test.mjs` holds it against made-up senders and networks.

const RATE_S = 0.6;          // s over which `rate` is taken
const ACC_S = 0.12;          // s over which the change of speed is evened
const EASE_D = 0.25, EASE_W = 0.14, EASE_YAW = 0.1;      // s in which the drawn car comes to where it should be: along, across, turned
const LEAP = 12;             // m off: put there at once (a new run, a long gap)
const AGE = 0.35;            // s a change of speed is carried on
const IN_S = 0.4, OUT_S = 1.4;                           // s from the ordinary place to this one, and back
const turn = (a) => a - 2 * Math.PI * Math.round(a / (2 * Math.PI));

// len: the strip's length (m); lost: s a car on its way down it is carried on with nothing heard
export function createFollow(len, lost = 4) {
  const f = {
    // as last heard: nose down the strip and middle across it (m), speed (m/s), when (the server's ms), yaw off the strip's
    hd: 0, hw: 0, hv: 0, at: 0, hyaw: 0, seen: -1e9,
    acc: 0, rate: 1, sumD: 0, sumV: 0,
    // as drawn; k: 1 all of it, 0 the ordinary place
    d: 0, w: 0, yaw: 0, k: 0, t: -1e9,
    // a message: its figures, and our own clock now (performance.now())
    hear(d, w, v, at, yaw, now) {
      const dt = (at - f.at) / 1000;
      if (dt <= 0 && dt > -2) return;                    // (late, or twice)
      if (dt > 1 || dt <= 0) { f.acc = 0; f.sumD = f.sumV = 0; f.rate = 1; }
      else {
        const go = (v + f.hv) / 2 * dt;
        if (go > 0) {
          const keep = Math.exp(-dt / RATE_S);
          f.sumD = f.sumD * keep + d - f.hd;
          f.sumV = f.sumV * keep + go;
          f.rate = Math.max(0.2, Math.min(1.15, (f.sumD + 1) / (f.sumV + 1)));      // (1 m more on both: none known at the start)
        }
        const a = Math.max(-15, Math.min(12, (v - f.hv) / dt));
        f.acc += (a - f.acc) * (1 - Math.exp(-dt / ACC_S));
      }
      f.hd = d; f.hw = w; f.hv = v; f.at = at; f.hyaw = yaw; f.seen = now;
    },
    // s since the last message by the server's clock, never under 0
    age(at) { return Math.max(0, (at - f.at) / 1000); },
    // the drawn place moved on to a frame: `now` the frame's moment by our own clock (ms), `at` by the server's. True while
    // there is anything of it to draw. Asked again in the same frame it stays.
    step(now, at) {
      const dt = (now - f.t) / 1000;
      if (dt === 0) return f.k > 0;
      f.t = now;
      const quiet = (now - f.seen) / 1000, down = f.hd < len && f.hv > 5;
      const on = quiet < (down ? lost : f.hd >= len ? 0.3 : 0.6);
      if (!(dt > 0 && dt < 1)) f.k = 0;                  // (not drawn for a while)
      const first = f.k <= 0;
      if (first && !on) return false;
      f.k = Math.max(0, Math.min(1, f.k + (on ? dt / IN_S : -dt / OUT_S)));
      const age = Math.min(lost, f.age(at)), a = Math.min(AGE, age);
      const to = f.hd + f.rate * (f.hv * age + f.acc * a * (age - a / 2)), v = f.rate * (f.hv + f.acc * a);
      const off = to - f.d;
      if (first || Math.abs(off) > LEAP) { f.d = to; f.w = f.hw; f.yaw = f.hyaw; return true; }
      let go = v * dt;
      go = Math.max(v > 1 ? go * 0.25 : -Infinity, go + (off - go) * (1 - Math.exp(-dt / EASE_D)));
      f.d += go;
      f.w += (f.hw - f.w) * (1 - Math.exp(-dt / EASE_W));
      f.yaw = turn(f.yaw + turn(f.hyaw - f.yaw) * (1 - Math.exp(-dt / EASE_YAW)));
      return true;
    },
    // how much of the drawn place is this one, eased at both ends
    get share() { return f.k * f.k * (3 - 2 * f.k); },
  };
  return f;
}
