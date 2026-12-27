// Kadriorg palace, its gatehouses and forecourt from Blender (tools/tln/blender/kadriorg.py: measured from the Land Board's low
// laser flights and slanted air photos), in place of kadripalace.js's painted ones on a page with TLN_PREVIEW (live since 24 Dec 2026). Here: the
// ground under the forecourt, what a car meets, and the models set down. The numbers are the recipe's own (kadriplan.json).
// - The map's ground is a 2 m grid, so it smeared the forecourt's 2.2 m walls into banks that stood up through its terraces. As the
//   map square comes, its points under the terraces are taken down below them (`lower`); the terraces, stairs (as ramps) and the
//   garden walk behind the balustrade are laid over that for the wheels (`world.addBump`, noKerb: they are walls, not kerbs).
// - The garden landing is a slab (`world.addSlab`), so what the garden lays on its ground stays on the ground.
// - Balusters are copies, a turned one near and two crossed boards beyond, a piece a side of the place.
import * as THREE from 'three';
import { TLN_PREVIEW } from '../../city.js';
import PLAN from './kadriplan.json';
import { still, haze } from '../../still.js';
import { leafyPlants } from '../streetkit.js';
import { bakedCopies, bakedMesh, bakedModels } from './bake.js';
import { L, O, YAW, frameOf } from './kadrimesh.js';
import { isFlat, ringPoints } from '../rings.js';

const Y0 = 10, { n: N, s: S } = PLAN.court, HB = PLAN.hb, LAND = { a0: -0.15, a1: 3.45, b: 8.75, y: 14.28, edge: 4.95, hw: 5.0 };

// the height of the way along a wall at |b|, and how far the wall bows back there (as in the recipe)
const way = (C, b) => {
  const [i0, i1] = C.si, [o0, o1] = C.so, u = C.up, f = C.floor;
  return b <= i0 || b >= o1 ? u : b < i1 ? u + (f - u) * (b - i0) / (i1 - i0) : b > o0 ? f + (u - f) * (b - o0) / (o1 - o0) : f;
};
const niche = (C, b) => {
  const d = Math.abs(b - C.nc), w = C.nw, h = C.nd;
  if (d >= w) return 0;
  const R = (w * w + h * h) / (2 * h);
  return Math.sqrt(R * R - d * d) - (R - h);
};

export function kadriGround(world) {
  const { n, res, scale, offset } = world.meta.height, span = (n - 1) * res;
  let sq = null;
  // the map's points: a grass bank up to the outer wall, below the terraces between the walls, level with the walk behind them
  const lower = (a, b, y) => {
    const C = b < 0 ? N : S, m = Math.abs(b);
    if (a < C.a0 - 0.3 || a > C.ai + 8 || m < HB - 0.4 || m > C.end + 0.8) return y;
    if (a < C.ao - 0.1) return C.g + (C.floor - 0.25 - C.g) * Math.max(0, Math.min(1, (a - C.a0) / (C.ao - 0.6 - C.a0)));
    return Math.min(y, a < C.ai + niche(C, m) + 2.6 ? C.floor - 0.2 : C.up - 0.06);
  };
  const [cx, cz] = L(-18, 0), R = 62;
  world.onSectorLoad((s) => {
    if (!s.H || s.x0 > cx + R || s.x0 + span < cx - R || s.z0 > cz + R || s.z0 + span < cz - R) return;
    if (cx >= s.x0 && cx < s.x0 + span && cz >= s.z0 && cz < s.z0 + span) sq = s;
    const c0 = Math.max(0, Math.floor((cx - R - s.x0) / res)), c1 = Math.min(n - 1, Math.ceil((cx + R - s.x0) / res));
    for (let r = Math.max(0, Math.floor((cz - R - s.z0) / res)); r <= Math.min(n - 1, Math.ceil((cz + R - s.z0) / res)); r++) for (let c = c0; c <= c1; c++) {
      const [a, b] = frameOf(s.x0 + c * res, s.z0 + r * res), k = r * n + c, y = s.H[k] * scale + offset, t = lower(a, b, y);
      if (t !== y) s.H[k] = Math.round((t - offset) / scale);
    }
  });
  const base = (x, z) => {
    let fx = (x - sq.x0) / res, fz = (z - sq.z0) / res;
    const c = Math.max(0, Math.min(n - 2, Math.floor(fx))), r = Math.max(0, Math.min(n - 2, Math.floor(fz))), H = sq.H, i = r * n + c;
    fx -= c; fz -= r;
    return ((H[i] * (1 - fx) + H[i + 1] * fx) * (1 - fz) + (H[i + n] * (1 - fx) + H[i + n + 1] * fx) * fz) * scale + offset;
  };
  const at = (x, z) => {
    const dx = x - O[0], dz = z - O[1], a = dx * 0.9505 + dz * 0.3107, b = dz * 0.9505 - dx * 0.3107, C = b < 0 ? N : S, m = Math.abs(b);
    if (m < HB || m > C.end || a < C.a0 || a > C.ai + PLAN.back || !sq || !sq.H) return 0;
    if (a < C.ao) return m > C.mid[0] && m < C.mid[1] ? Math.max(0, C.g + (C.floor - C.g) * Math.min(1, (a - C.a0) / (C.ao - 1.2 - C.a0)) - base(x, z)) : 0;
    return (a < C.ai + niche(C, m) ? way(C, m) : C.up) - base(x, z);
  };
  world.addBump({ x0: cx - R, z0: cz - R, x1: cx + R, z1: cz + R, noKerb: true, at });
  const [lx, lz] = L(3, 0);
  world.addSlab({ x0: lx - 11, x1: lx + 11, z0: lz - 11, z1: lz + 11, at(x, z) {
    const [a, b] = frameOf(x, z), m = Math.abs(b);
    if (a < LAND.a0 || a > 7 || m > LAND.b) return -Infinity;
    if (a <= LAND.a1) return LAND.y;
    const d = Math.max(a - LAND.edge, m - LAND.hw, -0.17);
    return d > 1.9 ? -Infinity : LAND.y - 0.435 * (d + 0.17);
  } });
}

