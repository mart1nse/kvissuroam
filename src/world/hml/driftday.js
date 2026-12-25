// A drift day at Ahvenisto, set out beside the course (Martin, 25 Dec 2026, with four recordings and three pictures of the drift
// events there: "go frame by frame and ad all the detail of the ddirft track additions. so that both drift and track are dirvable
// at the same time"): the blown-up arch over the main straight and the one at the paddock's gate, the teams' coaches with awnings,
// tiled floors and drift cars, the scaffold stand and the stalls up on the top road, the drift cloths on the walls, feather flags,
// the big screen, the recovery trucks waiting by the gap, the crowd's fences and the pad by race control with its cars.
//   - Where each stood is read off two drone shots by fitting the camera to the circuit's own walls (a metre or two in the stadium,
//     more up on the top road), and moved where it would stand in the way: nothing solid of it is within 3 m of the timed lap's
//     tarmac nor on the drift course (`daySolids`, held by tools/ahvenisto-run-test.mjs). The arch stands 20 m before the line, over
//     the whole road, as the circuit's own gantry is over the line.
//   - The things are Blender's (tools/fin/blender/driftday.py), laid by life.js's `put` into its merged squares of ground; what is
//     written or painted is one small picture on one piece of cloth (life.js `Cloth`), the flags' own program.
//   - The weekend's five pitches keep one row of the paddock (life.js ROWS), the coaches have the rest.
// No people. No team, driver or sponsor of the recordings: the words are the game's own, or Finnish for what a drift is.
// `?driftday=0`: the weekend's paddock alone.
import * as THREE from 'three';
import { paintScale } from '../paintscale.js';
import { TOUCH } from '../../touch.js';
import AHVENISTO from '../../race/ahvenisto.json';
import DRIFT from './ahvenisto-drift.json';
import RAILS from './ahvenisto-rails.json';

export const DRIFT_DAY = typeof location === 'undefined' || !/[?&]driftday=0/.test(location.search);

const P = AHVENISTO.pts, N = P.length, HALF = Math.PI / 2;
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const pick = (list, r) => list[Math.floor(r * 0.9999 * list.length)];
const WHITE = 0xe3e2de, BLACK = 0x26272d, YELLOW = 0xdcc04a, ORANGE = 0xd8743f, RED = 0xb94a43, TEAL = 0x4fa9ab;

// ---- the arch: its middle beside the lap's point 1390 (20 m before the line), one foot on the open apron 10 m left of the road's
// middle, the other behind the pit wall
const AT = 1390, [ax, az] = P[AT], [bx, bz] = P[(AT + 1) % N], al = Math.hypot(bx - ax, bz - az), fx = (bx - ax) / al, fz = (bz - az) / al;
const road = (along, right) => [ax + fx * along - fz * right, az + fz * along + fx * right];
const ARCH = [...road(0, -1.05), Math.atan2(-fx, -fz)], SPAN = 18.5;
const GATE = [23.2, 150.6, Math.atan2(0.09, -1)];

// ---- the paddock: two rows of teams side by side, each square to the straight; d runs along the rows, n towards the straight
const E0 = [74, 100], D = [0.547, 0.837], M = [0.837, -0.547];
const ROWS = [{ n: -8, from: -20, to: 97, face: -1 }, { n: -26.9, from: 0, to: 88, face: 1 }], WIDE = 8.4;
const COACH = [[WHITE, 0x7a6fb0], [BLACK, 0xb0567a], [0xb9bec6, 0x3f5f8f], [0x7d3b46, WHITE], [WHITE, ORANGE], [0x2c3a52, TEAL], [WHITE, 0x5b9a63], [BLACK, YELLOW]];
const CLOTHS = [0xc96f9e, 0x7a62a8, 0x4a7fb5, 0xd9c558, 0xb94a43, 0x2f3038, 0x5c9a68, 0x3b3f52, 0xd9d8d4], FLOORS = [[0x3f5f8f, WHITE], [0x3a3b42, 0xb94a43], [0x8d8f96, 0x2f3038], [0x7a62a8, WHITE], [0x3a3b42, YELLOW]];
// (the cars are the game's own parked ones, four that go sideways and three street ones of the same stock: src/cars/models/legends)
const CARS = [['s14d', '#b01c22'], ['e36d', '#ece9e2'], ['rx7d', '#2f4f8f'], ['v940d', '#26272d'], ['s14d', '#e0b82e'], ['e36d', '#2f8a56'], ['supra', '#e0622a'], ['rx7d', '#6f4fa8'], ['ae86', '#ece9e2'], ['s14d', '#8f96a0'], ['e36d', '#1d3a6e'], ['volvo240', '#f1f0ea']];

