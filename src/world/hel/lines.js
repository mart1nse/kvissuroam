// Helsinki's trams, commuter trains and metro (Martin, 26 Dec 2026, once Riga's trams had been made anew: "can all the trams etc be revamped in finland
// aswell?"): which kinds there are, how each is made up and in whose colours. What draws them is src/world/lines.js, with lit rooms behind their windows, mirroring
// lacquer and signs. The low green and yellow tram, the older jointed green and cream one, the white and purple train and the orange metro are Blender's
// (tools/hel/blender/railcars.py the shapes, railpaint.py the liveries with their baked shade, after street photographs): no operator's name, number or badge.
// The trams stand at their stops and the trains at their platforms, where the city's list has them and as walls a car meets (stations.js); the metro drives over its
// viaduct by the clock all players share (metro.js).
import { HEL_PREVIEW } from '../../city.js';
import { createLines, signOf, train } from '../lines.js';
import { METRO } from './metro.js';

// (what each figure is: `K` in lines.js. room: the fifth is the ceiling over the driver)
const LOW = { look: 0, hl: 4.65, mid: 4.25, hw: 1.22, h: 3.55, room: [0.36, 2.62, 1.16, 6.4, 2.8], sign: [2.48, 0], side: [2.1, 5.6], lamp: [1.15, 0.68, 8.76], red: [1.38, 0.9, 8.64], half: true };
const OLD = { look: 1, hl: 4.95, mid: 5.25, hw: 1.17, h: 3.3, room: [0.86, 2.68, 1.1, 7.8, 2.86], sign: [2.48, 0], side: [2.18, 4.92], lamp: [0.98, 0.88, 10], red: [0.86, 1.08, 9.74], half: true };
const UNITS = {
  ahead: LOW, atail: { ...LOW }, amid: { look: 0, hl: 4.9, mid: 0, hw: 1.22, h: 3.55, room: [0.36, 2.62, 1.16], half: true, joint: 4.9, gap: 0.4 },
  ohead: OLD, otail: { ...OLD }, omid: { look: 1, hl: 3.1, mid: 0, hw: 1.17, h: 3.3, room: [0.86, 2.68, 1.1], half: true, joint: 3.1, gap: 0.3 },
  fend: { look: 2, hl: 10.1, mid: 0.2, hw: 1.62, h: 4.2, room: [0.66, 3.02, 1.54, 7.2, 3.4], sign: [3.12, 0], side: [2.32, 0.55], lamp: [1.42, 0.92, 10], half: true },
  fmid: { look: 2, hl: 8.6, mid: 0, hw: 1.62, h: 4.2, room: [0.66, 3.02, 1.54], half: true },
  mend: { look: 3, hl: 11, mid: 0.1, hw: 1.62, h: 3.7, room: [1.04, 3.06, 1.54, 9.0, 3.12], sign: [2.64, -0.47], lamp: [1.49, 0.95, 10.97], red: [1.56, 1.16, 10.9], half: true },
  mmid: { look: 3, hl: 11, mid: 0, hw: 1.62, h: 3.7, room: [1.04, 3.06, 1.54], half: true },
};
const SETS = {
  low: [['ahead', 2.4, 6.5, 8.9, 0, 1], ['amid', 8.9, 4.9, 18.7, -4.9, 0], ['atail', 25.2, 6.5, 18.7, 0, -0.25]],
  old: [['ohead', 2.7, 7.5, 10.2, 0, 1], ['omid', 10.2, 3.1, 16.4, -3.1, 0], ['otail', 23.9, 7.5, 16.4, 0, -0.25]],
  // (a standing train is its cars, each where the city's list has it: its first, its last and those between them)
  first: [['fend', 3.1, 7, 17.1, -7, 1]], last: [['fend', 3.1, 7, 17.1, -7, -1]], between: [['fmid', 1.6, 7, 15.6, -7, 0]],
  metro: train('mend', 'mmid', 2, 11.1, 11.1, [-7.3, 7.3], 7.3, -0.25),
};
const LONG = { low: 28, old: 27, first: 21, last: 21, between: 18, metro: 89 };

// (their colours as tools/hel/blender/railcars.py paints them, on the glass too)
const PALE = [0.774, 0.774, 0.783], PURPLE = [0.219, 0.050, 0.226], ORANGE = [0.633, 0.079, 0.038];
const LOOKS = [
  { pale: PALE, first: [0.766, 0.467, 0.056], second: [0.034, 0.201, 0.084], seat: [[0.010, 0.026, 0.016], [0.040, 0.110, 0.062]], cab: [0.36, 0] },
  { pale: PALE, first: [0.663, 0.472, 0.150], second: [0.024, 0.131, 0.069], seat: [[0.026, 0.012, 0.010], [0.105, 0.044, 0.034]], cab: [0.86, 0.15] },
  { pale: PALE, first: PURPLE, second: PURPLE, seat: [[0.020, 0.012, 0.026], [0.080, 0.046, 0.104]], cab: [0.66, 0.45] },
  { pale: PALE, first: ORANGE, second: ORANGE, seat: [[0.040, 0.017, 0.009], [0.190, 0.078, 0.032]], cab: [1.04, 0.55] },
];

// (a tram's line and kind go by where it stands: two in three are low ones; a train's letter by which one it is)
const LOWS = ['1', '3', '4', '5', '6', '7', '8', '9', '10'], OLDS = ['2', '3', '6', '7'], LETTERS = ['P', 'I', 'K', 'A', 'E', 'U', 'L'];
const some = (x, z) => { const h = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return h - Math.floor(h); };
let ends = 0;
const KIT = {
  name: 'Helsinki', units: UNITS, sets: SETS, long: LONG, looks: LOOKS, models: 'railcars', picture: 'railcars', size: [2048, 3200], cast: 64, caps: [[8, 44, 24], [5, 30, 16]],
  *lines() { return METRO.map((line) => ({ line, k: 0, set: 'metro', sign: signOf('M1') })); },
  parked([x, , z, , , kind]) {
    const k = some(x, z);
    if (kind === 'tram') { const old = k > 0.64, l = old ? OLDS : LOWS; return { set: old ? 'old' : 'low', half: old ? 13.3 : 13.8, sign: signOf(l[Math.floor(k * 97) % l.length]) }; }
    if (kind === 'middlecar') return { set: 'between', half: 8.6 };
    const n = ends++;                               // (the city's list has a train's first car and its last one after another)
    return { set: n % 2 ? 'last' : 'first', half: 10.1, sign: signOf(LETTERS[(n >> 1) * 3 % LETTERS.length]) };
  },
};

/** Its trams, trains and metro. */
export const createHelLines = (scene, o) => (HEL_PREVIEW ? createLines(scene, KIT, o) : null);