// what the map has there and this draws itself: its walls along the forecourt, its benches, bins and lamps, and the forecourt laid
// in stone, which is fine gravel (street photos of 2020 to 2024): gravel paths in its place
const inFront = (p, a0, a1) => { const [a, b] = frameOf(p[0], p[1]); return a > a0 && a < a1 && Math.abs(b) < 62; };
export const kadriWallHide = (p) => TLN_PREVIEW && inFront(p, -24, -15);
export function kadriClear(data) {
  const out = new Set();
  if (TLN_PREVIEW) for (const [key, l] of Object.entries(data.sectors)) for (let k = 0; k < l.length; k += data.stride) if ((l[k] === 0 || l[k] === 3 || l[k] === 4) && inFront([l[k + 1], l[k + 2]], -40, 1)) out.add(`${key}:${k / data.stride}`);
  return out;
}
export function kadriVectors(v) {
  if (!TLN_PREVIEW) return;
  const [x, z] = L(-25.9, -64.7), i = v.areas.findIndex((q) => q.t === 2 && Math.hypot((isFlat(q.outer) ? q.outer[0] : q.outer[0][0]) - x, (isFlat(q.outer) ? q.outer[1] : q.outer[0][1]) - z) < 3);
  if (i < 0) return;
  v.areas[i] = { ...v.areas[i], outer: ringPoints(v.areas[i].outer).filter((p, k) => k > 0 && frameOf(p[0], p[1])[0] > -25.8) };
  const way = (w, ...pts) => v.roads.push({ name: '', type: 'Rada', w, s: 2, pts: pts.map(([a, b]) => L(a, b)) });
  way(11.8, [-31.4, -64.6], [-31.4, 0], [-31.4, 64.8]); way(4.4, [-60, 0], [-37, 0]);
  for (const sg of [-1, 1]) way(4.4, [-55.6, sg * 1.5], [-47.5, sg * 13.2], [-38.5, sg * 23]);
}

