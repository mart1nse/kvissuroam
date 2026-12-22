// Ground laid by hand in the Pärnu preview (PRN_PREVIEW): raised walks, lawns and squares given as rings on the map, each
// drawn as a sheet that follows the terrain, and lifted for the wheels and for all that stands on it by the same rings
// (`world.addBump`), so what is seen is what the car drives over.
//
//   raise(world, [{ ring, lift }, ...]);                    // before the map's squares load
//   const y = rawOf(world);                                 // the terrain without what is raised
//   const g = yield* sheet(ring, y, { lift: 0.115, tile: 3 });            // in a queued job
//   kerbs(lay, ring, y);                                    // a kerb of granite stones (tools/prn/blender/street.py) round it
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { bytes3 } from '../cardonly.js';

export function within(ring, x, z) {
  let o = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i][0], zi = ring[i][1], xj = ring[j][0], zj = ring[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) o = !o;
  }
  return o;
}
const area = (r) => { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return a / 2; };
// how far a point is from a ring's edge
export function edgeOf(ring, x, z) {
  let d = 1e9;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const ax = ring[j][0], az = ring[j][1], dx = ring[i][0] - ax, dz = ring[i][1] - az, l = dx * dx + dz * dz || 1;
    let t = ((x - ax) * dx + (z - az) * dz) / l;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const ex = x - ax - dx * t, ez = z - az - dz * t, q = ex * ex + ez * ez;
    if (q < d) d = q;
  }
  return Math.sqrt(d);
}

// The rise of a list of rings, later ones over earlier. Asked by every wheel each step: a grid of half metre squares says
// at once where a point lies well inside one ring or outside all; only a square an edge runs through asks the rings.
const CELL = 0.5, FACE = 0.03;
export function raise(world, list) {
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
  for (const { ring } of list) for (const [x, z] of ring) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  x0 -= 1; z0 -= 1; x1 += 1; z1 += 1;
  const nx = Math.ceil((x1 - x0) / CELL), nz = Math.ceil((z1 - z0) / CELL), grid = new Uint8Array(nx * nz), n = list.length;
  for (let b = 0; b < nz; b++) for (let a = 0; a < nx; a++) {
    const x = x0 + (a + 0.5) * CELL, z = z0 + (b + 0.5) * CELL;
    let v = 0;
    for (let k = n - 1; k >= 0; k--) {
      if (edgeOf(list[k].ring, x, z) < CELL * 0.71 + FACE) { v = 255; break; }
      if (within(list[k].ring, x, z)) { v = k + 1; break; }
    }
    grid[b * nx + a] = v;
  }
  const lifts = Float32Array.from(list, (q) => q.lift);
  world.addBump({
    x0, z0, x1, z1,
    at(x, z) {
      const a = Math.floor((x - x0) / CELL), b = Math.floor((z - z0) / CELL);
      if (a < 0 || b < 0 || a >= nx || b >= nz) return 0;
      const v = grid[b * nx + a];
      if (v !== 255) return v === 0 ? 0 : lifts[v - 1];
      let h = 0;
      for (let k = 0; k < n; k++) if (within(list[k].ring, x, z)) { const e = edgeOf(list[k].ring, x, z); h += (lifts[k] - h) * (e < FACE ? e / FACE : 1); }
      return h;
    },
  });
}
export const rawOf = (world) => (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);

// a ring's corners rounded: points every `step` metres on a smooth line through the ring's own (those marked with a third
// value stay sharp)
export function rounded(ring, step = 1) {
  const out = [], n = ring.length;
  for (let i = 0; i < n; i++) {
    const p1 = ring[i], p2 = ring[(i + 1) % n], p0 = p1[2] ? p1 : ring[(i + n - 1) % n], p3 = p2[2] ? p2 : ring[(i + 2) % n];
    const l = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), m = Math.max(1, Math.round(l / step));
    for (let k = 0; k < m; k++) {
      const t = k / m, a = t * t * (3 - 2 * t);
      const s1 = [(p2[0] - p0[0]) / 2, (p2[1] - p0[1]) / 2], s2 = [(p3[0] - p1[0]) / 2, (p3[1] - p1[1]) / 2], h3 = t * t * t - 2 * t * t + t, h4 = t * t * t - t * t;
      out.push([p1[0] * (1 - a) + p2[0] * a + s1[0] * h3 + s2[0] * h4, p1[1] * (1 - a) + p2[1] * a + s1[1] * h3 + s2[1] * h4]);
    }
  }
  return out;
}

