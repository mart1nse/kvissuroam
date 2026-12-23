// Rõngu's landmarks as Blender made them (tools/rongu/blender/landmarks.py, measured on the laser flight of 2022, slanted air photos and street
// photographs; Martin, 23 Dec 2026: "build rõngu, with the realism from all land board pics etc you can find"): the church of St
// Michael, the ruin of the castle in the field by the river, the song stage on Hiugemäe, the Coop's front. Set down by src/world/tartu/landmarks.js.
// a, b: the front's ends, a to the left as seen from before it; y: where the model's y 0 stands.
import { addHouseColours } from '../streetkit.js';

const about = (x, z, tx, tz, half) => ({ a: [x - tx * half, z - tz * half], b: [x + tx * half, z + tz * half] });
const LINNUS = [-9648.63, 12966.23, -0.34125, -0.93997], LAVA = [-8552.1, 13365.95, 0.97862, -0.20565];

export const MARKS = [
  { file: 'kirik', dir: 'rongu', ...about(-8537.58, 14103.15, 0.1865, 0.9825, 11), y: 31.3, near: 700 },
  { file: 'linnus', dir: 'rongu', ...about(...LINNUS, 12), y: 26.5, near: 480 },
  { file: 'lava', dir: 'rongu', ...about(...LAVA, 7), y: 40.7, near: 420 },
  { file: 'coop', dir: 'rongu', a: [-8333.4, 14063.85], b: [-8320.25, 14050.15], y: 32.12, near: 320 },         // (the Konsum's front to its car park)
];

// a box in a landmark's own frame, u0 to u1 along its front and v0 to v1 out from it, turned by `turn` about its middle
const box = ([x, z, tx, tz], u0, u1, v0, v1, turn = 0) => {
  const u = (u0 + u1) / 2, v = (v0 + v1) / 2;
  return { x: x + tx * u - tz * v, z: z + tz * u + tx * v, yaw: Math.atan2(-tz, tx) + turn, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 };
};

// Before the squares load: the map's own church is left out of the drawing (a car meets its walls all the same), and the two the map
// has no house for stop a car where they stand. The ruin's doorway and its low arch can be driven through.
export function ronguWorld(world) {
  addHouseColours(world.walls, '-13_23', -9120, 13920, [{ base: 3102, x: -8516.8, z: 14099.3, wall: 0xdfcdab, reach: 40, hide: true }]);
  addHouseColours(world.walls, '-13_22', -9120, 13280, [{ base: 4061, x: -8553, z: 13360, wall: 0xdfe3e8, reach: 20, shelter: true, hide: true }]);          // (the stage's roof as the map has it, a flat sheet on four posts)
  const prev = world.signSkip;                             // (the Coop's own front: not the map's sign and shop kit as well)
  world.signSkip = (x, z) => Math.hypot(x + 8344, z - 14042) < 24 || (prev ? prev(x, z) : false);
  const side = Math.atan2(2.7, 8.9);                       // (the stage's side walls run in towards its back)
  world.addSolids([
    box(LINNUS, -11.9, 1.1, -0.9, 0.9), box(LINNUS, 4.2, 5.4, -0.9, 0.9), box(LINNUS, 8.4, 13.2, -0.9, 0.9), box(LINNUS, -1.95, -0.25, 2.3, 9.6),
    box(LAVA, -5.75, 5.75, -0.75, -0.2), box(LAVA, -3.2, 3.2, -9.9, -9.4), box(LAVA, -7.3, -7.0, 0, 0.3), box(LAVA, 7.0, 7.3, 0, 0.3),
    { ...box(LAVA, 4.25, 4.55, -9.8, -0.5, side) }, { ...box(LAVA, -4.55, -4.25, -9.8, -0.5, -side) },
    box([-8326.83, 14057, 0.69248, -0.72144], 4.8, 8.2, 0.1, 0.95),                              // (the Coop's parcel locker)
  ]);
}
