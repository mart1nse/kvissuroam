// The Pirita-Kose lap's racing line, worn darker where the cars really drive, and their tyre marks (Martin 28 Nov 2026:
// "implement the ideal trajectory darker part and then some tire tracks that fit in nicely and are not too aggressive").
// How it is made and drawn: src/race/lapline.js; baked by `python3 tools/race/lap-line-bake.py pirita bake` into
// public/data/tln/pirita-line.json, fetched only by a Tallinn page. ?pline=0 leaves it out.
import LAP from '../../race/pirita.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

// y(x, z, i): the road's top at (x, z) near lap point i; onRoad(x, z, margin): on a carriageway (src/world/tln/pirita.js)
export function createPiritaLine(group, { y, onRoad }) {
  return createLapLine(group, { lap: LAP, url: `${DATA}pirita-line.json`, y, onRoad, label: 'pirita line' });
}
