// Rapla's general spawn (Martin 17 Dec 2026, a screenshot: "let the rapla reset / H for both tracks be here"; 19 Dec: "any
// rapla drop in, switch from any other city directly, from garage etc etc, should bw spawned in this one general place
// befroe the last corner"): on KART's tarmac after its lap point 438, before the left hander under the SUPERMOTO bridge's
// far foot, facing along the lap (north), the bridge coming down on the left. A page's start, a city switch, the garage's
// DRIVE, H, START and the SUPERMOTO and KART buttons put the car here (KART's
// too since that evening, for a flying lap with speed already: he, "Kart also to spawn in regular place").
//
// Two floating pills over the two ways, as at Audru's and Tallinn's spawns (src/world/spawnpills.js; he, 19 Dec: "add the
// spawn track direction hoverpills too. left arrow kart, straight arrow supermoto"): KART over the left, where the lap
// bends away left some 40 m on, SUPERMOTO over the right, its course coming off the bridge across the tarmac ahead and
// on straight.
import { createSpawnPills } from '../spawnpills.js';

export const HOME = { x: 17.85, z: 30.9, yaw: -0.137 };   // (yaw as main.js has it: atan2(forward x, -forward z))

export function createRaplaHome(scene, world) {
  return createSpawnPills(scene, world, { spot: HOME, ahead: 34, label: 'rapla spawn pills', pills: [
    { col: '#53e6ff', name: 'KART', turn: -1.0, sun: 'R' },
    { col: '#ff5fd6', name: 'SUPERMOTO', turn: 0, sun: 'L' },
  ] });
}
