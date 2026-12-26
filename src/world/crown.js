// A few old streets of stone are higher in their middle than at their kerbs, as they were laid to shed the rain (Martin, 26 Dec 2026: "maybe a few
// streets with a bit of a domed shape so higher in the middle of the road?"). Real ground: the map's own heights are lifted as its square comes, 6 to 11 cm over the
// street's middle and nothing at its kerbs, so a car leans and everything that asks for a height has it. Which streets: `dome` in settkinds.js.
// Nothing at a piece's ends (a junction, a bridge), at a map square's edge (its neighbour knows nothing of it), under trams' rails or by a timed lap. Not on a phone: it
// draws its ground in triangles of 4 m, which would make waves of it. Nor in Estonia, whose hand-made places and laps stand on the ground as it was measured. `?crown=0` without.
import { CITY, HEL, countryOf } from '../city.js';
import { TOUCH } from '../touch.js';
import { KINDS, settKind } from './settkinds.js';
import { settSteps, settStreets } from './settroads.js';
import { jobs } from '../jobs.js';

const ON = KINDS && countryOf(CITY) !== 'ee' && !TOUCH && !(typeof location !== 'undefined' && /[?&]crown=0/.test(location.search));
// (Helsinki Thunder's own squares: its course was driven on the ground as it is)
const NOT = new Set(HEL ? ['2_14', '3_13', '3_14', '4_13'] : []);
const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

export function crownStreets(world) {
  if (!ON) return;
  const { n, res, scale } = world.meta.height, span = (n - 1) * res;
  const raise = (s, r, dome, up) => {
    const P = r.pts, hw = r.w / 2 - 0.2;
    let len = 0, at = 0;
    for (let i = 1; i < P.length; i++) len += Math.sqrt((P[i][0] - P[i - 1][0]) ** 2 + (P[i][1] - P[i - 1][1]) ** 2);
    if (len < 16) return;
    for (let i = 1; i < P.length; i++) {
      const ax = P[i - 1][0] - s.x0, az = P[i - 1][1] - s.z0, dx = P[i][0] - P[i - 1][0], dz = P[i][1] - P[i - 1][1], l = Math.sqrt(dx * dx + dz * dz);
      if (l < 0.1) continue;
      const c0 = Math.max(0, Math.ceil((Math.min(ax, ax + dx) - hw) / res)), c1 = Math.min(n - 1, Math.floor((Math.max(ax, ax + dx) + hw) / res));
      for (let q = Math.max(0, Math.ceil((Math.min(az, az + dz) - hw) / res)), q1 = Math.min(n - 1, Math.floor((Math.max(az, az + dz) + hw) / res)); q <= q1; q++) for (let c = c0; c <= c1; c++) {
        const x = c * res - ax, z = q * res - az, t = Math.min(1, Math.max(0, (x * dx + z * dz) / (l * l))), ex = x - dx * t, ez = z - dz * t, o = (ex * ex + ez * ez) / (hw * hw);
        if (o >= 1) continue;
        const a = at + l * t, y = dome * (1 - o) * ease((Math.min(a, len - a) - 2) / 8) * ease((Math.min(c * res, q * res, span - c * res, span - q * res) - 1) / 8), k = q * n + c;
        if (y > 0.004 && y > (up.get(k) || 0)) up.set(k, y);
      }
      at += l;
    }
  };
  world.onSectorGround(function* (s) {
    if (!s.H || NOT.has(`${s.sx}_${s.sz}`)) return;
    yield* settSteps(world, s);
    const L = settStreets(s), up = new Map();          // (a node of the ground's: how much higher; the highest of the pieces that reach it)
    for (let i = 0; i < L.length; i += 2) {
      const { dome } = settKind(L[i]);
      if (dome && L[i + 1] === 3) raise(s, L[i], dome, up);
      if (jobs.late()) yield;
    }
    for (const [k, y] of up) s.H[k] = Math.min(65535, Math.round(s.H[k] + y / scale));
  });
}