// a pitch's things: [unit, u (along the row), v (towards the aisle), the way it is turned], `solid`: [u, v, half u, half v]
function pitches() {
  const out = [];
  ROWS.forEach((R, r) => {
    const yaw = Math.atan2(M[0] * R.face, M[1] * R.face), c = Math.cos(yaw), s = Math.sin(yaw);
    for (let k = 0, a = R.from; a + WIDE <= R.to; a += WIDE + 0.4 * hash(k, r), k++) {
      if (TOUCH && k % 3 === 2) continue;        // (a phone has two pitches in three)
      const roll = hash(k * 1.7 + 3, r * 5.3 + 1), m = a + WIDE / 2, x = E0[0] + D[0] * m + M[0] * R.n, z = E0[1] + D[1] * m + M[1] * R.n;
      const at = (u, v) => [x + c * u + s * v, z - s * u + c * v], col = COACH[(k * 3 + r * 5) % COACH.length], cloth = CLOTHS[(k * 4 + r * 2 + 1) % CLOTHS.length], floor = FLOORS[(k + r * 2) % FLOORS.length], car = CARS[(k * 3 + r * 4) % CARS.length], next = CARS[(k * 7 + r * 3 + 5) % CARS.length];
      const things = [], solid = [], cars = [], add = (name, u, v, turn, c1, c2, extra) => things.push({ name, at: at(u, v), yaw: yaw + turn, c1, c2, ...extra }), box = (u, v, hu, hv) => solid.push({ x: at(u, v)[0], z: at(u, v)[1], yaw, hx: hu, hz: hv });
      if (roll < 0.62) {                       // a coach, its awning and floor beside it, a drift car or two under it
        add('coach', -2.75, 0, 0, col[0], col[1]); box(-2.75, 0, 1.3, 6.1);
      } else if (roll < 0.84) {                // a race trailer in the coach's place
        add('semitrailer', -2.75, 0, 0, pick([WHITE, 0x2f3038, 0x4a5f86, WHITE], hash(k, r + 3)), col[1]); box(-2.75, 0, 1.3, 6.1);
      } else {                                 // two vans end to end
        add('van', -2.6, -2.9, 0.03, WHITE, 0); add('van', -2.7, 3.1, Math.PI - 0.02, 0x54688c, 0); box(-2.65, 0, 1.1, 5.9);
      }
      add('awning', 0.95, -0.9, HALF, cloth, k % 3 ? 0x2f3038 : WHITE, { words: (k + r * 2) % 4, front: at(3.27, -0.9), way: yaw + HALF });
      if (roll > 0.2) add('tiles', 1.05, -0.8, HALF, floor[0], floor[1], { small: true });
      const stand = (u, v, turn, [id, paint]) => cars.push([...at(u, v), yaw + turn, id, paint]);
      stand(0.75, -1.2 + 0.8 * hash(k, r + 7), (hash(k, r + 8) - 0.5) * 0.12 + (roll > 0.5 ? 0 : Math.PI), car);
      if (hash(k, r + 5) > 0.55) stand(1.3, 5.4, 0.25 - 0.5 * hash(r, k), next);
      add('kitpile', 2.55, -4.2, 0.4 + k, 0xc27a3e, 0x2c2f3a, { small: true }); add('table', -0.6, 2.6, HALF, 0xffffff, 0, { small: true }); if (k % 2) add('chair', 0.2, 3.2, 2.4, cloth, 0, { small: true });
      out.push({ x, z, things, solid, cars, k });
    }
  });
  return out;
}

