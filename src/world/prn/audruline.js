// The Audru circuit's racing line, worn darker where the cars really drive, and their tyre marks (Martin 6 Dec 2026: "bake
// the ideal trajectory with skids ... make sure the skids go over the kerbs too"): made from the laps driven there (src/race/
// laplines.js lineAll, logged since 5 Dec) by `python3 tools/race/lap-line-bake.py audru bake` into public/data/prn/audru-line.json,
// drawn as the other laps' lines are (src/race/lapline.js). ?pline=0 leaves it out.
//
// Where the wear shows: the map's own ground (the circuit's tarmac and every kerb are paved there, tools/race/audru-ground.py)
// takes it as rubber; grass, gravel and dirt (a cut, a run wide) as worn soil, lighter. The kerbs lie 4.5 cm up, but the band
// and the marks are depth-tested 10 cm higher than they lie (the same materials and shader programs as Pirita's), so they
// darken the kerbs too. Each stretch is kept once built (drop Infinity): a hotlap builds nothing after its first lap.
//
// The groove itself since 29 Dec 2026 (Martin: "let audru have more ideal line baked in. like ahvenisto but not quite like the drift
// part"): baked from the quickest laps of each car alone (QUICK, EVEN in the bake), unbroken round the lap and darker (0.5 for 0.6),
// the tyre marks as light as they were.
// The same evening "bake the line harder": 0.34 for 0.5, and its darkness reaching further out from the middle (core 1 for 1.2).
import LAP from '../../race/audru.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

export function createAudruLine(group, world) {
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    for (let k = 0; k < 4; k++) {
      const s = world.surfaceAt(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (s === 1) h += 0.25; else if (s === 0 || s === 2 || s === 3) g += 0.25;
    }
  };
  const share = (x, z) => { read(x, z); return h; };
  const soil = (x, z) => { read(x, z); return g; };
  return createLapLine(group, {
    lap: LAP, url: `${DATA}audru-line.json`, label: 'audru line',
    y: (x, z) => world.heightAt(x, z), share, soil, ready: (x, z) => world.ready(x, z),
    rubber: [0.34, 0.34, 0.37], tyre: [0.5, 0.5, 0.52], core: 1, drop: Infinity,
  });
}
