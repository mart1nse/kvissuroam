// The song festival grounds from Blender (tools/tln/blender/laulu.py: measured from the Land Board's low laser flights), in place
// of lauluvaljak.js's own drawing on a page with TLN_PREVIEW (live since 24 Dec 2026); that one stands there only if the file does not come. Here:
// the models set down, what a car drives on and what it meets. The numbers are the recipe's own (lauluplan.json), in the arch's
// frame: d along its mouth to the south, w away from the field.
// - The singers' stand is a slab a car climbs, a ramp a quarter of a step under its rows' noses; the four ways in through it are
//   left out of it, on the ground.
// - The shell is a slab too, a roof to come down on. The glass behind it and the wall behind the last row stand under that roof, so
//   they are walls with a top of their own (`world.addLedges`); all else is `world.addSolids`.
import * as THREE from 'three';
import { TLN_PREVIEW } from '../../city.js';
import PLAN from './lauluplan.json';
import { still, haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';

const { o: O, d: D, w: W, rc: RC, r0: R0, step: STEP, rowy: ROWY, co: CO, wall: WALL } = PLAN, Y0 = 10;
const YAW = Math.atan2(-D[1], D[0]);
const at = (d, w) => [O[0] + D[0] * d + W[0] * w, O[1] + D[1] * d + W[1] * w];
const along = (T, d) => {
  const A = PLAN.ad, m = Math.min(37.9, Math.abs(d));
  let i = 1;
  while (A[i] < m) i++;
  return T[i - 1] + ((T[i] - T[i - 1]) * (m - A[i - 1])) / (A[i] - A[i - 1]);
};
// the metal's height over (d, w): the polynomial of the laser's points, level past where they end by the rim and the eave
function shellY(d, w) {
  const lip = along(PLAN.lip, d), back = along(PLAN.back, d);
  if (w < lip || w > back) return -Infinity;
  const a = (d / 40) ** 2, b = Math.min(back - 2.6, Math.max(lip + 2, w)) / 20;
  let y = 0, p = 1;
  for (let i = 0; i < 25; i += 5, p *= a) y += p * (CO[i] + b * (CO[i + 1] + b * (CO[i + 2] + b * (CO[i + 3] + b * CO[i + 4]))));
  return y;
}
const beside = (L, d, w, s) => {
  const dx = L[1][0] - L[0][0], dw = L[1][1] - L[0][1];
  return (((w - L[0][1]) * dx - (d - L[0][0]) * dw) / Math.hypot(dx, dw)) * s;
};
// the stand's height at (d, w) for a wheel, -Infinity off it
function standY(d, w) {
  const v = w - RC, r = Math.hypot(d, v);
  if (r < R0 - 0.55 || r > R0 + STEP * (ROWY.length + 1) || Math.abs(d) > 49) return -Infinity;
  if (beside(PLAN.wings[0], d, w, 1) < PLAN.half || beside(PLAN.wings[1], d, w, -1) < PLAN.half) return -Infinity;
  if (Math.abs(d) < 37.5 ? w > along(PLAN.back, d) - WALL + 0.4 : w > -2.6) return -Infinity;
  for (let i = 0; i < 4; i++) {
    const t = PLAN.ways[i][0], c = Math.cos(t), s = Math.sin(t);
    if (Math.abs(d * c - v * s) < PLAN.way[0] + 0.12 && d * s + v * c < PLAN.ways[i][1]) return -Infinity;
  }
  const k = Math.max(0, (r - R0) / STEP + 0.75), i = Math.floor(k), n = ROWY.length;
  const a = i === 0 ? ROWY[0] - 0.4 : ROWY[Math.min(n, i) - 1];
  return a + (ROWY[Math.min(n - 1, i)] - a) * (k - i);
}

// the map has a low wall across the way through under each wing, where the road goes: left out of the picture, and freed for the cars
const THROUGH = PLAN.wings.map(([a, b]) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = 33.7 / l; return at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); });
export const lauluWallHide = (p) => TLN_PREVIEW && THROUGH.some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 10);

export function createLauluBlend(scene, world, { shadows = true, touch = !shadows, lines, plain }) {
  const box = (d0, d1, w0, w1) => {
    const c = [at(d0, w0), at(d1, w0), at(d0, w1), at(d1, w1)];
    return { x0: Math.min(...c.map((q) => q[0])), x1: Math.max(...c.map((q) => q[0])), z0: Math.min(...c.map((q) => q[1])), z1: Math.max(...c.map((q) => q[1])) };
  };
  const slab = (b, f) => world.addSlab({ ...b, at(x, z) { const dx = x - O[0], dz = z - O[1]; return f(dx * D[0] + dz * D[1], dx * W[0] + dz * W[1]); } });
  slab(box(-38, 38, -15, 21.3), shellY);
  slab(box(-49, 49, -34, 18), standY);
  // what the map has there is hidden (lauluvaljakWalls) and its ground freed
  const [fx, fz] = at(0, 3.5);
  world.addFree([{ x: fx, z: fz, yaw: YAW, hx: 48.5, hz: 19.5 }, ...THROUGH.map(([x, z]) => ({ x, z, yaw: YAW, hx: 5, hz: 5 }))]);
  world.dropRoofs?.([{ base: 1068, x0: -2290, z0: 2010, x1: -2170, z1: 2140 }]);

  let built = false, group = null, old = null;
  function* build() {
    const M = yield* bakedModels('laulu');
    if (!M) { old = plain(); return; }
    group = still(new THREE.Group());
    scene.add(group);
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      const fine = id.endsWith('_fine'), m = bakedMesh(part, geo, { x: O[0], y: Y0, z: O[1], yaw: YAW, shadows: shadows && !fine, within: fine ? (touch ? 45 : 130) : 0, name: `laulu ${id}` });
      if (fine) haze.inAside(m, false);
      group.add(m);
      yield;
    }
    group.add(lines((x, z) => world.heightAt(x, z), Array.from({ length: 41 }, (_, i) => { const t = 0.46 * (i / 20 - 1); return at(98.1 * Math.sin(t), RC + 98.1 * Math.cos(t)); })));
    yield;
    const solids = [], ledges = [];
    for (const [d, w, hx, hz, a, top, one] of PLAN.boxes) {
      const [x, z] = at(d, w), c = Math.cos(a), s = Math.sin(a), yaw = Math.atan2(-(D[1] * c + W[1] * s), D[0] * c + W[0] * s);
      if (one) ledges.push({ x, z, yaw, hx, hz, top }); else solids.push({ x, z, yaw, hx, hz, tall: top - world.heightAt(x, z) });
    }
    world.addLedges(ledges);
    for (let i = 0; i < solids.length; i += 12) { yield; world.addSolids(solids.slice(i, i + 12)); }
  }
  const MID = at(0, 0), CORNERS = [at(-46, 20), at(46, 20), at(-62, -44), at(64, -44)];
  return {
    info: () => ({ built, there: !!group }),
    update(car) {
      if (old) { old.update(car); return; }
      if (built || !car) return;
      const far = Math.hypot(car.x - MID[0], car.z - MID[1]);
      if (far < 600) askBake('laulu');
      if (far > 450 || !world.ready(...MID) || CORNERS.some((c) => !world.ready(...c))) return;
      built = true;
      jobs.add(build, 'lauluvaljak');
    },
  };
}
