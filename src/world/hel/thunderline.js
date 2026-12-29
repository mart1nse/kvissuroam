// Helsinki Thunder's racing line, worn darker where the cars go, and their tyre marks: from the laps players drive there since 29 Dec 2026
// (made up from 24 Dec until then), with the grid's launches put on by hand (tools/hel/thunder/line.py);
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
