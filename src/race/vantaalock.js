// Where in Helsinki the wheels have Rapla's lock and Rapla's quickness against a slide: the whole of Vantaa's kart track (Martin, 24 Dec 2026:
// "Rapca steering angles and quickness for the whole kart track too"; src/race/ahvlock.js stadiumLock, src/main.js): inside the course's
// outline and 25 m round it, run-offs, links and paddock with it, fading into the town's own over the next 30. By place alone, as Ahvenisto's.
import VK from './vantaa.json';
import { stadiumLock, zoneShare } from './ahvlock.js';
import { padShare } from './driftpads.js';

function outline(P) {
  const q = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]), left = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0;
  const half = (L) => { const h = []; for (const p of L) { while (h.length > 1 && !left(h[h.length - 2], h[h.length - 1], p)) h.pop(); h.push(p); } h.pop(); return h; };
  return [...half(q), ...half(q.reverse())];
}
export const kartShare = zoneShare(outline(VK.pts), 25, 30);
// (and the city's drift pads with it: driftpads.js)
const share = (x, z) => Math.max(kartShare(x, z), padShare(x, z));
export const kartLock = (world, town, area, rate) => stadiumLock(world, town, area, rate, share);
