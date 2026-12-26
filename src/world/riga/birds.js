// Riga's pigeons, crows and gulls (Martin, 26 Dec 2026, of twenty ideas for the city: "Gulls and pigeons that lift off the squares"): they stand about, go up as a
// car or a tram comes near, go round over the roofs and settle again. `?birds=0` without. The birds are every city's (src/world/birds.js), and so is the rule that puts a few
// crows on a lawn and pigeons on a paved yard all over the map (src/world/fin/flocks.js); here are the city's own places: the squares and the market, the park lawns,
// the quay with its granite parapet, the open river. Each circle was held against the game's own ground: paving or lawn all of it, no roof over it, no driven rail
// within it. Nothing of them is met by a car, and they make no sound.
import RIVER from './river.json';
import { createFlocks } from '../fin/flocks.js';

// x, z, how many, within how many metres
const PIGEONS = [
  [392, 212, 34, 9],                              // Doma laukums, before the cathedral
  [653, 257, 22, 8],                              // Līvu laukums, between the lawns and the terraces
  [500, 455, 28, 8],                              // Rātslaukums, by the House of the Blackheads
  [872, 30, 28, 8],                               // before the Freedom Monument
  [908, 223, 16, 6.5],                            // before the Opera
  [601, 446, 12, 5],                              // St Peter's west front
  [939.2, 852.8, 24, 5], [1028, 918, 34, 8],      // the Central Market: between the trams and the halls, and the square behind them
  [1240, 484, 28, 8],                             // before the station
  [-146, 1086, 16, 7],                            // the National Library's chequered square
];
const CROWS = [[962, -183, 7, 7], [1205, 71, 6, 8], [752, -44, 6, 7]];                             // Esplanāde, Vērmanes dārzs, Bastejkalns
const GULLS = [[-526, 65, 12, 8], [547, 787, 6, 3], [207, 428, 5, 2.5], [121, 282, 5, 2.5], [1030, 921, 7, 4]];       // Ķīpsala's beach, 11. novembra krastmala's promenade, among the market's pigeons
// (gulls that are always up: x, z, how high their round begins, how wide it is, how many: over the river off the quay and the beach, over the market's halls)
const ROUNDS = [[98, 402, 0.2, 26, 4], [245, 560, 0.2, 20, 3], [434, 778, 0.2, 26, 4], [-560, -60, 0.2, 16, 3], [985, 884, 24, 30, 5]];
// the Biķernieki circuit's squares are its own: the map is asked for no birds there
const NONE = [6880, 8160, -2720, -800];

// Gulls on the stone posts of the quay's parapet, most of them asleep: every so often along it, two to four on neighbouring posts. A post is the end of a bay of iron
// (river.json: x and z in tenths, y in hundredths, its turn and its length in thousandths; tools/riga/blender/river.py `post`)
const POST = 2.2, IN = -0.36, TOP = 1.06, EVERY = 11;
const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
function parapet(phone) {
  const bays = RIVER.k.bay, out = [];
  for (let i = 3; i < bays.length - 3; i += EVERY + Math.floor(part(i, 1) * 9)) {
    const sit = []; let mx = 0, mz = 0;
    for (let k = 0, n = phone ? 2 : 2 + Math.floor(part(i, 2) * 3); k < n; k++) {
      const [bx, bz, by, turn, long = 1000] = bays[i + k] || bays[i], yaw = turn / 1000, c = Math.cos(yaw), s = Math.sin(yaw);
      if (Math.abs(bx - bays[i][0]) + Math.abs(bz - bays[i][1]) > 250) break;                 // (the next flight of the quay)
      const u = (part(k, i) < 0.5 ? -1 : 1) * (POST + 0.1 * (part(i, k) - 0.5)) * (long / 1000), x = bx / 10 + c * u + s * IN, z = bz / 10 - s * u + c * IN;
      sit.push(x, by / 100 + TOP, z); mx += x; mz += z;
    }
    const n = sit.length / 3;
    out.push({ x: mx / n, z: mz / n, r: 4, n, kind: 'gull', sit, asleep: 0.6 });
  }
  return out;
}

/** road(x, z, r): the nearest street; scare(x, z, r): whether a tram or a train goes by (src/world/riga/lines.js). */
export function createNature(scene, world, { phone = false, road = null, scare = null }) {
  const list = (l, kind) => l.map(([x, z, n, r]) => ({ x, z, n: phone ? Math.ceil(n * 0.6) : n, r, kind }));
  const flocks = createFlocks(scene, world, {
    phone, road, scare, none: NONE,
    places: [...list(PIGEONS, 'pigeon'), ...list(CROWS, 'crow'), ...list(GULLS, 'gull'), ...parapet(phone)],
    water: ROUNDS.map(([x, z, y, r, n]) => ({ x, z, y, r, n: phone ? 2 : n })),
  });
  if (!flocks) return null;
  return {
    update: flocks.update,
    frame(at, own, dt, others) { flocks.frame(performance.now() / 1000, own, others); },
    info: flocks.info, flocks,
  };
}
