// Pärnu's map spots (Martin, 6 Dec 2026: "choose 3 places for a POI on the pärnu map. show me the spawn looks and i
// will choose one and lets put that on the map, for people to quickly access the city"). The same stars and cards as
// Tallinn's and Tartu's (src/world/tln/spots.js, src/world/spots.js, src/bigmap.js); the jump goes through main.js
// `dropAt`, so what the spot brings into view is sent to the graphics card while GETTING READY is up.
//  - town: Martin picked the Mud Baths (6 Dec: "spawn here (where the ferrari is isutated)", his screenshot): on the
//    west side of Supeluse's loop round the garden, facing down it to the portico (src/world/prn/mudbaths.js);
//  - Audru circuit: where H and the AUDRU CIRCUIT button put the car (`go: 'toome'`, the same way as the button).
// A spot must pass respawn.js dryLevel 2 m round it (sdf over 1.6 m from walls and trees), or dropAt puts the car on
// the nearest street instead. Each has a small picture, public/spots/<id>.webp (384x216): tools/spot-shots.mjs city=parnu.

const img = (id) => `${import.meta.env.BASE_URL}spots/${id}.webp`;
const yawTo = (s) => Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z));

// audru: the circuit's start pose ({ x, z, yaw })
export function parnuSpots({ audru }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = [
    { id: 'prnmud', name: 'Mud Baths', sub: 'Pärnu · Mudaravila', x: 2726.5, z: 3051, to: [2731, 3090] },
    audru && { id: 'audru', name: 'Audru Circuit', sub: 'Lap start', x: audru.x, z: audru.z, to: ahead(audru, 40), go: 'toome' },
  ].filter(Boolean);
  return list.map((s) => ({ ...s, yaw: yawTo(s), img: img(s.id) }));
}