// ---- everything set down one by one: [unit, x, z, the way it looks (x, z), first colour, second, half its length and depth for a car (none: not
// solid), up]
const T = [
  ['startlight', ...road(2.2, -10.4), [-fx, -fz], 0, 0, 0.36, 0.32],
  // (by the gap in the wall: recovery trucks, the loader, the camera's lift)
  ['recovery', 34.4, 47.2, [-0.55, -0.83], ORANGE, 0, 1.15, 3.85], ['recovery', 38.9, 54, [-0.52, -0.85], WHITE, 0, 1.15, 3.85], ['picker', 28, 47.6, [-0.6, -0.8], 0, 0, 1.1, 2.8], ['loader', 30.4, 67, [-0.3, -0.95], 0, 0, 1.35, 2.8],
  ['semitrailer', 44.6, 62.6, [-0.547, -0.837], WHITE, 0x2f3038, 1.3, 6.1], ['awning', 41.1, 64.9, [-0.837, 0.547], 0x2f3038, 0x2f3038], ['barbox', 37.6, 76.4, [0.837, -0.547], 0, 0, 2.15, 1.25],
  // (the pad by race control: blocks, its lamp)
  ['flood', -13.6, -21.2, [-0.5, -0.86], 0, 0, 0.2, 0.2], ['tyreroll', -43.9, -17.7, [0, 1], 0, 0, 0.5, 0.5],
  ...[0, 1, 2, 3, 4, 5].map((k) => ['block', -8.6 + 1.62 * k, -12.4 + 1.62 * k * 1.5 + (k > 3 ? 1.4 : 0), [0.83, -0.55], 0, 0, 1.0, 0.32]),
  // (the paddock's lower end: the marquee and the coach by the green bank, the red gantry, the big screen, the drivers' vans)
  ['coach', 36, 178.6, [-0.05, -1], ...COACH[4], 1.3, 6.1], ['marquee', 36.4, 193.2, [1, 0.12], WHITE, 0, 3.05, 2.05], ['truss', 56.6, 214.4, [0.52, -0.85], 0, 0], ['screen', 100, 246.6, [0.2, 0.98], 0, 0, 2.45, 1.5],
  ['coach', 63.2, 203.4, [0.94, 0.33], ...COACH[6], 1.3, 6.1], ['coach', 67.4, 208.2, [-0.94, -0.33], ...COACH[1], 1.3, 6.1],
  ...[['van', 127.5, 209, YELLOW], ['camper', 131, 210.6, 0], ['van', 134.6, 212.2, WHITE], ['camper', 138.4, 213.6, 0], ['van', 123.6, 222.6, 0x54688c], ['camper', 127, 224.4, 0], ['camper', 130.8, 226, 0], ['van', 134.4, 227.6, 0x4c5557]].map(([n, x, z, c]) => [n, x, z, [0.42, -0.91], c || 0xffffff, 0, 1.1, 3.1]),
  // (the caravans on the road behind the straight)
  ['camper', 57.6, -4.6, [0.6, 0.8], 0xffffff, 0, 1.15, 3.25], ['boxtrailer', 72.6, 4.4, [0.5, 0.86], WHITE, 0, 1.1, 2.7], ['van', 78.8, 11.6, [-0.6, -0.8], WHITE, 0, 1.05, 2.8], ['camper', 84.2, 25.4, [0.74, 0.67], 0xffffff, 0, 1.15, 3.25], ['van', 98, 43, [0.76, 0.65], BLACK, 0, 1.05, 2.8],
  // (the top road: kiosk, bar, striped marquees, what brought them, its lamps)
  ['stall', 66.2, 316.4, [0.02, -1], 0xffffff, 0, 2.2, 1.15], ['parasol', 70.4, 313.9, [0, -1], 0x4a4f86, 0], ['barbox', 75.8, 316.9, [0.02, -1], 0, 0, 2.15, 1.3], ['marquee', 85.6, 315.6, [-0.1, -1], RED, 0, 3.1, 2.1], ['marquee', 94.8, 313.6, [-0.25, -0.97], TEAL, 0, 3.1, 2.1],
  ['van', 36.5, 306.8, [-0.85, -0.53], 0x4f7f6c, 0, 1.05, 2.8], ['saloon', 49.8, 310.2, [-0.97, -0.25], 0x8a8f98, 0, 0.85, 2.15], ['saloon', 56.4, 311.8, [-0.99, -0.15], 0x2f3540, 0, 0.85, 2.15], ['container', -3, 275, [0.6, -0.8], 0x4f9070, 0, 3.05, 1.25],
  ['flood', 33.4, 299, [0.5, -0.86], 0, 0, 0.2, 0.2], ['flood', 54.4, 305.2, [0.2, -0.98], 0, 0, 0.2, 0.2], ['flood', 77.4, 306.8, [0, -1], 0, 0, 0.2, 0.2],
  // (boards on the grass, loudspeakers on the hillside)
  ['leanboard', 0.6, 118.6, [0.94, -0.34], 0, 0], ['leanboard', -4.4, 152, [0.98, -0.2], 0, 0], ['leanboard', 127.6, 113.6, [-0.86, 0.5], 0, 0], ['leanboard', 146.8, 134.6, [-0.86, 0.5], 0, 0],
  ['speaker', 22.6, 283.6, [0.6, -0.8], 0, 0], ['speaker', 66, 297.6, [0.1, -1], 0, 0], ['speaker', 146.6, 294.6, [-0.5, -0.86], 0, 0], ['speaker', -31.6, 73.4, [0.75, -0.66], 0, 0],
];
// the drift cars set down one by one, [x, z, the way it looks, which]: waiting by the gap in the wall, under the black awning, called up by race control
const WAIT = [
  [24.6, 31.8, [-0.55, -0.83], 7], [27.4, 36.4, [-0.6, -0.8], 0], [30.3, 41, [-0.5, -0.86], 5], [23.8, 41, [0.62, 0.78], 9], [41.2, 64.6, [-0.547, -0.837], 6], [-21.5, -20.8, [0.93, -0.36], 4], [-31, -15.6, [0.93, -0.36], 1],
];
// all of them as src/world/parked.js takes a list: [x, z, yaw, kind, paint]
export const dayCars = () => (DRIFT_DAY ? [...pitches().flatMap((p) => p.cars), ...WAIT.map(([x, z, [wx, wz], c]) => [x, z, Math.atan2(wx, wz), ...CARS[c]])] : []);
// runs of one bay: [unit, from, to, its length, solid, first colour]
const LINES = [
  ['crowdfence', [-17.4, -25.6], [-10.8, -22.4], 2.25, true], ['crowdfence', [38.4, 146.2], [33.4, 143.6], 2.25, true], ['crowdfence', [28.6, 151.8], [30.6, 160], 2.25, true],
  ['crowdfence', [60, 311.6], [98, 309.2], 2.25, false], ['plasticnet', [-10.6, -22.2], [-9.2, -18.2], 2, false], ['plasticnet', [39.6, -22], [43.8, -12.4], 2, false],
];
// the scaffold stand at the top road's edge over the loop's way in, its front to the course
const STAND = [[31, 300.4], [10.6, 287.6], 3];
const CONES = [[139.2, 163.4], [143, 169.6], [146.4, 175.4]].map(([x, z]) => [x - 1.7, z + 1.1]).concat([road(-3, -10.2), road(-6, -10), road(5, -10.2), [21.6, 34.6], [23.4, 38], [-14, -18.6], [-24.6, -17], [48.6, 213.6], [63.8, 217.8]]);
// white flag poles past the six that stand there (seen.js FLAGPOLES)
const POLES = Array.from({ length: 8 }, (_, k) => [84.9 + 3.05 * k, 47 + 2.55 * k]);
const NATIONS = Array.from({ length: 7 }, (_, k) => [141.6 - 1.75 * k, 186.8 - 2.75 * k]);

