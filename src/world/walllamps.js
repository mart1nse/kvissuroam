// Lamps on the walls beside Finland's tracks (26 Dec 2026, Martin: "warm windows and lanterns", "add also to the racetracks which might apply"): over the
// garage doors of Ahvenisto's paddock, at its hall, race control and south block, and on the huts of Vantaa's kart track. Two shapes made in Blender
// (tools/hel/blender/walllamps.py) as copies, seen within 170 m; where each one's light falls on the wall and the ground is told to src/world/alive.js.
import { askBake, bakedCopies, bakedModels } from './tln/bake.js';
import { ROOMS } from './rooms.js';
import { LIT_PLACES } from './landrooms.js';
import { HEL } from '../city.js';

const FILE = HEL ? 'walllamps' : '../hel/bake/walllamps';
export const askWallLamps = () => { if (ROOMS) askBake(FILE); };

// list of [kind 'goose' or 'cage', x, y (where the light is), z, yaw (the wall's way out: sin, cos)]
export function* wallLamps(group, list, { phone = false, name = 'wall lamps' } = {}) {
  if (!ROOMS || !list.length) return;
  const M = yield* bakedModels(FILE);
  if (!M) return;
  for (const kind of ['goose', 'cage']) {
    const at = list.filter((q) => q[0] === kind);
    if (at.length) for (const im of bakedCopies(M[kind], at.map(([, x, y, z, yaw]) => [x, y, z, yaw]), { within: phone ? 90 : 170, shadows: false, name: `${name} ${kind}` })) group.add(im);
  }
  LIT_PLACES.set(group, [...(LIT_PLACES.get(group) || []), ...list.map(([kind, x, y, z, yaw]) => ({ x, y, z, yaw, w: 0.5, out: kind === 'goose' ? 0.5 : 0.1, lamp: true, sheet: null }))]);
  yield;
}
