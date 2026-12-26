// The gardens in Rõngu that Martin showed in pictures of his own (23 Dec 2026: "houses / parts of rõngu which are important to be with good detail",
// Vahe tn 8 most of all): what no laser flight or map says. Lists alone, laid in the town's own frame before its squares load: gravel drives
// (src/world/data.js), trees out and in, and a square's hedges, fences and single plants (greenfile.js hands each square over as it comes).
// The houses, the gate, the fence boards and the foundation themselves are Blender's (tools/rongu/blender/places.py).
import { surfaceStrip, surfaceArea, SURFACE } from '../data.js';
import { handGreen, CELLS } from '../tln/greenfile.js';
import { within } from '../prn/plates.js';

const PICKET = 0, BOARDS = 1, MESH = 3, PALINGS = 7, HEDGE = 9, MOWN = 5, S = 640, FROM = -800;                                                            // (kinds of tools/prn/yards.py; the palings yards.js's own)
const PHLOX = 5, DAHLIA = 7, HOSTA = 8, ASTER = 9, BORDER = 10, ROSE = 12, HYDRANGEA = 13, SHRUB = 14, FINE = 15, CONIFER = 18;     // (cells of src/world/prn/greens.js)

// the drive of Vahe tn 8, from the gate past the shed to the yard before the doors, and the yard
const DRIVE = [[-8116.6, 13763.9], [-8123.5, 13757.5], [-8130.5, 13750.3], [-8135.8, 13745], [-8138.3, 13740.6], [-8141.5, 13736.7], [-8149.4, 13729]];
const YARD = [[-8150.5, 13727.5], [-8155, 13724.3], [-8161, 13720.5], [-8163.6, 13722.2], [-8160, 13731], [-8157.4, 13733.2], [-8152.3, 13728.2]];

// lines of the laser flight that are something else, by where they begin: the foundation at the corner (Blender's), the boards by the shed
// (Blender's), posts in a lawn; a mesh that is a picket fence in life; in the centre the direction boards, the museum's ramp, a bus shelter
const WRONG = [[-8397.2, 14193.5], [-8464.9, 14252.1], [-8358.5, 14154.5], [-8132, 13712.2], [-8127.1, 13706.8], [-8130.6, 13711.5], [-8147.7, 13728.4], [-8163.6, 13713.3], [-8194.2, 13747.8], [-8029.4, 13771.4], [-8002.6, 13755.9], [-8003.8, 13754.7], [-7994.1, 13744.3],
  [-8371.34, 13587.05], [-8369.7, 13596.34], [-8387.89, 13581.88], [-8368.78, 13599.92], [-8380.04, 13571.01], [-8382.99, 13603.99], [-8374.57, 13602.2], [-8335.71, 13454.74], [-8326.61, 13464.74],       // (the ball court's boards and nets, a garden gate: Blender's and the nets below; a hedge that is lavender now)
  [-8430.9, 14202.5], [-8490.4, 14186], [-8500.1, 14190.5]];                            // (the church corner's white palings, which are below, and something on the highway)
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

// Viljandi mnt: the yellow corner house's tall white palings along the highway, wooden all the way round to the church's field
LINES.push({ kind: PALINGS, x: 0, p: [-8498, 14180, 1.45, -8490, 14186.4, 1.48, -8480.1, 14192.35, 1.5] });          // (in two: a piece belongs to the square its middle stands in)
LINES.push({ kind: PALINGS, x: 0, p: [-8480, 14192.4, 1.5, -8471, 14197.8, 1.55, -8463, 14201, 1.5, -8453, 14203, 1.46, -8440.8, 14203.4, 1.52, -8430.9, 14202.5, 1.5] });
// (the ground under it is grass from the kerb on: the map had crumbs of tarmac there, and a fence leaves out its panel over a drive)
const FENCED = [[-8498.3, 14181.8], [-8492.9, 14185.8], [-8480.5, 14194.2], [-8474.5, 14197.8], [-8466.2, 14201.4], [-8457.6, 14204], [-8448.7, 14205], [-8439.7, 14204.8], [-8427, 14202.6], [-8428, 14199.5], [-8440, 14200.6], [-8453, 14200], [-8463, 14198], [-8471, 14194.5], [-8480, 14189.3], [-8490, 14183], [-8498, 14176.5]];
// fruit trees' and lilacs' tops over them, and the wild bushes between the pharmacy and the park's old road
PLANTS.push(...[[-8468.5, 14195.5, 2.6], [-8473.5, 14192.5, 2.9], [-8478.5, 14189, 2.4], [-8484, 14186.5, 2.7], [-8489.5, 14182.5, 2.2], [-8463.5, 14198.5, 2.2], [-8474.4, 14225.2, 2.7], [-8476.4, 14227.6, 2.9], [-8478.7, 14229.9, 2.6], [-8480.6, 14233, 2.8]].map(([x, z, h]) => [SHRUB, x, z, h * 1.2, h, 0, 0]));
// the volunteer fire station's yard of gravel before its doors, on out to the highway (s along its street front, r out from it), and no beds where it stands
const fire = (s, r) => [-8550.7 - 0.7976 * s + 0.6032 * r, 14173.4 - 0.6032 * s - 0.7976 * r];
const APRON = [fire(20.8, 0), fire(20.4, 2.6), fire(9, 3.8), fire(0.5, 4.6), fire(-5.5, 3.2), fire(-9.5, 0.4), fire(-14.6, 1.6), fire(-15.4, 10.4), fire(-23.4, 10.4), fire(-24.6, 0), fire(-21, -9), fire(-15.5, -21), fire(-13, -33.5), fire(-3, -35), fire(0, -32), fire(0, 0)];
const STATION = [fire(-26, 12), fire(24, 6), fire(24, -36), fire(-24, -36)];

