// The gardens in Rõngu that Martin showed in pictures of his own (23 Dec 2026: "houses / parts of rõngu which are important to be with good detail",
// Vahe tn 8 most of all): what no laser flight or map says. Lists alone, laid in the town's own frame before its squares load: gravel drives
// (src/world/data.js), trees out and in, and a square's hedges, fences and single plants (greenfile.js hands each square over as it comes).
// The houses, the gate, the fence boards and the foundation themselves are Blender's (tools/rongu/blender/places.py).
import { surfaceStrip, surfaceArea, SURFACE } from '../data.js';
import { handGreen, CELLS } from '../tln/greenfile.js';
import { within } from '../prn/plates.js';

const PICKET = 0, BOARDS = 1, HEDGE = 9, MOWN = 5, S = 640, FROM = -800;                                                            // (kinds of tools/prn/yards.py)
const PHLOX = 5, DAHLIA = 7, HOSTA = 8, ASTER = 9, BORDER = 10, ROSE = 12, HYDRANGEA = 13, SHRUB = 14, FINE = 15, CONIFER = 18;     // (cells of src/world/prn/greens.js)

// the drive of Vahe tn 8, from the gate past the shed to the yard before the doors, and the yard
const DRIVE = [[-8116.6, 13763.9], [-8123.5, 13757.5], [-8130.5, 13750.3], [-8135.8, 13745], [-8138.3, 13740.6], [-8141.5, 13736.7], [-8149.4, 13729]];
const YARD = [[-8150.5, 13727.5], [-8155, 13724.3], [-8161, 13720.5], [-8163.6, 13722.2], [-8160, 13731], [-8157.4, 13733.2], [-8152.3, 13728.2]];

// lines of the laser flight that are something else, by where they begin: the foundation at the corner (Blender's), the boards by the shed
// (Blender's), posts in a lawn; a mesh that is a picket fence in life; in the centre the direction boards, the museum's ramp, a bus shelter
const WRONG = [[-8397.2, 14193.5], [-8464.9, 14252.1], [-8358.5, 14154.5], [-8132, 13712.2], [-8127.1, 13706.8], [-8130.6, 13711.5], [-8147.7, 13728.4], [-8163.6, 13713.3], [-8194.2, 13747.8], [-8029.4, 13771.4], [-8002.6, 13755.9], [-8003.8, 13754.7], [-7994.1, 13744.3]];
// and those it lacks: kind, colour or half the width in cm, points x, z, height; a hedge may say what it is of
const LINES = [
  { kind: HEDGE, x: 40, cell: FINE, p: [-8114.6, 13762.3, 1.6, -8121.9, 13755.9, 1.7, -8128.9, 13748.8, 1.7, -8133.3, 13742.9, 1.6, -8134.9, 13741, 1.45] },                      // (beside the drive, to the field)
  { kind: HEDGE, x: 44, p: [-8238.5, 13572.5, 1.2, -8225, 13586, 1.4, -8213, 13599, 1.4] },                                                                                       // (the old timber house's, on along Pargi tn)
  { kind: PICKET, x: 0, p: [-8035, 13766, 1.3, -8024, 13778, 1.3] },
  { kind: BOARDS, x: 4, p: [-8020, 13780, 1.5, -8016.5, 13777, 1.5, -8008.5, 13766, 1.5, -8003.5, 13757, 1.5, -7996, 13746, 1.5, -7990, 13738, 1.5] },                             // (Tartu mnt's corner: red-brown planks)
  { kind: HEDGE, x: 60, cell: FINE, p: [-8005, 13764.6, 2.9, -8001.8, 13757.8, 3, -7994.3, 13746.8, 3, -7988.4, 13738.6, 2.9] },                                                   // (and a clipped hedge twice a man's height behind them)
];
// the thick hedge of spruces along Vahe tn (the flight has it as six rows)
const SPRUCE = [[-8135.3, 13778.9], [-8138.2, 13781.5], [-8133.5, 13775.1], [-8143.2, 13783.1], [-8135.9, 13776.5], [-8141.4, 13784.4]];

