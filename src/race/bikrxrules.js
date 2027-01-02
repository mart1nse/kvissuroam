// Biķernieki's rallycross lap (Riga's page; Martin, 27 Dec 2026: "build also the bikernieki rx track. joker not needed"): 1,313 m, tarmac and a pale mix of
// minerals and cement in turn, anticlockwise inside the circuit and over its start line the other way; its first bend goes round the drift loop (2 Jan 2027). Its course is src/race/bikrx.json
// (tools/riga/bikernieki/rx/course.py), its rules the other rallycrosses' (src/race/rxrules.js: from the line to the line, two checkpoints), judged by the
// wheels as Tapa's and Ahvenisto's (src/race/rxwheels.js): two of them over 0.3 m past the line (bikrxrelax.js) +2 s, over 1.3 m +5 s, once in each part of the lap; hidden gates
// every 10 m; the wrong way by metres driven back. It is Riga's room's track 'rx', and its races are driven here ("also shift the race part of
// bikernieki to this smaller track"); the circuit keeps its own timed laps.
import RX from './bikrx.json';
import { rxRules } from './rxrules.js';
import { BIKRX_RELAX } from './bikrxrelax.js';

// the least lap believed: a pace nobody drives (tools/race/pace-geometric.mjs bikrx: 27.7 s) and three tenths more, as every other lap's
export const BIKRX_LAP_MIN = 28000;
// the inside of each bend by course point (left 1, right -1), read off the course's own line
export const BIKRX_BENDS = [[56, 88, 1], [92, 136, -1], [310, 346, 1], [462, 516, 1], [536, 614, -1], [638, 658, 1], [818, 886, 1], [952, 992, -1], [1086, 1116, -1], [1162, 1270, 1]];
export const BIKRX_RX = rxRules(RX, { lapMin: BIKRX_LAP_MIN, bends: BIKRX_BENDS, wheels: { free: 0.3, step: 1, two: true, relax: BIKRX_RELAX }, spawn: RX.spawn, spawnAhead: 8, finOutL: 1.5, finOutR: 1.5 });

// Whether a car at x, z looks the way the rallycross goes, on it or a step beside it. The two tracks of Biķernieki share the start line and some 200 m of
// road, driven the opposite ways, so the way a car looks says which of them it is on (the online list's tag on the page and in the room: worker/index.js)
export function bikRxWay(x, z, yaw) {
  if (!BIKRX_RX.inBox(x, z)) return false;
  const w = BIKRX_RX.where(x, z, -1);
  if (w.out > 4) return false;
  const P = BIKRX_RX.P, a = P[w.i], b = P[(w.i + 4) % P.length];
  return Math.sin(yaw) * (b[0] - a[0]) - Math.cos(yaw) * (b[1] - a[1]) > 0;
}
