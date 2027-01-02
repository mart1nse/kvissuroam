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
//  - the five sights made in Blender (Martin, 26 Dec 2026: "add a few tartu POI's and detail them in high detail, with blender if
//    possible. Pick 5 spots"; src/world/tartu/places.js): on the road below the cathedral's south arches, on the town hall square looking up to the
//    hall, before St John's west door, up the street from the Snail Tower and on the square before the railway station.
// Each has a small picture, public/spots/<id>.webp (384x216, tools/spot-shots.mjs makes them again).
import { ermAt, SE as ERM_FOOT } from './ermroof.js';

// the museum's frame (ermroof.js): s along the hall from its middle (east), v across (+ = south); ERM_FOOT the plates' foot
const ERM_WING = 27;          // the south wing's plates, between the low blocks at v 16 and 38 in front of them (erm.js)

const SIGHTS = [
  { id: 'toomkirik', name: 'Toomkirik', sub: 'Cathedral ruins: drive in under the arches', x: 975.5, z: 2888.5, to: [964, 2860] },
  { id: 'raekoda', name: 'Raekoja plats', sub: 'Town hall and the Kissing Students', x: 1440.7, z: 2834, to: [1394.4, 2857.7] },
  { id: 'jaani', name: 'Jaani kirik', sub: 'St John\'s church and its clay faces', x: 1230, z: 2576.5, to: [1262, 2572.4] },
  { id: 'tigutorn', name: 'Tigutorn', sub: 'The Snail Tower', x: 2167, z: 3127, to: [2223, 3216] },
  { id: 'vaksal', name: 'Raudteejaam', sub: 'Station, platforms and tracks', x: 534.8, z: 3560.6, to: [538.2, 3585.5] },
  { id: 'tamme', name: 'Tamme staadion', sub: 'The running track, the pitch and the stand', x: 985.4, z: 4463.1, to: [930.2, 4384.2] },
  { id: 'kaarsild', name: 'Kaarsild', sub: 'The arch bridge: drive over the Emajõgi', x: 1580.8, z: 2787.7, to: [1656.3, 2749.7] },
  { id: 'lodjakoda', name: 'Lodjakoda', sub: 'Barge yard: drive in through its hall', x: 880.4, z: 1655, to: [892, 1622.3] },
  { id: 'pauluse', name: 'Pauluse kirik', sub: 'St Paul\'s church and its brick tower', x: 1101.5, z: 3837, to: [1083, 3800] },
  { id: 'tagurpidi', name: 'Tagurpidi maja', sub: 'The Upside Down House on its garden', x: 2517.5, z: 1308.5, to: [2495, 1305] },
];

const img = (id) => `${import.meta.env.BASE_URL}spots/${id}.webp`;
const yawTo = (s) => Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z));

// toome: the lap's start pose ({ x, z, yaw }); raadi: the stage's (null when the stage is off); drag: the drag strip's
// start line between its lanes and a point down the strip ({ x, z, to }; null when the strip is off)
export function tartuSpots({ toome, raadi, rx = null, drag = null, more = [] }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const [ex, ez] = ermAt(ERM_FOOT + 500, ERM_WING);
  const list = [
    { id: 'toome', name: 'Toomemägi', sub: 'Lap start', x: toome.x, z: toome.z, to: ahead(toome, 40), go: 'toome' },
    raadi && { id: 'raadi', name: 'Majoraadi', sub: 'Rally stage start', x: raadi.x, z: raadi.z, to: ahead(raadi, 40), go: 'raadi' },
    rx && { id: 'vanamoisa', name: 'Vanamõisa ringrada', sub: 'The road circuit of 1959', x: rx.x, z: rx.z, to: ahead(rx, 40), go: 'rx' },
    drag && { id: 'drag', name: 'Ülenurme', sub: 'Drag strip', x: drag.x, z: drag.z, to: drag.to, go: 'drag' },
    { id: 'erm', name: 'ERM', sub: 'Up the roof from the runway', x: ex, z: ez, to: ermAt(ERM_FOOT, ERM_WING) },
    ...SIGHTS,
    ...more,                  // (a town set down at the city's end: src/world/attached.js)
  ].filter(Boolean);
  return list.map((s) => ({ ...s, yaw: yawTo(s), img: img(s.id) }));
}