// single plants: cell, x, z, wide, high, how far over the ground, its flowers' colour
const PLANTS = [];
const rose = 0xd98aa6, white = 0xe9e4da, wine = 0x8e3355, violet = 0x8b6bb8, yellow = 0xdfc056;
// (rows of young thujas round the mown field, a metre apart)
const thujas = (pts, h) => {
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], n = Math.round(Math.hypot(bx - ax, bz - az));
    for (let k = 0; k < n; k++) PLANTS.push([CONIFER, ax + (bx - ax) * k / n, az + (bz - az) * k / n, 0.42, h * (0.86 + 0.28 * ((k * 0.618) % 1)), 0, 0]);
  }
};
thujas([[-8130.5, 13686], [-8110.5, 13707], [-8090.5, 13728]], 0.6);
thujas([[-8090.5, 13728], [-8089.6, 13734], [-8092.5, 13741], [-8104, 13749.8], [-8114.2, 13757.6]], 0.6);
// before the south wall of the house: a spruce cut in clouds (its stems are Blender's), a clipped thuja, a border up to the door
export const CLOUDS = [[-0.75, 0.1, 0.95, 0.78], [0.62, 0.35, 0.8, 0.72], [-0.2, -0.55, 1.18, 0.8], [0.35, -0.15, 1.5, 0.74], [-0.4, 0.45, 1.42, 0.66], [0.02, 0.05, 1.86, 0.6]];              // (x, z, height, width of each; tools/rongu/blender/places.py has the same)
for (const [x, z, y, w] of CLOUDS) PLANTS.push([CONIFER, -8169.85 + x, 13735.6 + z, w, w * 0.72, y - w * 0.36, 0]);
PLANTS.push([CONIFER, -8170.3, 13744.9, 1.1, 1.5, 0, 0], [HYDRANGEA, -8166.6, 13733.7, 1, 0.9, 0, white], [ROSE, -8172.6, 13736.7, 0.8, 0.8, 0, rose]);
const BED = [[PHLOX, rose], [HOSTA, white], [ASTER, violet], [BORDER, white], [DAHLIA, wine], [HOSTA, white], [BORDER, rose], [PHLOX, white], [ASTER, rose], [BORDER, yellow]];
BED.forEach(([cell, f], i) => PLANTS.push([cell, -8171.9 + i * 0.62, 13737.5 - i * 0.33 + (i % 2) * 0.35, 0.8, 0.62, 0, f]));
// lilacs by the substation, where the wires over them read as trees, and the wild shrubs on the timber house's side of Pargi tn
PLANTS.push(...[[-8270, 13556.8, 3.4], [-8270.6, 13559.6, 3.8], [-8272.4, 13561.8, 3.2], [-8275.6, 13564, 3.5], [-8279, 13566, 3], [-8239.5, 13553, 2.6], [-8236, 13560, 2.7]].map(([x, z, h]) => [SHRUB, x, z, h * 1.25, h, 0, 0]));

// the timber guesthouse at Tartu mnt 1: its hedge towards the highway, junipers and red barberries before the windows on the right (a: along the front, r: out from it)
const guest = (a, r) => [-8293.9 - 0.674 * a - 0.738 * r, 14106.6 + 0.738 * a - 0.674 * r];
const VERGE = [guest(-7, 0.1), guest(-7, 1.5), guest(-1.5, 2.2), guest(21, 2.2), guest(21, 0.1)];                       // (the grass between the wall and the highway, tarmac in the national map)
LINES.push({ kind: HEDGE, x: 44, cell: SHRUB, sure: true, p: [...guest(-1.6, 1.25), 2.5, ...guest(1.8, 1.25), 2.6, ...guest(5, 1.2), 2.65, ...guest(7.7, 1.1), 2.5] });
[[11.7, 0.75, 'c'], [12.9, 0.8, 'w'], [13.8, 1.1, 'c'], [14.7, 0.8, 'c'], [15.4, 1.25, 'C'], [16.2, 0.85, 'w'], [17, 0.8, 'g'], [17.8, 0.75, 'w'], [18.6, 0.8, 'c'], [19.4, 0.75, 'w'], [20.1, 0.9, 'c'], [12.3, 0.6, 'g'], [15, 0.65, 'w'], [17.4, 0.6, 'c']].forEach(([a, h, k], i) => {
  const [x, z] = guest(a, 1.1 + (i % 3) * 0.3); PLANTS.push(k === 'w' ? [ROSE, x, z, 1.25, h, 0, 0x9c3a3f] : [k === 'g' ? SHRUB : CONIFER, x, z, k === 'C' ? 1.5 : 1.35, h, 0, 0]);
});

