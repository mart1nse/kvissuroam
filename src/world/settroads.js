// Which streets of a map square are laid in stone, for what lies under the wheels there: the crown some have (crown.js) and the drone of old stones
// (settfeel.js). The picture of them is roadtex.js's own. The city's roads are one list for the whole map (world.vectors), so they are sorted by square once,
// when a square of stone first asks; a square's own few are looked out when it comes, in steps, and forgotten with it.
import { jobs } from '../jobs.js';

const TYPES = new Set(['Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Tänav', 'Muu tee', 'Ramp või ühenduste']);
const M = 12;
let sorted = null;
const own = new WeakMap();        // (a square's outlines of stone, or the square itself where the map says it of the road, Hämeenlinna: -> { boxes, roads })
const keyOf = (s) => (s.pave && s.pave.stone) || s;

function sort(world) {
  const { size, grid0 } = world.meta.sector, by = new Map();
  for (const r of world.vectors.roads) {
    const P = r.pts;
    if (P.length < 2 || r.w < 3 || r.e || !TYPES.has(r.type)) continue;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (let i = 0; i < P.length; i++) { const p = P[i]; if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < z0) z0 = p[1]; if (p[1] > z1) z1 = p[1]; }
    for (let a = Math.floor((z0 - M - grid0) / size); a <= Math.floor((z1 + M - grid0) / size); a++) for (let b = Math.floor((x0 - M - grid0) / size); b <= Math.floor((x1 + M - grid0) / size); b++) {
      const k = b * 4096 + a, l = by.get(k);
      if (l) l.push(r); else by.set(k, [r]);
    }
  }
  return by;
}
function boxesOf(rings) {
  const B = new Int32Array(rings.length * 4);
  for (let k = 0, o = 0; k < rings.length; k++, o += 4) {
    const q = rings[k];
    let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    for (let i = 0; i < q.length; i += 2) { if (q[i] < x0) x0 = q[i]; if (q[i] > x1) x1 = q[i]; if (q[i + 1] < z0) z0 = q[i + 1]; if (q[i + 1] > z1) z1 = q[i + 1]; }
    B[o] = x0; B[o + 1] = z0; B[o + 2] = x1; B[o + 3] = z1;
  }
  return B;
}
// is a point of the map on the square's stones (src/world/tln/pavefile.js: outlines in steps of 2 cm from the square's corner)
export function onStone(s, x, z) {
  const rings = s.pave && s.pave.stone, o = rings && own.get(rings);
  if (!o || !o.boxes) return false;
  const B = o.boxes, px = (x - s.x0) * 50, pz = (z - s.z0) * 50;
  let on = false;
  for (let k = 0, b = 0; k < rings.length; k++, b += 4) {
    if (px < B[b] || pz < B[b + 1] || px > B[b + 2] || pz > B[b + 3]) continue;
    const q = rings[k];
    for (let i = 0, n = q.length, j = n - 2; i < n; j = i, i += 2) if (q[i + 1] > pz !== q[j + 1] > pz && px < (q[j] - q[i]) * (pz - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) on = !on;
  }
  return on;
}
// how a road's middle and both its ends' thirds lie on stone: 0 to 3 of them
function onIt(s, r) {
  const P = r.pts;
  let len = 0, at = 0, k = 0, n = 0;
  for (let i = 1; i < P.length; i++) len += Math.sqrt((P[i][0] - P[i - 1][0]) ** 2 + (P[i][1] - P[i - 1][1]) ** 2);
  for (let i = 1; i < P.length && k < 3; i++) {
    const dx = P[i][0] - P[i - 1][0], dz = P[i][1] - P[i - 1][1], l = Math.sqrt(dx * dx + dz * dz) || 1e-6;
    for (let w; k < 3 && (w = len * (0.2 + 0.3 * k)) <= at + l; k++) if (onStone(s, P[i - 1][0] + dx * (w - at) / l, P[i - 1][1] + dz * (w - at) / l)) n++;
    at += l;
  }
  return n;
}
// a square's streets of stone, made ready: [road, how much of it is (1 to 3)] one after another; to be asked before `settStreets` has them
export function* settSteps(world, s) {
  const key = keyOf(s), rings = key === s ? null : key;
  if (own.has(key)) return;
  if (!sorted) { sorted = sort(world); if (jobs.late()) yield; }
  const o = { boxes: rings && boxesOf(rings), roads: null }, { size, grid0 } = world.meta.sector, all = sorted.get(Math.round((s.x0 - grid0) / size) * 4096 + Math.round((s.z0 - grid0) / size)) || [];
  own.set(key, o);
  const got = [];
  for (let i = 0; i < all.length; i++) { const n = rings ? onIt(s, all[i]) : all[i].s === 1 ? 3 : 0; if (n) got.push(all[i], n); if (jobs.late()) yield; }
  o.roads = got;
}
export function settKnown(s) { const o = own.get(keyOf(s)); return !!o && o.roads !== null; }
const NONE = [];
export function settStreets(s) { const o = own.get(keyOf(s)); return (o && o.roads) || NONE; }
