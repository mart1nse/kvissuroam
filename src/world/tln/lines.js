// Tallinn's trams, driving (Martin, 26 Dec 2026, once Riga's and Helsinki's were done: "add trams (tallinn specific) etc to tallinn aswell?"): which kinds there
// are, how each is made up and in whose colours, and which line gets which. What draws and moves them is src/world/lines.js; where each is at any second
// riga/timetable.js, from tramlines.json (tools/tln/tramlines.py: the six lines T1 to T6 on their real tracks). Blender's (tools/tln/blender/railcars.py the shapes,
// railpaint.py the liveries with their baked shade, after street photographs): the low red and white tram with the leaning windscreen, the newer one with its long
// black band of glass, the old jointed one, with a low middle or without, and one of those in blue and white. No operator's name, number or badge.
import { DATA, TLN_PREVIEW } from '../../city.js';
import { createLines, signOf } from '../lines.js';
import { Line } from '../riga/timetable.js';

// (what each figure is: `K` in lines.js. room: the fifth is the ceiling over the driver)
const LEAN = { look: 0, hl: 5.3, mid: 4.9, hw: 1.22, h: 3.55, room: [0.36, 2.64, 1.1, 7.7, 2.84], sign: [2.46, 0], side: [2.22, 2.85], lamp: [0.98, 0.57, 10.05], red: [0.98, 0.38, 10.1], half: true };
const BAND = { look: 0, hl: 6.15, mid: 5.75, hw: 1.22, h: 3.55, room: [0.36, 2.62, 1.1, 9.0, 3.1], sign: [2.7, 0], side: [2.12, 7.1], lamp: [1.09, 0.52, 11.75], red: [0.91, 0.44, 11.86], half: true };
const OLD = { look: 1, hl: 4.8, mid: 0.1, hw: 1.17, h: 3.25, room: [0.86, 2.68, 1.05, 2.4, 2.84], sign: [2.48, 0], side: [2.25, -1.42], lamp: [0.98, 0.5, 4.75], red: [0.98, 0.68, 4.7], half: true };
const BLUE = { ...OLD, look: 2, sign: [3.12, 0], lamp: [0.99, 0.76, 4.72], red: [0.86, 0.96, 4.6] };
const FOLDS = { joint: 4.6, gap: 0.3 };                   // (the old one's front half has the bellows)
const UNITS = {
  chead: LEAN, ctail: { ...LEAN }, cmid: { look: 0, hl: 4.9, mid: 0, hw: 1.22, h: 3.55, room: [0.36, 2.64, 1.1], half: true, joint: 4.9, gap: 0.42 },
  phead: BAND, ptail: { ...BAND }, pmid: { look: 0, hl: 3.1, mid: 0, hw: 1.22, h: 3.55, room: [0.36, 2.62, 1.1], half: true, joint: 3.1, gap: 0.4 },
  khead: { ...OLD, ...FOLDS }, ktail: { ...OLD }, kmid: { look: 1, hl: 3.9, mid: 0, hw: 1.17, h: 3.25, room: [0.4, 2.68, 1.05], half: true, joint: 3.9, gap: 0.3 },
  rhead: { ...BLUE, ...FOLDS }, rtail: BLUE,
};
const pair = (head, tail) => [[head, 5.07, -0.32, 9.35, -4.6, 1], [tail, 13.63, -0.32, 9.35, -4.6, -0.25]];
const SETS = {
  lean: [['chead', 4.05, 6.15, 10.2, 0, 1], ['cmid', 10.2, 4.9, 20, -4.9, 0], ['ctail', 26.15, 6.15, 20, 0, -0.25]],
  band: [['phead', 3.7, 8.2, 11.9, 0, 1], ['pmid', 11.9, 3.1, 18.1, -3.1, 0], ['ptail', 26.3, 8.2, 18.1, 0, -0.25]],
  old: pair('khead', 'ktail'), blue: pair('rhead', 'rtail'),
  long: [['khead', 5.07, -0.32, 9.35, -4.6, 1], ['kmid', 9.35, 3.9, 17.15, -3.9, 0], ['ktail', 21.43, -0.32, 17.15, -4.6, -0.25]],
};
const LONG = { lean: 31, band: 31, old: 19, blue: 19, long: 27 };
// (which kinds share a line, one after another)
const ON = { 1: ['band', 'old', 'band', 'long'], 2: ['band', 'lean', 'old'], 3: ['long', 'lean', 'blue', 'lean', 'old', 'lean'], 4: ['lean', 'lean', 'band'], 5: ['old', 'band', 'long'], 6: ['band', 'lean', 'band', 'old'] };

// (their colours as tools/tln/blender/railcars.py paints them, on the glass too)
const PALE = [0.774, 0.774, 0.783], RED = [0.691, 0.095, 0.052], SKY = [0.033, 0.172, 0.434], CLOTH = [[0.020, 0.016, 0.022], [0.082, 0.062, 0.084]];
const LOOKS = [
  { pale: PALE, first: RED, second: PALE, seat: CLOTH, cab: [0.36, 0] },
  { pale: PALE, first: RED, second: PALE, seat: [[0.032, 0.012, 0.010], [0.140, 0.042, 0.032]], cab: [0.86, 0.15] },
  { pale: PALE, first: SKY, second: PALE, seat: [[0.012, 0.018, 0.034], [0.044, 0.072, 0.140]], cab: [0.86, 0.15] },
];

const KIT = {
  name: 'Tallinn', units: UNITS, sets: SETS, long: LONG, looks: LOOKS, models: 'railcars', picture: 'railcars', size: [2048, 3584],
  *lines() {
    let got;
    fetch(`${DATA}tramlines.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { got = j; }, () => { got = null; });
    while (got === undefined) yield 'wait';
    if (!got) return null;
    const out = [];
    for (const d of got) {
      const line = new Line(d), on = ON[line.ref] || ['band'];
      let blue = false;                                  // (there is one blue one)
      for (let k = 0; k < line.count; k++) { let set = on[k % on.length]; if (set === 'blue') { if (blue) set = 'old'; blue = true; } out.push({ line, k, set, sign: signOf(line.ref) }); }
      yield;
    }
    return out;
  },
  parked: () => ({ set: 'old', half: 9.3 }),
};

// Whether a car is within some 1.4 km of the tram lines: nothing of them is fetched or built before that, and never on the Pirita-Kose lap or the velodrome (3.4 km off)
const LAND = [[-10170, 240, -4900, 6020], [-4900, 2550, -1590, 5040]], REACH = 1400;
export const tramsNear = (x, z) => LAND.some((b) => x > b[0] - REACH && x < b[2] + REACH && z > b[1] - REACH && z < b[3] + REACH);

/** Its trams. */
export const createTlnLines = (scene, o) => (TLN_PREVIEW ? createLines(scene, KIT, o) : null);
