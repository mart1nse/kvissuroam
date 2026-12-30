// Where everything of the Helsinki Thunder street circuit stands (src/world/hel/thunder.js draws it, tools/hel/thunder/README.md has how
// it was read): lists by the lap's stations, one every 2 m (src/race/thunder.json), side 1 the driver's left and the circuit's outer
// side, -1 the right. Looked up in Martin's recording of the 1997 race and the city's air photo of that year. No three.js here: the
// tests read it too.
import LAP from '../../race/thunder.json';
import SHAPE from './thunder-shape.json';
import { snagsAlong } from '../../cars/snag.js';

export const P = LAP.pts, N = P.length, BAY = 2.4;            // (BAY: a slab of the wall)
export const HEIGHTS = SHAPE.y;
const THICK = 0.32, TYRES = 0.74;                             // m: the wall, and a row of tyres before it

// ---- the wall's gaps, [side, from, to]: the streets of today that cross the course stay open to the city's traffic (the lap's own rules
// keep a hot lap inside: src/race/thunderlimits.js). At each one the wall that begins again is turned away from the cars.
export const GAPS = [
  [1, 122, 127], [1, 228, 233], [1, 319, 324.5], [1, 411, 416.5], [1, 545.5, 551], [1, 637, 644], [1, 753.5, 759], [1, 787, 793.5], [1, 905, 910.5], [1, 1026, 1031.5], [1, 1098, 1103.5], [1, 1295, 1316], [1, 1501, 1506],
  [-1, 101, 106.5], [-1, 428, 433], [-1, 633, 640.5], [-1, 750, 755.5], [-1, 1085, 1091], [-1, 1297, 1317],
];
// ---- how much of a car's speed the walls and the tyres take while it leans on them (src/cars/physics.js wallScrub). Martin, 26 Dec 2026: "review scenarios of
// riding the walls fro quicker corner speed": with none, a car steered round a bend by the wall on its outside, hardly braking, was 1.5 to 2 s a bend quicker
// than one on the road; with this much no such way was found in any bend (tools/thunder-limits-test.mjs), and a light touch, 3 degrees at 140 km/h, costs some 10 km/h
// It was 0.7 until 30 Dec 2026 (he: "reduce the potential cheating places stickyness by quite a lot, but try to solve it by spinning the car"): the walls hold a car a third as
// much now, and blocks that stand 10 cm out of them throw whoever rides one round (wallSnags below, src/cars/snag.js)
export const SCRUB = 0.2;
// and that much only along the outside of the turns, [side, from, to], from some 20 m before one to some 35 m past it, where a car is carried out to the wall
// (he, the same evening: "reduce the stickyness of the walls in helsinki thunder in the places it will not gain much time. leave the stickyness to to the outer
// edges of turns"). Everywhere else, two thirds of the walls, a touch costs hardly more than at any other wall.
export const SCRUB_LIGHT = 0.1;
export const OUTER = [
  [-1, 75, 122], [1, 98, 146], [1, 178, 252], [-1, 275, 323], [1, 300, 343], [1, 350, 439], [1, 446, 493], [-1, 470, 522], [-1, 724, 767], [1, 770, 819], [-1, 827, 882], [1, 875, 922], [-1, 923, 958],
  [1, 940, 972], [-1, 953, 990], [1, 993, 1045], [1, 1089, 1150], [-1, 1154, 1205], [1, 1202, 1249], [-1, 1254, 1307], [1, 1341, 1406], [-1, 1420, 1475], [1, 1459, 1505], [-1, 1486, 1526],
];
export const scrubAt = (side, st) => (OUTER.some(([s, a, b]) => s === side && st >= a && st <= b) ? SCRUB : SCRUB_LIGHT);
// ---- rows of tyres before the wall, [side, from, to, model]: at the ends of the straights and on the bends' outer sides; `in`: no
// room behind (a house, a pillar), the row stands on the course
export const TYRE_ROWS = [
  [-1, 88, 98, 'tyres'], [1, 108, 119, 'tyres'], [1, 198, 224, 'tyres'], [-1, 206, 219, 'tyresb'], [-1, 291, 303, 'tyres'], [1, 306, 317, 'tyres'], [1, 404, 410, 'tyres'],
  [1, 463, 474, 'tyres'], [-1, 486, 492, 'tyresb'], [-1, 741, 749, 'tyres'], [1, 795.5, 818, 'tyresb'], [1, 824, 838, 'tyresb'], [-1, 842, 856, 'tyres'], [1, 884, 900, 'tyres'], [-1, 929, 945, 'tyresb'], [1, 946, 959, 'tyres'],
  [1, 1003, 1021, 'tyres'], [1, 1106, 1122, 'tyres'], [-1, 1172, 1177, 'tyres'], [1, 1216, 1230, 'tyres'], [-1, 1274, 1288, 'tyres'], [1, 1356, 1372, 'tyres'], [-1, 1444, 1470, 'tyresb'], [1, 1482, 1494, 'tyres'],
];
// ---- what stands on or behind the wall, [side, from, to, model]
export const BEHIND = [
  [1, -28, 92, 'fence'], [-1, 3, 70, 'hoard'], [1, 128, 196, 'fence'], [1, 196, 227, 'fence'], [1, 234, 262, 'fence'], [-1, 474, 481, 'planks'], [-1, 492, 503, 'fence'], [1, 476, 490, 'fence'],
  [1, 552, 584, 'fence'], [1, 706, 745, 'fence'], [-1, 700, 740, 'fence'], [1, 864, 884, 'fence'], [-1, 858, 886, 'fence'], [-1, 900, 928, 'fence'], [1, 1032, 1036, 'fence'], [1, 1104, 1140, 'fence'], [-1, 1122, 1168, 'fence'], [1, 1186, 1216, 'fence'],
  [-1, 1222, 1250, 'fence'], [1, 1232, 1282, 'fence'], [-1, 1288, 1296, 'fence'], [1, 1316, 1322, 'fence'], [1, 1398, 1444, 'fence'], [1, 1446, 1481, 'fence'],
];
// ---- boards, [model, side, station]: w... screwed on the wall, h... hung on the fence behind it
// (every other Anderson's board of a side has its name in teal, the rest in black: Martin, 25 Dec 2026, "try a few also with neon green lettering?
// every other", then "try more teal instead of green". A model's teal twin has a G at its end; those on the wall, on the fence and on legs of their own take turns each among themselves, so at
// the last corner, where a row on the fence stands over one on the wall, a teal one is over a black one)
const inTurn = (list) => {
  const n = {};
  for (const [b, i] of list.map((b, i) => [b, i]).filter(([b]) => /anders$|small$/.test(b[0])).sort((p, q) => p[0][2] - q[0][2])) {
    const k = b[0][0] + b[1];
    n[k] = (n[k] || 0) + 1;
    if (n[k] % 2 === 0) list[i] = [`${b[0]}G`, ...b.slice(1)];
  }
  return list;
};
const row = (model, side, from, to, step) => Array.from({ length: Math.round((to - from) / step) + 1 }, (_, i) => [model, side, from + i * step]);
export const BOARDS = inTurn([
  // (WARSTEINER stood on the real ones: the Anderson's now, Martin, 24 Dec 2026)
  // the last corner: theirs twice over
  ...row('handers', -1, 1487.5, 1497.5, 3.3), ...row('wanders', -1, 1485.4, 1495.96, 2.64),
  // T1 and the run to the hairpin
  ['wd2', 1, 88.4], ['wd2', 1, 90.4], ['wanders', 1, 84.4], ['werics', 1, 78], ...row('wsmall', -1, 118, 126, 1.6),
  ...row('werics', 1, 238, 262, 3.9), ['herics', 1, 246],
  // Soernaisten rantatie: PARTEK six times, then the big D2 over the planks
  ...row('wpartek', -1, 467.2, 480.2, 2.6), ['hd2', -1, 478.2], ['wd2', 1, 497], ['wd2', 1, 499], ['werics', 1, 508], ['wanders', 1, 516], ...row('wsmall', 1, 566, 574, 1.6),
  ['wanders', -1, 566], ['wanders', -1, 570], ['wd2', -1, 596], ['wd2', -1, 598], ['wd2', -1, 600], ['werics', 1, 664], ['wanders', 1, 690], ['wanders', 1, 693], ['wpartek', 1, 716], ['wpartek', 1, 718], ['wpartek', 1, 720], ['hd2row', -1, 722], ['hd2row', -1, 725],
  // Lautatarhankatu and Tukkutorinkuja, the chicane
  ['wd2', 1, 820], ['wd2', 1, 822], ['werics', -1, 822], ['wanders', 1, 866], ['wanders', 1, 869], ['hd2row', 1, 874], ['hd2row', 1, 877], ['wd2', -1, 906], ['wd2', -1, 908], ['wd2', -1, 910], ['wsmall', 1, 918], ['wsmall', 1, 920],
  ['wd2', 1, 966], ['wd2', 1, 968], ['wd2', 1, 970], ['wd2', 1, 972], ['wd2', 1, 974], ['werics', -1, 984], ['wanders', -1, 990],
  // Vanha talvitie and the gasworks
  ['wpartek', 1, 1034], ['wanders', -1, 1080], ['werics', 1, 1128], ['hd2row', -1, 1128], ['hd2row', -1, 1132], ...row('wd2', -1, 1179, 1187, 2), ['wanders', -1, 1190.4], ['wanders', 1, 1186], ['handers', 1, 1192], ['wd2', 1, 1210], ['wd2', 1, 1212],
  ['wanders', -1, 1240], ['wd2', -1, 1262], ['wd2', -1, 1264], ['wpartek', 1, 1258], ['wpartek', 1, 1260], ['handers', 1, 1268], ['werics', 1, 1292],
  // Parrukatu and back along the shore
  ['wanders', -1, 1336], ['wd2', 1, 1340], ['wd2', 1, 1342], ['werics', 1, 1386], ['wsmall', -1, 1400], ['wsmall', -1, 1402], ['wsmall', -1, 1404], ['wanders', 1, 1412], ['wanders', 1, 1415], ['handers', 1, 1452], ['wanders', 1, 1460], ['wd2', 1, 1464], ['wd2', 1, 1466], ['wd2', 1, 1468], ['herics', 1, 1476],
  ['wanders', 1, 1510], ['wanders', 1, 1513], ['werics', 1, 1520], ['wd2', 1, 8], ['wd2', 1, 10], ['wd2', 1, 12], ['wanders', 1, 30], ['werics', 1, 52],
]);
// ---- cloths hung on the railing of the city's own footbridge over stations 112 to 117 (its south-west side: read by who comes back from the hairpin),
// [model, x, z, yaw, the height it is put at: the measured deck less 0.3 m, less where the cloth begins on the race's own bridges (5.15 m)]
export const CLOTHS = [['bd2', 946.2, 8579.93, 2.433, 2.92], ['berics', 940.17, 8574.76, 2.434, 3.1], ['bd2', 934.13, 8569.59, 2.434, 3.36], ['berics', 928.09, 8564.42, 2.433, 3.46]];
// ---- the race's own footbridges, [name's model, station, the stairs' way on the left and on the right (1 with the wall's own way, -1 against)]
export const BRIDGES = [['banders', 658, 1, 1], ['berics', 1462, 1, 1], ['bandersG', 1289, -1, 1], ['bd2', 445, 1, 1]];
// ---- stands, [side, station of its middle, bays, m behind the wall]
export const STANDS = [[-1, 34, 20, 3.6], [1, 1161, 5, 3.0], [1, 1191, 3, 3.0], [-1, 1260, 4, 3.0], [1, 1283, 3, 3.0], [1, 516, 9, 4.0]];
// ---- standing alone, [model, side, station, m behind the edge, turned (0: its face to the track, along +v away), colour or none]
export const THINGS = inTurn([
  ['sanders', -1, 213, 5.6, 0], ['sd2', -1, 152, 2.4, 0], ['sd2', -1, 166, 2.4, 0], ['spartek', -1, 180, 2.2, 0], ['sanders', 1, 1454, 3.4, 0], ['sd2', 1, 1462, 3.2, 0], ['sd2', 1, 1466, 3.2, 0], ['sanders', -1, 726, 4, 0], ['gd2', -1, 966, 3.2, 0],
  ['vision', -1, 83, 4.2, 0.35], ['lampboard', -1, 1501, 1.6, 0], ['startlights', 1, 8, 0.9, 0],
  ['tentblue', 1, 20, 7, 0.2], ['tentyellow', 1, 24, 7.2, 0], ['tentblue', 1, 28, 7, 0.1], ['tentwhite', 1, 12, 7.4, 0], ['tentlong', 1, 6, 7.6, 0], ['tentred', 1, 72, 7.2, 0], ['tentwhite', 1, 78, 7.2, 0.3],
  ['tentred', -1, 338, 7, 0], ['tentyellow', -1, 345, 7.4, 0.2], ['bottle', -1, 331, 6.4, 0], ['tentwhite', -1, 352, 7, 0], ['tentlong', -1, 360, 7.4, 0], ['tentblue', -1, 384, 6, 0], ['tentwhite', -1, 390, 6, 0.4], ['cart', -1, 334.5, 6, 0.4], ['cart', 1, 16, 5.6, 0],
  ['lorrya', -1, 349, 16, 1.5708], ['lorryb', -1, 353, 16, 1.5708], ['lorryc', -1, 357, 16, 1.5708], ['lorrya', -1, 431, 14, 1.4], ['lorryb', -1, 451, 5.6, 0.04],
  ['tentwhite', 1, 1238, 8, 0], ['tentwhite', 1, 1242, 8, 0], ['lorryc', 1, 1250, 14.5, 0.1], ['crane', 1, 784, 13, 2.2],
]);
// long white tents, [side, from, to, m behind the edge to their middle]
export const MARQUEES = [[1, 32, 68, 19], [1, 1408, 1428, 9.5]];
// the lattice gantry over Soernaisten rantatie, its long banner
export const GANTRY = { at: 706, name: 'sposeidon' };
// ---- painted on the road, as the 1997 recording and the city's air photo of that spring have it. A share is across the course: 0 the
// driver's left wall, 1 the right one.
// zebras, [station, from share, to share, m long, a second row of short dashes behind it]
export const ZEBRAS = [[196, 0.42, 1, 3, 1], [408, 0, 1, 3], [558, 0, 1, 3], [794.3, 0, 1, 3.6], [906, 0, 1, 3, 1], [946, 0, 1, 4.2], [985, 0, 1, 2.4]];
// lines along the course, [from, to, share, kind]: `lane` a dash of 3 m and 6 of air, `short` 1 m and 3, `line` whole, `red` the seam of the old lane
export const LANES = [
  [1500, 1586, 0.345, 'lane'], [1500, 1586, 0.655, 'short'], [1500, 1584, 0.675, 'red'], [60, 108, 0.345, 'lane'], [60, 108, 0.655, 'lane'],
  [122, 190, 0.36, 'lane'], [122, 190, 0.64, 'lane'], [225, 290, 0.33, 'lane'], [225, 296, 0.6, 'lane'], [340, 404, 0.5, 'lane'], [412, 462, 0.5, 'lane'], [500, 556, 0.36, 'lane'], [500, 556, 0.64, 'lane'],
  [562, 640, 0.36, 'lane'], [562, 640, 0.64, 'lane'], [660, 740, 0.4, 'lane'], [660, 740, 0.7, 'lane'], [748, 790, 0.5, 'lane'], [748, 790, 0.94, 'line'], [866, 902, 0.5, 'lane'], [1030, 1096, 0.5, 'lane'],
  [1124, 1212, 0.36, 'lane'], [1124, 1212, 0.66, 'lane'], [1236, 1292, 0.5, 'lane'], [1320, 1354, 0.5, 'lane'], [1376, 1440, 0.05, 'line'], [1376, 1440, 0.95, 'line'], [1376, 1440, 0.5, 'lane'], [1440, 1482, 0.52, 'yellow'],
];
// thin lines across, [station, from share, to share, m wide]
export const ACROSS = [[1511, 0, 1, 0.1], [1540, 0, 1, 0.1], [14, 0, 1, 0.1], [36, 0, 0.6, 0.1], [294, 0.5, 1, 0.4], [790, 0.5, 1, 0.4], [902, 0.5, 1, 0.4]];
// arrows in the lanes, [station, share, 0 straight on, 1 to the left, -1 to the right]
export const ARROWS = [[136, 0.18, 1], [160, 0.18, 1], [172, 0.82, 0], [262, 0.2, 0], [276, 0.8, -1], [520, 0.18, 0], [532, 0.82, 0], [676, 0.2, 0], [716, 0.55, 0], [730, 0.55, 0], [762, 0.25, 1], [776, 0.25, 1], [768, 0.74, 0], [780, 0.74, 0], [1146, 0.2, 0], [1192, 0.2, 0]];
// the street that left the course at the metro, 1997's escape road (its gap at 1, 787): the zebra over its mouth, from and to, and the double
// yellow line up its middle [x, z]
export const ESCAPE = { zebra: [[1472.4, 7823.4], [1482.6, 7830.6]], line: [[1479.6, 7822.6], [1500.5, 7789]], cones: [[1474.6, 7819.4], [1484.6, 7824.6]] };
// The tarmac's own age and colour along the lap, as street photographs of 2023 to 2026 have it: [from, to, share, share, brightness, warmth, blue], laid in this
// order. Brightness 183 is ordinary tarmac, about 100 near black, over 190 pale; warmth 128 is grey, more is sandier; blue 68 is new tarmac, 44 an older one
// that keeps its tone (src/world/terrain.js reads them out of the road's tone picture). A stretch ends straight across the road, as a paver leaves it.
export const TARMAC = [
  // the shore street from Parrukatu's mouth past the start to the first footbridge: laid new, dark and even
  [1478, 1731, -0.07, 1.07, 110, 127, 68], [1500, 1586, 0.672, 1.07, 122, 134, 68], [118, 205, -0.07, 0.27, 124, 133, 68], [1690, 1708, 0.5, 1.07, 98, 127, 68], [40, 52, -0.07, 0.5, 121, 128, 68],
  // on past the brick warehouses: older and greyer, its lanes laid at different times, squares cut out for pipes and closed again
  [205, 330, -0.07, 1.07, 146, 129, 44], [205, 268, 0.5, 1.07, 138, 128, 44], [330, 470, -0.07, 1.07, 156, 130, 44], [352, 420, -0.07, 0.48, 148, 129, 44], [236, 239, 0.52, 0.98, 112, 127, 68], [281, 283, 0.05, 0.46, 108, 127, 68],
  [310, 318, 0.55, 0.8, 118, 128, 68], [371, 373, 0, 1, 116, 127, 68], [398, 409, 0.62, 0.84, 122, 128, 68], [441, 443, 0.1, 0.5, 112, 127, 68],
  [470, 545, -0.07, 1.07, 164, 131, 44], [486, 489, 0.55, 0.95, 124, 128, 68], [521, 530, 0.06, 0.24, 128, 128, 68],
  // three lanes under the signs and the white footbridge: new again
  [545, 700, -0.07, 1.07, 118, 127, 68], [545, 612, 0.66, 1.07, 130, 128, 68], [640, 652, -0.07, 0.34, 104, 127, 68],
  // up under the metro: the oldest of the lap, pale, worn and sealed along its cracks
  [700, 790, -0.07, 1.07, 188, 140, 44], [712, 746, 0.5, 0.78, 176, 137, 44], [752, 755, 0, 1, 134, 129, 68], [770, 779, 0.08, 0.3, 140, 130, 68],
  // Lautatarhankatu: laid this year, nearly black from kerb to kerb; Panimokatu the same, a shade off
  [790, 862, -0.07, 1.07, 100, 126, 68], [862, 905, -0.07, 1.07, 108, 127, 68], [876, 884, -0.07, 0.5, 97, 126, 68],
  // Tyopajankatu and the tram's street by the shopping centre: grey, cut and closed
  [905, 1030, -0.07, 1.07, 142, 129, 44], [905, 958, 0.5, 1.07, 134, 128, 44], [926, 928, 0, 1, 110, 127, 68], [969, 984, 0.12, 0.36, 118, 128, 68], [1004, 1007, 0.3, 1, 114, 127, 68], [1030, 1105, -0.07, 1.07, 134, 128, 44], [1052, 1066, 0.55, 1.07, 122, 127, 68],
  // Kaasutehtaankatu by the gasworks: old and warm, with darker squares in it
  [1105, 1290, -0.07, 1.07, 172, 136, 44], [1118, 1124, 0.1, 0.42, 128, 129, 68], [1139, 1143, 0.5, 1, 134, 130, 68], [1158, 1171, 0.62, 0.86, 140, 130, 68], [1187, 1189, 0, 1, 124, 129, 68], [1206, 1212, 0.14, 0.45, 132, 130, 68], [1233, 1245, 0.55, 0.78, 138, 130, 68], [1262, 1265, 0, 0.6, 128, 129, 68],
  // the bend through the field, sand blown over it; and Parrukatu, beige and patched, to the shore street's new edge
  [1290, 1350, -0.07, 1.07, 194, 148, 44], [1350, 1440, -0.07, 1.07, 180, 142, 44], [1362, 1366, 0.45, 1, 136, 131, 68], [1384, 1396, 0.1, 0.32, 142, 132, 68], [1409, 1411, 0, 1, 130, 130, 68], [1428, 1433, 0.5, 0.9, 138, 131, 68], [1440, 1478, -0.07, 1.07, 150, 130, 44],
];
// round places where a manhole was dug up and the tarmac closed round it again, [station, share, m, brightness]
export const ROUND = [[478, 0.3, 1.5, 116], [494, 0.24, 1.3, 122], [507, 0.7, 1.6, 112], [534, 0.62, 1.2, 120], [343, 0.7, 1.3, 118], [429, 0.28, 1.4, 114], [728, 0.3, 1.4, 138], [944, 0.7, 1.3, 112], [1018, 0.3, 1.4, 116], [1130, 0.66, 1.5, 130], [1220, 0.3, 1.4, 134], [1378, 0.64, 1.3, 138], [1420, 0.26, 1.5, 134]];
// parking places along a wall, [side, from, to, m deep, m wide]; hatched ground at a bend's inside, [side, from, to, m deep]
export const PARKING = [[-1, 911, 942, 4.8, 2.5]];
export const HATCHED = [[1, 208, 222, 3.2]];
export const CONES = [[-1, 944, 0.7], [-1, 945.4, 1.2], [-1, 947, 1.6], [-1, 948.8, 1.3], [1, 957, 0.8], [1, 958.6, 0.9]];

