// Rõngu's landmarks as Blender made them (tools/rongu/blender/landmarks.py, measured on the laser flight of 2022, slanted air photos and street
// photographs; Martin, 23 Dec 2026: "build rõngu, with the realism from all land board pics etc you can find"): the church of St
// Michael, the ruin of the castle in the field by the river, the song stage on Hiugemäe, the Coop's front, KEVILI's grain terminal by the highway. Set down by src/world/tartu/landmarks.js.
// a, b: the front's ends, a to the left as seen from before it; y: where the model's y 0 stands.
import { addHouseColours } from '../streetkit.js';
import { ronguGardens } from './gardens.js';
import { raise } from '../prn/plates.js';
import JUNCTION from './park.json';

const about = (x, z, tx, tz, half) => ({ a: [x - tx * half, z - tz * half], b: [x + tx * half, z + tz * half] });
const LINNUS = [-9648.63, 12966.23, -0.34125, -0.93997], LAVA = [-8552.1, 13365.95, 0.97862, -0.20565], KEVILI = [-9345, 13600, 0.264, 0.9645], VAHE = [-8160, 13728, 0.8825, -0.4704], POLLU = [-8200, 13690, -0.6821, 0.7312], PARGI = [-8250, 13555, 0.5135, 0.8581];
const KESKUS = [-8366, 14128, 0.98507, -0.17217], KOGU = [-8385.5, 14139.6, 0.98507, -0.17217];
const TARTUMNT = [-8288, 14112, -0.674, 0.738], GUEST = [-8293.9, 14106.6, -0.674, 0.738], PAGAR = [-8380.3, 14245.2, -0.275, 0.9615];
const VALGA1 = [-8431.95, 14281.6, -0.737, -0.676], MUUSEUM = [-8475.55, 14246.47, -0.8408, -0.5414];                      // (the yellow house's front; the stretch of the museum's wing with its door)

const APTEEK = [-8482.9, 14223.5, -0.8183, -0.5748], PAASTE = [-8569.99, 14198.92, 0.6032, -0.7976], MAST = [-8550.7, 14173.4, -0.7976, -0.6032];     // (the fire station along its yard; the pole at its corner)
const LIPUD = [-8625.6, 14180.8, 0.7848, 0.6198], VALVE = [-8645.6, 14174.7, 0.663, -0.7486];                                   // (SAPA's flags and the shelter behind them, the guard's hut)
const KOOL = [-8435, 13450, 0.9961, -0.0886], TOOKODA = [-8408.5, 13410.5, 0.9955, -0.0945];                                       // (the school along its front, its workshop)
const VALJAK = [-8379.2, 13587.1, 0.1903, 0.9817], PARGI15 = [-8324.5, 13447.5, 0.653, 0.757];                                     // (the ball court along its length; the house at Pargi tn 15 along its street front)
const MONUMENT = [-8427.07, 14243.49, -0.832, -0.555];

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
  { file: 'pagar', dir: 'rongu', ...about(-8372, 14250, -0.275, 0.9615, 20), y: 29.82, near: 360 },                  // (Rõngu Pagar, its shop and hall, Terminal and its price sign: tools/rongu/blender/pagar.py)
  { file: 'pilli', dir: 'rongu', ...about(-8455, 14285, -0.737, -0.676, 20), y: 30.07, near: 420 },                  // (Valga mnt 1, the bent house of brick with the instrument museum, and the green houses beside it: tools/rongu/blender/pilli.py)
  // Viljandi mnt (tools/rongu/blender/viljandi.py): the pharmacy, the board house behind its fire wall, the yellow corner house; the volunteer fire station; SAPA's yard
  { file: 'viljandi', dir: 'rongu', ...about(-8475, 14207, -0.7976, -0.6032, 20), y: 28, near: 380 },
  { file: 'paaste', dir: 'rongu', ...about(-8565, 14180, -0.7976, -0.6032, 20), y: 28, near: 400 },
  { file: 'sapa', dir: 'rongu', ...about(-8625, 14185, -0.7976, -0.6032, 20), y: 28, near: 340 },
  // the school on Hiugemäe (tools/rongu/blender/kool.py): its three wings, its hall with the substation behind, the workshop with the painted walls
  { file: 'kool', dir: 'rongu', ...about(-8450, 13449, 0.9961, -0.0886, 20), y: 48, near: 380 },
  { file: 'saal', dir: 'rongu', ...about(-8398, 13466, 0.9961, -0.0886, 20), y: 48, near: 360 },
  { file: 'tookoda', dir: 'rongu', ...about(-8406, 13412, 0.9961, -0.0886, 20), y: 48, near: 320 },
  { file: 'valjak', dir: 'rongu', ...about(...VALJAK, 20), y: 43.5, near: 300 },                                    // (the ball court by the sports field)
  { file: 'staadion', dir: 'rongu', ...about(-8456, 13587, 0.1636, 0.9865, 62), y: 43, near: 420 },                  // (the running track, the goals, the sand court)
  { file: 'pargi15', dir: 'rongu', ...about(...PARGI15, 20), y: 47, near: 300 },                                     // (tools/rongu/blender/pargi15.py)
  { file: 'park', dir: 'rongu', ...about(-8405, 14235, 1, 0, 20), y: 30, near: 340 },                                // (the junction's islands, boards, lamps' baskets and flags, the monument: tools/rongu/blender/park.py)
];