export function kadriSolids(world) {
  const list = [], free = [];
  const box = (a0, a1, b0, b1, to = list) => { const [x, z] = L((a0 + a1) / 2, (b0 + b1) / 2); to.push({ x, z, yaw: YAW, hx: Math.abs(a1 - a0) / 2, hz: Math.abs(b1 - b0) / 2 }); };
  box(-24, 1, -26, 26, free);
  for (const sg of [-1, 1]) box(-24, -15, sg * 18, sg * 61, free);                          // (the map's own walls along the forecourt: `kadriWallHide`)
  for (const sg of [-1, 1]) {
    const C = sg < 0 ? N : S, B = (q) => sg * q;
    box(-15.2, -7.6, B(18.35), B(23.65)); box(-7.6, -1.55, B(17.9), B(23.65)); box(-11.7, -6.45, B(23.6), B(26.1));                // the wings, their door steps
    box(-2.3, -1.9, B(12.5), B(18)); box(-7.6, -2.3, B(17.5), B(18));                                                    // the hall's links, by their outer walls: one drives through them (halls/kadriorg.json)
    box(0, 3.45, B(8.35), B(8.75)); box(3.05, 3.45, B(5.3), B(8.75));                                                    // the landing's balustrades
    box(C.ao - 0.21, C.ao + 0.21, B(HB), B(C.mid[0])); box(C.ao - 0.21, C.ao + 0.21, B(C.mid[1]), B(C.end));             // the outer wall, the steps through it
    for (const q of [C.mid[0] - 0.24, C.mid[1] + 0.24]) box(C.a0 - 0.75, C.ao, B(q - 0.2), B(q + 0.2));
    box(-25.5, -21.6, B(HB), B(HB + 0.42));
    box(C.ai, C.ai + 0.45, B(C.b0), B(C.nc - C.nw)); box(C.ai, C.ai + 0.45, B(C.nc + C.nw), B(C.b1));                    // the wall with the balustrade, bowed at its niche
    for (let i = 0; i < 6; i++) {
      const q0 = C.nc - C.nw + i * C.nw / 3, q1 = q0 + C.nw / 3, a0 = C.ai + niche(C, q0) + 0.22, a1 = C.ai + niche(C, q1) + 0.22, [x0, z0] = L(a0, B(q0)), [x1, z1] = L(a1, B(q1));
      list.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(z0 - z1, x1 - x0), hx: Math.hypot(x1 - x0, z1 - z0) / 2 + 0.05, hz: 0.22 });
    }
    for (const [a0, a1, b0, b1] of PLAN.gates[sg < 0 ? 'n' : 's']) { box(a0, a1, B(b0), B(b1)); box(a0 - 1.5, a1 + 1.5, B(b0 - 1.5), B(b1 + 1), free); }
    if (sg < 0) box(-29.2, -21.3, -64.6, -64.2); else box(-30, -22.9, 64.3, 64.7);
    box(-37.9, -35.3, B(64.2), B(64.8));
  }
  const T = PLAN.things;
  for (const [a, b] of T.bench) box(a - 0.35, a + 0.3, b - 0.95, b + 0.95);
  for (const [a, b] of T.lamp) box(a - 0.2, a + 0.2, b - 0.2, b + 0.2);
  world.addFree(free);
  world.addSolids(list);
}

const WITHIN = { palace_fine: 110, gate_fine: 90 };
export function* kadriBuild(scene, world, { shadows = true, touch = false } = {}) {
  const M = yield* bakedModels('kadriorg');
  if (!M) return null;
  const group = still(new THREE.Group()), near = touch ? 40 : 85;
  scene.add(group);
  const put = (m, aside = true) => { group.add(m); if (!aside) haze.inAside(m, false); };
  for (const id of ['palace', 'roofs', 'palace_fine', 'courtn', 'courts', 'gaten', 'gates', 'gate_fine']) for (const { part, geo } of M[id]) {
    const small = WITHIN[id] || (part === 'metal' ? 170 : 0);
    put(bakedMesh(part, geo, { x: O[0], y: Y0, z: O[1], yaw: YAW, shadows: shadows && !small, within: small && touch ? small / 2 : small, name: `kadriorg ${id}` }), !small);
    yield;
  }
  for (const [side, runs] of Object.entries(PLAN.runs)) {
    const list = [];
    for (const [a0, b0, y0, a1, b1, y1, n, h] of runs) for (let i = 0; i < n; i++) {
      const t = (i + 0.5) / n, [x, z] = L(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t);
      list.push([x, y0 + (y1 - y0) * t + 0.15, z, YAW, null, (h - 0.33) / 0.8]);
    }
    for (const m of bakedCopies(M.baluster, list, { within: near, name: `kadriorg balusters ${side}` })) put(m, false);
    for (const m of bakedCopies(M.baluster_far, list, { beyond: near, name: `kadriorg balusters ${side} far` })) put(m);
    yield;
  }
  const leafy = leafyPlants(group, shadows), T = PLAN.things;
  for (const [id, list] of Object.entries(T)) {
    const at = list.map(([a, b]) => { const [x, z] = L(a, b); return [x, world.floorAt(x, z, 14), z, YAW]; });
    for (const m of bakedCopies(M[id], at, { shadows, within: touch ? 90 : 190, name: `kadriorg ${id}` })) put(m, false);
    if (id === 'stem') at.forEach(([x, y, z], i) => { leafy.bush(x, y + 1.75, z, 1.7, 1.5, i * 1.7, [0.92, 1.04, 0.72]); leafy.bush(x, y + 2.2, z, 1.3, 1.3, i * 2.3 + 1, [0.98, 1.08, 0.76]); });
    if (id === 'tub') at.forEach(([x, y, z], i) => { if (list[i][2]) leafy.thuja(x, y + 0.6, z, 1.6, 0.36, i); else { leafy.bush(x, y + 0.95, z, 0.85, 0.85, i, [0.62, 0.86, 0.6]); leafy.bush(x, y + 0.55, z, 0.4, 0.5, i + 1, [0.62, 0.86, 0.6]); } });
    yield;
  }
  leafy.finish();
  return group;
}