// ---------------------------------------------------------------- reading them
const TAU = Math.PI * 2, wrap = (s) => ((s % N) + N) % N;
export const EDGE = { 1: SHAPE.L, '-1': SHAPE.R };
// a side's edge as a line: its points, how far along it each lies, and the way out (away from the track) at each
const LINES = {};
function line(side) {
  if (LINES[side]) return LINES[side];
  // (the way out: straight across the course, as each station's two edges lie; the edge's own way turns about at the hairpin's nose)
  const E = EDGE[side], F = EDGE[-side], S = new Float64Array(N + 1), nx = new Float64Array(N), nz = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const a = E[i], b = E[(i + 1) % N], dx = a[0] - F[i][0], dz = a[1] - F[i][1], l = Math.sqrt(dx * dx + dz * dz);
    S[i + 1] = S[i] + Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2);
    nx[i] = dx / l; nz[i] = dz / l;
  }
  return (LINES[side] = { E, S, nx, nz, len: S[N] });
}
// a place on a side's edge at a station (any fraction), `out` m away from the track: [x, z, out x, out z]
export function edgeAt(side, st, out = 0) {
  const { E, nx, nz } = line(side), s = wrap(st), i = Math.floor(s) % N, f = s - Math.floor(s), j = (i + 1) % N;
  let ax = nx[i] + (nx[j] - nx[i]) * f, az = nz[i] + (nz[j] - nz[i]) * f;
  const l = Math.sqrt(ax * ax + az * az) || 1;
  ax /= l; az /= l;
  return [E[i][0] + (E[j][0] - E[i][0]) * f + ax * out, E[i][1] + (E[j][1] - E[i][1]) * f + az * out, ax, az];
}
// the yaw of a thing standing with its face to the track at a side (its u along the wall, its v away from the track)
export const facing = (ax, az) => Math.atan2(ax, az);
const alongOf = (side, st) => { const { S, len } = line(side), t = Math.floor(st / N), s = st - t * N, i = Math.floor(s); return t * len + S[i] + (S[i + 1] - S[i]) * (s - i); };
function stationOf(side, m) {
  const { S, len } = line(side), t = Math.floor(m / len), q = m - t * len;
  let lo = 0, hi = N;
  while (hi - lo > 1) { const k = (lo + hi) >> 1; if (S[k] <= q) lo = k; else hi = k; }
  return t * N + lo + (S[hi] > S[lo] ? (q - S[lo]) / (S[hi] - S[lo]) : 0);
}
const inside = (list, side, st) => { for (const r of list) if (r[0] === side) { let s = st; while (s < r[1]) s += N; while (s - N >= r[1]) s -= N; if (s <= r[2]) return r; } return null; };
const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// how far back from the edge the wall stands at a station: behind the tyres, and turned away after a gap. It goes there and comes back over SLIP stations: in
// 6 m, as it did, every row of tyres put a kink in a straight wall (Martin, 24 Dec 2026: "in some parts it is somewhat wavy")
const SLIP = 8;
export function wallOut(side, st) {
  let out = 0;
  for (const [sd, a, b, , where] of TYRE_ROWS) if (sd === side && where !== 'in') for (const k of [-N, 0, N]) { const s = st + k; if (s > a - SLIP && s < b + SLIP) out = Math.max(out, TYRES * ease((s - a + SLIP) / SLIP) * ease((b + SLIP - s) / SLIP)); }
  for (const [sd, , b, flare = 0.8] of GAPS) if (sd === side) { let s = st - b; if (s < -N / 2) s += N; if (s > N / 2) s -= N; if (s >= -0.01 && s < SLIP) out += flare * (1 - ease((s + 0.01) / SLIP)); }
  return out;
}
// a run cut in bays: for each its middle, its way, its length as a share of a bay, its station; at `out(st)` from the edge
function bays(side, a, b, out, fn) {
  const A = alongOf(side, a), B = alongOf(side, b), n = Math.max(1, Math.round((B - A) / BAY));
  let p = null;
  for (let i = 0; i <= n; i++) {
    const st = i === 0 ? a : i === n ? b : stationOf(side, A + ((B - A) * i) / n), q = edgeAt(side, st, out(st));
    if (p) { const dx = q[0] - p[0], dz = q[1] - p[1], l = Math.sqrt(dx * dx + dz * dz); if (l > 0.7) fn(p, q, side < 0 ? Math.atan2(-dz, dx) : Math.atan2(dz, -dx), l / BAY, (p.st + st) / 2, i - 1, n); }
    p = q; p.st = st;
  }
}
// the wall's runs between its gaps, [side, from, to]
export function runs() {
  const out = [];
  for (const side of [1, -1]) {
    const g = GAPS.filter((q) => q[0] === side).sort((a, b) => a[1] - b[1]);
    g.forEach((q, i) => { const e = g[(i + 1) % g.length]; out.push([side, q[2], i + 1 < g.length ? e[1] : e[1] + N]); });
  }
  return out;
}
let WALL = null;
// every slab of the wall: { side, x, z, yaw, k (its length to a bay's), st, end (the first after a gap: painted yellow), run, a, b (its ends) }
export function wall() {
  if (WALL) return WALL;
  WALL = [];
  runs().forEach(([side, a, b], run) => bays(side, a, b, (st) => wallOut(side, st), (p, q, yaw, k, st, i, n) => WALL.push({ side, x: (p[0] + q[0]) / 2, z: (p[1] + q[1]) / 2, yaw, k, st: wrap(st), end: i === 0 || i === n - 1, run, a: [p[0], p[1]], b: [q[0], q[1]] })));
  return WALL;
}
// rows of tyres and what stands behind the wall: { model, x, z, yaw, k, st, a, b }
export function behind() {
  const out = [];
  for (const [side, a, b, model] of BEHIND) bays(side, a, b, (st) => wallOut(side, st), (p, q, yaw, k, st) => { if (!inside(GAPS, side, st)) out.push({ model, side, x: (p[0] + q[0]) / 2, z: (p[1] + q[1]) / 2, yaw, k, st: wrap(st) }); });
  return out;
}

