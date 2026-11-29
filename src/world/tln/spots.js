// Tallinn's map spots (Martin, 29 Nov 2026: "add a few POI spots to the larger maps. 10 main things which hovering
// over will show a small preview and clicking on it takes your car there. Only for tln currently ... No 2 things too
// close"). Ten places at least 1.2 km apart, so their markers stay apart on the whole-city map; Toompea is left out
// as it is 350 m from Raekoja plats, and Kumu shares the Kadriorg spot (400 m from the palace).
//
// Each spot is where the car is put (x, z on the road or square, facing `to`) and a small picture taken in the game
// from just above it (public/spots/<id>.webp, 384x216, about 15 KB, fetched the first time its marker is pointed at:
// tools/spot-shots.mjs makes them again). The big map draws the markers (src/bigmap.js) and main.js `dropAt` puts the
// car there as a map tap would, out of a race or a timed lap the same way.

const LAP = { x: -460.1, z: 336.6, to: [-443.5, 339.9] };     // the Pirita-Kose lap's start: 12 m before the line, on it

export const SPOTS = [
  { id: 'oldtown', name: 'Old Town', sub: 'Raekoja plats', x: -5694, z: 2905, to: [-5704, 2960] },
  { id: 'lennusadam', name: 'Lennusadam', sub: 'Seaplane harbour', x: -6075, z: 1430, to: [-6075, 1300] },
  { id: 'kadriorg', name: 'Kadriorg', sub: 'Palace and Kumu', x: -3180, z: 2838, to: [-3105, 2776] },
  { id: 'lauluvaljak', name: 'Lauluväljak', sub: 'Song festival grounds', x: -2135, z: 2124, to: [-2200, 2085] },
  { id: 'lapstart', name: 'Pirita-Kose', sub: 'Lap start', ...LAP },
  { id: 'teletorn', name: 'TV tower', sub: 'Teletorn', x: 2274, z: -1130, to: [2290, -1063] },
  { id: 'airport', name: 'Airport', sub: 'Lennart Meri terminal', x: -2647, z: 5300, to: [-2647, 5150] },
  { id: 'kopli', name: 'Kopli', sub: 'Kopli tänav', x: -9868, z: 527, to: [-10000, 420] },
  { id: 'rocca', name: 'Rocca al Mare', sub: 'Vabaõhumuuseumi tee', x: -11697, z: 3719, to: [-11800, 3698] },
  { id: 'nomme', name: 'Nõmme', sub: 'Jaama tänav', x: -9101, z: 8558, to: [-9070, 8700] },
].map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
