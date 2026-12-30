// Riga's trams and trains, driving, and its boats, sailing (Martin, 26 Dec 2026, picked from twenty ideas for the city: "1 2 3 4 ..."): which kinds there are, how
// each is made up and in whose colours, and which line gets which. What draws and moves them is src/world/lines.js; where each is at any second timetable.js, from
// lines.json (tools/riga/lines.py) and boats.json (tools/riga/boats.py); the shapes tools/riga/blender/lines.py, the trams and their picture trams.py, the
// trains and theirs trains.py.
import { DATA, RIGA_PREVIEW } from '../../city.js';
import { TOUCH } from '../../touch.js';
import { createLines, signOf, train } from '../lines.js';
import { Line } from './timetable.js';

// (what each figure is: `K` in lines.js; half: the forms)
const HEAD = { hl: 5.2, mid: 5.2, hw: 1.24, h: 3.6, room: [0.36, 2.78, 1.2, 7.72], sign: [2.53, 0], lamp: [0.985, 0.83, 10.25], red: [0.475, 0.8, 10.35], half: true };
const UNITS = {
  thead: HEAD, ttail: { ...HEAD },
  tmid: { hl: 5.2, mid: 0, hw: 1.24, h: 3.6, room: [0.36, 2.78, 1.2], half: true, joint: 5.2, gap: 0.46 },
  tatra: { look: 1, hl: 7, mid: 0, hw: 1.25, h: 3.1, room: [0.86, 2.62, 1.2, 5.62], sign: [2.515, 0], lamp: [1.02, 0.63, 6.9], red: [1.08, 0.915, -6.75], half: true },
  vend: { look: 2, hl: 14.1, mid: 0, hw: 1.42, h: 4.05, room: [0.62, 3, 1.34, 10.9, 3.4], sign: [3.145, 0], lamp: [1.38, 0.99, 13.75], red: [1.67, 1.17, 13.4], half: true },
  vmid: { look: 2, hl: 13, mid: 0, hw: 1.42, h: 4.05, room: [0.62, 3, 1.34], half: true },
  eend: { look: 3, hl: 9.8, mid: 0, hw: 1.72, h: 4.2, room: [1.2, 3.3, 1.62, 7.5], lamp: [1.46, 0.92, 9.85], red: [1.46, 0.64, 9.85], half: true },
  emid: { look: 3, hl: 9.8, mid: 0, hw: 1.72, h: 4.2, room: [1.2, 3.3, 1.62], half: true },
  // (a boat: how it rises and rolls; its wake's length at `v` metres a second and how strongly it opens; where its lanterns glow; how far their light reaches)
  launch: { hl: 4.9, mid: 0.1, hw: 1.25, h: 1.7, room: [0.3, 1.6, 1.05], boat: true, rise: 0.02, roll: 0.02, wake: [24, 2, 0.26], lights: [[-3, 1.55, 0.3], [-0.9, 1.55, 0.34], [1.2, 1.55, 0.3]], pool: 4.2 },
  cruiser: { hl: 18.6, mid: 0, hw: 3.2, h: 8.8, room: [1.55, 3.8, 2.7], boat: true, rise: 0.03, roll: 0.008, wake: [85, 2.8, 0.24], lights: [[-14, 6.1, 0.4], [-8, 6.1, 0.4], [-1, 6.8, 0.36], [3.7, 8.3, 0.4], [11, 4.6, 0.36]], pool: 9 },
  motor: { hl: 3.9, mid: -0.1, hw: 1.3, h: 2.95, room: [0.3, 1.9, 1], boat: true, rise: 0.05, roll: 0.03, wake: [55, 5, 0.3], lights: [[-0.45, 2.82, 0.34]], pool: 0 },
};
const SETS = {
  low: [['thead', 3.1, 7.4, 10.5, 0, 1], ['tmid', 10.5, 5.2, 20.9, -5.2, 0], ['ttail', 28.3, 7.4, 20.9, 0, -0.25]],
  old: [['tatra', 3.8, 3.2, 10.2, -3.2, 1], ['tatra', 18.6, 3.2, 25, -3.2, -0.25]],
  one: [['tatra', 3.8, 3.2, 10.2, -3.2, 0]],
  new: train('vend', 'vmid', 2, 14.1, 13, [-12.2, 10.95], 11.1),
  er2: train('eend', 'emid', 3, 10.05, 10.05, [-6.65, 6.65], 6.65),
  // (a standing train is its cars, each where the city's list has it: its first, its last and those between them)
  vfirst: [['vend', 3.15, 10.95, 26.3, -12.2, 1]], vlast: [['vend', 3.15, 10.95, 26.3, -12.2, -1]], vbetween: [['vmid', 1.9, 11.1, 24.1, -11.1, 0]],
  efirst: [['eend', 3.4, 6.65, 16.7, -6.65, 1]], elast: [['eend', 3.4, 6.65, 16.7, -6.65, -1]], ebetween: [['emid', 3.4, 6.65, 16.7, -6.65, 0]],
  launch: [['launch', 1.3, 3.5, 8.3, -3.5, 2]], cruiser: [['cruiser', 6.5, 12, 30.5, -12, 2]], motorboat: [['motor', 1.2, 2.5, 6.2, -2.5, 2]],
};
SETS.stood = SETS.low.map((q) => [...q.slice(0, 5), 0]);
const LONG = { low: 32, old: 30, one: 14, stood: 32, new: 110, er2: 101, vfirst: 29, vlast: 29, vbetween: 26, efirst: 20, elast: 20, ebetween: 20, launch: 10, cruiser: 37, motorboat: 8 };
// (the old four axle trams go on the 10 and, every other one, on the 11 to Mežaparks; of the trains every third is an old one)
const setOf = (ref, tram, k) => (UNITS[ref] || ref === 'motorboat' ? ref : !tram ? (k % 3 === 1 ? 'er2' : 'new') : ref === '10' || (ref === '11' && k % 2) ? 'old' : 'low');