// The stacks of those rows, four a bay, each a body a car shoves (src/cars/tyrewall.js; Martin, 26 Dec 2026: "review where the barriers have non concrete parts like
// tires etc, and have them be soft and bouncy and move etc"): their middles ROW_IN behind the edge, a hand's breadth of room to the wall behind, where they squeeze flat and spring
// back. A list a row: { x, z, bx, bz (the way back), yaw, st, room, tyres }
export const ROW_IN = 0.34, STACK = { name: 'thunder tyres', r: 0.3, h: 0.2, mass: 60, bounce: 0.25, slide: 6, most: 1.1, fly: 5, pop: 7, spring: 2.5, home: 40, rub: 0.45, rock: 0.5 };
export function tyreStacks() {
  const rows = [];
  for (const [side, a, b] of TYRE_ROWS) {
    const row = [];
    bays(side, a, b, () => 0, (p, q, yaw, k, st) => {
      const c = Math.cos(yaw), s = Math.sin(yaw), x = (p[0] + q[0]) / 2, z = (p[1] + q[1]) / 2;
      for (let i = 0; i < 4; i++) { const u = (0.6 * i - 0.9) * k; row.push({ x: x + u * c + ROW_IN * s, z: z - u * s + ROW_IN * c, bx: s, bz: c, yaw, k, st: wrap(st), room: TYRES - ROW_IN - STACK.r, tyres: 5 }); }
    });
    rows.push(row);
  }
  return rows;
}

