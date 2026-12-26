// Ahvenisto's rallycross course on the ground (Martin, 25 Dec 2026: "a hole can be make into the drift barrier which can be there permanently",
// "if you ar noticably on the gravel part before the drift part, then the rallycross portion of the overlapping parts is shown to you as gravel
// and when you are drifting you see drift"). The course is src/race/ahvrx.json, written by tools/fin/ahvenisto-rx.py, which says from what.
// Here is what everything else beside the lap asks of it: `inOpen`, where nothing may stand (a rail, the drift course's barrier, a board), and
// `clearRuns`, a list of rails with that ground cut out of it. The tools that write those lists know nothing of the rallycross.
import COURSE from '../../race/ahvrx.json';
import { ringIndex } from '../ringindex.js';

const box = (rings) => { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const r of rings) for (const [x, z] of r) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } return [x0, z0, x1, z1]; };
export function within(rings) {
  const [x0, z0, x1, z1] = box(rings), of = rings.map(ringIndex);
  return (x, z) => { if (x < x0 || x > x1 || z < z0 || z > z1) return false; for (let i = 0; i < of.length; i++) if (of[i](x, z)) return true; return false; };
}
export const inOpen = within(COURSE.open);
// does a thing `r` metres round stand in it?
export const blocks = (x, z, r = 0) => { if (inOpen(x, z)) return true; if (r) for (let k = 0; k < 8; k++) if (inOpen(x + r * Math.cos(k * Math.PI / 4), z + r * Math.sin(k * Math.PI / 4))) return true; return false; };
// or a box a car meets ({ x, z, yaw, hx, hz })?
export function boxBlocks(b) {
  const c = Math.cos(b.yaw), s = Math.sin(b.yaw), n = Math.max(2, Math.ceil(b.hx)), m = Math.max(2, Math.ceil(b.hz));
  for (let i = -n; i <= n; i++) for (let j = -m; j <= m; j++) { const u = b.hx * i / n, v = b.hz * j / m; if (inOpen(b.x + c * u + s * v, b.z - s * u + c * v)) return true; }
  return false;
}
// a line of points [[x, z], ...] less what lies in the open ground: its pieces of over `least` metres, each with how far along it begins
export function clearLine(pts, least = 3) {
  const out = [], len = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]), at = (a, b, f) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
  let now = null, gone = 0;
  const end = () => { if (now && now.long >= least) out.push(now); now = null; };
  for (let k = 0; k + 1 < pts.length; k++) {
    const a = pts[k], b = pts[k + 1], l = len(a, b), n = Math.max(1, Math.ceil(l / 0.25));
    if (!now && !inOpen(a[0], a[1])) now = { from: gone, long: 0, pts: [a] };
    let f0 = 0;
    for (let j = 1; j <= n; j++) {
      const p = at(a, b, j / n), open = inOpen(p[0], p[1]);
      if (open && now) { const q = at(a, b, (j - 1) / n); if (j > 1) { now.pts.push(q); now.long += l * ((j - 1) / n - f0); } end(); }
      else if (!open && !now) { now = { from: gone + l * j / n, long: 0, pts: [p] }; f0 = j / n; }
    }
    if (now && f0 < 1) { now.pts.push(b); now.long += l * (1 - f0); }
    gone += l;
  }
  end();
  return out.map((o) => ({ ...o, pts: o.pts.map((p) => p.map((v) => +v.toFixed(3))) }));
}
// rails and walls ({ pts, from: the lap's station, side, ... }): the ones that lie clear are handed on as they are
export const clearRuns = (runs) => runs.flatMap((r) => {
  if (!r.pts.some((p, k) => inOpen(p[0], p[1]) || (k && blocks((p[0] + r.pts[k - 1][0]) / 2, (p[1] + r.pts[k - 1][1]) / 2)))) return [r];
  return clearLine(r.pts).map((o) => ({ ...r, from: r.from + Math.round(o.from / 2), pts: o.pts, ...(r.cuts && { cuts: r.cuts.map((m) => m - o.from) }) }));
});