// a ring cut to one square of the terrain's grid (Sutherland and Hodgman: the square is the knife)
function clip(poly, x0, z0, s) {
  const lim = [[0, x0, 1], [0, x0 + s, -1], [1, z0, 1], [1, z0 + s, -1]];
  for (const [ax, at, way] of lim) {
    const next = [];
    for (let j = 0; j < poly.length; j++) {
      const a = poly[j], b = poly[(j + 1) % poly.length], da = (a[ax] - at) * way, db = (b[ax] - at) * way;
      if (da >= 0) next.push(a);
      if ((da > 0 && db < 0) || (da < 0 && db > 0)) { const f = da / (da - db); next.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); }
    }
    poly = next;
    if (poly.length < 3) return null;
  }
  return poly;
}
// A sheet over a ring, cut on squares of `cell` metres so that it lies on the terrain: position, uv (metres / tile),
// colour (tone(x, z, how far in from its edge) gives a grey or [r, g, b] in linear light) and, for a lawn, `field` (src/world/terrain.js
// fieldLitterOn). `holes`: rings left out (what lies whole inside one is not drawn at all).
export function* sheet(ring, y, { lift = 0.1, tile = 3, cell = 1, tone = () => 1, field = null, holes = [] } = {}) {
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
  for (const [x, z] of ring) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const pos = [], uv = [], col = [], fld = [], idx = [], seen = new Map(), R = cell * 0.71;
  const corner = (x, z) => {
    const k = Math.round(x * 100) * 1e7 + Math.round(z * 100);
    let i = seen.get(k);
    if (i === undefined) {
      seen.set(k, i = pos.length / 3);
      const t = tone(x, z, edgeOf(ring, x, z)), c = Array.isArray(t) ? t : [t, t, t];
      pos.push(x, y(x, z) + lift, z); uv.push(x / tile, z / tile); col.push(...c.map((v) => Math.max(0, Math.min(255, Math.round(v * 255)))));
      if (field !== null) fld.push(field);
    }
    return i;
  };
  for (let z = Math.floor(z0 / cell) * cell; z < z1; z += cell) {
    for (let x = Math.floor(x0 / cell) * cell; x < x1; x += cell) {
      const cx = x + cell / 2, cz = z + cell / 2, e = edgeOf(ring, cx, cz);
      let poly = null;
      if (e > R) { if (within(ring, cx, cz)) poly = [[x, z], [x + cell, z], [x + cell, z + cell], [x, z + cell]]; } else poly = clip(ring, x, z, cell);
      if (!poly || holes.some((h) => within(h, cx, cz) && edgeOf(h, cx, cz) > R)) continue;
      const c = poly.map((q) => corner(q[0], q[1]));
      const tris = poly.length === 4 && e > R ? [[0, 1, 2], [0, 2, 3]] : THREE.ShapeUtils.triangulateShape(poly.map((q) => new THREE.Vector2(q[0], q[1])), []);
      for (const [a, b, d] of tris) {
        const s = (poly[b][0] - poly[a][0]) * (poly[d][1] - poly[a][1]) - (poly[b][1] - poly[a][1]) * (poly[d][0] - poly[a][0]);
        if (Math.abs(s) > 1e-6 && c[a] !== c[b] && c[b] !== c[d] && c[a] !== c[d]) idx.push(c[a], ...(s > 0 ? [c[d], c[b]] : [c[b], c[d]]));     // (seen from above)
      }
    }
    if (jobs.late()) yield;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(pos), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(uv), 2));
  const four = new Uint8Array(col.length / 3 * 4);
  for (let k = 0; k < col.length; k++) four[(k / 3 | 0) * 4 + k % 3] = col[k];
  g.setAttribute('color', bytes3(four));
  if (field !== null) g.setAttribute('aField', new THREE.BufferAttribute(Float32Array.from(fld), 1));
  g.setIndex(idx.length && pos.length / 3 > 65535 ? new THREE.BufferAttribute(Uint32Array.from(idx), 1) : new THREE.BufferAttribute(Uint16Array.from(idx), 1));
  g.computeVertexNormals(); g.computeBoundingSphere();
  return g;
}

// units of one metre laid end to end along a ring's edge or a piece of it, their front out of the ring (`inside`: into it)
export function along(lay, pts, names, y, { closed = false, out = 1, len = 1, seed = 0, tint = 1, skip = null } = {}) {
  const Q = closed ? [...pts, pts[0]] : pts;
  let k = seed;
  // (walked at even steps along the whole line, so a bend of short pieces gets whole stones)
  let total = 0;
  const at = [0];
  for (let i = 0; i + 1 < Q.length; i++) at.push(total += Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]));
  const n = Math.max(1, Math.round(total / len)), P = [];
  for (let j = 0, i = 0; j <= n; j++) {
    const s = (total * j) / n;
    while (i + 2 < at.length && at[i + 1] < s) i++;
    const f = (s - at[i]) / (at[i + 1] - at[i] || 1);
    P.push([Q[i][0] + (Q[i + 1][0] - Q[i][0]) * f, Q[i][1] + (Q[i + 1][1] - Q[i][1]) * f]);
  }
  const way = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(-(b[1] - a[1]) / l) * out, ((b[0] - a[0]) / l) * out]; };
  const nor = P.map((p, j) => { const a = P[j ? j - 1 : closed ? n - 1 : 0], b = P[j < n ? j + 1 : closed ? 1 : n]; return way(a, b); });
  for (let j = 0; j < n; j++) {
    const a = P[j], b = P[j + 1], name = names[k++ % names.length];
    if (skip && skip((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) continue;
    // (a unit's length runs with its front on its right hand: turned about where the line goes the other way)
    if (out > 0) lay.stretch(name, a, b, y(...a), y(...b), nor[j], nor[j + 1], tint, { len }); else lay.stretch(name, b, a, y(...b), y(...a), nor[j + 1], nor[j], tint, { len });
  }
}
// which way a ring's edges must be walked for `along`'s front to look out of it
export const outOf = (ring) => (area(ring) > 0 ? -1 : 1);
export function kerbs(lay, ring, y, o = {}) { along(lay, ring, ['kerb0', 'kerb1', 'kerb2'], (x, z) => y(x, z) + (o.up ?? -0.025), { closed: true, out: outOf(ring), ...o }); }
