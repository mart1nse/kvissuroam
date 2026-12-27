// The drag strip's worn lanes (a light band a lane since 3 Dec 2026) and its tyre marks (Martin 2 Dec 2026: "the first round of the drag strip darkened ideal
// line and the skid marks. use also the crash and spin tyre tracks over all the track"): made from the strip's logged
// runs (src/race/laplines.js DRAG_HOUR) by `python3 tools/race/lap-line-bake.py drag bake` into public/data/drag-line.json
// along an open line down the strip (src/race/dragpath.json), drawn as the laps' lines are (src/race/lapline.js).
// Only a page with the strip (?drag=1) fetches it, and all of it (three stretches) is built in the work queue as the
// car comes within a kilometre, so nothing of it is built during a run. ?pline=0 leaves it out.
import PATH from './dragpath.json';
import { createLapLine } from './lapline.js';
import { groundLook, LOOK } from '../world/groundlook.js';
import { RW, RL, RH, RUNWAY_LIFT } from '../world/lennujaam.js';
import { D, QUARTER } from './dragstrip.js';
import { RUNWAY_FINE } from '../world/runwayfine.js';

// No marks or wear by the finish (Martin 6 Dec 2026: "the last ~70m where i some times pull the handbrake to make the slide
// over finish line, lets not record those skid marks. fade the tire marks out from 70m before the finish to 50m"): full
// strength until 70 m before the line, none from 50 m before it on, through the shutdown area too. A factor on the
// ground's share, so a later bake of the logged runs is cut the same way.
const FADE0 = QUARTER - 70, FADE1 = QUARTER - 50;
const byFinish = (x, z) => { const d = D.sv(x, z)[0]; return d <= FADE0 ? 1 : d >= FADE1 ? 0 : (FADE1 - d) / (FADE1 - FADE0); };

export function createDragLine(group, world) {
  if (RUNWAY_FINE) return null;                          // (the same runs' rubber is in the runway's own picture there: src/world/runwayfine.js)
  // the runway's tarmac takes the wear as rubber; the grass beside it (a run that left the runway) as worn soil
  const GRID = [LOOK.GRASS, LOOK.PAVED, LOOK.GRAVEL, LOOK.DIRT, 0];
  const look = (x, z) => groundLook(x, z) || GRID[world.surfaceAt(x, z)] || 0;
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const onRunway = (x, z) => { const [s, v] = RW.sv(x, z); return s >= 0 && s <= RL && Math.abs(v) <= RH ? RUNWAY_LIFT : 0; };
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    const f = byFinish(x, z);
    if (!f) return;
    for (let k = 0; k < 4; k++) {
      const l = look(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (l === LOOK.PAVED || l === LOOK.SETTS) h += 0.25; else if (l === LOOK.GRASS || l === LOOK.GRAVEL || l === LOOK.DIRT) g += 0.25;
    }
    h *= f; g *= f;
  };
  const line = createLapLine(group, {
    lap: PATH, url: `${import.meta.env.BASE_URL}data/drag-line.json`, label: 'drag line',
    // (on the runway's asphalt, 1.5 cm over it with lapline's own 2.5 cm, polygon offset -7 to win where it bows up
    // between its corners; depth-tested 1 cm higher. History: 7.5 cm up and tested 10 cm higher hid the bottom of every
    // tyre, Martin 3 Dec 2026 "cars seem sunken a bit"; then 1 cm put the marks under the asphalt, laid 5 cm up, Martin
    // 4 Dec "skid marks have disappeared on drag"; then they waited for that asphalt to be marked in groundlook.js, which
    // it never was, so for 15 s, Martin 5 Dec "they appeared just a bit late": the runway's own lift is known, RUNWAY_LIFT)
    y: (x, z) => world.heightAt(x, z) + onRunway(x, z) - 0.01, depthLift: 0.01, offset: -7,
    share: (x, z) => { read(x, z); return h; }, soil: (x, z) => { read(x, z); return g; },
    ready: (x, z) => world.ready(x, z),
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
