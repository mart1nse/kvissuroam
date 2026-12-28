// The houses of Tartu's centre and Karlova as they stand, only on ?city=tartu&fin=1 (22 Dec 2026, Martin, of Hämeenlinna's
// fronts: "perhaps try the city centre streets and houses lika küüni, rüütli magasiini and all the neghbourhood, also do
// karlova aswell and then lets see. but yes, put it under the fin=1 only"). tools/tartu/houses.py takes the map's houses
// apart into walls that know their own ends, storeys, windows' columns and door, gives each house its kind and colours
// (read off street photographs, tools/tartu/looks.txt) and its roof an overhang and chimneys. This file draws them:
//  - one merged piece a map square, one program for all, no picture: boards, bricks, render, tiles and seams at their real
//    sizes, a window a hole with the pane inside the wall (worked out in the pixel, src/world/hml/houses.js)
//  - a house's colours stand once in one small table on the card (looks.bin), not on every corner: a square's houses
//    take some two thirds of what the generic ones do there
//  - a house a place has taken apart by hand (`hide`, `cut`, `plain`... in walls.extra) goes to the generic builder as before; a
//    colour set by hand is kept, and one painted by hand has its other sides in the paint's own kind and colours
//    (tools/tartu/painted.txt). The Toomemägi lap's houses too since the same evening ("start with the toomemägi lap").
// Pärnu's whole town the same way on ?city=parnu&fin=1 (its own files and colours, src/city.js TOWN_DIR).
// Tartu's new houses (23 Dec 2026, Martin: "the architecture for instance in kvissentali, tartu is more funk style. can you check
// perhaps detailplaneerings ofr tartu areas and let that guide the architecture?") are a kind of their own, `funkis`: no rows of
// windows but plates, each a window, a glass door, a panel of the house's second stuff ... at its own place on the wall
// (tools/tartu/funkis.py, from the slanted air photographs or by rule), drawn some centimetres before it.
// Only for the eye: the world's walls, roofs and ground are the map's own (tools/toome-parity.mjs).
import * as THREE from 'three';
import { DATA, HOUSE_SQUARES, RIGA, TOWN_DIR } from '../../city.js';
import { jobs } from '../../jobs.js';
import { fadeInto } from '../../reflect.js';
import { cardOnly } from '../cardonly.js';
import { SC, MID, cellPlaces, sortCells, cellBounds, createHouseCells } from '../housecells.js';
import { HOUSE_GLSL } from '../hml/houses.js';
import { LIT } from '../../wetalpha.js';
import { ROOM, ROOMS } from '../rooms.js';
import { LOWLIGHT, LOW_UNIFORMS } from '../lowlight.js';
import { ALONG, ALONG_VERTEX, WALL_ALONG } from '../alongwall.js';
import { bareTo } from './bare.js';
import { doorsIn, hollowOut } from './hollow.js';

// by kind (tools/tartu/houses.py KIND)
export const KIND = { shed: 0, timber: 1, cottage: 2, stonetimber: 3, classic: 4, plaster: 5, block: 6, silicate: 7, redbrick: 8, element: 9, modern: 10, modernwood: 11, hall: 12, office: 13, funkis: 14 };
export const LOOK = {
  //      shed  tim   cot   sto   cla   pla   blo   sil   red   ele   mod   mwo   hal   off   fun
  w:     [0.6, 1.02, 0.98, 1.02, 1.12, 1.25, 1.45, 1.5, 1.15, 1.75, 1.6, 1.1, 3.6, 1.8, 1.6],
  h:     [0.6, 1.62, 1.45, 1.6, 1.95, 1.45, 1.4, 1.4, 1.75, 1.4, 1.75, 1.6, 0.9, 2.3, 1.5],
  sill:  [1.1, 0.78, 0.75, 0.8, 0.85, 0.85, 0.88, 0.85, 0.9, 0.9, 0.55, 0.6, 3.0, 0.6, 0.8],
  deep:  [0.05, 0.06, 0.06, 0.07, 0.17, 0.13, 0.14, 0.12, 0.2, 0.1, 0.13, 0.08, 0.06, 0.08, 0.17],
};
export const EDGE = 0.6;                         // no window nearer a wall's end than this
export const WINDOWLESS = 1, SPARSE = 2, FIREWALL = 3, SHOP = 4, TWODOORS = 8, DORMER = 64, FRONT = 128;      // a wall's style
const THICK = 0.15;                               // (m) the edge of a roof seen from the side
// a plate of a new house's front: its code's low four bits, then flags (tools/tartu/funkis.py)
export const FACET = 32;
export const PLATE = { window: 0, glass: 1, panel: 2, garage: 3, door: 4, slit: 5 }, FRAMED = 16, CANOPY = 32, RAIL = 64;
export const hash = (a, b) => { let x = (a * 73 + b * 151 + 17) | 0; x ^= x >> 5; x = (x * 61) & 1023; x ^= x >> 3; return x & 1023; };

