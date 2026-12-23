// Rõngu's landmarks as Blender made them (tools/rongu/blender/landmarks.py, measured on the laser flight of 2022, slanted air photos and street
// photographs; Martin, 23 Dec 2026: "build rõngu, with the realism from all land board pics etc you can find"): the church of St
// Michael, the ruin of the castle in the field by the river, the song stage on Hiugemäe, the Coop's front, KEVILI's grain terminal by the highway. Set down by src/world/tartu/landmarks.js.
// a, b: the front's ends, a to the left as seen from before it; y: where the model's y 0 stands.
import { addHouseColours } from '../streetkit.js';
import { ronguGardens } from './gardens.js';

const about = (x, z, tx, tz, half) => ({ a: [x - tx * half, z - tz * half], b: [x + tx * half, z + tz * half] });
const LINNUS = [-9648.63, 12966.23, -0.34125, -0.93997], LAVA = [-8552.1, 13365.95, 0.97862, -0.20565], KEVILI = [-9345, 13600, 0.264, 0.9645], VAHE = [-8160, 13728, 0.8825, -0.4704], POLLU = [-8200, 13690, -0.6821, 0.7312], PARGI = [-8250, 13555, 0.5135, 0.8581];
const KESKUS = [-8366, 14128, 0.98507, -0.17217], KOGU = [-8385.5, 14139.6, 0.98507, -0.17217];
const TARTUMNT = [-8288, 14112, -0.674, 0.738], GUEST = [-8293.9, 14106.6, -0.674, 0.738];

export const MARKS = [
  { file: 'kirik', dir: 'rongu', ...about(-8537.58, 14103.15, 0.1865, 0.9825, 11), y: 31.3, near: 700 },
  { file: 'linnus', dir: 'rongu', ...about(...LINNUS, 12), y: 26.5, near: 480 },
  { file: 'lava', dir: 'rongu', ...about(...LAVA, 7), y: 40.7, near: 420 },
  { file: 'coop', dir: 'rongu', a: [-8333.4, 14063.85], b: [-8320.25, 14050.15], y: 32.12, near: 320 },         // (the Konsum's front to its car park)
  { file: 'kevili', dir: 'rongu', ...about(...KEVILI, 30), y: 22.1, near: 900 },                                       // (36 m high in open fields: seen from the highway a long way off)
  // the houses Martin showed in pictures of his own (tools/rongu/blender/places.py)
  { file: 'vahe', dir: 'rongu', ...about(...VAHE, 20), y: 38.3, near: 300 },
  { file: 'pollu9', dir: 'rongu', ...about(...POLLU, 20), y: 39, near: 300 },
  { file: 'pargi7', dir: 'rongu', ...about(...PARGI, 20), y: 44, near: 300 },
  // the centre, after his street pictures (tools/rongu/blender/centre.py)
  { file: 'keskus', dir: 'rongu', ...about(...KESKUS, 20), y: 30.3, near: 340 },                                     // (the community centre with its clock, the market's stalls, the flags)
  // and what stands along the highway there (tools/rongu/blender/highway.py)
  { file: 'tartumnt', dir: 'rongu', ...about(...TARTUMNT, 20), y: 30.7, near: 320 },                                 // (the grey timber guesthouse with its porch, its barn and plank fence)
];

// the survey's street things that stand where a house made by hand is now: [x, z, metres round it] (src/world/props.js skipOwn)
const GONE = [[-8378.4, 14131.5, 2], [-8364.5, 14134.8, 2], [-8303.4, 14114.5, 2], [-8296.1, 14105.8, 2]];                 // (a lamp and a pole through the community centre's long roof; the guesthouse's pole stands before its hedge)
export const ronguSkip = (x, z) => x < -8000 && GONE.some(([a, b, r]) => Math.abs(x - a) < r && Math.abs(z - b) < r);

// a box in a landmark's own frame, u0 to u1 along its front and v0 to v1 out from it, turned by `turn` about its middle
const box = ([x, z, tx, tz], u0, u1, v0, v1, turn = 0) => {
  const u = (u0 + u1) / 2, v = (v0 + v1) / 2;
  return { x: x + tx * u - tz * v, z: z + tz * u + tx * v, yaw: Math.atan2(-tz, tx) + turn, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 };
};

// KEVILI's silos stand on their own (the map has houses for the hall and the tower alone): each stops a car as four boxes laid
// across each other in its round wall, [x, z, radius]. The slim bins stand on legs over a wall's height, and so does what is under them.
const row = (n, x, z, dx, dz, r) => Array.from({ length: n }, (_, i) => [x + dx * i, z + dz * i, r]);
const SILOS = [
  ...row(6, -9325, 13549.5, 4.96, 18.42, 9.15), ...row(6, -9305, 13543.7, 4.9, 18.5, 9.15), [-9284.6, 13666.6, 13.95], [-9276.9, 13697.9, 13.95],
  ...row(3, -9340.1, 13561.3, 2.4, 8.15, 3.6), ...row(6, -9325.6, 13610.4, 2.3, 8.18, 3.6),
];
const round = ([x, z, r]) => [0, 1, 2, 3].map((i) => ({ x, z, yaw: Math.PI / 4 * i, hx: r * 0.92, hz: r * 0.39 }));

