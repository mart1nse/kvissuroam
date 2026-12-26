// How rough the stones under our own car are (Martin, 26 Dec 2026, of the eighth idea for the streets of stone: "Rumble you can feel: older streets shake
// and sound rougher than new ones"; settkinds.js says how old a street is). Looked up every 3 m driven, near the car alone, and eased, so
// the drone under the car swells as it turns into an old street. For the eye and the ear only: the body trembles on its springs by a few millimetres,
// and the tyres drum (src/audio.js, `car.setts`). No wheel is lifted, no grip changes, no lap knows of it. `?rumble=0` without.
import { GOOD, KINDS, settKind } from './settkinds.js';
import { onStone, settKnown, settSteps, settStreets } from './settroads.js';
import { jobs } from '../jobs.js';

const ON = KINDS && !(typeof location !== 'undefined' && /[?&]rumble=0/.test(location.search));
const ROUGH = [0.10, 0.34, 0.68, 1];                  // (by age: newly laid, good, worn, old)
let ax = Infinity, az = Infinity, want = 0, now = 0, ph = 0;

// how rough it is at a place, 0 to 1: 0 no stones, -1 not known yet
function under(world, x, z) {
  const s = world.squareAt(x, z);
  if (!s || !settKnown(s)) return -1;
  const L = settStreets(s), stone = onStone(s, x, z);
  if (!stone && s.pave) return 0;
  let best = 1e9, hit = null;
  for (let k = 0; k < L.length; k += 2) {
    const r = L[k], P = r.pts;
    for (let i = 1; i < P.length; i++) {
      const a = P[i - 1], b = P[i], dx = b[0] - a[0], dz = b[1] - a[1], t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
      const ex = x - a[0] - dx * t, ez = z - a[1] - dz * t, d = ex * ex + ez * ez;
      if (d < best) { best = d; hit = r; }
    }
  }
  if (hit && best < (hit.w / 2 + 1) * (hit.w / 2 + 1)) return ROUGH[settKind(hit).age];
  return stone ? ROUGH[GOOD] : 0;                    // (a square of setts)
}
// (each square's streets of stone are looked out as it comes)
export function settFeelStart(world) {
  if (ON) world.onSectorLoad((s) => { jobs.add(function* () { yield* settSteps(world, s); }, 'stone streets'); });
}
// once a frame, for our own car on its wheels: says it in `car.setts` for the sound, and lets the body drawn (its group) tremble
// (grounded: 1 on its wheels, 0 in the air or tipped)
export function settFeel(world, car, group, dt, grounded) {
  if (!ON) return;
  const dx = car.x - ax, dz = car.z - az;
  if (dx * dx + dz * dz > 9) {
    want = under(world, car.x, car.z);
    if (want < 0) want = 0; else { ax = car.x; az = car.z; }
  }
  const to = want * grounded;
  now += (to - now) * Math.min(1, dt * 7);
  if (now < 0.004) { now = 0; car.setts = 0; return; }
  car.setts = now;
  const v = Math.sqrt(car.vx * car.vx + (car.vy || 0) * (car.vy || 0)), k = now * now * Math.min(1, v / 7) * (1 - 0.4 * Math.min(1, v / 30));
  if (k < 0.01) return;
  ph += dt * Math.min(58, 14 + 5 * v);               // (at most some 9 a second: quicker than that the eye takes for a blur)
  if (ph > 6283.18530718) ph -= 6283.18530718;
  group.position.y += k * (0.0022 * Math.sin(ph) + 0.0016 * Math.sin(ph * 0.61 + 1.7));
  group.rotation.x += k * 0.0012 * Math.sin(ph * 0.83 + 0.6);
  group.rotation.z += k * 0.0014 * Math.sin(ph * 0.47 + 2.9);
}
