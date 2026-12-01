// Tallinn's map spots (Martin, 29 Nov 2026: "add a few POI spots to the larger maps. 10 main things which hovering
// over will show a small preview and clicking on it takes your car there. Only for tln currently ... No 2 things too
// close"). Ten places (the FK kart track joined them and the Rocca al Mare open air museum left, both 30 Nov) at least 1.2 km apart, and Linnahall (1 Dec, 1.1 km from Raekoja plats and from Lennusadam), so their markers stay apart on the whole-city map; Toompea is left out
// as it is 350 m from Raekoja plats, and Kumu shares the Kadriorg spot (400 m from the palace).
//
// Each spot is where the car is put (x, z on the road or square) facing its sight `to` (Martin 29 Nov: arriving
// facing the sight was hit and miss: some faced along their street; main.js dropAt turns the car to `to` from wherever
// it lands, also when the spot itself has no room and the nearest dry street is used), and a small picture taken in the game
// from just above it (public/spots/<id>.webp, 384x216, about 15 KB, fetched the first time its marker is pointed at:
// tools/spot-shots.mjs makes them again). The big map draws the markers (src/bigmap.js) and main.js `dropAt` puts the
// car there as a map tap would, out of a race or a timed lap the same way.

import { GATE } from './linnahallgate.js';

const LAP = { x: -460.1, z: 336.6, to: [-443.5, 339.9] };     // the Pirita-Kose lap's start: 12 m before the line, on it

export const SPOTS = [
  { id: 'oldtown', name: 'Old Town', sub: 'Raekoja plats', x: -5694, z: 2905, to: [-5704, 2960] },
  { id: 'lennusadam', name: 'Lennusadam', sub: 'Seaplane harbour', x: -6098, z: 1238, to: [-6110, 1330] },
  // (Martin 30 Nov: "place the spawning point in the back side of the ülemine lilleaed facing the castle": at the far end of the
  // flower garden, between the grotto and the last pools, on its axis, looking down it to the palace)
  { id: 'kadriorg', name: 'Kadriorg', sub: 'Palace and flower garden', x: -3060.0, z: 2790.5, to: [-3114.6, 2772.6] },
  { id: 'lauluvaljak', name: 'Lauluväljak', sub: 'Song festival grounds', x: -2135, z: 2124, to: [-2245, 2076] },
  { id: 'lapstart', name: 'Pirita-Kose-Kloostrimetsa', sub: 'Lap start', ...LAP },     // (Martin 1 Dec: the lap's whole name)
  { id: 'teletorn', name: 'TV tower', sub: 'Teletorn', x: 2274, z: -1130, to: [2307, -940] },
  { id: 'airport', name: 'Airport', sub: 'Lennart Meri terminal', x: -2650, z: 5395, to: [-2612, 5230] },
  // (Martin 30 Nov: moved to Kopli liinid's seaside promenade: on the shore path, facing the playground and the square at the end of Sepa)
  { id: 'kopli', name: 'Kopli', sub: 'Seaside promenade', x: -9526.0, z: 22.2, to: [-9559.4, 34.3] },
  // (Martin 30 Nov: on Turu plats by the market hall, facing up the road past it to the red footbridge)
  { id: 'nomme', name: 'Nõmme', sub: 'Turu plats', x: -9157.8, z: 8413.2, to: [-9203.3, 8292.2] },
  // (Martin 30 Nov: "maybe add FK Kart center also to the tallinn POI's": on the kart track, 12 m before its start line;
  // and the same day "lets remove the rocca al mare POI from the map": the open air museum's star is gone, and
  // "rename FK keskus POI to Kart Track")
  { id: 'fkkart', name: 'Kart Track', sub: 'FK Keskus', x: -12498.7, z: 6370.1, to: [-12490.9, 6386.3] },
  // (Martin 1 Dec: "perhaps linnahall to the POI list": up on the hall's top, on the east walkway near its sea end,
  // facing along it to the south, over the promenade to the Old Town; `y` the top's level, checked as a roof)
  { id: 'linnahall', name: 'Linnahall', sub: 'On the top', x: -5238.9, z: 1863.2, y: 20.5, to: [-5232.5, 1950.0] },
  // (Martin 1 Dec: "add a new spawn place for linnahall. it is a bit back of linnahall on a junction and has two nice halo
  // arrows": on Mere puiestee at Põhja puiestee and Sadama, facing the junction, the neon arrows over it, linnahallgate.js)
  { id: 'linnahallgate', name: 'Linnahall', sub: 'Mere puiestee', x: GATE.x, z: GATE.z, to: GATE.to },
  // (Martin 1 Dec: "add also one spawn place to this specific place the car is", his screenshot on Tartu maantee by Kanga:
  // on the carriageway into town, the tram rails on the right, facing up the road to the towers of Maakri and Tornimäe)
  { id: 'tartumnt', name: 'Tartu maantee', sub: 'City towers', x: -4618, z: 3460, to: [-4712, 3426] },
].map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
