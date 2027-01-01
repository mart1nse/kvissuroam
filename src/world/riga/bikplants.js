// The bushes of the Biķernieki lap that the laser did not tell apart from the wood: the ones that grow through its fences and hang over its
// walls, a clipped hedge, weeds on an old wall (`plants` of bikernieki-plan.json, out of tools/riga/bikernieki/plants.json). They are the
// realistic trees' own leafy bush, each with its size and tint, one piece of copies a stretch of ground: no picture or program more.
import { jobs } from '../../jobs.js';
import { leafyPlants } from '../streetkit.js';
import PLAN from './bikernieki-plan.json';

// what each grows in, as the bush's own green multiplied
const TINT = { green: [1, 1, 1], dark: [0.62, 0.74, 0.62], lime: [1.35, 1.3, 0.7], yellow: [1.9, 1.35, 0.5], red: [1.8, 0.7, 0.6], copper: [1.5, 0.88, 0.62], dry: [1.25, 0.95, 0.8], thuja: [0.5, 0.74, 0.56] };
const SQUARE = 110;

export function* plants(group, h, { shadows = true, phone = false, list = PLAN.plants || [] } = {}) {
  const all = new Map();
  for (const p of list) { const k = `${Math.floor(p[1] / SQUARE)} ${Math.floor(p[2] / SQUARE)}`; let l = all.get(k); if (!l) all.set(k, (l = [])); l.push(p); }
  for (const l of all.values()) {
    const kit = leafyPlants(group, shadows);
    if (!kit.ok) return;
    for (const [tint, x, z, wide, high, deep, yaw, up] of l) {
      const y = h(x, z) + up - 0.06, t = TINT[tint] || TINT.green, g = 0.88 + 0.24 * Math.abs(Math.sin(x * 12.9 + z * 7.3));
      if (tint === 'thuja') kit.thuja(x, y, z, high, wide / 2, Math.round(x * 7), t); else kit.bush(x, y, z, wide, high, yaw, [t[0] * g, t[1] * g, t[2] * g], deep);
      if (jobs.late()) yield;
    }
    const im = kit.finish(true);
    if (im) { im.name = 'bikernieki bushes'; im.userData.within = phone ? 170 : 300; }
    yield;
  }
}