// the survey's street things that stand where a house made by hand is now: [x, z, metres round it] (src/world/props.js skipOwn)
const GONE = [[-8378.4, 14131.5, 2], [-8364.5, 14134.8, 2], [-8303.4, 14114.5, 2], [-8296.1, 14105.8, 2], [-8365, 14240.3, 2], [-8373.3, 14224.2, 1], [-8376.6, 14216, 1], [-8371.6, 14217.9, 1], [-8372.6, 14238, 1], [-8375.7, 14253.9, 1], [-8389.6, 14269.4, 1], [-8431.8, 14279.9, 1]];                 // (a lamp and a pole through the community centre's long roof; the guesthouse's pole stands before its hedge; the bakery's yard has its lamp by the lawn, and no signs in it)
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

// an island's corners cut as tools/rongu/blender/park.py cuts them (those with a third value stay sharp)
function rounded(ring) {
  let P = ring;
  for (let n = 0; n < 2; n++) P = P.flatMap((p, i) => (p[2] ? [p] : [P[(i + P.length - 1) % P.length], P[(i + 1) % P.length]].map((q) => [p[0] + (q[0] - p[0]) * 0.25, p[1] + (q[1] - p[1]) * 0.25])));
  return P;
}

// the pavement and the red paving before the pharmacy, as tools/rongu/blender/viljandi.py lays them (konnitee): along its front, out from it
const WALK = [[-1.6, -12.2], [-1.6, 2.9], [-0.9, 2.9], [-0.9, 6.2], [4, 7], [7.6, 7.2], [11.9, 7.6], [14.9, 7.9], [18.9, 8.1], [24, 8.2], [29, 8], [33, 7.4], [35, 6.4], [35, 4.6], [10.7, 4.6], [10.7, 0.3], [1, 0.3], [1, -12.2]]
  .map(([s, r]) => [APTEEK[0] + APTEEK[2] * s - APTEEK[3] * r, APTEEK[1] + APTEEK[3] * s + APTEEK[2] * r]);