// Before the squares load: the map's own church is left out of the drawing (a car meets its walls all the same), and the two the map
// has no house for stop a car where they stand. The ruin's doorway and its low arch can be driven through.
export function ronguWorld(world) {
  ronguGardens(world);
  addHouseColours(world.walls, '-13_23', -9120, 13920, [{ base: 3102, x: -8516.8, z: 14099.3, wall: 0xdfcdab, reach: 40, hide: true }]);
  addHouseColours(world.walls, '-12_23', -8480, 13920, [
    [2992, -8375.2, 14132.3, 30], [3475, -8371, 14138, 30, 1], [3257, -8345.4, 14104, 9, 1], [3278, -8337.9, 14096.1, 9, 1],                 // (the community centre and its long roof; the market's stalls)
    [3038, -8296.1, 14117.4, 16], [3012, -8279.9, 14104.8, 14],                                                                              // (the guesthouse and its barn)
  ].map(([base, x, z, reach, shelter]) => ({ base, x, z, wall: 0xb8a06f, reach, hide: true, shelter: !!shelter })));
  addHouseColours(world.walls, '-13_22', -9120, 13280, [{ base: 4061, x: -8553, z: 13360, wall: 0xdfe3e8, reach: 20, shelter: true, hide: true }]);          // (the stage's roof as the map has it, a flat sheet on four posts)
  addHouseColours(world.walls, '-14_22', -9760, 13280, [
    { base: 2216, x: -9385.9, z: 13610, wall: 0xe6b64a, reach: 60, hide: true }, { base: 2211, x: -9343, z: 13598, wall: 0xe6b64a, reach: 40, hide: true },     // (KEVILI's hall and its tower)
  ]);
  addHouseColours(world.walls, '-12_22', -8480, 13280, [
    [3820, -8167.9, 13729.3], [3823, -8180.3, 13720.5], [3834, -8148.6, 13737],                                                                                 // (Vahe tn 8, its barn and its shed)
    [3849, -8206.3, 13698.5], [3926, -8195.4, 13687.9], [4381, -8229, 13553.6], [4307, -8214.4, 13542.3], [4431, -8287.5, 13569.5],                // (Põllu tn 9 and its garage; the old timber house and barn at Pargi tn 7a; the substation)
  ].map(([base, x, z]) => ({ base, x, z, wall: 0xd9c9aa, reach: 16, hide: true })));
  world.addClearing({ x0: -9400, z0: 13530, x1: -9255, z1: 13720, test: (x, z) => SILOS.some(([a, b, r]) => Math.hypot(x - a, z - b) < r + 2.5) });       // (the laser flight took some silos' tops for trees)
  const prev = world.signSkip;                             // (the Coop's own front: not the map's sign and shop kit as well)
  world.signSkip = (x, z) => Math.hypot(x + 8344, z - 14042) < 24 || (prev ? prev(x, z) : false);
  const side = Math.atan2(2.7, 8.9);                       // (the stage's side walls run in towards its back)
  world.addSolids([
    box(LINNUS, -11.9, 1.1, -0.9, 0.9), box(LINNUS, 4.2, 5.4, -0.9, 0.9), box(LINNUS, 8.4, 13.2, -0.9, 0.9), box(LINNUS, -1.95, -0.25, 2.3, 9.6),
    box(LAVA, -5.75, 5.75, -0.75, -0.2), box(LAVA, -3.2, 3.2, -9.9, -9.4), box(LAVA, -7.3, -7.0, 0, 0.3), box(LAVA, 7.0, 7.3, 0, 0.3),
    { ...box(LAVA, 4.25, 4.55, -9.8, -0.5, side) }, { ...box(LAVA, -4.55, -4.25, -9.8, -0.5, -side) },
    box(KOGU, 31.8, 32, -4.1, 2.1), box(KOGU, 26.7, 36.9, -2.75, -2.25), box(KOGU, 27.3, 29.4, -0.7, -0.5), box(KOGU, 17.2, 17.4, -0.6, -0.4), box(KOGU, -3.3, -3.1, 4.8, 5), box(KOGU, 23.7, 25.3, -2.2, -1.6),       // (its end wall, the stone wall, the clock's legs, posts, the parcel machine)
    ...[[-8345.45, 14104], [-8337.86, 14096.13]].flatMap((o) => [1, -1].map((w) => box([...o, 0.648, 0.761], -4.1, 4.1, 1.8 * w - 0.4, 1.8 * w + 0.4))), box([-8331.8, 14092.6, 0.625, 0.78], -1.4, 1.4, -0.75, 0.75),              // (the stalls' counters, the skip)
    box(GUEST, 8.2, 8.5, 1.45, 1.75), box(GUEST, 10.4, 12.3, 1.45, 1.75), box(GUEST, -7, -0.1, 0.25, 0.55), box(GUEST, 5.78, 6.02, 1.68, 1.92), box(GUEST, 0.7, 1.7, 1.85, 2.1),               // (the guesthouse's porch, the plank fence, the pole and its stay)
    box([-8326.83, 14057, 0.69248, -0.72144], 4.8, 8.2, 0.1, 0.95),                              // (the Coop's parcel locker)
    ...SILOS.flatMap(round), box([-9343.1, 13549.9, 0.264, 0.9645], -7.4, 7.4, -6.2, 6.2), box([-9296.6, 13684.6, 0.264, 0.9645], -5.4, 5.4, -6.2, 6.2),               // (KEVILI's shed and hut)
  ]);
}
