// The Audru rallycross's racing line on its gravel (Martin 8 Dec 2026: "you can start baking the first ideal line also to the
// gravel ... build the ideal line darker patching ontop of it"): made from the laps driven there (src/race/laplines.js
// LINE_RX, logged since 7 Dec) by `python3 tools/race/lap-line-bake.py rx bake` into public/data/prn/rx-line.json, drawn as
// the other laps' lines are (src/race/lapline.js). ?pline=0 leaves it out.
//
// Only on the gravel (world.gravelAt, eased into the tarmac over the blends): the tarmac parts are the circuit's, and its own
// line is there (src/world/prn/audruline.js). The line is packed damp gravel, darker and browner than the loose stone beside
// it, and a few light slide marks where a third of the drives slid. Its corners also lie a little lower, the loose gravel
// thrown up beside it (src/world/prn/rallycross.js ruts, the same bake's src/race/rxruts.json).
import RX from '../../race/audrurx.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';

export function createRxLine(group, world) {
  return createLapLine(group, {
    lap: RX, url: `${DATA}rx-line.json`, label: 'rallycross line',
    y: (x, z) => world.heightAt(x, z), share: () => 0, soil: (x, z) => world.gravelAt(x, z), ready: (x, z) => world.ready(x, z),
    soilTint: [0.5, 0.45, 0.37], soilW: 1, tyre: [0.62, 0.58, 0.52], core: 1.3,
  });
}