// ------------------------------------------------------------------ the files
async function unpack(name) {
  const r = await fetch(`${DATA}${TOWN_DIR}/houses/${name}.bin`);
  if (!r.ok) throw new Error(`${name}: ${r.status}`);
  const buf = await r.arrayBuffer(), u8 = new Uint8Array(buf, 0, 2);
  if (u8[0] !== 0x1f || u8[1] !== 0x8b) return buf;                       // (a server that unpacked it for us)
  return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

// a square's file (its order: tools/tartu/houses.py)
function read(buf) {
  const n = new Uint32Array(buf, 4, 6), [tris, houses, walls, pts, eaves, chims] = n;
  let o = 28;
  const take = (T, len) => { const a = new T(buf, o, len); o += a.byteLength; return a; };
  const D = { tris, houses, walls, eaves, chims, h32: take(Int32Array, houses * 3), h16: take(Int16Array, houses * 4), w16: take(Int16Array, walls * 7), pts: take(Int16Array, pts * 2), e16: take(Int16Array, eaves * 13), c16: take(Int16Array, chims * 8), w8: take(Uint8Array, walls * 5), code: take(Uint8Array, tris) };
  // (a square with new houses has their plates after the rest)
  o = (o + 3) & ~3;
  D.plates = o + 4 <= buf.byteLength ? new Uint32Array(buf, o, 1)[0] : 0;
  if (D.plates) { o += 4; D.p16 = take(Int16Array, D.plates * 5); D.p8 = take(Uint8Array, D.plates * 2); }
  // (and one of Riga's with what stands out of its tenements' fronts: tools/riga/tenements.py; a figure of FACET and over is a Blender part's place)
  if (RIGA) {
    if (!D.plates) o += 4;
    o = (o + 3) & ~3;
    D.facets = o + 4 <= buf.byteLength ? new Uint32Array(buf, o, 1)[0] : 0;
    if (D.facets) { o += 4; D.f16 = take(Int16Array, D.facets * 13); D.f8 = take(Uint8Array, D.facets); }
  }
  return D;
}

// ------------------------------------------------------------------ the shapes of a square
function* geometrySteps(sector, D, row0, generic) {
  const { nv, buf, offset } = sector.buildings;
  const pq = new Int16Array(buf.slice(offset, offset + nv * 6)), nq = new Int8Array(buf, offset + nv * 6, nv * 3);
  let nr = 0, np = 0;
  for (let t = 0; t < D.tris; t++) if (D.code[t] === 1 || D.code[t] === 3) nr++;
  for (let w = 0; w < D.walls; w++) np += D.w8[w * 5 + 4] - 1;
  const first = new Int32Array(D.plates ? D.walls : 0);          // (where a wall's top line begins)
  let more = 0;
  for (let w = 1; w < first.length; w++) first[w] = first[w - 1] + D.w8[w * 5 - 1];
  for (let i = 0; i < D.plates; i++) more += (D.p8[i * 2] & 15) === PLATE.panel ? D.w8[D.p16[i * 5 + 4] * 5 + 4] - 1 : 1;
  let sheets = 0;
  if (RIGA) for (let i = 0; i < D.facets; i++) if (D.f8[i] < FACET) sheets++;
  const max = nr * 3 + np * 4 + D.eaves * 12 + D.chims * 20 + (more + sheets) * 4 + 96;        // (96: for the doorways cut into a wall)
  const G = {
    n: 0, k: 0, row: 0,
    pos: new Int16Array(max * 4), nor: new Int8Array(max * 4), aW: new Int16Array(max * 4), aN: new Int16Array(max * 4),
    idx: new (max > 65535 ? Uint32Array : Uint16Array)(nr * 3 + np * 6 + D.eaves * 18 + D.chims * 30 + (more + sheets) * 6 + 144),
  };
  // ---- roofs and odd bits of wall: the map's own triangles, corners shared along a plane
  for (let h = 0; h < D.houses; h++) {
    if (generic[h]) continue;
    roofOf(G, D, h, pq, nq, row0);
    if (jobs.late()) yield;
  }
  yield;
  // ---- walls
  for (let w = 0, p = 0; w < D.walls; p += D.w8[w * 5 + 4], w++) {
    if (!generic[D.w16[w * 7 + 5]]) wallOf(G, D, w, p, row0, sector.x0 + MID, sector.z0 + MID);
    if ((w & 63) === 0 && jobs.late()) yield;
  }
  yield;
  for (let e = 0; e < D.eaves; e++) {
    if (!generic[D.e16[e * 13]]) eaveOf(G, D, e, row0);
    if ((e & 63) === 0 && jobs.late()) yield;
  }
  for (let c = 0; c < D.chims; c++) if (!generic[D.c16[c * 8]]) chimneyOf(G, D, c, row0);
  for (let i = 0; i < D.plates; i++) {
    const w = D.p16[i * 5 + 4];
    if (!generic[D.w16[w * 7 + 5]]) plateOf(G, D, i, w, first[w], row0);
    if ((i & 63) === 0 && jobs.late()) yield;
  }
  if (sheets) for (let i = 0; i < D.facets; i++) {
    if (D.f8[i] < FACET && !generic[D.f16[i * 13]]) facetOf(G, D, i, row0);
    if ((i & 63) === 0 && jobs.late()) yield;
  }
  if (RIGA && D.facets) marksOf(D, D.facets - sheets);
  yield;
  const g = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(G.pos.slice(0, G.n * 4), 4);
  g.setAttribute('position', at);
  g.setAttribute('aP', at);                       // (the same list under a second name: its fourth figure is the house)
  g.setAttribute('normal', new THREE.BufferAttribute(G.nor.slice(0, G.n * 4), 4, true));
  g.setAttribute('aF', g.attributes.normal);       // (and this one's what it is a part of)
  g.setAttribute('aW', new THREE.BufferAttribute(G.aW.slice(0, G.n * 4), 4));
  g.setAttribute('aN', new THREE.BufferAttribute(G.aN.slice(0, G.n * 4), 4));
  yield;
  const sorted = G.idx.slice(0, G.k), of = new Uint8Array(G.k / 3), at0 = cellPlaces();
  sortCells(G, sorted, of, at0);
  g.setIndex(new THREE.BufferAttribute(sorted, 1));
  yield;
  g.userData.cells = cellBounds(G, sorted, at0);
  return g;
}

const clamp = (v) => (v > 32767 ? 32767 : v < -32767 ? -32767 : Math.round(v));
function corner(G, x, y, z, row, nx, ny, nz, part, a, b, c, d, e, f, g2) {
  const i = G.n++, o = i * 4;
  G.pos[o] = clamp(x); G.pos[o + 1] = clamp(y); G.pos[o + 2] = clamp(z); G.pos[o + 3] = row & 32767;
  G.nor[o] = nx; G.nor[o + 1] = ny; G.nor[o + 2] = nz; G.nor[o + 3] = part;
  G.aW[o] = clamp(a); G.aW[o + 1] = clamp(b); G.aW[o + 2] = clamp(c); G.aW[o + 3] = clamp(d);
  G.aN[o] = e; G.aN[o + 1] = f; G.aN[o + 2] = g2; G.aN[o + 3] = row >> 15;     // (Tallinn has 84,000 houses: over what a corner's fourth figure holds)
  return i;
}
function face(G, a, b, c) { G.idx[G.k++] = a; G.idx[G.k++] = b; G.idx[G.k++] = c; }

function roofOf(G, D, h, pq, nq, row0) {
  const t0 = D.h32[h * 3], t1 = t0 + D.h32[h * 3 + 1], row = row0 + D.h32[h * 3 + 2], y0 = D.h16[h * 4];
  let from = G.n, lx = 999, ly = 0, lz = 0;
  for (let t = t0; t < t1; t++) {
    const code = D.code[t];
    if (code !== 1 && code !== 3) continue;
    const i = t * 9, nx = nq[i], ny = nq[i + 1], nz = nq[i + 2];
    if (nx !== lx || ny !== ly || nz !== lz) { from = G.n; lx = nx; ly = ny; lz = nz; }
    const part = code === 1 ? 1 : 0;
    let i0 = 0, i1 = 0;
    for (let k = 0; k < 3; k++) {
      const q = i + k * 3, x = pq[q] * 4 - MID * SC, y = Math.round(pq[q + 1] * 0.8), z = pq[q + 2] * 4 - MID * SC;
      let v = -1;
      for (let j = Math.max(from, G.n - 40); j < G.n; j++) if (G.pos[j * 4] === x && G.pos[j * 4 + 1] === y && G.pos[j * 4 + 2] === z && G.nor[j * 4 + 3] === part) { v = j; break; }
      if (v < 0) v = corner(G, x, y, z, row, nx, ny, nz, part, (x * -nz + z * nx) / 127 / 1.6, pq[q + 1] - y0, 32000, 900, 0, 0, 32000);
      if (k === 0) i0 = v; else if (k === 1) i1 = v; else face(G, i0, i1, v);
    }
  }
}

// the doorways cut into a wall for a sight one drives into (hollow.js): where along it (0..1) and how high (cm over the house's ground floor), or null
function doorsAt(D, h, ax, az, ux, uz, L) {
  const got = doorsIn(ax, az, ux, uz, L, -uz, ux);
  if (got) for (const d of got) { d[0] /= L; d[1] /= L; d[3] = Math.round(d[3] * 100) - D.h16[h * 4]; }
  return got;
}
function wallOf(G, D, w, p, row0, mx, mz) {
  const o = w * 7, W = D.w16, x0 = W[o], z0 = W[o + 1], x1 = W[o + 2], z1 = W[o + 3], h = W[o + 5], row = row0 + D.h32[h * 3 + 2];
  const y0 = D.h16[h * 4] * 0.8, n = D.w8[w * 5], nf = D.w8[w * 5 + 1], door = D.w8[w * 5 + 2], style = D.w8[w * 5 + 3] & 127, np = D.w8[w * 5 + 4];
  const dx = x1 - x0, dz = z1 - z0, l = Math.hypot(dx, dz) || 1, L = D.pts[(p + np - 1) * 2] || 1;
  const nx = Math.round((-dz / l) * 127), nz = Math.round((dx / l) * 127);
  // a dormer's front counts from its own foot
  const up = style & DORMER ? W[o + 6] : 0, top = W[o + 4] - up, bare = bareTo(mx + x0 / SC, mz + z0 / SC, mx + x1 / SC, mz + z1 / SC);
  const foot = bare < 0 ? W[o + 6] : Math.max(W[o + 6], Math.round(bare * 100) - D.h16[h * 4]);           // (up to there a landmark's own wall stands in for it: bare.js)
  const a = n | (nf << 8), b = door | (style << 8), ways = doorsAt(D, h, mx + x0 / SC, mz + z0 / SC, dx / l, dz / l, l / SC);
  let l0 = 0, h0 = 0, u0 = 0, y = 0;
  for (let i = 0; i < np; i++) {
    const u = D.pts[(p + i) * 2], t = Math.max(foot, D.pts[(p + i) * 2 + 1]), f = u / L, x = x0 + dx * f, z = z0 + dz * f;
    if (i && (t > foot || y > foot)) for (let k = 0, from = u0; from < f - 1e-5 && k < 9; k++) {
      // (a doorway cut into it, hollow.js: the wall goes on over it)
      let to = f, sill = foot;
      if (ways) for (const [s, e, , high] of ways) { if (from >= e - 1e-5 || f <= s) continue; if (from < s - 1e-5) to = Math.min(to, s); else { to = Math.min(to, e); sill = Math.max(foot, high); } }
      const g = (v) => y + ((t - y) * (v - u0)) / (f - u0), ya = ways ? g(from) : y, yb = ways ? g(to) : t;
      if (ya > sill || yb > sill) {
        const c0 = corner(G, x0 + dx * from, y0 + sill * 0.8, z0 + dz * from, row, nx, 0, nz, 2, from * L, sill - up, L, ya - sill, a, b, top);
        const c1 = corner(G, x0 + dx * to, y0 + sill * 0.8, z0 + dz * to, row, nx, 0, nz, 2, to * L, sill - up, L, yb - sill, a, b, top);
        const c2 = corner(G, x0 + dx * to, y0 + yb * 0.8, z0 + dz * to, row, nx, 0, nz, 2, to * L, yb - up, L, 0, a, b, top);
        const c3 = corner(G, x0 + dx * from, y0 + ya * 0.8, z0 + dz * from, row, nx, 0, nz, 2, from * L, ya - up, L, 0, a, b, top);
        face(G, c0, c1, c2); face(G, c0, c2, c3);
      }
      from = to;
    }
    u0 = f; y = t; l0 = x; h0 = z;
  }
  return l0 + h0;
}

// a plate on a new house's wall: 2.5 cm before it a panel (cut by the wall's own top line), 4 cm the rest
function plateOf(G, D, i, w, p, row0) {
  const W = D.w16, o = w * 7, h = W[o + 5], row = row0 + D.h32[h * 3 + 2], y0 = D.h16[h * 4] * 0.8, code = D.p8[i * 2], np = D.w8[w * 5 + 4], L = D.pts[(p + np - 1) * 2] || 1;
  const a = D.p16[i * 5], b = D.p16[i * 5 + 1], lo = D.p16[i * 5 + 2], hi = D.p16[i * 5 + 3], dx = W[o + 2] - W[o], dz = W[o + 3] - W[o + 1], l = Math.hypot(dx, dz) || 1;
  const nx = -dz / l, nz = dx / l, panel = (code & 15) === PLATE.panel, out = panel ? 2 : 3.2, x0 = W[o] + nx * out, z0 = W[o + 1] + nz * out, n8 = Math.round(nx * 127), m8 = Math.round(nz * 127);
  const put = (u0, u1, t0, t1) => {
    const f = u0 / L, g = u1 / L, at = (k, y, u) => corner(G, x0 + dx * k, y0 + y * 0.8, z0 + dz * k, row, n8, 0, m8, 5, u - a, y, b - a, hi - lo, code, D.p8[i * 2 + 1], lo);
    const c0 = at(f, lo, u0), c1 = at(g, lo, u1), c2 = at(g, t1, u1), c3 = at(f, t0, u0);
    face(G, c0, c1, c2); face(G, c0, c2, c3);
  };
  if (!panel) return put(a, b, hi, hi);
  for (let k = 1; k < np; k++) {
    const s = D.pts[(p + k - 1) * 2], e = D.pts[(p + k) * 2], ts = D.pts[(p + k - 1) * 2 + 1] - 8, te = D.pts[(p + k) * 2 + 1] - 8, u0 = Math.max(a, s), u1 = Math.min(b, e);
    if (u1 - u0 < 4) continue;
    const t0 = Math.min(hi, ts + ((te - ts) * (u0 - s)) / (e - s)), t1 = Math.min(hi, ts + ((te - ts) * (u1 - s)) / (e - s));
    if (t0 > lo && t1 > lo) put(u0, u1, t0, t1);
  }
}

function quad(G, row, part, ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz, u, v) {
  // a, b, c, d the way round as seen from outside
  const e1x = bx - ax, e1y = by - ay, e1z = bz - az, e2x = dx - ax, e2y = dy - ay, e2z = dz - az;
  let nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x;
  if (nx * nx + ny * ny + nz * nz < 1) { const f = cx - bx, g = cy - by, h = cz - bz; nx = e1y * h - e1z * g; ny = e1z * f - e1x * h; nz = e1x * g - e1y * f; }
  const l = Math.hypot(nx, ny, nz) || 1;
  nx = Math.round((nx / l) * 127); ny = Math.round((ny / l) * 127); nz = Math.round((nz / l) * 127);
  const i = corner(G, ax, ay, az, row, nx, ny, nz, part, 0, 0, u, v, 0, 0, 0);
  corner(G, bx, by, bz, row, nx, ny, nz, part, u, 0, u, v, 0, 0, 0);
  corner(G, cx, cy, cz, row, nx, ny, nz, part, u, v, u, v, 0, 0, 0);
  corner(G, dx, dy, dz, row, nx, ny, nz, part, 0, v, u, v, 0, 0, 0);
  face(G, i, i + 1, i + 2); face(G, i, i + 2, i + 3);
}

// the roof runs out over the wall: its top, its edge, its underside
function eaveOf(G, D, e, row0) {
  const E = D.e16, o = e * 13 + 1, row = row0 + D.h32[E[o - 1] * 3 + 2], t = THICK * SC;
  const ax = E[o], ay = E[o + 1], az = E[o + 2], bx = E[o + 3], by = E[o + 4], bz = E[o + 5], cx = E[o + 6], cy = E[o + 7], cz = E[o + 8], dx = E[o + 9], dy = E[o + 10], dz = E[o + 11];
  const L = Math.hypot(dx - cx, dz - cz) / SC * 100;
  quad(G, row, 1, cx, cy, cz, dx, dy, dz, bx, by, bz, ax, ay, az, L, 40);
  quad(G, row, 3, cx, cy - t, cz, dx, dy - t, dz, dx, dy, dz, cx, cy, cz, L, THICK * 100);
  quad(G, row, 3, ax, ay - t, az, bx, by - t, bz, dx, dy - t, dz, cx, cy - t, cz, L, 40);
}

// of the sheets only where Blender's parts stand is kept once they are drawn
function marksOf(D, n) {
  const a = new Int16Array(n * 13), b = new Uint8Array(n);
  for (let i = 0, k = 0; i < D.facets; i++) if (D.f8[i] >= FACET) { for (let q = 0; q < 13; q++) a[k * 13 + q] = D.f16[i * 13 + q]; b[k++] = D.f8[i]; }
  D.marks = n; D.m16 = a; D.m8 = b; D.f16 = D.f8 = null;
}
// one sheet of an oriel's foot, a gable's coping, a turret's dome (Riga)
function facetOf(G, D, i, row0) {
  const E = D.f16, o = i * 13 + 1, ax = E[o], ay = E[o + 1], az = E[o + 2], bx = E[o + 3], by = E[o + 4], bz = E[o + 5], cx = E[o + 6], cy = E[o + 7], cz = E[o + 8];
  quad(G, row0 + D.h32[E[o - 1] * 3 + 2], D.f8[i], ax, ay, az, bx, by, bz, cx, cy, cz, E[o + 9], E[o + 10], E[o + 11], Math.hypot(bx - ax, bz - az) / SC * 100, Math.hypot(cx - bx, cy - by, cz - bz) / SC * 100);
}

function chimneyOf(G, D, c, row0) {
  const C = D.c16, o = c * 8, h = C[o], row = row0 + D.h32[h * 3 + 2], y0 = D.h16[h * 4];
  const x = C[o + 1], z = C[o + 2], y1 = (y0 + C[o + 3]) * 0.8, y2 = (y0 + C[o + 4]) * 0.8, hx = C[o + 5] * 0.8, hz = C[o + 6] * 0.8, a = C[o + 7] / 1000;
  const ux = Math.cos(a), uz = -Math.sin(a), vx = -uz, vz = ux, H = (y2 - y1) / 0.8;
  const px = [], pz = [];
  for (const [i, j] of RING) { px.push(x + ux * hx * i + vx * hz * j); pz.push(z + uz * hx * i + vz * hz * j); }
  for (let k = 0; k < 4; k++) {
    const m = (k + 1) & 3;
    quad(G, row, 4, px[k], y1, pz[k], px[m], y1, pz[m], px[m], y2, pz[m], px[k], y2, pz[k], (k & 1 ? hz : hx) * 2.5, H);
  }
  quad(G, row, 4, px[0], y2, pz[0], px[1], y2, pz[1], px[2], y2, pz[2], px[3], y2, pz[3], hx * 2.5, 0);
}
const RING = [[-1, 1], [1, 1], [1, -1], [-1, -1]];

// ------------------------------------------------------------------ the program
const list = (a) => `float[15](${a.map((v) => (+v).toFixed(3)).join(', ')})`;
// the same rule for what is set on the walls (houseparts.js, prn/greens.js): is column i a door besides the wall's first?
export const further = (i, door, n, style, rec, cw) => (style & 8) !== 0 && i !== door
  && (rec === KIND.block || rec === KIND.silicate || rec === KIND.element ? i > door && (i - door) % Math.max(3, Math.floor(14 / cw + 0.5)) === 0 : i === n - 1 - door);
const VARY = `flat varying uvec4 vA; flat varying uvec4 vB; flat varying ivec4 vN; ${ALONG ? 'flat varying highp vec4 vLNa;' : 'flat varying vec3 vLN;'} varying vec4 vW; varying vec3 vLP; varying vec3 vDv;${ALONG ? '\n#define vLN vLNa.xyz\n' : ''}`;
const HEAD = `
  ${VARY}
  const float tW[15] = ${list(LOOK.w)}; const float tH[15] = ${list(LOOK.h)}; const float tSill[15] = ${list(LOOK.sill)}; const float tDeep[15] = ${list(LOOK.deep)};
  // a wall's further doors (TWODOORS): the mirror of its first one, and on a block of flats one a stairwell, some 14 m apart
  bool hTwo(int i, int door, int n, int style, int rec, float cw) {
    if ((style & 8) == 0 || i == door) return false;
    int per = max(3, int(14.0 / cw + 0.5));
    return rec == 6 || rec == 7 || rec == 9 ? i > door && (i - door) % per == 0 : i == n - 1 - door;
  }
  vec3 tCol(uint v) { vec3 s = vec3(float(v & 255u), float((v >> 8) & 255u), float((v >> 16) & 255u)) / 255.0; return s * s * (0.68 + 0.32 * s); }
  ${HOUSE_GLSL}
  // boards of w metres across t, laid along a: their joints, a tone a board, the grain
  // (what a pixel is too wide to show is not worked out: a house front past some 250 m on a computer's screen, 100 m on a
  // phone's, has no board, brick or stone of its own, and the lines came to nothing there anyway: Martin, 23 Dec 2026)
  vec3 tBoards(vec3 c, float t, float a, float w, float joint, float e, float near) {
    if (e > w * 0.55) return c;
    if (near <= 0.0) return c * (1.0 - joint * hLine(t, w, 0.07, e));
    float b = floor(t / w);
    c *= 0.94 + 0.12 * mix(0.5, hR(vec2(b, floor(a / 4.1 + b * 0.37))), near);
    c *= 1.0 - joint * hLine(t, w, 0.07, e);
    return c * (0.96 + 0.08 * mix(0.5, hNo(vec2(a * 1.3, t * 42.0)), near));
  }
  // a noise of k figures a metre where a pixel is small enough to show it (m across), its mean past that
  float hFar(vec2 p, float k, float px) { float s = 1.0 - smoothstep(0.35, 0.8, k * px); return s > 0.0 ? mix(0.5, hNo(p), s) : 0.5; }
  vec3 tBricks(vec3 c, vec3 mortar, float u, float h, float eu, float eh, float px) {
    if (min(eu, eh) > 0.145) return c;
    float row = floor(h / 0.077), x = u / 0.26 + mod(row, 2.0) * 0.5, id = hR(vec2(floor(x), row));
    c *= mix(1.0, 0.76 + 0.42 * id, 1.0 - smoothstep(0.03, 0.11, px));
    return mix(c, mortar, max(hLine(h, 0.077, 0.075, eh), hLine(x * 0.26, 0.26, 0.022, eu)) * 0.6);
  }`;
const E = RIGA ? 'eg' : EDGE.toFixed(1), E2 = RIGA ? '(eg * 2.0)' : (EDGE * 2).toFixed(1);
// ---- the new houses (tools/tartu/funkis.py)
// their plates: a pane, a garage's door, the front door (a panel is drawn as the wall is, in the second stuff)
const NEW_PLATE = `
    else if (part == 5 && (vN.x & 15) != 2) {
      int code = vN.x & 15;
      vec2 hf = vec2(vW.z, vW.w) * 0.005, p = vec2(vW.x * 0.01, (vW.y - float(vN.z)) * 0.01) - hf;
      float eu = max(fwidth(p.x), 0.002), eh = max(fwidth(p.y), 0.002), r1 = float(vN.y & 255) / 255.0, r2 = fract(r1 * 7.13 + s3), dn = max(-dot(dv, wn), 0.02 * length(dv));
      px = max(eu, eh); way = vec2(dot(dv, vec3(wn.z, 0.0, -wn.x)), dv.y) / dn;
      vec3 fr = tCol(vB.z);
      if (code == 3 || code == 4) {
        // a garage's door of ribbed sections, or a door's leaf with a slit of glass, 12 cm inside the wall
        vec2 q = p + way * 0.12, o = abs(q) - hf;
        if (max(o.x, o.y) > 0.0) c = base * (o.y > o.x ? 0.42 : 0.62);
        else if (code == 3) {
          float y = q.y + hf.y;
          c = mix(s7 > 0.5 ? tCol(vB.y) : fr, vec3(dot(fr, vec3(0.33))), 0.35) * (0.95 + 0.1 * hR(vec2(floor(y / 0.53), seed)));
          c *= 1.0 - 0.5 * hLine(y, 0.53, 0.015, eh); c *= 1.0 - 0.16 * hLine(y, 0.106, 0.09, eh);
          c *= 1.0 - 0.5 * smoothstep(hf.y - 0.3, hf.y, q.y);
          kRough = -0.25;
        } else {
          c = s3 > 0.45 ? fr : tCol(vB.x);
          c *= 1.0 - 0.25 * hLine(q.y, 0.2, 0.02, eh); c = mix(c, vec3(0.6), hBox(q.x, hf.x * 0.7 - 0.012, hf.x * 0.7 + 0.012, eu) * hBox(q.y, -0.35, 0.45, eh));
          float gl = hBox(q.x, -hf.x * 0.72, -hf.x * 0.38, eu) * hBox(q.y, -hf.y * 0.75, hf.y * 0.82, eh), ed = 1.0 - hBox(q.x, -hf.x + 0.05, hf.x - 0.05, eu) * hBox(q.y, -9.0, hf.y - 0.05, eh);
          c = mix(mix(c, fr * 0.8, ed), vec3(0.05, 0.055, 0.06), gl); kGlass = gl; kGlow = vec3(1.0, 0.72, 0.42) * gl * 0.3 * step(0.35, r1);
          c *= 1.0 - 0.45 * smoothstep(hf.y - 0.3, hf.y, q.y);
        }
      } else {
        c = base; win = true; wp = p; wf = hf; wd = tDeep[14]; wc = fr; wr = vec2(r1, r2);
        ws = code == 5 || hf.x < 0.56 ? 0 : code == 1 ? (hf.x < 1.05 ? 1 : 4) : hf.x < 0.95 ? (r1 > 0.45 ? 3 : 0) : hf.x < 1.35 ? 3 : 4;
      }
    }`;
const NEW_PANEL = `
      int stuff = int(vB.z >> 24);
      if (part == 5) { L = vW.z * 0.01; d = 9.0; top = 99.0; pl = 0.0; nc = 0; nf = 1; style = 0; kind = 0; dormer = false; stuff = int(vB.y >> 24); base = tCol(vB.y); c = base; }`;
// their walls: plaster, boards upright or level, sheets, bricks
const NEW_WALL = `else if (rec == 14) {
        if (stuff == 1 || stuff == 2) c = tBoards(c, stuff == 1 ? u : h, stuff == 1 ? h : u, stuff == 1 ? 0.118 : 0.142, 0.34, stuff == 1 ? eu : eh, near);
        else if (stuff == 4) c = tBricks(c, vec3(0.42, 0.39, 0.35), u, h, eu, eh, px);
        else if (stuff == 3) { c *= 0.95 + 0.09 * hR(vec2(floor(u / 1.2), floor(h / 0.75)) + seed * 13.0); c *= 1.0 - 0.42 * max(hLine(u, 1.2, 0.008, eu), hLine(h, 0.75, 0.012, eh)); kRough = -0.2; }
        else c *= 0.975 + (near > 0.0 ? 0.05 * (hNo(vec2(u, h) * 30.0) - 0.4) * near : 0.0);
      }
      `;
// a flat roof's sheet of metal along the wall's top
const NEW_TOP = `
      if (rec == 14 && part == 2 && int(vA.z >> 24) == 0) { c = mix(c, tCol(vB.z) * 0.9 + 0.02, hBox(d, -1.0, 0.09, eh)); c *= 1.0 - 0.25 * hBox(d, 0.09, 0.15, eh); }`;
// ---- Riga's tenements (tools/riga/tenements.py; 24 Dec 2026, Martin: "go for full realism with blender in terms again of facades, colors, shapes").
// What stands out of a front is walls and sheets of its house's own; a house's row says its order (0 a grooved ground floor, 1 plain with belts,
// 2 Art Nouveau, 3 national romanticism, 4 brick between plaster bands, 5 the thirties), 8 faced with glazed brick, 16 panels under its windows
const RIGA_SHEET = `
    else if (part >= 6 && part <= 9) {
      // a moulding, a coping, an oriel's hollowed foot
      c = part == 7 ? base : part == 8 ? tCol(vB.z) : part == 9 ? mix(base, trim, 0.6) * (0.62 + 0.3 * clamp(wn.y + 1.0, 0.0, 1.0)) : trim * 0.96;
      c *= 0.955 + 0.06 * hNo(vLP.xz * 3.1 + vLP.y * 2.0 + seed * 40.0);
    }`;
const RIGA_WALL = `
      bool pc = (style & 48) == 48, gab = pc && h > top + 0.02;
      int ord = int(vB.z >> 24), od = ord & 7;
      float eg = pc ? 0.14 : 0.6;
      if (gab && rec == 4) { c = mix(base, trim, 0.25); }`;
// (Martin, the same day: "make sure that plaster is not too dirty looking": Riga's plaster, sheets and panels keep an even fine nuance; hardly any blotches, streaks
// of rain and splashes at the foot, which stay on brick and old boards)
const RIGA_CLEAN = `bool neat = !wood && !fire && rec != 7 && rec != 8 && rec != 0;
      if (neat) c = pow(max(c, vec3(0.0)), vec3(1.27)) * (0.957 + 0.075 * mo); else `;      // (deeper than the paint is by day: this light bleaches pastel to white)
const RIGA_FACE = `if (rec == 4) {
          float f0 = od == 3 ? 0.55 : 1.0;
          if ((ord & 8) != 0 && !gab && h > sh * f0 && h < top - 0.45) { vec3 fc = tCol(vB.z); c = tBricks(fc, fc * 0.72 + 0.08, u, h, eu, eh, px); body = fc; }
          if (od == 3 && h < sh * f0) {
            // rough granite below
            vec2 sp = vec2(u / 0.9 + floor(h / 0.42) * 0.47, h / 0.42);
            c = foot * (0.62 + 0.34 * mix(0.5, hR(floor(sp)), near)) * (1.0 - 0.4 * max(hLine(sp.x, 1.0, 0.045, eu / 0.9), hLine(sp.y, 1.0, 0.07, eh / 0.42)));
          }
        }
        `;
const RIGA_FRONT = `else if (rec == 4 && pc) {
          // an oriel's or a turret's own mouldings
          if (!gab) {
            float y = h - floor(h / sh) * sh, bl = max(hBox(y, 0.02, 0.2, eh), hBox(d, -1.0, 0.24, eh)), cb = max(hBox(u, -1.0, 0.1, eu), hBox(u, L - 0.1, L + 1.0, eu));
            c = mix(c, trim * (0.94 + 0.08 * mo), max(bl, cb) * 0.85);
            c *= 1.0 - 0.28 * hBox(y, 0.2, 0.26, eh) - 0.28 * hBox(d, 0.24, 0.31, eh);
          } else c = mix(c, trim * (0.95 + 0.07 * mo), max(hBox(d, -1.0, 0.13, eh), max(hBox(u, -1.0, 0.13, eu), hBox(u, L - 0.13, L + 1.0, eu))) * 0.8);
        } else if (rec == 4) {
          float fl = floor(h / sh), y = h - fl * sh, cw = nc > 0 ? (L - ${E2}) / float(nc) : 9.0, x = nc > 0 ? (fract((u - eg) / cw) - 0.5) * cw : 9.0;
          float gr = od == 3 ? 0.0 : od == 5 ? 0.0 : od == 0 ? (nf > 4 && s3 > 0.55 ? 2.0 : 1.0) : od == 1 ? step(0.5, s3) : 1.0;
          if (nf > 1 && fl < gr && h > 0.0) {
            // grooves: round every stone, or level alone on an Art Nouveau front
            c *= 1.0 - 0.26 * max(hLine(h, 0.44, 0.06, eh), od == 0 ? hLine(u + 0.45 * mod(floor(h / 0.44), 2.0), 0.9, 0.025, eu) : 0.0);
          }
          if ((od == 2 || od == 4) && nc > 1 && fl > 0.0 && h < top - 0.5) {
            // upright bands from the first floor to the cornice, between the windows or between each two of them
            float each = s7 > 0.5 ? 1.0 : 2.0, k = floor((u - eg) / cw + 0.5), on = mod(k + (s3 > 0.5 ? 1.0 : 0.0), each) < 0.5 ? 1.0 : 0.0, v = (fract((u - eg) / cw + 0.5) - 0.5) * cw;
            float li = hBox(v, -0.17, 0.17, eu) * on;
            c = mix(c, trim * (0.95 + 0.08 * mo), li * 0.8); c *= 1.0 - 0.24 * (hBox(v, 0.17, 0.22, eu) + hBox(v, -0.22, -0.17, eu)) * on;
          }
          if ((ord & 16) != 0 && nc > 0 && fl > 0.0 && h < top - 0.6) {
            // a panel under each window, its field in the second colour with a wave of leaves
            float pw = min(1.12, cw - 0.46) * 0.5 + 0.06, fy = y - 0.42, pn = hBox(x, -pw, pw, eu) * hBox(fy, -0.27, 0.27, eh), rim = pn - hBox(x, -pw + 0.06, pw - 0.06, eu) * hBox(fy, -0.21, 0.21, eh);
            float lf = near * (sin(x * 11.0 + s7 * 6.0) * 0.09 - fy), wv = pn * smoothstep(0.05, 0.0, abs(lf)) * near;
            c = mix(c, mix(tCol(vB.z), trim, 0.35), pn * 0.8); c = mix(c, trim, max(rim, wv * 0.8) * 0.85); c *= 1.0 - 0.2 * pn * hBox(fy, 0.16, 0.27, eh);
          }
          float pi = s5 > 0.45 && od != 5 ? max(hBox(u, 0.05, 0.5, eu), hBox(u, L - 0.5, L - 0.05, eu)) * step(sh, h) : 0.0;
          float b1 = nf > 1 ? hBox(h, sh - 0.2, sh + 0.02, eh) : 0.0, b2 = nf > 3 && od < 2 ? hBox(h, sh * 2.0 - 0.12, sh * 2.0 + 0.06, eh) : 0.0, b3 = nf > 4 && s7 > 0.4 && od != 5 ? hBox(h, top - sh - 0.1, top - sh + 0.12, eh) : 0.0;
          float bl = max(max(b1, max(b2, b3)), hBox(h, top - (od == 5 ? 0.25 : 0.55), top + 0.02, eh));
          c = mix(c, trim * (0.94 + 0.08 * mo), max(pi, bl) * 0.85);
          c *= 1.0 - 0.3 * (od == 5 ? 0.0 : hBox(h, top - 0.64, top - 0.55, eh)) - 0.3 * hBox(h, sh - 0.27, sh - 0.2, eh) * step(1.5, float(nf)) - 0.24 * step(0.01, b3 + float(nf > 4)) * hBox(h, top - sh - 0.17, top - sh - 0.1, eh) * step(0.4, s7);
          if (od != 5) c *= 1.0 - 0.3 * hBox(h, top - 0.42, top - 0.2, eh) * step(0.5, fract(u / 0.36)) * (1.0 - smoothstep(0.05, 0.15, eu));
        } `;
// (Art Nouveau's and the thirties' frames: rounded shoulders that stop half way down, as the Blender part `jframe` near the car; a plain edge)
const RIGA_FRAME = `
            if (rec == 4 && od >= 2) cs = od == 5 ? hBox(p.x, -hf.x - 0.07, hf.x + 0.07, eu) * hBox(p.y, -hf.y - 0.07, hf.y + 0.07, eh) * 0.7
              : fract(seed * 11.3 + 0.29) < 0.7 || od == 3 ? hBox(p.x, -hf.x - 0.15, hf.x + 0.15, eu) * hBox(p.y, -hf.y + 0.62, hf.y + 0.15, eh) * clamp(0.5 - (abs(p.x) + p.y - hf.x - hf.y - 0.13) / px, 0.0, 1.0) : cs;`;
// (a merchant's house of the Old Town: the middle of each storey was a loading hatch to the store, two leaves of boards under a flat arch)
const RIGA_HATCH = `else if (rec == 4 && !pc && (ord & 32) != 0 && nc > 2 && nc < 8 && nc % 2 == 1 && ci == nc / 2 && fj > 0) {
          vec2 q = vec2(x, y - 1.3); float r = q.y - 0.86 + 0.16 * q.x * q.x / 0.3, fa = max(abs(q.x) - 0.58, max(-q.y - 0.9, r));
          vec3 lf = tCol(vB.x) * (0.86 + 0.22 * hNo(vec2(q.x * 9.0, q.y * 1.3) + seed * 13.0 + float(fj)));
          lf *= 1.0 - 0.34 * hLine(q.x, 0.145, 0.014, eu) - 0.5 * hBox(q.x, -0.014, 0.014, eu); lf = mix(lf, vec3(0.09, 0.08, 0.085), (hBox(abs(q.y - 0.1), 0.52, 0.58, eh) * step(abs(q.x), 0.5)) * 0.8);
          c = mix(c, trim * (0.95 + 0.07 * mo), clamp(0.5 - (fa - 0.17) / px, 0.0, 1.0) * 0.9);
          c = mix(c, lf * (1.0 - 0.45 * smoothstep(-0.2, 0.0, fa)), clamp(0.5 - fa / px, 0.0, 1.0));
        } `;
// (an old church: one tall window after another with a round or a pointed head, piers between them; a tower's stages with their openings; its door)
const RIGA_CHURCH = `
      if ((rec == 4 || rec == 8) && od == 6 && !plain && !fire && !dormer && h < top - 0.3 && L > 2.2) {
        bool tow = L < 14.0 && top > L * 2.0 && top > 15.0;
        float n = tow ? (L > 7.0 ? 2.0 : 1.0) : max(1.0, floor((L - 0.6) / 4.3)), cw = (L - 0.6) / n, x = (fract((u - 0.3) / cw) - 0.5) * cw, st = min(9.0, top * 0.36), t = floor((top - h) / st);
        vec2 hf = tow ? vec2(min(0.62, cw * 0.27), t < 0.5 ? 1.75 : 1.05) : vec2(clamp(cw * 0.2, 0.42, 0.85), clamp(top * 0.27, 0.8, 3.7)), p = vec2(x, tow ? h - top + (t + 0.5) * st : h - top * 0.54);
        bool dr = dcol == 1 && abs(u - L * 0.5) < 2.0 && h < 4.6;
        if (dr) { hf = vec2(1.05, 1.75); p = vec2(u - L * 0.5, h - 1.6); }
        else if (tow && (dcol == 1 && h < 5.0 || t > 2.5)) p.y = 99.0;
        // (the window over the door, or the two beside its middle, begin above it: whole windows, by their own middle)
        else if (!tow && dcol == 1 && abs(u - x - L * 0.5) < cw * 0.75) { float hd = top * 0.54 + hf.y, lo = max(top * 0.54 - hf.y, 5.0); hf.y = (hd - lo) * 0.5; p.y = hd < lo + 2.0 * hf.x + 0.3 ? 99.0 : h - (hd + lo) * 0.5; }
        float ar = (ord & 8) != 0 ? length(vec2(abs(p.x) + hf.x, max(p.y - hf.y + 1.732 * hf.x, 0.0))) - 2.0 * hf.x : length(vec2(p.x, max(p.y - hf.y + hf.x, 0.0))) - hf.x, fa = max(ar, -p.y - hf.y);
        vec3 sur = rec == 8 ? tCol(vB.z) * 0.96 : trim;
        if (tow) { float bt = hBox(top - h - floor((top - h) / st + 0.5) * st, -0.16, 0.16, eh) * step(st * 0.5, top - h); c = mix(c, sur, max(bt, max(hBox(u, 0.05, 0.6, eu), hBox(u, L - 0.6, L - 0.05, eu))) * 0.75); }
        else if (n > 1.5) { float v = (fract((u - 0.3) / cw + 0.5) - 0.5) * cw, pr = hBox(h, -1.0, top * 0.86, eh); c = mix(c, rec == 8 ? base * 1.08 : sur, hBox(v, -0.32, 0.32, eu) * pr * 0.7); c *= 1.0 - 0.3 * (hBox(v, 0.32, 0.42, eu) + 0.5 * hBox(v, -0.38, -0.32, eu)) * pr; }
        c = mix(c, sur * (0.95 + 0.07 * mo), clamp(0.5 - (fa - 0.2) / px, 0.0, 1.0) * 0.9); c *= 1.0 - 0.28 * clamp(0.5 - (abs(fa - 0.23) - 0.03) / px, 0.0, 1.0);
        if (dr) { vec3 lf = tCol(vB.x) * (0.86 + 0.2 * hNo(vec2(p.x * 9.0, p.y * 1.2) + seed * 11.0)) * (1.0 - 0.35 * hLine(p.x, 0.16, 0.05, eu) - 0.6 * hBox(p.x, -0.015, 0.015, eu)); c = mix(c, lf * (1.0 - 0.5 * smoothstep(-0.3, 0.0, fa)), clamp(0.5 - fa / px, 0.0, 1.0)); }
        else if (fa < 0.0) { win = true; wp = p; wf = hf; wd = 0.24; ws = 2; wc = vec3(0.2, 0.17, 0.15); wr = vec2(0.3, 0.25); }
      }`;
const RIGA_GABLE = `else if (gab) {
        // a gable's own window, round or with an arched head, between two bands
        if (nc > 0) {
          float rnd = s3 > 0.62 ? 1.0 : 0.0; vec2 hf = rnd > 0.5 ? vec2(0.55) : vec2(min(0.62, L * 0.16), 0.72), p = vec2(u - L * 0.5, h - top - 1.02);
          float r = length(vec2(p.x, rnd > 0.5 ? p.y : max(0.0, p.y - hf.y + hf.x))) - hf.x, fa = rnd > 0.5 ? r : max(abs(p.x) - hf.x, max(-p.y - hf.y, r));
          c = mix(c, trim, clamp(0.5 - (fa - 0.16) / px, 0.0, 1.0) * 0.9); c *= 1.0 - 0.25 * clamp(0.5 - (abs(fa - 0.18) - 0.03) / px, 0.0, 1.0);
          if (fa < 0.0) { win = true; wp = p; wf = hf; wd = 0.12; ws = 2; wc = vec3(0.5, 0.48, 0.42); wr = vec2(s7, s3); }
        }
        c *= 1.0 - 0.2 * hBox(h, top + 0.0, top + 0.12, eh);
      } `;
const BODY = `
  {
    int part = vN.w, rec = int(vA.x >> 24);
    uint sd = vB.x >> 24;
    float seed = float(sd) / 255.0, s7 = fract(seed * 7.31 + 0.13), s3 = fract(seed * 3.77 + 0.41), s5 = fract(seed * 5.19 + 0.7);${ROOMS ? `
    bool cu = int(vA.z >> 24) == 1 && (rec == 4 || rec == 8) && s5 < 0.4;      // (a copper roof: WEAR_GLSL in src/world/rooms.js)` : ''}
    vec3 wn = normalize(vLN), base = tCol(vA.x), trim = tCol(vA.y), roof = tCol(vA.z), foot = tCol(vA.w), c = base;
    vec3 dv = vDv;
    // (the one opening a point can lie in is only picked under here and drawn once at the end: hWindow is a long function,
    // and each call of it is another copy of it in the program the card gets)
    bool win = false; vec2 wp = vec2(0.0), wf = vec2(1.0), wr = vec2(0.0), way = vec2(0.0); float wd = 0.1, px = 0.01, cover = 0.0; int ws = 0; vec3 wc = vec3(0.0);
    if (part == 1) {
      // ---- roofs: 0 felt, 1 metal with standing seams, 2 tiles, 3 corrugated sheets
      int rk = int(vA.z >> 24);
      c = roof;
      float g = hNo(vLP.xz * 0.55 + seed * 90.0) * 0.6 + hNo(vLP.xz * 2.3) * 0.4;
      if (wn.y < 0.985) {
        vec2 ac = normalize(vec2(-wn.z, wn.x) + vec2(1e-5));
        float a = dot(vLP.xz, ac), s = vLP.y / max(sqrt(1.0 - wn.y * wn.y), 0.05), ea = max(fwidth(a), 0.004), es = max(fwidth(s), 0.004);
        if (rk == 2) {
          float row = floor(s / 0.34), fs = fract(s / 0.34), k = 1.0 - smoothstep(0.06, 0.16, ea);
          c *= 1.0 + k * (0.17 * sin(6.2831 * a / 0.3) + 0.14 * (hR(vec2(floor(a / 0.3), row)) - 0.5));
          c *= 1.0 - 0.42 * (1.0 - smoothstep(0.0, 0.16 + es * 2.0, fs)) * (1.0 - smoothstep(0.1, 0.26, es));
          c = mix(c, c * vec3(0.72, 0.78, 0.66), smoothstep(0.5, 0.85, g) * 0.55);
        } else if (rk == 3) {
          // corrugated sheets, grey with age and moss
          c *= 1.0 + 0.15 * sin(6.2831 * a / 0.15) * (1.0 - smoothstep(0.03, 0.08, ea));
          c *= 1.0 - 0.3 * hLine(s, 1.25, 0.02, es); c *= 0.94 + 0.1 * hR(floor(vec2(a / 1.05, s / 1.25)));
          c = mix(c, vec3(0.12, 0.13, 0.075), smoothstep(0.58, 0.9, g) * 0.5);
        } else if (rk == 1) {
          float l = hLine(a, 0.58, 0.035, ea);
          c *= 1.0 - 0.32 * l; c *= 1.0 + 0.18 * hLine(a + 0.035, 0.58, 0.03, ea);
          c *= 0.92 + 0.12 * hR(vec2(floor(a / 0.58), floor(s / 2.4 + hR(vec2(floor(a / 0.58), 1.0)))));
          c *= 1.0 - 0.16 * hLine(s + 2.4 * hR(vec2(floor(a / 0.58), 1.0)), 2.4, 0.006, es);
          c = mix(c, c * vec3(1.12, 0.9, 0.78), smoothstep(0.6, 0.9, hNo(vec2(a * 1.7, s * 0.5) + seed * 30.0)) * 0.4);      // (rust in streaks)
          kRough = -0.4;${ROOMS ? `
          if (cu) { c = wCopper(c, a, s, g, seed, ea) * (1.0 - 0.3 * l); kRough = -0.25; }` : ''}
        } else {
          c *= 1.0 - 0.16 * hLine(s, 1.0, 0.02, es);
          c *= 0.95 + 0.1 * hR(floor(vec2(a, s) * 11.0)) * (1.0 - smoothstep(0.03, 0.1, ea));
        }
        c *= 0.86 + 0.24 * g;
      } else c *= (0.8 + 0.34 * g) * (1.0 - 0.1 * hLine(vLP.x, 1.0, 0.02, 0.03));
      c *= 0.88;
    } else if (part == 3) {
      // ---- the roof's edge and its underside
      bool wood = rec <= 3 || rec == 11;
      c = wn.y < -0.3 ? (wood ? mix(trim, base, 0.4) * 0.5 : trim * 0.45) : wood ? trim * 0.92 : mix(roof, vec3(0.16), 0.35);
      if (wn.y < -0.3) c *= 1.0 - 0.3 * hLine(vW.x * 0.01, wood ? 0.14 : 2.0, 0.06, max(fwidth(vW.x * 0.01), 0.003));
${ROOMS ? `      if (cu && wn.y >= -0.3) c = mix(c, vec3(0.12, 0.29, 0.235), min(1.0, uRooms.w * 0.9));\n` : ''}      c *= 0.9 + 0.2 * hNo(vec2(vW.x * 0.02, vW.y * 0.09) + seed * 9.0);
    } else if (part == 4) {
      // ---- a chimney
      float u = vW.x * 0.01, h = vW.y * 0.01, H = vW.w * 0.01, eu = max(fwidth(u), 0.003), eh = max(fwidth(h), 0.003);
      vec3 ren = mix(vec3(0.55, 0.52, 0.47), base, 0.25);
      c = s5 < 0.62 ? tBricks(vec3(0.27, 0.115, 0.07), vec3(0.3, 0.28, 0.25), u, h, eu, eh, max(eu, eh)) : ren;
      c = mix(c, c * 0.75 + 0.02, hBox(h, H - 0.24, H - 0.17, eh));
      c *= mix(1.0, 0.5, smoothstep(H - 0.45, H, h)) * (0.85 + 0.25 * hNo(vec2(u, h) * 3.0 + seed * 20.0));
      if (wn.y > 0.5) c = vec3(0.035);
      if (rec == 14) c = vec3(0.32, 0.33, 0.34);
    }${NEW_PLATE}${RIGA ? RIGA_SHEET : ''} else {
      // ---- walls: u along, h over the ground floor, d down from its top line, top the eaves
      float u = vW.x * 0.01, h = vW.y * 0.01, L = vW.z * 0.01, d = vW.w * 0.01, top = float(vN.z) * 0.01, pl = float(vA.w >> 24) * 0.02;
      int nc = vN.x & 255, nf = max(1, vN.x >> 8), dcol = vN.y & 255, style = vN.y >> 8, kind = style & 3;
      bool dormer = (style & 64) != 0, plain = part == 0;${NEW_PANEL}${RIGA ? RIGA_WALL : ''}
      float eu = max(fwidth(u), 0.002), eh = max(fwidth(h), 0.002), near = 1.0 - smoothstep(0.03, 0.1, max(eu, eh));
      px = max(eu, eh);
      float mo = hNo(vec2(u, h) * 0.6 + seed * 50.0) * 0.55 + hFar(vec2(u, h) * 2.7 + seed * 9.0, 2.7, px) * 0.3 + hFar(vec2(u, h) * 11.0, 11.0, px) * 0.15;
      float sh = top / float(nf);
      bool fire = kind == 3 && !dormer;
      bool wood = !fire && (rec <= 2 || rec == 11 || (rec == 3 && (h > sh || plain))), old = rec >= 1 && rec <= 3;
      if (rec == 3 && !wood) c = foot;
      if (fire) c = s5 < 0.6 ? vec3(0.3, 0.13, 0.08) : vec3(0.36, 0.34, 0.31);
      // (a gable of boards in a colour of its own over plastered or brick walls: tools/tartu/slant/run.py, gable_of)
      if (rec != 14 && (vB.y >> 24) != 0u && !fire && !dormer && !plain) {
        if (h > top + 0.04) { c = tCol(vB.y); wood = true; } else c *= 1.0 - 0.4 * hBox(h, top - 0.09, top + 0.04, eh);
      }
      vec3 body = c;
      if (wood) {
        // horizontal boards; upright ones in a gable, in the band under the windows of some, on sheds and new houses
        bool gab = h > top + 0.04, up = rec == 0 || rec == 11 || (gab && s7 > 0.35) || dormer;
        float yb = h - floor(h / sh) * sh;
        bool band = old && !gab && !dormer && s3 > 0.42 && h > 0.0 && yb < tSill[rec] - 0.12;
        if (band) { up = true; c = mix(c, s5 > 0.6 ? trim : c * 1.1, 0.55); }
        c = up ? tBoards(c, u, h, rec == 11 ? 0.11 : 0.13, 0.32, eu, near) : tBoards(c, h, u, 0.155, 0.27, eh, near);
        if (!up) c *= 1.0 + 0.07 * hBox(fract(h / 0.155), 0.55, 0.95, 0.1) * near;
        // worn paint: bare grey wood low down and in streaks, more on some houses
        float worn = smoothstep(0.62 - 0.2 * s7 * s7, 0.95, hFar(vec2(u * (up ? 9.0 : 1.4), h * (up ? 1.1 : 9.0)) + seed * 70.0, 9.0, up ? eu : eh) * 0.6 + mo * 0.5 + 0.14 * exp(-max(h, 0.0)));
        c = mix(c, vec3(0.23, 0.215, 0.195), worn * (rec == 11 ? 0.15 : ${RIGA ? '0.18' : '0.5'}));
      } else if (fire && s5 < 0.6) c = tBricks(c, vec3(0.42, 0.4, 0.37), u, h, eu, eh, px);
      else if (rec == 7 || rec == 8) c = tBricks(c, rec == 7 ? base * 0.62 : vec3(0.42, 0.39, 0.35), u, h, eu, eh, px);
      ${NEW_WALL}else if (rec == 12) { c *= 1.0 - 0.17 * hLine(u, 0.2, 0.16, eu); c *= 1.0 - 0.12 * hLine(u, 6.0, 0.006, eu); kRough = -0.25; }
      else if (rec == 9) {
        float cw = nc > 0 ? (L - ${E2}) / float(nc) : 3.0;
        c *= 0.96 + 0.08 * hR(vec2(floor((u - ${E}) / cw), floor(h / sh)) + seed * 31.0);
        c *= 1.0 - 0.45 * max(hLine(u - ${E}, cw, 0.012 / cw, eu), hLine(h, sh, 0.012 / sh, eh));
        if (near > 0.0) c *= 0.95 + 0.12 * (hR(floor(vec2(u, h) * 55.0)) - 0.3) * near; else c *= 0.95;
      } else if (rec == 10 && s7 > 0.45 || rec == 13) {
        // sheets on a new house's front
        float pw = 1.25, ph = sh * 0.5;
        c *= 0.95 + 0.09 * hR(vec2(floor(u / pw), floor(h / ph)) + seed * 13.0);
        c *= 1.0 - 0.38 * max(hLine(u, pw, 0.008, eu), hLine(h, ph, 0.008, eh));
      } else {
        c *= 0.965 + (near > 0.0 ? 0.08 * (hNo(vec2(u, h) * 26.0) - 0.4) * near : 0.0);
        // old render: patches of another day
        ${RIGA ? RIGA_FACE : ''}if (rec == 4 || rec == 5) c *= 1.0 - ${RIGA ? '0.02' : '0.07'} * smoothstep(0.56, 0.6, hNo(vec2(u * 0.35, h * 0.5) + seed * 40.0)) + 0.035 * s5;
      }
      ${RIGA ? RIGA_CLEAN : ''}c *= 0.88 + 0.22 * mo;
      if (rec == 0) c *= 0.92 + 0.2 * (hNo(vec2(u * 1.1, h * 0.2) + 3.0) - 0.5);
${ROOMS ? '      if (!dormer) c *= wFall(h, h + d);\n' : ''}      // the shade under the roof's edge, what rain washed down from it, the splash at the foot
      float reach = rec == 9 || rec >= 10 ? 0.18 : 0.5;${NEW_TOP}
      if (!plain${RIGA ? ' && !gab' : ''}) c *= mix(0.62, 1.0, smoothstep(0.0, reach * 1.7, d + 0.04));
      float far = smoothstep(0.13, 0.31, px);
      c *= 1.0 - 0.13 * (far < 1.0 ? mix(smoothstep(0.55, 0.9, hNo(vec2(u * 2.6 + seed * 20.0, h * 0.22))), 0.12, far) : 0.12) * (${RIGA ? 'neat ? 0.2 : ' : ''}wood ? 0.5 : rec == 14 ? 0.3 : 1.0);
      c *= 1.0 - ${RIGA ? '(neat ? 0.08 : 0.22)' : '0.22'} * exp(-max(h + (dormer ? 9.0 : pl), 0.0) * 2.2);${LOWLIGHT ? '\n      if (!dormer) c *= lowFoot(h + pl);' : ''}

      if (!plain && !fire && !dormer) {
        if (old && wood || rec == 2) {
          // corner boards, a belt at each floor, a frieze under the eaves (with little teeth on some)
          float cb = max(hBox(u, -1.0, 0.2, eu), hBox(u, L - 0.2, L + 1.0, eu));
          float y = h - floor(h / sh) * sh, bl = nf > 1 && h > sh * 0.5 && h < top - 0.4 ? hBox(y, -0.02, 0.17, eh) + hBox(y, sh - 0.05, sh + 0.1, eh) : 0.0;
          float fr = hBox(h, top - 0.3, top + 0.02, eh);
          c = mix(c, trim * (0.9 + 0.16 * mo), clamp(max(cb, max(bl, fr)), 0.0, 1.0) * 0.93);
          c *= 1.0 - 0.3 * hBox(h, top - 0.36, top - 0.3, eh) - (nf > 1 && h > sh * 0.5 && h < top - 0.4 ? 0.3 * hBox(y, sh - 0.12, sh - 0.05, eh) : 0.0);
          if (s7 > 0.5) c *= 1.0 - 0.4 * hBox(h, top - 0.24, top - 0.08, eh) * step(0.5, fract(u / 0.34)) * (1.0 - smoothstep(0.06, 0.16, eu));
        } ${RIGA ? RIGA_FRONT : ''}else if (rec == 4) {
          // an old plastered front: a rusticated ground floor on some, pilasters at its ends, a belt, a cornice with teeth
          if (nf > 1 && h < sh - 0.2 && s3 > 0.4) c *= 1.0 - 0.24 * max(hLine(h, 0.44, 0.05, eh), hLine(u + 0.45 * mod(floor(h / 0.44), 2.0), 0.9, 0.022, eu));
          float pi = s5 > 0.45 ? max(hBox(u, 0.05, 0.5, eu), hBox(u, L - 0.5, L - 0.05, eu)) * step(sh, h) : 0.0;
          float bl = max(nf > 1 ? hBox(h, sh - 0.2, sh + 0.02, eh) : 0.0, hBox(h, top - 0.5, top + 0.02, eh));
          c = mix(c, trim * (0.9 + 0.16 * mo), max(pi, bl) * 0.85);
          c *= 1.0 - 0.3 * (hBox(h, top - 0.58, top - 0.5, eh) + (nf > 1 ? hBox(h, sh - 0.27, sh - 0.2, eh) : 0.0));
          c *= 1.0 - 0.3 * hBox(h, top - 0.36, top - 0.2, eh) * step(0.5, fract(u / 0.3)) * (1.0 - smoothstep(0.05, 0.15, eu));
        } else if (rec == 5 || rec == 8 || rec == 6) {
          float bl = hBox(h, top - 0.26, top + 0.02, eh);
          c = mix(c, trim, bl * 0.6); c *= 1.0 - 0.25 * hBox(h, top - 0.32, top - 0.26, eh);
        }
      }
      // the foot: field stones under the old wooden houses, render or limestone under the rest
      if (!dormer && rec != 12 && rec != 0 && !plain) {
        float pk = clamp(-h / eh + 0.5, 0.0, 1.0);
        if (pk > 0.0) {
        vec2 sp = vec2(u / 0.62 + floor(h / 0.33) * 0.41, h / 0.33);
        vec3 stone = far >= 1.0 ? foot * (old && s5 > 0.4 ? 0.92 : 0.96) : old && s5 > 0.4 ? foot * (0.66 + 0.6 * hR(floor(sp))) * (1.0 - 0.4 * max(hLine(sp.x, 1.0, 0.06, eu / 0.62), hLine(sp.y, 1.0, 0.09, eh / 0.33))) : foot * (0.9 + 0.12 * hFar(vec2(u, h) * 9.0, 9.0, px));
        c = mix(c, stone * (0.78 + 0.34 * mo) * (0.72 + 0.28 * smoothstep(-0.9, 0.0, h)), pk);
        }
        c *= 1.0 - 0.25 * hBox(h, -0.07, 0.0, eh) * near;
      }
${ROOMS ? `
      if (!plain && !dormer) c = wWall(c, body, u, L, h, d, h + pl, seed, px, rec == 12 || rec == 10 || rec == 13 || rec == 14 ? 3 : wood ? 2 : rec == 7 || rec == 8 || rec == 9 || fire ? 1 : 0, cu);` : ''}${ALONG ? `
      if (!dormer) c = wAlong(c, u, L, mo, dv, wn, seed, vLNa.w, HAZE_AT);` : ''}
      // ---- openings
      bool cellar = nc > 0 && kind != 1 && !dormer && h < -0.1 && s7 > 0.3 && (rec >= 3 && rec <= 6 || rec == 1 || rec == 8);
      vec3 T = vec3(wn.z, 0.0, -wn.x);
      float dn = max(-dot(dv, wn), 0.02 * length(dv));
      way = vec2(dot(dv, T), dv.y) / dn;
      vec3 frame = old ? (s5 < 0.5 ? vec3(0.76, 0.74, 0.68) : s5 < 0.66 ? vec3(0.2, 0.09, 0.05) : s5 < 0.8 ? vec3(0.09, 0.16, 0.11) : vec3(0.62, 0.52, 0.36))
        : rec == 4 || rec == 5 ? (s5 < 0.55 ? vec3(0.76, 0.75, 0.7) : s5 < 0.8 ? vec3(0.21, 0.11, 0.06) : vec3(0.42, 0.44, 0.4))
        : rec >= 10 ? (s5 > 0.35 ? vec3(0.07, 0.075, 0.08) : vec3(0.68)) : s5 > 0.4 ? vec3(0.7) : vec3(0.24, 0.13, 0.08);
      int st = old ? (s7 > 0.82 ? 5 : 2) : rec == 4 || rec == 8 ? (s7 > 0.6 ? 5 : 2) : rec == 5 ? (s7 > 0.5 ? 1 : 3) : rec == 12 ? 4 : rec == 13 ? 0 : rec == 10 || rec == 11 ? (s7 > 0.5 ? 0 : 3) : 3;
      if (dormer) {
        if (nc > 0) {
          float cw = L / float(nc), hy = clamp((top - 0.5) * 0.5, 0.25, 0.72), x = (fract(u / cw) - 0.5) * cw;
          vec2 p = vec2(x, h - 0.28 - hy), hf = vec2(min(cw * 0.5 - 0.14, 0.52), hy);
          c = mix(c, trim, hBox(p.x, -hf.x - 0.09, hf.x + 0.09, eu) * hBox(p.y, -hf.y - 0.09, hf.y + 0.1, eh) * (old || rec == 5 ? 0.9 : 0.3));
          win = true; wp = p; wf = hf; wd = 0.07; ws = 1; wc = frame; wr = vec2(hR(vec2(floor(u / cw), seed * 7.0)), s3);
        }
      } ${RIGA ? RIGA_GABLE : ''}else if (h > top + 0.1 && !plain) {
        int at = (style >> 4) & 3;
        if (at > 0 && !fire) {
          // an attic's window, or two, in the gable
          float x = at == 1 ? u - L * 0.5 : abs(u - L * 0.5) - 1.0;
          vec2 hf = vec2(rec == 4 || rec == 8 ? 0.42 : 0.44, 0.6), p = vec2(x, h - top - 1.0);
          c = mix(c, trim, hBox(p.x, -hf.x - 0.11, hf.x + 0.11, eu) * hBox(p.y, -hf.y - 0.11, hf.y + 0.14, eh) * (old || rec == 4 ? 0.9 : 0.4));
          win = true; wp = p; wf = hf; wd = tDeep[rec]; ws = 2; wc = frame; wr = vec2(s7, s3);
        }
      } else if (cellar && !fire && u > ${E} && u < L - ${E}) {
        // the cellar's low windows in the foot
        float cw = (L - ${E2}) / float(nc), i = floor((u - ${E}) / cw);
        vec2 p = vec2(u - ${E} - (i + 0.5) * cw, h + 0.52), hf = vec2(0.4, 0.2);
        if (int(i) != dcol && !hTwo(int(i), dcol, nc, style, rec, cw)) { win = true; wp = p; wf = hf; wd = 0.12; ws = 1; wc = frame * 0.6; wr = vec2(0.2, 0.9); }
      }
      ${RIGA ? RIGA_CHURCH : ''}if (nc > 0 && kind != 1 && !fire && !dormer && h <= top + 0.1 && (h > -0.35 || rec == 4 && (style & 8) != 0) && u > ${E} && u < L - ${E} && h < top) {
        float cw = (L - ${E2}) / float(nc);
        int ci = clamp(int(floor((u - ${E}) / cw)), 0, nc - 1), fj = clamp(int(floor(h / sh)), 0, nf - 1);
        float x = u - ${E} - (float(ci) + 0.5) * cw, y = h - float(fj) * sh;
        bool two = hTwo(ci, dcol, nc, style, rec, cw);
        bool door = ci == dcol || two, block = rec == 6 || rec == 7 || rec == 9;
        bool blank = !door && kind == 2 && hHash(ci + 31, int(sd) * 3 + nc) % 16 < (old ? 4 : rec == 0 ? 9 : 3);
        bool shop = (style & 4) != 0 && fj == 0 && !door;
        float r1 = hR(vec2(float(ci) * 3.1 + seed * 77.0, float(fj) * 7.7 + 1.0)), r2 = hR(vec2(float(ci) * 5.3 + 2.0, float(fj) * 2.9 + seed * 41.0));
        float w = min(tW[rec], cw - (rec == 13 ? 0.1 : 0.46)), hy = min(tH[rec], sh - tSill[rec] - 0.42) * 0.5, yc = tSill[rec] + hy;
        if (shop) {
          // a shop: a wide pane, its lit room behind it, a sign's board over the row
          float y1 = min(sh - 0.62, 2.75), sw = rec == 4 || old ? min(cw * 0.5 - 0.3, 1.05) : cw * 0.5 - 0.16;
          vec3 fas = hR(vec2(floor(float(ci) / 3.0), seed * 9.0)) > 0.5 ? body * 0.5 : vec3(0.1, 0.12, 0.16) + 0.2 * vec3(s3, s7, 0.6);
          if (rec != 4) c = mix(c, fas, hBox(y, y1 + 0.12, y1 + 0.52, eh));
          else c = mix(c, trim, hBox(x, -sw - 0.13, sw + 0.13, eu) * hBox(y, 0.3, y1 + 0.13, eh) * 0.8);
          if (!win) { win = true; wp = vec2(x, y - (y1 + 0.4) * 0.5); wf = vec2(sw, (y1 - 0.4) * 0.5); wd = tDeep[rec]; ws = rec == 4 ? 2 : 4; wc = vec3(0.07, 0.065, 0.06); wr = vec2(r1, 9.0); }
        } else if (door && fj == 0) {
          bool gate = two && rec == 4;
          float y0 = gate ? -pl - 0.6 : -min(pl, 0.3), dw = gate ? min(1.35, cw * 0.62) : block ? 0.85 : rec == 12 ? min(1.7, cw * 0.5 - 0.3) : old || rec == 4 ? 0.7 : rec == 0 ? min(0.5 + step(0.6, s7) * 0.7, cw * 0.5) : 0.55;
          float dh = gate ? min(3.1, sh - 0.4) : rec == 12 ? min(3.6, top - 0.5) : rec == 0 ? min(2.0, top - 0.15) : min(2.15, sh - 0.6), light = gate || rec == 12 || rec == 0 ? 0.0 : clamp(sh - 0.55 - dh, 0.0, rec == 4 ? 0.75 : 0.5);
          dw = min(dw, cw * 0.5 + 0.2);
          float H = dh + light - y0;
          vec2 p = vec2(x, y - y0 - H * 0.5), hf = vec2(dw, H * 0.5), q = p + way * (gate ? 0.35 : 0.1);
          float arch = gate ? max(0.0, length(vec2(p.x, max(p.y - hf.y + dw, 0.0))) - dw) : 0.0;
          float hole = hBox(p.x, -dw, dw, eu) * hBox(p.y, -hf.y, hf.y, eh) * (1.0 - clamp(arch / px, 0.0, 1.0));
          if (old || rec == 4) {
            float cs = hBox(p.x, -dw - 0.15, dw + 0.15, eu) * hBox(p.y, -hf.y, hf.y + 0.15, eh), hd = hBox(p.x, -dw - 0.24, dw + 0.24, eu) * hBox(p.y, hf.y + 0.13, hf.y + 0.24, eh);
            if (!gate) { c = mix(c, trim * (0.92 + 0.14 * mo), max(cs, hd) * 0.93); c *= 1.0 - 0.3 * hBox(p.x, -dw - 0.24, dw + 0.24, eu) * hBox(p.y, hf.y + 0.07, hf.y + 0.13, eh); }
          }
          vec3 leaf = tCol(vB.x);
          if (rec == 0 || rec == 12) leaf = body * (s3 > 0.5 ? 0.6 : 1.3);
          // two leaves with sunk panels and a light over them; boards on a shed; glass in a new one
          float lx = abs(abs(q.x) - dw * 0.5), ly = q.y + hf.y, tr = dh - y0;
          float pn = old || rec == 4 || rec == 5 || rec == 8 ? max(hBox(lx, dw * 0.5 - 0.1, dw * 0.5 - 0.075, eu) * hBox(ly, 0.2, tr - 0.14, eh), hBox(lx, -1.0, dw * 0.5 - 0.09, eu) * (hBox(ly, 0.18, 0.21, eh) + hBox(ly, 0.86, 0.89, eh) + hBox(ly, 1.0, 1.03, eh) + hBox(ly, tr - 0.17, tr - 0.14, eh))) : 0.0;
          leaf *= 1.0 - 0.45 * pn;
          leaf *= 1.0 - 0.6 * hBox(q.x, -0.012, 0.012, eu);
          if (rec == 0 || rec == 12 || rec == 11 || gate) leaf *= 1.0 - 0.3 * hLine(rec == 12 ? q.y : q.x, rec == 12 ? 0.45 : 0.14, 0.05, rec == 12 ? eh : eu);
          leaf *= 0.85 + 0.3 * hNo(vec2(q.x * 9.0, q.y * 1.2) + seed * 11.0);
          float gl = light > 0.12 ? hBox(q.x, -dw + 0.08, dw - 0.08, eu) * hBox(ly, tr + 0.07, tr + light - 0.07, eh) : 0.0;
          if (block || rec >= 10 && rec != 12 && rec != 11) gl = max(gl, hBox(lx, -1.0, dw * 0.5 - 0.1, eu) * hBox(ly, 0.3, tr - 0.12, eh));
          else if ((old || rec == 4) && s7 > 0.55 && !gate) gl = max(gl, hBox(lx, -1.0, dw * 0.5 - 0.13, eu) * hBox(ly, 1.1, tr - 0.22, eh));
          bool in_ = max(abs(q.x) - dw, abs(q.y) - hf.y) <= 0.0;
          vec3 dc = in_ ? mix(leaf, vec3(0.05, 0.055, 0.06), gl) : c * (gate ? 0.35 : 0.5);
          if (in_) { kGlass = gl * hole; kGlow = vec3(1.0, 0.72, 0.42) * gl * hole * (block ? 0.25 : 0.16 * step(0.4, s3)); }
          c = mix(c, dc * (1.0 - 0.4 * smoothstep(hf.y - 0.25, hf.y, q.y)), hole);
        } else if (door && block) {
          // the stairs' windows, half a storey off the rooms'
          float y2 = h - (floor(h / sh - 0.5) + 0.5) * sh;
          if (h > sh * 0.98 && h < top - sh * 0.3) { win = true; wp = vec2(x, y2 - sh * 0.5); wf = vec2(min(0.65, cw * 0.4), sh * 0.27); wd = tDeep[rec]; ws = 1; wc = frame; wr = vec2(0.1, 0.9);${ROOMS ? ' kKind = 2; kWin = ci + int(floor(h / sh - 0.5)) * 64 + 777;' : ''} }
        } ${RIGA ? RIGA_HATCH : ''}else if (!blank && w > 0.3 && !(rec == 12 && sh < 4.0) && !(rec == 0 && fj > 0)) {
          vec2 p = vec2(x, y - yc), hf = vec2(w * 0.5, hy);
          if (old) {
            // a casing of boards, a little cornice over it, a sill board; a cut-out apron under some
            float cs = hBox(p.x, -hf.x - 0.14, hf.x + 0.14, eu) * hBox(p.y, -hf.y - 0.13, hf.y + 0.15, eh);
            float hd = hBox(p.x, -hf.x - 0.23, hf.x + 0.23, eu) * hBox(p.y, hf.y + 0.15, hf.y + 0.27, eh);
            if (s3 > 0.6) hd = max(hd, hBox(p.y - (hf.x + 0.2 - abs(p.x)) * 0.42, hf.y + 0.1, hf.y + 0.27, eh) * hBox(p.x, -hf.x - 0.2, hf.x + 0.2, eu) * step(hf.y, p.y));
            if (s7 > 0.45) cs = max(cs, hBox(p.x, -hf.x - 0.1, hf.x + 0.1, eu) * hBox(p.y, -hf.y - 0.34 - 0.05 * step(0.5, fract(p.x / 0.2)), -hf.y, eh));
            c = mix(c, trim * (0.93 + 0.12 * mo), max(cs, hd) * 0.95);
            c *= 1.0 - 0.34 * hBox(p.x, -hf.x - 0.23, hf.x + 0.23, eu) * hBox(p.y, hf.y + 0.09, hf.y + 0.15, eh);
            c *= 1.0 - 0.3 * hBox(p.x, -hf.x - 0.18, hf.x + 0.18, eu) * hBox(p.y, -hf.y - 0.2, -hf.y - 0.13, eh);
          } else if (rec == 4 || rec == 8) {
            float cs = hBox(p.x, -hf.x - 0.17, hf.x + 0.17, eu) * hBox(p.y, -hf.y - 0.1, hf.y + 0.18, eh);
            float hd = (fj == 1 || nf == 1) && s7 > 0.3${RIGA ? ' && od < 2' : ''} ? hBox(p.x, -hf.x - 0.28, hf.x + 0.28, eu) * hBox(p.y, hf.y + 0.24, hf.y + 0.36, eh) : 0.0;${RIGA ? RIGA_FRAME : ''}
            c = mix(c, rec == 8 ? base * 0.8 : trim * (0.92 + 0.14 * mo), max(cs, hd) * 0.85);
            c *= 1.0 - 0.3 * step(0.01, hd + ((fj == 1 || nf == 1)${RIGA ? ' && od < 2' : ''} ? step(0.3, s7) : 0.0)) * hBox(p.x, -hf.x - 0.28, hf.x + 0.28, eu) * hBox(p.y, hf.y + 0.18, hf.y + 0.24, eh);
          } else if (rec == 5 && s3 > 0.5) c = mix(c, trim, hBox(p.x, -hf.x - 0.12, hf.x + 0.12, eu) * hBox(p.y, -hf.y - 0.05, hf.y + 0.12, eh) * 0.6);
          if (!old) {
            float un = hBox(p.x, -hf.x - 0.06, hf.x + 0.06, eu);
            c = mix(c, vec3(0.4, 0.41, 0.42), un * hBox(p.y, -hf.y - 0.06, -hf.y, eh));
            c *= 1.0 - 0.25 * un * hBox(p.y, -hf.y - 0.17, -hf.y - 0.06, 0.05);
            c *= 1.0 - 0.1 * hBox(abs(p.x), hf.x - 0.05, hf.x + 0.09, 0.05) * smoothstep(-hf.y - 1.0, -hf.y, p.y) * step(p.y, -hf.y);
          }
          if (!win) { win = true; wp = p; wf = hf; wd = tDeep[rec]; ws = st; wc = frame; wr = vec2(r1, r2); }
        }${ROOMS ? `
        if (kKind == 0) kWin = ci + fj * 64;` : ''}
      }
    }
${ROOMS ? `
    // (which window it is, whose and what kind of room is behind it: src/world/rooms.js)
    if (win) {
      if (wr.y > 8.0) kKind = 3; else if (kKind == 0 && (rec == 12 || rec == 13)) kKind = 1;
      kHouse = int(sd) * 977 + rec; kWin += (part == 5 ? vN.y * 7 + vN.z : int(vW.z + 0.5)) * 1024;
      kLit = roomLit(kWin, kHouse, kKind);
      if (kKind != 3) c = wSill(c, wp, wf, float(kWin & 1023) + seed * 61.0, px);
      c = hWindow(c, wp, wf, way, wd, ws, wc, wr.x, wr.y, px, cover);
    }` : `
    if (win) { c = hWindow(c, wp, wf, way, wd, ws, wc, wr.x, wr.y, px, cover); if (wr.y > 8.0) kGlow *= 0.72; }`}
    diffuseColor.rgb = c${LOWLIGHT ? ' * mix(lowLamps(dv, wn), vec3(1.0), kGlass)' : ''};
  }`;

// ------------------------------------------------------------------ what the game asks for
// the houses' colours: one table for all the squares, two texels of 16 bytes a house
const table = (rows, wide, high) => Object.assign(new THREE.DataTexture(rows, wide, high, THREE.RGBAIntegerFormat, THREE.UnsignedIntType), { internalFormat: 'RGBA32UI', needsUpdate: true });

// world: the map, its walls with what the hand-made places say of theirs; rest: the generic builder (scenery.js), for all that
// is not drawn here; send: a picture to the card ahead of its drawing (main.js)
export function createTartuHouses(world, rest, send = null) {
  const first = {}, files = new Map(), uLooks = { value: table(new Uint32Array(4), 1, 1) };
  let rows = null, sent = false;
  const ready = unpack('looks').then((buf) => {
    const v = new DataView(buf), n = v.getUint32(4, true), o = 8 + n * 12, many = v.getUint32(o, true), high = Math.ceil(many / 128);
    for (let i = 0; i < n; i++) first[`${v.getInt32(8 + i * 12, true)}_${v.getInt32(12 + i * 12, true)}`] = v.getUint32(16 + i * 12, true);
    rows = new Uint8Array(128 * 32 * high);
    rows.set(new Uint8Array(buf, o + 4, many * 32));
    uLooks.value = table(new Uint32Array(rows.buffer), 256, high);
    uLooks.value.onUpdate = () => { sent = true; };
    send?.(uLooks.value);
  });
  const ask = (key) => {
    let f = files.get(key);
    if (!f) {
      files.set(key, (f = { D: null, done: false }));
      Promise.all([unpack(key), ready]).then(([buf]) => { f.D = read(buf); }).catch((e) => console.warn('tartu houses:', e.message)).finally(() => { f.done = true; });
    }
    return f;
  };
  // (it goes with its square, or a drive across the town keeps every file it has read)
  world.onSectorUnload((s) => files.delete(`${s.sx}_${s.sz}`));
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.88, metalness: 0 });
  mat.onBeforeCompile = (sh) => {
    fadeInto(sh);
    sh.uniforms.uLooks = uLooks;
    if (RIGA) sh.uniforms.uLit = LIT;
    if (LOWLIGHT) Object.assign(sh.uniforms, LOW_UNIFORMS);
    if (ROOMS) Object.assign(sh.uniforms, ROOM);
    if (ALONG) sh.uniforms.uAlong = WALL_ALONG;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aP; attribute vec4 aF; attribute vec4 aW; attribute vec4 aN; uniform highp usampler2D uLooks; ${VARY}${ALONG ? ALONG_VERTEX : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        int hid = (int(aP.w + 0.5) + int(aN.w + 0.5) * 32768) * 2;
        vA = texelFetch(uLooks, ivec2(hid & 255, hid >> 8), 0);
        vB = texelFetch(uLooks, ivec2((hid & 255) + 1, hid >> 8), 0);
        vN = ivec4(floor(vec4(aN.xyz, aF.w * 127.0) + 0.5)); vW = aW; vLN = normal;
        vLP = position * ${(1 / SC).toFixed(5)}; vDv = vLP - (cameraPosition - modelMatrix[3].xyz);${ALONG ? ' vLNa.w = aPools(cameraPosition + vDv, normal, aW.x * 0.01, aW.z * 0.01);' : ''}`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${HEAD}`)
      .replace('#include <color_fragment>', BODY)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = mix(clamp(roughnessFactor + kRough, 0.05, 1.0), 0.06, kGlass);`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        metalnessFactor = mix(metalnessFactor, 0.55, kGlass);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += kGlow;`);
  };

  function paint(o, rgb) {
    const r = (rgb >> 16) & 255, g = (rgb >> 8) & 255, b = rgb & 255;
    if (rows[o] === r && rows[o + 1] === g && rows[o + 2] === b) return false;
    rows[o] = r; rows[o + 1] = g; rows[o + 2] = b;
    return true;
  }

  // which houses of a square a hand-made place has taken apart (they stay the generic builder's); a colour set by hand goes
  // into the table
  function byHand(sector, key, D, row0) {
    const own = new Uint8Array(D.houses), a = world.walls?.sectors[key] || [], extra = world.walls?.extra?.[key] || {};
    let lo = Infinity, hi = -1;
    for (let h = 0; h < D.houses; h++) {
      const base = D.h16[h * 4 + 1], x = D.h16[h * 4 + 2] * 0.05, z = D.h16[h * 4 + 3] * 0.05;
      let near = 1e9, e = null, rgb = 0;
      for (let i = 0; i < a.length; i += 4) {
        if (a[i] !== base) continue;
        const d = Math.hypot(a[i + 1] * 0.1 - x, a[i + 2] * 0.1 - z), ex = extra[i / 4];
        if (ex && d < (ex.reach || 16) + 14 && (ex.hide || ex.cut || ex.plain || ex.stone)) own[h] = 1;
        if (d < near && !ex?.shelter && !(ex?.reach && d > ex.reach)) { near = d; e = ex; rgb = a[i + 3]; }
      }
      if (own[h] || !e || near > 30) continue;
      const row = row0 + D.h32[h * 3 + 2], o = row * 32, r = e.roof;
      if (paint(o, rgb) | (r !== undefined && paint(o + 8, r))) { lo = Math.min(lo, row); hi = Math.max(hi, row); }
    }
    // (only the table's lines that changed, 4 KB each: all of Tallinn's is 2.7 MB)
    if (hi >= 0) {
      if (sent) for (let l = lo >> 7; l <= hi >> 7; l++) uLooks.value.addUpdateRange(l * 1024, 1024);
      uLooks.value.needsUpdate = true;
      jobs.upload(uLooks.value);
    }
    return own;
  }

  // the square's houses without those drawn here, as scenery.js reads them
  function leftOver(sector, D, own) {
    const { nv, buf, offset } = sector.buildings, keep = new Uint8Array(nv / 3).fill(1);
    let n = nv / 3;
    for (let h = 0; h < D.houses; h++) if (!own[h]) for (let t = D.h32[h * 3], e = t + D.h32[h * 3 + 1]; t < e; t++) if (D.code[t]) { keep[t] = 0; n--; }
    if (!n) return null;
    const out = new Uint8Array(n * 45), src = new Uint8Array(buf, offset, nv * 15);
    // (corner by corner lists of 6, 3, 3, 1 and 2 bytes)
    for (const [from, size] of [[0, 18], [6, 9], [9, 9], [12, 3], [13, 6]]) {
      let o = from * n * 3;
      for (let t = 0, i = from * nv; t < nv / 3; t++, i += size) if (keep[t]) { for (let k = 0; k < size; k++) out[o + k] = src[i + k]; o += size; }
    }
    return Object.assign(Object.create(sector), { buildings: { nv: n * 3, buf: out.buffer, offset: 0 } });
  }

  const cells = createHouseCells({ houses: true });

  function* steps(sector) {
    const key = `${sector.sx}_${sector.sz}`;
    if (!HOUSE_SQUARES.has(key) || !sector.buildings.nv) return yield* rest.steps(sector);
    const f = ask(key);
    while (!f.done) yield 'wait';
    const D = f.D;
    if (!D || D.tris !== sector.buildings.nv / 3) return yield* rest.steps(sector);       // (no file, or one of another bake of the map)
    hollowOut(sector, D, MID, SC);
    const own = f.own = byHand(sector, key, D, first[key]);
    yield;
    const mesh = new THREE.Mesh(cardOnly(yield* geometrySteps(sector, D, first[key], own)), mat);
    mesh.position.set(sector.x0 + MID, 0, sector.z0 + MID);
    mesh.scale.setScalar(1 / SC);
    mesh.updateMatrix();
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    mesh.name = 'tartu houses'; mesh.userData.ahead = true;      // (2 to 4 MB: sent before it is let in, src/warm.js)
    yield;
    const left = leftOver(sector, D, own);
    if (!left) return cells.kept(mesh, mesh, sector);
    yield;
    const root = yield* rest.steps(left);
    mesh.position.set(MID, 0, MID); mesh.updateMatrix();         // (the rest of the square's houses carry it)
    root.add(mesh);
    root.userData.dispose = () => mesh.geometry.dispose();
    return cells.kept(root, mesh, sector);
  }
  const build = (sector) => rest(sector);
  build.steps = steps;
  build.material = rest.material;
  // (a corner of a house, never drawn: its program is the longest of a town's, and is made with the scene's behind the first bar; where a page
  // starts outside the houses' reach, Rapla's track, it was first asked for some seconds after DRIVE; 26 Dec 2026, src/warmkinds.js)
  build.probe = () => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Int16Array(12), 4)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(12), 4, true));
    const m = new THREE.Mesh(g, mat);
    m.castShadow = m.receiveShadow = true;
    return m;
  };
  build.houses = { has: (key) => HOUSE_SQUARES.has(key), ask, first, rows: () => rows, nearer: cells.nearer };        // (for the parts set on them: houseparts.js)
  return build;
}
