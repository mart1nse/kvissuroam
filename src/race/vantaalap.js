// Vantaa's kart track as Rapla's modules know a lap ({ pts, hw, length }: the middle of the tarmac and half its width at each
// point), for what is shared with KART: the drift score and its limits (src/race/driftscore.js; Martin, 24 Dec 2026: "add drift to
// Vantaa kart with same approach as in rapla") and the ground's exact edge (src/race/trackedge.js). The page and the server read it.
import VK from './vantaa.json';
import { trackLimits } from './raplalimits.js';

const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
const pts = VK.L.map((l, i) => mid(l, VK.R[i]));
export const VANTAA_LAP = {
  pts,
  hw: VK.L.map((l, i) => Math.hypot(l[0] - VK.R[i][0], l[1] - VK.R[i][1]) / 2),
  length: pts.reduce((s, p, i) => { const q = pts[(i + 1) % pts.length]; return s + Math.hypot(q[0] - p[0], q[1] - p[1]); }, 0),
  finish: VK.finish, checkpoints: VK.checkpoints,
  // (its white lines are the limit everywhere; KART's has a few drawn further out, raplarelax.js)
  limits: () => trackLimits(VANTAA_LAP),
};