const bays = ([a, b], len) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / len)), at = (f) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; return Array.from({ length: n }, (_, k) => [at(k / n), at((k + 1) / n), k]); };

// ---- what a car meets of it: boxes, hx along, hz across
let list = null;
export function daySolids() {
  if (list) return list;
  const out = [];
  for (const p of pitches()) out.push(...p.solid);
  for (const [, x, z, [wx, wz], , , hx, hz] of T) if (hx) out.push({ x, z, yaw: Math.atan2(wx, wz), hx, hz });
  const c = Math.cos(ARCH[2]), s = Math.sin(ARCH[2]), g = Math.cos(GATE[2]), h = Math.sin(GATE[2]);
  for (const sg of [-1, 1]) { out.push({ x: ARCH[0] + c * sg * SPAN / 2, z: ARCH[1] - s * sg * SPAN / 2, yaw: ARCH[2], hx: 0.66, hz: 0.6 }); out.push({ x: GATE[0] + g * sg * 3.5, z: GATE[1] - h * sg * 3.5, yaw: GATE[2], hx: 0.46, hz: 0.44 }); }
  const along = (a, b, hz) => out.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, hz });
  for (const [, a, b, , solid] of LINES) if (solid) along(a, b, 0.08);
  along(STAND[0], STAND[1], 1.55);
  for (const x of [-4, 4]) { const [, tx, tz, [wx, wz]] = T.find((t) => t[0] === 'truss'), yaw = Math.atan2(wx, wz); out.push({ x: tx + Math.cos(yaw) * x, z: tz - Math.sin(yaw) * x, yaw, hx: 0.35, hz: 0.35 }); }
  for (const [x, z] of POLES) out.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 });
  return (list = out);
}

