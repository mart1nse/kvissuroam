// The Audru rallycross's racing line on its gravel (Martin 8 Dec 2026: "you can start baking the first ideal line also to the
// gravel ... build the ideal line darker patching ontop of it"): made from the laps driven there (src/race/laplines.js
// LINE_RX, logged since 7 Dec) by `python3 tools/race/lap-line-bake.py rx bake` into public/data/prn/rx-line.json, drawn as
// the other laps' lines are (src/race/lapline.js). ?pline=0 leaves it out.
//
// On the gravel (world.gravelAt, eased into the tarmac over the blends) as packed damp gravel, darker and browner than the
// loose stone beside it; on the course's own tarmac (the diagonal, the hook, the link: Martin 8 Dec 2026 11:52, "log the ideal
// line and skid marks perhaps for the tarmac section aswell") as the Audru circuit's rubber. Where the course runs on the
// circuit the bake leaves the band out (the circuit's own line is there, src/world/prn/audruline.js), not the slide marks:
// light ones where 30 % of the drives slid, rubber on tarmac, soil on gravel. Its corners also lie a little lower, the loose gravel
// thrown up beside it (src/world/prn/rallycross.js ruts, the same bake's src/race/rxruts.json).
import RX from '../../race/audrurx.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

export function createRxLine(group, world) {
  // (the ground under a point: how much is the course's tarmac (the map's paved cells, off the gravel) and how much gravel)
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; g = world.gravelAt(x, z); h = 0;
    for (let k = 0; k < 4; k++) if (world.surfaceAt(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25)) === 1) h += 0.25;
    h *= 1 - g;
  };
  return createLapLine(group, {
    lap: RX, url: `${DATA}rx-line.json`, label: 'rallycross line',
    y: (x, z) => world.heightAt(x, z), share: (x, z) => { read(x, z); return h; }, soil: (x, z) => { read(x, z); return g; }, ready: (x, z) => world.ready(x, z),
    rubber: [0.6, 0.6, 0.62], tyre: [0.56, 0.56, 0.58], soilTint: [0.5, 0.45, 0.37], soilW: 1, core: 1.3,
  });
}