// trees that are a power line's wires in the laser flight, and a broadleaf that is a spruce in life
const WIRES = [
  [-8319, 13485], [-8315.5, 13490], [-8312, 13494], [-8309.4, 13497], [-8307.5, 13499.5], [-8303, 13505], [-8299, 13509.6], [-8294.4, 13515], [-8292, 13517.6], [-8290, 13520.6], [-8273.7, 13540.8],
  [-8271.5, 13542.8], [-8269, 13545.7], [-8267, 13548.2], [-8263.5, 13552.2], [-8292, 13578.5], [-8294.5, 13580], [-8300, 13584], [-8304.5, 13587.7], [-8308, 13590], [-8313, 13594], [-8270, 13556.8], [-8270.6, 13559.6],
  [-8279, 13566], [-8209, 13707.5], [-8181, 13734],
];

// the nets over the ball court's boards (s along it to the south, r to the west)
const court = (s, r) => [-8379.2 + 0.1903 * s - 0.9817 * r, 13587.1 + 0.9817 * s + 0.1903 * r];
for (const l of [[[-15.9, 7.78], [15.9, 7.78]], [[-15.9, -7.78], [15.9, -7.78]], ...[-15.9, 15.9].flatMap((s) => [[[s, -7.78], [s, -3.4]], [[s, 3.4], [s, 7.78]]])]) LINES.push({ kind: MESH, x: 2, sure: true, p: l.flatMap(([s, r]) => [...court(s, r), 3]) });
// Pargi tn 15 (s along its street front, r out to the street): netting and its gate, the clipped hedge to the lane behind, flowers under the wall, lavender along the fence
const home = (s, r) => [-8324.5 + 0.653 * s - 0.757 * r, 13447.5 + 0.757 * s + 0.653 * r];
for (const l of [[[-13.5, 13.25], [-9.05, 13.3]], [[-3.65, 13.3], [7.6, 13.3]], [[9, 13.3], [11.6, 13]]]) LINES.push({ kind: MESH, x: 0, p: l.flatMap(([s, r]) => [...home(s, r), 1.12]) });
LINES.push({ kind: HEDGE, x: 70, cell: FINE, p: [-8346.6, 13437.7, 1.5, -8339, 13435.3, 1.55, -8330, 13432.3, 1.55, -8320, 13429.2, 1.55, -8311.5, 13426.3, 1.5] });
for (let i = 0; i < 9; i++) PLANTS.push([[ROSE, HOSTA, ROSE, PHLOX, ASTER][i % 5], ...home(0.5 + i * 0.7, 6.55 + (i % 2) * 0.35), 0.85, 0.7 + 0.25 * ((i * 0.618) % 1), 0, [0xb8455c, white, rose][i % 3]]);
for (const s of [0.4, 2.7, 3.7, 4.7, 5.9]) PLANTS.push([SHRUB, ...home(s, 5.85), 0.95, 1.5 + 0.5 * ((s * 0.7) % 1), 0, 0]);
for (let i = 0; i < 17; i++) PLANTS.push(i % 6 === 1 ? [FINE, ...home(-2.6 + i * 0.62, 12.55), 0.6, 0.5, 0, 0] : [ASTER, ...home(-2.6 + i * 0.62, 12.5 + (i % 2) * 0.25), 0.85, 0.62, 0, violet]);
[[ROSE, 0xb8455c], [PHLOX, rose], [HOSTA, white], [DAHLIA, wine], [ROSE, rose], [BORDER, yellow]].forEach(([cell, f], i) => PLANTS.push([cell, ...home(5 + 1.05 * Math.cos(i * 1.05), 9.55 + 0.5 * Math.sin(i * 1.05)), 0.9, 0.7, 0, f]));
// before the school's long front, by the pole on its lawn, by the substation
PLANTS.push([CONIFER, -8457.6, 13474.6, 2.2, 1.15, 0, 0], [CONIFER, -8455.9, 13474.2, 2, 1, 0, 0], [SHRUB, -8500.4, 13450.4, 1.9, 1.9, 0, 0], [SHRUB, -8376.4, 13434.8, 3.6, 2.9, 0, 0], [SHRUB, -8371.9, 13438, 1.3, 1.5, 0, 0]);
// (the steel stair, two lamps and a stone, which the laser flight took for trees)
const NOTREE = [[-8475.2, 13433.2], [-8437.8, 13412.8], [-8437.2, 13414.8], [-8383.2, 13487.2]];

