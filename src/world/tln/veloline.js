// The Pirita velodrome's worn line and tyre marks (Martin 6 Dec 2026: bake them like Pirita's from the drives logged
// since 5 Dec): made from its laps' drives (src/race/laplines.js LINE_VELO) by `python3 tools/race/lap-line-bake.py velo
// bake` into public/data/tln/velo-line.json, along the track's middle round the oval (src/race/velopath.json), drawn as
// the laps' lines are (src/race/lapline.js). ?pline=0 leaves it out.
//
// The banking rises 4.6 m in the bends, so it lies on the drawn track's own surface (trackY, src/world/tln/velodroom.js),
// not on the map's ground, and only on the track: from its inside edge (the turf's) to the top of the banking, faded
// in over a quarter of a metre at each. The halo lines are drawn after it (velohalo.js, order 3), so it never covers
// them. Made by the velodrome's own job once it is built, its two stretches through the work queue; kept while the
// velodrome is (nothing let go and built again as the car comes and goes: the Pirita lap passes it every lap).
import PATH from '../../race/velopath.json';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';
import { IN, OUT, se, toUV } from '../../race/velorules.js';

const EDGE = 0.25;                   // m the wear fades in over at each edge of the track
const smooth = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
// how much of the wear the ground at (x, z) takes: 1 on the track, 0 on the turf and past the top
export function onTrack(x, z) {
  const [u, v] = toUV(x, z), t = Math.atan2(v, u), r = Math.hypot(u, v);
  return smooth((r - se(t, IN)) / EDGE) * smooth((se(t, OUT) - r) / EDGE);
}

export function createVeloLine(group, trackY) {
  return createLapLine(group, {
    lap: PATH, url: `${DATA}velo-line.json`, label: 'velo line',
    y: (x, z) => trackY(x, z), share: onTrack,
    // (depth-tested 10 cm higher than it lies, as Pirita's: the same materials and shader programs as Pirita's line, so
    // a phone builds no new ones for it. With 2 cm, two programs of their own; Martin 6 Dec 2026 on his Xiaomi: "a few
    // hitches on the new skid mark baked velodrome")
    // (as Pirita's since 2 Dec 2026: the middle to 0.6 of the track's colour, the marks to 0.56)
    rubber: [0.6, 0.6, 0.62], tyre: [0.56, 0.56, 0.58],
    near: 600, far: 1300, drop: Infinity,
  });
}
