// The two turns that lead away from Ahvenisto's drift layout (Martin, 26 Dec 2026: "if i continue straight after the first corner and do not
// turn onto the left drift additional small loop/corner, then drift score falls away and regular cuircuit lapping is going on"): on
// along the circuit where the layout leaves it for the loop, and left onto the rallycross's second gravel on the climb. The circuit is
// never more than 38 m from the loop and runs over the layout's finish, so until then a car that had slid in the first bend and driven on was
// taken for one that had come round the loop, and its score was saved. The page (ahvdriftlap.js) and the judge, there and on the server
// (ahvdriftrun.js), ask the same question: has the car gone so far along another road than the layout's?
import LAP from './ahvenisto.json';
import { AHVRX_RX as RX } from './ahvrxrules.js';

const OFF = 10;                           // m from the layout's middle line, whose road is 6 m to a side at the most: on it no more
const ROAD = [290, 333], WIDE = 3;        // the circuit's points beside the loop (a wall between them all the way), m past its edge that are still on it
const GRAVEL = [500, 625];                // the rallycross's own gravel beside the climb, by its points
const SURE_ROAD = 12, SURE_GRAVEL = 40;   // m along it (gravel slid over, or crossed aslant on the way back, is no turn)

const at = { i: 0, d: 0 };
function nearest(P, [from, to], x, z) {
  let best = Infinity;
  for (let i = from; i <= to; i++) { const p = P[i], ex = x - p[0], ez = z - p[1], d = ex * ex + ez * ez; if (d < best) { best = d; at.i = i; } }
  at.d = Math.sqrt(best);
  return at;
}
const onward = (P, i, dx, dz) => dx * (P[i + 1][0] - P[i - 1][0]) + dz * (P[i + 1][1] - P[i - 1][1]) > 0;

// One car's way: step() with each move (dx, dz) to a place d m from the layout's middle line; true from the moment it has turned off
export function otherTurn() {
  let road = 0, gravel = 0;
  return {
    reset() { road = gravel = 0; },
    step(x, z, dx, dz, d) {
      if (!(d > OFF)) { road = gravel = 0; return false; }
      const m = Math.sqrt(dx * dx + dz * dz);
      nearest(LAP.pts, ROAD, x, z);
      if (at.d < LAP.hw[at.i] + WIDE && onward(LAP.pts, at.i, dx, dz)) road += m;
      else {
        const i = nearest(RX.P, GRAVEL, x, z).i, off = (x - RX.P[i][0]) * RX.NX[i] + (z - RX.P[i][1]) * RX.NZ[i];
        if (at.d < 12 && off < RX.WL[i] && -off < RX.WR[i] && onward(RX.P, i, dx, dz)) gravel += m;
      }
      return road > SURE_ROAD || gravel > SURE_GRAVEL;
    },
  };
}
