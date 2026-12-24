// Tartu's streets lose the pale line painted along their edges for a kerb (24 Dec 2026; Martin: "would it be possible to add the blender look
// with correct facades to everywhere in the map in tartu"). Where a street has a kerb it is a measured stone of its own (tools/tartu/kerbs.py, the
// whole map's since that day, src/world/hml/walks.js); where it has none, as in most villages and gardens' streets, its tarmac ends in the
// grass, a drive or a yard, and no line runs over the mouth of a side street. Not within 60 m of a lap, whose kerbs are as they were and
// not measured, nor on the highways, which have a white line there in truth.
import TRACK from '../../race/track.json';
import STAGE from '../../race/raadi.json';
import DRAG from '../../race/dragpath.json';
import ERMLAND from '../../race/ermland.json';

const NEAR = 60, C = 32, SIGNED = new Set(['Põhimaantee', 'Tugimaantee']);
const cell = (x, z) => (Math.floor(x / C) + 4096) * 8192 + Math.floor(z / C) + 4096;

export function bareEdges(vectors) {
  const laps = new Map(), R = Math.ceil(NEAR / C);
  for (const { pts } of [TRACK, STAGE, DRAG, ERMLAND]) for (let i = 0; i < pts.length; i += 4) { const k = cell(pts[i][0], pts[i][1]); if (laps.has(k)) laps.get(k).push(pts[i]); else laps.set(k, [pts[i]]); }
  const by = (x, z) => {
    for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) for (const p of laps.get(cell(x + i * C, z + j * C)) || []) if ((p[0] - x) ** 2 + (p[1] - z) ** 2 < NEAR * NEAR) return true;
    return false;
  };
  for (const r of vectors.roads) {
    if (r.noKerb || SIGNED.has(r.type) || r.w < 4.5) continue;
    let near = false;
    for (let i = 1; i < r.pts.length && !near; i++) {
      const [ax, az] = r.pts[i - 1], [bx, bz] = r.pts[i], n = Math.ceil(Math.hypot(bx - ax, bz - az) / 25) || 1;
      for (let k = 0; k <= n && !near; k++) near = by(ax + ((bx - ax) * k) / n, az + ((bz - az) * k) / n);
    }
    if (!near) r.noKerb = 1;
  }
}
