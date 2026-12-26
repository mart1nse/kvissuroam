// Which of Ahvenisto's tracks the car is on, told by the turn it takes (Martin, 25 Dec 2026: "all of them can still be started just
// by driving on the map ... if you ar noticably on the gravel part before the drift part, then the rallycross portion of the
// overlapping parts is shown to you as gravel ... start whichever trac you want going over the start line and thien yiyu have
// options where turn by your won. without separate modes per se").
//
// Circuit, rallycross and drift layout share the main straight and its line, so every clock starts there; `on` is true from the
// moment the car has driven TAKEN m on gravel that is the rallycross's alone (the short stretch after the start, or the long one up to the hole
// in the drift barrier: nobody comes there on a lap of the circuit or on a drift run), and false again once it stays on the circuit's
// road beside such gravel, or is away from the course. `sure` says so of this very moment: the circuit's lap, whose clock has run on
// till then, is over. Called once a frame, a look at the nearest point of either.
import { AHVRX_RX as RX } from './ahvrxrules.js';

const TAKEN = 18;           // m on its gravel
const CLEAR = 6;            // m from the circuit's road that is no running wide
const LEFT = 12;            // m on the circuit's road beside that gravel, the other turn taken
const TURN = RX.RX.gravel[0][0] + 40;          // the course's point up to which a lap may still turn off onto the first gravel
const GONE = 22, GONE_S = 1.5;      // m from the course for so long
const AHEAD = 110, PAST = 32;     // m before the line and after it, on the circuit's road: the first turn is the next choice
const HOLE = 640;           // the long gravel's last point before the drift layout's own ground
const own = (i) => { for (const [a, b] of RX.RX.gravel) if (i >= a && i <= Math.min(b, b > HOLE && a < HOLE ? HOLE : b)) return true; return false; };

// metres past the course, beside the first gravel by the ground Martin drew on its outside (ahvrxrelax.js): whoever turns off straight onto that
// has taken the rallycross's turn as well. By the long gravel the border alone: a circuit lap run wide there may cross such ground and go on.
const past = (w, x, z) => (w.off >= 0 && w.i <= RX.RX.gravel[0][1] ? RX.WHEELS.wide(w, x, z) : w.out);
// Is a place on that gravel or right beside it? (The circuit's track limits are not called out there: the car may be turning off)
export function nearGravel(x, z) { const w = RX.where(x, z, -1); return own(w.i) && past(w, x, z) < 5; }

// track: the circuit (createTrack of src/race/race.js)
export function createRxWay(track) {
  const near = { i: -1, t: 0, d: 0 };
  let on = false, open = true, fork = false, taken = 0, left = 0, gone = 0, x0 = NaN, z0 = 0, hr = -1, hc = -1;
  const forget = () => { taken = left = gone = 0; x0 = NaN; hr = hc = -1; };
  return {
    get on() { return on; },
    get sure() { return taken >= TAKEN; },
    get open() { return open; },         // (the first turn onto the gravel still lies ahead)
    get fork() { return fork; },         // (on the main straight, about to choose between the two)
    // put somewhere (H, R, the map, a button): to: the RALLYCROSS button's own spot
    put(to = false) { forget(); on = to; fork = false; },
    // allowed: not in an online race, whose track is the circuit
    update(x, z, dt, allowed = true) {
      const moved = x === x0 && z === z0 ? 0 : Math.sqrt((x - x0) * (x - x0) + (z - z0) * (z - z0));
      if (!(moved < 40)) { forget(); x0 = x; z0 = z; if (!allowed) on = false; return on; }
      x0 = x; z0 = z;
      if (!allowed) { on = false; taken = 0; return on; }
      if (!RX.inBox(x, z)) { on = open = fork = false; forget(); return on; }
      const w = RX.where(x, z, hr);
      hr = w.d < 30 ? w.i : -1;
      open = hr >= 0 && (hr < TURN || hr > RX.N - 60);
      track.nearest(x, z, hc, undefined, near);
      hc = near.d < 30 ? near.i : -1;
      fork = hc >= 0 && near.d < 14 && (hc * 2 > track.N * 2 - AHEAD || hc * 2 < PAST);
      const road = near.d - (track.HW[near.i] ?? 6), beside = own(w.i);
      if (beside && road > CLEAR && past(w, x, z) < 0) { taken += moved; if (taken >= TAKEN) on = true; } else if (road < 0) taken = 0;
      if (on) {
        // (the ground Martin drew beside the course, ahvrxrelax.js, is still its own, the circuit's road on it too)
        const out = RX.WHEELS.wide(w, x, z);
        if (beside && out > CLEAR && road < 0) { left += moved; if (left > LEFT) on = false; } else if (out < 2) left = 0;
        gone = out > GONE ? gone + dt : 0;
        if (gone > GONE_S) on = false;
        if (!on) taken = left = gone = 0;
      }
      return on;
    },
  };
}
