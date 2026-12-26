// Pärnu, Rapla and Tallinn's outskirts lose the pale line painted along a street's edge for a kerb, as Tartu did with its houses (src/world/tartu/bareedges.js): a kerb is a
// measured stone there, and where a street has none its tarmac breaks off into the grass (src/world/roadwear.js), which a painted line beside it denied. Not round a timed lap,
// where no edge breaks either, nor on the highways, which have a white line there in truth. Asked as a map square's roads are painted (src/world/roadtex.js).
import { CITY } from '../../city.js';
import { ROAD_WEAR } from '../roadwear.js';

const SIGNED = new Set(['Põhimaantee', 'Tugimaantee']), M = 60;
// (the boxes round the laps: the Audru circuit with its rallycross; KART with SUPERMOTO; Pirita-Kose with the velodrome, Tapa's autocross)
const LAPS = { parnu: [[-315, -162, 329, 592]], rapla: [[-106, -155, 144, 111]], tallinn: [[-1108, -626, 1278, 496], [13132, 3262, 13568, 3649]] }[CITY];

/** Whether a road of the map's goes without the painted kerb. */
export function bareStreet(r) {
  if (!LAPS || !ROAD_WEAR || SIGNED.has(r.type)) return false;
  if (r.bare === undefined) {
    r.bare = !LAPS.some(([x0, z0, x1, z1]) => {
      let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity;
      for (const p of r.pts) { a = Math.min(a, p[0]); c = Math.max(c, p[0]); b = Math.min(b, p[1]); d = Math.max(d, p[1]); }
      return a < x1 + M && c > x0 - M && b < z1 + M && d > z0 - M;
    });
  }
  return r.bare;
}
