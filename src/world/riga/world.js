// Riga, behind ?riga=1 (Martin, 24 Dec 2026: "lets broaden the map. Lets build Riga! New country and new city"). The map is
// public/data/riga/, baked by tools/riga: x = E - 506000, z = 312000 - N, y = H (EPSG:3059, LAS-2000.5). Here is what the whole
// city's pages need before the first square is in; each place has a file of its own beside this one.
import { jobs } from '../../jobs.js';
import { grassTex } from '../streetkit.js';
import { marksWorld } from './marks.js';
import { quaysWorld } from '../hel/quays.js';
import { riverWorld } from './river.js';
import { bikWorld } from './bikernieki.js';

export function rigaWorld(world) {
  marksWorld(world);                 // (what a car meets at the landmarks made in Blender)
  quaysWorld(world);                 // (the embankments' paving out to their edge)
  riverWorld(world);                 // (their parapet and steps down to the water)
  bikWorld(world);                   // (the circuit in the forest: bikernieki.js)
  // the lawns' picture, 0.1 s of painting in one go: behind the loading bar, not when the first sight with a bed or a lawn comes near
  jobs.add(function* () { yield 'frame'; grassTex(); }, 'the lawns\' picture');
}

// the big map's stars, and where a tap on one puts the car
// The five points of interest (their pictures: node tools/spot-shots.mjs <id,id> city=riga), each on ground a car stands on, facing its sight.
const PLACES = [
  { id: 'melngalvji', name: 'House of the Blackheads', sub: 'Town Hall Square · St Peter\'s behind', x: 472, z: 450, to: [497.5, 488] },
  { id: 'brivibas', name: 'Freedom Monument', sub: 'Milda with her three stars · Bastejkalns, the Opera', x: 868, z: 40, to: [893, 8] },
  { id: 'tirgus', name: 'Central Market', sub: 'The five zeppelin halls', x: 868, z: 897, to: [925, 860] },
  { id: 'gaisma', name: 'National Library', sub: 'The Castle of Light by the Daugava', x: -134, z: 1043, to: [-139, 1172] },
  { id: 'alberta', name: 'Alberta iela', sub: 'The street of Art Nouveau', x: 745, z: -798.8, to: [694.8, -821.7] },
];
export function rigaSpots({ lap }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = [...(lap ? [{ id: 'bikernieki', name: 'Biķernieki', sub: 'the forest circuit · on the start straight', x: lap.x, z: lap.z, to: ahead(lap, 40), go: 'toome' }] : []), ...PLACES];
  return list.map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z)), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));
}
