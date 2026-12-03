// A velodrome race's rules (Martin 3 Dec 2026), shared by the page (src/race/racemode.js) and the server
// (worker/velofollow.js), on top of the velodrome lap's own (src/race/velorules.js: the +2 / +5 lines, the way round in
// sectors, too long off the track, off the velodrome):
//
//   the start      from the grid behind the line; crossing it after the lights begins the first lap
//   the laps       VELO_RACE.laps of them, each the whole oval in turn, over the line again
//   a cut          "cutting would allow you to continue but time will be added": a +2 or +5 does not put the racer out.
//                  It is owed, and served on the track as a penalty loop (src/race/penaltyloop.js): the car is taken
//                  round a loop on the next straight, as long as the seconds owed, and put back where it went in. What
//                  is still owed at the finish is added to the race time.
//   out            the lap's own cancels still put a racer out: across the turf (a short cut), the wrong way, too long
//                  off the track, off the velodrome
// While a loop runs the car is not judged (it goes up and comes down where it went in).
import { newLap, judgeStep, crossed, lapDone } from './velorules.js';
import { VELO_RACE } from './veloline.js';

// ease: metres in the car's favour (the server's: ten places a second cut the bends)
export function newRaceJudge(ease = 0) {
  return { ease, started: false, laps: 0, pen: 0, j: newLap(ease) };
}

// One step from (ax, az) to (bx, bz), dt seconds. Returns null or an event:
// { start } the first lap began, { pen, total } penalty seconds just owed, { lap } a lap done (laps: how many),
// { finish } the last lap done, { cancel } out of the race, and why.
export function raceStep(st, ax, az, bx, bz, dt) {
  if (!st.started) {
    if (crossed(ax, az, bx, bz, st.ease) >= 0) { st.started = true; st.j = newLap(st.ease); return { start: true }; }
    return null;
  }
  const ev = judgeStep(st.j, bx, bz, dt);
  if (ev?.cancel) return { cancel: ev.cancel };
  let out = null;
  if (ev?.pen) { st.pen += ev.pen; out = { pen: ev.pen, total: st.pen, zone: ev.zone }; }
  if (crossed(ax, az, bx, bz, st.ease) >= 0 && lapDone(st.j)) {
    st.laps++;
    // (the next lap's way round from the line; an excursion going on carries over)
    st.j.sec = 0; st.j.secs = 1;
    out = { ...(out || {}), lap: true, laps: st.laps, ...(st.laps >= VELO_RACE.laps ? { finish: true } : {}) };
  }
  return out;
}

// The penalty loop for the seconds owed (Martin: "2s one loop, 5 sec 2 loops"): how many times round, and how long
// all of it takes (s). Each time round is about 2.5 s; the whole takes exactly the seconds owed.
export function loopsFor(sec) {
  const n = Math.max(1, Math.round(sec / 2.5));
  return { n, dur: sec };
}
