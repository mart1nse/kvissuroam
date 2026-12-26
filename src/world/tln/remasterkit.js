// What is made in Blender set down over the map's own houses, a file an area: what src/world/tln/remaster.js (Tallinn, Rapla) and src/world/hel/marks.js
// (Helsinki) share. An area is a line its recipe wrote (tools/tln/blender/place.py): the point its models are measured from, the
// map's houses they take the place of (`houses`: hidden whole, or their roof and the walls along `walls` left out), a house newer
// than the map (`blocks`) and the boxes no shop sign of the map's hangs in (`signs`).
// (`sq`: the square that holds a house whose middle stands in the next one)
// - A model whose name ends in `fine` is drawn from near only (FINE m), throws no shadow and is in no mirror; so are small things of the others by
//   their part (WITHIN), but for the shadow.
import * as THREE from 'three';
import { RICH_LOOK } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { askBake, bakedMesh, bakedModels, dropBake } from './bake.js';

const NEAR = RICH_LOOK ? 700 : 2200, ASK = NEAR + 600;       // m from the car to the area's point (the richer look's haze hides what is past 330 m)
const WITHIN = { metal: 170, sheet: 320, lamp: 420 }, FINE = 200;
const OFF = 0.5;                                    // m: how near a new wall's line the map's own wall is to be left out
const S = 640, G0 = -800;                           // the map's squares

// a wall's or a roof's triangle of the map's house that the new models stand in place of
const cutter = (lines, roof) => (x, z, top, foot, kind) => {
  if (kind === 1) return roof;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i], dx = l[2] - l[0], dz = l[3] - l[1], n = dx * dx + dz * dz, t = ((x - l[0]) * dx + (z - l[1]) * dz) / n;
    if (t < -0.01 || t > 1.01) continue;
    const ox = x - l[0] - dx * t, oz = z - l[1] - dz * t;
    if (ox * ox + oz * oz < OFF * OFF) return true;
  }
  return false;
};

// the map's houses under the new ones (after every place has given its own colours)
export function takeWalls(AREAS, walls) {
  if (!walls || !walls.sectors) return;
  for (const A of Object.values(AREAS)) {
    for (const h of A.houses) {
      const [sx, sz] = h.sq ? h.sq.split('_').map(Number) : [Math.floor((h.x - G0) / S), Math.floor((h.z - G0) / S)], key = `${sx}_${sz}`, x0 = G0 + sx * S, z0 = G0 + sz * S;
      const a = (walls.sectors[key] ||= []), extra = ((walls.extra ||= {})[key] ||= {});
      const own = { reach: h.reach || 45, ...(h.hide ? { hide: true } : { cut: cutter(A.walls, !!h.roof) }), ...(h.style === undefined ? null : { style: h.style }) };      // (style: scenery.js's kind of house, where its size said another)
      let n = 0;
      // (every part of that house the map holds under the same number: the front stood before one part and the wall of the
      // other, uncut, showed through its great window: the Art Hall)
      for (let i = 0; i < a.length; i += 4) {
        if (a[i] !== h.base || Math.hypot(a[i + 1] / 10 + x0 - h.x, a[i + 2] / 10 + z0 - h.z) > 30) continue;
        a[i + 3] = (a[i + 3] & 0x1000000) | h.wall;
        extra[i / 4] = { ...extra[i / 4], ...own };
        n++;
      }
      if (!n) addHouseColours(walls, key, x0, z0, [{ base: h.base, x: h.x, z: h.z, wall: h.wall, ...own }]);
    }
  }
}

// (walls with a top of their own, one a side, and a slab over them: a box of addSolids would stand on that slab again)
function block(world, [x, z, a, l, w, low, top]) {
  const c = Math.cos(a), s = Math.sin(a), R = (l + w) / 2;
  world.addLedges([[c, s, l, w], [-c, -s, l, w], [-s, c, w, l], [s, -c, w, l]].map(([nx, nz, deep, wide]) =>
    ({ x: x + nx * (deep / 2 - 0.8), z: z + nz * (deep / 2 - 0.8), yaw: Math.atan2(-nx, -nz), hx: wide / 2, hz: 0.8, low, top: top - 0.3 })));
  world.addSlab({ x0: x - R, x1: x + R, z0: z - R, z1: z + R, at: (px, pz) => (Math.abs((px - x) * c + (pz - z) * s) < l / 2 && Math.abs((pz - z) * c - (px - x) * s) < w / 2 ? top : -Infinity) });
}

// (rest: m from the car past which a phone lets an area's models go again, and builds them anew from the file as it comes back: a city of seventy such
// places held every one the car had passed, 100 MB after 26 km through Riga. What a car meets of them is the world's own and stays)
export function layAreas(AREAS, scene, world, { shadows = true, phone = !shadows, rest = 0, dir = '' } = {}) {
  const bare = [];                                  // (no shop sign of the map's own where a model has its house's: x0, z0, x1, z1)
  for (const A of Object.values(AREAS)) { for (const b of A.blocks || []) block(world, b); bare.push(...(A.signs || [])); }
  if (bare.length) { const prev = world.signSkip; world.signSkip = (x, z) => bare.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]) || (prev ? prev(x, z) : false); }
  const group = still(new THREE.Group());
  scene.add(group);
  const areas = Object.entries(AREAS).map(([name, A]) => ({ name, at: A.at, asked: false, built: false, done: false, own: [], since: 0 }));

  function* build(A) {
    const t0 = performance.now(), M = yield* bakedModels(dir + A.name);
    if (!M) return;
    const [x, y, z] = A.at;
    for (const [model, parts] of Object.entries(M)) {
      const fine = model.endsWith('fine') ? FINE * (phone ? 0.45 : 1) : 0;
      for (const { part, geo } of parts) {
        const within = fine || WITHIN[part] || 0;
        const m = bakedMesh(part, geo, { x, y, z, shadows: shadows && !fine && part !== 'sheet', within, name: `${A.name} ${model}` });
        if (within) haze.inAside(m, false);
        group.add(m); A.own.push(m);
        yield;
      }
    }
    A.done = true; A.ms = Math.round(performance.now() - t0);
  }

  function* leave(A) {
    while (A.own.length) { const m = A.own.pop(); group.remove(m); m.geometry.dispose(); if (jobs.late()) yield; }
    A.built = A.asked = false; A.since = 0;
  }

  return {
    info: () => areas.map((A) => ({ name: A.name, built: A.built, done: A.done, ms: A.ms })),
    update(car) {
      if (!car) return;
      for (let i = 0; i < areas.length; i++) {
        const A = areas[i];
        if (A.built && !(rest && phone && A.done)) continue;
        const d = Math.hypot(car.x - A.at[0], car.z - A.at[2]);
        if (A.built) {
          if (d < rest) { A.since = 0; continue; }
          A.since ||= performance.now();
          if (performance.now() - A.since < 8000) continue;
          A.done = false;
          jobs.add(function* () { yield* leave(A); }, `remaster ${A.name} rests`);
          return;
        }
        if (d > ASK) { if (A.asked && d > ASK + 300) A.asked = !dropBake(dir + A.name); continue; }
        if (!A.asked) { A.asked = true; askBake(dir + A.name); }
        if (d > NEAR) continue;
        A.built = true;
        jobs.add(function* () { yield* build(A); }, `remaster ${A.name}`);
        return;
      }
    },
  };
}
