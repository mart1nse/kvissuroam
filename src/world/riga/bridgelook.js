// How Riga's bridges look from below (src/world/decks.js asks): rows of square columns with widened heads, as under Slavu, Deglava and Zemgale's bridges (how many
// stand in a row is the third figure of a deck's `pr`, tools/riga/underdecks.py; src/world/data.js has a car meet each by itself), a wall across where a pier stands
// in water, and the slab in concrete with a pale edge, its underside darker towards the middle. All of it goes into the one merged piece a map square that the
// highways' walls are (damwall.js): no program, picture or piece more.
import * as THREE from 'three';

const TOP = new THREE.Color(0xa8a2ae), FOOT = new THREE.Color(0x857f8d), PALE = new THREE.Color(0xc0bac5);
const HALF = 0.45, HEAD = 1.05, THICK = 0.9;               // a column's half width (data.js PIER_HALF), its head's across, and how far down that goes
const UNDER = [[0, 1.05], [0.7, 1], [1.8, 0.86], [4.5, 0.74]];      // metres in from the slab's edge, and how light it is there

function tri(out, p, c, k, q, d, l, r, e, m) {
  out.pos.push(...p, ...q, ...r);
  out.col.push(c.r * k, c.g * k, c.b * k, d.r * l, d.g * l, d.b * l, e.r * m, e.g * m, e.b * m);
}
// a, b one edge, c, d the other: each edge in its colour
function face(out, a, b, c, d, hi, lo, k = 1, l = k) { tri(out, a, hi, k, b, hi, k, c, lo, l); tri(out, c, lo, l, b, hi, k, d, lo, l); }

// a row of n columns (0: a wall across) at x, z: ux, uz along the bridge, half how far it reaches across, top the slab's underside
export function pier(out, world, x, z, ux, uz, half, top, n) {
  for (let j = 0; j < (n || 1); j++) {
    const o = n > 1 ? ((2 * j) / (n - 1) - 1) * (half - HALF) : 0, cx = x - uz * o, cz = z + ux * o, w = n ? HALF : half;
    const at = (a, b, y) => [cx + ux * a - uz * b, y, cz + uz * a + ux * b], g = world.heightAt(cx, cz), k = 0.94 + 0.1 * Math.abs(Math.sin(cx * 1.7 + cz * 2.3));
    const head = n && top - g > 2.6 ? Math.min(THICK, (top - g) * 0.2) : 0, neck = top - head, foot = Math.min(g + 1.1, neck - 0.1);
    for (const [a, b, c, d] of [[-HALF, -w, HALF, -w], [HALF, -w, HALF, w], [HALF, w, -HALF, w], [-HALF, w, -HALF, -w]]) {
      face(out, at(a, b, neck), at(c, d, neck), at(a, b, foot), at(c, d, foot), TOP, TOP, k * 0.9);
      face(out, at(a, b, foot), at(c, d, foot), at(a, b, g - 0.6), at(c, d, g - 0.6), TOP, FOOT, k * 0.9, k * 0.8);
      if (!head) continue;
      const s = Math.max(1, Math.min(HEAD, half * 1.25 - Math.abs(o) - 0.05, n > 1 ? (half - HALF) / (n - 1) - 0.05 : HEAD) / HALF), lip = top - head * 0.35;       // (the head runs out across the bridge and is as thick as the column along it)
      face(out, at(a, b * s, lip), at(c, d * s, lip), at(a, b, neck), at(c, d, neck), TOP, TOP, k * 0.94, k * 0.9);
      face(out, at(a, b * s, top), at(c, d * s, top), at(a, b * s, lip), at(c, d * s, lip), TOP, TOP, k * 0.98);
    }
  }
}

// one piece of a slab: la, ra its left and right edge at one station, lb, rb at the next, ha, hb how thick it is there
export function slab(out, la, ra, lb, rb, ha, hb) {
  const w = Math.hypot(ra[0] - la[0], ra[2] - la[2]) || 1, dn = (p, h) => [p[0], p[1] - h, p[2]], mix = (p, q, k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k];
  const L = [];
  for (const [m, k] of UNDER) if (m < w / 2 - 0.2) L.push([m / w, k]);
  for (let i = L.length - 1, l = L.length; i >= 0 && l; i--) L.push([1 - L[i][0], L[i][1]]);
  const a0 = dn(la, ha), a1 = dn(ra, ha), b0 = dn(lb, hb), b1 = dn(rb, hb);
  for (let i = 0; i + 1 < L.length; i++) face(out, mix(a0, a1, L[i][0]), mix(b0, b1, L[i][0]), mix(a0, a1, L[i + 1][0]), mix(b0, b1, L[i + 1][0]), TOP, TOP, L[i][1], L[i + 1][1]);
  for (const [a, b] of [[la, lb], [ra, rb]]) {
    const ea = Math.min(0.32, ha * 0.5), eb = Math.min(0.32, hb * 0.5);
    face(out, a, b, dn(a, ea), dn(b, eb), PALE, PALE);
    face(out, dn(a, ea), dn(b, eb), dn(a, ha), dn(b, hb), TOP, TOP, 0.95, 0.88);
  }
}

// what decks.js itself has drawn of a bridge in plain concrete (a slab's ends, the walls down to the ground under them), in the same stone
export function cast(out, list) {
  for (let i = 0; i < list.length; i += 9) {
    const lo = Math.min(list[i + 1], list[i + 4], list[i + 7]), hi = Math.max(list[i + 1], list[i + 4], list[i + 7]);
    for (let j = 0; j < 9; j += 3) {
      const c = hi - lo > 1.2 && list[i + j + 1] < lo + 0.05 ? FOOT : TOP;
      out.pos.push(list[i + j], list[i + j + 1], list[i + j + 2]);
      out.col.push(c.r * 0.92, c.g * 0.92, c.b * 0.92);
    }
  }
  list.length = 0;
}
