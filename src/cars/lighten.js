// A lighter list of triangles for a piece of a car, over the piece's own corners (src/cars/carlight.js asks for it; it runs in
// the car worker). The scanned bodies are lists of shared corners already; a car made in kit.js is a heap of separate
// triangles, each corner with the normal of its own face, which a simplifier takes for so many loose sheets and leaves
// alone. So corners at one place with one colour are one here, whatever way they face, the simplifier takes away what
// moves the shape less than `err` metres, and each corner of a triangle that is left is the one of its place that faces most
// as the triangle does: the edges stay as sharp as they were, and nothing but the list is new.
import { MeshoptSimplifier } from 'meshoptimizer';

// pos, nrm: three floats a corner; uv: two, or null; list: the piece's list of corners, or null where they stand in their order
// lean: how much a surface's way counts beside its place, m of error for a normal turned right round
// prune: small pieces that stand by themselves may go altogether
export function lighten({ pos, nrm, uv, list, err, lean = 0.1, prune = false }) {
  const n = pos.length / 3, count = list ? list.length : n;
  // one corner for all at the same place with the same picture place, and the rest of them in a chain after it (to a tenth of
  // a millimetre: each part of a car was turned into its place on its own)
  const at3 = new Int32Array(n * 3), ub = uv ? new Int32Array(n * 2) : null;
  for (let i = 0; i < n * 3; i++) at3[i] = Math.round(pos[i] * 1e4);
  if (ub) for (let i = 0; i < n * 2; i++) ub[i] = Math.round(uv[i] * 8192);
  let cap = 1; while (cap < n * 2) cap <<= 1;
  const heads = new Int32Array(cap).fill(-1), one = new Uint32Array(n), next = new Int32Array(n).fill(-1);
  const same = (a, b) => at3[a * 3] === at3[b * 3] && at3[a * 3 + 1] === at3[b * 3 + 1] && at3[a * 3 + 2] === at3[b * 3 + 2] && (!ub || (ub[a * 2] === ub[b * 2] && ub[a * 2 + 1] === ub[b * 2 + 1]));
  for (let i = 0; i < n; i++) {
    let h = Math.imul(at3[i * 3], 73856093) ^ Math.imul(at3[i * 3 + 1], 19349663) ^ Math.imul(at3[i * 3 + 2], 83492791);
    if (ub) h ^= Math.imul(ub[i * 2], 50331653) ^ Math.imul(ub[i * 2 + 1], 12582917);
    h = (h ^ (h >>> 15)) & (cap - 1);
    while (heads[h] >= 0 && !same(heads[h], i)) h = (h + 1) & (cap - 1);
    if (heads[h] < 0) { heads[h] = i; one[i] = i; } else { const k = heads[h]; one[i] = k; next[i] = next[k]; next[k] = i; }
  }
  // (only those are handed over: a corner nobody uses, at the place of another, counts to the simplifier as a second sheet there)
  const num = new Int32Array(n).fill(-1), who = [], at = [];
  const idx = new Uint32Array(count);
  for (let i = 0; i < count; i++) {
    const k = one[list ? list[i] : i];
    if (num[k] < 0) { num[k] = who.length; who.push(k); at.push(at3[k * 3] / 1e4, at3[k * 3 + 1] / 1e4, at3[k * 3 + 2] / 1e4); }
    idx[i] = num[k];
  }
  // (and which way each faces, all its sheets together: a roof whose triangles may lean more than they did mirrors the sky in facets)
  const way = new Float32Array(who.length * 3);
  for (let j = 0; j < who.length; j++) {
    let x = 0, y = 0, z = 0;
    for (let i = who[j]; i >= 0; i = next[i]) { x += nrm[i * 3]; y += nrm[i * 3 + 1]; z += nrm[i * 3 + 2]; }
    const l = Math.sqrt(x * x + y * y + z * z) || 1;
    way[j * 3] = x / l; way[j * 3 + 1] = y / l; way[j * 3 + 2] = z / l;
  }
  const out = MeshoptSimplifier.simplifyWithAttributes(idx, Float32Array.from(at), 3, way, 3, [lean, lean, lean], null, 0, err, prune ? ['ErrorAbsolute', 'Prune'] : ['ErrorAbsolute'])[0];
  for (let i = 0; i < out.length; i++) out[i] = who[out[i]];
  for (let t = 0; t < out.length; t += 3) {
    const a = out[t] * 3, b = out[t + 1] * 3, c = out[t + 2] * 3;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
    for (let k = 0; k < 3; k++) {
      let best = -Infinity, at = out[t + k];
      for (let i = at; i >= 0; i = next[i]) { const d = nrm[i * 3] * x + nrm[i * 3 + 1] * y + nrm[i * 3 + 2] * z; if (d > best) { best = d; at = i; } }
      out[t + k] = at;
    }
  }
  return out;
}
export const lightenReady = () => MeshoptSimplifier.ready;