// (the trams' picture has one blue; the old four axle tram's floor lies higher)
const BLUE = [0.081, 0.167, 0.480], PALE = [0.62, 0.62, 0.64], CLOTH = [[0.010, 0.015, 0.036], [0.036, 0.060, 0.140]];
// (the trains' own two colours as tools/riga/blender/trains.py paints them, their seats' cloth, how high their floor lies behind the cab)
const YELLOW = [0.847, 0.506, 0.056], SLATE = [0.053, 0.068, 0.082], STRAW = [0.829, 0.540, 0.081], NAVY = [0.045, 0.066, 0.222];
const TRAINS = [
  { pale: PALE, first: YELLOW, second: SLATE, seat: [[0.014, 0.016, 0.020], [0.054, 0.062, 0.078]], cab: [0.62, 0.5] },
  { pale: PALE, first: STRAW, second: NAVY, seat: [[0.022, 0.011, 0.009], [0.098, 0.046, 0.034]], cab: [1.2, 0.75] },
];
let ends = 0;
const look = (floor) => ({ pale: PALE, first: BLUE, second: PALE.map((v, i) => (v + BLUE[i]) / 2), seat: CLOTH, cab: [floor, 0] });
const KIT = {
  name: 'Riga', units: UNITS, sets: SETS, long: LONG, looks: [look(0.36), look(0.86), ...TRAINS], models: 'lines', pictures: [['trams', 2048], ['trains', 1536]], size: [2048, 3584],
  *lines() {
    let got;
    const get = (name) => fetch(`${DATA}${name}.json`).then((r) => (r.ok ? r.json() : null));
    Promise.all([get('lines'), get('boats')]).then(([a, b]) => { got = a && b ? [...a, ...b] : null; }, () => { got = null; });
    while (got === undefined) yield 'wait';
    if (!got) return null;
    const out = [];
    for (const d of got) {
      const line = new Line(d);
      for (let k = 0; k < line.count; k++) out.push({ line, k, set: setOf(line.ref, line.tram, k), sign: Number(line.ref) ? signOf(line.ref) : 0 });
      yield;
    }
    return out;
  },
  // (those that stand parked: a tram without lamps or a number, a train at its platform with its lamps on; the list has its first car and its last one after the other)
  parked([, , , , , kind]) {
    if (kind[0] === 't') return kind === 'tatra' ? { set: 'one', half: 7 } : { set: 'stood', half: 15.7 };
    const v = kind[0] === 'v', half = v ? 14.1 : 9.8;
    return kind.endsWith('mid') ? { set: v ? 'vbetween' : 'ebetween', half: v ? 13 : 9.8 } : { set: `${kind[0]}${ends++ % 2 ? 'last' : 'first'}`, half };
  },
};

// Whether they are wanted yet: on a phone nothing of them is fetched or built while the car is at Biķernieki's three tracks (30 Dec 2026, an iPhone 13's page gone at
// the speedway: 1.7 MB of files and 6 MB of such a page's start for what nobody sees there). The nearest rail is over 600 m from this box, and a phone sees 520 m
// at most. (The trolleybuses' poles, wires and those that stand at their stops are right by the tracks: hel/rails.js and hel/stations.js, there from the start.)
export const tramsNear = (x, z) => !TOUCH || x < 6950 || x > 8450 || z < -2800 || z > -950;

export const createRigaLines = (scene, o) => (RIGA_PREVIEW ? createLines(scene, KIT, o) : null);