// ---- the one picture, 1024 by 512 at full size: the arch's band, the walls' cloths, seven feathers, the screen, the awnings' words, flags
const FEATHERS = 7, CELL = {
  arch: [0, 0, 1024, 96], walls: [[0, 98, 448, 182], [448, 98, 896, 182]], hill: [898, 98, 1022, 182], feather: (k) => [k * 64 + 1.5, 186, k * 64 + 62.5, 510], tower: [450, 186, 542, 510], screen: [546, 186, 834, 356],
  words: (k) => [546, 360 + k * 24, 834, 382 + k * 24], stall: (k) => [546, 458 + k * 27, 786, 483 + k * 27], nation: (k) => [840 + (k % 3) * 61, 188 + Math.floor(k / 3) * 41, 898 + (k % 3) * 61, 226 + Math.floor(k / 3) * 41], ring: [840, 316, 1016, 492],
};
export const DAY_PIC = [1024, 512];
export function dayPicture() {
  const k = paintScale(), c = document.createElement('canvas'); c.width = Math.round(DAY_PIC[0] * k); c.height = Math.round(DAY_PIC[1] * k);
  const g = c.getContext('2d'), font = (px, w = 700) => `${w} ${px}px Rajdhani, "Arial Narrow", sans-serif`; g.scale(k, k);
  const box = ([x0, y0, x1, y1], fill) => { g.fillStyle = fill; g.fillRect(x0, y0, x1 - x0, y1 - y0); }, say = (text, x, y, px, ink, wide, align = 'center') => { g.font = font(px); g.fillStyle = ink; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(text, x, y, wide); };
  const ring = (x, y, r, w, ink) => { g.strokeStyle = ink; g.lineWidth = w; for (let q = 0; q < 4; q++) { g.beginPath(); g.arc(x, y, r, q * HALF + 0.16, (q + 1) * HALF - 0.16); g.stroke(); } };
  g.fillStyle = '#24252b'; g.fillRect(0, 0, 1024, 512);
  // the arch: a yellow ring and the name
  ring(96, 48, 33, 8, '#e2c53c'); say('D', 97, 52, 46, '#e2c53c'); say('AHVENISTO', 160, 52, 84, '#ecebe6', 440, 'left'); say('DRIFT', 630, 52, 84, '#e2c53c', 230, 'left'); ring(930, 48, 33, 8, '#e2c53c');
  // two cloths for the walls
  const cloth = (r, ground, ink, band, words) => { box(r, ground); g.fillStyle = band; for (let i = 0; i < 3; i++) { const x = r[0] + 12 + i * 20; g.beginPath(); g.moveTo(x, r[3]); g.lineTo(x + 12, r[3]); g.lineTo(x + 42, r[1]); g.lineTo(x + 30, r[1]); g.fill(); } say(words, r[0] + 270, r[1] + 45, 62, ink, 330); };
  cloth(CELL.walls[0], '#2c2c5c', '#e8e6f0', '#8a6fc4', 'DRIFT'); cloth(CELL.walls[1], '#33235a', '#f0b6d8', '#4fb6bd', 'LINNARING');
  box(CELL.hill, '#e6e4de'); say('HILL AREA', 960, 126, 30, '#2f3038', 112); say('RINNEALUE', 960, 156, 20, '#7a62a8', 112);
  // seven feathers: a ground, slanting bars at the foot, the word up the middle
  [['#26272d', '#e2c53c', '#e2c53c', 'DRIFT'], ['#e2c53c', '#26272d', '#26272d', 'DRIFT'], ['#b94a43', '#ecebe6', '#ecebe6', 'AHVENISTO'], ['#3f5f9a', '#ecebe6', '#ecebe6', 'KULMAA'], ['#8d9098', '#26272d', '#f4f3ef', 'SIVUTTAIN'], ['#4a3468', '#4fb6bd', '#f0b6d8', 'LINNARING'], ['#26272d', '#b94a43', '#ecebe6', 'SAVUA']].forEach(([ground, band, ink, word], q) => {
    const x = q * 64; box([x, 184, x + 64, 512], ground); g.fillStyle = band;
    for (let i = 0; i < 3; i++) { const y = 506 - i * 24; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 64, y - 22); g.lineTo(x + 64, y - 36); g.lineTo(x, y - 14); g.fill(); }
    g.save(); g.translate(x + 35, 318); g.rotate(-HALF); say(word, 0, 0, 44, ink, 196); g.restore();
    for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,255,0.06)' : 'rgba(20,20,50,0.1)'; g.fillRect(x + i * 7.3, 184, 3.4, 328); }
  });
  // the white tower
  box([448, 184, 544, 512], '#e9e8e4'); ring(496, 236, 27, 7, '#26272d'); g.save(); g.translate(498, 392); g.rotate(-HALF); say('PADDOCK', 0, 0, 54, '#26272d', 196); g.restore();
  // the screen: the course with its nine zones, as the briefing draws it
  {
    const [x0, y0, x1, y1] = CELL.screen, q = DRIFT.mid, xs = q.map((p) => p[0]), zs = q.map((p) => p[1]), lo = [Math.min(...xs), Math.min(...zs)], hi = [Math.max(...xs), Math.max(...zs)];
    box(CELL.screen, '#191a2c'); const s = 138 / (hi[1] - lo[1]), X = (p) => x0 + 20 + (p[0] - lo[0]) * s, Y = (p) => y0 + 16 + (p[1] - lo[1]) * s;
    g.strokeStyle = '#5a5b80'; g.lineWidth = 7; g.lineJoin = 'round'; g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(X(p), Y(p)) : g.moveTo(X(p), Y(p)))); g.stroke();
    g.fillStyle = '#e2c53c'; for (const b of DRIFT.boxes) { g.beginPath(); b.forEach((p, i) => (i ? g.lineTo(X(p), Y(p)) : g.moveTo(X(p), Y(p)))); g.fill(); g.strokeStyle = '#e2c53c'; g.lineWidth = 3; g.stroke(); }
    g.fillStyle = '#f0b6d8'; for (const p of DRIFT.squares) g.fillRect(X(p) - 3, Y(p) - 3, 6, 6);
    say('AHVENISTO DRIFT', x1 - 8, y0 + 24, 22, '#ecebe6', 130, 'right'); say('LINE 60', x1 - 8, y0 + 72, 24, '#4fd0c8', 110, 'right'); say('ANGLE 20', x1 - 8, y0 + 102, 24, '#f0b6d8', 110, 'right'); say('STYLE 20', x1 - 8, y0 + 132, 24, '#e2c53c', 110, 'right');
  }
  // along the awnings: words of the trade; over the stalls' counters
  [['SIVULUISU RACING', '#ecebe6'], ['TAKAVETO GARAGE', '#e2c53c'], ['VASTAOHJAUS', '#f0b6d8'], ['KUMINPOLTTAJAT', '#9adfe0']].forEach(([w, ink], q) => { const r = CELL.words(q); box(r, '#26272d'); say(w, (r[0] + r[2]) / 2, r[1] + 12, 21, ink, 270); });
  [['GRILLI', '#b94a43'], ['KAHVIO', '#3f7f80']].forEach(([w, ground], q) => { const r = CELL.stall(q); box(r, ground); say(w, (r[0] + r[2]) / 2, r[1] + 14, 25, '#f1efe8', 200); });
  // seven flags of the countries that drive here, plain bands and crosses
  const cross = (r, ground, ink, over) => { box(r, ground); const h = r[3] - r[1]; box([r[0] + 16, r[1], r[0] + 27, r[3]], ink); box([r[0], r[1] + h / 2 - 5.5, r[2], r[1] + h / 2 + 5.5], ink); if (over) { box([r[0] + 19, r[1], r[0] + 24, r[3]], over); box([r[0], r[1] + h / 2 - 2.5, r[2], r[1] + h / 2 + 2.5], over); } };
  const bands = (r, cols, up) => cols.forEach((q, i) => { const n = cols.length; box(up ? [r[0] + (r[2] - r[0]) * i / n, r[1], r[0] + (r[2] - r[0]) * (i + 1) / n, r[3]] : [r[0], r[1] + (r[3] - r[1]) * i / n, r[2], r[1] + (r[3] - r[1]) * (i + 1) / n], q); });
  cross(CELL.nation(0), '#eeeeee', '#2f4f8a'); cross(CELL.nation(1), '#33608f', '#dcc04a'); bands(CELL.nation(2), ['#4a78b8', '#2b2b30', '#eeeeee']); cross(CELL.nation(3), '#b0413f', '#eeeeee', '#2f3f78'); bands(CELL.nation(4), ['#8a3440', '#8a3440', '#eeeeee', '#8a3440', '#8a3440']); bands(CELL.nation(5), ['#eeeeee', '#b8404a']); bands(CELL.nation(6), ['#4f8a5c', '#eeeeee', '#cf7f45'], true);
  box(CELL.ring, '#24252b'); ring(928, 404, 66, 15, '#e2c53c'); say('D', 930, 412, 96, '#e2c53c');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// ---- set down: put(unit, x, z, yaw, first colour, second, y, { tip }) of life.js, sheet(...) of its cloth
