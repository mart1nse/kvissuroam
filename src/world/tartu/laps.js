// Whether a place is within r metres of one of Tartu's five timed laps (Toomemägi, Majoraadi, the drag strip, the ERM jump's landing ground, the Vanamõisa ringrada): asked
// for every street as the page starts (bareedges.js) and once a frame by what is laid near the car (src/world/townfine.js), so it goes over plain lists.
import TRACK from '../../race/track.json';
import STAGE from '../../race/raadi.json';
import DRAG from '../../race/dragpath.json';
import ERMLAND from '../../race/ermland.json';
import VANA from '../../race/vanamoisa.json';

const C = 32, cell = (i, j) => (i + 4096) * 8192 + j + 4096;
const grid = new Map();                          // (a square of 32 m: its points of the laps, x, z, ...)
for (const { pts } of [TRACK, STAGE, DRAG, ERMLAND, VANA]) {
  for (let i = 0; i < pts.length; i += 4) {
    const k = cell(Math.floor(pts[i][0] / C), Math.floor(pts[i][1] / C)), a = grid.get(k);
    if (a) a.push(pts[i][0], pts[i][1]); else grid.set(k, [pts[i][0], pts[i][1]]);
  }
}

export function nearLap(x, z, r) {
  const i1 = Math.floor((x + r) / C), j0 = Math.floor((z - r) / C), j1 = Math.floor((z + r) / C);
  for (let i = Math.floor((x - r) / C); i <= i1; i++) {
    for (let j = j0; j <= j1; j++) {
      const a = grid.get(cell(i, j));
      if (a) for (let k = 0; k < a.length; k += 2) { const dx = a[k] - x, dz = a[k + 1] - z; if (dx * dx + dz * dz < r * r) return true; }
    }
  }
  return false;
}
