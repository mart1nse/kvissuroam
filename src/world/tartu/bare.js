// The walls of Tartu's houses a landmark's own Blender model stands in for (landmarks.js), on a page with TOOME_PREVIEW
// alone: they are not drawn (houses.js asks `bareTo`), so a window can stand as deep in the model as it does in the house. The
// car meets the map's walls as it did. Should a landmark's file not come, the place's own painted fronts cover them (`came`).
import { HEL_PREVIEW, TOOME_PREVIEW } from '../../city.js';

// a, b: a wall's ends on the map (x, z), left to right as seen from the street; y: the height it is bare up to
export const BARE = {
  playtech: [
    [1565.8, 3100.2, 1560.5, 3105.15, 23.5], [1560.5, 3105.15, 1577.95, 3123.4, 24.5], [1577.95, 3123.4, 1585.55, 3118.4, 24.5],
    [1585.55, 3118.4, 1590.75, 3127.25, 24.5], [1590.75, 3127.25, 1613.55, 3104.05, 24.5],
  ],
  tyymian: [[1284.35, 2468.75, 1248.5, 2483.25, 22.3], [1291.45, 2486.2, 1284.4, 2468.75, 22.0], [1264.6, 2497.1, 1291.45, 2486.2, 21.8]],
  seb: [[1547.35, 3168.25, 1572.65, 3147.95, 30.9], [1572.65, 3147.95, 1551.8, 3125.0, 30.9], [1528.85, 3145.2, 1547.35, 3168.25, 30.9], [1551.8, 3125.0, 1530.15, 3101.3, 31.1]],
  coop: [[-8333.4, 14063.85, -8320.25, 14050.15, 38.3]],        // (Rõngu's, src/world/rongu/marks.js)
};
// whether a landmark's file came: undefined while it is on its way
export const came = {};

// Helsinki's landmarks bring their own (src/world/hel/plan.json, handed over by src/world/hel/marks.js before a square is built), hundreds of them, so they are
// kept by squares of 64 m: [x0, z0, x1, z1, y]
const CELL = 64, cells = new Map(), at = (x, z) => Math.floor(x / CELL) * 4096 + Math.floor(z / CELL);
export function addBare(lines) {
  for (const w of lines) {
    const n = Math.ceil(Math.hypot(w[2] - w[0], w[3] - w[1]) / 16);
    for (let i = 0; i <= n; i++) {
      const k = at(w[0] + ((w[2] - w[0]) * i) / n, w[1] + ((w[3] - w[1]) * i) / n), a = cells.get(k);
      if (!a) cells.set(k, [w]); else if (a[a.length - 1] !== w) a.push(w);
    }
  }
}
const NONE = [];

// how high up the wall from (x0, z0) to (x1, z1) is not drawn, -1 where all of it is
export function bareTo(x0, z0, x1, z1) {
  if (HEL_PREVIEW) return along(cells.get(at((x0 + x1) / 2, (z0 + z1) / 2)) || NONE, x0, z0, x1, z1, 1.5);
  if (!TOOME_PREVIEW) return -1;
  for (const file in BARE) { const y = along(BARE[file], x0, z0, x1, z1, 0.3); if (y >= 0) return y; }
  return -1;
}

// the first of these lines that the wall lies along, no further than `off` m from it: its height, or -1
function along(lines, x0, z0, x1, z1, off) {
  for (const w of lines) {
    const L = Math.hypot(w[2] - w[0], w[3] - w[1]), ux = (w[2] - w[0]) / L, uz = (w[3] - w[1]) / L;
    const s0 = (x0 - w[0]) * ux + (z0 - w[1]) * uz, s1 = (x1 - w[0]) * ux + (z1 - w[1]) * uz;
    if (s0 > -0.4 && s1 < L + 0.4 && s1 > s0 && Math.abs((x0 - w[0]) * uz - (z0 - w[1]) * ux) < off && Math.abs((x1 - w[0]) * uz - (z1 - w[1]) * ux) < off) return w[4];
  }
  return -1;
}
