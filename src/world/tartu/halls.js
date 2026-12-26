// Tartu's shopping centres and halls that a car drives into (Martin, 26 Dec 2026: "make it possible to drive into kaubamaja, kvartal, tasku,
// ahhaa keskus, aura center and lõunakeskus in tartu"), the Delta's own way (delta.js) for any house: its shapes and its light are Blender's
// (tools/tartu/blender/halls.py and a recipe a house), and what a car meets of it is that recipe's own numbers (<name>plan.json), in the
// house's frame: u along its front, v across.
// - Its floors are slabs, sloped where the way goes from one level to another, with a ramp out of every door, so there is a roof to land on over
//   them too; its walls are ledges, over the doors with a foot, so a car passes under them; columns, tables, trees and stands are piers.
// - A ceiling over each hall keeps the chase camera inside (driveCam in main.js).
// - The survey's house is left out inside its outline alone (hollow.js): what else shares it is drawn as it was.
// - From afar its ground floor is one lit sheet in the halls' warm tones; near it is clear glass with the halls behind it. The halls come as the
//   car comes near, never while a lap or a race runs, and a phone lets them go once it has driven off.
import * as THREE from 'three';
import { still, haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { askBake, bakedMesh, bakedModels } from '../tln/bake.js';
import { SURFACE, surfaceArea } from '../data.js';
import { hollow, within } from './hollow.js';

const frame = (PLAN) => {
  const O = PLAN.o, C = Math.cos(PLAN.yaw), S = Math.sin(PLAN.yaw);
  return { O, C, S, X: (u, v) => O[0] + u * C + v * S, Z: (u, v) => O[1] - u * S + v * C, over: (f) => (px, pz, y) => { const a = px - O[0], b = pz - O[1]; return f(a * C - b * S, a * S + b * C, y); } };
};
// (an outline with the box round it, asked first)
const shape = (p) => { const u = p.map((q) => q[0]), v = p.map((q) => q[1]); return { p, a: Math.min(...u), b: Math.max(...u), c: Math.min(...v), d: Math.max(...v) }; };
const inside = (s, u, v) => u > s.a && u < s.b && v > s.c && v < s.d && within(s.p, u, v);

// said as the page starts, before a map square is built: houses [[square, base (cm)] ...] of the survey that it stands in for, `also` further outlines
// [[x, z] ...] of theirs that go with it (a canopy, a wall of the old model)
export function hallHouse(PLAN, houses, also = []) {
  const { X, Z } = frame(PLAN), P = PLAN.hide.map(([u, v]) => [X(u, v), Z(u, v)]);
  PLAN.gone = { houses, outlines: [P, ...also] };
  for (const key of new Set(houses.map((h) => h[0]))) for (const p of PLAN.gone.outlines) hollow(key, houses.filter((h) => h[0] === key).map((h) => h[1]), p);
  for (const f of PLAN.floors) surfaceArea(f.p.map(([u, v]) => [X(u, v), Z(u, v)]), SURFACE.PAVED);      // (its floors are hard ground, whatever the map has there)
}

const LOOK = (shadows, touch) => {
  const near = { within: touch ? 25 : 60, ball: 1 };
  return { shell: { shadows }, fine: { within: touch ? 60 : 160 }, sun: { within: touch ? 90 : 300 }, far: { ball: 1 }, near, in: near };
};

export function createHall(scene, world, PLAN, { shadows = true, touch = !shadows, busy = () => false } = {}) {
  const { O, S, C, X, Z, over } = frame(PLAN), name = PLAN.name, FILE = `tartu/bake/${name}`;
  // ---- what a car meets
  const floors = PLAN.floors.map((f) => ({ ...shape(f.p), y: f.y })), roofs = PLAN.roofs.map((r) => ({ ...shape(r.p), y: r.y })), ceils = PLAN.ceils.map((c) => ({ ...shape(c.p), y: c.y }));
  const doors = PLAN.doors, top = Math.max(...ceils.map((c) => c.y));
  const floorY = (u, v) => {
    for (let i = 0; i < doors.length; i++) {
      const d = doors[i], a = u - d.a[0], b = v - d.a[1], s = a * d.d[0] + b * d.d[1], t = a * d.n[0] + b * d.n[1];
      if (s > 0 && s < d.w && t > -0.1 && t < d.far) return d.y + (d.g - d.y) * Math.max(0, t / d.far);
    }
    for (let i = 0; i < floors.length; i++) { const f = floors[i]; if (inside(f, u, v)) return typeof f.y === 'number' ? f.y : f.y[0] + f.y[1] * u + f.y[2] * v; }
    return -Infinity;
  };
  const roofY = (u, v) => { let y = -Infinity; for (let i = 0; i < roofs.length; i++) if (roofs[i].y > y && inside(roofs[i], u, v)) y = roofs[i].y; return y; };
  const ceilY = (u, v, y) => { if (y < top) for (let i = 0; i < ceils.length; i++) if (y < ceils[i].y && inside(ceils[i], u, v)) return ceils[i].y; return Infinity; };
  const xs = PLAN.hide.map(([u, v]) => X(u, v)), zs = PLAN.hide.map(([u, v]) => Z(u, v)), far = Math.max(5, ...doors.map((d) => d.far));
  const box = { x0: Math.min(...xs) - far, x1: Math.max(...xs) + far, z0: Math.min(...zs) - far, z1: Math.max(...zs) + far };
  world.addSlab({ ...box, at: over(floorY) });
  world.addSlab({ ...box, at: over(roofY) });
  world.addCeiling({ ...box, close: 0.1, at: over(ceilY) });
  world.addFree(PLAN.free.map(([u, v, hx, hz]) => ({ x: X(u, v), z: Z(u, v), yaw: PLAN.yaw, hx, hz })));           // (the map had the house as solid down to the ground)
  world.dropRoofs(PLAN.gone.houses.flatMap(([, base]) => PLAN.gone.outlines.map((p) => {
    const x = p.map((q) => q[0]), z = p.map((q) => q[1]);
    return { base, x0: Math.min(...x), x1: Math.max(...x), z0: Math.min(...z), z1: Math.max(...z), test: (px, pz) => within(p, px, pz) };
  })));
  world.addLedges(PLAN.walls.map(([u0, v0, u1, v1, t, foot]) => {
    const l = Math.hypot(u1 - u0, v1 - v0), nu = (v1 - v0) / l, nv = -(u1 - u0) / l, nx = nu * C + nv * S, nz = -nu * S + nv * C;       // (n: out of the wall, to the car)
    return { x: X((u0 + u1) / 2, (v0 + v1) / 2) - nx * 0.1, z: Z((u0 + u1) / 2, (v0 + v1) / 2) - nz * 0.1, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: 0.1, top: t, low: foot };
  }));
  world.addPiers(PLAN.posts.map(([u, v, hu, hv, t, a, b]) => [X(u, v), Z(u, v), a * C + b * S, -a * S + b * C, hv, t, hu]));            // (a, b: its long way)
  // no tree, bush, lamp or bench of the map's stands in it, nor within 5 m of a door
  const ways = doors.map((d) => { const u = d.a[0] + d.d[0] * d.w / 2, v = d.a[1] + d.d[1] * d.w / 2; return [X(u, v), Z(u, v), d.w / 2 + 2.5]; }), house = shape(PLAN.hide), inHouse = over((u, v) => (inside(house, u, v) || floorY(u, v) > -Infinity ? 1 : 0));
  world.addClearing({ ...box, test: (px, pz) => inHouse(px, pz) === 1 || ways.some(([a, b, r]) => Math.hypot(px - a, pz - b) < r), bushes: true });

  // ---- what is seen of it
  // (the clear glass, the lit sheet that stands for it from afar and the halls behind them come and go together: one ball a zone for all three)
  const group = still(new THREE.Group()), looks = LOOK(shadows, touch), dark = [], room = [];
  let shell = false, halls = false, busyNow = false;
  scene.add(group);
  function* put(file) {
    const M = yield* bakedModels(file);
    if (!M) return;
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      const [kind, z = ''] = id.split('_'), { ball, ...o } = looks[kind];
      if (ball) { const [u, y, v, r] = PLAN.balls[z]; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(u, y, v), r); }
      const m = bakedMesh(part, geo, { x: O[0], z: O[1], yaw: PLAN.yaw, name: `${name} ${id}`, ...o });
      if (kind !== 'shell' && kind !== 'far') haze.inAside(m, false);
      if (kind === 'far') dark.push(m); else if (kind === 'near' || kind === 'in') room.push(m);
      group.add(m);
      yield;
    }
    if (room.length) for (const m of dark) m.userData.beyond = looks.near.within;      // (the lit sheets give way to the halls once they are there)
  }
  function letGo() {
    for (const m of dark) m.userData.beyond = 0;
    for (const m of room) { group.remove(m); m.geometry.dispose(); }
    room.length = 0; halls = false;
  }
  const CORNERS = PLAN.hide.filter((_, i) => i % Math.max(1, Math.floor(PLAN.hide.length / 10)) === 0).map(([u, v]) => [X(u, v), Z(u, v)]);
  return {
    info: () => ({ name, shell, halls, n: group.children.length }),
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - PLAN.c[0], car.z - PLAN.c[1]) - PLAN.r;
      if (d > 640) { if (touch && halls && !busyNow && !busy()) letGo(); return; }
      // (the flags first: the queue may start the job some frames later, and every frame until then asks again)
      if (!shell && CORNERS.every(([a, b]) => world.ready(a, b))) { shell = true; askBake(FILE); jobs.add(function* () { yield* put(FILE); }, name); }
      if (shell && !halls && d < (touch ? 130 : 230) && !busy()) { halls = busyNow = true; askBake(`${FILE}in`); jobs.add(function* () { yield* put(`${FILE}in`); busyNow = false; }, `${name} inside`); }
    },
  };
}
