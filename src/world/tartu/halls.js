// Tartu's shopping centres and halls that a car drives into (Martin, 26 Dec 2026: "make it possible to drive into kaubamaja, kvartal, tasku,
// ahhaa keskus, aura center and lõunakeskus in tartu"), the Delta's own way (delta.js) for any house: its shapes and its light are Blender's
// (tools/tartu/blender/halls.py and a recipe a house), and what a car meets of it is that recipe's own numbers (<name>plan.json), in the
// house's frame: u along its front, v across.
// - Its floors are slabs, sloped where the way goes from one level to another, with a ramp out of every door, so there is a roof to land on over
//   them too; its walls are ledges, over the doors with a foot, so a car passes under them; columns, tables, trees and stands are piers.
// - A pool is a floor whose sides slope down a hand or two, its water a sheet over it (poolwater.js): a car goes through it and throws some up
//   (`wade`); the map's ground under it, and wherever it stands higher than a floor, is lowered as its square comes (PLAN.dig).
// - A rink is ice under each wheel (PLAN.ice).
// - A glass railing on an upper floor (PLAN.glass) bursts as a car touches it, which then drops to the floor below; whole again once the car is out of the house.
// - A ceiling over each hall keeps the chase camera inside (driveCam in main.js).
// - The survey's house is left out inside its outline alone (hollow.js): what else shares it is drawn as it was.
// - From afar its ground floor is one lit sheet in the halls' warm tones; near it is clear glass with the halls behind it. The halls come as the
//   car comes near, never while it is on a lap or in a race, and a phone lets them go once it has driven off. A lap still counted for a car that
//   has left it keeps nothing back (`busy(car)`, main.js), and a car in a doorway always gets its hall: a way in without the hall behind it is a
//   house of air (Martin, 27 Dec 2026, a picture from inside Tartu's town hall with a Toomemägi lap running).
import * as THREE from 'three';
import { still, haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { askBake, bakedMesh, bakedModels } from '../tln/bake.js';
import { SURFACE, surfaceArea } from '../data.js';
import { askHallLight, hallLight, hallLightProbe } from '../halllight.js';
import { doorway, hollow, within } from './hollow.js';
import { driftPools } from './poolwater.js';
import { breakGlass } from '../sireliglass.js';
import { hillHall } from './hillhall.js';
import { FRONTS, createClosedFront, rampsOf } from '../closedfront.js';
import { FAR_VIEWS, askFarView, farPaint, farPlaces, ownSheets } from './farview.js';

const frame = (PLAN) => {
  const O = PLAN.o, C = Math.cos(PLAN.yaw), S = Math.sin(PLAN.yaw);
  return { O, C, S, X: (u, v) => O[0] + u * C + v * S, Z: (u, v) => O[1] - u * S + v * C, over: (f) => (px, pz, y) => { const a = px - O[0], b = pz - O[1]; return f(a * C - b * S, a * S + b * C, y); } };
};
// (an outline with the box round it, asked first)
const shape = (p) => { const u = p.map((q) => q[0]), v = p.map((q) => q[1]); return { p, a: Math.min(...u), b: Math.max(...u), c: Math.min(...v), d: Math.max(...v) }; };
// (a height, or a plane [y, a metre of u, a metre of v], or a dome's or a vault's own curve: { c: its middle, w: which ways count, t: [[metres from there, height] ...] })
const level = (y, u, v) => (typeof y === 'number' ? y : y.t ? curve(y, u, v) : y[0] + y[1] * u + y[2] * v);
function curve({ c, w, t }, u, v) {
  const a = (u - c[0]) * w[0], b = (v - c[1]) * w[1], d = Math.sqrt(a * a + b * b);
  for (let i = 1; i < t.length; i++) if (d <= t[i][0]) return t[i - 1][1] + ((t[i][1] - t[i - 1][1]) * (d - t[i - 1][0])) / (t[i][0] - t[i - 1][0]);
  return t[t.length - 1][1];
}
// (nothing stands within 5 m of a door: its middle and how far, in the house's frame)
const doorsOf = (PLAN) => PLAN.doors.map((d) => [d.a[0] + d.d[0] * d.w / 2, d.a[1] + d.d[1] * d.w / 2, d.w / 2 + 2.5]);
const inside = (s, u, v) => u > s.a && u < s.b && v > s.c && v < s.d && within(s.p, u, v);

// a city's list of such houses (src/world/<city>/halls.js, a line each: { plan, houses, also }): hallsWorld says them as the page starts, createHalls
// sets them down. A house without `houses` stands inside a landmark that another recipe draws from outside.
export const hallsOf = (LIST, { front = 0, views = {} } = {}) => ({
  // (walls: walls of the map's own list, vectors.json, that it stands in for: a point of each)
  hallsWorld(vectors) {
    for (const m of LIST) {
      hallHouse(m.plan, m.houses, m.also);
      if (m.walls && vectors?.walls) vectors.walls = vectors.walls.filter((w) => !w.some((p) => m.walls.some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.5)));
    }
  },
  // the survey's lamps, signs and posts (props.json) that would stand in a hall or before its doors (`front`: how far straight out of one, beside the 5 m round
  // it): their ids, for createProps' `clear`
  hallsClear(d) {
    const out = [], P = LIST.map(({ plan }) => {
      const { C, S } = frame(plan), house = shape(plan.hide), ways = doorsOf(plan), [x, z] = plan.o;
      const before = (u, v) => plan.doors.some((q) => { const a = u - q.a[0], b = v - q.a[1], s = a * q.d[0] + b * q.d[1]; return s > -0.6 && s < q.w + 0.6 && Math.abs(a * q.d[1] - b * q.d[0]) < front; });
      const r = Math.max(...[...plan.hide, ...plan.doors.map((q) => q.a)].map(([u, v]) => Math.hypot(u, v))) + Math.max(12, front + 4);
      return { x, z, r, in: (px, pz) => { const a = px - x, b = pz - z, u = a * C - b * S, v = a * S + b * C; return (!plan.hill && inside(house, u, v)) || ways.some((w) => Math.hypot(u - w[0], v - w[1]) < w[2]) || (front > 0 && before(u, v)); } };
    });
    for (const [key, a] of Object.entries(d.sectors)) for (let i = 0; i < a.length; i += d.stride) {
      const x = a[i + 1], z = a[i + 2];
      if (P.some((p) => Math.abs(x - p.x) < p.r && Math.abs(z - p.z) < p.r && p.in(x, z))) out.push(`${key}:${i / d.stride}`);
    }
    return out;
  },
  createHalls(scene, world, options) {
    if (LIST.some((m) => m.plan.light)) hallLightProbe();
    const halls = LIST.map((m) => createHall(scene, world, m.plan, { ...options, view: FAR_VIEWS ? (views[m.plan.name] || null) : null, front: Array.isArray(m.front) ? { file: `${m.plan.dir || 'tartu/bake'}/${m.plan.name}front`, doors: m.front } : m.front }));
    return {
      info: () => halls.map((h) => h.info()),
      update(car) { for (let i = 0; i < halls.length; i++) halls[i].update(car); },
      tick(car, dt, sound) { for (let i = 0; i < halls.length; i++) halls[i].tick?.(car, dt, sound); },       // (each step of the car's: what it breaks in there)
    };
  },
});

