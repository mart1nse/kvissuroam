// Helsinki with a part of Vantaa, behind ?fin=1 (Martin, 24 Dec 2026: "Start also work on a totalyl new city in finland:
// Helsinki"). The map is public/data/hel/, baked by tools/hel: x = E - 386000, z = 6682000 - N, y = H (EPSG:3067, N2000).
// Here is what the whole city's pages need before the first square is in; each place has a file of its own beside this one.
import { HEL_PREVIEW } from '../../city.js';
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

// The city's own places (their pictures: node tools/spot-shots.mjs <id,id> city=helsinki q=fin=1), each on ground a car stands on, facing its sight.
const PLACES = [
  { id: 'senaatintori', name: 'Senate Square', sub: 'The Cathedral and its great steps', x: 372, z: 9972, to: [366, 9900] },
  { id: 'kauppatori', name: 'Market Square', sub: 'Harbour, ferries, SkyWheel · car meet', x: 536, z: 10151.2, to: [600, 10151.2] },
  { id: 'rautatientori', name: 'Central Station', sub: 'The four stone men with their lamps', x: -214, z: 9826, to: [-214, 9780] },
  { id: 'kansalaistori', name: 'Citizens\' Square', sub: 'Oodi, Parliament, Kiasma', x: -448, z: 9462, to: [-386, 9425] },
  { id: 'stadion', name: 'Olympic Stadium', sub: 'On the running track', x: -962, z: 7880, to: [-955, 7990] },
  { id: 'linnanmaki', name: 'Linnanmäki', sub: 'The wooden coaster on its hill', x: -183, z: 7722, to: [-205, 7790] },
  { id: 'kallio', name: 'Kallio Church', sub: 'At the top of Siltasaarenkatu', x: 268, z: 8360, to: [268, 8300] },
  { id: 'lansisatama', name: 'West Harbour', sub: 'The ships to Tallinn', x: -1763, z: 12005, to: [-1650, 12060] },
  { id: 'heureka', name: 'Heureka', sub: 'Vantaa Cruising · car meet', x: 5790, z: -3040, to: [5770, -3110] },
  { id: 'malmi', name: 'Malmi Airport', sub: 'Cruising Night · car meet', x: 5686, z: 690, to: [5692, 610] },
];

// the big map's stars, and where a tap on one puts the car
export function helsinkiSpots({ lap, kart = null }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = lap ? [{ id: 'thunder', name: 'Helsinki Thunder', sub: 'Sörnäinen · on the start straight', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : [];
  if (kart) list.push({ id: 'vantaa', name: 'Vantaa kart track', sub: 'By the airport · before the start line', x: kart.x, z: kart.z, to: ahead(kart, 40), go: 'rx' });
  if (HEL_PREVIEW) list.push(...PLACES);
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}
