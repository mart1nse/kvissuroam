// Ahvenisto's rallycross lap (Hämeenlinna's page; Martin, 25 Dec 2026, with a 3D model of the course: "ahevinsto rallycross layout"):
// 890 m, tarmac and gravel in turn, clockwise as the circuit, over the circuit's own line. Its course is src/race/ahvrx.json
// (tools/fin/ahvenisto-rx.py), its rules the other rallycrosses' (src/race/rxrules.js: the lap from the line to the line, two
// checkpoints), judged by the wheels as Tapa's (src/race/rxwheels.js): all four over 0.5 m past an edge +2 s, over 1.5 m +5 s,
// hidden gates every 10 m, the wrong way by metres driven back. Where Martin drew a line further out (ahvrxrelax.js) the metres are
// counted from that line. It is Hämeenlinna's room's track 'rx', as those are their rooms'.
//
// The course was made from "Ahvenisto Race Circuit - Rallycross Track" by Timo Korkalainen (May 2023, CC BY 4.0), its line, its
// widths and what each stretch is of; the credit is in ahvrxline.json, shown over the course's lap times (board.js) and in the garage's line of sources (main.js).
import TX from './ahvrx.json';
import { rxRules } from './rxrules.js';
import { AHVRX_RELAX } from './ahvrxrelax.js';

// the least lap believed (128 km/h all the way round; the geometric least, tools/race/pace-geometric.mjs, is 17 s, a quick lap some 40)
export const AHVRX_LAP_MIN = 25000;
// the inside of each bend by course point (left 1, right -1), read off the course's own line
export const AHVRX_BENDS = [[55, 75, 1], [127, 162, -1], [186, 212, 1], [260, 311, -1], [425, 435, -1], [641, 674, 1], [709, 767, -1], [798, 838, -1]];
// the RALLYCROSS button's spot: at the last bend's end, 123 m before the line, left of the course's middle and facing down the straight, as he stood in
// his picture (Martin, 26 Dec 2026: "rallycross (a bit further back than now)"; 26 m further on until then)
export const AHVRX_SPAWN = 823;
export const AHVRX_RX = rxRules(TX, { lapMin: AHVRX_LAP_MIN, bends: AHVRX_BENDS, wheels: { free: 0.5, step: 1, relax: AHVRX_RELAX }, spawn: AHVRX_SPAWN, spawnAhead: 50, spawnLeft: 3.6, finOutL: 2, finOutR: 2 });
