// The Biķernieki speedway's timed lap (Riga, ?riga=1&city=riga; Martin, 27 Dec 2026: "build also the speedway track. go frame by frame and all in
// blender"): 383 m of red shale anticlockwise round the grass, its course src/race/speedway.json (tools/riga/speedway/course.py), its rules the
// rallycross's (src/race/rxrules.js), judged by the wheels (src/race/rxwheels.js): two of them over the white line along the grass by more than
// 0.2 m +2 s (Martin, 30 Dec 2026; all four until then), all four by over 1.2 m +5 s, the worst once in each part of the lap; the wrong way by metres driven back. On the outside stands the fence.
// It is Riga's room's track 'speed', beside the circuit's 'toome'. A car starts 45 m before the tapes, facing them round the bend.
import SW from './speedway.json';
import { rxRules } from './rxrules.js';

export const SPEED_TRACK = 'speed';
// the least lap believed: 104 km/h all the way round the white line; a robot takes 24.8 to 29.4 s (tools/riga/speedway/README.md, "The lap")
export const SPEED_LAP_MIN = 11500;
export const SPEED_RX = rxRules(SW, { lapMin: SPEED_LAP_MIN, bends: [[80, 215, 1], [262, 397, 1]], wheels: { free: 0.2, step: 1, edge: [1, 0.2] }, spawn: SW.spawn, spawnAhead: 8 });
