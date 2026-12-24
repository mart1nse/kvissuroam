// Tartu's streets lose the pale line painted along their edges for a kerb (24 Dec 2026; Martin: "would it be possible to add the blender look
// with correct facades to everywhere in the map in tartu"). Where a street has a kerb it is a measured stone of its own (tools/tartu/kerbs.py, the
// whole map's since that day, src/world/hml/walks.js); where it has none, as in most villages and gardens' streets, its tarmac ends in the
// grass, a drive or a yard, and no line runs over the mouth of a side street. Not within 60 m of a lap, whose kerbs are as they were and
// not measured, nor on the highways, which have a white line there in truth.
import { nearLap } from './laps.js';

const NEAR = 60, SIGNED = new Set(['Põhimaantee', 'Tugimaantee']);

export function bareEdges(vectors) {
  for (const r of vectors.roads) {
    if (r.noKerb || SIGNED.has(r.type) || r.w < 4.5) continue;
    let near = false;
    for (let i = 1; i < r.pts.length && !near; i++) {
      const [ax, az] = r.pts[i - 1], [bx, bz] = r.pts[i], n = Math.ceil(Math.hypot(bx - ax, bz - az) / 25) || 1;
      for (let k = 0; k <= n && !near; k++) near = nearLap(ax + ((bx - ax) * k) / n, az + ((bz - az) * k) / n, NEAR);
    }
    if (!near) r.noKerb = 1;
  }
}
