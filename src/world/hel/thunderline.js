// Helsinki Thunder's racing line, worn darker where the cars go, and their tyre marks: the grid's launches, wheels locked before the
// tyres (24 Dec 2026). No laps are logged in the hidden city, so tools/hel/thunder/line.py makes the drives up, as Ahvenisto's are;
// drawn as every lap's line is (src/race/lapline.js). Looks only. ?pline=0 leaves it out.
import LAP from '../../race/thunder.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

export function createThunderLine(group, world) {
  // (between the walls it is all tarmac, thunder.js: none of it falls on grass)
  return createLapLine(group, {
    lap: LAP, url: `${DATA}thunder-line.json`, label: 'thunder line',
    y: (x, z) => world.heightAt(x, z), share: () => 1, soil: () => 0, ready: (x, z) => world.ready(x, z),
    rubber: [0.6, 0.6, 0.62], tyre: [0.52, 0.52, 0.54], drop: Infinity,
  });
}
