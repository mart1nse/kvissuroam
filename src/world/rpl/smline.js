// The SUPERMOTO lap's racing line, worn darker where the cars really drive, and their tyre marks, on the gravel, up over
// the bridge's gravel deck and on the far foot's tarmac (Martin 19 Dec 2026: "ideal line bake in supermoto. did we log it?
// if yes, then add the line to the track. also add it to the bridge gravel"). Made from the laps driven there (Rapla's
// room's track 'rx', src/race/laplines.js, logged since 14 Dec, the bridge with the rest of each lap) by `python3
// tools/race/lap-line-bake.py sm bake` into public/data/rpl/sm-line.json, drawn as the other laps' lines are
// (src/race/lapline.js; the Audru rallycross's is the pattern, src/world/prn/rxline.js): packed damp gravel on the gravel
// and the deck, rubber on tarmac. Where the course crosses the KART track's tarmac on the ground the bake leaves the band
// out (that track has its own line, kartline.js), not the light slide marks. ?pline=0 leaves it out. Each stretch is kept
// once built: a hotlap builds nothing after its first lap.
// deck(x, z): the bridge's top where the point is on its deck, else NaN; `deckOn` then says whether it is on it (a point
// beside the deck where it stands over the ground has its top too, with nothing of the line on it: no sheet hangs down
// from the deck's edge to the ground)
import SM from '../../race/raplasm.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';
import { SURFACE } from '../data.js';

export function createSmLine(group, world, deck) {
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    const t = deck(x, z);
    if (t === t) { if (deck.on) g = 1; return; }      // (the deck: gravel, or nothing beside it)
    for (let k = 0; k < 4; k++) {
      const s = world.surfaceAt(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (s === SURFACE.PAVED) h += 0.25; else if (s === SURFACE.GRAVEL || s === SURFACE.GRASS || s === SURFACE.DIRT) g += 0.25;
    }
  };
  return createLapLine(group, {
    lap: SM, url: `${DATA}sm-line.json`, label: 'rapla supermoto line',
    y: (x, z) => { const t = deck(x, z); return t === t ? t : world.heightAt(x, z); },
    share: (x, z) => { read(x, z); return h; }, soil: (x, z) => { read(x, z); return g; }, ready: (x, z) => world.ready(x, z),
    rubber: [0.6, 0.6, 0.62], tyre: [0.56, 0.56, 0.58], soilTint: [0.7, 0.66, 0.58], soilW: 1, core: 1.3, drop: Infinity,
  });
}
