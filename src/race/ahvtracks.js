// Ahvenisto's three tracks on one start line, with nothing to choose (Martin, 25 Dec 2026: "start whichever trac you want going over
// the start line and thien yiyu have options where turn by your won. without separate modes per se").
//
// The circuit's lap (race.js), the rallycross's (rxlap.js) and the drift layout's run (ahvdriftlap.js) are all on from the line; the turn the
// car takes settles which it was. Onto the gravel: the circuit's lap ends without a word, the rallycross's clock, which has run since the
// line, takes its place on the screen, and the 120 m the drift layout's new tarmac lies over are gravel. Back onto the circuit, or
// down the main straight on a drift run: the gravel goes, and the rallycross's clock is quiet again. The one start mark a lap
// needs for the room's own clock is the circuit's, made at the line; whichever lap comes to its end sends the finish.
import { createRxWay, nearGravel } from './ahvrxway.js';
import { rallycrossFront } from '../world/hml/rallycross.js';

export { nearGravel };

// race, rx: the two laps; racing(): in an online race, whose track is the circuit; onGravel(timed): the car has left the circuit for the gravel
// with the circuit's lap on, timed: the rallycross's clock has run since the line (it has not for one that comes in by the second gravel)
// halo: the rallycross's glowing edges, on its way all round it; on a circuit's lap only until its first turn is behind, never in a race
export function createTracks({ race, rx, halo, racing, onGravel }) {
  const way = createRxWay(race.track), seen = createRxWay(race.track);      // (ours, and that of a car being watched)
  let looked = null, leaving = false;
  return {
    get on() { return way.on; },
    get leaving() { return leaving; },            // (the circuit's lap is being ended by the turn onto the gravel, not by its rules)
    // the car was put somewhere; onto: 'rx' the rallycross, 'same' back on its own drive (R), else none of its business
    put(onto = '') { way.put(onto === 'rx' || (onto === 'same' && way.on)); rallycrossFront(way.on, 0, true); },
    // every frame of driving, before the circuit's own lap: at the line one lap's finish is told before the next one's start
    frame(car, carId, carShort, inp, dt, watched = null) {
      way.update(car.x, car.z, dt, !racing());
      rx.update(car, carId, carShort, inp);
      if (way.sure && race.running && !racing()) {
        onGravel?.(rx.counting);
        leaving = true;
        race.cancel('', false, 'off', true);
        leaving = false;
      }
      const cut = watched !== looked && (looked = watched, seen.put(), true);
      rallycrossFront(watched ? seen.update(watched.x, watched.z, dt) : way.on, dt, cut);
      halo?.mode(way.on ? 'all' : racing() || (race.running && !way.open) ? 'off' : 'own');
    },
  };
}