// what a car runs into, as boxes for world.addSolids: slabs in line brought together (the tyres before them are bodies of their own: tyreStacks).
// Each says its station, for its height where a deck goes over (those are the ground's own piers instead: see thunder.js)
export function wallBoxes() {
  const out = [], W = wall(), LONG = 11, OFF = 0.04;
  let i = 0;
  while (i < W.length) {
    const s = W[i], first = s.a;
    let j = i, last = s.b;
    const pts = [s.b];
    while (j + 1 < W.length && W[j + 1].run === s.run) {
      const q = W[j + 1].b, dx = q[0] - first[0], dz = q[1] - first[1], l = Math.sqrt(dx * dx + dz * dz);
      if (l > LONG || pts.some((p) => Math.abs((p[0] - first[0]) * dz - (p[1] - first[1]) * dx) / l > OFF)) break;
      j++; last = q; pts.push(q);
    }
    const dx = last[0] - first[0], dz = last[1] - first[1], l = Math.sqrt(dx * dx + dz * dz), ax = (s.side * dz) / l, az = (-s.side * dx) / l, mid = THICK / 2;
    out.push({ x: (first[0] + last[0]) / 2 + ax * mid, z: (first[1] + last[1]) / 2 + az * mid, yaw: Math.atan2(ax, az), hx: l / 2 + 0.03, hz: THICK / 2, st: s.st, side: s.side, ax, az, scrub: scrubAt(s.side, s.st) });
    i = j + 1;
  }
  return out;
}

