// The Delta centre of the University of Tartu (Narva mnt 18) across the Emajõgi from the end of Lai, beside Vabadussild, open to drive
// through (Martin, 26 Dec 2026: "tartu delta keskus. open up all the entrances to the inside of it so you can drive through it"): in at
// Narva mnt, down the hall under the long skylight to the foyer by the river, through the south wing's hall and out under it, or across
// into the courtyard and through the office block. Its shapes and its light are Blender's (tools/tartu/blender/delta.py), and the
// numbers here are that recipe's own (tartu/deltaplan.json), in the house's frame: u along the forecourt, v along the river.
// - The floors are slabs with a ramp out of every door, so there is a roof to land on over them too; the walls are ledges, over the
//   doors with a foot, so a car passes under them; the columns, tables and seats that a car meets are piers.
// - A ceiling over all of it keeps the chase camera inside (driveCam in main.js), under the south wing as well.
// - From afar its ground floor is one sheet in the halls' warm tones; near it is clear glass with the lit halls behind it. The screen before the
//   fronts, thousands of thin bars, is drawn near only.
import * as THREE from 'three';
import PLAN from './tartu/deltaplan.json';
import { setHouseColours } from './streetkit.js';
import { still, haze } from '../still.js';
import { jobs } from '../jobs.js';
import { askBake, bakedMesh, bakedModels } from './tln/bake.js';
import { askHallLight, hallLight } from './halllight.js';
import { SURFACE, surfaceArea } from './data.js';

