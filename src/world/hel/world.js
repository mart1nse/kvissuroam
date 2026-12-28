// Helsinki with a part of Vantaa, behind ?fin=1 (Martin, 24 Dec 2026: "Start also work on a totalyl new city in finland:
// Helsinki"). The map is public/data/hel/, baked by tools/hel: x = E - 386000, z = 6682000 - N, y = H (EPSG:3067, N2000).
// Here is what the whole city's pages need before the first square is in; each place has a file of its own beside this one.
import { HEL_PREVIEW } from '../../city.js';
import { marksWorld } from './marks.js';
import { thunderWorld, clearOfThunder } from './thunder.js';
import { metroWorld } from './metro.js';
import { quaysWorld } from './quays.js';
import { tunnelsWorld } from './tunnels.js';

export function helsinkiWorld(world) {
  thunderWorld(world);
  metroWorld(world, clearOfThunder);
  marksWorld(world);
  quaysWorld(world);
  tunnelsWorld(world);
}

// The city's own places (their pictures: node tools/spot-shots.mjs <id,id> city=helsinki q=fin=1), each on ground a car stands on, facing its sight.
const PLACES = [
  { id: 'senaatintori', name: 'Senate Square', sub: 'The Cathedral on its steps, its doors open', x: 372, z: 9972, to: [366, 9900] },
  { id: 'kauppatori', name: 'Market Square', sub: 'Cruising Night ends here · harbour, SkyWheel', x: 515.5, z: 10203.9, to: [480, 10196.5] },
  { id: 'rautatientori', name: 'Central Station', sub: 'Drive in past the four stone men, out to the trains', x: -214, z: 9826, to: [-214, 9780] },
  { id: 'kansalaistori', name: 'Citizens\' Square', sub: 'Drive in to Oodi · Parliament, Kiasma', x: -448, z: 9462, to: [-386, 9425] },
  { id: 'stadion', name: 'Olympic Stadium', sub: 'Lift up the tower, jump off with a parachute', x: -1000.9, z: 8071.6, to: [-1006.2, 8058.6] },   // (Martin, 28 Dec 2026: "should then go near the tower lift")
  { id: 'linnanmaki', name: 'Linnanmäki', sub: 'In by the gate, among its rides', x: -211, z: 7701, to: [-238, 7730] },
  { id: 'skywheel', name: 'SkyWheel', sub: 'Drive on for a ride round, jump off anywhere', x: 798, z: 10275.8, to: [770, 10275.8] },
  { id: 'kallio', name: 'Kallio Church', sub: 'At the top of Siltasaarenkatu, its great doors open', x: 268, z: 8360, to: [268, 8300] },
  { id: 'temppeli', name: 'Rock Church', sub: 'Drive in under the copper dome', x: -1089.6, z: 9555.9, to: [-1100.6, 9530.2] },
  { id: 'uspenski', name: 'Uspenski Cathedral', sub: 'Up the covered stairs, in under the golden vaults', x: 800.5, z: 10114, to: [799.7, 10089] },
  { id: 'halli', name: 'Old Market Hall', sub: 'In between the stalls, out to the harbour', x: 373.8, z: 10323.4, to: [398.8, 10322.8] },
  { id: 'museo', name: 'National Museum', sub: 'In under the painted vault', x: -705.7, z: 9289.7, to: [-728.5, 9302.1] },
  { id: 'lansisatama', name: 'West Harbour', sub: 'The ships to Tallinn', x: -1763, z: 12005, to: [-1650, 12060] },
  { id: 'heureka', name: 'Heureka', sub: 'Vantaa Cruising · every third Friday', x: 5880.2, z: -3056.5, to: [5872, -3010] },
  { id: 'malmi', name: 'Malmi Airport', sub: 'Street drags on the old runway', x: 5681.3, z: 647.1, to: [5686.3, 611.5] },
  // (where car people meet: tools/hel/blender/cars_*.py; Martin, 24 Dec 2026)
  { id: 'ruoholahti', name: 'Ruoholahdentori', sub: 'Where the cruising began in 1982', x: -1726, z: 10512.5, to: [-1743, 10526] },
  { id: 'kaivopuisto', name: 'Kaivopuisto shore', sub: 'The cruisers\' road by the sea', x: 683, z: 11580, to: [706, 11566] },
  { id: 'nordis', name: 'Nordis', sub: 'The ice hall\'s car park of the eighties', x: -1141.7, z: 7569.1, to: [-1160, 7578.3] },
  { id: 'messu', name: 'Messukeskus', sub: 'The American cars\' Easter show', x: -386.8, z: 6337, to: [-397, 6308] },
  { id: 'taivas', name: 'Taivas, Ruskeasuo', sub: 'Burgers in the tram drivers\' hut', x: -2417.5, z: 6130.5, to: [-2406, 6151.5] },
  { id: 'kylasaari', name: 'Kyläsaari straight', sub: 'The night strip by the old incinerator', x: 1660.1, z: 6925.7, to: [1634.7, 6894.8] },
  { id: 'tattarisuo', name: 'Tattarisuo', sub: 'Breakers, garages, open doors', x: 6024, z: 441, to: [6110, 421] },
  { id: 'hotrod', name: 'Romu & Rauta', sub: 'Hot rod yard and swap meet', x: 6601, z: 570.5, to: [6640, 578] },
  { id: 'luola', name: 'Luola, Jakomäki', sub: 'A car club\'s garage in the rock', x: 7306.3, z: 290.3, to: [7298.6, 302.4] },
  { id: 'haltiala', name: 'Haltiala farm', sub: 'Wednesday\'s motorcycles', x: 750.8, z: -1837.5, to: [757, -1862] },
  { id: 'keha', name: 'Ring III coffee run', sub: 'Hot rods on a Wednesday', x: 3240.6, z: -3264.5, to: [3238.4, -3230] },
  { id: 'keimola', name: 'Keimola tower', sub: 'The old race circuit\'s control tower', x: -4796, z: -6383.8, to: [-4766, -6395] },
  // (and the tuners, the drifters and the night garages; the same evening)
  { id: 'vermo', name: 'Vermon parkkis', sub: 'Drift pad · cones, tyres, two clocks', x: -5705.4, z: 4710.5, to: [-5706.4, 4739] },
  { id: 'malmidrift', name: 'Malmi drift', sub: 'Drift pad · tandem pairs on the old runway', x: 5676, z: 694, to: [5688, 735] },
  { id: 'drifthall', name: 'Drift hall', sub: 'The Easter show\'s back door, Pasila', x: -318, z: 6024, to: [-304, 6056] },
  { id: 'tallifinaali', name: 'Tallifinaali', sub: 'The tuners\' last show of the season', x: -1135, z: 7622.5, to: [-1157.5, 7646.6] },
  { id: 'kimppa', name: 'Kimppatalli', sub: 'The shared garage at the end of the lane', x: 6766.2, z: 14.2, to: [6806.5, 3] },
  { id: 'ohjelma', name: 'Dyno evening', sub: 'A rolling road by the railway, four in the queue', x: -4498.5, z: 438.5, to: [-4513, 446] },
  { id: 'tammisto', name: 'Tammiston torstai', sub: 'The first Thursday of the month', x: 1842.5, z: -2462.9, to: [1859.5, -2475] },
  { id: 'tuonti', name: 'Tuonnin piha', sub: 'The Japanese import yard', x: 550.6, z: -4374, to: [552.4, -4415] },
  { id: 'uutis', name: 'Straight six yard', sub: 'BMW evening, garages by the half hour', x: -4515, z: -3583, to: [-4498.5, -3550] },
  { id: 'tekno', name: 'Tekno station', sub: 'Saturday night on the lorry yard', x: 3406, z: -5446, to: [3390, -5476] },
];

// the big map's stars, and where a tap on one puts the car
export function helsinkiSpots({ lap, kart = null }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = lap ? [{ id: 'thunder', name: 'Helsinki Thunder', sub: 'Sörnäinen · on the start straight', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : [];
  if (kart) list.push({ id: 'vantaa', name: 'Vantaa kart track', sub: 'By the airport · before the start line', x: kart.x, z: kart.z, to: ahead(kart, 40), go: 'rx' });
  if (HEL_PREVIEW) list.push(...PLACES);
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}
