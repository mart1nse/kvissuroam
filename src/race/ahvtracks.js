// Ahvenisto's three tracks on one start line, with nothing to choose (Martin, 25 Dec 2026: "start whichever trac you want going over
// the start line and thien yiyu have options where turn by your won. without separate modes per se").
//
// The circuit's lap (race.js), the rallycross's (rxlap.js) and the drift layout's run (ahvdriftlap.js) are all on from the line; the turn the
// car takes settles which it was. Until the first of them, off to the left onto the gravel, is behind, both laps' clocks stand on the
// screen, one over the other (Martin, 26 Dec: "timers for both tracks start. when i turn left tot he gravel the timer is for rallycross
// track, if i continue straight, the timer is for the circuit"). Onto the gravel: the circuit's lap ends without a word, the rallycross's
// clock, which has run since the line, is the one that stays, and the 120 m the drift layout's new tarmac lies over are gravel. Back onto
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
//   into the drift loop                        gone               gone                  stays, kept at its finish
//   the line backwards                         nothing starts     nothing starts        nothing starts
//   in an online race                          as in every race   never                 never
import { createRxWay, nearGravel } from './ahvrxway.js';
import { setText } from '../settext.js';
import { fmtTime } from './race.js';
import { rallycrossFront } from '../world/hml/rallycross.js';

export { nearGravel };

// race, rx: the two laps; racing(): in an online race, whose track is the circuit; onGravel(timed): the car has left the circuit for the gravel
// with the circuit's lap on, timed: the rallycross's clock has run since the line (it has not for one that comes in by the second gravel);
// onLeft(): its lap has been left half way, by another road, with no lap of the circuit's on
// halo: the rallycross's glowing edges, on its way all round it; on a circuit's lap only until its first turn is behind, never in a race nor
// while somebody drifts (drifting(): src/race/ahvdriftlap.js), whose own course glows then
export function createTracks({ race, rx, halo, racing, onGravel, onLeft = null, drifting = null }) {
  const way = createRxWay(race.track), seen = createRxWay(race.track);      // (ours, and that of a car being watched)
  let looked = null, leaving = false, two = false;
  // the other lap's clock, under a panel's own: the rallycross's in the circuit's, the circuit's in the rallycross's
  const lap = document.querySelector('#lap'), rxl = document.querySelector('#rxlap'), name = lap.querySelector('.lt .lbl');
  const under = (panel, label) => { const e = document.createElement('div'); e.className = 'lt2'; e.innerHTML = `<span class="lbl">${label}</span><b>0:00.00</b>`; panel.querySelector('.lt').after(e); return e.lastChild; };
  const inLap = under(lap, 'RALLYCROSS'), inRx = under(rxl, 'CIRCUIT');
  function clocks(on) {
    if (on !== two) { two = on; lap.classList.toggle('both', on); rxl.classList.toggle('both', on); setText(name, on ? 'CIRCUIT' : 'LAP'); }
    if (on) setText(way.on ? inRx : inLap, fmtTime(way.on ? race.clock : rx.clock));
  }
  return {
    get on() { return way.on; },
    get leaving() { return leaving; },            // (the circuit's lap is being ended by the turn onto the gravel, not by its rules)
    // the car was put somewhere; onto: 'rx' the rallycross, 'same' back on its own drive (R), else none of its business
    put(onto = '') { way.put(onto === 'rx' || (onto === 'same' && way.on)); rallycrossFront(way.on, 0, true); },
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
      clocks(way.open && race.running && rx.counting && !racing());
      const cut = watched !== looked && (looked = watched, seen.put(), true);
      rallycrossFront(watched ? seen.update(watched.x, watched.z, dt) : way.on, dt, cut);
      halo?.mode(way.on ? 'all' : racing() || drifting?.() || (race.running && !way.open) ? 'off' : 'own');
    },
  };
}
