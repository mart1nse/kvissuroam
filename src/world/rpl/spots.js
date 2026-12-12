// Rapla's map spots (?rapla=1, Martin 12 Dec 2026): the same stars and cards as the other cities' (src/world/prn/spots.js,
// src/bigmap.js); the jump goes through main.js `dropAt`, so what the spot brings into view is sent to the graphics card
// while GETTING READY is up.
//  - Rapla kardirada: where H and the RAPLA KARDIRADA button put the car (`go: 'toome'`, the same way as the button);
//  - the town's square (keskväljak) by the Maarja-Magdaleena church.
// A spot must pass respawn.js dryLevel 2 m round it, or dropAt puts the car on the nearest street instead. Each has a
// small picture, public/spots/<id>.webp (384x216): tools/spot-shots.mjs city=rapla.

const img = (id) => `${import.meta.env.BASE_URL}spots/${id}.webp`;
const yawTo = (s) => Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z));

// kart: the kart track's start pose ({ x, z, yaw })
export function raplaSpots({ kart }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = [
    kart && { id: 'raplakart', name: 'Rapla Kardirada', sub: 'EST1 Karting · on the grid', x: kart.x, z: kart.z, to: ahead(kart, 40), go: 'toome' },
  ].filter(Boolean);
  return list.map((s) => ({ ...s, yaw: yawTo(s), img: img(s.id) }));
}
