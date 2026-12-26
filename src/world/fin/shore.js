// Reeds along the shores of Hämeenlinna and Helsinki (Martin, 25 Dec 2026: reeds and creeper, "10 also perfect"): stands of common reed in the shallows, green
// and straw in turn, reedmace at their rims, willowherb gone to seed on the bank behind. `?shore=0` without. The map says where: along a water's outline
// wherever the land beside it is low and grown over (no quay, no paving, no steep bank), in stands of 10 to 50 m with open water between them. Pictures made in Blender
// (leafcards.js), each two sheets crossed; a stretch of 64 m is one merged piece, laid in the queue as the car comes near, let go when it is far. For
// the eye alone, and out in the water, where no car drives.
import * as THREE from 'three';
import { haze, still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { HML } from '../../city.js';
import { SURFACE } from '../data.js';
import { cardOnly } from '../cardonly.js';
import { CELL, SIZE, Cards, leafCards } from './leafcards.js';

export const SHORE = typeof location === 'undefined' || !/[?&]shore=0/.test(location.search);

const C = 64, SHARE = HML ? 0.3 : 0.44;              // (m a stretch; how much of a natural shore has none)
const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
function noise(x, z) { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (part(i, j) * (1 - u) + part(i + 1, j) * u) * (1 - v) + (part(i, j + 1) * (1 - u) + part(i + 1, j + 1) * u) * v; }

// every outline of the map's waters: { p: its corners, level, x0, x1, z0, z1, in: 1 where the water is on the left of its way, -1 on the right }
export function* outlines(world) {
  const l = [];
  for (const w of world.vectors.water || []) for (const q of w.polys) {
    if (q.outer.length > 3) l.push(ring(q.outer, w.level, false)); for (const h of q.holes || []) if (h.length > 3) l.push(ring(h, w.level, true));
    if (jobs.late()) yield;
  }
  return l;
}
function ring(p, level, hole) {
  let a = 0, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const x = p[i][0], z = p[i][1]; a += p[j][0] * z - x * p[j][1]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  return { p, level, x0, x1, z0, z1, in: (a > 0) !== hole ? 1 : -1 };
}

export function createShore(scene, world, { phone = false, send = null } = {}) {
  if (!SHORE) return null;
  const group = still(new THREE.Group()), cells = new Map(), NEAR = phone ? 110 : 250, STEP = phone ? 1.6 : 1;
  group.name = 'reeds'; scene.add(group);
  let rings = null, asked = false, cards = null, lx = 1e9, lz = 1e9, late = false, laid = 0;

  // one plant: two sheets crossed, their foot a little under the water
  function plant(K, x, y, z, cell, size, k, lit, tone, flip, sway) {
    const h = size[1] * k / 2, w = size[0] * k / 2, a = part(x, z) * 3.14159, lean = (part(z, x) - 0.5) * 0.24;
    for (let q = 0; q < 2; q++) {
      const b = a + q * 1.5 + 0.1, cx = Math.cos(b), cz = Math.sin(b);
      K.quad(x - K.ox + lean * h * cx, y + h, z - K.oz + lean * h * cz, cx * w, 0, cz * w, lean * h * cx, h, lean * h * cz, cell, flip !== (q === 1), -cz * 0.62, 0.66, cx * 0.62, lit * tone[0], lit * tone[1], lit * tone[2], 0.22, 1.12, 0, sway);
    }
  }
  const GREEN = [0.8, 0.8, 0.72], STRAW = [0.86, 0.78, 0.72], MACE = [0.92, 0.84, 0.74], HERB = [0.9, 0.82, 0.82];
  // along one edge of an outline, what of it lies in the stretch
  function edge(K, r, x0, z0, ax, az, bx, bz) {
    const L = Math.hypot(bx - ax, bz - az); if (L < 0.05) return;
    const ux = (bx - ax) / L, uz = (bz - az) / L, nx = -uz * r.in, nz = ux * r.in, first = part(ax, az) * STEP;      // (n: into the water)
    for (let t = first; t < L; t += STEP) {
      const x = ax + ux * t, z = az + uz * t;
      if (x < x0 || x >= x0 + C || z < z0 || z >= z0 + C) continue;
      const stand = noise(x / 46 + 3.3, z / 46) * 0.62 + noise(x / 15, z / 15 + 7.1) * 0.38 - SHARE;
      if (stand < 0) continue;
      // the land beside: grown over, low, no wall
      const sx = x - nx * 2.2, sz = z - nz * 2.2, lie = world.heightAt(sx, sz) - r.level;
      if (lie > 1.25 || world.surfaceAt(sx, sz) !== SURFACE.GRASS || world.surfaceAt(x - nx * 5, z - nz * 5) === SURFACE.PAVED || world.sdfAt(sx, sz) < 1) continue;
      const deep = Math.min(7, 1.2 + stand * 26), old = noise(x / 21 + 9, z / 21 + 2);
      for (let d = 0.15 + part(x, z) * 0.5; d < deep; d += STEP * 0.95) {
        const q = part(x + d, z - d), s = part(z + d * 3, x), px = x + nx * d + ux * (q - 0.5) * STEP * 1.4, pz = z + nz * d + uz * (q - 0.5) * STEP * 1.4, rim = d > deep - 1.4;
        if (rim && s < 0.35 || world.surfaceAt(px, pz) !== SURFACE.WATER) continue;
        const k = (0.7 + 0.32 * s) * (0.72 + 0.28 * Math.min(1, stand * 6)) * (rim ? 0.86 : 1), lit = 0.62 + 0.3 * q + 0.42 * noise(px / 5.3, pz / 5.3 + 4);
        if (old > 0.62 ? s < 0.5 : rim && s < 0.45) plant(K, px, r.level - 0.2, pz, CELL.mace, SIZE.mace, 0.75 + 0.35 * q, lit, MACE, q > 0.5, 0.16);
        else plant(K, px, r.level - 0.25, pz, q + old * 0.6 > 0.72 ? CELL.straw : CELL.reeds, SIZE.reeds, k, lit, q + old * 0.6 > 0.72 ? STRAW : GREEN, s > 0.5, 0.3 * k);
      }
      // on the bank behind, here and there: willowherb gone to seed, a few reeds that stand dry
      const w = part(z, x + 5);
      if (w < 0.42) { const d = 0.5 + w * 5, px = x - nx * d, pz = z - nz * d; if (world.surfaceAt(px, pz) === SURFACE.GRASS) { const y = world.heightAt(px, pz) - 0.06; if (w < 0.16 && noise(x / 11, z / 11 + 3) > 0.5) plant(K, px, y, pz, CELL.herb, SIZE.herb, 0.7 + w * 2, 0.95, HERB, w > 0.1, 0.1); else plant(K, px, y, pz, CELL.straw, SIZE.straw, 0.52 + 0.5 * w, 0.95, STRAW, w > 0.2, 0.14); } }
    }
  }
  function walk(K, r, i0, i1, x0, z0) {
    const p = r.p, n = p.length;
    for (let i = i0; i < i1; i++) {
      const a = p[i], b = p[i + 1 === n ? 0 : i + 1];
      if (Math.max(a[0], b[0]) < x0 || Math.min(a[0], b[0]) >= x0 + C || Math.max(a[1], b[1]) < z0 || Math.min(a[1], b[1]) >= z0 + C) continue;
      edge(K, r, x0, z0, a[0], a[1], b[0], b[1]);
    }
  }
  function build(c, i, j) {
    c.state = 1;
    jobs.add(function* () {
      const x0 = i * C, z0 = j * C, near = [];
      for (const r of rings) if (r.x1 >= x0 && r.x0 < x0 + C && r.z1 >= z0 && r.z0 < z0 + C) near.push(r);
      if (!near.length) { c.state = 3; return; }                          // (no water here)
      cards ||= leafCards(phone, send);
      while (!cards.mat && cards.ok) yield 'wait';
      if (!cards.ok || c.state !== 1) return;
      const K = new Cards(x0 + C / 2, z0 + C / 2);
      for (const r of near) for (let k = 0; k < r.p.length; k += 6) { walk(K, r, k, Math.min(r.p.length, k + 6), x0, z0); if (jobs.late()) yield; }
      if (c.state !== 1) return;
      if (!K.n) { c.state = 2; return; }
      const m = new THREE.Mesh(cardOnly(K.geometry()), cards.mat);
      m.position.set(K.ox, 0, K.oz); m.name = 'reeds along a shore'; m.receiveShadow = true; m.userData.within = NEAR + 45;
      haze.inAside(m, false);
      group.add(m); c.mesh = m; c.state = 2; laid += K.n;
    }, 'reeds');
  }
  return {
    group,
    rings: () => rings,
    update(car) {
      if (!car) return;
      if (!asked) { asked = true; jobs.add(function* () { rings = yield* outlines(world); }, 'shores'); }
      if (!rings || (!late && Math.abs(car.x - lx) + Math.abs(car.z - lz) < 14)) return;
      lx = car.x; lz = car.z; late = false;
      const R = Math.ceil(NEAR / C), ci = Math.floor(lx / C), cj = Math.floor(lz / C);
      for (let j = cj - R; j <= cj + R; j++) for (let i = ci - R; i <= ci + R; i++) {
        const dx = Math.max(i * C - lx, lx - i * C - C, 0), dz = Math.max(j * C - lz, lz - j * C - C, 0); if (dx * dx + dz * dz > NEAR * NEAR) continue;
        const key = i * 4096 + j; let c = cells.get(key);
        if (!c) cells.set(key, c = { i, j, state: 0, mesh: null });
        if (c.state === 0) { if (world.ready((i + 0.5) * C, (j + 0.5) * C)) build(c, i, j); else late = true; }
      }
      for (const [k, c] of cells) {
        const dx = (c.i + 0.5) * C - lx, dz = (c.j + 0.5) * C - lz; if (dx * dx + dz * dz < (NEAR + C * 2) * (NEAR + C * 2)) continue;
        if (c.mesh) { group.remove(c.mesh); c.mesh.geometry.dispose(); }
        c.state = 0; cells.delete(k);
      }
    },
    info: () => ({ cells: cells.size, shown: group.children.length, quads: laid }),
  };
}
