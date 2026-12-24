// Vantaa's kart track lap (Helsinki's page with ?fin=1; Martin, 24 Dec 2026: "Vantaa kart track. It is situated right beside the
// airport ... It has elevation changes and nice scenery"): 1,286 m of tarmac anticlockwise, its course src/race/vantaa.json
// (tools/hel/vantaa/course.py), its rules the rallycross's (src/race/rxrules.js: the lap from its own line, two checkpoints),
// judged by the wheels (src/race/rxwheels.js) with Rapla's KART's limits: all four wheels over 0.2 m past the white line +2 s,
// over 1.2 m +5 s, the worst once in each part of the lap; hidden gates every 10 m; the wrong way by metres driven back.
// It is Helsinki's room's track 'rx', as that is Pärnu's, Rapla's and Tallinn's. A car starts on the rolling start's lane,
// 56 m before the line, facing it.
import VK from './vantaa.json';
import { rxRules } from './rxrules.js';

// the least lap believed: a pace nobody drives (tools/race/pace-geometric.mjs: 30.6 s) and three tenths more, as every other lap's
export const VANTAA_LAP_MIN = 39800;
// the inside of each bend by course point (left 1, right -1), read off the course's own line
export const VANTAA_BENDS = [[52, 150, 1], [164, 212, -1], [248, 290, -1], [360, 385, -1], [524, 562, 1], [568, 577, -1], [581, 592, 1], [696, 754, -1], [771, 779, 1],
  [941, 963, -1], [979, 996, -1], [1037, 1064, -1], [1069, 1096, -1], [1102, 1162, 1], [1198, 1223, -1]];
export const VANTAA_SPAWN = 1230;
export const VANTAA_RX = rxRules(VK, { lapMin: VANTAA_LAP_MIN, bends: VANTAA_BENDS, wheels: { free: 0.2, step: 1 }, spawn: VANTAA_SPAWN, finOutL: 1, finOutR: 1 });
