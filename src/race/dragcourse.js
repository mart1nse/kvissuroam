// The drag strip of the city this page is in (26 Dec 2026): Ülenurme's quarter mile in Tartu, and an eighth of a mile on the
// closed airfield's runway at Malmi in Helsinki (Martin: "perhaps a slightly simplified drag race here? no board in the lap times,
// just showing the last races history in some way. 1/8mile is too long here perhaps?"). Where each lies and what counts on it is
// src/race/dragrules.js, which the server reads too; here is what a page makes of it: the strip's frame on the map, the marks a run
// is timed at, the words, and what differs in the flow. src/race/drag.js, dragreplay.js, draghist.js and draglive.js know no strip but
// this one; what stands on it is a file of its own (dragstrip.js, malmistrip.js), handed to createDrag by the city's page.
import { CITY, NAMES } from '../city.js';
import { frame } from '../world/handbuilt.js';
import { DRAG_QUARTER, dragStripOf } from './dragrules.js';

export const STRIP = dragStripOf(CITY);
const SHORT = STRIP.len < DRAG_QUARTER - 1;
export const FT60 = 18.288, FT330 = 100.584, EIGHTH = DRAG_QUARTER / 2, FT1000 = 304.8;
export const TRAP = 20.1168;                // 66 ft: the trap speed is the average over the last of it
// d: down the strip from the start line, w: across it, + to the right of a car on the line
export const D = frame(STRIP.o, STRIP.u);
export const STRIP_YAW = Math.atan2(D.U[0], -D.U[1]);       // a car's heading down the strip
export const LANES = STRIP.lanes;
export const FINISH = STRIP.len;            // the finish line, m
export const MID = D.at(FINISH / 2, 0);     // the strip's middle on the map
// what a run is timed at, by its name in the run's own notes (drag.js st.t); a: the trap's beginning
export const MARKS = SHORT ? [['f60', FT60], ['f330', FT330], ['qa', FINISH - TRAP], ['q', FINISH]]
  : [['f60', FT60], ['f330', FT330], ['e8a', EIGHTH - TRAP], ['e8', EIGHTH], ['f1000', FT1000], ['qa', FINISH - TRAP], ['q', FINISH]];
// the splits before the finish, by their names in the run's figures
export const SPLITS = SHORT ? [['t60', FT60], ['t330', FT330]] : [['t60', FT60], ['t330', FT330], ['t8', EIGHTH], ['t1000', FT1000]];

export const COURSE = SHORT ? {
  name: 'MALMI', at: 'Malmi', city: NAMES[CITY], dist: '1/8 MILE', short: true, key: '.malmi',
  // into a start place, one is asked first: WAIT FOR OTHERS, CHALLENGE SOMEONE or PRACTICE RUN
  choose: true,
  // 'at the strip' within this of its middle (H puts the car on the line from there)
  near: 900, behind: 45,                    // (R puts a car back on the line from this far behind it: the drift course begins 57 m back)
  done: 600,                                // m from the finish after a run: its outcome goes
  none: 'No drag races yet: drive into a halo by the gate on Malmi\'s runway.',
  // the action replay (dragreplay.js): its cuts by how far the first car is (two shots of the long strip left out), and where
  // three of its cameras stand: the launch's and the finish's side one [m down the strip (from the finish), m across], the rolling one [m across, its lens]
  shots: { launch: 34, dolly: 100, tele: 0, heli: 0 }, cam: { launch: [13, -9.2], dolly: [-9.2, 60], side: [-50, 11.9] },
} : {
  name: 'ÜLENURME', at: 'Ülenurme', city: NAMES[CITY] || 'TARTU', dist: '1/4 MILE', short: false, key: '',
  choose: false, near: 2000, behind: 80, done: 1200,
  none: 'No drag races yet: pull into a lane at Ülenurme, and race whoever takes the other one.',
  shots: { launch: 34, dolly: 118, tele: 205, heli: 285 }, cam: { launch: [9, -11.9], dolly: [-16.4, 42], side: [-62, 14.9] },
};
