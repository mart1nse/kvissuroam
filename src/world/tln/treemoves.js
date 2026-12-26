// Single map trees by the Pirita-Kose lap moved a little off the road (each with Martin's words). A tree is found by
// where the map put it and set down again `by` metres to the right of the lap's way (away from the road).
//  - Kloostrimetsa tee, the first tree of the row on the right past the Raiduri tyre wall: it stood at the road's
//    edge (Martin, 1 Dec 2026: "move the first tree of them to the right by 1m")
//  - Lükati tee, the S curves before the Lükati bridge: the tree at the apex of the right-hander, at the road's edge
//    (Martin, 1 Dec 2026: "there is a tree in the apex of the corner, move this tree 1m to the right")
import LAP from '../../race/pirita.json';
import TRAM from './tramtrees.json';

const P = LAP.pts;
const MOVES = [{ x: -393.37, z: -615.94, i: 2040, by: 1 }, { x: 352.00, z: 385.25, i: 439, by: 1 }];

export function piritaTreeMoves(world) {
  if (!world.addTreeMove) return;
  const to = MOVES.map(({ x, z, i, by }) => {
    const a = P[i - 2], b = P[i + 2], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l;       // the lap's way; its right is (-tz, tx)
    return { x, z, nx: x - tz * by, nz: z + tx * by };
  });
  world.addTreeMove((x, z) => {
    for (const m of to) if (Math.abs(x - m.x) < 0.05 && Math.abs(z - m.z) < 0.05) return [m.nx, m.nz];
    return null;
  });
}

/** The street trees that stood so near a tram's track that it drove through them (tools/tln/tramlines.py `clear`): [x, z, the new x, z]. */
export function tramTreeMoves(world) {
  world.addTreeMove?.((x, z) => {
    for (const m of TRAM) if (Math.abs(x - m[0]) < 0.08 && Math.abs(z - m[1]) < 0.08) return [m[2], m[3]];
    return null;
  });
}
