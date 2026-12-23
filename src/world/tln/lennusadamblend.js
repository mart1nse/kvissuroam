// The seaplane harbour from Blender on a page with TLN_PREVIEW (?fin=1): the hangar's three concrete domes with their lanterns,
// the arches and what fills them, the towers, the great steel doors that lean out over the square (the middle one folded up over
// the museum's glass), the café on its terrace, and what stands round it (tools/tln/blender/lennusadam.py, laid out on the Land
// Board's laser model; Martin, 22 Dec 2026: "go over all the POI points and all what has been created by hand previously").
// lennusadam.js draws nothing of that itself then and keeps the square's ring paving; the map's block (base 282) keeps no
// triangle but stops a car as it did.
import { RICH_TOWN, TLN_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';

export const LS_BLEND = TLN_PREVIEW;
const YAW = -0.01792, O = [-6114.577, 1331.524];          // (the middle dome's middle; the recipe's own frame)
const SN = Math.sin(YAW), CS = Math.cos(YAW);
const xz = (u, v) => [O[0] + CS * u + SN * v, O[1] - SN * u + CS * v];
const NEAR = RICH_TOWN ? 700 : 1500, ASK = NEAR + 600;    // m: as remaster.js has them (the haze hides what is farther)

export function createLennusadamBlend(world, group, { shadows = true, ground, clear } = {}) {
  let asked = false, built = false, done = false, solid = false;

  function* build() {
    const M = yield* bakedModels('lennusadam');
    if (!M) return;
    for (const [id, parts] of Object.entries(M)) {
      const fine = id.endsWith('_fine');
      for (const { part, geo } of parts) {
        const m = bakedMesh(part, geo, { x: O[0], z: O[1], yaw: YAW, shadows: shadows && !fine, within: fine ? (shadows ? 230 : 120) : 0, name: `lennusadam ${id}` });
        if (fine) haze.inAside(m, false);
        group.add(m);
        yield;
      }
    }
    done = true;
  }

  function* walls() {
    const box = (u, v, hu, hv, tall) => { const [x, z] = xz(u, v); return { x, z, yaw: YAW, hx: hu, hz: hv, ...(tall ? { tall } : {}) }; };
    // the feet of the doors that are shut: the harbour end's, and the outer two of the west side's
    world.addSolids([box(0, -62.9, 17.4, 0.95), box(-26.2, -36.4, 0.95, 17.4), box(-26.2, 36.4, 0.95, 17.4)]);
    yield;
    yield* ground(group);
  }

  return {
    info: () => ({ built, done, solid }),
    update(car) {
      if (!car || (built && solid)) return;
      const d = Math.hypot(car.x - O[0], car.z - O[1]);
      if (d > ASK) return;
      if (!asked) { asked = true; askBake('lennusadam'); }
      if (!built && d < NEAR) { built = true; jobs.add(build, 'lennusadam blender'); }
      if (!solid && d < 500 && clear.every(([x, z]) => world.ready(x, z))) { solid = true; jobs.add(walls, 'lennusadam square'); }
    },
  };
}
