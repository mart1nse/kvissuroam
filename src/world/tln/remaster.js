// Tallinn's hand-built places and old streets made in Blender, set down in the map (Martin, 22 Dec 2026: "go over all the
// POI points and all what has been created by hand previously", "house fronts, real color, texture, 3d depth"); behind
// TLN_PREVIEW (live since 24 Dec 2026). What stands where is written by the tools with the models (tools/tln/blender/place.py into
// remaster.json, a line an area): the point the models are measured from, the map's houses they take the place of and the
// lines their new walls stand on. So a new area is a recipe in tools/tln/blender and nothing here.
// - The map's own houses stay under them (what a car meets, the sides and yards no photograph shows): a house's walls
//   along the area's lines and its roof are left out as its map square is built, the town hall whole (`cut`, `hide` in
//   scenery.js), its other walls painted as its front is.
// - An area's file is fetched within ASK metres and its models set down in the work queue within NEAR; small things
//   (`metal`: bars, lamps, pipes; `sheet`: awnings, flags) are drawn from near only, and neither is in the car's mirror.
// - Nothing solid is added or moved, but for a house that is newer than the map (`blocks`: SKYON, Maakri 30): four walls that
//   stop a car up on the roofs round it, and its own roof to stand on. (On the ground the map has its foot.)
import * as THREE from 'three';
import TLN_AREAS from './remaster.json';
import RPL_AREAS from '../rpl/remaster.json';
import { RICH_TOWN, RPL_PREVIEW, TLN_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';

// (Rapla's culture centre and station are made with the same tools: tools/rpl/blender/places.py)
const ON = TLN_PREVIEW || RPL_PREVIEW, AREAS = RPL_PREVIEW ? RPL_AREAS : TLN_AREAS;
const NEAR = RICH_TOWN || RPL_PREVIEW ? 700 : 2200, ASK = NEAR + 600;       // m from the car to the area's point (the richer look's haze hides what is past 330 m)
const WITHIN = { metal: 170, sheet: 320, lamp: 420 };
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
export function remasterWalls(walls) {
  if (!ON || !walls || !walls.sectors) return;
  for (const A of Object.values(AREAS)) {
    for (const h of A.houses) {
      const sx = Math.floor((h.x - G0) / S), sz = Math.floor((h.z - G0) / S), key = `${sx}_${sz}`, x0 = G0 + sx * S, z0 = G0 + sz * S;
      const a = (walls.sectors[key] ||= []), extra = ((walls.extra ||= {})[key] ||= {});
      const own = { reach: h.reach || 45, ...(h.hide ? { hide: true } : { cut: cutter(A.walls, !!h.roof) }) };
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
export const remastered = (name) => ON && !!AREAS[name];

// (walls with a top of their own, one a side, and a slab over them: a box of addSolids would stand on that slab again)
function block(world, [x, z, a, l, w, low, top]) {
  const c = Math.cos(a), s = Math.sin(a), R = (l + w) / 2;
  world.addLedges([[c, s, l, w], [-c, -s, l, w], [-s, c, w, l], [s, -c, w, l]].map(([nx, nz, deep, wide]) =>
    ({ x: x + nx * (deep / 2 - 0.8), z: z + nz * (deep / 2 - 0.8), yaw: Math.atan2(-nx, -nz), hx: wide / 2, hz: 0.8, low, top: top - 0.3 })));
  world.addSlab({ x0: x - R, x1: x + R, z0: z - R, z1: z + R, at: (px, pz) => (Math.abs((px - x) * c + (pz - z) * s) < l / 2 && Math.abs((pz - z) * c - (px - x) * s) < w / 2 ? top : -Infinity) });
}

export function createRemaster(scene, world, { shadows = true } = {}) {
  if (!ON) return null;
  const bare = [];                                  // (no shop sign of the map's own where a model has its house's: x0, z0, x1, z1)
  for (const A of Object.values(AREAS)) { for (const b of A.blocks || []) block(world, b); bare.push(...(A.signs || [])); }
  if (bare.length) { const prev = world.signSkip; world.signSkip = (x, z) => bare.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]) || (prev ? prev(x, z) : false); }
  const group = still(new THREE.Group());
  scene.add(group);
  const areas = Object.entries(AREAS).map(([name, A]) => ({ name, at: A.at, asked: false, built: false, done: false }));

  function* build(A) {
    const t0 = performance.now(), M = yield* bakedModels(A.name);
    if (!M) return;
    const [x, y, z] = A.at;
    for (const [model, parts] of Object.entries(M)) {
      for (const { part, geo } of parts) {
        const m = bakedMesh(part, geo, { x, y, z, shadows: shadows && part !== 'sheet', within: WITHIN[part] || 0, name: `${A.name} ${model}` });
        if (WITHIN[part]) haze.inAside(m, false);
        group.add(m);
        yield;
      }
    }
    A.done = true; A.ms = Math.round(performance.now() - t0);
  }

  return {
    info: () => areas.map((A) => ({ name: A.name, built: A.built, done: A.done, ms: A.ms })),
    update(car) {
      if (!car) return;
      for (let i = 0; i < areas.length; i++) {
        const A = areas[i];
        if (A.built) continue;
        const d = Math.hypot(car.x - A.at[0], car.z - A.at[2]);
        if (d > ASK) continue;
        if (!A.asked) { A.asked = true; askBake(A.name); }
        if (d > NEAR) continue;
        A.built = true;
        jobs.add(function* () { yield* build(A); }, `remaster ${A.name}`);
        return;
      }
    },
  };
}
