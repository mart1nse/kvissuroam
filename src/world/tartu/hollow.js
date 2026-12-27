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

// ---- a doorway through a wall that stays as it is drawn: a sight whose outside is the map's own, painted or a recipe's, with halls behind it
// (halls.js; Pärnu's and Rapla's: a plan's `ways`). Said before a square is built; what of a wall lies in the doorway is left out by whoever draws
// it: the recipe houses (houses.js, their parts houseparts.js), the plain builder (scenery.js, `cutPlain`) and the painted fronts (houseskin.js).
// The recipe's own frame covers the cut.
const ways = [];
export function doorway(x, z, nx, nz, w, y0, y1) { ways.push({ x, z, nx, nz, w: w / 2, y0, y1 }); }
// the doorways in the wall that runs from a on by (ux, uz) for L metres and faces (nx, nz): [[from, to along it, foot, top (the map's height)] ...] or null
export function doorsIn(ax, az, ux, uz, L, nx, nz) {
  let got = null;
  for (let i = 0; i < ways.length; i++) {
    const d = ways[i], dx = d.x - ax, dz = d.z - az, s = dx * ux + dz * uz;
    if (s < -d.w || s > L + d.w || Math.abs(dx * nx + dz * nz) > 0.9 || d.nx * nx + d.nz * nz < 0.9) continue;
    (got ||= []).push([s - d.w, s + d.w, d.y0, d.y1]);
  }
  return got;
}
// whether something set on a wall there hangs in a doorway
export function inDoorway(x, y, z) {
  for (let i = 0; i < ways.length; i++) {
    const d = ways[i], dx = x - d.x, dz = z - d.z;
    if (Math.abs(dx * d.nx + dz * d.nz) < 1.2 && Math.abs(dx * d.nz - dz * d.nx) < d.w + 0.5 && y > d.y0 - 0.6 && y < d.y1 + 0.3) return true;
  }
  return false;
}
// a wall's triangles [[[x, y, z] x 3] ...] without what lies in its doorways (s0: where along (ux, uz) the wall's own metres begin)
export function cutDoors(tris, ux, uz, s0, doors) {
  const S = (p) => p[0] * ux + p[2] * uz - s0, Y = (p) => p[1];
  const half = (poly, at, line, sign) => {
    const out = [];
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length], p = (at(a) - line) * sign, q = (at(b) - line) * sign;
      if (p >= 0) out.push(a);
      if (p * q < 0) { const t = p / (p - q); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); }
    }
    return out;
  };
  let list = tris;
  for (const [a, b, y0, y1] of doors) {
    const next = [];
    for (const t of list) {
      if (Math.max(S(t[0]), S(t[1]), S(t[2])) <= a || Math.min(S(t[0]), S(t[1]), S(t[2])) >= b || Math.max(t[0][1], t[1][1], t[2][1]) <= y0 || Math.min(t[0][1], t[1][1], t[2][1]) >= y1) { next.push(t); continue; }
      const mid = half(half(t, S, a, 1), S, b, -1);
      for (const p of [half(t, S, a, -1), half(t, S, b, 1), half(mid, Y, y1, 1), half(mid, Y, y0, -1)]) for (let i = 2; i < p.length; i++) next.push([p[0], p[i - 1], p[i]]);
    }
    list = next;
  }
  return list;
}
// the doorways in the houses of a map square, or null (a house belongs to one square and may reach far into the next); and the plain builder's walls
// (scenery.js) opened there: corners nv on are free for what a cut triangle leaves, `like(from, to)` gives a new corner what the old one had
const REACH = 150;
export function doorsOf(x0, z0, span) {
  const l = ways.filter((d) => d.x > x0 - REACH && d.x < x0 + span + REACH && d.z > z0 - REACH && d.z < z0 + span + REACH);
  return l.length ? l : null;
}
export const ROOM = 288;                          // (corners)
export function cutPlain(list, pos, nor, kind, nv, x0, z0, like) {
  let o = nv;
  for (let t = 0; t < nv; t += 3) {
    if (kind[t] === 1) continue;
    const i = t * 3;
    let holes = null, ux = 0, uz = 0;
    for (const d of list) {
      const dx = pos[i] + x0 - d.x, dz = pos[i + 2] + z0 - d.z;
      if (Math.abs(dx * d.nx + dz * d.nz) > 0.9 || nor[i] * d.nx + nor[i + 2] * d.nz < 0.9) continue;
      if (!holes) { holes = []; ux = -d.nz; uz = d.nx; }           // (a long wall has all its doors along one line)
      const s = (d.x - x0) * ux + (d.z - z0) * uz;
      holes.push([s - d.w, s + d.w, d.y0, d.y1]);
    }
    if (!holes) continue;
    const tri = [0, 3, 6].map((k) => [pos[i + k], pos[i + k + 1], pos[i + k + 2]]), got = cutDoors([tri], ux, uz, 0, holes);
    if ((got.length === 1 && got[0] === tri) || o + got.length * 3 > nv + ROOM) continue;
    for (let k = 0; k < 9; k++) pos[i + k] = 0;
    for (const g of got) for (const p of g) { like(t, o); pos[o * 3] = p[0]; pos[o * 3 + 1] = p[1]; pos[o * 3 + 2] = p[2]; o++; }
  }
}