// said as the page starts, before a map square is built: houses [[square, base (cm)] ...] of the survey that it stands in for, `also` further outlines
// [[x, z] ...] of theirs that go with it (a canopy, a wall of the old model)
export function hallHouse(PLAN, houses = [], also = []) {
  const { X, Z } = frame(PLAN), P = PLAN.hide.map(([u, v]) => [X(u, v), Z(u, v)]);
  PLAN.gone = { houses, outlines: [P, ...also] };
  for (const key of new Set(houses.map((h) => h[0]))) for (const p of PLAN.gone.outlines) hollow(key, houses.filter((h) => h[0] === key).map((h) => h[1]), p);
  for (const w of PLAN.ways || []) doorway(...w);            // (its outside stays as the game draws it: its doors are cut into that)
  if (!PLAN.hill) for (const f of PLAN.floors) surfaceArea(f.p.map(([u, v]) => [X(u, v), Z(u, v)]), SURFACE.PAVED);      // (its floors are hard ground, whatever the map has there)
}

const REDWOOD = 0x9a5238;     // (a handrail in a hall's light)
const ICE_GRIP = 0.3;       // (of a tyre's grip on tarmac)
const LOOK = (shadows, touch) => {
  const near = { within: touch ? 25 : 60, ball: 1 };
  return { shell: { shadows }, fine: { within: touch ? 60 : 160 }, sun: { within: touch ? 90 : 300 }, far: { ball: 1 }, near, in: near };
};

