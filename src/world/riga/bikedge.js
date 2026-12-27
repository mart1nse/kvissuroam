// What each wheel is on beside Biķernieki's two tracks, to the centimetre at the tarmac's edge and on the kerbs (src/race/trackedge.js).
import { trackEdge } from '../../race/trackedge.js';
import { SURFACE } from '../data.js';

// T: the track (biktrack.js); runs: its kerbs; joined(x, z): other tarmac there, so beside it the map answers
export function exactEdge(world, T, runs, joined) {
  const { N, P, HW, RX, RZ, BOX, border } = T, join = { 1: new Uint8Array(N), '-1': new Uint8Array(N) };
  for (const side of [1, -1]) for (let i = 0; i < N; i++) for (const d of [0.6, 1.6, 3]) { const [x, z] = border(i * 2, side, d); if (joined(x, z)) join[side][i] = 1; }
  const edge = trackEdge({ P, HW, NORM: P.map((p, i) => [RX[i], RZ[i]]) }, (s, side) => border(s * 2, side), Array.from({ length: N * 2 }, (_, k) => k / 2), runs, { edge: 0.02, out: 3.6, keep: (i, side) => join[side][i] === 1 });
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s > SURFACE.GRAVEL || x < BOX[0] || x > BOX[2] || z < BOX[1] || z > BOX[3]) return s;
    const e = edge.at(x, z);
    if (e < 0 || e === s || (e === 0 && s === SURFACE.GRAVEL)) return s;        // (gravel beside the track is the map's)
    if (y !== undefined && y - this.heightAt(x, z) > 0.9) return s;
    return e === 0 && joined(x, z) ? s : e;
  };
}
