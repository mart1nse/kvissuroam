// What stands beside Biķernieki's tracks as one list: the circuit's plan (tools/riga/bikernieki/plan.py), the rallycross track's
// (tools/riga/bikernieki/rx/plan.py), whose runs are places on the map, not metres along the circuit (a run's fifth figure 1), and the drift course's
// (tools/riga/bikernieki/drift/plan.py).
//
// The three share ground, so some of it comes and goes (Martin, 1 Jan 2027: "the drift track shoudl be open by defaul ... perhaps some creativity needed on
// how to and when change the track frunitture to be event specific"). Each such piece belongs to a set, a run's sixth figure, a thing's too; its boxes are in
// SETS, by no other list. When each set stands: src/world/riga/bikswitch.js. Cut out of the plans here, by place, so that those may be written anew:
//   rx     two walls of the rallycross's bend that lie across the drift course's way into the loop, and the tyres wrapped beside them
//   pit    20 m of the pit wall, where the loop comes back onto the start straight
//   loop   the last of the loop's outer wall, which stands on the start straight itself
import CIRCUIT from './bikernieki-plan.json';
import RALLY from './bikrx-plan.json';
import DRIFT from './bikdrift-plan.json';

const PLAN = { ...CIRCUIT };
for (const k of ['runs', 'things', 'solids']) PLAN[k] = [...CIRCUIT[k], ...RALLY[k], ...DRIFT[k]];

const MOUTH = [3573.7, 3594];                                        // the pit wall's piece, m along the circuit
const PIT = [[7893.6, -1548.2], [7902.2, -1530.7]];                  // and its ends on the map
const near = (x, z, a, b, d) => (x - a) ** 2 + (z - b) ** 2 < d * d;
export const SETS = { rx: [], pit: [], loop: [] };

const runs = [];
for (const run of PLAN.runs) {
  const [kind, side, flat, tall, laid] = run, n = flat.length;
  if (run[5]) runs.push(run);
  else if (kind === 'pitwall' && !laid && flat[0] < MOUTH[0] && flat[n - 2] > MOUTH[1]) {
    const q = (m) => { let i = 0; while (flat[i + 2] < m) i += 2; return flat[i + 1] + (flat[i + 3] - flat[i + 1]) * (m - flat[i]) / (flat[i + 2] - flat[i]); };
    const piece = (a, b) => { const f = [a, q(a)]; for (let i = 0; i < n; i += 2) if (flat[i] > a + 0.5 && flat[i] < b - 0.5) f.push(flat[i], flat[i + 1]); f.push(b, q(b)); return f; };
    runs.push([kind, side, piece(flat[0], MOUTH[0]), tall], [kind, side, piece(MOUTH[0], MOUTH[1]), tall, 0, 'pit'], [kind, side, piece(MOUTH[1], flat[n - 2]), tall]);
  } else if (kind === 'rxwhite' && near(flat[0], flat[1], 7872, -1589, 3)) runs.push([kind, side, flat, tall, laid, 'rx']);
  else if (kind === 'rxwater1' && near(flat[0], flat[1], 7864.6, -1579, 3)) {
    let i = 0;
    while (i < n - 4 && !(flat[i] < 7854.9)) i += 2;
    runs.push([kind, side, flat.slice(0, i + 2), tall, laid, 'rx'], [kind, side, flat.slice(i), tall, laid]);
  } else runs.push(run);
}
PLAN.runs = runs;
PLAN.things = PLAN.things.map((t) => {
  if (t[0] === 'rxwrap' && near(t[1], t[2], 7867.15, -1578.66, 1)) return [t[0], t[1], t[2], t[3], t[4], 'rx'];
  if (t[0] === 'scrape3' && t[1] > PIT[0][0] && t[1] < PIT[1][0] && t[2] > PIT[0][1] && t[2] < PIT[1][1]) return [t[0], t[1], t[2], t[3], t[4], 'pit'];
  return t;
});

// a box [x, z, yaw, half long, half wide, tall] along the pit wall, cut where the piece begins and ends
function cut(s) {
  const [x, z, yaw, hx, hz, tall] = s, c = Math.cos(yaw), n = -Math.sin(yaw), u = PIT.map(([a, b]) => (a - x) * c + (b - z) * n).sort((a, b) => a - b), part = (a, b) => [x + c * (a + b) / 2, z + n * (a + b) / 2, yaw, (b - a) / 2, hz, tall];
  const a = Math.max(-hx, u[0]), b = Math.min(hx, u[1]);
  if (b - a < 0.05) return [s];
  SETS.pit.push(part(a, b));
  return [[-hx, a], [b, hx]].filter(([p, q]) => q - p > 0.05).map(([p, q]) => part(p, q));
}
const solids = [];
for (const s of PLAN.solids) {
  const [x, z, yaw, hx, hz] = s, on = Math.abs((x - PIT[0][0]) * (PIT[1][1] - PIT[0][1]) - (z - PIT[0][1]) * (PIT[1][0] - PIT[0][0])) / 19.5;
  if (hz < 0.3 && on < 0.6 && near(x, z, 7898, -1539, 20) && Math.abs(Math.sin(yaw - Math.atan2(PIT[0][1] - PIT[1][1], PIT[1][0] - PIT[0][0]))) < 0.1) solids.push(...cut(s));
  else if ((hz < 0.1 && hx < 4 && near(x, z, 7867.2, -1595.5, 7)) || (hz < 0.3 && hx < 2.5 && near(x, z, 7859.5, -1583.4, 6.2)) || near(x, z, 7866.55, -1578.94, 0.8)) SETS.rx.push(s);
  else solids.push(s);
}
for (const s of DRIFT.moving) SETS.loop.push(s);
PLAN.solids = solids;
export default PLAN;
