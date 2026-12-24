// Helsinki with a part of Vantaa, behind ?fin=1 (Martin, 24 Dec 2026: "Start also work on a totalyl new city in finland:
// Helsinki"). The map is public/data/hel/, baked by tools/hel: x = E - 386000, z = 6682000 - N, y = H (EPSG:3067, N2000).
// Here is what the whole city's pages need before the first square is in; each place has a file of its own beside this one.
import { marksWorld } from './marks.js';
import { thunderWorld, clearOfThunder } from './thunder.js';
import { metroWorld } from './metro.js';
import { quaysWorld } from './quays.js';

export function helsinkiWorld(world) {
  thunderWorld(world);
  metroWorld(world, clearOfThunder);
  marksWorld(world);
  quaysWorld(world);
}

// the big map's stars, and where a tap on one puts the car
export function helsinkiSpots({ lap, kart = null }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = lap ? [{ id: 'thunder', name: 'Helsinki Thunder', sub: 'Sörnäinen · on the start straight', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : [];
  if (kart) list.push({ id: 'vantaa', name: 'Vantaa kart track', sub: 'By the airport · before the start line', x: kart.x, z: kart.z, to: ahead(kart, 40), go: 'rx' });
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}
