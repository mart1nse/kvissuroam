// The Pirita-Kose lap's racing line, worn darker where the cars really drive, and their tyre marks (Martin 28 Nov 2026:
// "implement the ideal trajectory darker part and then some tire tracks that fit in nicely and are not too aggressive").
// How it is made and drawn: src/race/lapline.js; baked by `python3 tools/race/lap-line-bake.py pirita bake` into
// public/data/tln/pirita-line.json, fetched only by a Tallinn page. ?pline=0 leaves it out.
import LAP from '../../race/pirita.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';
import { groundLook, LOOK } from '../groundlook.js';

// y(x, z, i): the road's top at (x, z) near lap point i; onRoad(x, z, margin): on a carriageway (src/world/tln/pirita.js)
export function createPiritaLine(group, world, { y, onRoad, keep = null }) {
  // Where the wear shows: wherever the cars went, not only on the carriageways (Martin 1 Dec 2026: "make sure to check
  // that they go on sidewalks, any painted other structures / parts of the tracks and small cutting areas"): the
  // carriageway (softened at its edge, as before), else what a hand-built place laid there (src/world/groundlook.js:
  // the kerbs' footways, kerb.js, laid paving) or the map's own ground (src/world/tln: base-map tarmac, the car parks,
  // pits and islands given as paving). Tarmac and paving take it as rubber, setts a little less; grass, gravel and dirt
  // (a cut corner, a verge) as worn soil, lighter. Four points half a metre apart, so its edge is soft.
  const GRID = [LOOK.GRASS, LOOK.PAVED, LOOK.GRAVEL, LOOK.DIRT, 0];
  const look = (x, z) => groundLook(x, z) || GRID[world.surfaceAt(x, z)] || 0;
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    for (let k = 0; k < 4; k++) {
      const l = look(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (l === LOOK.PAVED) h += 0.25; else if (l === LOOK.SETTS) h += 0.2125; else if (l === LOOK.GRASS || l === LOOK.GRAVEL || l === LOOK.DIRT) g += 0.25;
    }
    const r = (onRoad(x, z, -0.7) ? 0.4 : 0) + (onRoad(x, z, -0.35) ? 0.3 : 0) + (onRoad(x, z, 0) ? 0.3 : 0);
    if (r > h) { g = Math.max(0, Math.min(g, 1 - r)); h = r; }
  };
  const share = (x, z) => { read(x, z); return h; };
  const soil = (x, z) => { read(x, z); return g; };
  // (Martin 2 Dec 2026, re-baked from Tallinn's first day of players: "lets make it a bit darker, add some tiremarks": the
  // middle to 0.6 (it was 0.68), the marks to 0.56 (0.62))
  const line = createLapLine(group, { lap: LAP, url: `${DATA}pirita-line.json`, y, share, soil, ready: (x, z) => world.ready(x, z), label: 'pirita line', keep,
    rubber: [0.6, 0.6, 0.62], tyre: [0.56, 0.56, 0.58] });
  line.ground = (x, z) => [groundLook(x, z), world.surfaceAt(x, z), share(x, z), soil(x, z)];      // (for the tests: what is laid where)
  return line;
}