export function createHall(scene, world, PLAN, { shadows = true, touch = !shadows, busy = () => false, wade = null, front = null, view = null, others } = {}) {
  const { O, S, C, X, Z, over } = frame(PLAN), name = PLAN.name, FILE = `${PLAN.dir || 'tartu/bake'}/${name}`, [mu, mv] = PLAN.mid || [0, 0];      // (mid: where a long house's shapes are set out from)
  // ---- what a car meets
  const floors = PLAN.floors.map((f) => ({ ...shape(f.p), y: f.y })), decks = (PLAN.decks || []).map((d) => ({ ...shape(d.p), y: d.y })), roofs = PLAN.roofs.map((r) => ({ ...shape(r.p), y: r.y })), ceils = PLAN.ceils.map((c) => ({ ...shape(c.p), y: c.y }));
  const doors = PLAN.doors, top = Math.max(...ceils.flatMap((c) => (c.y.t ? c.y.t.map((q) => q[1]) : c.p.map(([u, v]) => level(c.y, u, v)))));
  const floorY = (u, v) => {
    for (let i = 0; i < doors.length; i++) {
      const d = doors[i], a = u - d.a[0], b = v - d.a[1], s = a * d.d[0] + b * d.d[1], t = a * d.n[0] + b * d.n[1];
      if (s > 0 && s < d.w && t > -0.1 && t < d.far) return d.y + (d.g - d.y) * Math.max(0, t / d.far);
    }
    for (let i = 0; i < floors.length; i++) { const f = floors[i]; if (inside(f, u, v)) return level(f.y, u, v); }
    return -Infinity;
  };
  const highest = (list) => (u, v) => { let y = -Infinity; for (let i = 0; i < list.length; i++) if (inside(list[i], u, v)) y = Math.max(y, level(list[i].y, u, v)); return y; };
  const ceilY = (u, v, y) => { if (y < top) for (let i = 0; i < ceils.length; i++) if (inside(ceils[i], u, v)) { const c = level(ceils[i].y, u, v); if (y < c) return c; } return Infinity; };
  const xs = PLAN.hide.map(([u, v]) => X(u, v)), zs = PLAN.hide.map(([u, v]) => Z(u, v)), far = Math.max(5, ...doors.map((d) => d.far));
  const box = { x0: Math.min(...xs) - far, x1: Math.max(...xs) + far, z0: Math.min(...zs) - far, z1: Math.max(...zs) + far };
  world.addSlab({ ...box, at: over(floorY) });
  if (decks.length) world.addSlab({ ...box, at: over(highest(decks)) });       // (a gallery or a footbridge inside, its ramp with it: under the roof, over the floor)
  world.addSlab({ ...box, at: over(highest(roofs)) });
  world.addCeiling({ ...box, close: 0.1, lit: !!PLAN.light, at: over(ceilY) });
  world.addFree(PLAN.free.map(([u, v, hx, hz]) => ({ x: X(u, v), z: Z(u, v), yaw: PLAN.yaw, hx, hz })));           // (the map had the house as solid down to the ground)
  if (PLAN.gone.houses.length) world.dropRoofs(PLAN.gone.houses.flatMap(([, base]) => PLAN.gone.outlines.map((p) => {
    const x = p.map((q) => q[0]), z = p.map((q) => q[1]);
    return { base, x0: Math.min(...x), x1: Math.max(...x), z0: Math.min(...z), z1: Math.max(...z), test: (px, pz) => within(p, px, pz) };
  })));
  world.addLedges(PLAN.walls.map(([u0, v0, u1, v1, t, foot]) => {
    const l = Math.hypot(u1 - u0, v1 - v0), nu = (v1 - v0) / l, nv = -(u1 - u0) / l, nx = nu * C + nv * S, nz = -nu * S + nv * C;       // (n: out of the wall, to the car)
    return { x: X((u0 + u1) / 2, (v0 + v1) / 2) - nx * 0.1, z: Z((u0 + u1) / 2, (v0 + v1) / 2) - nz * 0.1, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: 0.1, top: t, low: foot, room: true };
  }));
  world.addPiers(PLAN.posts.map(([u, v, hu, hv, t, a, b]) => [X(u, v), Z(u, v), a * C + b * S, -a * S + b * C, hv, t, hu]));            // (a, b: its long way)
  // (the map's ground under its pools and its lower floors: a node of the map's grid at a time, only those inside; `up`: brought up to a floor that
  // stands high over it, so that a car put down in there comes to stand on the floor, not in the dark under it)
  const digs = (PLAN.dig || []).map((d) => { const p = d.p.map(([u, v]) => [X(u, v), Z(u, v)]), s = shape(p); return { ...s, y: d.y, up: d.up }; }), G = world.meta.height;
  if (digs.length) world.onSectorGround((s) => {
    const H = s.H, span = (G.n - 1) * G.res;
    if (!H) return;
    for (const d of digs) {
      if (d.a > s.x0 + span || d.b < s.x0 || d.c > s.z0 + span || d.d < s.z0) continue;
      const raw = Math.round((d.y - G.offset) / G.scale);
      for (let r = Math.max(0, Math.ceil((d.c - s.z0) / G.res)); r < G.n && s.z0 + r * G.res <= d.d; r++) for (let c = Math.max(0, Math.ceil((d.a - s.x0) / G.res)); c < G.n && s.x0 + c * G.res <= d.b; c++)
        if ((d.up || H[r * G.n + c] > raw) && within(d.p, s.x0 + c * G.res, s.z0 + r * G.res)) H[r * G.n + c] = raw;
    }
  });
  // (and single nodes that would stand up through a floor beside a wall or on a ramp: [i, j, height], 2 m a step)
  if (PLAN.sunk) world.onSectorGround((s) => {
    const H = s.H;
    if (!H) return;
    for (const [i, j, y] of PLAN.sunk) {
      const c = i - s.x0 / G.res, r = j - s.z0 / G.res;
      if (c >= 0 && r >= 0 && c < G.n && r < G.n) H[r * G.n + c] = Math.min(H[r * G.n + c], Math.round((y - G.offset) / G.scale));
    }
  });
  // (and on a phone, which draws the ground in triangles of 4 m, whole pieces of it cut out along such a wall: groundcut.js. Only drawn: a wheel has the slab)
  if (PLAN.phonecut) {
    const low = (c) => level(c[8], (c[0] + c[4]) / 2, (c[1] + c[5]) / 2), at = (c, i) => [X(c[i], c[i + 1]), Z(c[i], c[i + 1])], prev = world.groundCuts;
    const cuts = PLAN.phonecut.slice().sort((a, b) => low(a) - low(b)).map((c) => ({ q: [at(c, 0), at(c, 2), at(c, 4), at(c, 6)], y: over((u, v) => level(c[8], u, v) - 0.3) }));      // (the lowest floor first: it counts)
    world.groundCuts = (step) => { const more = prev ? prev(step) : []; return step > 2 ? more.concat(cuts) : more; };
  }
  // (and the drawn ground cut level along the walls outside which it stands higher than the floor)
  if (PLAN.cuts) {
    const mine = PLAN.cuts.map(([q, y]) => ({ q: q.map(([u, v]) => [X(u, v), Z(u, v)]), y: () => y })), before = world.groundCuts;
    world.groundCuts = (step) => (before ? [...before(step), ...mine] : mine);
  }
  // (one under a hill: the hill stays over it, hillhall.js)
  const H = PLAN.hill;
  if (H) hillHall(world, { X, Z, over }, H, (u, v) => floors.some((f) => inside(f, u, v)), top);
  // no tree or bush of the map stands in it, nor within 5 m of a door (its lamps and signs: hallsClear)
  const ways = doorsOf(PLAN).map(([u, v, r]) => [X(u, v), Z(u, v), r]), house = shape(PLAN.hide), inHouse = over((u, v) => (H ? u > H.u0 && u < H.u1 && v > -H.out && v < 3 : inside(house, u, v) || floorY(u, v) > -Infinity) ? 1 : 0);
  world.addClearing({ ...box, test: (px, pz) => inHouse(px, pz) === 1 || ways.some(([a, b, r]) => Math.hypot(px - a, pz - b) < r), bushes: true });
  // (nor does the low mist lie in it, src/world/groundmist.js: where the map's own house has gone it knew of no roof there)
  if (PLAN.gone.houses.length && !H) { const prev = world.roofSoon; world.roofSoon = function (x, z) { return inHouse(x, z) === 1 ? top : prev.call(this, x, z); }; }
  // nor do the map's shop signs hang on in the air of its halls, where the survey's walls they were on have gone
  if (!H) { const prev = world.signSkip; world.signSkip = (x, z) => inHouse(x, z) === 1 || (prev ? prev(x, z) : false); }

  // ---- what is seen of it
  // (the clear glass, the lit sheet that stands for it from afar and the halls behind them come and go together: one ball a zone for all three)
  const group = still(new THREE.Group()), looks = LOOK(shadows, touch), dark = [], room = [];
  let shell = false, halls = false, busyNow = false, light = null;
  scene.add(group);
  function* put(file) {
    const M = yield* bakedModels(file);
    if (!M) return;
    if (PLAN.light && file !== FILE) light = yield* hallLight(file, PLAN.light, touch);
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      const [kind, z = ''] = id.split('_'), { ball, ...o } = looks[kind], paint = kind === 'far' && view ? yield* farLook() : null, ramps = closed && kind === 'shell' ? rampsOf(geo, PLAN.doors, closed.shuts(), mu, mv) : null;
      if (ball) { const [u, y, v, r] = PLAN.balls[z]; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(u - mu, y, v - mv), r); }
      if (paint) farPlaces(view, geo, mu, mv);
      const m = bakedMesh(part, geo, { x: X(mu, mv), z: Z(mu, mv), yaw: PLAN.yaw, name: `${name} ${id}`, mat: paint || (light && geo.attributes.uv1 ? light.mat(part) : null), ...o });
      if (kind !== 'shell' && kind !== 'far') haze.inAside(m, false);
      if (kind === 'far') dark.push(m); else if (kind === 'near' || kind === 'in') room.push(m);
      group.add(m);
      if (ramps) for (const [i, list] of Object.entries(ramps)) {
        const g = new THREE.BufferGeometry();
        for (const a of ['position', 'normal', 'color', 'uv']) g.setAttribute(a, geo.attributes[a].clone());
        g.setIndex(new THREE.BufferAttribute(list, 1)); g.boundingSphere = geo.boundingSphere?.clone() || null;
        closed.ramp(+i, g, part, m);
      }
      yield;
    }
    if (room.length) for (const m of dark) m.userData.beyond = looks.near.within;      // (the lit sheets give way to the halls once they are there)
  }
  // (the rough look inside that those sheets wear, one picture for all of them: farview.js)
  let viewed = null, farMat;
  function* farLook() { if (farMat === undefined) farMat = yield* farPaint(viewed); return farMat; }
  function* farDoors() {
    const m = yield* farLook(), g = m ? ownSheets(view) : null;
    if (!g) return;
    const it = new THREE.Mesh(g, m);
    it.position.set(O[0], 0, O[1]); it.rotation.y = PLAN.yaw; it.name = `${name} far`; it.userData.beyond = halls && !busyNow ? looks.near.within : 0;
    dark.push(it); group.add(it);
  }
  // its glass railings: panes and handrail stand by themselves (sireliglass.js), the floors on both sides of them the hall's own
  let rails = null;
  function glassRails() {
    const local = new THREE.Group(), floorAt = over(floorY);
    local.position.set(O[0], 0, O[1]); local.rotation.y = PLAN.yaw; local.name = `${name} railings`;
    rails = { local, list: PLAN.glass.map((q) => {
      const [v0, v1] = q.v, w = (v1 - v0) / q.n;
      return breakGlass(world, group, local, { e: q.u, bays: Array.from({ length: q.n }, (_, i) => [-v1 + w * i, -v1 + w * (i + 1)]), posts: [], foot: q.y + q.foot, top: q.y + q.top, floor: q.y, y0: 0,
        at: (u, n) => [X(u, -n), Z(u, -n)], hex: 0xffffff, shadows: false, hand: { w: q.hand[0], h: q.hand[1], hex: REDWOOD }, rest: (x, z) => floorAt(x, z), name, mendAt: 110 });
    }) };
    for (const m of local.children) haze.inAside(m, false);
    group.add(local);
  }
  function letGo() {
    if (rails) { group.remove(rails.local); for (const g of rails.list) g.dispose(); rails = null; }
    for (const m of dark) m.userData.beyond = 0;
    for (const m of room) { group.remove(m); m.geometry.dispose(); }
    room.length = 0; halls = false; light?.dispose(); light = null;
  }
  // a car in a pool: a splash as it goes in, and some thrown up as it goes along
  const pools = (PLAN.pools || []).map((q) => ({ ...shape(q.p), y: q.y }));
  let wet = false, next = 0;
  function wading(car) {
    const now = performance.now() / 1000, a = car.x - O[0], b = car.z - O[1], u = a * C - b * S, v = a * S + b * C;
    driftPools(now);
    let y = null;
    for (let i = 0; i < pools.length; i++) if (inside(pools[i], u, v) && car.y < pools[i].y + 0.35 && car.y > pools[i].y - 1) y = pools[i].y;
    if (y === null) { wet = false; return; }
    if (wade && (!wet || now > next) && car.vx * car.vx + car.vy * car.vy > 4) { wade(car, y, !wet); next = now + 0.16; }
    wet = true;
  }
  // a rink's ice, under each wheel by itself (physics.js reads it where there is one: no lap goes through here, and Tartu's have none of their own)
  const rinks = (PLAN.ice || []).map(shape), iceY = rinks.length ? floorY((rinks[0].a + rinks[0].b) / 2, (rinks[0].c + rinks[0].d) / 2) : 0;
  const ICE = { at(x, z, out, o) {
    const a = x - O[0], b = z - O[1], u = a * C - b * S, v = a * S + b * C;
    out[o] = 1; out[o + 1] = out[o + 2] = 0;
    for (let i = 0; i < rinks.length; i++) if (inside(rinks[i], u, v)) out[o] = ICE_GRIP;
  } };
  let before = null;
  function skating(car) {
    const a = car.x - O[0], b = car.z - O[1], u = a * C - b * S, v = a * S + b * C;
    let on = false;
    if (Math.abs(car.y - iceY) < 2) for (let i = 0; i < rinks.length; i++) { const q = rinks[i]; if (u > q.a - 4 && u < q.b + 4 && v > q.c - 4 && v < q.d + 4) on = true; }
    if (on) { if (world.verge !== ICE) { before = world.verge || null; world.verge = ICE; } } else if (world.verge === ICE) world.verge = before;          // (a track's own wheel rules come back: Biķernieki's rallycross)
  }
  const entries = doorsOf(PLAN), entered = over((u, v, y) => { for (let i = 0; i < entries.length; i++) { const w = entries[i], a = u - w[0], b = v - w[1]; if (a * a + b * b < w[2] * w[2]) return true; } return inside(house, u, v) && floorY(u, v) > -Infinity && y > floorY(u, v) - 3 && y < top; });
  const CORNERS = PLAN.hide.filter((_, i) => i % Math.max(1, Math.floor(PLAN.hide.length / 10)) === 0).map(([u, v]) => [X(u, v), Z(u, v)]);
  // (its own old front until a car comes near: closedfront.js)
  const closed = FRONTS && front ? createClosedFront(PLAN, front, { X, Z, group, busy, entered, ready: () => halls && !busyNow, others, touch }) : null;
  return {
    info: () => ({ name, shell, halls, n: group.children.length, ...(closed ? { fronts: closed.info() } : null) }),
    ...(PLAN.glass ? { tick(car, dt, sound) { if (rails) for (let i = 0; i < rails.list.length; i++) rails.list[i].update(car, dt, sound); } } : null),
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - PLAN.c[0], car.z - PLAN.c[1]) - PLAN.r;
      if (pools.length && d < 60) wading(car);
      if (rinks.length) skating(car);
      closed?.update(car, room);
      if (d > 640) { if (touch && halls && !busyNow && !busy(car)) letGo(); return; }
      // (the flags first: the queue may start the job some frames later, and every frame until then asks again)
      if (!shell && CORNERS.every(([a, b]) => world.ready(a, b))) { shell = true; if (closed) { askBake(front.file); jobs.add(closed.build, `${name} front`); } if (view) { viewed = askFarView(FILE); if (view.sheets.some((q) => q.own)) jobs.add(farDoors, `${name} far`); } if (PLAN.inside) return; askBake(FILE); jobs.add(function* () { yield* put(FILE); }, name); }
      if (shell && !halls && d < (touch ? 130 : 230) && (!busy(car) || entered(car.x, car.z, car.y))) { halls = busyNow = true; askBake(`${FILE}in`); if (PLAN.light) askHallLight(`${FILE}in`, touch); jobs.add(function* () { yield* put(`${FILE}in`); if (PLAN.glass) glassRails(); busyNow = false; }, `${name} inside`); }
    },
  };
}
