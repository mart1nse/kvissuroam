// Ivy and autumn creeper on old brick and stone (Martin, 25 Dec 2026, of the ideas for the northern lights look of Hämeenlinna and Helsinki: "10 also
// perfect"). `?creeper=0` without. Each wall's is grown here by rule: from a root or two at its foot, up and out as wide as such a plant is old, thinner and
// ragged at its rim, round every window and door, shoots hanging free off it and single ones climbing over its edge. It is laid as pictures of leaf clumps made
// in Blender (leafcards.js), three or four deep, so it stands off the wall by a hand and moves in the wind.
//
// Which walls: a list by hand, `creeper.add([...])`, and in a city whose houses are recipes the houses themselves say (WALLS in housewalls.js: the
// old ones, their bare gables most, a few in each part of the town). For the eye alone: no wall is another one to a car.
//
//   const creeper = createCreeper(scene, world, { phone, send });
//   creeper.add([{ x, z, nx, nz, width: 6, height: 7, kind: 'ivy' | 'creeper', y, holes: [u0, u1, v0, v1, ...], seed, full: 0.8 }]);
//     x, z: the middle of the wall's foot; nx, nz: its way out; y: the height `holes` count from (else the ground's); holes: windows and doors, m along
//     the wall from its left end as seen from inside (x, z less half the width along (-nz, nx)... see `along`) and m up
//   creeper.update(car);                       // among the places
import * as THREE from 'three';
import { EE_MORE } from '../../city.js';
import { haze, still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { WALLS } from '../housewalls.js';
import { cardOnly } from '../cardonly.js';
import { CELL, Cards, leafCards } from './leafcards.js';

export const CREEPER = typeof location === 'undefined' || !/[?&]creeper=0/.test(location.search);

const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const wave = (t, k) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return part(i, k) * (1 - u) + part(i + 1, k) * u; };
const OLIVE = [0.92, 0.8, 0.7];                      // (ivy under the northern lights, which have little red: a fresh green stands emerald in them)
// (in Estonia's low sun, which has all the red there is, the turned leaves glowed: more of them are still green there, the rest a duller wine and bronze; pastel: Martin, 30 Nov 2026)
const SUNNY = EE_MORE ? 1 : 0, IVY = SUNNY ? [0.74, 0.84, 0.72] : OLIVE;
const STEP = 0.4;                                    // m between two clumps

// how far inside a rectangle's rim or outside of it (m, under 0 inside)
const off = (H, k, u, v) => { const a = Math.max(H[k] - u, u - H[k + 1]), b = Math.max(H[k + 2] - v, v - H[k + 3]); return a > 0 && b > 0 ? Math.sqrt(a * a + b * b) : Math.max(a, b); };