export function* layDay({ world, put, cloth, phone, late }) {
  const H = (x, z) => world.heightAt(x, z), tip = (x, z, d = 1.5) => [(H(x + d, z) - H(x - d, z)) / (2 * d), (H(x, z + d) - H(x, z - d)) / (2 * d)];
  // a flat sheet, `w` wide and `h` high round (x, z), its foot at y, looking along yaw
  const face = (x, y, z, yaw, w, h, rect) => cloth.sheet(x, y, z, yaw, 1, 1, (f, g) => [(f - 0.5) * w, g * h], rect, null);
  // the arches, their names on both sides
  const [x, z, yaw] = ARCH, low = Math.min(H(...road(0, -10.1)), H(...road(0, 8.4)), H(x, z));
  put('arch', x, z, yaw, 0, 0, low - 0.05);
  for (const s of [1, -1]) face(x + Math.sin(yaw) * 0.672 * s, low + 5.72, z + Math.cos(yaw) * 0.672 * s, yaw + (s < 0 ? Math.PI : 0), 9.4, 0.88, CELL.arch);
  put('gatearch', GATE[0], GATE[1], GATE[2], 0, 0);
  for (const s of [1, -1]) face(GATE[0] + Math.sin(GATE[2]) * 0.488 * s, H(GATE[0], GATE[1]) + 4.43, GATE[1] + Math.cos(GATE[2]) * 0.488 * s, GATE[2] + (s < 0 ? Math.PI : 0), 3.7, 0.55, [0, 0, 612, 96]);
  yield;
  for (const p of pitches()) {
    for (const t of p.things) {
      if (phone && t.small) continue;
      put(t.name, t.at[0], t.at[1], t.yaw, t.c1, t.c2);
      if (t.words !== undefined) face(t.front[0] + Math.sin(t.way) * 0.02, H(...t.at) + 2.2, t.front[1] + Math.cos(t.way) * 0.02, t.way, 4.6, 0.36, CELL.words(t.words));
    }
    if (late()) yield;
  }
  yield;
  for (const [name, x, z, [wx, wz], c1, c2] of T) {
    const yaw = Math.atan2(wx, wz), y = H(x, z), post = name === 'flood' || name === 'truss' || name === 'startlight' || name === 'screen';
    put(name, x, z, yaw, c1 || 0xffffff, c2, y, post ? undefined : { tip: tip(x, z) });
    const l = Math.hypot(wx, wz), nx = wx / l, nz = wz / l;
    if (name === 'screen') face(x + nx * 0.635, y + 2.68, z + nz * 0.635, yaw, 4.68, 2.7, CELL.screen);
    if (name === 'stall') face(x + nx * 1.1, y + 2.66, z + nz * 1.1, yaw, 3.4, 0.36, CELL.stall(0));
    if (name === 'marquee' && c1 === TEAL) face(x + nx * 2.2, y + 1.94, z + nz * 2.2, yaw, 2.6, 0.28, CELL.stall(1));
    if (late()) yield;
  }
  for (const [x, z, k] of CONES.map((p, k) => [...p, k])) put(k < 3 || k === 7 ? 'conelow' : 'cone', x, z, k);
  for (const [name, a, b, len] of LINES) for (const [p, q] of bays([a, b], len)) {
    const mid = name === 'crowdfence', px = mid ? (p[0] + q[0]) / 2 : p[0], pz = mid ? (p[1] + q[1]) / 2 : p[1];
    put(name, px, pz, Math.atan2(-(q[1] - p[1]), q[0] - p[0]), 0xffffff, 0, H(px, pz), { tip: tip(px, pz) });
  }
  // the drift cloths on the crowd's fence by the stalls, and the sign of the hill
  for (const [k, x] of [[0, 63.4], [1, 72.4], [0, 81.4], [1, 90.4]]) face(x, H(x, 311) + 0.24, 311.38 - (x - 60) * 0.0632, Math.PI - 0.063, 4.4, 0.8, CELL.walls[k]);
  face(-21.6, H(-21.6, 262.6) + 0.9, 262.6, Math.atan2(0.7, -0.7), 1.5, 1.0, CELL.hill);
  yield;
  { const [a, b, len] = STAND, all = bays([a, b], len), w = Math.atan2(-(b[1] - a[1]), b[0] - a[0]); for (const [p, q] of all) put('tier', p[0], p[1], w, 0xffffff, 0, Math.max(H(...p), H(...q)) + 0.12); }
  yield;
  // cloths over the walls inside the long bend: the end of the pit wall and the rail after it, on the side of the course
  {
    let n = 0;
    for (const [run, from, to] of [[RAILS.runs.find((r) => r.fence), 0.86, 1], [RAILS.runs.find((r) => r.from === 175), 0, 0.62]]) {
      const q = run.pts; let a = null, gone = 0;
      for (let i = Math.floor(q.length * from); i < q.length * to; i++) {
        const b = q[i]; if (!a) { a = b; continue; }
        const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 3.6) continue;
        // (outwards: away from the paddock's middle)
        let nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l; if ((a[0] - 95) * nx + (a[1] - 190) * nz < 0) { nx = -nx; nz = -nz; }
        const y0 = H(...a), y1 = H(...b), off = 0.24, w = Math.atan2(nx, nz), left = Math.cos(w) * (b[0] - a[0]) - Math.sin(w) * (b[1] - a[1]) > 0;
        const [p, r, py, ry] = left ? [a, b, y0, y1] : [b, a, y1, y0];
        cloth.quad([p[0] + nx * off, py + 0.12, p[1] + nz * off], [r[0] + nx * off, ry + 0.12, r[1] + nz * off], [r[0] + nx * off, ry + 0.84, r[1] + nz * off], [p[0] + nx * off, py + 0.84, p[1] + nz * off], CELL.walls[n++ % 3 === 2 ? 1 : 0]);
        a = b; if (++gone % 8 === 0 && late()) yield;
      }
    }
  }
  yield;
  // ---- feather flags: [x, z, the way their face looks, design]
  const F = [];
  for (const [fx, fz, k] of [[-1.4, 201.4, 0], [-3.4, 187, 1], [18.4, 292.6, 0], [30.6, 298.4, 1], [69.6, 308.4, 0], [77.6, 308.6, 1], [73.4, 311.8, 0], [58.4, 312.2, 5], [100.6, 309, 2]]) F.push([fx, fz, Math.PI, k]);
  for (const [fx, fz, k] of [[-39.6, 58, 0], [-43.4, 55.8, 1], [-47.2, 53.6, 0], [-51.2, 51.6, 6], [-55.4, 49.4, 2], [-59.4, 47, 4], [-68.2, 38.6, 0], [-71, 34.6, 6], [-73.2, 30.2, 0], [-74.8, 25.4, 6], [-75.6, 20.4, 0]]) F.push([fx, fz, Math.atan2(0.85, -0.5), k]);
  F.push([-39, 27.4, 0.6, 1], [-36.4, 29.6, 0.6, 0], [83.4, 41, -0.95, 2], [80.4, 38.4, -0.95, 2]);
  // (the long row behind the wall by the paddock's gallery, all colours)
  { const w = RAILS.runs.find((r) => r.from === 240).pts; let n = 0, gone = 0; for (let i = w.length - 2; i > 0; i--) { const a = w[i], b = w[i - 1]; gone += Math.hypot(b[0] - a[0], b[1] - a[1]); if (gone < (phone ? 9 : 4.4) || a[1] > 132) continue; gone = 0; F.push([a[0] + 1.35, a[1] - 0.2, -HALF, [0, 2, 3, 1, 4, 6, 5][n++ % 7]]); } }
  let n = 0;
  for (const [fx, fz, w, k] of F) { cloth.feather(fx, H(fx, fz), fz, w + 0.3 * (hash(n, 5) - 0.5), CELL.feather(k % FEATHERS), hash(n++, 3)); if (late()) yield; }
  // the white tower by the paddock's gate, and the row of poles over the straight, a flag on every second one
  { const x = 32.4, z = 146.6, y = H(x, z); put('pole', x - 0.55, z, 0, 0xffffff, 0, y - 3.2); for (const s of [0, Math.PI]) face(x + 0.02 * Math.sin(s), y + 0.5, z + 0.02 * Math.cos(s), s, 1.05, 5, CELL.tower); }
  for (let k = 0; k < POLES.length; k++) { const [x, z] = POLES[k]; put('pole', x, z, 0); if (k % 2) cloth.sheet(x + 0.05, H(x, z), z, -0.42, 6, 3, (f, g) => [f * 1.9, 7.5 + 1.25 * g], CELL.nation(k % 7), hash(k, 8)); }
  for (let k = 0; k < NATIONS.length; k++) { const [x, z] = NATIONS[k]; put('pole', x, z, 0, 0xffffff, 0, H(x, z) - 5.4); cloth.sheet(x + 0.05, H(x, z), z, -0.42, 5, 2, (f, g) => [f * 1.25, 2.6 + 0.82 * g], CELL.nation(k), hash(k, 6)); }
}
