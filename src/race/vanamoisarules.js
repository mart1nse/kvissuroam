// The Vanamõisa ringrada's lap (Martin, 2 Jan 2027: "this would be a new track in Tartu ... lets call it vanamõisa ringrada"): the road
// circuit of 1959 to 1965 east of Tartu, 4.34 km anticlockwise. The start straight towards Luunja, Vanamõisa kurv, Ringraja tee, over
// the fields and road 45, Põvvatu kurv, the field road, the Jüriöö S, Linna kurv. It is Tartu's room's track 'rx', as the second tracks of
// the other cities are; judged by the wheels (src/race/rxwheels.js): all four of them 0.3 m past the tarmac's edge +2 s, over 1.3 m +5 s, the
// worst once in each part of the lap; a hidden gate every 10 m; the wrong way by metres driven back. The line is where the programme of
// 1959 has START-FINIŠ, on the straight after Linna kurv; a car starts 210 m before it, out of that bend.
import { COURSE } from './vanamoisacourse.js';
import { rxRules } from './rxrules.js';

// the least lap believed: a pace nobody drives (30 m/s2 whichever way, 95 m/s at most, as tools/race/pace-geometric.mjs: 50.7 s) and three tenths more, as
// every other lap's; a fast road car is some 1:45 to 2:00 round it
export const VANAMOISA_LAP_MIN = 66000;
// the inside of each bend by metres of the lap (left 1, right -1), read off the course's own line
export const VANAMOISA_BENDS = [[571, 591, -1], [1368, 1387, -1], [1509, 1619, 1], [1868, 1947, 1], [2246, 2311, 1], [2772, 2837, 1], [3048, 3064, -1], [3184, 3261, 1],
  [3319, 3391, 1], [3631, 3672, -1], [3756, 3833, 1], [3844, 3953, -1], [4022, 4068, 1]];
export const VANAMOISA_SPAWN = 4130;
const RULES = rxRules(COURSE, { lapMin: VANAMOISA_LAP_MIN, bends: VANAMOISA_BENDS, wheels: { free: 0.3, step: 1 }, spawn: VANAMOISA_SPAWN, finOutL: 1, finOutR: 1 });
// The course goes round fields and two villages, so its box says nothing about who is on it: `inBox` is the ground within 45 m of the road
// (and m more), which is what everybody asks it for (the lap's panel, H, the glowing edges, the line on the map).
const { P, N } = RULES, B = P.reduce((b, [x, z]) => [Math.min(b[0], x), Math.min(b[1], z), Math.max(b[2], x), Math.max(b[3], z)], [1e9, 1e9, -1e9, -1e9]);
function inBox(x, z, m = 0) {
  const r = 45 + m;
  if (!(x > B[0] - r && x < B[2] + r && z > B[1] - r && z < B[3] + r)) return false;
  for (let i = 0; i < N; i += 10) { const dx = P[i][0] - x, dz = P[i][1] - z; if (dx * dx + dz * dz < r * r) return true; }
  return false;
}
export const VANAMOISA_RX = { ...RULES, inBox };
