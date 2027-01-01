// Riga, behind ?riga=1 (Martin, 24 Dec 2026: "lets broaden the map. Lets build Riga! New country and new city"). The map is
// public/data/riga/, baked by tools/riga: x = E - 506000, z = 312000 - N, y = H (EPSG:3059, LAS-2000.5). Here is what the whole
// city's pages need before the first square is in; each place has a file of its own beside this one.
import { jobs } from '../../jobs.js';
import { grassTex } from '../streetkit.js';
import { marksWorld } from './marks.js';
import { quaysWorld } from '../hel/quays.js';
import { riverWorld } from './river.js';
import { bikWorld } from './bikernieki.js';
import { speedWorld } from './speedway.js';
import { betweenWorld } from './between.js';

export function rigaWorld(world) {
  marksWorld(world);                 // (what a car meets at the landmarks made in Blender)
  quaysWorld(world);                 // (the embankments' paving out to their edge)
  riverWorld(world);                 // (their parapet and steps down to the water)
  bikWorld(world);                   // (the circuit in the forest: bikernieki.js)
  speedWorld(world);                 // (the speedway oval beside its start straight: speedway.js)
  betweenWorld(world);               // (the apron between the two: between.js)
  // the lawns' picture, 0.1 s of painting in one go: behind the loading bar, not when the first sight with a bed or a lawn comes near
  jobs.add(function* () { yield 'frame'; grassTex(); }, 'the lawns\' picture');
}

// the big map's stars, and where a tap on one puts the car
// The five points of interest and the places where car people meet (their pictures: node tools/spot-shots.mjs <id,id> city=riga), each on ground a car stands on, facing its sight.
const PLACES = [
  { id: 'melngalvji', name: 'House of the Blackheads', sub: 'Town Hall Square · drive in by its great door', x: 472, z: 450, to: [497.5, 488] },
  { id: 'brivibas', name: 'Freedom Monument', sub: 'Milda with her three stars · Bastejkalns, the Opera', x: 868, z: 40, to: [893, 8] },
  { id: 'tirgus', name: 'Central Market', sub: 'The five zeppelin halls · drive through them all', x: 886, z: 796, to: [952, 852] },
  { id: 'gaisma', name: 'National Library', sub: 'The Castle of Light by the Daugava · drive into its atrium', x: -134, z: 1043, to: [-139, 1172] },
  { id: 'alberta', name: 'Alberta iela', sub: 'The street of Art Nouveau', x: 745, z: -798.8, to: [694.8, -821.7] },
  // the others with open doors (tools/riga/README.md, "Landmarks one drives into"; Martin, 27 Dec 2026)
  { id: 'doms', name: 'Riga Cathedral', sub: 'Under the vaults to the organ · drive in', x: 366, z: 222, to: [361, 242] },
  { id: 'petera', name: 'St Peter\'s Church', sub: 'Between the brick pillars · drive in', x: 589, z: 459, to: [610, 456] },
  { id: 'opera', name: 'National Opera', sub: 'Through the stalls onto the stage · drive in', x: 915, z: 200, to: [929, 226] },
  { id: 'katedrale', name: 'Nativity Cathedral', sub: 'Under the great dome · drive in', x: 1079, z: -222, to: [1056, -241] },
  { id: 'stacija', name: 'Central Station', sub: 'Past the departures board · drive in', x: 1344, z: 483, to: [1344, 513] },
  // the Old Town's three by hand (tools/riga/parts/oldtown.md; Martin, 26 Dec 2026)
  { id: 'kakunams', name: 'Cat House', sub: 'Two black cats on its turrets, Meistaru iela', x: 577, z: 143, to: [600, 153] },
  { id: 'trisbrali', name: 'Three Brothers', sub: 'The oldest houses of the city, Mazā Pils iela', x: 361, z: 122.4, to: [343, 131] },
  { id: 'zviedruvarti', name: 'Swedish Gate', sub: 'A gate through a house · drive through it', x: 470.7, z: 31, to: [471.1, 14] },
  // what blooms and what is of wood (tools/riga/parts/flowers.md; Martin, 26 Dec 2026)
  { id: 'ziedi', name: 'Flower market', sub: 'Tērbatas iela · open day and night', x: 1221, z: -139.6, to: [1188, -129.5] },
  { id: 'kalnciema', name: 'Kalnciema quarter', sub: 'Wooden Riga · the red house, the yellow villa\'s garden', x: -1694, z: 812.3, to: [-1725, 834.5] },
  // where car people meet (tools/riga/blender/cars_*.py; Martin, 24 Dec 2026: "Oh and car underground culture hotspots too")
  { id: 'sezona', name: 'Sezona atklāta', sub: 'The season\'s opening · show, bikes, drift course', x: 2838.9, z: 1915.9, to: [2765, 1882] },
  { id: 'nakts', name: 'Nakts tikšanās', sub: 'Night meet with a TOP 50, Latgales iela', x: 4747.1, z: 2978.1, to: [4787, 3033] },
  { id: 'dumi', name: 'Dūmi un gumija', sub: 'Smoke and rubber where the bus turns, Lucavsala', x: 1112.2, z: 2772.5, to: [1090, 2747] },
  { id: 'patilte', name: 'Patilte', sub: 'Night meet under Salu bridge', x: 1055.6, z: 2331.5, to: [1082, 2355.8] },
  { id: 'garazas', name: 'Garāžas', sub: 'The garage lane, doors open, Krasta iela', x: 3516.9, z: 2763.2, to: [3470, 2806.6] },
  { id: 'salidojums', name: 'Pavasara salidojums', sub: 'Japanese cars\' spring meet by the big arena', x: 1425.2, z: -1907.9, to: [1420.6, -1918.5] },
  { id: 'autosovs', name: 'Auto šovs, Ķīpsala', sub: 'Motor show and stunt field', x: -1123, z: -383, to: [-1122.9, -403] },
  { id: 'retro', name: 'Retro parāde', sub: 'Old cars in the Motor Museum\'s court', x: 7936, z: -2126, to: [7922.5, -2118.5] },
  { id: 'motosezona', name: 'Motosezona', sub: 'The motorcycles\' spring, on the embankment', x: 172.8, z: 281.5, to: [186.7, 273.5] },
  { id: 'businu', name: 'Busiņu pagalms', sub: 'Riga\'s own minibuses, off Duntes iela', x: 1996.6, z: -4150.6, to: [1978.7, -4166] },
  { id: 'kongresu', name: 'Kongresu nams', sub: 'Seven old cars on the square', x: 541.6, z: -404.9, to: [545.5, -392] },
];
export function rigaSpots({ lap, rx = null, oval = null }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = [...(lap ? [{ id: 'bikernieki', name: 'Biķernieki', sub: 'the forest circuit · a gate to the other tracks', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : []),
    ...(rx ? [{ id: 'bikrx', name: 'Biķernieki rallycross', sub: 'the short track inside the circuit · online races', x: rx.x, z: rx.z, to: ahead(rx, 40), go: 'rx' }] : []),
    ...(oval ? [{ id: 'speedway', name: 'Speedway', sub: 'the shale oval at Biķernieki · before its tapes', x: oval.x, z: oval.z, to: ahead(oval, 40), go: 'speed' }] : []), ...PLACES];
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}
