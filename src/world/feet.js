// Where things meet the ground (Martin, 22 Dec 2026, of the ideas from Strada Passo Sera: "Do 1 2 5 6 7 8"; behind ?fin=1 in every
// city, `?feet=0` without; the look's `feet` SHADE AT THINGS' FEET). A tree, a hedge, a fence or a post stood in the ground as if
// set down on a cloth: the same lawn right up to the stem. Now the ground knows how far the nearest of them is, as it has always
// known of the walls, and its program (terrain.js, FEET) lays there what a real one has: shade in the corner, bare earth and old
// leaves round a stem, the grass longer where no mower comes, a line of dirt along a wall on the pavement.
//  - It is a channel of the ground's mask that nothing used (a texel a metre, 0 at the thing to 255 from 2.2 m on, the walls' own
//    measure): no picture, program, drawing or read of a picture more away from such a place; two reads of the noise at one.
//  - Written once, when the square's mask is made in the work queue, from the lists the square came with. What comes by another
//    file (the measured garden fences of Pärnu and Rapla, the lamps and signs) says so with `feetBy(fn)`, and with
//    `feetCame(fn)` when the file is in: the squares made before it, those round the start, get its things then (not a phone's,
//    whose page has let the mask go by then). Nothing the car meets.
import { GROUND_FEET } from '../city.js';
import { BUSH, FENCE, cells, stems, stretch } from './groundmask.js';

export const FEET = { value: GROUND_FEET ? 1 : 0 };
const more = [];
// fn(sector, line): line(ax, az, bx, bz, half) for each thing that stands in the square, `half` its half thickness (m)
export function feetBy(fn) { if (GROUND_FEET) more.push(fn); }
let again = null;
export function feetCame(fn) { again?.(fn); }
export function onFeetCame(f) { again = f; }                // (terrain.js: over the squares whose mask is up)

const LOT = 600;
// The square's own things into `px` (RGBA, `n` a side, a metre each), some hundreds at a time; `late` as jobs.late, `lost` true when
// the square has gone meanwhile.
export function* feetSteps(s, px, n, res, late, lost) {
  if (!GROUND_FEET || n !== Math.round(s.x1 - s.x0)) return;
  const nt = s.trees ? s.trees.length / 6 : 0;
  for (let i = 0; i < nt; i += LOT) { stems(s.trees, px, n, s.x0, s.z0, i, Math.min(nt, i + LOT)); if (late()) { yield; if (lost()) return; } }
  for (const [list, half] of [[s.bushes, BUSH], [s.fences, FENCE]]) {
    const m = list ? list.length / 3 : 0;
    for (let i = 0; i < m; i += LOT) { cells(list, px, n, s.x0, s.z0, res, half, i, Math.min(m, i + LOT)); if (late()) { yield; if (lost()) return; } }
  }
  const line = (ax, az, bx, bz, half) => stretch(px, n, s.x0, s.z0, ax, az, bx, bz, half);
  for (const fn of more) { fn(s, line); if (late()) { yield; if (lost()) return; } }
}
// The same for the background worker (groundworker.js), which draws them in itself: copies of the square's lists, and what the
// others say as five numbers each. Null without.
export function feetFor(s, n, res) {
  if (!GROUND_FEET || n !== Math.round(s.x1 - s.x0)) return null;
  const l = [];
  const line = (ax, az, bx, bz, half) => { if (Math.max(ax, bx) > s.x0 - 3 && Math.min(ax, bx) < s.x1 + 3 && Math.max(az, bz) > s.z0 - 3 && Math.min(az, bz) < s.z1 + 3) l.push(ax, az, bx, bz, half); };
  for (const fn of more) fn(s, line);
  return { res, trees: s.trees?.slice(), bushes: s.bushes?.slice(), fences: s.fences?.slice(), lines: Float32Array.from(l) };
}