// Before the squares load: the map's own church is left out of the drawing (a car meets its walls all the same), and the two the map
// has no house for stop a car where they stand. The ruin's doorway and its low arch can be driven through.
export function ronguWorld(world) {
  ronguGardens(world);
  raise(world, JUNCTION.islands.map((ring) => ({ ring: rounded(ring), lift: JUNCTION.lift })));                   // (the wheels feel the islands' kerbs)
  raise(world, [{ ring: WALK, lift: 0.1 }]);                                                                        // (and the new pavement's before the pharmacy)
  addHouseColours(world.walls, '-13_23', -9120, 13920, [{ base: 3102, x: -8516.8, z: 14099.3, wall: 0xdfcdab, reach: 40, hide: true }]);
  addHouseColours(world.walls, '-12_23', -8480, 13920, [
    [2992, -8375.2, 14132.3, 30], [3475, -8371, 14138, 30, 1], [3257, -8345.4, 14104, 9, 1], [3278, -8337.9, 14096.1, 9, 1],                 // (the community centre and its long roof; the market's stalls)
    [3038, -8296.1, 14117.4, 16], [3012, -8279.9, 14104.8, 14],                                                                              // (the guesthouse and its barn)
    [2964, -8364, 14260, 40], [2982, -8376, 14277, 30], [2980, -8336.5, 14255, 16], [3424, -8334.6, 14248.3, 14, 1],                         // (the bakery's pub and hall, its shop; Terminal's hut and canopy)
    [2755, -8424, 14305, 40], [2755, -8455, 14272, 40], [2755, -8492, 14246, 34], [2978, -8416, 14338, 24],                                  // (Valga mnt 1, bent round the park; the green houses at Valga mnt 3)
    [2904, -8435.9, 14192.4, 14],                                                                                                            // (the yellow house at Viljandi mnt 1)
  ].map(([base, x, z, reach, shelter]) => ({ base, x, z, wall: 0xb8a06f, reach, hide: true, shelter: !!shelter })));
  addHouseColours(world.walls, '-13_23', -9120, 13920, [[2679, -8503.3, 14216, 20], [2708, -8490.5, 14225.3, 14]].map(([base, x, z, reach]) => ({ base, x, z, wall: 0xb8a06f, reach, hide: true })));      // (the board house and the pharmacy)
  addHouseColours(world.walls, '-13_22', -9120, 13280, [{ base: 4061, x: -8553, z: 13360, wall: 0xdfe3e8, reach: 20, shelter: true, hide: true }]);          // (the stage's roof as the map has it, a flat sheet on four posts)
  addHouseColours(world.walls, '-14_22', -9760, 13280, [
    { base: 2216, x: -9385.9, z: 13610, wall: 0xe6b64a, reach: 60, hide: true }, { base: 2211, x: -9343, z: 13598, wall: 0xe6b64a, reach: 40, hide: true },     // (KEVILI's hall and its tower)
  ]);
  addHouseColours(world.walls, '-12_22', -8480, 13280, [
    [3820, -8167.9, 13729.3], [3823, -8180.3, 13720.5], [3834, -8148.6, 13737],                                                                                 // (Vahe tn 8, its barn and its shed)
    [3849, -8206.3, 13698.5], [3926, -8195.4, 13687.9], [4381, -8229, 13553.6], [4307, -8214.4, 13542.3], [4431, -8287.5, 13569.5],                // (Põllu tn 9 and its garage; the old timber house and barn at Pargi tn 7a; the substation)
    [4655, -8434.1, 13455.1, 62], [4736, -8408.8, 13410.4], [4730, -8381.5, 13430.3, 8], [4688, -8324.9, 13447.5],                                                                      // (the school, its workshop, its substation; Pargi tn 15)
  ].map(([base, x, z, reach = 16]) => ({ base, x, z, wall: 0xd9c9aa, reach, hide: true })));
  world.addClearing({ x0: -9400, z0: 13530, x1: -9255, z1: 13720, test: (x, z) => SILOS.some(([a, b, r]) => Math.hypot(x - a, z - b) < r + 2.5) });       // (the laser flight took some silos' tops for trees)
  const prev = world.signSkip;                             // (the Coop's own front, the museum's, the bakery's, its shop's and Terminal's: not the map's signs and shop kit as well)
  const baker = (x, z) => { const [a, b, tx, tz] = PAGAR, s = (x - a) * tx + (z - b) * tz, r = (z - b) * tx - (x - a) * tz; return s > -18 && s < 42 && r > -58 && r < 6; };
  world.signSkip = (x, z) => Math.hypot(x + 8344, z - 14042) < 24 || Math.hypot(x + 8472, z - 14250) < 26 || Math.hypot(x + 8488, z - 14222) < 14 || baker(x, z) || (prev ? prev(x, z) : false);
  const side = Math.atan2(2.7, 8.9);                       // (the stage's side walls run in towards its back)
  world.addSolids([
    box(LINNUS, -11.9, 1.1, -0.9, 0.9), box(LINNUS, 4.2, 5.4, -0.9, 0.9), box(LINNUS, 8.4, 13.2, -0.9, 0.9), box(LINNUS, -1.95, -0.25, 2.3, 9.6),
    box(LAVA, -5.75, 5.75, -0.75, -0.2), box(LAVA, -3.2, 3.2, -9.9, -9.4), box(LAVA, -7.3, -7.0, 0, 0.3), box(LAVA, 7.0, 7.3, 0, 0.3),
    { ...box(LAVA, 4.25, 4.55, -9.8, -0.5, side) }, { ...box(LAVA, -4.55, -4.25, -9.8, -0.5, -side) },
    box(KOGU, 31.8, 32, -4.1, 2.1), box(KOGU, 26.7, 36.9, -2.75, -2.25), box(KOGU, 27.3, 29.4, -0.7, -0.5), box(KOGU, 17.2, 17.4, -0.6, -0.4), box(KOGU, -3.3, -3.1, 4.8, 5), box(KOGU, 23.7, 25.3, -2.2, -1.6),       // (its end wall, the stone wall, the clock's legs, posts, the parcel machine)
    ...[[-8345.45, 14104], [-8337.86, 14096.13]].flatMap((o) => [1, -1].map((w) => box([...o, 0.648, 0.761], -4.1, 4.1, 1.8 * w - 0.4, 1.8 * w + 0.4))), box([-8331.8, 14092.6, 0.625, 0.78], -1.4, 1.4, -0.75, 0.75),              // (the stalls' counters, the skip)
    box(GUEST, 8.2, 8.5, 1.45, 1.75), box(GUEST, 10.4, 12.3, 1.45, 1.75), box(GUEST, -7, -0.1, 0.25, 0.55), box(GUEST, 5.78, 6.02, 1.68, 1.92), box(GUEST, 0.7, 1.7, 1.85, 2.1),               // (the guesthouse's porch, the plank fence, the pole and its stay)
    box(PAGAR, -0.45, 16.1, 2.2, 2.45), box(PAGAR, -3.15, -2.95, -8.5, -1.1), box(PAGAR, 21.95, 24.1, 0.3, 2.4), ...[17.45, 20].map((s) => box(PAGAR, s - 0.1, s + 0.1, 2.2, 2.4)),                           // (the pub's railing, its north posts, the spiral stair, the balcony's legs)
    ...[31.2, 34.3, 38.3].map((s) => box(PAGAR, s - 0.1, s + 0.1, 2.1, 2.3)), ...[-1.1, -4.3, -7.5, -10.7, -13.9].map((r) => box(PAGAR, 38.25, 38.45, r - 0.1, r + 0.1)),                                     // (the shop's canopy)
    box(VALGA1, -0.1, 43, -1.3, 0), ...[4.4, 38.6].map((c) => box(VALGA1, c - 2.6, c + 1.5, 0, 1.4)), box(MUUSEUM, 0.5, 4.1, 0, 3.6), box(MUUSEUM, -5, 0.5, 0, 1.3),                                         // (its front stands before the map's wall; its stairs, the museum's and the ramp)
    ...[-12.4, -7.4].map((s) => box(PAGAR, s - 0.5, s + 0.5, -46.8, -40.7)), box(PAGAR, -3, -0.2, -55, -49.1), box([-8360.9, 14221.3, -0.968, -0.25], -0.3, 2.7, -0.7, 0.3),                                  // (Terminal's two islands, its second hut, the price sign)
    box(PAGAR, -6, -5.8, -23.3, -21), box(PAGAR, -5.8, -5.5, -24.75, -24.45), ...[0.45, 1.75, 3.4, 4.75].map((s) => box([-8378.55, 14217.3, 0.02, -1], s - 0.06, s + 0.06, -0.12, 0)),                         // (the map board, the lamp, the direction boards)
    ...[[-8352.8, 14249], [-8347.1, 14251], [-8345.2, 14251.6], [-8353, 14252.4], [-8349.7, 14253.5], [-8346.9, 14254.2], [-8367.1, 14223.4], [-8364.2, 14224.2]].map(([x, z], i) => box([x, z, -0.275, 0.9615], i < 6 ? -0.7 : -1.5, i < 6 ? 0.7 : 1.5, -0.7, 0.7)),     // (rings of flowers, two trailers)
    box([-8326.83, 14057, 0.69248, -0.72144], 4.8, 8.2, 0.1, 0.95),                              // (the Coop's parcel locker)
    box(MONUMENT, -1.68, 1.68, -1.68, 1.68), box([-8398.55, 14211.2, 0.552, -0.834], -0.7, 0.7, -0.28, 0.28), ...[0.28, 2.15, 2.72, 4.6].map((s) => box([-8397.7, 14193.8, 0.6, -0.8], s - 0.06, s + 0.06, -0.12, 0)),      // (the trough, the direction boards)
    ...[0.42, 1.02, 2.98, 3.5].map((s) => box([-8396.05, 14341, 1, 0.03], s - 0.06, s + 0.06, -0.12, 0)),
    box(APTEEK, 1.2, 3.2, -14.1, -12.1), ...[3.2, 6, 8.8].map((s) => box(APTEEK, s - 0.1, s + 0.1, -14.4, -14.1)), box(APTEEK, 4.06, 4.62, 0.5, 1.06), ...[0.22, 1.56].map((s) => box([-8464.05, 14202.75, 0.5, -0.866], s - 0.06, s + 0.06, -0.1, 0)),         // (its terrace, stair and bin; the museum's sign)
    box(PAASTE, 0, 32, -20.06, 0), box(MAST, -9.35, -9.0, 9.9, 10.25), box(MAST, -11.7, -11.3, 11.6, 12.0), box(MAST, -13.15, -11.75, 2.6, 3),                             // (the fire station, which the map has no walls for; the pole, its stay, the cabinet)
    box([-8587.75, 14150.45, 0.67, -0.742], 0.55, 1.85, -0.17, 0.17), ...[-4.05, 0, 4.05].map((s) => box(LIPUD, s - 0.08, s + 0.08, -0.08, 0.08)), ...[-4.2, -0.7, 2.8].flatMap((s) => [3.1, 5.3].map((r) => box(LIPUD, s - 0.06, s + 0.06, r - 0.06, r + 0.06))),
    box(VALVE, 0, 4.6, -4.4, 0), box(VALVE, 6, 6.4, 0.8, 1.2), box(VALVE, 5.2, 5.5, 0.6, 0.9), box(VALVE, 7.55, 7.65, -3.1, -0.4),                                                     // (SAPA's sign, flags, shelter, the hut with its boom)
    box([-8637.4, 14185.3, 0.7219, 0.6919], 0, 10.16, -5.08, 0), box([-8634, 14200, 0.03, 1], 0, 11.43, -13.97, 0), box([-8645.6, 14199.4, 0.03, 1], 0, 11.43, -8.89, 0),                 // (its pallets)
    box(KOOL, -48.7, -38.5, 15, 23.85), box(KOOL, -39.6, -31.5, -19.7, -18.2), box(KOOL, -37.8, -34.6, -21.1, -19.6), box(KOOL, 15.6, 16.9, 20, 24.3), box(KOOL, 19.6, 21.4, 28.6, 31.4),            // (its stairs, the ramp and the steel stair, the hall's two porches)
    box([-8483.8, 13495.4, 0.9961, -0.0886], -2.6, 2.6, -1.2, 1.15), box(KOOL, 1.3, 2.3, -34.5, -33.5), box(KOOL, -58.2, -57, 22.8, 23.9),                                          // (the bicycles' shelter, the stones on the lawns)
    ...[-1, 1].flatMap((q) => [box(VALJAK, -15.9, 15.9, q * 7.7 - 0.08, q * 7.7 + 0.08), box(VALJAK, q * 15.8 - 0.1, q * 15.8 + 0.1, -7.7, 7.7), ...[-8, 8].map((s) => box(VALJAK, s - 0.08, s + 0.08, q * 10 - 0.08, q * 10 + 0.08))]), box(PARGI15, -9.05, -3.65, 13.24, 13.36),      // (the court's boards and masts; a garden gate)
    ...SILOS.flatMap(round), box([-9343.1, 13549.9, 0.264, 0.9645], -7.4, 7.4, -6.2, 6.2), box([-9296.6, 13684.6, 0.264, 0.9645], -5.4, 5.4, -6.2, 6.2),               // (KEVILI's shed and hut)
  ]);
}
