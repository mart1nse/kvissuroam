// Walls dressed with a page's units in the Pärnu preview (PRN_PREVIEW; tools/prn/blender/house.py makes the units): a wall
// of a map block gets bays with their windows set in, laid end to end and stretched a little to fit, a pilaster over every
// joint, a cornice along its top, and pieces of their own round the corners that stand out. The block stays behind (its
// roof, what stops a car); the units' face stands `out` metres before it, so there is room behind for a window's depth.
//
//   dressWalls(lay, [[a, b, n], ...], y, { bays: ['mw0', 'mw1'], w: 2.86, pil: 'mpil', cor: 'mcor', corn: 'mcorn', cornq: 'mcornq' })
//
// a, b: a wall's ends on the map ([x, z]), n: which way it looks; `beside`: walls that are not dressed here but meet these.
const DOT = (p, q) => p[0] * q[0] + p[1] * q[1];
const NEAR = 0.8;                                             // (two walls' ends this near are one corner)

// a wall from the end its units start at, so that their front is to n: { a, b, n, u, len }
export function wallLine(a, b, n) {
  if (-(b[1] - a[1]) * n[0] + (b[0] - a[0]) * n[1] < 0) [a, b] = [b, a];
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
  return { a, b, n, u, len };
}
// what a wall's end does: 1 it stands out (another wall goes round to the back there), -1 it lies in a nook, 0 nothing meets it
function endKind(w, at, way, all) {
  for (const o of all) {
    if (o === w || (Math.hypot(o.a[0] - at[0], o.a[1] - at[1]) > NEAR && Math.hypot(o.b[0] - at[0], o.b[1] - at[1]) > NEAR)) continue;
    const d = DOT(o.n, way);
    if (d > 0.7) return { k: 1, o };
    if (d < -0.7) return { k: -1, o };
  }
  return { k: 0, o: null };
}
export function dressWalls(lay, list, y, { bays, w = 2.86, pil = null, pilW = 0.5, cor = null, corn = null, cornW = 2, cornq = null, cornIn = 0.6, out = 0.18, beside = [], seed = 0, tint = 1, skip = null } = {}) {
  const walls = list.map(([a, b, n]) => wallLine(a, b, n)), all = [...walls, ...beside.map(([a, b, n]) => wallLine(a, b, n))], done = new Set();
  let k = seed;
  for (const q of walls) {
    const { n, u } = q, back = [-u[0], -u[1]];
    const A = endKind(q, q.a, back, all), B = endKind(q, q.b, u, all);
    const s0 = -A.k * out, s1 = q.len + B.k * out, at = (s) => [q.a[0] + u[0] * s + n[0] * out, q.a[1] + u[1] * s + n[1] * out];
    // the bays, and a pilaster over each joint (at an end with no corner piece, one that ends the wall)
    const L = s1 - s0, m = Math.max(1, Math.round(L / w));
    for (let i = 0; i < m; i++) {
      const p = at(s0 + (L * i) / m), r = at(s0 + (L * (i + 1)) / m), unit = L < w * 0.62 ? null : bays[k++ % bays.length];
      if (unit && !(skip && skip((p[0] + r[0]) / 2, (p[1] + r[1]) / 2))) lay.stretch(unit, p, r, y, y, n, n, tint, { len: w });
      if (pil && i) { const c = at(s0 + (L * i) / m); lay.put(pil, c[0], y, c[1], Math.atan2(n[0], n[1]), tint); }
    }
    if (pil) for (const [e, s, d] of [[A, s0, 1], [B, s1, -1]]) if (e.k <= 0 || !cor) { const c = at(s + d * pilW / 2); lay.put(pil, c[0], y, c[1], Math.atan2(n[0], n[1]), tint); }
    // the corners that stand out: one piece for the two walls (its front to the wall whose right hand the other is)
    for (const [e, s] of [[A, s0], [B, s1]]) {
      if (e.k < 1) continue;
      const c = at(s), key = `${Math.round(c[0] * 2)},${Math.round(c[1] * 2)}`;
      if (done.has(key)) continue;
      done.add(key);
      const f = n[1] * e.o.n[0] - n[0] * e.o.n[1] > 0 ? n : e.o.n;
      for (const name of [cor, cornq]) if (name) lay.put(name, c[0], y, c[1], Math.atan2(f[0], f[1]), tint);
    }
    if (corn) {
      const c0 = s0 + (A.k > 0 && cornq ? cornIn : 0), c1 = s1 - (B.k > 0 && cornq ? cornIn : 0), g = Math.max(1, Math.round((c1 - c0) / cornW));
      for (let i = 0; i < g; i++) lay.stretch(corn, at(c0 + ((c1 - c0) * i) / g), at(c0 + ((c1 - c0) * (i + 1)) / g), y, y, n, n, tint, { len: cornW });
    }
  }
}
