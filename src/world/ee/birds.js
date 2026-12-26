// Where the birds of Tartu, Tallinn, Pärnu and Rapla are (Martin, 26 Dec 2026: birds that take off, "19", for all four): the squares and lawns one drives
// past, by hand; everywhere else the map says it, as in Finland (src/world/fin/flocks.js: a few crows on a lawn, pigeons on a paved yard no car drives through, gulls on the
// posts of a quay). For the eye alone: no car meets one. `?birds=0` without.
import { PARNU, RAPLA, TALLINN } from '../../city.js';

// x, z, how many, within how many metres
const PIGEONS = TALLINN ? [[-5703, 2946, 30, 11], [-5722, 2962, 12, 6], [-5738, 3331, 26, 11], [-5752, 3352, 10, 6], [-5385, 3042, 12, 7], [-6148, 2628, 20, 8], [-3068, 2796, 10, 6]]
  : PARNU ? [[2887, 1999, 18, 8], [2745, 1822, 14, 8], [2735, 3076, 10, 6]]
    : RAPLA ? [[-2784, 2148, 14, 7], [-554, 3338, 10, 6]]
      : [[1432, 2844, 28, 10], [1470, 2828, 12, 6], [1763, 3216, 18, 8], [521, 3580, 12, 6]];
const CROWS = TALLINN ? [[-5395, 3094, 8, 10], [-3150, 2752, 7, 12], [-6212, 3300, 7, 10], [-2170, 2106, 8, 14]]
  : PARNU ? [[3010, 3350, 9, 14], [2722, 1862, 6, 9], [2742, 3110, 6, 9]]
    : RAPLA ? [[-2738, 1800, 6, 9], [-2800, 2170, 5, 8]]
      : [[1606, 3010, 9, 12], [1018, 2914, 7, 11], [1560, 2960, 6, 9], [60, -70, 5, 9]];
// (the sand of Pärnu's beach has gulls standing about, and the harbours some that go round over the water)
const GULLS = PARNU ? [[3036, 3446, 14, 14], [2960, 3420, 9, 11]] : TALLINN ? [[-5180, 1890, 8, 10], [-6112, 1290, 9, 10]] : [];
const OVER = PARNU ? [[3060, 3530, 34, 5, 12], [2560, 1650, 26, 3, 11]] : TALLINN ? [[-6060, 1180, 30, 5, 13], [-5150, 1700, 34, 5, 14]] : RAPLA ? [] : [[1650, 2830, 22, 3, 10]];      // (x, z, how wide, how many, how high)
// (the race tracks' own tarmac is no road to the map: no pigeons are looked for there; x0, x1, z0, z1, ...)
export const TRACKS = TALLINN ? [-915, -785, -76, 56, -12580, -12380, 6290, 6480] : PARNU ? [-330, 345, -175, 605] : RAPLA ? [-120, 160, -170, 125] : [-660, -50, 10980, 11070];

/** Finland's own rule for how many a phone has (flocks.js). */
export function places(phone) {
  const list = (l, kind) => l.map(([x, z, n, r]) => ({ x, z, n: phone ? Math.ceil(n * 0.6) : n, r, kind }));
  return [...list(PIGEONS, 'pigeon'), ...list(CROWS, 'crow'), ...list(GULLS, 'gull')];
}
export const over = (phone, level) => OVER.map(([x, z, r, n, high]) => ({ x, z, y: level + high, r, n: phone ? Math.ceil(n * 0.5) : n }));

/** Where no leaves lie: Pärnu's beach (the sand's own line, `gSand` in src/world/terrain.js) and Tallinn's velodrome, a model that stands over the ground. */
export const bare = PARNU ? (x, z) => x > 1550 && z > Math.max(2990 + 0.13 * (x - 1650), 3072 + 0.414 * (x - 2100)) - 75
  : TALLINN ? (x, z) => x > -915 && x < -785 && z > -76 && z < 56 : null;
