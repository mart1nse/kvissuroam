// The kart track's racing line, worn darker where the cars really drive, and their tyre marks (Martin 14 Dec 2026, of the
// painted lilac tarmac: "perhaps it is possible to add more character there aswell? try to review the photos of the track
// I have shared": his photos show a dark rubbered line through every bend and tyre marks over the kerbs). Made from the
// laps driven there (src/race/laplines.js, logged since 13 Dec) by `python3 tools/race/lap-line-bake.py rapla bake` into
// public/data/rpl/kart-line.json, drawn as the other laps' lines are (src/race/lapline.js; Audru's is the pattern,
// src/world/prn/audruline.js). ?pline=0 leaves it out. Each stretch is kept once built: a hotlap builds nothing after its
// first lap.
import LAP from '../../race/rapla.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

export function createKartLine(group, world) {
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    for (let k = 0; k < 4; k++) {
      const s = world.surfaceAt(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (s === 1) h += 0.25; else if (s === 0 || s === 2 || s === 3) g += 0.25;
    }
  };
  return createLapLine(group, {
    lap: LAP, url: `${DATA}kart-line.json`, label: 'rapla kart line',
    y: (x, z) => world.heightAt(x, z), share: (x, z) => { read(x, z); return h; }, soil: (x, z) => { read(x, z); return g; }, ready: (x, z) => world.ready(x, z),
    rubber: [0.6, 0.6, 0.62], tyre: [0.56, 0.56, 0.58], drop: Infinity,
  });
}