const { o: O, yaw: YAW, floor: FLOOR } = PLAN, C = Math.cos(YAW), S = Math.sin(YAW);
const X = (u, v) => O[0] + u * C + v * S, Z = (u, v) => O[1] - u * S + v * C;
const CENTRE = [1575, 2260];
const inside = (p, u, v) => {
  let c = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const a = p[i], b = p[j];
    if ((a[1] > v) !== (b[1] > v) && u < ((b[0] - a[0]) * (v - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
};
const FLOORS = [PLAN.main, PLAN.pavilion, PLAN.office];
// (its floors are hard ground, whatever the map has there)
for (const p of FLOORS) surfaceArea(p.map(([u, v]) => [X(u, v), Z(u, v)]), SURFACE.PAVED);

export function deltaWalls(walls) {
  setHouseColours(walls, '3_4', 1120, 1760, [
    // the survey lists the wings six times over; each entry claims the triangles nearest to it, so all six are
    // hidden (with only one, the map's block showed through and flickered against the hand-built one: Martin, 20 Nov)
    ...[[1572.1, 2262.8], [1543.5, 2250.9], [1557.5, 2270.7], [1578.4, 2225.2], [1567.2, 2276.6], [1605.1, 2202.6]]
      .map(([x, z]) => ({ base: -189, x, z, wall: 0x464b5c, hide: true, reach: 95 })),
    { base: 34, x: 1600.1, z: 2255.4, wall: 0x464b5c, hide: true, reach: 40 },
  ]);
}

// the ground floor, and the ramp out of each door down to the ground before it
function floorY(u, v) {
  for (const d of PLAN.doors) {
    const a = u - d.a[0], b = v - d.a[1], s = a * d.d[0] + b * d.d[1], t = a * d.n[0] + b * d.n[1];
    if (s > 0 && s < d.w && t > -0.1 && t < d.far) return FLOOR + (d.g - FLOOR) * Math.max(0, t / d.far);
  }
  for (const p of FLOORS) if (inside(p, u, v)) return FLOOR;
  return -Infinity;
}
function roofY(u, v) {
  for (const r of PLAN.roofs) if (inside(r.p, u, v)) return r.sunk && v > r.sunk[0] ? r.sunk[1] : r.y;
  return -Infinity;
}

export function createDelta(scene, world, { shadows = true, touch = !shadows } = {}) {
  // ---- what a car meets
  const all = [...PLAN.roofs[0].p, ...PLAN.roofs[1].p], x = all.map(([u, v]) => X(u, v)), z = all.map(([u, v]) => Z(u, v));
  const box = { x0: Math.min(...x) - 5, x1: Math.max(...x) + 5, z0: Math.min(...z) - 5, z1: Math.max(...z) + 5 };
  const over = (f) => (px, pz) => { const a = px - O[0], b = pz - O[1]; return f(a * C - b * S, a * S + b * C); };
  world.addSlab({ ...box, at: over(floorY) });
  world.addSlab({ ...box, at: over(roofY) });
  const low = over((u, v) => (inside(PLAN.main, u, v) || inside(PLAN.pavilion, u, v) || inside(PLAN.under, u, v) ? PLAN.ceil : inside(PLAN.office, u, v) ? PLAN.eceil : Infinity));
  world.addCeiling({ ...box, close: 0.1, indoor: true, at: (px, pz, y) => (y < PLAN.ceil ? low(px, pz) : Infinity) });
  // the map had the house as solid down to the ground, the two bridges between the wings and the office block with it
  const free = (u, v, hx, hz, turn = 0) => ({ x: X(u, v), z: Z(u, v), yaw: YAW + turn, hx, hz });
  world.addFree([free(59, 16, 64, 20), free(17, 79, 21, 50), free(56.5, 64.5, 44, 13, -2.2577), { x: 1605.6, z: 2230.8, yaw: YAW, hx: 8, hz: 3 }, { x: 1586.8, z: 2294, yaw: -1.2258, hx: 9, hz: 3 }]);
  world.dropRoofs([{ base: -189, ...box }, { base: 34, ...box }]);
  world.addLedges(PLAN.walls.map(([u0, v0, u1, v1, top, foot]) => {
    const l = Math.hypot(u1 - u0, v1 - v0), nu = (v1 - v0) / l, nv = -(u1 - u0) / l, nx = nu * C + nv * S, nz = -nu * S + nv * C;       // (n: out of the wall, to the car)
    return { x: X((u0 + u1) / 2, (v0 + v1) / 2) - nx * 0.1, z: Z((u0 + u1) / 2, (v0 + v1) / 2) - nz * 0.1, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: 0.1, top, low: foot };
  }));
  // no tree or bush of the map's stands in the halls, nor within 5 m of a door
  const open = PLAN.doors.map((d) => [X(d.a[0] + d.d[0] * d.w / 2, d.a[1] + d.d[1] * d.w / 2), Z(d.a[0] + d.d[0] * d.w / 2, d.a[1] + d.d[1] * d.w / 2)]);
  world.addClearing({ ...box, test: (px, pz) => over((u, v) => (floorY(u, v) > -Infinity || inside(PLAN.under, u, v) ? 1 : 0))(px, pz) === 1 || open.some(([a, b]) => Math.hypot(px - a, pz - b) < 5), bushes: true });
  world.addPiers(PLAN.posts.map(([u, v, hu, hv, top, a, b]) => [X(u, v), Z(u, v), a * C + b * S, -a * S + b * C, hv, top, hu]));     // (a, b: its long way)

  // ---- what is seen of it
  // (the clear glass, the dark one that stands for it from afar and the halls behind them come and go together: one ball for all three)
  let shell = false, halls = false;
  const group = still(new THREE.Group()), NEAR = touch ? 25 : 60, BALL = new THREE.Sphere(new THREE.Vector3(48, 8, 55), 98), dark = [];
  const LOOK = { shell: { shadows }, net: { within: touch ? 45 : 110 }, gold: { within: touch ? 120 : 380 }, sun: { within: touch ? 90 : 300 }, far: { ball: 1 }, near: { within: NEAR, ball: 1 }, in: { within: NEAR, ball: 1 } };
  scene.add(group);
  function* put(file) {
    const M = yield* bakedModels(file);
    if (!M) return;
    const light = M.in ? yield* hallLight(file, PLAN.light, touch) : null;
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      const kind = id.split('_')[0], { ball, ...o } = LOOK[kind];
      if (ball) geo.boundingSphere = BALL.clone();
      const m = bakedMesh(part, geo, { x: O[0], z: O[1], yaw: YAW, name: `delta ${id}`, mat: light && geo.attributes.uv1 ? light.mat(part) : null, ...o });
      if (kind !== 'shell' && kind !== 'far') haze.inAside(m, false);
      if (kind === 'far') dark.push(m);
      group.add(m);
      yield;
    }
    if (M.in) for (const m of dark) m.userData.beyond = NEAR;      // (the dark glass gives way to the halls once they are there)
  }
  const CORNERS = [[0, 0], [118, 1], [10, 124], [0, 125], [48, 87], [87, 41]].map(([u, v]) => [X(u, v), Z(u, v)]);
  return {
    info: () => ({ shell, halls, n: group.children.length }),
    update(car) {
      if ((shell && halls) || !car) return;
      const dx = car.x - CENTRE[0], dz = car.z - CENTRE[1], d = dx * dx + dz * dz;
      if (d > 700 * 700) return;
      // (the flags first: the queue may start the job some frames later, and every frame until then asks again)
      if (!shell && CORNERS.every(([a, b]) => world.ready(a, b))) { shell = true; askBake('tartu/bake/delta'); jobs.add(function* () { yield* put('tartu/bake/delta'); }, 'delta'); }
      if (shell && !halls && d < (touch ? 230 * 230 : 330 * 330)) { halls = true; askBake('tartu/bake/deltain'); askHallLight('tartu/bake/deltain', touch); jobs.add(function* () { yield* put('tartu/bake/deltain'); }, 'delta inside'); }
    },
  };
}
