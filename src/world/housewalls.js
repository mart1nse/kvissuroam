// What the houses near the car tell of their walls while their parts are laid (src/world/tartu/houseparts.js, src/world/hml/houseparts.js), for
// what grows on them (src/world/fin/creeper.js). Nothing is worked out where nobody asks (`grown` null: every city but Hämeenlinna and Helsinki, and Estonia's with EE_MORE).
//   grown(key, walls)   the walls of one house something is to grow on: { x, z, ux, uz, nx, nz, L, top, y0, holes, seed, kind, full, house: true }
//   asked               the houses told of already, by key
//   wait                what was told before anybody listened
import { EE_MORE, HEL, HML, NEW_LOOK, PARNU, RAPLA, TALLINN } from '../city.js';

const on = (HML || HEL || EE_MORE) && NEW_LOOK && !(typeof location !== 'undefined' && /[?&](creeper|nature)=0/.test(location.search));
export const WALLS = { grown: on ? (key, walls) => { WALLS.wait.push([key, walls]); } : null, asked: new Set(), wait: [] };

// Old brick and stone the creeper is at home on, x, z, m and how many times as likely there: Hämeenlinna's castle and the prison by it, the mill's
// yard at Verkatehdas, the old barracks; Helsinki's gasworks and power station at Suvilahti (beside the circuit of 1997), the harbour's stores on
// Katajanokka, the cable factory, the works at Arabia and by the old rapids.
// Tartu's old university quarter and the brewery's side of Tähtvere, Supilinn and Karlova; Tallinn's upper town and its walls, Telliskivi, Rotermann's and Noblessner's works, Kopli; Pärnu's
// old town and its villas by the beach; Rapla's church and manor side.
const EE_HOME = TALLINN ? [-6060, 3010, 330, 2.5, -6560, 2720, 330, 3, -5060, 2820, 170, 3, -6560, 1300, 260, 2.5, -9300, 300, 420, 2] : PARNU ? [2850, 2000, 300, 2.5, 2800, 2900, 420, 2.2] : RAPLA ? [-2750, 1850, 300, 2.6] : [1130, 2800, 330, 2.4, 1010, 2330, 330, 2, 1700, 4150, 420, 1.8];
const HOME = EE_MORE ? EE_HOME : HML ? [2219, 79, 260, 4, 2769, 1449, 220, 4, 1777, -468, 380, 3] : [1627, 8061, 330, 4, 1298, 10279, 330, 2.5, -2325, 10701, 240, 3, 1862, 5650, 260, 3, 2078, 4765, 240, 3];
const FEW = HML ? 1.9 : EE_MORE ? 1.3 : 1;      // (Hämeenlinna's centre is of younger houses: more of its old ones, or a street has none)

const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
/** One house: its walls W ({ ax, az, ux, uz, L, top }), the height they count from; `like(w)`: how likely one is grown over (0 to 1); `holes(w, out)`: its windows and doors as u0, u1, v0, v1, ... */
export function wallsOf(x, z, y0, W, like, holes) {
  const key = `${x.toFixed(1)}_${z.toFixed(1)}`;
  if (WALLS.asked.has(key)) return;
  WALLS.asked.add(key);
  // (streets of it and streets without: in some parts of a town every third old house, in others none)
  const here = part(Math.floor(x / 170), Math.floor(z / 170));
  let much = (here < 0.3 ? 0.5 : here < 0.75 ? 1.2 : 2.2) * FEW;
  for (let q = 0; q < HOME.length; q += 4) if (Math.hypot(x - HOME[q], z - HOME[q + 1]) < HOME[q + 2]) much = HOME[q + 3];
  const list = [], kind = part(x, z) < 0.55 ? 'ivy' : 'creeper';
  for (let i = 0, j; i < W.length; i = j) {
    // (a front the map has in several pieces, one on after another within a few centimetres of a line, is one wall)
    const w = W[i], ex = w.ax + w.ux * w.L, ez = w.az + w.uz * w.L; let X = ex, Z = ez, top = w.top, most = like(w), min = most;
    for (j = i + 1; j < W.length; j++) {
      const v = W[j], bx = v.ax + v.ux * v.L, bz = v.az + v.uz * v.L, l = Math.hypot(bx - w.ax, bz - w.az) || 1;
      if (Math.abs(v.ax - X) + Math.abs(v.az - Z) > 0.3 || Math.abs(v.top - top) > 0.5 || Math.abs((X - w.ax) * (bz - w.az) - (Z - w.az) * (bx - w.ax)) / l > 0.12 || v.ux * w.ux + v.uz * w.uz < 0.98) break;
      const k = like(v); if (k > most) most = k; if (k < min) min = k;
      if (v.top < top) top = v.top;
      X = bx; Z = bz;
    }
    const L = Math.hypot(X - w.ax, Z - w.az) || 1, ux = (X - w.ax) / L, uz = (Z - w.az) / L;
    if (L < 2.6 || top < 2.6 || list.length > 1 || !min || part(w.ax * 0.7, w.az * 0.9) > most * much) continue;
    const out = [], one = [];
    for (let k = i; k < j; k++) { const v = W[k], u = (v.ax - w.ax) * ux + (v.az - w.az) * uz; one.length = 0; holes(v, one); for (let q = 0; q < one.length; q += 4) out.push(one[q] + u, one[q + 1] + u, one[q + 2], one[q + 3]); }
    list.push({ x: w.ax, z: w.az, ux, uz, nx: -uz, nz: ux, L: Math.min(L, 26), top: Math.min(top, 15), y0, holes: out, seed: part(w.az, w.ax), kind, full: 0.3 + 0.7 * part(w.ax, 4.4), house: true });
  }
  if (list.length) WALLS.grown(key, list);
}
