// Houses of the map that a hand-made place stands in for only in part: a shopping centre one drives into (halls.js) shares its house of the
// survey with its neighbours, and the neighbours are to stay as they are drawn. A place says the outline it takes and the houses' bases (cm);
// what of them lies inside is left out by whoever draws the square's houses: the recipe houses (houses.js, `hollowOut`) and the plain
// builder (scenery.js, `hollowIn`). Nothing is asked in a square without one.
const spots = new Map();                          // 'sx_sz' -> [{ bases, p, x0, z0, x1, z1 }]
export const within = (p, x, z) => {
  let c = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const a = p[i], b = p[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
};
// key: the map square; bases: the houses' own figures; p: the outline [[x, z] ...] in the game's metres
export function hollow(key, bases, p) {
  const xs = p.map((q) => q[0]), zs = p.map((q) => q[1]);
  if (!spots.has(key)) spots.set(key, []);
  spots.get(key).push({ bases: new Set(bases), p, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) });
}
const hit = (list, base, x, z) => {
  for (let i = 0; i < list.length; i++) { const h = list[i]; if (h.bases.has(base) && x > h.x0 && x < h.x1 && z > h.z0 && z < h.z1 && within(h.p, x, z)) return true; }
  return false;
};
// null, or (base, x, z in the game's metres) -> whether a place stands there instead
export function hollowIn(sector) {
  const list = spots.get(`${sector.sx}_${sector.sz}`);
  return list ? (base, x, z) => hit(list, base, x, z) : null;
}

// a square's file of recipe houses (houses.js `read`) without what lies inside: its triangles as if they were walls (which nobody draws from the
// survey), and its walls, eaves, chimneys and plates gone. MID: the middle the file's own figures count from, SC: their steps a metre.
export function hollowOut(sector, D, MID, SC) {
  const out = hollowIn(sector);
  if (!out || D.hollow) return;
  D.hollow = true;
  const { nv, buf, offset } = sector.buildings, pq = new Int16Array(buf.slice(offset, offset + nv * 6));
  const base = (h) => D.h16[h * 4 + 1], X = (v) => sector.x0 + MID + v / SC, Z = (v) => sector.z0 + MID + v / SC, gone = new Set();
  for (let h = 0; h < D.houses; h++) for (let t = D.h32[h * 3], e = t + D.h32[h * 3 + 1]; t < e; t++) {
    const i = t * 9;
    if (out(base(h), sector.x0 + (pq[i] + pq[i + 3] + pq[i + 6]) * 0.05 / 3, sector.z0 + (pq[i + 2] + pq[i + 5] + pq[i + 8]) * 0.05 / 3)) { D.code[t] = 2; gone.add(h); }
  }
  if (!gone.size) return;
  const keep = (n, size, a, ok) => { let k = 0; for (let i = 0; i < n; i++) if (ok(i)) { if (k !== i) a.copyWithin(k * size, i * size, (i + 1) * size); k++; } return k; };
  // (its walls, each with its own points along its top)
  const W = D.w16, now = new Int32Array(D.walls).fill(-1);
  let k = 0, p = 0, q = 0;
  for (let w = 0; w < D.walls; w++) {
    const o = w * 7, np = D.w8[w * 5 + 4], h = W[o + 5];
    if (!(gone.has(h) && out(base(h), X((W[o] + W[o + 2]) / 2), Z((W[o + 1] + W[o + 3]) / 2)))) {
      W.copyWithin(k * 7, o, o + 7); D.w8.copyWithin(k * 5, w * 5, w * 5 + 5); D.pts.copyWithin(q * 2, p * 2, (p + np) * 2);
      now[w] = k++; q += np;
    }
    p += np;
  }
  D.walls = k;
  const E = D.e16, C = D.c16;
  D.eaves = keep(D.eaves, 13, E, (i) => !(gone.has(E[i * 13]) && out(base(E[i * 13]), X((E[i * 13 + 1] + E[i * 13 + 4]) / 2), Z((E[i * 13 + 3] + E[i * 13 + 6]) / 2))));
  D.chims = keep(D.chims, 8, C, (i) => !(gone.has(C[i * 8]) && out(base(C[i * 8]), X(C[i * 8 + 1]), Z(C[i * 8 + 2]))));
  if (D.plates) {
    const ok = (i) => now[D.p16[i * 5 + 4]] >= 0, was = D.plates, marks = Array.from({ length: was }, (_, i) => ok(i));
    keep(was, 2, D.p8, (i) => marks[i]);
    D.plates = keep(was, 5, D.p16, (i) => marks[i]);
    for (let i = 0; i < D.plates; i++) D.p16[i * 5 + 4] = now[D.p16[i * 5 + 4]];
  }
}
