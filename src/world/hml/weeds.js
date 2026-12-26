// Weeds where nobody sweeps (Martin, 22 Dec 2026, the ten things for a more life-like circuit: "weeds and moss: in the joints,
// at the foot of the walls, round the tyre stacks"): at the foot of the concrete walls, thickest at the slabs' joints, round
// the paddock's buildings and the grandstand's foot, and behind the tyre wall, in stretches of their own with bare ones between.
// Only the places: plants.js draws them as its own small tufts.
import AHVENISTO from '../../race/ahvenisto.json';
import RAILS from './rails.js';
import { paddockSolids } from './paddock.js';
import { KERB_BACK } from './seen.js';

const P = AHVENISTO.pts, HW = AHVENISTO.hw;
const hash = (a, b) => { const s = Math.sin(a * 91.7 + b * 247.3) * 24634.6345; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };

export function weedSpots(phone) {
  const out = [], thin = phone ? 0.45 : 1;
  const clear = (x, z) => { for (let i = 0; i < P.length; i++) { const dx = P[i][0] - x, dz = P[i][1] - z, w = HW[i] + 0.15; if (dx * dx + dz * dz < w * w) return false; } return true; };
  // along a line, `off` metres to each side of it; every `joint` metres one is likelier
  const along = (pts, sides, seed, joint = 0) => {
    let s = 0;
    for (let k = 0; k + 1 < pts.length; k++) {
      const [ax, az] = pts[k], [bx, bz] = pts[k + 1], l = Math.hypot(bx - ax, bz - az) || 1e-6, ux = (bx - ax) / l, uz = (bz - az) / l;
      for (const off of sides) for (let u = 0; u < l; u += 0.33) {
        const at = s + u, full = swell(at / 9, seed + off) - 0.42, near = joint && Math.abs(((at + joint / 2) % joint) - joint / 2) < 0.2 ? 0.4 : 0;
        if (hash(at * 3.1, off + seed) > (full * 1.3 + near * (full > -0.15 ? 1 : 0.3)) * thin) continue;
        const o = off + (hash(at, seed) - 0.5) * 0.16, x = ax + ux * u - uz * o, z = az + uz * u + ux * o;
        if (clear(x, z)) out.push([x, z, hash(at * 1.7, seed + 2) * 1.2 - 0.62 + 0.3 * full]);
      }
      s += l;
    }
  };
  RAILS.runs.forEach((run, k) => { if (run.kind === 'wall') along(run.pts, [-0.36, 0.36], k, 2); else if (run.tyres) along(run.pts, [-0.3, 0.3], k + 50); });
  along(KERB_BACK, [-0.1, 0.12], 90);                    // (the sand behind the last bend's kerb)
  paddockSolids().forEach((b, k) => {
    const c = Math.cos(b.yaw), s = Math.sin(b.yaw), at = (u, v) => [b.x + c * u + s * v, b.z - s * u + c * v], x = b.hx, z = b.hz;
    along([at(-x, -z), at(x, -z), at(x, z), at(-x, z), at(-x, -z)], [k === 5 ? 0.3 : 0.16, k === 5 ? -0.3 : -0.16], 100 + k);
  });
  return out;
}
