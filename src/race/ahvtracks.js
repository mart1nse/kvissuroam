// Ahvenisto's three tracks on one start line, with nothing to choose (Martin, 25 Dec 2026: "start whichever trac you want going over
// the start line and thien yiyu have options where turn by your won. without separate modes per se").
//
// The circuit's lap (race.js), the rallycross's (rxlap.js) and the drift layout's run (ahvdriftlap.js) are all on from the line; the turn the
// car takes settles which it was. Both laps' clocks run from the line, and one stands on the screen (Martin, 26 Dec: "timers for both
// tracks start. when i turn left tot he gravel the timer is for rallycross track, if i continue straight, the timer is for the circuit";
// that night, with both on it: "You can only stay with one timer when starting a lap, it will be clear soon which is chosen"): the
// circuit's, LAP, until the car is on the gravel. (Straight on past the turn is far off the rallycross's course, so its unseen clock has
// seconds for its limits by then; on the screen they were a clock 10 s ahead.) Onto the gravel: the circuit's lap ends without a word, the
// rallycross's clock, which has run since the line, is the one that stays, and the 120 m the drift layout's new tarmac lies over are gravel. Back onto
// the circuit half way round it: the gravel goes and that lap is over, with no other in its place until the line. The one start
// mark a lap needs for the room's own clock is the circuit's, made at the line; whichever lap comes to its end sends the finish.
//
//   what the car does                          circuit's clock    rallycross's clock    drift score
//   over the line, forwards                    from 0             from 0                a run left lying is over
//   first left, onto the gravel                gone               stays                 gone, and none on this lap
//   straight on                                stays              gone                  opens with a slide by the cone (ahvdriftlap.js)
//   wide of the road                           +2 s, +5 s         +2 s, +5 s            goes on
//   second left, onto the gravel               gone               runs if it was on     gone, nothing kept
//   on along the circuit past the drift loop   stays              gone                  gone, nothing kept
//   into the drift loop                        gone               gone                  stays, kept at the line
//   the line backwards                         nothing starts     nothing starts        nothing starts
//   in an online race                          as in every race   never                 never
import { createRxWay, nearGravel } from './ahvrxway.js';
import { rallycrossFront } from '../world/hml/rallycross.js';

export { nearGravel };

// race, rx: the two laps; racing(): in an online race, whose track is the circuit; onGravel(timed): the car has left the circuit for the gravel
// with the circuit's lap on, timed: the rallycross's clock has run since the line (it has not for one that comes in by the second gravel);
// onLeft(): its lap has been left half way, by another road, with no lap of the circuit's on
// halo: the rallycross's glowing edges, on its way all round it; on a circuit's lap only until its first turn is behind, never in a race nor
// while somebody drifts (drifting(): src/race/ahvdriftlap.js), whose own course glows then
// sign: RALLYCROSS one way and CIRCUIT the other over the grass where the two part after the line (src/world/hml/forksign.js), up while the choice lies ahead
export function createTracks({ race, rx, halo, sign = null, racing, onGravel, onLeft = null, drifting = null }) {
  const way = createRxWay(race.track), seen = createRxWay(race.track);      // (ours, and that of a car being watched)
  let looked = null, leaving = false;
  return {
    get on() { return way.on; },
    get leaving() { return leaving; },            // (the circuit's lap is being ended by the turn onto the gravel, not by its rules)
    // the car was put somewhere; onto: 'rx' the rallycross, 'same' back on its own drive (R), else none of its business
    put(onto = '') { way.put(onto === 'rx' || (onto === 'same' && way.on)); rallycrossFront(way.on, 0, true); },
    // is a car that is only looked at on the rallycross's way? (by its drive: a player's; a replay's is told by its track)
    get seen() { return seen.on; },
    // back from watching: the road is ours again at once, before any wheel or tyre asks for it
    back() { if (looked === null) return; looked = null; rallycrossFront(way.on, 0, true); },
    // every frame of driving, before the circuit's own lap: at the line one lap's finish is told before the next one's start
    frame(car, carId, carShort, inp, dt, watched = null) {
      const was = way.on;
      way.update(car.x, car.z, dt, !racing());
      if (was && !way.on && rx.counting) { rx.cancel(); if (!race.running) onLeft?.(); }
      rx.update(car, carId, carShort, inp);
      if (way.sure && race.running && !racing()) {
        onGravel?.(rx.counting);
        leaving = true;
        race.cancel('', false, 'off', true);
        leaving = false;
      }
      // (watched: another car, main.js's seenTrack: who it is, where, and a replay's own track, which says all by itself: the rallycross stands there from
      // the first frame of a rallycross lap and through every jump along it, and never on a lap of the circuit or a drift run; Martin, 31 Dec 2026: "if i watch the RX
      // replay there are RX props shown")
      const who = watched ? watched.who : null, cut = who !== looked && (looked = who, seen.put(), true), by = watched && seen.update(watched.x, watched.z, dt);
      rallycrossFront(!watched ? way.on : watched.lap ? watched.lap === 'rx' : by, dt, cut);
      sign?.show((watched ? seen : way).fork && !racing());
      if (watched) { halo?.mode(watched.lap ? (watched.lap === 'rx' ? 'all' : 'off') : by ? 'all' : 'own'); return; }
      halo?.mode(way.on ? 'all' : racing() || drifting?.() || (race.running && !way.open) ? 'off' : 'own');
    },
  };
}