// the clipped hedges between the pavement and the highway before Valga mnt 1, on both sides of the crossing
LINES.push({ kind: HEDGE, x: 48, cell: FINE, sure: true, p: [-8417.9, 14279.9, 1.15, -8412.6, 14279.8, 1.2, -8411.4, 14281.2, 1.2, -8411.3, 14287, 1.15, -8411.3, 14294.2, 1.2] });
LINES.push({ kind: HEDGE, x: 44, cell: FINE, sure: true, p: [-8411.1, 14296.9, 1.1, -8411, 14305, 1.15, -8410.8, 14313.6, 1.1] });

// the park round the monument: mown grass, and beside its path a row of white roses and one of rust-red barberries on each side (inner and outer edge)
const LAWN = [[-8472, 14226], [-8456, 14213.5], [-8436, 14213], [-8412, 14216], [-8402, 14218], [-8400, 14227], [-8403, 14240], [-8407, 14262], [-8408, 14277], [-8425, 14278], [-8442, 14264], [-8464, 14243]];
for (const [ax, az, bx, bz, ox, oz] of [[-8424.6, 14237.1, -8413.9, 14220.2, -1, -0.6], [-8419.8, 14237.1, -8409.3, 14221.7, 1, 0.65]]) {
  const n = Math.round(Math.hypot(bx - ax, bz - az) / 0.62);
  for (let i = 0; i <= n; i++) {
    const t = i / n, j = (i * 0.618) % 1, x = ax + (bx - ax) * t, z = az + (bz - az) * t;
    PLANTS.push([ROSE, x + ox * 0.35, z + oz * 0.35, 1.05, 0.72 + 0.16 * j, 0, white], [SHRUB, x + ox * 1.2, z + oz * 1.2, 1.1, 0.8 + 0.2 * (1 - j), 0, 0]);
  }
}

// trees that are a power line's wires in the laser flight, and a broadleaf that is a spruce in life
const WIRES = [
  [-8319, 13485], [-8315.5, 13490], [-8312, 13494], [-8309.4, 13497], [-8307.5, 13499.5], [-8303, 13505], [-8299, 13509.6], [-8294.4, 13515], [-8292, 13517.6], [-8290, 13520.6], [-8273.7, 13540.8],
  [-8271.5, 13542.8], [-8269, 13545.7], [-8267, 13548.2], [-8263.5, 13552.2], [-8292, 13578.5], [-8294.5, 13580], [-8300, 13584], [-8304.5, 13587.7], [-8308, 13590], [-8313, 13594], [-8270, 13556.8], [-8270.6, 13559.6],
  [-8279, 13566], [-8209, 13707.5], [-8181, 13734],
];

export function ronguGardens(world) {
  surfaceStrip(DRIVE, 1.15, SURFACE.GRAVEL);
  surfaceArea(YARD, SURFACE.GRAVEL);
  world.vectors.roads.push({ name: '', type: 'Muu tee', w: 2.5, s: 2, pts: DRIVE });
  surfaceArea(VERGE, SURFACE.GRASS);
  world.vectors.overPaint = [...(world.vectors.overPaint || []), { cover: 'rgb(0,0,138)', outer: YARD }, { cover: '#000', outer: VERGE }];       // (gravel in the ground's picture as well)
  world.addClearing({ x0: -8322, z0: 13480, x1: -8175, z1: 13740, test: (x, z) => WIRES.some(([a, b]) => (x - a) * (x - a) + (z - b) * (z - b) < 1.7) });
  world.addTrees([[-8209, 13707.5, 15, 5.2, 1], [-8181, 13734, 16, 5, 1]]);
  handGreen((G, s) => {
    const mine = (x, z) => x >= s.x0 && x < s.x0 + S && z >= s.z0 && z < s.z0 + S, at = (l, list) => list.some(([x, z]) => Math.abs(l.p[0] - x) < 0.3 && Math.abs(l.p[1] - z) < 0.3);
    if (s.x0 !== FROM - 12 * S || s.z0 < FROM + 22 * S || s.z0 > FROM + 23 * S) return;
    G.lines = G.lines.filter((l) => !at(l, WRONG));
    if (G.v && s.z0 === FROM + 23 * S) for (let j = 72; j < 90; j++) for (let i = 0; i < 24; i++) if (within(LAWN, s.x0 + i * 4 + 2, s.z0 + j * 4 + 2)) G.v[j * CELLS + i] = MOWN;
    for (const l of G.lines) if (at(l, SPRUCE)) l.cell = CONIFER;
    for (const l of LINES) if (mine(l.p[0], l.p[1])) G.lines.push({ ...l, p: Float32Array.from(l.p) });
    G.plants = PLANTS.filter((p) => mine(p[1], p[2]));
  });
}
