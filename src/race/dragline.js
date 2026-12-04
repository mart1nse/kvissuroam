// The drag strip's worn lanes (a light band a lane since 3 Dec 2026) and its tyre marks (Martin 2 Dec 2026: "the first round of the drag strip darkened ideal
// line and the skid marks. use also the crash and spin tyre tracks over all the track"): made from the strip's logged
// runs (src/race/laplines.js DRAG_HOUR) by `python3 tools/race/lap-line-bake.py drag bake` into public/data/drag-line.json
// along an open line down the strip (src/race/dragpath.json), drawn as the laps' lines are (src/race/lapline.js).
// Only a page with the strip (?drag=1) fetches it, and all of it (three stretches) is built in the work queue as the
// car comes within a kilometre, so nothing of it is built during a run. ?pline=0 leaves it out.
import PATH from './dragpath.json';
import { createLapLine } from './lapline.js';
import { groundLook, groundLift, LOOK } from '../world/groundlook.js';

export function createDragLine(group, world) {
  // the runway's tarmac takes the wear as rubber; the grass beside it (a run that left the runway) as worn soil
  const GRID = [LOOK.GRASS, LOOK.PAVED, LOOK.GRAVEL, LOOK.DIRT, 0];
  const look = (x, z) => groundLook(x, z) || GRID[world.surfaceAt(x, z)] || 0;
  let lx = NaN, lz = NaN, h = 0, g = 0, waited = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    for (let k = 0; k < 4; k++) {
      const l = look(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (l === LOOK.PAVED || l === LOOK.SETTS) h += 0.25; else if (l === LOOK.GRASS || l === LOOK.GRAVEL || l === LOOK.DIRT) g += 0.25;
    }
  };
  const line = createLapLine(group, {
    lap: PATH, url: `${import.meta.env.BASE_URL}data/drag-line.json`, label: 'drag line',
    // (1 cm over the runway with lapline's own 2.5 cm, depth-tested 1.5 cm higher, not 10: Martin 3 Dec 2026, "cars seem
    // sunken a bit on the drag strip": the band at 7.5 cm, tested 10 cm higher, hid the bottom of every tyre on it.
    // That buried them under the runway's own laid surface (a groundLayer some 3 to 7 cm up, its polygon offset -4 over
    // the band's -3), Martin 4 Dec 2026: "skid marks have disappeared on drag", then at 3 cm "some holes here". Now on that
    // surface (groundLift: how high it was laid), 1.5 cm over it, with the strip lines' polygon offset -7 to win where it
    // bows up between its corners; tested 1 cm higher)
    y: (x, z) => world.heightAt(x, z) + groundLift(x, z) - 0.01, depthLift: 0.01, offset: -7,
    share: (x, z) => { read(x, z); return h; }, soil: (x, z) => { read(x, z); return g; },
    // (and the runway's laid surface marked in, groundlook.js, so they lie on it, not under it; a point off that
    // surface waits 15 s at most)
    ready: (x, z) => {
      if (!world.ready(x, z)) return false;
      if (groundLook(x, z)) return true;
      waited ||= performance.now();
      return performance.now() - waited > 15000;
    },
    tyre: [0.56, 0.56, 0.58],
    near: 1000, far: 1700, drop: 2200,                   // (the strip itself: built within 900 m of its middle, shown within 1600)
    // (3 Dec 2026, Martin: the black band "still looks heavy", then "make the track a bit darker from the middle ... like a
    // wider line that has seen many starts, it can fade out a bit to the end": one wide soft band a lane, light: at its
    // darkest, at the launch, the runway to 0.74 of its colour, against 0.6 before)
    rubber: [0.74, 0.74, 0.76], core: 1.0,
  });
  line.ground = (x, z) => [groundLook(x, z), world.surfaceAt(x, z)];
  return line;
}