// w: { x, z (the wall's end the others count from), ux, uz (along it), nx, nz (out of it), L, top, y0, holes, seed, kind, full, tone (an ivy's own colour, else OLIVE) } into the cards C
export function* grow(world, w, C, phone = false) {
  const { ux, uz, nx, nz, L, top, y0, holes, seed } = w, red = w.kind === 'creeper', clumps = red ? CELL.russet : CELL.ivy, hang = red ? CELL.russetHang : CELL.ivyHang, tip = red ? CELL.russetTip : CELL.ivyTip;
  const step = phone ? STEP * 1.35 : STEP, size = phone ? 1.25 : 1, full = w.full ?? 0.45 + 0.5 * part(seed, 1.7), tone = w.tone || IVY;
  // its roots, each with how wide and high it has grown
  const roots = [], n = Math.max(1, Math.round(L / 7 * full + part(seed, 2.1) * 0.8));
  for (let k = 0; k < n; k++) roots.push(L * (k + 0.2 + 0.6 * part(seed, 3.3 + k)) / n, Math.max(1.6, L / n * (0.42 + 0.4 * full)), Math.min(top - 0.25, top * (0.4 + 0.62 * full) * (0.75 + 0.4 * part(seed, 5.7 + k))));
  // how much of it there is at a place, 0 at its rim: some metres in from it
  const inside = (u, v) => {
    let best = -1;
    for (let k = 0; k < roots.length; k += 3) { const a = Math.abs(u - roots[k]) / (roots[k + 1] * (0.55 + 0.45 * Math.min(1, v / (0.35 * roots[k + 2])))), h = roots[k + 2] * Math.sqrt(Math.max(0, 1 - a * a)); if (a < 1) best = Math.max(best, h - v); }
    if (best <= -1) return -1;
    best += (wave(u * 1.7 + seed, 11.3) - 0.62) * 1.5 + (wave(v * 0.9 + u * 0.4 + seed, 7.9) - 0.5) * 0.9;
    // (here and there the wall shows through)
    if (wave(u * 0.55 + seed, 3.1) + wave(v * 0.6 + seed * 1.3, 5.2) < 0.5) best = Math.min(best, 0.12);
    return Math.min(best, 0.1 + u * 0.9 + 0.3, 0.4 + (L - u) * 0.9, top - 0.12 - v);
  };
  const free = (u, v) => { let d = 9; for (let k = 0; k < holes.length; k += 4) { const q = off(holes, k, u, v); if (q < d) d = q; } return d; };
  const put = (u, v, out, a, half, high, cell, flip, tilt, lit0, lit1, s0, s1, c) => {
    // (turned by `a` in the wall's plane, its foot leaning out of the wall by `tilt`)
    const ca = Math.cos(a), sa = Math.sin(a), ct = Math.cos(tilt), st = Math.sin(tilt), x = w.x - C.ox + ux * u + nx * out, z = w.z - C.oz + uz * u + nz * out;
    const rx = ux * ca, ry = sa, rz = uz * ca, vx = -ux * sa, vy = ca, vz = -uz * sa;
    // (its face: the wall's, turned a little its own way, and up, as leaves hold themselves)
    const e = (part(u * 3.1, v * 2.3) - 0.5) * 0.9, mx = nx + ux * e, mz = nz + uz * e, l = 1 / Math.sqrt(mx * mx + mz * mz + 0.3);
    C.quad(x - nx * high * st * 0.5, y0 + v, z - nz * high * st * 0.5, rx * half, ry * half, rz * half, (vx * ct - nx * st) * high * 0.5, vy * ct * high * 0.5, (vz * ct - nz * st) * high * 0.5, cell, flip, mx * l, 0.55 * l, mz * l, c[0], c[1], c[2], lit0, lit1, s0, s1);
  };
  const col = [0, 0, 0];
  // where a clump goes: what no way leads up to from the wall's foot (a tuft by itself over a window) is left out
  const cols = Math.ceil((L - step * 0.4) / step), rows = Math.ceil((top + 1.5) / step) + 1, much = new Float32Array(cols * rows).fill(-1), clear = new Float32Array(cols * rows), foot = new Float32Array(cols), way = [];
  for (let i = 0; i < cols; i++) {
    const u = step * (0.4 + i);
    foot[i] = Math.max(-1.5, world.heightAt(w.x + ux * u + nx * 0.3, w.z + uz * u + nz * 0.3) - y0) + 0.18;
    for (let v = foot[i], j = 0; v < top && j < rows; v += step, j++) {
      const uu = u + (part(i + seed * 91, j + 3.3) - 0.5) * step * 0.7 + (j & 1 ? step * 0.5 : 0), vv = v + (part(j + seed * 57, i + 8.1) - 0.5) * step * 0.6, m = inside(uu, vv), h = free(uu, vv), k = i * rows + j;
      if (m < 0 || h < 0.16 || uu > L - 0.1) continue;
      much[k] = m; clear[k] = h; if (j < 2) { way.push(k); clear[k] += 1000; }
    }
    if (jobs.late()) yield;
  }
  while (way.length) {
    const k = way.pop(), i = (k / rows) | 0, j = k - i * rows;
    for (let a = Math.max(0, i - 1); a <= Math.min(cols - 1, i + 1); a++) for (let b = Math.max(0, j - 1); b <= Math.min(rows - 1, j + 1); b++) { const q = a * rows + b; if (much[q] >= 0 && clear[q] < 1000) { clear[q] += 1000; way.push(q); } }
  }
  for (let i = 0; i < cols; i++) {
    const u = step * (0.4 + i);
    for (let v = foot[i], j = 0; v < top && j < rows; v += step, j++) {
      const k0 = i * rows + j; if (clear[k0] < 1000) continue;
      const r = part(i + seed * 91, j + 3.3), q = part(j + seed * 57, i + 8.1), p = part(i * 1.7 + 5, j * 2.9 + seed * 13);
      const uu = u + (r - 0.5) * step * 0.7 + (j & 1 ? step * 0.5 : 0), vv = v + (q - 0.5) * step * 0.6, m = much[k0], h = clear[k0] - 1000;
      // the shade of its own stretch, a few leaves lighter: ivy olive and dull; the creeper in broad patches turned already, wine and bronze, and still green between them, more of it low down
      const far = wave(uu * 0.8 + seed, 1.3) - 0.5, lit = 0.74 + 0.36 * p + 0.36 * far, turn = red ? wave(uu * 0.42 + seed, 9.1) + 0.7 * wave(vv * 0.36 + uu * 0.15 + seed, 4.7) + 0.3 * (p - 0.5) + 0.05 * vv - 0.24 * SUNNY : 0, wine = red ? Math.min(1, Math.max(0, (turn - 0.82) * 3.2)) : 0, bronze = red ? Math.min(1, Math.max(0, (turn - 0.6) * 4)) * (1 - wine) : 0, still = 1 - wine - bronze;
      if (red && SUNNY) { col[0] = lit * (0.62 * still + 0.98 * wine + 0.96 * bronze); col[1] = lit * (0.9 * still + 0.62 * wine + 0.84 * bronze); col[2] = lit * (0.78 * still + 0.8 * wine + 0.76 * bronze); } else if (red) { col[0] = lit * (0.96 * still + 1.4 * wine + 1.32 * bronze); col[1] = lit * (0.95 * still + 0.64 * wine + 0.96 * bronze); col[2] = lit * (0.82 * still + 0.74 * wine + 0.72 * bronze); } else { col[0] = lit * tone[0]; col[1] = lit * tone[1]; col[2] = lit * tone[2]; }
      const k = size * Math.min(1, 0.5 + h * 0.9, 0.55 + m * 0.7), deep = Math.min(1, m * 0.8), thick = 0.34 * deep * Math.max(0, wave(uu * 0.9 + seed, 2.2) + wave(vv * 0.8 + seed, 8.4) - 0.75) * Math.min(1, h);
      put(uu, vv, 0.03 + 0.05 * r * deep + thick, (q - 0.5) * 1.5, 0.46 * k, 0.92 * k, clumps[p > 0.5 ? 1 : 0], r > 0.5, 0, 0.7, 1.05, 0.006, 0.006, col);
      if (p < (phone ? 0.3 : 0.7) && h > 0.3) put(uu + (p - 0.3) * 0.3, vv - 0.06, 0.1 + 0.1 * deep * q + thick, (r - 0.5) * 0.5, 0.35 * k * (0.85 + 0.4 * q), 0.72 * k * (0.85 + 0.4 * q), hang, q > 0.5, 0.2 + 0.4 * r, 1.3, 0.8, 0.04, 0.008, col);
      // where it ends upwards: single shoots over its edge
      if (m < step * 1.3 && h > 0.45 && inside(uu, vv + step) < 0.1 && top - vv > 0.9) { let a = (r - 0.5) * 0.5; for (let o = 0; o < holes.length; o += 4) if (uu > holes[o] - 0.3 && uu < holes[o + 1] + 0.3 && holes[o + 2] - vv < 1 && holes[o + 2] - vv > 0) a = 9; if (a < 9) put(uu, vv + 0.42, 0.02, a, 0.45, 0.9, tip, p > 0.5, 0, 0.95, 1.15, 0.004, 0.012, col); }
    }
    if (jobs.late()) yield;
  }
}