export function ronguGardens(world) {
  surfaceStrip(DRIVE, 1.15, SURFACE.GRAVEL);
  surfaceArea(YARD, SURFACE.GRAVEL);
  surfaceArea([[-8431.4, 13530.4], [-8419.2, 13529], [-8416.4, 13546.4], [-8428.8, 13548.6]], SURFACE.GRAVEL);                              // (the sand court by the running track)
  world.vectors.roads.push({ name: '', type: 'Muu tee', w: 2.5, s: 2, pts: DRIVE });
  surfaceArea(VERGE, SURFACE.GRASS); surfaceArea(FENCED, SURFACE.GRASS); surfaceArea(APRON, SURFACE.GRAVEL);
  world.vectors.overPaint = [...(world.vectors.overPaint || []), { cover: 'rgb(0,0,138)', outer: YARD }, { cover: '#000', outer: VERGE }, { cover: 'rgb(0,0,138)', outer: APRON }];       // (gravel in the ground's picture as well)
  world.addClearing({ x0: -8322, z0: 13480, x1: -8175, z1: 13740, test: (x, z) => WIRES.some(([a, b]) => (x - a) * (x - a) + (z - b) * (z - b) < 1.7) });
  world.addClearing({ x0: -8480, z0: 13408, x1: -8380, z1: 13492, test: (x, z) => NOTREE.some(([a, b]) => (x - a) * (x - a) + (z - b) * (z - b) < 0.8) });
  world.addTrees([[-8209, 13707.5, 15, 5.2, 1], [-8181, 13734, 16, 5, 1]]);
  handGreen((G, s) => {
    const mine = (x, z) => x >= s.x0 && x < s.x0 + S && z >= s.z0 && z < s.z0 + S, at = (l, list) => list.some(([x, z]) => Math.abs(l.p[0] - x) < 0.3 && Math.abs(l.p[1] - z) < 0.3);
    if ((s.z0 !== FROM + 23 * S && s.z0 !== FROM + 22 * S) || (s.x0 !== FROM - 12 * S && s.x0 !== FROM - 13 * S)) return;
    G.lines = G.lines.filter((l) => !at(l, WRONG));
    if (G.v && s.x0 === FROM - 13 * S && s.z0 === FROM + 23 * S) for (let j = 58; j < 76; j++) for (let i = 128; i < 160; i++) if (within(STATION, s.x0 + i * 4 + 2, s.z0 + j * 4 + 2)) G.v[j * CELLS + i] = 0;
    if (G.v && s.z0 === FROM + 23 * S && s.x0 === FROM - 12 * S) for (let j = 72; j < 90; j++) for (let i = 0; i < 24; i++) if (within(LAWN, s.x0 + i * 4 + 2, s.z0 + j * 4 + 2)) G.v[j * CELLS + i] = MOWN;
    for (const l of G.lines) if (at(l, SPRUCE)) l.cell = CONIFER;
    for (const l of LINES) if (mine(l.p[0], l.p[1])) G.lines.push({ ...l, p: Float32Array.from(l.p) });
    G.plants = [...(G.plants || []), ...PLANTS.filter((p) => mine(p[1], p[2]))];
  });
}