// the blocks that stand 10 cm out of those walls along the turns' outsides (src/cars/snag.js), none where a row of tyres stands before the wall
export const SNAG_GAP = 12;
export const wallSnags = () => snagsAlong(wallBoxes().filter((b) => b.scrub === SCRUB && !TYRE_ROWS.some(([side, a, z]) => side === b.side && b.st >= a - 3 && b.st <= z + 1)).map((b) => ({ ...b, ox: -b.ax, oz: -b.az })), SNAG_GAP);

// ---- where a point is by the course: its nearest station, how far past the nearer edge (m, <= 0 on it); i -1: over 20 m off
const CELL = 10, grid = new Map(), key = (c, r) => c * 100003 + r;
const near = { i: -1, side: 1, out: 0 };
export function find(x, z) {
  if (!grid.size) for (let i = 0; i < N; i++) { const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL); for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); } }
  near.i = -1; near.out = Infinity;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  // (on a bend's outer side the stations fan out further apart than that: there the one whose line across lies nearest speaks)
  let least = 6;
  for (let j = 0; j < a.length; j++) {
    const i = a[j], l = EDGE[1][i], r = EDGE['-1'][i], dx = l[0] - r[0], dz = l[1] - r[1], w = Math.sqrt(dx * dx + dz * dz), ux = dx / w, uz = dz / w, t = (x - r[0]) * ux + (z - r[1]) * uz, off = Math.abs((x - r[0]) * uz - (z - r[1]) * ux);
    if (off > 2.2 && (least <= 2.2 || off >= least)) continue;
    const o = Math.max(-t, t - w);
    if (off > 2.2 || least > 2.2 || o < near.out) { least = off; near.out = o; near.i = i; near.side = t > w / 2 ? 1 : -1; }
  }
  return near;
}
export { TAU, THICK, TYRES };