export function createCreeper(scene, world, { phone = false, send = null, road = null, keep = null } = {}) {
  if (!CREEPER) return null;
  const group = still(new THREE.Group()), known = new Map(), NEAR = phone ? 90 : 190, DROP = NEAR + 70;
  group.name = 'creeper'; scene.add(group);
  let cards = leafCards(phone, send), lx = 1e9, lz = 1e9, fresh = false, laid = 0;
  const say = (key, walls) => { if (known.has(key) || !walls.length) return; let x = 0, z = 0; for (const w of walls) { x += (w.x + w.ux * w.L / 2) / walls.length; z += (w.z + w.uz * w.L / 2) / walls.length; } known.set(key, { x, z, walls, mesh: null, state: 0 }); fresh = true; };
  // a wall given by its middle and its way out
  function along(q) {
    const l = Math.sqrt(q.nx * q.nx + q.nz * q.nz) || 1, nx = q.nx / l, nz = q.nz / l, ux = nz, uz = -nx, L = q.width;
    return { x: q.x - ux * L / 2, z: q.z - uz * L / 2, ux, uz, nx, nz, L, top: q.height, y0: q.y ?? world.heightAt(q.x + nx * 0.3, q.z + nz * 0.3), holes: q.holes || [], seed: q.seed ?? part(q.x, q.z), kind: q.kind || 'ivy', full: q.full };
  }
  if (WALLS.grown) { WALLS.grown = say; for (const [k, w] of WALLS.wait) say(k, w); WALLS.wait.length = 0; }
  // whether a wall is seen from a street: one in front of it within 45 m and nothing between (a courtyard nobody drives into has none)
  function seen(w) {
    const x = w.x + w.ux * w.L / 2 + w.nx, z = w.z + w.uz * w.L / 2 + w.nz, r = road(x, z, 45);
    if (!r || r.w < 4) return false;
    const dx = r.x - x, dz = r.z - z, d = Math.sqrt(dx * dx + dz * dz) || 1;
    if ((dx * w.nx + dz * w.nz) / d < 0.25) return false;
    for (let t = 1.5; t < d; t += 1.5) if (world.sdfAt(x + dx * t / d, z + dz * t / d) < 0.2) return false;
    return true;
  }
  function build(e) {
    e.state = 1;
    jobs.add(function* () {
      cards ||= leafCards(phone, send);
      while (!cards.mat && cards.ok) yield 'wait';
      if (!cards.ok || e.state !== 1) return;
      if (road && e.walls[0].house) { const l = []; for (const w of e.walls) { if (seen(w)) l.push(w); yield; } if (!l.length) { e.state = e.state === 1 ? 2 : 0; return; } e.walls = l; }
      const C = new Cards(e.x, e.z);
      for (const w of e.walls) { yield* grow(world, w, C, phone); yield; }
      if (e.state !== 1 || !C.n) { e.state = e.state === 1 ? 2 : 0; return; }
      const m = new THREE.Mesh(cardOnly(C.geometry()), cards.mat);
      m.position.set(e.x, 0, e.z); m.name = 'creeper on a wall'; m.receiveShadow = true; m.userData.within = NEAR + 20;
      haze.inAside(m, false);
      group.add(m); e.mesh = m; e.state = 2; laid += C.n;
    }, 'creeper');
  }
  return {
    group,
    add(list) { for (const q of list) say(`${q.x.toFixed(1)}_${q.z.toFixed(1)}`, [along(q)]); },
    update(car) {
      if (!car || (!fresh && Math.abs(car.x - lx) + Math.abs(car.z - lz) < 12)) return;
      lx = car.x; lz = car.z; fresh = false;
      const held = keep?.();                                        // (while lapping what has grown stays)
      for (const [k, e] of known) {
        const dx = e.x - lx, dz = e.z - lz, d = dx * dx + dz * dz;
        if (d < NEAR * NEAR) { if (e.state === 0) build(e); } else if (d > DROP * DROP && e.state && !held) {
          if (e.mesh) { group.remove(e.mesh); e.mesh.geometry.dispose(); e.mesh = null; }
          e.state = 0; if (e.walls[0].house) { known.delete(k); WALLS.asked.delete(k); }
        }
      }
    },
    info: () => ({ known: known.size, shown: group.children.length, quads: laid }),
    grow, say, known,
  };
}
