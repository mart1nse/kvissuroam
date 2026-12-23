// Tartu's map spots (Martin, 30 Nov 2026: "perhaps add landmarks to tartu map too. the spawning place of toomemäe,
// the start of raadi stage, ERM. click on it gets you to 500m before the roof slope of ERM starts"). The same stars
// and cards as Tallinn's (src/world/tln/spots.js, src/bigmap.js), and the jump goes through main.js `dropAt` as
// theirs do (what the spot brings into view is sent to the graphics card while GETTING READY is up).
//  - Toomemägi: the lap's start, where H and the TOOMEMÄGI button put the car (`go: 'toome'`: the same way, a free
//    spot of the start's when others stand on it, road tyres);
//  - Majoraadi: the rally stage's line, as its MAJORAADI button (`go: 'raadi'`: on the line, the lights counting,
//    gravel tyres);
//  - ERM: on the old airfield's runway 500 m out from the foot of the museum's roof plates at the east end, in line
//    with the south wing's plates (between the low blocks in front of them), facing up them: a straight run up the
//    plates and along the roof to its high west edge (src/world/erm.js, the jump's distance src/world/ermjump.js).
//  - Ülenurme (Martin, 17 Dec 2026: "tartu map could use a poi for ülenurme"): the drag strip on the airport's runway,
//    its star on the start line (`go: 'drag'`: onto a free lane's line as the ÜLENURME button puts the car, road tyres);
//    only while the strip is on (`?drag=0` off).
// Each has a small picture, public/spots/<id>.webp (384x216, tools/spot-shots.mjs makes them again).
import { ermAt, SE as ERM_FOOT } from './ermroof.js';

// the museum's frame (ermroof.js): s along the hall from its middle (east), v across (+ = south); ERM_FOOT the plates' foot
const ERM_WING = 27;          // the south wing's plates, between the low blocks at v 16 and 38 in front of them (erm.js)

const img = (id) => `${import.meta.env.BASE_URL}spots/${id}.webp`;
const yawTo = (s) => Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z));

// toome: the lap's start pose ({ x, z, yaw }); raadi: the stage's (null when the stage is off); drag: the drag strip's
// start line between its lanes and a point down the strip ({ x, z, to }; null when the strip is off)
export function tartuSpots({ toome, raadi, drag = null, more = [] }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const [ex, ez] = ermAt(ERM_FOOT + 500, ERM_WING);
  const list = [
    { id: 'toome', name: 'Toomemägi', sub: 'Lap start', x: toome.x, z: toome.z, to: ahead(toome, 40), go: 'toome' },
    raadi && { id: 'raadi', name: 'Majoraadi', sub: 'Rally stage start', x: raadi.x, z: raadi.z, to: ahead(raadi, 40), go: 'raadi' },
    drag && { id: 'drag', name: 'Ülenurme', sub: 'Drag strip', x: drag.x, z: drag.z, to: drag.to, go: 'drag' },
    { id: 'erm', name: 'ERM', sub: 'Up the roof from the runway', x: ex, z: ez, to: ermAt(ERM_FOOT, ERM_WING) },
    ...more,                  // (a town set down at the city's end: src/world/attached.js)
  ].filter(Boolean);
  return list.map((s) => ({ ...s, yaw: yawTo(s), img: img(s.id) }));
}
