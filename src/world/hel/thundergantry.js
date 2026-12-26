// The black gantry over the Thunder circuit's start and finish line with LINNARING on its beam (Martin, 26 Dec 2026, with a picture of the pink posts of
// light and START · FINISH there: "replace thunder gantry with our good old black gantry with only linnaring text"): the one of Audru, Rapla and
// Ahvenisto (src/race/arch.js, the sign src/world/prn/audruads.js). Its towers stand right behind the concrete walls, the fence runs into them. The posts
// and the old sign are left out in src/race/decor.js (ON_ARCH); the chequered band on the road stays.
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, gantryLift } from '../prn/audruads.js';
import { THICK, edgeAt } from './thunderplan.js';

const CLEAR = 4.6;                                                       // m under the beam (decor.js has the same)

export function* thunderGantry(group, world) {
  while (!audruAdsReady()) yield 'wait';
  const l = edgeAt(1, 0, THICK + 0.05), r = edgeAt(-1, 0, THICK + 0.05), dx = r[0] - l[0], dz = r[1] - l[1], w = Math.sqrt(dx * dx + dz * dz);
  yield 'frame';
  const arch = buildArch({ group, world, x: (l[0] + r[0]) / 2, z: (l[1] + r[1]) / 2, tx: dz / w, tz: -dx / w, half: w / 2, clear: CLEAR, neon: true, lines: false, lift: gantryLift(w / 2) });
  linnaringGantry(arch, arch.depth);
  arch.group.name = 'thunder gantry';
  yield;
}
